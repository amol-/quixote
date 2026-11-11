# Compact decimal Parquet writes

The private writer chooses INT32 for decimal precision1–9, INT64 for10–18 and
FIXED16 for19–38. Both DECIMAL annotations and precision/scale survive. Query,
sink and Arrow C Data buffers remain decimal128. Valid values are checked before
narrowing; null payloads are ignored. Integer-backed decimals use the existing
adaptive PLAIN/delta path. There is no new engine dependency or public option.

`qualify.toml` runs focused native writer/reader tests in an existing build.
`all-native.toml` and `all-sanitize.toml` run the full corresponding suites with
one-at-a-time linking/retirement. Use the host's native/sanitizer path files.
`package-{linux,apple}.toml` and `consumers-{linux,apple}.toml` reuse the established
installed-wheel and relocated SDK harnesses; prepare fresh output/check directories
and keep the locked uv environment, loader settings and fixed build caches.

`probe-baseline.toml` configures the common helper against the preserved
`collection_sdk`; `probe-candidate.toml` installs the current build into
`$work/compact-decimal-sdk` and configures the same helper against it. Both
exercise the decimal CLI and unchanged int64 modes through an independent Arrow
reader. Preserve each image before reusing the helper. The writer driver's last
optional argument selects decimal precision; omitting it retains int64 input.

`screen.toml` uses three blocks and compares old/new plain-pool writes plus
Arrow's parallel PLAIN and delta writers. All use two columns, 262,147 rows,
4 CPU workers, Zstd level1, 131,072-row groups, 8,192-row pages and16 timed writes
per process. Source construction, first-file validation and final Arrow schema/
value/null validation are outside the loop. Each loop closes the file before
returning. The cases include p9/p18 ramps and irregular data plus an inactive
int64 control. Qt has Q64/R128 MiB and one I/O worker; Arrow has no equivalent
budget knobs. Sampled live bytes and Arrow pool maxima are not comparable peaks.

Run confirmations with the same recipe and independent seeds, for example:

```sh
uv run --no-sync python scripts/experiment.py run \
  benchmarks/experiments/compact_decimal/screen.toml --paths PATHS \
  --output NEW_RUN --blocks 7 --seed 202611094001
uv run --no-sync python scripts/experiment.py report \
  benchmarks/experiments/compact_decimal/screen.toml --paths PATHS \
  --runs NEW_RUN --output NEW_REPORT --blocks 7 --seed 202611094001
```

`inactive.toml` retains a diagnostic comparison with the first candidate.
`profile-linux.toml` uses the maintained, calibrated per-thread sampler; profiled
timings are not confirmation data. This study does not replace the original
writer mixed-tail, reader, materialized-output or cancellation gates.
