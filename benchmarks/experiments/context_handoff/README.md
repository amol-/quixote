# Collection handoff phases

Determine which wall-time boundary grows when compact collection improves
throughput but loses short-query latency. Keep the qualified generic and compact
images. First finish and freeze the remaining 22 sanitizer checks for the compact
candidate, then preserve its untraced probe before rebuilding the same native
configuration with the observer.

Full task tracing changes the workload substantially. Add a query-only mode to
the existing recorder: caller CPU, query admission, output publication/handoff,
runtime-mutex acquisition during table export, and final return. Omit per-task
timestamps and CPU clock calls. Missing task measurements must remain unobserved
in reports. The explicit v3 format records the detail level; frozen v2 evidence
keeps its matching frozen tools.

Start with `red.toml` after staging its native tests. The unchanged recorder must
fail both query-only guards. Capture those images before changing the recorder.
Qualify full and query-only recording, overflow and lifetimes on Linux and Apple.
Compare untraced, compiled-but-disabled and query-only modes for both algorithms
before attributing a latency cause. Preserve the original Q512/R1024 workloads,
mixed/saturated cases, arrival schedules and both executors. Trace observations
do not replace the independent unprofiled performance series.
