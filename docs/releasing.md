# Alpha release preparation

The release deliverable is one source distribution, eight tested wheels, relocated
C++ SDKs and a user guide built from that source. The current development version
is not the final alpha. Candidate generation does not authorize publication.
The current local candidate is described in [0.1.0a1 notes](releases/0.1.0a1.md).
See [the roadmap](roadmap.md) for the remaining work and
[development](development.md) for the build toolchain and qualification commands.

## Candidate identity

Before freezing an alpha, record these decisions in its release receipt:

| Field | Required value/evidence |
| --- | --- |
| Distribution | `quixote-engine` for the local candidate |
| Python import | `quixote`; incompatible with the unrelated Quixote web framework |
| Python release version | `0.1.0a1`; package metadata and native `__version__` agree |
| CMake version | Numeric release base agrees with Python (`0.1.0` for that alpha) |
| Source identity | Source archive filename and SHA256; Git revision and any patch identity |
| Toolchain | Compiler, standard library, SDK, CMake/Ninja, uv, lockfile and build flags |
| Platforms | CPython 3.11–3.14; Linux x86-64 manylinux 2.28; macOS arm64 target 14 |
| Actual execution | Name the OS/runtime used; a deployment target is not an OS execution result |

Do not change identity after qualification and keep using the old receipts.
Name changes also reach the installed-wheel metadata lookup in
`tests/wheel/run.py`, metadata tests, lockfile, installation examples and source/
wheel filenames. Keep the C++ namespace, CMake package and Python import separate
from the PyPI distribution name. Use the existing wheel manifest checker for
artifact metadata; do not hand-edit wheel filenames or deployment tags.

## Build and qualification

1. Run the storage check and locked release-tool tests described in
   [development](development.md). Build one source distribution with `uv build
   --sdist`. Save it before dispatching host builds. Preserve this exact archive
   for both hosts; rebuilding the source separately is a different input.
2. Extract the archive under the owning build directory. Build the Zensical site
   from that directory so included snippets come from the archive. Build/install
   its native SDK with Parquet enabled and consume the installed prefix from a
   separate application directory. Move the prefix before configuring the
   application. Run `examples/cpp` and retain the literal `total=36 rows=3`
   result. Reuse `scripts/qualify_install.py` for the full installed/native/C
   callback, typed exception and consumer gates.
3. Run `.github/workflows/wheels.yml` and `docs.yml` after an authorized remote
   update. The wheel workflow strict-builds the guide from the common sdist,
   then qualifies standalone native SDKs on Linux and Apple, including relocated
   CMake consumers. Its source job runs Zensical inside the extracted archive so
   quickstart snippets also come from that source. Retain `quixote-release-docs`,
   both `quixote-sdk-*` artifacts, the source, wheels and validated manifest
   before their seven-day expiry. The separate docs workflow is a checkout
   preview; its `quixote-user-docs` artifact does not replace the release guide.
   SDK artifacts contain installed
   prefixes, test capsules/results, logs and build flags, not complete build trees.
   Record completed run identities and actual results. A lint check or a replay
   of previous wheels does not qualify those workflows.
4. Every repaired wheel runs the bare standalone Parquet check before installing
   optional consumers, then the complete installed runtime suite and
   `examples/getting_started.py`. Keep module hashes, loaded-library mappings,
   JUnit and build flags. A source/editable import fails qualification.
   Retain JUnit and actual CMake/Ninja files for every cell; structured counts
   in a build log do not replace them. The runner captures pre-repair wheels,
   tested wheels/modules and reports under each host's `evidence/` directory;
   Linux bind-mounts that directory through container teardown. Failure images
   remain there. After the complete host run passes, verified duplicate images
   retire against the canonical repaired wheels; reports and recovery references
   remain. Metadata updates use atomic replacement because container-created
   receipts can be owned by root. C72 qualifies this path with successful cells
   and real runtime/repair failures, resolving `quixote#94ca`.
5. Collect both host outputs under `build/release/candidates`, with precisely
   eight wheels and their original build logs. Validate them against the source:

   ```sh
   uv run --no-sync python scripts/wheel_manifest.py \
     --source build/release/source/<source-archive>.tar.gz \
     --artifacts build/release/candidates \
     --output build/release/manifest.json
   ```

   Replace the source placeholder with the frozen filename. The output must not
   already exist. Preserve a failed collection and diagnose it; do not edit its
   logs into passing receipts. The collector checks each cell's actual XML and
   flags against its artifact hashes and executed module; keep `evidence/`
   alongside its canonical wheels when collecting or restoring the cohort.
