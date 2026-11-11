# Direct worker ownership checks

Both production variants are rejected. The qualified collecting-correctness
parent is restored. The study and recovery index live in the sibling research
workspace at `notes/quixote-worker-check-20261107.md` and
`results/quixote-worker-check-20261107/`.

The variants replace ignored `WaitFor(0)` ownership checks with direct runtime
checks. `screen.toml` and `confirm-{a,b}.toml` measure the broad variant;
`narrow-screen.toml` and `narrow-{a,b}.toml` measure only the collecting change.
Keep the earlier writer control as well as the correctness parent. Small-query
recovery against the new timed guard does not establish improvement against
the earlier engine. Both variants repeat mixed-query latency misses.

`trace.toml` and `candidate-trace.toml` isolate Linux guard syscalls.
`trace-build.toml`, `observe.toml` and `replay.toml` qualify and measure the
existing tracer separately from unprofiled timings. Recording changes timing;
these captures do not replace acceptance matrices. `restore.toml` disables
tracing, rebuilds the parent SDK/probe and runs focused behavioral contracts.

Use `scripts/experiment.py qualify RECIPE --paths HOST --output OUTPUT` for
build/check recipes. Resolve host variables before launch. For measurements,
prepare every host/series with `run --prepare-only`, then execute unchanged plans
with `run --prepared`. Never archive, build, profile or bulk-transfer while
either host is timing. Central recovery inventories identify the canonical
images after duplicate per-matrix capsules are removed.
