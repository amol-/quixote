# One CPU turn after a completed read

This is the preserved continuation control. The newer
[I/O retirement experiment](../io_retirement/README.md) fixes a reproduced
cleanup race in its final pump. Use that stage for current qualification;
the original 8ae40466 source now fails the added cancellation-progress guard.

The fused reduction and current runnable queues change the earlier continuation
experiment's composition. Worker-balance evidence also finds useful M4 file
splits at CPU2/IO6 and CPU1/IO7. Test one bounded CPU invocation on the completing
I/O worker, preserving the configured CPU/I/O limits and 32K-row CPU turns.

After destroying the I/O callable, settle its dependency under the runtime lock.
Admit waiting queries and use the same query/context selection as normal CPU
dispatch. Continue only when this exact context wins, a CPU grant is free and
no I/O query is waiting for service. Reserve the context, pending ownership and
CPU grant before unlocking. No CPU-to-CPU continuation or caller work is allowed.
The I/O slot stays occupied through the query callback's optional CPU turn and
cleanup. Releasing it at read-body completion hides queued
reads behind borrowed workers. This also applies to write completions; writers
retain their existing chunk boundaries and stay in the full qualification.

The executor accepts synchronously through a noexcept function pointer and
stack state, or rejects without invocation. Rejection submits the already
reserved invocation normally. Both paths retain first-error handling, worker
identity and accepted-work drain. TBB borrowed lifetime stays separate from its
native pending count, preserving progress during foreign-capture cleanup.

1. Register `handoff_test.cc` before changing the engine. Both actual executors
   must fail its literal I/O-thread resumption assertion. Freeze those images.
2. Port the earlier ec5a5f4e executor/settlement implementation into the isolated
   source, replacing registry scans with current queue selection. Adopt the new
   private method in every executor. `QUIXOTE_RESEARCH_IO_INLINE=0/1` selects
   matched queued/continued behavior in this research composition only.
3. Qualify handoff, repeated leases, early I/O completion, capacity, older-query
   order, first error, cancellation/close, direct executor drain and foreign
   cleanup. Add a real pending-read progress guard. Run native/C/public probes
   and fatal sanitizers on Linux/M4, freezing and pruning each executable group.
   `carrier-red.toml` demonstrates a second pending-read case with two I/O workers:
   plain fails when the first borrowed worker's slot is released early; TBB's
   one-borrowed-callback rule is a passing control. `carrier-fault.toml` and
   `carrier-restore.toml` reproduce and restore that omission.
4. Screen exact parent and matched queued/continued images with original work,
   budgets and arrivals, including the original 5/3 and tuned file splits.
   Keep memory controls and both executors. No build/profile/transfer may overlap
   timing. Useful results require original controls, independent confirmations
   and current installed consumers; misses remain evidence, not adoption.

Recover the old implementation and its failure tests from the verified
`quixote-io-continuation-20261028` capsule. The current parent is the unchanged
fused-reduction composition. Keep the four protected Root edits intact.
