# CPU submission outside the runtime mutex

Implement this experiment inline under the approved engine design and #n7jr.
Keep the protected root edits and original engine archives unchanged.

The current runtime reserves CPU work and calls the executor's Submit while
holding its mutex. Submit can wake a worker which immediately needs that same
mutex to enter Run. Source establishes this overlap; it does not establish its
cost. Prior semaphore, shared-worker, local-successor and I/O publication studies
do not test moving this submission boundary. The earlier queued-read gate cannot
simply be removed without breaking real pending-read progress guards.

Reserve CPU ownership and refresh ready queues under the mutex, then submit
without holding it. Retain an additional pending lease until Submit returns,
including callback-capture release. Otherwise an early-completing callback can
finalize its query while the submission still uses its registry entry. Restore
the lock before rollback and preserve first-error cancellation. Move only CPU
submission: I/O's final retirement/replace transition must remain locked.
Keep worker counts, queue order, row turns, admission, kernels and public APIs.

- [x] First fail real plain/TBB cancellation progress guards while a wrapper
  pauses the backend submission. Always release controlled work before asserting.
  This characterizes a new boundary contract, not an observed production stall.
- [x] Implement the CPU unlock plus submission lease in candidate_runtime.cc.
  Test early completion, held context ownership, cancellation plus rejection or
  throw, and subsequent-query progress. Mutate away the lease and require the
  early-completion guard to fail before restoring the positive source.
- [x] Link only the replacement runtime object with the existing qualified
  core/pool archives. Reuse runtime, query, cancellation, lifecycle, parallel,
  executor and read-continuation/retirement checks. Native and fatal sanitizer
  runs use the shared bounded runner on Linux/M4; no engine archive is rebuilt.
- [x] If those pass, compare complete queries against matched-parent and exact
  original images, with original work/budgets/arrivals and both executors.
  Preserve CPU, short tails and materialized-memory controls. A screen is not
  original Acero acceptance or package qualification. Retain adverse results.

Use the existing experiment workspace, Ninja, ccache and Linux mold. Capture
selected sources, flags, measured images and receipts; retire passing ordinary
images after complete suites. Do not archive builds or environments, run another
package matrix without a useful result, or change the historical retention rule.

## Result: promising on M4's plain pool, still staged

Both real backends fail the controlled parent cancellation check on Linux/M4.
The candidate passes 28 native and 28 fatal ASan/UBSan checks per host, covering
the new submission contracts and existing runtime/query/read contracts. Removing
the submission lease fails the early-finalization check on Linux. These guards
characterize submission lifetime and responsiveness; they do not establish a
production stall or explain benchmark costs.

The 216-process whole-query screen includes original, relinked-parent and
candidate images on both backends and hosts, in three randomized blocks for
each of Parquet and materialized memory. M4 plain Parquet speed ratios versus
the relinked parent are 1.114 isolated, 1.118 mixed and 1.120 saturated, with
roughly 5–6% less CPU. M4 TBB gains are only 1–2%. Linux TBB mixed Parquet is
0.842x with 1.197x CPU, and other cases include adverse tails. Original versus
relinked-parent variation is substantial on Linux, so preserve both controls
and the individual pairs. This is an exploratory screen, not Acero acceptance.

Linux timings use the original `taskset -c 0-63` placement. The immediately
preceding read-layout and reduction-alias diagnostics used the narrower local
configuration; their ratios are not directly comparable to this screen.

The first GCC sanitizer sidecar used -O1 against existing Debug -O0 archives.
A diagnostic link map identifies an unresolved weak libstdc++ string helper
pulling the old runtime object and causing duplicate definitions. Matching -O0
resolves the link; all 28 checks then pass with mold. M4's qualified LLVM 21
sanitizer sidecar passes at -O1. Actual loader receipts identify that sanitizer,
the selected TBB runtime and Arrow for the optional control/adapter path.

Keep the candidate outside production. Before extending the screen, distinguish
the Linux submission cost from relink/layout and host variation. The extra
mutex reacquisition is a hypothesis, not a measured cause. No new SDK/wheel
matrix or engine archive rebuild was needed. Sources, failure images, commands,
flags and raw results belong to `results/quixote-submit-unlock-20261106` in the
research workspace; ordinary passing-test images are retired under the existing
policy.

`profile-linux.toml` reuses the calibrated per-thread sampling adapter and exact
libc symbols for four mixed-file diagnostics. All work validates and sampled
CPU tracks query CPU closely. The TBB comparison reverses the initial loss;
roughly 75–80% of sampled CPU is in read syscalls, with much smaller runtime
and yielding scopes. Single profiled processes do not resolve the unprofiled
regressions. Repeat unchanged images before another implementation change.

An independent seven-block Linux mixed-file repeat validates 42 more processes.
TBB is near parity against the untouched original (0.997x speed, 1.006x CPU),
but plain is 0.945x with 1.060x CPU and 1.056x actual p99, winning throughput in
only two of seven pairs. Keep that original comparison as well as the relinked
parent reports. This repeat covers one case and does not qualify the full gate.
The candidate remains staged; investigate the plain submission/read interaction.

## Linux read and placement diagnostics

`reads-linux.toml` traces the three unchanged plain images with expanded iovec
arguments. `reads-analyze-linux.toml` reprocesses the completed captures without
repeating them. Each 32-query process returns exactly 2,282,485,264 file bytes,
including setup and validation, with no errors/short reads. Each has 132 pread64
calls for setup/metadata; cached data uses 16,963 / 16,966 / 16,984 preadv2 calls
for original/parent/candidate. Read slicing varies under the existing byte
budget, so equality of call counts/request-size histograms is not an invariant.
Keep the failed equality diagnostic. It does not indicate extra bytes or
payload fallback reads in the candidate. The first capture omitted strace -v;
its abbreviated iovecs are correctly rejected and retained separately.

`resources-linux.toml` records GNU time counters on full mixed work, then changes
placement to eight cores sharing one L3 cache as a diagnostic. That reduces CPU
substantially in all images and cannot replace original 0–63 acceptance. Perf
hardware events are denied by the current host policy; no host policy changes
are made. Whole-process counters include setup/validation and are not engine
retained-memory or query-window CPU splits.

`placement-linux.toml` uses installed pidstat, not a new observer library. All
three 8,192-query processes validate, with 128 short results each. The five busiest
threads average roughly 97% CPU; one-second last-CPU samples show frequent
cross-L3 moves in every image, without establishing a candidate-specific
migration increase. Samples are lower bounds on transitions, not complete
migration counts. No cause or production affinity policy follows. Read/placement
evidence is indexed separately in `results/quixote-submit-read-dispatch-20261106`
in the research workspace; prior measured images are referenced, not duplicated.

Use `scripts/pidstat_report.py RECEIPT --topology CPU_TO_L3_JSON --workers 5`
through uv to reproduce the worker summary. `placement-report-linux.toml` runs
the real records and checks their literal observed totals. Its five CLI contracts
cover process-total exclusion, returning to an earlier CPU/group, failed/empty
observations, missing topology and invalid worker counts. A distinct-group-count
mutation fails the return-move guard; restoring the positive script passes.
