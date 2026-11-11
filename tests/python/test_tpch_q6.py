"""The shipped example runs a real wide file through the query API."""
import os
from pathlib import Path
from decimal import Decimal

import pyarrow as pa
import pytest
import quixote as qe
from runtime_factory import make_runtime
from tpch_fixture import Q6_COLUMNS, q6_filtered


@pytest.mark.skipif(not os.environ.get("QUIXOTE_TEST_PARQUET"), reason="requires the optional Parquet component")
def test_installed_q6_example():
    path = Path(__file__).resolve().parents[1] / "fixtures/tpch_q6.parquet"
    with make_runtime(cpu_threads=1, io_threads=1) as runtime, qe.Session(runtime) as session:
        selected = q6_filtered(session.scan_parquet(str(path), columns=Q6_COLUMNS))
        revenue = (qe.col("l_extendedprice") * qe.col("l_discount")).sum().alias("revenue")
        table = pa.table(selected.select(revenue).collect())
    assert table.schema == pa.schema([pa.field("revenue", pa.decimal128(38, 4))])
    assert table.to_pydict() == {"revenue": [Decimal("19.0000")]}
