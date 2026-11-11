#!/usr/bin/env -S uv run --no-sync python
"""Join a benchmark's sleep deadlines to native xctrace thread-state intervals."""
import argparse
from collections import defaultdict
import json
import math
from pathlib import Path
import xml.etree.ElementTree as ET


class Table:
    def __init__(self, path, schema):
        self.root = ET.parse(path).getroot()
        self.ids = {e.get("id"): e for e in self.root.iter() if e.get("id")}
        nodes = self.root.findall("node")
        if len(nodes) != 1 or nodes[0].find("schema").get("name") != schema:
            raise ValueError(f"expected one {schema} table: {path}")
        self.node = nodes[0]
        self.columns = [e.text for e in self.node.findall("schema/col/mnemonic")]

    def resolve(self, element):
        if element is None:
            raise ValueError("missing native trace field")
        while reference := element.get("ref"):
            if reference not in self.ids:
                raise ValueError(f"missing XML reference: {reference}")
            element = self.ids[reference]
        return element

    def rows(self, pid):
        for raw in self.node.findall("row"):
            if len(raw) != len(self.columns):
                raise ValueError("native trace row width differs from schema")
            row = {key: self.resolve(value) for key, value in zip(self.columns, raw)}
            process = row["process"]
            if process.tag == "sentinel":
                continue
            if int(self.resolve(process.find("pid")).text) == pid:
                yield row

    def tid(self, row):
        return int(self.resolve(row["thread"].find("tid")).text)


def capture(directory):
    process = ET.parse(directory / "toc.xml").find("./run/info/target/process")
    if process is None or process.get("return-exit-status") != "0":
        raise ValueError("native recording has no successfully completed target")
    pid = int(process.get("pid"))
    probe = json.loads((directory / "probe.json").read_text())
    samples = probe["short_samples"]
    if probe["short_verified"] != len(samples) or not samples:
        raise ValueError("incomplete short-query results")
    tids = [sample["thread_id"] for sample in samples]
    if len(set(tids)) != len(tids) or any(tid <= 0 for tid in tids):
        raise ValueError("short callers need distinct native thread IDs")
    return pid, samples


def analyze(directory):
    pid, samples = capture(directory)
    tids = {sample["thread_id"] for sample in samples}
    calls = defaultdict(list)
    table = Table(directory / "syscalls.xml", "syscall")
    for row in table.rows(pid):
        if row["call"].text == "BSC_semwait_signal" and (tid := table.tid(row)) in tids:
            calls[tid].append((int(row["start"].text), int(row["duration"].text)))
    states = defaultdict(list)
    table = Table(directory / "states.xml", "thread-state")
    for row in table.rows(pid):
        if (tid := table.tid(row)) in calls:
            states[tid].append((int(row["start"].text), int(row["duration"].text), row["state"].text))
    callers = []
    for index, sample in enumerate(samples):
        tid = sample["thread_id"]
        requested = max(0, sample["scheduled_us"] - sample["sleep_begin_s"] * 1e6)
        if not calls[tid] and requested > 0:
            raise ValueError(f"no native sleep captured for caller {index}")
        durations = defaultdict(int)
        for begin, length in calls[tid]:
            if length < 0:
                raise ValueError("negative native sleep duration")
            end = begin + length
            for state_begin, state_length, state in states[tid]:
                overlap = max(0, min(end, state_begin + state_length) - max(begin, state_begin))
                if overlap:
                    durations[state] += overlap
        native = sum(length for _, length in calls[tid])
        callers.append(dict(index=index, thread_id=tid, sleep_calls=len(calls[tid]),
            requested_sleep_us=requested,
            observed_sleep_us=(sample["submitted_s"] - sample["sleep_begin_s"]) * 1e6,
            arrival_lag_us=sample["submitted_s"] * 1e6 - sample["scheduled_us"],
            native_sleep_us=native / 1000,
            state_us={key: value / 1000 for key, value in durations.items()},
            unaccounted_us=(native - sum(durations.values())) / 1000,
            blocked_past_requested_us=max(0, durations["Blocked"] / 1000 - requested)))
    position = min(len(callers) - 1, int(len(callers) * .99))
    summary = {key + "_p99_us": sorted(values)[position] for key, values in {
        "arrival_lag": [caller["arrival_lag_us"] for caller in callers],
        "blocked_past_requested": [caller["blocked_past_requested_us"] for caller in callers],
        "runnable_or_preempted": [sum(caller["state_us"].get(state, 0)
            for state in ("Runnable", "Preempted")) for caller in callers],
    }.items()}
    summary["callers"] = len(callers)
    summary["max_abs_unaccounted_us"] = max(abs(caller["unaccounted_us"]) for caller in callers)
    return dict(pid=pid, summary=summary, callers=callers)


