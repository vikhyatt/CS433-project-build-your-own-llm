# Late pretraining-loss comparison — 8 December2026

Updated read-only snapshot. [Raw curves and capture hashes](20261208-codecap-losses-late.json),
[initial2250 analysis and metric definitions](20261208-codecap-losses.md).
Current prefixes remain mutable on Kuma; this JSON freezes the analyzed read.
Completed comparison logs were hash-checked against sealed indexes.

![Late matched loss curves](20261208-codecap-losses-late.png)

## Native matched step4750

Same architecture/global batch and completed model updates, but own training and
validation distributions and normalized LR progress. No common-distribution
quality ranking is implied. Train loss is the native beta0.9 EMA of the final
accumulation microbatch's CE in nats/token. Validation is aggregate bits/byte;
these are different units, so their difference is not a generalization gap.

| Model | Train EMA at4750 | Mean logged EMA over4501–4750 | Own-mixture validation BPB at4750 |
|---|---:|---:|---:|
| Original40/20/10%B parent | 2.413397 | 2.443492 | 0.967364 |
| Older30/20/20%B parent | 2.079672 | 2.096603 | 0.948275 |
| Earlier more-code | 1.705927 | 1.769724 | 0.916496 |
| Earlier more-math | 1.949229 | 1.996996 | 0.881884 |
| Earlier combined | 1.635361 | 1.663703 | 0.857626 |
| Current capped-code70 | 1.683814 | 1.690276 | 0.854274 |
| Current capped-code75 | 1.677235 | 1.708552 | 0.849000 |

## Interpretation

- Compared with earlier combined, new70 point training EMA1.683814 vs1.635361;
  new75 is1.677235. Recent250-update averages are also higher:1.690276/1.708552 vs
  1.663703. Neither shows a clear training-loss advantage over that recipe.
- Own-mixture BPB is slightly lower: new70=0.854274 vsoldcombined0.857626
  (0.39% lower); new75=0.849000 (1.01% lower). The apparent differences remain small
  and are confounded by the different validation mixtures; not proof of better
  general reasoning, MBPP or a common-heldout language-model improvement.
- Curves continue improving, without an aggregate validation upturn. From4000 to
  4750, BPB falls0.881894→0.854274 (70) and0.877291→0.849000 (75). Per-source/task
  weaknesses can still be hidden by a weighted aggregate.
- At capture, new75 had reached validation5000=0.840652, while new70's last
  validation was4750. The main table deliberately uses4750 for every model.
  Compare the shared step rather than each curve's latest timestamp or an
  unfinished current model against another model's final loss.
- Code-heavy older studies and the original higher-web control have higher raw
  losses, but content entropy/byte distributions and repetition differ. Lower
  mixed loss is not a task-performance ranking. Code-rich repetition may lower
  training loss without solving more general programming problems; that mechanism
  is a hypothesis, not isolated by these data.
- The75 horizon changes both mixture fractions from the beginning and LR-decay
  progress. It is not the70 trajectory followed by369 appended math updates.
  At the matched step both have spent the same training compute.

These curves support continued stable optimization; they neither establish a
breakthrough nor prove saturation or a performance ceiling. FinalSFT768 and
unchanged full638 official evaluation remain the candidate outcome. This analysis
loads no models, runs no new inference, updates no policy and changes no selected
checkpoint, input dataset, official result or reference. Independent review pending.

The existing capture/plot helper reproduces the figure from this saved snapshot:

```bash
MPLCONFIGDIR=/tmp/cs433-mpl python -m scripts.compare_pretraining_curves plot \
  --snapshot experiments/analysis/20261208-codecap-losses-late.json \
  --output /tmp/codecap-losses-late.png
```
