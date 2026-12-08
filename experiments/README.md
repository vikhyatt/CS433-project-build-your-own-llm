# Experiment workflow

For a clean colleague handoff, start with [HANDOFF.md](HANDOFF.md): all33 completed
candidate designs, lessons, exact recipe links, reproduction instructions and the
[reusable SFT control stage](../configs/sft/control_coverage768_v1.json).

This system adds experiment provenance around the existing training scripts. It
does not change training, official evaluation, accounting, or data processing.
The implementation uses Python's standard library; training uses the existing
project environment. Start with [the baseline contract](baseline.md) and
[repository instructions](../AGENTS.md).

For current measured comparisons, start with [the shared summary](SUMMARY.md)
and [the frozen operational reference](controls/working_reference_v2.json).
The reference is awaiting independent review. Keep the original baseline and
all historical protocols/results; this reference defines prospective
comparisons, not a retrospective change to previous experiments.

## What counts as a reproducible experiment?

A recipe is necessary but insufficient. You also need the exact source commit,
dependency lock and installed packages, data and tokenizer identity, initialization
or parent checkpoint, optimizer shards, all effective settings, hardware layout,
and evaluation protocol. Defaults and inheritance are code-dependent. Published
datasets and kernel packages can change. GPUs need not reproduce identical bytes
even with the same seeds. Aim for identical lineage, data fingerprints, compute
accounting, protocol, and statistically consistent performance; distinguish this
from exact checkpoint integrity, which SHA256 can verify.

There are two linked records:

| Location | Contents | Policy |
| --- | --- | --- |
| `configs/experiments/<design>.json` and referenced configs | Hypothesis, control, explicit stage arguments, selection rule, hash-checked input dependencies | Commit before execution; new file for each design |
| Shared storage `<archive>/<attempt-id>/` | Logs, source archive, environment, every checkpoint/optimizer shard, tokenizer, processed data, metrics and outputs, artifact hashes | Unique directory; retain successful and failed attempts |
| `experiments/records/<attempt-id>/` | Exported compact provenance, manifests, checkpoint metadata, aggregate metrics, archive locator and review | Commit after each attempt; no model binaries or raw corpora |
| `experiments/SUMMARY.md`, `experiments/people/*.md`, `experiments/index.md` | Cross-study comparison dashboard, owner conclusions and attempt navigation | Update all after every attempt; link measured evidence, retain negative results and protocol distinctions |

The shared summary contains each completed candidate design once, its four
subset counts, stage/total compute, exact evidence and comparison limitations.
Keep failures/recoveries in the index and link them from the summary. Mark
pending evidence as unknown, and keep review status explicit. Reference cards
are immutable: a changed reference needs a new version and a declared reason.
Plans in the summary do not authorize training submissions.

Git is the discovery and review surface; the durable archive is the evidence
store. W&B is an optional dashboard, not the only copy. Do not push full corpora,
model binaries, or every problem completion into Git. The export copies only
small JSON evidence, not logs or problem outputs. Those remain in the archive.

## First setup

1. Assign the `data`, `pretraining`, and `sft` owner slots in `people/`; replace the
   placeholder names with real names and stable owner slugs. These are three
   separate contributor summaries. The slots can later rotate without erasing history.
2. Agree on a shared persistent path, access permissions, storage quota, cluster
   allocation, backup location, and retention. Test access from each teammate's
   machine. No storage service is assumed or configured by this change.
3. Create branches/worktrees per design. Run jobs from their committed checkout.
   Set up the environment once: `uv sync --frozen --extra gpu` (or `--extra cpu`
   for development). Do not let the baseline shell script resync a running job's
   environment. The new reference recipe calls Python modules directly.
4. Run one local reference and review it before interpreting track improvements.
   `team_baseline_v1` matches baseline training settings with explicit batch/LR
   choices, fixed parent pretraining step, and a standard full evaluation. It is
   a reference **design**, not a completed experiment or final submission runner.

## Launching a fresh experiment

Commands below run from the repo root with the project environment active. Use a
new attempt ID such as `20261124-data-webfilter-01-a01`; IDs distinguish retries
from replicates. The following example only trains if you run the `run` command.

