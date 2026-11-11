# Shared executor experiment

This private prototype shares one executor between CPU and I/O work. CPU and I/O
dispatch limits remain independent; an additional physical execution bound caps
their combined concurrency. Public factories retain separate executors. No new
query API or TBB dependency is added to core.

Start with a clean source archive of the same revision, including the small
capture-retirement fix in `src/thread_pool.cc`. Do not copy unaccepted worktree
edits into the SDK. Apply the existing masked and context integrations first.
Use the shared runner and host-local paths for all steps:

1. `build setup.toml` registers the test targets in the existing SDK wrapper.
2. `qualify control.toml` runs the real separate-pool controls. They must fail
   the combined-concurrency and independently sized queue guards. Preserve their
   images before changing the private ABI.
3. `build integrate.toml` applies the private runtime/factory/caller patch and
   the external page-control probe patch once.
4. `qualify qualify.toml` and `qualify sanitize.toml` exercise both backends,
   blocked I/O, CPU progress, cancellation, first error, capture retirement,
   queue bounds and memory cleanup. Native memory and Parquet probes also use
   shared execution explicitly. `tool-check.toml` in the parent directory checks
   the runner, trace analyzer and workspace guard.
5. Freeze and prune completed qualification images before `run screen.toml`.
   No build, profiler or transfer may overlap pure timing.
6. If the policy loses, preserve its evidence, then `qualify restore.toml` and
   `qualify restore-sanitize.toml` in that order. These restore the prior private
   ABI, advance its input timestamps and qualify the reused builds. The default
   pool's capture-retirement fix remains.

Factories receive worker count and queued-task slots separately. A plain pool
has that many workers and FIFO slots. TBB accepts the logical task slots plus
the workers whose completed bodies may still be retiring. Runtime metadata
counts each owned executor once. Shared construction rejects an I/O limit that
could occupy every physical slot, and checks slot arithmetic before creating
an executor. No caller executes tasks.

`--pool-workers=8` selects the prototype in the probe. The matrix retains the
exact fixed parent and the new separate-pool path, then shared CPU5/I/O3 and
CPU8/I/O3 variants on both backends. Each has at most eight engine execution
slots; TBB's arena does not bound the host's other work or all process threads.
The new separate controls distinguish the common implementation changes from
pooling. Exact held bytes, fixed work, file cases and 128 short-query arrivals
remain checked. Variant `append` passes the opt-in argument without changing
commands supported by old controls. Use explicit seeds for later series.

M4 qualification exposed a preexisting plain-pool capture bug: moving a small
`std::function` can retain its captured owner in the source queue slot. The
small-owner drain guard fails before swapping into an empty local task. This
fix belongs to the normal pool; shared scheduling remains experimental and
must earn the throughput, CPU, tail and installed-entry-point gates.

`capture-control.toml` records the deliberate small-owner failure on the
preserved pre-fix M4 source/image. It is not an expected-failure check for the
fixed checkout. Recover that source from the failure capsule when replaying it.

The initial three-block screen rejects this policy: all 240 processes validate,
but M4 file throughput loses 9–19% against the matched separate-pool path.
The CPU-eight variants also add 30–59% memory CPU cost there. Linux has mixed
gains and material CPU/tail losses. This is not an accepted executor change.
