# Runnable queues with prepared reservations

This experiment composes the explicit runnable queues with the earlier typed
remaining-allocation bound. Admission still requires the declared budget Q.
After finite table-collect preparation, a query may reduce its reservation to
current charged allocations plus a conservative bound on future allocations.
Reservations never grow or wait. Exceeding the certificate is Internal; exceeding
Q is ResourceLimit. Other plans and saturated/unknown bounds keep Q. Output
ownership and transfer to held bytes remain unchanged.

The certificate covers typed/null output, retained integer and decimal scratch,
selection and descriptor growth, ragged input and concurrent imported batches.
It requires a deterministic input-owner importer. That dependency is a separate
image and control; no packing, slab, kernel or context-quantum change enters.
The private BudgetState grows from 64 to 72 bytes. Rebuild all dependents with
the host's existing native and qualified sanitizer toolchains.

Start from the qualified queue candidate, preserving root edits and original
controls. Save its six private sources and CMakeLists.txt under the workspace's
`ready-reservations-parent`. Use the shared runner in this order:

1. Apply `integration.toml`, then qualify `red.toml`. Both parked-query progress
   guards must fail at `independent_ready` after draining; alias checks pass.
2. Freeze red sources/images. Apply `importer.toml` and qualify
   `importer-qualify.toml` and `importer-sanitize.toml`. Progress must still fail.
   Save this source as `ready-reservations-importer-parent` and freeze/prune its
   qualification executables. Preserve `ready-reservations-importer-control`.
3. Apply `stage.toml`, then qualify `qualify.toml` and `sanitize.toml`. These
   include the unchanged queue contracts, real PMR failures, parked-query
   progress, typed/ragged/null/alias stress and canonical grant activation.
4. For each undercount patch, point the host configuration's `mutation_patch`
   at that patch and qualify `mutate.toml`. Native/sanitizer stress must report
   the specific prepared-bound error on both pools. Freeze/prune each batch,
   then apply `unmutate.toml`. Restore and qualify the complete unmutated source
   before measurements.
5. Freeze exact source, images and receipts, then prune completed qualifiers.
   Run `screen.toml` only after all builds/transfers finish. Compare against
   queues, importer-only and original/matched controls. Preserve adverse pairs.

The older implementation and tests come from the verified typed-reservations
20261030 capsule; the current research note records exact input hashes and port
decisions. Current-host paths belong in ignored configuration. Sync complete
managed source bundles to Apple, including imported cases and runner modules.
These screens do not replace independent confirmations, original Acero/page,
installed C++/Python or embedding acceptance. `restore.toml` returns the isolated
SDK to its exact queue parent after preserving a rejected combination.

The initial Linux/M4 screen validates all 360 processes. Against the queue
parent, the combination improves saturated memory throughput by 10–12% on Linux
and about 35% on M4. M4 saturated CPU use drops about 20%. Linux saturated TBB
actual p99 rises in all three pairs; single-query CPU and other tail costs also
miss intermediate controls. Keep the combination experimental and active in
the isolated SDK. None of the original Acero/page, independent-confirmation or
installed-package performance gates is cleared by these results.
