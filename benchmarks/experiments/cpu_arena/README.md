# CPU arena capacity

The successor file profiles show extra TBB yield/backoff CPU on Linux and M4.
The logical executor has N+M callback slots, but the runtime grants only N CPU
invocations. Test an arena with N native CPU workers while retaining N+M
independent blocking-I/O carriers and the original runtime grants.

The private factory receives explicit callback capacity and CPU concurrency.
The plain pool keeps its shared N+M workers. No query API or global TBB setting
changes. Contexts remain independent of worker identity.

First port the factory with the original arena size and reproduce a guard that
accepts queued CPU and I/O work: one held CPU task must exclude a second CPU task
at CPU capacity one, while independent I/O still progresses. Then use the CPU
capacity for arena construction. Preserve the local-successor image and both
earlier runtimes as controls. Native/sanitizer, installed-consumer and original
performance gates remain required before integration.

Start from the qualified successor source with its corrected worker settlement
and trace timestamps. `setup.toml` pins that baseline and ports the private
factory without changing the arena limit. Run `qualify red.toml`, then
`build limit.toml` and `qualify qualify.toml`. The two patches reconstruct all
21 qualified source hashes from the preserved baseline.

Use `ctest all-native.toml` with tracing enabled and `ctest all-sanitize.toml`
after `build configure-sanitize.toml`. These bounded runs freeze and prune each
executable before the next link. `qualify probe.toml` disables tracing and checks
both borrowed and queued I/O completion. Preserve that exact image separately
and use `loader.toml` to check its actual TBB and Arrow libraries.

The three-block `memory-screen.toml` and `file-screen.toml` compare the new arena
with the exact successor and earlier normal runtimes, including the unchanged
plain pool as an inactive-path control. Ordinary Acero and the matched page
control remain in the screen. These runs retain Q128/Q512, the original work,
all 128 overlapping short queries and exact held-result capacities. They are
screens, not the two independent seven-block acceptance series.

`installed.toml` reuses the full SDK, relocated-consumer and isolated-wheel
qualification harness. Record paths and `arena_sha256` in an ignored host
configuration. File CPU profiles reuse the successor's Linux/M4 profile recipes;
their image hashes and native symbols must match. Keep profiling separate from
unprofiled timing. The original Acero/page gates remain open.
