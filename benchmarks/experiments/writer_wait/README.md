# Writer caller-state diagnostic

Use `qualify.toml` and `recorder-contracts.toml` with the fixed native/helper
caches and current owning source. The qualified SDK and original timing images
remain separate. Only the traced benchmark emits the per-thread getrusage
brackets, before sleep and outside short-query timing.

On native Apple, `observe.toml` records the unchanged required Zstd writer shape
with query-only events and System Trace, retaining a disabled-recording control.
It exports syscalls and thread states and invokes existing task/caller tools.
`caller_trace.py --queries` matches process/thread identities and rejects missing
anchors, inconsistent clock intersections and overlapping state intervals.
Each reported phase uses the midpoint offset and retains its uncertainty bound
and unaccounted time. Blocked time is not automatically mutex ownership; runnable
or preempted time is not CPU execution. Profiling is diagnostic, never a timing
acceptance result. Retain raw evidence before restoring trace-disabled caches.
