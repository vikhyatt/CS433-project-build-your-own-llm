# Matched-parent SFT duration and mixture follow-ups

Owner: vagrawal. Track: SFT. Authorized2026-12-03. Exactly three policy
experiments, plus separate diagnostic smoke and mixture preparation. No new
pretraining, RL, filters, architecture, optimizer or official-evaluation changes.
No measured follow-up result or independent review is claimed at design time.

## Control and hypotheses

Control: `20261203-vagrawal-coverage768-01-sft-a01`, final768,
SHA256`872f66f7ce9237d0447ee30771ca37fc8b238ab1a25f958defbc2bd9dc52953b`,
observed official full638 score32.154762%. All three treatments import its exact
base5176 model/metadata/optimizer inputs from
`20261201-vagrawal-webmathcode-01-data-a02`, not its SFT weights. Base lineage
originates from random initialization and carries2.100013061124391e18 FLOPs.
Original SFT85 and all previous SFT policies are siblings, not ancestors.

| Kind / planned attempt | SFT steps | Changed factor | SFT / total budget |
|---|---:|---|---|
| long1109 /20261203-vagrawal-sftlong-01-sft-a01 | 1109 | Native horizon768 ->1109 | 14.9982% /84.9986% |
| metacode768 /20261203-vagrawal-sftmetacode-01-sft-a01 | 768 | More MetaMath/Magicoder, less chat | 10.3865% /80.3869% |
| tiny768 /20261203-vagrawal-sfttiny-01-sft-a01 | 768 | Transfer7pp occupied share from chat to TinyGSM | 10.3865% /80.3869% |

Long1109 is an independent native SFT run from the shared pretrained parent.
The successful768-run LR decayed to zero; merely appending341 steps or restarting
its optimizer schedule would test a different treatment. All native LR flags
and schedule rule remain fixed, while normalized LR progress changes with the
horizon as intended. Secondary long comparison:
`20261203-vagrawal-coverage90-01-sft-a01`, which used base5545 and the same1109
SFT procedure. The new result fills the previously missing70%-parent/1109 cell.

Preselect final checkpoints1109/768/768, never retrospective best-score selection.
Retain all intermediate steps, failures, raw evaluations and paired comparisons.
Report all four subsets and uncertainty. An executed result awaits independent
scientific review before any verified promotion.

## Data and source allocation

Source study: `configs/studies/20261203-sft-followup-v1.json`.
Six source specs, processed data, held-out splits and tokenizer are byte-identical
to the successful uncapped coverage control. Raw snapshots/manifests remain in
its sealed producer archive; no rebuild, download or source-text rewriting.

Long1109 retains this exact mixture:

```
gsm8k_full:2,mbpp_full:2,tinygsm_full:1,metamathqa_full:1,magicoder_full:1,smoltalk_full:1
```

Its existing sealed1109 native-packing proof is reused after checking the
archive anchor, proof hash, exact input-pool hashes, tokenizer and native trainer
hash. Data ordering/packing is independent of parent model weights; no redundant
length replay is needed for an unchanged pool/horizon/geometry. The older proof
shows about99% unique coverage of each larger source and no larger-source replay.
GSM/MBPP have at most two presentations per physical row. Source proportions are
stable at approximately57.18% chat,28.67% TinyGSM,9.20% MetaMath,4.49% Magicoder,
0.46% GSM/MBPP combined.

The two new768 targets are percentages of occupied SFT positions, **not** native
CLI epoch weights, totalB fractions or assistant-only token shares:

| Source | Control measured | MetaMath/Magicoder variant | TinyGSM variant |
|---|---:|---:|---:|
| SmolTalk | 57.18% | 53.08% | 50.18% |
| TinyGSM | 28.66% | 28.66% | 35.66% |
| MetaMath | 9.19% | 11.99% | 9.19% |
| Magicoder | 4.51% | 5.81% | 4.51% |
| GSM8K+MBPP | 0.46% | 0.46% | 0.46% |

The resolver tokenizes the six full pools once using the fixed tokenizer,
caching retained row lengths only. It matches every pool's fingerprint,
train-file SHA256, row count and retained-token sum to the sealed full-catalog
profile. A finite mixture of the estimated occupied capacity plus5% headroom is
resolved into standard source epochs. Large-source epochs must be<=1, small
source epochs<=2. Standard TaskView prefixes select existing pipeline-shuffled
rows without changing text; fractional weights/shuffle change selected prefixes
as part of the mixture treatment. All full catalog pools remain available.

