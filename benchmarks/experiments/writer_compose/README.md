# Production writer composition

`controls-probe.toml` builds one mixed-workload executable against the existing
installed SDK and checks its real CLI. Arrow PLAIN and delta writers share
their CPU pool with Acero short queries. `controls-mixed.toml` keeps the frozen
Quixote mixed image as `writer_mixed` and uses the new `arrow_mixed` image only
for the reference modes. `current-screen.toml` uses the existing isolated writer
probe for all four modes. Supply image hashes and SDK paths through the ignored
host configuration; no full engine build or new Python environment is needed.

Run both measurement recipes with `--blocks 7` and two independent `--seed`
values for confirmation. Prepare every image pool with `--prepare-only` before
starting `--prepared` timing. Keep page encodings/file sizes and both actual and
scheduled short-query p99 explicit; sampled working bytes and Arrow pool peaks
do not have comparable coverage. The numeric ramp cases do not qualify other
data distributions. `current-probe.toml` pins the historical parent mixed source;
use `controls-probe.toml` for the maintained reference implementation.

The same executable accepts `short ENGINE ITERATIONS WORKERS NULLABLE` for
prepared 64-row SUM(x) repetitions (`plain`, `tbb`, `acero`). It retains at most
128 outputs and validates all of them before release. `wall_s`/`cpu_s` cover the
calls; outer counters also include validation and release. One warmup precedes
timing. `prepared-short.toml` compares this serial service path; it does not
replace the mixed-arrival gates. `QUIXOTE_SHORT_PROFILE` selects a new absolute
profile file when the qualified profiler is preloaded for a separate run.

`background.toml` tests active-write interference with the original caller
arrivals. `QUIXOTE_WRITER_BACKGROUND=0` omits timed writes while keeping the
warmup file and short queries. JSON separates actual and requested iterations.
ON/pure arrivals must all overlap writing; OFF arrivals must not. Total long
work differs, so its speed and process-CPU ratios are not performance gains.
Keep the original C32 images alongside the current ON/OFF image: changes to
the probe itself can move tail observations.

The `bytes-*` recipes qualify the private encoded `ByteBuffer` with the existing
native, sanitizer, SDK and wheel slots. It replaces completed-chunk PMR vectors
with move-only storage and initialized-prefix views; numeric scratch and delta
APIs keep their existing containers. The real ownership/budget guard precedes
the representation change. Both hosts pass full native/sanitizer and installed
gates. Two seven-block orders lower noisy Linux writer CPU by 21.1–23.5%; Apple
is essentially flat. Mixed tail results and original engine gates stay scoped
in `notes/quixote-writer-bytes-20261107.md` in the research workspace. Reuse its
exact parent/current images and recovery index rather than relinking a slower
control or copying generated trees.

The `chunk-*` recipes study PMR byte-buffer growth against the current installed
SDK. The existing `owning_probe` module provides excluded `owning_write_probe`
and `owning_write_mixed` targets using the maintained benchmark mains. Reuse its
fixed helper tree; ordinary query-probe builds do not link these targets.
Explicit bulk relocation reduces noisy-write Linux CPU, but repeated mixed-tail
losses reject the trial. Parent engine sources and all helper images are restored
on Linux and Apple. Recovery references and adverse results are in
`results/quixote-writer-chunks-20261107/index.json` in the research workspace;
see its matching note before revisiting the idea.

The bounded nullable writer is now in `src/parquet`, with its prefix, codec and
small-budget regressions in the native/Python suites. With the filtered-collection
port, the owning checkout passes 50 native and 50 fatal sanitizer checks on Linux
and M4; installed TBB-enabled wheels pass 285 plain-pool checks (one TBB-absent
check deselected), 286 TBB checks and 286 with an alternative runtime per host.
A composition with the qualified normal
research runtime passes the full installed SDK/wheel matrix on Linux and M4:
144 verified artifacts and 286 Python checks in each Parquet backend/load-order
configuration per host. These are separate source compositions. Original controls
and the four pre-existing runtime/scan/corpus edits remain unchanged.
The default executor stays plain; original Acero and mixed-tail acceptance remain
open. See `notes/quixote-writer-bounded-installed-20261106.md` in the research workspace.

