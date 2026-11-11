# Native-page layout of owned reads

Characterize whether destination alignment helps the warm positional-read cost
seen in native M4 profiles. The earlier reader alignment study measured Linux
only. This spike compares the same exact `pread` loop and complete destination
consumption with 64-byte alignment, native-page alignment, and destination/file
offset congruence modulo the native page size. It changes no engine policy.

Read 64 changing ranges separated by 23-byte headers, starting at file offset 13.
The changing offsets avoid assuming that every Parquet range is page aligned.
All variants allocate the same capacity. Validate every range, destination
canaries, checksums and truncated reads before timing. File creation, page-cache
warming and validation are outside the timed interval. Record the actual page
size; Linux and Apple measurements are separate characterizations.

Use the shared runner with `qualify.toml` and `screen.toml`. The small Ninja
sidecar lives inside the existing experiment workspace, uses ccache and the
qualified compiler, and links with mold on Linux. Preserve only its sources,
commands, measured images and raw results. Do not run another package matrix.
An alignment benefit here still needs a bounded reader implementation and
original whole-query comparisons before adoption.

## Result: keep the reader unchanged

All 15 native and 15 fatal ASan/UBSan checks pass on each host. One independently
launched seven-block screen per host validates all 168 measured processes.
The observed page sizes are 4096 bytes on Linux and 16384 on M4; all 64
congruent destinations actually match their file offsets modulo that page size.

| Read bytes | Congruent / normal speed, Linux | M4 | M4 faster pairs |
| --- | ---: | ---: | ---: |
| 16384 | 1.082 | 0.979 | 0/7 |
| 131072 | 1.077 | 1.044 | 7/7 |
| 160023 | 1.084 | 1.053 | 6/7 |
| 1048576 | 1.035 | 0.992 | 2/7 |

Page alignment alone has M4 ratios 1.013, 1.035, 0.999 and 1.008 respectively.
The primitive's small, size-dependent gains do not establish an engine benefit.
Keep the current reader: this does not justify padding every buffer or another
package/acceptance matrix. The earlier Linux whole-query alignment regressions
also remain relevant. These short warm single-thread measurements do not qualify
cold reads, concurrent-query behavior, budgets or retained memory.
