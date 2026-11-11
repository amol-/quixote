"""Collected chunk ownership through an installed wheel's C Stream interface."""
import os

import pyarrow as pa
import pytest
import quixote as qe


@pytest.mark.parametrize("declared_nullable", [False, True])
def test_collected_tail_survives_c_stream_and_runtime_close(declared_nullable):
    schema = pa.schema([pa.field("x", pa.int64(), nullable=declared_nullable),
                        pa.field("y", pa.int64(), nullable=declared_nullable)])
    rows = 1000123
    x = [-1 if i < 13 or i % 7 == 0 else 1 for i in range(rows)]
    source = pa.record_batch([x, list(range(rows))], schema=schema)
    with qe.Runtime(cpu_executor=os.environ.get("QUIXOTE_TEST_CPU_EXECUTOR", "thread_pool"),
                    cpu_threads=1, io_threads=1, memory_limit="128 MiB") as runtime:
        with qe.Session(runtime, query_memory_limit="64 MiB") as session:
            query = session.from_arrow(source).filter(qe.col("x") < 0).select(
                (qe.col("x") + qe.col("y")).alias("value"))
            del source, x
            result = query.collect(max_contexts=1)
            actual = pa.table(result)
            assert actual.num_rows == 142886
            if not declared_nullable:
                assert [len(chunk) for chunk in actual.column("value").chunks] == [131072, 11814]
            assert actual.schema.field("value").nullable is declared_nullable
            stats = runtime.stats()
            assert stats["working_live_bytes"] == stats["active_reserved_bytes"] == 0
            assert 142886 * 8 <= stats["held_bytes"] < 142886 * 8 + 65536
    expected = list(range(-1, 12)) + list(range(13, 1000122, 7))
    assert actual.to_pydict() == {"value": expected}


def test_tight_budget_collects_without_chunk_slack():
    schema = pa.schema([pa.field("x", pa.int64(), nullable=False),
                        pa.field("y", pa.int64(), nullable=False)])
    source = pa.record_batch([[-1] * 1048576, [2] * 1048576], schema=schema)
    with qe.Runtime(cpu_executor=os.environ.get("QUIXOTE_TEST_CPU_EXECUTOR", "thread_pool"),
                    cpu_threads=1, io_threads=1, memory_limit="32 MiB") as runtime:
        with qe.Session(runtime, query_memory_limit="9 MiB") as session:
            query = session.from_arrow(source).filter(qe.col("x") < 0).select(
                (qe.col("x") + qe.col("y")).alias("value"))
            result = query.collect(max_contexts=1)
            actual = pa.table(result)
            assert runtime.stats()["working_live_bytes"] == 0
            assert runtime.stats()["held_bytes"] < 9 * 1024 * 1024
    assert actual.to_pydict() == {"value": [1] * 1048576}
