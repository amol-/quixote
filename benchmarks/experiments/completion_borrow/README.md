# Borrowed completion ownership

An accepted executor closure already owns QueryState. Its local Completion
can reference that shared_ptr while the closure is running, avoiding a second
strong reference. Both executors destroy the closure after invocation and
before publishing settlement. Keep the strong task capture; never capture a
reference to LaunchLocked's argument or the registry entry.

This changes only the private completion scope. Budgets, queues, row quanta,
operators, headers, output ownership, first-error handling and public APIs stay
fixed. Start from the qualified prepared-reservation/queue combination and save
its runtime.cc under `completion-borrow-parent`, plus its exact query image at
`completion-borrow-control`. Preserve the protected root edits.

Use the shared runner to qualify `baseline.toml` before applying `stage.toml`.
Then qualify `qualify.toml` and `sanitize.toml` using the existing native and
qualified sanitizer configurations. Existing last-owner, accepted work, first
error, capture settlement and worker-close tests are behavioral gates. No test
of shared_ptr use_count or source syntax substitutes for them.

Freeze exact code, images and receipts and prune completed qualifiers before
`screen.toml`. It preserves the established twelve cases, budgets and arrivals.
Keep default, matched and combined-parent controls separate. A favorable screen
still needs independent confirmations, original Acero/page and installed
consumer gates. Preserve any rejected candidate before qualifying `restore.toml`
and requiring the exact original combined image again.

Host paths belong in ignored configuration. Sync complete managed source bundles
to Apple, including imported cases and helper modules. Detailed evidence belongs
to the research workspace's `quixote-completion-borrow-20261102` note and capsule.

The Linux/M4 screen validates all 288 processes after 53 native/C and 25 fatal
sanitizer checks per host. Some Linux cases improve against the combined parent;
M4 changes are mostly small and several actual tails worsen. Linux mixed plain
file speed is 0.923 against the matched SDK, with CPU 1.073. Saturated TBB actual
p99 is 1.164. The change does not clear the complete-engine gate or establish
redundant reference ownership as the earlier losses' cause. Keep it experimental
and restore the exact combined parent using `restore.toml`. Both hosts have
returned to their exact parent images, with all 53 native/C, public probe and
five fatal restoration checks passing. Completed test executables and verified
transport duplicates are removed.
