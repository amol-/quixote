#!/usr/bin/env -S uv run --no-sync python
"""Summarize worker CPU placement from a recorded pidstat -t -u -o JSON run."""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import statistics


def report_placement(record, topology, workers):
    if workers <= 0:
        raise ValueError("workers must be positive")
    if record.get("returncode") != 0 or record.get("error"):
        raise ValueError("pidstat command failed")
    hosts = json.loads(record["stdout"])["sysstat"]["hosts"]
    if len(hosts) != 1:
        raise ValueError("one host is required")
    intervals = hosts[0]["statistics"]
    threads = defaultdict(list)
    for interval in intervals:
        for row in interval.get("task-cpu-load", []):
            if not row["TID"]:
                continue  # The process aggregate includes these same workers.
            cpu = row["cpu_nr"]
            if str(cpu) not in topology:
                raise ValueError(f"no L3 topology for CPU {cpu}")
            threads[row["TID"]].append(row)
    if len(threads) < workers:
        raise ValueError("fewer observed threads than requested workers")
    busiest = sorted(threads, key=lambda tid: sum(r["cpu"] for r in threads[tid]),
                     reverse=True)[:workers]
    summary = []
    for tid in busiest:
        rows = threads[tid]
        cpus = [r["cpu_nr"] for r in rows]
        groups = [topology[str(cpu)] for cpu in cpus]
        summary.append(dict(
            tid=tid, samples=len(rows),
            mean_cpu_percent=statistics.mean(r["cpu"] for r in rows),
            mean_system_percent=statistics.mean(r["system"] for r in rows),
            cpus=sorted(set(cpus)), l3_groups=sorted(set(groups)),
            sampled_last_cpu_changes=sum(a != b for a, b in zip(cpus, cpus[1:])),
            sampled_last_l3_changes=sum(a != b for a, b in zip(groups, groups[1:]))))
    return dict(intervals=len(intervals), threads=summary,
                scope="Last-CPU samples; transition counts omit moves between samples.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("receipt", type=Path, help="Shared runner's pidstat receipt")
    parser.add_argument("--topology", type=Path, required=True,
                        help="JSON mapping CPU numbers to L3-sharing groups")
    parser.add_argument("--workers", type=int, required=True)
    args = parser.parse_args()
    try:
        report = report_placement(json.loads(args.receipt.read_text()),
                                  json.loads(args.topology.read_text()), args.workers)
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.error(str(error))
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
