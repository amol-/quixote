# CPU continuation at callback retirement

The borrowed/queued diagnostic rejects disabling read-completion borrowing:
M4 queued TBB loses about 7% throughput and uses 9% more CPU. Retain borrowing.
The arena study's native lock callers instead locate most mutex work in the
runtime's Run, Complete, StartIO and Pump paths.

CPU completion currently pumps once before returning to its callback, then again
when the callback releases its captures and retires. A ready context can be
enqueued on another worker even when it is the sole ready CPU turn. Test one
two-turn context with two CPU slots: it should use one native submission and
one local continuation. The guard observes real executor calls and runs on both
backends.

Start with the qualified CPU-arena source. `build setup.toml` adds the guard;
`qualify red.toml` must reproduce both failures. `build stage.toml` removes the
first pump. `qualify partial.toml` reproduces the intermediate failure: the
retirement pump also launches ready work before releasing the current slot. `build local.toml`
defers the sole remaining ready CPU turn to the existing retirement transition.
`qualify qualify.toml` checks the resulting local reuse.

Other ready CPU work and I/O still fill available grants. Before a foreign
destructor or cancellation hook, dispatch any deferred CPU work so an unrelated
query can progress. Keep the original cleanup, first-error, slot-reclaim and
accepted-work drain rules. This changes private scheduling only.

Run the bounded full registries with `ctest all-native.toml` and
`ctest all-sanitize.toml`, using their configure recipes. `io-contracts.toml`
checks borrowed and queued completion; `qualify probe.toml` disables tracing
and exercises the public C++ path. The package harness is `installed.toml`.

Preserve the qualified `completion-pump-probe` and set `completion_sha256` in
the ignored host configuration. The memory/file screens retain the exact arena
predecessor, earlier normal runtime and original applicable Acero controls.
They are three-block screens, not the two independent seven-block acceptance
series. Keep misses and resolve CPU/tail regressions before integration.

The screen does not establish a useful M4 throughput gain. Preserve the complete
experiment before `build restore.toml` reverses its three patches. Then run
`qualify restore-contracts.toml` and the CPU-arena parent's `qualify probe.toml`.
The original measured images remain controls; a restored relink must not replace
them. `cpu_arena/borrowed-screen.toml` records the preceding switch diagnostic.
