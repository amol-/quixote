# Parquet cancellation controls

This benchmark compares Quixote plain/TBB collection with stock Acero and the
preserved checkpoint-20 page source. It computes `sum(x + y)` where `x < 512`,
skipping null expressions. A scalar oracle validates every normal completion.
The page control supports required PLAIN int64, including Zstd compression;
nullable and dictionary page input remain unsupported. Stock covers actual
nullable input too. These controls add no production dependency.

The stock reader uses 32,768-row batches, no pre-buffering and 1,048,576 rows of
read-ahead, matching the original tuned control. Compare both CPU/I/O splits,
5/3 and 7/1. The page source uses eight contexts with the unchanged external
research source files pinned by the qualification recipes.

Every caller registers its execution before the cancellation coordinator
requests its input stop token and calls `StopProducing()`. Completed races are
retained. Public plan completion and source cleanup are distinct observations:
reader, generator and counter owners survive CPU/I/O/CPU executor drain; output
and owners are then released, followed by another drain. `released_ns` includes
this source cleanup. `source_settlements` records pending work before and after
it. This is not a promise that a blocking read or codec can be interrupted.
Every cohort checks zero execution-buffer bytes and an independent retry; the
last check opens and runs the same file again. The failure contract exercises
dictionary rejection after source startup and verifies cleanup.

Use the shared runner with an ignored host configuration:

```sh
uv run --no-sync python scripts/experiment.py qualify \
  benchmarks/experiments/file_cancellation/probe.toml \
  --paths <native-host.toml> --output <new-qualification-directory>
uv run --no-sync python scripts/experiment.py run \
  benchmarks/experiments/file_cancellation/page-screen.toml \
  --paths <measurement-host.toml> --output <new-screen-directory>
```

`nullable-screen.toml` supplies the nullable cases without the page control.
`sanitize.toml` uses the matched instrumented SDK/compiler/runtime and runs both
complete probe contracts plus five focused engine tests. Restore the original
adapter-OFF sanitizer configuration afterward. `recheck.toml` rebuilds and
checks the already configured helper. Reuse that helper slot and preserve
selected images before changing its compiler or flags. Contracts use PyArrow
26.0.0 in the existing uv environment to write bounded temporary fixtures.

The screens use three randomized blocks, 32 cohorts per process, one/four callers
and a nominal 100 microsecond delay. Cancellation waits for registration, so
actual request lag is reported. Oracle validation warms the file. Acero builds
its logical/physical plan inside each call; Quixote reuses its prepared query.
Acero lacks the query budgets/context admission of Quixote, and its Arrow pool
is not comparable complete memory accounting. Cancelled work varies: process
wall/CPU include retries and validation and must not become throughput ratios.
These diagnostics do not replace two-series performance acceptance or the
original unchanged Acero/page throughput controls.
