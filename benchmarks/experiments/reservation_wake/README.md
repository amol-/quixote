# Avoid unnecessary prepared-reservation dispatch

Hypothesis: a reservation decrease calls `Pump` even when no query is waiting
for admission. Skip that extra scheduling pass when it cannot grant admission.
This is not yet an explanation of the preceding experiment's mixed-tail losses.

The guard runs two real CPU workers. A long query owns the entire 64 MiB
reservation and waits before preparation. Queue a 48 MiB scalar query, then
let the long invocation lower its bound. Hold that invocation before completion.
The short query must return 7 on the other worker before the long invocation
is released. The long invocation also allocates through the real PMR budget.
Deleting the restriction's admission wake must fail this progress check.

Keep the exact qualified reservation parent and original normal/page controls.
Qualify both executors and both hosts before paired timings. Do not change
budgets, arrivals, contexts, workload size or acceptance thresholds. Keep the
candidate staged unless its qualification and performance evidence support adoption.

## Result: rejected; restore the qualified reservation parent

Both hosts pass 18 focused native and 18 fatal ASan/UBSan checks, plus two public
C++ probe-script checks. The original wake passes the queued-query guard.
Removing it fails both backends as intended, after draining accepted work.
The conditional wake also passes. These are focused checks; they do not renew
the parent's full suite, installed SDK or Python-wheel qualification.

All 216 three-block screen processes validate. Speed is parent elapsed divided
by candidate elapsed; tails are candidate divided by parent. The parent here is
the certified-reservation implementation, not the earlier normal reader.

| Host / backend | File mixed speed | File saturated speed | Mixed actual p99 | Mixed scheduled p99 |
| --- | ---: | ---: | ---: | ---: |
| Linux plain | 1.029x | 0.982x | 1.345x | 5.264x |
| Linux TBB | 1.042x | 1.046x | 0.964x | 1.041x |
| M4 plain | 1.004x | 1.000x | 0.870x | 0.999x |
| M4 TBB | 1.013x | 1.016x | 1.056x | 1.004x |

Linux plain mixed actual p99 pairs are 1.345/6.604/1.001; absolute candidate
samples are 183/1,287/120 us versus 136/195/120 us. M4 materialized-memory plain
mixed actual p99 is 1.281x, and TBB saturated actual p99 is 1.153x. Scheduled M4
tails are almost unchanged. Keep the absolute samples and every adverse block.
These observations do not prove that the conditional wake caused the losses.

M4 file throughput remains below the 1.20x page-control target: plain is
1.001-1.025x and TBB 1.042-1.066x. TBB CPU is still 1.116-1.265x that control.
Held capacities match. This is no qualifying memory saving or full acceptance.
Skipping this pass does not explain or resolve the preceding latency concern.
Retain the progress test and patch as evidence; restore the exact parent runtime
and verify its original probe bytes. Use existing task-phase tracing and qualified
CPU profiling before selecting another scheduler change.

## Reproduce

Start with the preceding reservation source and apply `registration.patch`,
copying `test.cc` and `tests.cmake` into the matching experiment directory.
`parent.toml` qualifies the original wake. The build phase of `stage-red.toml`
applies the actual lost-wakeup mutation; `red.toml` requires its intended failures.
After freezing those images, the build phase of `stage-green.toml` restores the
original and applies the conditional wake. Run `qualify.toml`, `sanitize.toml`
and `probe.toml` before `file-screen.toml` / `memory-screen.toml`.

Freeze the candidate and raw results before running the build phase of
`stage-parent.toml`. `restored.toml` checks progress and byte equality with the
preserved qualified reservation probe. Never combine a source-mutating build
phase with a check phase pinned to its pre-mutation bytes.

The research note is `notes/quixote-reservation-wake-20261105.md`; the canonical
index is `results/quixote-reservation-wake-20261105/manifest.json` in the research
workspace. The overall goal and performance gate remain open.
