# SFT half-LR ablation and calculator-span audit — 5 December 2026

Owner: vagrawal. User authorizes one SFT optimization experiment and a parallel
read-only calculator audit. Python-contract auditing is deferred. Existing
32.154762% coverage768 control remains the reference; independent review pending.

[Frozen specification](../../configs/studies/20261205-sft-half-lr-calculator-v1.json),
[SFT recipe](../../configs/experiments/20261205-vagrawal-half-lr-01.json),
[audit recipe](../../configs/experiments/20261205-vagrawal-calculator-spans-01.json).

## Single-factor training contrast

The SFT stage is copied from the original control recipe. Only
`--init-lr-frac=0.8` becomes `--init-lr-frac=0.4`. Hypothesis: gentler updates can
improve instruction learning/retention; competing hypothesis: undertraining.
No optimizer defect is assumed or claimed.

Restart from original random-init-lineage40/20/10 base5176 **weights and optimizer**,
not the SFT768 policy. Exact same source fingerprints, tokenizer, six-source
mixture, full catalogs, native shuffle/packer and presentation limits: GSM/MBPP
at most2; TinyGSM/MetaMath/Magicoder/SmolTalk at most1. Keep768 steps, batch512,
micro32, context1024, oneL40S/bf16/SDPA, Muon/AdamW, loaded optimizer, explicit
base LRs, warmup0/warmdown0.5/finalLR0, native eval/save cadence and full638 original
evaluation fixed. Preselect final768, not a retrospective intermediate maximum.

P=2.100013061124391e18, newS=3.115939008778076e17, total=2.4116069620021985e18
FLOPs (80.386899%B), RL0, model-based selection C_data0. The copied new plan has
identical geometry/batches/steps; LR scaling does not change declared FLOPs.
Shared parent is not retrained/recounted in incremental exploration cost. Estimated
new allocation: smoke0.08–0.2GPUh, SFT including gates0.8–1.5GPUh, audit0.05–0.25GPUh.
The lifetime exploration total is not reconciled here; actual new-job allocation
and smoke ledger will be recorded separately rather than guessed.

Evidence-only changes: two wrapper modules admitted to the recorder allowlist;
strict command/input/plan checks, a fresh same-commit provided smoke, current
native CPU packing replay matching the original control counts exactly, explicit
selected-step hash, and saved-optimizer group checks. Original native training,
model, tokenizer, optimizer and all protected sources are unchanged. The control
final optimizer is imported into `references/` solely for comparing effective
initial LRs after training; it cannot be loaded as a policy ancestor. Final LR0
alone cannot establish halving, so compare saved nonzero `initial_lr` values and
all other optimizer group metadata.

## Calculator audit: observation only

Before proposing reweighting/filtering, compare base5176 and original SFT200,
400,600,768 on identical native GSM conversations. Inventory all7100 train and373
internal-heldout rows. Use64 recorded rows actually consumed by control200 for
the train cohort, and all373 internal-heldout rows for matched loss measurements.
The early-consumed sample may be length biased; do not infer causal exposure
effects by comparing its raw mean with heldout mean.

Observe call-open/close tokens, expression operators/other expression tokens,
reasoning text, final-answer suffix and terminal token separately. Require exact
token IDs and target-mask equality with the unmodified native renderer for every
conversation. External calculator outputs stay masked. Byte-overlap labels retain
the original BPE segmentation; operator labels are lexical proxies. Measure NLL,
gold-token probability and teacher-forced top1; full-call top1 is conditional on
reference prefixes, not autonomous expression generation or official task accuracy.

Inventory context truncation, native calculator rejection, operation coverage and
agreement with source-provided numeric outputs. Numeric mismatches can reflect
rounding; do not silently label or repair them as data defects. No altered prompts,
synthetic training text, model-based selection, optimizer construction/steps,
loss reweighting, source filtering or Python-contract work. Fixed batches/hashes,
finite weights and parameter-version guards provide read-only evidence.

## Execution and reporting

Three Slurm jobs: one fresh smoke, one SFT candidate and one read-only audit.
Both main jobs depend on successful smoke, then run independently in separate
committed checkouts/base directories under cs-433/l40s/academic. Reuse the pinned
environment without installing/switching dependencies. Refresh the frontend quota
publisher before submission; use scratch for data/checkpoints and verified archives,
home for telemetry/compact exports. All attempts log online W&B.

Run tests and inspect expanded commands before launching. After each attempt,
verify archive destination/index and exported hashes, record failures, update this
study, shared summary/index and contributor files. Training review must confirm
actual768 finite updates, effective halved LRs, parent/data/tokenizer lineage,
actual FLOPs and all four official subset counts. An exit0 or lower heldout loss
alone is not scientific success. No independent reviewer is currently available;
leave review status pending. No model quality result exists for this arm yet.
