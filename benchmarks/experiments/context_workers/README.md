# Context-to-worker transitions

Use the existing full Linux/M4 reservation-delay traces for the current qualified
parent before building another observer. Count only actual CPU invocations,
grouped by query generation and context. Distinguish CPU-to-CPU resumptions from
I/O-to-CPU handoffs: computation on its read producer can change CPU worker and
still preserve the input's producer locality. Cancelled entries without an
invocation do not establish a data-context move. Query-only traces collect no
worker evidence. Reject overlapping CPU invocations and incomplete scopes.
These are invocation identities, including control-only turns; the trace does
not report rows processed per invocation. A stable thread can still move between
OS CPUs. Do not label these counts data-cache misses or CPU migrations.

Extend the shared replay tool with these counts. First run literal behavioral
guards, including reused query addresses, separate contexts, I/O roles and return
movements. Reprocess the frozen mixed parent traces for plain/TBB on both hosts,
with exact native-PID receipts and original work. Restore one large CSV at a
time, then verify/prune it against its existing archive. Do not duplicate traces,
binaries, SDKs or environments in new evidence.

Earlier preferred-worker and ready-context experiments already reduced some
transitions without reliable throughput gains. These counts cannot establish
cache cost, an OS migration cause or a speedup, and do not justify reviving those
policies. Keep the submission candidate staged and original gates unchanged.

## Result

All 39 replay contracts pass, including the new generation/context/role guards,
cancelled entries and query-only captures. A query-generation mutation and a
sole-read-gate mutation fail their behavioral guards; restoring the tool passes.
Four complete parent traces, 872 queries each, replay against their actual PID
receipts with no dropped events or overlapping CPU invocations. The untraced
parent identities are the current Linux/M4 controls.

Long-query CPU invocations change worker on roughly 78–80% of resumptions on
both hosts/backends. Linux records no asynchronous data-read transitions. M4
records 190,464 I/O-to-CPU transitions per backend, but only 16 plain / 3 TBB
continue on their I/O worker. Pending reads are the sole runtime eligibility
blocker in 128,824 plain / 128,842 TBB completions (about 67.6%). This measures
an opportunity at the existing checks, not available physical carriers or a
predicted benefit. The native progress guards still prohibit deleting that gate.

Revisit the qualified shared CPU/I/O carrier work and its adverse results before
another architecture prototype. Worker preference alone has no established
throughput benefit. No runtime, pool, kernel, API, new native build or fresh timed
query changes are part of this study. Restore only one CSV at a time and prune
each verified duplicate; retain the old archives as the raw-data owners.
