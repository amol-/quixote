"""Real Parquet sources must settle cancellation and survive independent reuse."""
from array import array
import json
from pathlib import Path
import subprocess
import sys
import tempfile

import pyarrow as pa
import pyarrow.parquet as pq

probe, nullable_fixture = sys.argv[1:]

# The existing fixture has x=[1,null,600,3], y=[10,20,30,40].
base = [probe, '--engine=acero', '--input=parquet', '--mode=sum',
        '--cpu=1', '--io=1', '--contexts=1', '--iterations=1', '--clients=2']
run = subprocess.run([*base, f'--path={nullable_fixture}', '--cancel-after-us=100000'],
                     capture_output=True, text=True, timeout=30)
assert run.returncode == 0, run.stderr
r = json.loads(run.stdout)
assert r['reference_value'] == 54 and r['completed_queries'] == 2, r
assert r['cancelled_queries'] == 0 and r['arrow_pool_bytes'] == 0, r
assert r['unrelated_verified'] == r['plan_reuse_verified'] == r['source_drained'] == 1, r

with tempfile.TemporaryDirectory(prefix='file-cancellation-') as directory:
    root = Path(directory)
    schema = pa.schema([pa.field('x', pa.int64(), nullable=False),
                        pa.field('y', pa.int64(), nullable=False)])
    small = pa.Table.from_arrays([pa.array([1, 600, 3]), pa.array([10, 30, 40])],
                                schema=schema)
    for codec in ('NONE', 'ZSTD'):
        path = root / f'small-{codec}.parquet'
        pq.write_table(small, path, compression=codec, use_dictionary=False,
                       data_page_version='1.0')
        for source in ('stock', 'page'):
            run = subprocess.run([*base, f'--path={path}', f'--source={source}',
                                  '--cancel-after-us=100000'],
                                 capture_output=True, text=True, timeout=30)
            assert run.returncode == 0, run.stderr
            r = json.loads(run.stdout)
            assert r['reference_value'] == 54 and r['completed_queries'] == 2, r
            assert r['arrow_pool_bytes'] == 0 and r['source_drained'] == 1, r

    rows = 1048576
    x = array('q', (i % 1024 for i in range(rows)))
    y = array('q', (2 * (i % 1024) + 1 for i in range(rows)))
    large = pa.Table.from_arrays([pa.array(x), pa.array(y)], schema=schema)
    path = root / 'busy.parquet'
    pq.write_table(large, path, compression='NONE', use_dictionary=False,
                   row_group_size=65536, data_page_size=32768, data_page_version='1.0')
    for source in ('stock', 'page'):
        run = subprocess.run([*base, f'--path={path}', f'--source={source}',
                              '--cancel-after-us=0'],
                             capture_output=True, text=True, timeout=30)
        assert run.returncode == 0, run.stderr
        r = json.loads(run.stdout)
        assert r['attempted_queries'] == 2 and r['cancelled_queries'] > 0, r
        assert r['cancelled_queries'] + r['completed_queries'] == 2, r
        assert r['arrow_pool_bytes'] == 0 and r['source_drained'] == 1, r
        for s in r['cancel_samples']:
            assert 0 < s['issue_ns'] <= s['observed_ns'] <= s['released_ns'], r
            assert s['request_begin_ns'] <= s['request_return_ns'] <= s['released_ns'], r
        assert len(r['source_settlements']) == 1, r
        s = r['source_settlements'][0]
        assert s['cpu_pending_before'] >= 0 and s['io_pending_before'] >= 0, r
        assert s['cpu_pending_after'] == s['io_pending_after'] == 0, r
        assert s['begin_ns'] <= s['finished_ns'] <= r['cancel_samples'][0]['released_ns'], r

    # A failure after the source starts must also drain nested accepted work.
    dictionary = root / 'dictionary.parquet'
    pq.write_table(small, dictionary, use_dictionary=True, compression='NONE')
    run = subprocess.run([*base, f'--path={dictionary}', '--source=page',
                          '--cancel-after-us=100000'],
                         capture_output=True, text=True, timeout=30)
    assert run.returncode == 1 and not run.stdout, run
    assert 'dictionaries' in run.stderr or 'PLAIN' in run.stderr, run.stderr
    assert 'failed_source_cleanup: cpu_pending=0 io_pending=0 arrow_pool_bytes=0' in run.stderr, run.stderr

print('stock/page Parquet cancellation, ownership, completion and error drain passed')
