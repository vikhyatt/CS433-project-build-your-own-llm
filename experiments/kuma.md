# Kuma execution runbook

## Final submission smoke, 17 December

Use `KUMA_RUN_ROOT=/scratch/vagrawal/cs433-submission-20261217` for the final
submission audit jobs. Initial compute-node writes to the older root failed
with ENOSPC despite free filesystem bytes; frontend probes later passed, and
the backend cause is unconfirmed. Real write probes now gate every destination.
Old attempts and parent input paths remain intact. The final recipes are
`configs/experiments/20261217-submission-{smoke,runner-smoke}-v1.json`; source and
Slurm/W&B receipts are under `experiments/final_handoff/submission_integration_20261217`.
The standalone runner smoke uses a separate frozen environment, never the
shared environment of another job.

Owner: Vikhyat (`vagrawal`). SSH: `vagrawal@kuma.hpc.epfl.ch`.
Every job uses **`--account=cs-433 --partition=l40s --qos=academic`**, one L40S,
eight CPU cores and the site's default RAM per core. The live account requires
one GPU even for preparation-only jobs (`QOSMinGRES` for a CPU-only request).

## Latest experiment: expanded unique FineWeb, 2026-12-01

The user replaced the original fixed-corpus 2x study. Preserve cancelled run
`20261201-vagrawal-web2x-01-data-a01` and do not reuse its weights.
New ID `20261201-vagrawal-fineweb8-01` uses a separate eight-shard source,
`fineweb_expanded`, at 5040 steps / 2,642,411,520 processed tokens. It does not
mean consuming the whole FineWeb collection or changing the tokenizer corpus.

```bash
SMOKE_RECIPE=configs/experiments/kuma_unique_smoke_v1.json \
  bash runs/kuma/submit_scale.sh 20261201-vagrawal-fineweb8-01 \
  configs/experiments/20261201-vagrawal-fineweb8-01-prep.json \
  runs/kuma/unique.sbatch
```

The guard-enabled smoke is followed by a pipeline that imports the original
prepared data/tokenizer and hash-checked four-shard raw cache, builds only the
eight-shard alias (downloads the four missing shards), verifies SFT/tokenizer
identity, generates and commits the final input hashes, then plans/trains/SFTs/
evaluates the model. All stages use fresh attempt IDs and temporary scratch bulk
storage. The new source must have more unique training documents than baseline.
The exact retained count is measured by preparation, not assumed from shard count.

`--max-source-epochs=1` refuses to encode any training batch from source pass 2;
it leaves validation cycling and default guard-disabled behavior unchanged.
The model stops rather than silently repeating data if the first pass is not
large enough. Eight shards provide headroom based on baseline first-pass
coverage, not a proof of corpus token size. Same optimizer, architecture, final
SFT selection and official evaluation. Relative to baseline both corpus size and
duration change; there is no completed four-shard 5040-step control for an
iso-FLOP diversity comparison. Subsequent historical sections describe the prior
fixed-corpus study and should not be used to resubmit its cancelled ID.

## Current policy: scratch bulk storage, 2026-12-01

The user explicitly chose temporary scratch retention because the project finishes
within 30 days. Bulk data, token caches, active checkpoints and sealed archives
now stay under `/scratch/vagrawal/cs433-llm`; default archive root is `archives/`.
Sealed, hash-verified attempts are hardlinked into that archive on the same
filesystem to avoid a second physical copy. Never edit a sealed source or archive
in place. During execution there is no redundant same-scratch checkpoint mirror.
This is not a durable backup. All checkpoints created are retained; existing home
archives are preserved. `KUMA_ARCHIVE_POLICY=home` opts a new attempt back into the
previous mirrored and verified-home policy, with its original quota gates.

Code, environment, Slurm/W&B logs and compact records stay in home. The wrapper
exports compact JSON, manifests and checkpoint metadata to home `records/<id>`
after every sealed attempt (including failures). Successful scale jobs also
export/audit into the repository and commit results awaiting independent review.
These metadata exports do not contain weights, raw data or all problem outputs.
The scratch profile requires 2 GiB of personal home headroom for metadata and
100 GiB of shared scratch headroom; it does not require room for bulk weights in
home. The frontend quota publisher continues to support the small home guard.

