# What the new SFT and pretraining experiments changed

Owner: vagrawal. Analysis date: 2026-12-02, Europe/Zurich.
Status: **completed**: saved-answer, lineage, difficulty, paired-outcome,
training-loss, raw replay, sandbox execution and intermediate-checkpoint analysis.
Slurm 5171641 completed all stages; destination archive verified (67 files).
Independent scientific review pending.

**Read the [completed diagnostic findings](completed_diagnostics.md)** for raw
calculator/format/cap evidence, execution categories and the full checkpoint
curve. All four final-model replays match original outputs without drift.

## Main assessment

The strongest observed improvement is the six-source SFT recipe's ability to map
word problems into useful calculations/programs. It is not principally an increase
in Python syntactic validity or compliance with the required function wrapper.
Of65 Python-math problems newly solved by SFT768 versus the old control,59 had
previously executed but failed the numeric assertion. Those are substantive
behavioral improvements, not recovered code fences.

The improvement is narrow and uneven. Three-digit-category arithmetic remains
almost entirely unsolved; signed arithmetic, reversing quantitative relationships,
fractional answers and general Python contracts remain unreliable. Higher scores
come with substantial per-problem regressions. SFT768 has the highest observed
score but does not uniformly dominate SFT384, the filter model, or the old control.

The new pretraining treatments have not demonstrated a reliable final-score gain
under original85-step SFT. That is different from proving pretraining cannot help.
Their task trade-offs and held-out modeling losses change; both remain conditioned
on a weak post-training procedure. Applying the same stronger SFT to these saved
pretraining parents is needed to test complementarity.

## Evidence coverage

| Evidence | Current state |
|---|---|
| Original full638 scores and per-problem correctness | Audited for all five models |
| Source/retained metadata/log/output hashes, suite, architecture, effective settings and ledgers | Audited |
| Static code syntax/function/return/repetition, numeric parsing and benchmark strata | Measured on all3190 outputs |
| Selected program comparisons and regressions | Agent-reviewed; illustrative, not population labels |
| Original control's raw completions and execution causes | Available from previous faithful replay, zero drift |
| Four new models' raw reasoning, cap/EOS counts, calculator behavior | Complete; 2552 responses, zero output/correctness drift |
| Four new models' detailed sandbox exception and visible/full-test counts | Complete; all 1164 execution outcomes reproduce |
| Existing intermediate SFT checkpoint task scores | Complete; four full-suite evaluations, original selections preserved |

An inference-only two-problem smoke passed. The completed diagnostic job ran
1164 original programs and364 visible MBPP tests in the unchanged Linux sandbox,
full raw official inference for all four final models, and full official evaluation
of SFT384 step200 and SFT768 steps200/400/600. Original final checkpoints remain
preselected; this is a new diagnostic protocol, not original checkpoint selection.
No new training, prompt changes, scoring changes or protected edits occur.

The job subsequently completed in 9m46s of allocated L40S time. The original
queued scheduling estimate was provisional. Raw outputs, indexed archive hashes
and the exported compact record are now available; see the completed supplement.

## Comparison at a glance

Original means original three-source pretraining plus original85-step four-source
SFT. Scale85 and Filter also use original85-step SFT. SFT384/768 share the exact
original pretraining weights/optimizer and use the new six-source SFT mixture.

| Official accuracy, % (correct/n) | Original | Scale85 | Filter | SFT384 | SFT768 |
|---|---:|---:|---:|---:|---:|
| Arithmetic | 3.00(6/200) | 6.00(12/200) | 10.50(21/200) | 7.50(15/200) | 11.50(23/200) |
| GSM8K easy | 8.84(13/147) | 6.12(9/147) | 9.52(14/147) | 27.89(41/147) | 27.21(40/147) |
| Python math | 40.00(80/200) | 40.50(81/200) | 34.00(68/200) | 53.50(107/200) | 58.50(117/200) |
| MBPP easy | 4.40(4/91) | 5.49(5/91) | 6.59(6/91) | 3.30(3/91) | 6.59(6/91) |
| **Final** | **14.060** | **14.529** | **15.154** | **23.047** | **25.951** |
| Total budget /B | 71.150% | 84.999% | 71.150% | 75.194% | 80.387% |

