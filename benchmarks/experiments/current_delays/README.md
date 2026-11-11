# Current C39 admission, readiness and cancellation

Recover the exact C44 tracing SDK after checking its 110 compiled source hashes
against the owning checkout. `qualify.toml` relinks only the reader helper and
runs its full contracts. Freeze the traced reader and restore the ordinary helper
with `restore.toml` before timing. Native/sanitizer engine caches stay unchanged.

Prepare both hosts with the shared `scripts/experiment.py` runner before any
measurement. `memory.toml` and `parquet.toml` retain the original mixed/saturated
work, resources, arrivals and held output. Two diagnostic blocks compare normal,
compiled-but-disabled and query-only recording for plain/TBB. Replay query phases
before choosing the full-task observations in `*-tasks.toml`; those use one
bounded block and a disabled control to measure readiness/dispatch separately.

`cancel.toml` retains 32 single-caller Zstd cohorts at the original 100 us nominal
delay, with all four observer modes in two blocks. Its full-task scopes address
the repeated release gap from C46. Thirty-two-sample p99 is a maximum; recording
changes work progress and tail ranks. Keep the unrecorded evidence. Zstd scopes
include workspace setup, and a worker CPU bound does not identify instructions.

Use `scripts/task_trace.py --receipt` to check PID, native thread ownership,
completion, clocks, cancellation, accepted-work markers and overflow. Do not add
overlapping spans or different queries' percentile values into a critical path.
No build, profile, archive or transfer may overlap unprofiled timing.

Current source, exact images/flags, calibration and capture/replay records are in
the research workspace's `results/quixote-current-delays-20261110`; its note
records findings and limits. Large task captures have individual capsules so
replay needs only one unpacked trace. The recovered SDK retains its original
capsule. Remove verified working/transport duplicates after relocation replay.
This diagnostic study changes no engine policy or default and accepts no speedup.
