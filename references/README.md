# Local reference corpus

`ipnet` **2.12.3** is the behavioral baseline for the IPv4 research phase. The published crate is the primary artifact. Its checked-out Git revision and the standards provide separate evidence for the specification review. All material here is for research and stays outside the project build.

## What checkout and hydration provide

`git submodule update --init --recursive` gives you the complete `ipnet` source, tests and history, plus the Lean language and theorem-proving references. The RFC snapshots and research indexes are committed in the parent repository. Those materials are ready to read after checkout.

Run `corpus.py hydrate` once for the remaining references. It fetches the exact published `ipnet` crate, slices from the official Rust docs and source archives, selected Lean/Lake and Mathlib source, and the published *Functional Programming in Lean* pages. It checks hashes and builds local `ipnet` HTML docs with the pinned Rust compiler and rustdoc. Those outputs are ignored by Git. `corpus.py validate` checks the resulting files and pins offline. Use the same hydrated workspace for the offline handoff.

## Quick start

From the repository root, initialize the references and hydrate the ignored outputs. The example uses an installed Rust toolchain from `rustup`. In the research Cloud checkout, `--rust-bin` can point directly at `/workspace/.lean-ipnet-toolchains/rustup/toolchains/1.100.1-x86_64-unknown-linux-gnu/bin`.

```sh
git submodule update --init --recursive
rustup toolchain install 1.100.1 --profile minimal
python3 references/scripts/corpus.py hydrate \
  --rust-bin "$(dirname "$(rustup which --toolchain 1.100.1 rustc)")"
python3 references/scripts/corpus.py validate
```

For a new clone use `git clone --recurse-submodules https://github.com/Yolgie/lean-ipnet.git` and check out the reviewed corpus commit. Run `git submodule update --init --recursive` after changing the parent revision. The three submodule URLs are canonical HTTPS and the checkout uses their pinned gitlinks. Git fetches the full `ipnet` history and is advised to fetch shallow history for the two Lean documentation submodules. Checkout and hydration need network access. Validation uses local files and Git metadata and works after disconnecting.

To update an existing shallow `ipnet` checkout, run `git -C references/upstream/ipnet fetch --unshallow --tags origin` after initializing submodules. Fetching history preserves the checkout at the pinned release commit.

Hydration uses Git 2.x, Python 3.11+, `curl`, and the 64-bit Linux Rust **1.100.1** compiler and rustdoc. `rg` is useful for navigation. Lean is unnecessary for reading or validating the corpus. Budget roughly **120 MiB of network transfer** for submodule and artifact fetches and **300 MiB of free disk** for checkout, Git objects, generated files and temporary extraction. [Validation record](VALIDATION.md)

Hydration skips valid existing outputs, checks before writing, and uses temporary files before publishing each ignored output. If an ignored generated or downloaded output is damaged, the script identifies its path. Move that output aside and rerun hydration. Committed snapshots must be repaired from Git or the verified official bytes. The archive checksums, allowlisted members and generation recipe are in [manifest.json](manifest.json).

## Reading order

1. Read the root [project README](../README.md) for phase and scope. Its versioned docs links predate the research baseline.
2. Read [SOURCES.md](SOURCES.md) for the crate-to-Git comparison, standards provenance and toolchain decisions.
3. Use [COVERAGE.md](COVERAGE.md) to find the source, tests, docs and standards for each initially scoped operation.
4. Review [GAPS.md](GAPS.md), official [errata](standards/errata/README.md) and the [ipnet issue index](upstream-issues/README.md) before deriving requirements.
5. Use [Rust references](docs/rust/README.md) for comparison tooling and [Lean references](docs/lean/README.md) for proof engineering. Consult [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) before redistributing any of the material.

| Material | Local location | Availability |
| --- | --- | --- |
| Pinned upstream repo | `upstream/ipnet/` | Git submodule, full history, exact release commit |
| Published crate and expanded crate source | `upstream/artifacts/` | Hydrated, ignored, byte-checked |
| Standards, RFC status and separate errata | `standards/` | Committed RFC bytes and factual metadata |
| Matching `ipnet` API, Rust std/core and tooling | `docs/rust/` | Hydrated HTML and selected source, committed inventory and notices |
| Lean manual, theorem tutorial, *Functional Programming in Lean*, Lean/Lake source and optional Mathlib selections | `docs/lean/` | Two Git submodules and checksum-verified local book pages and source files |
| Relevant `ipnet` issues and PRs | `upstream-issues/` | Original summaries and factual records |

## Handoff

Specification and implementation agents should read the corpus first, cite a stable source ID with a local path and a symbol or section, and use pinned tools offline where feasible. Report missing evidence in a targeted research follow-up, including the operation, source ID and exact question. Record proposed changes to a source version or the toolchain for human review. Provision the checkout and run hydration before handing it to an agent with restricted network access. The hydrated files are needed in that agent’s workspace. Initial toolchain/dependency installation and reference hydration are separate from routine research. A future agent instruction could point to this paragraph. No root agent policy was added.

```sh
rg -n 'fn (new|netmask|hostmask|network|trunc|broadcast|contains|subnets|supernet|aggregate)\b' \
  references/upstream/ipnet/src/ipnet.rs
rg -n 'test_ipv4_subnets|ipnet_aggregate|^ *///' references/upstream/ipnet/src/ipnet.rs
rg -n '^3\.1\.|^5\.1\.' references/standards/rfc/rfc4632.txt
rg -n 'UInt32|BitVec|termination_by|#print axioms' references/docs/lean/reference-manual/Manual
```
