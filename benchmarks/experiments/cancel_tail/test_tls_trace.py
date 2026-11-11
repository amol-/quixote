from tls_trace import summarize_cohort


def test_overlapping_callbacks_are_counted_once_and_clipped_to_the_tail():
    samples = [dict(index=0, issue_ns=1000, observed_ns=2000,
                    request_return_ns=1500, released_ns=10000),
               dict(index=1, issue_ns=1000, observed_ns=3000,
                    request_return_ns=1500, released_ns=10000)]
    events = [dict(begin_ns=1000, end_ns=4000, cpu_ns=1000),
              dict(begin_ns=3500, end_ns=7000, cpu_ns=2000),
              dict(begin_ns=9000, end_ns=10000, cpu_ns=500),
              dict(begin_ns=11000, end_ns=12000, cpu_ns=500)]
    result = summarize_cohort(samples, events)
    assert result["callbacks"] == 3
    assert result["tail_us"] == 7
    assert result["tls_overlap_us"] == 5
    assert result["tls_cpu_us"] == 3.5


def test_request_return_is_separated_from_later_tls_cleanup():
    samples = [dict(index=0, issue_ns=1000, observed_ns=2000,
                    request_return_ns=5000, released_ns=9000)]
    events = [dict(begin_ns=1000, end_ns=7000, cpu_ns=2000)]
    result = summarize_cohort(samples, events)
    assert result["tail_us"] == 7
    assert result["request_tail_us"] == 3
    assert result["post_request_tail_us"] == 4
    assert result["tls_overlap_us"] == 2
