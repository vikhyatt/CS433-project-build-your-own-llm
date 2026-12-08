# Completed pretraining-mixture comparisons — 8 December 2026

All three candidates Slurm COMPLETED/0:0. All9 recorder stages exit0,
including pretraining5176, controlSFT768, full638 official evaluation and
execution audit. No candidate selected or promoted; frozen reference unchanged.
Independent scientific review pending. No running jobs; partial prep5229947 and
premature selector5229952 remain intentionally held. Both diagnostics completed.

| Design | PT web/math/code token shares | Overall | Δ control (pp) | Arithmetic /200 | GSM /147 | Python-math /200 | MBPP /91 |
|---|---|---:|---:|---:|---:|---:|---:|
| Frozen control768 | 57.14/28.57/14.29 | 32.154762% | +0.000000 | 28 | 49 | 134 | 13 |
| More code | 30/28.57/41.43 | 32.185243% | +0.030481 | 25 | 48 | 143 | 11 |
| More math | 30/55.71/14.29 | 33.361133% | +1.206371 | 30 | 53 | 145 | 9 |
| More math + code | 20/45.71/34.29 | 33.754971% | +1.600209 | 43 | 44 | 143 | 11 |

Subset columns count correct problems; overall is the unweighted mean of four
subset accuracies, not pooled accuracy. Each candidate uses original greedy
default solver/oneGPU/batch256/all638. PT mixture is the only planned treatment;
identical SFT procedure, coverage, horizon, flags and catalog source bytes.
Different PT model/optimizer states are consequences of the treatment.

## What the results support

More-code is effectively flat overall (+0.0305pp), with Python-math improving
134→143 but arithmetic28→25, GSM49→48 and MBPP13→11. More-math scores33.3611%,
with arithmetic30, GSM53 and Python-math145, but MBPP9. Combined scores33.7550%:
arithmetic43 vs28 control is the largest observed gain, Python-math143 vs134,
but GSM44 vs49 and MBPP11 vs13. None improves MBPP count. These are tradeoffs,
not evidence that either domain has universally improved. Do not infer an optimal
pretraining:SFT ratio from this fixed-budget, fixed-SFT-horizon study.

## Conditional uncertainty

Paired stratified problem bootstrap,20000 resamples,seed0; original matched638
problem IDs and all raw output hashes checked. Overall changes and95% intervals:

- More code: +0.0305pp; [-3.5481, +3.5350]pp.
- More math: +1.2064pp; [-2.0642, +4.4726]pp.
- More math + code: +1.6002pp; [-1.8389, +5.0756]pp.

All intervals include zero. These are conditional on fixed checkpoints and
exclude training variance, adaptive search and multiplicity. No training
replicates; no conclusive overall improvement or saturation claim.

## Compute, coverage and provenance

Every candidate: C_PT=2.100013061124391e18, C_SFT=3.115939008778076e17,
C_RL=0, C_data=0; C_total=2.4116069620021985e18 FLOPs (80.386899%B).
FineWeb/FineMath reader epochs1 in every PT run. CodeParrot reader epochs3
for more-code/combined,1 for more-math; repeats follow full eligible ten-file
catalog traversal by frozen capacity proof. Reader counts include prefetch.
Actual consumed positions/source-FLOPs audited separately in each record.
Same SFT replay coverage in all3: no repeated large-source rows, small sources
max2 copies; exact counts in final_protocol_audit.json. Native crop/packing
means encoded token totals are not unique trained-token totals.

Remote archive receipt checksum flags/index anchors and actual raw output/metric
hashes checked. Selected checkpoint hashes reconcile with sealed indexes; model
weights were not downloaded/rehashed locally. All available compact indexed
files were hash/size checked by scripts.summarize_mixture_results.
Scratch archives remain temporary, not durable backups.

Reproduce aggregate/paired analysis with the four archived metrics/final_outputs.jsonl
files named control.jsonl,more_code.jsonl,more_math.jsonl,both.jsonl in an evidence
folder: `python -m scripts.summarize_mixture_results --evidence=<folder>
--output=<new-json-path>`. Full source/input hashes and candidate metadata in
records; machine-readable results in20261208-mixture-results.json.

## Audits and selection

Reasoning diagnostic5229948 and complete contract audit5230058 executed earlier;
see their recorded reviews. Control teacher-forced expression-introduction
top1=398/559 vs inside-call559/559; assisted generation is worse on the selective
140/373 internal-heldout cohort and requires raw-trace review before causal
interpretation. These are not official accuracy scores. All446 MBPP references
pass source tests;3633 Magicoder assistant targets truncate. Finite tests do not
prove general correctness and Magicoder static signature flags need inspection.
Do not release the premature selector or replace its rule after looking at scores.
A new audit-supported rule and capacity/packing proof are still required.

Actual Slurm allocated one-GPU wall times: more-code6:11:15,more-math6:07:35,
combined6:10:24; total18:29:14 (18.4872GPUhours), including gates/evaluation/archive
overheads. These are allocation hours, not active human work or model FLOPs.

## Detailed mixture and audit readout