```bash
source .venv/bin/activate
python -m scripts.experiments plan \
  --recipe configs/experiments/team_baseline_v1.json \
  --id 20261124-team-baseline-01-a01 --output /shared/team/llm-experiments --nproc 1

# After source/config commits, environment setup, plan review and compute allocation:
python -m scripts.experiments run \
  --recipe configs/experiments/team_baseline_v1.json \
  --id 20261124-team-baseline-01-a01 --output /shared/team/llm-experiments --nproc 1
```

`plan` validates structure and prints argv arrays; it launches nothing and does
not calculate FLOPs. The recipe's first two executed stages gate the declared plan
against the nominal budget and print the detailed planner report. The FLOP check
runs before training. **You must reconcile that plan with the training commands**:
the recorder does not infer costs or enforce semantic consistency between them.
The nominal-budget gate does not grant a fresh budget to reused ancestors.

Before each variant, copy the recipe and relevant data/mixture/plan configs to new
names. Change owner, track, hypothesis, control run ID, `changes`, selection rule,
and the intended arguments. A stage has `name`, an allowed `scripts.*` module,
`distributed`, and an argv string list. No shell commands or shell expansion are
used. Placeholders are `{run_id}`, `{run_dir}`, `{base_dir}`, `{nproc}`; literal
JSON braces in argv must be doubled because Python string formatting is used.
Prefer config paths rather than inline JSON. Environment substitutions such as
`$HOME` inside argv do not expand. Training/evaluation arguments are validated by
their own parsers at execution time. The recorder is not a rules-policy checker.

Run the recorder once, outside `torchrun`. It uses the active Python executable,
launches distributed stages with the requested number of GPUs, and evaluates the
reference on one GPU. `NPROC` supplies the default for `--nproc`. A global batch
must be divisible by `device_batch_size * nproc`. Preserve the world size across
pretraining and warm-started SFT; the optimizer is rank-sharded. A hardware-driven
batch change is a recorded change and may introduce numerical differences.

The recorder creates `<output>/<id>/base` as a fresh `NANOCHAT_BASE_DIR`, sets
`OMP_NUM_THREADS=1`, `PYTHONHASHSEED=0`, and unbuffered Python output, and records
an allowlist of runtime environment settings. Precision remains auto-detected
unless `NANOCHAT_DTYPE` is supplied; keep it identical across comparisons. Do not
rely on other unrecorded environment settings. In particular, preserve the actual
attention backend from the training log, CUDA/driver information, GPU topology,
and installed kernel versions in review notes. The recorder captures package
inventories, GPU report, Torch build, commit, tracked-file hashes and `git archive`.
It does not snapshot a Python environment or OS image: retain the lock file and
record a cluster container image digest/module setup if one is used.

The working tree must be clean, including untracked files. Keep outputs outside
the checkout, or use the ignored `.experiment_runs/` for development only.
`source.tar` archives tracked code at the commit; Git LFS assets, external filter
models, containers and imports need independent immutable locators and hashes.
Do not modify code or environments while jobs run. End-of-run checks detect Git
drift, not modifications temporarily made and reverted during execution.

## Budget, data and seeds

- Submission budget: cumulative FLOPs in the submitted checkpoint's ancestors,
  not the cost of just the current stage. Reusing a pretrained checkpoint saves
  exploration GPU time; it does not remove its pretraining FLOPs from the model.
- Exploration budget: track every actual training attempt, including unsuccessful
  jobs. Do not sum cumulative checkpoint ledgers across sibling runs: that double
  counts shared pretraining. Record each job's newly performed training FLOPs,
  wall time and GPU count. A failed job's final log/step gives a lower bound;
  mark unknown unsaved work explicitly. GPU-hours = elapsed hours * GPU count;
  FLOPs and GPU-hours are different measures. Do not sum every saved checkpoint.
- Data selection: archive the scorer's identity, revision/checksum, settings,
  selection code and declared `data_flops`; no API teachers. Manifest counts show
  filtering, deduplication and contamination removal. Preserve every source's
  manifest and compare its fingerprint to the checkpoint's ledger.
- The source `fineweb` used by the tokenizer must keep **exactly** the standard
  spec. Adding `seed` to it violates `tok_train`'s check, even if it equals a default.
  Make differently filtered FineWeb sources under a different name.