Before either new mixture trains, exact CPU replay of the original best-fit SFT
packer must demonstrate all768 updates, all six sources, complete source/padding/
mask accounting, nonzero supervised microbatches, correct physical row identities
through fractional views, zero repeated rows from all four larger sources and
at most two presentations per GSM/MBPP row. Per-source occupied-share tolerance
is max0.05 percentage points or1% relative. Failure stops before policy updates;
no silent extra epochs, pool cap, substitution or shortened horizon is allowed.
Actual source shares, supervised positions, unique rows, repeated presentations,
full-pool coverage and first-repeat step remain authoritative, not the targets.

## Unchanged training and evaluation contract

All three commands preserve native `scripts.chat_sft`: source=base, parent5176,
load_optimizer=1, d12/width768/full attention, vocab32768/context1024, global512/
micro32, oneGPU, automatic bf16/SDPA, embeddingLR0.3/unembeddingLR0.008/matrixLR0.02,
init_lr_frac0.8/warmup0/warmdown0.5/final_lr_frac0. All internal validation,
checkpoint cadence and full official solver settings match the control.
Evaluation: all638 math+code problems, oneGPU, batch256, original greedy single
sample512 cap, saved per-problem outputs. No prompt/scoring/sandbox changes.

Source changes are orchestration and CPU instrumentation only:
`scripts.sft_followup_study`, recorder allowlist, backward-compatible execution-
audit parameters, and physical-row mapping for native TaskView prefixes in the
CPU observer. No protected source, model, actual trainer/packer, optimizer,
tokenizer, catalog adapter, dependency lock or validation input changed.
Unit tests independently compare command construction, plan/ancestor geometry,
input identity and original evaluation; check caps, native-prefix serialization,
view identity and failed share/coverage cases. Scientific sign-off is not implied.

## Submission and evidence

A fresh recorded official smoke plus actual d12 FLOP checks gates all three.
Long1109 depends only on that smoke; it has an already sealed exact data proof.
A separate recorded preparation imports the uncapped data/tokenizer and resolves/
audits both new mixtures after smoke; only the two variants depend on it. A
mixture-preparation failure therefore cannot cancel the unchanged-mixture long
experiment. Unique immutable checkout, attempt ID and writable base for each.

Jobs use accountcs-433/partitionl40s/qosacademic,1GPU/8CPU, pinned existing GPU
environment without sync/install, and mandatory online W&B through kuma_run.
`runs/kuma/sft_followup.sbatch` verifies the fresh smoke, generates an admitted
hash-pinned recipe, commits it, prints the expanded plan, then runs the recorder.
Startup admission rechecks original flags/evaluation, exact base input identities,
actual plan/ancestor geometry and compute, fingerprints, tokenizer, source shares,
coverage limits and fresh smoke source hashes before training. End audit verifies
actual steps, selected weights, finite updates/runtime, lineage, fingerprints,
full evaluation and cumulative budget. Sealed destination archives and compact
exports are retained; update owners/index after every outcome, including failure.
Scratch is user-authorized temporary retention, not a durable backup.

Budget: per-step405721225101312 FLOPs at this unchanged geometry. Planned added
policy training across the three candidates is1.07313264039297024e18 FLOPs;
inherited pretraining is not charged again as exploration work. Each candidate
retains its own full ancestor ledger and remains below nominal3e18. No5%
measurement tolerance is spent. Rule-based allocation/tokenization has C_data0.
Estimated added allocation: policy runs roughly2.5–4.5GPUh combined; fresh smoke
and CPU-heavy mixture admission roughly0.5–1.0GPUh. These are estimates;
actual cumulative exploration usage must come from Slurm after execution.

## Submitted launch snapshot

[Slurm receipt](../launches/20261203-vagrawal-sftfollow-01.json),2026-12-03
16:15CET, frozen sourceb18d0c6. Exactly three candidate policy jobs:
long1109 **5187078**, MetaMath/Magicoder768 **5187079**, TinyGSM768 **5187080**.
Separate smoke5187076 initially PENDING Priority; mixture prep5187077 depends
on smoke. Long depends only on smoke; the two variants depend on prep.
All use cs-433/l40s/academic and independent checkouts/bases. This is an initial
queue snapshot, not a claim that training or its fresh smoke/admission is done.

All26 SFT/admission tests plus9 recorder tests passed locally and in the pinned
cluster environment before submission. Actual sealed1109 input proof and
concrete duration recipe were validated on Kuma; expanded smoke/prep/long
commands are retained in the receipt's frontend preflight log. Write/fsync
probe passed; refreshed home quota publisher was ready. New mixture packing
proofs/actual shares and fresh official smoke remain pending at submission.
No protected/native model/training/evaluation file or lock changed.

