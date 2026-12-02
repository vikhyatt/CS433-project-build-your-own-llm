# Code-focused experiments: findings and next decisions

Owner: vagrawal. Date: 2026-12-02, Europe/Zurich. Execution and mechanical audits
complete; **awaiting independent scientific review**. No new policy training was
launched for this analysis. Two bounded diagnostic jobs completed: raw/code/data
audit 5179673 (10m02s), and matched-likelihood/cutoff probe 5179812 (7m42s).

## Assessment

Prioritize SFT data quality and controlled transfer tests at the current budget.
Do not conclude that pretraining has hit a capacity ceiling. More CodeParrot
improved held-out code modeling substantially but did not improve MBPP under the
original weak SFT. More generic Python SFT exposure also failed to improve the
matched final score. These are transfer/data-allocation results, not evidence
of a broken training pipeline or inability to learn code.

The most concrete data issues are context fit, target completeness and task
coverage. The current 20K Magicoder pool mixes short functions with long programs
and library-specific tasks. Chat and code conversations are often cut inside an
assistant response. Increasing their repetition before addressing these issues
is a weak next bet. The original balanced six-source mixture remains the best
observed starting recipe; its 25.95% is not independently verified as an optimum.

## Measured outcomes and uncertainty

All rows are original official 638-problem final evaluations, one GPU, batch 256,
greedy single sample, unchanged 512-token cap. Values are percent, not pooled correct/638.
P means pretraining allocation in percent of totalB, ordered web/math/code.

| Model | P allocation | SFT | Total%B | Arithmetic | GSM | Python-math | MBPP | Overall |
|---|---|---|---:|---:|---:|---:|---:|---:|
| Original control | 40/20/10 | original85 | 71.15 | 3.00 | 8.84 | 40.00 | 4.40 | 14.06 |
| More FineMath | 40/33.85/10 | original85 | 85.00 | 6.00 | 6.12 | 40.50 | 5.49 | 14.53 |
| Basic FineWeb filter | 40/20/10 | original85 | 71.15 | 10.50 | 9.52 | 34.00 | 6.59 | 15.15 |
| New code-heavy parent | 30/20/20 | original85 | 71.15 | 6.50 | 4.76 | 31.00 | 4.40 | 11.66 |
| Original six-source | 40/20/10 | 384 | 75.19 | 7.50 | 27.89 | 53.50 | 3.30 | 23.05 |
| New Python-focused | 40/20/10 | 384 | 75.19 | 7.50 | 20.41 | 57.50 | 2.20 | 21.90 |
| Original six-source | 40/20/10 | 768 | 80.39 | 11.50 | 27.21 | 58.50 | 6.59 | 25.95 |
| New Python-focused | 40/20/10 | 768 | 80.39 | 10.50 | 26.53 | 57.50 | 7.69 | 25.56 |

Exact counts, family scores, stage budgets, selected steps/hashes and resolved
settings are in [score_lineage_audit.json](score_lineage_audit.json). The three
new treatments have matched controls with unchanged architecture, source pools,
optimizer procedure and official evaluation. Pretraining treatment changes only
mixture. Each new SFT treatment changes only mixture against its matched horizon.

| Matched comparison | Overall change, pp | Paired-problem95% interval |
|---|---:|---:|
| Code-heavy versus original parent, original SFT | -2.40 | [-5.25,+0.45] |
| Python-focused versus original SFT384 | -1.15 | [-4.04,+1.80] |
| Python-focused versus original SFT768 | -0.40 | [-3.80,+3.02] |
| New Python-focused768 versus384 | +3.65 | [+0.59,+6.75] |

Bootstrap:10000 draws, seed0, paired by problem and stratified by subset, with
equal-subset aggregation. These intervals exclude training variation and have
no multiple-comparison correction. They do not establish a reliable negative
mixture effect or a universal benefit from longer SFT. No training-seed replicate
has been run; re-evaluating the same checkpoint is not one.

![Matched experiments and uncertainty](matched_comparisons.png)

## The code-heavy model learned code; transfer is the unresolved question

The matched source-only validation probe uses the same 524288 model positions
per source and byte-identical batches across both final pretraining checkpoints.
This is a likelihood diagnostic, not the official benchmark.

| Held-out bits per byte, lower is better | Original base | Code-heavy base |
|---|---:|---:|
| FineWeb | 1.01076 | 1.02956 |
| FineMath | 0.73722 | 0.73690 |
| CodeParrot | 0.48747 | 0.42180 |

