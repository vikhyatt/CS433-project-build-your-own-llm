# Repository instructions for people and coding agents

Latest authorization, 2026-12-15 (report revision): recover the four confirmation
arms that failed before training and add exactly two saved-finish120 ablations.
Read `configs/studies/20261215-submission-confirmation-v2.json`. Never edit the
v1 recipes or failed a01 records. Four v2 recipes fix only single-file tree-hash
descriptors; a02 uses identical weight bytes and scientific flags. Two additional
children load the already-trained canonical F1 short/general finishing120 models,
evaluate them, then run fixed native20M math/0 code RL. No new PT or SFT updates
in those two children. This compares finishing duration and schedule progress,
not data quality alone. All six must pass real-input `check-inputs`, expanded
plans, fresh provided/RL smoke and native FLOP gates. Preserve online W&B,
cs-433/l40s/academic, immutable clones, sealed exports and the selected RL438
package. No other sweep or release of held contract jobs. Failures are evidence;
pending jobs are not results. Report title/prose may change but retain AI-use
disclosure and all uncertainty and comparison limitations.

Report collaboration, 2026-12-15: private report-only GitHub repository
`https://github.com/vikhyatt/cs433-llm-report`, branch `main`, is prepared for
Overleaf import; the live project URL has not been supplied and service-side
synchronization has not been verified. Read
`experiments/report/OVERLEAF.md` and `overleaf_project.json` in that directory.
Before editing the report, fetch/pull that repository and merge coauthor edits
into `experiments/report/`; never overwrite with an older local snapshot or
force-push. Preserve the initial source-hash manifest as the shared merge base.
Evidence, generated numeric tables/figures and training code remain here.

Latest authorization, 2026-12-15: improve the submission and run bounded
mechanistic confirmation. Read `configs/studies/20261215-submission-confirmation-v1.json`
and `experiments/studies/submission_confirmation_20261215.md`. Exactly four
children: canonical-split short/general finishing60 plus native20M math RL on
the saved F1r SFT768 parent, and native10M math RL from each existing F1 matched
finishing60 checkpoint. Fresh provided/RL smoke gates all four. Preserve exact
catalog bytes, native packing/rewards/optimizer/evaluation, immutable checkouts,
online W&B, cs-433/l40s/academic and sealed compact exports. No pretraining sweep
or release of held contract jobs. Selected RL438 package stays fixed; these are
mechanistic ablations, not automatic candidate promotion. Both SFT parents share
pretraining. Freeze final endpoints; report all outcomes and replication limits.

Latest authorization,2026-12-12: F1 reproduction +SFT1109 +native20M math RL,
and one scaled lineage near95%B. Read
`configs/studies/20261212-f1-sft-rl-v1.json` and
`experiments/studies/f1_sft_rl_20261212.md`. The user confirmed ~79.3%PT/15%SFT/
0.7%RL, NOT2-3%RL. Original colleague F1 files are unreadable; the user explicitly
chose a faithful random-init F1 rebuild5176, including its historical code<=3-pass
exception. This exception applies only to that ancestor. Its final model+meta+
optimizer feed fresh controlSFT1109, then an independent native20M-math/0-code RL
child. It is a new F1 realization, so historical768 comparisons are not pure
same-parent duration contrasts. Scaled PT5863 uses web20% of PT rows, existing
safe two-pass absolute code quota, remaining unique FineMath; calc targets half
of math, capped before repetition with residual transferred to rest by the frozen
capacity-only rule. Native packing/model/optimizer/rewards/evaluation unchanged.
No tail-packing intervention. Both SFT1109 runs keep exact six-source control
bytes/mixture, LR0.8, optimizer loading and native schedule rule. Fresh provided
and RL smoke, exact packing/source-capacity gates, immutable clones, online W&B,
cs-433/l40s/academic, sealed destination checks and compact export remain required.
Preselect finalSFT1109/final RL token endpoint; no intermediate score promotion.
Two PT parents may run in parallel; each RL waits for its own full SFT evaluation.
No additional sweep or automatic scientific verification/reference promotion.

Revision4 recovery: prepa03 false-failed global coverage by counting inactive
filtered aliases. Active six-source pool1417378; full profile1716675 is not the
training population. Use v4/a04. Preserve100-row buffer/copy limits. Persist
observed counts before validation; rerun unique-first1479 and math85739. Passed
capacity/native-packing proof reuse requires exact original input descriptors,
reader/renderer/packer hashes, capacity/quota ASTs and source provenance; retain
original bytes/source hashes. No scientific flags change.

