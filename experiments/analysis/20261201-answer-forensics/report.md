# Answer-level weaknesses of the two mixture models

Owner: vagrawal (data). Analysis date 2026-12-01. Status: original saved-answer
analysis and both full raw-generation/execution replays completed. Original outputs
and correctness reproduce exactly. Job **5166637** failed only in the final
SFT-density profiler; fixed profile-only retry **5167029** completed successfully. Independent
scientific review pending. This report preserves the initial failure and the successful retry separately.

## Assessment

The models have learned substantial response structure but have weak task-solving
reliability. Most failures cannot be explained by Python syntax or omitted
function names. There are clear examples of incorrect numerical relationships,
wrong operations, wrong return types, unjustified conditions and repetitive or
unfinished generation. Elementary arithmetic is particularly weak. Raw replays show readable but mathematically inconsistent explanations, working
calculator use on incorrectly chosen expressions, and a smaller population of
repetitive/capped outputs. Underlying training causes remain hypotheses.

This is not a diagnosis that every response is incoherent or that another fixed
amount of pretraining would cure it. We cannot separate insufficient optimization,
training-data coverage, SFT design, decoding degeneration and finite model capacity
causally from these final checkpoints alone.

Models: `20261201-vagrawal-webmath-01-data-a02` (13.2007%) and
`20261201-vagrawal-webmathcode-01-data-a02` (14.0598%). All original 638 answers for
each were inspected by deterministic parser/AST/category analysis. Original
scores and checkpoints are unchanged.

## Instruction structure versus substantive correctness

| Original saved-answer property | Web+Math | Web+Math+Code |
| --- | ---: | ---: |
| Python-math correct | 72/200 | 80/200 |
| Python-math syntactically valid | **198/200** | **196/200** |
| Expected top-level solution function among valid programs | 198/198 | 196/196 |
| Valid solution functions requiring unwanted arguments | 0 | 0 |
| Valid Python-math programs containing no return statement | **20** | **3** |
| MBPP correct | 1/91 | 4/91 |
| MBPP syntactically valid | **75/91** | **77/91** |
| Expected top-level function among valid MBPP programs | 75/75 | 77/77 |
| Valid MBPP functions containing no return statement | 2 | 0 |
| Math problems with a parseable final numeric answer | **347/347** | **347/347** |
| Math problems correct | 26/347 | 19/347 |

Among 291 code tasks per model, **18 programs have invalid syntax in each model**.
There are 218 and 207 incorrect code answers, respectively. Thus syntax alone
accounts for only 8.3% and 8.7% of code failures. After separating invalid syntax
and valid function ASTs with no return, **178 and 186 failures remain in valid
programs containing a return statement**. This is a structural partition, not a
runtime-cause classification: return presence does not prove every execution
path returns, returns the right type, or avoids exceptions. Nested functions can
also affect AST return detection. Runtime/error categories are reported below from the original Linux sandbox.

The models usually engage with the requested function interface. This argues
against blanket refusal or inability to recognize the task format. It does not
mean they comply with the full semantic contract. Returning a list instead of a
string or failing to return a value is a real contract failure, even when a code
fence or function name is correct.

**Math formatting is not automatically the problem.** The official parser accepts
`####`, “answer is”, boxed answers and a fallback final number. Every saved math
response has a parseable numeric answer, yet 321 and 328 are wrong. The official
solver itself adds `####` after extracting a number, so the marker in saved
outputs is not evidence that the model emitted it. The raw replay and sampled reasoning review below test this distinction; merely
finding the reference number somewhere in a trace does not establish a formatting failure.
Likewise, missing code fences in saved programs are expected normalization, not
proof of an instruction-following failure.

## Concrete, reproducible failure examples

These examples illustrate observed failure mechanisms; they are not a randomly
sampled estimate of their population frequency. IDs locate the exact immutable
saved outputs and original questions. No repaired output is scored as a model
result, and no validation example is used as training data.

