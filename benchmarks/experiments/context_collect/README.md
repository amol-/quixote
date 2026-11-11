# Context-owned filtered collection

Private experiment for finite table input with predicates and materialized output.
It uses the existing generic `SelectRows` and `Project` kernels. Each context owns
a contiguous input range, kernel scratch and an output batch list. One invocation
processes at most 32,768 rows and stops at an input batch boundary. Completion
merges the lists once, in input order. Contexts can move between executor workers.

`TableInputLease` retains immutable input and accounts foreign storage without
cloning every batch's column descriptors. Every selected output is newly
materialized. Unfiltered projection stays on the general path because it can
publish borrowed columns that require their own foreign ownership accounting.
Streaming, scans, grouping and reduction also use the general path.

The prepared working bound includes output payload, rounded bitmaps, concurrent
projection descriptors, kernel/selection scratch, and local batch-vector growth
or overlap with the final merged vector. Construction has already charged the
operator and context array when this bound restricts the remaining reservation.
The bound saturates at the declared budget on overflow; it never grants growth.
Smaller admission reservations are not a reduction in actual retained memory.

## Replay

Use the current experiment workspace and its qualified host paths. Preserve its
parent executable with permissions before relinking. The source parent is the
ready-queue, prepared-reservation, sorted-import and bounded-cached-read candidate
recorded by `ready_cached`; `stage.toml` verifies its pipeline hash.

On that parent, `tests-stage.toml` copies the managed sources and registers
the test targets. `red.toml` builds and runs the public-query
budget guard, which must fail with a working-memory error on both executors.
Apply `stage.toml` after this test setup to add the operator and routing. Use
`qualify.toml` for the native/C suite and public query probes, then `sanitize.toml`
with the host's existing qualified sanitizer configuration. All commands run
through `scripts/experiment.py` with the same host paths file.

The collection tests cover a 1,000-column aliased input under a 64 KiB budget,
ordered nullable output across uneven ranges and input offsets, empty input,
more contexts than rows, one-worker progress, real budget exhaustion, and
overflow/cancellation after a bounded invocation. Existing query tests exercise
general expressions and the numeric types through the routed public API.

After all builds finish on both hosts, run `screen.toml`. It retains the original
Q512/R1024 isolated, mixed and saturated cases and both executors, with an exact
parent and ordinary eight-worker Acero. This three-block screen does not replace
the goal's two independent seven-block comparisons, Parquet controls, CPU and
latency limits, or installed-package qualification. Preserve adverse results.
`sanitize-rest.toml` covers the other 22 fatal sanitizer tests; freeze, verify
and prune completed executable groups before linking the next group.
`scaling.toml` repeats the screen with parent/candidate CPU7/IO1 variants while
retaining the original CPU5/IO3 cases and controls.
