# Sources and provenance

The inventory in [manifest.json](manifest.json) records stable IDs, role, URLs, release data, local paths, retrieval date, rights evidence, reproduction and availability. Retrieval and review took place on **2026-12-09**. Exact per-file hashes are recorded for unpacked archives and checked-in multi-file snapshots.

## `ipnet` release correspondence

| Evidence | Finding |
| --- | --- |
| `ipnet-crate` | crates.io published 2.12.3 on 2026-11-29 at 02:42:36 UTC. Registry API and sparse index agree with the 37,978-byte download, SHA-256 `007d6e6b91097094791302ccc6cd0588e0700ddac5c6829035bcd71eff4dc433`. It was listed as unyanked. |
| `ipnet-git` | `.cargo_vcs_info.json` gives `2993c8b05f14a72bc7c719059be1bc2117087ac3` and an empty `path_in_vcs`, with no dirty marker. The commit is fetchable by SHA. Its `Cargo.toml` says `2.12.3` and `RELEASES.md` has a 2.12.3 entry. Public git tag lookup found neither spelling of 2.12.3 and the GitHub release endpoints for `2.12.3` and `v2.12.3` returned 404. |
| `ipnet-packaged-source` | Every Git file appears in the package. `Cargo.toml` is normalized by Cargo. `Cargo.toml.orig` exactly matches Git `Cargo.toml`. The other package additions are `.cargo_vcs_info.json` and `Cargo.lock`. The shared source, tests, docs and notices match byte for byte. The lockfile is available with the crate. Examples are inline in README and rustdoc comments. `tests/` contains integration tests. |
| `ipnet-rustdoc` | Local default-feature documentation is generated from the packaged source. docs.rs build 5547120 used nightly 1.102.0 and default features on the same host target. See the rendering and feature differences in the [Rust index](docs/rust/README.md). |

