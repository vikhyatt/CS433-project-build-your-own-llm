# Basic diagnostics of the SFT-quality and scaling experiments

Owner: vagrawal. Date: 2026-12-03, Europe/Zurich. Saved-evidence analysis
executed; integrity checks passed; **awaiting independent scientific review**.
No training, model inference, checkpoint selection or evaluation settings changed.

## Scope and results

Compared the preselected final checkpoints on all 638 official problems. Scores
are the official equal-weight average of the four subset accuracies, not the
fraction correct across all 638. Original solver outputs remain authoritative.

| Final model | Budget used | Arithmetic /200 | GSM /147 | Python-math /200 | MBPP /91 | Overall |
|---|---:|---:|---:|---:|---:|---:|
| Original parent, balanced SFT768 control | 80.39% | 23 | 40 | 117 | 6 | 25.951% |
| Code-heavy parent, same balanced SFT768 | 80.39% | 14 | 38 | 122 | 9 | 25.935% |
| 75% pretraining +15% balanced SFT1109 | 89.99% | 25 | 44 | 106 | 6 | 25.506% |
| Complete-chat selection, balanced SFT768 | 80.39% | 18 | 40 | 118 | 4 | 24.902% |

The complete-Magicoder fresh retry, job **5183258**, was still RUNNING at
the live check, elapsed 26:02 on kl019. It has no final result in this analysis.
The failed predecessor's step750 is not substituted for the intended step768.

Against the control, previously computed paired-problem 95% bootstrap intervals
are: code-heavy -0.016pp [-3.770,+3.618], scale90 -0.445pp [-3.939,+3.020],
complete-chat -1.049pp [-4.545,+2.469]. All include zero and exclude training
variance. Thus these experiments have not established an overall improvement;
they do not establish universal pretraining saturation or an optimal SFT budget.
See the original [code-parent](20261203-codeparent-result.json),
[scale90](20261203-scale90-result.json), and
[complete-chat](20261203-chatcomplete-result.json) audits for checkpoint hashes,
stage FLOPs, exact recipes, lineage and uncertainty methodology.

## 1. Longer SFT shows a widening generalization gap

Native held-out bits per byte (lower is better):

| SFT step | Control | Code-heavy parent | Scale90 |
|---|---:|---:|---:|
| 0 | 0.5610 | 0.5614 | 0.5575 |
| 200 | 0.3804 | 0.3758 | 0.3751 |
| 400 | 0.3917 | 0.3924 | 0.3917 |
| 600 | 0.4071 | 0.4087 | 0.4096 |
| Final | 0.4305 (768) | 0.4322 (768) | 0.4982 (1109) |

Scale90 continues to 0.4358 at800 and 0.4815 at1000. Its final smoothed
training cross-entropy is lower, 0.178961 versus control0.215845, while its own
held-out bpb deteriorates after200. This is consistent with overfitting to the
SFT training distribution. It is not a proof that step200 is the best downstream
checkpoint: our [earlier checkpoint diagnostics](20261202-four-model-diagnostics/completed_diagnostics.md)
showed the original model's official score improving from20.36% at200 to25.95%
at768 despite worsening bpb. Teacher-forced likelihood and task success differ.
The longer native LR schedule and finite shuffled mixture also change with the
longer horizon; this is not an isolated test of extra identical updates.

Complete-chat's own curve is0.5413 ->0.3431 ->0.3740 ->0.4136 ->0.4574 at
0/200/400/600/768. The same within-run warning occurs. Its selected chat holdout
changed, so its absolute bpb is not a fair cross-run comparison with the control.

Pretraining itself still learns: scale90 held-out bpb decreases from0.967805
at5000 to0.954578 at5545, and all three source readers remain in their first
pass. The original same-mixture parent ends at0.956835 at5176. These modest
likelihood gains do not translate into a demonstrated final aggregate gain.
Increasing both pretraining and SFT together cannot attribute the outcome to one
stage, nor determine a compute-optimal ratio.

