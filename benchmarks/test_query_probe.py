"""Literal checks for the timed workload and its retained, ordered output."""
import json
import tempfile
from pathlib import Path
import subprocess
import sys

probe, fixture = sys.argv[1:]
# A fresh copy is prepared after validation and removed after the measured query.
# The fixture has an unaligned tail: padding without truncation breaks its footer.
original = Path(fixture).read_bytes()
with tempfile.TemporaryDirectory() as directory:
    copy = Path(directory) / 'unwarmed.parquet'
    command = [probe, '--input=parquet', f'--path={fixture}', '--mode=project',
               '--iterations=1', '--cpu=1', '--io=1', f'--cold-copy={copy}']
    for engine in ('quixote', 'tbb'):
        run = subprocess.run([*command, f'--engine={engine}'],
                             capture_output=True, text=True, timeout=30)
        assert run.returncode == 0, run.stderr
        result = json.loads(run.stdout)
        assert result['result_values'] == [11, 43], result
        assert result['input_cache'] == 'fresh-uncached-copy', result
        assert result['input_file_bytes'] == len(original), result
        assert result['storage_read_bytes'] >= 0, result
        assert not copy.exists(), 'cold query left its copy behind'
    for arguments in (['--input=memory'], ['--iterations=2'], ['--clients=2'],
                      ['--cancel-after-us=0'], ['--cold-copy=']):
        run = subprocess.run([*command, *arguments], capture_output=True, text=True, timeout=15)
        assert run.returncode == 1 and not run.stdout, run
        assert not copy.exists(), 'rejected configuration created a copy'
    copy.write_bytes(b'keep existing data')
    run = subprocess.run(command, capture_output=True, text=True, timeout=15)
    assert run.returncode == 1 and not run.stdout, run
    assert copy.read_bytes() == b'keep existing data'
    run = subprocess.run([*command, f'--cold-copy={Path(directory) / "missing" / "file"}'],
                         capture_output=True, text=True, timeout=15)
    assert run.returncode == 1 and not run.stdout, run
assert Path(fixture).read_bytes() == original, 'cold query modified its source'
run = subprocess.run([probe, '--input=parquet', f'--path={fixture}', '--iterations=1'],
                     capture_output=True, text=True, timeout=15)
assert run.returncode == 0, run.stderr
warm = json.loads(run.stdout)
assert warm['input_cache'] == 'warm' and isinstance(warm['storage_read_bytes'], int), warm
assert warm['input_file_bytes'] == len(original), warm
# Streams left at output backpressure must coexist with completed collections,
# then yield their literal data and EOF without retaining working reservations.
for engine in ('quixote', 'tbb'):
    run = subprocess.run([probe, f'--engine={engine}', '--rows=8', '--mode=sum',
                          '--iterations=3', '--parked-queries=4', '--query-mib=8',
                          '--cpu=1', '--io=1', '--contexts=1'],
                         capture_output=True, text=True, timeout=15)
    assert run.returncode == 0, run.stderr
    r = json.loads(run.stdout)
    assert r['result_sum'] == 92 and r['completed_queries'] == 3, r
    assert r['parked_queries'] == r['parked_verified'] == 4, r
    assert r['parked_reserved_bytes'] > 0 and r['parked_metadata_bytes'] > 0, r
    assert r['working_bytes'] == r['active_reserved_bytes'] == 0, r
