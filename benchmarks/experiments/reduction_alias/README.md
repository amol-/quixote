# Reuse a predicate operand in the SIMD reduction

The latest composition already fuses filtering and integer reduction. Its native
M4 loop still has three paired vector loads per four rows, including separate
loads for the predicate and left input. In the agreed `filter(x).sum(x+y)` shape
those two addresses are identical at the real pipeline call boundary.

Test one pointer comparison per invocation, selecting a NEON specialization that
reuses the loaded predicate as an addition operand. Commutativity permits the
same specialization when the predicate aliases the right operand. Keep the
existing separate-column loop, scalar reference, AVX2 implementation, four-row
groups, unsigned arithmetic, CPU turn and public boundary. There is no per-group
density branch; the rejected `reduction_empty` change remains rejected.

First run the extended protected-tail/unaligned arithmetic guards on the parent,
then on native and portable candidates with fatal sanitizers on Linux/M4. Inspect
the native alias loop. Use the shared runner and a small Ninja/ccache sidecar for
the primitive screen, including predicate-left, predicate-right and separate
columns with identical values. Preserve ordinary and adverse density patterns.
Only a useful result justifies staging the leaf in the existing query build and
measuring original whole-query throughput/CPU/tails. No engine adoption, package
matrix or performance-gate claim follows from leaf timings.

## Result: component improvement, no engine adoption

The extended guards pass on parent, candidate and portable leaves on both hosts,
including fatal sanitizers. New cases cover independent left/right predicate
aliases, equality at every position, unaligned protected tails and signed extrema
with modular overflow. M4 emits two paired loads instead of three per four rows
in the alias loop; the separate-column loop still has three.

All 216 primitive measurements validate. In the three-block M4 screen, aliased
cases improve 4.5–8.5%, winning every pair; separate-column ratios span
0.985–1.015. Linux retains its AVX2 algorithm, with noisy ratios 0.972–1.058.
These short primitive measurements do not establish whole-query improvement.

Link the parent/candidate leaf objects into the existing query probe with the
recorded native link command, leaving all engine archives untouched. Link maps
identify the replacement definitions. Public query oracles pass with both I/O
modes; 108 original/matched-parent/candidate query measurements validate across
both hosts. Preserve isolated 242-query and mixed/saturated 744-query work,
CPU5/IO3/C8, Q128 mixed and original Q512/R1024 saturated boundaries, and all
128 short results.

M4 candidate/plain speed ratios are 1.007 isolated, 0.992 mixed and 0.985
saturated versus the matched parent. TBB ratios are 1.011/0.987/1.015, with
saturated actual p99 at 1.147x. The Linux inactive AVX2 cases also vary and have
adverse tails; retain original-image and relinked-parent comparisons separately.
No useful engine gain is established. Keep the prototype and stronger guards;
do not integrate it or run another package/acceptance matrix. The original
Parquet performance and resource gates stay open.

`query.toml` uses host-local recorded link-command JSON files, with the original
probe object/libraries and either leaf object inserted before the archives.
`query-screen.toml` includes the untouched query image as a third control.
The central research note and evidence index are
`notes/quixote-reduction-alias-20261106.md` and
`results/quixote-reduction-alias-20261106/manifest.json` in the research workspace.
