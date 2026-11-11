"""Check the diagnostic's actual prefix read and its explicit cache identity."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile


probe, fixture, work = sys.argv[1:]
with tempfile.TemporaryDirectory(prefix='header-startup-', dir=work) as directory:
    copy = Path(directory) / 'query.parquet'
    command = [probe, '--input=parquet', f'--path={fixture}', '--mode=sum',
               '--iterations=1', '--cpu=1', '--io=1', '--contexts=1']
    for engine in ['quixote', 'tbb']:
        for warm in [True, False]:
            args = [*command, f'--engine={engine}', f'--cold-copy={copy}']
            if warm:
                args.append('--warm-header=1')
            result = subprocess.run(args, capture_output=True, text=True, timeout=60)
            assert result.returncode == 0, result.stderr
            data = json.loads(result.stdout)
            assert data['result_sum'] == 1609564160 and data['result_rows'] == 1, data
            assert data['working_bytes'] == data['active_reserved_bytes'] == 0, data
            assert not copy.exists(), 'query left its fresh copy behind'
            if warm:
                assert data['input_cache'] == 'fresh-copy-header-warmed', data
                assert data['header_warm_bytes'] == 4, data
                assert data['header_warm_storage_read_bytes'] > 0, data
                assert data['header_warm_elapsed_s'] > 0, data
            else:
                assert data['input_cache'] == 'fresh-uncached-copy', data
                assert data['header_warm_bytes'] == 0, data
                assert data['header_warm_storage_read_bytes'] == 0, data
                assert data['header_warm_elapsed_s'] == 0, data
    for extra in [['--warm-header=1'],
                  [f'--cold-copy={copy}', '--warm-header=2'],
                  [f'--cold-copy={copy}', '--warm-header=1', '--input=memory']]:
        result = subprocess.run([*command, *extra], capture_output=True, text=True,
                                timeout=15)
        assert result.returncode == 1 and not result.stdout, result
        assert not copy.exists(), 'rejected configuration created a copy'
print('header-startup: real prefix I/O, literal results and invalid inputs passed')
