# Completed scale85: audited saved evidence, raw diagnostics pending

Execution: executed, Slurm 5167942, exit0:0, 22876 allocated GPU-seconds.
Official all638 final score **14.529239%**, selected original-SFT
step85, pretraining parent step6200. Final model SHA256
`0904a345e14c9dfd4091c8b90769678f4e7826cbe66b15cd3d453f4703e5566a` from sealed/verified archive index.
C_pretrain 2.5154715956281344e+18, C_SFT 34486304133611520,
C_RL0, C_total 2.5499578997617459e+18, C_data0; nominal budget respected.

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
