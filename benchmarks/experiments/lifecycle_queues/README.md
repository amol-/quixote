# Query lifecycle queues

The probe's `--parked-queries=N` option leaves real streams at consumer
backpressure while foreground queries execute. Each stream publishes eight
literal x values before timing, with a 64 KiB query budget and one context.
It retains its active reservation until the consumer resumes. There is no
caller thread per parked stream. After timing, every stream must yield values
0 through 7, then EOF, and release its working reservation. The normal foreground
oracle and accounting checks still apply. Acero, cancellation and executor-wrapper
modes do not support this diagnostic option.

The parent scans its entire strong query registry for admission and stopping
work on every dispatch. The prototype keeps separate intrusive admission and
stopping queues, with one lifecycle link per query. Active/finalizing queries
occupy neither queue. The registry still owns queries and supports session and
runtime cancellation. Oldest-fitting admission, runnable-query rotation, worker
capacities, accepted-task settlement and outside-lock capture destruction remain
unchanged. Cross-query cleanup follows stopping order; no public cleanup ordering
contract is introduced.

Both variants remain staged. V1 adds a link; V2 reuses the I/O link outside the
Active phase and adds only 32 bytes per runtime. Both fail repeated mixed-query
tail guards. The owning engine is restored to its qualified parent; recover the
matching prototype source and SDK before using candidate recipes. The new probe
and queued-admission/cancellation-hook tests remain available on the parent.

Use the shared runner with an ignored host configuration:

```sh
uv run --no-sync python scripts/experiment.py qualify \
  benchmarks/experiments/lifecycle_queues/probe.toml \
  --paths <parent-host.toml> --output <new-parent-qualification>
uv run --no-sync python scripts/experiment.py run \
  benchmarks/experiments/lifecycle_queues/screen.toml \
  --paths <measurement-host.toml> --output <new-screen>
```

Capture the parent image before rebuilding the engine. `candidate.toml` reuses
the native build/helper slots, installs a temporary SDK and checks the public
probe plus runtime/query/parallel/cancellation/lifecycle/drain contracts.
`sanitize.toml` checks those engine contracts against the qualified sanitizer
compiler/runtime. `native-suite.toml` and `sanitize-suite.toml` run complete suites
through the shared bounded runner; ordinary passing images retire after every
target succeeds. Use the host's recorded compiler and linker flags for both
parent and candidate.

The screen uses 0/64/512 parked streams, 8,192 foreground collections per process,
five CPU workers and three I/O workers, with one active foreground caller.
`confirm-a.toml` and `confirm-b.toml` use independent seven-block orders.
`mixed-guard.toml` retains the original six memory/file isolated, mixed and Q512
shapes and adds the previously established 129 MiB runtime-admission shape.
Keep matched plain/TBB comparisons separate. Snapshot parked reservation and
metadata bytes before timing; final held bytes belong to the foreground output.

This workload diagnoses execution cost with suspended consumers. It does not
replace the original Acero/page throughput controls, comparable-memory route,
mixed short-query p99, cancellation, cold/blocked I/O or package gates. Do not
accept the prototype from the parked-stream gain alone. Preserve adverse samples
and exact source/images, use fixed build/cache slots, and never overlap timing
with builders, profiles, archives or transfers on either host.
