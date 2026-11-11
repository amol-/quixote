# CPU assignment rotation

This experiment rotates the selected query to the tail when assigning a CPU
context. Parallel completions update readiness without reordering the list.
When the last outstanding CPU assignment ends, preserve the existing yield to
queued peers. That boundary describes logical dispatch slots, not physical
worker settlement. No state fields, priority scans, memory grants, quantum or
public API change is added. I/O capacity/readiness remains unchanged; shared
query-list ordering follows CPU assignments.

Stage only on the qualified default SDK source, preserving the protected root
edits. Use the fixed native/sanitizer configurations, capped shared ccache and
`scripts/experiment.py`. Apply `integration.toml`, qualify `red.toml` against
the unchanged runtime, then apply `stage.toml` and qualify `qualify.toml` and
`sanitize.toml`. The real three-worker guard must fail before the runtime patch
and pass afterward on plain/TBB. Retain existing one-worker alternation and
scan-quantum checks; assignment-only rotation violates those contracts.

Freeze exact sources, images and receipts, then prune completed qualifiers
before `screen.toml`. It imports the established complete-query cases through
the shared runner and adds nullable one-worker cost. Exact default/matched
controls, original budgets/arrivals and held capacities remain explicit.
A promising screen still needs independent confirmations, original Acero/page,
installed C++/Python and embedding gates. Otherwise qualify `restore.toml` and
require the exact original query image. Qualification alone is not acceptance.

Results and disposition belong to the research workspace's
`quixote-dispatch-rotation-20261102` note and indexed evidence bundle.
All 216 screen processes validate, but Linux isolated memory CPU rises 9% and
mixed-query tails regress. M4 saturated TBB actual p99 improves at the median;
this does not offset the other costs. The policy remains experimental and the
exact original query images are restored on both hosts. No original-Acero or
installed-package performance gate is cleared.