SCITAS's [filesystem guide](https://scitas-doc.epfl.ch/user-guide/data-management/how-to-use-filesystems/)
says scratch is free with no user quota. Live `mmlsquota` confirms block and file
limits zero (no configured limit). On 2026-12-01, `df -h` showed 433 TB total,
309 TB used, 125 TB free, 72% occupied. This is shared capacity, not a personal
allocation or promise of unlimited storage. The [scratch policy](https://scitas-doc.epfl.ch/storage/scratch_fs/)
deletes files older than 30 days; at 80% occupancy it can delete younger files.
There is no scratch backup. Do not refresh timestamps to evade cleanup.

Submit the controlled exposure experiment once from its clean committed checkout:

```bash
bash runs/kuma/submit_scale.sh 20261201-vagrawal-web2x-01 \
  configs/experiments/20261201-vagrawal-web2x-01.json
```

This submits a fresh v2 debugging smoke and an `afterok` scale job. Both use
`cs-433` / `l40s` / `academic`, one GPU. The scale job requests 8 hours;
measured baseline timing suggests about 5–5.5 hours, excluding queue delay.
No data preparation or tokenizer rebuild is repeated. Read the
[baseline assessment](analysis/20261201-baseline04/report.md) before interpreting
this experiment: it doubles trained token exposure on the same prepared corpus,
not unique documents. SFT, checkpoint selection and official evaluation stay fixed.

## Historical home/scratch policy (used for baseline-04)

The following describes the earlier policy. Current jobs use the override above.

## Home and scratch layout

The user authorized this layout on 2026-11-30 after the shared course work quota
blocked the first baseline preparation. The old path was
`/work/cs-433/claude_bots/vagrawal`. Historical records retain that path; consult
`experiments/relocations/` for verified archive relocation mappings.

```text
/home/vagrawal/cs433-llm/
  repo/                    committed code and compact experiment records
  environment/.venv/       rebuilt lockfile-pinned GPU environment
  slurm/                   scheduler stdout/stderr
  telemetry/<attempt>/     W&B files, dashboard URL and wrapper exit status
  archives/<attempt>/      verified complete copies of sealed scratch attempts
  archive_receipts/        checkpoint hashes and completed-backup receipts
  launches/                scheduler submission receipts
  migrations/              original-to-new copy verification receipts
  deployment-bundles/      preserved source history bundles

/scratch/vagrawal/cs433-llm/
  attempts/<attempt>/      active data, tokenizer, model/optimizer checkpoints, logs
  cache/                   uv, Hugging Face, Torch, Triton, CUDA and W&B caches
  tmp/                     job temporary files
```

Code, environment, scheduler logs and W&B telemetry reside in home. Active data
and checkpoints reside in scratch. Home archives also contain backup copies of
raw/processed data so a result does not depend on scratch retention. Imported
prepared data is deduplicated across home archives using checksummed hardlinks;
never modify archived files in place.

Home has a **100 GiB per-user hard limit**, shared with the user's other files.
It does not reserve 100 GiB for this repository. Check actual remaining quota
before launching; the pipeline requires 50 GiB available at entry, preparation
requires 24 GiB, and training requires 32 GiB. These are conservative admission
checks, not measured final run sizes. Backup checks reserve an additional 2 GiB
and stop on insufficient capacity. Archive retention for more experiments must
be planned against actual usage before submitting a sweep.

SCITAS [home storage](https://scitas-doc.epfl.ch/storage/home_fs/) is backed up.
[Scratch](https://scitas-doc.epfl.ch/storage/scratch_fs/) has no durable backup
and an automatic deletion policy, normally 30 days with possible earlier cleanup
under pressure. The archive receipt, not a scratch path alone, establishes a
completed durable copy. Personal home and scratch remain private; share compact
records via Git and transfer verified model/data archives to collaborators when
needed. Do not change personal-directory ACLs to make them team storage.

## Environment and authentication

`runs/kuma/paths.sh` sets the home/scratch profile, active environment path, download
caches and compiler caches. Keep credentials in the user's existing netrc/login
configuration, never in recipes or Slurm scripts. W&B was authenticated as
`zeusisgreat-indian-institute-of-technology-bombay`; supply `WANDB_ENTITY` only
when an alternative authorized destination is intended.

Set up the environment once, before any job uses it:

```bash
cd /home/vagrawal/cs433-llm/repo
source runs/kuma/paths.sh
uv sync --frozen --extra gpu
source "$UV_PROJECT_ENVIRONMENT/bin/activate"
```

A virtual environment must be rebuilt at a new path because activation files and
entry-point shebangs embed absolute paths. Preserve the old environment until
lockfile, package inventory, interpreter and W&B authentication checks succeed.
Do not resync or switch a running job's environment. The smoke script uses the
same frozen environment and keeps its CPU-only development mode available.

## Accounting correction and prepared-data retry

`estimate_prefill_flops()` in the allowed `nanochat/gpt.py` now counts dense
full-attention matmuls, matching the official CPU math checker. The old causal
triangular count underestimated d12/1024 prefill by 7.31%. No protected module,
checker threshold, model forward, optimizer, training FLOP formula or evaluation
setting changes. Treat this as a shared accounting correction, not a data-quality
improvement. GPU kernels may skip masked blocks; this is the required reference
accounting convention. Sliding-window CPU checks retain their documented caveat.

Baseline-03 prepared the standard data/tokenizer successfully, then stopped in
FLOP validation before any baseline training. Baseline-04 reuses its exact
hash-pinned assets and unchanged stage arguments in a new immutable recipe.
To submit the corrected retry from its committed checkout:

```bash
SMOKE_RECIPE=configs/experiments/kuma_flops_smoke_v2.json bash runs/kuma/submit.sh \
  20261130-vagrawal-baseline-04 \
  configs/experiments/20261130-vagrawal-baseline-04-baseline.json \
  20261130-vagrawal-baseline-03-prep-a01
```

The v2 diagnostic runs official checks at d4/256 and d12/1024 before the original
end-to-end smoke. The baseline requires that smoke at the exact committed source,
then rechecks budget/FLOPs and imports the prepared assets only after SHA256
validation. The collector retains the earlier preparation identity and review.
New IDs are mandatory; this command is not safe to repeat after submission.

## Submitting the baseline retry

Submit from the dedicated, clean, committed repository root. Use a new pipeline
ID after the quota-interrupted attempt; never overwrite the old attempts.

```bash
cd /home/vagrawal/cs433-llm/repo
bash runs/kuma/submit.sh 20261130-vagrawal-baseline-03
```

The helper checks quota, starts the frontend quota publisher, submits the smoke
and an `afterok` baseline, and writes a receipt under the home `launches/` folder.
Use a fresh ID each time. Do not edit a queued or running checkout.

Compute nodes cannot run the site's GPFS quota query because its configuration
file is restricted. A lightweight frontend process queries quota every 30 seconds
and atomically publishes `storage/home-quota.json`. Jobs accept snapshots only
for the current user and filesystem, at most 180 seconds old, and conservatively
debit backup writes until a newer query accounts for them. Stale snapshots stop
home-archive work. For scratch archives, if both quota sources are unavailable,
the metadata guard checks for 2 GiB by making and releasing a temporary,
physically allocated file on the quota-controlled home filesystem. This still
fails when the filesystem refuses allocation or reports only a sparse file.
The publisher exits after ten minutes
without jobs, or 96 hours; inspect `storage/quota-publisher.log` if it stops.
This process performs only metadata queries, never model or data computation.
For manual sbatch submission, first source `runs/kuma/paths.sh`, activate the
pinned environment and run `python -m scripts.kuma_storage start-publisher --home-root "$KUMA_HOME_ROOT"` on the frontend. Export a unique `PIPELINE_ID`.
The baseline job can run its own smoke if one has not passed at the exact source
commit. Never submit both forms using the same attempt IDs.
A generated input-hash recipe is committed only between recorders, without
changing the executable code or dependency lock that passed the smoke test.

The pipeline performs:

1. Full debugging smoke: tiny data/tokenizer/model, pretraining, SFT, partial
   official evaluation, and submission packaging. Smoke scores are diagnostics.
2. Standard baseline source preparation and the fixed default tokenizer.
3. Verification of source specs/bytes, followed by a generated, committed recipe
   importing those prepared assets by SHA256.
4. Budget planning, actual d12 FLOP check, 2520-step baseline pretraining and the
   baseline one-pass SFT mixture. RL is off. Final SFT checkpoint selection is fixed.
5. Full official evaluation: all 638 problems, one GPU, batch 256, aggregate JSON
   and per-problem outputs.
6. Complete verified home backup, compact evidence export, mechanical result audit,
   analysis handoff and contributor/index update. Scientific review remains pending.

Pretraining additionally saves every 250 steps for recovery; SFT keeps its existing
25-step cadence. That instrumentation does not change the selected final checkpoint
or the baseline optimizer, batch, architecture or data recipe. The eight-hour
allocation is a ceiling, not measured runtime. Slurm's advance warning 15 minutes
before the limit stops the active recorder and leaves time to seal evidence.

Standalone `prepare.sbatch` and `train.sbatch` remain available for debugging or
manually separated phases. `train.sbatch` requires a committed `RECIPE` and a new
`ATTEMPT_ID`. Do not use a from-scratch training recipe that omits its ancestors
from the compute plan.

## Verified backups and failure handling

`scripts.kuma_run` requires online W&B and adequate home quota before starting the
recorder. While training runs, every minute it checks for closed model/optimizer
ZIP saves and valid metadata, then copies each completed single-GPU checkpoint
to home and verifies SHA256. It does not copy partially written PyTorch saves.
On a backup failure it stops the recorder; the scratch evidence remains intact.

After each attempt is sealed, `scripts.kuma_storage archive` copies the complete
attempt to home. It verifies all indexed files, checks the full tree with rsync
content checksums, and records SHA256 for raw inputs excluded from the recorder's
original artifact index. Content checksums are also required for hardlink
comparison: matching sizes/timestamps alone can falsely match metadata from
separate runs. Capacity admission conservatively counts imported data even when
the actual copy can hardlink it.

The overview run in W&B project `cs433-experiments` logs its verified home archive.
Native pretraining/SFT projects remain `cs433-llm` and `cs433-llm-sft`, with common
`WANDB_RUN_GROUP=<attempt-id>`. W&B telemetry stays in home outside the sealed raw
archive because it contains mutable symlinks. Raw recorder metadata, logs and
metrics remain the source of truth; compact provenance/output artifacts also go
to W&B. The export's archive URI points to home, not to an expiring scratch copy.

Do not remove scratch or original work copies until destination verification and
receipt creation succeed. Do not edit old `run.json`, source snapshots, fingerprints
or artifact indexes to update paths. Add relocation metadata instead. Do not delete
checkpoints/corpora merely to make a new experiment fit; retain or archive the
needed evidence, and record any later user-authorized retention change.

## Monitoring and recovery

```bash
squeue -u vagrawal -o '%.18i %.12P %.24j %.8T %.10M %R'
sacct -j JOB_ID --format=JobID,JobName,State,Elapsed,AllocTRES,MaxRSS,ExitCode
source runs/kuma/paths.sh
tail -f "$KUMA_HOME_ROOT/slurm/llm-smoke-JOB_ID.out"
ls "$KUMA_HOME_ROOT/archive_receipts"
```

On node loss/SIGKILL, confirm the job stopped, then use recorder `recover` and
`kuma_storage archive` on surviving evidence. Pretraining may resume from a
checkpoint in a **new** attempt; SFT continuation is not automatically an exact
resume. Diagnose OOM before changing microbatch in a new recipe; preserve global
batch 512 and disclose the hardware-driven change.

The first smoke passed on 2026-11-30 (job 5134410), and initial preparation job
5134411 was stopped on a shared course quota error before baseline model training.
Those records and source revisions remain immutable. Migration and the storage
profile require a new smoke test and fresh attempt IDs.

After a completed remote pipeline, retrieve its generated Git commits and compact
records for review and publication. All raw/home archives have independent copy
receipts. The [2x exposure study](studies/data_scaling_2026-11-30.md) remains
conditional on baseline results and has not been auto-submitted.

## Finding live training curves in W&B

One attempt has multiple W&B runs. The wrapper overview is in
`cs433-experiments` and records stage outcomes, artifacts and final summaries.
Pretraining logs `train/loss`, throughput and steps in **`cs433-llm`**, named
`<attempt>-pretrain`; SFT uses **`cs433-llm-sft`**, named `<attempt>-sft`.
The wrapper link alone is not a live training-loss dashboard. Read stage logs
for the exact child URLs. Baseline pretraining logs metrics every 100 steps
(stdout prints every step); SFT logs training metrics every 10 steps.

Baseline-04 pretraining:
https://forge.coreweave.com/wandb/zeusisgreat-indian-institute-of-technology-bombay/cs433-llm/runs/te9ucavd

The fixed baseline tokenizer is reused by hash. Current pretraining reads the
processed Parquet corpus and tokenizes document batches online using four
threads. Offline token caching is possible in an unprotected loader, but must
preserve document order, BOS handling, mixture accounting, cropping/packing and
SFT loss masks. Key caches by processed-source fingerprint, split, tokenizer hash
and encoding/rendering version, including context where rendering depends on it.
Keep canonical standard-pipeline outputs and manifests. Do not change a running
job to use a cache. A future cache needs batch-equivalence checks, a smoke and a
measured loader benchmark before adoption; no speedup has been measured yet.
