# Reuse completed aggregate state

`Pipeline::Finish` runs after input work settles under the pipeline mutex.
The candidate merges into the first context's private accumulator/decimal
vectors, then uses the existing result builder. Empty vectors are initialized;
other contexts merge once. Published buffers, query admission, working bounds,
scheduling and output ordering stay unchanged.

The real nullable, offset-input test collects 512 sums in a 96 KiB working
budget and checks all values after runtime close. The original implementation
fails that guard on Linux and Apple; the candidate passes both query backends.
A 112 KiB calibration passes the original and is retained as such. The 16 KiB
exhaustion check remains. Do not infer a peak-memory ratio from budget settings.

Run `native.toml` and `sanitize.toml` through the bounded shared CTest runner,
then `probe-*.toml` against a separate candidate install prefix and the reused
probe build. Exact previous/current image paths belong in ignored host files.
The `screen.toml` recipe reuses the existing serial/eight-caller small-sum work
to check complete per-query CPU cost, followed by original mixed-work guards if
promising. Do not claim a general speed gain from allocation removal or lower
the original CPU/p99 and Acero/page acceptance thresholds.

Existing arrival records are analyzed with `broad_scan/latency.py`, validating
all 560 processes first. Apple parent/candidate arrival lateness is similar,
with clustered actual submissions. That observation does not explain away the
actual-p99 finding. Historical worker traces and isolated CPU profiles have
different source/observer scopes; no new observer is added here.

Results and exact recovery references belong in the research workspace's
`notes/quixote-aggregate-merge-20261107.md` and matching results directory.
Reuse fixed native/SAN/helper builds, Ninja, ccache, uv and the native linkers.
No build, archive, transfer or profile may overlap unprofiled measurements.

The screen is complete: 48 processes validate, but the Apple cost benefit is
too small to justify expansion. Plain concurrent CPU falls 2.4%; plain serial
CPU rises 1.3%. TBB serial and concurrent CPU also rise slightly on Apple.
Keep the resource proof staged and restore the qualified parent; no mixed-load
confirmation or package matrix is warranted. `restore.toml` requalifies both
query/parallel backends under native and sanitizer builds. `restore-probe-*.toml`
uses the existing decoded-page SDK and verifies the exact parent probe hash.
