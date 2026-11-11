# Bounded cached reads with runnable queues

Start from the qualified queue/reservation combination, without completion
borrowing. Compose the earlier cached-read/yield implementation with it. Keep
the exact parent image with executable permissions (use `cp`) before changing
the staged source. Preserve the 512 KiB attempted-read limit, competitor check
after 128 KiB, 32K scan row quantum and actual fallback I/O. Use the two
CPU-ready queues to answer whether
a different query is ready; exclude the current query, waiting I/O, queued
admission and terminal queries. No new scheduling priority or public API.

Revalidate the relevant old observations by their frozen hashes before porting.
The historical-validator audit remains open beyond these observations. Recover
only selected old sources; merge their cached-reader changes into the current
parent so prepared bounds and sorted imports remain intact. Record conflicts
and source provenance. Reuse and strengthen the actual reader/runtime tests,
including partial reads, byte bounds, yielding, cancellation and first failure.
Observe a discriminating failure before implementation.
`replay-patches.toml` checks all fourteen qualified source files, the hint
mutation and the exact parent restoration in a small disposable source copy.

Qualify both hosts in the fixed native/sanitizer trees with shared ccache, then
freeze and prune completed qualifiers before the unchanged twelve-case screen.
Keep exact combined, SDK and original controls and every adverse cache result.
An implementation screen does not replace the two independent Acero/page
series, CPU/tail, installed Python/C++ or embedding gates.

`memory-acceptance.toml` retains the original ordinary Acero image with five,
six, seven and eight CPU workers. Run and replay two seven-block series with
seeds 202611030711 and 202611030799. Its declared held capacities come from
the current importer and match the screen; payload and workload are unchanged.
Parquet acceptance also needs the original tuned-stock and checkpoint20 page
images, alongside matched controls. Keep that comparison distinct from this
four-way Quixote screen.

`memory-tuning.toml` reuses the existing eight-worker tuning screen. Keep the
original five CPU/three I/O split and add six/two and seven/one, alongside
every Acero CPU control. This tests resource allocation for memory-only work;
it does not change runtime defaults or replace the original acceptance cases.
