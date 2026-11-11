"""Public entry-point guard for the staged owning reduction port."""
import os
import pyarrow as pa
import pytest
import quixote as qe


@pytest.mark.parametrize("streaming", [False, True], ids=["collect", "stream"])
def test_required_filtered_sum_fits_small_budget(streaming):
    x = [0, 1, 2, 3] * 8192 + [0]
    schema = pa.schema([pa.field("x", pa.int64(), nullable=False),
                        pa.field("y", pa.int64(), nullable=False)])
    batch = pa.record_batch([pa.array(x), pa.array([7] * len(x))], schema=schema)
    with qe.Runtime(cpu_executor=os.environ.get("QUIXOTE_TEST_CPU_EXECUTOR", "thread_pool"),
                    cpu_threads=1, io_threads=1, memory_limit="4 MiB") as runtime:
        with qe.Session(runtime, query_memory_limit="64 KiB") as session:
            query = session.from_arrow(batch).filter(qe.col("x") < 2).select(
                (qe.col("x") + qe.col("y")).sum().alias("total"))
            if streaming:
                with query.stream(max_contexts=1) as stream:
                    batches = list(stream)
                assert len(batches) == 1
                result = batches[0]
            else:
                result = query.collect(max_contexts=1)
    # Read after closing both owners, including the final partial input batch.
    arrow_result = pa.record_batch(result) if streaming else pa.table(result)
    assert arrow_result.to_pydict() == {"total": [122887]}
    assert runtime.stats()["working_live_bytes"] == 0
    assert runtime.stats()["active_reserved_bytes"] == 0


