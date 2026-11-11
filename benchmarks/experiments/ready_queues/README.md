# Runnable query queues

This experiment separates runnable CPU queries with no assigned task from those
that already have CPU work. The first queue takes priority; dispatch rotates
within each queue. Pending I/O has its own FIFO. Intrusive links and counts stay
under the runtime mutex, and the existing registry owns every queued query.
Admission and cleanup still scan that registry. The private QueryState layout
changes, so rebuild all dependent objects together.

Use the qualified default SDK source and existing native/sanitizer configurations.
Preserve the protected root edits. Apply `integration.toml`, then qualify
`red.toml`: first-CPU progress must fail on both unchanged executors, while
cancellation and early/duplicate-wake lifetime checks pass. Save the unchanged
runtime header/source in the workspace's `ready-queues-parent` directory. After
freezing the red source and images, apply `stage.toml` and qualify `qualify.toml`
and `sanitize.toml`. The first-CPU test must now pass, alongside the existing
one-worker, failure, backpressure, C-consumer and shutdown checks.

Freeze source, exact images and qualification receipts, then prune completed
qualification executables before running `screen.toml`. It uses the established
eleven shared cases plus nullable one-worker cost, with original budgets and
arrival schedules. Complete all builds and transfers before timing. A promising
screen needs independent confirmations and the original Acero/page and installed
consumer gates; qualification alone is not acceptance. A rejected candidate is
preserved before qualifying `restore.toml` and comparing the original image.

For phase attribution, start with the untraced candidate and qualify `trace.toml`
once. It preserves that image before enabling the existing observer. Its separate
two-case screen compares untraced, compiled-but-disabled and recording modes.
Point the host's `runs` path at that screen, then check `trace-replay.toml` to
join every capture to its process receipt. Observer timings do not replace the
unprofiled screen. Freeze captures before qualifying `trace-off.toml`, which
requires the exact untraced candidate image again.

Use `scripts/experiment.py` for every step. Sync the complete managed source
toolkit to the Apple host, including imported cases and runner modules. Local
host configuration owns paths. Results and disposition belong to the research
workspace's `quixote-ready-queues-20261102` note and evidence bundle.

The first screen improves mixed memory throughput and CPU use on Linux/M4, but
saturated short-query latency still misses the gate. Recording changes those
tails substantially, so the captures do not establish the unprofiled cause.
Keep the queue candidate experimental while investigating its composition with
bounded prepared reservations. Neither an Acero/page nor installed-package
performance gate is cleared by this screen.