`workers.toml` changes the configured worker count from four to three with the
same exact images, four contexts, one I/O worker, data and four-core placement.
The three-block Linux screen validates 48 processes and 6144 short sums. Plain
required throughput improves about 17% with about 20% less CPU; TBB CPU is nearly
unchanged. The actual executor calibration explains an important limit: with
four allowed CPUs, three- and four-slot TBB arenas both peak at three workers.
With five allowed CPUs, they peak at three and four. Native M4 detects ten and
reaches three/four/five for the corresponding arena limits. Thus the earlier
fifth-CPU diagnostic also changed available TBB workers. Keep explicit runtime
bounds and the plain default; do not infer a global reserve-one-worker policy.
See `notes/quixote-writer-worker-budget-20261106.md` in the research workspace.

`caller_cost.cc` measures caller CPU and runnable-queue waiting without the full
task recorder. `caller_wait.h` opens schedstat on each caller before the start
latch; its parser rejects incomplete counters. First qualify `caller-calibration.toml`
on one CPU with busy, contending and sleeping callers. Then stage the isolated
main/header in the existing overlay and compare original/bounded writers with
observation disabled and enabled, retaining their exact pure controls. Report
the observer's outer timestamps and padding: CPU/run-queue counters have
slightly different read windows, and unassigned wall time is signed and does
not uniquely identify blocking. Keep the shared mixed main and engine unchanged.
The shared runner validates observed samples and preserves joint components
for the slowest calls; marginal p99 components must not be added together.
The Linux screen, observer repeat and CPU-headroom diagnostic validate 120
processes and 15,360 short sums. Median observer CPU changes stay within 1.4%
in the repeat, but tails remain perturbed. A fifth allowed CPU helps plain
tails while raising TBB CPU by 31–33% without a throughput gain. Calibrated
whole-process profiles put most of the extra sampled CPU in TBB backoff/yield,
with query-task CPU nearly unchanged. This is Linux diagnosis, not acceptance
or a production affinity policy. The ordinary main and default engine remain
unchanged. See `notes/quixote-writer-caller-cost-20261106.md` in the research
workspace. `caller-profile-linux.toml` starts profiling only in the benchmark
process, while GNU time independently records its full process CPU scope.

The `block_values` follow-up replaces repeated row-limited gathers with a
selector bounded by output capacity. It returns both values written and input
rows consumed, stops when the output fills, and does not rewrite definition
bits already produced by the count pass. The AVX2/NEON store primitive remains
shared with the original full-page compactor. No page, queue or scheduler
quantum changes. Qualify literal prefixes, zero capacity, null/absent bitmaps,
unaligned values, offsets, exact-sized input and destination sentinels through
native/portable/fatal checks before the existing full writer checks and timing.
The Linux isolated screen is close to the original writer, and two seven-block
mixed series keep throughput/CPU close. TBB actual p99 remains unresolved:
paired ratios reverse, while absolute process-p99 medians rise in both series.
The full staged writer now passes plain/TBB native and fatal ASan/UBSan checks
on Apple Silicon, along with native/portable selector checks. The linked cursor
calls the NEON selector. The old full-page writer fails the same 128 KiB nullable
budget fixture that the bounded writer passes; Zstd uses 256 KiB. Two explicit
fixture casts fix Clang's narrowing error, with a focused Linux writer rerun.
Owning-checkout Apple packages and the original Acero acceptance remain open.
See `notes/quixote-writer-bounded-apple-20261106.md` in the research workspace.
`bounded-apple-probe.toml` qualifies the existing probe and actual TBB load;
`bounded-apple-screen.toml` compares the pre-study full-page writer, a relink
against the new codec and the bounded writer using the existing eight cases.
Its 72-process screen keeps ramp throughput/CPU within about 1–2%. Required
noise loses 9% wall time initially, then reverses in the unchanged seven-block
`bounded-apple-noise.toml` repeat (21 processes); its spread remains unresolved.
Neither run establishes a throughput gain or changes the production defaults.

