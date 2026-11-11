# Coalesced filtered collection

Private prototype on the context-owned compact-mask collector. The current
required-int64 predicate/add workload produces 128 physical output batches.
Balanced CPU profiles put about 9% of process CPU in shared-ownership disposal
frames, including deallocation and release notifications. This is a reason to
test fewer output allocations, not a proven cause of short-query latency.

Keep the 32,768-input-row invocation limit and the existing mask/add kernels.
Accumulate selected values into private 1 MiB buffers per context, publishing
only immutable full chunks. Copy partial final chunks into exactly sized
allocations, at most 32,768 output rows per invocation. Merge contexts in input
order. Use the existing exact-allocation path when a conservative bound cannot
cover chunk slack and tail copies, or each context fits in one CPU turn. Small
queries must not incur chunk allocation or tail copying.

The original working bound already includes unused generic-expression scratch
and selection-vector capacity for this narrow shape. Prove it covers chunk
slack and tail copies; do not grow a prepared reservation. Preserve capacity
accounting, cancellation/drain and all error/admission locking semantics.

`tests-stage.toml` registers public-query tests on the preserved compact parent.
Run `red.toml` before changing engine code. The tests cover a mask-word split,
unaligned and aliased input, wrapping addition, source/context boundaries,
exactly sized tails, a tight budget, and cancellation during accumulation and
bounded tail copying. Both executors run native and portable kernel controls.
Freeze the failing images before relinking.

Compare the complete candidate against the exact compact parent on both hosts.
Keep adverse results and the original Acero/page controls. This prototype does
not change the performance acceptance criteria or integrate the compact path.

## Initial result

Both hosts pass 61 native checks, public probes and 44 fatal sanitizer checks.
The 90 screen processes validate their exact held-capacity counters. Plain
mixed/saturated throughput improves 15–18% on Linux and 25–28% on M4; TBB improves
10–13% and 25%, respectively. Concurrent CPU and actual short-query tails fall.
Linux isolated plain throughput falls 8% and CPU rises 18%. Preserve that loss
and the broad parent range (.483–.635 seconds); verify the CPU difference with
an independent ordering before attributing it or changing the policy.

Chunk slack and tail copies can raise intermediate working storage on sparse
inputs with a generous budget. The conservative bound enforces the declared
limit; lower batch counts are not proof of lower peak memory. Installed-package,
broader-shape and full performance gates remain open.

The independent Linux isolated confirmation has 35 valid processes over seven
blocks. Plain speed/CPU ratios are 1.058/.981 and TBB 1.060/.929 against their
matching parents. This does not repeat the first CPU loss or identify its cause;
retain both orderings. Do not change the chunk policy on that evidence alone.

Installed qualification then exposed a separate 200 KiB streaming regression.
The `masked_stream` composition restores that path without changing the finite
collector. Its complete candidate passes 65 native and 48 fatal sanitizer checks
per host, installed wheels and public-header consumers on Linux/M4. Each Parquet
plain/TBB/preloaded configuration passes 276 Python cases. Core configurations
pass 89 with 187 Parquet cases skipped. `consumer.toml` checks unaligned sliced
input, exact output tails, lifetime after runtime close and final held-byte release.
Use the complete composition's `masked_stream/confirm.toml` for the original
memory workload's independent seven-block series. Parquet/page acceptance and
comparable Acero memory accounting remain open.
