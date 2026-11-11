# Owned decoded Parquet pages

The candidate lets required PLAIN columns borrow the reader's immutable decoded
Zstd page, just as they already borrow immutable uncompressed bytes. It removes
one exclusion in `ColumnReader::LoadPage`. Nullable, dictionary/delta and
big-endian storage retain their existing paths. Codec work is still performed
for the entire page; this is not selective decompression or interruptible Zstd.

Views retain and charge the whole underlying allocation. `CompressedPageLeases`
checks two compressed pages, partial/full reads, V1/V2, int64/date32/narrow
decimal, accounting of aliases and survival after cursor/budget destruction.
The previous reader exceeds its payload budget on Linux and Apple. Both full
native and fatal-sanitizer suites pass the candidate.

Use the shared runner with an ignored host configuration:

```sh
uv run --no-sync python scripts/experiment.py ctest \
  benchmarks/experiments/zstd_execution/lease-native.toml \
  --paths <host.toml> --output <new-qualification-directory>
```

`lease-sanitize.toml` selects the qualified sanitizer root and fatal settings.
`lease-probe-*` installs a candidate SDK and qualifies the actual C++ probe.
The SDK and helper reuse the existing build configurations.

`lease-screen.toml` compares the exact previous/candidate readers and same-split
and tuned Acero controls on required uncompressed/Zstd files. The confirmations
override its blocks to seven with independent seeds 202611077401/7402.
`lease-tuning.toml` keeps the eight-thread envelope and adds matching old/new
CPU7/IO1 controls. That allocation substantially slows uncompressed Apple reads;
it is a diagnostic, not a new default. `lease-cancel.toml` checks actual Zstd
collection cancellation with one worker, four callers and admission pressure.

`lease-concurrent.toml` checks the same previous/candidate images under four
callers, with both executors. Keep the original uncompressed Q128 and
Q512/R1024 cases and materialized-memory mixed workload. Zstd adds Q128/R1024
and Q128/R129: the latter actually constrains long-query admission. Each case
retains all 128 scheduled short results and verifies their arrivals, values and
held bytes. Use independent seven-block seeds 202611077601 and 202611077602;
compare CPU and actual/scheduled p99 as well as throughput. This qualifies the
page-view change against its immediate parent; the original Acero/page controls
and installed-package gates remain separate requirements.

`profile-linux.toml` uses the qualified registered-thread profiler. Apple fixed
work uses `zstd-apple.toml`. The Apple cancellation profiler recipes are retained
failed diagnostics: their exit status did not supply a usable target result.
`cancel-native-apple.toml` validates the same executable directly. Do not use
those failed captures as performance or completed-work evidence.

Full results, exact image identities and limitations are in the research
workspace's `notes/quixote-zstd-execution-20261107.md` and
`results/quixote-zstd-execution-20261107/index.json`. Concurrent results are in
`notes/quixote-zstd-concurrent-20261107.md`: all 560 processes validate and Zstd
gains repeat, but Apple plain uncompressed Q512 actual p99 rises in both orders.
Installed C++ consumers and both wheel builds now pass on both hosts; see
`notes/quixote-zstd-installed-20261107.md` and its evidence index. Reuse
`lease-consumers-*.toml` for the moved candidate SDK and the existing
`writer_compose/owning-integrated-wheel-*` recipes for wheel builds. The candidate
remains under qualification for latency and the original full Acero/page
acceptance gates. New concurrent raw record capsules total
3.40 MiB and reference existing exact images; duplicate images and unpacked
records are removed after verified recovery. Unprofiled measurements on both
hosts must finish before builds, profiles, transfers or archiving begin.

The `workspace-*.toml` recipes qualify the subsequent decoder-scratch accounting
fix. One lazy, budgeted static Zstd context is shared by sequential columns and
row groups of each execution context. The old reader fails a 32 KiB rejection
guard before production changes; the corrected reader checks three distinct
column sums and two groups within 256 KiB. The tiny decoded-page lease guard
keeps input/codec scratch separate from its output-only budget.

Linux and Apple pass all 59 native / 58 fatal sanitizer checks, public probes,
relocated C++ consumers and installed plain/TBB/preloaded/TBB-free Python checks.
All 104 screen/repeat processes validate. Linux's initial plain Zstd slowdown
does not repeat in seven independently ordered blocks; Apple CPU is essentially
flat. Six reports replay. Accept the accounting fix without a speed or latency
claim. See `notes/quixote-zstd-workspace-20261107.md` and its matching evidence
index. Reuse the shared wheel recipes with explicit current source pins; keep
only selected flags and artifacts, never whole build trees or environments.

The `cooperative-*` recipes describe a staged resumable-page prototype, not the
current reader. Its scheduling guard fails the parent on both hosts; both
candidate configurations pass 14 native and 14 fatal-sanitizer checks. The
48 fixed-work and 72 cancellation processes show no consistent latency benefit.
The direct private-decoder `cooperative-window.cc` probe also reproduces a valid
large-window frame rejected by streaming and accepted by the previous API.
Do not run the candidate recipes against the restored parent or treat their
screen as the original acceptance gate. Recover the exact source delta from
`results/quixote-zstd-cooperative-20261107/candidate-source-v2.tar.zst` in the
research workspace. The matching parent delta, flags, images, raw receipts and
restoration checks are preserved there; the note explains the decision.
`cooperative-restore*` records the actual return to the qualified parent.
