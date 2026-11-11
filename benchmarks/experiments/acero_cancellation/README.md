# In-memory cancellation comparison

The query probe now compares prepared materialized filter/project and scalar-sum
queries on Acero, Quixote's plain pool and optional TBB. The logical Acero
declaration is the same source/filter/project/optional-aggregate plan used by the
ordinary control. Each execution constructs its physical plan inside the caller.

All callers announce after registration and immediately wait for collection.
After the cohort is registered, the coordinator cancels the session or calls
`StopProducing()` on every Acero plan. Receipts retain successful completion
races, validate their ordered/null-aware output, retry an independent query after
every cohort and reuse the prepared query at the end.

Acero's `finished()` is its documented query-task completion boundary. The
receipt records executor settlement after caller observation and output release
separately. It waits for the dedicated Arrow pool to become idle, then checks
that its execution-buffer allocations are zero. Neither public completion marker
claims to include every final worker bookkeeping instruction.

Acero has no Quixote session, query/runtime budget, context limit or I/O pool.
Those limits are reported as unsupported; Arrow's pool counts execution buffers
and cannot establish comparable working/held/metadata memory. The comparison
uses five CPU workers for every backend; Quixote's three I/O workers are idle
for these memory inputs. The source morsel is 32,768 rows for both engines.

Use the existing shared runner and an ignored host configuration:

```sh
uv run --no-sync python scripts/experiment.py qualify \
  benchmarks/experiments/acero_cancellation/probe.toml \
  --paths <native-host.toml> --output <new-qualification-directory>
uv run --no-sync python scripts/experiment.py run \
  benchmarks/experiments/acero_cancellation/screen.toml \
  --paths <measurement-host.toml> --output <new-screen-directory>
```

`sanitize.toml` qualifies the probe and its instrumented Arrow adapter plus the
query/parallel tests for both backends. Restore the original adapter-OFF sanitizer
configuration afterward. Reuse the helper slot and preserve selected images
before changing its compiler or flags. The screen uses three randomized blocks,
six memory cases and 32 cohorts per process. Cancellation stops variable work;
process wall/CPU include validation and retries and are not throughput ratios.
This control does not replace the preserved Parquet/Acero/page controls or close
the broader performance gate.
