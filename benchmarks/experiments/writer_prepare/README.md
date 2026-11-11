# Nullable preparation in the packed delta writer

The scalar validity-gather loop remains substantial in the packed delta writer's
CPU profiles. Earlier bytewise bitmap gathering was tested only with the PLAIN
writer and remains rejected after mixed-tail losses. Test SIMD value compaction
in the packed delta writer as a separate change, without reviving that policy.

Use the existing source/native/sanitizer configurations and shared runner.
These targets require `QUIXOTE_BUILD_BENCHMARKS=ON`; ordinary package builds omit them.
Sources recover from the first Linux capsule indexed by
`quixote-writer-quantum-20261031`; the six-file recovery receipt is in the current
experiment workspace. `overlay/parquet` contains that writer and codec plus
its private metadata layout. Compile all overlay objects against the current
matched headers/libraries; never mix historical runtime archives with them.

1. Check literal validity patterns, unaligned values, exact-size bitmaps,
   source/destination bit offsets, tails and destination canaries for scalar and
   native compaction. Use AVX2 and NEON only for four complete int64 values.
2. Link matched scalar and SIMD writers, using identical codec/metadata objects.
   Run real native and fatal writer suites on Linux/M4, external Arrow readback,
   cancellation, budget and lifetime checks. Preserve the default engine.
3. Compare whole writes first; required pages are an inactive-path control.
   Preserve original PLAIN and packed-delta controls, page bytes and every miss.
   Use the shared runner for wall/CPU comparisons and mixed actual/scheduled
   short-query tails. Do not expand a losing screen into a full matrix.
4. Record the decision and exact sources/images/results in the research ledger.
   Do not archive build trees, environments or passing routine test executables.

No public API, codec choice, page/group size, compression level, scheduling
quantum, pool or resource policy changes. A kernel win alone does not qualify
writer adoption or the original engine performance gate.

## Initial result

All 172 timed processes and 12,800 timed short-query results validate. Four-worker
nullable throughput improves 28% on Linux and 56–58% on M4 in the three-block
isolated screen, with lower CPU and unchanged file sizes. Required controls
remain near parity. Actual linked code contains AVX2 and NEON compaction.
Both hosts pass the native/portable kernel guards and full scalar/SIMD writer
suites on plain/TBB, natively and with fatal ASan/UBSan.
The strengthened guard uses distinct upper/lower halves and signed extrema.
A real upper-half corruption passes the old small-value tests but fails the
new value check on both hosts. `mutation-high.toml` preserves that fault control
and restores the correct source header before normal qualification.

The first Linux mixed screen has adverse tails. The targeted seven-block repeat
reverses both losses while winning throughput in every pair. Preserve both;
this is not two independent confirmations or proof of a tail improvement.
M4's original 32-write nullable case remains, although the SIMD writer finishes
before all arrivals. Added 128-write cases require complete overlap.

Keep the component staged. Next qualify a production composition against the
actual default PLAIN writer, retaining original controls and the full independent
performance/package gates. Avoid carrying an extra delta scratch vector into
that composition without measuring its memory cost; the writer's mutable owned
buffers may be reused when lifetimes permit. No new scheduler policy follows
from the inconclusive tail comparisons. The research note and exact evidence
are `notes/quixote-writer-prepare-20261105.md` and the matching results directory
in the sibling research workspace.
