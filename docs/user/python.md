# Python

Install a candidate wheel and the optional PyArrow consumer as described in
[installation](installation.md). This complete example is also supplied as
`examples/getting_started.py` in the source distribution:

```python
--8<-- "examples/getting_started.py"
```

The result is `{"total": [36], "rows": [3]}`. The null and the value 600 do not
pass the filter. The streamed values are 11, 12 and 13; retained results remain
valid after closing the session and runtime.

`from_arrow()` imports an object implementing `__arrow_c_array__` or
`__arrow_c_stream__`. Inputs must remain immutable. Array inputs can execute
repeatedly; a stream input accepts one admitted execution. PyArrow 26 Tables use
the stream interface: import the table again for a second execution. Copying or
modifying its existing query does not reset the cursor. Result/Batch objects use
the same standard capsules for consumers:
`pa.table(result)`, `pa.record_batch(batch)` or `polars.from_arrow(result)`.

## Query composition

Plans are immutable; these calls return new plans and bind fields/types before
execution. `query.schema` inspects output fields and `query.explain()` describes
the plan without pulling input batches. Parquet scan construction reads file
metadata.

```python
grouped = session.from_arrow(pa.record_batch({
    "key": [1, 1, 2], "value": [10, None, 30],
})).group_by("key").agg(
    qe.col("value").sum().alias("total"),
    qe.count_rows().alias("rows"),
)
finished = grouped.filter(qe.col("total") > 20).select("key", "total").limit(1)
assert pa.table(finished.collect()).to_pydict() == {"key": [2], "total": [30]}
```

This fragment belongs inside a live `Session`; it uses the imports from the
quickstart. Group order is unspecified. Filtering/projection/reductions after an
aggregate remain one query execution. `limit(n)` applies at its position in the
plan: limit then filter may return fewer rows than filter then limit.

Use `&`, `|` and `~` with parenthesized comparisons; Python `and`, `or`, `not`
and chained comparisons cannot build expression trees. Use `datetime.date` and
`decimal.Decimal` literals for dates and exact decimals, not floats.

## Public API

| Names | Operations |
| --- | --- |
| `Runtime` | `cpu_threads`, `io_threads`, `memory_limit`, `cpu_executor`; `stats()`, `close()`, context manager |
| `Session` | `from_arrow()`, `scan_parquet(path, columns=...)`, `cancel()`, `close()`; default `query_memory_limit` |
| `Query` | `schema`, `explain()`, `filter()`, `select()`, `group_by()`, `limit()`, `collect()`, `stream()`, `sink_parquet()` |
| `GroupedQuery` | `agg(*expressions)` returns a `Query` |
| `Expr` | `+`, `-`, `*`, comparisons, `&`, `|`, `~`; `is_null()`, `is_not_null()`, `sum()`, `count()`, `alias()` |
| `col`, `lit`, `count_rows` | Column references, typed int/bool/date/decimal literals, row count |
| `Result` | `num_rows`, `schema`, repeatable `iter_batches()`, Arrow C Stream export |
| `Stream` | `schema`, single-consumer iteration, `close()`, context manager, Arrow C Stream export |
| `Batch` | `num_rows`, `schema`, Arrow C Array export |
| `Schema`, `Field` | Immutable field/metadata descriptors; field `name`, `type`, `nullable` |
| `Type`, `TypeId` | `Type.int64`, `.boolean`, `.date32`, `.decimal128(precision, scale)`; `id`, `precision`, `scale` |
| `ResourceLimitError`, `CancelledError` | Budget failures (`MemoryError` subclass) and cancellation (`RuntimeError` subclass) |
| `__version__` | Installed native/package version |

`select()` accepts column-name strings or expressions. Metadata is a tuple of
byte key/value pairs. Typed stubs and `py.typed` ship with the wheel.

`collect()` and `stream()` accept `memory_limit` and `max_contexts`; the latter
limits execution contexts, not additional CPU threads. Use `max_contexts=1` for
a sequential control. Byte limits accept integers or strings such as `"64 MiB"`.

Close a partially consumed stream with `with query.stream() as stream:` or
`stream.close()`. Ctrl-C is polled during execution, cancels/drains accepted work
and raises `KeyboardInterrupt`. `session.cancel()` affects that session's active
queries. See [semantics](semantics.md) for ownership and budget behavior.
