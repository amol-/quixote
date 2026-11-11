# Completion guard ownership

This staged experiment borrows the task closure's shared query owner for its
stack completion guard. Both executors retain the closure through invocation;
the guard runs before the closure can be cleared. The runtime list can release
its owner during completion, so the closure keeps its ownership.

The change removes the guard's retain/release operations in Linux and Apple
object code. Existing last-owner, queued-task, capture cleanup, cancellation,
I/O and first-error runtime guards pass on both executors. The full native/C
matrix, public probes, tooling and fatal sanitizers pass on both hosts.

The change is rejected. In the unchanged three-block eleven-case query screen,
all 198 processes validate, but Linux mixed-file plain throughput loses all
three pairs (.842 median speed, 1.190 CPU against the exact parent). Saturated
plain actual p99 is 1.742x parent on Linux and 1.339x on M4. Fewer atomics alone
do not justify integrating it. The qualified unsplit source is restored.

Use an existing qualified source/build workspace. Keep the parent/default
images and all resource, input, ownership and arrival contracts fixed:

1. `qualify baseline.toml` runs the existing real runtime guards before editing.
2. `check inspect-linux.toml` or `inspect-apple.toml` preserves parent code.
3. `build candidate.toml` applies `runtime.patch` to the staged source.
4. Qualify with `context_projection/qualify.toml` and `sanitize.toml`; the latter
   now includes both runtime suites. Repeat object inspection for the candidate.
5. Run `context_projection/phase-screen.toml` with seed `202611019101` and report
   against both `parent` and `control`.
6. `build restore.toml` reverses this patch. Requalify the restored state, freeze
   evidence and prune retired qualification executables.

Use the shared runner and explicit ignored host configuration described in
[the experiment guide](../../../docs/experiments.md). The patch changes one
private guard member in `src/runtime.cc`.
The full study and exact image hashes are recorded in the sibling research
workspace's `notes/quixote-completion-owner-20261101.md`.
