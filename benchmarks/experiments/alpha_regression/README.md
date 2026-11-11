# Alpha against the qualified C39 parent

Check whether API and packaging changes regress the existing reader workloads.
The query frontend, cancellation helper and CLI checks retain their C27/C39
source identities. Build that frontend against a coherent current installed SDK;
preserve the original C39 image rather than rebuilding the control.

`qualify.toml` builds the existing helper and runs its full CLI contract checks.
Set `source` to the benchmark frontend tree and `engine_source` to the source
matching the installed SDK. These can differ. The helper's
`QUIXOTE_ENGINE_SOURCE` selects private headers: its trace wrapper constructs
private `Input` objects, so old layouts can crash even though public API calls
compile and run. Keep the helper CMake project in `probe_project`; pin it and
the SDK's private pipeline header in the recipe. Do not overwrite an old
research source tree to repair this mismatch.

`memory.toml` and `parquet.toml` retain the original six workload shapes,
iterations, resources, arrival schedules, literal results and held capacities.
Compare alpha plain/TBB with the matching C39 backend. Host paths, native SDK
hashes, candidate/source identities, loader checks and placement belong in the
ignored local paths file.

Prepare inputs and exact images before timing. Begin with one full-work block;
then use two independently ordered seven-block series when the screen warrants
confirmation. Use the existing runner's `run --prepare-only`, `run --prepared`
and `report` commands. Replay each report with its recorded seed/block count and
the matching `parent_plain` or `parent_tbb` baseline. Preserve absolute samples,
CPU, actual/scheduled p99 and every adverse result. No build, profiler or artifact
transfer overlaps unprofiled measurements.

`latency-controls.toml` adds two labels for each identical plain-pool image and
an idle short-query case. It retains the original saturated case, and submits
the same 128 short sums after a tiny long query has finished in the idle case.
Use these as timing-variation and inactive-path controls before attributing a
tail shift to engine work. Its all-plain interleaving differs from the original
plain/TBB matrix; a reversal does not erase an earlier adverse result.

This is a parent regression check, not a replacement for Acero/page throughput,
native-memory, cancellation, admission/ready-delay or writer acceptance. A
single block cannot establish a repeatable regression or its cause. Native
`-O2` results do not establish Python wheel performance.

## Clock-only arrival diagnostic

`arrival-clock.toml` builds two small platform-only executables on Apple: the
original `std::this_thread::sleep_until` path and `mach_wait_until`. Both use
the same 128 deadlines at 1 ms spacing, with one caller or 128 callers. No
Quixote, Arrow or TBB code is linked or executed. The separate CMake project
also builds the sleep control on Linux for CLI checks.

Use the existing runner's build/check, prepare, run and report commands. Native
clock ticks are anchored after the steady-clock start and rounded up; recorded
arrivals must not precede their deadlines. Worker failures are collected before
joining, and a thread-creation failure releases already-created callers.
The CLI checks shape/deadline contracts without a performance threshold.

Inspect each block's `short_latency` launch-lag fields. The apparent actual
latency here measures only a second clock read; CPU includes thread creation,
and wall time is mostly the prescribed schedule. Their ratios are not query
performance. Keep the original engine benchmark and its adverse results; this
diagnostic neither changes its arrivals nor clears a candidate regression.