All use the original official638 suite and solver, one GPU, batch256, greedy1
sample, fixed512 cap. Four subsets receive equal weight in the final score.
Comparing raw correct/638 would use the wrong scoring formula.

![Official task accuracies](task_accuracy.png)

Against Original, fixed-checkpoint stratified paired-problem bootstrap intervals
(10,000 draws, seed0): Scale85+0.47pp[-2.35,+3.31], Filter+1.09pp[-2.13,+4.27],
SFT384+8.99pp[+5.72,+12.22], SFT768+11.89pp[+8.38,+15.43]. SFT768-SFT384+2.90pp
has interval[-0.42,+6.23]. These exclude training variability and do not supply
independent training replicates or prove causal attribution to a single source.

The filtered model's aggregate gain hides a Python-math regression: arithmetic+15,
GSM+1, Python-12, MBPP+2 correct versus Original. Scale85 changes these by+6,-4,+1,+1.
These are changes in task balance, not evidence that every capability stayed still.

## What SFT improves: executable problem solving

### The Python gains primarily repair wrong results

| Newly solved Python-math cases versus Original | SFT384 | SFT768 |
|---|---:|---:|
| Total newly solved | 49 | 65 |
| Original program ran but failed numeric assertion | **45** | **59** |
| Original syntax error | 3 | 3 |
| Original runtime exception | 1 | 3 |
| Previously correct cases now wrong | 22 | 28 |
| Net gain | +27 | +37 |

The old execution categories come from the prior original-code sandbox replay,
whose correctness reproduced exactly and whose hash is checked in this analysis.
Every new success is from the original official scoring, not a repaired answer.
The table supports improved program behavior. It does not prove a private internal
reasoning process or uniquely attribute the change to MetaMath/TinyGSM/Magicoder.

Selected cases show changes in quantity selection, operation choice and completion:

- `python_math/xqNHNf18thgykLAa`:4 books ×17 slices. Original divides17/17;
  SFT768 correctly multiplies4*17. Scale85 and Filter also solve it. SFT384 instead
  produces unfinished quoted text. Do not cherry-pick this as SFT-only evidence.
- `python_math/smjqv5PrRHuGja3W`:211 cherries before,65 after, amount removed146.
  Original and SFT384 reverse subtraction; SFT768 and Scale85 return211-65.
  Filter overwrites the first quantity and subtracts a variable from itself.
- `python_math/4tM8rvfCSd6DwDBb`:44 removed,74 remaining, initial count118.
  Original/Filter produce whitespace rather than useful computation; SFT384
  computes74-44, while SFT768 reconstructs74+44. This separates finishing the
  function from choosing the correct relation: SFT384 finishes but is still wrong.
- `python_math/zU0yKmF6EAH18Ajx`:Original starts106-11 correctly, then overwrites
  the result through extra operations and returns11. SFT768/Scale85 directly
  return106-11=95. Avoiding unnecessary subsequent calculations matters.

The new SFT recipe puts substantially more absolute supervision into relevant
math/code examples and expands TinyGSM21K->100K, adds100K MetaMath GSM-derived
examples and20K Magicoder Python examples. It changes both coverage and duration.
That is consistent with better task alignment; the current experiments do not
identify how much each individual source contributed.

### Formatting/interface was already mostly learned

