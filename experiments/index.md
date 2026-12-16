# Shared experiment index

**16 December report integration complete:** All six confirmation children now appear in the report:107 full endpoints, seven vector figures, all11 pointwise paired intervals and calculator-use analysis. The pre-RL selection advantage repeats on both saved SFT parents;20M post-RL selection and10M-versus20M dose contrasts remain uncertain. Short finishing120 drops5.07 points before RL. Main text stays four pages; full PDF14 pages, zero compile warnings. Selected51.401949% checkpoint unchanged. [Analysis](final_handoff/ablation_analysis_20261216.json), [report source](report/main.tex).

**16 December completed ablations:** All six jobs5343905–10 completed successfully. Final short/general scores: second SFT parent49.5662/46.2769%;10M mathRL51.0561/47.3961%;finishing120+20M RL49.3205/48.3466%. Full638/default settings, subset numerators and budget ledgers pass;108 locally indexed compact files and6 archive anchors match. [Complete counts, budgets and checkpoint hashes](final_handoff/ablation_status_20261216.json). Full paired analysis, report integration and independent review remain pending. Selected51.401949% package unchanged.

**16 December report audit:** All97 full endpoints pass stricter numerator, aggregation, decoding and ledger checks;64 evidence sources are hashed. New score decomposition shows arithmetic contributes more than the entire gain for F1/F1r, with six fewer GSM8K successes for F1r versus directRL. Clarified regex and training-repeat limitations. Nine regression checks pass; two published paired intervals exactly reproduced. No new candidate result;5343905–10 still pending QOSGrpGRES. [Progress](final_handoff/PLAN.md).

**16 December submission follow-up:** The original four a01 children failed before their first stage because raw file hashes were supplied instead of recorder tree hashes; evidence is retained. Corrected inputs passed against15 real sources and fresh smoke5343904 passed all six stages. Six bounded children5343905–10 are pending QOSGrpGRES, with zero runtime: second-SFT-parent confirmation,10M native math-RL dose, and saved finishing120 versus60. No new quality result or selected-checkpoint change. The report now includes matched-source likelihood diagnostics and three trace-checked failure illustrations. [Study](studies/submission_confirmation_20261215.md), [plan](final_handoff/PLAN.md).

15 December: Four bounded submission-mechanism ablations queued behind fresh smoke5342141: F1r matched short/general5342142/43 and F1 native10M math-RL dose5342144/45. No results yet; selected RL438 package unchanged. [Study](studies/submission_confirmation_20261215.md).

**15 December submission status:** All three final jobs completed. Matched short/general score48.9368%/47.0065% afterRL, with a larger SFT-stage difference. The packaged51.4019% checkpoint is independently confirmed. [Current plan](final_handoff/PLAN.md), [matched analysis](final_handoff/matched_gsm_results.json).

**Submission preparation, 14 December:** [Plan and progress](final_handoff/PLAN.md) and [submission handoff](final_handoff/README.md). Jobs 5332328–5332330 cover the fresh package replay and matched GSM8K finishing comparison. Initial smoke 5331793 failed the unavailable quota query before recorder staging; retries verified actual home metadata space. [Receipts](final_handoff/kuma_launch.json).

**13 December PT25 independent audit:** [report](analysis/20261213-pt25-audit/report.md). Colleague short finals51.4019%/50.9818% at81.19%B. Read-only job5312886 completed; both638-problem canonical replays match every answer/correctness label. No policy training/reference promotion. Full submission reconstruction pending; internal split and stricter team-protocol qualifications documented.


**12 December F1 study submitted:** [launch receipt](launches/20261212-vagrawal-f1-01.json), [design](studies/f1_sft_rl_20261212.md). Source `b2c51f6c20886927ca6c4f88cea9010bf6b39af6`; seven independent checkouts. Smoke5284085 PENDING/Priority; prep5284086 and all descendants PENDING/Dependency at the checked snapshot. RebuildPT5284087 -> SFT1109 5284089 -> mathRL20M 5284090; parallel scaledPT+SFT5284088 -> mathRL20M5284091. All cs-433/l40s/academic1GPU, online W&B.35 local checks and19 pinned-environment Kuma preflight checks passed. GPU smoke, capacity gates and policy execution have not yet occurred; no quality result. Scaled final target~94.99%B; faithful rebuilt F1 final~85.7%B. Independent scientific review pending.

**Code-cap scheduling recovery:** [receipt](launches/20261208-codecap-scheduler-recovery.json).
Preparation5233394 passed all scientific stages and archive/export checks, then
failed on supplemental W&B artifact-upload timeout. Initial model submissions
5233395/5233396 cancelled before execution (zero runtime/no attempt output).
After full prep/source/archive verification, first model executions resubmitted
as5233633/5233634; both RUNNING initialization. Reserved experiment IDs,
frozen parameters and sourcef4a94bf unchanged; no training work lost or rerun.
Original failed/cancelled history retained; no quality result yet.

For a clean colleague handoff, start with [HANDOFF.md](HANDOFF.md): all33 completed
candidate designs, lessons, exact recipe links, reproduction instructions and the
[reusable SFT control stage](../configs/sft/control_coverage768_v1.json).

**8 December fixed-code study submitted:** [receipt](launches/20261208-vagrawal-codecap-01.json).
Models5233395/5233396 (PT70/75%B +same controlSFT768) wait on shared prep5233394,
which waits on fresh smoke5233393 RUNNING. Both FLOP checks passed; full smoke
in progress. FineWeb14%B fixed; identical maximal safe code quota under native
two-pass cap; residual unique FineMath. Totals80.3869%/85.3773%B;40 tests pass
locally/Kuma; no results yet. Earlier contract jobs stay held.
[Study](studies/codecap_two_pass_20261208.md).

**8 December completed mixture results:** all3 COMPLETED/0:0, all9 stages/full638
and protocol gates pass. More-code32.185243%, more-math33.361133%,
combined33.754971% vs control32.154762%; all80.386899%B, same controlSFT768.
All paired conditional95% intervals include zero; no reference promotion.
No MBPP gain (11/9/11 correct vs13). No running jobs;5229947/5229952 held.
[Full results, all4 counts, source proportions, stage budgets and limitations](analysis/20261208-mixture-results.md).

| Design | PT web/math/code token shares | Overall | Δ control (pp) | Arithmetic /200 | GSM /147 | Python-math /200 | MBPP /91 |
|---|---|---:|---:|---:|---:|---:|---:|
| Frozen control768 | 57.14/28.57/14.29 | 32.154762% | +0.000000 | 28 | 49 | 134 | 13 |
| More code | 30/28.57/41.43 | 32.185243% | +0.030481 | 25 | 48 | 143 | 11 |
| More math | 30/55.71/14.29 | 33.361133% | +1.206371 | 30 | 53 | 145 | 9 |
| More math + code | 20/45.71/34.29 | 33.754971% | +1.600209 | 43 | 44 | 143 | 11 |


