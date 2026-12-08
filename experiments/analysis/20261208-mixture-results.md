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
