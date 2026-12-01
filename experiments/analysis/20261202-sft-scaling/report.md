# Completed six-source SFT scaling results

Owner: vagrawal. Analysis date: 2026-12-02 (Europe/Zurich).
Status: both model jobs executed successfully; mechanical evidence audit passed;
independent scientific review pending. No reviewer sign-off claimed.

## Official validation performance

All models use the original official solver, all 638 validation problems, one
GPU, batch256, one greedy sample and fixed512-token generation cap. Percentages
below are computed once from fractions; the final score equally weights all four
subsets rather than pooling correct answers.

| Metric | Original 85-step SFT | Six-source 384 steps | Six-source 768 steps |
|---|---:|---:|---:|
| Arithmetic | 6/200 (3.00%) | 15/200 (7.50%) | 23/200 (11.50%) |
| GSM8K easy | 13/147 (8.84%) | 41/147 (27.89%) | 40/147 (27.21%) |
| Python math | 80/200 (40.00%) | 107/200 (53.50%) | 117/200 (58.50%) |
| MBPP easy | 4/91 (4.40%) | 3/91 (3.30%) | 6/91 (6.59%) |
| Math family | 5.92% | 17.70% | 19.36% |
| Code family | 22.20% | 28.40% | 32.55% |
| **Final score** | **14.0598%** | **23.0470%** | **25.9511%** |
| SFT / full budget | 1.1495% | 5.1932% | 10.3865% |
| **Cumulative / full budget** | **71.1500%** | **75.1937%** | **80.3869%** |

The 768-step model is the highest observed validation score in our completed
study so far. It is not independently verified or a hidden-test performance
claim. MBPP remains weak:85/91 failures even in that model. Original versus384
loses one MBPP success despite substantial gains elsewhere.

## Lineage, compute and actual runtime

Both new jobs load the same pretraining step5176 of
`20261201-vagrawal-webmathcode-01-data-a02`, with identical model/metadata/optimizer
input hashes. They start a fresh SFT stage from BASE, not from the old85-step
SFT model. No new pretraining or RL was performed.

| Quantity | 384 | 768 |
|---|---:|---:|
| Slurm job | 5167795 | 5167796 |
| Actual SFT updates | 384 | 768 |
| SFT compute positions | 201,326,592 | 402,653,184 |
| Supervised positions, exact CPU packing replay | 132,620,660 | 265,219,720 |
| Pretraining FLOPs | 2.100013061124391e18 | identical |
| New SFT FLOPs | 1.557969504389038e17 | 3.115939008778076e17 |
| Cumulative training FLOPs | 2.2558100115632947e18 | 2.4116069620021985e18 |
| Training-loop time | 20.94 min | 42.34 min |
| Full Slurm allocation incl setup/eval/archive | 31m06s | 58m05s |

Budget is B=3e18; all checkpoints remain within the nominal budget. Data-model
selection cost and RL are zero. World size1, same d12 model, context1024,
batch512, microbatch32, accumulation16, bf16, SDPA fallback. Original optimizer
loading succeeded, with identical reset SFT LRs; source/lock hashes match control.
Actual consumed update counters match the CPU preflight horizons. The CPU source
and label attribution is a reproducible generator replay, not extra runtime
instrumentation of forward/backward batches.

Shared successful smoke5167793 allocated266 seconds, shared prep5167794 allocated
719 seconds. Two model jobs allocated1866+3485 seconds. Total revision02 allocation:
6336 seconds =1.76 one-GPU hours, including preparation/smoke. Add105 seconds from
the user-cancelled revision01 smoke: whole SFT study1.789167 allocated GPU-hours.
New model-training exploration costs sum4.673908513167114e17 FLOPs, plus tiny smoke
training; reused pretraining must not be counted twice as newly executed work.

## Data mixture actually used

All six allowed sources were present. Prepared train pools: GSM7,100; MBPP446;
TinyGSM100,000; MetaMathQA GSM-derived100,000; Magicoder Python20,000;
SmolTalk46,000. Same rendered/truncated data and mixture string in both jobs;
only horizon and normalized LR progress differ.

