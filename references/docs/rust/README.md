# Rust reference and comparison tooling

Stable Rust **1.100.1** (`20ddd01716a87c0fcf06ae4752d85a4abc15bcdf`), distribution 2026-11-27, `x86_64-unknown-linux-gnu`. The official `rust-src` and `rust-docs` xz archive pins agree with the release distribution manifest. Hydration extracts the hashed selections and each component’s original `COPYRIGHT`, `LICENSE-MIT`, `LICENSE-APACHE`, `version` and `git-commit-hash` from the same archives. [Distribution manifest](https://static.rust-lang.org/dist/channel-rust-1.100.1.toml)

| Read locally after hydration | Source ID and use |
| --- | --- |
| [ipnet 2.12.3 API](ipnet-2.12.3/ipnet/index.html), [Ipv4Net](ipnet-2.12.3/ipnet/struct.Ipv4Net.html), [Ipv4Subnets](ipnet-2.12.3/ipnet/struct.Ipv4Subnets.html), [PrefixLenError](ipnet-2.12.3/ipnet/struct.PrefixLenError.html), [AddrParseError](ipnet-2.12.3/ipnet/struct.AddrParseError.html) | `ipnet-rustdoc`. Browse signatures, examples, public traits and inherited/derived implementations. `Contains` is declared in the private module and exposed through generic bounds. Find its definition in the crate's `src/ipnet.rs` or the rustdoc source view. |
| [IpAddr](1.100.1/html/std/net/enum.IpAddr.html), [Ipv4Addr](1.100.1/html/std/net/struct.Ipv4Addr.html), [Ipv6Addr](1.100.1/html/std/net/struct.Ipv6Addr.html), [`ip_addr.rs`](1.100.1/src/core/src/net/ip_addr.rs), [core address tests](1.100.1/src/coretests/tests/net/ip_addr.rs) | `rust-docs`, `rust-src`. See octets, numeric conversions, comparisons, mapped IPv6 behavior and address constructors. IPv4 numeric conversions use network-order significance; the first octet is the most significant. |
| [`u32`](1.100.1/html/std/primitive.u32.html), [`u8`](1.100.1/html/std/primitive.u8.html), [`u128`](1.100.1/html/std/primitive.u128.html), [`usize`](1.100.1/html/std/primitive.usize.html), [`uint_macros.rs`](1.100.1/src/core/src/num/uint_macros.rs) | Checked shifts, bit counts, saturating addition and wrapping subtraction. These explain `/0`, inclusive ranges ending at the maximum address and architecture-dependent collection sizes. |
| [`From`](1.100.1/html/std/convert/trait.From.html), [`Ord`](1.100.1/html/std/cmp/trait.Ord.html), [`Iterator`](1.100.1/html/std/iter/trait.Iterator.html), [`FusedIterator`](1.100.1/html/std/iter/trait.FusedIterator.html), [`BitAnd`](1.100.1/html/std/ops/trait.BitAnd.html), [`Vec`](1.100.1/html/alloc/vec/struct.Vec.html) | Conversion, ordering, arithmetic, iteration and aggregation context. See [`Result`](1.100.1/html/std/result/enum.Result.html) and [`Error`](1.100.1/html/std/error/trait.Error.html) for failure semantics. |
| [Writing tests](1.100.1/html/book/ch11-01-writing-tests.html), [Cargo test](1.100.1/html/cargo/commands/cargo-test.html), [Doctests](1.100.1/html/rustdoc/write-documentation/documentation-tests.html), [Cargo features](1.100.1/html/cargo/reference/features.html) | `rust-docs`. Unit and integration test organization, test/feature selection and rustdoc examples. Use browser find or `rg` on the selected source. Cross-links outside the selection require the full official component. |

## `ipnet` feature and generation record

The published crate's `Cargo.toml` and `Cargo.toml.orig`, and the Git `Cargo.toml`, record the full feature graph. The published default HTML uses `std` and `alloc`. The compiler checks also exercised alloc-only and core-only configurations. `aggregate` is available with `alloc`; `std` enables it by default. The `serde`, `heapless`, `schemars08` and `schemars1` code and tests were retained for future use. The legacy aliases `json`, `schemars` and `ser_as_str` are documented in the manifests. For `ser_as_str`, use the manifest edge and the feature-gated source as evidence: the alias enables `heapless` as a dependency and does not by itself enable the `serde` feature.

Hydration verifies the docs.rs ZIP and retrieves the shared Rustdoc styles, scripts, fonts and notices by checksum. It rewrites the shared asset paths in the local HTML so the pages, source view and search assets can be read locally. The unmodified ZIP remains in `upstream/artifacts/`. Build 5547120 used `1.102.0-nightly (6181cc4f0 2026-11-28)` with `--cfg docsrs` and the default features. Rust standard library links also have the local entries indexed above. [Build log](https://docs.rs/crate/ipnet/2.12.3/builds/5547120)

For the research cross-check, the same crate was documented with stable Rust 1.100.1. From the expanded crate root, the command used was:

```sh
"$rust_bin/rustdoc" --edition 2018 --crate-name ipnet --crate-type lib \
  --cfg 'feature="std"' --cfg 'feature="alloc"' src/lib.rs --out-dir "$doc_out"
```

The stable and published output were compared for the in-scope API anchors. Rendering and compiler-provided trait entries can differ. The manifest records the pinned published export and the local assets. [Published feature list](https://docs.rs/crate/ipnet/2.12.3/features)

## Later differential comparison

Use the exact published crate and a fixed Rust version. The unpacked crate supplies the package's `Cargo.lock`; the Git tree does not contain that lockfile. An isolated future Cargo comparison can require `ipnet = "=2.12.3"` or use the verified crate extraction as a path dependency while keeping its resolver lockfile with the harness. Record features and target. Install and lock any optional dependencies separately before working offline. Run upstream-only Cargo tests with `cargo test --locked --offline` from the exact unpacked crate after its locked dependencies are present. Research validation used dependency-free `rustc` and `rustdoc` commands instead. [Validation commands](../../VALIDATION.md)

For each operation record constructor inputs, address values as 32-bit integers or four octets, and output prefixes/emission order separately from address-space membership. Include extreme prefix/endpoint cases from the coverage matrix. A difference is evidence for review, with the input, versions, features and observations attached. Keep comparison crates outside production build inputs.
