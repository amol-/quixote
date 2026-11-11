"""Offline independent-writer and malformed-page regressions through scan_parquet."""
import csv
import os
from pathlib import Path

import pyarrow as pa
import pytest
import quixote as qe
from runtime_factory import make_runtime

DATA = Path(__file__).resolve().parents[1] / "fixtures" / "parquet"
CASES = [line.split() for line in (DATA / "cases.txt").read_text().splitlines()]
pytestmark = pytest.mark.skipif(not os.environ.get("QUIXOTE_TEST_PARQUET"),
                                reason="requires the optional Parquet component")


@pytest.mark.parametrize("name,outcome", CASES)
def test_corpus(name, outcome):
    with make_runtime(cpu_threads=1, io_threads=1, memory_limit="8 MiB") as runtime:
        with qe.Session(runtime, query_memory_limit="2 MiB") as session:
            if outcome != "values":
                error = ValueError if outcome == "invalid" else NotImplementedError
                for streaming in (False, True):
                    with pytest.raises(error):
                        query = session.scan_parquet(str(DATA / (name + ".parquet")))
                        if streaming:
                            with query.stream(max_contexts=1) as stream:
                                pa.RecordBatchReader.from_stream(stream).read_all()
                        else:
                            query.collect(max_contexts=1)
            else:
                with (DATA / (name + ".csv")).open() as file:
                    reader = csv.reader(file)
                    names = next(reader)
                    rows = [[None if v == "null" else int(v) for v in row] for row in reader]
                expected = {n: [row[i] for row in rows] for i, n in enumerate(names)}
                query = session.scan_parquet(str(DATA / (name + ".parquet")))
                assert pa.table(query.collect(max_contexts=1)).to_pydict() == expected
                # Keep every batch after the reader and session are destroyed.
                with query.stream(max_contexts=3) as stream:
                    retained = pa.RecordBatchReader.from_stream(stream).read_all()
                selected = [row for row in rows if row[0] is not None and row[0] < 5]
                filtered = query.filter(qe.col(names[0]) < 5)
                assert pa.table(filtered.collect(max_contexts=3)).to_pydict() == {
                    n: [row[i] for row in selected] for i, n in enumerate(names)}
            assert runtime.stats()["working_live_bytes"] == 0
            assert runtime.stats()["active_reserved_bytes"] == 0
    if outcome == "values":
        assert retained.to_pydict() == expected
