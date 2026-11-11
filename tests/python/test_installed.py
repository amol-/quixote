"""Fresh-process coexistence exercises queries and teardown in each import order."""
import os
import subprocess
import sys

import pytest


@pytest.mark.parametrize("order", ["quixote,pyarrow,polars", "pyarrow,polars,quixote", "polars,quixote,pyarrow"])
def test_import_order_query_and_teardown(order):
    program = '''
import importlib, os, sys
for name in sys.argv[1].split(","):
    importlib.import_module(name)
import quixote as qe
import pyarrow as pa
import polars as pl
with qe.Runtime(cpu_executor=os.environ.get("QUIXOTE_TEST_CPU_EXECUTOR", "thread_pool"), cpu_threads=1, io_threads=1, memory_limit="2 MiB") as runtime:
    with qe.Session(runtime, query_memory_limit="1 MiB") as session:
        query = session.from_arrow(pa.record_batch({"x": [1, None, 600, 3]})).filter(qe.col("x") < 512)
        result = query.select((qe.col("x") + 10).alias("value")).collect()
        streamed = pa.RecordBatchReader.from_stream(query.stream()).read_all()
        if os.environ.get("QUIXOTE_TEST_PARQUET"):
            import tempfile, pathlib
            import pyarrow.parquet as pq
            with tempfile.TemporaryDirectory() as directory:
                path = pathlib.Path(directory) / "data.parquet"
                pq.write_table(pa.table({"x": [1, None, 600, 3]}), path, compression="zstd")
                scanned = session.scan_parquet(str(path)).filter(qe.col("x") < 512).collect()
                assert pa.table(scanned).to_pydict() == {"x": [1, 3]}
assert pa.table(result).to_pydict() == {"value": [11, 13]}
assert pl.DataFrame(result).to_dict(as_series=False) == {"value": [11, 13]}
assert streamed.to_pydict() == {"x": [1, 3]}
print("VALUES_AND_TEARDOWN_OK")
'''
    env = {key: value for key, value in os.environ.items() if key != "PYTHONPATH"}
    child = subprocess.run([sys.executable, "-I", "-c", program, order], env=env,
                           capture_output=True, text=True, timeout=15)
    assert child.returncode == 0, child.stdout + child.stderr
    assert child.stdout.strip() == "VALUES_AND_TEARDOWN_OK"
    assert "leaked" not in child.stderr