The published artifact is the behavioral baseline. The repository gitlink points to the exact crate-recorded commit, with the package-specific differences above. Neither the root README's `2.12.2` links nor the current upstream branch select this corpus's baseline. [Local release record](upstream/release-evidence.json) · [Crates API](https://crates.io/api/v1/crates/ipnet/2.12.3) · [Sparse index](https://index.crates.io/ip/ne/ipnet) · [Official upstream commit](https://github.com/krisprice/ipnet/commit/2993c8b05f14a72bc7c719059be1bc2117087ac3)

## Standards

`rfc-editor-index` records official status at publication, current status, relationships and reading sections. `rfc-editor-errata` records the separately checked statuses. RFC text snapshots are complete and byte-preserving. RFC 791 is the original IPv4 protocol specification. §2.3 establishes four-octet addresses, §3.1 gives the 32-bit source and destination header fields, §3.2 describes historical address classes, and Appendix B specifies the order of transmission for octets and bits. The CIDR prefix model comes from the later RFC 4632 §3.1. The local Rust address docs and source show how the behavioral baseline converts between four octets and the corresponding number. [RFC metadata and inclusion decisions](standards/metadata.json) · [RFC 791 official copy](https://www.rfc-editor.org/rfc/rfc791.txt)

| RFC | Date and current status | Relevant reading |
| --- | --- | --- |
| [4632](standards/rfc/rfc4632.txt) | August 2006, BCP 122 | §3.1 for prefixes, §4.1 for aligned aggregation, §§5.1 and 5.4 for route advertisements covering unreachable space. Obsoletes RFC 1519. |
| [3021](standards/rfc/rfc3021.txt) | December 2000, Proposed Standard | §§2–3 for /31 point-to-point endpoints and packet broadcast handling. |
| 791 | September 1981, Internet Standard, STD 5 | §§2.3, 3.1–3.2 and Appendix B. See the direct download below for local reading. Updates RFC 1349 and RFC 2474 concern service fields, and RFC 6864 concerns the ID field. |
| [1812](standards/rfc/rfc1812.txt) | June 1995, Proposed Standard | §§2.2.5.2, 4.2.2.11, 4.2.3.4, 5.2.4.3 and 5.3.5. Updated by RFC 2644 and RFC 6633. |
| [950](standards/rfc/rfc950.txt) | August 1985, Internet Standard, STD 5 | §2.1 and Appendix for classful history and the discussion of noncontiguous subnet bits. RFC 6918 updates its ICMP mask discovery context. |
| [1878](standards/rfc/rfc1878.txt) | December 1995, Historic | Published as Informational. The tabulations are cross-checks, with corrections and edge-case caveats in the errata index. |
| [4291](standards/rfc/rfc4291.txt) | February 2006, Draft Standard | §§2.1–2.5 for deferred addressing, prefix syntax and embedded IPv4 forms. Updates concerning multicast, translators and interface IDs are indexed in metadata. |
| [5952](standards/rfc/rfc5952.txt) | August 2010, Proposed Standard | §§2, 4–6 for deferred text compatibility. Updates RFC 4291. |
| 4007 | March 2005, Proposed Standard | §§6 and 11 cover zones and zone syntax. RFC 7346 and RFC 9844 update those broader topics. A zone is additional data beyond an `Ipv6Addr` or `Ipv6Net` value. |
| [1122](standards/rfc/rfc1122.txt) | October 1989, Internet Standard, STD 3 | Added for host address-use rules in §3.2.1.3 and broadcast context in §3.3.6. Scope is host behavior. |
| [2644](standards/rfc/rfc2644.txt) | August 1999, BCP 34 | Added for the change in directed-broadcast defaults in RFC 1812. Scope is router forwarding policy. |
| [5737](standards/rfc/rfc5737.txt) | January 2010, Informational | §3 provides documentation-only source addresses for independent example cases in the coverage matrix. |

The RFC Editor still lists RFC 950 as an Internet Standard. Its classful subnet model is historical context for this project. RFC 1878's Historic status is explicit in the RFC Editor's index. RFC 4632's routing model permits advertising aggregate routes that cover unreachable addresses, with discard behavior in §5.1. Exact address-set aggregation in `ipnet` is a distinct operation.

### Read RFC 791 locally

The full text is available directly from the RFC Editor. The 1981 edition lacks an express redistribution notice and identifies the university institute that prepared it for DARPA. The IETF Trust qualifies its general reproduction guidance for pre-1986 RFCs. For local reading, download the official text into the ignored directory and verify the bytes below. This optional copy can be prepared before disconnecting. [Rights review](THIRD_PARTY_NOTICES.md) · [RFC Editor](https://www.rfc-editor.org/rfc/rfc791.txt)

```sh
mkdir -p references/standards/local
curl -fLsS https://www.rfc-editor.org/rfc/rfc791.txt \
  -o references/standards/local/rfc791.txt.download
printf '%s  %s\n' \
  6cfb387fcecfc1b72f2f69343c5b6951b5d263d708162e2b5c66ab8f394f6265 \
  references/standards/local/rfc791.txt.download | sha256sum -c - && \
  mv references/standards/local/rfc791.txt.download references/standards/local/rfc791.txt
```

## Toolchain research pins

The tracked project contains no Lean or Rust toolchain configuration. Both recommended review candidates were already installed in the selected workspace. Their use here sets the corpus versions. The project toolchain choices are open for review.

| Tool | Corpus selection | Local evidence |
| --- | --- | --- |
| Rust, rustdoc | Stable `1.100.1` (`20ddd01716a87c0fcf06ae4752d85a4abc15bcdf`), distribution 2026-11-27, `x86_64-unknown-linux-gnu` | Official `rust-docs` and `rust-src` component hashes and per-file inventories. [Rust index](docs/rust/README.md) |
| Lean and Lake | Lean stable `4.36.0` (`611c117bfaf7b7ae1cfcf246ce6fba31e8f509e9`) and the Lake bundled in this release | Exact language reference and selected toolchain source; tutorial toolchain deltas are recorded. [Lean index](docs/lean/README.md) |

The upstream `ipnet` submodule retains full Git history for research. The pinned manual and tutorial use shallow submodules. Hydration downloads the selected Lean/Lake and Mathlib source files by commit and checksum. The parent repository tracks their inventories. *Functional Programming in Lean* hydrates from the author’s official Netlify deployment for `release-2026-11-3`, verified against the deployment metadata for commit `5c905a946bcaefd4b3d33248501e39f03e6edf3e` and by SHA-256 for each downloaded page. The offline reading copy includes the examples as published and the book’s license page. [Deployment metadata](https://api.github.com/repos/leanprover/fp-lean/deployments/7994544220/statuses)
