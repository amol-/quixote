# Current qualified engine against original controls

Renew original materialized-memory and Parquet measurements using the C39 SDK.
The query frontend and its cancellation/tracing helpers are byte-identical to
the frozen C27 source. Retain all original Acero variants and add exact C27
plain/TBB images as contemporaneous controls. No engine implementation changes.

Keep original work, result validation, CPU/I/O/context counts, placement, budgets
and all scheduled arrivals. Begin with one full-work block, then two independent
seven-block orders. Actual/scheduled p99 and CPU remain separate guards.

C39 SDK/wheel qualification is inherited only after complete source and SDK
identity checks. Runtime ledger output is not a comparable native allocator peak.
Keep memory acceptance separate from uninstrumented timing and preserve all
adverse results. Use the shared experiment runner and experiment-scoped transfers.

`development.toml` checks the refreshed editable module and development fixtures
with the real low-budget decimal transcode and complete Python suites for both
executors. The optional TBB build requires an external shared runtime; select a
TBB-only loader directory through local configuration or a development RPATH.
The renewed local build is also checked without a loader environment variable.
As in installed
qualification, the plain-executor run omits the default-wheel absence assertion;
the TBB run exercises the component-presence assertion.

`heap-configure.toml` builds and calibrates the existing native Apple observer
against the C39 SDK. `heap-preflight.toml` checks one original saturated pair.
`heap-concurrent.toml` retains the two original seven-block mixed/saturated orders;
`heap-isolated.toml` retains the original isolated controls and work. Each capture
is analyzed, frozen at Zstandard level9 and has its raw event file pruned before
the next producer. Replay through `apple_heap/report.py --archives` restores one
capture at a time. Instrumented times cannot qualify speed, CPU or latency.

`heap-common.toml` renews the original fourteen allocation-domain observations,
including materialized memory output; these observations are not paired
performance acceptance. `heap-matched-page.toml` supplies the missing two-order
isolated allocation comparison against the faster matched page frontend. Its
adapter matches the frozen control's source exactly. Keep this comparison
distinct from the original page observer and the common one-process sample.