| Static saved-program property | Original | Scale85 | Filter | SFT384 | SFT768 |
|---|---:|---:|---:|---:|---:|
| Python-math syntax valid /200 | 196 | 199 | **200** | 193 | 195 |
| Expected solution() among valid Python-math programs | all | all | all | all | all |
| Valid Python-math functions requiring unwanted arguments | 0 | 0 | 0 | 0 | 0 |
| Valid Python-math functions without a return statement | 3 | 10 | 10 | 2 | 1 |
| MBPP syntax valid /91 | 77 | 82 | 85 | 83 | 81 |
| Expected MBPP function among valid programs | 77 | 81 | 84 | 82 | 80 |
| Math outputs with parseable number /347 | 347 | 347 | 347 | 347 | 347 |

Filter has perfectly parseable Python-math syntax yet the lowest Python-math
accuracy among these five models. SFT768 improves Python-math correctness by37
while syntactic validity is one answer lower than Original. This directly argues
against syntax cleanup as the main explanation for the SFT gains.

Some interface failures exist, but they are a minority. Missing code fences in
saved programs are expected: the official solver removes them. Saved math `####`
markers are also introduced by aggregation. Neither proves the model emitted
that format. Original raw replay already showed fences on291/291 code answers
and calculator outputs on137/147 GSM answers. More SFT did not merely make a
previously unavailable calculator available; new routing/expression/copy behavior
still needs the pending raw diagnostics.

Parseable numeric output does not establish correct raw reasoning. A correct
number somewhere in a trace also does not prove a format-only loss. The new math
explanations were discarded by the original solver, so new raw English coherence,
wrong-last-number selection and calculator-use categories remain unknown here.

## What is still weak: arithmetic and relational robustness

![Difficulty strata and SFT loss](difficulty_and_loss.png)

### Elementary arithmetic does not generalize reliably

Counts below are benchmark group IDs, not a guarantee both operands have the
named number of digits and not gold reasoning-step labels.

| Arithmetic group, correct/n | Original | Scale85 | Filter | SFT384 | SFT768 |
|---|---:|---:|---:|---:|---:|
| Single-digit chained expressions /13 | 1 | 1 | 2 | 2 | 3 |
| Two-digit addition /39 | 2 | 3 | **12** | 2 | 2 |
| Two-digit subtraction /37 | 0 | 3 | 1 | 6 | **12** |
| Two-digit multiplication /43 | 3 | 4 | 5 | 3 | **6** |
| Three-digit addition /35 | 0 | 1 | 1 | 1 | **0** |
| Three-digit subtraction /33 | 0 | 0 | 0 | 1 | **0** |
| Negative-result items /25 (overlaps groups above) | 0 | 0 | 0 | 0 | **1** |

The768 model's arithmetic gain is concentrated in two-digit subtraction, not
reliable multi-digit calculation. Filter's arithmetic gain is concentrated in
addition. This is inconsistent with a simple claim that any one recipe learned
a broadly reliable arithmetic algorithm. It also cautions against treating higher
aggregate scores as monotonic competence on all problem classes.

### Operation selection improves unevenly

A proxy classifies192 Python-math questions with exactly two numeric literals by
the unique arithmetic operation mapping those literals to the reference. It is
not semantic ground truth or a definitive difficulty annotation.

| Proxy, correct/n | Original | Scale85 | Filter | SFT384 | SFT768 |
|---|---:|---:|---:|---:|---:|
| Addition /39 | 7 | 12 | 8 | 19 | **21** |
| First minus second /58 | 31 | **36** | 27 | 32 | 35 |
| Second minus first /33 | 8 | 2 | 6 | 8 | **13** |
| Multiplication /18 | 12 | 10 | 10 | 11 | **14** |
| First divided by second /20 | 8 | 10 | 6 | **15** | 13 |
| Second divided by first /24 | 12 | 10 | 11 | **18** | 16 |

SFT improves addition and division strongly, while reversal remains difficult:
even SFT768 misses20/33 reverse-subtraction cases. More SFT also trades off some
of the384 model's division successes. Some synthetic source wording is awkward;
these strata motivate semantic review rather than proving precise difficulty.

