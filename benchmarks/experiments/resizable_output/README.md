# One-pass projection with resizable output

This staged experiment tests a private mutable-buffer capability. It leaves the
default engine unchanged. The fixed-range masked projection is the performance
control; the previous scratch/copy and count-first fusion both lost to it.

An opt-in malloc resource can shrink an exclusively owned buffer before freezing.
The full requested capacity is charged while writing. A successful shrink updates
the pointer and charge together; failure preserves the original buffer. Published,
imported and shared allocations remain immutable. Ordinary aligned PMR buffers use
their existing resource. The new buffers guarantee max_align_t alignment, which
is sufficient for the selected numeric kernels and Arrow C interchange.

The operator uses the existing guarded AVX2/NEON filter/add kernel once per
window. It allocates bounded maximum output, writes the selected prefix, shrinks,
then publishes. Windows use at most 64K rows and a quarter of the query budget
across contexts. Fixed ranges, ordered results, borrowed input leases, cancellation
and admission remain unchanged. No count pass, scratch copy or public API is added.

Allocation charges describe requested capacity, as in the existing engine. They
are not allocator resident bytes. `capacity_probe.cc` records allocator usable
sizes separately: Apple may keep a small block after a shrink. Do not infer a
physical memory improvement from a lower requested charge or claim that realloc
always avoids copying. Whole-query CPU, throughput, tails and memory still decide.

## Reproduce

Use a clean archive of the same Quixote revision, the existing qualified research
SDK wrapper, and the fixed native/sanitizer trees. The source archive must include
the existing context and fused experiments and current ownership helpers. Do not
copy the development worktree's unaccepted runtime/scan edits.

1. Preserve exact parent sources and query images. Build `stage.toml` once using
   `scripts/experiment.py`. It verifies the original memory sources and wrapper,
   applies memory, mask, context, fused and one-pass patches, then enables the
   standalone memory tests. An already patched source is not a valid starting point.
2. Qualify `primitive.toml` and `capacity.toml`. The primitive links only memory,
   error and test translation units, avoiding an old core with a different private
   ABI. It tests real storage movement, failed resize/allocation, close, zero,
   budget exhaustion, aliases, payload preservation and final accounting.
3. Qualify `qualify.toml` and `sanitize.toml` with the host's qualified tools and
   dependency closure. These run native/C, public query/budget probes and fatal
   sanitizer tests for both executors. On Apple preserve the qualified compiler,
   sanitizer runtime and uv env-file configuration.
4. Freeze and verify the exact source, images, receipts and CMake inputs. Prune
   completed qualifier executables before timing. Use `screen.toml` against the
   exact original masked parent, with the original arrivals, resources and held
   output assertions. Stop if this loses; a promising screen still needs both
   original-Acero seven-block series and installed/Python qualification.
5. `profile-linux.toml` is a separate CPU diagnostic using the calibrated timer
   adapter. It replays the exact one-worker/saturated commands with 4,096 queries
   for enough samples; those instrumented runs are not acceptance timings.
6. Preserve all adverse data. Qualify `restore.toml` to unwind these patches,
   rebuild in the same configurations and require exact original query images.
   It reruns the original native suite, public probes and fatal memory check.
   Retain recoverable evidence, not duplicate full build trees.

Host paths belong in ignored TOML configuration. Detailed results and limitations
are recorded in the research workspace's `quixote-resizable-output-20261102` note.

## Context-owned slabs

`slab-stage.toml` applies after the per-window stage. Each context keeps bounded
mutable output across CPU invocations, then shrinks and seals it at its slab
boundary. Capacity stays within a quarter of the query budget across contexts;
CPU invocations still process at most 64K rows. Ragged input chunks must stop at
their current slab boundary. Shared input leases and published output remain
immutable.

Register tests with `slab-setup.toml`, then qualify `qualify.toml` and
`slab-sanitize.toml`. `slab-red.toml` rejects the per-window parent;
`slab-quantum-red.toml` rejects an intentional oversized CPU invocation. Restore
the correct source after either negative check. The integration tests exercise
actual factory invocations: published batch size is not a CPU quantum.

Freeze and prune qualifiers before running `slab-screen.toml`. It retains the
exact masked and per-window parents, original budgets and arrivals, and explicit
held-capacity assertions for each variant. Fewer descriptors do not establish a
physical-memory improvement. This candidate passes 54 native/C and 16 fatal
sanitizer checks per host, but its Linux/M4 screen still misses latency gates.
It remains unaccepted.

After timing, `slab-vm-linux.toml` checks VM syscalls for all three variants.
`slab-trace.toml` qualifies the existing task tracer and measures its overhead
against the unchanged untraced slab image. These diagnostics cannot replace
unprofiled performance evidence. Reverse `slab-unwind.toml` before qualifying the
base `restore.toml`; require the exact original query image again. Results live
in the research workspace's `quixote-output-slabs-20261102` note.
