# Fixed-corpus 2x experiment: user-cancelled

Execution: interrupted at the user's explicit request to replace this design
with more unique FineWeb data. Slurm job 5160499 reports FAILED, exit 10:0,
allocated 1210 seconds; this reflects the requested signal shutdown, not a new
model-quality finding. The wrapper recorded signal 15 and exit -2.

Raw recorder status: interrupted, KeyboardInterrupt on signal 15. Budget and
FLOP checks passed; pretraining was interrupted during its first source epoch.
SFT and full evaluation never ran. There is no quality score for this attempt.

The last retained checkpoint is pretraining step 250, with ledger
1.01430306275328e17 FLOPs. That is a lower bound on this attempt's work, not its
full interrupted compute usage. All other in-flight compute is not captured by
that checkpoint ledger. It is not reused by the replacement model.

Source commit: 6dd3586. Sealed scratch archive and compact home export were
verified by the wrapper; the scratch archive has no durable backup. The raw
record, recipe, logs, checkpoint metadata and W&B failure/cancellation evidence
are preserved. W&B: https://forge.coreweave.com/wandb/zeusisgreat-indian-institute-of-technology-bombay/cs433-experiments/runs/jx98cbch

Replacement: 20261201-vagrawal-fineweb8-01, eight-shard source at 5040 steps,
first-pass-only guard, fixed tokenizer and baseline SFT. Relative to baseline,
this jointly changes corpus size and exposure; the cancelled run cannot serve
as a completed matched-compute control. Scientific review: awaiting review.
