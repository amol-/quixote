"""Summarize complete isolated paired runs and optional read/CPU traces."""
import argparse
from collections import defaultdict
import json
from pathlib import Path
from statistics import median


def union(intervals):
    merged = []
    for start, end in sorted(intervals):
        if merged and start <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], end)
        else:
            merged.append([start, end])
    return merged


def trace_summary(path):
    events = json.loads(path.read_text())['traceEvents']
    spans = {name: [(e['ts'], e['ts'] + e['dur']) for e in events if e['name'] == name]
             for name in ('cpu', 'read')}
    cpu, read = union(spans['cpu']), union(spans['read'])
    overlap = sum(max(0, min(b, d) - max(a, c)) for a, b in cpu for c, d in read)
    read_us = sum(b - a for a, b in read)
    return dict(path=str(path), cpu_wall_us=sum(b - a for a, b in cpu),
                read_wall_us=read_us, read_cpu_overlap_us=overlap,
                read_overlap_fraction=overlap / read_us if read_us else None,
                read_calls=len(spans['read']),
                read_bytes=sum(e['args']['bytes'] for e in events if e['name'] == 'read'),
                cpu_task_us=sum(b - a for a, b in spans['cpu']))


def summarize(path):
    cells = defaultdict(dict)
    for file in path.glob('main-*.json'):
        record = json.loads(file.read_text())
        assert record['returncode'] == 0, file
        s = json.loads(record['stdout'])
        cpu = s['cpu_s'] if 'cpu_s' in s else s['user_cpu_s'] + s['system_cpu_s']
        key = record['shape'], record['series'], record['variant']
        block = record['block']
        assert block not in cells[key]
        cells[key][block] = dict(wall=s['elapsed_s'] / s['iterations'], cpu=cpu / s['iterations'])
    expected = {(shape, series, variant) for series in range(2)
                for shape, variants in [('memory', ('quixote', 'tbb', 'acero')),
                    ('parquet', ('quixote', 'tbb', 'stock', 'same-split', 'page'))]
                for variant in variants}
    assert cells.keys() == expected, 'incomplete matrix'
    assert all(sorted(blocks) == list(range(7)) for blocks in cells.values())
    result = dict(cells=[], pairs=[])
    for (shape, series, variant), blocks in sorted(cells.items()):
        result['cells'].append(dict(shape=shape, series=series, variant=variant,
            wall_ms=1000 * median(x['wall'] for x in blocks.values()),
            cpu_ms=1000 * median(x['cpu'] for x in blocks.values())))
        if variant == 'quixote':
            continue
        native = cells[shape, series, 'quixote']
        # Throughput >1 and CPU ratio <1 favor the plain Quixote pool.
        throughput = [blocks[b]['wall'] / native[b]['wall'] for b in range(7)]
        cpu = [native[b]['cpu'] / blocks[b]['cpu'] for b in range(7)]
        result['pairs'].append(dict(shape=shape, series=series, control=variant,
            throughput_median=median(throughput), throughput_range=[min(throughput), max(throughput)],
            throughput_favorable=sum(x > 1 for x in throughput),
            cpu_ratio_median=median(cpu), cpu_ratio_range=[min(cpu), max(cpu)]))
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('runs', type=Path)
    parser.add_argument('--trace', type=Path, action='append', default=[])
    args = parser.parse_args()
    result = summarize(args.runs)
    result['traces'] = [trace_summary(path) for path in args.trace]
    print(json.dumps(result, indent=2))
