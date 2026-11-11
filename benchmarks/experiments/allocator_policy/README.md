# Allocator policy diagnostic

The bounded-chunk reader was rejected after Linux throughput and CPU losses.
Its calibrated profile includes heap trimming, but earlier destination-set
experiments also reproduce extra read/copy CPU without the query scheduler.
Neither observation establishes the cause of the latest regression.

Compare the exact frozen arena parent and bounded-chunk binaries under three
process-local glibc policies: defaults, a fixed 2 MiB mmap threshold with a
128 KiB trim threshold, and the same mmap threshold with a 1 GiB trim threshold.
The latter pair isolates the trim setting while keeping mmap policy fixed.
Setting a threshold disables glibc's automatic adjustment; do not interpret
either fixed policy as equivalent to defaults. See the
[glibc allocator tunables](https://sourceware.org/glibc/manual/latest/html_node/Memory-Allocation-Tunables.html).

Run `observe-linux.toml` through the shared runner's `check` action to record the
installed loader's interpretation, actual libraries and full-file results. Then
run `file-screen.toml` with `run`. The three-block mixed/isolated diagnostic
keeps the original work, contexts, reservations, arrivals and ownership. No
engine source, dependencies, host configuration or default allocator changes.

Use the active arena paths, augmented with `allocator_loader` (the installed
ELF interpreter). Recover `bounded-chunk-probe` from the verified
`quixote-bounded-chunk-20261104` Linux evidence capsule. It must match the pinned
image; rebuilding the rejected source is unnecessary. Preserve all policies,
absolute samples, CPU, actual/scheduled p99 and process peak RSS. RSS is not
engine retained bytes. These diagnostics do not satisfy the performance gate.

For CPU attribution, reuse `bounded_chunk/profile-file-linux.toml` with
`profile_probe`, `profile_sha256`, `profile_engine` and the retained-policy
`environment.GLIBC_TUNABLES` in separate host configurations. Keep its calibrated
registration adapter, per-thread timers and matching libc symbols. Write the
two runs to `allocator-policy-profile-parent-linux` and
`allocator-policy-profile-range-linux`, then check `profile-analysis-linux.toml`.
These longer profiled runs are separate from unprofiled measurements.

The first 36-process screen validates. Raising only the trim threshold improves
the range reader over the low-trim policy, but it still trails the parent under
the same retained policy: mixed speed 0.668, CPU 1.504; isolated speed 0.752,
CPU 1.318. Its mixed process peak RSS rises rather than falls. No allocator or
reader policy is adopted. The subsequent profiles retain extra read/reduction
CPU. Investigate input working-set behavior before another reader change.
