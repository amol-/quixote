# Header-startup counterfactual

Research only. The shared-range cold trace spends about 3.7 ms reading the
leading four bytes before any data I/O is dispatched. Test that contribution
by reading those four bytes from the fresh copy before query timing. The
production reader still validates the header normally. No engine API, reader
policy or acceptance control changes.

`query_probe --cold-copy=NEW_FILE --warm-header=1` explicitly reports a partially
warmed input, the requested warm bytes, storage-read delta and elapsed warm time.
Kernel read-ahead may fetch more than four bytes; do not call this a cold-input
speedup or use it to qualify an engine performance target. Compare the new
driver's default path with the exact previous driver as well as the warmed case.
Trace the actual data-read geometry separately; it may change with cache state.

`contracts.py PROBE FIXTURE WORK` uses the pinned large numeric fixture to check
literal query results, actual storage activity during warming, default behavior,
invalid combinations and copy cleanup. Use the existing helper build slot and
shared experiment runner. Preserve the old measured image before rebuilding;
freeze compact sources, recipes, measured images and raw results afterward.

Two independent seven-block series validate 168 queries across Linux and Apple.
Apple's timed-query gains mostly relocate a 3.4–3.7 ms prefix read outside the
window; adding it back does not establish a consistent gain. Linux's effect is
smaller and also varies. Read geometry can change with the adaptive policy.
Keep this tool as a diagnostic, with the full original engine gates unchanged;
the research workspace's `notes/quixote-header-warm-20261108.md` owns the results.