def analyze_queries(directory, report):
    pid, samples = capture(directory)
    if report["metadata"]["pid"] != pid:
        raise ValueError("query and native process IDs differ")
    tids = {sample["thread_id"] for sample in samples}
    calls = defaultdict(list)
    native_calls = defaultdict(list)
    table = Table(directory / "syscalls.xml", "syscall")
    for row in table.rows(pid):
        if (tid := table.tid(row)) in tids:
            start, duration = int(row["start"].text), int(row["duration"].text)
            if duration < 0 or not row["call"].text:
                raise ValueError("invalid native syscall interval")
            native_calls[tid].append((start, start + duration, row["call"].text))
            if row["call"].text == "BSC_getrusage":
                calls[tid].append((start, duration))
    bounds = []
    for sample in samples:
        if len(calls[sample["thread_id"]]) != 1:
            raise ValueError("expected one native clock anchor per caller")
        start, duration = calls[sample["thread_id"]][0]
        begin, end = sample["clock_sync_begin_ns"], sample["clock_sync_end_ns"]
        if duration < 0 or begin > end:
            raise ValueError("invalid clock anchor interval")
        bounds.append((begin - start, end - start - duration))
    lower, upper = max(b[0] for b in bounds), min(b[1] for b in bounds)
    if lower > upper:
        raise ValueError("inconsistent native/query clock anchors")
    offset = (lower + upper) // 2
    states = defaultdict(list)
    table = Table(directory / "states.xml", "thread-state")
    for row in table.rows(pid):
        if (tid := table.tid(row)) in tids:
            begin, duration = int(row["start"].text), int(row["duration"].text)
            if duration < 0 or not row["state"].text:
                raise ValueError("invalid native state interval")
            states[tid].append((begin, begin + duration, row["state"].text))
    for intervals in states.values():
        intervals.sort()
        if any(right[0] < left[1] for left, right in zip(intervals, intervals[1:])):
            raise ValueError("native state intervals overlap")
    shorts = report["short_queries"]
    if sorted(q["index"] for q in shorts) != list(range(len(samples))):
        raise ValueError("query callers differ from native samples")
    phases = {q["query_id"]: q["events"] for q in report["query_phases"]}
    spans = {
        "execution": ("query_create", "wait_return"),
        "output_wait": ("output_wait_begin", "output_wait_ready"),
        "output_handoff": ("output_wait_ready", "output_handoff"),
        "export_wait": ("output_export_begin", "output_export_locked"),
        "finish_to_wait": ("output_handoff", "wait_begin"),
        "post_done": ("query_done", "wait_begin"),
        "wait": ("wait_begin", "wait_ready"),
        "wait_return": ("wait_ready", "wait_return"),
    }
    callers = []
    for query in sorted(shorts, key=lambda q: q["index"]):
        tid = query["caller_thread_id"]
        sample = samples[query["index"]]
        if tid != sample["thread_id"]:
            raise ValueError("query caller thread differs from native sample")
        events = phases[query["query_id"]]
        windows = {}
        for name, (first, last) in spans.items():
            if first not in events or last not in events:
                continue
            begin, end = events[first] - offset, events[last] - offset
            # Worker completion can follow wait entry; this is not a post-done window.
            if name == "post_done" and end < begin:
                continue
            if end < begin:
                raise ValueError("query phase runs backwards")
            durations = defaultdict(int)
            for start, stop, state in states[tid]:
                overlap = max(0, min(end, stop) - max(begin, start))
                if overlap:
                    durations[state] += overlap
            syscalls = defaultdict(int)
            for start, stop, name_call in native_calls[tid]:
                overlap = max(0, min(end, stop) - max(begin, start))
                if overlap:
                    syscalls[name_call] += overlap
            windows[name] = dict(duration_us=(end - begin) / 1000,
                state_us={s: length / 1000 for s, length in durations.items()},
                syscall_us={call: length / 1000 for call, length in syscalls.items()},
                unaccounted_us=(end - begin - sum(durations.values())) / 1000)
        callers.append(dict(index=query["index"], query_id=query["query_id"], thread_id=tid,
            actual_us=(sample["completed_s"] - sample["submitted_s"]) * 1e6,
            done_on_caller=tid == query["query_done_thread_id"], phases=windows))
    p99 = sorted(callers, key=lambda c: c["actual_us"])[math.ceil(.99 * len(callers)) - 1]
    return dict(pid=pid, clock=dict(offset_lower_ns=lower, offset_upper_ns=upper,
        offset_ns=offset, anchor_count=len(bounds), classification_error_bound_us=2 * (upper - lower) / 1000),
        actual_p99_index=p99["index"], callers=callers)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="toc.xml, probe.json, syscalls.xml and states.xml")
    parser.add_argument("--queries", type=Path, help="validated task_trace.py report for the same native process")
    args = parser.parse_args()
    result = analyze_queries(args.directory, json.loads(args.queries.read_text())) if args.queries else analyze(args.directory)
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
