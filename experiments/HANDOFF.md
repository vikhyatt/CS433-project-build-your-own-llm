# Vikhyat's experiment handoff: results, reproducibility and the SFT control

Prepared 8 December 2026; results updated10 December2026. Owner: Vikhyat (`vagrawal`), primarily data experiments;
separately authorized SFT/optimization/RL studies are labeled below. Start here
for onboarding. [SUMMARY.md](SUMMARY.md) and [index.md](index.md) preserve the
chronological history, failed attempts and recovery details.

Shareable branch: `handoff/sft-control-and-results-20261208`.

```bash
git clone --branch handoff/sft-control-and-results-20261208 \
  https://github.com/vikhyatt/CS433-project-build-your-own-llm.git
cd CS433-project-build-your-own-llm
```

## The files to share first

| Purpose | Repository path |
|---|---|
| **Reusable current SFT control stage** | **[`configs/sft/control_coverage768_v1.json`](../configs/sft/control_coverage768_v1.json)** |
| Render that stage for your pretrained parent, without training | [`scripts/render_sft_control.py`](../scripts/render_sft_control.py) |
| Exact hash-pinned recipe of the executed 32.154762% control | [`experiments/records/20261203-vagrawal-coverage768-01-sft-a01/recipe.json`](records/20261203-vagrawal-coverage768-01-sft-a01/recipe.json) |
| Frozen reference: effective settings, tokenizer/data/parent hashes, scores | [`experiments/controls/working_reference_v2.json`](controls/working_reference_v2.json) |
| Exact original pretraining parent recipe | [`experiments/records/20261201-vagrawal-webmathcode-01-data-a02/recipe.json`](records/20261201-vagrawal-webmathcode-01-data-a02/recipe.json) |
| Original control's full cumulative budget plan | [`configs/plans/20261201-sftscale-768.json`](../configs/plans/20261201-sftscale-768.json) |
| Catalog preparation config for uncapped SFT sources | [`configs/data/20261203-sft-full-catalog-v1.json`](../configs/data/20261203-sft-full-catalog-v1.json) |
| Full source/packing/coverage evidence | [`20261203-vagrawal-coverage-01-prep-a01`](records/20261203-vagrawal-coverage-01-prep-a01/) |
| Native rules, experiment protocol and cluster workflow | [`README.md`](../README.md), [`AGENTS.md`](../AGENTS.md), [`experiments/README.md`](README.md), [`experiments/kuma.md`](kuma.md) |

**Which control?** Use coverage-first SFT 768,32.154762%, LR fraction0.8. The old
capped-pool768 recipe (25.95%), original85-step SFT, half-LR 0.4 variant and a trained
SFT checkpoint are different things. The current operational reference is fixed;
it is awaiting independent scientific review. As of10 December, highest observed overall score is35.585099% in the95%-budget
balanced80/15 recipe; see the [completed five-run study](analysis/20261210-budget95-results.md).
This is not an automatically promoted reference. This handoff does not authorize a new training sweep.

## What the current SFT control actually does

Start from a **pretrained base checkpoint and its optimizer**, not from the final
SFT 768 weights. For exact control replay the base is
`20261201-vagrawal-webmathcode-01-data-a02`, step5176: FineWeb/FineMath/CodeParrot
40/20/10 percentage points of total budget B, normalized pretraining shares4:2:1.
Weights originate from project random initialization.

| Setting | Frozen control |
|---|---|
| Source / parent optimizer | `base`; explicit parent step; `load_optimizer=1` |
| SFT horizon / selected model |768 updates; preselect final768 |
| Context / global batch / device microbatch |1024 /512 sequences /32 sequences |
| Execution |1GPU, bf16, SDPA; native Muon/AdamW |
| Embedding / unembedding / matrix LR flags |0.3 /0.008 /0.02 |
| Initial LR fraction |0.8 |
| Warmup / warmdown / final LR fractions |0.0 /0.5 /0.0 |
| Loss evaluation |every200 updates,5242880 tokens |
| Native task validation |`val_every=0`, `val_max_problems=400`, `data/val`; diagnostic |
| Saving |every25 updates, plus final768 |
| Primary evaluation |all638 original problems,1GPU,batch256, official default solver |
| Official generation |one greedy answer, max512 new tokens,temperature0,top_k50 |
| Final score |equal mean of four subset accuracies, not pooled correct/638 |

The original parent is d12,width768,6 heads/6KV,context1024,vocab32768,windowL.
Control counts: arithmetic28/200, GSM49/147, Python-math134/200, MBPP13/91.
C_PT=2.100013061124391e18; C_SFT=3.115939008778076e17; C_RL=0; total
2.4116069620021985e18 FLOPs=80.386899%B (`B=3e18`), C_data=0. This cost is for
this parent architecture, not a universal SFT cost for other models.

### SFT data, actual shares and coverage

Native mixture:

```text
gsm8k_full:2,mbpp_full:2,tinygsm_full:1,metamathqa_full:1,magicoder_full:1,smoltalk_full:1
```