Revision3 recovery: prepa02 failed before all stages because a file import
renamed allocation.json. Preserve basename under audit/prior_code/allocation.json.
Use configs/studies/20261209-budget95-v3.json, fresh a03 attempts and source smoke.
Validate input layout before allocating/copying; never weaken tree hashes. Real
recorder-copy and full generated-recipe matrix checks precede the full smoke;
that smoke imports the exact capacity proof too. Scientific settings unchanged.

Revision2 recovery: smokea01 failed only its added diagnostic checkpoint save
(eval_every disabled val_bpb); native provided smoke/FLOPs passed. Preserve old
evidence and canceled descendants. All new attempts use a02 and fresh full smoke.
No scientific flags change; diagnostic smoke now evaluates loss before saving.

Latest user authorization,2026-12-09: FIVE95%-budget candidates, not an unbounded
sweep. Read configs/studies/20261209-budget95-v4.json and
experiments/studies/budget95_allocation_20261209.md. Each final lineage has7024
global512x1024 updates,94.992863%B: PT/SFT6256/768,5915/1109,5545/1479 twice,
and6285/739. The1479-step pair shares one exact random-init PT5545 parent and
differs only in SFT ordering. Native-repetition arm explicitly permits max2 copies
per large-source row/max4 GSM-MBPP copies. Unique-first arm stable-orders the SAME
finite mixture by physical-row occurrence before native packing; up to100 rows
may defer consumption across the native buffer boundary. No text/mask/tokenizer
or protected edits. Native control LR0.8, batches/context/optimizer/schedule rules
and full638 default evaluation remain fixed. CodeParrot has same safe two-pass
absolute quota; FineWeb/FineMath stay first-pass only. Math85 keeps web14%B;
others web20% of PT tokens, residual math. Fresh provided smoke plus wrapper GPU
smoke, capacity and exact current native packing gates all candidates. New
user hardware override permits H100/multiGPU investigation, but live h100 denies
academic and current packed loader explicitly requires world1; this cohort uses
cs-433/l40s/academic1GPU. Do not change native distributed packing to force a
speedup or change dependency environments. Online W&B, immutable clones and all
sealed archive/export/review rules apply. Four parents plus five final candidates;
shared-parent preparation/evaluation gates are not extra candidate arms. Keep
unrelated contract jobs held. No claim that95% compute guarantees40% accuracy.

Latest user authorization,2026-12-08: exactly two random-init PT experiments at
approximately70%/75%B followed by unchanged controlSFT768. FineWeb is14%B in
both; CodeParrot has one identical maximal safe near-two-pass quota resolved from
native packing before outcomes; residual PT is unique FineMath. Read
configs/studies/20261208-codecap-two-pass-v1.json and
experiments/studies/codecap_two_pass_20261208.md. Native max_source_epochs2 with
EMPTY repeat_sources enforces code cap; separately prove web/math first-pass
capacity and require final epoch1, code epoch2. Fresh full smoke/capacity/current
observer SFT packing gates all policy updates. PTsteps5176/5545; finalSFT768,
LR0.8/optimizer loading and full638 evaluation unchanged. No source pool caps,
new tokenizer/native/protected edits or RL. Do not release held contract jobs.
Use immutable clones,pinned environment,cs-433/l40s/academic,online W&B and normal
sealed evidence/export/review protocol. Only recipe JSON commits after preparation
may follow smoke; executable hashes must match. These two arms are authorized
without any unrelated training sweep or automatic reference promotion.

Clarification/correction,2026-12-07: the three next steps are (1) reasoning
calculator diagnostic, (2) FULL training-only Python-contract audit including
source-provided tests where available, and (3) one selection experiment designed
from those findings. The original static contract-prep job5229947 is incomplete
for (2); its predefined85%-token selector does not establish (3). Do not release
selection job5229952 until full audit review and a new frozen rule/proof. After initial DNS failures, Kuma access recovered and job5229952 was confirmed
PENDING/JobHeldUser with RunTime00:00:00. The hold is applied.
Read experiments/studies/python_contract_audit_correction_20261207.md. The new
read-only audit recipe is configs/experiments/20261207-vagrawal-python-contract-02-audit.json;
no policy training, selection or generated targets. Preserve original v1 files,
job evidence and all other authorized immutable jobs. No retrospective claim
that a prematurely executed v1 selection was audit-driven.

