"""Validate query receipts and replay native requested-allocation captures."""
import argparse
from contextlib import nullcontext
import json
from pathlib import Path
from statistics import median
import sys
from tempfile import TemporaryDirectory

from accounting import analyze

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'scripts'))
from experiment import restore, validate_result


def report(directory, plan_path=None, capture=None, archives=None):
    plan = json.loads((plan_path or directory / 'recipe.json').read_text())
    captures = plan['heap']['captures']
    if capture is not None:
        captures = [spec for spec in captures if spec['name'] == capture]
        if len(captures) != 1:
            raise ValueError('unknown or duplicate capture name')
    if not captures:
        raise ValueError('no captures')
    rows = []
    for spec in captures:
        with (TemporaryDirectory(dir=directory, prefix='.heap-replay-')
              if archives else nullcontext(directory)) as staging:
            source = Path(staging).resolve()
            if archives:
                restore(source, [spec['name'] + suffix for suffix in
                                 ('.json', '.events', '.meta.json')],
                        archives / (spec['name'] + '.tar.zst'), source / '.unused-lock', False)
            receipt = json.loads((source / (spec['name'] + '.json')).read_text())
            case = {'expect': spec['expect']}
            if 'shorts' in spec:
                case['shorts'] = spec['shorts']
            result = validate_result(receipt | {'variant': spec['variant']},
                                     case, spec.get('metrics', {}))
            allocation = analyze(source / spec['name'])
        phases = {phase['label']: phase for phase in allocation['snapshots']}
        boundaries = ['begin', 'queries-complete', 'validated-held', 'released-results']
        positions = [phases[label]['event'] for label in boundaries]
        if positions != sorted(positions) or allocation['peak_event'] >= positions[1]:
            raise ValueError('invalid query/validation/release boundaries')
        held, released = phases['validated-held'], phases['released-results']
        row = {key: value for key, value in spec.items() if key not in ('expect', 'metrics')}
        row.update(
            peak_lower=allocation['peak_bytes_lower'],
            peak_upper=allocation['peak_bytes_upper'],
            held_lower=held['live_bytes_lower'], held_upper=held['live_bytes_upper'],
            released_lower=released['live_bytes_lower'], released_upper=released['live_bytes_upper'],
            events=allocation['event_count'], ambiguities=allocation['ambiguous_allocations'],
            max_ambiguity_width=allocation['max_ambiguity_width'],
            engine_working_bytes=result.get('working_bytes'),
            engine_held_bytes=result.get('held_bytes'),
            engine_metadata_bytes=result.get('metadata_bytes'))
        rows.append(row)
    comparisons = []
    for candidate in ([] if capture is not None else plan['heap'].get('candidates', [])):
        for control in plan['heap']['controls']:
            for series in sorted({row['series'] for row in rows}):
                def by_block(variant):
                    selected = [row for row in rows if row['series'] == series and row['variant'] == variant]
                    result = {row['block']: row for row in selected}
                    if len(result) != len(selected):
                        raise ValueError('duplicate memory pair')
                    return result
                candidates, controls = by_block(candidate), by_block(control)
                if not candidates or candidates.keys() != controls.keys():
                    raise ValueError('missing memory pair')
                ratios = [controls[block]['peak_lower'] / candidates[block]['peak_upper']
                          for block in sorted(candidates)]
                comparisons.append(dict(series=series, candidate=candidate, control=control,
                    pairs=len(ratios), median_reduction=median(ratios),
                    pairs_at_least_2x=sum(value >= 2 for value in ratios), reductions=ratios))
    return {'scope': allocation['scope'], 'processes': len(rows),
            'captures': rows, 'comparisons': comparisons}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    parser.add_argument('--plan', type=Path)
    parser.add_argument('--capture', help='Validate one capture without requiring later pairs')
    parser.add_argument('--archives', type=Path,
                        help='Replay one verified capture capsule at a time')
    args = parser.parse_args()
    print(json.dumps(report(args.directory, args.plan, args.capture, args.archives), indent=2))
