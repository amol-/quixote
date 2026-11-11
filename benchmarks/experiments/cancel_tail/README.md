# External caller cleanup

This Linux diagnostic measures the first TLS destructor registered by the loaded
`libtbb.so` and relates its wall/CPU intervals to real cancellation cohorts.
It is a preload for research commands, not an engine dependency. Verify its
recorded module offset against `nm -C` on the exact loaded runtime. In the pinned
runtime, offset `18ac0` is `governor::auto_terminate(void*)`.

Use the existing experiment runner and host configuration. Add `tail_build`
inside the current experiment's installed-helper directory; keep the shared
build directory, ccache and Linux mold settings. `build-linux.toml` builds the
small helper and runs actual oneTBB work with tracing disabled/enabled. It checks
one caller cleanup, an unrelated pthread destructor and the thread return value.
Its first forwarding-only implementation fails the missing-callback assertion.

The trace path is absolute and new, selected by `QUIXOTE_TLS_TRACE`. Each callback
records native TID, key, monotonic begin/end, callback thread CPU and destructor
module offset. The original destructor is called once. Recording is bounded at
8,192 callbacks per process. Rows are written after the measured callback, so
the observer adds thread-exit work. Treat these captures as diagnostics.

`capture-linux.toml` pins the initial uncoordinated-submission source;
`gate-capture-linux.toml` pins the submission gate. Both execute the preserved
images with the same memory cancellation work and include plain-pool controls.
Their source and image pins deliberately prevent silently using another engine
revision. The raw receipts and CSVs retain normal completions as well as cancels.
The `worker-*` protocols qualify and measure the refinement that gates external
callers while allowing existing CPU workers to keep dispatching ready work.

Replay a capture directory with:

```sh
uv run --no-sync python benchmarks/experiments/cancel_tail/tls_trace.py CAPTURE_DIRECTORY
uv run --no-sync pytest benchmarks/experiments/cancel_tail/test_tls_trace.py -q
```

The replay validates the cancellation payload and matches callback intervals to
non-overlapping cohort lifetimes. It separates cancellation-return time from the
remaining tail and unions callback overlap, avoiding double counting parallel
cleanup. Callback CPU is the whole callback's CPU, not an inferred share of a
clipped wall interval. Keep this distinction when interpreting a tail.

Use `cancellation.toml` and `guard.toml` for normal, unprofiled comparisons after
all builds, captures and transfers finish. Never preload the observer there.
Keep first-cohort costs; warming them away changes the experiment. Qualification
uses the existing native/sanitizer/package slots, with the standard bounded test
runner. Preserve exact current SDK/probes, source, flags, failed calibration,
raw captures and results; remove duplicate and generated helper output after
verified capture. Current findings are in the research workspace's
`notes/quixote-cancel-request-tail-20261108.md`.
