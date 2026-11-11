"""Regenerate the synthetic mixed-encoding fixture with the locked PyArrow."""
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

schema = pa.schema([pa.field(name, pa.int64(), nullable=name == "n")
                    for name in ("p", "x", "y", "z", "n")])
table = pa.Table.from_arrays([
    pa.array([-1, 0, -1, 1, -1, 0, -1], type=pa.int64()),
    pa.array([2**63 - 1, 10, -30, -(2**63), 5, -9, 42], type=pa.int64()),
    pa.array([2] * 7, type=pa.int64()),
    pa.array([1, 3, 8, -1, 7, 9, -42], type=pa.int64()),
    pa.array([1, None, 2, 3, None, 4, 5], type=pa.int64()),
], schema=schema)
pq.write_table(table, Path(__file__).with_name("borrowed-and-dictionary.parquet"),
               compression="NONE", use_dictionary=["y", "n"], row_group_size=3,
               data_page_version="1.0", version="2.6")
