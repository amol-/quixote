# Masked tiles and output storage

This private helper tests smaller mask/add tiles with the existing AVX2/NEON
kernels. The probe compares count-first sizing, preallocated direct output and
scratch/copy. Query routing and the default engine stay at the qualified parent.

`AddTiledMasksInt64` receives caller-owned output capacity and returns the written
prefix. It bounds each write by that capacity. Invalid tile/scratch arguments
and insufficient capacity raise engine exceptions at a tile boundary. A caller
with a precomputed count checks the returned population against it. The helper
allocates nothing; scratch and output allocation belong to the caller.
The guarded tests cover unaligned input/output, aliases, integer extrema and
wrapping sums, partial tiles/windows, empty results and count/scratch failures.

Use the shared experiment runner with the existing qualified SDK source and
host-local paths. Core archives and headers must match. The sidecars compile
their own scalar/SIMD mask leaves and can link the matching default core without
applying the experimental engine routing patches.

1. `build setup.toml` registers targets in the existing SDK wrapper once.
2. `qualify qualify.toml` builds the native/portable tests and probe, checks
   literal results, and exercises partial windows and invalid input.
3. `qualify sanitize.toml` reuses the matching sanitizer configuration and core
   archives with fatal ASan/UBSan. Keep its compiler/runtime distinct from native.
4. Recover the original window probe as `$work/tiled-window-control` from the
   count-phase capsules. `capacity-setup.toml` preserves it before a transition
   from that source; it is not a setup step for an already changed probe.
5. `check inspect-linux.toml` or `check inspect-apple.toml` records compiler,
   dependencies, archive identities and generated instructions.
6. Freeze and prune completed test images before `run screen.toml`. Keep the
   measured probe and exact evidence. No build, profiler or transfer overlaps
   timing. Use an explicit seed for both run and replay.

`red.toml` belongs to the preserved missing-helper source in the red capsules.
It must fail its literal output assertion there; it is not an expected-failure
check for the implemented helper.
`capacity-red.toml` likewise applies to the saved exact-count helper, before
the output-capacity contract permits unused space. Both red sources are frozen.

The current executable compares policies over fixed 64K-row windows. The frozen
original image is a separate control, retaining its own recorded arguments.

| Policy | Count and materialization |
| --- | --- |
| `frozen_window` | Exact original image: full masks then masked addition |
| `window` | Current image's matched full-window mask/add control |
| `count_window` | Vector count, then full-window masks and original addition |
| `count4k` | Rejected count-first policy with 4K-row tiles |
| `direct4k` | No count pass; materialize into preallocated known capacity |
| `scratch4k` | Materialize into bounded scratch, then copy the written prefix |
| `scratch16k` | The scratch/copy path with 16K-row tiles |

Compare with both window controls. `direct4k` is an optimistic diagnostic bound:
the probe already knows output size from its independent oracle. A general query
would need a different buffer/allocation strategy to use it. Scratch/copy is a
real operation, but this preallocated probe excludes its allocation cost.
The count-first phase already loses on both hosts and remains a control.
The input sizes are per column. Both clustered and periodic
scattered ramps are tested; separate predicate/value arrays add a third column.
Counts and every output are independently checked before and after timing;
returned counts are accumulated during timing. Inputs, scratch and output are
preallocated. Mask and output-scratch capacity counters describe those vectors.
These single-worker results need whole-query, CPU/p99 and installed-entry-point
qualification before adoption; they do not establish engine memory savings.

The measured policies are rejected. Count-first loses on both hosts. Scratch/copy
loses in all Linux cases and nearly all M4 cases; the direct bound does not
justify a buffer/allocation rewrite. Use `report screen.toml` with each recorded
seed and a fresh output directory to inspect the complete matrix. Keep both
`frozen_window` and the matched `window` as controls.

After preserving the source, guard images and measurements, `qualify
restore.toml` removes the sidecar registration from both reused configurations
and checks the unchanged public query probe. It does not rebuild the engine;
its image and core-archive hashes must match the prior qualified baseline.

## Preallocated scaling

`projection_scaling_probe rows iterations workers clients window|fused` compares
the original mask/add leaves with direct fused filter/add. It partitions each
input into eight fixed ranges and windows of at most 64K rows. Workers process
disjoint windows; logical clients share immutable input and own separate output
arrays. Iterations are total query equivalents and must divide evenly across
clients. A 32K input therefore still supplies work to five workers.

All storage and worker creation precede timing. Every warm and final output is
checked against an independent oracle; selected counts accumulate during timing.
Warm-up and startup failures release waiting workers and join accepted threads.
Timing includes worker completion and joining. Native and portable probes share
this driver. The original serial CLI and its frozen controls keep their arguments.

After `setup.toml`, qualify `scaling-qualify.toml` and check `scaling-check.toml`.
They exercise multiple workers/clients, partial/empty worker partitions, literal
outputs, scalar/SIMD agreement and fatal sanitizers. `scaling-screen.toml` holds
total rows processed constant while comparing one/five workers and one/four
clients on small/large inputs. Freeze and verify images before timing.

This is kernel-only work with preallocated, oracle-sized outputs. It omits engine
admission, scheduling and per-query allocations, and changes output placement and
lifetime. A reversal cannot identify an allocator or scheduler cause. Held-byte
accounting is explicitly unavailable; this is no memory or whole-query acceptance
claim. Useful results must return to the complete original query/CPU/tail gates.
