# Semantics and limits

## Values and reductions

**An empty/all-null sum returns null, unlike Polars' zero.** Counts return zero.
Scalar reductions return one row on empty input; grouped aggregation returns no
groups. `count()` counts non-null values, including false; `count_rows()` counts
all selected rows.

| Type | Operations and limits |
| --- | --- |
| Int64 | Arithmetic/sum wrap modulo 2⁶⁴ and interpret the bits as signed int64 |
| Boolean | Comparisons, null tests, three-valued `&`/`|`/`~`, grouping/counts |
| Date32 | Signed days since 1970-01-01; comparisons, grouping/counts, no date arithmetic/sum |
| Decimal128 | Precision 1–38, scale 0–precision; exact arithmetic/comparisons/sum/count, no decimal grouping keys |

Decimal operations derive precision/scale and fail on overflow; sum uses
precision 38 and preserves the input scale. There are no implicit numeric casts.
Strings, float arithmetic, division, average, joins, sorting and spilling are
not implemented.

Arithmetic/comparisons propagate nulls. Filters keep valid true values.
`false & null` is false and `true | null` is true; the other value/null cases
remain null. Boolean operations evaluate both arguments. A decisive boolean
does not suppress an arithmetic failure in the other argument; null tests also
preserve such failures.

Group keys may be int64, boolean or Date32. Null keys form their own groups.
Group order is unspecified. Filter/project/limit preserve source order, subject
to any earlier unordered grouping. Direct column aliases retain field metadata;
computed expressions clear it. Schema metadata survives. Duplicate output names
and mixed scalar/reduction projections are errors.

## Execution and lifetimes

Queries are immutable. In-memory array inputs and unchanged local Parquet scans
are repeatable; an imported Arrow stream has one admitted execution. Failed
admission does not consume that stream. After execution starts, failure or
cancellation does not make it reusable.

`limit(0)` validates the plan/schema without pulling input. Other limits stop
upstream work after the required rows, then drain already accepted work. Errors
from accepted work still propagate. Foreign stream callbacks and blocking file
I/O cannot be forcibly interrupted and can delay cancellation/close.

Results, exported Arrow objects and delivered batches remain valid after closing
their stream, session or runtime. Keep borrowed input storage immutable until
released. A `Result` has repeatable batch cursors/exports; a `Stream` is one
single-consumer cursor, so choose iteration or an Arrow consumer for that cursor.

The first execution failure is preserved; unpublished output is discarded and
accepted work drains. Already delivered batches remain valid. `Session.cancel()`
affects active queries in that session; closing the session rejects new work.
Closing a runtime drains its sessions and executors. Close is idempotent.

## Memory budgets

The query budget **Q** covers working buffers, execution state, scratch and
undelivered output. `collect()` must fit its whole output inside Q. A streaming
batch moves to caller-held bytes **H** when delivered, so keeping earlier batches
does not block the next pull. Slices retain their backing allocation's full
capacity; aliases count it once.

The runtime limit **R** controls admission. A request fails immediately when
Q exceeds R or when caller-held results leave too little capacity; release
results and retry. Otherwise it may wait for active reservations. Smaller fitting
queries may pass a larger queued request; starvation freedom is not promised.
An already admitted stream keeps progressing even if H later exceeds R.

**R is not a process-memory cap.** Imported data, caller-owned plans/producers,
some metadata, adapter/codec allocations and allocator overhead are outside Q
or reported only as logical sizes. No spilling is available. A growing table or
dictionary can fail the current query with `ResourceLimitError`.

`runtime.stats()` / C++ `MemoryStats` expose `active_reserved_bytes`,
`working_live_bytes`, `held_bytes`, `imported_logical_bytes` and
`metadata_logical_bytes`. Logical imported/metadata totals are not RSS or unique
physical bytes.

## Errors

Python budget errors use `ResourceLimitError(MemoryError)`; actual allocation
failure can also raise `MemoryError`. Cancellation uses `CancelledError` and
Ctrl-C uses `KeyboardInterrupt`. Other binding/type/I/O/unsupported failures map
to ordinary Python exceptions. C++ uses exported `EngineError` with an `ErrorCode`.
Arrow C callbacks never propagate C++ exceptions: check status/error text and
release all exported objects.