# The Acero control must cancel registered plans, retain completion races, and
# release sink ownership before retrying on the same dedicated executor.
for rows, mode, null_every, clients, delay in ((8, 'project', 0, 2, 100000),
                                             (4194304, 'project', 4, 4, 0),
                                             (4194304, 'sum', 0, 1, 0)):
    run = subprocess.run([probe, '--engine=acero', f'--rows={rows}', f'--mode={mode}',
                          f'--null-every={null_every}', f'--clients={clients}',
                          f'--cancel-after-us={delay}', '--iterations=2', '--cpu=1'],
                         capture_output=True, text=True, timeout=30)
    assert run.returncode == 0, run.stderr
    r = json.loads(run.stdout)
    assert r['attempted_queries'] == 2 * clients, r
    assert r['cancelled_queries'] + r['completed_queries'] == 2 * clients, r
    assert r['unrelated_verified'] == 2 and r['plan_reuse_verified'] == 1, r
    assert r['session_reuse_verified'] == 0 and r['arrow_pool_bytes'] == 0, r
    assert r['working_bytes'] is None and r.get('held_bytes') is None, r
    assert r['query_mib'] == r['runtime_mib'] == r['contexts'] == r['io_threads'] == 0, r
    assert len(r['executor_settlements']) == 2, r
    for settlement in r['executor_settlements']:
        assert 0 < settlement['begin_ns'] <= settlement['finished_ns'], r
        assert settlement['pending_before'] >= 0 and settlement['pending_after'] == 0, r
    assert all(0 < s['issue_ns'] <= s['observed_ns'] <= s['released_ns'] and
               s['issue_ns'] <= s['request_begin_ns'] <= s['request_return_ns'] and
               0 < s['scheduled_ns'] <= s['request_begin_ns'] and
               (s['outcome'] == 'completed' or s['observed_ns'] >= s['request_begin_ns'])
               for s in r['cancel_samples']), r
    if delay:
        assert r['completed_queries'] == 2 * clients, r
    else:
        assert r['cancelled_queries'] > 0, r
# Cancellation can race with completion; every attempted collection must settle.
for engine in ('quixote', 'tbb'):
    for arguments, attempted, trials in ((['--input=parquet', f'--path={fixture}',
                                          '--mode=sum', '--iterations=1', '--clients=2'], 2, 1),
                                         (['--rows=4194304', '--mode=project',
                                           '--iterations=3'], 3, 3)):
        run = subprocess.run([probe, f'--engine={engine}', '--cancel-after-us=0',
                              '--cpu=1', '--io=1', '--contexts=1', *arguments],
                             capture_output=True, text=True, timeout=30)
        assert run.returncode == 0, run.stderr
        r = json.loads(run.stdout)
        assert r['attempted_queries'] == attempted, r
        assert r['cancelled_queries'] + r['completed_queries'] == attempted, r
        assert r['unrelated_verified'] == trials and r['session_reuse_verified'] == 1, r
        assert r['working_bytes'] == r['active_reserved_bytes'] == r['held_bytes'] == 0, r
        assert r['query_prepared'] is True and r['cancel_after_us'] == 0, r
        samples = r['cancel_samples']
        assert [s['index'] for s in samples] == list(range(attempted)), r
        assert all(s['outcome'] in ('cancelled', 'completed') and
                   0 < s['issue_ns'] <= s['observed_ns'] <= s['released_ns'] and
                   s['issue_ns'] <= s['request_begin_ns'] <= s['request_return_ns'] and
                   0 < s['scheduled_ns'] <= s['request_begin_ns'] and
                   (s['outcome'] == 'completed' or s['observed_ns'] >= s['request_begin_ns'])
                   for s in samples), r
        if trials == 3:
            assert r['cancelled_queries'] > 0, r
for arguments in (['--cancel-after-us=-1'], ['--cancel-after-us=1000001'],
                  ['--cancel-after-us=0', '--short-queries=1']):
    run = subprocess.run([probe, '--rows=8', '--iterations=1', *arguments],
                         capture_output=True, text=True, timeout=15)
    assert run.returncode == 1 and not run.stdout, run

# The runtime limit must reach admission, not merely appear in the report.
for engine in ('quixote', 'tbb'):
    command = [probe, f'--engine={engine}', '--mode=sum', '--rows=4096',
               '--iterations=1', '--cpu=1', '--io=1', '--contexts=1', '--query-mib=8']
    run = subprocess.run([*command, '--runtime-mib=16'],
                         capture_output=True, text=True, timeout=15)
    assert run.returncode == 0, run.stderr
    result = json.loads(run.stdout)
    assert (result['result_rows'], result['result_nulls'], result['result_sum']) == (1, 0, 1571840)
    assert result['runtime_mib'] == 16 and result['working_bytes'] == 0, result
    run = subprocess.run([*command, '--runtime-mib=1'],
                         capture_output=True, text=True, timeout=15)
    assert run.returncode == 1 and not run.stdout, run
    assert 'query budget exceeds runtime admission limit' in run.stderr, run.stderr
