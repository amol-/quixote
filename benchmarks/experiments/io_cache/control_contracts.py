"""Stock/page controls must collect the real fresh-copy input and clean up."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

import pyarrow as pa
import pyarrow.parquet as pq

probe, work = sys.argv[1:]
with tempfile.TemporaryDirectory(prefix='io-controls-', dir=work) as directory:
    root = Path(directory)
    path, copy = root / 'source.parquet', root / 'fresh.parquet'
    schema = pa.schema([pa.field('x', pa.int64(), nullable=False),
                        pa.field('y', pa.int64(), nullable=False)])
    table = pa.Table.from_arrays([pa.array([1, 600, 3]), pa.array([10, 30, 40])], schema=schema)
    pq.write_table(table, path, use_dictionary=False, compression='NONE')
    original = path.read_bytes()
    base = [probe, f'--path={path}', '--collect-only=true', '--iterations=1',
            '--clients=1', '--cpu=1', '--io=1', '--contexts=1']
    for source in ('stock', 'page'):
        for cold in (False, True):
            command = [*base, f'--source={source}']
            if cold:
                command.append(f'--cold-copy={copy}')
            run = subprocess.run(command, capture_output=True, text=True, timeout=30)
            assert run.returncode == 0, run.stderr
            result = json.loads(run.stdout)
            assert (result['result_rows'], result['result_sum'], result['result_nulls']) == (1, 54, 0), result
            assert result['input_cache'] == ('fresh-uncached-copy' if cold else 'warm'), result
            assert result['input_file_bytes'] == len(original), result
            assert result['storage_read_bytes'] >= 0, result
            assert result['storage_read_bytes_with_drain'] >= result['storage_read_bytes'], result
            assert result['completed_queries'] == result['source_drained'] == 1, result
            assert result['arrow_pool_bytes'] == 0, result
            assert result['held_bytes'] == 0 and result['memory_accounting'] == 'arrow_execution_pool_only', result
            assert not copy.exists(), 'query leaked its fresh copy'
    for args in (['--iterations=2'], ['--clients=2'], ['--collect-only=false'],
                 ['--cancel-after-us=0'], ['--cold-copy=']):
        run = subprocess.run([*base, f'--cold-copy={copy}', *args],
                             capture_output=True, text=True, timeout=15)
        assert run.returncode == 1 and not run.stdout, run
        assert not copy.exists(), 'invalid collection created a copy'
    copy.write_bytes(b'keep existing bytes')
    run = subprocess.run([*base, f'--cold-copy={copy}'], capture_output=True, text=True, timeout=15)
    assert run.returncode == 1 and not run.stdout, run
    assert copy.read_bytes() == b'keep existing bytes'
    assert path.read_bytes() == original, 'query changed its source'
print('file controls: stock/page fresh/warm results, accounting and cleanup passed')