Code loss improves by about 13.5%, web loss worsens about 1.9%, and math likelihood
is almost unchanged. Code validation stays in reader epoch 1; web/math readers
enter epoch 2 with buffering/cycling, identically across models. These are matched
finite probes, not full-domain expectations or independent training replicates.

Therefore additional code exposure is not intrinsically useless. What failed
here is transferring the new representations to instruction-conditioned task
correctness under original SFT85. Less web exposure is also part of the treatment;
this does not isolate code repetition from the removal of general text.

The identical MBPP count hides churn: three newly solved problems and three lost
successes; only one success is shared. Code-heavy newly learns direct powers,
dictionary merging and a correct uniqueness predicate, but loses other tasks.
Python-math fixes23 and regresses41, net-18. The model did not simply stand still.

The full allowed CodeParrot export contains470278 unique training documents. The
new run reaches reader epoch2, consuming775347200 code positions versus387673088
in the control. It encodes~4.397B code tokens to supply those positions: a
packed/encoded ratio~17.6%, reflecting long documents and prefix cropping plus
prefetch. This is not a claim that17.6% of content is unique or that unconsumed
encoded tokens are charged as training. Repeated files can replay the same
prefixes rather than expose new tails. Profile this before allocating more raw
code compute; do not infer a causal cropping effect from the ratio alone.

The current parameter count is286.26M total/110.10M repository scaling parameters,
and70% pretraining is~2.714B positions. Neither the heuristic tokens-per-parameter
ratio nor these few task scores establishes a Chinchilla frontier. Native
pretraining losses are not cross-comparable when mixture/holdout changes.

## What fails in generated programs

New final-model raw replay reproduces every original answer/correctness label,
and all 873 new code execution outcomes reproduce. Together with older controls,
analysis covers5104 responses and2328 code outcomes. No repair or rescoring occurs.

| MBPP outcomes, n=91 | Pass | Syntax/indentation | Assertion/wrong result | Other runtime |
|---|---:|---:|---:|---:|
| Original SFT85 | 4 | 14 | 47 | 26 |
| Code-heavy+SFT85 | 4 | 14 | 48 | 25 |
| Original six-source384 | 3 | 8 | 52 | 28 |
| Python-focused384 | 2 | 16 | 36 | 37 |
| Original six-source768 | 6 | 12 | 42 | 31 |
| Python-focused768 | 7 | 17 | 39 | 28 |

The new 768 model's 67/84 MBPP failures are incorrect results or other runtime
exceptions. Syntax also worsens versus the matched control. All three new models
emit code fences on 291/291 code tasks; their math responses have extractable
numbers. Formatting is not the main bottleneck, though rare parser problems
cannot be ruled out by these counts alone.

Only 4/84 MBPP failures in new768 reach the generation cap. Its visible/full
MBPP test passes are 13/7: six solutions pass the shown examples and fail the
full tests. New384 passes 6 visible tests but only 2 full tests. This demonstrates
poor generalization beyond shown examples, not deliberate memorization by itself.

Selected agent-reviewed cases, with program hashes in [manual_code_cases.json](manual_code_cases.json):

- MBPP173, remove nonalphanumeric characters: code-heavy uses a regex retaining
  underscores/whitespace, new384 returns a set, new768 returns None on its first
  alphanumeric character. These break predicate, return-type or completion contracts.
- MBPP418, longest element: code-heavy compares a length with itself and returns
  None; new768 calls max on an integer; new384 degenerates into whitespace. One
  failure category would not describe all three mechanisms.
- MBPP93, powers: all three new models use direct exponentiation and pass, while
  the matched older examples fail. This is a concrete positive code-learning result.
- MBPP133, sum negative items: new768 adds the required sign predicate; several
  controls/new variants sum every item instead. The conditional matters more
  than familiar syntax.
- MBPP470, neighboring tuple sums: new384 has a correct zip-based solution,
  lost to malformed syntax at768. More updates do not uniformly preserve skills.

