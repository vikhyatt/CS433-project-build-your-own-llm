# Data contributor summary

**16 December report integration complete:** All six confirmation children now appear in the report:107 full endpoints, seven vector figures, all11 pointwise paired intervals and calculator-use analysis. The pre-RL selection advantage repeats on both saved SFT parents;20M post-RL selection and10M-versus20M dose contrasts remain uncertain. Short finishing120 drops5.07 points before RL. Main text stays four pages; full PDF14 pages, zero compile warnings. Selected51.401949% checkpoint unchanged. [Analysis](../final_handoff/ablation_analysis_20261216.json), [report source](../report/main.tex).

**16 December completed ablations:** All six jobs5343905–10 completed successfully. Final short/general scores: second SFT parent49.5662/46.2769%;10M mathRL51.0561/47.3961%;finishing120+20M RL49.3205/48.3466%. Full638/default settings, subset numerators and budget ledgers pass;108 locally indexed compact files and6 archive anchors match. [Complete counts, budgets and checkpoint hashes](../final_handoff/ablation_status_20261216.json). Full paired analysis, report integration and independent review remain pending. Selected51.401949% package unchanged.

**16 December report audit:** All97 full endpoints pass stricter numerator, aggregation, decoding and ledger checks;64 evidence sources are hashed. New score decomposition shows arithmetic contributes more than the entire gain for F1/F1r, with six fewer GSM8K successes for F1r versus directRL. Clarified regex and training-repeat limitations. Nine regression checks pass; two published paired intervals exactly reproduced. No new candidate result;5343905–10 still pending QOSGrpGRES. [Progress](../final_handoff/PLAN.md).

**16 December submission follow-up:** The original four a01 children failed before their first stage because raw file hashes were supplied instead of recorder tree hashes; evidence is retained. Corrected inputs passed against15 real sources and fresh smoke5343904 passed all six stages. Six bounded children5343905–10 are pending QOSGrpGRES, with zero runtime: second-SFT-parent confirmation,10M native math-RL dose, and saved finishing120 versus60. No new quality result or selected-checkpoint change. The report now includes matched-source likelihood diagnostics and three trace-checked failure illustrations. [Study](../studies/submission_confirmation_20261215.md), [plan](../final_handoff/PLAN.md).

15 December: Four bounded submission-mechanism ablations queued behind fresh smoke5342141: F1r matched short/general5342142/43 and F1 native10M math-RL dose5342144/45. No results yet; selected RL438 package unchanged. [Study](../studies/submission_confirmation_20261215.md).

**15 December submission integration:** Completed the canonical-split/length-matched GSM finishing ablation. Short46.0763% versus general40.4163% beforeRL;48.9368% versus47.0065% afterRL. Both on exact original F1 SFT768 parent. The final RL438 package independently reproduces51.4019%. Report now includes the completed study and refined figures. [Plan](../final_handoff/PLAN.md).

**13 December PT25 independent audit:** [report](../analysis/20261213-pt25-audit/report.md). Colleague short finals51.4019%/50.9818% at81.19%B. Read-only job5312886 completed; both638-problem canonical replays match every answer/correctness label. No policy training/reference promotion. Full submission reconstruction pending; internal split and stricter team-protocol qualifications documented.


**12 December F1 reproduction/scale study:**
[design and reproducibility](../studies/f1_sft_rl_20261212.md),
[frozen spec](../../configs/studies/20261212-f1-sft-rl-v1.json).
User chose faithful F1 rebuild because original colleague files are unreadable.
Rebuild5176 ->fresh controlSFT1109 ->native20M math RL; parallel scaled PT5863
->same SFT1109 ->20M math RL (~94.99%B). Only faithful reproduction permits its
historical code<=3 passes; scaled code<=2, web/math first pass. Exact original
six-source SFT fingerprints, optimizer loading/LR0.8/packing remain fixed.
Submitted: smoke5284085, prep5284086, F1-PT5284087, scaled5284088, SFT1109
5284089, RL5284090/5284091. Smoke pending priority; descendants pending dependency.
[Receipt](../launches/20261212-vagrawal-f1-01.json).35 local/19 Kuma preflight checks
passed; GPU smoke/preparation and scientific review pending; no policy results.
The rebuilt parent changes realization as well as horizon versus historical F1;
do not label it an isolated same-checkpoint duration test.

**Late live loss update,4750:** [curves/table/limits](../analysis/20261208-codecap-losses-late.md).
Current70 trainEMA1.6838/BPB0.8543,75 trainEMA1.6772/BPB0.8490; earlier combined
1.6354/0.8576. Recent-window training means also higher for current models; own
validation continues down. Small mixed-BPB differences are not common-data quality
gains or official task results. Source mix/repetition and LR progress differ.

**Live loss comparison at native2250:** [curves and limits](../analysis/20261208-codecap-losses.md).
Current70 CE1.8823/BPB0.9595; current75 CE1.9263/BPB0.9518; old combined
CE1.9017/BPB0.9648. Own-mixture validation continues improving. Mixed validation
is not a fixed benchmark; source composition and LR-horizon progress differ.
Training CE is a last-microbatch EMA, validation is bits/byte; no direct gap or
quality ranking. No new policy/evaluation result or checkpoint promotion.

**Code-cap scheduling recovery:** [receipt](../launches/20261208-codecap-scheduler-recovery.json).
Preparation5233394 passed all scientific stages and archive/export checks, then
failed on supplemental W&B artifact-upload timeout. Initial model submissions
5233395/5233396 cancelled before execution (zero runtime/no attempt output).
After full prep/source/archive verification, first model executions resubmitted
as5233633/5233634; both RUNNING initialization. Reserved experiment IDs,
frozen parameters and sourcef4a94bf unchanged; no training work lost or rerun.
Original failed/cancelled history retained; no quality result yet.