| Source | Occupied-position share,384 | Occupied-position share,768 |
|---|---:|---:|
| GSM8K | 4.420% | 4.432% |
| MBPP | 0.222% | 0.223% |
| TinyGSM | 22.164% | 22.143% |
| MetaMathQA | 31.019% | 31.030% |
| Magicoder | 22.205% | 22.141% |
| SmolTalk | 19.970% | 20.031% |

These are occupied-position shares from exact CPU replay, padding separate, not
example or assistant-target shares. Contributions approximately double between
runs as intended. Padding and assistant-target proportions appear in the audit
JSON. Pool weights exceed realized epochs because the common pool has headroom
and the explicit update horizon ends training first. Do not mistake the mixture
string weights for completed epochs per source.

The unmodified conversation cap truncates2/100K TinyGSM,0 MetaMath/GSM/MBPP,
1942/20K Magicoder,19581/46K SmolTalk examples. Zero retained targets occur for58
Magicoder and626 SmolTalk conversations. These are coverage limitations, not proof
of the cause of remaining evaluation errors. Source text was never rewritten.

## Strength of the comparisons

Against old85-step SFT,384 gains8.9872 percentage points and768 gains11.8913.
Fixed-checkpoint stratified paired-problem bootstrap intervals (10,000 draws,
seed0):

| Comparison | Final change | 95% paired-problem interval |
|---|---:|---:|
| Original ->384 | +8.99 pp | +5.72 to +12.22 pp |
| Original ->768 | +11.89 pp | +8.38 to +15.43 pp |
| 384 ->768 | +2.90 pp | **-0.42 to +6.23 pp** |

The old comparison changes source coverage, mixture, supervised-token allocation
and duration together. It supports the new overall recipe on these checkpoints,
not a claim that all gains came from extra compute or that any one source caused
them. The384vs768 comparison holds parent/source pools/proportions/optimizer
settings fixed, but the normalized LR schedule stretches with horizon. Their
ranking remains inconclusive under evaluation-sample uncertainty. Intervals do
not include SFT/pretraining training variability; each design has one trained
checkpoint, not training replicates.

768 versus384: arithmetic+8 correct, Python math+10, MBPP+3, GSM-1. GSM therefore
shows no observed benefit from doubling beyond384; this does not establish a
true plateau. Paired gains/regressions are saved in JSON: improvements do not
mean every formerly correct answer stays correct.

## Held-out loss: evidence against blindly extending SFT

Both new models start at bpb0.5610 on the identical new mixture holdout. The384
run reaches0.3746 at200 and0.3701 at384. The768 run reaches0.3804 at200,
0.3917 at400,0.4071 at600 and**0.4305 at768**. Its last smoothed training loss is
0.215845, versus0.364094 for384. These are different quantities (train CE versus
val bpb); only compare each quantity with its own history.

Falling training loss alongside worsening held-out bpb is consistent with
next-token overfitting or a distribution trade-off. It is not proof of catastrophic
forgetting, and it does not contradict the observed higher final task score:
held-out mixture loss and exact math/code task accuracy measure different things.
Native bpb cannot be compared directly against the old four-source holdout.

Recommendation: evaluate predeclared diagnostic intermediate SFT checkpoints
before spending still more SFT compute. Steps200/400/600 already exist in the
768 run. Such a new checkpoint study must retain all scores, label its selection
protocol and not silently replace these originally preselected final results.
No additional training or diagnostic GPU job was launched for this report.
MBPP-specific answer/error analysis remains warranted given the low absolute score.

## Evidence and reproduction

[Audit JSON](comparison_audit.json) contains scores/counts, paired outcomes,
budget terms, source proportions, curves, model hashes and mechanical checks.
The compact records retain full input lineage, source hashes, metadata and archive
locators. Scratch archives preserve outputs/logs, every weight/optimizer shard and
raw/processed data under the user-approved temporary retention policy. The runner
verified the sealed archive destinations and exported home compact evidence.
Downloaded log/output/compact-file hashes were checked locally; binary weights
were not rehashed locally. Independent scientific review remains pending.

```bash
python -m scripts.report_sft_scaling \
  --inputs <directory-containing-both-run-log-and-metric-folders> \
  --control-inputs <original-webmathcode-logs-and-metrics> \
  --out <fresh-output-directory>
```
