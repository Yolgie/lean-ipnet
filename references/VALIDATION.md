# Corpus validation record

Tested on **2026-12-09** with Git 2.56.1, Python 3.12.14, curl 8.14.1 and the installed Rust `1.100.1` toolchain on `x86_64-unknown-linux-gnu`. The installed Lean reported `4.36.0` and Lake `5.0.0-src+611c117`. The following paths and reports refer to the tested corpus, with full pins in [manifest.json](manifest.json).

## Clean checkout and offline operation

A staged snapshot was tested in an isolated local clone. All three submodules were initialized over their canonical HTTPS remotes. The output directories started empty. The submodule checkouts matched the exact gitlinks for `ipnet` (`2993c8b05f14a72bc7c719059be1bc2117087ac3`), the manual (`496fa422a51fb9e721b34d08fa5f5c340f54767c`) and TPiL (`4d0b254baf648ec35faaf90aacaf67778848da01`).

```sh
git clone --no-hardlinks --no-checkout "$source_checkout" "$fresh_checkout"
git -C "$fresh_checkout" checkout --detach "$corpus_snapshot"
cd "$fresh_checkout"
git submodule update --init --recursive
git submodule status --recursive
python3 references/scripts/corpus.py validate
python3 references/scripts/corpus.py hydrate --rust-bin "$rust_bin"
python3 references/scripts/corpus.py validate
python3 references/scripts/corpus.py hydrate
```

The first validation failed as expected before hydration. Hydration fetched the published crate and two pinned Rust distribution archives, verified the checksums, and generated the `ipnet` API. After hydration, validation found **25 local source entries and zero required failures**. A second hydration reused the local material. The validator compared the package and repository paths and content, checked artifact and member checksums, submodule pins, source inventories and generated API entries.

The host denied `unshare -n`. Offline validation, idempotent hydration and source navigation were executed with a test-only Linux seccomp filter denying socket creation and connection in the process and descendants. A probe using `socket(AF_INET, SOCK_STREAM)` returned `EPERM` under the same filter. The offline commands were `python3 "$socket_filter" python3 references/scripts/corpus.py validate` and `python3 "$socket_filter" python3 references/scripts/corpus.py hydrate`, where `socket_filter` pointed to the test-only wrapper. Local checks found all initially scoped methods both in the pinned source and in generated API anchors. They also read RFC 4632 §3.1, Rust's `Ipv4Addr::to_bits` definition and the Lean manual's FFI section.

Temporary negative checks exercised both availability classes. Removing the optional RFC 4291 snapshot reported `MISSING/INVALID OPTIONAL rfc-4291` and returned zero. Removing the required Rust `Ipv4Addr` HTML page reported `MISSING/INVALID REQUIRED rust-docs` and returned one. Appending bytes to the crate produced `SHA-256 mismatch` and exit one. Restoring each file returned validation to zero required failures. Optional links were reported as links. The working tree stayed clean after hydration and validation.

Before adding the FP in Lean pages, the hydrated `references/` tree was about **120 MiB** on disk, with roughly **60–76 MiB** more in submodule object stores across the test checkouts. The reference manual and theorem tutorial account for about **90 MiB** of the checked-out tree. Hydrated Rust and `ipnet` documentation/source account for about **29 MiB**. The official Rust component downloads total about **30 MiB** compressed and their large archives are discarded after extraction. Toolchain installations are separate.

## Repository size and full upstream history

The reference corpus tracks approximately **1.12 MB** of data in the parent repository, primarily the original RFC snapshots. The submodules contribute three gitlinks to the parent tree. Their checkouts and the hydrated outputs account for the rest of the disk footprint above.

A fresh checkout ran `git submodule update --init --recursive` and then hydrated the Lean and Mathlib selections directly from their pinned upstream Git commits. The hydrator verified all 79 file hashes. Offline validation found 25 local source entries with zero required failures. A second hydration with sockets disabled reused both selections. Local inspection read the hydrated Lean `BitVec` source and Mathlib finite-set source.

A separate clean checkout ran `git submodule update --init -- references/upstream/ipnet`. `git -C references/upstream/ipnet rev-parse --is-shallow-repository` returned `false`, and `git -C references/upstream/ipnet rev-list --count HEAD` returned 320 at the pinned release commit. The validation command requires this submodule to have full history.

## Offline book and optional local RFC 791 copy

Hydration downloaded the 71 book pages from the official deployment tied to the FP in Lean release commit and verified their SHA-256 checksums. The reading copy adds about **17 MiB** of ignored output. The corpus now validates **27 local source entries with zero required failures**. With sockets disabled, Pandoc extracted plain text from the performance chapter and the Introduction’s CC BY 4.0 notice.

The optional [direct-download recipe for RFC 791](SOURCES.md#read-rfc-791-locally) matched the published bytes reviewed for this corpus. Its local copy is ignored by Git and separate from the required validation inputs.

## Upstream compiler and test checks

The commands below ran in the verified `ipnet-2.12.3` source extracted from the published crate. Use `rust_bin` for the pinned Rust binary directory and `check_dir` for an existing scratch directory outside the source.

```bash
for mode in default alloc core; do
  case "$mode" in
    default) cfg=(--cfg 'feature="std"' --cfg 'feature="alloc"') ;;
    alloc) cfg=(--cfg 'feature="alloc"') ;;
    core) cfg=() ;;
  esac
  "$rust_bin/rustc" --edition 2018 --crate-name ipnet --crate-type lib \
    "${cfg[@]}" src/lib.rs -o "$check_dir/libipnet-$mode.rlib"
done
"$rust_bin/rustc" --edition 2018 --crate-name ipnet --test \
  --cfg 'feature="std"' --cfg 'feature="alloc"' src/lib.rs -o "$check_dir/ipnet-tests"
"$check_dir/ipnet-tests"
"$rust_bin/rustdoc" --edition 2018 --crate-name ipnet --test \
  --cfg 'feature="std"' --cfg 'feature="alloc"' \
  --extern "ipnet=$check_dir/libipnet-default.rlib" src/lib.rs
"$rust_bin/rustc" --edition 2018 --test \
  --extern "ipnet=$check_dir/libipnet-default.rlib" tests/ipv6_compression.rs \
  -o "$check_dir/ipv6-compression-tests"
"$check_dir/ipv6-compression-tests"
```

All three configurations compiled. The default configuration passed **34 unit tests, 56 doctests and 2 IPv6 compression integration tests**. Optional serialization and schema integration suites require additional Cargo dependencies and were outside this run. No project implementation or specifications were involved.

An original scratch probe called the published library directly on the independently derived inputs in [COVERAGE.md](COVERAGE.md). For address `192.0.2.7` and prefix length 29 it observed stored `.7`, range `.0`–`.7`, the expected masks, unequal stored and truncated values, a normalized equal-length split, and inclusive endpoint membership. It also observed self-sibling truth, a `/0` with no parent and full endpoints, two `/32`s from the last `/31`, a singleton `/32` host iterator, and two `/26`s retained across a hole. The examples and observations inform review of contracts.

Generated and published `Ipv4Net` pages were compared for the 14 constructor, mask, canonicalization, containment, split, supernet and aggregate API anchors recorded in the manifest. All were present in both. The docs.rs ZIP and generation toolchains differ as described in the [Rust index](docs/rust/README.md).
