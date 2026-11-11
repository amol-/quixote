# Parquet

The default Python wheel includes the standalone reader/writer. In C++, link the
SDK's `Quixote::parquet` component and include `<quixote/parquet.h>`.

## Read, query and write

```python
from pathlib import Path
import pyarrow as pa
import quixote as qe

with qe.Runtime(cpu_threads=2, io_threads=2) as runtime, qe.Session(runtime) as session:
    query = session.scan_parquet(Path("input.parquet"), columns=["x"])
    selected = query.filter(qe.col("x") < 512).select("x").limit(100)
    print(pa.table(selected.collect()))
    selected.sink_parquet("output.parquet")
```

The input file must already exist and remain unchanged while the query exists.
The writer defaults to `overwrite=False`; an existing destination is an error.
PyArrow above displays the result, not execution or Parquet decoding.

`columns=None` selects every field. An explicit list defines order and can omit
unsupported flat fields in a wider schema. Every expression's input column must
be selected. `columns=[]` preserves row counts without reading value columns.

| File feature | Reader | Writer |
| --- | --- | --- |
| Flat signed int64, Date32 | Required/optional | Nullable output |
| Decimal128 | INT32, INT64, fixed byte widths 1–16 with valid annotations | Exact decimal output |
| PLAIN / dictionary | Supported, including transitions | PLAIN |
| DELTA_BINARY_PACKED | INT32/INT64 storage, including dates/decimals | Not emitted |
| Data pages | V1 and V2 | V2 |
| Compression | Uncompressed, Zstd | Uncompressed, Zstd |
| Strings, booleans, floats, nested values | Unsupported selected columns | Unsupported |
| Encryption, external column files, other codecs | Unsupported | Unsupported |

There is no statistics-based skipping. Filtering can avoid hydrating discarded
payload values, but it does not promise to avoid reading/decompressing their
pages. A large compressed page or dictionary can exceed the query budget.

`sink_parquet()` accepts `compression="zstd"` or `"uncompressed"`,
`row_group_rows=131072`, `page_rows=8192`, `overwrite=False`, and the normal
`memory_limit`/`max_contexts` overrides. Values must be positive where applicable.
It writes bounded groups without first collecting the full result. Completion
includes footer and close; publication atomically installs the completed file.
Failure/cancellation removes the temporary output and leaves an existing
destination intact. Completion is not an fsync durability guarantee.

C++ equivalents are `ScanParquet(session, path, columns)` and
`WriteParquet(query, path, write_options, execution_options)`.

## Exact TPC-H Q6

Quixote can read the needed numeric/date columns from an ordinary wide lineitem
file, omitting its strings. The source distribution includes
`examples/tpch/q6.py`; its query is:

```python
import datetime as dt
from decimal import Decimal

query = session.scan_parquet("lineitem.parquet", columns=[
    "l_shipdate", "l_quantity", "l_extendedprice", "l_discount",
])
selected = query.filter(
    (qe.col("l_shipdate") >= dt.date(1994, 1, 1))
    & (qe.col("l_shipdate") < dt.date(1995, 1, 1))
    & (qe.col("l_discount") >= Decimal("0.05"))
    & (qe.col("l_discount") <= Decimal("0.07"))
    & (qe.col("l_quantity") < Decimal("24"))
)
revenue = selected.select(
    (qe.col("l_extendedprice") * qe.col("l_discount")).sum().alias("revenue"),
)
print(pa.table(revenue.collect()))
```

Run inside a live session with the imports from the first example. Revenue is
decimal128(38, 4) for the usual Q6 decimal inputs. The supplied tiny
`tests/fixtures/tpch_q6.parquet` fixture returns exactly **19.0000**; a real
lineitem file has its own result. `examples/tpch/generate_q6.py` uses a separate
DuckDB tool to generate data. Quixote executes Q6; this does not imply support
for every TPC-H plan or benchmark certification.