Latest user authorization,2026-12-07: execute the bounded reasoning/calculator
diagnostic, training-only Python-contract audit plus one gated within-Magicoder
selection SFT arm, and exactly three random-initialized pretraining mixtures.
Read configs/studies/20261207-reasoning-contract-mixtures-v1.json and
configs/studies/20261207-python-contract-v1.json plus the linked study plan.
The user clarified FineWeb20-30% means share of PRETRAINING tokens. Pretraining
remains5176 updates/~70%B, followed by unchanged coverage-first controlSFT768
(~10.39%B, init_lr_frac0.8, inherited optimizer). The three integer PT mixtures
are web/math/code21/20/29,21/39/10,14/32/24 (sum70). No new RL.
Contract audit is no longer deferred for this study. Whole original training
conversations only; audit enrichment/capacity and exact native packing gates
precede its single policy arm. Reference remains fixed. Fresh provided smoke
gates all work; use pinned environment, immutable clones, cs-433/l40s/academic,
online W&B, final768 and full638 official evaluation. Generated input-hash-only
recipe commits after preparation are allowed, provided every executable hash
matches the successful smoke/preparation; no running checkout may change.


Latest user authorization,2026-12-05: run exactly one SFT768 arm from the original
40/20/10 pretraining base5176 model+optimizer, changing only `init_lr_frac`0.8→0.4.
Read `configs/studies/20261205-sft-half-lr-calculator-v1.json` and
`experiments/studies/sft_half_lr_calculator_20261205.md`. Keep all control data,
mixture, native packing, architecture, batches, context, other LR/schedule flags,
optimizer loading and official evaluation unchanged. Preselect final768. Fresh
same-commit provided smoke and exact current-observer packing gate precede policy
updates; check saved optimizer initial LRs are exactly half the control's.
In parallel, a bounded read-only calculator-span audit may inspect the existing
base/control checkpoints and genuine GSM spans with exact native token/mask
alignment. Do not modify targets, add loss weights or submit a calculator-data
intervention. Python-contract auditing is deferred. This authorization supersedes
older proposal-only restrictions solely for this one SFT arm and its gates/audit.
Use cs-433/l40s/academic, pinned existing environment, immutable checkouts and
online W&B; preserve failed attempts and leave scientific review pending.

Latest analysis authorization: diagnose both completed50M RL runs, plot their
complete logs and evaluate hybrid step500 with the original official settings.
Read `configs/studies/20261205-rl-collapse-v1.json`. A bounded read-only GPU
job may probe saved checkpoints and replay exact SFT exposure/math sampling.
No new policy training or protected-file changes. Original final results stay
unchanged; intermediate scores are retrospective diagnostics, not promotions.

Latest authorization,2026-12-05: launch exactly four native RL candidates from
coverage-first control768, independent restarts: math10 (10M/0), hybrid10 (5M/5M),
math50 (50M/0), hybrid50 (25M/25M), budgets math/code sampled tokens. Read
`configs/studies/20261205-native-rl-v1.json`. This supersedes the earlier
analysis-only restriction solely for these four arms and their shared diagnostic
smoke. Fixed native RL problems/rewards/sampling/optimizer/LR remain unchanged.
Use cs-433/l40s/academic, immutable checkouts, online W&B and full638 evaluation.
Final token-budget checkpoint is preselected; no data selection by prior exposure.

Earlier authorization,2026-12-05: conduct a hypothesis-driven research diagnostic
study of the existing models and saved evidence. Read
`configs/studies/20261205-research-diagnostics-v1.json` and
`experiments/analysis/20261205-research-diagnostics/plan.md`. Bounded read-only
GPU jobs may replay original evaluation/raw generation, inspect existing
checkpoints and likelihood, and sample the fixed native RL problems/rewards.
No new policy training, optimizer steps, architecture/data/solver changes, or
reuse of diagnostic generations as SFT data. Original final selections and
working_reference_v2 remain fixed. Diagnostic intermediate scores are not
retrospective replacements for published final candidate results. Protect all
README/handout files; use cs-433/l40s/academic and immutable job checkouts.

Study completion: all three diagnostic studies executed; initial likelihood
admission failure and successful retry retained. Read
`experiments/analysis/20261205-research-diagnostics/report.md` before proposing
more training. Working reference remains32.154762%; no new candidate promotion.
Targeted tool/API studies remain proposals. Native RL batch authorization is
recorded above. Independent scientific review remains pending.

