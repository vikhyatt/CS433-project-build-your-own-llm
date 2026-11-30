# 20261130-vagrawal-baseline-01-prep-a01

Review outcome: invalid/incomplete preparation. Execution: interrupted intentionally after an external storage failure. Independent review: pending.

- Slurm job 5134411: FAILED, exit 2:0, elapsed 00:02:57. The job had entered baseline data preparation, not model pretraining.
- FineWeb downloads repeatedly raised `[Errno 122] Disk quota exceeded`. The running pipeline was sent its graceful stop signal to avoid wasting the allocation.
- The recorder sealed its evidence as `interrupted`, with `KeyboardInterrupt: received signal 15`; all 7 indexed files passed verification. W&B uploaded the interrupted-run evidence.
- Diagnosis: shared `cs-433` fileset hard limit is 1 TiB. The quota snapshot in storage_diagnosis.json shows less than 1 GiB effective headroom after in-doubt allocations. The user's project occupies approximately 8 GiB and has no individual user quota limit reported.
- No baseline policy training or tokenizer training ran. New policy-training FLOPs: 0. No model checkpoint, full validation score, or valid baseline result exists for this attempt.
- Allocated GPU time: 177/3600 = 0.0491667 GPU-hours, spent on setup and unsuccessful data downloading.
- W&B: https://forge.coreweave.com/wandb/zeusisgreat-indian-institute-of-technology-bombay/cs433-experiments/runs/97hy5vwr
- Next: choose a storage/backup route or obtain course fileset space; preflight capacity, then use a new attempt ID. Preserve this failed attempt and the passed smoke evidence.
