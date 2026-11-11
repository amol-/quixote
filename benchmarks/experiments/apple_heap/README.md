# Native Apple requested-allocation observer

Research tools only. No engine code or default policy changes. The observer,
decoder, 13 decoder cases and calibration come from the qualified October 30
experiment; `provenance.json` identifies unchanged and derived files. The common caller additionally
supports a fresh uncached input copy through the shared benchmark I/O helper.
Link the harness against the current installed SDK to renew the evidence after
engine changes. Reuse the small helper build directory through
`configure-concurrent.toml` for the current recorder. The older `configure.toml`,
`observe.toml` and `confirmation.toml` retain their historical source pins;
restore their qualified sources when reproducing those studies.

Calibrate actual Buffer, PMR and Arrow allocations first. Observe complete
allocation lifetimes, aliases and transient/concurrent peaks. Reject dropped or
truncated captures. Requested-live bytes exclude allocator rounding/caches,
stacks, VM, RSS and observer storage. The private `malloc_logger` ABI must be
qualified on each host. Its allocation-free spin lock can perturb scheduling.
Observed times cannot qualify throughput, CPU cost or latency.

Input/oracle construction precedes tracking. Tracking includes runtime, imports,
query construction, working storage, metadata and output. The query peak stops
before final validation; output release is observed separately. Compare with the
preserved original Acero/page observer, whose own warmup remains in scope.
Original uninstrumented performance controls remain unchanged.

`--cold-copy=NEW_FILE` requires Parquet, one iteration and one caller. The shared
64 KiB helper creates the unwarmed copy after the oracle and before allocation
tracking, and keeps it through runtime teardown. JSON identifies the input cache
state and storage reads. Compare exact linked SDKs with the same observer; its
timings are instrumented. Run `test_cold_probe.py PROBE FIXTURE WORK` against the
large numeric fixture to check real cold I/O, allocation replay, cleanup and
rejection of existing destinations or repeated cold queries.

`observe.toml` measures one/four callers with the common harness. The two-series
`confirmation.toml` compares the preserved original stock/page observer against
the current SDK. Original page counters exclude its warmup, while allocator
tracking includes warmup and all three subsequent queries. Its counter
expectations therefore describe three iterations, not four.

`report.py CAPTURE_DIRECTORY` validates results and replays the raw events after
relocation. `--plan CORRECTED_PLAN.json` supports an explicitly recorded metadata
correction while preserving the original plan and failed report. It never runs
queries. The report uses control lower bounds divided by candidate upper bounds;
the decoder's generation bounds do not quantify observer perturbation.

Use the shared experiment runner and host paths for build/check commands. Keep
exact binaries, flags and raw events in a verified capsule; remove duplicate
transport and unpacked output afterward. Never capture a generated build tree.

For the original 744-query concurrent workload, build the recorder with
`-DQUIXOTE_HEAP_EVENT_CAPACITY=33554432`. The unchanged 4M-event image drops
19.2M events on a real saturated page-control run; that incomplete capture
cannot establish a memory peak. The larger buffer reserves 1.25 GiB of virtual
recorder storage, with only recorded pages touched. It is excluded from the
requested-live accounting and remains confined to this research executable.
The event array is allocated before the hook is installed, avoiding the native
linker's crash with a large static array. Calibration checks that this allocation
does not enter the measured peak.

Validate one capture with `report.py DIRECTORY --plan PLAN --capture NAME`,
then use the shared runner's `freeze` and `prune` commands to remove its raw
events before starting the next process. `report.py DIRECTORY --plan PLAN
--archives CAPSULE_DIRECTORY` restores and replays one capsule at a time,
including after relocation to Linux. Declared short-arrival schedules are
checked along with results and lifetimes. Instrumented times remain ineligible
for throughput, CPU or latency acceptance.

The full-run protocol uses Zstandard level 9. A native event sample compresses
from 160 MiB to 18.0 MiB at level 3 in .32 seconds, 14.3 MiB at level 9 in 1.62
seconds, and 12.8 MiB at level 15 in 10.74 seconds on the analysis host. Keep
only one raw capture, reserve its maximum size before launch, and measure the
compressed footprint before confirming the full matrix. The new protocol does not
change the unresolved historical archive-retention policy.
