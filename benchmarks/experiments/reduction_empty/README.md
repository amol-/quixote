# Skip rejected SIMD reduction groups

The certified-reservation parent's native M4 profile samples the fused integer
reduction at 13% of plain CPU. Its SIMD leaves read both value operands even
when every predicate lane rejects. Test skipping those loads and arithmetic
when the combined comparison mask is zero. Keep the existing four-row NEON and
eight-row AVX2 groups, scalar tail, modular sums, aliases and exact bounds.

This is separate from the rejected index-compaction empty-group experiment:
the fused reducer writes no row indices. It cannot eliminate positional reads
or by itself establish the project's whole-query throughput target.

- Preserve the exact parent query image and run existing guarded native and
  portable kernel tests before editing. Benchmark the same 32K-row leaf driver
  on all/none, 512-row clusters, alternating, sparse and irregular input.
- Add only the zero-mask branch in both leaves. Keep row/byte turns, reservations,
  I/O, allocator and scheduler unchanged. Qualify existing leaf, file, query and
  fatal sanitizer contracts on Linux and native M4.
- Inspect actual AVX2/NEON branches and compare paired parent/candidate leaf and
  original query workloads. Retain dense/irregular and tail regressions. No own
  build, profile, archive or transfer overlaps unprofiled measurement.
- Advance only a useful complete candidate. Otherwise reverse the patch and
  require byte-identical ordinary parent probes. Keep benchmark/failure images;
  retain only hashes/logs for completed routine passing-test images.

Use the existing native/sanitizer trees, shared bounded ccache and the common
experiment runner. Preserve the four protected root source edits. No commit,
publication, package qualification or performance acceptance is implied.

## Result

Rejected. Both hosts pass eight native and eight fatal sanitizer checks plus
explicit queued/borrowed public probes. All 168 leaf measurements validate.
M4 sparse/empty inputs improve, but dense/alternating CPU rises 17% and irregular
CPU rises 32%, losing all seven throughput pairs in those cases. The clustered
pattern improves only 1.2% on M4 and 2.3% on Linux. Actual disassembly confirms
that both ISA branches skip the intended value loads; fewer loads are not a
general speedup. No larger query matrix is justified by this result.

Both ordinary query probes are restored byte-for-byte after reversing the
kernel patch. The benchmark target registration remains in the research graph.
Source, measured images, commands, flags, qualification and every adverse pair
are recorded in `results/quixote-reduction-empty-20261105/manifest.json` in the
research workspace. Routine passing-test images are retired after recording
their hashes; benchmark images are retained.
