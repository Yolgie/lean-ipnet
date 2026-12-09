# Corpus validation record

Tested on **2026-12-09** with Git 2.56.1, Python 3.12.14, curl 8.14.1 and the installed Rust `1.100.1` toolchain on `x86_64-unknown-linux-gnu`. The installed Lean reported `4.36.0` and Lake `5.0.0-src+611c117`. The following paths and reports refer to the tested corpus, with full pins in [manifest.json](manifest.json).

## One-command sandbox initialization

Tested from a clean checkout with empty submodule and download directories and with `rustc` and `lean` absent from `PATH`. The following setup command initialized all three submodules and fetched the entire corpus.

```sh
python3 references/scripts/corpus.py hydrate
```

The command checked out full `ipnet` history at `2993c8b05f14a72bc7c719059be1bc2117087ac3`, the Lean reference manual at `496fa422a51fb9e721b34d08fa5f5c340f54767c`, and *Theorem Proving in Lean 4* at `4d0b254baf648ec35faaf90aacaf67778848da01`. The exact gitlinks are in [manifest.json](manifest.json). For `ipnet`, `git rev-parse --is-shallow-repository` reports `false` and the pin has 320 commits in its history.

All 12 RFC texts were fetched directly from the RFC Editor, including RFC 791. The resolver also verified the published crate, docs.rs archive and 33 shared assets, the requested parts of `rust-src` and `rust-docs`, the Lean source selections, and 71 published FP in Lean pages. The current corpus validates **29 local source entries with zero required failures**. Hydration left the working tree clean. The hydrated `references/` tree uses about **138 MiB**, with roughly **60–76 MiB** in Git submodule object stores. Toolchain installations are separate.

The Rust component notices are extracted from the same verified archives as the documentation and source. Both components supply identical notice and version files, including their copyright and license texts. The corpus preserves them with their corresponding local component. The parent repository keeps the manifests, exact file inventories and researched records that hydration uses for verification. The issue index and RFC errata are dated research snapshots.

In a fresh checkout, `python3 references/scripts/corpus.py hydrate --required-only` validated 22 required entries. It extracted both sets of Rust component notices and skipped the optional book and RFCs. A default run with a simulated FP in Lean hosting failure reported the book missing and passed the required checks. A subsequent default run fetched the book and passed all 28 entries.

## Offline validation

The host denied `unshare -n`. A test-only Linux seccomp wrapper then denied socket creation and connection in the process and descendants. Creating an IPv4 socket returned `EPERM`. With the filter in place, both of these commands passed. The second run reused the initialized submodules and verified downloads.

```sh
python3 "$socket_filter" python3 references/scripts/corpus.py validate
python3 "$socket_filter" python3 references/scripts/corpus.py hydrate
```

Local checks read RFC 791’s 32-bit address fields, the Lean and Rust reference sources, and the published `Ipv4Net` API. All 14 in-scope API anchors were present. The shared asset paths resolved locally across all 45 HTML pages of the `ipnet` export. Pandoc read the `Ipv4Net` documentation and the FP in Lean book with sockets disabled. Appending bytes to the required RFC 791 failed validation with a checksum mismatch. Removing the optional RFC 4007 reported it missing and returned success for the required sources. Restoring both returned the full count. Earlier isolated checks also verified failure on a missing required file or a corrupted crate.

An isolated Linux checkout with `core.autocrlf=true` produced CRLF in the project README and selected `ipnet` sources. Git preserved the checksummed research records. Offline `validate` and `hydrate` both passed with 28 entries because the crate comparison uses the committed file contents from Git. Converting the downloaded RFC 791 to CRLF produced a checksum failure, and restoring the original bytes passed validation again.

A separate hydration test fetched the RFC Editor's errata feed and saved 12 checksummed text files with all 76 selected reports. Offline validation detected a missing errata directory before hydration, then passed with 29 sources afterward. With sockets disabled, a local read showed the verified correction for RFC 4632 Erratum 2955. Fixture tests confirmed that an unrelated registry change preserves the local files and a changed indexed correction fails validation before publishing output.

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

The stable Rust 1.100.1 cross-check and published `Ipv4Net` pages were compared for the 14 constructor, mask, canonicalization, containment, split, supernet and aggregate API anchors recorded in the manifest. All were present in both. The docs.rs ZIP and generation toolchains differ as described in the [Rust index](docs/rust/README.md).
