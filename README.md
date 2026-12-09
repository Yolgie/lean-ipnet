# lean-ipnet

An experiment in AI-assisted, formally verified software development: an IP network library written in Lean 4, inspired by the widely used Rust [`ipnet`](https://github.com/krisprice/ipnet) crate.

## Motivation

Can an AI coding agent build and maintain a useful software library whose correctness is established by machine-checked mathematical proofs rather than primarily by reviewing its implementation?

IP network calculations are a good test case: they have a manageable scope, well-defined mathematical semantics, established standards, and practical applications in networking, firewalls, VPNs and cloud infrastructure.

The long-term goal is to make formally verified software accessible to ordinary application developers through familiar library interfaces.

## Goals

- Specify observable behavior independently of the implementation, using `ipnet` and relevant RFCs as references.
- Implement the library in Lean 4 and prove that its implementation satisfies the approved specification.
- Let AI agents generate implementation code, proofs and tests while humans retain control of the specification and verification policy.
- Eventually expose the compiled library to Rust and potentially other languages through a C-compatible interface.
- Measure correctness, performance, proof effort and the ability to safely refactor AI-generated code.

## Initial scope: IPv4

| Operation | Intended guarantee |
| --- | --- |
| Network construction | Valid prefix lengths; documented address representation |
| Network address and normalization | Exactly the same represented address space |
| Netmask and hostmask | Correct bit masks for every prefix length |
| Broadcast address | Correct upper bound of the represented IPv4 range |
| Address and network containment | True if and only if the corresponding membership or subset relation holds |
| Subnet splitting and supernet calculation | Correct partitions or enclosing prefixes, with specified boundary behavior |
| Network aggregation | Preserves exactly the union of input address spaces; canonical/minimal output if required by the approved contract |

These are proposed requirements, not completed proofs. Overlap detection is a candidate extension unless included in the approved initial specification. Text parsing, host iteration, IPv6, network subtraction, foreign-language bindings and full `ipnet` API compatibility are deferred.

## Verification model

An IPv4 address is an integer in the range from 0 to 2^32 - 1. A CIDR prefix denotes a set of addresses. The formal specification should describe operations using this mathematical model, without depending on the algorithms chosen for the executable implementation.

Correctness means that the implementation satisfies the approved Lean contracts for every valid input. Invalid inputs and error behavior must also be specified wherever the public API accepts them.

For example, aggregation must neither introduce nor lose addresses, and splitting must produce non-overlapping subnets whose union equals the original network.

Proofs do not establish that the specification itself is correct or that unverified native bindings, dependencies or the compiler are bug-free.

## Development workflow

1. **Research:** Build a pinned, license-aware local reference corpus under `references/`, including upstream source, tests, standards, documentation and tooling guidance. Verify that a fresh checkout can hydrate it and that subsequent agents can work from it without routine web research.
2. **Specify:** Derive a human-readable and machine-readable specification from the upstream documentation, source, tests and relevant standards. Resolve ambiguities explicitly.
3. **Approve:** Human review and freeze the formal specification before implementation. Changes require separate approval.
4. **Implement and prove:** AI agents develop executable Lean code and prove every required contract.
5. **Verify:** CI builds the library and checks all mandatory proofs, rejects `sorry`/`admit` and unapproved trusted assumptions, and prevents silent weakening or omission of contracts.
6. **Compare:** Run differential and boundary tests against a pinned release of `ipnet`. Differences must be documented and resolved rather than silently accepted.
7. **Integrate:** Add a C-compatible interface and a Rust consumer library, with explicit runtime and memory ownership contracts.
8. **Optimize:** Benchmark against `ipnet`, then experiment with AI-driven optimization while keeping the specification unchanged.

## Proposed repository layout

```text
references/           # Pinned upstream sources, RFCs, documentation, provenance and index
spec/                 # Human-reviewed behavioral contracts and mathematical model
src/                  # Executable Lean implementation
proofs/               # Proofs connecting implementation to the contracts
tests/               # Boundary, property and differential tests
bindings/rust/        # Future Rust bindings
benchmarks/           # Future comparison against ipnet
.github/workflows/    # Protected verification policy
```

The directory layout is provisional; Lake module paths should be chosen to keep the specification independent of the implementation.

## How we evaluate the experiment

- Every mandatory theorem is proved using the approved trust policy.
- Deliberate mutations that violate the specification fail verification.
- The implementation matches the agreed upstream behavior on differential tests.
- AI-generated refactors and optimizations preserve all proven guarantees.
- Record implementation effort, specification/proof effort, runtime and memory usage. No performance target is assumed before measurement.

## Local reference corpus

The research phase precedes specification and implementation. In each new sandbox, run this command from the repository root before working offline.

```sh
python3 references/scripts/corpus.py hydrate
```

The command initializes the pinned submodules, fetches and verifies the references, and reports any missing optional material. [Reference corpus guide](references/README.md)

The source manifest records versions, commits or checksums, origin, licensing and local paths. Git submodules pin upstream repositories. The setup command retrieves the remaining references as verified local files. Reference code is evidence, not a production dependency or implementation template.

After initial hydration, agents should work from the local corpus and installed, pinned toolchains. Missing or contradictory evidence must be reported rather than silently resolved through untracked research. Keep the corpus separate from normative specifications and update it only through reviewable changes.

## References

- [Pinned Rust ipnet submodule](references/upstream/ipnet/)
- [ipnet 2.12.3 API documentation after hydration](references/docs/rust/ipnet-2.12.3/ipnet/index.html)
- [Published ipnet 2.12.3 source after hydration](references/upstream/artifacts/ipnet-2.12.3/src/lib.rs)
- [RFC 791 — Internet Protocol](references/standards/rfc/rfc791.txt)
- [RFC 4632 — Classless Inter-domain Routing (CIDR)](references/standards/rfc/rfc4632.txt)
- [RFC 3021 — Using 31-Bit Prefixes on IPv4 Point-to-Point Links](references/standards/rfc/rfc3021.txt)
- [Lean 4 documentation index](references/docs/lean/README.md)

## Credits and attribution

This project is inspired by the Rust [`ipnet`](https://github.com/krisprice/ipnet) crate, created by **Kris Price**, and its contributors. Its public API, documentation, source and tests provide the behavioral reference for the compatibility experiment. Upstream `ipnet` is available under MIT OR Apache-2.0.

This is an independent project, not an official port of or endorsement by `ipnet`. Any reused third-party material retains its applicable copyright and license notices.

## License

Original project contributions, including implementation, formal specifications, proofs, tests and documentation, are dual-licensed at your option under either:

- [MIT](LICENSE-MIT)
- [Apache License, Version 2.0](https://www.apache.org/licenses/LICENSE-2.0)

SPDX license expression: `MIT OR Apache-2.0`.

Unless explicitly stated otherwise, contributions intentionally submitted for inclusion are offered under the same dual license. Third-party reference material, including Git submodules and RFC documents, remains under its original terms; the project license does not relicense that material. See the reference corpus for source-specific notices.

## Status

Project proposal. No implementation or formal correctness claims yet. Exact compatibility scope is subject to human approval.
