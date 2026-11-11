import os

import pyarrow as pa
import pytest
import quixote as qe


@pytest.mark.parametrize("workers", [1, 3])
def test_explicit_executor_query_and_retention(workers):
    backend = os.environ.get("QUIXOTE_TEST_CPU_EXECUTOR", "thread_pool")
    with qe.Runtime(cpu_threads=workers, cpu_executor=backend) as runtime:
        with qe.Session(runtime) as session:
            result = session.from_arrow(pa.record_batch({"x": [1, None, 600, 3]})).filter(
                qe.col("x") < 512).select((qe.col("x") + 10).alias("y")).collect()
    assert pa.table(result).to_pydict() == {"y": [11, 13]}


def test_unknown_executor():
    with pytest.raises(ValueError, match="unknown CPU executor"):
        qe.Runtime(cpu_executor="unknown")


def test_optional_executor_build():
    if os.environ.get("QUIXOTE_TEST_CPU_EXECUTOR", "thread_pool") == "tbb":
        with qe.Runtime(cpu_executor="tbb"):
            pass
    else:
        with pytest.raises(NotImplementedError, match="built without"):
            qe.Runtime(cpu_executor="tbb")
