# Installed binding refresh

Use after `scripts/qualify_install.py` has qualified the unchanged native engine.
Restage the final source and Python tests in that workspace, verifying every
sdist member, then run `qualify.toml` through `scripts/experiment.py qualify`.
Host paths and input hashes belong in the ignored paths file.

The recipe reuses the wheel cache, reinstalls the wheel into the existing bare
and interoperability environments, runs all installed Python tests and executes
the user quickstart. It does not renew native, sanitizer, optional Arrow/TBB,
portable-wheel matrix or performance qualification. Preserve those source scopes
and the initial qualification separately. Keep the source root while its cache
is active; remove temporary environments after freezing the required artifacts.