## Start here

For teammate onboarding and reuse of the current SFT control, read
`experiments/HANDOFF.md` and `configs/sft/control_coverage768_v1.json`. The latter
is a recorder-stage template, not a standalone training config. Render parent
identity with `scripts.render_sft_control`; still declare inputs, actual cumulative
budget, smoke/packing gates and full evaluation in each new experiment recipe.

Read `experiments/SUMMARY.md` for the reconciled cross-study results and
`experiments/controls/working_reference_v2.json` for the current operational
comparison reference. Earlier chronological progress notes may be superseded by
completed records. This reference is awaiting independent scientific review;
it is not a replacement for the original measured baseline. The completed selection arms and research diagnostics do not authorize a new
policy-training sweep; the four native RL arms below are authorized; other SFT interventions remain proposals.

Read `README.md`, `experiments/README.md`, the relevant owner's file in
`experiments/people/`, and the control run's `experiments/records/<id>/review.md`
before designing or executing an experiment. The project PDF takes precedence over
the README. Do not treat example scores, budget estimates, or an agent's narrative
as measurements. Check `experiments/baseline.md` for the current measured-baseline status.

The goal is a reproducible, controlled study by three collaborators: data,
pretraining, and SFT. Refer to `experiments/baseline.md` for ownership boundaries.
Changes that cross boundaries are integration experiments and must say so.

## Rules that must remain true

- All policy weights originate from random initialization in this project.
  Reusing a team checkpoint is allowed only with its complete recorded lineage.
- Use catalog sources through the standard data pipeline, in their allowed stages.
  Do not train on validation problems, generate training text, change source text
  in filters, use external pretrained policy weights, or distill a teacher.
- Tokenizer training is fixed: unmodified `fineweb` with four shards, default
  `python -m scripts.tok_train`. Smoke tokenizers are never submission candidates.
- Muon/AdamW only. RL is off for controlled track experiments. Any later RL study
  uses the fixed implementation and declares math/code tokens and parent step.
- Never edit the protected files listed in README §7 and the handout §7:
  `scripts/{evaluate,prepare_data,tok_train,chat_rl}.py`, `solvers/default.py`,
  `nanochat/{compute,inference,engine,execution,datapipe,tokenizer,optim,rl}.py`,
  `nanochat/rl_exclude.json`, `tasks/eval_suite.py`, `data/val/`, and the six
  catalog task adapters (`gsm8k`, `mbpp`, `tinygsm`, `metamath`, `magicoder`,
  `smoltalk`). Add wrappers around these files when instrumentation is needed.
- Preserve the cumulative checkpoint compute ledger. Target <= `3e18` FLOPs;
  the official 5% tolerance is for measurement noise, not planned extra training.
  Declare model-based data-selection cost separately as `data_flops`.

## Before an experiment

**Coverage-first scaling (user requirement, 2026-12-03):** increasing training
compute must increase coverage of the full eligible catalog before increasing
row repetitions. Do not retain a `max_docs` cap and silently increase epoch
multipliers. First build uncapped permitted sources with the standard pipeline;
record raw/filtered/deduplicated/decontaminated/train/held-out counts. Full means
the project catalog adapter's allowed subset, never validation/test training.
Audit unique rows actually packed into training, not just downloaded pool size,
mixture length, global epoch or reader prefetch. Before launching a correction,
explicitly resolve whether the no-repeat boundary is global across sources or
per source: global exhaustion can change realized mixture shares. Record unique
coverage, repeated presentations and first-repeat position per source and global
totals, alongside tokens/supervised targets and compute. Stop if the declared
coverage policy fails. Preserve all old controls, recipes and negative results;
label earlier capped-pool scaling as exposure/repetition, not unique-data scaling.
The user clarified that small sources may repeat a little and larger sources may
gain proportion to improve coverage. The first correction uses at most two copies
of GSM8K/MBPP and one copy of each of TinyGSM/MetaMathQA/Magicoder/SmolTalk, with
the unchanged native shuffle/packer. Do not promise the old source proportions.
If an uncapped finite pool cannot support a horizon, stop before policy updates;
any later repetition after full eligible coverage needs a declared, audited plan.