Actual new GSM traces also show fluent but invalid reasoning, not merely a
format problem. New384's speed problem(`gsm8k_easy/1127`) misassigns the car
relationships and states120×1.25=160. New768's reading-rate problem(`/1018`)
changes3 pages/10minutes to18 pages/10minutes and then states1.8×10=16. The
code-heavy model's fraction problem(`/1232`) asks the calculator to compute
20−1/4 rather than the relevant fraction of20. Each has a final marker; each
regresses a matched-control success. Correct tool arithmetic cannot fix a wrongly
chosen expression. These are selected examples, not population coherence labels;
[trace hashes](manual_math_cases.json) identify the archived evidence.

The new Python768 model has12 capped Python-math failures versus5 in original768,
and13 static degeneration flags versus5. Completion deserves attention, but most
failures are uncapped. Negative-result arithmetic remains0/25 in all three new
models; three-digit categories have only0/68,1/68,1/68 successes. These are benchmark
strata, not gold complexity levels. Do not turn validation examples into training.

## The SFT change altered information density and task balance

Physical source shares are not assistant-target shares or exact gradient weights.
Prompt tokens, masks and padding still cost compute and provide conditioning.
The following counts use exact CPU replay of the unchanged training generator.

| At768 updates | Original six-source | Python-focused |
|---|---:|---:|
| Physical positions | 402653184 | 402653184 |
| Supervised positions | 265219720 | 254817553 |
| Supervised fraction | 65.87% | 63.28% |
| Padding fraction | 2.48% | 2.40% |
| Magicoder mean document exposures | 6.39 | 10.00 |
| MBPP mean exposures | 12.26 | 16.43 |

We increased generic code's occupied share22.16%->34.7%, while reducing TinyGSM
22.16%->15% and MetaMath31.02%->25%. Math-related answer targets(GSM+MetaMath+
TinyGSM) drop~59.92%->48.44%; Magicoder answer targets rise16.54%->26.95%.
No new unique documents were added. This is more repetition of a fixed pool,
fewer total answer targets and a substantial redistribution away from math.

At384, Python-math gains8 successes but GSM loses11 and MBPP loses1, explaining
the aggregate regression. At768, MBPP gains1 but arithmetic/Python/GSM lose2/2/1.
An extra MBPP pass contributes only0.275 overall percentage points. Preserve
all tasks when choosing a recipe rather than optimize one small subset.

![Physical allocation and supervised targets](source_allocation.png)

## Concrete source-quality and coverage findings

| Unique source pool | Magicoder | SmolTalk |
|---|---:|---:|
| Documents | 20000 | 46000 |
| Conversation exceeds1025 tokens | 1942(9.71%) | 19581(42.57%) |
| Cut through supervised assistant span | 1884(9.42%) | 18231(39.63%) |
| No supervised targets survive | 58 | 626 |

The cutoff flag requires assistant labels at positions1024 AND1025 in the full
rendering. It distinguishes cutting an answer from merely cutting a later user
turn. About 13.66% of retained Magicoder supervised tokens and 62.07% of retained
chat supervised tokens belong to conversations with a cut assistant span. This
does **not** mean those tokens are false, or that all earlier turns are incomplete.
Packing preserves rendered conversations, but rendering has already clipped
long conversations to1025 tokens(1024 shifted input/target positions). It therefore
motivates selecting complete targets within the existing context before
increasing repetition. A causal performance benefit is still unmeasured.

Magicoder's extracted parseable blocks have a different profile from MBPP train:
6397/20000 are at most10 nonempty code lines, versus380/446 in MBPP. Over half
of Magicoder examples contain imports; detected modules include NumPy, Django,
PyTorch, requests and pandas. These can be valid code, but are not the same skill
distribution as simple function contracts. First-block extraction is a proxy,
not a correctness check or a validated filter. MBPP training code is parseable
for446/446; its tiny unique pool limits a naive oversampling strategy.

The matched conditional likelihood probe also fails to show better general
code coverage from the new mixture. At768, Magicoder held-out bpb worsens
0.45382->0.54812 and MBPP0.90695->1.03157. This uses identical first128 held-out
conversations/source(or all23 MBPP), independently padded, with assistant-only
loss. These are catalog SFT holdouts, not the official638 validation tasks.
It is a finite diagnostic slice, distinct from native mixed-packed bpb.
The sample is too small and objectives too different to optimize official score
from these losses alone. Different valid programs/explanations can have poor
reference likelihood. [Exact probe counts/hashes](domain_likelihood.json).

## Longer SFT: useful aggregate progress, unstable individual tasks

