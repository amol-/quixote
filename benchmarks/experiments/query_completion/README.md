# Per-query completion notifications

C45 tests a private condition variable per query while retaining the runtime
mutex, completion predicate, accepted-work drain and global close notification.
It is rejected: two independent seven-block memory orders reproduce a
15.9%/17.6% Apple mixed actual-p99 loss with essentially flat throughput.
The owning runtime source and fixed native/sanitizer caches are restored to C39.

Use `scripts/experiment.py` and ignored host paths with these recipes. `baseline`
checks the original multi-waiter contract; `native` and `sanitize` qualify the
candidate. `probe` builds its separate SDK and matched reader/writer frontends.
The three screens preserve work, budgets, arrivals and original controls.
`restore-*` qualifies restoration using the protected C39 SDK. Native and
sanitizer recipes retire ordinary passing-test executables after success.

The exact candidate sources and binaries remain in the research workspace's
`results/quixote-query-completion-20261110`; the decision, all adverse results
and restoration evidence are indexed by
`notes/quixote-query-completion-20261110.md`. Do not reapply the rejected runtime
edit merely to run these recipes. Writer and reader host configurations must
stay separate because their original-control hash aliases and CPU placement
differ. Prepare both hosts before timing; do not build, profile, archive or
transfer during unprofiled measurements.
