# Completed raw-generation, execution and checkpoint diagnostics

Owner: vagrawal. Date: 2026-12-02, Europe/Zurich. Execution completed;
mechanical evidence checks passed; **awaiting independent scientific review**.
This supplements the [cohort analysis](report.md), rather than replacing its
original scores, checkpoint selections or uncertainty estimates.

## Evidence and integrity

Diagnostic attempt `20261202-vagrawal-fourdiag-01-diagnostic-a01`, Slurm 5171641,
completed all ten stages with exit 0. SLURM allocation: 9m46s on one L40S,
0.16278 GPU-hours. Recorder stages ran 10:39:28–10:48:01 CET. No training occurred;
policy lineage FLOPs did not increase. Inference is free under the project
training-FLOP budget, but allocated GPU time remains exploration usage.

- A two-item inference smoke passed before the diagnostic stages. It is a
  pipeline gate, not a quality measurement.
- All four final-model replays contain exactly 638 problems and reproduce every
  original extracted answer and correctness label: **zero output drift, zero
  correctness flips**. The previous original-control replay also has zero drift.
- All 1164 new code execution outcomes reproduce official correctness in the
  unchanged sandbox. Together with 291 original-control programs, the merged
  analysis covers 1455 executions and 455 visible MBPP test outcomes.
- All downloaded metric files were checked against sealed artifact hashes;
  27 indexed compact-record files were checked locally. The destination archive
  was reverified on Kuma: **67 files verified**, including imported model files.
  Integrity is separate from scientific review.
- Original official solver, all 638 problems, one GPU, evaluation batch 256,
  greedy single sample and unchanged 512 decode cap are preserved. No prompt,
  test, answer repair, scoring, protected source or training change was made.

The complete raw text, token IDs, code execution errors and checkpoint outputs
remain in the temporary scratch archive recorded in the
[run record](../../records/20261202-vagrawal-fourdiag-01-diagnostic-a01/review.md).
The user accepted scratch retention through the deadline; this is not a durable
backup. Compact summaries are committed, not the raw completions.

## SFT improves useful behavior, but does not establish reliable reasoning

The previous finding survives direct execution: 59 of the 65 Python-math cases
newly solved by SFT768 were original programs that executed but returned the wrong
number. This is substantive conditional program improvement, not recovered fences.

All five models emit code fences on **291/291** code problems. Every math response
has an extractable number. Thus neither missing fences nor a completely absent
numeric answer is the dominant problem under the official parser. This does not
prove perfect adherence to every requested format or exclude occasional parser
ambiguity. A correct number somewhere in an incorrect response is not sufficient
evidence of a format-only failure.

On GSM, calculator-output markers appear in **137/147** original responses,
130/147 Scale85, 130/147 Filter, but only **13/147 SFT384 and 12/147 SFT768**.
Meanwhile GSM successes rise from 13 to 41/40. Final-answer markers appear in
131/147 original responses and 144/147, 142/147 new SFT responses.

The new recipe shifts output style toward direct written solutions. It does not
merely teach the original calculator syntax better. This is consistent with the
expanded non-tool mathematical SFT supervision, but mixture and duration changed
together versus the original; source-level causal attribution is unmeasured.
Reduced calculator use itself is not proven beneficial. Original responses often
ask the calculator to evaluate the wrong relationship; a calculator cannot repair
incorrect problem interpretation.

Agent-reviewed illustrations, all preserved in the raw archive:

- `gsm8k_easy/1106`: divide 100 cm into 4 parts and each into 5. Original computes
  100/5, then /5, then multiplies by 4 and answers 16. SFT768 computes 100/4/5=5,
  with a coherent explanation. This repairs the quantitative relationship.
- `gsm8k_easy/655`: 15 pages, one-third written. Original subtracts 1/3 directly
  from 15 and degenerates into repeated tool calls. SFT768 computes 5 completed,
  then 10 remaining. This repairs interpretation and completion.
- `gsm8k_easy/1018`: 18 pages at 10 minutes per 3 pages. SFT768 answers the correct
  60, but first calls 18/3 "6 hours." Correct scoring does not guarantee a fully
  sound explanation. Do not equate benchmark success with faithful reasoning.
- `gsm8k_easy/0`: all five fail the egg-sales problem. SFT768 invents a two-day
  interval and confuses eggs with muffins. It finishes with a clear marker and
  the wrong answer. This is an interpretation/quantity failure, not truncation.