**1. Quantity identification without correct computation.**
`python_math/xqNHNf18thgykLAa` asks for 4 books with 17 slices each: correct result 68.
Both programs reproduce these quantities and use a plausible function/docstring.
Web+Math first divides 4/17, then overwrites that result with 17*17, returning 289.
Web+Math+Code divides 17/17, returning 1. These are substantive wrong operations,
not extraction/fence problems. Fluent-looking scaffolding does not establish
correct mathematical reasoning.

**2. Reversed relation.** `python_math/smjqv5PrRHuGja3W`: Curtis had 211 cherries
and now has 65 after some were taken; the difference is 146. Web+Math computes
211-65 correctly. Web+Math+Code computes 65-211, producing -146. This is an
orientation error in the represented relationship despite valid Python.

**3. Wrong output type despite a reasonable intermediate algorithm.**
For `mbpp_easy/173`, Web+Math+Code iterates over characters and retains
alphanumeric ones, but returns a Python list rather than the required string.
The visible prompt itself compares against a string. This is API/return-contract
weakness, not a missing code block. Web+Math instead emits a malformed regex
program for this item.

**4. A condition that works for the shown example but breaks the general task.**
In `mbpp_easy/127`, Web+Math's multiplication function returns 0 whenever the
second argument is <=0. By direct inspection, it handles the shown positive-input
example but fails negative multipliers in the full test suite. Basic arithmetic
ability is obscured by an unjustified branch. This supports testing behavior
beyond the shown example, not a claim that all MBPP failures are edge cases.

**5. Repetitive generation prevents completion.**
`python_math/Ic5jCSy8KpHnIpw7` (Web+Math) asks how much farther 0.7 miles is than
0.6 miles. The program repeatedly assigns `distance_walked = 0.7` and never
returns. `python_math/jwZRvx34M3K7COgE` begins with an appropriate subtraction,
then grows identifiers such as `lime_given_to_now_now_...` without returning.
Web+Math+Code has examples of a function/docstring followed by hundreds of blank
characters (`python_math/4tM8rvfCSd6DwDBb`). These are visible generation pathologies,
not merely valid reasoning formatted differently. Raw replay confirms capped decoding for these unfinished examples; saved token
totals alone would not establish this.

## Coherence and degeneration: what was actually measured

A deliberately conservative static heuristic flags any repeated nonempty code
line appearing at least 5 times, an identifier at least 80 characters long, or a
whitespace block of at least 200 characters:

| Flagged saved programs | Web+Math | Web+Math+Code |
| --- | ---: | ---: |
| Python math | 19/200 | 7/200 |
| MBPP | 2/91 | 7/91 |

All flagged programs fail their original tests. The flags overlap and are not
mutually exclusive explanations; they are review indicators, not human coherence
labels. Web+Math+Code reduces unfinished/repetitive Python-math outputs but does
not eliminate degeneration or uniformly improve it across tasks. Three and one
GSM answers, respectively, contain extracted numbers at least 100 characters long,
including long repeated-zero strings.

Raw replay now supplies the missing math reasoning. An agent reviewed a fixed,
stratified random sample of **32 incorrect math answers** (8 from each model ×
each math subset, sorted pools sampled with seed 433). All 32 contain substantive
calculation, relationship or reasoning errors; none is an otherwise correct
solution lost solely to presentation. Most sentences are readable, but their
mathematical statements contradict the question, one another, or basic arithmetic.
One sampled trace loops until the cap. These are agent annotations of failures,
not independent labels or an estimate of coherence across all 1276 responses.
[IDs, sampling rule and explanations](manual_math_review.json).

Examples from that sample:

- Web+Math, `arithmetic/2ds-1192`: “70 - 20 = 60.” Clear English and a direct final
  answer; the calculation is wrong.
- Web+Math+Code, `arithmetic/2da-1462`: introduces a common denominator for 94+60,
  then claims 12*12=24. This is inappropriate procedure plus false arithmetic.