GSM numeric-literal-count strata (a crude proxy, not step count) show gains beyond
only the smallest prompts. Original solves6/58,6/62,1/27 in <=2/3/>=4 groups;
SFT384 solves25/58,10/62,6/27; SFT76818/58,18/62,4/27. The recipes shift performance
between groups. The small denominator27 and one model per design do not establish
a general scaling law or a true complexity ceiling.

## SFT is not monotonic per problem

SFT768 fixes65 old Python-math failures but loses28 old successes. Between the two
new SFT models, Python math has42 fixes and32 regressions; GSM has16 fixes and17
regressions, despite almost the same total score. Thus a flat aggregate can conceal
large changes in which questions the model handles.

Selected regressions:

- `python_math/2acHOC5t7mQIOFXQ`:reference31/10=3.1. Original/SFT384/Filter use
  true division. SFT768 uses floor division and returns3. This violates the numeric
  contract, even if a discrete-object interpretation seems plausible.
- `python_math/22YPoUZ4sPwaeQaT`:Original correctly computes192-88=104. SFT768
  reverses subtraction, SFT384 averages quantities and Scale85 simply returns88.
  The relational weakness has not disappeared after SFT.

The next study should inspect retention/regression counts, not only wins or the
single best aggregate. Do not infer that each corrected item reflects a robustly
learned abstract rule, or that every regression is catastrophic forgetting.

## General code is still the largest capability gap

MBPP final scores range only3/91..6/91. New SFT gains concentrate in Python math,
which is closer to TinyGSM's training format, rather than a broad recovery of
programming competence. The six-source mixture's MBPP allocation is only~0.22%
of occupied positions. Actual MBPP conversation exposures are2725 at384 and5469
at768, versus3568 nominal in the old mixture. All use only446 unique MBPP training
examples. Magicoder broadens instruction coverage, but its effect is not isolated.

Only task41 is solved by all five models. SFT768 loses three of Original's four
MBPP successes and gains five others. This is fragile task churn, not a stable
large solved set.

Concrete contracts that remain weak:

- `mbpp_easy/173`, remove nonalphanumeric characters:Original and SFT768 return
  a list rather than the requested string. SFT384 returns only the first eligible
  character. Scale85 returns a string correctly. Basic return-type/iteration
  contracts are still unreliable even with valid syntax and a correct function name.
- `mbpp_easy/418`, return the longest element:Filter returns its length instead;
  SFT384 compares a list with an integer length; SFT768 emits `len()` with no
  argument and no required function. These are semantic/runtime/interface failures.
- `mbpp_easy/127`, multiply integers:SFT384 passes with a direct product; SFT768
  produces an invalid signature. More updates do not reliably preserve even this
  simple solution.

A caution about what passing means:for `mbpp_easy/201`, SFT768 and Filter pass the
unchanged official tests, but their code returns true if ANY adjacent elements
are equal, rather than checking ALL elements equal. By inspection, `['a','a','b']` would
return true despite the natural all-equal specification implying false. This
illustrative nonexecuted counterexample is not added to evaluation or training,
and the official success is preserved. Some successes are brittle under properties
not covered by the supplied tests; accuracy is not a proof of complete competence.

Detailed exceptions/timeouts and visible-pass/full-fail counts are now measured
in the unchanged Kuma Linux sandbox and reported in the completed supplement.
All1164 new outcomes reproduce official correctness. Generated programs were
not executed locally on macOS, whose sandbox protections differ.

## Degeneration and completion

Same static flags as the earlier audit:nonempty stripped code line length>=8
repeated>=5 times; identifier length>=80; or whitespace block>=200 characters.

| Flagged code outputs | Original | Scale85 | Filter | SFT384 | SFT768 |
|---|---:|---:|---:|---:|---:|
| Python math /200 | 7 | 9 | 10 | 8 | **5** |
| MBPP /91 | 7 | 4 | 2 | 7 | 5 |

