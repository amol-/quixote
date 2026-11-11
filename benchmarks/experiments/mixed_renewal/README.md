# Current mixed-writer latency

Rebuild the original mixed frontend, without edits, against the qualified parent
and current SDKs. Keep the original measured Quixote and Arrow control images
as separate controls. Only public Quixote APIs are used. Reuse the existing
helper build and `scripts/experiment.py`; no engine rebuild is needed.
The Linux parent rebuild is byte-identical to its original control. Preserve the
Apple parent rebuild separately because its image differs. Both stay in the
screen, including the identical Linux pair as a measurement control.

Measure the original required/nullable workloads and resources: 128 writes of
4,194,304 rows, four CPU/one Quixote I/O workers, four producer contexts,
Q64/R256 MiB, Zstd1, 128 short arrivals at 100 ms then every 2 ms. Retain every
short result and validate files independently outside timing. Report actual
and scheduled p99 separately. A three-block screen chooses the next diagnostic;
it cannot erase prior two-order regressions or satisfy full-engine acceptance.
Memory fields are diagnostic: the frozen Apple frontend reports RSS bytes under
its original KiB field name. No memory comparison uses that field.