**8 December live check:** smoke5229945, capacity/packing5229946, reasoning5229948
and complete contract audit5230058 COMPLETED/0:0, all recorder stages pass.
All three mixture jobs now RUNNING: more-code5229949 at64/5176,
more-math5229950 at63/5176; both5229951 initializing. Partial prep5229947 and premature selection5229952 remain JobHeldUser.
No new official candidate scores. All446 MBPP references pass source tests;
3633/37784 Magicoder assistant targets truncate. Reasoning audit eligible140/373;
inside-call copying is much easier than first introduction, but supplied-prefix
generation scores are worse and require raw-trace review. No causal/promotion
claim or automatic selector. Independent review pending.
[Status snapshot](analysis/20261208-study-status.json);
[reasoning evidence](records/20261207-vagrawal-research-01-reasoning-a01/review.md);
[contract evidence](records/20261207-vagrawal-python-contract-02-audit-a01/review.md).

**Audit-first correction:** [details](studies/python_contract_audit_correction_20261207.md). Python-contract prep5229947
is partial; predefined selector5229952 requires a hold pending complete audit
and a justified frozen design. Hold CONFIRMED: PENDING/JobHeldUser, zero runtime.
Full read-only audit5230058 submitted from tested immutable commitbca9c15;
partial prep5229947 also held. Other jobs unchanged. No audit findings yet.

**7 December study submitted:** [launch receipt](launches/20261207-vagrawal-research-01.json). Smoke5229945 RUNNING;
PT prep5229946, contract prep5229947 and reasoning audit5229948 depend on smoke.
Candidates: more-code5229949, more-math5229950, both5229951, contractSFT5229952,
all awaiting successful respective prep. Three PT token-share mixtures
30/28.57/41.43,30/55.71/14.29,20/45.71/34.29 followed by unchanged controlSFT768;
contract arm changes only within-Magicoder selection at fixed occupied shares.
All estimated80.3869%B; reference unchanged; no quality results yet.
[Study plan](studies/reasoning_contract_mixtures_20261207.md).

Current cross-study view: **[all30 completed candidate designs](SUMMARY.md)**.
Use [working reference v2](controls/working_reference_v2.json) for prospective
comparisons: original40/20/10 base5176 + coverage-first SFT768,32.1548% overall.
Original baseline and all failed attempts remain below; independent scientific
review is pending. Older chronological progress notes are historical snapshots.

Latest analysis: [RL50M reward-collapse investigation](analysis/20261205-rl-collapse/report.md), including requested hybrid500 full official diagnostic. Original final selections retained.