These are review indicators, not human coherence labels. SFT768 reduces some
Python-math degeneration and no-return programs; SFT384 does not uniformly do so.
Scale85/Filter each still have10 valid Python-math functions with no return.
Whitespace loops and unfinished quoted text occur in the selected examples.
The completed raw capture now identifies stopping reasons and calculator
behavior; see the supplement for counts and agent-reviewed examples.
Metered total tokens include prompts/tools and cannot answer that question alone.

## Training losses and why more compute is not a complete diagnosis

### Longer SFT can improve task score while worsening next-token validation

Both new SFT models have an identical six-source holdout.384 bpb goes0.5610 ->
0.3746 at200 ->0.3701 at384.768 goes0.5610 ->0.3804 at200 ->0.3917 at400 ->0.4071
at600 ->0.4305 at768. Training loss keeps falling, with last smoothed CE0.3641
versus0.2158. CE and bpb are distinct units and should not be directly compared.

This divergence is consistent with next-token overfitting or a task/distribution
trade-off, not proof of a particular failure mechanism. The completed full-suite checkpoint curve now shows overall score rising
20.355% ->20.637% ->23.207% ->25.951% at steps200/400/600/768 despite
worsening bpb. MBPP counts fluctuate7 ->1 ->3 ->6. See the supplement;
next-token validation alone would have given a misleading early-stop signal.

### Pretraining did not necessarily stop learning

All logged new pretraining steps have finite losses, all source counters remain
in epoch1 and actual allocations/ledgers match plans. Each run's own pretraining
loss continues to improve. Cross-run native pretraining bpb is not directly
comparable when mixture/filtered holdout changes.

The ORIGINAL four-source SFT holdout is identical across Original/Scale85/Filter:

| Same-holdout SFT bpb | Original | Scale85 | Filter |
|---|---:|---:|---:|
| Before SFT | 0.6073 | **0.5938** | 0.6089 |
| After85 steps | 0.40677 | **0.40294** | 0.40544 |

Scale85 models this distribution slightly better, yet final task accuracy barely
changes. This does not prove useful pretrained capabilities were learned, but
it prevents claiming that the extra training had no modeling effect. A weak
85-step SFT procedure could still mask differences in how well parents can adapt.
No compute-optimal parameter frontier or Chinchilla ceiling was measured.

Filter removed848,959/4,188,430 raw documents (**20.27% of documents**), leaving
3,334,011 training documents. That is not a measurement of20.27% redundant or
useless training tokens. It combines language confidence and line-repetition
selection; per-rule effects were not separately measured. Source text, tokenizer,
other pretraining sources and original SFT stayed fixed. Removal of that magnitude
still yields no reliable aggregate gain here, so more aggressive filtering is
not justified by this score alone.

## Initial proposals and updates after completed diagnostics

These were initial bounded proposals. The [completed supplement](completed_diagnostics.md)
updates their priorities using the raw and checkpoint evidence. No new training
was submitted.

1. **Use the saved checkpoint curves first.** Inspect exact task scores, fixes,
   regressions, cap behavior and raw examples at the declared intermediate steps.
   Do not select a best step retrospectively without recording a new selection
   protocol and all candidate scores.
2. **Test strong-SFT/pretraining complementarity.** Apply the exact same six-source
   SFT recipe/horizon to the saved filtered or Scale85 PRETRAINING checkpoint,
   holding post-training fixed. Filter+384/768 would remain~75.19%/~80.39% total,
   matching the current SFT controls; Scale85+384/768 would be~89.04%/~94.24%.
   Both remain below nominal budget. Start with a matched-budget filter-parent
   comparison or the cheaper384 horizon. This tests a gap in the existing design;
   current weak-SFT results do not answer it. Recompute ledger and preserve parent
   optimizer provenance; never add the old85-step SFT as an unintended ancestor.