6. Complete the roadmap's final native/sanitizer, installed SDK, cancellation,
   write-cleanup, retained-output and exact-Q6 gates on Linux and Apple. Use the
   bounded CTest runner for sanitizer suites. Review changed engine paths against
   their performance controls; document remaining original Acero/writer targets
   independently from alpha usability.
7. Freeze and verify exact required images, source, flags, manifests and raw
   results. Remove temporary environments, build intermediates and duplicate
   SDK/transport restores. Retain the active cache and the canonical capsules.

The wheel collector validates the wheel cohort. It does not replace SDK,
sanitizer, performance, docs or publication review. Any unrun gate stays unrun in
the release receipt.

## Reviewable handoff

The current local handoff is `build/release/alpha`. It contains the C72 source
and eight wheels, C71's exact relocated SDKs and guide, notices, release notes,
qualification scopes and checksums. Frozen artifacts are hardlinked: never edit
them in place. Recreate a candidate from the hashes in its `qualification.json`
and `SHA256SUMS`; changing source requires a new qualification scope. C73's Linux
rehearsal executes both quickstarts and Q6 from that directory without research
paths. Hosted run identities and final branch review remain open.

C74 records an inline source/release review and adds the known C69 Apple native
SDK latency finding to the supplied release notes. It changes no packaged source
or binary. Its kit index supersedes C73 only for `RELEASE-NOTES.md`/`SHA256SUMS`;
historical C73 metadata remains recoverable. Maintainer branch review and actual
hosted runs remain required.

Review the advertised workflows against these installed checks before handoff.
Use the candidate's own sources and receipts; finding a test in the checkout
does not establish that it ran against an installed artifact.

| Public workflow | Behavioral checks |
| --- | --- |
| Schema inspection, typing, nullable expressions | `tests/python/test_inspection.py`, `test_boolean.py`, `test_expression_ops.py`; `tests/typing/usage.py` and negative cases in `tests/tools/test_typing.py` |
| Aggregation followed by filter/project/limit | `tests/python/test_stages.py`, `test_limit.py`; installed `tests/consumer/query.cc` |
| Arrow interchange and independent result lifetimes | `tests/python/test_capsules.py`, `test_lifecycle.py`; installed `tests/consumer/interchange_consumer.cc` and optional `arrow_query.cc` |
| Retained streams beyond budgets, failures and interruption | `tests/python/test_parallel.py`, `test_errors.py`, `test_cancellation.py`, `test_parquet.py`; native lifecycle/runtime tests |
| Parquet read/query/write and exact Q6 | `tests/python/test_parquet_write.py`, installed `tests/consumer/parquet.cc`, actual `examples/tpch/q6.py` |
| Ordinary Python/C++ installation | `examples/getting_started.py`, `examples/cpp`; bare repaired-wheel checks and relocated CMake consumers |

Compare the public headers, Python exports/stubs and six user pages while
reviewing those workflows. In particular, distinguish in-memory boolean support
from unsupported selected Parquet booleans, and ordinary C interchange from the
optional official Arrow adapter. A supported-workflow audit does not replace
the final branch review or the retained performance gates.

The candidate handoff contains the source/wheel/SDK checksums, verified manifest,
workflow run identities, platform execution matrix, user-guide artifact, both
quickstart results, exact Q6 result, notices and known limits. Include a short
release note describing supported numeric operations and the experimental API.
Do not claim SQL, joins, sorting, spilling, arbitrary Parquet schemas or all
TPC-H plans. Identify any missing gate explicitly.

## Eventual PyPI publication

No publishing job or account configuration is enabled. After the candidate is
reviewed and publication authorized, use PyPI Trusted Publishing instead of a
long-lived upload token. For a new distribution, the maintainer can register a
pending publisher with the chosen project name, repository owner/name and exact
publishing workflow filename. An optional GitHub environment can require a
maintainer's approval. A pending publisher does **not** reserve the project name.
See PyPI's [new-project instructions](https://docs.pypi.org/trusted-publishers/creating-a-project-through-oidc/)
and [publisher fields](https://docs.pypi.org/trusted-publishers/adding-a-publisher/).

Keep publication separate from candidate generation: the eventual upload job
consumes the reviewed, checksum-verified artifacts rather than rebuilding them.
Confirm project ownership, destination, release version and artifact inventory
before enabling that job. Creating publishers/environments, changing repository
visibility, tags, pushes and uploads require explicit authorization. After an
actual publication, install from the destination in a clean uv environment and
run the quickstart before announcing it as available.
