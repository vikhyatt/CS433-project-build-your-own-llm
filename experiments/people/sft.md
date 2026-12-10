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

## achkrou SFT mixture search (six runs), 2026-12-10

[Log and final report](../achkrou-mixture-search.md). The CPU native-packing screen and the pinned-proof admission
gate are `scripts/sft_mixture_screen.py`. Same parent/LR/schedule/768/full638 as the coverage768 control; only the
mixture changed. Scores: tiny070 28.66, order-smol0999 (control replicate) 32.17, tiny070-smol080 31.54,
meta050 27.26, order-tiny0999 (control replicate) 30.64, tiny080-smol090 30.53. The control mixture remains best
(replicate mean 31.66, SD 0.88). Not promoted. Awaiting independent scientific review.