| New checkpoint | Arithmetic /200 | GSM /147 | Python /200 | MBPP /91 | Overall% |
|---|---:|---:|---:|---:|---:|
| 384-horizon /200 | 13 | 36 | 115 | 2 | 22.67 |
| 384-horizon /384 | 15 | 30 | 115 | 2 | 21.90 |
| 768-horizon /200 | 10 | 30 | 86 | 3 | 17.93 |
| 768-horizon /400 | 19 | 34 | 107 | 6 | 23.18 |
| 768-horizon /600 | 15 | 33 | 129 | 4 | 24.71 |
| 768-horizon /768 | 21 | 39 | 115 | 7 | 25.56 |

New768 loses14 Python-math successes in net count after600, while gaining other
tasks and improving the aggregate. New384's step200 score is slightly above its
final score, but neither this nor a subset peak justifies retrospective replacement
of the original selected final checkpoint. Horizon-dependent LR schedules make
step200 from the two runs different models. All candidate scores remain reported.

Native held-out bpb worsens in new768 from0.3800 at200 to0.4446 at768, while
overall accuracy rises17.93%->25.56%. Original768 behaves similarly. The six-source
holdout identities and ordering are identical across these mixtures: registry.py
adds each source once to validation regardless of train epoch weight. Training
CE falls, but CE across different training mixtures is not a common objective.
This is consistent with likelihood overfitting/distribution trade-offs or
calibration changes, not proof of a single forgetting mechanism. Do not early-stop
solely on bpb or simply increase all SFT exposures indefinitely. The bpb
implementation also excludes zero-byte special tokens, so it is not a direct
termination-marker metric; inspect cap/syntax/return behavior separately.

![Full official checkpoint curves](checkpoint_curves.png)

## How to determine a pretraining:SFT ratio

