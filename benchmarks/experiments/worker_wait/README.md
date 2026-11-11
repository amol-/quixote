# Reject collection from runtime workers

A producer runs on an I/O worker. Calling a child query's blocking `Collect()`
on that runtime must reject before starting the child. Otherwise one I/O worker
waits for itself, and extra workers can consume the child before rejection.
Calling `Finish()` on an already-ready collection from a worker must also leave
the output available to its external consumer.

The native lifecycle tests exercise both cases through real producer callbacks,
with plain and TBB CPU backends. The Python lifecycle tests use imported C Stream
callbacks, verify no child pulls, and collect that child successfully afterward.
External cancellation bounds the original single-worker reproduction.

Use `scripts/experiment.py` with the ignored host configuration. `native.toml`
qualifies the focused contracts and installed public probe; `native-suite.toml`
and `sanitize-suite.toml` run bounded full suites. The wheel and consumer recipes
reuse the installation qualification slots. No new executor, query API or
performance policy is introduced.

Historical RED recipes require their matching frozen source, identified in the
research record. `green-source.tar.zst` contains the completed fix and guards.

The research record is `notes/quixote-worker-wait-20261107.md` under the sibling
research workspace, with manifests and receipts in the matching results folder.
This increment makes no throughput claim and leaves the Acero performance gates
open.
