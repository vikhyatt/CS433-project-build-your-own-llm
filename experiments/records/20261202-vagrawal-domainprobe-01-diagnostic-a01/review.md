# Completed analysis-only diagnostic

Execution: executed; all stages exit0. Independent scientific review pending.
Source commit `77afd7aea1a5a4e5892436f39369af61dffd0084`; allocation462seconds, 0.128333L40S GPU-hours. No policy training or incremental lineage training FLOPs.

[Full analysis](../../analysis/20261202-codefocus-results/report.md) records selected checkpoints, all official counts/accuracy/budgets and the diagnostic protocol/limitations. Original final checkpoint selections preserved; intermediate steps are secondary. No optimizer or source text changes, no protected edits. Fixed tokenizer and imported model/meta/reference identities pinned to sealed producer records.

Wrapper verified destination archive: 92 files. Downloaded metric and retained compact hashes/anchor checked locally. Scratch is temporary, no durable backup. Raw text remains in [archive](archive.json). Identical source batches/conversations are hash-checked across corresponding models; source-only base probes and independently padded conditional SFT probes are distinct from native mixed packing/official accuracy. Finite128-example slices(or23 MBPP) and any source reader cycling are explicit. Assistant cutoff audit does not equate truncated prefixes with incorrect tokens.62 regression tests passed in pinned cluster environment.

## Exact imported weights

| Artifact | SHA256 |
|---|---|
| base/models/base_codefocus/model_005176.pt | `9a020497151633acb9188dd50815dae99fb98a9e836c6fd0c8aef1f254f479f5` |
| base/models/base_control/model_005176.pt | `5da1a0e89d2b6c7c947e17a4469e91da370e482eccd1719b95f8a1d76c5f88c7` |
| base/models/python384/model_000384.pt | `8bf603478dcbcc085ace3685f55b4817d9a67a8e15b26897a91718e2d5aa873b` |
| base/models/python768/model_000768.pt | `d36315690235d473d130262d0dd15030a51e067ef3b4bede1baaf762520dc8d8` |
| base/models/sft384/model_000384.pt | `de3da3202f28c5a522f97a6e44d9b37058070996119124a27da9718506c17339` |
| base/models/sft768/model_000768.pt | `1671be4b514054ee18a04f62d5b86d76ec646a52cce12ef2c5e8caea9b4e90af` |

No reviewer sign-off or independent training replicate claimed.
