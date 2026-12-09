# Local reference corpus

`ipnet` **2.12.3** is the behavioral baseline for the IPv4 research phase. The published crate is the primary artifact. Its checked-out Git revision and the standards provide separate evidence for the specification review. All material here is for research and stays outside the project build.

## Sandbox initialization

After checking out the corpus revision in a new sandbox, run this from the repository root while network access is available.

```sh
python3 references/scripts/corpus.py hydrate
```

This single command initializes the pinned Git submodules, downloads and checks the listed references, and validates the resulting corpus. It uses Git 2.x, Python 3.11+ and `curl`. The Rust and Lean compilers are needed only for later development or comparison work. The setup downloads about **135 MiB** and needs about **300 MiB** of free disk for the checkouts, reference files and temporary extraction. [Validation record](VALIDATION.md)

The download list is [manifest.json](manifest.json). It includes names, official URLs and SHA-256 checksums for all 12 RFCs, including RFC 791. Setup also retrieves the published `ipnet` crate and API, selected Rust and Lean sources and docs, and *Functional Programming in Lean*. It uses the official sources, verifies their pins and keeps downloaded files outside Git. Project-authored summaries, provenance, checksum inventories and errata statuses are committed. Hydration retrieves the exact errata wording and notes for offline reading. The Rust component notices are extracted from the same verified archives as the documentation and source.

SHA-256 checks use exact bytes so the corpus can verify official downloads and archive contents. Git preserves those bytes for checksummed research records, and the crate comparison reads the pinned Git blobs directly. This lets checkouts use their normal line endings without changing the comparison.

A recursive clone (`git clone --recurse-submodules`) can fetch the submodules early. Hydration runs `git submodule update --init --recursive` as needed, checks the exact gitlinks, and fetches full `ipnet` history. It reuses valid existing files. If it finds a damaged download, it identifies the path so you can move it aside and rerun the same command.

Hydration attempts optional material after the required sources and reports any optional download failures. An unavailable optional tutorial does not block the IPv4 corpus. To skip optional downloads, including *Functional Programming in Lean*, the selected Mathlib files and deferred RFCs, run `python3 references/scripts/corpus.py hydrate --required-only`.

If you hydrated an older revision before the Rust notices moved into the extracted components, move the affected `docs/rust/1.100.1/src/` and `docs/rust/1.100.1/html/` directories under `references/` aside and rerun hydration. The error message identifies the first affected path.

After setup, agents can read the references offline. Run this check any time, including in a sandbox with the network disabled.

```sh
python3 references/scripts/corpus.py validate
```

## Reading order

1. Read the root [project README](../README.md) for phase and scope.
2. Read [SOURCES.md](SOURCES.md) for the crate-to-Git comparison, standards provenance and toolchain decisions.
3. Use [COVERAGE.md](COVERAGE.md) to find the source, tests, docs and standards for each initially scoped operation.
4. Review [GAPS.md](GAPS.md), official [errata](standards/errata/README.md) and the [ipnet issue index](upstream-issues/README.md) before deriving requirements.
5. Use [Rust references](docs/rust/README.md) for comparison tooling and [Lean references](docs/lean/README.md) for proof engineering. Consult [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) before redistributing any of the material.

| Material | Local location | Availability |
| --- | --- | --- |
| Pinned upstream repo | `upstream/ipnet/` | Git submodule, full history, exact release commit |
| Published crate and expanded crate source | `upstream/artifacts/` | Hydrated, ignored, byte-checked |
| Standards, RFC status and separate errata | `standards/` | Hydrated RFC and errata text, committed status index |
| Matching `ipnet` API, Rust std/core and tooling | `docs/rust/` | Hydrated HTML and selected source, committed inventory and notices |
| Lean manual, theorem tutorial, *Functional Programming in Lean*, Lean/Lake source and optional Mathlib selections | `docs/lean/` | Two Git submodules and checksum-verified local book pages and source files |
| Relevant `ipnet` issues and PRs | `upstream-issues/` | Original summaries and factual records |

## Handoff

Specification and implementation agents should read the corpus first, cite a stable source ID with a local path and a symbol or section, and use pinned tools offline where feasible. Report missing evidence in a targeted research follow-up, including the operation, source ID and exact question. Record proposed changes to a source version or the toolchain for human review. Run the initialization command in each new sandbox checkout before cutting network access. Keep toolchain and dependency installation separate from reference setup.

```sh
rg -n 'fn (new|netmask|hostmask|network|trunc|broadcast|contains|subnets|supernet|aggregate)\b' \
  references/upstream/ipnet/src/ipnet.rs
rg -n 'test_ipv4_subnets|ipnet_aggregate|^ *///' references/upstream/ipnet/src/ipnet.rs
rg -n '^3\.1\.|^5\.1\.' references/standards/rfc/rfc4632.txt
rg -n 'UInt32|BitVec|termination_by|#print axioms' references/docs/lean/reference-manual/Manual
```
