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


### Submitted: half-LR SFT and calculator-span audit

[Launch receipt](../launches/20261205-vagrawal-half-lr-calculator-01.json),source23634f6.
Fresh smoke5211766 RUNNING; SFT5211767 and calculator audit5211768 initially
PENDING afterok smoke.24 focused checks passed locally and in the pinned cluster
environment; actual tiny and production FLOP checks pass with0.00% error.
One policy candidate only, identical coverage768 exceptinit_lr_frac0.8→0.4.
Original pretrained base5176 model/optimizer,not SFT768 continuation.
Independent audit does not alter data/loss or train a policy; Python-contract
audit deferred. Main job gates and quality/audit results still pending.


### Calculator audit completed; half-LR SFT past all admission gates

[Calculator report/plots](../analysis/20261205-calculator-spans/report.md),
[launch receipt](../launches/20261205-vagrawal-half-lr-calculator-01.json).
Smoke5211766 completed4m33s/0:0; calculator5211768 completed1m44s/0:0.55/29
archive files verified by wrapper,44 compact/raw hashes rechecked locally plus
source snapshots and all5 model/meta identities. No audit policy updates.

SFT768 predicts genuine call openings90.36%,closings99.91%,operator tokens99.63%
under reference prefixes;full-call conditional top1=1015/1162(87.35%).These are
not autonomous task accuracies. All22554 train+1162 heldout source calls match
native calculator references within1e-6;no GSM truncation/masking defect found.
About62% of expressions already occur in preceding assistant text,so low
expression loss can reflect copying. Broad format forgetting is not supported;
first introduction/planning and free-generation trajectories need separate study.
No calculator-loss weighting/data intervention or Python-contract audit launched.

Half-LR SFT5211767 passed exact parent/data/command admission,budget,production
FLOPs and539-second current native packing proof matching control exposure.
Native SFT stage started;quality unknown,final768 preselected,onlyinit_lr_frac
0.8→0.4. Keep32.1548% control;independent scientific review pending.


**Live SFT confirmation (17:23 CET):** [snapshot](../launches/20261205-half-lr-calculator-status-01.json).
154/768 finite updates; latest metadata150 recordsinit_lr_frac0.4, original
pretraining optimizer loaded and native packing exactly matches the control.
[Training W&B](https://forge.coreweave.com/wandb/zeusisgreat-indian-institute-of-technology-bombay/cs433-llm-sft/runs/wsldhxb4).
No final official score yet. Frozen post-run gate will check effective optimizer
initial LRs,final768 lineage/budget/full638; no control promotion.


## Half-LR SFT768 completed,2026-12-05

[Review](../records/20261205-vagrawal-half-lr-01-sft-a01/review.md),[result and paired comparison](../analysis/20261205-half-lr-result.json).
Job5211767 COMPLETED/0:0 in1h06m55s;all9 gates/evaluation pass,147 archive files
verified and67 compact/raw hashes rechecked locally. Full638 counts arithmetic25,
GSM44,Python-math119,MBPP12;**28.7797%** versus32.1548% control (-3.3751pp).
Paired conditional95% interval[-6.655613880167452, -0.03931024332810056]pp,not training
variance. Final768,all10 optimizer initial LRs exactly halved,other settings/data/
packing/parent identical;80.3869%B. Keep original0.8 control;no restart or promotion.
Independent scientific review pending. Calculator audit complete;Python deferred.
