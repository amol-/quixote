"""Exercise the native Q6 benchmark against independent boundary answers."""
import json
from pathlib import Path
import subprocess
import sys


probe = str(Path(sys.argv[1]).resolve())
fixture = Path(__file__).resolve().parents[3] / 'tests/fixtures/tpch_q6.parquet'


def invoke(engine, *, iterations='2', cpu='1', io='1', contexts='1', expected='19.0000'):
    return subprocess.run([probe, engine, str(fixture), iterations, cpu, io,
                           contexts, expected], capture_output=True, text=True, timeout=60)


for engine in ['plain', 'tbb', 'acero', 'acero-buffered']:
    for workers in ['1', '4']:
        run = invoke(engine, cpu=workers, contexts=workers)
        assert run.returncode == 0, (engine, workers, run.stderr)
        result = json.loads(run.stdout)
        assert result['engine'] == engine
        assert result['rows'] == 11 and result['iterations'] == 2
        assert result['result_rows'] == 1 and result['result_nulls'] == 0
        assert result['result_revenue'] == '19.0000'
        assert result['result_type'] == 'decimal128(38, 4)'
        assert result['validated_results'] == 4  # Two warmups and both retained results.
        assert result['working_bytes'] == 0 and result['held_bytes'] == 0
        assert result['long_elapsed_s'] > 0 and result['cpu_s'] > 0
        wrong = invoke(engine, expected='20.0000')
        assert wrong.returncode != 0
        assert 'Q6 revenue differs' in wrong.stderr

for arguments in [{'engine': 'unknown'}, {'engine': 'plain', 'iterations': '0'},
                  {'engine': 'plain', 'cpu': '0'}, {'engine': 'plain', 'io': '0'},
                  {'engine': 'plain', 'contexts': '0'}]:
    run = invoke(**arguments)
    assert run.returncode != 0
    assert 'invalid Q6' in run.stderr

print('Q6: four backends, one/four workers, null/date boundaries and wrong-answer rejection pass')