- `gsm8k_easy/873`: SFT384 writes 16×0.03=0.6 and 12−0.6=10; SFT768 also invents
  quantities and false calculations. Fluent sentences can conceal arithmetic
  and logical inconsistency. These examples are not a population coherence score.

## Code failures: semantics and runtime behavior dominate

The categories below are mutually exclusive execution outcomes. Syntax includes
SyntaxError and IndentationError; "other runtime" includes types, names, indexing,
timeouts and other exceptions. Assertion failures identify incorrect outputs,
not a unique cognitive mechanism.

| Python-math, n=200 | Pass | Syntax | Wrong result/assertion | Other runtime |
|---|---:|---:|---:|---:|
| Original | 80 | 4 | 110 | 6 |
| Scale85 | 81 | 1 | 106 | 12 |
| Filter | 68 | 0 | 114 | 18 |
| SFT384 | 107 | 7 | 82 | 4 |
| SFT768 | 117 | 5 | 74 | 4 |

Filtering makes Python-math syntax perfect on these cases while reducing correct
answers to 68. Syntactic validity is plainly insufficient. SFT improves the much
larger incorrect-result category, despite a few more syntax failures.

| MBPP, n=91 | Pass | Syntax | Wrong result/assertion | Other runtime |
|---|---:|---:|---:|---:|
| Original | 4 | 14 | 47 | 26 |
| Scale85 | 5 | 9 | 48 | 29 |
| Filter | 6 | 7 | 46 | 32 |
| SFT384 | 3 | 8 | 52 | 28 |
| SFT768 | 6 | 12 | 42 | 31 |

For SFT768, **73 of 85 MBPP failures** are assertion failures or other runtime
exceptions; 12 are syntax/indentation. Runtime exceptions include 15 TypeErrors,
8 NameErrors, 5 IndexErrors, one AttributeError, one ValueError and one timeout.
These support investigation of function contracts, data structures, variable
binding and edge cases, rather than assuming formatting explains low accuracy.

Concrete examples from the raw programs:

- MBPP173 requires a string with nonalphanumeric characters removed. Original
  and SFT768 return lists. Scale85 returns a string and passes. SFT384 returns
  the first eligible character. More SFT has not reliably preserved the contract.
- MBPP418 requires the longest element. Filter returns its length; SFT384 compares
  an integer with list values; SFT768 emits `Max = [None] * len()` without the
  required function. These are different semantic/runtime failures on one task.

### Passing the shown tests is not enough

| MBPP outcome | Original | Scale85 | Filter | SFT384 | SFT768 |
|---|---:|---:|---:|---:|---:|
| Pass visible tests | 7 | 10 | 12 | 11 | 11 |
| Pass official full tests | 4 | 5 | 6 | 3 | 6 |
| Visible pass, full fail | 3 | 5 | 6 | 8 | 5 |

SFT384 passes shown examples on 11 tasks but the official tests on only 3. This
is direct evidence of poor generalization beyond the examples. It is consistent
with weak edge-case/contract handling, but does not by itself establish deliberate
test memorization. Even a full-test pass need not prove universal correctness;
the cohort report documents an illustrative any-versus-all adjacency bug.

## Truncation and degeneration are secondary, not absent

| Generation stopping | Original | Scale85 | Filter | SFT384 | SFT768 |
|---|---:|---:|---:|---:|---:|
| At 512-step cap, all 638 | 33 | 30 | 37 | 30 | 15 |
| Capped responses that are wrong | 33 | 29 | 37 | 30 | 14 |
| MBPP capped and wrong | 9 | 5 | 2 | 9 | 5 |
| GSM capped and wrong | 8 | 5 | 9 | 0 | 0 |

SFT768 reduces cap hits; almost all GSM failures now finish rather than time out
at the decode limit. Only 5/85 MBPP failures are capped. A purely hypothetical
repair of all 14 capped wrong SFT768 responses, with everything else unchanged,
would add only ~2.50 aggregate percentage points. That is an upper bound for
those particular failures, not an expected gain or permission to alter decoding.
Uncapped responses can also be repetitive or unhelpful.

Keep inference settings fixed. Increasing the official cap or repairing outputs
would change the evaluation protocol and would not establish better training.

## Intermediate checkpoints resolve the loss-curve ambiguity

Each row is a full unchanged official evaluation. Counts are successes, with
denominators 200/147/200/91. Final checkpoints remain the original selections.