- Web+Math, `gsm8k_easy/222`: the calculator correctly produces 90-40=50 and
  90+50=140, then the model unnecessarily subtracts 90 and concludes 50.
- Web+Math+Code, `gsm8k_easy/1162`: computes 26/2=13 and 13-10=3, then performs an
  unjustified 10-3 and concludes 7. The correct answer appears as an intermediate
  result but is rejected by the model itself, rather than lost by extraction.
- Web+Math, `arithmetic/1dc-86`: correctly reaches (1*4)-2=2, then invents
  exponentiation and several contradictory operations, ending at 0.

Thus both mathematical competence and deciding when a solution is complete are
weak. Fluent explanations can imitate a solution's shape without preserving its
logic. We do not infer private internal reasoning from these observable traces.

## Dependence on task difficulty

Arithmetic IDs provide a direct benchmark stratum; values below are correct/count:

| Arithmetic group | Web+Math | Web+Math+Code |
| --- | ---: | ---: |
| Single-digit chained expressions | 2/13 | 1/13 |
| Two-digit addition | 2/39 | 2/39 |
| Two-digit subtraction | 3/37 | 0/37 |
| Two-digit multiplication | 4/43 | 3/43 |
| Three-digit addition | **0/35** | **0/35** |
| Three-digit subtraction | **0/33** | **0/33** |

Both score **0/25 on arithmetic items with negative reference results**. None
of those extracted answers has even the correct positive magnitude, so losing
only the minus sign would not repair them. Wrong answers equal one numeric
literal in the question for 19 arithmetic cases in Web+Math and 32 in the code
recipe; this is an observable copying pattern, not proof of a particular internal
mechanism.

These are basic tasks, not only advanced math or long proofs. Three-digit failure
and weak two-digit/chained performance are consistent with unreliable arithmetic
procedures and composition. Counts are small within groups; one model per recipe
cannot establish a general difficulty law.

For Python math, 192/200 prompts have exactly two numeric literals. A diagnostic
stratum identifies the unique single arithmetic operation mapping those literals
to the reference answer; it is not a gold reasoning-step annotation:

| Operator-consistency proxy | Web+Math | Web+Math+Code |
| --- | ---: | ---: |
| Addition | 13/39 | 7/39 |
| First literal minus second | 27/58 | 31/58 |
| Second literal minus first | **3/33** | **8/33** |
| Multiplication | 8/18 | 12/18 |
| First divided by second | 8/20 | 8/20 |
| Second divided by first | 10/24 | 12/24 |

The especially weak reversed-subtraction stratum motivates relation-direction
error review. Some prompts have awkward synthetic wording; operator strata
cannot replace semantic annotation. The remaining 8 cases contain more numeric
literals or do not fit this diagnostic. We do not infer difficulty from whether
a particular model happened to solve an item.

GSM has only 58/62/27 cases in <=2/3/>=4 numeric-literal groups. Success counts are
6/7/2 for Web+Math and 6/6/1 for Web+Math+Code. The lower observed rate in the last
group is suggestive but too sparse, and numeric-literal count is too crude, for
a strong complexity claim. The suite itself selects GSM problems with at most
roughly two calculation steps.

For MBPP, 62 programs use an expanded-input test harness, 29 another harness.
Web+Math passes 1/62 and 0/29; Web+Math+Code passes 3/62 and 1/29. Thus failures are
not confined to the expanded/adversarial-style harness. Visible/full-test replay finds only 5/91 and 7/91 pass even the shown tests;
4 and 3 of those fail the full suite. Most MBPP failures therefore occur before
edge-case generalization becomes the only issue.

## Undertraining, model capacity and SFT: hypotheses, not diagnosed causes

Previous logs show finite losses and continued validation improvement, with no
measured compute-optimal frontier. More training could help, but output failures
alone cannot tell whether more generic web data, different pretraining data, more
SFT, optimizer tuning or a larger model is the best use of compute.