1. Inspect the working tree and existing records. Preserve other collaborators'
   edits; use a branch/worktree per experiment. Do not reset, clean, rebase others'
   work, or change a running job's checkout. Search existing successes and failures
   before repeating work.
2. Assign a unique ID, owner, track, hypothesis, exact control run, changed
   variables, expected effect, and selection rule. Copy the reference recipe to a
   new file in `configs/experiments/`; never edit an old run's recipe or a frozen
   baseline. Copy changed data/mixture/plan configs too. Document source-code
   changes by commit and explain why they are within the track.
3. Diff against the control, including inherited settings. Explain every changed
   argument and source file. Keep evaluation settings identical. Architecture
   changes can affect SFT despite identical CLI flags: disclose this explicitly.
4. Recompute the plan for actual architecture, steps, sequence lengths, batches,
   and all ancestors. The budget wrapper validates the declared estimate; it
   **does not prove the plan matches the training commands**. Check this yourself.
   Record estimated GPU hours and cumulative exploration usage as well. Do not
   launch expensive jobs merely to validate logging infrastructure. Respect any
   compute limit and training authorization already provided by the user.
5. Run relevant checks. For pipeline/model/training changes, run the provided
   smoke script in a separate smoke directory and record its outcome. Then check
   FLOPs for the actual architecture. A smoke run is not a quality result. Do not
   install/switch dependencies in an environment used by a running job.
6. Set up the pinned environment (`uv sync --frozen --extra gpu` on GPU machines),
   then commit source and configs. Run `scripts.experiments plan` and inspect all
   expanded commands before `run`. The recorder refuses a dirty working tree.

## During execution

- Use the recorder documented in `experiments/README.md`, with a unique attempt
  ID, fresh output directory, and durable team-visible storage. Run it once outside
  torchrun; it launches distributed stages itself. Never share a writable
  `NANOCHAT_BASE_DIR` between attempts. Do not use unrecorded environment switches.
- Do not edit source, configs, tokenizer, data, or checkpoints while a run uses
  them. The recorder detects end-of-run checkout drift but does not lock files.
- Log failures and cancellations. Never overwrite/rerun an attempt ID or delete
  failed evidence to make the experiment look successful. OOM batch changes,
  resumes, and restarts are new attempts with explicit differences and ancestry.
- Capture W&B if useful, but local logs, JSON metrics, hashes, and archives remain
  authoritative. Do not log tokens, credentials, `.env`, or the entire environment.
  Inspect logs before sharing because external libraries may print sensitive URLs.
- Watch NaNs, loss, per-source epochs, actual tokens/steps, throughput, and budget.
  Stop invalid jobs; keep the evidence. Do not silently substitute data or change
  the hypothesis after looking at validation scores.

## After every attempt, including failures

1. Verify the artifact index; copy to durable storage if execution used scratch,
   then verify the **destination**. Export the compact record to Git. An export
   records the URI supplied; it does not upload files or verify remote availability.
2. Fill `review.md` from actual JSON, checkpoint metadata and logs. Name the exact
   selected checkpoint step and SHA256. Check data manifest fingerprints against
   every ancestor's ledger and tokenizer hashes against the control. Check actual
   model config, resolved batches/LRs, optimizer loading, world size, precision,
   and attention backend. `user_config` alone may contain unresolved inheritance.
3. Full comparisons use the original official solver, all 638 validation problems,
   math+code, one evaluation GPU, batch size 256, and saved per-problem outputs.
   Label partial/changed-setting scores as diagnostics. Do not change prompts,
   decoding, test execution, scoring, or validation suite contents.
4. Read the actual result format: `summary.final_score`, `summary.families` and
   `summary.subsets[*].accuracy` are fractions. Multiply by 100 once for reporting.
   Preserve all four counts/accuracies and stage budget terms. An exit code of zero
   does not guarantee a full evaluation, a valid budget, or matching data lineage.
5. Record observations separately from interpretations. No fabricated results,
   guessed missing metrics, cherry-picked runs, or claims of bitwise GPU replay.
   Mark missing evidence as unknown. Small changes are inconclusive without
   uncertainty analysis; repeated evaluation of one checkpoint is not a training
   replicate. The starter code has no configurable training seed; see the guide.
