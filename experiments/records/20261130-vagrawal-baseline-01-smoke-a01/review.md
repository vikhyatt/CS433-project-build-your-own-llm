# 20261130-vagrawal-baseline-01-smoke-a01

Review: awaiting independent scientific review. Execution: executed; diagnostic smoke passed.

- Slurm job 5134410: COMPLETED, exit 0:0, elapsed 00:04:48; one L40S, cs-433/academic.
- Source: 9df2ffd04687191aef42ba0086c70b2849b8d1a2. Original end-to-end smoke procedure completed, including data, tiny tokenizer, pretraining, SFT, partial official evaluations and submission packaging.
- The raw archive passed integrity verification for all 52 indexed files. Raw files were not modified.
- Diagnostic checkpoint: sft:smoke:40; SHA256 `b6eca5f39f178ec6772916ae1e2f6df55609d080db208ab66ead05fa49b244b7`. It is not a baseline or submission candidate.
- Metadata ledger: pretraining 1.417368698880e13 FLOPs; SFT 5.669474795520e12; cumulative 1.984316178432e13. This is exploration compute only.
- No full 638-problem evaluation was performed for this diagnostic run; partial scores must not enter the baseline comparison table.
- Allocated GPU time: 0.0800 GPU-hours, including setup and data preparation, not just training.
- W&B: https://forge.coreweave.com/wandb/zeusisgreat-indian-institute-of-technology-bombay/cs433-experiments/runs/i7xzr04v
- Conclusion: the small end-to-end pipeline works on L40S; this does not establish full-baseline storage sufficiency or model quality.
- Independent reviewer: pending; no sign-off claimed.
