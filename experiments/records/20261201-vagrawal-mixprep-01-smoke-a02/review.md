# Compute-mixture smoke a02: executed, diagnostic gate passed

Slurm 5162776 completed exit 0 in 330 allocated seconds (0.091667 GPU-hours).
Source commit `47b78551f579d814a4b44dc7c92419ec19a5671f`. Pinned Kuma environment
reused without dependency synchronization; all 41 CPU tests passed on that source.
Both official d4/d12 checks and the original smoke FLOP check reported 0.00%
relative error. Full original smoke pretraining, SFT, diagnostic evaluation,
packaging and packaged-model evaluation completed successfully. These partial
scores and the smoke tokenizer are not submission or quality-comparison results.

The source-allocation audit passed: 100 completed updates *16*256 =409600
positions, FineMath 327680 and CodeParrot 81920. The consumed counters match the
checkpoint ledger and exclude prefetch. See `metrics/source_allocation.json`.
No parent policy checkpoint imported; the retry imports only sealed raw data
from a01 by hash. The failed attempt remains retained separately.

Selected diagnostic checkpoints (SHA256 from artifact index):

- `base/base_checkpoints/smoke/model_000100.pt`: `fd0d65f9289ff82bb724677dcc7a39023f8d25d16e8faa10442fd09eed6f716b`
- `base/chatsft_checkpoints/smoke/model_000040.pt`: `28fdcac85db858054873af34dd7db48b9cbf99a6078a970f789536e946f8895c`
- `base/submission_smoke/policy/model_000040.pt`: `28fdcac85db858054873af34dd7db48b9cbf99a6078a970f789536e946f8895c`

The wrapper sealed and destination-verified all 55 indexed artifacts on scratch,
then exported this compact record to home; see `archive.json`. This is temporary
storage under the accepted policy, not a durable weight backup. W&B dashboard:
https://forge.coreweave.com/wandb/zeusisgreat-indian-institute-of-technology-bombay/cs433-experiments/runs/z0kilnkk

The passing gate releases shared preparation 5162777. Models 5162778/79 depend
independently on successful preparation and will verify this exact smoke commit
before generating hash-only recipes. Scientific independent review remains pending;
this record establishes infrastructure execution, not improved model quality.

Known allocated smoke exploration usage for this two-attempt launch: 619 seconds
=0.171944 GPU-hours, excluding future prep/models and the separate FineWeb study.
