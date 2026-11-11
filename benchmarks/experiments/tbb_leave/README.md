# TBB arena leave policy

The current optional TBB backend uses the arena's automatic leave policy.
Native M4 Parquet preflight uses 31% more CPU than the original page control.
Whole-process profiles put about 20% of TBB samples in arena processing and 9%
in `swtch_pri`, with comparable query wall time. This identifies a scheduling
cost target; it does not establish the cause of the plain pool's short-query tail.

Test the pinned oneTBB 2023.1 preview fast-leave policy without changing worker
counts, reserved external slots, query policy, row turns, I/O or kernels. Its
runtime interface/version checks remain. The flag is private to the TBB target;
public query headers and the plain default do not change. No environment mode
or public setting is added. Qualification must include alternate preloaded TBB
and actual loaded-library checks before any integration decision.

Preserve automatic-policy images first. On Linux `mold-control.toml` relinks
the unchanged candidate with the development linker and checks real query
results before saving the matched automatic control. Retain the older GNU image.
On M4 preserve the qualified native image with its existing linker. Apply
`stage.toml` only to the pinned research source. Reuse the fixed native/sanitizer
trees and shared compiler caches. Existing lifecycle, cancellation, runtime,
query and installed consumers check integration; do not add a test that merely
reads a TBB setting. The measured CPU regression is the failing performance guard.

Compare fast/automatic TBB and inactive plain paths using original Parquet and
materialized-memory cases. Keep CPU/query and both tail definitions, including
adverse values. A favorable microprofile alone does not satisfy throughput or
resource gates. The whole engine remains staged until the shared goal qualifies.

The three-block screen validates all 144 file/memory processes on Linux and M4.
Fast versus automatic file CPU ratios are .987–1.010 on Linux and .999–1.001
on M4, with no material throughput gain. M4 memory CPU also stays within about
1.3%; mixed actual p99 rises 25%. Linux memory gains are small and the inactive
plain control varies too. Preserve all pairs and absolute tails; this screen
does not qualify fast leave or resolve the original page-control target.

Keep automatic policy. After freezing the prototype, run `build restore.toml`
to reverse the exact private patch and rebuild the existing probe, then
`check automatic-probe.toml` to verify the restored source and image. Their
input pins differ because restoration changes the source. Neither creates
another build tree. Full package and remaining sanitizer qualification are
unnecessary for a policy that failed its performance screen. Native and five
fatal TBB checks per host remain evidence for the tested prototype only.