## 2. More SFT compute mainly increases exposure to fixed pools

The packing audit measures about65.87% supervised positions for control-sized
balanced SFT and65.86% for scale90. Padding/masking efficiency therefore does
not explain the failure of scaling by itself. With unchanged unique pools,
1109 rather than768 updates gives44.4% more SFT compute, predominantly by
re-presenting source conversations.

| Source | Unique training rows | Mean row presentations, 768 | Mean row presentations, 1109 |
|---|---:|---:|---:|
| GSM8K | 7,100 | 13.81 | 19.94 |
| MBPP | 446 | 12.26 | 17.67 |
| TinyGSM | 100,000 | 3.59 | 5.18 |
| MetaMath | 100,000 | 5.38 | 7.78 |
| Magicoder | 20,000 | 6.38 | 9.22 |
| SmolTalk | 46,000 | 2.39 | 3.44 |

These are stream conversation counts divided by pool size, not a claim that
every row appears equally often, and not counts of unique content across sources.
The768 counts use the code-parent design's identical balanced SFT construction.
The generator's logged global epoch1 does not mean each source row appears once:
epoch multipliers construct a repeated finite mixture before shuffling.

Complete-chat removes clipping but changes the selected population and holdout.
Supervised density falls to64.36%, and chat supervised positions fall from61.90M
to56.54M at approximately the same20% occupied-position share. Complete targets
do not automatically mean more assistant supervision per FLOP or more useful
examples. The new pool is refilled with shorter complete conversations; this is
not the original rows with their truncation repaired. No gain is established.

## 3. Wrong numbers and valid-looking incorrect programs dominate

| Static property of official extracted outputs | Control | Code-heavy | Scale90 | Complete-chat |
|---|---:|---:|---:|---:|
| Math: no parseable number /347 | 0 | 1 | 0 | 0 |
| Math: wrong parseable number /347 | 284 | 294 | 278 | 289 |
| Python-math: syntax valid /200 | 195 | 198 | 193 | 197 |
| Python-math: failed despite valid syntax + required function | 78 | 76 | 87 | 79 |
| MBPP: syntax valid /91 | 81 | 77 | 82 | 81 |
| MBPP: failed despite valid syntax + required function | 74 | 68 | 76 | 77 |

No official per-problem token-allowance violations occur in any of these four
cohorts. This does **not** show that the512 decode cap was never reached.
The math solver replaces raw responses with an aggregated numeric answer, and
code extraction removes fences. These files cannot establish raw reasoning
coherence, format-only error rates, or generation stopping reasons. Static valid
syntax also cannot distinguish assertion failures from runtime errors. No new
sandbox replay or raw-generation capture was needed for this basic analysis.

For scale90, even generously fixing every syntax-invalid Python-math program
would recover at most7 of94 failures;87 already parse and define the required
function. MBPP has76 of85 failures in that same valid-syntax/function category.
Syntax cleanup alone is consequently a small part of the remaining problem.

Examples inspected in the original saved answers, without executing or repairing
them; IDs retained here rather than full validation prompts/programs:

- `python_math/jDQNHMxELKgcKJrU`: control correctly subtracts6 from32;
  scale90 adds them. Complete-chat both uses the wrong relationship and refers
  to an undefined variable. This separates semantic and name-consistency errors.
- `python_math/x1qr8QkpO9POXqvP`: control uses33/4=8.25; code-heavy uses
  floor division33//4. The program is well formed but chooses the wrong operation.
- `mbpp_easy/201`: scale90 references undefined`ls` and its loop can index
  past the end; complete-chat returnsFalse for every nonempty list; code-heavy
  introduces an irrelevant length-parity condition. None is rescued by fences.
  The passing control also has a logically incomplete general implementation:
  passing this finite suite is not proof of correctness on every input.
