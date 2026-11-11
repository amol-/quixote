# Locate admission and ready-task delay

Compare the exact normal reader with the certified scalar-Parquet reservation
experiment. The conditional-wake optimization was rejected; do not apply it.
Keep the normal runtime, pool, CPU/I/O limits, contexts, budgets and arrivals.

Reuse existing calibrated per-thread Linux CPU profiles, native Apple Time
Profiler, task-trace v3 and its strict replay. No new engine instrumentation or
production behavior is needed. Separate untraced binaries, trace-capable binaries
with recording disabled, query-only recording and full worker recording. These
are diagnostics and observer-cost checks, not performance acceptance.

1. Profile the exact untraced reservation image. Linux checks thread-sampling
   balance, runtime symbol identity, query results and image stability. Apple
   checks real native samples and the copied Mach-O UUID.
2. Qualify `trace-bound.toml`; preserve its probe. Apply the build phase of
   `stage-normal.toml`, qualify `trace-normal.toml`, and preserve that probe.
   Apply `stage-bound.toml` and requalify the bound source before observation.
3. For each backend and mixed/saturated case, run `observe.toml` with one
   diagnostic block. Set `capture_engine`, `capture_case`, `capture_q`,
   `normal_trace_probe`, `normal_trace_sha256`, `bound_trace_probe` and
   `bound_trace_sha256` in the ignored host paths file. Retain the original
   744 long queries and all 128 short arrivals. Capture under one shared lock.
4. Bind `capture_runs` to that matrix and check `replay.toml`. Replay must reject
   overflow, incomplete task/caller lifetimes, invalid CPU scopes or mismatched
   process receipts. Inspect admission, ready-to-submit, worker entry, full worker
   lifetime and caller CPU/non-CPU time separately. Never add overlapping spans
   and call the sum a critical path.
5. Freeze, verify and prune each completed matrix before the next case. Avoid
   accumulating full CSV captures. Run no builds/profiles/transfers during the
   observer-cost matrix. Restore trace-disabled native output with `restore.toml`
   and require byte equality with the original qualified reservation probe.

Use the evidence to choose a concrete implementation change. A favorable trace
or profile is not a speedup, and misses do not lower the original acceptance gate.

## Findings

Both hosts complete all 32 observer processes and 16 strict trace replays, with
the original work and no dropped events. Both source revisions pass eight native
tracing contracts and 36 replay-tool tests per host. The first qualification step
was misleadingly named queued-and-borrowed: it exercised the default mode only.
`public-probes.toml` explicitly checks both I/O modes before final restoration.

Query-only recording puts saturated long-query median admission at 10.68 ms
normal / 3.60 us bounded on Linux plain, and 7.56 ms / 0.92 us on M4 plain.
Saturated M4 short admission p99 falls from 1,191 to 15.6 us plain and 1,825 to
19.2 us TBB. Mixed admission remains in microseconds for both implementations.
The certificate addresses a real admission bottleneck; it does not explain all
mixed-query latency variation or establish the full performance target.

Use output-publication-to-caller-ready time for collection wakeups; the final
query-done-to-wait-ready interval is a different boundary. Linux full traces put
short ready-to-submit p99 below 108 us and publication wake p99 below 20 us.
M4 also retains worker non-CPU and caller-wakeup costs. Tracing materially changes
timing, sometimes in opposite directions; do not subtract an observer cost or
treat the single diagnostic block as an acceptance comparison.

Calibrated Linux CPU profiles put 76-79% of samples under cached positional
reads, with roughly 1% cumulative Pump cost. Native M4 plain spends 41.43% in
pread; TBB spends 23.22% in arena processing and 11.74% in swtch_pri. The M4
profiles use one caller, whereas Linux uses four plus short arrivals; these are
separate attribution studies, not cross-host CPU ratios. The evidence supports
investigating read/dispatch granularity and TBB idle CPU, without identifying a
unique cause or accepting a new policy.

The canonical note/index are `notes/quixote-reservation-delays-20261105.md` and
`results/quixote-reservation-delays-20261105/manifest.json` in the research workspace.
The overall goal remains open. No production change or new package qualification
is claimed by this diagnostic study.