6. Update the owner's Markdown summary, shared index, and `experiments/SUMMARY.md`
   with links, including negative results and failed/recovered attempts. The
   shared summary must retain all completed candidate designs, all four subset
   counts, stage/total budget, exact control and comparison limitations. Count
   diagnostic rescoring once per candidate; never erase old-protocol scores.
   Use the frozen operational reference for prospective one-factor comparisons;
   preserve exact parent model/metadata/optimizer and unchanged source identities.
   Changing reference requires a new versioned card and explanation, never edits
   to the old reference. Have another collaborator or independently checking agent
   review the evidence before marking a result `verified`. Do not create an agent
   reviewer unless delegation is authorized. If no reviewer is available, leave
   `awaiting review`; never invent a sign-off. This is a verification gate, not a
   requirement to interrupt the user for permission on routine work.

## Completion and final submission

Explain changes, verification performed, measured outcomes, and limitations. If
training or smoke checks were not run, say so. `executed` means commands finished;
`verified` requires the scientific review above. Never report infrastructure tests
as evidence that training quality improved.

For a chosen final design, create `runs/experiment.sh` that accepts `NPROC` and
rebuilds all ancestors from scratch using only committed files, then packages the
explicit selected step. Exploration checkpoint imports are not a from-scratch
submission runner. Fill every data-card `how_used` and `notes`, investigate all
packaging warnings, evaluate the packaged submission with defaults, and rebuild on
a fresh base directory before tagging the submission. Keep the full lineage,
processed data, tokenizer, checkpoint/optimizer shards, raw input snapshots or
recoverable versions, and evidence archives until grading is complete.

## Kuma: Vikhyat's data experiments

- SSH: `vagrawal@kuma.hpc.epfl.ch`. Code/environment/logs and durable archives:
  `/home/vagrawal/cs433-llm`; active data/checkpoints/caches:
  `/scratch/vagrawal/cs433-llm`. Read `experiments/kuma.md` before submitting.
  The user migrated away from the shared `/work/cs-433` quota after a failed
  preparation attempt. Do not write new runs to the old work path.
- Every sbatch request uses **`--account=cs-433 --partition=l40s --qos=academic`**.
  The correct Slurm option is `--account`. The live account's minimum-GPU policy
  requires one GPU even for a preparation-only job. Do not use H100 or another
  partition. Use Slurm for all model/data compute, not a login node.
- W&B online logging is mandatory for **every Kuma attempt**, including debugging
  smoke runs. Keep its local telemetry and the independent raw recorder archive.
  Never print, commit, or embed API credentials in sbatch files.
- A successful end-to-end smoke test on the executable source and lockfile used
  for the pipeline is required before baseline training. A generated hash-only
  input recipe may be committed after preparation; record that commit and keep
  executable code unchanged. Keep `runs/kuma/smoke.sbatch` usable for debugging;
  failed smoke attempts stop the pipeline and retain their evidence.
- User storage override, **2026-12-01**: use scratch for bulk data, token caches,
  active checkpoints and sealed archives for this short project. Source
  `runs/kuma/paths.sh`: default `KUMA_ARCHIVE_POLICY=scratch`, archive root
  `/scratch/vagrawal/cs433-llm/archives`. Keep code, Slurm/W&B logs and compact
  evidence in home/Git. After each sealed attempt, export a compact record to
  `/home/vagrawal/cs433-llm/records` even on failures. These are metadata, not
  backup weights. Existing home archives remain intact; never delete them to
  make room without authorization. `KUMA_ARCHIVE_POLICY=home` explicitly restores
  verified home backup behavior for a new attempt, subject to available quota.
- Scratch has no configured user quota, but finite shared capacity and no backup.
  Files older than 30 days are deleted, and cleanup at 80% occupancy can delete
  newer files. Never call a scratch archive durable or use `touch` to evade
  deletion. User accepted temporary retention within the project horizon; preserve
  all generated checkpoints there. Home remains limited to 100 GiB, so reserve
  metadata space and check scratch capacity before submission. Existing historical
  archive locators/hashes remain unchanged. See `experiments/kuma.md`.
- Vikhyat (`vagrawal`) owns the data study. Pretraining architecture/optimizer and
  SFT procedure stay at baseline. The user explicitly authorized a data-scale
  study varying pretraining token exposure: label the 2520 -> 5040 step experiment
  as a duration/compute comparison, with the same corpus and LR schedule rule.
  It is not an iso-FLOP data-quality ablation. SFT ratios/schedules remain fixed.
- Baseline first; then audit full evaluation, loss trends and incorrect outputs,
  record findings and uncertainties, and design the next study from that evidence.
  Do not auto-submit an unbounded sweep or guess the baseline's results.

