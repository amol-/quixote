"""Inspect observed short-query arrivals without changing acceptance metrics.

Inflight counts caller intervals, not executing workers. Tail components belong
to the actual-latency p99 sample; separate marginal p99 values need not add up.
"""

import argparse
import json
import math
from pathlib import Path
import sys


def sample_summary(samples, period_us):
    if not samples or type(period_us) is not int or period_us <= 0:
        raise ValueError('need short samples and a positive integer period')
    rows, events, arrivals = [], [], []
    first = samples[0]['scheduled_us']
    for index, sample in enumerate(samples):
        scheduled = sample['scheduled_us']
        submitted, completed = sample['submitted_s'], sample['completed_s']
        if (scheduled != first + index * period_us or
                not all(map(math.isfinite, (scheduled, submitted, completed))) or
                not completed >= submitted >= scheduled / 1e6):
            raise ValueError('invalid short-query timeline')
        # The probe prints integer-nanosecond steady-clock durations as seconds.
        begin, end = round(submitted * 1e9), round(completed * 1e9)
        arrivals.append(begin)
        if end > begin:
            events.extend(((begin, 1), (end, -1)))
        rows.append(dict(index=index, actual_latency_us=(end - begin) / 1000,
                         arrival_lag_us=(begin - scheduled * 1000) / 1000,
                         scheduled_latency_us=(end - scheduled * 1000) / 1000))
    position = math.ceil(.99 * len(rows)) - 1
    tail = sorted(rows, key=lambda row: row['actual_latency_us'])[position]
    active = max_inflight = 0
    # End before start at a tie: [begin, end) does not overlap its successor.
    for _, delta in sorted(events):
        active += delta
        max_inflight = max(max_inflight, active)
    arrivals.sort()
    left = max_arrivals = 0
    for right, now in enumerate(arrivals):
        while now - arrivals[left] >= period_us * 1000:
            left += 1
        max_arrivals = max(max_arrivals, right - left + 1)
    return dict(count=len(rows), nominal_period_us=period_us,
                actual_p99_us=tail['actual_latency_us'],
                scheduled_p99_us=sorted(row['scheduled_latency_us'] for row in rows)[position],
                arrival_p99_us=sorted(row['arrival_lag_us'] for row in rows)[position],
                max_inflight=max_inflight, max_arrivals_in_period=max_arrivals,
                tail_sample=tail)


def analyze_matrix(runs):
    # Reuse the owner of command, result, image and complete-matrix validation.
    sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'scripts'))
    import experiment

    plan = json.loads((runs / 'plan.json').read_text())['recipe']
    validated = experiment.summarize(plan, runs, all_variants=True)
    cases = {case['name']: case for case in plan['measure']['cases'] if 'shorts' in case}
    rows = []
    for item in experiment.measurement_order(plan['measure']):
        if item['case'] not in cases:
            continue
        name = f"{item['block']}-{item['case']}-{item['variant']}.json"
        receipt = json.loads((runs / name).read_text())
        samples = json.loads(receipt['stdout'])['short_samples']
        rows.append(item | dict(image_sha256=receipt['image_sha256']) |
                    sample_summary(samples, cases[item['case']]['shorts']['period_us']))
    if not rows:
        raise ValueError('matrix has no short-query cases')
    return dict(processes=validated['processes'], observations=rows,
                scope='Arrival and tail-sample diagnostics; no acceptance decision or causal attribution.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('runs', type=Path)
    print(json.dumps(analyze_matrix(parser.parse_args().runs), indent=2, allow_nan=False))