- Standard data splitting uses seed 1337 by default. `compute_init` sets Torch
  seed 42; SFT validation subsampling uses seed 0. Neither training CLI has a
  `--seed` flag. `PYTHONHASHSEED` does not set the training seed. Don't invent flags
  or call reruns with identical fixed seeds independent seeded replications.
  A seed study needs an explicitly reviewed change to allowed training code and
  complete recording of model, loader, and sampling RNG behavior. Never change
  fixed evaluation/data code to create seed controls.
- Source manifests include raw-input identities and processed fingerprints, but
  a config cannot force an upstream dataset to stay available or unchanged. Keep
  the raw cache or an immutable permitted snapshot, plus the processed data.
  `artifacts.json` hashes every archived output **except `base/raw/`**; standard
  manifests identify those inputs. Archive and hash raw snapshots separately when
  needed. Never claim that output hashes guarantee a fresh remote rebuild.

## Reusing the same pretraining checkpoint for SFT

This is the preferred economical SFT comparison. Start from the **same bytes**,
not another training run that happens to have the same hyperparameters.

1. Choose a verified baseline run and explicit base step (e.g. 2520). Verify its
   archive. Obtain tree hashes with `python -m scripts.experiments hash <path>`.
2. In the copied SFT recipe, add `inputs` entries with these exact fields:

   ```json
   {
     "source": "/shared/team/llm-experiments/CONTROL/base/base_checkpoints/CONTROL",
     "destination": "base_checkpoints/CONTROL",
     "sha256": "REPLACE_WITH_THE_64_CHARACTER_TREE_HASH",
     "producer_run": "CONTROL",
     "uri": "file:///shared/team/llm-experiments/CONTROL"
   }
   ```

3. Also import `tokenizer` and the required processed `data` sources/manifests.
   Import directories as disjoint destinations; no nested/overlapping imports.
   Base checkpoint directories must contain model, metadata and **every rank's
   optimizer shard**. Exact source filenames matter for the tree hash. Inputs are
   hashed before copying, copied into the isolated base, and hashed again.
   No writable symlinks or shared mutable caches are accepted as imports.
4. Remove the pretraining and tokenizer stages, retain the budget and FLOP checks,
   and retain/build the SFT sources. Point SFT `--model-tag` and `--model-step` at
   the imported parent and `--output-tag={run_id}` at the new output. The plan must
   still include **all parent FLOPs**. Declare the parent ID and hash in the recipe
   and review; retain its source commit and producing recipe, even if this child
   changes code. Inspect ledger inheritance after training.
5. Keep the same world size when loading optimizer state. Switching to
   `--load-optimizer=0` changes the experiment. Do not use it as an undocumented
   compatibility fix. Verify tokenizer bytes and data fingerprints before reuse.

Imports are exploration optimizations, not a submission runner. `source` is a
machine-local locator; `uri` and the hash identify its durable origin. On another
machine, restore that path or make a new recipe with the new locator and unchanged
content hash, documenting the relocation. The tool does not download URIs.

## Evaluate and select fairly

Use the official full validation suite, identical source commit for protected
evaluation files, single GPU and batch 256 for comparable final numbers. Save
aggregate JSON **and** raw per-problem JSONL. The initial control uses the final
SFT checkpoint. `--model sft:{run_id}` resolves the final checkpoint only because
this attempt has an isolated directory; record the resolved step and model hash
after execution. For subsequent checkpoint sweeps, put explicit candidate steps
in separate evaluation stages **before** execution. Choose highest full validation
score, breaking ties by lower cumulative FLOPs then earlier step. Save every
candidate's metrics, not just the winner. Selection consumes validation evidence;
report the sweep size, and avoid continually expanding it after seeing results.

Partial evaluations, SFT's internal random validation subset, and held-out
next-token losses are diagnostics, not interchangeable with the full score.
Store them under distinct metric filenames and label the protocol.
`summary.final_score`, family scores and subset accuracies are fractions in JSON;
the printed report and Markdown tables use percentages. The score weights all
four subsets equally, rather than pooling all problems. Preserve `n` and
`correct` counts; recompute the means from them to catch transcription errors.
For model-based data selection, set evaluation `--data-flops` to the declared sum:
its default zero does not discover C_data from training manifests.

