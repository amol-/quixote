# CPU cost of runnable queues and prepared reservations

Compare the exact combined prototype with the preserved SDK control using
the qualified per-thread Linux sampler from `allocation_cost`. This is a
diagnostic; sampled CPU does not measure blocked short-query latency.

Run `check allocation_cost/calibrate-registered-linux.toml` against the existing
qualified adapter and probe. Then run `check profile-linux.toml` three times
with separate outputs. The recipe replays the unchanged plain/TBB mixed-file
commands from `completion_borrow` and validates results, all short arrivals,
held capacity and drained working bytes. Keep both exact images, sampler and
runtime identity checks, raw profiles and pprof reports. No engine rebuild,
new dependency or production policy is needed.

Keep the unprofiled parent/control screen separate. Inspect sampled seconds
as well as percentages: an unchanged function's percentage can grow when
another function gets cheaper. Match source and symbols before attributing
inlined code. A CPU difference without a discriminating intervention does
not establish a mutex, allocator, ownership or I/O cause.

Use the existing shared runner and ignored host paths. Freeze and verify the
evidence before pruning duplicate images. Full Acero/page, two-series, CPU,
tail, installed-package and Apple gates remain open.

All twelve profiles validate. Plain positional reads still account for about
half of sampled CPU; the combined prototype's Pump uses fewer sampled seconds
than the SDK in every block. TBB backoff remains substantial, and profiling
reverses some unprofiled comparisons. These captures do not establish the
latency regression's cause. The next engine experiment composes bounded cached
reads and cooperative yielding with the runnable queues, retaining prior cache
losses and every original gate.

The runner now enforces declared input hashes for build/check/qualify as well
as timing. Six real-process cases fail before the fix and pass afterward; all
103 shared tooling checks pass on Linux and Apple. Five additional Linux tests
exercise the actual profile validator: bad receipts in every position and an
empty earlier file must fail. Use `jq -s -e` with the record count and `all`;
plain `-e` can ignore an earlier false result. All twelve saved captures pass the
corrected validator on independent replay. The Linux suite passes 108 checks;
Apple passes 103 with the five Linux-only cases skipped. This changes the
research workflow, not engine source or performance acceptance.