There is no validated numeric split for this exact setup in the papers reviewed.
[Chinchilla](https://arxiv.org/abs/2203.15556) concerns model size/pretraining data,
not our supervised allocation. [Transfer scaling](https://arxiv.org/abs/2102.01293)
and [fine-tuning scaling](https://arxiv.org/abs/2402.17193) support dependence on
source/target relationships, available data, model and task. [FLAN](https://arxiv.org/abs/2301.13688)
supports careful task balancing; [LIMA](https://arxiv.org/abs/2305.11206) does not
make a1000-example prescription for our much smaller, weakly pretrained model.
See [literature.md](literature.md) for applicability limits and primary sources.

Current70.00+5.19 gives P:S~13.48:1, with SFT6.91% of compute actually spent.
70.00+10.39 gives~6.74:1, with SFT12.92% of compute spent. Their75.19 versus80.39
totals differ, so this is not an iso-compute allocation comparison.

First fix a promising data policy. Then maximize official task score at fixed
total T, varying P and S with P+S=T, same model and source proportions. The
practical question is which stage's next unit of compute has greater marginal
task value; noisy finite experiments, not a complex fit to these confounded
points, must answer it.

| First matched75.19% study | Pretrain steps/%B | SFT steps/%B | Total%B |
|---|---:|---:|---:|
| Existing balanced control | 5176 /70.00 | 384 /5.19 | 75.19 |
| Proposed allocation | 4792 /64.81 | 768 /10.39 | 75.19 |

Keep pretraining proportions4:2:1 and the same existing common balanced SFT pool.
Train the4792 parent from scratch with a native4792 horizon. An early checkpoint
from a5176-step run is a truncated schedule, not an equivalent shorter run;
optimizer state/weight-decay metadata also carry into SFT. The normalized schedule
rule and horizon-dependent decay scaling must be disclosed. This is a joint
allocation study, not a one-stage data ablation. If data selection changes first,
rerun the384 control with that selection too.

A later80.39% study could compare70.00+10.39 with64.81+15.58. Longer SFT requires
a newly profiled finite pool; enlarging the common shuffled pool changes ordering,
so use a fresh matched768 control when necessary. Do not assume old epoch weights
can support1152/1536 updates. No allocation in this section has been executed.

## Recommended next experiments, in order

All remain **proposals**, not submitted training. Preserve20% chat, the fixed
tokenizer/model, source-stage rules, cumulative ledger and full official evaluation.
Use exact original balanced target shares as the control, not rounded new weights.

| Priority | Treatment and exact control | Question | Total /new training compute |
|---|---|---|---|
| 1 | Original parent +balanced SFT768; change ONLY SmolTalk selection to complete conversations within1025 with nonzero assistant targets; keep cap46K and20% occupied chat | Does complete chat supervision improve finishing/instruction behavior? Fill from the allowed full raw pool; capacity must be checked first. | 80.39%B /10.39%B new |
| 2 | Same parent/mixture/horizon; change ONLY Magicoder selection to complete conversations, keeping cap20K and its original22.16% share | Does code target completeness help without displacing math or adding repetition? Freeze upstream raw identity; refill only with allowed catalog rows. | 80.39%B /10.39%B new |
| 3 | Saved code-heavy PRETRAINING5176 +exact original balanced SFT768, compared with original parent+same SFT768 | Does stronger SFT unlock its demonstrably improved raw-code modeling? Fills a missing factorial cell. No new pretraining. | 80.39%B /10.39%B new |
| 4 | Saved filtered PRETRAINING5176 +same balanced SFT768 | Does the web-filter gain persist under strong SFT at identical cost? | 80.39%B /10.39%B new |
| 5 | Original parent+balanced SFT768; only init-lr-frac0.8->0.4 | Does less aggressive adaptation preserve syntax/task competence? Separate SFT optimization track, not a data-only result. Earlier decay0.5->0.75 is a different experiment, not simultaneous. | 80.39%B /10.39%B new |
| 6 | Fresh4792 pretraining +balanced SFT768 versus5176+384 | Is moving equal compute into SFT better after quality/recipe is fixed? | 75.19%B /full fresh lineage |

The first three each cost roughly one L40S hour including checks/evaluation/I/O,
based on prior768 allocations, rather than another five-hour pretraining run.
Selections change which examples are retained and can change source holdouts;
official638 evaluation stays common, but new native bpb is not automatically
comparable. Do not silently reduce source caps if eligible pools are too small.
Do not train SFT from the old finalSFT85 sibling by mistake: import base weights,
base metadata and all required optimizer shards, so old85 is not an ancestor.
The current SFT execution checker hardcodes the original parent: new parent
recipes must parameterize and validate that identity explicitly, not reuse or
silently disable the old check. Retain all parent processed-data manifests for
lineage checks and eventual packaging.

For mixture exploration after quality fixes, retain the original balanced recipe
as the reference. A more interpretable next hypothesis is a **math-format swap**:
raise GSM from4.432% to8%, reduce MetaMath from31.025% to27.457%, and leave
Tiny22.161%, Magic22.161%, MBPP0.222% and chat20% unchanged. The text-math budget
and total coding allocation are preserved. This tests calculator-capable GSM
supervision versus non-tool mathematical prose, rather than another large shift
away from math. All percentages describe occupied SFT positions, not literal epochs.

Motivation: new six-source models mostly abandon calculator use and still fail
almost every three-digit/signed arithmetic item. But old models used calculators
frequently while choosing wrong expressions, so more tool calls are not themselves
a success criterion. GSM's small7100-example pool would rise to roughly25 mean
exposures at768, versus13.8 now: repetition is a material risk. This is a bounded
hypothesis, not a learned optimum or a change to apply in the quality ablations.
Use existing catalog tool messages only; never add calculator calls to MetaMath
or rewrite answers. Primary selection remains overall638 accuracy with all
regressions reported.

## Other allowed data knobs worth bounded study

- **Unique SFT coverage:** expand Magicoder20K toward the available Python pool,
  TinyGSM100K toward300K, or MetaMath100K toward its allowed full subset, one at a
  time at fixed source compute. Measure actual retained counts and source passes.
  More published rows need not mean more semantic diversity. Increasing tiny
  MBPP's weight instead mostly repeats446 problems.
- **Basic-function coverage:** profile complete Magicoder examples with short
  functions, parameters, returns and standard-library-only code. Its32% short
  block rate versus MBPP85% motivates a modest subset test, not replacing all
  coding data. Count joint eligibility first; a narrow pool may over-repeat.
  AST validity/import count are not correctness labels or an optimal complexity cutoff.
- **Math coverage:** audit catalog training answers for signs, fractions, relation
  direction and arithmetic depth; select existing examples to broaden missing
  categories. Do not generate drills, rewrite solutions or match validation IDs.
- **Cross-source diversity:** measure exact/near duplicate questions and template
  concentration across SFT sources before deduplication; within-source exact
  dedup already exists. Our literal-normalized AST proxy alone does not measure
  semantic redundancy. Retain whole unchanged conversations and matched compute.
- **Pretraining quality/cropping:** profile Python3 syntax, boilerplate and code
  prefix content in consumed CodeParrot rows before another weight increase.
  Rule-based whole-document selection is allowed. Any later loader experiment
  must remain within README permissions, preserve token IDs/ledger and explicitly
  declare its source changes; do not modify protected tokenization/data processing.
- **Near-dedup FineWeb:** lower priority until exposure-weighted redundancy is
  measured. Basic filtering already rejected20.27% of documents without a reliable
  overall gain; this is not a measurement of residual duplicate tokens.
- **Model-based selection:** permitted for catalog rows with declared data_flops,
  frozen scorer/revision and provenance; begin with cheaper rule-based audits.
  Selection is not distillation and cannot create new training text.

Pretraining datasets remain pretraining-only. In particular, literature on
pretraining-data injection during fine-tuning does not authorize adding CodeParrot
or FineWeb to SFT here. Do not strip boilerplate, repair syntax, rewrite answer
formats, add teachers/verifiers, change greedy inference or import FLAN/LIMA data.

## Evidence, costs and reproduction

[Manifest](analysis_manifest.json) lists run IDs, archive URIs and original output
hashes. All three new runs' selected step/hash, source/retained metadata/log/output
hashes, source fingerprints/ancestors, geometry, optimizer loading, oneGPU,
bf16/SDPA, finite losses and cumulative budgets pass mechanical checks. Their
original wrapper archives are verified; this analysis additionally rechecks
selected imported weight bytes through the diagnostic recorder. No scientific
reviewer or independent training replicate is invented.

Diagnostic 5179673 verified 82 archive files; 5179812 verified 92. Locally 32/23
indexed compact files and archive-index anchors match; all downloaded metrics
match sealed indexes. The first new diagnostic replays 1914 responses and 873 code
outcomes without drift, plus 273 visible-test executions and four secondary full
checkpoint evaluations. Combined older controls provide 5104 raw responses and
2328 code outcomes. Domain probes check byte-identical input/target batch hashes
within each mode; no policy update occurs. The final 62-test regression suite
passed locally and in the pinned cluster environment; its earlier 60-test version
also passed. No training smoke was rerun for these
analysis-only wrappers; the explicit two-problem inference smoke passed in the
raw diagnostic. Protected/training/model/loader/lock hashes remain unchanged.

The new training study allocated 7.19778 GPU-hours including smoke/preparation;
these two diagnostics allocated 0.29556 more. Adding the previously recorded
37.20167-hour scheduler window gives 44.695 recorded project GPU-hours. This
includes known failures/cancellations in that window, not a full reconstruction
of every historical training FLOP. Scratch retention is temporary and accepted
by the user; home/Git compact records are not a weight backup.

To reproduce: restore only logs/metrics of the eight producer archives under an
evidence root, build label->{run_id,outputs} and label->log-root maps from the
manifest, then run `scripts.compare_model_diagnostics`. The original/new source
allocation records feed `exposure_and_allocation.json`. Restore/hash-check the
three raw diagnostic archives and merge distinct model outputs/code rows outside
Git, then run `scripts.analyze_answer_failures --models ... --diagnostics ...`.
Use `scripts.merge_model_diagnostics --archives <three-restored-archives>
--manifest analysis_manifest.json --out <fresh-merged>` to reproduce the raw merge.
Use `scripts.summarize_codefocus_exposure --new-allocation <prep>/metrics/sft_allocation.json
--out <fresh-json>` to reproduce exposure/allocation numbers. The committed
diagnostic recipes rebuild raw/runtime/checkpoint and source coverage measurements
using the pinned environment and immutable imports.
`scripts.plot_codefocus_analysis --analysis-dir` regenerates figures from compact
JSON. All tools expose `--help`; output directories are fresh and immutable.

Machine evidence: [full failure summary](full_failure_summary.json),
[case annotations](full_case_annotations.csv), [source coverage](sft_coverage.json),
[cutoff audit](assistant_cutoff.json), [likelihood probes](domain_likelihood.json),
[exposure/allocation](exposure_and_allocation.json), [checkpoint scores](checkpoint_scores.json).
Raw text/programs remain in the indexed archives rather than Git. Counts and
manual interpretations are separated; no broad causal claim follows from a
single score difference or an AST/length heuristic.
