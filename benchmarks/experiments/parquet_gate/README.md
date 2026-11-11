# Original Parquet controls

Compare the complete qualified composition with the exact original stock/page
images and the qualified blocking-caller adapter. Preserve their bytes, loaded
libraries, original worker splits and the pinned required-int64 file. The actual
file has 32 row groups and three required UNCOMPRESSED PLAIN columns; the query
reads x/y. RLE also appears in metadata; no dictionary page is present.

`isolated.toml` retains the original 242-query case, CPU5/IO3 candidate and page
control, stock CPU5/IO3 and tuned CPU7/IO1. The original eager stock reports zero
active I/O workers with prebuffer disabled. Its explicit argv and user/system
CPU counters use the runner's variant bindings; no control is rebuilt or wrapped.
Keep both original and matched controls. Original file probes retain generated
input, so their RSS/pool observations cannot establish matched memory savings.

`concurrent.toml` uses 744 queries, four callers, Q128 mixed and Q512 saturated,
R1024, eight contexts, and 128 short queries starting at 100000 us every 2000 us.
The original page probe has no multi-long-caller mode. Use the qualified matched
caller for these throughput and actual/scheduled p99 comparisons. Do not replace
these Parquet counts or arrivals with the newer memory cases.

Host configuration pins all three executable hashes and actual libraries, and
keeps infrastructure paths outside source. Run each recipe with the shared
runner after preflight, for two independent seven-block series, using seeds
202611040601 and 202611040602. All builds, profiles, transfers and archive work
stop before timing. Use `report` against each original/matched control; preserve
every adverse result. Required output sums are 1609564160, with no nulls.
Comparable peak live/held/metadata memory and broader shapes remain separate
gates. A throughput miss means improve the engine; it does not change the goal.
