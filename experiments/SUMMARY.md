# Shared experiment summary and comparison controls

**16 December report integration complete:** All six confirmation children now appear in the report:107 full endpoints, seven vector figures, all11 pointwise paired intervals and calculator-use analysis. The pre-RL selection advantage repeats on both saved SFT parents;20M post-RL selection and10M-versus20M dose contrasts remain uncertain. Short finishing120 drops5.07 points before RL. Main text stays four pages; full PDF14 pages, zero compile warnings. Selected51.401949% checkpoint unchanged. [Analysis](final_handoff/ablation_analysis_20261216.json), [report source](report/main.tex).

**16 December completed ablations:** All six jobs5343905–10 completed successfully. Final short/general scores: second SFT parent49.5662/46.2769%;10M mathRL51.0561/47.3961%;finishing120+20M RL49.3205/48.3466%. Full638/default settings, subset numerators and budget ledgers pass;108 locally indexed compact files and6 archive anchors match. [Complete counts, budgets and checkpoint hashes](final_handoff/ablation_status_20261216.json). Full paired analysis, report integration and independent review remain pending. Selected51.401949% package unchanged.

**16 December report audit:** All97 full endpoints pass stricter numerator, aggregation, decoding and ledger checks;64 evidence sources are hashed. New score decomposition shows arithmetic contributes more than the entire gain for F1/F1r, with six fewer GSM8K successes for F1r versus directRL. Clarified regex and training-repeat limitations. Nine regression checks pass; two published paired intervals exactly reproduced. No new candidate result;5343905–10 still pending QOSGrpGRES. [Progress](final_handoff/PLAN.md).

**16 December submission follow-up:** The original four a01 children failed before their first stage because raw file hashes were supplied instead of recorder tree hashes; evidence is retained. Corrected inputs passed against15 real sources and fresh smoke5343904 passed all six stages. Six bounded children5343905–10 are pending QOSGrpGRES, with zero runtime: second-SFT-parent confirmation,10M native math-RL dose, and saved finishing120 versus60. No new quality result or selected-checkpoint change. The report now includes matched-source likelihood diagnostics and three trace-checked failure illustrations. [Study](studies/submission_confirmation_20261215.md), [plan](final_handoff/PLAN.md).

**Submission synthesis (14 December):** [Report and reproducible handoff](final_handoff/README.md). Archived colleague branches and matched parent evidence are indexed there. The PT25 exploratory validation scores and the separately trained package score have separate checkpoint identities.

**Late live loss update,4750:** [curves/table/limits](analysis/20261208-codecap-losses-late.md).
Current70 trainEMA1.6838/BPB0.8543,75 trainEMA1.6772/BPB0.8490; earlier combined
1.6354/0.8576. Recent-window training means also higher for current models; own
validation continues down. Small mixed-BPB differences are not common-data quality
gains or official task results. Source mix/repetition and LR progress differ.

**Live loss comparison at native2250:** [curves and limits](analysis/20261208-codecap-losses.md).
Current70 CE1.8823/BPB0.9595; current75 CE1.9263/BPB0.9518; old combined
CE1.9017/BPB0.9648. Own-mixture validation continues improving. Mixed validation
is not a fixed benchmark; source composition and LR-horizon progress differ.
Training CE is a last-microbatch EMA, validation is bits/byte; no direct gap or
quality ranking. No new policy/evaluation result or checkpoint promotion.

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