**8 December fixed-code study submitted:** [receipt](../launches/20261208-vagrawal-codecap-01.json).
Models5233395/5233396 (PT70/75%B +same controlSFT768) wait on shared prep5233394,
which waits on fresh smoke5233393 RUNNING. Both FLOP checks passed; full smoke
in progress. FineWeb14%B fixed; identical maximal safe code quota under native
two-pass cap; residual unique FineMath. Totals80.3869%/85.3773%B;40 tests pass
locally/Kuma; no results yet. Earlier contract jobs stay held.
[Study](../studies/codecap_two_pass_20261208.md).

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


Owner: **Vikhyat Agrawal**. Stable owner slug: `vagrawal`.
Scope: pretraining data; see [ownership contract](../baseline.md).
Last updated: 2026-12-03. Baseline 20261130-vagrawal-baseline-04-baseline-a01 has been measured; independent review pending.

## Current findings

**Follow-ups completed (2026-12-03):** [results](../studies/sft_followup_2026-12-03.md#completed-results). All five jobs COMPLETED/exit0:0, all protocol/archive stages passed. Long1109 scores32.2259%, MetaMath/Magicoder768:31.1504%, TinyGSM768:28.7709%, versus32.1548% control. Long +0.071pp is inconclusive; both mixture point estimates lower. Full638 original outputs/logs/lineages checked;190 compact hashes verified; paired intervals recorded, training variance excluded. No relaunch; independent scientific review pending.

**Follow-up progress (2026-12-03):** [snapshot](../launches/20261203-vagrawal-sftfollow-01.json). Smoke5187076 and mixture prep5187077 completed/exit0:0; actual source-share/row-coverage audits passed. All policy input/budget/FLOP gates passed. Running: long5187078 at490/1109, MetaMath/Magicoder5187079 at77/768, TinyGSM5187080 at76/768. No final official accuracy yet; long bpb0.3364 at400 is diagnostic only. No new jobs submitted.

**Follow-ups submitted (16:15CET,2026-12-03):** [receipt](../launches/20261203-vagrawal-sftfollow-01.json). Three independent same-base SFT jobs:1109 steps5187078 (~85%B), MetaMath/Magicoder7685187079 and TinyGSM7685187080 (~80.39%B). Fresh smoke5187076 gates all; prep/actual fractional-packing audit5187077 gates the two variants.35 tests passed locally and on Kuma, sealed long proof and expanded commands validated. Initially PENDING Priority/Dependency; no new quality result or scientific sign-off.

**Three authorized follow-ups (2026-12-03):** [design/protocol](../studies/sft_followup_2026-12-03.md). Same original base5176 weights+optimizer for independent1109-step exact coverage mixture (~85%B) and two768-step MetaMath/Magicoder or TinyGSM variants (~80.39%B). Fresh smoke gates all; separate actual native fractional-mixture/physical-row audits gate the two variants. Unchanged native training/optimizer/evaluation and source fingerprints. Large source rows<=1, GSM/MBPP<=2. Not a resume of the zero-LR768 SFT policy; native horizon changes LR normalization. No result yet; independent review pending.

**Pretraining repetition audit / next designs (2026-12-03):** [audit and proposals](../studies/sft_coverage_correction_2026-12-03.md#pretraining-repetition-audit-and-next-step-proposals). Seven of eight completed pretraining roots remain in source pass1; code-heavy30/20/20 cycles CodeParrot only after the full allowed470278-file pool. First-pass traversal is not semantic uniqueness or full-tail coverage. New768/1109 change parent as well as horizon; new held-out SFT bpb keeps improving. Recommend modest768-step mixture ablations within unique-pool limits (Magicoder about6.5% maximum), then matched-parent duration and complete-code tests. Targets are proposals, not packed-admitted recipes; no new jobs submitted.

**Coverage correction completed (2026-12-03):** [completion/results](../studies/sft_coverage_correction_2026-12-03.md#completed-results2026-12-03). All five jobs5185042–5185046 COMPLETED/exit0:0; all recorder stages, wrappers and official evaluations passed. Corrected384/768/1109 scores25.3798%/32.1548%/31.5108%, total budgets75.1937%/80.3869%/89.9890%. Native replay reports zero larger-source repeats and approximately34%/69%/99% pool coverage; GSM/MBPP bounded at2. 181 compact hashes checked locally; archive anchors checked on Kuma. Queue is empty because work finished; no relaunch. Observed scores only, fresh paired comparison and independent scientific review pending.

**Coverage correction queued (12:08CET,2026-12-03):** [receipt](../launches/20261203-vagrawal-coverage-01.json). Smoke5185042; full uncapped prep/audit5185043; corrected SFT384/768/1109 jobs5185044/5185045/5185046 wait on successful gates. Source619043d, cs-433/l40s/academic, mandatory W&B, cached base parents. Local29 tests and cluster20 SFT tests passed; actual smoke/prep/quality not yet measured.

**Coverage-first correction (2026-12-03):** [study/protocol](../studies/sft_coverage_correction_2026-12-03.md). Earlier SFT384/768/1109 scaled repetitions of capped pools, not full-catalog coverage; this was the wrong scaling design for the user's intent. Preserve old evidence as exposure controls. User accepts changed proportions and bounded small-source repeats: uncapped larger sources once, GSM/MBPP at most twice; actual packed-row novelty and full-catalog gates mandatory. First redo set is matched384/768 plus cached75%-parent1109, with smoke/prep gates and no new pretraining. Supplementary Python/parent/filter sweeps remain old-protocol results until redesigned. No corrected score yet; independent review pending.

**Basic follow-up diagnostics (2026-12-03):** [report](../analysis/20261203-sft-quality-basic-diagnostics.md). Four complete638-answer cohorts/log hashes checked; no new inference/training. Scale90 has a widening native SFT generalization gap and greater repeated exposure to fixed pools; it gains34/loses45 Python-math answers. Code-heavy parent's code gains offset math losses. Wrong numbers and failed valid-syntax programs dominate; raw stopping/runtime categories were not remeasured. Prioritize a controlled unique-SFT-data test and diagnostic checkpoint trajectories, not blind extra repetition; these are recommendations, not submissions. Magicoder retry5183258 still RUNNING at26:02 elapsed. Independent scientific review pending.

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


Measured baseline: `20261130-vagrawal-baseline-04-baseline-a01`. Shared control promotion awaits independent review.
Highest observed data-track score with original SFT: basic filtering15.154% (gain inconclusive), versus original Web+Math+Code14.060%; Web+Math leads math at 7.852% family score. Independent review pending. Total allocated GPU time through baseline-04: 3.92056 hours.

### Latest handoff

**Four-model diagnostics:** [detailed saved-evidence analysis](../analysis/20261202-four-model-diagnostics/report.md).
Scale85/Filter finished14.529%/15.154%, gains inconclusive. SFT768 newly solves65
old Python-math failures,59 previously wrong numeric assertions; gains largely
semantic rather than syntax. Three-digit arithmetic and general-code contracts
remain weak; many individual successes regress. Job5171641 completed all stages (9m46s); zero final-replay drift and all code
results reproduced. [Completed diagnostics](../analysis/20261202-four-model-diagnostics/completed_diagnostics.md):
SFT768 has only15/638 cap hits; MBPP73/85 failures are wrong results/runtime
errors. Its aggregate score rises20.36% ->25.95% across200 ->768 despite
worsening held-out bpb. General-code checkpoint counts fluctuate7/1/3/6.
No new training. Independent scientific review pending.

**Completed separate SFT study:** [report](../analysis/20261202-sft-scaling/report.md).
384/768 new SFT updates score23.047%/25.951% from the same three-source pretraining
parent, total75.19%/80.39% B. Old14.060% comparison changes mixture+duration;
new-horizon gap+2.90pp remains inconclusive. MBPP still weak; held-out bpb worsens
late in768. Keep original SFT fixed in active scale85/filter DATA experiments.
No new training jobs launched from this results report.

**New authorized data study:** [scale85 and basic filtering](../studies/pretrain_scale_filter_2026-12-01.md). Both use original85-step four-source SFT, not the six-source SFT study. Scale85 adds FineMath exposure with web/code positions held approximately fixed, total 84.9986%; basicfilter changes only FineWeb selection at matched71.1500% total. Design/launch preparation; no measured new quality.

**Separate user-authorized SFT study:** [six-source scaling](../studies/sft_scaling_2026-12-01.md), owned by vagrawal under SFT rather than the fixed-SFT data track. Two horizons384/768 from the same Web+Math+Code pretraining parent. This does not alter historical data-study controls.

**Answer forensics:** [saved-answer analysis](../analysis/20261201-answer-forensics/report.md).
Both models produce parseable numbers on all 347 math items and the expected
function on every syntactically valid code item. Syntax failures account for only
18 code answers per model; valid-but-wrong programs dominate. Both score 0/68 on
three-digit addition/subtraction and 0/25 on negative-result arithmetic. Repeated
assignments, growing identifiers and incomplete return behavior also occur.
Raw replay now matches all 638 original outputs/correctness labels for both models;
all 582 code execution outcomes reproduce. Readable explanations often contain
false calculations, wrong relationships and unnecessary extra steps. All 291 code
answers per model have fences; most GSM answers use markers/calculators. Caps affect
45/638 and 33/638 responses, so they are a secondary failure mode. Diagnostic
5166637 failed only in the final SFT profiler (Unicode line splitting); successful
stages are retained. Profile-only retry 5167029 completed: 74.31% supervised positions, 1.334% padding,
85 updates reproduced. Nominal assistant-target pool is 78.90% SmolTalk and 1.05%
MBPP. Only SmolTalk truncates (42.57% of its conversations); GSM/MBPP/TinyGSM do
not. This motivates controlled SFT allocation checks, not a causal conclusion. No
new training; combined diagnostics 0.09333 allocated GPU-hours.

**Completed mixtures:** [full report](../analysis/20261201-mixtures/report.md).
Web+Math **13.201%**, Web+Math+Code **14.060%**, versus FineWeb-8 8.371%.
Both improve every subset against the web-only scale run; actual budgets 69.31%
and 71.15%. Source allocations match plans; all sources stayed in epoch 1.
Web+Math leads math; code-including recipe leads code/overall. Their 0.859 pp
overall gap is inconclusive (paired-problem interval -2.19..+3.86 pp, excluding
training variability). Same tokenizer/model/SFT and full 638 official evaluation.
Final SFT step 85 selected for both; independent review pending.

**Deduplication assessment:** [evidence and audit plan](../analysis/20261201-dedup/report.md).
The standard pipeline already removed whitespace-normalized whole-document
duplicates across each source's shards: 4070/4188430 (0.0972%) for baseline,
16565/8363014 (0.1981%) for FineWeb-8. Remaining near-duplicate/consumed-token
burden is unmeasured. Worth a cost-bounded profile before another training run;
no deduplication benefit or remaining token fraction is claimed. Audit only active
training sources, not overlapping tokenizer-only aliases. Preserve original text,
fixed tokenizer, official evaluation and protected pipeline.

**Scaling audit:** [full assessment](../analysis/20261201-scaling/report.md) and
[loss/schedule graph](../analysis/20261201-scaling/loss_and_schedule.png). Both
models: 286.26M total /110.10M repository scaling params; 12->24 positions per
scaling param (4.62->9.23 per total param), batch 524288, updates 2520->5040.
Web bpb falls 2.8% with 2x pretraining; no observed plateau, no measured frontier.
Batch optimum/gradient noise and SFT label density/truncation are unmeasured.
Prioritize domain-mixture results and SFT diagnostics before more pure-web scale;
SFT/pretraining optimization changes belong to their owners. No new jobs started.

**Interpretation update:** the 8.371% FineWeb-8 score falls inside the README's
5.95%/8.87% baseline examples at half the compute. The pure-web scaling study is
**inconclusive on downstream compute benefit**: one local baseline/variant pair
and a problem-level bootstrap do not establish training repeatability. Preserve
the observed score/loss changes; await the current mixtures before further web
scaling. [Revised assessment](../analysis/20261201-fineweb8/report.md).

**Current launch:** [parallel mixture retry 02](../launches/20261201-vagrawal-parallel-mixtures-02.json). Smoke 5162776 -> shared prep 5162777 -> independent model jobs 5162778 (web/math) and 5162779 (web/math/code). Attempt suffix a02; smoke passed in 5m30s, shared prep released, model results pending. First smoke failed on metric-directory creation; fixed with a regression test (41 tests pass in the pinned environment). Eight-shard job 5160635 completed: 8.371% final (+2.406 pp). Shared prep 5162777 completed; both mixture model jobs completed successfully (13.201% and 14.060%). [Study](../studies/parallel_mixtures_2026-12-01.md).

**Earlier user decision:** replace the interrupted fixed-corpus run with
`20261201-vagrawal-fineweb8-01`: eight shards, 5040 steps, first pass only.
Existing tokenizer/SFT stay fixed; no cancelled weights are reused.

- **Measured baseline: 5.965%**, all 638 problems; 1.056904e18 FLOPs (35.23% B).
  [Full assessment](../analysis/20261201-baseline04/report.md) includes README
  comparison, lineage/score audit, loss curves, error analysis and uncertainty.
- README headline is 8.87%; its other reported run is 5.95%. Our procedure/budget
  match, but the headline score is not reproduced. Math and MBPP remain weak.
- Held-out web loss is still improving late; no completed source repeat observed.
  This motivates the user-authorized 5040-step exposure study, with all other
  training/evaluation settings fixed. The replacement eight-shard study adds unique documents; see its override below.
- User accepted scratch bulk storage on 2026-12-01. Retain home/Git logs and compact
  records; scratch weights/data are temporary and not backed up. Existing home
  backups remain unchanged. New run status is recorded in its launch receipt.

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

## Kuma plan

See [cluster runbook](../kuma.md) and [study plan](../studies/data_scaling_2026-11-30.md).
First: debug smoke, exact baseline data/tokenizer preparation, baseline model and
full official evaluation, all under `cs-433` / `l40s` / `academic` and logged to
W&B. Next: 2x pretraining exposure, conditional on baseline findings. The baseline's measured result and pending review are linked below.

Submission snapshot: [launch receipt](../launches/20261130-vagrawal-baseline-01.json).
Smoke `5134410` and dependent baseline `5134411` were accepted by Slurm on
2026-11-30 at source `9df2ffd`. No completed result was available at submission.

## Outcome update: 2026-11-30

- [Smoke evidence](../records/20261130-vagrawal-baseline-01-smoke-a01/review.md): passed in 4m48s; diagnostic cumulative training compute 1.984316178432e13 FLOPs.
- [Baseline preparation failure](../records/20261130-vagrawal-baseline-01-prep-a01/review.md): stopped after repeated disk-quota errors; shared course fileset is full. No baseline model trained or evaluated.
- Allocated exploration usage across these two jobs: 465 seconds = 0.129167 GPU-hours on one L40S. This includes setup and failed downloads.
- Storage selected and migrated; see the update below. The 2x exposure study remains unsubmitted.

## Storage migration: 2026-11-30

User selected personal home and scratch. Code, environment, Slurm logs, telemetry
and verified archives are under `/home/vagrawal/cs433-llm`; active data, checkpoints
and caches are under `/scratch/vagrawal/cs433-llm`. See the
[relocation map](../relocations/20261130-work-to-home-scratch.json) for the old smoke
and quota-interrupted attempt. Historical hashes and raw provenance are unchanged.
The retry uses a new pipeline ID and must pass a fresh smoke with the storage
profile. No full baseline score is available yet.

## Quota-check correction

The home/scratch retry smoke `5135091` failed before training; baseline `5135092`
was automatically cancelled. [Incident](../incidents/20261130-kuma-quota-check.md)
records the compute-node permission restriction and diagnostic job `5135215`.
The fix uses fresh frontend quota metadata. Next: a new smoke-gated baseline
attempt. Full scores and baseline checkpoint remain unavailable; 2x is unsubmitted.

## Corrected retry submission: 2026-11-30

[Submission receipt](../launches/20261130-vagrawal-baseline-03.json): source
`000b558`, smoke **5135945** pending priority; baseline **5135946** pending
`afterok:5135945`, as checked immediately after submission. These are queue states,
not completed training. Both request one L40S under `cs-433` / `academic`.
The 22 workflow/storage tests passed locally and in the pinned Kuma environment.
Home quota headroom was 72.84 GiB; the frontend quota publisher was started.
No full baseline metric is available. The 2x study remains unsubmitted.

## Baseline-03 outcome and baseline-04 design

- [Smoke](../records/20261130-vagrawal-baseline-03-smoke-a01/review.md) passed (job 5135945, 336 seconds).
- [Preparation](../records/20261130-vagrawal-baseline-03-prep-a01/review.md) succeeded; fixed-tokenizer and data hashes are pinned for reuse.
- [Baseline](../records/20261130-vagrawal-baseline-03-baseline-a01/review.md) stopped at prefill FLOP validation (-7.31% estimate error), before training. Job 5135946 allocated 2923 seconds including preparation.
- Cumulative allocated exploration time through baseline-03: 3739 seconds = 1.03861 GPU-hours; this includes failed jobs and preparation, not GPU utilization. Diagnostic training across smoke-01 and smoke-03 totals 3.968632356864e13 FLOPs; no baseline weights exist.
- Baseline-04 is a shared accounting correction, not a data ablation. Only prefill estimation changes; actual model operations, training estimate, all training/evaluation arguments, data and tokenizer stay fixed. Both official FLOP sizes and a fresh end-to-end smoke must pass before training.
- Estimated baseline training budget remains 1.0569037913889178e18 FLOPs (35.23%); admission reserves the existing eight-hour one-L40S job ceiling. Actual time remains unknown. No 2x job is authorized for automatic launch before baseline analysis.

## Baseline-04 FLOP checks

[Passing check evidence](../checks/20261130-prefill-accounting/review.md):
d4/256 and d12/1024 official checks both report 0.00% error for training,
prefill and decode. Source `344f001`; 24 workflow tests passed locally and on
Kuma. [Submission receipt](../launches/20261130-vagrawal-baseline-04.json)
records smoke job 5139186 and dependent baseline 5139187. Full smoke and training
status must be checked separately; these checks are not a quality result.

## Baseline-04 smoke outcome

[Smoke review](../records/20261130-vagrawal-baseline-04-smoke-a01/review.md):
job 5139186 passed in 303 seconds, including both official FLOP checks and the
original end-to-end smoke. All 54 indexed files verified in the home archive.
Baseline pipeline 5139187 started automatically afterward; training and full
evaluation remain separate from this infrastructure result. Cumulative allocated
exploration time through this smoke is 4042 seconds (1.12278 GPU-hours), excluding
the running baseline. Diagnostic training across three successful smokes totals
5.952948535296e13 FLOPs.

## Baseline-04 training started

Job **5139187** on `kl001` (`cs-433` / `l40s` / `academic`) passed budget and
full-architecture FLOP checks, then logged actual pretraining steps 0–2 with
finite losses 10.397865, 10.386414, 10.365295. Initial validation bpb: 3.319500.
This is an early execution snapshot, not a completed model or downstream score.
[Receipt](../launches/20261130-vagrawal-baseline-04.json) and
[W&B](https://forge.coreweave.com/wandb/zeusisgreat-indian-institute-of-technology-bombay/cs433-experiments/runs/lpze5yqn).

## Live curves and token-cache assessment

Baseline-04 pretraining was observed at step 308/2520, loss 3.919933 and
152208 tokens/sec. Use the [pretraining dashboard](https://forge.coreweave.com/wandb/zeusisgreat-indian-institute-of-technology-bombay/cs433-llm/runs/te9ucavd),
not the wrapper overview, for `train/loss`; pretraining logs every 100 steps.
The fixed tokenizer and standard processed/raw data are retained in the home
archive and reused by hash. Token IDs are currently computed online. An offline
cache could avoid repeated tokenization, but speedup and corpus token counts
are not measured; preserve baseline execution and benchmark any future cache
with equivalence checks. Data source selection/filter/mixture may change within
the catalog, so cache identity must include source and tokenizer hashes.
## Measured baseline: 20261130-vagrawal-baseline-04-baseline-a01

[Audited result](../records/20261130-vagrawal-baseline-04-baseline-a01/analysis.md): final 5.965%; lineage training 1.056904e+18 FLOPs. Independent review pending.

Next: review the saved outputs, validation-loss trend and source repetition, then evaluate the predeclared 2x-exposure study.

## 2x exposure submission: 2026-12-01

[Launch receipt](../launches/20261201-vagrawal-web2x-01.json):
source `6dd3586`, smoke **5160498** running on `kl007`; scale **5160499**
waiting on smoke success, as checked immediately after submission. Both use
one L40S, `cs-433` / `academic`. Planned training 2.079321e18 FLOPs (69.31% B),
5040 steps from random initialization; same prepared data, tokenizer, SFT and
evaluation. All 28 local and pinned-Kuma checks passed. Bulk artifacts use the
user-authorized temporary scratch policy, with home/Git compact evidence.
No scale quality result exists yet. No additional experiment is auto-submitted.

## User-directed replacement: 2026-12-01

[Fixed-corpus attempt](../records/20261201-vagrawal-web2x-01-data-a01/review.md)
was interrupted at the user’s request after 1210 allocated GPU-seconds, before
SFT/evaluation. No quality result exists; evidence and the last checkpoint are
retained. The replacement expands FineWeb 4 -> 8 shards at the same 5040-step
compute target and enforces one source pass. Tokenizer bytes and SFT stay fixed.
This changes corpus size and duration jointly relative to the baseline; it is
not an isolated repetition-versus-diversity comparison.

## Expanded-unique-data submission: 2026-12-01

[Launch receipt](../launches/20261201-vagrawal-fineweb8-01.json): source
`78093b6`, branch `data/fineweb8-unique`. Smoke **5160634** running on `kl002`;
eight-shard preparation/training pipeline **5160635** pending smoke success at
submission check. Both use `cs-433` / `l40s` / `academic`, one GPU. All 32 tests
passed locally and on Kuma. Planned 5040 steps / 2.642B tokens, 69.31% B;
first-pass-only guard enabled, fixed tokenizer and baseline SFT. Preparation
will measure actual unique counts and validate held-out/SFT/tokenizer identity.
No new quality result is available; old cancelled model weights are not reused.

## Authorized parallel mixtures, 2026-12-01

[Predeclared study](../studies/parallel_mixtures_2026-12-01.md): two additional
random-initialized models use original FineWeb four shards, FineMath 32 shards,
and (code variant only) all ten catalog CodeParrot shards. Packed compute shares:
web/math 34.08%/34.08% plus baseline SFT =69.31%; web/math/code 40%/20%/10%
plus baseline SFT =71.15%. Shared smoke and preparation gate both model jobs;
separate checkouts protect the active eight-shard comparator. Results pending.
No improvement claim; source-accounting tests are infrastructure evidence only.

Submitted: smoke **5162715** -> shared prep **5162716** -> model jobs
**5162717** (web/math) and **5162718** (web/math/code), independently gated.
[Launch receipt](../launches/20261201-vagrawal-parallel-mixtures-01.json) records
source commit, exact per-job checkout, dependencies and compute allocations.
At submission smoke was queued and all other jobs awaited dependencies. Existing
eight-shard FineWeb job **5160635** remained running.

Smoke 5162715 failed after all model/evaluation commands completed: audit output
parent directory was missing (`metrics/source_allocation.json.tmp`). Slurm
cancelled dependent jobs 5162716/17/18; no full model started. Evidence retained
in its sealed scratch archive and compact home record. Fix creates output parents
for both smoke and model audit, with a regression test. Retry uses fresh `a02`
attempt IDs and an independently recorded launch.

[Smoke a02 evidence](../records/20261201-vagrawal-mixprep-01-smoke-a02/review.md):
passed full original pipeline and packed-source audit, exit 0, 330 seconds; both
FLOP checks 0.00% error. The two smoke attempts used 619 allocated GPU seconds
(0.171944 hours); preparation/model allocation remains ongoing. This validates
infrastructure only. No full-model quality result is claimed.

## FineWeb-8 result, 2026-12-01

[Comparison and next decisions](../analysis/20261201-fineweb8/report.md):
**8.371%** versus baseline 5.965%, using 69.31% of B. Arithmetic 2/200 (down
from 6), GSM 11/147 (up from 2), Python-math 50/200 (up from 39), MBPP 0/91.
Web bpb 0.987182 versus 1.015591 on identical holdout; fixed-SFT bpb 0.4191.
SFT step 85 selected; same tokenizer/SFT/evaluation, 5040 first-pass training
steps. More corpus and longer training are joint changes. Paired problem interval
+0.22..+4.60 pp excludes training variance; independent review pending.
Slurm 5160635 allocated 6.735278 GPU-hours. No new run launched from this review.
Live training: [web/math](https://forge.coreweave.com/wandb/zeusisgreat-indian-institute-of-technology-bombay/cs433-llm/runs/fs996d6j),
[web/math/code](https://forge.coreweave.com/wandb/zeusisgreat-indian-institute-of-technology-bombay/cs433-llm/runs/hzabzwev).

## Authorized answer forensics, 2026-12-01

The user requested reasoning/instruction/format/difficulty diagnosis and authorized
Kuma jobs if needed. Existing math answers discard raw reasoning and code fences
are normalized away. Diagnostic recipe `20261201-vagrawal-erroraudit-01` captures
unchanged official inference for both final step85 checkpoints, after a two-item
inference smoke; re-executes saved code with original tests/sandbox; and profiles
fixed SFT truncation and exact target-mask/padding counts without model training.
No training/inference settings, prompts, protected code or original scores change.
Raw replay drift is explicitly reported. Separate analysis checkout/base/archive;
W&B online and pinned environment reused. CPU observer tests precede submission.
Full training smoke is not rerun for these analysis-only wrappers; their relevant
integration gate is an inference-only smoke using the exact saved policy.

## Scale85/basicfilter submitted, 2026-12-01

[Launch receipt](../launches/20261201-vagrawal-pretrain-next-01.json), source aad8953.
Smoke5167940 pending priority -> scale85 5167942 and filter-prep 5167941;
filter model5167943 awaits successful filter prep. All l40s/cs-433/academic,
one GPU each, W&B online per recorded attempt. This is two full model experiments,
one shared smoke and one data-only preparation. Full new smoke not yet complete.
52 checks passed locally and pinned Kuma; plans below nominal budget. Protected
source/original training/packing/model/lockfile match control, original SFT flags
match except parent step. Prior capacity-proof source fingerprints also match.
No new model quality or filter retention/capacity measurement exists yet.
Scale85 total 84.9986% (web40/math33.85/code10 plus1.15 SFT),6200 updates;
filter total 71.1500%,5176 updates,4:2:1 source shares. Original85-step SFT only.
Record both negative and positive outcomes; independent scientific review pending.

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


## Five95%-budget allocation designs,2026-12-09

[Study](studies/budget95_allocation_20261209.md),
[frozen settings](../configs/studies/20261209-budget95-v1.json). User authorizes
five final candidates: PT/SFT6256/768,5915/1109,5545/1479 with native repeats,
5545/1479 with unique-first ordering from the SAME parent, and6285/739 with
web14%B/residual unique math. Each final lineage94.992863%B. Code same near-two-pass
quota; web/math first-pass. Native optimizer/LR/batch/context/default full638 fixed.
Ordering wrapper changes train permutation only, no text or protected edits.
Independent review pending; no scores yet. Local18 focused tests pass. Fresh
provided+wrapper smoke and exact capacity/packing gates must pass before training.
Submission receipt and live scheduler state recorded separately after submission.


### Submitted: five95%-budget candidates

[Launch receipt](launches/20261209-budget95-launch.json), immutable executable
commit848bfbea817a04d854e2a57dccf9513ff434d132. Smoke5247914 RUNNING onkl014
at the first live check; prep5247915, PT-heavy5247916, balanced5247917,
math85 job5247918 and shared-parent5247919 wait for their gates. Matched SFT pair
repeat-native5247920/unique-first5247921 waits for the same sealed parent.
All cs-433/l40s/academic1GPU. Five final candidates, not eight experiments.
Local18 and pinned Kuma18 checks passed; native cost tool confirms94.992863%B
for every final lineage. Full provided+wrapper smoke and all native capacity/
packing proofs still pending at submission; no new quality scores or sign-off.
H100 academic access rejected; existing packed loader forbids world>1.


## Budget95 smoke failure and revision2 recovery,2026-12-09

Smoke5247914 FAILED1:0/5m19s: extra order-wrapper diagnostic disabled likelihood
evaluation while checkpoint metadata needs val_bpb. Both FLOP checks and the
provided full smoke passed. Descendants5247915–5247921 canceled at zero runtime;
none of the five scientific candidates started. [Failed review](records/20261209-vagrawal-budget95-01-smoke-a01/review.md).

Revision2 changes only diagnostic eval_every1/eval_tokens16384; no native/protected
edit or scientific candidate setting changes. Fresh a02 attempts/checkouts and
fresh full smoke/capacity/packing gates required. [Frozen recovery spec](../configs/studies/20261209-budget95-v2.json).
19 focused checks pass locally, including a regression gate for loss evaluation
before intermediate smoke saves. Old attempts/archives/recipes retained.
Recovery job IDs recorded separately after actual submission; no quality scores.


### Recovery a02 submitted

[Receipt](launches/20261209-budget95-recovery-a02.json), executable source
78fdc185c77d3faae9adc45c94fe704b8f0531fa. All19 local/pinned Kuma checks pass.
New smoke5248109 RUNNING kl008; prep5248111, PT-heavy5248112, balanced5248113,
math85 job5248114, shared-parent5248115, repeat-native5248116 and unique-first5248118
are waiting on successful gates. Fresh IDs for all stages; old cohort preserved.
Scientific designs/plans unchanged. Smoke/packing success and all quality scores
remain pending at this initial recovery snapshot.


### Corrected smoke passed; preparation running

[Corrected smoke review](records/20261209-vagrawal-budget95-01-smoke-a02/review.md).
Slurm5248109 COMPLETED0:0/10m11s, all four stages exit0, including the exact
previously failing order-wrapper checkpoint test. Both step1/2 metadata contain
finite val_bpb. Destination checksum receipt and all available compact indexed
bytes verified. Online W&B retries delayed finish; no scientific setting changed.
Prep5248111 now RUNNING kl009; all six policy-stage jobs correctly await their
gates. Five candidate scores unknown. Independent scientific review pending.


## Budget95 import failure; comprehensive revision3 recovery

Prep5248111 FAILED1:0/5m38s before any stage: allocation.json was imported as
prior_code_capacity.json, invalidating the basename-sensitive tree hash. All
six policy-stage descendants canceled at zero runtime. [Failed review](records/20261209-vagrawal-budget95-01-prep-a02/review.md). This was a recipe-construction
error missed by earlier mocked input tests, not a measured capacity/quality result.

[Revision3](../configs/studies/20261209-budget95-v3.json) preserves the basename
under audit/prior_code/. Recorder planning and indexed-input construction now
reject these imports before attempt creation/copying. Real file-copy tests,
remote-index name checks and all-six generated-recipe construction use actual
inventory/tree hashes.45 related tests pass locally. New smoke imports the exact
previously failing proof and runs recorder/recipe tests before full GPU smoke.
Fresh a03 IDs/source/checkouts; all scientific settings and plans unchanged.
Submission and actual gate outcomes recorded separately after execution.


### Revision3 submitted after real metadata/import preflight

[Recovery receipt](launches/20261209-budget95-recovery-a03.json),
[actual metadata copy checks](launches/20261209-budget95-input-preflight-a03.json).
Executable source395c11f47af4edc8cbc913599a2754fa3ae1f214.45 local and pinned
Kuma checks pass, including actual recorder copying and real-index generation
of all six policy recipes. All four real metadata-file copies match their declared
hashes before/after copying. New smoke itself imports the previously failing proof.

Smoke5248533 initially PENDING Priority; prep5248534, PT-heavy5248535,
balanced5248536, math85 job5248537, shared-parent5248538, repeat-native5248539
and unique-first5248540 depend on successful gates. No candidate training yet.
Full production validation remains pending; no claim the full pipeline has passed
until actual smoke/preparation/packing/runtime gates execute. No scientific setting
or planned budget changed; earlier failed source/records/archives retained.


## Budget95 coverage-denominator failure; revision4

Prep5248534 failed after1h08m44s in a false global coverage guard: unused
magicoder_complete_full33993 and smoltalk_complete_full265304 were added to the
six-source population. Active1417378 versus erroneous1716675. Imports/budgets,
unique PT capacity and native SFT768/1109/1479 packing passed; policy descendants
zero-runtime canceled. [Failed review](records/20261209-vagrawal-budget95-01-prep-a03/review.md).

[Revision4](../configs/studies/20261209-budget95-v4.json) fixes the denominator,
preserves100-row/copy bounds and saves observed evidence before validating.47
related local checks pass, including actual eight-entry profile regression and
proof recovery against real passed records/original source. Fresh a04 source
smoke gates reuse of passed capacity/native proofs only after exact inputs,
source/AST and parameter checks. Rerun unique-first1479 and math85739; no
scientific setting/budget change. Production outcomes remain pending.


### Revision4 submitted; corrected verification pending runtime

[Receipt](launches/20261209-budget95-recovery-a04.json), source
661378e817885a0943283ead6ffc8b5121ec8124.47 related checks passed locally
and in pinned Kuma, including real eight-profile regression and proof recovery
using actual records/original source. Smoke5249917 PENDING Priority; prep5249918,
PT-heavy5249919, balanced5249920, math85 job5249921, shared-parent5249922,
repeat-native5249923, unique-first5249924 dependency-pending. Five final
experiments unchanged. Passed capacity/native768/1109/1479 proof bytes may be
reused only after exact provenance checks; unique-first1479 and math85739 must
execute. Full production verification and all candidate scores remain pending.


### a04 admission completed; first candidate training

[Smoke review](records/20261209-vagrawal-budget95-01-smoke-a04/review.md),
[preparation review](records/20261209-vagrawal-budget95-01-prep-a04/review.md).
Smoke5249917 COMPLETED0:0/5m24s, all5 stages; prep5249918 COMPLETED0:0/30m37s,
all11 stages. Destination receipts/indexes and all available compact indexed
bytes checked. Corrected unique-first replay passes: first repeat step1117 after
1417282 unique rows of1417378;96 deferred within the unchanged100-row allowance.
All six eligible pools fully covered by1479; maximum2 presentations per row.

PT-heavy5249919 RUNNING kl007,361/6256 updates, finite loss2.349313, native PT
ETA331.2min at this snapshot. Real model admission/budget/FLOPs passed.
[Native training W&B](https://forge.coreweave.com/wandb/zeusisgreat-indian-institute-of-technology-bombay/cs433-llm/runs/x1gntbid).
Other parent jobs5249920/21/22 await priority; SFT pair5249923/24 awaits parent.
No candidate quality results or scientific promotion. Review pending.


## Completed: five95%-budget candidates,10 December2026

[Full results/uncertainty](analysis/20261210-budget95-results.md),
[machine-readable evidence](analysis/20261210-budget95-results.json). All six
policy-stage jobs COMPLETED0:0, all admission/execution gates and five full638
evaluations pass. All final lineages94.992863%B, RL/data-model compute0.
No candidate reaches40%; highest observed35.5851% is balanced80/15.

| Model | Arithmetic/200 | GSM/147 | Python-math/200 | MBPP/91 | Overall% | PT/SFT/RL/total%B |
|---|---:|---:|---:|---:|---:|---|
| control | 28 | 49 | 134 | 13 | 32.1548 | 70.00/10.39/0.00/80.39 |
| both | 43 | 44 | 143 | 11 | 33.7550 | 70.00/10.39/0.00/80.39 |
| Pretraining-heavy | 30 | 53 | 143 | 15 | 34.7595 | 84.61/10.39/0.00/94.99 |
| Balanced allocation | 38 | 58 | 137 | 14 | 35.5851 | 79.99/15.00/0.00/94.99 |
| Math-heavy85/10 | 39 | 52 | 138 | 8 | 33.1663 | 85.00/9.99/0.00/94.99 |
| SFT native repetition | 32 | 54 | 150 | 8 | 34.1315 | 74.99/20.00/0.00/94.99 |
| SFT unique-first | 29 | 48 | 154 | 11 | 34.0602 | 74.99/20.00/0.00/94.99 |

- Pretraining-heavy: [recipe](records/20261209-vagrawal-budget95-01-pt-heavy-integration-a04/recipe.json), [review](records/20261209-vagrawal-budget95-01-pt-heavy-integration-a04/review.md); control `20261203-vagrawal-coverage768-01-sft-a01`, finalSFT768.
- Balanced allocation: [recipe](records/20261209-vagrawal-budget95-01-balanced-integration-a04/recipe.json), [review](records/20261209-vagrawal-budget95-01-balanced-integration-a04/review.md); control `20261203-vagrawal-coverage768-01-sft-a01`, finalSFT1109.
- Math-heavy85/10: [recipe](records/20261209-vagrawal-budget95-01-math85-integration-a04/recipe.json), [review](records/20261209-vagrawal-budget95-01-math85-integration-a04/review.md); control `20261203-vagrawal-coverage768-01-sft-a01`, finalSFT739.
- SFT native repetition: [recipe](records/20261209-vagrawal-budget95-01-repeat-native-sft-a04/recipe.json), [review](records/20261209-vagrawal-budget95-01-repeat-native-sft-a04/review.md); control `20261203-vagrawal-coverage768-01-sft-a01`, finalSFT1479.
- SFT unique-first: [recipe](records/20261209-vagrawal-budget95-01-unique-first-sft-a04/recipe.json), [review](records/20261209-vagrawal-budget95-01-unique-first-sft-a04/review.md); control `20261209-vagrawal-budget95-01-repeat-native-sft-a04`, finalSFT1479.

Balanced+1.8301pp vs previous high, conditional95% interval[-1.7950,+5.4729]pp.
Ordering pair overall-0.0712pp, interval[-3.3404,+3.2239]pp; more unique coverage
improves code counts but loses math counts. No training replicates/multiplicity
correction or automatic reference promotion. Same-parent ordering pair is clean;
allocation arms jointly change horizon/mixture/schedule.523 compared-model+41
parent compact indexed files and all matched outputs checked. Archive receipts
verified; scratch temporary. Independent scientific review pending.

**F1 smoke completion:** [record](../records/20261212-vagrawal-f1-01-smoke-a01/review.md).
Job5284085 COMPLETED/0:0 in5m38s; both FLOP checks, full provided smoke and
nativeRL smoke passed. Archive destination verified; compact indexed files
SHA256-checked locally. Prep5284086 pending QOSGrpGRES (shared QoS GPU limit),
policy jobs5284087-5284091 pending dependencies. No policy result/failure yet;
no resubmission. Independent scientific review pending.

## F1 study completed,13 December2026

[Detailed results](../analysis/20261213-f1-results.md), [collection](../launches/20261213-f1-completion.json).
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

**F1 scaling diagnosis:** [measurements](../analysis/20261213-f1-scaling-diagnosis.json),
[interpretation](../analysis/20261213-f1-results.md#scaling-diagnosis-follow-up).
Scaled source exposure changed web+13.27%, rest-math+51.59%, calc+9.80%, code-9.95%;
not pure duration scaling. Before RL35.70/35.72, scaled PyMath143 vs141. During RL
scaled loses13 PyMath successes versus3; final math/code tradeoff, not a uniform
decline. Both RL finals195/200 parseable solution() programs. No hard ceiling
or unique causal mechanism established; no new training/inference.