Numbers here are finite source-epoch weights, NOT percentages. Full means the
catalog's permitted subset after normal deduplication/decontamination/heldouts,
never forbidden test data. At768 only a prefix of the native shuffled finite
mixture is consumed. Large sources do not repeat; small GSM/MBPP may occur twice.

| Source | Eligible train rows | Unique rows actually packed | Presentations | Occupied position share |
|---|---:|---:|---:|---:|
| GSM8K |7100|6351|9643|0.434285%|
| MBPP |446|398|600|0.024384%|
| TinyGSM |679132|465922|465922|28.655692%|
| MetaMathQA |233209|159963|159963|9.194204%|
| Magicoder |37784|26116|26116|4.513135%|
| SmolTalk |459707|315525|315525|57.178300%|

These are original-control native CPU replay counts, excluding reader prefetch;
actual runtime mixture/steps/fingerprints are reconciled with checkpoint metadata.
They are physical row identities, not semantic deduplication. Small-source copies
can interleave before full source exhaustion. Packed compute positions402653184,
supervised target positions293309990,padding8639449. Occupied shares exclude
padding; they are not supervised-only shares or source-row percentages. SmolTalk
is a dataset label, not a guarantee that all its content is general chat.
The preparation config also defines complete-conversation aliases; those aliases
are NOT used by this control. Never substitute a capped pool or selected alias.

## Using this SFT control with a new pretraining experiment

The new JSON is a **recorder stage fragment**, not a complete run recipe and not
a native `scripts.chat_sft --config` file. It parameterizes only the parent tag
and step. `{run_id}` stays a recorder placeholder for a fresh output identity.

```bash
# From this repository, using an existing Python interpreter. This only writes JSON.
python -m scripts.render_sft_control \
  --parent-tag my-pretrained-model --parent-step 5176 \
  --output /tmp/my-sft-stage.json
```

For your actual chosen checkpoint use its real tag/step, e.g.5545 instead of5176.
The renderer refuses to overwrite an existing file. It does NOT load weights,
train a model, build inputs, validate your budget, or replace smoke/admission.

1. Create a fresh branch/design/attempt and record owner, hypothesis, exact control
   and changed variables. Read the repository rules first. For a pretraining-only
   experiment, keep this stage/data/evaluation fixed. For an SFT-only experiment,
   keep the original parent model+metadata+optimizer bytes fixed.
2. Copy the full executed control recipe to a NEW file in `configs/experiments/`.
   Keep its data/tokenizer imports, official evaluation and explicit SFT flags.
   Set owner/control/hypothesis/changes/selection rule accurately. Insert the
   rendered JSON as its `sft` stage; it is a stage object, not an extra nested recipe.
3. **Replace the parent inputs too.** Remove the three original base model/meta/
   optimizer imports and import your own selected base files with producer IDs,
   archive locators and correct recorder tree hashes. Merely changing `model_tag`
   does not import a new model. Include every optimizer shard; retain1GPU when
   loading the one-rank control optimizer. Keep `load_optimizer=1`; optimizer reset
   is a separate intervention, not a compatibility workaround.
4. If pretraining and SFT share one new pipeline, keep your native pretraining stage
   and remove original parent imports instead; render SFT with parent tag
   `{run_id}` by substituting that recorder placeholder in the rendered stage's
   model-tag argument. Point to the preselected final PT step. This keeps complete
   random-init lineage and avoids importing another candidate's SFT weights.
5. Create a NEW budget plan for the actual parent/model and complete cumulative
   lineage, including its earlier training. Update both budget stages and the
   actual-architecture FLOP check. Do not reuse the d12 plan or its80.39% figure
   after changing architecture, context, batch, training horizon or ancestors.
6. Add experiment-specific input/lineage and fresh native packing/coverage gates.
   Verify all six source fingerprints/tokenizer identities against the reference,
   sufficient unique capacity, full positive-supervision batches and unchanged
   official settings. Reuse the helpers in `sft_scale_study.audit_packing` and
   `sft_followup_study.validate_transfer_proof` where applicable. Inspect expanded
   recorder commands before launching.
7. Fresh provided smoke on the executable source/lock used by the candidate;
   actual-architecture FLOP check; source/config commit; immutable job checkout;
   fresh output directory; mandatory online W&B. Preserve failure/retry evidence.
8. After completion verify archive/checkpoint hashes, actual optimizer loading and
   resolved LRs/batches/backend, cumulative ledger, all638 outputs and all four
   subset counts. Export compact records and update the shared/owner summaries.
   Leave independent scientific review pending until an actual reviewer checks it.

A new parent must support at least1024 context positions to use this exact SFT
context. A shorter-context parent requires an explicitly different SFT procedure.
Changing architecture can change effective muP-scaled LRs, parameter groups and
optimizer state even with the same SFT flags. This is the same **SFT procedure**,
not identical resolved optimizer tensors; disclose those consequences. The existing
Vikhyat data-study admission wrappers deliberately enforce the original d12 parent
geometry or named studies. Do not blindly reuse those hardcoded wrappers for a
new architecture or disable their checks to force a run; write the appropriate
admission for the authorized design.