for engine in ('quixote', 'tbb', 'acero'):
    run = subprocess.run([probe, f'--engine={engine}', '--rows=8', '--iterations=1'],
                         capture_output=True, text=True, timeout=15)
    assert run.returncode == 0, run.stderr
    assert json.loads(run.stdout)['runtime_mib'] == (0 if engine == 'acero' else 1024)
for invalid in ('--runtime-mib=0', '--runtime-mib=-1', '--runtime-mib=1025'):
    run = subprocess.run([probe, '--rows=8', '--iterations=1', invalid],
                         capture_output=True, text=True, timeout=15)
    assert run.returncode == 1 and not run.stdout, run
run = subprocess.run([probe, '--engine=acero', '--runtime-mib=16', '--rows=8', '--iterations=1'],
                     capture_output=True, text=True, timeout=15)
assert run.returncode == 1 and not run.stdout, run

for engine in ('quixote', 'tbb', 'acero'):
    for mode in ('project', 'sum'):
        for null_every, rows, expected, nulls in ((0, 8, 92, 0), (4, 6, 46, 2)):
            command = [probe, f'--engine={engine}', f'--mode={mode}', '--rows=8',
                       f'--null-every={null_every}', '--iterations=2', '--cpu=1', '--contexts=3']
            run = subprocess.run(command, capture_output=True, text=True)
            assert run.returncode == 0, run.stderr
            result = json.loads(run.stdout)
            assert result['result_rows'] == (rows if mode == 'project' else 1), result
            assert result['result_sum'] == expected, result
            assert result['result_nulls'] == (nulls if mode == 'project' else 0), result
            assert result['elapsed_s'] > 0 and result['cpu_s'] > 0, result
# This checked-in fixture is independently written with PyArrow: x=[1,null,600,3],
# y=[10,20,30,40]. Both projected values are required in file order.
for engine in ('quixote', 'tbb'):
    run = subprocess.run([probe, f'--engine={engine}', '--input=parquet',
                          f'--path={fixture}', '--mode=project', '--iterations=2'],
                         capture_output=True, text=True, check=True)
    result = json.loads(run.stdout)
    assert result['result_rows'] == 2 and result['result_sum'] == 54, result
    assert result['result_values'] == [11, 43], result
bad = subprocess.run([probe, '--iterations=0'], capture_output=True, text=True)
assert bad.returncode != 0 and not bad.stdout
for engine in ('quixote', 'tbb', 'acero'):
    for mode in ('project', 'sum'):
        run = subprocess.run([probe, f'--engine={engine}', f'--mode={mode}',
                              '--rows=1030', '--iterations=2', '--cpu=2', '--contexts=3'],
                             capture_output=True, text=True, check=True)
        result = json.loads(run.stdout)
        assert result['result_sum'] == 393011
        assert result['result_rows'] == (518 if mode == 'project' else 1)
    for rows, null_every, expected_rows, expected_sum in ((40000, 0, 20032, 15331552), (0, 0, 0, 0), (8, 1, 0, 0)):
        run = subprocess.run([probe, f'--engine={engine}', '--mode=project',
                              f'--rows={rows}', f'--null-every={null_every}',
                              '--iterations=2', '--cpu=2', '--contexts=3'],
                             capture_output=True, text=True, check=True)
        result = json.loads(run.stdout)
        assert (result['result_rows'], result['result_sum']) == (expected_rows, expected_sum)
    # Non-periodic validity makes reordering full 32K morsels observable.
    run = subprocess.run([probe, f'--engine={engine}', '--mode=project',
                          '--rows=65536', '--null-every=17', '--iterations=2',
                          '--cpu=2', '--contexts=3'], capture_output=True, text=True, check=True)
    result = json.loads(run.stdout)
    assert (result['result_rows'], result['result_nulls'], result['result_sum']) == (30840, 1928, 22190320)
    for rows, null_every in ((0, 0), (8, 1)):
        run = subprocess.run([probe, f'--engine={engine}', '--mode=sum',
                              f'--rows={rows}', f'--null-every={null_every}', '--iterations=2'],
                             capture_output=True, text=True, check=True)
        result = json.loads(run.stdout)
        assert result['result_rows'] == result['result_nulls'] == 1 and result['result_values'] == [None]