**Mixture/audit readout:** [recorded details](analysis/20261208-mixture-results.md#detailed-mixture-and-audit-readout).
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

Last reconciled: **2026-12-05 (Europe/Zurich)**. Owner: vagrawal. This is the
current cross-study dashboard; [attempt index](index.md) retains failures,
smokes, preparation and chronological history. Detailed contributor accounts:
[data](people/data.md), [pretraining](people/pretraining.md), [SFT](people/sft.md).

These are **30 completed candidate designs**, not independent training replications.
Every row links official aggregate JSON for all 638 problems. Execution/evidence
checks are distinct from scientific review: **independent review is pending**.
Historical failures and recoveries remain in their original records; no failed
or partial evaluation is treated as a complete candidate score.

## Fixed reference for the next comparisons

Use [working_reference_v2.json](controls/working_reference_v2.json), frozen from
recorded recipes, effective metadata, source manifests and artifact hashes.
This is an operational comparison reference, not a replacement for the original
[measured baseline](baseline.md) or an independently verified promotion.

- **Pretraining:** `20261201-vagrawal-webmathcode-01-data-a02`, base step 5176,
  random-initialized project lineage, FineWeb/FineMath/CodeParrot **40/20/10
  percentage points of B** (normalized4:2:1), actual70.0004%B.
- **SFT:** `20261203-vagrawal-coverage768-01-sft-a01`, final 768,
  **32.154762% overall**, another 10.3865%B; total 80.3869%B. Selected model raw
  SHA256 `872f66f7ce9237d0447ee30771ca37fc8b238ab1a25f958defbc2bd9dc52953b`.
- Each new one-stage SFT treatment starts from the exact saved **base step 5176 model,
  metadata and optimizer**. It does not append updates to this SFT checkpoint.
  Use its exact six source files/manifests except the explicitly changed source.
- Fix d12/width 768, context 1024, global 512/micro 32, one GPU bf16/SDPA,768 updates,
  native Muon/AdamW with loaded optimizer, all explicit LRs/schedule flags,
  tokenizer, original solver/decoding/full638/batch256 evaluation and final-step
  selection. The card and original recipe pin exact values and hashes.
- Native source mixture is `gsm8k_full:2,mbpp_full:2,tinygsm_full:1,metamathqa_full:1,magicoder_full:1,smoltalk_full:1`.
  These are **source epochs**, not sampling probabilities. Actual occupied shares
  are approximately 57.18% chat,28.66% TinyGSM,9.19% MetaMath,4.51% Magicoder,
  0.43% GSM8K and 0.024% MBPP. Four larger sources have no physical-row replay;
  small GSM8K/MBPP have at most two presentations, possibly interleaved.

The 1,109-step point estimate 32.2259% is only 0.0712 percentage points higher and
costs 84.9986%B. Its paired 95% interval versus768 is [-2.9435,+3.0713]pp,
conditional on these checkpoints. Prefer 768 as the simpler, cheaper reference;
there is no established quality advantage for 1,109. Never switch controls merely
because another single noisy score is marginally higher.

## Results

Four subset columns show **correct/total**, with denominators 200/147/200/91.
Overall is the **equal mean of the four accuracies**, not pooled correct/638.
P/S/T are pretraining/SFT/total FLOPs as percentages of `B=3e18`. All rows have
RL=0 and declared model-based selection C_data=0. These are per-candidate lineage
costs, **not** additive exploration costs; shared parents must not be counted
again for each sibling. Original JSON preserves exact FLOPs and family scores.

### Pretraining studies, each followed by original SFT 85

| Candidate / official evidence | Arithmetic | GSM8K | Python-math | MBPP | Overall % | P / S / T %B |
|---|---:|---:|---:|---:|---:|---:|
| [FineWeb 4 baseline](records/20261130-vagrawal-baseline-04-baseline-a01/metrics/final.json) | 6/200 | 2/147 | 39/200 | 0/91 | **5.97** | 34.08 / 1.15 / 35.23 |
| [FineWeb 8; more corpus/exposure](records/20261201-vagrawal-fineweb8-01-data-a01/metrics/final.json) | 2/200 | 11/147 | 50/200 | 0/91 | **8.37** | 68.16 / 1.15 / 69.31 |
| [FineWeb + FineMath](records/20261201-vagrawal-webmath-01-data-a02/metrics/final.json) | 11/200 | 15/147 | 72/200 | 1/91 | **13.20** | 68.16 / 1.15 / 69.31 |
| [FineWeb/FineMath/CodeParrot 40/20/10](records/20261201-vagrawal-webmathcode-01-data-a02/metrics/final.json) | 6/200 | 13/147 | 80/200 | 4/91 | **14.06** | 70.00 / 1.15 / 71.15 |
| [More FineMath; total ~85%](records/20261201-vagrawal-scale85-01-data-a01/metrics/final.json) | 12/200 | 9/147 | 81/200 | 5/91 | **14.53** | 83.85 / 1.15 / 85.00 |
| [Basic FineWeb selection](records/20261201-vagrawal-basicfilter-01-data-a01/metrics/final.json) | 21/200 | 14/147 | 68/200 | 6/91 | **15.15** | 70.00 / 1.15 / 71.15 |
| [Code-heavy 30/20/20](records/20261202-vagrawal-codefocus-01-data-a01/metrics/final.json) | 13/200 | 7/147 | 62/200 | 4/91 | **11.66** | 70.00 / 1.15 / 71.15 |

### Historical SFT: capped pools and repeated exposure

| Candidate / official evidence | Arithmetic | GSM8K | Python-math | MBPP | Overall % | P / S / T %B |
|---|---:|---:|---:|---:|---:|---:|
| [Old balanced 384](records/20261201-vagrawal-sftscale-384-sft-a02/metrics/final.json) | 15/200 | 41/147 | 107/200 | 3/91 | **23.05** | 70.00 / 5.19 / 75.19 |
| [Old balanced 768](records/20261201-vagrawal-sftscale-768-sft-a02/metrics/final.json) | 23/200 | 40/147 | 117/200 | 6/91 | **25.95** | 70.00 / 10.39 / 80.39 |
| [Python-focused 384](records/20261202-vagrawal-python-384-sft-a01/metrics/final.json) | 15/200 | 30/147 | 115/200 | 2/91 | **21.90** | 70.00 / 5.19 / 75.19 |
| [Python-focused 768](records/20261202-vagrawal-python-768-sft-a01/metrics/final.json) | 21/200 | 39/147 | 115/200 | 7/91 | **25.56** | 70.00 / 10.39 / 80.39 |
| [Code-heavy parent + old balanced 768](records/20261202-vagrawal-codeparent-01-sft-a03/metrics/final.json) | 14/200 | 38/147 | 122/200 | 9/91 | **25.94** | 70.00 / 10.39 / 80.39 |
| [75% parent + old balanced 1109](records/20261202-vagrawal-scale90-01-integration-a03/metrics/final.json) | 25/200 | 44/147 | 106/200 | 6/91 | **25.51** | 74.99 / 15.00 / 89.99 |
| [Whole-fit chat 768; evaluation recovery](records/20261203-vagrawal-chatcomplete-eval-01-sft-a01/metrics/final.json) | 18/200 | 40/147 | 118/200 | 4/91 | **24.90** | 70.00 / 10.39 / 80.39 |
| [Whole-fit Magicoder 768; fresh retry](records/20261202-vagrawal-codecomplete-01-sft-a05/metrics/final.json) | 18/200 | 43/147 | 115/200 | 4/91 | **25.04** | 70.00 / 10.39 / 80.39 |

### Coverage-first SFT and its controlled follow-ups

| Candidate / official evidence | Arithmetic | GSM8K | Python-math | MBPP | Overall % | P / S / T %B |
|---|---:|---:|---:|---:|---:|---:|
| [Coverage 384](records/20261203-vagrawal-coverage384-01-sft-a01/metrics/final.json) | 21/200 | 34/147 | 116/200 | 9/91 | **25.38** | 70.00 / 5.19 / 75.19 |
| [Coverage 768: working control](records/20261203-vagrawal-coverage768-01-sft-a01/metrics/final.json) | 28/200 | 49/147 | 134/200 | 13/91 | **32.15** | 70.00 / 10.39 / 80.39 |
| [75% parent + coverage 1109](records/20261203-vagrawal-coverage90-01-sft-a01/metrics/final.json) | 32/200 | 48/147 | 135/200 | 9/91 | **31.51** | 74.99 / 15.00 / 89.99 |
| [70% parent + coverage 1109](records/20261203-vagrawal-sftlong-01-sft-a01/metrics/final.json) | 33/200 | 50/147 | 137/200 | 9/91 | **32.23** | 70.00 / 15.00 / 85.00 |
| [More MetaMath/Magicoder 768](records/20261203-vagrawal-sftmetacode-01-sft-a01/metrics/final.json) | 27/200 | 50/147 | 130/200 | 11/91 | **31.15** | 70.00 / 10.39 / 80.39 |
| [More TinyGSM 768](records/20261203-vagrawal-sfttiny-01-sft-a01/metrics/final.json) | 23/200 | 41/147 | 136/200 | 7/91 | **28.77** | 70.00 / 10.39 / 80.39 |
| [Code-heavy parent + coverage 768](records/20261203-vagrawal-coverage-codeparent-01-sft-a02/metrics/final.json) | 22/200 | 42/147 | 138/200 | 11/91 | **30.16** | 70.00 / 10.39 / 80.39 |
| [Complete Magicoder768](records/20261204-vagrawal-complete-01-sft-a01/metrics/final.json) | 33/200 | 48/147 | 137/200 | 11/91 | **32.44** | 70.00 / 10.39 / 80.39 |
| [Diverse Magicoder768](records/20261204-vagrawal-diverse-01-sft-a01/metrics/final.json) | 27/200 | 46/147 | 129/200 | 13/91 | **30.89** | 70.00 / 10.39 / 80.39 |
| [Moderate Magicoder768](records/20261204-vagrawal-moderate-01-sft-a01/metrics/final.json) | 33/200 | 41/147 | 135/200 | 7/91 | **29.90** | 70.00 / 10.39 / 80.39 |

## What the comparisons establish—and what they do not

1. **Coverage-first is our strongest observed procedural improvement.** Old
   balanced 768 25.95% -> coverage 768 32.15% at the same parent/horizon/FLOPs.
   Larger pools, source proportions, repetition and supervised-target density
   changed together: supervised positions rose from 265.22M to 293.31M. Do not
   attribute the full gain exclusively to unique rows or to chat weight.
2. **More compute has not yet produced a clear gain near this reference.**
   Same-parent 768 ->1109 yields +0.071pp overall, with MBPP 13 ->9 correct.
   The 75%-parent/1109 cell scores 31.51%; it changes both parent and duration
   relative to 768, while comparison against 70%-parent/1109 isolates the parent
   recipe. Native duration changes normalized LR progress, even with fixed flags.
3. **The two latest mixture changes did not improve their point estimates.**
   More MetaMath/Magicoder 31.15%, more TinyGSM 28.77%. Paired95% difference
   intervals vs control are [-4.4928,+2.5103]pp and[-6.4639,-0.3590]pp.
   These exclude training variability and multiple-comparison adjustment; they
   are not proof that either source is generally harmful.
4. **Code modeling and code problem solving differ.** The code-heavy parent
   improved held-out code modeling, but its original SFT 85 and old balanced 768
   did not improve overall task accuracy. Code-heavy+**new coverage768** now scores30.16%, below32.15% original-parent
   control. The old25.94% capped-pool result remains a separate experiment.
5. **Completeness is unproven, with negative historical evidence.** Old whole-fit
   Magicoder scored25.04%, versus old balanced 768 25.95%; whole-fit chat24.90%.
   These were capped/repeated-pool treatments. Neither result proves the same
   selection will help or hurt the new32.15% control. Preserve these results
   when proposing a new-context test, rather than calling filtering a known fix.
6. **Pretraining audit:** seven of eight completed pretraining roots stayed in
   source pass1. The30/20/20 code-heavy parent replayed CodeParrot after traversing
   its full allowed 470278-file pool. Native cropping also discards tails of long
   files. A first pass is not semantic deduplication or exposure to every raw token.

Evidence: [latest comparisons/intervals](analysis/20261203-sft-followup-results.json),
[coverage study](studies/sft_coverage_correction_2026-12-03.md),
[pretraining replay audit](analysis/20261203-pretraining-repetition-and-sft-plan.json),
[old-pool answer diagnostics](analysis/20261203-sft-quality-basic-diagnostics.md).
The last diagnostic classifications concern older capped-pool models; do not
silently apply them as measured failure rates for the new control.

## Next isolated studies: design proposals, not launched jobs

All proposals below compare against working_reference_v2, preserve the official
evaluation and preselect final 768. Admit each source pool and exact native packing
before policy updates. Freeze train-only rules before evaluating candidates. Repeated tuning on the same 638 validation
problems can overfit model selection; report the number of comparisons and keep
predeclared selection rules rather than claiming unseen-test generalization.

### A. Complete Magicoder targets

The full eligible Magicoder pool contains 37,784 conversations; 3,632 (9.61%) are cut
inside a supervised assistant span under native 1024-context rendering. Another
112 retain no supervised target tokens. Full-fit selection keeps an entire
unchanged conversation only if its last message is assistant, rendering has at
most 1,025 tokens and it supplies supervised targets. It never repairs, rewrites
or trims a solution. Full-fit pool: 33,993 rows/21,913,080 retained tokens.

Change Magicoder selection only; retain all other source files, training flags,
horizon and target occupied shares (Magicoder 4.51%). Re-resolve finite native
source epochs and prove their actual packed shares and row novelty. Pool capacity
is approximately 5.56% of occupied positions at 768, enough for 4.51% but insufficient
for stacking it blindly with the latest 5.81% Magicoder mixture. Record actual
supervised tokens, row counts, parse coverage, imports and task features because
selection can change them even at fixed occupied share. Changed filtering can
also change the source's internal train/validation split; internal bpb across
changed holdouts is not a matched quality comparison. Official638 stays fixed.

Mechanism: more supervised examples include complete control flow, return logic,
final answer and turn ending, rather than useful prefixes alone. Truncation does
**not** label an incomplete program as correct or insert an early EOS; it simply
removes supervision for the missing suffix. Removing long examples can also lose
valuable instruction/algorithm diversity. This is a testable tradeoff, not a
promised improvement. Full context fit also does not imply an assistant response
fits the official 512-token generation cap; assess that separately.

### B. Within-source functional diversity

First audit training data only; the full-catalog capacity profile has **not** yet
measured its AST/template diversity. Extract code blocks where possible, record
extraction/parse failures separately, and multi-label operations: string/list/
dictionary/scalar handling, indexing/slicing, loops/conditionals/comprehensions,
function signatures, return structures, imports and code/response lengths.
Parsing is a structural diagnostic, not proof of executable correctness.

Compare distinct-row counts with literal-normalized AST/template clusters;
optionally add careful local-identifier normalization and text near-duplicate
clustering. Similar ASTs are proxies, not proof of semantic equivalence. Count
concentration and token-weighted coverage, not just number of clusters. Audit
existing source-provided tests only where available; the Magicoder adapter
provides problem/solution pairs, not an authoritative test suite.

Then test a deterministic whole-conversation selection rule within Magicoder:
cap dominant template clusters and use modest, feasible minimum coverage for
underrepresented function categories. Preserve the source's4.51% occupied share
and all other sources. Predeclare quotas from training-pool statistics, never
from matching validation solutions. Do not force uniform bins or upsample rare
bad examples. If selected unique capacity cannot fill the budget, reject or
redesign before training, rather than repeat or silently change shares. First
compare this rule alone; combining it with full-fit selection is a later explicit
integration, unless full-fit has already become an evidence-supported v3 control.

### C. Code-heavy-parent transfer cross-cell

| Parent | Old capped balanced 768 | New coverage768 |
|---|---:|---:|
| Original40/20/10 | 25.95% | **32.15% control** |
| Code-heavy 30/20/20 | 25.94% | **30.16% completed** |

Completed: imported saved `20261202-vagrawal-codefocus-01-data-a01` base step
5176 weights, metadata and optimizer, then ran exactly the new coverage768
procedure and source files. This cross-cell needs no further launch. No additional pretraining and no resume of an old SFT policy. Same total
budget about 80.39%B. The changed factor is the pretraining parent, including its
optimizer moments and documented CodeParrot replay. It tests whether the stronger
SFT procedure unlocks capabilities not transferred by old SFT; it is not a pure
unique-code-dose experiment. Both math and code subsets must be reported.

### D. Capacity-appropriate selection, then ordering

SmolLM2's 135M/360M instruction models used capacity-filtered SmolTalk, excluding
complex instruction tasks and hard examples. Our protected adapter already uses
**smol-smoltalk**. The relevant new hypothesis is selection suited to our 1024
context / 512 generation cap and training regime, not switching to that dataset.
This literature motivates testing; it establishes neither our thresholds nor a
particular score gain. [Primary paper, §6](https://arxiv.org/html/2502.02737v1#S6).

Audit complete target length, nesting, dependency/import burden, multi-turn
requirements and solution complexity using train-only structural proxies. Start
with a separately declared response-fit or moderate-complexity selection within
one source, with fixed source shares and adequate unique capacity. Avoid removing
all hard examples: difficulty balance and generalization matter. Token length
is not a correctness or reasoning-difficulty label. Keep entire original source
conversations unchanged; no new teacher answers or synthetic repair text.

Only later test curriculum ordering on the **same selected multiset**, counts,
geometry, horizon and LR schedule rule as its shuffled control. Implementing a
reproducible ordering wrapper is allowed only outside protected files and requires
its own native-loader checks and fresh smoke. Order and selection are different
factors; combining both in one initial experiment would obscure the cause.

## Toward 40% without losing interpretability

Current subset accuracies are 14.0% arithmetic,33.33% GSM,67.0% Python-math,
14.29% MBPP. Illustratively, 40/200 arithmetic,59/147 GSM,150/200 Python-math and
23/91 MBPP would yield 40.10% overall. This is a way to express the size of the
required gains, **not a forecast or a validation-example training target**.
One extra MBPP pass changes overall by about 0.275pp, so small gains are noisy.

Prioritize usable complete targets and functional diversity audits, alongside
the now-completed parent cross-cell (30.16%, below control). Test one factor at a time against the
same reference; report gains/losses on all four subsets, paired intervals and
actual source/target-token exposure. Add a new evidence-supported combination
only after individual studies. Do not promise 40% from any one selection rule.

A fresh task-level error taxonomy for the new control should separate interface/
format errors, syntax, runtime/dependency errors, wrong return types, edge cases,
algorithm/reasoning errors and generation-cap truncation. Cross-tabulate failures
by **training-independent** task features and model; do not turn validation
solutions into training selection keys. Existing official saved outputs permit
much of this without new policy training. Any altered decoding/sandbox probe is
strictly diagnostic and never substitutes for official accuracy.

LR strength, optimizer reset and schedule changes are legitimate separate SFT
optimization studies under README, but cross the data-only study boundary and
must be declared separately. Keep them out of the first selection ablations.
More compute is currently a weak default hypothesis; saturation of all SFT or
all pretraining has not been demonstrated.

## Failure and recovery context

[Attempt index](index.md) retains quota, prefill-estimator, admission, dependency,
storage and evaluation failures. The earlier completeness jobs hit ENOSPC in
code-evaluation temporary files. They are not valid full-evaluation results.
Whole-fit chat was recovered by evaluating its saved final 768 checkpoint; whole-
fit code required a fresh faithful retry (a05, job 5183258), since the predecessor
had no saved final 768. Only the completed recovery/retry is counted above; raw
failed evidence remains. Training weights were not declared corrupt merely
because evaluation storage failed. Scratch archive availability and contents
must be rechecked before reuse; it is not durable backup.

## Maintenance contract

After **every attempt**, update the attempt index and owner summary; reconcile
this dashboard with measured JSON, failures/recoveries, comparison eligibility
and current review status. Add completed candidate designs exactly once, not
again for diagnostic rescoring. Never erase old scores after a protocol change.
Keep the selected reference immutable; a new reference gets a new version and
an explicit comparison contract. Record missing evidence as unknown. Source
recipes and record JSON remain authoritative if prose becomes stale.

## Authorized parent-transfer cross-cell and source clarification,2026-12-03

The user now authorizes exactly one missing cross-cell: code-heavy30/20/20
base5176 + **unchanged new coverage-first SFT768**. This supersedes the proposal
status for this cross-cell only. Structural-diversity/difficulty audits and
selection experiments are **not launched**; the user requested source coverage
answers before giving the audit green light.

[Frozen design](../configs/studies/20261203-vagrawal-coverage-codeparent-01.json),
[training recipe](../configs/experiments/20261203-vagrawal-coverage-codeparent-01-sft.json),
[smoke recipe](../configs/experiments/20261203-vagrawal-coverage-codeparent-01-smoke.json).
Control remains coverage76832.154762%. Hypothesis: the stronger SFT procedure
transfers the saved code-heavy parent's capabilities more effectively. Changed
factor: base weights, metadata/ledger and optimizer moments; all native SFT flags
except model-tag, source files, mixture and official evaluation remain identical.
CodeParrot replay remains explicitly recorded in the parent's lineage.

Reuse the sealed model-independent768 packing proof because tokenizer, source
bytes, native generator, geometry, mixture and horizon are unchanged. Fresh full
provided smoke and actual d12 FLOP checks gate training. Startup checks reject
source/parent byte drift, altered flags, partial catalog pools, a stale proof or
invalid ancestry/plan. Same cumulative2.4116069620021985e18 FLOPs (80.3869%B),
new policy training3.115939008778076e17 FLOPs. Expected smoke0.1–0.35 GPUh and
SFT+evaluation1.0–1.5 GPUh, excluding queue wait. Original final768 selection;
full638/oneGPU/batch256/default solver; no independent review claimed.
Use the existing `runs/kuma/train.sbatch` in two independent immutable checkouts,
accountcs-433/partitionl40s/qosacademic,oneGPU/8CPU, smoke1h and model3h limits.
Mandatory online W&B and recorder/archive/compact export remain authoritative.
No extra corpus download, data build or changed source proportions is needed.

### Where structural-diversity analysis would start

These are **SFT** sources. Prioritize Magicoder (general Python functions), MBPP
(the small catalog training pool, never official validation), and TinyGSM
(Python arithmetic solutions). MetaMathQA/GSM8K are useful comparison pools for
math-solution difficulty; SmolTalk can later be audited for target length,
conversation requirements and task complexity. CodeParrot is a pretraining source
and would require a separate parent-training study, not this initial SFT audit.

| Eligible standard-pipeline training source | Pool rows | Distinct packed rows at768 | Distinct packed rows at1109 | Row repetition |
|---|---:|---:|---:|---|
| Magicoder | 37,784 | 26,116 | 37,439 | None in either run |
| TinyGSM | 679,132 | 465,922 | 673,296 | None in either run |
| MetaMathQA | 233,209 | 159,963 | 231,132 | None in either run |
| SmolTalk | 459,707 | 315,525 | 455,685 | None in either run |
| GSM8K | 7,100 | 6,351 | 7,100 | At most2 presentations per physical row |
| MBPP | 446 | 398 | 446 | At most2 presentations per physical row |

At768 there are9643 GSM presentations and600 MBPP presentations; at1109 these
are14087 and886. Repeats can interleave before every small-source row has appeared
because this is the declared native shuffled two-copy mixture. Larger pools are
uncapped but a budget-limited packed prefix consumes only about69%/99% of them.
The standard seeded shuffle/packer is not a difficulty-ranked selection rule.
Distinct source rows do not establish distinct algorithms or cross-source novelty.
[768 evidence](records/20261203-vagrawal-coverage768-01-sft-a01/metrics/final_protocol_audit.json),
[1109 evidence](records/20261203-vagrawal-sftlong-01-sft-a01/metrics/final_protocol_audit.json).

The same-parent1109 mixture shares remain approximately the same as768: it adds
both math and code exposure, rather than shifting to a math-heavier mixture.
GSM49->50 and arithmetic28->33 improve while MBPP13->9 drops; Python-math134->137
improves too. This does not identify math interference as the cause. Native LR
progress also stretches with the horizon and all deltas have checkpoint/sample
uncertainty. No clear overall gain or causal source diagnosis follows.

### Proposed difficulty audit, awaiting authorization

Use training-only signals to categorize conceptual scope, algorithmic structure
and presentation burden **separately**. For Python: loops/nesting, state/data
structures, recursion, external dependencies and interface complexity. For math:
operations, numeric magnitude, fractions/negatives and dependencies between
solution steps. Length and context clipping are usability dimensions, not gold
labels for reasoning difficulty. Keep uncertain/unparseable examples explicit.

A later audit could map these fixed proxies to simple/moderate/complex bins,
measure distinct template/token capacity per bin and compare against the actual
packed subset. Inspect reproducible train-only samples to calibrate rules without
validation solutions or generated teacher data. Optional frozen-checkpoint
teacher-forced loss on training rows can supplement these proxies, but high loss
can signal noise and low loss can signal memorization; it is not an oracle for
learning value. Account for any model-based selection as C_data and schedule it
separately. Do not run this scoring without the requested green light.

If supported by the audit, test a modest easy/moderate preference within a single
source at fixed source share, horizon, geometry and novelty limits. Preserve
functional coverage and enough nontrivial examples; do not keep only arithmetic
templates or replay a tiny easy pool. Compare with the existing shuffled control.
Selection and ordering/curriculum are separate experiments. SmolLM2 motivates
capacity matching, but we already use smol-smoltalk and it does not establish
our difficulty thresholds or guarantee a40% score.

### Transfer submission receipt

Submitted2026-12-03,source0cedcff, [actual Slurm receipt](launches/20261203-vagrawal-coverage-codeparent-01.json).
Fresh smoke**5188405** initially PENDING Priority; SFT768**5188406** initially
PENDING Dependency afterok smoke. No new pretraining or structural/difficulty
audit job. Both cs-433/l40s/academic,oneGPU/8CPU, independent immutable source
checkouts; mandatory online W&B. Pinned environment passed30 SFT checks and9
recorder checks; actual plan and ancestor budget agree, archive anchors and
write/fsync preflight passed. Smoke/GPU checks and policy result remain pending.
New model uses exactly the control's six source pools and source exposure proof.

First live scheduler check: smoke5188405 RUNNING onkl008 at00:00:30,
W&B dashboard metadata created; SFT5188406 PENDING Dependency. No policy updates
yet. Queued does not mean GPU gates or scientific evaluation have passed.

## Parent-transfer failure and faithful retry,2026-12-03

Smoke5188405 completed/exit0 in5m36s; SFT5188406 FAILED/exit1 after1m49s.
Its fresh-smoke stage passed, but input admission rejected **Native packing
observer drift** before budget/FLOP/training stages. **Zero SFT updates and zero
new policy-training FLOPs**. This is an orchestration/proof-provenance failure,
not a model quality, memory, storage or training failure. Both destination
archive anchors verified; compact exports retained. Independent review pending.

Root cause: the reused proof came from619043d. Later observer changes added
correct physical-row mapping for fractional views and a zero-supervision
microbatch check. Native trainer, source files and full-integer mixture are
unchanged, but the old proof's observer identity no longer matches. The launch
preflight omitted this compatibility check. Do not bypass it by relabeling the
old proof as current or removing provenance checks.

Faithful retry [v2 design](../configs/studies/20261203-vagrawal-coverage-codeparent-02.json)
uses new smoke/SFT a02 IDs and independent checkouts, fresh same-commit official
smoke, then input admission and **new current-observer CPU replay** of native768
packing before any policy update. Its counts/source shares/physical-row novelty
must exactly match the original control proof; mismatch stops training. Final
execution audit uses this fresh proof. Same scientific treatment, parent,
source files, geometry, flags, selected final768 and80.3869%B. No new pretraining.
Expected model-job allocation1.3–2.2GPUh including extra CPU replay/evaluation.
31 SFT checks and9 recorder checks passed locally; a regression rejects stale
observer identity and changed packed exposure. Runtime GPU gates pending.

Retry submitted: [actual receipt](launches/20261203-vagrawal-coverage-codeparent-02.json),
source610028f. Fresh smoke**5188525** initially PENDING Priority; SFT768
**5188526** PENDING afterok smoke. Both cs-433/l40s/academic, separate immutable
checkouts.31 SFT and9 recorder checks passed in the pinned Kuma environment;
actual budget/expanded-command/storage/archive preflight passed. Fresh GPU
smoke, runtime packing replay and policy results remain pending.

## Completed coverage-first parent transfer,2026-12-03

SFT job**5188526 COMPLETED/exit0:0**,elapsed1:07:17; fresh smoke5188525
COMPLETED/exit0:0,5m21s. Every recorder stage exited0: fresh smoke, input
admission, current-observer native packing proof, budget, actual d12 FLOP check,
all768 SFT updates, full official638 evaluation and final execution audit.
The fresh packing proof matched control exposure exactly. No relaunch required.

Official final**30.164835%** versus32.154762% original-parent coverage768:
**-1.989927 percentage points**. Arithmetic22/200(11%), GSM42/147(28.5714%),
Python-math138/200(69%), MBPP11/91(12.0879%). Python-math improves+2pp, while
math and MBPP regress; aggregate code40.543956% is nearly unchanged versus
40.642857% control. Math family19.785714%. This single-parent comparison does
not show a benefit for the code-heavy parent. Keep working_reference_v2 fixed;
no fresh paired uncertainty audit or training replicate was run in this check.

Selected final768 SHA256
`eb0160266a823bef1daf40c30f770a5412722017589601fef5586afc09ecdb98`.
Pretraining2.100013061124391e18 + SFT3.115939008778076e17 =
2.4116069620021985e18 FLOPs (**80.386899%B**); RL0,C_data0. Exact native
geometry/batches, loaded optimizer, bf16/SDPA/world1 and source/ancestor
fingerprints checked.67 compact indexed hashes across smoke/model checked on
Kuma and locally; both remote destination artifact-index anchors match exported
locators. Raw weight binaries/outputs were not downloaded or rehashed locally.
Scratch remains user-authorized temporary retention, not durable backup.
Independent scientific review pending.

[Model review](records/20261203-vagrawal-coverage-codeparent-01-sft-a02/review.md),
[official JSON](records/20261203-vagrawal-coverage-codeparent-01-sft-a02/metrics/final.json),
[W&B](https://forge.coreweave.com/wandb/zeusisgreat-indian-institute-of-technology-bombay/cs433-experiments/runs/h4z4vlgx).

## Proposed overnight selection batch,2026-12-04

[Concrete proposal](../configs/studies/20261204-sft-selection-proposal-v1.json).
Status: **awaiting batch choice; no jobs submitted**. Three independent
Magicoder-only SFT768 selection arms: complete targets, reduced AST-template
concentration, and a modest structural-complexity preference. The latter two
retain at least80% of eligible training-pool native token mass; unknown code
extraction/parse rows remain unchanged. Train-only profiling precedes selection;
no validation-driven thresholds, text edits, model scorer or generated examples.
Same original40/20/10 base5176 and exact other five sources, occupied shares,
training flags and official evaluation as working_reference_v2;80.3869%B each.
Shared fresh smoke and separate current-observer packing/capacity gates required.
Report actual retained/packed rows, target density, template concentration,
category shifts and changed internal holdouts; filtered pools are not proof of
correctness or true semantic difficulty. Skip an admission failure rather than
repeat rows or silently loosen rules. No optimizer/pretraining/RL changes.
Projected1–2GPUh per candidate after preparation, queue wait unknown. Saved
parent and full-fit pool are available; no new training or data audit launched.

## Authorized three-arm SFT selection batch,2026-12-04

The user approved all three arms. [Frozen execution design](../configs/studies/20261204-sft-selection-v1.json),
[preparation](../configs/experiments/20261204-vagrawal-selection-01-prep.json),
[smoke](../configs/experiments/20261204-vagrawal-selection-01-smoke.json).
The previous proposal section is historical; these three arms are authorized.

| Arm | Candidate ID | Changed Magicoder pool |
|---|---|---|
| Complete targets | 20261204-vagrawal-complete-01-sft-a01 | Existing33993-row full-fit pool |
| Structural diversity | 20261204-vagrawal-diverse-01-sft-a01 | Whole original training rows, AST-template round-robin to>=80% retained token mass |
| Moderate complexity | 20261204-vagrawal-moderate-01-sft-a01 | Whole original training rows, predeclared complexity ordering to>=80% retained token mass |

Both new selections retain all extraction/parse-unknown rows and rebuild distinct
aliases through original `scripts.prepare_data`; no text edits, generated data,
external teacher or model scoring. Standard dedup/decontamination/heldout remains
mandatory. Train-only allowlists are hashed; the original internal holdout cannot
enter these two selections. New selected-source holdouts can differ; do not
compare bpb as if they were identical. Selection reports parser coverage, template
concentration, tagged structures, token/target density and structural-score sums.
These are proxies, not correctness, semantic uniqueness or gold task difficulty.

All candidates restart from exact original40/20/10 base5176 model/metadata/
optimizer and preserve other five source bytes, fixed tokenizer, all native SFT
flags except resolved source epochs,768 updates, oneGPU bf16/SDPA/global512/
micro32/context1024 and original full638/batch256/default solver. Final768 is
preselected. Native epoch fractions change to preserve all occupied shares,
including4.5131% Magicoder; exact shuffled rows/ordering can change. No curriculum
or optimizer changes. Independent result review remains pending.

Fresh provided smoke gates a recorded shared preparation: original training-only
Magicoder profile/selection, standard-pipeline rebuild of the two new aliases,
then three **fresh current-observer** native768 packing proofs. Reuse only the
sealed retained-row-length cache for unchanged sources, with producer hash,
source fingerprints and capacity sums checked. No stale packing proof is accepted.
Fail before policy updates if capacity, source share, zero-supervision or novelty
checks fail. There is no quiet repeat, shortened run or threshold change.

Total per candidate2.4116069620021985e18 FLOPs=80.386899%B, including inherited
pretraining2.100013061124391e18 and new SFT3.115939008778076e17;RL0,C_data0.
Across three sibling runs, new policy work9.34781702633422848e17, not three times
the inherited pretraining. Estimated1–2GPUh per model, shared smoke/prep0.5–1.5GPUh;
queue time unknown. Prior recorded policy-stage checkpoint lower bound is
2.144601823763025e19 FLOPs (saved compact metadata, shared parents counted once;
excludes smoke and unsaved failed work). Complete exploration GPUh unknown.

No protected/native source, tokenizer, model, optimizer, evaluation or dependency
lock changes. New selection/orchestration helper and recorder allowlist; backward-
compatible alias support in the existing execution-audit wrapper only. New tests
cover independent feature/selection outcomes, unknown retention, deterministic
permutation, token-mass rather than row threshold, preserved source text, alias
mapping and exact control command/parent/evaluation invariants. Runtime smoke
and packing are gates, not quality results. Model recipes are hash-pinned and
committed in each private checkout after successful preparation, then expanded
and checked before recorder execution. Online W&B mandatory; cs-433/l40s/academic.

### Selection batch submitted

[Actual receipt](launches/20261204-vagrawal-selection-01.json),2026-12-04
00:35CET,sourcea7de9c0. Smoke**5190958**, preparation**5190959** afterok smoke;
three model jobs**5190960 complete**,**5190961 diverse**,**5190962 moderate**
afterok preparation. Same cs-433/l40s/academic,oneGPU/8CPU. Independent immutable
checkouts. Pinned environment40 SFT+9 recorder checks passed; nominal actual
geometry/ancestor budget, source archive anchors and storage write/fsync passed.
First live check: smoke RUNNING onkl005 at00:00:40, small FLOP check passed,
actual d12 check running; prep and all models PENDING Dependency. No policy
updates/quality scores yet. W&B online smoke dashboard created; model dashboards
will be created at model-job startup. No additional model experiments queued.

## Selection batch completed,2026-12-04

All five jobs5190958–5190962 **COMPLETED/exit0:0**, every recorder stage passed.
Smoke4m34s, preparation28m22s, candidate jobs59m30s/59m06s/59m20s.
All models finished768 updates, selected final768, original full638 official
solver/evaluation,80.3869%B. No failure, cancellation or relaunch in this batch.
[Results and provenance](analysis/20261204-selection-results.json).

| Model | Arithmetic | GSM8K | Python-math | MBPP | Overall | Difference vs control |
|---|---:|---:|---:|---:|---:|---:|
| Control | 28/200 | 49/147 | 134/200 | 13/91 | 32.1548% | reference |
| Complete targets | 33/200 | 48/147 | 137/200 | 11/91 | 32.4352% | +0.2805pp |
| Diverse templates | 27/200 | 46/147 | 129/200 | 13/91 | 30.8946% | -1.2602pp |
| Moderate complexity | 33/200 | 41/147 | 135/200 | 7/91 | 29.8959% | -2.2589pp |

Complete targets have a small unconfirmed overall gain, but MBPP regresses.
Diverse matches control MBPP; moderate is lower. **None improves MBPP** in this
run. Keep working_reference_v2 unchanged. No fresh paired uncertainty analysis
or training replicates in this status check; no claim of significance or general
proof that selection/difficulty matching fails.

The train-only profile exposes a key limitation: original literal-normalized
ASTs have36305 templates among36467 parseable examples, largest cluster20.
Most fingerprints are already singletons; the diversity arm primarily selects
a hash-ordered subset of singleton structures. It is a weak test of broader
functional/semantic diversity because identifiers remain distinct. Do not
interpret30.89% as evidence against all structural-diversity approaches.
Moderate selection reduces non-stdlib imports from18122 to4030 in pre-holdout
profiles, but its lexicographic ranking is a portability/structure proxy, not
measured model learnability or gold difficulty. Profiles precede fresh500-row
heldouts. New training pools are29681 diverse and30475 moderate rows; full-fit
remains33993. Shared native packing checked fixed shares and no large-source
row replay; source texts unchanged. All five archive anchors and173 compact
hashes checked on Kuma/locally. Independent scientific review pending; scratch
is temporary retention, raw weights/outputs not rehashed locally. No new jobs.

## Research diagnostics, 5 December 2026 — executed

[Detailed report](analysis/20261205-research-diagnostics/report.md),
[plan](analysis/20261205-research-diagnostics/plan.md),
[initial receipt](launches/20261205-vagrawal-research-01.json),
[retry receipt](launches/20261205-vagrawal-research-retry-01.json).
Three diagnostic studies completed; zero policy updates,0.845833 allocated GPUh
including failed input admission. Independent scientific review pending.

- All25 original output cohorts reconcile; all7 fresh full638 raw replays and2037
  sandbox outcomes have zero drift. Current final/reference scores stay unchanged.
- Control768 loss keeps improving;1109 improves all six matched-source losses,
  while overall task accuracy changes+0.071pp (conditional95% CI[-2.904,3.061]).
  This does not establish a model-capacity ceiling or ±2pp equivalence.
- Code-heavy parent improves CodeParrot BPB by13.5% but not final MBPP. More
  domain modeling is not reliably transferring to greedy task solving.
- Control Python-math fails mainly wrong-result tests (64/66 failures). MBPP has58
  assertion failures and13 TypeErrors, eight from wrong function signatures.
  Generation limits affect15 control failures; fixing all gives at most+2.759pp.
- Native RL has mixed reward groups GSM26/32,TinyGSM22/32,MBPP8/32. Native math
  means GSM; native code is the fixed TinyGSM+MBPP stream. No RL updates ran.
- GSM training contains native calculator calls in7009/7100 conversations, but
  control greedy makes none on347 math questions. Sampling emits30 calls/512GSM
  answers, only3 rewarded correct. Tool retention/expression choice and function
  contracts are concrete next targets; no gain is guaranteed.

Jobs5210146/5210148/5210168 COMPLETED/0:0. Initial5210147 failed before inference
because an optimizer rename changed its filename-sensitive inventory hash;
raw bytes were correct. Failure retained; fresh retry passed. No blanket compute
or mixture sweep is supported. Proposed next objective test is a small native
math-led RL pilot; it has not been launched. Source/tokenizer/official protocol
unchanged; all compact evidence and limitations linked from the report.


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

## Authorized F1 reproduction and scale follow-up,12 December2026

[Study](studies/f1_sft_rl_20261212.md),
[specification](../configs/studies/20261212-f1-sft-rl-v1.json).
No measured results yet. Faithful random-init F1 rebuild5176 (historical code<=3
passes expressly authorized) feeds fresh original-mixture SFT1109 (~85%B) and
one20M-math/0-code native RL child (~85.7%B). Independent scaled PT5863 with
web20% of PT/code safe absolute2-pass quota/residual unique math split calc-rest
feeds controlSFT1109 and its own20M math RL child (~94.99%B). Fresh shared smoke,
RL smoke, exact current native packing and source capacity gate all updates.
No protected/training/reward/solver edits; no tail-packing intervention.
Original F1 weights are inaccessible, so the first comparison also changes parent
realization; SFT-to-own-RL contrasts preserve exact parent. All final endpoints
preselected, full638 official evaluation; results and independent review pending.

Submission: [receipt](launches/20261212-vagrawal-f1-01.json), sourceb2c51f6.
Smoke5284085 pending priority; prep5284086, rebuild5284087, scaled5284088,
SFT5284089, RL5284090/5284091 pending dependencies.35 local and19 Kuma preflight
checks passed; no GPU smoke/policy result yet. All jobs use immutable separate
checkouts and cs-433/l40s/academic1GPU.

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

## Colleague PT25 calculator-finishing audit,13 December2026

[Detailed audit](analysis/20261213-pt25-audit/report.md), [metrics/hashes](analysis/20261213-pt25-audit/results.json), [independent replay](records/20261213-vagrawal-pt25-01-diagnostic-a01/review.md). This is an external integration study, not a new candidate from our data sweep. Same F1 PT5176 and controlSFT768 parents ->fresh-optimizer specialist SFT (120-step schedule, select60) ->unchanged native20M-math RL. Short mixture GSM-short12/GSM-full1/MBPP4/TinyGSM0.04; rule selects unchanged1–2-call conversations. Other source/mask/solver/RL changes are absent on selected short lineage.

| Realization/stage | Arithmetic/200 | GSM/147 | Python-math/200 | MBPP/91 | Overall% | PT/SFT/RL/total%B |
|---|---:|---:|---:|---:|---:|---|
| F1 finishing60 |146|44|133|5|43.7316|70.000435/10.487894/0/80.488329|
| F1 finishing60 +RL20M |167|65|136|9|51.4019|70.000435/10.487894/0.700901/81.189230|
| F1r finishing60 |139|52|144|9|46.6911|70.000435/10.487894/0/80.488329|
| F1r finishing60 +RL20M |167|54|152|7|50.9818|70.000435/10.487894/0.701632/81.189961|

Independent read-only job5312886 COMPLETED/0:0,2m37s: both full638 final replays have zero output/correctness drift; archive destination verified and compact record imported. Arithmetic tool-use182/200 and165/200; MBPP remains weak. Both share one PT realization. Selection is validation-adaptive; no hidden-test guarantee.133 short-training rows cross full-source internal holdout (distinct from official evaluation; audited GSM/MBPP pools have zero original decontamination hits). W&B dummy/repetition/gate evidence deviate from our stricter team protocol, not demonstrated course-method prohibitions. Full from-scratch submission job5311323 pending; no full submission certification or operational reference promotion. Audit awaits an independent reviewer.

## Submission ablations and package evaluation, 15 December 2026

The final staged RL438 package independently reproduces 51.401949% on all 638 official validation problems in job 5332939 (COMPLETED/0:0), within 81.189230% of B. The fresh rebuild RL441 separately scores 49.766811%. Their files retain distinct checkpoint identities. Scientific review remains pending.

| Canonical-split finishing arm | A/200 | G/147 | P/200 | M/91 | Overall% | PT/SFT/RL/total%B |
|---|---:|---:|---:|---:|---:|---|
| Short, finishing60 |129|60|136|10|46.0763|70.000435/10.487894/0.000000/80.488329|
| Short, final RL20M |153|63|133|9|48.9368|70.000435/10.487894/0.700641/81.188970|
| General, finishing60 |99|52|136|8|40.4163|70.000435/10.487894/0.000000/80.488329|
| General, final RL20M |142|59|134|9|47.0065|70.000435/10.487894/0.700439/81.188768|

Both arms use the exact same F1 SFT768 parent and optimizer initialization, batch 64, a 120-step schedule with step 60 selected, and unchanged native 20M math/0 code RL. Whole canonical-training conversations are selected, matching the pre-split count of 2442 and 64-token length bins, leaving 2320 training rows in each alias. At step 60, occupied shares differ by at most 0.734 percentage points. General includes 1362 one/two-call rows. Each arm has one training realization. Short minus general is +5.6600 points before RL (paired 95% interval [2.3910, 8.9348]) and +1.9303 after RL ([-1.4681, 5.1963]). This supports an immediate SFT effect; the post-RL advantage remains unresolved. All stages passed; indexed raw outputs and 59 compact files were reconciled. Scratch archives are temporary. [Paired evidence](final_handoff/matched_gsm_results.json), [plan/current status](final_handoff/PLAN.md).


## Submission confirmation queued, 15 December 2026

The user authorized four bounded mechanism ablations. Fresh smoke5342141 passed all five stages and sealed its archive;25 locally present compact artifacts and the index locator were checked. Children5342142/43 apply the same canonical-split short/general finishing60 plus20M native math RL to the saved F1r SFT768 parent. Children5342144/45 independently restart10M math RL from the exact existing F1 matched finishing60 models. All keep native rewards, optimizer and full638 evaluation fixed. Both SFT parents share one PT parent. No new policy result yet, and no final-candidate promotion is authorized by these ablations. [Frozen study](studies/submission_confirmation_20261215.md), [launch receipts](final_handoff/kuma_launch.json), [smoke evidence](records/20261215-vagrawal-confirm-smoke-a01/review.md).
