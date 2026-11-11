# Shared workers with bounded cached reads

This research composition joins the existing shared-executor and cached128/yield
prototypes. It changes no production default or public query API. Both components
have earlier adverse results; their combination must be measured separately.

Use the existing fixed experiment workspace, ccache and host paths file. From an
unchanged original source snapshot, qualify `control.toml` to record six genuine
behavioral failures, build `components.toml`, then build `integrate.toml`. Qualify
`qualify.toml` and `sanitize.toml` before timing. The shared reader targets reuse
the full reader suite with a topology-aware factory, including partial reads,
128 KiB per invocation, failures, cancellation, ordering and retained output.

`screen.toml` compares the exact original and five modes of one candidate image:
separate CPU5/I/O3, cached separate CPU5/I/O3, shared CPU5/I/O3, shared CPU8/I/O3,
and cached shared CPU8/I/O3. Each owns eight physical execution workers. The
logical CPU limits differ explicitly; this is a resource-policy diagnostic.
Both executors run mixed file and memory work with the original arrival schedule,
contexts, budgets, rows and retained-result assertions. Keep the original CPU
placement in the local paths file. Run and report through `scripts/experiment.py`.

The research-only `QUIXOTE_SHARED_CACHED_READS=0/1` selects blocking handoff or
cached reads once per process, from identical bytes. Invalid values fail. Linux
uses `preadv2(RWF_NOWAIT)`; misses and partial prefixes retain the existing async
I/O path. Apple has no immediate-prefix implementation in this prototype. The
memory path never consults the setting and provides an inactive-path control.

Freeze and independently verify source, exact native/sanitizer images, raw
receipts and measurements before pruning disposable sanitizer output. All
build, archive, profile and transfer processes must finish before measurement.
Qualify `restore.toml` after freezing to restore the original private ABI and
require the exact original image. Advance source timestamps on every replay.

The three-block screen does not replace either seven-block acceptance series,
original Acero/page controls, Apple qualification or installed-package checks.
Keep absolute times, CPU, both p99 definitions and adverse results. Evidence is
indexed in the research workspace's `quixote-shared-cached-20261102` note/results.
