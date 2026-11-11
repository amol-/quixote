# Publish I/O after the CPU invocation yields

This is a candidate experiment based on the qualified CPU-arena source, not an
accepted engine change. Native M4 profiles attribute substantial runtime mutex
work to StartIO as well as Run, Complete and Pump. That motivates removing a
publication round trip; it does not establish a performance gain.

The three production callers (Parquet scan, Parquet write and streamed input)
request I/O and then return Waiting. Stage that request in the current CPU
invocation. Complete publishes it under the runtime mutex after the invocation
returns Waiting. No I/O may observe partially prepared CPU state. Cancellation
or failure before publication discards the request outside the mutex; accepted
I/O still drains and the first error remains authoritative.

Keep StartIO private. A scoped invocation pointer validates the query and
context without inspecting shared context state. It follows each invocation,
including borrowed work; it does not make query state worker-owned. A request
with a different return state, a duplicate request or a request outside its
invocation fails explicitly. C++, Python and C Stream contracts stay unchanged.

Writing context storage directly would rely on unchecked invocation ownership;
an external caller could race that storage. Changing
every Invocation return type to carry a request is possible, but unnecessary
for this single private handoff. Neither alternative is part of this experiment.

Implementation and qualification:

- [x] Apply test.patch with setup.toml. Run red.toml against the unchanged
  runtime: both real executors must fail the early-I/O submission assertion.
  The test releases and drains work before asserting; it uses no negative wait.
- [x] Stage the request through Run/Complete and replace StartIO's lock/pump.
  Add cancellation, throwing invocation, invalid-request and capture-release
  checks. Preserve unrelated-query progress and accepted-work drain contracts.
  Use stage.toml to reconstruct the runtime change. Apply ready-test.toml before
  the full suites: its older test also waited inside the initiating CPU turn.
  It now issues duplicate wakeups there and yields, preserving its assertions.
- [x] Run native and fatal sanitizer registries in the existing bounded trees,
  public C++ probe checks and actual-loader checks.
- [x] Qualify natively on Apple Silicon using the same source pins and tools.
- [x] Preserve exact images, then compare unchanged file/memory workloads with
  the arena parent, earlier runtime and original Acero/page controls. A small
  screen decides whether to continue; acceptance still requires the full goal's
  two independent seven-block series, CPU/tail rules and actual memory evidence.

The former EarlyRead research test and ready-queue wait intentionally required
publication while the CPU invocation was running. The two test patches preserve
their old source and adapt them to the new protocol. Public API assertions stay
unchanged. The full native registry has 106 checks; the fatal sanitizer registry
has 96. io-contracts.toml separately checks borrowed and queued completion, and
probe.toml builds the untraced public probe before measurement.

The validation cases assert rejection inside the call, so the completion rule
cannot mask a missing ownership check. The Linux mutation recipe removes the
context-index check and must fail both backends with that assertion. Preserve
its images, restore with unmutate.toml, then run strict-guards.toml on both hosts.
strict-test.toml only updates the first staged test revision; a fresh setup.toml
already includes those assertions.

The 270 screen processes validate, but this candidate is rejected. M4 plain
file throughput stays within about 2% of its parent. M4 TBB improves 2–5%, while
Linux includes an 8% isolated TBB loss and adverse tails. Memory workloads show
no consistent benefit, and held capacities do not change. These three-block
screens do not satisfy the goal's acceptance protocol. No new installed Python
or SDK qualification was attempted for the rejected candidate.

Preserve the candidate source and images before build restore.toml and
build restore-tests.toml. Verify the restored parent with the existing
completion_pump/restore-contracts.toml and cpu_arena/probe.toml. Preserve exact
parent control images; a restored relink must match them before reuse. The
independent-engine goal and original Acero/page performance gates remain open.