Earlier completed follow-ups: [duration and mixture results](studies/sft_followup_2026-12-03.md#completed-results).
Coverage correction and all three follow-ups finished. The recovered old-pool
[complete-Magicoder retry](records/20261202-vagrawal-codecomplete-01-sft-a05/review.md)
scored25.0368%; it is not a full-fit test against the new32.15% control.

| Attempt / evidence | Owner | Track | Control | Execution / review | Final score (%) | C_total / B | Conclusion |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [20261130-vagrawal-baseline-04-smoke-a01](records/20261130-vagrawal-baseline-04-smoke-a01/review.md) | vagrawal | smoke | none | executed / awaiting review | diagnostic | not applicable | Pipeline infrastructure phase. |
| [20261130-vagrawal-baseline-04-baseline-a01](records/20261130-vagrawal-baseline-04-baseline-a01/analysis.md) | vagrawal | baseline | none | executed / awaiting review | 5.965 | 0.3523 | Local baseline; inspect errors before scaling. |
| [20261130-vagrawal-baseline-01-smoke-a01](records/20261130-vagrawal-baseline-01-smoke-a01/review.md) | vagrawal | smoke | none | executed / awaiting review | diagnostic only | N/A | Small end-to-end smoke passed. |
| [20261130-vagrawal-baseline-01-prep-a01](records/20261130-vagrawal-baseline-01-prep-a01/review.md) | vagrawal | baseline preparation | none | interrupted / invalid | N/A | N/A | Shared course work quota full; no model training. |
| [20261130-vagrawal-baseline-03-smoke-a01](records/20261130-vagrawal-baseline-03-smoke-a01/review.md) | vagrawal | smoke | none | executed / awaiting review | N/A | N/A | End-to-end diagnostic passed; 5m36s. |
| [20261130-vagrawal-baseline-03-prep-a01](records/20261130-vagrawal-baseline-03-prep-a01/review.md) | vagrawal | prep | none | executed / awaiting review | N/A | N/A | Baseline data and default tokenizer prepared and archived. |
| [20261130-vagrawal-baseline-03-baseline-a01](records/20261130-vagrawal-baseline-03-baseline-a01/review.md) | vagrawal | baseline | none | failed / awaiting review | N/A | N/A | Prefill FLOP validation failed before training; no score. |
| [20261130-vagrawal-baseline-04-smoke-a01](records/20261130-vagrawal-baseline-04-smoke-a01/review.md) | vagrawal | smoke | none | executed / awaiting review | diagnostic only | N/A | Corrected FLOP checks and full end-to-end smoke passed; 303 seconds. |
| [20261201-vagrawal-web2x-01-smoke-a01](records/20261201-vagrawal-web2x-01-smoke-a01/review.md) | vagrawal | smoke | none | executed / awaiting review | diagnostic only | N/A | Passed before user-directed experiment replacement. |
| [20261201-vagrawal-web2x-01-data-a01](records/20261201-vagrawal-web2x-01-data-a01/review.md) | vagrawal | data / exposure | baseline-04 | interrupted / user-cancelled | N/A | incomplete attempt | Replaced with eight-shard unique corpus; no SFT or quality evaluation. |
| [20261201-vagrawal-mixprep-01-smoke-a01](records/20261201-vagrawal-mixprep-01-smoke-a01/review.md) | vagrawal | smoke | baseline-04 geometry check | failed / retained | diagnostic only | 0.00000661 | Audit output parent missing; dependent full runs cancelled. Retry a02. |
| [20261201-vagrawal-mixprep-01-smoke-a02](records/20261201-vagrawal-mixprep-01-smoke-a02/review.md) | vagrawal | smoke | a01 fix retry | executed / diagnostic gate passed | partial diagnostic only | 0.00000661 | All 41 tests, original smoke and source-count audit passed; full models pending. |
| [20261201-vagrawal-fineweb8-01-data-a01](analysis/20261201-fineweb8/report.md) | vagrawal | data / corpus+exposure | baseline-04 | executed / awaiting review | 8.371 | 0.6931 | Observed +2.406 pp vs one local control; within README baseline examples. Downstream compute benefit inconclusive. |
| [20261201-vagrawal-mixprep-01-prep-a02](records/20261201-vagrawal-mixprep-01-prep-a02/review.md) | vagrawal | data prep | baseline-04 assets | executed / awaiting review | N/A | no model training | Shared FineMath32/CodeParrot10 data, fixed tokenizer/SFT; downstream hashes checked. |
| [20261201-vagrawal-webmath-01-data-a02](analysis/20261201-mixtures/report.md) | vagrawal | data mixture | baseline-04; FineWeb-8 comparator | executed / awaiting review | 13.201 | 0.6931 | +4.830pp vs FineWeb-8; highest observed math score. |
| [20261201-vagrawal-webmathcode-01-data-a02](analysis/20261201-mixtures/report.md) | vagrawal | data mixture | baseline-04; FineWeb-8 comparator | executed / awaiting review | 14.060 | 0.7115 | +5.689pp vs FineWeb-8; highest observed code/overall. Mixture ranking unconfirmed. |

Append one linked row per attempt, including failures. Use `unknown` for missing
metrics and `diagnostic` for partial evaluations. Keep all four subset scores,
stage FLOPs, and selected checkpoint identity in the linked review. Add measured
numbers only from archived evidence. See [workflow](README.md).

## Launch snapshot: 2026-11-30

[Kuma submission receipt](launches/20261130-vagrawal-baseline-01.json): smoke job
`5134410` queued for priority; baseline pipeline `5134411` queued with
`afterok:5134410`. Source commit: `9df2ffd`. Both use `cs-433`, `l40s`, `academic`,
one GPU. This is a submission-time snapshot, not a live status or measured result.
The 2x exposure design has not been submitted. See [Kuma runbook](kuma.md).

## Home/scratch retry incident

Smoke `5135091` failed in quota preflight; dependent baseline `5135092` was
cancelled. See [failure evidence and correction](incidents/20261130-kuma-quota-check.md).
The migration is [checksum verified](migrations/20261130-work-to-home-scratch.json).
No baseline quality score exists yet.

## Corrected retry submission: 2026-11-30

[Submission receipt](launches/20261130-vagrawal-baseline-03.json): source
`000b558`, smoke **5135945** pending priority; baseline **5135946** pending
`afterok:5135945`, as checked immediately after submission. These are queue states,
not completed training. Both request one L40S under `cs-433` / `academic`.
The 22 workflow/storage tests passed locally and in the pinned Kuma environment.
Home quota headroom was 72.84 GiB; the frontend quota publisher was started.
No full baseline metric is available. The 2x study remains unsubmitted.

## Accounting correction retry

Baseline-04 reuses baseline-03 preparation and fixes only prefill accounting in
`nanochat/gpt.py`. Its smoke recipe adds official d4/256 and d12/1024 FLOP checks
before the original end-to-end smoke. No architecture, training FLOPs, stage
arguments, data or evaluation changes. See the [runbook](kuma.md).
No quality result exists yet; the retry is not a measured improvement.

## Baseline-04 FLOP checks

[Passing check evidence](checks/20261130-prefill-accounting/review.md):
d4/256 and d12/1024 official checks both report 0.00% error for training,
prefill and decode. Source `344f001`; 24 workflow tests passed locally and on
Kuma. [Submission receipt](launches/20261130-vagrawal-baseline-04.json)
records smoke job 5139186 and dependent baseline 5139187. Full smoke and training
status must be checked separately; these checks are not a quality result.

## Baseline-04 training started

Job **5139187** on `kl001` (`cs-433` / `l40s` / `academic`) passed budget and
full-architecture FLOP checks, then logged actual pretraining steps 0–2 with
finite losses 10.397865, 10.386414, 10.365295. Initial validation bpb: 3.319500.
This is an early execution snapshot, not a completed model or downstream score.
[Receipt](launches/20261130-vagrawal-baseline-04.json) and
[W&B](https://forge.coreweave.com/wandb/zeusisgreat-indian-institute-of-technology-bombay/cs433-experiments/runs/lpze5yqn).

## Baseline analysis and next scale study, 2026-12-01

[Detailed baseline assessment](analysis/20261201-baseline04/report.md),
[loss curves](analysis/20261201-baseline04/loss_curves.png), and
[lineage audit](analysis/20261201-baseline04/lineage_audit.json).
Final 5.965%, all 638 problems, budget 35.23%; independent review pending.
The 2x design uses a fresh 5040-step random-initialized model and the same data,
tokenizer and SFT procedure (planned 69.31% of B). User authorized temporary
scratch bulk retention; home/Git retain compact evidence and logs.

## 2x exposure submission: 2026-12-01

[Launch receipt](launches/20261201-vagrawal-web2x-01.json):
source `6dd3586`, smoke **5160498** running on `kl007`; scale **5160499**
waiting on smoke success, as checked immediately after submission. Both use
one L40S, `cs-433` / `academic`. Planned training 2.079321e18 FLOPs (69.31% B),
5040 steps from random initialization; same prepared data, tokenizer, SFT and
evaluation. All 28 local and pinned-Kuma checks passed. Bulk artifacts use the
user-authorized temporary scratch policy, with home/Git compact evidence.
No scale quality result exists yet. No additional experiment is auto-submitted.

## User-directed replacement: 2026-12-01

[Fixed-corpus attempt](records/20261201-vagrawal-web2x-01-data-a01/review.md)
was interrupted at the user’s request after 1210 allocated GPU-seconds, before
SFT/evaluation. No quality result exists; evidence and the last checkpoint are
retained. The replacement expands FineWeb 4 -> 8 shards at the same 5040-step
compute target and enforces one source pass. Tokenizer bytes and SFT stay fixed.
This changes corpus size and duration jointly relative to the baseline; it is
not an isolated repetition-versus-diversity comparison.

## Expanded-unique-data submission: 2026-12-01

[Launch receipt](launches/20261201-vagrawal-fineweb8-01.json): source
`78093b6`, branch `data/fineweb8-unique`. Smoke **5160634** running on `kl002`;
eight-shard preparation/training pipeline **5160635** pending smoke success at
submission check. Both use `cs-433` / `l40s` / `academic`, one GPU. All 32 tests
passed locally and on Kuma. Planned 5040 steps / 2.642B tokens, 69.31% B;
first-pass-only guard enabled, fixed tokenizer and baseline SFT. Preparation
will measure actual unique counts and validate held-out/SFT/tokenizer identity.
No new quality result is available; old cancelled model weights are not reused.

Parallel mixtures authorized 2026-12-01: [design and execution gates](studies/parallel_mixtures_2026-12-01.md). No measured scores yet.

[Parallel-mixture launch receipt](launches/20261201-vagrawal-parallel-mixtures-01.json): smoke 5162715, shared prep 5162716, web/math 5162717, web/math/code 5162718. First smoke failed; its dependent full jobs were cancelled.

[Mixture retry 02](launches/20261201-vagrawal-parallel-mixtures-02.json): smoke 5162776 -> shared prep 5162777 -> independent web/math 5162778 and web/math/code 5162779. Fresh a02 attempts; model results pending.

[2026-12-01 scaling-law audit](analysis/20261201-scaling/report.md): parameter conventions, actual tokens/compute/batches, loss and LR curves, missing measurements and controlled SFT/data next steps. No measured capacity ceiling or locally fitted frontier.

[2026-12-01 deduplication assessment](analysis/20261201-dedup/report.md): existing exact-dedup counts, unknown residual near/partial duplication, exposure-weighted profiling protocol and same-compute experiment requirements. Analysis only; no new corpus or training.

[2026-12-01 answer forensics](analysis/20261201-answer-forensics/report.md): all 1276 original answers audited for parser/AST/difficulty properties, with curated semantic and degeneration examples. Full raw replay and all 582 original code executions reproduce without drift. Raw formatting is largely present; reasoning/contract failures dominate. Job 5166637 failed only in the SFT profiler; profile-only retry 5167029 completed. Supervision 74.31%, padding 1.334%; nominal SFT targets 78.90% chat /1.05% MBPP. No new training.

[User-authorized six-source SFT scaling](studies/sft_scaling_2026-12-01.md): shared Web+Math+Code pretraining parent,384/768 new SFT updates,75.1937%/80.3869% total budget. Same new source proportions; fresh smoke/preparation gates; no measured new quality result.

SFT revision02: user requested20% chat (up from9.75% proposal); task-source ratios preserved proportionally. Initial model/prep jobs cancelled pending; initial smoke stopped after105 allocated seconds, no new full model trained. Fresh smoke/prep/model IDs required.

[SFT revision02 launch](launches/20261201-vagrawal-sftscale-02.json): smoke5167793 pending resources; prep5167794 then models5167795/5167796 pending dependencies. Chat20%, total budget75.1937%/80.3869%. 48 checks pass; no new training/evaluation result. Superseded first smoke interrupted at user request, evidence retained.

[New pretraining scale/filter study](studies/pretrain_scale_filter_2026-12-01.md): scale85 targeted math exposure at84.9986% total, basic FineWeb selection at matched71.15%; ORIGINAL85-step SFT remains fixed. Fresh smoke and filtered-capacity gates; launch preparation, no new scores.

[Scale85/basicfilter launch](launches/20261201-vagrawal-pretrain-next-01.json): smoke 5167940 pending priority; scale85 5167942 awaits smoke; filter-prep 5167941 awaits smoke and filter model5167943 awaits prep. Two models, original85-step SFT, totals84.9986%/71.1500%;52 checks pass. No new quality result.

[Completed SFT scaling, 2026-12-02](analysis/20261202-sft-scaling/report.md): official full638 scores23.047%/25.951% at384/768 updates, versus14.060% old SFT. Same pretraining parent, budgets75.19%/80.39%. All jobs passed, hashes/lineage checked; independent review pending. Extra768vs384 gain inconclusive; held-out loss worsens late.

[Four-model diagnostics, 2026-12-02](analysis/20261202-four-model-diagnostics/report.md): saved answers/lineages/losses/difficulty and paired changes audited for original plus four new models. SFT primarily improves numeric program behavior; general contracts/3-digit/signed arithmetic remain weak. [Raw/sandbox/intermediate diagnostics completed](analysis/20261202-four-model-diagnostics/completed_diagnostics.md) as5171641: zero final replay/execution drift; 768-run aggregate rises20.36% ->25.95% despite worsening bpb, MBPP fluctuates7/1/3/6. Formatting/caps secondary. Archive destination verified, no new training, independent review pending.

[Independent code-focus study, 2026-12-02](studies/code_focus_independent_2026-12-02.md): three authorized treatments; fresh30/20/20 pretraining +original SFT85, and Python-focused SFT384/768 from original parent. Fixed source pools, matched controls, smoke/capacity/packing gates; launch preparation, no new results.

[Code-focus submission](launches/20261202-vagrawal-codefocus-01.json): source589eae8; smoke5172549, prep5172551, exactly three model experiments5172552/5172553/5172555.57 tests and all budget/command checks pass; fresh runtime gates precede training. No new performance claim.

Code-focus fresh smoke5172549 completed4m31s/exit0; both FLOP checks and full
provided pipeline passed. [Smoke evidence](records/20261202-vagrawal-codefocus-01-smoke-a01/review.md).
Preparation5172551 running; three main jobs remain gated, no new quality results.

[Completed code-focus analysis](analysis/20261202-codefocus-results/report.md),2026-12-02:
all three new models complete; no reliable mixture gain. Code-heavy base improves
heldout code bpb13.5% but not MBPP; source/target mismatch, incomplete supervision
and task regressions motivate isolated SFT quality/transfer studies at80.39%B.
Matched-total allocation framework and primary literature included. Diagnostics
5179673/5179812 completed with no training, raw/code outcomes reproduce. Independent
review pending; source/score/hash evidence and contributor summaries updated.

## Authorized SFT quality/parent/90% follow-up, 2026-12-02

[Protocol](studies/sft_quality_scale_2026-12-02.md): four distinct model experiments; shared smoke/preparation. [Revision03 receipt](launches/20261202-vagrawal-sftquality-03.json): smoke5181018 pending resources; prep5181019 and models5181020–5181023 gated. Source871fe38,70 local/pinned checks pass. [Revision02 smoke](records/20261202-vagrawal-sftquality-02-smoke-a01/review.md) interrupted by scheduler warning after885 seconds; descendants cancelled before full-model training. One-hour/five-minute-warning retry reuses raw caches. [Cancelled revision01](launches/20261202-vagrawal-sftquality-01.json) retained,35 GPU-seconds. No new performance result.

### Follow-up status, 2026-12-02 23:43 CET

[Snapshot and two-job retry receipt](launches/20261202-vagrawal-sftquality-04.json).
[Smoke](records/20261202-vagrawal-sftquality-03-smoke-a01/review.md) and
[preparation](records/20261202-vagrawal-sftquality-02-prep-a02/review.md) completed.
Code-parent SFT5181022 at482/768, scale90 pretraining5181023 logged402/5545; no
new full evaluation score. Selection jobs5181020/5181021 scheduler-cancelled
by0/Dependency; replacements5181570/5181571 pending Resources/Priority after
completed-gate checks. No hypothesis/source/config change, no new smoke needed.

### Selection queue check, 2026-12-03

[Fresh chat-only retry receipt](launches/20261203-vagrawal-sftquality-05.json):
chat5181570 scheduler-cancelled by0 after112 seconds, no batch logs or recorder.
Underlying cause remains unknown; nodekl017 not reported failed/drained. New
chat5181659/a05 pending Priority, same frozen source/config/gates. Magicoder
5181571 healthy PENDING Priority with no dependency; kept unchanged.

### Code-heavy parent +balanced SFT768 completed, 2026-12-03

[Review](records/20261202-vagrawal-codeparent-01-sft-a03/review.md),
[mechanical comparison](analysis/20261203-codeparent-result.json). Job5181022
COMPLETED1h10m37s, all stages exit0. Overall25.9351% versus matched25.9511%;
arithmetic14/200, GSM38/147, Python122/200, MBPP9/91. All638 official outputs,
selected final768/ledger/source/runtime checks pass;80.3869%B. Observed code/math
trade-off, no established overall gain. Archive181 files verified; awaiting
independent scientific review.

### Overnight completed results and temporary-space recovery, 2026-12-03

[Scale90](records/20261202-vagrawal-scale90-01-integration-a03/review.md)
completed5545+1109 steps,25.5063% overall,89.989%B; all638 full evaluation
and lineage checks pass. [Comparison audit](analysis/20261203-scale90-result.json).
No established overall improvement against25.9511% balanced control.
[Code completeness failure](records/20261202-vagrawal-codecomplete-01-sft-a04/review.md)
and [chat evaluation failure](records/20261202-vagrawal-chatcomplete-01-sft-a05/review.md)
areENOSPC creating official code-evaluator temporary files, not a fabricated0%
score. [Recovery receipt](launches/20261203-vagrawal-sftquality-06.json):
chat final768 evaluated only (5183257); code retrained faithfully for768 (5183258)
because final save was prevented, last snapshot750. Failed evidence preserved.

### Chat evaluation recovery completed, 2026-12-03

[Review](records/20261203-vagrawal-chatcomplete-eval-01-sft-a01/review.md),
[audit](analysis/20261203-chatcomplete-result.json). Job5183257 completed4m20s,
exact saved768/full638, no training:24.9016% overall, arith18/GSM40/Python118/
MBPP4. No established gain against25.9511% control. Producer failure retained.
Code-completeness retry5183258 is RUNNING SFT; its previous attempt lacked768.

## Coverage correction launch,2026-12-03

[Receipt](launches/20261203-vagrawal-coverage-01.json): smoke5185042 ->prep5185043
-> corrected SFT384/768/1109 jobs5185044/5185045/5185046. Full eligible catalog
coverage replaces capped repetition, with at most two GSM/MBPP copies. All quality
claims pending gates/execution/evidence review; original exposure records retained.

## Coverage-first completion,2026-12-03

All five jobs completed; empty queue is expected. [Status/integrity evidence](analysis/20261203-coverage-completion.json).

| Attempt | Execution / scientific review | Final score | C_total / B |
|---|---|---:|---:|
| [20261203-vagrawal-coverage-01-smoke-a01](records/20261203-vagrawal-coverage-01-smoke-a01/review.md) | executed / awaiting review | diagnostic / preparation | not a candidate |
| [20261203-vagrawal-coverage-01-prep-a01](records/20261203-vagrawal-coverage-01-prep-a01/review.md) | executed / awaiting review | diagnostic / preparation | not a candidate |
| [20261203-vagrawal-coverage384-01-sft-a01](records/20261203-vagrawal-coverage384-01-sft-a01/review.md) | executed / awaiting review | 25.3798% | 0.751937 |
| [20261203-vagrawal-coverage768-01-sft-a01](records/20261203-vagrawal-coverage768-01-sft-a01/review.md) | executed / awaiting review | 32.1548% | 0.803869 |
| [20261203-vagrawal-coverage90-01-sft-a01](records/20261203-vagrawal-coverage90-01-sft-a01/review.md) | executed / awaiting review | 31.5108% | 0.899890 |

[Pretraining repetition audit and capacity-bounded SFT next-step proposals](studies/sft_coverage_correction_2026-12-03.md#pretraining-repetition-audit-and-next-step-proposals),2026-12-03: eight completed parents checked; CodeParrot cycling in the code-heavy parent is the one exception. No new jobs submitted.

[Authorized matched-parent1109 and two768-step mixture follow-ups](studies/sft_followup_2026-12-03.md),2026-12-03. Exactly three policy experiments, separate smoke/preparation gates, source novelty and original full evaluation preserved. No follow-up results yet.

## SFT follow-up launch,2026-12-03

[Receipt](launches/20261203-vagrawal-sftfollow-01.json): fresh smoke5187076 ->
long1109 policy5187078 and mixture prep5187077 -> MetaMath/Magicoder768 policy
5187079 /TinyGSM768 policy5187080. Exactly three policy experiments; initial
queue statuses pending, all actual gates and quality outcomes to be recorded.

## SFT follow-up completion

All five jobs completed/exit0:0; no failures or relaunches. [Completion and paired evidence](analysis/20261203-sft-followup-results.json).

| Attempt | Execution / review | Final score | C_total / B |
|---|---|---:|---:|
| [20261203-vagrawal-sftfollow-01-smoke-a01](records/20261203-vagrawal-sftfollow-01-smoke-a01/review.md) | executed / awaiting independent review | diagnostic / preparation | not a candidate |
| [20261203-vagrawal-sftfollow-01-prep-a01](records/20261203-vagrawal-sftfollow-01-prep-a01/review.md) | executed / awaiting independent review | diagnostic / preparation | not a candidate |
| [20261203-vagrawal-sftlong-01-sft-a01](records/20261203-vagrawal-sftlong-01-sft-a01/review.md) | executed / awaiting independent review | 32.2259% | 0.849986 |
| [20261203-vagrawal-sftmetacode-01-sft-a01](records/20261203-vagrawal-sftmetacode-01-sft-a01/review.md) | executed / awaiting independent review | 31.1504% | 0.803869 |
| [20261203-vagrawal-sfttiny-01-sft-a01](records/20261203-vagrawal-sfttiny-01-sft-a01/review.md) | executed / awaiting independent review | 28.7709% | 0.803869 |

## Reconciled comparison dashboard,2026-12-03

[SUMMARY.md](SUMMARY.md) reconciles21 completed designs, all four subset counts,
P/SFT/total compute, old repeated versus coverage-first protocols, the fixed
working reference and isolated next-study proposals. No new training submitted.
The old complete-code a05 compact export was recovered: job5183258
COMPLETED/0:0;49 local indexed hashes and remote archive anchor match; final768
25.036826%, selected SHA recorded in its linked review. Awaiting independent review.

| Attempt / evidence | Owner | Track | Control | Execution / review | Final score (%) | C_total / B | Conclusion |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [20261202-vagrawal-codecomplete-01-sft-a05](records/20261202-vagrawal-codecomplete-01-sft-a05/review.md) | vagrawal | SFT selection, old capped pools | old balanced768-a02 | executed / awaiting review | 25.0368 | 0.803869 | Complete Magicoder did not improve point estimate vs25.9511% old control; new coverage-control comparison remains missing. |

## Authorized coverage-first transfer,2026-12-03

[Design](../configs/studies/20261203-vagrawal-coverage-codeparent-01.json) and
[receipt](launches/20261203-vagrawal-coverage-codeparent-01.json): exactly one
code-heavy30/20/20 base5176 + new coverage SFT768, compared against32.1548%
original-parent control. Smoke5188405 initially PENDING Priority; policy5188406
PENDING afterok smoke. Source0cedcff, pinned30 SFT+9 recorder checks passed,
80.3869%B. No new result or independent review. Structural/difficulty analysis
remains unlaunched pending user green light.

## Parent-transfer a01 failure

| Attempt / evidence | Owner | Track | Control | Execution / review | Final score (%) | New training | Conclusion |
|---|---|---|---|---|---|---|---|
| [20261203-vagrawal-coverage-codeparent-01-smoke-a01](records/20261203-vagrawal-coverage-codeparent-01-smoke-a01/review.md) | vagrawal | smoke | diagnostic | executed / awaiting review | diagnostic only | tiny smoke only | Job5188405 completed5m36s; all stages exit0. |
| [20261203-vagrawal-coverage-codeparent-01-sft-a01](records/20261203-vagrawal-coverage-codeparent-01-sft-a01/review.md) | vagrawal | SFT parent transfer | coverage768 | failed admission / awaiting review | unavailable | zero policy updates | Job5188406 rejected stale packing observer; faithful a02 regenerates proof. |

Faithful a02 [retry receipt](launches/20261203-vagrawal-coverage-codeparent-02.json):
smoke5188525 then SFT5188526 afterok,source610028f. New current-observer CPU
packing replay is mandatory before policy updates and must match control
exposure. Pinned31 SFT+9 recorder checks passed. Scientific settings unchanged;
no quality result yet.

## Completed parent-transfer retry

| Attempt / evidence | Owner | Track | Control | Execution / review | Final score (%) | C_total/B | Conclusion |
|---|---|---|---|---|---|---|---|
| [20261203-vagrawal-coverage-codeparent-01-smoke-a02](records/20261203-vagrawal-coverage-codeparent-01-smoke-a02/review.md) | vagrawal | smoke | diagnostic | executed / awaiting review | diagnostic only | N/A | Job5188525 completed5m21s, all stages0. |
| [20261203-vagrawal-coverage-codeparent-01-sft-a02](records/20261203-vagrawal-coverage-codeparent-01-sft-a02/review.md) | vagrawal | SFT parent transfer | coverage76832.1548% | executed / awaiting review | 30.164835 | 0.803869 | All768 updates/full638 and fresh packing proof pass; -1.9899pp vs original parent; keep existing reference. |

## Authorized selection batch submitted,2026-12-04

[Receipt](launches/20261204-vagrawal-selection-01.json) and
[design](../configs/studies/20261204-sft-selection-v1.json). Sourcea7de9c0;
40 SFT+9 recorder checks passed in the pinned environment. Smoke5190958
RUNNING; prep5190959 and model5190960/5190961/5190962 PENDING Dependency.
Exactly three policy experiments, plus shared smoke/preparation. All l40s/
cs-433/academic with mandatory W&B;80.3869%B per candidate. Current native
packing/capacity proofs are pending, no quality result or independent sign-off.

## Selection batch completed,2026-12-04

All five jobs completed/0:0. [Comparison and provenance](analysis/20261204-selection-results.json).
No relaunch.173 compact hashes and all archive anchors checked; awaiting independent review.

| Attempt / review | Track | Execution/review | Overall % | C_total/B |
|---|---|---|---:|---:|
| [20261204-vagrawal-selection-01-smoke-a01](records/20261204-vagrawal-selection-01-smoke-a01/review.md) | smoke | executed / awaiting review | diagnostic/prep only | N/A |
| [20261204-vagrawal-selection-01-prep-a01](records/20261204-vagrawal-selection-01-prep-a01/review.md) | prep | executed / awaiting review | diagnostic/prep only | N/A |
| [20261204-vagrawal-complete-01-sft-a01](records/20261204-vagrawal-complete-01-sft-a01/review.md) | complete | executed / awaiting review | 32.435243 | 0.803869 |
| [20261204-vagrawal-diverse-01-sft-a01](records/20261204-vagrawal-diverse-01-sft-a01/review.md) | diverse | executed / awaiting review | 30.894558 | 0.803869 |
| [20261204-vagrawal-moderate-01-sft-a01](records/20261204-vagrawal-moderate-01-sft-a01/review.md) | moderate | executed / awaiting review | 29.895866 | 0.803869 |

## Read-only research diagnostics,2026-12-05 — executed

[Report](analysis/20261205-research-diagnostics/report.md),
[plan](analysis/20261205-research-diagnostics/plan.md),
[launch](launches/20261205-vagrawal-research-01.json),
[retry](launches/20261205-vagrawal-research-retry-01.json). Initial source62e23b5;
retry0eafcf9;9 research+9 recorder checks passed for retry. No policy updates,
0.845833 allocated GPUh including failure. All original final selections retained.

| Attempt / review | Job | Scope | Execution / scientific review |
|---|---:|---|---|
|[trajectories01](records/20261205-vagrawal-trajectories-01-diagnostic-a01/review.md)|5210146|Seven raw replays,2037 sandbox outcomes,eight intermediate evaluations|Executed / awaiting review|
|[likelihood01](records/20261205-vagrawal-likelihood-01-diagnostic-a01/review.md)|5210147|Optimizer filename-sensitive hash admission|Failed before inference / awaiting review|
|[likelihood02](records/20261205-vagrawal-likelihood-02-diagnostic-a01/review.md)|5210168|Corrected import;11 matched weight/source probes|Executed / awaiting review|
|[RLreadiness01](records/20261205-vagrawal-rlreadiness-01-diagnostic-a01/review.md)|5210148|Native rollout/reward probe, no updates|Executed / awaiting review|


## Native RL batch authorized,2026-12-05

[Design](studies/native_rl_20261205.md).
Four independent control768 starts: math10 (10M/0), hybrid10 (5M/5M),
math50 (50M/0), hybrid50 (25M/25M) native math/code tokens. Estimated lineage
80.7351% for10M and82.1281% for50M. Fixed native rewards/data/sampler/optimizer/LR,
no SFT/pretraining changes. One shared provided-pipeline+native-RL smoke gates
all four on cs-433/l40s. Preparation only; no new quality results. Awaiting review.


## Native RL batch submitted,2026-12-05

[Authoritative receipt](launches/20261205-vagrawal-native-rl-01.json), source96735a5.25 pinned checks passed on Kuma.
All jobs cs-433/l40s/academic,oneGPU8CPU. Exactly four candidate experiments plus
one shared diagnostic smoke, no other policy experiments. Initial queue state:

| Arm | Job | Estimated lineage cost | Initial state |
|---|---:|---|---|
|smoke|5210491|shared diagnostic gate|running at submission|
|math10|5210492|80.7351% B|queued afterok:5210491|
|hybrid10|5210493|80.7351% B|queued afterok:5210491|
|math50|5210494|82.1281% B|queued afterok:5210491|
|hybrid50|5210495|82.1281% B|queued afterok:5210491|

10M/50M means total sampled tokens; hybrids split equally between native math and
code. All candidates independently start from the exact control768 weights.
The four are mutually independent after the shared smoke passes; Slurm controls
GPU availability. All metrics/quality results remain pending; source, native RL
and official evaluation unchanged. Preflight01's failed cache-producer admission
submitted no jobs and is retained separately. Scientific review pending.


### Native RL smoke passed; all four candidates training

Snapshot:2026-12-05 12:19 CET. [Actual training evidence](launches/20261205-native-rl-start-status-01.json).
Smoke5210491 completed5m06s exit0; all4 stages and archive verification pass.
Four candidate jobs5210492–5210495 are RUNNING, each past admission, budget,
FLOP check and actual native optimizer steps. Source96735a5; fixed original parent
SHA/tokenizer/data fingerprints reconcile in every admission record.25 preflight
checks passed. Training rewards are not official validation accuracy; all final
quality metrics remain pending, independent review pending.


## Math-only RL10M completed,2026-12-05

[Review](records/20261205-vagrawal-rl-math10-01-integration-a01/review.md), [audited comparison](analysis/20261205-rl-math10-result.json). Job5210492 completed/0:0,
14m45s. Preselected final RL210,10,012,957 actual math tokens/code0. All638
original official problems,oneGPU/batch256/default solver. Actual cumulative
80.7362%B; parent/tokenizer/ledger/data invariants and artifact hashes reconcile.

| Candidate | Arithmetic /200 | GSM /147 | Python-math /200 | MBPP /91 | Overall % |
|---|---:|---:|---:|---:|---:|
|Control SFT768|28|49|134|13|32.1548|
|Math RL10M|19|54|137|11|31.7057|

Delta-0.4491pp, conditional paired95% CI[-2.8692,+1.9710]pp. GSM gain is offset
by arithmetic/MBPP regressions; no established overall benefit. One fixed
checkpoint comparison cannot establish a general RL effect or training variance.
Keep original control. Other three jobs were RUNNING at this check; their scores
remain unknown. Execution complete; independent scientific review pending.


## Hybrid RL5M+5M completed,2026-12-05

[Review](records/20261205-vagrawal-rl-hybrid10-01-integration-a01/review.md),[audited comparisons](analysis/20261205-rl-hybrid10-result.json). Job5210493 COMPLETED/0:0,
23m35s; fixed final RL205. Actual5,026,241 math+5,017,184 code sampled tokens,
cumulative80.7435%B. Full638 original official evaluation and archive/lineage
checks pass; independent scientific review pending.

| Candidate | Arithmetic /200 | GSM /147 | Python-math /200 | MBPP /91 | Overall % |
|---|---:|---:|---:|---:|---:|
|Control SFT768|28|49|134|13|32.1548|
|Math RL10M|19|54|137|11|31.7057|
|Hybrid RL5M+5M|25|55|127|14|32.1999|

Hybrid-control+0.0451pp, conditional paired95% CI[-2.9986,+3.1353]pp.
Hybrid-math10+0.4942pp, CI[-2.3446,+3.3926]pp. No established overall gain;
GSM/MBPP count gains offset by arithmetic/Python-math losses. Preserve original
control. Both50M results remain pending; all completed raw outputs retained.

## Both50M RL finals completed; reward-collapse diagnostics authorized

Math50 job5210494:5.3520% (arithmetic2/200,GSM30/147,Python0/200,MBPP0/91),
final823,82.1101%B,58m14s. Hybrid50 job5210495:27.6328%
(16/200,49/147,134/200,2/91),final1135,82.1489%B,1h48m45s. Both COMPLETED/0:0,
all638 official problems and artifact/ledger checks pass; quality losses retained.
Requested hybrid500 evaluation and read-only collapse/novelty/source-reward study
are diagnostics, not a replacement for published finals. See experiments/analysis/
20261205-rl-collapse/plan.md and final-results.json. Scientific review pending.


## RL50M diagnosis completed,2026-12-05

[Report and plots](analysis/20261205-rl-collapse/report.md),
[read-only attempt review](records/20261205-vagrawal-rl-collapse-01-diagnostic-a02/review.md).
Job5211596 COMPLETED/0:0,19m22s; all9 stages pass,103 destination files verified,
75 compact/raw hashes rechecked locally. No new policy updates or training FLOPs.
Earlier5211593 failed on expired frontend quota metadata before recorder/inference;
failed evidence retained, publisher refreshed for new a02. Independent review pending.

Requested hybrid500 full638 diagnostic:23/56/143/2 correct
(arithmetic/GSM/Python-math/MBPP),**30.8233%**,81.1921%B.
Math300/400 diagnostics32.0152%/30.0210%; original50M finals remain
math step 823: 5.3520% and hybrid step 1135: 27.6328%. Both final replays match all638 outputs and
correctness decisions exactly; intermediate measurements do not add candidate
designs or replace the preselected finals.

Exact sampler replay rejects a sudden unseen-SFT-data switch:prior consumed
fraction84–86%,epoch2 atglobal444(math)/936(hybrid),both after decline onset.
Same-prompt probes confirm math policy deterioration; math-only cap fraction
rises7.94% control→84.77% final. Hybrid500 native MBPP reward100% on fixed16
training prompts but all-source-tests pass6.25%; all16 references pass those tests.
Its official outputs88/91 direct visible-answer literal returns (final87/91),
versus0/91 control. Code reward rise is largely a displayed-test shortcut, not
established general Python improvement. All10 weight sets finite, full parent
ledger/model/tokenizer identities reconcile; precise gradient/optimizer cause
remains unmeasured. Fixed native algorithm/rewards protected and unchanged.
Keep32.1548% SFT control; no new50M policy training or checkpoint promotion.


## Authorized: one half-LR SFT arm and calculator-span audit,2026-12-05

[Design](studies/sft_half_lr_calculator_20261205.md). Original40/20/10 base5176
weights+optimizer and exact coverage768 data/training/evaluation; only
init_lr_frac0.8→0.4, final768 preselected, estimated80.3869%B. A separate read-only
audit compares genuine calculator spans across base and SFT200/400/600/768.
Fresh provided smoke gates both. No Python-contract audit or calculator training
intervention. Not yet submitted; no new score or independent scientific sign-off.


### Submitted: half-LR SFT and calculator-span audit

[Launch receipt](launches/20261205-vagrawal-half-lr-calculator-01.json),source23634f6.
Fresh smoke5211766 RUNNING; SFT5211767 and calculator audit5211768 initially
PENDING afterok smoke.24 focused checks passed locally and in the pinned cluster
environment; actual tiny and production FLOP checks pass with0.00% error.
One policy candidate only, identical coverage768 exceptinit_lr_frac0.8→0.4.
Original pretrained base5176 model/optimizer,not SFT768 continuation.
Independent audit does not alter data/loss or train a policy; Python-contract
audit deferred. Main job gates and quality/audit results still pending.


### Calculator audit completed; half-LR SFT past all admission gates

[Calculator report/plots](analysis/20261205-calculator-spans/report.md),
[launch receipt](launches/20261205-vagrawal-half-lr-calculator-01.json).
Smoke5211766 completed4m33s/0:0; calculator5211768 completed1m44s/0:0.55/29
archive files verified by wrapper,44 compact/raw hashes rechecked locally plus
source snapshots and all5 model/meta identities. No audit policy updates.

SFT768 predicts genuine call openings90.36%,closings99.91%,operator tokens99.63%
under reference prefixes;full-call conditional top1=1015/1162(87.35%).These are
not autonomous task accuracies. All22554 train+1162 heldout source calls match
native calculator references within1e-6;no GSM truncation/masking defect found.
About62% of expressions already occur in preceding assistant text,so low
expression loss can reflect copying. Broad format forgetting is not supported;
first introduction/planning and free-generation trajectories need separate study.
No calculator-loss weighting/data intervention or Python-contract audit launched.

Half-LR SFT5211767 passed exact parent/data/command admission,budget,production
FLOPs and539-second current native packing proof matching control exposure.
Native SFT stage started;quality unknown,final768 preselected,onlyinit_lr_frac
0.8→0.4. Keep32.1548% control;independent scientific review pending.


**Live SFT confirmation (17:23 CET):** [snapshot](launches/20261205-half-lr-calculator-status-01.json).
154/768 finite updates; latest metadata150 recordsinit_lr_frac0.4, original
pretraining optimizer loaded and native packing exactly matches the control.
[Training W&B](https://forge.coreweave.com/wandb/zeusisgreat-indian-institute-of-technology-bombay/cs433-llm-sft/runs/wsldhxb4).
No final official score yet. Frozen post-run gate will check effective optimizer
initial LRs,final768 lineage/budget/full638; no control promotion.


## Half-LR SFT768 completed,2026-12-05

[Review](records/20261205-vagrawal-half-lr-01-sft-a01/review.md),[result and paired comparison](analysis/20261205-half-lr-result.json).
Job5211767 COMPLETED/0:0 in1h06m55s;all9 gates/evaluation pass,147 archive files
verified and67 compact/raw hashes rechecked locally. Full638 counts arithmetic25,
GSM44,Python-math119,MBPP12;**28.7797%** versus32.1548% control (-3.3751pp).
Paired conditional95% interval[-6.655613880167452, -0.03931024332810056]pp,not training
variance. Final768,all10 optimizer initial LRs exactly halved,other settings/data/
packing/parent identical;80.3869%B. Keep original0.8 control;no restart or promotion.
Independent scientific review pending. Calculator audit complete;Python deferred.


2026-12-09: five equal95%-budget candidate designs prepared, not yet quality results. See [study](studies/budget95_allocation_20261209.md); original reference unchanged.

2026-12-09: submitted five95%-budget candidates; [receipt](launches/20261209-budget95-launch.json). Gates5247914/15, shared parent5247919, final jobs5247916/17/18/20/21. All pending quality results.

2026-12-09: budget95 smoke5247914 failed only extra diagnostic checkpoint metadata (val_bpb); seven descendants dependency-canceled, zero runtime. [Failed record](records/20261209-vagrawal-budget95-01-smoke-a01/review.md), [recovery spec](../configs/studies/20261209-budget95-v2.json).

2026-12-09 recovery a02: smoke5248109, prep5248111, final jobs5248112/13/14/16/18, shared-parent5248115. [Receipt](launches/20261209-budget95-recovery-a02.json). No quality scores.

2026-12-09: corrected smoke5248109 COMPLETED0:0; all4 gates pass. Prep5248111 RUNNING, six policy-stage jobs dependency-pending. [Successful diagnostic record](records/20261209-vagrawal-budget95-01-smoke-a02/review.md).

2026-12-09: prep5248111 failed before stages due to a renamed file input; all policy descendants zero-runtime canceled. [Record](records/20261209-vagrawal-budget95-01-prep-a02/review.md). Revision3 adds real-copy/import/recipe preflight and preserves filenames; no scientific settings changed.

2026-12-09 revision3: smoke5248533 Priority-pending; prep5248534 and policy jobs5248535/36/37/38/39/40 dependency-pending. Real metadata copies and45 local/Kuma checks pass; full production gates pending. [Receipt](launches/20261209-budget95-recovery-a03.json).

2026-12-09: prep5248534 false-failed unique coverage denominator by counting299297 inactive alias rows. [Record](records/20261209-vagrawal-budget95-01-prep-a03/review.md). v4/a04 fixes active-source count; passed proofs may be reused only with explicit provenance checks.

2026-12-09 revision4: smoke5249917 Priority-pending; prep5249918 and policy jobs5249919/20/21/22/23/24 dependency-pending.47 local/Kuma checks pass; corrected global coverage replay pending. [Receipt](launches/20261209-budget95-recovery-a04.json).

2026-12-09: a04 smoke/preparation completed0:0; corrected coverage gate passes. PT-heavy5249919 training361/6256; other parents Priority-pending, SFT pair Dependency-pending. [Prep review](records/20261209-vagrawal-budget95-01-prep-a04/review.md). No quality scores.

2026-12-10: all five budget95 candidates completed/evaluated; balanced35.5851% highest observed, no40%. [Results](analysis/20261210-budget95-results.md). All runtime/evidence checks pass, scientific review pending.

**F1 smoke completion:** [record](records/20261212-vagrawal-f1-01-smoke-a01/review.md).
Job5284085 COMPLETED/0:0 in5m38s; both FLOP checks, full provided smoke and
nativeRL smoke passed. Archive destination verified; compact indexed files
SHA256-checked locally. Prep5284086 pending QOSGrpGRES (shared QoS GPU limit),
policy jobs5284087-5284091 pending dependencies. No policy result/failure yet;
no resubmission. Independent scientific review pending.

## F1 study completed,13 December2026

[Detailed results](analysis/20261213-f1-results.md), [collection](launches/20261213-f1-completion.json).
All seven jobs COMPLETED/0:0, every gate passed, archive receipts verified;
229 compact indexed files and all four638-problem output pairs hash-reconciled.

| Model | Arithmetic/200 | GSM/147 | Python-math/200 | MBPP/91 | Overall% | PT/SFT/RL/total%B |
|---|---:|---:|---:|---:|---:|---|
| F1 rebuild + SFT1109 | 42 | 56 | 141 | 12 | 35.6955 | 70.0004/14.9982/0.0000/84.9986 |
| F1 rebuild + SFT1109 + mathRL20M | 55 | 69 | 138 | 13 | 39.4311 | 70.0004/14.9982/0.6951/85.6937 |
| Scaled F1 + SFT1109 | 40 | 61 | 143 | 9 | 35.7217 | 79.2915/14.9982/0.0000/94.2896 |
| Scaled F1 + SFT1109 + mathRL20M | 64 | 68 | 130 | 11 | 38.8366 | 79.2915/14.9982/0.6920/94.9816 |

Exact controls: each RL versus its own listed SFT parent; fresh F1 SFT1109 versus
historical F1 SFT768 changes pretraining realization too. Highest observed new
score39.4311%, only0.3010pp above colleague39.1302%, inconclusive. RL improves math
but reduces Python-math. Scaled calc hit the preregistered unique-capacity cap;
math split~42%calc/58%rest, not50/50. Scaled final38.8366 versus39.4311 is not an
established ranking (paired interval spans zero). FinalRL419/417, SFT1109,
PT5176/5863 preselected; stage/full budgets shown above. No training replications,
review/sign-off or working-reference promotion; archive storage is temporary.
