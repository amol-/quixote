import os

import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq
import pytest
import quixote as qe
from runtime_factory import make_runtime


pytestmark = pytest.mark.skipif(
    not os.environ.get("QUIXOTE_TEST_PARQUET"), reason="requires the Parquet component"
)


@pytest.mark.parametrize("version", ["1.0", "2.0"])
@pytest.mark.parametrize(
    "case,expected", [("selected", 8573059072), ("empty", None), ("late", 8571225600)]
)
def test_large_plain_pages_through_installed_query(tmp_path, version, case, expected):
    rows = 131072
    x = [i % 1024 for i in range(rows)]
    if case == "late":
        x[:2048] = [1024] * 2048
    table = pa.Table.from_arrays(
        [pa.array(x, type=pa.int64()), pa.array([2 * i for i in range(rows)], type=pa.int64())],
        schema=pa.schema([pa.field("x", pa.int64(), False), pa.field("y", pa.int64(), False)]),
    )
    path = tmp_path / "pages.parquet"
    pq.write_table(table, path, use_dictionary=False, compression="NONE",
                   data_page_version=version, data_page_size=128 << 10,
                   row_group_size=rows, write_batch_size=1024)
    with make_runtime(cpu_threads=1, io_threads=1, memory_limit="16 MiB") as runtime:
        with qe.Session(runtime, query_memory_limit="8 MiB") as session:
            selected = session.scan_parquet(str(path)).filter(qe.col("x") < (0 if case == "empty" else 512))
            result = pa.table(selected.select((qe.col("x") + qe.col("y")).sum().alias("total"))
                              .collect(max_contexts=1))
            assert result.to_pydict() == {"total": [expected]}
            assert runtime.stats()["working_live_bytes"] == 0
            assert runtime.stats()["active_reserved_bytes"] == 0


def test_stream_retains_output_beyond_both_limits(tmp_path):
    rows = 524288
    table = pa.Table.from_arrays(
        [pa.array([i % 1024 for i in range(rows)], type=pa.int64()),
         pa.array([2 * i for i in range(rows)], type=pa.int64())],
        schema=pa.schema([pa.field("x", pa.int64(), False), pa.field("y", pa.int64(), False)]),
    )
    path = tmp_path / "retained.parquet"
    pq.write_table(table, path, use_dictionary=False, compression="NONE",
                   data_page_size=128 << 10, row_group_size=131072)
    with make_runtime(cpu_threads=1, io_threads=1, memory_limit="2 MiB") as runtime:
        with qe.Session(runtime, query_memory_limit="2 MiB") as session:
            query = session.scan_parquet(str(path)).filter(qe.col("x") < 1024)
            query = query.select((qe.col("x") + qe.col("y")).alias("value"))
            with query.stream(max_contexts=1) as stream:
                retained = pa.RecordBatchReader.from_stream(stream).read_all()
            assert runtime.stats()["working_live_bytes"] == 0
            assert runtime.stats()["active_reserved_bytes"] == 0
            assert runtime.stats()["held_bytes"] > 2 << 20
    values = retained.column("value")
    assert retained.num_rows == 524288
    assert values.slice(0, 4).to_pylist() == [0, 3, 6, 9]
    assert values[1023].as_py() == 3069
    assert values[1024].as_py() == 2048
    assert values[-1].as_py() == 1049597
    assert pc.sum(values).as_py() == 275145555968
