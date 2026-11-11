# Executor-queued CPU work and query fairness

The current candidate tracks accepted CPU callbacks until worker entry, keeping
them visible to another query's cooperative yield check. Core has no TBB
dependency. The original backend and dispatch depth are unchanged.

Use `scripts/experiment.py qualify queued-native.toml --paths HOST --output OUT`
for focused native contracts and the installed public query probe.
`queued-screen.toml` compares the qualified parent and candidate on both CPU
backends with seven shared cases from `cases.toml`. Prepare both hosts with
`run --prepare-only` before starting either with `run --prepared`. Do not build,
profile, archive or transfer during unprofiled timing.

`queued-red.toml` reproduces the missing-visibility failure using its matching
frozen source. The other native/red recipes refer to the earlier capacity
variant; their source pins intentionally reject the current code. The
cached-capacity diagnostic cannot satisfy live host-limit changes and must not
ship. Its screen separates lookup cost from dispatch policy; profiling does
not replace unprofiled results.

Qualification and performance acceptance are separate. Read the sibling
research record `notes/quixote-effective-workers-20261107.md` for current
results, unresolved gates and exact recovery artifacts.
