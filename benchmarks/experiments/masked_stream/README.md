# Compact projection in streaming pipelines

The coalesced collector composes the required-int64 masked kernels only for
finite collection. Installed-package qualification exposes the gap: the same
filter/add query streams through generic scratch and fails its previously
qualified 200 KiB budget. The parent fails on Linux and M4 wheels.

Reuse `ProjectMasked` for eligible non-scan pipeline invocations, including
Arrow streams whose total length is unknown. Keep row turns, output ordering,
handoff, cancellation and the 1 MiB finite collector unchanged. Nullable,
aggregate, grouping and scan plans retain their existing kernels. Generic
prepared scratch bounds already cover the smaller mask vector.

The existing public C++ masked-projection integration guard tests the missing
path, including retained output, one-worker progress and unaligned input.
Register it for native/portable kernels on both executors before changing the
pipeline. Preserve the failing wheel/source evidence and native images.

The older package test's assertion that a one-value query must exhaust 4 KiB
is an implementation-size assumption. A smaller operator can validly fit.
Replace it with one byte, which cannot hold the required newly computed
eight-byte int64 output. Keep the streaming budget and correctness assertions.

The complete composition passes 65 native and 48 fatal sanitizer checks on each
of Linux and native M4. Full installed qualification passes on both hosts,
including plain/TBB, an alternate preloaded TBB runtime, Arrow coexistence and
relocated public-header consumers. Preserve the failing parent packages as well
as the passing artifacts. Freeze and verify package outputs before removing SDK
builds and Python environments; keep the fixed native/sanitizer configurations.

`confirm.toml` uses the original isolated, mixed and saturated memory cases,
including their Q512/R1024 boundaries and short-query arrivals. It compares the
complete candidate with the exact compact parent and original Acero at five and
eight CPU workers. Host configuration pins the three executable hashes. Run two
independent seven-block series (default seed 202611040401 and override seed
202611040902) after all builds, transfers and archive work have stopped. Report
both series, CPU/query and actual/scheduled p99; this is no substitute for the
Parquet/page gate or real comparable peak-memory measurements.

The earlier `coalesced_collect/installed-red.toml` requires a deliberately older
installed engine in the selected interpreter. A missing engine is a setup
failure, not a negative result. Normal qualification creates fresh isolated
environments and records the actual extension and loaded libraries.