First live check: smoke5187076 RUNNING4m38s onkl009; flops-small and actual
d12 flops-baseline stages exit0, original end-to-end smoke in progress. Other
four jobs remain PENDING Dependency; no policy updates or quality result claimed.

## Gates completed; three policies training

Live check2026-12-03: smoke5187076 COMPLETED8m38s/exit0:0, both FLOP gates
and original smoke exit0. Mixture prep5187077 COMPLETED25m51s/exit0:0, fresh
smoke admission and actual fractional-mixture packing/coverage audits exit0.
All three policy startup input-admission, budget/detail and FLOP stages passed.
Long5187078 at490/1109; MetaMath/Magicoder5187079 at77/768; TinyGSM5187080
at76/768. All RUNNING, finite logged losses and roughly3.3s/update. Long native
held-out bpb0.3364 at400 is a likelihood diagnostic, not downstream accuracy.
No final evaluation JSON exists for any candidate at this snapshot. No new
accuracy result, scientific sign-off, cancellation or relaunch is claimed.

## Completed results

All five jobs completed/exit0:0: smoke8m38s, mixture preparation25m51s,
long5187078 1h30m05s, MetaMath/Magicoder5187079 1h03m42s,
TinyGSM5187080 1h01m40s. All training, evaluation, final protocol checks and
archive wrappers passed. No cancellation, infrastructure failure or relaunch.

| Candidate | Arithmetic /200 | GSM /147 | Python /200 | MBPP /91 | Overall | Total budget |
|---|---:|---:|---:|---:|---:|---:|
| Reference coverage768 | 28 | 49 | 134 | 13 | 32.1548% | 80.3869% |
| Longer1109, same parent | 33 | 50 | 137 | 9 | 32.2259% | 84.9986% |
| MetaMath/Magicoder768 | 27 | 50 | 130 | 11 | 31.1504% | 80.3869% |
| TinyGSM768 | 23 | 41 | 136 | 7 | 28.7709% | 80.3869% |

[Full aggregate, lineage and paired analysis](../analysis/20261203-sft-followup-results.json).
[Long review](../records/20261203-vagrawal-sftlong-01-sft-a01/review.md),
[MetaMath/Magicoder review](../records/20261203-vagrawal-sftmetacode-01-sft-a01/review.md),
[TinyGSM review](../records/20261203-vagrawal-sfttiny-01-sft-a01/review.md).
All four cohorts'638 original output IDs/scores, retained log/output hashes,
actual geometry/batches/runtime/finite steps, inherited ledger and fingerprints
were reconciled locally;190 new compact indexed hashes and destination archive
anchors checked. Selected binary SHAs match sealed indexes; weights were not
rehash-downloaded locally. Protected/native code and evaluation settings match
control. Independent scientific review remains pending.

| Versus coverage768 | Change | Paired-problem95% interval |
|---|---:|---:|
| Longer1109 | +0.0712pp | [-2.9435,+3.0713]pp |
| MetaMath/Magicoder768 | -1.0044pp | [-4.4928,+2.5103]pp |
| TinyGSM768 | -3.3839pp | [-6.4639,-0.3590]pp |

Bootstrap uses10000 paired draws with replacement within each original subset,
seed0, equal-subset aggregation; order arithmetic/GSM/Python/MBPP, matching the
recorded analysis procedure. It excludes training variance and has no multiple-
comparison correction. The longer run's observed aggregate is effectively tied;
arithmetic/GSM/Python gains offset lost MBPP successes. MetaMath/Magicoder has
no established improvement. TinyGSM's lower score is a conditional fixed-model
signal and needs training robustness/multiple-comparison caution before broader
claims. Source shares, selected finite prefixes and data order change together
for mixture treatments, exactly as declared; results do not isolate a universal
harm from one source or prove all SFT has saturated.

All four larger sources retain zero replay under native CPU audit. The new
mixture source-share gates passed; matched source fingerprints/parent bytes and
full recorded steps exclude an infrastructure/protocol failure as the explanation
for the observed scores. Keep the cheaper32.1548% control as the practical
reference pending further analysis; do not promote32.2259% as a clear gain.
No new policy/inference job was submitted by this completion check.

Allocated GPU time for these five follow-up jobs totals4.16556GPUh, including
smoke/CPU-heavy admission/startup/evaluation/archive overhead. Successful added
policy training totals1.07313264039297024e18 FLOPs across three separate lineages;
no new pretraining. This is this cohort's usage, not a reconciled all-project total.
