# Completed basicfilter: audited saved evidence, raw diagnostics pending

Execution: executed, Slurm 5167943, exit0:0, 19430 allocated GPU-seconds.
Official all638 final score **15.154304%**, selected original-SFT
step85, pretraining parent step5176. Final model SHA256
`ff03f1c85ed018205841adf772d4405aaeb8def823bde24b71e9e4da1ae01c77` from sealed/verified archive index.
C_pretrain 2.1000130611243909e+18, C_SFT 34486304133611520,
C_RL0, C_total 2.1344993652580024e+18, C_data0; nominal budget respected.

[Detailed comparison](../../analysis/20261202-four-model-diagnostics/report.md),
[score/lineage audit](../../analysis/20261202-four-model-diagnostics/score_lineage_audit.json)
and [source allocation](../../analysis/20261202-four-model-diagnostics/pretraining_source_allocation_audit.json)
record all four counts, family/final accuracy, uncertainty, exact source positions,
original SFT invariants, effective model/batch/precision/backend/optimizer loading,
source fingerprints and finite first-pass training logs. Protected/model/training/
packing/lock/suite hashes match control. Downloaded retained metadata/log/output
hashes checked against sealed artifact index; binary weights not rehashed locally.
Runner verified sealed temporary scratch destination and exported home compact
metadata. Original final step was preselected, not retrospectively chosen.

Observed gain versus Original is inconclusive under fixed-checkpoint paired
problem uncertainty; treatment scope/holdout confounds are stated in the report.
Diagnostic job5171641 awaits normal L40S priority for new raw reasoning, sandbox
cause and intermediate SFT results; those are not guessed here. Independent
scientific review pending; no reviewer sign-off or training-repeat claim.