Report control-to-variant changes in percentage points, compute and runtime.
Inspect paired problem-level wins/losses and error types. Small changes on 91–200
problems per subset may reflect noise. Wilson intervals per subset or a paired
bootstrap stratified by subset can quantify evaluation-sample uncertainty;
that does not estimate training-run variability. For a bootstrap, pair predictions
by problem ID, resample within each subset, recompute equal subset means, and
record seed/resample count. Keep all training repeats and don't pick only the
highest-scoring one. A single run supports a tentative observation, not a strong
claim of general improvement.

## Archive, export and review

```bash
python -m scripts.experiments verify /shared/team/llm-experiments/ATTEMPT_ID
python -m scripts.experiments export /shared/team/llm-experiments/ATTEMPT_ID \
  --uri file:///shared/team/llm-experiments/ATTEMPT_ID
```

Verify after copying to the backup location as well. `verify` checks indexed
bytes; it does not evaluate model quality or identify extra unindexed files.
The artifact-index hash in `archive.json`, committed to Git, anchors the archive;
do not regenerate an index to hide a mismatch. The index excludes itself to
avoid a recursive hash. Review is pending even when every command exits zero.

Export refuses an existing record directory. Finish `review.md` using the checklist
in `AGENTS.md`, update `index.md` and the owner's summary, then commit. Record
archive access verification and an independent reviewer. Use these review states:
`awaiting review`, `verified`, `invalid`, `inconclusive`; preserve execution state
(`executed`, `failed`, `interrupted`) separately. Failed and negative results are
valuable evidence, not records to remove. Amend analysis transparently with dated
notes; never rewrite raw provenance or old measured numbers silently.

During execution, `run.json` is atomically replaced and `events.jsonl` is flushed
and fsynced. Each stage has merged stdout/stderr, command, timestamps and exit code.
Exceptions/SIGTERM/SIGINT stop the pipeline, terminate its process group, mark the
attempt, and hash the surviving artifacts. Hashing large processed datasets and
optimizer states costs disk I/O; reserve job time after training for this step.
SIGKILL/node loss cannot run finalizers. After confirming the scheduler job and
child processes have stopped, seal surviving evidence:

```bash
python -m scripts.experiments recover /shared/team/llm-experiments/ATTEMPT_ID \
  --reason 'Scheduler node failure; confirmed job stopped; last complete step 500'
```

Recovery marks an unsealed run interrupted; it does not restart training or recover
lost bytes. Files saved directly to persistent storage survive more failures than
node-local scratch. No logger can guarantee zero loss if the only disk disappears.
Use cluster checkpointing, persistent outputs and verified backups. Resume as a
new attempt importing the stopped checkpoint, and document RNG/dataloader resume
limitations. Pretraining supports `--resume-from-step`; SFT has no equivalent
exact-resume switch. Continuing SFT from `--source=sft` is a new stage with its own
schedule, not automatically an exact continuation. Keep old records and account
for repeated work. Never label a lost job successful because a checkpoint exists.

## Combining findings and submitting

Promote separately supported changes into an `integration` recipe. Improvements
need not add: changing pretraining changes the distribution SFT sees. Compare the
combined pipeline to the common control and useful single-change ablations at
matched FLOPs. More compute and a better method are distinct claims.

Once selected, write `runs/experiment.sh` with all explicit commands and ancestor
builds from scratch, honor `NPROC`, package the exact chosen step, fill data-card
notes, and evaluate the packaged submission with the official defaults. Do not
package the generic logging wrapper as if it were the final recipe. Check
`make_submission` warnings and run a full fresh-directory rebuild before tagging.
The handout also asks for total exploration compute in the report; retain enough
job and stage evidence to report it honestly.

## Checking the logging code

```bash
python -m unittest discover -s tests -p 'test_experiments.py' -v
python -m scripts.experiments plan --recipe configs/experiments/team_baseline_v1.json \
  --id example-plan-only --output /tmp/llm-experiments --nproc 1
```

These checks don't train a model. No team performance numbers should be recorded
until an actual training/evaluation attempt produces evidence.