The `stream_values` prototype tests bounded nullable integer preparation. It
copies and counts definition bits first, then feeds the existing delta block
geometry from a context-local cursor over immutable batch slices. A rejected
delta trial resets the cursor and gathers PLAIN values; accepted delta pages
never allocate a full decoded page. Compression still uses the two existing
buffers. Required contiguous and decimal paths keep their existing behavior.
The tradeoff is an extra bitmap pass and one producer call per delta block.
Keeping full-page compaction is the measured control; extending invocations
was rejected by the time-budget study.
The initial byte bitmap pass loses 14–17% nullable throughput; the 64-bit
refinement still loses 6–7%. Neither is adopted. The 128 KiB budget check passes
uncompressed; Zstd needs a separate 256 KiB budget for that fixture. Native and
fatal writer checks pass for both revisions. No mixed, Apple or package campaign
was run for these slower prototypes. See the research workspace's
`notes/quixote-writer-stream-values-20261105.md` for the controls and profiles.

Qualification order: reproduce 128 KiB nullable-page exhaustion with the old
writer, check external/native readback and input immutability with the new
writer, exercise streamed codec widths/tails against the independent decoder,
run fatal writer checks, then screen isolated/mixed throughput and tails.
Platform and embedding qualification now permit the private writer port. Reuse
the archived prior overlay and fixed native/sanitizer trees; preserve measured
images before relinking, retire routine passing images after complete suites,
and unregister the overlay when the study ends.

Combine the qualified nullable int64 compactor with the current width-specialized
delta encoder. Select an encoding per page, report its actual footer encodings,
and reuse the writer's existing two value buffers. Reject a non-shrinking first
delta block before allocating output. Preserve ordinary `EncodeDelta` wire bytes.

For required int64/Date32 pages contained in one input slice on little-endian
hosts, encode directly from the immutable batch lease. Fragmented, nullable and
decimal pages still materialize. The lease stays live through chunk publication;
compression never overwrites borrowed input. The budget test writes a 256 KiB
decoded page with a 128 KiB query budget and verifies the original input afterward.

Use the owning checkout's existing `build/dev` and `build/asan-gcc`, and the current
research workspace for small receipts and exact measured images. Preserve the
unchanged PLAIN writer before relinking. Do not modify the staged reader/runtime
or copy its archives into this build. Root and staged engine comparisons differ.

Qualify actual PLAIN/delta/all-null transitions, footer accounting, independent
Arrow decoding, native Quixote reads, signed words and unaligned validity, PMR
exhaustion, cancellation/drain and Python entry points. Compare against the real
default writer, preserving original performance controls and adverse results.
Isolated measurements do not qualify mixed-query tails or installed packages.

Use the shared experiment runner. Keep sources, commands, flags and small raw
receipts; do not archive generated trees or passing routine test executables.

For Python, build `python-env.toml` once, then qualify `wheel-python.toml` against
the existing Linux development build. This checks the installed wheel's actual
extension bytes and import orders in an isolated uv environment. The combined
TBB wheel runs both executors; the plain run excludes the one check that expects
a build without TBB. Source-checkout imports can resolve an older editable binary.
Set `paths.wheel_directory` to a separate output for each retained wheel; the
environment and development build are reused.

Linux native/portable, fatal writer sanitizers and installed-wheel checks pass.
The M4 component also passes six native and six fatal sanitizer checks against
the staged engine's matching headers and archives. This does not qualify a full
owning-checkout Apple build or wheel. Required-page isolated throughput improves
12–26% on Linux and 12–29% on M4 versus the prior adaptive writer. Keep the
nullable/noise cases and their elapsed losses too.

The Linux mixed three-block screen and independently ordered seven-block repeat
validate all 80 processes and 10,240 short results. Plain required throughput
improves 8% in the repeat, but nullable plain scheduled p99 rises 20% and nullable
TBB actual p99 rises 40%. Retain both matrices; this is not performance acceptance.
Profiles motivate removing input staging, but do not establish the cause of
intermittent elapsed stalls. Matched Arrow writer controls, full Apple package
qualification and the original query-engine acceptance gates remain open.

The baseline recipe pins the original PLAIN probe; it rejects a later adaptive
probe instead of silently replacing the control. Recover that original image
and the baseline sources from the composition evidence when reusing this study.

