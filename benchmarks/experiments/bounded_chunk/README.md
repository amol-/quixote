# Bounded positional column reads

Revisit read granularity on the qualified CPU-arena parent. Earlier positional
whole-chunk reads reduced requests and improved the restricted M4 workload by
about 13%, but did not clear latency, actual-memory or embedding gates. The
current demand reader still crosses CPU/I/O boundaries at page refills.

For scalar aggregates, estimate future expression/selection/accumulator storage
and pass that private bound to the scan. Permit complete uncompressed column
chunks up to 2 MiB only when all contexts' conservative input/decoder allowance,
current charged state and future downstream storage fit Q. Unknown bounds,
grouping, materialized output, compression and larger chunks retain demand
reads. Keep fresh allocations across row groups; do not retain consumed chunks.

CPU invocations keep their 32K row and byte budgets. File reads remain positional
I/O tasks. No mmap, public policy switch or runtime scheduling change. Published
storage stays immutable and aliased storage cannot be reused for writes.

Implementation and checks:

- Add a real-file-boundary guard with two required numeric columns and several
  pages, fixed contexts and a literal filtered sum. The parent must fail the
  one-read-per-column assertion. A tight-budget case must still succeed using
  smaller reads.
- Bound optional input using the earlier headroom model, updated for current
  integer/decimal scratch and scalar output. Port the private scan seam and its
  test implementations together. Leave unsupported optional policies disabled.
- Qualify native and fatal sanitizer behavior, low/wide budgets, cancellation,
  nulls/dictionaries/compression, retained output, public probes and embedding.
  Measure requested bytes and real allocated/live/held/RSS observations; fewer
  requests alone are not a performance or memory gain.
- Run native M4 and Linux screens against the exact arena parent, earlier runtime
  and original Acero/page controls. Acceptance still requires the full goal's
  independent seven-block series and CPU/latency rules. Preserve adverse cases.

Only query/interchange APIs are public. This is a staged candidate, not an
accepted implementation or a change to memory-limit semantics.

The first version is rejected. Both hosts pass 110 native and 100 fatal
sanitizer checks, expanded guards, queued/borrowed I/O and public-probe/loader
checks. All 270 screen processes validate. The one-group guard falls from
18 reads to two with identical requested bytes; tight budgets and chunks over
the optional limit retain smaller reads. Linux file throughput nevertheless
falls 30–40%, with 40–70% more CPU. M4 plain gains only 2–3%; mixed TBB gains
20% but isolated TBB CPU rises 14%. This does not meet acceptance.

Qualified Linux profiles show increased preadv2 and AVX2 reduction CPU plus
visible heap trimming. They do not establish a root cause. A second version
routes optional ranges directly to I/O rather than CPU ReadAvailable. Both
Linux backends first fail its role guard, then pass ten native and six fatal
checks plus public probes. Its 18-process mixed pilot reduces plain CPU about
19% against the first range version without recovering throughput; TBB worsens.
This version is rejected too. No SDK/wheel or Apple qualification is claimed
for the second intervention.

Fresh reproduction: build setup.toml, qualify red.toml, then build stage.toml
for the first reader. io-red.toml exercises the stricter role guard against it;
build io-placement.toml before the latest qualify.toml. io-guard.toml is an
overlay for the earlier recorded test revision; fresh setup already includes
it. Earlier copy recipes remain in the archived tools used for those runs. The source/image pins in the original screen recipes
identify the first reader. io-pilot.toml compares both readers with the parent.
Keep the exact before/after source archives and original run recipes.

After preserving evidence, build io-restore.toml on the second version, then
build restore.toml on both hosts. Verify original source pins, legacy private
contracts and byte-identical parent probes. The overall goal stays open.