The baseline SFT procedure has only 85 updates, 98,968 conversation exposures,
446 unique MBPP examples repeated 8 times, and a mixture containing substantial
chat and math-programming data. These are reasons to investigate coverage and
supervised-token allocation, not proof of insufficient training. Blindly repeating
the same narrow data can overfit. The completed CPU profile below measures truncation, supervision and padding
rather than assuming they explain the failures.

A diagnosis based only on final correctness cannot establish that a larger model
is necessary, that more epochs are necessary, or that output degeneration is
caused specifically by insufficient pretraining. It also cannot establish that
changing final-answer presentation would recover most mistakes.

## Full raw replay and execution results

Both replays cover all 638 IDs with **zero output-string drift and zero correctness
flips**. All 582 original full code-test outcomes reproduce. Raw traces are
faithful replays of the same checkpoints, not a training replicate or an originally
captured trace. All effective generation caps are 512; decode steps and the
terminal-excluded completions distinguish termination from exhaustion.

| Raw property | Web+Math | Web+Math+Code |
| --- | ---: | ---: |
| Arithmetic reaching cap | 8/200 | 9/200 |
| GSM reaching cap | 12/147 | 8/147 |
| Python-math reaching cap | 22/200 | 7/200 |
| MBPP reaching cap | 3/91 | 9/91 |
| GSM with raw `####` marker | 126/147 | 131/147 |
| GSM with calculator output tokens | 135/147 | 137/147 |
| Code answers with a code fence | 291/291 | 291/291 |

Cap exhaustion accounts for 44/539 and 33/535 total incorrect answers; the rest
terminate normally. These counts establish association, not that increasing the
cap would fix those answers. In observed loops, more tokens could extend the
loop. One capped GSM answer in Web+Math is correct despite exhaustion. Arithmetic
answers generally use prose without `####`, but all are extractable under the
official fallback, including correct ones.

Calculator output tokens are injected by the unchanged engine when execution
succeeds; their presence establishes tool execution, not a correct problem model.
The model can choose wrong expressions, attach correct numbers to wrong entities,
add gratuitous operations, or miscopy the result. Correct reference numbers occur
somewhere in 27 and 32 failed math traces, respectively, but include coincidental
prompt numbers and intermediate results; this is **not** a recovered-score claim.

| Original full code sandbox result | Web+Math | Web+Math+Code |
| --- | ---: | ---: |
| Python-math pass | 72 | 80 |
| Python-math assertion failure | 100 | 110 |
| Python-math syntax error | 2 | 4 |
| Python-math other exception | 26 | 6 |
| MBPP pass | 1 | 4 |
| MBPP assertion failure | 36 | 47 |
| MBPP syntax/indentation error | 16 | 14 |
| MBPP other exception or timeout | 38 | 26 |

Python-math remaining exceptions include undefined/unbound names and type errors;
MBPP has many type errors (20/19), as well as attribute/name/value/index errors,
recursion and one timeout. Assertion failure means an executed test disagreed;
it does not localize which arithmetic operation or edge case was wrong. Syntax,
runtime exceptions and wrong values are distinct observed mechanisms, with no
repaired programs counted as successes.

## Diagnostic execution and profiling retry

Job **5166637**, recipe `20261201-vagrawal-erroraudit-01.json`, separate checkout
`/home/vagrawal/cs433-llm/checkouts/erroraudit-01`, fresh output base/record.
Account cs-433, partition l40s, one GPU, 8 CPUs, online W&B wrapper, original pinned
environment. Initially requested 1h; shortened to 20m through `scontrol` for
backfill, with no code or model-setting change. It ran for 251 allocated seconds and failed only in the final profiling stage;
the successful preceding stages are retained. The reader incorrectly treated
Unicode separators embedded in JSON strings as record boundaries. This is an
analysis bug, not malformed training data. The fixed profile-only recipe uses
physical JSONL lines and supplies the original accumulation factor to the isolated
generator. Retry job **5167029**, new attempt/base, completed in 85 allocated seconds, with
no further inference or training. Combined allocation: 336 seconds /0.09333 GPU-hours.

