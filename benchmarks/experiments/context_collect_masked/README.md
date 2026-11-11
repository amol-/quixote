# Compact masks in context-owned collection

Compose the existing `masked_projection` kernels with `context_collect` for its
supported non-null int64 comparison and two-column addition. Keep the generic
collector for other expressions. Kernels, 32K invocation bound, context ranges,
ordered completion, exactly sized output and admission policy stay the same.
The generic bound remains conservative: compact-mask capacity and growth fit
within the unused selection-index allowance. Construction charges the extra
context descriptors before restricting the remaining reservation.

Start from the qualified generic collector at commit `899497d`. Preserve its
probe as `context-collect-generic-control`, including executable permissions.
Run the shared runner's `build` action on `tests-stage.toml`, then `qualify` on
`red.toml`. The sparse public query must exceed 64 KiB with index selection;
capture the failing executables before relinking. `stage.toml` verifies the
generic source hash and applies the composition patch.

Use `context_collect/qualify.toml` for the full native/C suite and public probes,
then this directory's `sanitize.toml` for 18 focused fatal sanitizer checks,
including the native and portable mask kernels. The remaining sanitizer group
uses `context_collect/sanitize-rest.toml`. Freeze, verify and prune completed
executable groups before linking another group. Reuse the qualified host paths
and fixed native/sanitizer build configurations.

The new sparse guard has 32,775 required rows, unaligned/sliced input and three
selected values spanning the 32K boundary. It must return `{9, 8, 7}` under a
64 KiB query budget on one worker, with no retained working/import reservation.
Existing kernel tests cover masks, signed comparisons, modular addition, aliases,
offsets and tails; the native query suite covers general/nullable expressions.

After both hosts finish building, run `screen.toml`. It compares the exact
generic collector and composition on both executors, with original Acero8 and
the original Q512/R1024 isolated, mixed and saturated cases. Earlier compact-mask
and 64K context experiments have unaccepted CPU/latency results; this composition
does not supersede them or replace the full performance and installed gates.
In the original required workload, 64-row masks are homogeneous; full/empty words
bypass sparse compaction. Do not attribute that workload to the sparse shuffle.

`profile-linux.toml` compares the exact generic/composed images with the qualified
per-thread sampler and matching runtime symbols. It checks the busy/sleeping
calibration, loaded libraries and both query receipts before reporting CPU.
These are instrumented CPU observations, not performance acceptance or blocked
wall time. Keep the images and raw profiles before changing the linker or code.