### Economical exact-control replay

Use the executed control recipe with its original parent/data/tokenizer imports.
Copy it to a new name; change only owner/metadata/output attempt identity; retain
all scientific settings and the full ancestor budget. Native training/evaluation
source identities can be checked with:

```bash
python -c 'from scripts.sft_followup_study import assert_native_sources; assert_native_sources()'
python -m scripts.experiments plan \
  --recipe configs/experiments/YOUR_NEW_REPLAY.json \
  --id YOUR_NEW_UNIQUE_ATTEMPT --output /scratch/YOUR_USER/cs433-llm/attempts --nproc 1
```

The example path/ID strings must be replaced. Run applicable smoke and current
packing gates before policy updates. Full `plan` expansion does not prove that
your budget matches commands or that external inputs exist. The original recipe's
input hashes are authoritative; changed storage locators need a new declared
recipe with unchanged content hashes. See [checkpoint imports](README.md#reusing-the-same-pretraining-checkpoint-for-sft).

A new GPU replay is not guaranteed to produce bitwise-identical weights. Match
source, lock/environment, data/tokenizer, optimizer lineage, resolved settings,
training compute and evaluation; distinguish statistical reproduction from exact
artifact integrity. Historical source commits may be absent from the published
Git graph. Exact producing trees are also sealed as each archive's `source.tar`
with `source_hashes.json` and the original commit recorded in `run.json`. Do not
substitute current code for an old historical design without checking those
hashes and declaring differences. This branch contains the current control's
unchanged native training/evaluation implementation plus newer recorder/docs.

### Rebuilding from scratch versus reusing weights

Checkpoint imports are economical exploration, not a from-scratch submission
runner. To rebuild control lineage: restore the exact raw/cache snapshots or
recoverable source versions, run the standard data pipeline using the linked
pretraining and SFT preparation recipes, train the fixed unmodified FineWeb 4
full tokenizer with default `python -m scripts.tok_train` (no smoke tokenizer),
verify tokenization/data fingerprints, run the original random-init PT5176 recipe,
then apply this SFT 768 procedure. Replace archived imports only with the newly
verified equivalent artifacts, retain all ledgers and rerun official evaluation.
The original PT recipe contains its historical85-step SFT as a later stage: for
the32.15% lineage take its base5176 model/optimizer, not those85-step SFT weights.

Rebuilding fresh downloaded catalogs can yield different bytes; hashes, versions
and preserved snapshots matter. The project does not yet provide a validated
single-command from-scratch final submission runner for this complete lineage.
Before grading, a chosen design still needs a committed `runs/experiment.sh`,
full lineage rebuild, packaging/data cards and packaged-default evaluation per
README. Do not claim that the exploration recipes already satisfy that gate.

## Kuma assets and independent teammate output locations

Git contains configs/metrics/manifests/checkpoint metadata, not weight binaries,
processed corpora or raw generation logs. Original reusable assets:

```text
# Original base parent; take ALL THREE files, not just model weights:
/scratch/vagrawal/cs433-llm/archives/20261201-vagrawal-webmathcode-01-data-a02/base/base_checkpoints/20261201-vagrawal-webmathcode-01-data-a02/
  model_005176.pt
  meta_005176.json
  optim_005176_rank0.pt

# Exact processed SFT source folders and fixed tokenizer:
/scratch/vagrawal/cs433-llm/archives/20261203-vagrawal-coverage-01-prep-a01/base/data/sft/
/scratch/vagrawal/cs433-llm/archives/20261203-vagrawal-coverage-01-prep-a01/base/tokenizer/

# Final control SFT weights for inference/diagnostics, not the SFT starting point:
/scratch/vagrawal/cs433-llm/archives/20261203-vagrawal-coverage768-01-sft-a01/base/chatsft_checkpoints/20261203-vagrawal-coverage768-01-sft-a01/
```

The recorded control recipe pins every required import's origin and tree hash;
[reference card](controls/working_reference_v2.json) includes raw model hashes,
source manifests and tokenizer identity. File SHA256 and recorder tree hash are
different conventions, even for one file. Use `scripts.experiments hash` for recipe
input hashes; do not paste a raw weight SHA into that field.

Every teammate must verify their own read access to all required files and
ancestor evidence. Vikhyat's access is not proof of yours. Sharing GitHub links
does not grant cluster permissions. Scratch has accepted temporary retention,
finite shared capacity, no backup and cleanup rules; preserve evidence and
verify availability before reuse. Never use `touch` to evade cleanup.

Use your OWN writable home/scratch roots. `runs/kuma/paths.sh` defaults to Vikhyat;
its sbatch files also have Vikhyat log paths. Override both for a teammate:

```bash
export KUMA_HOME_ROOT="$HOME/cs433-llm"
export KUMA_RUN_ROOT="/scratch/$USER/cs433-llm"
export KUMA_ARCHIVE_POLICY=scratch
# Set UV_PROJECT_ENVIRONMENT to your existing compatible environment first.
# Only reuse Vikhyat's pinned environment if permissions allow; never modify it.
source runs/kuma/paths.sh
mkdir -p "$KUMA_HOME_ROOT/slurm"
# Refresh YOUR frontend quota publisher before submitting jobs:
"$UV_PROJECT_ENVIRONMENT/bin/python" -m scripts.kuma_storage start-publisher \
  --home-root "$KUMA_HOME_ROOT"
```

For a new isolated environment use the committed `uv.lock` and `uv sync --frozen
--extra gpu`; do not install/sync an environment while another job uses it.
Each person supplies their own W&B authentication; do not copy credentials.
When ready, after smoke/prep/plan/commit gates, submit from your immutable clone:

```bash
# Template only: replace the recipe and new attempt ID; retain1GPU/NPROC1.
sbatch --account=cs-433 --partition=l40s --qos=academic \
  --output="$KUMA_HOME_ROOT/slurm/%x-%j.out" \
  --error="$KUMA_HOME_ROOT/slurm/%x-%j.err" \
  --export=ALL,NPROC=1,RECIPE=configs/experiments/YOUR_RECIPE.json,ATTEMPT_ID=YOUR_NEW_ATTEMPT \
  runs/kuma/train.sbatch
```

Submit the provided smoke similarly using `runs/kuma/smoke.sbatch`, with a fresh
`ATTEMPT_ID` and committed `SMOKE_RECIPE`; gate training with successful smoke and
preparation dependencies. All model/data compute belongs in Slurm, not a login
node. Keep `cs-433/l40s/academic`, online W&B, fresh per-attempt base directories,
sealed scratch archives and compact home/Git exports. The current packed source
allocation loader requires one process; do not assume arbitrary distributed replay.

## Completed experiment results

There are 33 completed candidate designs below, not 33 independent training
replications. Each label links its exact executed recorder recipe, and `score`
links official aggregate JSON. Those recipes name control, changes, stage arguments,
parent/data/tokenizer inputs and referenced configs/plans. The adjoining run.json,
source_hashes.json, archive.json and review.md complete the evidence map. A source
recipe may have been generated in an immutable job clone; its full JSON is still
preserved in the record and producing source archive.

A/G/P/M mean arithmetic/GSM8K/Python-math/MBPP; cells are correct counts with
fixed denominators in the header. Overall averages four accuracies. P/S/R/T are
PT/SFT/RL/total FLOPs as percentages of B, per candidate lineage, not additive
exploration usage. All 33 local final-result hashes and aggregate counts were
rechecked for this handoff; historical remote archives were not all freshly
rehash-verified. Independent scientific review remains pending. Original failed
attempts/cancellations stay in [index.md](index.md); diagnostic checkpoint rescoring
is not counted as another training design or used to replace preselected finals.

### Original pretraining +85-step SFT

| Candidate: recipe / result | A/200 | G/147 | P/200 | M/91 | Overall % | P/S/R/T %B |
|---|---:|---:|---:|---:|---:|---|
| [FineWeb 4 baseline](records/20261130-vagrawal-baseline-04-baseline-a01/recipe.json) / [score](records/20261130-vagrawal-baseline-04-baseline-a01/metrics/final.json) | 6 | 2 | 39 | 0 | 5.9651 | 34.08/1.15/0.00/35.23 |
| [FineWeb8, larger corpus/exposure](records/20261201-vagrawal-fineweb8-01-data-a01/recipe.json) / [score](records/20261201-vagrawal-fineweb8-01-data-a01/metrics/final.json) | 2 | 11 | 50 | 0 | 8.3707 | 68.16/1.15/0.00/69.31 |
| [FineWeb +FineMath](records/20261201-vagrawal-webmath-01-data-a02/recipe.json) / [score](records/20261201-vagrawal-webmath-01-data-a02/metrics/final.json) | 11 | 15 | 72 | 1 | 13.2007 | 68.16/1.15/0.00/69.31 |
| [Web/math/code40/20/10%B](records/20261201-vagrawal-webmathcode-01-data-a02/recipe.json) / [score](records/20261201-vagrawal-webmathcode-01-data-a02/metrics/final.json) | 6 | 13 | 80 | 4 | 14.0598 | 70.00/1.15/0.00/71.15 |
| [More math,~85%B total](records/20261201-vagrawal-scale85-01-data-a01/recipe.json) / [score](records/20261201-vagrawal-scale85-01-data-a01/metrics/final.json) | 12 | 9 | 81 | 5 | 14.5292 | 83.85/1.15/0.00/85.00 |
| [Basic FineWeb filtering](records/20261201-vagrawal-basicfilter-01-data-a01/recipe.json) / [score](records/20261201-vagrawal-basicfilter-01-data-a01/metrics/final.json) | 21 | 14 | 68 | 6 | 15.1543 | 70.00/1.15/0.00/71.15 |
| [Code-heavy30/20/20%B](records/20261202-vagrawal-codefocus-01-data-a01/recipe.json) / [score](records/20261202-vagrawal-codefocus-01-data-a01/metrics/final.json) | 13 | 7 | 62 | 4 | 11.6644 | 70.00/1.15/0.00/71.15 |

### Historical capped-pool SFT

| Candidate: recipe / result | A/200 | G/147 | P/200 | M/91 | Overall % | P/S/R/T %B |
|---|---:|---:|---:|---:|---:|---|
| [Old balanced384](records/20261201-vagrawal-sftscale-384-sft-a02/recipe.json) / [score](records/20261201-vagrawal-sftscale-384-sft-a02/metrics/final.json) | 15 | 41 | 107 | 3 | 23.0470 | 70.00/5.19/0.00/75.19 |
| [Old balanced768](records/20261201-vagrawal-sftscale-768-sft-a02/recipe.json) / [score](records/20261201-vagrawal-sftscale-768-sft-a02/metrics/final.json) | 23 | 40 | 117 | 6 | 25.9511 | 70.00/10.39/0.00/80.39 |
| [Python-focused384](records/20261202-vagrawal-python-384-sft-a01/recipe.json) / [score](records/20261202-vagrawal-python-384-sft-a01/metrics/final.json) | 15 | 30 | 115 | 2 | 21.9015 | 70.00/5.19/0.00/75.19 |
| [Python-focused768](records/20261202-vagrawal-python-768-sft-a01/recipe.json) / [score](records/20261202-vagrawal-python-768-sft-a01/metrics/final.json) | 21 | 39 | 115 | 7 | 25.5557 | 70.00/10.39/0.00/80.39 |
| [Code-heavy parent +old768](records/20261202-vagrawal-codeparent-01-sft-a03/recipe.json) / [score](records/20261202-vagrawal-codeparent-01-sft-a03/metrics/final.json) | 14 | 38 | 122 | 9 | 25.9351 | 70.00/10.39/0.00/80.39 |
| [75% parent +old1109](records/20261202-vagrawal-scale90-01-integration-a03/recipe.json) / [score](records/20261202-vagrawal-scale90-01-integration-a03/metrics/final.json) | 25 | 44 | 106 | 6 | 25.5063 | 74.99/15.00/0.00/89.99 |
| [Whole-fit chat768, evaluation recovery](records/20261203-vagrawal-chatcomplete-eval-01-sft-a01/recipe.json) / [score](records/20261203-vagrawal-chatcomplete-eval-01-sft-a01/metrics/final.json) | 18 | 40 | 118 | 4 | 24.9016 | 70.00/10.39/0.00/80.39 |
| [Whole-fit Magicoder768, fresh retry](records/20261202-vagrawal-codecomplete-01-sft-a05/recipe.json) / [score](records/20261202-vagrawal-codecomplete-01-sft-a05/metrics/final.json) | 18 | 43 | 115 | 4 | 25.0368 | 70.00/10.39/0.00/80.39 |

### Coverage-first SFT

| Candidate: recipe / result | A/200 | G/147 | P/200 | M/91 | Overall % | P/S/R/T %B |
|---|---:|---:|---:|---:|---:|---|
| [Coverage384](records/20261203-vagrawal-coverage384-01-sft-a01/recipe.json) / [score](records/20261203-vagrawal-coverage384-01-sft-a01/metrics/final.json) | 21 | 34 | 116 | 9 | 25.3798 | 70.00/5.19/0.00/75.19 |
| [Coverage768: operational control](records/20261203-vagrawal-coverage768-01-sft-a01/recipe.json) / [score](records/20261203-vagrawal-coverage768-01-sft-a01/metrics/final.json) | 28 | 49 | 134 | 13 | 32.1548 | 70.00/10.39/0.00/80.39 |
| [75% parent +coverage1109](records/20261203-vagrawal-coverage90-01-sft-a01/recipe.json) / [score](records/20261203-vagrawal-coverage90-01-sft-a01/metrics/final.json) | 32 | 48 | 135 | 9 | 31.5108 | 74.99/15.00/0.00/89.99 |
| [70% parent +coverage1109](records/20261203-vagrawal-sftlong-01-sft-a01/recipe.json) / [score](records/20261203-vagrawal-sftlong-01-sft-a01/metrics/final.json) | 33 | 50 | 137 | 9 | 32.2259 | 70.00/15.00/0.00/85.00 |
| [More MetaMath/Magicoder768](records/20261203-vagrawal-sftmetacode-01-sft-a01/recipe.json) / [score](records/20261203-vagrawal-sftmetacode-01-sft-a01/metrics/final.json) | 27 | 50 | 130 | 11 | 31.1504 | 70.00/10.39/0.00/80.39 |
| [More TinyGSM768](records/20261203-vagrawal-sfttiny-01-sft-a01/recipe.json) / [score](records/20261203-vagrawal-sfttiny-01-sft-a01/metrics/final.json) | 23 | 41 | 136 | 7 | 28.7709 | 70.00/10.39/0.00/80.39 |
| [Code-heavy parent +coverage768](records/20261203-vagrawal-coverage-codeparent-01-sft-a02/recipe.json) / [score](records/20261203-vagrawal-coverage-codeparent-01-sft-a02/metrics/final.json) | 22 | 42 | 138 | 11 | 30.1648 | 70.00/10.39/0.00/80.39 |
| [Complete Magicoder768](records/20261204-vagrawal-complete-01-sft-a01/recipe.json) / [score](records/20261204-vagrawal-complete-01-sft-a01/metrics/final.json) | 33 | 48 | 137 | 11 | 32.4352 | 70.00/10.39/0.00/80.39 |
| [AST-diverse Magicoder768](records/20261204-vagrawal-diverse-01-sft-a01/recipe.json) / [score](records/20261204-vagrawal-diverse-01-sft-a01/metrics/final.json) | 27 | 46 | 129 | 13 | 30.8946 | 70.00/10.39/0.00/80.39 |
| [Moderate-complexity Magicoder768](records/20261204-vagrawal-moderate-01-sft-a01/recipe.json) / [score](records/20261204-vagrawal-moderate-01-sft-a01/metrics/final.json) | 33 | 41 | 135 | 7 | 29.8959 | 70.00/10.39/0.00/80.39 |

### Optimization /fixed native RL

| Candidate: recipe / result | A/200 | G/147 | P/200 | M/91 | Overall % | P/S/R/T %B |
|---|---:|---:|---:|---:|---:|---|
| [SFT 768 half LR0.4](records/20261205-vagrawal-half-lr-01-sft-a01/recipe.json) / [score](records/20261205-vagrawal-half-lr-01-sft-a01/metrics/final.json) | 25 | 44 | 119 | 12 | 28.7797 | 70.00/10.39/0.00/80.39 |
| [Math RL10M](records/20261205-vagrawal-rl-math10-01-integration-a01/recipe.json) / [score](records/20261205-vagrawal-rl-math10-01-integration-a01/metrics/final.json) | 19 | 54 | 137 | 11 | 31.7057 | 70.00/10.39/0.35/80.74 |
| [Hybrid RL5M+5M](records/20261205-vagrawal-rl-hybrid10-01-integration-a01/recipe.json) / [score](records/20261205-vagrawal-rl-hybrid10-01-integration-a01/metrics/final.json) | 25 | 55 | 127 | 14 | 32.1999 | 70.00/10.39/0.36/80.74 |
| [Math RL50M](records/20261205-vagrawal-rl-math50-01-integration-a01/recipe.json) / [score](records/20261205-vagrawal-rl-math50-01-integration-a01/metrics/final.json) | 2 | 30 | 0 | 0 | 5.3520 | 70.00/10.39/1.72/82.11 |
| [Hybrid RL25M+25M](records/20261205-vagrawal-rl-hybrid50-01-integration-a01/recipe.json) / [score](records/20261205-vagrawal-rl-hybrid50-01-integration-a01/metrics/final.json) | 16 | 49 | 134 | 2 | 27.6328 | 70.00/10.39/1.76/82.15 |

### New PT mixtures +same controlSFT 768

| Candidate: recipe / result | A/200 | G/147 | P/200 | M/91 | Overall % | P/S/R/T %B |
|---|---:|---:|---:|---:|---:|---|
| [More code30/28.57/41.43% PT tokens](records/20261207-vagrawal-more_code-01-data-a01/recipe.json) / [score](records/20261207-vagrawal-more_code-01-data-a01/metrics/final.json) | 25 | 48 | 143 | 11 | 32.1852 | 70.00/10.39/0.00/80.39 |
| [More math30/55.71/14.29% PT tokens](records/20261207-vagrawal-more_math-01-data-a01/recipe.json) / [score](records/20261207-vagrawal-more_math-01-data-a01/metrics/final.json) | 30 | 53 | 145 | 9 | 33.3611 | 70.00/10.39/0.00/80.39 |
| [Combined20/45.71/34.29% PT tokens](records/20261207-vagrawal-both-01-data-a01/recipe.json) / [score](records/20261207-vagrawal-both-01-data-a01/metrics/final.json) | 43 | 44 | 143 | 11 | 33.7550 | 70.00/10.39/0.00/80.39 |

## What we have learned

1. **Coverage-first SFT is the strongest observed procedural improvement.**
   Old capped76825.95% → coverage76832.15% at the same parent/update horizon.
   Coverage, source proportions, repetition and supervised-token density changed
   together; it is not a pure unique-row ablation. Keep this stronger recipe as
   the shared SFT control when experimenting with another model component.
2. **Scaling exposure alone has not established another improvement near control.**
   Coverage1109 on the same parent scored32.23%, with MBPP13→9. The75%-parent plus
   coverage1109 cell scored31.51%. This does not prove a model-capacity ceiling,
   saturated likelihood or an optimal PT:SFT compute ratio; duration also changes
   normalized LR progress. Do not infer that all remaining compute is useless.
3. **More code modeling is not automatically better Python problem solving.**
   The30/20/20%B parent plus coverage768 scored30.16%; recent more-code 32.19% is
   effectively flat overall, and none of the latest three PT mixtures beat the
   control's13/91 MBPP. Python-math and general MBPP competence are distinct.
4. **More math is promising, not established as a universal improvement.**
   Latest math-heavy 33.36% and combined 33.75% exceed32.15% point estimates, but all
   overall paired95% difference intervals include zero. Combined gains mainly on
   arithmetic43 vs28 and Python-math143 vs134, while GSM44 vs49 and MBPP11 vs13
   regress. Best combined-control interval[-1.84,+5.08]pp excludes training
   variability and adaptive/multiple comparisons. Reference stays unchanged.
5. **Data selection needs evidence beyond syntax diversity.** Complete Magicoder
  32.44% is a small uncertain gain; AST-diverse30.89%, moderate29.90%, more
   MetaMath/Magicoder31.15% and more TinyGSM28.77% did not establish improvements.
   AST templates were often singleton and are weak proxies for semantic diversity.
6. **Keep the0.8 SFT LR control.** The isolated half-LR 0.4 experiment scored28.78%,
   all10 effective initial optimizer LRs verified exactly halved. Same parent,
   packing/horizon/source bytes and all other flags; no improvement established.
7. **Fixed native RL did not deliver a reliable gain.**10M math31.71%, hybrid10M
  32.20%; math 50M: 5.35%, hybrid 50M: 27.63%. Diagnostics found visible-test shortcuts
   in code and math policy deterioration. These are findings about these native
   recipes/rewards, not proof that RL generally cannot help. Retrospective hybrid
   step 500: 30.82% is diagnostic and does not replace the preselected final score.
8. **Reasoning and contracts remain concrete diagnostic directions.** On140
   preselected internal GSM questions, constructing expression tokens is harder
   than copying an expression into a calculator call. Supplied reference prefixes
   reduced accuracy and increased tool calls. Inspected failures show omitted
   quantities, unit/state confusion and unnecessary operations despite working
   observed calculator calls. This cohort is not official accuracy. All446 MBPP
   training references pass finite source tests;3633/37784 Magicoder conversations
   truncate inside assistant supervision. Static signature mismatches are flags,
   not automatically bad labels; Magicoder semantic correctness is still largely
   unknown. Neither audit proves that a specific filter will improve performance.
9. **Comparisons require protocol separation.** Keep old capped-pool results,
   failure/recovery records, all four subset counts, final selections and compute
   lineage. No training replicates establish small apparent gains. Re-evaluating
   one checkpoint is not another training trial. An exit0 and W&B curve are not
   sufficient evidence of scientific correctness or quality improvement.

Detailed analyses:
[coverage/repetition study](analysis/20261203-pretraining-repetition-and-sft-plan.json),
[research diagnostics](analysis/20261205-research-diagnostics/report.md),
[RL collapse](analysis/20261205-rl-collapse/report.md),
[half-LR comparison](analysis/20261205-half-lr-result.json),
[latest mixtures and audits](analysis/20261208-mixture-results.md).

## Live training-curve comparison

[Initial2250 curves](analysis/20261208-codecap-losses.md) and
[late4750 comparison](analysis/20261208-codecap-losses-late.md)
compare all main PT mixtures through native step2250. Current70/current75 track
the earlier combined training curve and their own validation BPB keeps improving.
The validation mixture changes with each PT recipe; these raw curves are not a
common-data quality ranking. Training CE is a last-microbatch EMA in nats/token;
validation is bits/byte. No new official candidate score or reference promotion.

## Active and deliberately held work

Latest scheduler recovery: smoke5233393 completed. Preparation5233394 passed all
scientific stages and verified archive/export, but its wrapper failed during
supplemental W&B artifact upload (SDK service busy/timeout). Initial model Slurm
submissions5233395/5233396 cancelled before execution. Verified no model attempt
outputs existed; same reserved first-execution IDs and frozen source/configs
resubmitted as5233633/5233634, both RUNNING initialization at this check. No model
score yet. [Recovery evidence](launches/20261208-codecap-scheduler-recovery.json).

| New design | PT | Fixed source allocation | SFT | Approx total%B | Config/recipe |
|---|---|---|---|---:|---|
| Code cap70 |5176 updates/~70%B|FineWeb14.0000%B /FineMath34.3890%B /CodeParrot21.6114%B (capacity-resolved)|control768|80.3869|[frozen study](../configs/studies/20261208-codecap-two-pass-v1.json), [plan](../configs/plans/20261208-codecap70.json)|
| Code cap75 |5545 updates/~75%B|FineWeb14.0000%B /FineMath39.3794%B /CodeParrot21.6114%B (capacity-resolved)|control768|85.3773|[frozen study](../configs/studies/20261208-codecap-two-pass-v1.json), [plan](../configs/plans/20261208-codecap75.json)|

[Smoke recipe](../configs/experiments/20261208-vagrawal-codecap-01-smoke.json),
[capacity/packing preparation](../configs/experiments/20261208-vagrawal-codecap-01-prep.json),
[launch receipt](launches/20261208-vagrawal-codecap-01.json),
[SBATCH driver](../runs/kuma/codecap.sbatch).

The capacity stage resolved the allocations above; they are planned source
compute, not measured model performance. Exact code/math row quotas are frozen
from native capacity replay before model training; generated hash-pinned model recipes live in each immutable job clone
and are exported afterward. Native epoch cap2 with no unlimited-repeat exception;
web/math first-pass proof; conservative buffering/prefetch reserve. Do not claim
every raw document token is consumed. See the linked study for exact gates.

Earlier contract-selection5229952 and partial-preparation5229947 remain deliberately
held before training. Complete read-only contract audit5230058 and reasoning
5229948 executed. A replacement selection rule needs training-only source evidence,
usable pool/capacity and fresh packing admission; the premature85% static selector
is not automatically justified by the audit.

## Config map for further investigation

| Study/component | Main frozen config or preparation/evidence |
|---|---|
| Original PT source build |[executed preparation](records/20261201-vagrawal-mixprep-01-prep-a02/recipe.json), [math/code source specs](../configs/data/20261201-math-code-v1.json)|
| Original40/20/10 PT mixture |[mixture](../configs/mixtures/20261201-webmathcode-v1.json), [allocation](../configs/allocations/20261201-webmathcode-v1.json), [full executed recipe](records/20261201-vagrawal-webmathcode-01-data-a02/recipe.json)|
| Uncapped SFT preparation/packing |[executed preparation](records/20261203-vagrawal-coverage-01-prep-a01/recipe.json), [source config](../configs/data/20261203-sft-full-catalog-v1.json), [packing](records/20261203-vagrawal-coverage-01-prep-a01/metrics/coverage_allocation.json)|
| Coverage-first follow-ups |[study config](../configs/studies/20261203-sft-followup-v1.json)|
| Whole-target/AST selection |[study](../configs/studies/20261204-sft-selection-v1.json), [selection source specs](../configs/data/20261204-sft-selection-v1.json)|
| Half LR +calculator spans |[study](../configs/studies/20261205-sft-half-lr-calculator-v1.json), [executed recipe](records/20261205-vagrawal-half-lr-01-sft-a01/recipe.json)|
| Native RL cohort |[study](../configs/studies/20261205-native-rl-v1.json); each executed recipe is linked in the results table|
| Latest three PT mixtures |[study](../configs/studies/20261207-reasoning-contract-mixtures-v1.json); [more code](../configs/mixtures/20261207-more_code.json), [more math](../configs/mixtures/20261207-more_math.json), [combined](../configs/mixtures/20261207-both.json)|
| Full contract audit |[audit recipe](../configs/experiments/20261207-vagrawal-python-contract-02-audit.json), [correction/limitations](studies/python_contract_audit_correction_20261207.md)|
| Code-capped new studies |[study](../configs/studies/20261208-codecap-two-pass-v1.json), [design/gates](studies/codecap_two_pass_20261208.md)|

Each executed recipe in the results table is the authoritative expansion of that
design, including any generated hash-only inputs. Do not use an older `*-template`
file as proof of what actually ran. W&B supplements the local recorder; archived
metrics/outputs, hashes and reviews remain authoritative. All candidates remain
subject to independent scientific review; no invented sign-offs.


## 10 December update:95%-budget study

Current results branch: `experiments/budget95-allocation-20261209`. The earlier
handoff branch remains the original control handoff. All five new designs
completed. Operational SFT control stays unchanged; highest observed is35.5851%
for PT79.9947%+SFT14.9982%, awaiting scientific review.

| Model | Arithmetic/200 | GSM/147 | Python-math/200 | MBPP/91 | Overall% | PT/SFT/RL/total%B |
|---|---:|---:|---:|---:|---:|---|
| Pretraining-heavy | 30 | 53 | 143 | 15 | 34.7595 | 84.61/10.39/0.00/94.99 |
| Balanced allocation | 38 | 58 | 137 | 14 | 35.5851 | 79.99/15.00/0.00/94.99 |
| Math-heavy85/10 | 39 | 52 | 138 | 8 | 33.1663 | 85.00/9.99/0.00/94.99 |
| SFT native repetition | 32 | 54 | 150 | 8 | 34.1315 | 74.99/20.00/0.00/94.99 |
| SFT unique-first | 29 | 48 | 154 | 11 | 34.0602 | 74.99/20.00/0.00/94.99 |

[Detailed results, uncertainty, exact recipes and runtime branches](analysis/20261210-budget95-results.md). No candidate reaches40%.