The stages, all preserving original checkpoint lineage and hashed inputs, are:

1. A two-problem inference-only debug check of raw capture.
2. Original saved programs run through the unchanged execution sandbox, full
   tests and separate visible tests, retaining error type/stdout/stderr.
3. Full raw replay for Web+Math under the original official evaluator, solver,
   batch 256, all 638 problems, one greedy sample, 512-token cap and original prompts.
4. The same full raw replay for Web+Math+Code. Record any drift from original
   outputs/correctness; these are repeated evaluations, not training replicates.
5. Profile unique SFT conversation lengths, assistant-target retention and
   truncation by source; replay the unchanged trusted SFT data-generator function
   on CPU and require 85 updates/44,564,480 positions. Count actual consumed labels
   and padding, excluding the next prefetched batch. No policy training occurs.

The generation observer returns the original engine outputs unchanged and records
raw text, token IDs, per-problem caps and decode steps before solver normalization.
Terminal/cap classification is explicitly inferred from the engine's returned
steps and terminal-excluded completions. CPU tests check alignment/fail-closed
behavior; 44 tests passed before the first attempt; 45, including a Unicode reader regression,
passed locally and in the pinned Kuma environment before the profile retry. A full
training smoke was not run because these are analysis-only observers; the
relevant integration smoke is saved-model inference. No protected file was edited.

The retry successfully reproduces the original **85 updates /44,564,480 positions**
using the unchanged CPU data generator and original microbatch/accumulation. It
counts consumed targets, excluding prefetch: **33,116,090 supervised positions
(74.31%)**, **594,523 padding positions (1.334%)**, zero all-masked consumed
microbatches. Padding is a small measured cost, not the main diagnosed waste.

| SFT source | Unique conversations | Truncated at 1025 tokens | Nominal retained assistant targets after repetition | Share |
| --- | ---: | ---: | ---: | ---: |
| GSM8K ×4 | 7,100 | 0 | 2,963,628 | 9.02% |
| MBPP ×8 | 446 | 0 | 345,472 | 1.05% |
| TinyGSM ×1 | 21,000 | 0 | 3,623,912 | 11.03% |
| SmolTalk ×1 | 46,000 | 19,581 (42.57%) | 25,921,266 | 78.90% |

These source shares use the nominal weighted pool, **32,854,278 targets**. They
are not an exact source attribution of the 33,116,090 realized packed labels:
the generator finishes the optimization step after crossing the pool boundary,
so it can consume some repeated conversations. This distinction is preserved.

Only SmolTalk truncates; it loses 5,132,700 of 31,053,966 possible unique assistant
targets (16.53%), with 626 conversations retaining no assistant targets. This
shows some target-completeness concerns in chat data, but **not truncated GSM,
MBPP or TinyGSM solutions**. SmolTalk still dominates nominal supervision. Thus
“85 updates” obscures both a small, heavily repeated MBPP pool and a much larger
chat-label allocation. It motivates a controlled SFT allocation/completeness
study, not a claim that chat data caused the errors or must simply be removed.