### Latest data-study override: more unique FineWeb, 2026-12-01

The user explicitly replaced the four-shard fixed-corpus 2x run with a larger
unique corpus. Job 5160499 was interrupted at their request, with evidence
retained; do not resume its checkpoint. New pipeline:
`20261201-vagrawal-fineweb8-01`. Build `fineweb_expanded` from eight FineWeb
sample-10BT shards through the standard pipeline; keep original `fineweb` at four
shards for fixed-tokenizer identity. Reuse the exact existing tokenizer and SFT
assets. Train from random initialization for 5040 steps on 100% expanded source,
with `--max-source-epochs=1`; stop instead of repeating if its first pass is
exhausted. Validation may still cycle. This jointly changes available corpus and
exposure versus the baseline, so do not attribute results solely to data diversity.
A new guard-enabled end-to-end smoke precedes preparation and model training;
the generated prepared-input recipe is committed between recorders only.

### Authorized parallel mixture study, 2026-12-01

Read `experiments/studies/parallel_mixtures_2026-12-01.md` and the immutable
`configs/allocations/20261201-{webmath,webmathcode}-v1.json` before touching these
jobs. User authorized two additional random-initialized models, not a sweep.
Both use original FineWeb four shards and FineMath 32 shards; code variant uses
all ten catalog CodeParrot shards. Use packed-row compute shares, never interpret
these weights as dataset percentages. FineWeb/FineMath must remain first-pass
only; only CodeParrot may repeat after exhausting its full catalog pool. Keep
baseline SFT and fixed tokenizer. The code variant has ~70% pretraining plus
~1.15% SFT, explicitly ~71.15% total. Run the source-allocation audit before SFT.
Use independent checkouts per model and shared smoke/preparation gates. Reuse the
pinned environment without syncing it while any job is running. Never change the
active FineWeb-only checkout. Export failures and keep independent review pending.

### User-authorized SFT scaling study, 2026-12-01

The user explicitly authorizes Vikhyat (`vagrawal`) to run a separate SFT study
from the fixed Web+Math+Code pretraining checkpoint at step5176. This overrides
SFT-fixed restrictions **only for this study**; it does not redefine the data
track. Read `experiments/studies/sft_scaling_2026-12-01.md`. Two new SFT lineages
use384/768 updates (~5.19%/~10.39% B, total~75.19%/~80.39%). The old85-step SFT
is not an ancestor. Use all six catalog sources with one shared, profiled mixture;
never interpret epoch weights as compute shares. Standard pipeline builds new
subsets, CPU data replay verifies source attribution/horizons before training,
and a fresh full provided smoke at the exact executable commit gates preparation.
Keep parent weights/optimizer/tokenizer, model/training code, baseline optimizer
settings, schedule ratios and official evaluation unchanged. Changing the
normalized LR horizon is intrinsic to duration scaling and must be disclosed.
Only the two requested model jobs are authorized, with shared smoke/preparation.
Do not add an unrequested sweep or claim a pure duration comparison against the
old four-source85-step result. Final checkpoints are preselected; independent
scientific review remains required.

User revision for SFT study: SmolTalk is20% of occupied SFT positions; the other
five sources shrink proportionally, preserving their relative task balance.
Use revision02 smoke/prep recipes, v2 model templates and fresh a02 model attempts;
revision01 jobs were superseded, not quality results.

### Authorized pretraining scale/filter study, 2026-12-01

User authorizes exactly two new data-track runs with ORIGINAL four-source85-step
SFT: `scale85` (~85% TOTAL budget: web40/math33.85/code10 plus1.15 SFT) and
`basicfilter` (matched original5176-update40/20/10 pretraining,71.15% total).
Read `experiments/studies/pretrain_scale_filter_2026-12-01.md`. Scale85 preserves
absolute web/code exposure and adds math exposure within previously demonstrated
first-pass capacity. It jointly changes horizon and mixture, not a pure scaling
ablation. Basicfilter selects original FineWeb documents by English>=0.9 and
severe repeated-line ratio; all other sources/SFT/tokenizer stay fixed. New alias
and frozen filter module only, no protected edits or text rewriting. Shared fresh
full smoke gates both; recorded filtered-source capacity admission gates filter
training. Stop on insufficient capacity/no-effect policy; do not change thresholds
or repeat silently. Do not touch active six-source SFT jobs or their checkouts.
