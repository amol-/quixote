This is the rejected I/O-framing experiment described in the research note
`quixote-owning-framing-20261106.md`. The active engine snapshot has been restored
to the qualified prepared-reader parent.

The progress guard deliberately fails against that parent: it requires reading
the page body while resumed CPU work is parked. Evaluate it only with the
experiment's scanner delta and a coherent rebuilt/installed SDK. The cancellation
and I/O-error cases use the same real CPU/I/O backends and always release gates
before checking the intended failure.

Run the pinned `owning-frame-*` TOML recipes through `scripts/experiment.py`.
Use `build` before bounded `ctest` for the standalone sanitizer contracts.
`owning-frame-reader.toml` is a focused six-test qualification; the full-suite
bounded runner requires the complete registered test map. Keep native and
sanitizer configurations separate.
