# Completed SFT scaling: 768 updates

Execution: executed; Slurm 5167796, exit0:0.
Official full638 score **25.951073%**. Actual final SFT step768,
model SHA256 `1671be4b514054ee18a04f62d5b86d76ec646a52cce12ef2c5e8caea9b4e90af`. Both jobs share exact pretraining
step5176 model/metadata/optimizer hashes, fixed tokenizer/model/evaluation and
six-source mixture; no new pretraining. Old85-step SFT is not an ancestor.

[Full comparison](../../analysis/20261202-sft-scaling/report.md) and
[machine audit](../../analysis/20261202-sft-scaling/comparison_audit.json) record
all four subset counts, families, budgets, effective settings, source fingerprints,
loss curves, runtime, protected/input/output hashes and uncertainty.
Original full evaluation settings and all638 IDs checked. Actual update counts,
finite step losses, optimizer loading, bf16/SDPA and cumulative ledger match plan.
Input inventories reconstructed from sealed producer indexes; local retained
metadata/log/output hashes verified. Runner sealed/verified temporary scratch
archive and exported home compact evidence; binary weights not rehashed locally.

The selected checkpoint is the predeclared final step, not a retrospectively
picked best intermediate.768 has the highest observed score, but its advantage
over384 is inconclusive under paired-problem uncertainty and held-out bpb worsens
late. Versus old control, mixture and duration change jointly. Independent review
pending; no reviewer sign-off or training-repeat claim. Smoke/prep passed; no new
training was performed by this analysis.