with tempfile.TemporaryDirectory() as directory:
    trace = Path(directory) / 'trace.json'
    run = subprocess.run([probe, '--input=parquet', f'--path={fixture}',
                          '--mode=project', '--iterations=2', '--cpu=1', '--io=1',
                          f'--trace={trace}'], capture_output=True, text=True)
    assert run.returncode == 0, run.stderr
    events = json.loads(trace.read_text())['traceEvents']
    cpu = {e['tid'] for e in events if e['name'] == 'cpu'}
    io = {e['tid'] for e in events if e['name'] == 'read'}
    available = {e['tid'] for e in events if e['name'] in ('read_ready', 'read_try')}
    assert cpu and (io or available) and cpu.isdisjoint(io), events
    assert available <= cpu, events
    assert all(e['dur'] >= 0 for e in events)
print('query probe: ordered/null/scalar/Parquet cases passed')

# Each caller retains its own final output; iterations is total work, including
# a remainder that is not evenly divisible among clients.
for engine in ('quixote', 'tbb', 'acero'):
    run = subprocess.run([probe, f'--engine={engine}', '--mode=project', '--rows=65536',
                          '--null-every=17', '--iterations=7', '--clients=3',
                          '--query-mib=128', '--cpu=2', '--contexts=3'],
                         capture_output=True, text=True, timeout=15)
    assert run.returncode == 0, run.stderr
    result = json.loads(run.stdout)
    assert (result['result_rows'], result['result_nulls'], result['result_sum']) == (30840, 1928, 22190320)
    assert result['completed_queries'] == 7 and result['validated_clients'] == 3, result
    assert [len(samples) for samples in result['client_latency_s']] == [3, 2, 2], result
    assert all(t > 0 for samples in result['client_latency_s'] for t in samples), result
for engine in ('quixote', 'tbb'):
    run = subprocess.run([probe, f'--engine={engine}', '--input=parquet', f'--path={fixture}',
                          '--mode=project', '--iterations=5', '--clients=2', '--query-mib=128',
                          '--cpu=1', '--io=1'], capture_output=True, text=True, timeout=15)
    assert run.returncode == 0, run.stderr
    result = json.loads(run.stdout)
    assert result['result_values'] == [11, 43] and result['validated_clients'] == 2, result
    assert result['completed_queries'] == 5
    # Preflight succeeds with an empty H. Once one caller retains its result,
    # the other's full-runtime reservation must fail, and all callers must join.
    run = subprocess.run([probe, f'--engine={engine}', '--rows=8', '--iterations=2',
                          '--clients=2', '--query-mib=1024', '--cpu=1'],
                         capture_output=True, text=True, timeout=15)
    assert run.returncode == 1 and not run.stdout, run
    assert 'caller-held results block admission' in run.stderr, run.stderr
for invalid in ('--clients=0', '--clients=-1', '--clients=3', '--query-mib=0', '--query-mib=1025'):
    run = subprocess.run([probe, '--rows=8', '--iterations=2', invalid],
                         capture_output=True, text=True, timeout=15)
    assert run.returncode == 1 and not run.stdout, run
print('query probe: shared-runtime callers, fixed work and failure propagation passed')

