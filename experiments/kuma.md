# Kuma execution runbook

Owner: Vikhyat (`vagrawal`). Host: `vagrawal@kuma.hpc.epfl.ch`.
Work root: `/work/cs-433/claude_bots/vagrawal`.
All requests: **`--account=cs-433 --partition=l40s --qos=academic`**.

The account, QoS, partition and minimum-GPU requirement were checked live on
2026-11-30. `cs-433` allows `academic`; an attempted CPU-only l40s request was
rejected with `QOSMinGRES`. Preparation therefore requires the minimum allocation
of one GPU under this account even though its processing is CPU work. The scripts
use one L40S, eight CPU cores and the site's default RAM per core, matching the
[documented GPU resource limits](https://scitas-doc.epfl.ch/user-guide/using-clusters/memory-allocation/).
Do not replace the live account QoS with the generic `normal`/`build` examples in
the documentation. The shorter debug job improves the chance of backfilling;
queue estimates are not guarantees.

## Layout and authentication

```text
/work/cs-433/claude_bots/vagrawal/
  repo/                   dedicated source checkout / branch for this pipeline
  environment/.venv/      project environment; never resync during a training job
  cache/uv/               dependency cache
  cache/huggingface/       reusable downloads/kernels
  slurm/                  scheduler stdout/stderr (outside Git)
  attempts/<attempt-id>/  sealed recorder archive: source, logs, data, weights, metrics
  telemetry/<attempt-id>/ W&B local files, dashboard.json and job.json
```

The SSH key is installed in the user's account. No private key belongs in the
repository. Follow the [SCITAS connection guide](https://scitas-doc.epfl.ch/user-guide/using-clusters/connecting-to-the-clusters/)
when connecting from outside EPFL. W&B uses the existing cluster login credential
in the user's netrc or a securely supplied environment key. Do not echo either.
If authentication needs repair, run `wandb login` in an interactive terminal on
Kuma after activating the environment. Current default W&B entity was verified
as `zeusisgreat-indian-institute-of-technology-bombay`; a different authorized
entity may be supplied through `WANDB_ENTITY` before submission.

The environment was built with `uv sync --frozen --extra gpu` from the committed
`pyproject.toml`, `uv.lock`, and `.python-version`. It resolved to Python 3.10.21,
Torch 2.9.1+cu128 and W&B 0.31.0 on this setup. These are setup observations,
not a claim that a GPU training test has passed. Every attempt captures installed
packages and actual GPU/driver details separately.

## First baseline: gated pipeline

Activate/setup the pinned environment once, before any job uses it. From the
dedicated committed checkout:

```bash
export KUMA_WORK_DIR=/work/cs-433/claude_bots/vagrawal
export UV_PROJECT_ENVIRONMENT="$KUMA_WORK_DIR/environment/.venv"
export UV_CACHE_DIR="$KUMA_WORK_DIR/cache/uv"
mkdir -p "$KUMA_WORK_DIR/slurm"
# When setting up a fresh environment only:
uv sync --frozen --extra gpu

# Set the Git author identity in this checkout if not already configured.
# The pipeline commits generated hash-pinned recipes after asset preparation.
git config user.name 'Vikhyat Agrawal'
git config user.email 'vikhyatagrawal2002@gmail.com'
git status --short                    # must be empty
export PIPELINE_ID=20261130-vagrawal-baseline-01

# Optional early standalone debugging. Reused by the pipeline at the same commit.
export ATTEMPT_ID="${PIPELINE_ID}-smoke-a01"
SMOKE_JOB=$(sbatch --parsable runs/kuma/smoke.sbatch)

# Only starts if the smoke job succeeds. No automatic retry after a failed smoke.
sbatch --dependency="afterok:${SMOKE_JOB}" runs/kuma/baseline.sbatch
```

Alternatively submit only `baseline.sbatch`; it runs its own smoke if the named
smoke attempt does not exist. Do not submit both forms with the same IDs. No file
in the queued/running checkout may be edited externally. Use a separate checkout
for other work. The pipeline-generated commits are made only **between** recorders,
after the preceding attempt has finished and sealed its source snapshot.

The pipeline:

1. Runs or verifies the successful end-to-end smoke at the exact source commit.
   This uses the original smoke procedure, including tiny-model pretraining/SFT,
   official partial evaluation and submission packaging. Its tokenizer is a
   diagnostic exception and is never imported into the baseline.
2. Builds **baseline** source specs and the **fixed default** tokenizer in an
   isolated preparation attempt. This trains no policy weights. It records all
   manifests and hashes. No tokenizer/data experiment is silently substituted.
3. Verifies the preparation archive, manifests and relevant source hashes; writes
   a **new** training recipe importing processed data and the fixed tokenizer by
   tree SHA256. Commits that recipe. The prepared archive stays unchanged.
4. Runs the budget gate, detailed planner and actual d12 FLOP check, then trains
   the exact reference d12 for 2520 steps. SFT has the baseline one-pass mixture,
   inherited optimizer state and explicit baseline learning rates/batches. RL is
   off. The initial control chooses the final SFT step.
   Pretraining additionally saves every 250 steps for failure recovery; this is
   logging/checkpoint instrumentation, not checkpoint selection or a training
   hyperparameter change. SFT keeps its existing 25-step checkpoint cadence.
5. Runs the full official evaluation on one GPU, batch 256; saves all four subset
   scores and all 638 problem outputs.
6. Exports compact evidence, audits problem coverage/aggregation/budget, creates
   an analysis handoff and updates the shared index/contributor summary. Commits
   these as **awaiting independent scientific review**, not `verified`.

The eight-hour allocation is a ceiling, not measured runtime. Data downloads,
decontamination, tokenizer training, compilation, L40S training and archive hashing
all take time. An advance warning 15 minutes before the wall limit stops the active
recorder and preserves evidence; it does not pretend to resume SFT exactly.
Do not keep extending time blindly: inspect which stage dominates and adjust a
new attempt. The initial sequence is not submitted as an unbounded sweep.

`runs/kuma/prepare.sbatch` and `train.sbatch` also support manually separated
phases. Training requires a committed recipe in `RECIPE`. To create one after a
successful preparation:

```bash
source "$UV_PROJECT_ENVIRONMENT/bin/activate"
python -m scripts.kuma_recipe \
  --prepared-run "$KUMA_WORK_DIR/attempts/PREP_ATTEMPT" \
  --out configs/experiments/NEW_DESIGN.json
git add configs/experiments/NEW_DESIGN.json
git commit -m 'Pin baseline training inputs'
export RECIPE=configs/experiments/NEW_DESIGN.json
export ATTEMPT_ID=NEW_ATTEMPT
sbatch runs/kuma/train.sbatch
```

## W&B and durable evidence

`scripts.kuma_run` requires online W&B before the recorder starts. Each phase has
an overview run in `cs433-experiments`. Training uses the existing scripts' native
projects `cs433-llm` and `cs433-llm-sft`, with distinct names and a common
`WANDB_RUN_GROUP=<attempt-id>`. The overview uploads compact provenance and the
full evaluation summary/outputs as a versioned W&B artifact, and logs final
scores, budget terms and stage times. It also logs failed attempts when evidence
survives. Credentials and full environment dumps are never uploaded.

W&B creates mutable symlinks such as `latest-run`, so its telemetry lives outside
the immutable recorder archive. `telemetry/<id>/dashboard.json` stores the actual
overview URL. Preserve telemetry with the raw attempt; W&B is supplementary to
the source hashes, stage logs, checkpoints and official JSON under `attempts/`.
Do not run `wandb sync` on an active run or regenerate a sealed artifact index.

The recorder writes directly to the requested work area for this initial study.
SCITAS recommends [scratch for high-throughput I/O and work for retention](https://scitas-doc.epfl.ch/user-guide/data-management/how-to-use-filesystems/).
If storage becomes a bottleneck, make a separate documented scratch-and-archive
execution protocol with periodic checkpoint copies and destination verification.
Never leave the sole copy on scratch: it has an automatic deletion policy.
`/work` is not automatically backed up; verify a team-managed second copy before
deleting anything. Do not enable account-wide billed backup settings yourself.

## Debugging, monitoring and retrieving records

```bash
squeue -u vagrawal -o '%.18i %.12P %.24j %.8T %.10M %R'
scontrol show job JOB_ID
tail -f "$KUMA_WORK_DIR/slurm/llm-smoke-JOB_ID.out"
sacct -j JOB_ID --format=JobID,JobName,State,Elapsed,AllocTRES,MaxRSS,ExitCode
```

Always start debugging with `runs/kuma/smoke.sbatch`. Change `ATTEMPT_ID` for every
retry. A new code commit requires a new successful smoke. A failed attempt's raw
archive, W&B overview and scheduler logs remain evidence; export them separately
even if the baseline collector was never reached. Job names/IDs are not scores.

For a node-loss/SIGKILL case, confirm the job stopped before invoking recorder
`recover`; see the main experiment guide. On OOM, inspect the GPU memory report
and lower **microbatch only** in a new recipe if needed, preserving global batch
512 and recording the hardware-driven difference. Do not silently change context,
precision, architecture or SFT hyperparameters to make it fit.

After the remote pipeline finishes, bring its generated commits and compact
records back to the local repository (Git bundle over SSH is available when the
cluster cannot authenticate to private GitHub). Inspect before pushing the result
branch to the user's `origin`. Do not copy model binaries or corpora into Git.
Raw archives and telemetry remain at the shared cluster paths and must be backed
up independently. Review `analysis.md`, update conclusions, and record a real
reviewer before promotion.

The 2x-exposure design is described in the [study plan](studies/data_scaling_2026-11-30.md).
It is prepared for later use; it is **not auto-submitted** before baseline analysis.