All three use identical coverage-first SFT768, LR0.8 and occupied source shares:
GSM8K0.434285%, MBPP0.024384%, TinyGSM28.655692%, MetaMathQA9.194204%,
Magicoder4.513135%, SmolTalk57.178300%. These exclude padding and are occupied
position shares, not supervised-only token shares, dataset-row percentages or
nominal epoch weights. Nominal native mixture is GSM/MBPP2 copies each and one
copy of each larger source; only a finite prefix is packed by768. All actual
source coverage counts are in the frozen packing proof and final audits.

Pretraining token shares and allocations of total budget B:

| Model | PT shares web/math/code | Budget-B allocations web/math/code |
|---|---|---|
| Control |57.1429/28.5714/14.2857%|40/20/10%|
| More code |30/28.5714/41.4286%|21/20/29%|
| More math |30/55.7143/14.2857%|21/39/10%|
| Combined |20/45.7143/34.2857%|14/32/24%|

All PT allocations sum approximately70%B; SFT adds10.38646%B. Original corpus
identities unchanged. FineWeb/FineMath do not repeat; more-code and combined
enter partial third CodeParrot reader passes. They are not three complete passes.
Catalog traversal, buffering and cropped document tails must not be confused
with exact unique consumed token counts.

### Reasoning diagnostic5229948

Completed0:0. Same eligible140 of373 internal heldout GSM rows, fixed before
model outcomes. Largest exclusion:220 have no unique literal copy of the first
call expression in the immediately preceding source text. This selective cohort
can be easier than official validation. No comparison of its percentages against
full638 or official147-problem GSM accuracy is valid.

| Generation condition | Control | Half LR |
|---|---:|---:|
| Question only |89/140=63.5714%|79/140=56.4286%|
| Reference prefix before expression |62/140=44.2857%|56/140=40.0000%|
| Reference prefix before first call |62/140=44.2857%|55/140=39.2857%|

Teacher-forced expression-token top1: first introduction398/559=71.1986% control,
391/559=69.9463% halfLR; repeated inside-call559/559=100% and558/559=99.8211%.
These are individual token predictions given genuine prior reference tokens,
not autonomous expression-exactness or task success. The copying gap supports
investigating construction and subsequent reasoning; it does not identify a
single causal bottleneck or prove calculator competence on arbitrary expressions.

Reference prefixes increase tool use sharply: control emits8 total calls in
question-only,356 before-expression and558 before-call; halfLR0,295,533. Counts
are calls, not number of questions with calls. Assistance does not improve scores.

Bounded trace inspection on the first3 physical heldout rows (11,48,51) where
control question-only succeeds and before-call fails (post-outcome chosen examples,
not an unbiased sample or estimated prevalence) shows:

- Row11: calculators correctly evaluate60/3 and2*20; model adds an unnecessary
  40/2 and changes the correct40 to20.
- Row48: supplied expression64*.25 correctly yields16; model later treats a
  monetary amount as a number of quarters, recalculates and returns4 instead of8.
- Row51: model omits one person's weight, then divides the two-person sum by3.

This establishes concrete failures of state/units, inclusion of quantities and
solution termination in these examples while the observed calculator calls work.
It is not evidence that all assisted failures share these causes, or that a new
filter is justified. Raw traces verified SHA256
8c5a5400c70a224b9ac60004f7345b8dd3b4f7ea4ec6a146433b9775b3a2880b.

### Python-contract audit5230058

Completed0:0. Original37784 Magicoder and446 MBPP train rows only; original heldouts
excluded. All446 MBPP unchanged references pass complete source-provided tests,
all fit context, and all parse. Finite source tests do not establish correctness
for all inputs, but no corrupt MBPP reference labels were found by this check.

Magicoder:34040 fit context;3633/37784=9.6152% are cut inside assistant supervision.
Some additional non-fit conversations can truncate outside assistant spans, so
these counts need not be complements.36467 parse as extracted first code block.
Static requested/implemented signature checks:10748 match,1239 flag mismatch,
25797 unknown. Flags can reflect extraction/class/helper/contract ambiguity and
require manual source inspection; never automatically reject1239 as bad labels.
Semantic test status is unknown for all Magicoder rows: no uniform trusted test
harness was available. Embedded source asserts were inventoried, not assumed
safe/complete enough for a blanket execution pass or universal correctness claim.

Magicoder static operation coverage (overlapping categories, not true behavioral
classes): indexing16318; counting5220; conversion5240; aggregation2352; ordering1731;
filtering1463. MBPP:155,80,100,65,62,28 respectively. Counts do not establish optimal
quotas or task difficulty. Local argument/return/mutation and dependency evidence
is saved by row hash; ambiguous desired mutation remains unknown.

A valid next selection experiment requires a usable pool of complete general
function examples, training-only source inspection/testing evidence and sufficient
quota at matched length/fit/shares. The prematurely frozen85% AST-evidence selector
has not been scientifically justified by this audit. Keep5229952 and5229947 held;
new selection rule and fresh admission must precede policy updates. No claim that
these audits alone establish the route to40% or a pretraining/SFT budget optimum.
