# Native calculator-span audit — 5 December 2026

Owner: vagrawal. Read-only diagnostic, executed; independent scientific review
pending. [Study](../../studies/sft_half_lr_calculator_20261205.md),
[full statistics](summary.json), [collection receipt](collection.json).

## Finding

The control has learned to continue native calculator trajectories when supplied
the correct reference reasoning prefix. We find no broad late-SFT loss of this
conditional format skill. This weakens the hypothesis that missing calculator
syntax/target supervision explains its rare autonomous calculator use.

It does **not** show that the model can derive the right expression from a question.
Reference prefixes frequently already contain that expression, and previous correct
calculator outputs are supplied as input. The more useful next diagnostic target
is the reasoning/first introduction of a calculation before the tool call, rather
than simply increasing the loss weight on an already predictable repeated expression.
No such intervention or further policy training is launched by this audit.

![Matched calculator-span diagnostics](calculator-spans.png)

## Design and token alignment

Job5211768 COMPLETED/0:0 in1m44s on oneL40S, cs-433/academic. Original base5176
and control SFT200/400/600/768 weights are hash-pinned imports. All5 models have
identical architecture/tokenizer and finite weights. No optimizer is constructed,
no parameter is updated; parameter versions remain unchanged.

Inventory all7100 train and373 internal-heldout conversations. For likelihood,
use64 original recorded rows actually packed by control200, plus all373 internal
heldout examples. Both cohorts have exactly identical batches/targets/span counts
across every model, with matching batch hashes. The early-consumed64 may be length
biased. Internal GSM heldout is not guaranteed semantically absent from all other
catalog sources or pretraining; comparisons here are within identical examples
across weights, not a causal seen/unseen experiment.

For every conversation, the observer reconstructs token labels and asserts exact
token-ID and mask equality with the unmodified native renderer. Labels follow
native BPE byte boundaries, never tokenize edited/split text as a replacement.
Call-open, call-close and expression tokens are supervised; external calculator
outputs remain masked. Final-answer labels include the suffix from the final
`####` marker, with overlapping boundary tokens assigned to that suffix.
Operator-token labels mean lexical overlap with arithmetic operator characters;
they are not gold semantic-difficulty labels. These are per-conversation diagnostic
batches, not direct telemetry of every packed GPU training target.

## Source integrity and calculator references

| Quantity | Train | Internal heldout |
|---|---:|---:|
|Conversations|7100|373|
|Conversations containing calculator calls|7009|369|
|Calculator calls|22554|1162|
|Calls complete within native1025-token rendering limit|22554|1162|
|Native calculator results matching source reference|22554|1162|
|Truncated conversations|0|0|

Numeric agreement uses the unchanged native calculator and relative/absolute
tolerance1e-6. There are no calculator rejections, numeric discrepancies or missing
references under that check. Retained external-output tokens are76793(train) and
3989(heldout), all masked. Thus no observed source-call corruption, universal
tokenizer-mask defect or GSM context truncation motivates a repair here.
The original train/val SHA256 match the frozen control record.

## Matched likelihood results

The following table uses all373 internal-heldout rows and1162 genuine call sites.
NLL is nats per target token, lower is better. Accuracy is teacher-forced next-token
top1 under the genuine reference prefix, not task accuracy.

| Policy | Call-open NLL | Call-open top1 % | Call-close top1 % | Operator-token top1 % | All tokens of a call top1 /1162 |
|---|---:|---:|---:|---:|---:|
|Pretrained base5176|27.3972|0.00|0.00|38.96|0|
|SFT200|1.1060|86.06|98.19|99.40|941|
|SFT400|0.5603|88.21|99.57|98.28|968|
|SFT600|0.3838|91.48|99.74|99.48|1022|
|SFT768 control|0.3746|90.36|99.91|99.63|1015|

At768 the mean probability assigned to the genuine opening token is85.09%.
Other expression-token top1 is98.51%, final-answer-suffix top1 is97.94%; full-call
teacher-forced top1 is1015/1162=87.35%. Call-opening likelihood improves substantially
over SFT, with small late fluctuations in accuracy/full-call counts rather than
evidence of wholesale format forgetting. The actual-consumed training cohort
shows the same broad learning pattern. No training replicate or uncertainty test
establishes that600 is better than768; no checkpoint is promoted.

