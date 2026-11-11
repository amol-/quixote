"""Relate recorded oneTBB TLS callbacks to real cancellation cohorts."""
import csv
import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
import cancellation


def summarize_cohort(samples, events):
    issue = min(s["issue_ns"] for s in samples)
    observed = max(s["observed_ns"] for s in samples)
    returned = max(s["request_return_ns"] for s in samples)
    released = max(s["released_ns"] for s in samples)
    matched = [e for e in events if issue <= e["begin_ns"] < e["end_ns"] <= released]
    start = max(observed, returned)
    spans = sorted((max(start, e["begin_ns"]), e["end_ns"])
                   for e in matched if e["end_ns"] > start)
    union, right = 0, start
    for begin, end in spans:
        union += max(0, end - max(begin, right))
        right = max(right, end)
    return dict(first_index=min(s["index"] for s in samples), callbacks=len(matched),
                tail_us=(released - observed) / 1000,
                request_tail_us=max(0, returned - observed) / 1000,
                post_request_tail_us=(released - start) / 1000,
                tls_overlap_us=union / 1000,
                tls_cpu_us=sum(e["cpu_ns"] for e in matched) / 1000,
                tls_max_wall_us=max((e["end_ns"] - e["begin_ns"] for e in matched), default=0) / 1000)


def summarize(directory):
    reports = []
    for path in sorted(directory.glob("*.csv")):
        receipt = path.with_suffix(".json")
        if not receipt.is_file():
            continue
        record = json.loads(receipt.read_text())
        if record["returncode"] or record["stderr"]:
            raise ValueError(f"failed capture: {receipt}")
        result = json.loads(record["stdout"])
        cancellation.validate(result)
        with path.open() as source:
            events = [{key: int(value, 16 if key == "dtor_offset" else 10)
                       for key, value in row.items()} for row in csv.DictReader(source)]
        if any(not (e["tid"] > 0 and 0 < e["begin_ns"] < e["end_ns"] and
                    e["cpu_ns"] > 0 and e["dtor_offset"] > 0) for e in events):
            raise ValueError(f"invalid TLS callback: {path}")
        groups = {}
        for sample in result["cancel_samples"]:
            groups.setdefault(sample["request_begin_ns"], []).append(sample)
        cohorts = [summarize_cohort(group, events) for group in groups.values()]
        fields = ("tail_us", "request_tail_us", "post_request_tail_us", "tls_overlap_us",
                  "tls_cpu_us", "tls_max_wall_us")
        reports.append(dict(record=path.stem, events=len(events), cohorts=cohorts,
            callback_offsets=sorted({hex(e["dtor_offset"]) for e in events}),
            callback_counts={str(count): sum(c["callbacks"] == count for c in cohorts)
                             for count in sorted({c["callbacks"] for c in cohorts})},
            summaries={key: cancellation.distribution([c[key] for c in cohorts]) for key in fields},
            source_hashes={p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in (path, receipt)}))
    if not reports:
        raise ValueError("no cancellation captures with TLS recordings")
    return dict(scope="Instrumented TLS diagnostics; not acceptance timings.",
                capture_directory=str(directory), reports=reports)


if __name__ == "__main__":
    print(json.dumps(summarize(Path(sys.argv[1])), indent=2))
