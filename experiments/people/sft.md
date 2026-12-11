# SFT contributor summary

**Mixture/audit readout:** [recorded details](../analysis/20261208-mixture-results.md#detailed-mixture-and-audit-readout).
PT weights change, exact controlSFT768 occupied shares unchanged. On140 selective
heldout GSM rows, control question-only63.57%, reference-prefix44.29%; halfLR
56.43%,40.00%/39.29%. Teacher-forced first-introduction token accuracy71.20%/69.95%
vs copying100.00%/99.82%. Inspected outcome-selected failures show unnecessary
operations, unit/state confusion and omitted quantities despite working tool
calls; not a prevalence or unique causal diagnosis. MBPP446/446 source tests
pass; Magicoder3633 assistant targets truncate,1239 static signature flags need
inspection and semantic correctness remains unknown. Selection stays held.

**8 December completed mixture results:** all3 COMPLETED/0:0, all9 stages/full638
and protocol gates pass. More-code32.185243%, more-math33.361133%,
combined33.754971% vs control32.154762%; all80.386899%B, same controlSFT768.
All paired conditional95% intervals include zero; no reference promotion.
No MBPP gain (11/9/11 correct vs13). No running jobs;5229947/5229952 held.
[Full results, all4 counts, source proportions, stage budgets and limitations](../analysis/20261208-mixture-results.md).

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
[Status snapshot](../analysis/20261208-study-status.json);
[reasoning evidence](../records/20261207-vagrawal-research-01-reasoning-a01/review.md);
[contract evidence](../records/20261207-vagrawal-python-contract-02-audit-a01/review.md).

**Audit-first correction:** [details](../studies/python_contract_audit_correction_20261207.md). Python-contract prep5229947
is partial; predefined selector5229952 requires a hold pending complete audit
and a justified frozen design. Hold CONFIRMED: PENDING/JobHeldUser, zero runtime.
Full read-only audit5230058 submitted from tested immutable commitbca9c15;
partial prep5229947 also held. Other jobs unchanged. No audit findings yet.

**7 December study submitted:** [launch receipt](../launches/20261207-vagrawal-research-01.json). Smoke5229945 RUNNING;
PT prep5229946, contract prep5229947 and reasoning audit5229948 depend on smoke.
Candidates: more-code5229949, more-math5229950, both5229951, contractSFT5229952,
all awaiting successful respective prep. Three PT token-share mixtures
30/28.57/41.43,30/55.71/14.29,20/45.71/34.29 followed by unchanged controlSFT768;
contract arm changes only within-Magicoder selection at fixed occupied shares.
All estimated80.3869%B; reference unchanged; no quality results yet.
[Study plan](../studies/reasoning_contract_mixtures_20261207.md).

Current study completed: half-LR SFT28.7797% vs32.1548% control;all checks pass. Calculator audit complete. Python-contract audit deferred.

Latest completed candidates: math50 **5.3520%**, hybrid50 **27.6328%**, both below32.1548% control. Requested hybrid500 diagnostic **30.8233%** (all638). [Reward-collapse investigation](../analysis/20261205-rl-collapse/report.md) records token accounting, visible-answer shortcuts and the completed read-only matched-prompt/sampler study. Original finals retained; independent scientific review pending.

Earlier completed study: [research diagnostics,5 December2026](../analysis/20261205-research-diagnostics/report.md). Historical progress notes below retain their original dates.

**Selection batch completed:** [results](../analysis/20261204-selection-results.json).
All five jobs COMPLETED/0:0, all gates/768 updates/full638 pass. Complete32.4352%,
diverse30.8946%,moderate29.8959%, versus32.1548% control; all80.3869%B.
No MBPP gain (11/13/7 correct vs13 control). Small complete overall gain is
unconfirmed; keep reference unchanged. AST fingerprint proxy mostly singleton,
so diverse arm is a weak test of functional diversity.173 compact hashes/all
archive anchors checked; independent review pending. No new jobs submitted.

**Selection jobs submitted:** [receipt](../launches/20261204-vagrawal-selection-01.json).
Complete5190960,diverse5190961,moderate5190962 after prep5190959 and fresh
smoke5190958. Smoke RUNNING; other jobs PENDING Dependency at first live check.
49 workflow tests passed on Kuma; no SFT quality result yet.

**Three selection arms authorized,2026-12-04:** [design](../configs/studies/20261204-sft-selection-v1.json).
Original40/20/10 parent + SFT768; independently complete, template-diverse and
moderate-complexity Magicoder selection. Whole source texts, all other source
bytes/occupied shares and native training/evaluation fixed. Fresh smoke and
three current-observer native packing/novelty gates; no result yet.

**Parent transfer completed:** [review](../records/20261203-vagrawal-coverage-codeparent-01-sft-a02/review.md).
Job5188526 COMPLETED/0:0, all768 updates/full638, fresh packing proof and final
audit passed. Overall30.164835% vs32.154762% control (-1.9899pp):
arithmetic22/200,GSM42/147,Python138/200,MBPP11/91.80.3869%B; no clear reason to
replace original40/20/10 parent reference. Both archive anchors and67 compact
hashes checked; independent review pending. No new jobs submitted.

**Faithful transfer retry queued:** [receipt](../launches/20261203-vagrawal-coverage-codeparent-02.json).
Smoke5188525 and SFT5188526 afterok smoke, fresh runtime packing-proof gate,
unchanged scientific settings.31 SFT+9 recorder checks passed on Kuma; GPU gates
and model quality pending.

**Transfer failure diagnosed:** smoke5188405 passed; policy5188406 failed
input admission on stale packing-observer provenance before any policy updates.
[Failure/retry](../SUMMARY.md#parent-transfer-failure-and-faithful-retry2026-12-03).
Faithful a02 keeps scientific settings unchanged and regenerates the native CPU
packing proof; no stale proof waiver or old attempt overwrite.

**Transfer submitted:** [receipt](../launches/20261203-vagrawal-coverage-codeparent-01.json).
Fresh smoke5188405; SFT7685188406 afterok smoke, both l40s/cs-433.
Single parent cross-cell at80.3869%B; no new accuracy yet.

**Authorized next cross-cell,2026-12-03:** code-heavy30/20/20 base5176 with
unchanged new coverage-first SFT768. [Design and source clarification](../SUMMARY.md#authorized-parent-transfer-cross-cell-and-source-clarification2026-12-03).
Exactly one policy run plus fresh smoke; no new pretraining. Source coverage and
bounded small-source repetition are recorded there. Structural-diversity and
difficulty audits remain unlaunched pending the user's green light. Launch status
will be recorded separately; no result or independent sign-off claimed.

**Current cross-study state,2026-12-03:** [shared summary](../SUMMARY.md)
reconciles21 completed candidates and negative results. Prospective reference:
40/20/10 base5176 + coverage-first SFT768 (32.1548%,80.3869%B),
[hash-pinned card](../controls/working_reference_v2.json). The earlier complete-code
retry is now recovered:25.0368% vs25.9511% old capped control. Completeness,
functional-diversity selection and code-parent+new-SFT remain proposals, not new
submitted runs. Earlier progress paragraphs below are historical snapshots;
independent scientific review remains pending.


Owner for the explicitly authorized scaling study: **Vikhyat Agrawal**, slug `vagrawal`.
Scope: SFT data and optimization from the fixed base checkpoint; see [ownership contract](../baseline.md).
Last updated: 2026-12-03. Both six-source SFT scaling runs completed; independent review pending.

## Current findings

**Follow-ups completed (2026-12-03):** [results](../studies/sft_followup_2026-12-03.md#completed-results). All five jobs COMPLETED/exit0:0, all protocol/archive stages passed. Long1109 scores32.2259%, MetaMath/Magicoder768:31.1504%, TinyGSM768:28.7709%, versus32.1548% control. Long +0.071pp is inconclusive; both mixture point estimates lower. Full638 original outputs/logs/lineages checked;190 compact hashes verified; paired intervals recorded, training variance excluded. No relaunch; independent scientific review pending.

**Follow-up progress (2026-12-03):** [snapshot](../launches/20261203-vagrawal-sftfollow-01.json). Smoke5187076 and mixture prep5187077 completed/exit0:0; actual source-share/row-coverage audits passed. All policy input/budget/FLOP gates passed. Running: long5187078 at490/1109, MetaMath/Magicoder5187079 at77/768, TinyGSM5187080 at76/768. No final official accuracy yet; long bpb0.3364 at400 is diagnostic only. No new jobs submitted.

**Follow-ups submitted (16:15CET,2026-12-03):** [receipt](../launches/20261203-vagrawal-sftfollow-01.json). Three independent same-base SFT jobs:1109 steps5187078 (~85%B), MetaMath/Magicoder7685187079 and TinyGSM7685187080 (~80.39%B). Fresh smoke5187076 gates all; prep/actual fractional-packing audit5187077 gates the two variants.35 tests passed locally and on Kuma, sealed long proof and expanded commands validated. Initially PENDING Priority/Dependency; no new quality result or scientific sign-off.

**Three authorized follow-ups (2026-12-03):** [design/protocol](../studies/sft_followup_2026-12-03.md). Same original base5176 weights+optimizer for independent1109-step exact coverage mixture (~85%B) and two768-step MetaMath/Magicoder or TinyGSM variants (~80.39%B). Fresh smoke gates all; separate actual native fractional-mixture/physical-row audits gate the two variants. Unchanged native training/optimizer/evaluation and source fingerprints. Large source rows<=1, GSM/MBPP<=2. Not a resume of the zero-LR768 SFT policy; native horizon changes LR normalization. No result yet; independent review pending.

**Pretraining repetition audit / next designs (2026-12-03):** [audit and proposals](../studies/sft_coverage_correction_2026-12-03.md#pretraining-repetition-audit-and-next-step-proposals). Seven of eight completed pretraining roots remain in source pass1; code-heavy30/20/20 cycles CodeParrot only after the full allowed470278-file pool. First-pass traversal is not semantic uniqueness or full-tail coverage. New768/1109 change parent as well as horizon; new held-out SFT bpb keeps improving. Recommend modest768-step mixture ablations within unique-pool limits (Magicoder about6.5% maximum), then matched-parent duration and complete-code tests. Targets are proposals, not packed-admitted recipes; no new jobs submitted.

**Coverage correction completed (2026-12-03):** [completion/results](../studies/sft_coverage_correction_2026-12-03.md#completed-results2026-12-03). All five jobs5185042–5185046 COMPLETED/exit0:0; all recorder stages, wrappers and official evaluations passed. Corrected384/768/1109 scores25.3798%/32.1548%/31.5108%, total budgets75.1937%/80.3869%/89.9890%. Native replay reports zero larger-source repeats and approximately34%/69%/99% pool coverage; GSM/MBPP bounded at2. 181 compact hashes checked locally; archive anchors checked on Kuma. Queue is empty because work finished; no relaunch. Observed scores only, fresh paired comparison and independent scientific review pending.

**Coverage correction queued (12:08CET,2026-12-03):** [receipt](../launches/20261203-vagrawal-coverage-01.json). Smoke5185042; full uncapped prep/audit5185043; corrected SFT384/768/1109 jobs5185044/5185045/5185046 wait on successful gates. Source619043d, cs-433/l40s/academic, mandatory W&B, cached base parents. Local29 tests and cluster20 SFT tests passed; actual smoke/prep/quality not yet measured.

**Coverage-first correction (2026-12-03):** [study/protocol](../studies/sft_coverage_correction_2026-12-03.md). Earlier SFT384/768/1109 scaled repetitions of capped pools, not full-catalog coverage; this was the wrong scaling design for the user's intent. Preserve old evidence as exposure controls. User accepts changed proportions and bounded small-source repeats: uncapped larger sources once, GSM/MBPP at most twice; actual packed-row novelty and full-catalog gates mandatory. First redo set is matched384/768 plus cached75%-parent1109, with smoke/prep gates and no new pretraining. Supplementary Python/parent/filter sweeps remain old-protocol results until redesigned. No corrected score yet; independent review pending.

**Basic follow-up diagnostics (2026-12-03):** [report](../analysis/20261203-sft-quality-basic-diagnostics.md). Native bpb worsens after200 updates while training loss falls, especially SFT1109 (final0.4982); this is an overfitting warning, not proof that step200 maximizes task accuracy. Fixed pools yield about9.22 Magicoder row presentations per row versus6.38 at768. Scale90 has87 Python-math and76 MBPP failures despite valid syntax and the required function. Chat completeness lowers supervision density to64.36% without an established score gain. Four638-answer cohorts and training-log hashes checked; no new inference/training or raw/runtime replay. Awaiting independent scientific review; see report for matched-data and allocation recommendations.

**Latest recovered result:** [complete-chat review](../records/20261203-vagrawal-chatcomplete-eval-01-sft-a01/review.md). Exact saved768 evaluated successfully by5183257, no training:24.9016% overall (arith18/GSM40/Python118/MBPP4),80.3869%B. Difference-1.049pp versus25.9511% control, paired-problem interval-4.545..+2.469pp excludes training variation: no established benefit/harm. Original ENOSPC failure retained. Code/Magicoder retry5183258 is RUNNING after admission/budget/FLOP checks; no final score.

**Overnight outcomes, 2026-12-03:** [scale90 review](../records/20261202-vagrawal-scale90-01-integration-a03/review.md): completed25.5063% (arith25/GSM44/Python106/MBPP6),89.989%B; original balanced768 remains25.9511%, code-heavy parent25.9351%. Scale joint gain inconclusive, no overall improvement. Completeness runs hitENOSPC in official code-execution temporary files after all768 updates. Chat saved768: evaluation-only recovery5183257. Code final768 was never saved (last750): exact fresh768 SFT retry5183258; no silent750 substitution/reset-schedule continuation. [Recovery receipt](../launches/20261203-vagrawal-sftquality-06.json). Current write/fsync probe passes,113TiB/inodes available/no user quota; failure-time resource limit unknown. Failed records retained, same evaluator/data/optimizer settings, independent review pending.

**Code-heavy parent +balanced SFT768 completed:** [review](../records/20261202-vagrawal-codeparent-01-sft-a03/review.md). Job5181022 exit0, full638 overall25.9351% versus original-parent25.9511% (essentially tied; paired-problem interval-3.770..+3.618pp, excluding training variance). Arithmetic14/200, GSM38/147, Python122/200, MBPP9/91. Code gains and math regressions offset; all768 steps/ledger/protocol checks pass,80.3869%B. Final step768 hash recorded,181 archive files verified; independent review pending.

**Queue check, 2026-12-03 00:15 CET:** [receipt](../launches/20261203-vagrawal-sftquality-05.json). Chat5181570 again `CANCELLED by0` after112 seconds onkl017, without a recorder directory/batch output. Root cause unreported; node not marked failed/drained. Replaced only chat as5181659/a05 on the exact source871fe38 and already completed gates. Magicoder5181571 remains PENDING Priority, Dependency(null); retained without restart. Both original parent/scale models still RUNNING at this check. No scientific settings changed.

**Current follow-up status (23:43 CET, 2026-12-02):** [receipt/snapshot](../launches/20261202-vagrawal-sftquality-04.json). Smoke5181018 completed17m49s and prep5181019 completed51m25s, all stages exit0. Code-parent SFT5181022 at482/768 (loss0.35147); scale90 pretraining5181023 logged402/5545 (loss3.09238); no final task scores. Selected pools retain46K chat/20K Magicoder with0 clipped or zero-target rows. Scheduler cancelled selection jobs5181020/5181021 as `CANCELLED by0 /Dependency` before records/logs appeared. Replacements5181570/5181571 are pending Resources/Priority, same scientific designs and frozen source871fe38; completed gates are verified by worker code without stale SLURM dependencies. Running checkouts unchanged; prior cancellations/failures retained.

**Latest completed code-focus analysis:** [report](../analysis/20261202-codefocus-results/report.md).
Code-heavy30/20/20+originalSFT scores11.664%; new Python-focused384/768 score
21.901%/25.556%, versus matched14.060%/23.047%/25.951%; all mixture deltas
inconclusive under paired-problem uncertainty. Raw-code heldout bpb improves
0.48747->0.42180, so pretraining is not proven saturated: transfer is unresolved.
New SFT data contain partial assistant spans in9.42% Magicoder/39.63% chat rows;
wrong results/runtime behavior dominate MBPP failures. Prioritize isolated target-
completeness ablations and strong SFT on cached parents, then a matched-total
4792pretrain+768SFT versus5176+384 allocation study. All are proposals; no new
training submitted. Two diagnostics completed, all replay outcomes reproduce;
independent scientific review pending. Original balanced768 remains best25.951%.


[Four-model diagnostic comparison](../analysis/20261202-four-model-diagnostics/report.md):
SFT gains largely repair numeric behavior (59/65 newly solved Python items in768
were old assertion failures), not missing syntax/wrappers.768 still0/68 on3-digit
arithmetic groups and1/25 negative arithmetic; MBPP contracts and task retention
remain unreliable. Preserve20% chat when varying next factors. [Completed raw/sandbox/checkpoint diagnostics](../analysis/20261202-four-model-diagnostics/completed_diagnostics.md)
reproduce every final answer and code outcome. GSM calculator outputs fall137
->12 while correct answers rise13 ->40; formatting/caps are secondary. MBPP
has73/85 wrong-result/runtime failures. Aggregate768-run score rises20.36%
->25.95% across200 ->768 despite worsening bpb; MBPP fluctuates7/1/3/6.

[Completed comparison](../analysis/20261202-sft-scaling/report.md): final scores
**23.047% (384 updates)** and **25.951% (768 updates)**, versus14.060% original
85-step SFT. All638 official problems, same pretraining step5176 weights/optimizer.
Total budgets75.1937%/80.3869%; model job allocations31m06s/58m05s. New mixture
and duration jointly differ from old control;384vs768 holds source mix fixed.
The768 advantage+2.90pp is inconclusive (paired-problem95% interval-0.42..+6.23pp,
excluding training variance). Highest observed score25.951%, not independently
verified. MBPP remains6/91; GSM41->40 is flat between new horizons.

Held-out new-mixture bpb worsens after200 in768 run (0.3804->0.4305), while
training loss falls. This supports checking existing intermediate checkpoints
before further SFT scaling, not assuming more training is always better. No
additional jobs launched by this report. All four subsets, hashes, source
allocation, budget and limitations are recorded in the full comparison.

## Experiment history

| Attempt / review link | Hypothesis and changes | Control | Four subset scores / final (%) | New training FLOPs / lineage FLOPs | Outcome and next action |
| --- | --- | --- | --- | --- | --- |

## Handoff

- What is known, with evidence links:
- What failed or remains inconclusive:
- Next planned experiment and expected cost:
- Blockers, missing artifacts or checks:

Keep this file concise. Append history for every attempt, including failures;
link detailed reviews and archives. Record dates and uncertainty; don't replace
old results with the latest winner.

## Revision02 submitted, 2026-12-01

[Launch receipt](../launches/20261201-vagrawal-sftscale-02.json), source343a09f.
Smoke5167793 pending resources -> prep5167794 pending dependency -> independent
SFT jobs5167795 (384 updates) /5167796 (768 updates), both pending dependency.
20% chat; task shares reduced proportionally; exact six-source allocation resolves
after prep token profiling. 48 checks passed locally and pinned Kuma environment;
both plans below nominal budget. Full new smoke not yet complete, and no new
model-quality result exists. W&B online starts per attempt when scheduled.

[Superseded smoke review](../records/20261201-vagrawal-sftscale-01-smoke-a01/review.md):
user-directed cancellation,105 allocated GPU-seconds, before full-model training;
three pending descendants cancelled with zero allocation. Evidence retained.

## Completed revision02, 2026-12-02

- [384-step review](../records/20261201-vagrawal-sftscale-384-sft-a02/review.md): arithmetic15/200, GSM41/147, Python107/200, MBPP3/91; final23.047%; SFT1.557970e17 /lineage2.255810e18 FLOPs.
- [768-step review](../records/20261201-vagrawal-sftscale-768-sft-a02/review.md): arithmetic23/200, GSM40/147, Python117/200, MBPP6/91; final25.951%; SFT3.115939e17 /lineage2.411607e18 FLOPs.
- Shared smoke and preparation passed; sealed destinations verified by wrapper,
  compact evidence/log/output hashes and parent/data inventories checked locally.
  Entire SFT study allocation incl cancelled smoke1.789167 GPU-hours; no new
  pretraining executed. All results awaiting independent scientific review.

## Independent code-focus study, 2026-12-02

[Design](../studies/code_focus_independent_2026-12-02.md): three authorized
experiments, one new30/20/20 pretraining parent with original SFT85 and two
Python-focused SFT384/768 from the existing40/20/10 parent. Source pools fixed;
new SFT not applied to new parent. Budgets71.15%/75.19%/80.39%.
Fresh smoke and CPU admission gates; launch preparation, no new quality scores.

Submitted [receipt](../launches/20261202-vagrawal-codefocus-01.json):
smoke5172549 running at submission; prep5172551 gated; pretraining5172552,
SFT3845172553 and SFT7685172555 pending dependencies. Source589eae8,57 checks
pass on laptop/Kuma; all plans below nominal budget. No new quality result.

Update: [fresh smoke](../records/20261202-vagrawal-codefocus-01-smoke-a01/review.md)
completed4m31s exit0, both FLOP checks and full provided pipeline passed.
Prep5172551 running; all three model jobs still pending successful preparation.


## 2026-12-05: hypothesis-driven diagnostics

[Research report](../analysis/20261205-research-diagnostics/report.md) reconciles
all25 saved output cohorts, paired uncertainty, native loss curves and current
failure proxies. Control remains coverage-first76832.154762%; no candidate
reselection. More SFT improves likelihood without an established overall task
gain; this does not prove saturation. Read-only native RL probe5210148 completed:
mixed reward groups48/64math and8/32MBPP; no updates. Trajectory/raw5210146 and
matched-loss5210147 remain running at this update. No further policy training
launched. Scientific review pending; detailed evidence/limitations in the report.

Update: matched-loss5210147 failed input admission because optimizer basename
changed under a filename-sensitive input hash. No updates/inference in that
attempt. Fresh filename-preserving likelihood02 retry prepared; failure retained.

RL domain clarification: GSM is native math (26/32 mixed); TinyGSM is native
code despite mathematical content. Fixed native code has30/64 mixed groups
(Tiny22/32 plus MBPP8/32). No RL domain/source settings were changed.


### Research diagnostics completed,2026-12-05

All three studies executed; failed initial likelihood input admission retained,
retry5210168 passed.0.845833 allocated GPUh including failure; no policy updates.
All7 raw replays/2037 sandbox outcomes match original results. More SFT improves
all six matched-source losses but not reliable overall task accuracy. Code-heavy
pretraining lowers code-domain BPB13.5% without MBPP gain. Native RL reward
variation exists (GSM26/32,Tiny22/32,MBPP8/32 mixed groups). Control greedy has
no native calculator calls despite genuine GSM training annotations; signatures,
operation choice and sequence correctness deserve targeted studies. Keep current
control32.154762%; no architecture ceiling or40% forecast established. Detailed
[report and evidence](../analysis/20261205-research-diagnostics/report.md).
Source/official protocol unchanged; independent review pending. No training
experiments were launched by this diagnostic study.


## Native RL batch authorized,2026-12-05

[Design](../studies/native_rl_20261205.md).
Four independent control768 starts: math10 (10M/0), hybrid10 (5M/5M),
math50 (50M/0), hybrid50 (25M/25M) native math/code tokens. Estimated lineage
80.7351% for10M and82.1281% for50M. Fixed native rewards/data/sampler/optimizer/LR,
no SFT/pretraining changes. One shared provided-pipeline+native-RL smoke gates
all four on cs-433/l40s. Preparation only; no new quality results. Awaiting review.


## Native RL batch submitted,2026-12-05

[Authoritative receipt](../launches/20261205-vagrawal-native-rl-01.json), source96735a5.25 pinned checks passed on Kuma.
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

Snapshot:2026-12-05 12:19 CET. [Actual training evidence](../launches/20261205-native-rl-start-status-01.json).
Smoke5210491 completed5m06s exit0; all4 stages and archive verification pass.
Four candidate jobs5210492–5210495 are RUNNING, each past admission, budget,
FLOP check and actual native optimizer steps. Source96735a5; fixed original parent
SHA/tokenizer/data fingerprints reconcile in every admission record.25 preflight
checks passed. Training rewards are not official validation accuracy; all final
quality metrics remain pending, independent review pending.


## Math-only RL10M completed,2026-12-05

[Review](../records/20261205-vagrawal-rl-math10-01-integration-a01/review.md), [audited comparison](../analysis/20261205-rl-math10-result.json). Job5210492 completed/0:0,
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

[Review](../records/20261205-vagrawal-rl-hybrid10-01-integration-a01/review.md),[audited comparisons](../analysis/20261205-rl-hybrid10-result.json). Job5210493 COMPLETED/0:0,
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

[Report and plots](../analysis/20261205-rl-collapse/report.md),
[read-only attempt review](../records/20261205-vagrawal-rl-collapse-01-diagnostic-a02/review.md).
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

[Design](../studies/sft_half_lr_calculator_20261205.md). Original40/20/10 base5176
weights+optimizer and exact coverage768 data/training/evaluation; only
init_lr_frac0.8→0.4, final768 preselected, estimated80.3869%B. A separate read-only
audit compares genuine calculator spans across base and SFT200/400/600/768.
Fresh provided smoke gates both. No Python-contract audit or calculator training
intervention. Not yet submitted; no new score or independent scientific sign-off.


### Submitted: half-LR SFT and calculator-span audit

[Launch receipt](../launches/20261205-vagrawal-half-lr-calculator-01.json),source23634f6.
Fresh smoke5211766 RUNNING; SFT5211767 and calculator audit5211768 initially
PENDING afterok smoke.24 focused checks passed locally and in the pinned cluster
environment; actual tiny and production FLOP checks pass with0.00% error.
One policy candidate only, identical coverage768 exceptinit_lr_frac0.8→0.4.
Original pretrained base5176 model/optimizer,not SFT768 continuation.
Independent audit does not alter data/loss or train a policy; Python-contract
audit deferred. Main job gates and quality/audit results still pending.


### Calculator audit completed; half-LR SFT past all admission gates

[Calculator report/plots](../analysis/20261205-calculator-spans/report.md),
[launch receipt](../launches/20261205-vagrawal-half-lr-calculator-01.json).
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


**Live SFT confirmation (17:23 CET):** [snapshot](../launches/20261205-half-lr-calculator-status-01.json).
154/768 finite updates; latest metadata150 recordsinit_lr_frac0.4, original
pretraining optimizer loaded and native packing exactly matches the control.
[Training W&B](https://forge.coreweave.com/wandb/zeusisgreat-indian-institute-of-technology-bombay/cs433-llm-sft/runs/wsldhxb4).
No final official score yet. Frozen post-run gate will check effective optimizer
initial LRs,final768 lineage/budget/full638; no control promotion.


## Half-LR SFT768 completed,2026-12-05

[Review](../records/20261205-vagrawal-half-lr-01-sft-a01/review.md),[result and paired comparison](../analysis/20261205-half-lr-result.json).
Job5211767 COMPLETED/0:0 in1h06m55s;all9 gates/evaluation pass,147 archive files
verified and67 compact/raw hashes rechecked locally. Full638 counts arithmetic25,
GSM44,Python-math119,MBPP12;**28.7797%** versus32.1548% control (-3.3751pp).
Paired conditional95% interval[-6.655613880167452, -0.03931024332810056]pp,not training
variance. Final768,all10 optimizer initial LRs exactly halved,other settings/data/
packing/parent identical;80.3869%B. Keep original0.8 control;no restart or promotion.
Independent scientific review pending. Calculator audit complete;Python deferred.

## achkrou SFT experiments: methodology, results and conclusions (owner `achkrou`, updated 2026-12-10)

Every attempt below has a per-attempt review under `../records/<id>/review.md`. The chronological registry, including
failed and recovered attempts, is in [index.md](../index.md#achkrou-sft-experiment-registry-2026-12-01--2026-12-10).
The research log for the 2026-12-10 search is [achkrou-mixture-search.md](../achkrou-mixture-search.md). **All results
are `executed` and await independent scientific review. None is `verified`, and none is promoted.**

The work falls into two lineages, and their scores must not be compared:

- **Era A (2026-12-01 to 03).** 85-step SFT of the 2520-step baseline-04 pretraining model
  (`20261130-vagrawal-baseline-04-baseline-a01`, 35.23% B). It uses the four legacy sources gsm8k/mbpp/tinygsm/smoltalk,
  has no coverage limits and no packing gate. The recipes and commits are on branch `sft/local-experiments`.
- **Era B (2026-12-09 to 10).** 768-step SFT of the 5176-step webmathcode pretraining model, under the coverage-first
  six-source policy. Every arm is compared with the coverage768 control below.

### Baseline: coverage-first SFT control (era B)

`20261203-vagrawal-coverage768-01-sft-a01` ([review](../records/20261203-vagrawal-coverage768-01-sft-a01/review.md)),
commit `34fdaa2`.

| Setting | Value |
|---|---|
| Official final score | **32.154762%** (Arithmetic 28/200, GSM8K Easy 49/147, Python Math 134/200, MBPP Easy 13/91) |
| Parent | `20261201-vagrawal-webmathcode-01-data-a02`, step **5176**, model and optimizer loaded (`--load-optimizer=1`) |
| SFT horizon | **768** steps; the final step-768 checkpoint is preselected (SHA256 `872f66f7…2953b`) |
| Batch and context | global batch **512** × 1024 tokens; device batch 32 |
| LR | embedding 0.3, unembedding 0.008, matrix 0.02; `init_lr_frac` **0.8** |
| Schedule | warmup **0.0**, warmdown **0.5**, final LR fraction 0.0 |
| Compute | 2.4116e18 FLOPs cumulative (80.39% of 3e18): C_pretrain 2.100e18 + C_SFT 3.116e17 |
| Evaluation | original solver, all 638 problems, math+code, one GPU, batch 256 |

The original mixture is:

```text
gsm8k_full:2,mbpp_full:2,tinygsm_full:1,metamathqa_full:1,magicoder_full:1,smoltalk_full:1
```

**Source weights are finite source epochs/prefixes, not sampling probabilities.** A weight of 2 presents two copies of
the source; a weight of 0.7 presents a fixed 70% prefix (a `TaskView`). `TaskMixture` concatenates these and shuffles
the whole pool once with seed 42, then the native best-fit packer fills 768×512 rows. The realized share of each source
is therefore an output of packing and has to be measured. Weights cannot be read as shares, and changing any weight
reshuffles the entire training order. Under the coverage policy, GSM8K and MBPP may present each physical row at
most twice, and the four large sources at most once. The control uses about 69% of each large pool, so a large-source
weight can only be lowered, and only by about 25–30% of tokens before 768 steps can no longer be filled.

The **official score** is the equal-weight mean of four subset accuracies: Arithmetic (200), GSM8K Easy (147), Python
Math (200) and MBPP Easy (91). The running in-training validation accuracy (`--val-max-problems=400`) is a different
number and is never reported as a result.

### Optimization experiments (era B)

| Attempt | Exact change | Score | Arith/GSM/PyMath/MBPP | Δ control |
|---|---|---:|---|---:|
| [`20261209-achkrou-coverage768-lr10-a02`](../records/20261209-achkrou-coverage768-lr10-a02/review.md) | `--init-lr-frac` 0.8 → 1.0 | 30.9599% | 23/43/142/11 | −1.19pp |
| [`20261209-achkrou-warmdown02-768-a01`](../records/20261209-achkrou-warmdown02-768-a01/review.md) | `--warmdown-ratio` 0.5 → 0.2 | 30.9295% | 21/49/129/14 | −1.23pp |

Both runs completed SFT and full-638 evaluation, and their execution audits passed. The packed exposure is identical
to the control's, because these changes alter only the optimizer schedule. Both scores lie within the order-noise
range measured later (30.64–32.17), so neither supports changing the control's schedule. Together with vagrawal's
half-LR arm (28.78%), the 0.8 / 0.5 schedule remains the best observed. `-a01` of the LR arm (job 5248629) failed in
storage preflight before creating an attempt directory.

### SFT mixture experiments (era B)

All shares are occupied (target) positions from the native 768-step packing replay of each run's mixture. They add up
over the six sources.

| Attempt | Mixture (`gsm8k,mbpp,tinygsm,metamath,magicoder,smoltalk` weights) | GSM8K | MBPP | TinyGSM | MetaMath | Magicoder | SmolTalk | 768 capacity + coverage | Trained + evaluated | Score | A/G/P/M | Δ control |
|---|---|---:|---:|---:|---:|---:|---:|---|---|---:|---|---:|
| control (vagrawal) | `2,2,1,1,1,1` | 0.434 | 0.024 | 28.656 | 9.194 | 4.513 | 57.178 | pass | yes | 32.1548% | 28/49/134/13 | 0 |
| [8331](../records/20261209-achkrou-six-source-8331-768-a01/review.md) | `2,0.75,0.75,1,1,0.25` | — | — | — | — | — | — | **FAIL** (coverage violation from pool exhaustion) | **no** | — | — | — |
| [smoltalk09](../records/20261209-achkrou-mixture-smoltalk09-a01/review.md) | `2,2,1,1,1,0.9` | 0.463 | 0.026 | 30.406 | 9.757 | 4.774 | 54.574 | pass (in-job proof) | yes | 29.3858% | 29/48/121/9 | −2.77 |
| [tiny070](../records/20261210-achkrou-mixture-tiny070-a02/review.md) | `2,2,0.7,1,1,1` | 0.480 | 0.027 | 21.946 | 10.057 | 4.926 | 62.564 | pass (screen + admission) | yes | 28.6561% | 20/49/125/8 | −3.50 |
| [order-smol0999](../records/20261210-achkrou-mixture-order0999-a01/review.md) | `2,2,1,1,1,0.999` | 0.435 | 0.024 | 28.674 | 9.199 | 4.518 | 57.151 | pass | yes | 32.1707% | 27/46/148/9 | +0.02 |
| [tiny070-smol080](../records/20261210-achkrou-mixture-t070s080-a01/review.md) | `2,2,0.7,1,1,0.8` | 0.548 | 0.032 | 25.090 | 11.509 | 5.634 | 57.187 | pass | yes | 31.5369% | 37/48/139/5 | −0.62 |
| [meta050](../records/20261210-achkrou-mixture-meta050-a01/review.md) | `2,2,1,0.5,1,1` | 0.456 | 0.026 | 30.019 | 4.823 | 4.709 | 59.967 | pass | yes | 27.2636% | 15/32/131/13 | −4.89 |
| [order-tiny0999](../records/20261210-achkrou-mixture-ordertiny-a01/review.md) | `2,2,0.999,1,1,1` | 0.435 | 0.024 | 28.637 | 9.193 | 4.521 | 57.190 | pass | yes | 30.6444% | 29/36/143/11 | −1.51 |
| [tiny080-smol090](../records/20261210-achkrou-mixture-t080s090-a01/review.md) | `2,2,0.8,1,1,0.9` | 0.495 | 0.028 | 25.871 | 10.390 | 5.090 | 58.126 | pass | yes | 30.5341% | 30/43/125/14 | −1.62 |
| [tiny085-smol095](../records/20261210-achkrou-c2-t085s095-a01/review.md) (campaign 2) | `2,2,0.85,1,1,0.95` | 0.470 | 0.026 | 26.221 | 9.925 | 4.830 | 58.527 | pass | yes | 28.8711% | 24/41/138/6 | −3.28 |

Full mixture strings, unique rows and presentations per source, and checkpoint SHA256s are in each review. All
trained arms use 2.4116e18 FLOPs.

- **8331** (8:3:3:1-inspired). The `packing-proof` stage failed before any policy update with
  `Coverage policy violation: metamathqa_full row 22316 exceeds 1 presentations`. These weights shrink the pool to
  about 280M positions against about 394M needed. The native generator wraps its cursor before it declares
  exhaustion, so a capacity shortfall shows up as a coverage violation. This is a genuine capacity failure: the gate
  worked as intended, and there is no score.
- **smoltalk09.** Lowering chat share (57.18 → 54.57%) gave a lower score, driven mainly by Python Math (121).
- **tiny070, H1 (TinyGSM share is excessive).** Raising chat share to 62.6% and cutting TinyGSM to 21.9% gave −3.50pp.
  H1 is not supported.
- **order-smol0999 and order-tiny0999.** These are order replicates of the control mixture, with shares within 0.03pp.
  The three control-mixture runs scored 32.15 / 32.17 / 30.64 (mean 31.66, SD ≈ 0.88). From order alone, GSM8K
  spanned 36–49 and Python Math 134–148.
- **tiny070-smol080, H3.** Holding chat share constant while moving 3.6pp from TinyGSM to the curated sources gave a
  result at the replicate mean: no detectable effect.
- **meta050, H4 (MetaMath is harmful).** Falsified. GSM8K fell to 32/147 and Arithmetic to 15/200. This is the largest
  drop, about 5 replicate SDs.
- **tiny080-smol090, H5.** Above the predeclared 29.8% falsification bound, so H5 is not contradicted, but there is no
  improvement.
- **tiny085-smol095, C2-1 (campaign 2).** At chat share 58.53% with MetaMath share raised to 9.93%, the score was
  28.87%. That is below the predeclared 30.6 contradiction bound, so C2-1 is contradicted on one run. The planned
  second order variant was not run (see the stopping decision in the [search log](../achkrou-mixture-search.md)).

### Era-A mixture experiments (85 steps, baseline-04 parent, four sources)

Mixture order is GSM8K:MBPP:TinyGSM:SmolTalk, in epoch weights. No packing reports exist, so occupied shares are
**unknown**. The control is the baseline-04 SFT (5.9651%, 6/2/39/0). achkrou's same-configuration reproduction scored
6.8503%.

| Attempt | Mixture / change | Score | A/G/P/M | Status |
|---|---|---:|---|---|
| [sft-control-a01](../records/20261201-achkrou-sft-control-a01/review.md) | `4:8:1:1` reproduction | — | — | failed: W&B API key missing |
| [sft-control-a02](../records/20261202-achkrou-sft-control-a02/review.md) | `4:8:1:1` reproduction | 6.8503% | 10/5/38/0 | completed |
| [sft-math-a01](../records/20261202-achkrou-sft-math-a01/review.md) | `8:4:2:1` | 10.2501% | 4/10/60/2 | completed |
| [sft-code-a01](../records/20261202-achkrou-sft-code-a01/review.md) | `4:12:1:1` | 6.4245% | 5/5/33/3 | completed |
| [sft-balanced-a01](../records/20261202-achkrou-sft-balanced-a01/review.md) | `6:6:2:1` | 7.0349% | 2/3/48/1 | completed |
| [sft-math-heavy-a01](../records/20261203-achkrou-sft-math-heavy-a01/review.md) | `10:4:2:1` | 6.7850% | 1/8/38/2 | completed |
| [local-repeat-a01](../records/20261203-achkrou-local-repeat-a01/review.md) | `8:4:2:1` repeat | 9.8649% | 6/7/59/2 | completed |
| [local-tinygsm-up-a01](../records/20261203-achkrou-local-tinygsm-up-a01/review.md) | `8:4:3:1` | 10.0103% | 4/13/54/2 | completed |
| [local-tinygsm-down-a01](../records/20261203-achkrou-local-tinygsm-down-a01/review.md) | `8:4:1:1` | 6.5757% | 3/10/36/0 | completed; **archive deleted** |
| [local-mbpp-down-a01](../records/20261203-achkrou-local-mbpp-down-a01/review.md) | `8:3:2:1` | 8.1105% | 7/8/47/0 | completed; **archive deleted** |
| [local-longer-a01](../records/20261203-achkrou-local-longer-a01/review.md), [-a02](../records/20261203-achkrou-local-longer-a02/review.md) | `8:4:2:1`, 120 steps | — | — | failed: checkpoint write, home disk quota |
| [local-longer-compact-a01](../records/20261203-achkrou-local-longer-compact-a01/review.md) | `8:4:2:1`, 120 requested | 8.1149% | 2/7/49/2 | completed at **104/120** (data exhausted; truncated warmdown) |
| [local-mbpp3-tinygsm3-a01](../records/20261203-achkrou-local-mbpp3-tinygsm3-a01/review.md) | `8:3:3:1` | **10.6847%** | 5/8/63/3 | completed (best era A) |
| [local-mbpp3-tinygsm4-a01](../records/20261203-achkrou-local-mbpp3-tinygsm4-a01/review.md) | `8:3:4:1` | — | — | failed: disk quota while staging parent |
| [local-mbpp3-tinygsm4-a02](../records/20261203-achkrou-local-mbpp3-tinygsm4-a02/review.md) | `8:3:4:1` | 8.3402% | 3/7/52/1 | completed (ID reused; see review) |

Era-A observations, from single runs:

- Three mixtures with GSM8K weight 8 and TinyGSM weight 2–3 scored 9.9–10.7%: 8:4:2:1 (twice), 8:4:3:1 and 8:3:3:1.
  The control-like, code-weighted and balanced mixtures scored 6.4–7.0%, and Python Math accounts for most of the
  difference.
- Math weighting alone does not explain this. 10:4:2:1 scored 6.79%, 8:4:1:1 scored 6.58% and 8:3:4:1 scored 8.34%.
- Repeating 8:4:2:1 moved the score by 0.39pp. The identical-configuration baseline pair moved it by 0.89pp.
- The 8:3:3:1 result inspired the era-B "8331" mixture. That design could not be carried over, because the coverage
  policy makes it infeasible at 768 steps.

### Validation infrastructure (implemented and verified 2026-12-10, commit `988257b`)

`scripts/sft_mixture_screen.py` works in two stages around the unchanged native packer. It does not edit any
protected file.

1. **Stage A, `screen`** (`runs/kuma/screen.sbatch`, recipes `configs/experiments/achkrou-mixture-screen-0{1,2,3}-v1.json`).
   - **Native packing replay.** It replays the unmodified `scripts/chat_sft.py::sft_data_generator_bos_bestfit`
     for 768 steps, using `scripts.sft_scale_study.audit_packing` with the fixed-share tolerance removed. The
     tokenizer and data are the control's hash-pinned inputs.
   - **Physical-row limits.** Every consumed conversation is mapped to its physical `CustomJSON` row, through
     `TaskView` and duplicate copies. Presentations are then counted against the limits: GSM8K and MBPP at most 2,
     the others at most 1.
   - **Capacity and supervision checks.** Each check is re-derived independently of the observer: the stream never
     exhausts or wraps; compute, target and padding positions balance; there is nonzero supervision; all six sources
     are present; shares sum to 1; presentations equal packed conversations; and consumption never exceeds the
     available pool.
   - **Allocation measurement.** It records realized occupied shares, unique and repeated rows, and first-repeat
     positions per source.
   - **Proof output.** `metrics/screen/<name>.json` (schema `sft-mixture-proof/v1`) holds PASS/FAIL, the shares,
     coverage, prefix and full stream digests, and code/data/tokenizer identity hashes.
   - **Self-tests.** Each batch includes them. The control and smoltalk0.9 must reproduce their recorded unique rows
     exactly; the 8331, exhaust, over-limit and missing-source fixtures must fail.
2. **Stage B, `admit`.** This is a stage of every training recipe and runs before `sft`.
   - The Stage-A proof is a hash-pinned recipe input. Stage B checks the proof's status, mixture, horizon, loader
     config and limits.
   - It checks that the recipe's SFT flags equal the fixed control flags plus the mixture, and that official
     evaluation is used.
   - It checks the current code/data/tokenizer identity, and replays the first 8 native steps to reproduce the
     proof's stream digest.
   - After training, `check` re-runs `sft_coverage_study.check` against the proof and confirms the final checkpoint's
     `user_config`.
3. **CPU-only submission.** Kuma's QOS rejects GPU-free jobs (`QOSMinGRES`, confirmed with `sbatch --test-only`). The
   screen job therefore requests one L40S, sets `CUDA_VISIBLE_DEVICES=""`, and never trains. It submits with
   `sbatch --account=cs-433 --partition=l40s --qos=academic --export=ALL,RECIPE=…,ATTEMPT_ID=… runs/kuma/screen.sbatch`.
   The replay itself is CPU-only. A truly CPU-only Slurm submission is **not possible** under the current QOS.
4. **Verification.** There are 10 unit tests in `tests/test_sft_mixture_screen.py`, and all 151 repo tests pass. All
   three screening jobs passed their self-tests. All six trained arms passed admission in the GPU job and passed
   the post-run execution audit. This verifies the infrastructure only; it says nothing about model quality.

### Scientific conclusions

**Contradicted**
- H4 (MetaMath share is harmful): halving MetaMath cost 4.89pp.
- H1 (TinyGSM share is excessive): cutting TinyGSM while raising chat cost 3.50pp.
- Era B: the idea that the schedule could be improved by `init_lr_frac` 1.0 or warmdown 0.2. Neither gained.

**Supported, but weakly**
- Chat share near about 57% matters (H5): weakened. Every era-B arm with SmolTalk outside 57.2–58.1% scored
  27.3–31.2. Of the three arms inside 57.2–58.6%, two (31.54, 30.53) are close to the control-mixture runs, but the
  third, tiny085-smol095 at 58.53%, scored 28.87. Holding chat share alone does not protect the score.
- Every down-weighting from the maximal-coverage control `2,2,1,1,1,1` lowered the score: six arms, mean 29.38
  against the control-mixture mean 31.66.
- Era A: the GSM8K-8 / TinyGSM-2–3 mixtures beat the baseline mixture by about 3–4pp. Neighbouring weightings did
  not, so this is a narrow, single-run observation.

**Unresolved**
- Whether any mixture beats the control mixture. No arm exceeded the 30.64–32.17 replicate range. Under the coverage
  rules the control is the corner of the admissible space, so every alternative removes data.
- MBPP behaviour: 5–14 correct, with no consistent mixture dependence.
- Whether a longer era-A horizon helps. The only completed 120-step run was confounded.

**No claim here is statistically significant.** Each arm is one training run evaluated once. The evaluation SE is
about 1.7pp, and the training-order SD (n=3) is about 0.9pp. The 2026-12-10 candidates were chosen adaptively using
the same 638 validation problems, so the best scores are biased upward.

**Best results.** The best era-B score among achkrou's runs is 32.1707% (order-smol0999). That run uses the same
mixture as the control (+0.02pp), so it is not an improvement and is not promoted. The best distinct era-B mixture is
tiny070-smol080 at 31.5369% (−0.62pp). The best era-A score is 10.6847% (8:3:3:1), on the old lineage.

**Recommendation.** Keep the coverage768 control mixture and the 32.154762% working reference. Future SFT claims
should replicate each arm across training orders.

### Campaign 3 Phase A: Arithmetic tool use (2026-12-10, read-only)

[Report](../analysis/20261210-arith-tool-diagnostics/report.md), [numbers](../analysis/20261210-arith-tool-diagnostics/diagnostics.json),
script `scripts/arith_tool_diagnostics.py`. The analysis covers nine 768-step runs, plus the control's raw greedy replay.

- The calculator is available at inference: the engine executes `<|python_start|>expr<|python_end|>`.
- Decoding is greedy, so seed replicates of one checkpoint are identical.
- The control emits 0 tool calls on all 638 problems.
- Arithmetic failures are wrong computation in short prose. Extraction explains at most 3 of 172 control failures,
  and truncation explains 3–16 per run.
- 3-digit addition and subtraction are about 1% across runs.
- MBPP: about 17% of control failures are format-related. Most are assert failures, which is logic.
- Tool-call supervision comes only from GSM8K, about 0.061% of supervised tokens.
- Synthetic arithmetic training data is forbidden (README §8.3, "templated arithmetic"), so no such data was
  created. Awaiting independent scientific review.
- **Phase B′ (2026-12-10, CPU only).** The handout §7 (p. 11) fixed-file list does not include `scripts/chat_sft.py`, so
  loss weighting is allowed. The native-loader audit finds no masking, ID or format bug. At the decision point
  (`" = "` followed by a bare space) the model writes digits, which is what MetaMathQA and SmolTalk teach about
  50× more often than GSM8K calls.
- Implemented: optional `--tool-call-weight` (`nanochat/sft_weights.py`). It is normalized by the supervised-token
  count, the default path is unchanged, and it breaks six guard tests that pin `chat_sft.py`.
- amoussi's PT12-W4/W16 (4×/16× on `<|python_start|>`) left Arithmetic tool calls at 0/200, so the preregistered
  5× run is expected to give the "stays near zero" outcome. Waiting for the user's decision; no GPU job submitted.

### Campaign 4: native RL on the PT10-F1 lineage (2026-12-10)

Branch `rl/pt10f1-achkrou`; plan and results in [the study plan](../studies/rl_pt10f1_20261210.md); harness
`scripts/rl_campaign.py` (admission, raw-capture official evaluation, tool metrics). Start: amoussi's
PT15-F1 SFT768 (preregistered first run), re-evaluated in-job at 36.26% with outputs identical to the
original. Results: h10x10 37.29; m20 38.99 and 39.13 (repeat; mean 39.06, +2.80); m30 19.59 (code
collapse). Calculator calls stayed near zero throughout, so the hypothesis' tool-use mechanism is not
supported; the score gain from math-only 2e7 RL replicated once (nondeterminism-only repeat). Code RL
induced the MBPP visible-answer shortcut. All awaiting independent scientific review.

### Campaign 5: inline-result loss mask and fallback (2026-12-10/11)

Branch `exp/calc-mask-achkrou` (local, not pushed); [study plan and results](../studies/calcmask_20261210.md).
Parent amoussi's PT10-F1 step 5176, control SFT recipe (amoussi's runs 36.26 / 36.62%).
**Code location (as of campaign 5):** the code for `--mask-inline-results` and `--tool-call-weight` (and the campaign-5 admission/audit harness changes) lives on the local, unpushed branch `exp/calc-mask-achkrou` (last commit `4ce9171`), so the campaign-5 recipe JSONs refer to flags not present on this branch.

**Code location (updated 2026-12-11, branch `docs/report-achkrou`):** `--mask-inline-results` and `--tool-call-weight` now live in the ablation-only entry point `scripts/chat_sft_ablation.py`, so `scripts/chat_sft.py` stays identical to the control. The executed runs used the same code under the name `scripts/chat_sft.py` at commits `2130102` (campaign 3) and `9ee2aa7` (campaign 5). Their recipes and records are unchanged. With both features off, the ablation file equals the control byte for byte once the declared blocks are removed, and it gives identical loss and gradients on a fixed batch (`tests/test_chat_sft_ablation.py`, `scripts/report/ablation_identity.py`). To replay a campaign-5 recipe on this branch, replace the module `scripts.chat_sft` with `scripts.chat_sft_ablation` (this is what `tests/test_calcmask.py` does).

| Run | Attempt | Job | Commit | Configuration | Arith/GSM8K/PyMath/MBPP | Final | Calc. calls (A/G/P/M) | C_total |
|---|---|---:|---|---|---|---:|---|---:|
| 1 | `20261210-achkrou-c5-calcmask-a01` | 5268997 | `9ee2aa7` | control SFT + `--mask-inline-results=1 --tool-call-weight=4.0` | 36/52/150/12 | 35.39 | 0/225/0/0 | 2.4116e18 |
| 2 | `20261210-achkrou-c5-rep48-a01` | 5270088 | `516e95d` | SFT `gsm8k_full:4,mbpp_full:8,…` (declared deviation) | 47/50/138/7 | 33.55 | 0/12/0/0 | 2.4116e18 |
| 3 | `20261210-achkrou-c5-rl-rep48m20-a01` | 5270728 | `c2be1a7` | Run 2 + native RL 2e7 math, 0 code | 68/65/139/5 | 38.30 | 1/1/0/0 | 2.4325e18 |

- The calculator was **not** unlocked: Arithmetic calls 0, 0 and 1 out of 200. The mask made calls frequent inside
  GSM8K-formatted answers only (225 calls in Run 1).
- Declared deviations: six team guard tests pinning `chat_sft.py` fail on this branch (not edited); Run 2 exceeds the
  team's 2-copy cap (GSM8K 4, MBPP 8; per-row histograms recorded); no MBPP training-solution copies.
- No lineage beat 39.06%; Run 4 skipped; the best checkpoint stays campaign-4 m20r (39.13%).
- All awaiting independent scientific review.

### Status after campaigns 1–7 (achkrou, 2026-12-11)

All results below are awaiting independent scientific review; scores are single official evaluations (638 problems).

| Campaign | What was tested | Best result | Outcome |
|---|---|---:|---|
| 1–2 | SFT mixture down-weightings (era B) | below control | no mixture promoted |
| 3 | calculator diagnostics (CPU) | — | model never calls the calculator on Arithmetic |
| 4 | native RL from PT10-F1 control SFT (amoussi's base) | **39.13** (m20r; mean 39.06 with m20) | **best lineage** (+2.8 over 36.26) |
| 5 | inline-result loss mask; GSM8K×4/MBPP×8 SFT; RL on it | 38.30 | calculator not unlocked |
| 7 | math RL 2e7 on amoussi's full-budget F1 base (PT16-D) | 36.42 | longer pretraining did not carry through |

- **Recommended candidate:** campaign-4 m20r, `20261210-achkrou-c4-rl-m20r-a01` step 418, SHA256
  `ef939a2a4c5eb3be225f3293f4da950269c7d720d9c0eb66cb2bea69f1d2977d`, lineage amoussi's PT10-F1 (5176 steps) →
  control SFT768 (PT15-F1) → native math RL 2e7, C_total 2.4326e18 (81.09% of B).
- **Attribution:** the 32 → 36% step is amoussi's pretraining (F1); our contribution is RL (36.26 → 39.06 mean).
- **Not yet done for the candidate (as of campaign 7):** `runs/experiment.sh` from scratch, `make_submission`, `evaluate --submission`. Done in campaign 8 (2026-12-11): full rerun `20261211-achkrou-c8-full-a01` reproduced within noise (see Campaign 8 below).
- **Branches:** campaigns 4 and 7 docs/recipes are pushed (`rl/pt10f1-achkrou`, `pt/pt10f1-fullbudget-achkrou`);
  campaign-5 code (`--mask-inline-results`, `--tool-call-weight`) stays on the local branch `exp/calc-mask-achkrou`.
- **Backups (home, SHA256-verified):** campaign-4 m20/m20r and PT15-F1 copies; PT16-D base+SFT
  (`20261210-pretraining-pt16-d-a01`); campaign-7 RL (`20261211-achkrou-c7-rl-pt16d-a01`), all under
  `~/cs433-llm/backups/`.

### Campaign 7: full-budget pretraining → control SFT → math RL (2026-12-11)

Branch `pt/pt10f1-fullbudget-achkrou` (pushed); [study](../studies/fullbudget_pt10f1_20261211.md). The survey found
amoussi's PT16-D (full-budget F1, job 5259861), so no pretraining was launched; one GPU job ran math-only RL 2e7 on
its control SFT768.

| Checkpoint | Job | Arith /200 | GSM8K /147 | PyMath /200 | MBPP /91 | Final | Calc. calls (A/G/P/M) | C_total |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| PT16-D base 6480 (amoussi) | 5259861 | — | — | — | — | not scored | — | 2.6291e18 (87.64%) |
| PT16-D control SFT768 (amoussi) | 5259861 | 39 | 61 | 140 | 11 | 35.77 | — | 2.9407e18 (98.02%) |
| **RL m20 on PT16-D (`20261211-achkrou-c7-rl-pt16d-a01`)** | 5271763 | **59** | **62** | **126** | **10** | **36.42** | 0/5/0/0 | 2.9615e18 (98.72%) |
| PT10-F1 control SFT f1 / f1r (amoussi) | — | 49 / 56 | 48 / 52 | 145 / 142 | 14 / 11 | 36.26 / 36.62 | 0/5/0/0 (f1) | 2.4116e18 (80.39%) |
| RL m20 / m20r on PT10-F1 (campaign 4) | 5266733 / 5267192 | 51 / 50 | 56 / 59 | 154 / 152 | 14 / 14 | 38.99 / 39.13 | — | 2.4326e18 (81.09%) |

- Not a new best: 36.42 vs 39.06 (campaign-4 mean). Calculator in pretraining: forbidden (handout §7 rule 2;
  `prepare_data` catalog check). Campaign closed after 1 of 8 GPU jobs; awaiting independent scientific review.

### Campaign 8: documentation, report material and reproducibility (2026-12-11)

Branch `docs/report-achkrou`, which consolidates campaigns 1–7 (records, recipes, docs and the campaign-3/5 code as the ablation-only entry point `scripts/chat_sft_ablation.py`; `scripts/chat_sft.py` stays the control). No experiment aimed at the score.

- Report material: [`../report/README.md`](../report/README.md). Every number is produced by `scripts/report/*` from committed records, ledgers, outputs and manifests.
- Noise: SE ≈ 1.75 per checkpoint. Paired bootstrap: PT10-F1 vs control SFT +4.10 [+0.63, +7.60]; RL m20r vs its start +2.87 [−0.04, +5.74]. Replicate SDs 0.88 (control SFT), 0.25 (PT10-F1 SFT), 0.10 (RL, same seed).
- Decontamination re-check with the unchanged `scripts/decontaminate.py` on the exact SFT/RL training files: 0 flagged.
- `chat_sft_ablation.py` with its features off: byte-identical to the control after removing the declared blocks, and identical loss and gradients on a fixed batch (`tests/test_chat_sft_ablation.py`).
- Reproducibility: [`../report/reproducibility.md`](../report/reproducibility.md). GPU jobs: tiny a01 (clean-tree check), a02 (tokenizer needs 4 FineWeb shards unless `--smoke-test`) and a03 (SFT saves step N−1 with a single micro-step) failed on tiny-mode configuration. a04 passed end to end. Full rerun a01 (job 5273567, 8 h 44 min) passed all six `compare_rerun` checks: fingerprints 11/11, tokenizer, ledger (pretraining/SFT identical, RL rel. diff 6.5e-5), score 39.45 vs 39.13 (Δ +0.32, 95% CI [−3.04, +3.62]), no collapse, packaging `status: OK, within budget`. Package backed up to `~/cs433-llm/backups/20261211-achkrou-c8-full-a01/` (SHA256 verified). Repackage with the corrected data card before submission.
- Process slip: commit `13149f0` was made while `tests/test_kuma` failed (missing team log directive in `runs/kuma/reproduce.sbatch`). It was fixed in `14b769b`; later commits are gated on the test exit code.

### Campaigns 1–4 at a glance (achkrou, 2026-12-09 → 2026-12-10)

- **Campaigns 1–2, mixture tuning (era B, 768-step SFT of webmathcode-01 step 5176).** Every run, mixture,
  occupied share, subset count and score is in the era-B mixture table above and in each `review.md`. The control
  `2,2,1,1,1,1` already uses every row the coverage rules admit, so every alternative is a reduction; all six
  down-weightings scored below the control-mixture mean (29.38% vs 31.66%). No mixture was promoted.
- **Campaign 3, calculator diagnostics (CPU only).** The calculator is available at evaluation and decoding is
  greedy, yet the control makes 0 tool calls on 638 problems; Arithmetic failures are wrong mental arithmetic;
  MBPP failures are mostly not format. Tool-call supervision exists only in GSM8K (≈0.06% of supervised tokens)
  and the loader has no masking bug. The competing signal: `" = <number>"` occurs ≈921k times per pass in
  MetaMathQA and ≈561k in SmolTalk, against ≈22.5k GSM8K calculator calls. The synthetic arithmetic-data plan was
  cancelled under README §8.3. `--tool-call-weight` was implemented (`sft/arith-tool-achkrou`, `2130102`);
  amoussi's 4× and 16× weighted runs (unreviewed) still made 0/200 Arithmetic calls.
- **Campaign 4, native RL on the PT10-F1 lineage.** Lineage: PT10-F1 pretraining (amoussi) → control-recipe SFT768
  (amoussi, 36.26%) → math-only RL (achkrou). Four runs, full metrics in the study plan and reviews; best mean
  39.06% (38.99 / 39.13); 3e7 math RL collapsed code (19.59%); code RL induced the MBPP visible-answer shortcut;
  the calculator mechanism is not supported (Arithmetic 0/200 calls everywhere); gains came from GSM8K and
  Python Math.

**Attribution.** The rise from the original 32.15% control to 36.26% comes from amoussi's PT10-F1 pretraining
(and amoussi's control-recipe SFT on it), not from achkrou's work. achkrou's contribution in campaign 4 is the RL
stage: 36.26% → 39.06% (mean of 38.99 / 39.13). The two 2e7 runs share RL rollout seeds and problem order, so
their agreement reflects GPU nondeterminism only, not training-seed variance.

**Durable backups (2026-12-10, home `/home/achkrou/cs433-llm/backups/`, SCITAS home is backed up; files read-only, every file
SHA256-verified against its scratch source, see `SOURCE_SHA256SUMS` / `VERIFY.txt` in each folder):**

| Checkpoint | Backup folder | Weights SHA256 |
|---|---|---|
| Campaign 4 Run 3 m20r, RL step 418 (39.13%) | `/home/achkrou/cs433-llm/backups/20261210-achkrou-c4-rl-m20r-a01/` | `ef939a2a4c5eb3be225f3293f4da950269c7d720d9c0eb66cb2bea69f1d2977d` |
| Campaign 4 Run 2 m20, RL step 421 (38.99%) | `/home/achkrou/cs433-llm/backups/20261210-achkrou-c4-rl-m20-a01/` | `e89764fb465ef6d039e093756187fd1a505af8e420ca46f427acaac973a03a08` |
| amoussi's PT15-F1 SFT768 start (36.26%), our read-only copy | `/home/achkrou/cs433-llm/backups/20261210-pretraining-pt15-f1-a01/` | `44f5f036ab3bf11484fe745282324b53631008769646ce1c7e86b1ff1ca3ea05` |

Each folder holds the weights, `meta_*.json` (which carries the cumulative compute ledger), tokenizer, recipe,
run/artifact indexes and the evaluation outputs. No optimizer state exists for these checkpoints (native RL
saves weights only; amoussi's import had none). amoussi's originals were not touched.

All of the above: **awaiting independent scientific review.**

### Missing evidence and discrepancies

- Era-A tinygsm-down and mbpp-down: the recorder archives were deleted, leaving only saved `final.json` files. Their
  source commit and checkpoint hashes are unknown.
- Attempt-ID reuse: `20261203-achkrou-local-mbpp3-tinygsm4-a02` was used by both failed job 5190458 (home) and
  executed job 5190514 (scratch). `20261203-achkrou-local-longer-a02` was submitted twice; the first submission
  created no attempt directory.
- Era-A 120-step runs declared an 85-step budget plan (C_SFT 3.449e16), which does not match the requested 120 steps.
  The completed run actually performed 104 steps.
- The era-B recipes for lr10, warmdown02 and 8331 live only on branches `backup/achkrou-before-warmdown-reset` and
  `backup/achkrou-old-mixture-work`. Their source commits are not ancestors of this branch.
- A "TinyGSM 0.9" experiment was **not executed**. No recipe, job or record exists. The closest runs are tiny070,
  tiny080-smol090 and order-tiny0999 (weight 0.999).
- W&B summaries were not cross-checked. The local JSON is authoritative.
