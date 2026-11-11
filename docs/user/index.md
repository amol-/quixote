# Quixote

Quixote is an embeddable C++20 query engine with a lazy Python API. It reads
local Parquet, filters and projects columns, computes scalar/grouped reductions,
and returns Arrow-compatible results or writes Parquet.

This is an experimental numeric engine. APIs may change before a stable release.
It has no SQL parser, joins, sorting, spilling or string/float execution. The
implemented TPC-H example is exact decimal **Q6**, not the full benchmark suite.

| Capability | Supported |
| --- | --- |
| In-memory types | Nullable int64, boolean, Date32, decimal128 |
| Expressions | Arithmetic, comparisons, boolean/null predicates |
| Queries | Filter, projection, scalar/grouped sum and count, ordered limit |
| Composition | Filter/project/limit and further reductions after aggregation |
| Results | Materialized tables, batch iteration, Arrow C Data/C Stream |
| Parquet | Flat int64/Date32/decimal columns; Zstd or uncompressed |
| Embedding | PIC static C++ libraries; optional official Arrow adapter/shared TBB |

Start with [installation](installation.md), then the [Python](python.md) or
[C++](cpp.md) quickstart. [Parquet](parquet.md) covers files and Q6.

**Empty and all-null sums return null; Polars returns zero.** The runtime memory
limit controls query admission, not process memory. Read [semantics and limits](semantics.md)
before choosing budgets or reusing imported streams.

The default Python wheel includes Parquet and private static codecs. It does not
require PyArrow, Polars, Apache Arrow C++, Thrift, Zstd or TBB to be installed.
PyArrow and Polars are optional Arrow consumers. Performance targets remain work
in progress; these docs make no throughput claim against Acero or other engines.
