# Plain-pool task notification

The normal-runtime reader's native M4 profile attributes about a third of running
sample weight to mutex/condition-variable paths. The matched Acero page control
has much less synchronization weight. Positional reads remain expensive in both.
These samples identify a testable boundary; they do not establish that the plain
pool alone causes the whole-query gap.

Use the existing source/native/sanitizer workspace. Preserve the exact normal
reader and Acero/page images. No scheduler, admission, reader or kernel change.
The plain pool serves I/O for both backends, so TBB file execution is affected
too. Its memory-only workload supplies an inactive-I/O control.

## Implementation and checks

- [x] Add a public-behavior executor guard: closing with running and queued
  accepted tasks must drain all work and captures, reject subsequent submissions
  and wake every idle worker. Run it on the unchanged plain/TBB implementations.
- [x] Replace only the plain pool's ready condition variable with a bounded
  counting semaphore. Each accepted task posts one token; Close posts one exit
  token per created worker. Pop the existing FIFO under its mutex. Preserve
  borrowed work and final-capture settlement, and retain the idle condition
  variable for Drain and borrowed-work retirement. Reject impossible semaphore
  capacities before launching workers.
- [x] Reuse existing executor, lifecycle, cancellation, parallel, query and scan
  checks on Linux/M4, then fatal sanitizer checks. Validate queued Close and
  small/final capture release. No test asserts a particular synchronization
  primitive. API behavior is unchanged; the existing contracts are characterized
  before changing the mechanism rather than inventing a functional failure.
- [x] Build an untraced candidate in the fixed tree. Compare against the exact
  parent, original controls and matched Acero/page at unchanged work/resources.
  Include isolated, mixed and saturated admission, CPU, both p99 measures and held
  capacity, plus memory controls. No build/profile/transfer overlaps timing.
- [x] Preserve adverse results and exact artifacts. Adopt only after complete
  qualification and the original performance gates; otherwise restore the exact
  parent. Keep the full goal active.

The production pool is unchanged. The overall goal and original Acero/page
acceptance criteria still apply.

## Result

Reject the semaphore candidate. Each host passes 66 focused native and all 115
fatal ASan/UBSan checks, public C++ probes with queued/borrowed I/O, and actual
Arrow/TBB loader checks. All 252 three-block screen processes validate.
Speed is parent elapsed divided by candidate elapsed:

| Workload | Host/backend | Mixed | Saturated | Isolated |
| --- | --- | ---: | ---: | ---: |
| Parquet | Linux plain | 1.012 | 0.973 | 1.004 |
| Parquet | Linux TBB | 1.050 | 1.016 | 1.039 |
| Parquet | M4 plain | 0.883 | 0.870 | 0.877 |
| Parquet | M4 TBB | 0.989 | 0.996 | 0.993 |
| Materialized memory | Linux plain | 0.954 | 0.900 | 0.926 |
| Materialized memory | Linux TBB | 1.064 | 0.973 | 0.998 |
| Materialized memory | M4 plain | 0.976 | 0.989 | 0.988 |
| Materialized memory | M4 TBB | 0.988 | 1.001 | 0.989 |

Apple plain Parquet CPU rises 23–26%; Linux plain memory CPU rises 5–11%.
Held capacities match. These losses reject adoption despite favorable individual
latency ratios and some Linux TBB wall times. TBB memory performs no query I/O;
its varying Linux pairs also caution against attributing every median change to
pool notification. The profiles identify expensive boundaries, not a proof that
replacing a condition variable makes them cheaper.

The exact M4 candidate profile validates 8,192 queries and its Mach-O UUID.
It records 113.047 process CPU seconds and 105.354 sampled running seconds,
versus 87.886 and 82.530 for the earlier parent profile. Semaphore backoff callers
account for 5.924 sampled seconds in clock reads; wait/wake and runtime mutex
paths also remain substantial. These profiles locate activity, not exclusive
critical-path time or a second unprofiled comparison.

Both hosts restore the pool byte-for-byte and rebuild probes identical to the
preserved reader parents. Restored executor contracts and queued/borrowed public
probes pass. The close guard stays. Sources, images, profiles, failures and raw
timings are frozen under `quixote-pool-notification-20261105` in the research
workspace; completed qualification and profile output is pruned after verification.

## Reproduction

Recover the normal-lookahead source and exact controls from its verified
capsules. Run `stage-tests.toml`, then qualify `contracts.toml` with the parent
pool hash. Freeze those images before applying `stage.toml`. Qualify
`qualify.toml`, run `sanitize.toml` with the runner's bounded `ctest` action, and
qualify `probe.toml`. Preserve a separate candidate image and its hash in the
host configuration; do not overwrite the normal-reader control.

Use `file-screen.toml` and `memory-screen.toml` with the same configuration.
Report both backends against their own reader parent and the Acero controls.
After freezing the candidate source, images and results, run `restore.toml` and
qualify the parent contracts and untraced probe again. The new close guard stays;
the production pool must return to its exact prior hash. Recovery must advance
input timestamps before rebuilding.
