# Completed analysis-only diagnostic

Execution: executed; all stages exit0. Independent scientific review pending.
Source commit `20ab68f809fdc83414b78d59b84e41eaf320fd12`; allocation602seconds, 0.167222L40S GPU-hours. No policy training or incremental lineage training FLOPs.

[Full analysis](../../analysis/20261202-codefocus-results/report.md) records selected checkpoints, all official counts/accuracy/budgets and the diagnostic protocol/limitations. Original final checkpoint selections preserved; intermediate steps are secondary. No optimizer or source text changes, no protected edits. Fixed tokenizer and imported model/meta/reference identities pinned to sealed producer records.

Wrapper verified destination archive: 82 files. Downloaded metric and retained compact hashes/anchor checked locally. Scratch is temporary, no durable backup. Raw text remains in [archive](archive.json). All1914 original outputs/correctness labels and873 saved-code outcomes reproduce with zero drift. Two-item inference-only smoke passed; four newly predeclared intermediate full638 evaluations completed. Source coverage is AST/length/mask diagnostics, not gold correctness.60 regression tests passed in pinned cluster environment.

## Exact imported weights

| Artifact | SHA256 |
|---|---|
| base/models/codefocus/model_000085.pt | `c022d89fbb21c27d332c42c2db40095feeb74c8e0b965e0488683d6c0b338c16` |
| base/models/python384/model_000384.pt | `8bf603478dcbcc085ace3685f55b4817d9a67a8e15b26897a91718e2d5aa873b` |
| base/models/python384_s200/model_000200.pt | `9f71781ac3f3a4597d2be1a881d60f1637d56a1fb6578250437f7f0209ab9eec` |
| base/models/python768/model_000768.pt | `d36315690235d473d130262d0dd15030a51e067ef3b4bede1baaf762520dc8d8` |
| base/models/python768_s200/model_000200.pt | `2676ad23fd01858eea1c9ae9ee0fe05ac0e19bb4f9c3c406008d83fc73b2d08e` |
| base/models/python768_s400/model_000400.pt | `d28ef7ce6b5e17f43fb2d912bfb0b5f442fe859b3fca323ed59de562132d233a` |
| base/models/python768_s600/model_000600.pt | `3e160909b9aea095626f2e1371a901424c9c935d82352bedd0e5b7cb34d66b38` |

No reviewer sign-off or independent training replicate claimed.
