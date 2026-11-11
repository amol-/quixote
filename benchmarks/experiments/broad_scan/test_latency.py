import pytest

from latency import sample_summary


def sample(scheduled, submitted, completed):
    return dict(scheduled_us=scheduled, submitted_s=submitted / 1e6,
                completed_s=completed / 1e6)


def test_p99_uses_the_same_actual_latency_sample_for_all_components():
    samples = [sample(i * 10000, i * 10000 + 3, i * 10000 + 13)
               for i in range(128)]
    samples[4] = sample(40000, 40003, 40113)
    samples[112] = sample(1120000, 1120007, 1120067)
    result = sample_summary(samples, 10000)
    assert result['tail_sample'] == dict(index=112, actual_latency_us=60, arrival_lag_us=7,
                                       scheduled_latency_us=67)
    assert result['actual_p99_us'] == 60
    assert result['max_inflight'] == 1


def test_out_of_order_arrivals_can_overlap_and_cluster():
    result = sample_summary([sample(0, 2500, 3500), sample(1000, 2400, 3600),
                             sample(2000, 2600, 4000), sample(3000, 3000, 4000)], 1000)
    assert result['max_inflight'] == 4
    assert result['max_arrivals_in_period'] == 4
    assert result['tail_sample'] == dict(index=2, actual_latency_us=1400, arrival_lag_us=600,
                                       scheduled_latency_us=2000)


def test_half_open_intervals_do_not_overlap_at_their_boundary():
    result = sample_summary([sample(0, 0, 1000), sample(1000, 1000, 2000),
                             sample(2000, 2000, 3000)], 1000)
    assert result['max_inflight'] == 1
    assert result['max_arrivals_in_period'] == 1
    assert result['arrival_p99_us'] == 0


def test_zero_length_calls_do_not_count_as_inflight():
    result = sample_summary([sample(0, 1, 1), sample(1000, 1001, 1001)], 1000)
    assert result['max_inflight'] == 0
    assert result['actual_p99_us'] == 0


@pytest.mark.parametrize('samples,period', [([], 1000), ([sample(0, 0, 1)], 0),
    ([sample(0, 1, 0)], 1000), ([sample(0, float('nan'), 1)], 1000),
    ([sample(10, 9, 11)], 1000), ([sample(0, 0, 1), sample(2000, 2000, 2001)], 1000)])
def test_invalid_observations_fail(samples, period):
    with pytest.raises(ValueError):
        sample_summary(samples, period)
