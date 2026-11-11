# Working allocation by query

This experiment partitions working-memory synchronization by query. Admission,
held output, imports and metadata retain the runtime ledger lock. A checked
atomic total reports working bytes; the query lock enforces its limit and
protects allocation/export/close state. Cross-domain operations acquire the
query lock before the ledger. Upstream allocators and admission observers run
after locks are released. Query APIs and allocation-capacity accounting stay
unchanged. The earlier atomic-metadata experiments remain separate.

Use the fixed research workspace and shared ccache. Build `stage.toml` on the
original source, then qualify `qualify.toml` and `sanitize.toml`. For the original
failure, apply only `regression.patch` and qualify `red.toml`. It observes a real
PMR allocation, exhaustion and cleanup behind a held admission ledger, releases
the ledger, drains the worker, then reports the bounded progress failure. The
preserved initial red source predates the additional close characterization.

The tests also exercise simultaneous same/different-query limits, both PMR and
owned buffers, exact totals and cleanup, close during upstream allocation,
allocation/export exclusion, aliases and foreign release lifetimes. The existing
native/C and public query probes still run. A test failure is not a performance
result.

`QUIXOTE_BUDGET_LOCK=query/ledger` is a research-only, process-fixed choice. Both
modes have the same layout and working-counter atomics; the exact original is
still required because the matched ledger mode has those additional costs.
Invalid values fail before budget use. No new installed option is proposed.

`screen.toml` interleaves the original and both modes of one image at the original
placement. It preserves the complete mixed workload, retained outputs and short
arrivals; a one-worker memory case checks uncontended cost. Read absolute samples
as well as paired ratios. Freeze and verify tested sources, images and receipts,
then prune disposable sanitizer output before measuring. No build, archive,
profile or transfer may overlap unprofiled timing.

This screen does not replace Apple, Python/installed consumers, original Acero/
page comparisons or either seven-block acceptance series. Keep adverse results.
After freezing, qualify `restore.toml` to restore the private ABI and require the
exact original image. Detailed evidence belongs in the research workspace's
`quixote-query-budget-20261102` note and results directory.

The separate `admission.patch` narrows admission reads to A/H under the same
ledger mutex; full/narrow modes use `QUIXOTE_ADMISSION_COUNTERS`. Its native and
sanitizer correctness checks are retained, but the measured Q128 work has no
admission pressure. It does not explain the file regression and has no performance
qualification. Unwind it with `unwind-admission.toml` before `restore.toml`.

After restoration, `contracts.toml` copies only the retained concurrency/close
guards into the original research source, runs native/fatal memory checks and
requires the original query image to remain byte-identical. These tests preserve
the original memory model and are independent of either optimization. On Apple
use the existing qualified sanitizer compiler, runtime and archives, with DYLD
paths in the local host configuration and uv env-file.