# Scheduled arrivals retain and validate every short result. Their sum always
# aggregates, even when the long workload materializes projected rows.
for engine in ('quixote', 'tbb', 'acero'):
    run = subprocess.run([probe, f'--engine={engine}', '--rows=8', '--null-every=4',
                          '--mode=project', '--iterations=7', '--clients=3', '--query-mib=128',
                          '--short-queries=3', '--short-rows=8', '--short-start-us=1000',
                          '--short-period-us=1000', '--cpu=1'], capture_output=True, text=True, timeout=15)
    assert run.returncode == 0, run.stderr
    r = json.loads(run.stdout)
    assert (r['result_rows'], r['result_nulls'], r['result_sum']) == (6, 2, 46), r
    assert r['completed_queries'] == 7 and r['short_verified'] == 3
    assert (r['short_result_rows'], r['short_result_nulls'], r['short_result_sum']) == (1, 0, 46)
    samples = r['short_samples']
    assert len({s['thread_id'] for s in samples}) == 3
    assert all(s['thread_id'] > 0 and 0 <= s['sleep_begin_s'] <= s['submitted_s'] for s in samples)
    assert [s['scheduled_us'] for s in samples] == [1000, 2000, 3000]
    assert all(s['completed_s'] >= s['submitted_s'] >= s['scheduled_us'] / 1e6 for s in samples)
    assert r['short_submitted_during_long'] == sum(s['during_long'] for s in samples)
    assert r['elapsed_s'] >= max(s['completed_s'] for s in samples)
    assert 0 < r['long_elapsed_s'] <= r['elapsed_s']
    run = subprocess.run([probe, f'--engine={engine}', '--rows=8', '--iterations=2',
                          '--short-queries=1', '--short-rows=0', '--short-start-us=0'],
                         capture_output=True, text=True, timeout=15)
    assert run.returncode == 0, run.stderr
    r = json.loads(run.stdout)
    assert (r['short_result_rows'], r['short_result_nulls'], r['short_result_sum']) == (1, 1, 0)
for engine in ('quixote', 'tbb'):
    run = subprocess.run([probe, f'--engine={engine}', '--input=parquet', f'--path={fixture}',
                          '--mode=project', '--iterations=5', '--clients=2', '--query-mib=128',
                          '--short-queries=3', '--short-rows=8', '--short-start-us=0',
                          '--short-period-us=0', '--cpu=1', '--io=1'],
                         capture_output=True, text=True, timeout=15)
    assert run.returncode == 0, run.stderr
    r = json.loads(run.stdout)
    assert r['result_values'] == [11, 43] and r['completed_queries'] == 5
    assert r['short_verified'] == 3 and r['short_result_sum'] == 92
    run = subprocess.run([probe, f'--engine={engine}', '--rows=8', '--iterations=2',
                          '--short-queries=2', '--short-rows=8', '--short-start-us=0',
                          '--short-period-us=0', '--short-query-mib=1024', '--cpu=1'],
                         capture_output=True, text=True, timeout=15)
    assert run.returncode == 1 and not run.stdout, run
    assert 'caller-held results block admission' in run.stderr, run.stderr
for invalid in ('--short-queries=-1', '--short-rows=-1', '--short-start-us=-1',
                '--short-period-us=-1', '--short-query-mib=0', '--short-query-mib=1025',
                '--short-period-us=9223372036854775807'):
    run = subprocess.run([probe, '--rows=8', '--iterations=2', '--short-queries=2', invalid],
                         capture_output=True, text=True, timeout=15)
    assert run.returncode == 1 and not run.stdout, run
# Overflow of steady_clock's finer duration is rejected after callers are
# created, without leaving them blocked on the start latch.
run = subprocess.run([probe, '--rows=8', '--iterations=2', '--clients=2',
                      '--short-queries=1', '--short-start-us=9223372036854775807'],
                     capture_output=True, text=True, timeout=15)
assert run.returncode == 1 and not run.stdout, run
assert 'short arrival schedule exceeds clock range' in run.stderr, run.stderr
print('query probe: scheduled arrivals, retained short results and failure propagation passed')
