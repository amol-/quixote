# Native worker scaling

The qualified cached-read/queue candidate slows down on M4 when memory-only
work moves from CPU5/IO3 to CPU7/IO1. Keep its exact executable and source.
Use the existing native profiler to separate kernel work, allocation/accounting
and runtime costs before choosing an engine change.

Run `observer-control.toml` first, without overlapping builds, profiles or
transfers. It retains the original single-caller 4M-row materialized projection,
eight contexts and Q512/R1024 budgets. Increase only the query count to 4096
for sample coverage. Compare three paired blocks at the two eight-worker splits.
These are observer controls, not replacement acceptance tests.

Then run `profile-apple.toml` in order 5,7 / 7,5 / 5,7. Host configurations set
`cpu` and `io` to 5/3 or 7/1. Capture into distinct output directories using the
same launch path. Preserve target results, native UUID, CPU samples and source
pins. The shared CPU parser reports whole-process weights and per-core samples;
percentages and inclusive stacks do not establish exclusive critical-path cost.
Keep profiled elapsed times separate from unprofiled evidence.

Replay saved exports with `callers-apple.toml` to retain each leaf's nearest
caller in the qualified image. The return address and load-relative offset
distinguish mutex sites within one compiled function. The parser's
`--caller-image UUID` option preserves per-core weights and unknown addresses;
unattributed samples remain explicit. Inlined caller names alone may not identify
which object owns a mutex, so inspect the recorded addresses in the exact image.

Use `scripts/experiment.py` for capture, replay, verified freeze and pruning.
Keep host paths local and sync the complete managed tool source to the Mac.