3. **Improve complete task-aligned supervision at fixed compute.** In the current
   six-source pools,1942/20K Magicoder and19581/46K SmolTalk conversations truncate;
   58/626 retain no supervised targets. A whole-conversation selection policy
   retaining complete targets within the existing context, with unchanged text,
   is a reasonable controlled hypothesis if raw replay confirms completion issues.
   Rebuild through the standard pipeline, preserve20% chat while testing one
   change, and replace removed mass with catalog material rather than silently
   shrinking compute. Held-out bpb after changing the selection is not a matched
   old-holdout comparison.
4. **Prioritize coverage over blindly repeating446 MBPP items.** Profile allowed
   Magicoder short-function/return-contract coverage and math relation direction,
   fractional and signed-answer coverage before selecting a treatment. Keep MBPP
   repetition bounded; a large weight increase would mostly replay the tiny pool.
   Use existing catalog train examples only. Do not generate arithmetic drills,
   rewrite malformed source questions, train on validation examples or distill
   model/teacher answers.
5. **Test schedule only if task curves support it.** At768 updates the unchanged
   warmdown ratio0.5 starts decay after384, while held-out loss worsens after200.
   A fixed-mixture/fixed768 test changing ONLY warmdown ratio0.5->0.75 would begin
   decay near192. This is a justified optimization hypothesis, not a guaranteed
   fix or a reason to change both data and schedule together. Wait for the task
   curve before prioritizing it; bpb alone is not the project objective.
6. **Confirm promising gains and retain all failures.** Repeat actual SFT training
   when practical, report fixed-seed limitations, and do not mistake repeated
   inference for a training replicate. Keep full task breakdowns and paired
   regressions; stronger aggregate performance can conceal lost capabilities.

## Reproduction and evidence

- [Score/lineage audit](score_lineage_audit.json):all638 IDs/counts/means, protected,
  training/model/lock/suite source, raw/compact hashes, effective settings, finite
  steps, stage fingerprints, ledgers, paired outcomes and uncertainty.
- [Static failure summary](static_failure_summary.json) and
  [per-ID annotations](static_case_annotations.csv):all3190 original outputs.
- [Selected manual program review](manual_code_review.json):IDs, selection rule,
  program hashes and clearly labelled interpretations/counterexample. Agent
  annotations are not independent scientific sign-off.
- [Diagnostic study](../../studies/four_model_diagnostics_2026-12-02.md),
  [immutable recipe](../../../configs/experiments/20261202-vagrawal-fourdiag-01.json)
  and [launch receipt](../../launches/20261202-vagrawal-fourdiag-01.json).

Run `scripts.compare_model_diagnostics` with a JSON mapping labels to `{run_id,
outputs}` and a second mapping labels to restored archive directories containing
logs/metrics. Run `scripts.analyze_answer_failures --models <same-map> --out <fresh>`
for static diagnostics. When the new job completes, use the dedicated merge helper to verify downloaded
metrics and combine the prior original-control raw/code replay. Keep its raw
output directory outside Git:

```bash
python -m scripts.merge_diagnostic_metrics \
  --new-archive <restored-fourdiag-archive> \
  --old-archive <restored-20261201-erroraudit-01-archive> \
  --out <fresh-temporary-merged-metrics>
python -m scripts.analyze_answer_failures \
  --models <five-model-original-output-map.json> \
  --diagnostics <fresh-temporary-merged-metrics> \
  --out <fresh-detailed-failure-analysis>
```

The old diagnostic's SFT-profile failure does not invalidate its successful raw/
code stages. The new helper requires complete new execution unless partial use
is explicitly requested. Inspect alignment drift before interpreting replay traces.
Update this report's pending table, manually inspect new paired math traces, record
intermediate checkpoint scores and append the actual diagnostic cost/review.
Regenerate figures with `python -m scripts.plot_model_diagnostics --analysis-dir <this-analysis-directory>` using Matplotlib/NumPy. Original source/output archives remain authoritative; compact Git records are
metadata, not backups of weights. New raw replay text must never be silently
presented as an originally observed generation. Scratch retention remains the
user-approved temporary policy. No policy training was performed by this analysis.