Raw NLL across different token classes cannot by itself rank causal bottlenecks:
operators and natural-language reasoning have different intrinsic entropy and
copy opportunities. In particular, high final-answer-suffix accuracy is measured
after supplying correct reference reasoning/results. It is not97.94% problem
solving accuracy or a prediction of official performance.

## Why low expression loss does not establish expression selection

An additional deterministic CPU audit inspects the same original conversations,
without changing any source text. It checks whether the call expression appears
as an exact substring of preceding assistant text after whitespace removal only.
No replacement of `x` with `*` or semantic-equivalence matching is used, so this
is a conservative lexical copy-opportunity measurement.

| Exact expression already present | Train | Internal heldout |
|---|---:|---:|
|Immediately preceding assistant-text part|13955/22554 (61.87%)|721/1162 (62.05%)|
|Anywhere in previous assistant text|13970/22554|722/1162|
|Binary-operation expressions, immediately preceding text|13840/22216 (62.30%)|716/1143 (62.64%)|

For example, the catalog's babysitting solution writes `12/60 = $` before its
native call for `12/60`. Predicting that expression after the reference prefix
can be a copying task; it does not require deriving it from the question.
Later calls also receive correct intermediate calculator outputs in their input.
This explains why these likelihood measurements are much easier than autonomous
reasoning, without implying that the catalog annotations are incorrect.

Earlier official raw replay found0 calculator calls across347 math problems for
the control. That observation and this audit measure different conditions:
free generation from a question versus continuation of an oracle reference
trajectory. Their gap points toward an upstream reasoning/trajectory-selection
problem, although it does not establish one exact causal mechanism. We have not
measured first-introduction operator loss, generated-prefix conditional behavior
or the effect of a calculator-specific training intervention.

## Consequence for the next experiment

Do not assume that2× weighting on tool delimiters or more copies of the small
GSM pool will solve the problem. First isolate where the model departs from the
reasoning trajectory, especially where arithmetic expressions are first introduced
in ordinary assistant text. A later data experiment can examine complete existing
conversations and operation coverage, keeping source text, tokenizer, inference
and evaluation unchanged. Any objective-weighting change remains a separate,
explicitly authorized SFT study. Python-contract auditing remains deferred.

The independent half-LR SFT job5211767 is running; its quality result is unknown.
This audit studies the existing control checkpoints and does not measure the
new0.4-LR policy. Its hypotheses and original final768 selection remain unchanged.

## Evidence, cost and reproduction

Fresh provided smoke5211766 completed4m33s/0:0, both tiny/production FLOP gates
0.00% discrepancy, end-to-end training/evaluation/packaging passed. Smoke model
and tokenizer are diagnostic only, never candidate ancestors. Smoke cumulative
training ledger1.984316178432e13 FLOPs; audit policy training FLOPs0, C_data0.
Allocated smoke/audit cost273/104 GPU-seconds,0.07583/0.02889GPUh. Lifetime team
exploration cost is not reconstructed here.

Wrapper verifies55 smoke and29 audit destination files.44 indexed compact/raw
files are rehashed locally, plus both original GSM source snapshots; imported
model/meta hashes reconcile with original producer indexes. Full raw data,
per-document span statistics and logs remain in the indexed scratch archives.
The verified compact/raw package is also retained in home:
`/home/vagrawal/cs433-llm/launches/half-lr-calculator-evidence-20261205-a01.tgz`,
SHA256 `9b531651691eae6db4a2aa7eab29505fe0933b2cec84eb0b430b439c609e8e70`.
Scratch is temporary user-authorized storage, not a durable backup. Compact
records/statistics/plots are in Git; no model weights, source conversations or
private credentials are committed.

Frozen execution source23634f6 uses `scripts/calculator_span_audit.py` and native
source-integrity admission. Derive this report's figure/statistics with:

```sh
python -m scripts.analyze_calculator_spans \
  --input /path/to/extracted/raw/20261205-vagrawal-calculator-spans-01-diagnostic-a01/metrics/calculator_spans.json \
  --data-dir /path/to/extracted/sources/gsm8k_full \
  --out /path/to/fresh-output
```

Postprocessing preserves LF-delimited JSONL even when a source string contains
Unicode line separators; a focused regression test covers this case. No GPU
rerun or training change was needed for postprocessing. Exact batch/source hashes
and analysis-source SHA256 are in `summary.json`; no claim of bitwise replay on
different hardware. Execution/evidence checks passed; independent review pending.