- `mbpp_easy/173`: code-heavy and complete-chat repair the control's output-type
  mistake, returning a cleaned string rather than a list. Gains are substantive,
  but coexist with regressions on other problems.

## 4. Task tradeoffs and churn explain the aggregate plateau

Scale90 gains34 previously failed Python-math problems but loses45 previously
correct ones: net-11. On MBPP it gains4 and loses4, leaving6/91 unchanged.
The code-heavy parent gains42 and loses37 Python-math items, and gains6/loses3
MBPP items, but loses9 net arithmetic and2 net GSM successes. The overall tie
therefore hides a shift toward code and away from math, not identical behavior.

Difficulty proxies remain weak points: three-digit arithmetic groups total68
items, with control0, code-heavy0, scale902, complete-chat0 correct. Negative
arithmetic is1/25,1/25,1/25,0/25 respectively. GSM prompts with at least four
numeric literals score4/27,3/27,7/27,5/27. These are predefined structural
strata, not gold difficulty annotations or significant subgroup discoveries.

## Actions supported by this evidence

1. **Do not spend the next budget increment on extra repetitions alone.** First
   isolate a data-diversity intervention: expand permitted unique Python SFT
   examples at fixed compute, source shares, parent, context and training knobs.
   Audit the available catalog pool and source-level repetition before defining
   that experiment; retain every allowed source. This tests novelty rather than
   another unidentifiable mixture/duration combination.
2. **Measure downstream trajectories before proposing early stopping.** Reuse
   saved intermediate checkpoints at a small predeclared set of steps for a
   diagnostic comparison on these matched parents. Keep the current final scores
   and selections unchanged. Validation bpb alone is insufficient for reselection;
   adaptive use of the official validation suite increases selection bias.
3. **Separate the stages when testing allocation.** A matched-total study on
   pretraining/SFT allocation is needed to test a ratio. The75+15 experiment
   simultaneously changes parent and SFT horizon. Do not infer that15% SFT is
   intrinsically worse, or that pretraining has stopped learning.
4. **Wait for the complete-Magicoder final before stacking filters.** Chat-only
   completeness has not improved the score. If the code-only intervention also
   fails, prioritize unique task-relevant diversity and source balance over
   increasing completeness filtering or repeated code exposure blindly.

These are recommendations, not new training submissions or protocol changes.
Data changes must use the standard permitted catalog pipeline, never transformed
validation examples, generated solutions or edited source text. Optimization/LR
experiments would cross the user's data-track boundary and must be declared
separately.

## Evidence and reproduction

[Machine-readable diagnostics](20261203-sft-quality-basic-diagnostics.json)
contain all subgroup counts, paired gains/losses, source hashes, native bpb curves
and packing summaries. All four638-row output files and all four SFT logs were
SHA256-checked against their committed producer/recovery artifact indexes.
The recovered chat score is anchored to the evaluation-only record; its training
log remains anchored to the failed producer. Failure evidence is preserved.

Core categorization uses the existing unchanged module:

```bash
python -m scripts.analyze_answer_failures --models /tmp/models.json --out /tmp/fresh-analysis
```

`models.json` maps the four labels to `run_id` and locally downloaded `outputs`
paths. Use the exact run IDs in the linked JSON and retrieve
`metrics/final_outputs.jsonl` from each record's archive locator, not W&B.
The module verifies all IDs and hashes before analysis. Supplemental counts
intersect failed outputs with successful`ast.parse` and the suite's required
top-level entry-point name; presentations divide recorded packing conversation
counts by recorded training-pool rows. The JSON also preserves the script SHA256.
Full raw answers/logs remain in their original archives outside Git. Packing
evidence is in the existing
[preparation record](../records/20261202-vagrawal-sftquality-02-prep-a02/metrics/sft_allocation.json).
No training or GPU smoke was run for this read-only analysis; no executable
training, tokenizer, evaluator, solver, protected file or dependency changed.
