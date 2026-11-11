"""Exercise finite scalar input through installed Python entry points."""
import pyarrow as pa
import pytest
import quixote as qe

from runtime_factory import make_runtime


@pytest.mark.parametrize("collected_input", [False, True])
def test_wide_finite_scalar_budget_and_retained_result(collected_input):
    values = pa.array([99, 3, None, 8], type=pa.int64()).slice(1)
    batch = pa.record_batch([values] * 512, names=[f"c{i}" for i in range(512)])
    multiplier = 2 if collected_input else 1
    with make_runtime(cpu_threads=1, io_threads=1, memory_limit="4 MiB") as runtime:
        with qe.Session(runtime, query_memory_limit="1 MiB") as session:
            if collected_input:
                reader = pa.RecordBatchReader.from_batches(batch.schema, [batch, batch])
                source = session.from_arrow(reader).collect(max_contexts=1)
            else:
                source = batch
            query = session.from_arrow(source).select(qe.col("c0").sum().alias("sum"),
                qe.col("c0").count().alias("count"), qe.count_rows().alias("rows"))
            result = query.collect(memory_limit="64 KiB", max_contexts=1)
            with pytest.raises(qe.ResourceLimitError):
                query.collect(memory_limit="8 KiB", max_contexts=1)
            assert runtime.stats()["working_live_bytes"] == 0
            assert runtime.stats()["active_reserved_bytes"] == 0
    assert pa.table(result).to_pydict() == {
        "sum": [11 * multiplier], "count": [2 * multiplier], "rows": [3 * multiplier]}
