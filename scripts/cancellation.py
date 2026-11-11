"""Validate query-cancellation receipts and summarize caller-visible intervals."""
import math
from statistics import median


TIMES = ('issue_ns', 'scheduled_ns', 'request_begin_ns', 'request_return_ns',
         'observed_ns', 'released_ns')


def validate(result):
    samples = result['cancel_samples']
    count = result.get('attempted_queries')
    if type(count) is not int or count <= 0 or not isinstance(samples, list) or len(samples) != count:
        raise ValueError('invalid cancellation sample count')
    for index, sample in enumerate(samples):
        if not isinstance(sample, dict) or type(sample.get('index')) is not int or sample['index'] != index:
            raise ValueError('invalid cancellation sample index')
        if sample.get('outcome') not in ('cancelled', 'completed'):
            raise ValueError('invalid cancellation outcome')
        if any(type(sample.get(key)) is not int or sample[key] <= 0 for key in TIMES):
            raise ValueError('invalid cancellation timestamp')
        if not (sample['issue_ns'] <= sample['observed_ns'] <= sample['released_ns'] and
                sample['issue_ns'] <= sample['request_begin_ns'] <= sample['request_return_ns'] and
                sample['scheduled_ns'] <= sample['request_begin_ns'] and
                sample['released_ns'] >= sample['request_return_ns']):
            raise ValueError('invalid cancellation timestamp order')
        if sample['outcome'] == 'cancelled' and sample['observed_ns'] < sample['request_begin_ns']:
            raise ValueError('cancellation observed before its request')
    for outcome in ('cancelled', 'completed'):
        actual = sum(sample['outcome'] == outcome for sample in samples)
        if type(result.get(outcome + '_queries')) is not int or result[outcome + '_queries'] != actual:
            raise ValueError('cancellation outcome counts differ')
    return samples


def intervals(sample):
    begin = sample['request_begin_ns']
    return dict(request_us=(sample['request_return_ns'] - begin) / 1000,
                observed_us=max(0, sample['observed_ns'] - begin) / 1000,
                released_us=(sample['released_ns'] - begin) / 1000,
                request_lag_us=(begin - sample['scheduled_ns']) / 1000)


def distribution(values):
    values = sorted(values)
    if not values:
        return dict(count=0)
    return dict(count=len(values), median=median(values),
                p99=values[math.ceil(.99 * len(values)) - 1], max=values[-1])


def summarize(samples):
    cohorts = {}
    for sample in samples:
        cohorts.setdefault(sample['request_begin_ns'], []).append(sample)
    # Measure the remaining join/cleanup interval after every caller completes.
    tails = [(max(s['released_ns'] for s in group) -
              max(s['observed_ns'] for s in group)) / 1000
             for group in cohorts.values()]
    groups = {outcome: [intervals(s) for s in samples if s['outcome'] == outcome]
              for outcome in ('cancelled', 'completed')}
    return {'cohort_tail_us': distribution(tails),
            **{outcome: len(group) for outcome, group in groups.items()},
            **{outcome + '_us': {key: distribution([row[key] for row in group])
                                for key in ('request_us', 'observed_us', 'released_us', 'request_lag_us')}
               for outcome, group in groups.items()}}
