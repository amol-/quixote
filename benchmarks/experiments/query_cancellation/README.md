# Busy-query cancellation

This study measures cancellation of prepared in-memory projection and warm-file
Parquet sums, including Zstd and admission pressure. It changes the research
probe and trace analysis, not the engine's cancellation policy or public API.

`--cancel-after-us=N` runs cohorts of actual collecting callers. Each caller
announces after query registration, then immediately finishes collection.
`iterations` counts cohorts; `clients` counts queries per cohort. The receipt
keeps normal completion races as well as cancellation, request/observation/release
timestamps, independent-session retries and reuse of the cancelled session.
Zero working, reserved and held bytes are required after each released cohort.

Use `scripts/experiment.py` with the ignored host configuration:

```sh
uv run --no-sync python scripts/experiment.py run \
  benchmarks/experiments/query_cancellation/screen.toml \
  --paths <host.toml> --output <new-screen-directory>
```

The recipes separate three kinds of evidence:

- `screen.toml`: three ordered blocks, six cases, plain/TBB, 32 cohorts per
  process. These normal images supply cancellation latency samples.
- `trace.toml` and `replay-{linux,apple}.toml`: eight cohorts per case and backend;
  replay joins callers to query generations and distinguishes admitted work,
  pending tasks, active invocations, logical drain and final owned worker markers.
- `calibration.toml`: 64 complete queries per process on two shapes, using normal,
  compiled-but-disabled and recording images. This single-block calibration
  exposes observer perturbation; it cannot be subtracted from cancellation times.

Cancellation stops variable work, so reports deliberately omit throughput and
CPU speed ratios for cancellation matrices. An active I/O invocation is not
proof of blocking inside a storage syscall. Worker markers exclude later TBB
runtime instructions. Eight-cohort diagnostic p99 is effectively a maximum.

`probe-*`, `sanitize-*`, `trace-build-*`, `tools.toml` and `restore-*` qualify
the actual probe, instrumented adapter, analyzers and restored normal flags.
Run build/check phases through `qualify`; do not overlap builds, profiling,
transfers or archiving with unprofiled measurements on either host.

Results and limitations are recorded in the research workspace's
`notes/quixote-query-cancellation-20261107.md`; selected evidence is under
`results/quixote-query-cancellation-20261107`. The failed first registration
gate remains preserved. Matched Acero cancellation controls, repeated physical
drain measurements and the full performance gate remain open.
