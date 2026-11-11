# Per-file cache control

The query probe supports warm-file measurements and one timed query over a
fresh copy with `--cold-copy=NEW_FILE`. Its oracle and preflight read the original
input; only then does it prepare the copy through uncached writes. Copying,
syncing and file cleanup are outside the query timer. The buffer is bounded to
64 KiB, padded writes are truncated to the exact original length, and the copy
survives until query validation and runtime drain. Existing paths are rejected.

Cold-copy mode requires Parquet, one iteration, one caller and no cancellation.
Both executors and scheduled memory queries are supported. JSON reports
`input_cache`, `input_file_bytes` and process `storage_read_bytes` for the timed
window. Memory inputs report a null counter. These counters measure process
storage reads, not a guarantee that every byte missed cache or that the
SSD/controller cache was cold.

This implements the cache-control requirement in
[the development goal](../../../docs/development-goal.md). Reuse the native
helper build, C++20, Ninja, ccache and the configured platform linker. Work
inline; no commits, delegation, global cache flush or new engine API.

Use Linux O_DIRECT and Apple's per-descriptor F_NOCACHE with VM-page-aligned
buffers. The probe exclusively creates a 64 KiB fixture, writes a known pattern
through the uncached descriptor and closes it. It reads the unwarmed range
twice, warms it with buffered I/O, then repeats the uncached reads. Every read
is checked against the known pattern. JSON reports storage-read counters,
wall time, alignment and a fixed checksum.

The fixture is removed on success or exception. Existing destinations are
rejected and left unchanged.

Global cache flushing changes unrelated workloads. Files larger than host RAM
would consume unnecessary disk space. Neither is used here. The probe qualifies
OS-cache behavior, not SSD-controller cache state or query throughput.

Files:

- benchmarks/io_cache.h: shared descriptor policy, bounded copy and I/O counters.
- benchmarks/io_cache_probe.cc: native read/counter calibration, JSON output.
- benchmarks/experiments/io_cache/copy_test.cc: exact bytes and cleanup failures.
- benchmarks/experiments/io_cache/contracts.py: real file, known checksum,
  storage-read effect and destination errors.
- benchmarks/experiments/writer_compose/owning_probe/CMakeLists.txt: excluded
  standalone target in the existing helper build.

Run through the existing experiment harness with the native host configuration:

    uv run --no-sync python scripts/experiment.py qualify \
      benchmarks/experiments/io_cache/fixture-linux.toml \
      --paths <host.toml> --output <new-results>

Use fixture-apple.toml on macOS. The helper target is owning_io_cache_probe;
its direct entry point is owning_io_cache_probe --fixture NEW_FILE.

Observed storage-read bytes per 64 KiB read on the qualified hosts:

| Input state | Linux O_DIRECT | Apple F_NOCACHE |
| --- | ---: | ---: |
| Unwarmed, first and second reads | 65,536 each | 65,536 each |
| Buffered warmed control | 0 | 0 |
| Uncached policy after buffered warming | 65,536 each | 0 each |

F_NOCACHE alone does not establish a cold read of existing cached data. The
initial warmed-input contract fails on Apple even with a page-aligned buffer;
that evidence is preserved. Query measurements therefore prepare an unwarmed
copy after oracle/preflight validation and report observed storage I/O. The
calibration alone is not a query throughput or SSD-controller cache claim.

Use `query-native.toml` for full probe and copy contracts, `sanitize-*.toml`
for fatal ASan/UBSan copy/calibration checks, and `query-screen.toml` for the
three-block warm/fresh-input diagnostic. The latter expects `io_query_sha256`
in the host paths, naming the exact built probe. Prepare both host matrices
with `run --prepare-only`, finish all builds/transfers, then use `--prepared`.
This screen does not qualify Acero comparisons or the short-query p99 gate.

The existing `file_cancellation/probe.cc` supports `--collect-only=true` for one
non-cancelling stock/page scalar query. `--cold-copy=NEW_FILE` uses the same
preparation as the query probe. Public-completion timing and the subsequent
source drain are reported separately, along with storage bytes at each boundary.
The Arrow execution-pool peak excludes ordinary C++ allocations; held bytes use
the runner's zero placeholder and must be marked unavailable in comparisons.

Use `control-native.toml` for collection and existing cancellation contracts;
`control-sanitize-*.toml` instruments the adapter, page algorithms and exception
component directly with the qualified sanitizer compiler, without rebuilding
or retaining a historical SDK. Shared Arrow/Parquet dependencies stay external.
`control-confirm-{a,b}.toml` compares two independently ordered seven-block
fresh-input series against stock, tuned stock and page controls. Host paths need
both `io_query_sha256` and `io_control_sha256`. The control's public timer is
`elapsed_s`, selected explicitly with the runner's `wall_field`.
`control-trace-apple.toml` observes read/CPU overlap separately from those runs.

Review: alignment, short/EINTR reads, descriptor cleanup on failure, storage
counter semantics and cached-page behavior. Unsupported controls fail explicitly.
There is no buffered fallback pretending to be uncached I/O.

References:
[Linux open](https://www.man7.org/linux/man-pages/man2/open.2.html),
[Linux process I/O counters](https://www.man7.org/linux/man-pages/man5/proc_pid_io.5.html),
[Apple cache controls](https://developer.apple.com/library/archive/documentation/Performance/Conceptual/FileSystem/Articles/FilePerformance.html).
