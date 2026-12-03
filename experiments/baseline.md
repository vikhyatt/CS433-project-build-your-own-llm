# Shared control and ownership contract

Reference recipe: `configs/experiments/team_baseline_v1.json`.
Reference estimate: `configs/plans/team_baseline_v1.json`.
Measured control run: **20261130-vagrawal-baseline-04-baseline-a01 (executed; independent review pending)**. Do not use README's 8.87 as a measured team result.

Freeze the first verified control's commit, recipe/config hashes, data fingerprints,
tokenizer hash, model and optimizer hashes, world size, precision and evaluation
settings here. Freeze a protocol version before exploration. Corrections create a
v2 control and explicitly separate v1/v2 comparisons; never edit v1 retrospectively.

| Track / summary | Variables it owns | What remains fixed |
| --- | --- | --- |
| [Data](people/data.md) | Pretraining catalog source selection, filters, quantity, dedup selection and pretraining token mixture | Pretraining architecture, optimizer, steps, batch, context; all SFT source specs, mixture/epochs, optimizer policy and schedule; tokenizer; RL off; evaluation |
| [Pretraining](people/pretraining.md) | Model architecture/scale, allowed optimizer setup, pretraining schedule/LRs, token budget within the declared comparison | Pretraining data source specs and token mixture; all SFT data/mixture and explicitly pinned SFT hyperparameters; tokenizer; RL off; evaluation |
| [SFT](people/sft.md) | Post-training source specs/filters, mixture/epochs, SFT length/LRs/optimizer loading policy | Exact baseline pretrained checkpoint/optimizer bytes, pretraining sources and recipe; tokenizer; RL off; evaluation |

This resolves an otherwise overlapping ownership question: SFT data choices belong
to the SFT track initially; the data track studies **pretraining data**. A data
experiment changing SFT data as well must be labeled integration or a separately
agreed study. Record the owner of each source/config before changing it.

The data track fixes training-token count for its first comparisons: more downloaded
documents do not imply more trained tokens. The pretraining track declares whether
each comparison is iso-FLOP, fixed-token, or a scale/budget allocation experiment.
Adjusting SFT steps to fit a larger model into B changes post-training allocation:
label it a joint allocation/integration study rather than a one-factor ablation.

**2026-11-30 user-authorized data-scale study:** Vikhyat will first compare 2520
versus 5040 pretraining steps on the exact same prepared baseline corpus, model,
batch/context and SFT procedure. This varies token exposure and compute, keeping
the LR schedule rule fixed over the chosen horizon. Report source repetition and
loss trends. This is a scale comparison, not a fixed-token or iso-FLOP quality
ablation; later mixture studies should fix exposure again. Changing SFT itself
remains outside this data study.

The explicit SFT LRs in the reference prevent pretraining LR experiments from
silently changing SFT's inherited LR arguments. SFT still loads the pretrained
optimizer, so its moments depend on pretraining; that is part of the pretraining
treatment. Architecture-dependent optimizer groups/scaling can also change effective
SFT behavior. Check logs and disclose this; identical flags do not guarantee
identical effective optimization across architectures. A clean baseline-configured
SFT stage is the controlled **procedure**, not identical model states.

Reference: d12/width 768, context 1024, full attention, global batch 512, microbatch
32, 2520 pretraining steps; baseline source configs and SFT mixture
`gsm8k:4,mbpp:8,tinygsm:1,smoltalk:1`; SFT one mixture pass (85 steps is a planning
estimate, not a forced or measured horizon); RL disabled. Check actual SFT steps
and lineage FLOPs. Initial control selection is the final SFT checkpoint.

Promotion requires full evaluation, lineage/budget validation, accessible archive,
and independent evidence review. Prefer a second actual training run for promising
findings; acknowledge the fixed-seed limitation rather than calling it a seed sweep.

## Shared accounting correction, 2026-11-30

Before the first measured baseline, the prefill estimator was corrected to count
dense attention pairs under the required CPU FLOP-check convention. See
[Kuma runbook](kuma.md). This does not modify architecture, training FLOPs,
optimizer, data, tokenizer, evaluation or the fixed `nanochat/compute.py` module.
All later track comparisons should inherit the correction. Baseline-03 stopped
before training; baseline-04 is a fresh attempt using its prepared assets.

## Measured local control, 2026-12-01

Baseline-04 completed all 2520 pretraining / 85 SFT steps and 638-problem official
evaluation: final **5.965%**, total **1.0569037913889178e18 FLOPs** (35.2301% B).
Selected final SFT step 85, SHA256
`0735a02d41bbc5ff1243a725f6d9178ed4cd07b4fbf91e96cafb5e42dc84654e`.
[Assessment](analysis/20261201-baseline04/report.md) and
[lineage audit](analysis/20261201-baseline04/lineage_audit.json) freeze source,
protected-file hashes, tokenizer identity, data fingerprints and effective settings.
Mechanical checks passed; promotion to independently verified control is pending.
The user authorized the 5040-step data/exposure comparison after this assessment.

## Prospective working reference v2,2026-12-03

For new comparisons use the [shared summary](SUMMARY.md) and immutable
[reference card](controls/working_reference_v2.json): original40/20/10 pretraining
base5176 (`20261201-vagrawal-webmathcode-01-data-a02`) and coverage-first SFT768
(`20261203-vagrawal-coverage768-01-sft-a01`),32.154762% full official accuracy,
80.3869%B. Exact parent model/metadata/optimizer bytes, tokenizer, source
fingerprints, effective flags and selection SHA are pinned in the card.
New SFT treatments restart from base5176, not the selected SFT weights.
The original baseline above remains unchanged. This is an operational reference
awaiting independent review, not verified promotion. Never overwrite this card
when selecting another reference; create a new version and explain the change.