| Training run / step | Arithmetic | GSM | Python-math | MBPP | Final % |
|---|---:|---:|---:|---:|---:|
| 384-horizon / 200 | 17 | 31 | 97 | 7 | 21.445 |
| 384-horizon / 384 | 15 | 41 | 107 | 3 | 23.047 |
| 768-horizon / 200 | 18 | 29 | 90 | 7 | 20.355 |
| 768-horizon / 400 | 13 | 33 | 105 | 1 | 20.637 |
| 768-horizon / 600 | 15 | 39 | 111 | 3 | 23.207 |
| 768-horizon / 768 | 23 | 40 | 117 | 6 | 25.951 |

![Saved checkpoint diagnostics](checkpoint_diagnostics.png)

The longer run's held-out bpb worsens from 0.3804 at 200 to 0.4305 at 768, yet
aggregate task performance improves by **5.596 percentage points** over that
interval. The measured checkpoints do not support early stopping at 200 on bpb
alone. They also do not prove that further training beyond 768 will help.

MBPP is unstable: 7→1→3→6. Its best observed intermediate count is only one
above the final checkpoint, on 91 problems. Do not retrospectively replace the
selected final checkpoint with the best MBPP step. The two runs also have
different learning-rate trajectories at the same step because decay depends
on the declared horizon; their step-200 checkpoints are not identical controls.

The final checkpoint's higher overall score does not prove every capability
improves or the within-run changes are statistically reliable. Original paired
uncertainty estimates remain applicable; training variance is unmeasured.

## Implications for the next experiments

1. **Prioritize a fixed-compute Python-instruction SFT mixture test on the saved
   parent.** General problem-to-function behavior is the most visible gap.
   More Magicoder coverage is a plausible treatment; Python-math exposure alone
   has not produced broad MBPP competence. Keep mathematical sources and 20%
   chat, and profile compute shares rather than interpreting epoch weights as
   token proportions. The prior proposed Python50/math30/chat20 allocation is
   a testable starting point, not an empirically optimized mixture.
2. **Keep the proposed CodeParrot study controlled.** 30% web +20% math +20% code
   of total budget, compared with 40/20/10, tests raw code exposure. Existing
   data already use all ten catalog-export CodeParrot shards; profile packed
   first-pass capacity and record repetition. Apply the same SFT mixture/horizon
   to both parents. Changing both stages without a bridge control prevents
   attribution. Weak MBPP alone does not prove a pretraining bottleneck.
3. **Retain the 384/768 SFT comparison.** Late aggregate gains make dropping the
   longer horizon on bpb alone unjustified. Keep the schedule fixed during the
   mixture comparison. Earlier decay remains an independent future hypothesis,
   not a fix established by the curve.
4. **Treat complete-target selection as a separate experiment.** Existing SFT
   pools contain truncated Magicoder/chat examples. This is a training-data
   measurement; rare inference caps do not prove it causes the observed failures.
   A whole-conversation selection test must preserve source text, standard
   processing and matched compute, and must not be combined silently with the
   mixture treatment.
5. **Require official full-test gains and retained math performance.** Visible
   test passes, syntax rate, lower training loss and fluent explanations are
   insufficient promotion criteria. Report all subsets, fixes/regressions,
   paired uncertainty and independent review. Do not build training examples
   from these validation failures or change evaluation tests.

No additional training was submitted by this analysis. All next experiments
remain proposals. Model capacity, optimizer behavior and raw-code exposure could
also matter; this diagnostic cohort does not uniquely identify their effects.

## Reproduce this analysis

Fetch the metric directories and `run.json`/`artifacts.json` from the recorded
new diagnostic archive and the original erroraudit archive into separate local
directories outside Git. Run `scripts.merge_diagnostic_metrics` with those roots;
it validates hashes and requires the new run to be fully executed. Run
`scripts.analyze_answer_failures --models <cohort.json> --diagnostics <merged>`
using original producer outputs, which are separately hash-checked against their
records. Then run `scripts.summarize_completed_diagnostics --metrics <merged>
--summary <failure_summary.json> --out <fresh-directory>`. Each tool's `--help`
lists required output arguments. Finally use `scripts.plot_model_diagnostics
--analysis-dir experiments/analysis/20261202-four-model-diagnostics` to regenerate
figures from committed aggregate JSON. Use the pinned environment for original
model inference; the aggregation tools require no GPU or policy weights.

Machine-readable evidence: [completed audit](completed_diagnostics.json),
[full failure summary](full_failure_summary.json), and
[per-case annotations](full_case_annotations.csv). Error categories and selected
manual examples are diagnostics, not gold labels for model cognition.
