"""Public Python checks for wheels containing the context projection prototype."""
import os

import pyarrow as pa
import pytest
import quixote as qe


def test_required_record_batch_fits_compact_projection_budget():
    schema = pa.schema([pa.field("x", pa.int64(), nullable=False),
                        pa.field("y", pa.int64(), nullable=False)])
    values = list(range(1024)) * 32
    batch = pa.record_batch([values, [2 * value + 1 for value in values]], schema=schema)
    with qe.Runtime(cpu_executor=os.environ.get("QUIXOTE_TEST_CPU_EXECUTOR", "thread_pool"),
                    cpu_threads=1, io_threads=1, memory_limit="4 MiB") as runtime:
        with qe.Session(runtime, query_memory_limit="1 MiB") as session:
            query = session.from_arrow(batch).filter(qe.col("x") < 512).select(
                (qe.col("x") + qe.col("y")).alias("value"))
            del batch
            result = query.collect(memory_limit="200 KiB", max_contexts=1)
            cursor = query.stream(memory_limit="200 KiB", max_contexts=1)
            streamed = list(cursor)
            cursor.close()
            assert runtime.stats()["working_live_bytes"] == 0
    expected = {"value": [3 * value + 1 for value in range(512)] * 32}
    assert pa.table(result).to_pydict() == expected
    assert pa.Table.from_batches([pa.record_batch(batch) for batch in streamed]).to_pydict() == expected


def test_finite_result_reuses_many_batches_with_small_query_budget():
    schema = pa.schema([pa.field("x", pa.int64(), nullable=False),
                        pa.field("y", pa.int64(), nullable=False)])
    batches = [pa.record_batch([[value], [value + 1]], schema=schema)
               for value in range(512)]
    reader = pa.RecordBatchReader.from_batches(schema, batches)
    with qe.Runtime(cpu_executor=os.environ.get("QUIXOTE_TEST_CPU_EXECUTOR", "thread_pool"),
                    cpu_threads=1, io_threads=1, memory_limit="8 MiB") as runtime:
        with qe.Session(runtime, query_memory_limit="1 MiB") as session:
            source = session.from_arrow(reader).collect(max_contexts=1)
            assert pa.table(source).column("x").num_chunks == 512
            query = session.from_arrow(source).filter(qe.col("x") == 255).select(
                (qe.col("x") + qe.col("y")).alias("value"))
            del source, reader, batches
            result = query.collect(memory_limit="64 KiB", max_contexts=1)
            # The newly computed int64 value alone requires eight bytes.
            with pytest.raises(qe.ResourceLimitError):
                query.collect(memory_limit=1, max_contexts=1)
            assert runtime.stats()["active_reserved_bytes"] == 0
            assert runtime.stats()["working_live_bytes"] == 0
    assert pa.table(result).to_pydict() == {"value": [511]}
