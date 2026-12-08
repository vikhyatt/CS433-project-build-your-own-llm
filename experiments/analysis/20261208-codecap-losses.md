# Live pretraining-loss comparison — 8 December 2026

Later snapshot: [matched4750 comparison](20261208-codecap-losses-late.md).

Read-only snapshot captured 2026-12-08 14:25:29 CET. No new model forward passes, optimizer steps,
policy training, prompts or official evaluation changes. Current live curves are
prefixes, not completed sealed logs; their captured byte lengths/SHA256 are in
[the snapshot](20261208-codecap-losses.json). Completed comparison logs were
checked against their sealed artifact indexes. All captured training-step rows
are contiguous from0 and all captured numbers finite.

![Matched pretraining curves](20261208-codecap-losses.png)

## Matched model state: native step2250

Same architecture, tokenizer, global batch and nominal training compute at this
step. Every row below uses that model's OWN training and validation mixtures.
Raw values are descriptive; they do not rank quality on a common benchmark.

| Model | Training CE: native EMA (nats/token) | Validation BPB: own mixture |
|---|---:|---:|
| Original40/20/10%B PT parent | 2.705208 | 1.067623 |
| Older30/20/20%B PT parent | 2.362066 | 1.051342 |
| Earlier more-code mixture | 1.985422 | 1.021598 |
| Earlier more-math mixture | 2.254687 | 0.985022 |
| Earlier combined mixture | 1.901704 | 0.964772 |
| Current capped-code70 | 1.882284 | 0.959494 |
| Current capped-code75 | 1.926347 | 0.951814 |

The native training CE is measured on the last accumulation microbatch and
smoothed with beta0.9. It is not the mean of all16 microbatches in a global512
batch. Training rowN records a forward loss from model stateN before the next
optimizer update, although the row is printed afterward. ValidationStepN is
evaluated on that same model state before training proceeds. Thus native matched
labels compare the same number of completed model updates across these runs.

Validation is aggregate bits per byte, excluding special tokens. Native
`build_val_loader` uses the run's own mixture and the legacy encoded-token
loader, not one shared fixed set of examples/weights. The same source manifests
do not imply identical mixed validation batches. Per-source validation metrics
are not logged. Training CE and validation BPB also have different units, so
subtracting them cannot estimate a train/validation generalization gap.

## What the curves show

- Both current runs keep improving on their own validation streams. From1000 to
  2250, cap70 BPB falls1.016254→0.959494, cap75 falls1.003649→0.951814. There is no
  aggregate validation upturn in this snapshot. This does not rule out a source-
  specific weakness or eventual overfitting.
- The new70 training curve closely tracks the old combined curve. At2250 its
  EMA is1.882284 versus1.901704; the new75 EMA is1.926347. The curves overlap/noise
  substantially. This is not an obvious optimization breakthrough.
- Own-mixture BPB is slightly lower than the earlier combined run: cap70
  0.959494 versus0.964772 (about0.55% lower); cap75 0.951814 (about1.34% lower).
  These percentages are metric differences on different mixed distributions,
  not measured common-data improvements.
- Original PT control has much higher training CE2.705208, but much more web
  exposure (57.14% of PT tokens vs20%/18.67% current). Different content entropy,
  token/byte distributions and source selection can change losses substantially.
  Lower mixed loss is not proof of better general reasoning or Python semantics.
- At matched2250 the larger-run budget has not yet been spent: differences now
  reflect relative mixture and LR schedule progress, not extra completed updates.
  Cap75 has a longer decay horizon and different fractions from the start, even
  though final absolute web/code quotas match cap70. The two trajectories are
  not a shared prefix followed by additional math at the end.

Historical task evidence also cautions against ranking by training CE: earlier
more-code ends PT at1.719390 versus more-math1.975511, but after identical SFT768
its overall score is32.19% versus33.36%. This is a descriptive counterexample to
assuming lower mixed training loss guarantees higher downstream accuracy, not
an isolated causal experiment about loss.

## What this cannot answer

These aggregate curves do not establish that either current model will beat
32.15% control or33.75% earlier combined, nor whether75% PT is better than70%.
Use the preselected final SFT768 and unchanged full638 task evaluation. For a
fair intermediate language-model quality comparison, evaluate saved checkpoints
at the same step on identical frozen heldout batches separately for FineWeb,
FineMath and CodeParrot, then combine with fixed common weights. That would be a
new read-only diagnostic, not an already measured result or a model promotion.

## Reproduction

Capture from Kuma's log storage (read-only; no models loaded):

```bash
python scripts/compare_pretraining_curves.py capture \
  --root /scratch/vagrawal/cs433-llm --output /tmp/new-loss-snapshot.json
```

Plot a saved snapshot locally:

```bash
MPLCONFIGDIR=/tmp/cs433-mpl python -m scripts.compare_pretraining_curves plot \
  --snapshot experiments/analysis/20261208-codecap-losses.json \
  --output /tmp/comparison.png
```

The JSON preserves run IDs, complete parsed curves, source locations, read-prefix
hashes, timestamp and metric definitions. A fresh capture will advance while
current models train; reproduce this published figure from its saved JSON.
No live checkpoint or data/source used by a training job was edited. Statistical
training replication or independent scientific review is not implied.
