# Data study: local baseline, then token exposure

Owner: Vikhyat (`vagrawal`). Decision date: 2026-11-30.
Protocol: [Kuma runbook](../kuma.md), [baseline contract](../baseline.md), README.
Original design dated 2026-11-30; the initial planning table contains estimates.
Measured baseline and the 2026-12-01 launch decision are recorded in the update
below and the [baseline report](../analysis/20261201-baseline04/report.md).

## Questions and controls

First establish the local baseline end to end. It tests cluster access, the
environment, catalog/decontamination pipeline, fixed tokenizer, training, optimizer
transfer, full evaluation and logging. Compare its eventual result against the
README reference as context; use our own run as the experimental control.

Then test: does doubling pretraining exposure improve downstream math/code when
architecture, prepared corpus bytes, batch/context, optimizer configuration and
SFT procedure remain fixed? This is explicitly a **data-scale / training-duration**
study authorized by the user. More training compute is part of the treatment.
The LR warmdown ratio is the same over a longer horizon; this also changes the
absolute warmdown timing. Do not claim an iso-FLOP gain or credit data quality.

| Setting | Initial baseline | Planned 2x exposure |
| --- | --- | --- |
| Model / attention | d12, width 768, context 1024, full | identical |
| Pretraining sources / tokenizer | standard FineWeb four-shard build / fixed default tokenizer | same hash-verified bytes |
| Steps / global batch | 2520 / 512 | 5040 / 512 |
| Trained tokens | 1,321,205,760 | 2,642,411,520 |
| LR / optimizer | exact baseline | same settings and normalized schedule rule |
| SFT | baseline source specs; `gsm8k:4,mbpp:8,tinygsm:1,smoltalk:1`; one pass, warm-start optimizer | same procedure from the longer-trained parent |
| RL | off | off |
| Approximate cumulative train FLOPs | 1.057e18 (~35% B) | 2.08e18 (~69% B) |
| Selection / evaluation | final SFT checkpoint; official all 638, one GPU, batch 256 | identical |

The corpus has finite unique documents. Longer exposure can repeat them. Record
the per-source epoch counters and do not describe repeated tokens as additional
unique training data. Do not warm-start the 2x experiment from the baseline final
checkpoint and pretend it implements a fresh 5040-step schedule: it must train
from scratch with its declared full horizon to make this comparison.

## Evidence and decision gates

1. **Smoke:** all end-to-end diagnostic commands pass at the exact committed
   source. Its small/modified tokenizer and partial scores are never baseline evidence.
2. **Preparation:** standard source specs and decontamination manifests; fixed
   tokenizer; archived fingerprints and bytes. No untracked manual processing.
3. **Baseline:** full four-subset coverage and per-problem outputs, matching
   aggregate/family scores, selected checkpoint identity and inherited compute
   ledger, no unexplained NaNs/skipped steps or packaging failures in smoke.
4. **Analysis:** inspect incorrect answers, extracted values, generated code,
   source repetition and held-out loss over training. Missing `####` or code
   fences are only indicators: the official extractor has valid fallback formats.
   Separate prompt/format issues from reasoning and program correctness.
5. **Next experiment:** proceed with 2x only after recording baseline observations,
   uncertainties, actual runtime and budget. A clear pipeline error takes priority
   over a longer run. Preserve failed attempts and correct the pipeline first.
6. **Interpretation:** report per-subset/family/final percentage-point changes,
   paired wins/losses, additional training FLOPs, GPU-hours and loss/epoch trends.
   A weak result could indicate saturation, poor-domain data, downstream transfer
   or noise; do not assert a cause from a single score.

If 2x exposure improves performance with useful validation-loss progress, the next
candidate can study math/code mixture at that fixed horizon. If it mostly repeats
data with little benefit, test additional **unique** catalog data at fixed exposure
or a domain-relevant mixture. Formulate the actual proportions from error analysis
and source availability, not an arbitrary sweep. SFT changes remain a separate
track/integration study.

## Creating the later scaling recipe

After the baseline has finished and analysis is recorded:

```bash
python -m scripts.kuma_recipe \
  --prepared-run /scratch/vagrawal/cs433-llm/attempts/PREP_ID \
  --design web-2x \
  --control-run /scratch/vagrawal/cs433-llm/attempts/BASELINE_ID \
  --out configs/experiments/NEW_SCALE_DESIGN.json
```

The generator requires a successful control, full validation and a valid budget.
Review its actual control ID, input hashes, 5040-step parent reference, W&B names
and new budget plan, then commit and submit `runs/kuma/train.sbatch` with a new
attempt ID and `RECIPE`. The baseline's source commit/metadata remains immutable.
Scientific sign-off is separate from the generator's mechanical acceptance.

## 2026-12-01 decision update

Baseline completed at 5.965% final, 2520 pretraining and 85 SFT steps, full 638.
The [assessment](../analysis/20261201-baseline04/report.md) records README
comparison, loss trends, syntax/answer diagnostics and limits. It supports the
first duration probe because held-out web bpb still improves late. The user
explicitly authorized submission. Recipe:
`configs/experiments/20261201-vagrawal-web2x-01.json`.
Model initialization, all data/tokenizer hashes, architecture, optimizer settings,
SFT and official evaluation stay fixed; only pretraining horizon and its parent
reference/compute plan change. User also authorized temporary bulk scratch
retention for this project; that operational change is recorded separately.
Use `runs/kuma/submit_scale.sh` for a fresh smoke-gated scale attempt. Existing
home baseline backups remain intact. Independent scientific review is pending.

## User replacement decision: first-pass unique data

The later 2026-12-01 instruction supersedes the fixed-corpus design above. The
user chose to interrupt web2x-01 and replace it with `fineweb8-01`: eight input
FineWeb shards, a separate alias so fixed tokenizer source stays unchanged,
5040 steps with a first-pass-only guard, baseline SFT/evaluation. Larger available
corpus and longer exposure both differ from the measured baseline. The original
fixed-corpus 2x run ended before SFT/evaluation and supplies no quality comparison.
Cancelled evidence remains linked in the shared index. No cancelled weights
are imported. The larger-data preparation reports actual unique counts and
preserves the canonical data manifests; tokenization/packing behavior otherwise
stays at baseline. Any first-pass exhaustion fails the run rather than enabling
repetition or silently changing the experiment during execution.
