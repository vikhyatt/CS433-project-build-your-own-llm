# Completed inference-only diagnostic review

Execution: executed; Slurm 5171641 COMPLETED, exit0:0, allocation9m46s,
0.16278 L40S GPU-hours. Source commit990dc2e5994e233912e97b8145dabd343f6de52a.
Independent scientific review **pending**; no reviewer/sign-off claimed.

Controls: original Web+Math+Code and four completed cohort runs. Only diagnostic
observation and predeclared saved checkpoint evaluations; no training, model,
optimizer, dataset, tokenizer, official solver, prompt or protected-file changes.
Inference smoke and all nine subsequent stages passed. Full638 official suite,
oneGPU/batch256/greedy1/cap512 for full evaluations. No checkpoint reselection.

Destination archive reverified:67 indexed files including model binaries.
Downloaded metrics checked against artifact hashes;27 indexed compact files
checked locally. All2552 final-model outputs/correctness labels match originals;
all1164 new code outcomes reproduce. Original control replay supplies another638
responses/291 code outcomes without drift. Raw outputs stay in scratch at the
[archive locator](archive.json), under accepted temporary retention, no durable
backup. All four task counts, family scores, policy budgets and exact configs
are preserved in metrics/*.json; original selected scores/lineage do not change.

[Detailed completed analysis](../../analysis/20261202-four-model-diagnostics/completed_diagnostics.md)
contains all task counts, failure categories, raw examples, limitations and
intermediate curves. Policy training FLOPs unchanged; data_flops0 for this study,
RL0. Each checkpoint's cumulative pretraining/SFT terms are in its metadata and
evaluation budget. No training result is inferred from the two-item smoke.

## Exact evaluated policy weights

| Imported label | SFT step | SHA256 |
|---|---:|---|
| basicfilter | 000085 | `ff03f1c85ed018205841adf772d4405aaeb8def823bde24b71e9e4da1ae01c77` |
| scale85 | 000085 | `0904a345e14c9dfd4091c8b90769678f4e7826cbe66b15cd3d453f4703e5566a` |
| sft384 | 000384 | `de3da3202f28c5a522f97a6e44d9b37058070996119124a27da9718506c17339` |
| sft384_s200 | 000200 | `a82803f9ab8f0110bc911eb4bf70c12ad27dd9ea3ae98b91551f063be4906755` |
| sft768 | 000768 | `1671be4b514054ee18a04f62d5b86d76ec646a52cce12ef2c5e8caea9b4e90af` |
| sft768_s200 | 000200 | `0e44665e2c6bd5033862cc24e19c3309f9b084d51c06eab5e9ed2148ed6e2281` |
| sft768_s400 | 000400 | `29d167de77c47297e43d5315703d66c8c62e3019838ac69d7a6b7b0d18884994` |
| sft768_s600 | 000600 | `5253c842185b10412c1e2a935ea484e1b1853b2ecb7fcd6a3b96d85fa2635c9c` |

Original final checkpoints remain preselected. Intermediate steps are secondary
diagnostics with all candidates reported. More SFT improves aggregate task score
while held-out bpb worsens; general-code behavior remains unstable. Neither raw
text nor exception categories uniquely identifies a cognitive cause; repeats of
one checkpoint are not training replicates. Small differences remain inconclusive.

Next actions are controlled SFT-mixture and matched-parent comparisons described
in the analysis; no new training submitted here. Status: awaiting review.