[Profile JSON](sft_profile.json), [failed-attempt review](../../records/20261201-vagrawal-erroraudit-01-diagnostic-a01/review.md),
[successful retry review](../../records/20261201-vagrawal-erroraudit-profile-02-diagnostic-a01/review.md).
W&B: [raw/code diagnostic](https://forge.coreweave.com/wandb/zeusisgreat-indian-institute-of-technology-bombay/cs433-experiments/runs/6m73p6ro),
[SFT profile retry](https://forge.coreweave.com/wandb/zeusisgreat-indian-institute-of-technology-bombay/cs433-experiments/runs/isdfl5hq).

## Next experiments this evidence motivates

1. **Separate presentation from computation.** The completed replay argues against prioritizing markers/fences alone. Preserve the official solver;
   numeric markers and code fences alone are unlikely to explain the large valid
   but incorrect program population. Do not count repaired outputs as new official
   scores.
2. **Prioritize relation-to-computation and contract coverage.** For the SFT owner,
   test permitted catalog mix changes emphasizing diverse function tasks and
   word-problem-to-operation mappings. Magicoder's allowed Python instruction data
   is a candidate to compare with the small repeated MBPP pool. Preserve original
   source text and adapters; no generated arithmetic drills, validation examples,
   rewritten answers or teacher outputs may be added.
3. **Test completion/termination quality separately.** Capture confirms capped repetitive code. Inspect the training targets' completeness and
   truncation and compare bounded SFT mix/length changes. More verbose reasoning
   targets are not automatically helpful under the fixed 512-token evaluation cap.
   Existing GSM calculator-enabled training is an allowed avenue if raw tool-use
   diagnostics reveal a gap; the inference engine/prompt remain fixed.
4. **Measure SFT learning curves before calling it undertrained.** A new diagnostic
   evaluation of saved SFT steps 25/50/75/85 could show whether performance is still
   rising, peaked early or trades tasks off. Intermediate metadata's `val_bpb` can
   be stale because the configured bpb interval exceeds the whole SFT run; it must
   not be mistaken for a fresh loss measurement. Original final-step selection
   remains unchanged until a separate candidate-selection study is declared.
5. **Use targeted controls.** Exact same pretraining checkpoint/optimizer lineage
   for SFT comparisons, identical evaluation and one declared changed factor.
   Training replicates are required for reliable gain claims. A capacity/batch/
   optimizer study belongs to the pretraining collaborator and needs equal-compute
   controls; current mistakes do not justify an automatic larger-model run.

## Concrete follow-up sequence

The SFT token profile is complete. The next diagnostic would be saved SFT-step
learning curves using existing weights (not submitted by this report). These can
show late improvement or task trade-offs without spending a new training lineage;
they cannot by themselves establish a missing-coverage cause.
No additional training experiment is launched by this report.

For the **data track**, a defensible next controlled proposal is to use the
Web+Math+Code recipe as control and exchange 10 budget percentage points of web
for math: **30% FineWeb /30% FineMath /10% CodeParrot pretraining**, plus the same
baseline SFT. Keep total pretraining compute equal to the existing 40/20/10 run,
including integer batch rounding; same source pools, packing, architecture,
optimizer, tokenizer, SFT and evaluation. Hypothesis: more math-relevant exposure
improves numerical relationship selection; code share stays fixed. Primary readout
would be math family accuracy, with all four subsets, final score and uncertainty
reported. This is a proposed math/web trade-off, not an asserted improvement or a
pure FineMath benefit independent of removing web. Recompute exact steps/source
counts and first-pass capacity before declaring the immutable experiment.

For the **SFT track**, use one identical pretraining parent to compare original
baseline SFT with an allowed instruction mix emphasizing diverse Python contracts
and math relations. Any SFT change must be owned by that collaborator or explicitly
labelled integration; it is not a controlled data-pretraining ablation. Choose
one factor at a time after the profiling/learning-curve evidence. Do not change
the fixed solver, generation cap or validation content to mask current failures.

## Reproduction and evidence

[Static summary](static_summary.json) and [per-ID annotations](case_annotations.csv)
contain all denominators and proxy definitions, with no full raw-generation dump
in Git. Input output-file SHA256 values are checked against each sealed artifact
index. Correctness labels come from the original official results. The categorized
examples above are selected illustrations, not independent reviewer annotations.

```bash
python -m scripts.analyze_answer_failures \
  --webmath <webmath-archive>/metrics/final_outputs.jsonl \
  --webmathcode <webmathcode-archive>/metrics/final_outputs.jsonl \
  --out <fresh-analysis-directory>
```

Add `--diagnostics <diagnostic-archive>/metrics` to incorporate the completed
original-code runtime results and raw replay metrics (as in [replay summary](replay_summary.json)). Preserve this initial state and report any drift;
raw replay text must not be silently presented as an unobserved original trace.
