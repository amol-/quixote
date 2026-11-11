#!/usr/bin/env -S uv run --no-sync python
"""Count positional reads from strace -ff -v -qqq -s 0 -e signal=none -P FILE."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re


READ = re.compile(r'pread64\(-?\d+, [^,]+, (\d+), (-?\d+)\)\s+= (-?\d+)'
                  r'(?: ([A-Z][A-Z0-9_]*) \(.*\))?\n')
AVAILABLE = re.compile(r'preadv2\(-?\d+, \[\{iov_base=[^,]+, iov_len=(\d+)\}\], 1, '
                       r'(-?\d+), RWF_NOWAIT\)\s+= (-?\d+)'
                       r'(?: ([A-Z][A-Z0-9_]*) \(.*\))?\n')


def report_reads(prefix, requests=None):
    report = dict(calls=0, requested_bytes=0, returned_bytes=0, short_reads=0,
                  errors=Counter(), request_sizes=Counter(), syscalls=Counter(), threads={})
    ranges = set()
    replay = [] if requests is not None else None
    for path in sorted(prefix.parent.glob(prefix.name + ".*")):
        tid = path.name[len(prefix.name) + 1:]
        if not tid.isdecimal():
            continue
        thread = dict(calls=0, requested_bytes=0, returned_bytes=0)
        report["threads"][tid] = thread
        with path.open() as source:
            for number, line in enumerate(source, 1):
                match = READ.fullmatch(line) or AVAILABLE.fullmatch(line)
                if not match:
                    raise ValueError(f"invalid read record: {path}:{number}")
                requested, offset, returned = map(int, match.group(1, 2, 3))
                error = match[4]
                if ((returned < 0 and (returned != -1 or not error)) or
                        (returned >= 0 and (error or returned > requested or offset < 0))):
                    raise ValueError(f"invalid read record: {path}:{number}")
                for counts in (report, thread):
                    counts["calls"] += 1
                    counts["requested_bytes"] += requested
                    counts["returned_bytes"] += max(0, returned)
                report["request_sizes"][requested] += 1
                report["syscalls"]["preadv2" if match.re is AVAILABLE else "pread64"] += 1
                if error:
                    report["errors"][error] += 1
                else:
                    report["short_reads"] += returned < requested
                    if returned:
                        ranges.add((offset, offset + returned))
                    if replay is not None:
                        replay.append((offset, requested))
    if not report["calls"]:
        raise ValueError("no read calls in capture")
    unique, end = 0, 0
    for begin, stop in sorted(ranges):
        unique += max(0, stop - max(begin, end))
        end = max(end, stop)
    report["unique_returned_bytes"] = unique
    if requests is not None:
        if report["errors"] or report["short_reads"]:
            raise ValueError("request replay requires successful complete reads")
        # Keep duplicates and order within each thread file; no cross-thread order is known.
        with requests.open("x") as output:
            for offset, requested in replay:
                output.write(f"{offset}\t{requested}\n")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("prefix", type=Path, help="strace output prefix for one file")
    parser.add_argument("--requests", type=Path,
                        help="write offset/length pairs for replay, grouped by thread")
    args = parser.parse_args()
    try:
        report = report_reads(args.prefix, args.requests)
    except (ValueError, OSError) as error:
        parser.error(str(error))
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