The optional `trace_*` recipes connect the existing engine recorder to an
isolated `trace_mixed.cc` entry point. Keep original pure images alongside
trace-capable disabled/query/full recordings. `trace-native.toml` qualifies the
native recorder and strict replay; `trace-green.toml` checks the final isolated
entry point. `trace-restore.toml` disables tracing and rebuilds normal images.
Require the six native archives and both original probes to match their saved
identities afterward. The ordinary mixed main and its older source pins stay
unchanged. Full tracing materially changes CPU and tails; it is a diagnostic,
not performance acceptance. See the writer caller/worker study in the research
notes before changing admission or scheduling.

The `time_*` recipes retain a rejected 50 us encoding-budget trial. Its two
source revisions are all-page and direct-page batching; `time_quantum.cc` holds
the latter. Set `paths.writer_port_source` to the restored twelve-file overlay.
`time-native.toml` and `time-sanitize.toml` use the existing configurations;
`time-unregister.toml` removes the overlay registrations before cleanup. Keep
original and matched relinked controls. Required throughput/CPU gains do not
offset the repeated nullable mixed-tail losses. Do not enable this policy in
the default writer or revive it from reduced task counts.

`owning-apple-configure.toml` and `owning-apple-native.toml` qualify a frozen
snapshot of the owning checkout, including its separate cancellation-aware
runtime/scanner. They use the installation harness's reusable SDK build location,
with the complete 44-test suite linked and retired one executable at a time.
Preserve native libraries and flags before `owning-apple-sanitize-configure.toml`
reconfigures that same directory with the qualified sanitizer compiler.
`owning-apple-sanitize.toml` repeats the full suite with fatal sanitizers;
`owning-apple-loader.toml` checks the retained writer/corpus calibration images.
Keep consumer and calibration images, then remove the temporary build after
verified capture. These recipes do not qualify Python packages or performance.

Set `paths.owning_tbb` explicitly to `ON` or `OFF` for the shared Apple wheel
build recipe. For the TBB-enabled owning Apple wheel, run `build owning-apple-wheel-env.toml`,
`build owning-apple-wheel-stage.toml`, then `qualify owning-apple-wheel.toml`
through the shared runner. One TBB-enabled wheel runs the existing Python suite
with plain, TBB and a different preloaded TBB runtime. `wheel_runtime.py` checks
the actual installed extension and loaded libraries; the wrong-runtime check
must fail. `qualify owning-apple-wheel-bare.toml` exercises file collect/stream
with both backends and neither PyArrow nor Polars installed. Use uv and the
locked dependencies, reuse the wheel build directory, then retain the wheel,
native fixture, flags and receipts while removing both temporary environments.
This host wheel and its tests establish no throughput or older-macOS claim.

For a TBB-free wheel, use `owning_tbb = "OFF"`, the same environment/staging
recipes, and `build owning-apple-wheel.toml`. Then
`qualify owning-apple-wheel-plain.toml` runs the complete plain Python suite,
Q6 and real installed-wheel checks with and without optional consumers.
`wheel_standalone.py` verifies extension identity, collect/stream progress,
budget drain, rejection of TBB and actual loaded libraries. Before the candidate,
`qualify owning-apple-wheel-plain-control.toml` must reject the exact existing
TBB-enabled wheel, recovered into `prior_dist` and named by `prior_wheel`.
Keep both phases' records; reuse the fixed wheel build location and remove
temporary environments/builds after verified capture.

`owning-filtered-*` recipes qualify the private filtered-collection port in a
frozen owning source snapshot. The complete native/sanitizer mappings cover 50
registered tests on both executors. Reuse the SDK build location, preserving its
qualified libraries before changing configuration; use `--fresh` when switching
compilers. The Linux wheel/staging recipes adapt the existing Apple wheel
qualification to the ELF loader and mold. The installed probe explicitly selects
the requested relocated SDK when its CMake cache is reused.

`owning-filtered-screen.toml` compares exact owning-parent, changed owning and
research images across all six shapes. `owning-filtered-repeat.toml` checks the
adverse saturated tails and inactive Parquet cases with seven blocks; pass
independent seeds and separate result directories for the two orders. These
comparisons measure the port against its parent and do not replace
the original Acero/page performance gates. Keep the raw results and selected
images, then remove task-owned source/build/environment duplicates.
