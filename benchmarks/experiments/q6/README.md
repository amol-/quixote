# Native exact-decimal Q6

`owning_q6_probe` compares the public Quixote query API with Acero over the
same four columns of a local Parquet file. Build the excluded target through
the existing `writer_compose/owning_probe` helper against a qualified SDK.
There is no engine or Dataset dependency added by this benchmark.

```sh
uv run --no-sync python scripts/experiment.py qualify \
  benchmarks/experiments/q6/native.toml --paths build/experiment-host.toml \
  --output build/q6-qualification
uv run --no-sync python scripts/experiment.py run \
  benchmarks/experiments/q6/screen.toml --paths build/experiment-host.toml \
  --output build/q6-screen
uv run --no-sync python scripts/experiment.py report \
  benchmarks/experiments/q6/screen.toml --paths build/experiment-host.toml \
  --runs build/q6-screen --output build/q6-report
```

Host configuration supplies the existing helper directory/toolchain and SDK,
`probe`, its `probe_sha256`, `collection_sdk`, its core `core_sha256`, the shipped
boundary `fixture`, and frozen `q6_input`. Reuse the experiment workspace and
bounded shared ccache. The recipe pins the ordinary SF0.1 file; the independent
answer is `11803420.2534`. Do not regenerate or substitute its data silently.
The hand-authored eleven-row fixture returns `19.0000`; the CLI guard covers
nulls, date/discount/quantity boundaries, repeated calls, one/four workers and
wrong-answer rejection for every backend.

The executable takes:

```text
owning_q6_probe ENGINE FILE ITERATIONS CPU IO CONTEXTS EXPECTED
```

- `plain` and `tbb` use the same prepared native query with Q8/R32 MiB.
- `acero` uses the official Parquet asynchronous batch generator with threaded
  decoding, 32K-row batches and one million rows of read-ahead.
- `acero-buffered` additionally enables Parquet pre-buffering on the configured
  Arrow I/O pool. Both controls use the same Arrow CPU pool for decode and Acero.

The benchmark prepares the logical query and footer before timing, warms twice,
then times execution instantiation and public completion. It retains every
scalar result and checks exact decimal128(38,4) values afterward. Scalar
conversion/checking and result release are outside the timer. Arrow has no
matching query/context budget knob; the probe reports that difference. Pool
peaks and final Quixote accounting are not comparable peak-memory measurements.
The reference does not perform Dataset statistics pruning.

Use `--blocks 7 --seed N` with two independent seeds for confirmations, and pass
the same overrides when reporting them. `report --baseline acero_buffered`
checks the other control; `--baseline plain` exposes TBB's tradeoff. The shared
runner preserves the actual image, command order, capacities and raw results.
These isolated prepared-Q6 cases do not replace the original mixed/saturated,
planning, cancellation or nullable-data performance gates.

`profile-apple.toml` runs the exact image under Time Profiler. Supply the image's
`probe_uuid` from `dwarfdump --uuid`. It validates all 4,098 results and compares
the copied image afterward. Analyze the exported XML with the maintained
`scripts/cpu_profile.py`; profiles cover the whole process and are not timing
acceptance evidence.
