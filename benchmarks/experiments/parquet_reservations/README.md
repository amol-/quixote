# Prepared reservations for scalar Parquet queries

Goal: release provably unused admission capacity for uncompressed numeric scalar
reductions. Keep Q, R, held results, worker limits and the original benchmarks.
This implements the prepared-reservation contract in `docs/design/engine.md`.
Work inline on the qualified normal-reader snapshot; preserve root research edits.

## Allocation bound

`ScanState::WorkingBytes(cap)` reports additional charged bytes after `Open`;
`cap` means no certificate. Only non-grouped scalar reductions consume this
certificate. Projection output can retain arbitrarily many input windows and
does not use it. Compressed selected columns retain Q: compressed length is not
a bound on decompressed pages. Unselected columns do not affect eligibility.

| Future allocation | Conservative bound |
| --- | --- |
| Input windows, refill overlap, current page, retained dictionary | Four full column ranges per selected column, maximum row group, per context |
| Decoded filter/output values and validity | One maximum numeric batch per selected/output column |
| Level/index vector growth | Three times a 32,768-row vector of each type per context |
| Cursor and filter/output descriptors | Exact fixed column counts per context |
| Expression/selection scratch | Existing saturating typed bound, including integer/decimal coexistence and growth |
| Scalar state and output | Per-context plus merged accumulators/decimal state, two output descriptor vectors, scalar buffers and one batch |

Already charged context/pipeline/scan descriptors remain in the reservation.
The resulting bound includes all future allocations, not just steady live bytes.
Validate ranges before converting their lengths to unsigned sizes. Saturation
retains Q; no estimate, reservation growth or waiting allocation is introduced.

## Execution

- [x] Add a real-reader guard that blocks I/O at Q=R=64 MiB and requires a
  Q=48 MiB short query to finish before release. Run it on the original reader
  and preserve the intended admission failure before implementing the bound.
- [x] Implement the private scan certificate and compose scalar scratch/output
  bounds. Prove progress, nullable/dictionary/ragged input, nested expressions,
  compressed ineligibility, cancellation drain and held-result admission.
- [x] Mutate the actual prepared scalar certificate to zero. Require an Internal
  bound error from real PMR allocation; restore and requalify the positive reader.
  Run native and fatal checks on Linux/M4 through the bounded runner, with actual
  C++/C entry points and loader checks. Python and installed packages remain an
  adoption gate; no new installed-package qualification is claimed here.
- [x] Compare the candidate with exact normal plain/TBB and preserved matched stock/page
  controls at unchanged work, budgets and arrivals. Keep CPU, both p99 measures
  and held capacities. A reservation change is not a memory-saving claim and
  cannot by itself solve an isolated query's throughput miss.

Use the shared experiment runner, fixed source/native/sanitizer trees, Ninja,
bounded ccache and Linux mold. Freeze source/images/commands/results before
pruning. Do not build, profile or transfer during unprofiled measurements.
Keep full goal acceptance open until every required comparison passes.

## Result: qualified experiment, not adopted

Linux and native M4 each pass 131 native and 131 fatal ASan/UBSan checks across
81 executable targets per suite. Both original admission guards fail as intended.
All four real-PMR under-bound checks per host pass; restoring the source
reproduces each original candidate probe byte-for-byte. Public C++ probes with
queued/borrowed completion and actual Arrow/TBB loader checks also pass.

The 64 MiB blocked-file guard now admits a 48 MiB short query before releasing
I/O. Compressed input keeps its full reservation. Nullable, dictionary, ragged,
nested-expression, cancellation/drain and held-result cases pass. This proves
admission progress; it does not prove lower peak working memory.

All 216 three-block screen processes validate (63 file and 45 memory per host).
Speed below is exact parent elapsed / candidate elapsed; CPU is candidate/parent.

| Host / executor | Mixed speed | Saturated speed | Isolated speed | Saturated CPU |
| --- | ---: | ---: | ---: | ---: |
| Linux plain | 1.010x | 1.045x | 1.003x | 0.970 |
| Linux TBB | 1.004x | 1.027x | 1.012x | 0.983 |
| M4 plain | 0.981x | 1.157x | 1.003x | 0.931 |
| M4 TBB | 0.983x | 1.142x | 1.002x | 0.914 |

M4 saturated throughput wins all three pairs on both executors. Mixed actual p99
still regresses: Linux plain 1.585x (scheduled 1.373x), and M4 TBB 1.226x
(scheduled 1.003x). Every M4 TBB mixed actual-p99 pair loses. The in-memory path
does not consume this new scan certificate, yet its Linux plain isolated speed
pairs vary from 0.881x to 1.121x. Keep absolute samples and inactive controls;
do not attribute every timing difference to the reservation change.

Held capacities match. M4 remains near parity with the matched Acero page source,
below the full 20% throughput target. Original legacy-protocol and two independent
seven-block confirmations remain required; these screens do not replace them.
Keep the candidate staged while resolving mixed latency, and retain the exact
qualified normal-reader parent. No default executor or public query API changes.

## Reproduce

Use the normal-reader parent source recorded in `baseline_acceptance`. Run the
build phase of `stage-tests.toml`, then qualify `red.toml` and freeze its original
source/images. Apply the build phase of `stage.toml`; qualify `qualify.toml`.
The mutation is a separate build phase (`mutate.toml`), followed by qualification
of `under-bound.toml` and `under-bound-sanitize.toml`, whose pins describe the
mutated source. Freeze those images, run `unmutate.toml`, and rebuild the positive
probe. Run `native.toml` / `sanitize.toml` through bounded `ctest`, using `--resume`
only for verified unchanged completed evidence. Check `probe.toml` and the
normal-reader loader recipe before either screen. Never edit source or config
while a matrix is running.

The research note and canonical evidence index are
`notes/quixote-parquet-reservations-20261105.md` and
`results/quixote-parquet-reservations-20261105/manifest.json` in the research
workspace. They preserve source, images, commands, failures, all pairs and
qualification receipts. Four pre-existing root production edits stay untouched.
