# Payload lookahead implementation plan

Goal: combine filter and payload body reads when initialized filter bytes already
prove that the upcoming batch needs payload values. Preserve deferred reads for
rejected pages and the approved contracts in `docs/design/engine.md`.

The deferred-payload reader (`38843d8`) passes native/sanitizer guards but loses
mixed throughput. Its Apple profiles retain much more synchronization work with
similar read/filter samples. The source adds a filter-body → payload-body I/O
transition. This experiment tests that mechanism; the profiles alone do not
identify a particular mutex as the cause.

Two approaches were considered: carry I/O callbacks across successive CPU
invocations, or use an early predicate witness to plan existing read requests.
Choose the latter first: it preserves runtime grants, fairness and cancellation.
This is the implementer's choice within the approved private reader boundary.
No public API, scheduler, allocator, dependency or admission changes.

## Task 1: Prove the extra transition

- [x] Stage the exact final deferred-payload reader in the existing experiment
  source; preserve the arena and deferred-payload images.
- [x] Extend its real File-boundary guards with executor dispatch IDs. With one
  CPU/I/O worker, the first large filter and payload reads for an immediately
  matching prefix must share an I/O dispatch. Observe the existing reader fail.
- [x] A prefix with no match and later matching rows must retain the literal sum
  8,571,225,600 and defer the payload to a later dispatch. Unsupported predicates
  must keep their existing validation/results.

## Task 2: Plan reads from initialized values

- [x] `src/expression.h/.cc`: attach a small optional column/literal Less/Equal
  int64 predicate to private `ScanProjection`, after input-column remapping.
  Only one required int64 column/literal comparison is eligible.
- [x] `src/parquet/page.h`: expose the parsed-header state and an immutable span
  of initialized payload bytes, including the prefix retained in a pending read.
  Never inspect the unfilled part of a mutable read buffer.
- [x] `src/parquet/column.h/.cc`: expose a validated row bound and a bounded
  comparison over required, uncompressed, native-endian PLAIN int64 prefixes.
  Reuse PLAIN size validation; unsupported encodings/types cannot prove a match.
- [x] `src/parquet/scan.cc`: while the filter body has a pending read, bound the
  witness by the CPU row remainder and every selected column's page boundary.
  A witness requests deferred payload bodies before the existing shared I/O
  dispatch. It never consumes rows or replaces full validation/final predicates.

## Task 3: Qualify and decide

- [x] Pass the existing deferred-payload, scan, grouping and Parquet guards,
  plus prefix/dispatch tests, with fatal ASan/UBSan. Include a later-page match
  outside the upcoming batch so it cannot justify premature payload hydration.
- [x] Run native Apple focused checks and public probes with actual loader
  identity. Check queued/borrowed I/O and preserve failures.
- [x] Measure original mixed/isolated work against exact arena and prior-reader
  images, plain/TBB, with no build/profile/transfer overlap. Keep CPU and both
  short-query tails. A screen does not establish the Acero/page acceptance gate.
- [x] Run full native/sanitizer and installed-consumer gates on both hosts.
- [ ] Compare with the normal runtime and original Acero/page controls, then
  run the original independent acceptance series. Preserve the staged candidate
  while investigating the remaining throughput and short-query tails; it is
  not accepted for adoption.

Work inline; preserve the four existing root edits. Reuse the current source,
native and sanitizer trees, Ninja, the shared 8 GiB ccache and Linux mold.
Run the workspace storage preflight before every configure/build. No delegation.

The first Linux check confirms filter-body dispatch 2 and payload dispatch 3
on both backends; the coalescing guard fails as intended. The new path passes
all 40 focused native checks, including dispatch 2 for both bodies, deferred
later matches, unsupported expressions and the smaller decimal-page boundary.
The first reader also passes all 40 focused fatal sanitizer and native Apple
checks. Its original-shape screen restores Apple throughput to within 1.5% of
the arena parent; Linux mixed TBB still loses 6.4%, with adverse tails.

Fresh reproduction: run the prior reader's `setup.toml` and `stage.toml`, then
`build test-stage.toml` and `qualify red.toml` here. Run `build stage.toml` for
the lookahead change, followed by `qualify qualify.toml`. Configure the fatal
tree with `build configure-sanitize.toml`, then `qualify sanitize.toml`. Public
probes use `qualify probe.toml`; the prior reader's `observe.toml` checks loaded
libraries. `screen.toml` compares arena, prior deferred reader and lookahead.

The first reader still reports deferred values after a prefetched body arrives.
A CPU-readable-file guard observes the real scanner and fails that readiness
contract on both backends. Completing ColumnReader preparation before Next
returns fixes it; the follow-up passes 42 focused native and fatal sanitizer
checks on both hosts plus public/loader probes. `stage.toml` installs the final
reader; `upgrade.toml` upgrades an existing first reader. `ready-screen.toml`
compares the parent, first lookahead image and readiness follow-up.

All 144 screen processes validate. The readiness follow-up's Linux mixed medians
improve 9–11%, but a losing TBB pair and adverse short-query tails remain. Apple
stays near the arena parent. These are three-block screens against a staged
runtime, not evidence of passing the normal-runtime or Acero/page gates.

Both hosts pass 132 native and 132 fatal sanitizer tests across 88 targets, plus
installed SDK/wheel checks. All 278 Python tests pass in each Parquet
plain/TBB/preload configuration, including seven new large-page and retained
stream cases. `installed.toml` reuses the existing package harness with those
extra tests. The test overlay registers Parquet guards only when that component
exists, so core-only SDK builds remain valid. Freeze and verify package evidence
before removing temporary SDK trees and environments.

For the page-boundary negative control, use `build boundary-fault.toml`,
`check boundary-fault-check.toml`, then `build restore-boundary.toml` and
requalify. For deferred readiness, use `build readiness-fault.toml`,
`qualify inline-ready-red.toml`, then `build restore-readiness.toml` and
requalify. `build restore.toml` restores the exact arena source.

Use the established ASan/UBSan halt-on-error policy. An initial recipe forced
an additional Apple leak check: the prior qualified binary fails that check
as well and passes its established settings (`lsan-control-apple.toml`). Keep
those reports; this experiment does not claim LeakSanitizer cleanliness.
