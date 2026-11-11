# Private compact decimal sink batches

Compare the preserved compact writer with private narrow scan-to-writer batches.
The public writer probe's `parquet` source mode writes its input using Arrow
before timing. Footer planning is also outside the timer; scan execution,
encoding, I/O and atomic output publication are inside. Independent Arrow
readback checks first/last output files outside timing.

Use `scripts/experiment.py` with an ignored host paths file:

- `ctest qualify.toml`: focused writer, reader and interchange contracts.
- `ctest all-native.toml` / `all-sanitize.toml`: complete native qualification.
- `qualify probe-baseline.toml` / `probe-candidate.toml`: the same maintained
  probe against separate parent/current SDKs, with real CLI guards.
- `run screen.toml`: three-block diagnostic; `run confirm.toml --seed SEED`:
  seven-block confirmation, repeated with a second independent seed.
- `qualify package-PLATFORM.toml` / `consumers-PLATFORM.toml`: fresh installed
  wheels and relocated downstream consumers, using the existing fixed caches.

Both engines use four CPU/one I/O workers, four producer contexts, Q64/R128 MiB,
131072-row output groups and 8192-row pages. The screen repeats 16 transcodes;
confirmation repeats 256. Required ramp and nullable irregular p9/p18 cases
include an unchanged int64 control. A sampled working-byte high water mark is
diagnostic and does not establish comparable actual peak memory. These prepared
isolated cases do not replace original mixed, latency or cancellation gates.
