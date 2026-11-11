# Query fixtures

`tpch_q6.parquet` contains 11 synthetic boundary rows with the ordinary 16-column
lineitem schema. It includes dates at both ends of Q6's range, discount bounds,
quantity 24, rejected rows, and null operands. Three rows pass the filters; two
have non-null price times discount. Their exact sum is decimal128(38,4) 19.0000.

Regenerate with the locked optional PyArrow consumer:

```sh
uv run --no-sync python tests/python/tpch_fixture.py tests/fixtures/tpch_q6.parquet
```

The writer uses Zstandard, dictionary encoding, V2 pages and two-row groups.
C++ installed consumers and Python tests share this file. Generated DBGEN data
is separate; see `examples/tpch/generate_q6.py`. The numeric malformed and
multiple-writer corpus is documented in [parquet/README.md](parquet/README.md).
