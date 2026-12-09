# Lean and proof-engineering references

Corpus toolchain Lean **4.36.0**, `x86_64-unknown-linux-gnu`, release commit `611c117bfaf7b7ae1cfcf246ce6fba31e8f509e9`. Initialize the two submodules and hydrate the book pages and selected Lean and Mathlib files before following the local links. Use the resulting files as searchable reference text. The examples below are upstream research artifacts. The project toolchain and proof policy are open for review.

| Topic | Local entry point |
| --- | --- |
| Types and propositions, proof erasure | [Manual/Types.lean](reference-manual/Manual/Types.lean) for universes, `Prop` and erasure. [Manual/BasicProps.lean](reference-manual/Manual/BasicProps.lean) and [TPiL/PropositionsAndProofs.lean](theorem-proving/book/TPiL/PropositionsAndProofs.lean) for propositions and proofs. |
| Natural numbers, widths and bounded values | Manual chapters [Nat](reference-manual/Manual/BasicTypes/Nat.lean), [Fin](reference-manual/Manual/BasicTypes/Fin.lean), [UInt](reference-manual/Manual/BasicTypes/UInt.lean) and [BitVec](reference-manual/Manual/BasicTypes/BitVec.lean). Local Lean source folders `src/Init/Data/Nat/`, `src/Init/Data/UInt/` and `src/Init/Data/BitVec/` under `lean4-v4.36.0/` expose lemmas and doc comments. |
| Recursion, induction and termination | [Manual/RecursiveDefs.lean](reference-manual/Manual/RecursiveDefs.lean) and its [structural](reference-manual/Manual/RecursiveDefs/Structural.lean) and [well-founded](reference-manual/Manual/RecursiveDefs/WF.lean) chapters. [TPiL/InductionAndRecursion.lean](theorem-proving/book/TPiL/InductionAndRecursion.lean). |
| Tactics and verification visibility | [Manual/Tactics/Reference.lean](reference-manual/Manual/Tactics/Reference.lean), [TPiL/Tactics.lean](theorem-proving/book/TPiL/Tactics.lean), and [Manual/Axioms.lean](reference-manual/Manual/Axioms.lean) for the trust implications of `#print axioms`. [TPiL/AxiomsComputation.lean](theorem-proving/book/TPiL/AxiomsComputation.lean). |
| Compilation, erasure, runtime and deferred FFI | [Manual/Defs.lean](reference-manual/Manual/Defs.lean) for computable definitions and [Manual/Runtime.lean](reference-manual/Manual/Runtime.lean) for code generation, runtime representation, reference counting, `extern`, `export` and the C ABI. [Lake FFI example sources](lean4-v4.36.0/tests/lake/examples/ffi/). |
| Reproducible Lake builds | [Manual/BuildTools/Lake.lean](reference-manual/Manual/BuildTools/Lake.lean), [Lake 4.36.0 README](lean4-v4.36.0/src/lake/README.md), [Lake example Lean config](lean4-v4.36.0/tests/lake/examples/hello/lakefile.lean) and [TOML config](lean4-v4.36.0/tests/lake/examples/hello/lakefile.toml). See the sections on `lean-toolchain`, dependency sources, and the Lake manifest. |
| Optional Mathlib | [Finite sets](mathlib-v4.36.0/Mathlib/Data/Set/Finite/Basic.lean), [Finset](mathlib-v4.36.0/Mathlib/Data/Finset/Basic.lean), [Nat intervals](mathlib-v4.36.0/Mathlib/Order/Interval/Finset/Nat.lean), [Nat bitwise](mathlib-v4.36.0/Mathlib/Data/Nat/Bitwise.lean), [BitVec](mathlib-v4.36.0/Mathlib/Data/BitVec.lean). The v4.36.0 tag pins Lean 4.36.0. This source selection needs no Mathlib installation or project dependency. |

The manual tag `v4.36.0` pins the same stable toolchain. *Theorem Proving in Lean 4* uses publication tag `release-2026-11-2`. Its book build is pinned to 4.36.0-rc2 and its examples to 4.33.0. Use the stable manual and the exact installed toolchain source to verify an API or tactic that differs. Building the Verso books would require additional dependencies and is unnecessary for offline reading. [Manual pin](reference-manual/lean-toolchain) · [TPiL book pin](theorem-proving/book/lean-toolchain) · [TPiL examples pin](theorem-proving/examples/lean-toolchain)

## Optional background from Functional Programming in Lean

The hydrated [table of contents](fp-lean/index.html) and 70 additional HTML pages contain the full published book, including its examples. The build toolchain is Lean 4.36.0-rc2 and the tested examples use Lean 4.33.0. The publisher’s deployment points to the exact `release-2026-11-3` commit. The book text and its examples can be read offline without running Verso or installing a dependency. See the [rights review](../../THIRD_PARTY_NOTICES.md) for the limits of the book’s license. [Deployment metadata](https://api.github.com/repos/leanprover/fp-lean/deployments/7994544220/statuses)

- [Programming with Dependent Types](fp-lean/Programming-with-Dependent-Types/index.html)
- [Interlude on Propositions, Proofs, and Indexing](fp-lean/Interlude___-Propositions___-Proofs___-and-Indexing/index.html)
- [Interlude on Tactics, Induction, and Proofs](fp-lean/Interlude___-Tactics___-Induction___-and-Proofs/index.html)
- [Programming, Proving, and Performance](fp-lean/Programming___-Proving___-and-Performance/index.html)

Use `rg -l` to find HTML pages by term. If Pandoc is installed, it can read the original markup as plain text with `pandoc -f html -t plain PATH`. The corpus stores the pages as published. Styling, application scripts and other site assets are outside this reading copy.

```sh
rg -n 'theorem .*toNat|theorem .*toBitVec|shiftLeft|shiftRight' \
  references/docs/lean/lean4-v4.36.0/src/Init/Data/{Nat,UInt,BitVec}
rg -n 'termination_by|#print axioms|Foreign Function Interface' \
  references/docs/lean/reference-manual/Manual
```
