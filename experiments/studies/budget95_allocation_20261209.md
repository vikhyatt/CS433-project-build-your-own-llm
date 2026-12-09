# Five equal-compute allocation candidates — 9 December 2026

Owner: vagrawal. User authorizes exactly five final candidates. Frozen study:
[20261209-budget95-v1.json](../../configs/studies/20261209-budget95-v1.json).
This is an integration study of data allocation and duration, not a one-factor
data-quality comparison. Original operational reference remains coverage768
32.154762%; earlier combined PT mixture scored33.754971% at80.386899%B.
No claim that one of these candidates has a high measured probability of40%.

All final lineages use7024 global512x1024 updates:2.8497858851116155e18 FLOPs,
**94.992862837%B**. Rounding stays below95%, without using the5% tolerance.
Same d12/width768/context1024, fixed32K tokenizer, native Muon/AdamW,
bf16/SDPA, micro32/global512. No RL, external policy weights, new training text,
protected edits, dependency installation or validation training.

## Frozen designs

The web/math/code columns below are **percentage points of the total budget B**,
not dataset percentages. CodeParrot has the same818176-row safe quota in all
parents, resolved by the previous same-loader full ten-file two-pass capacity
proof with1024-row minimum reserve. Native max_source_epochs2 and empty
repeat_sources hard-stop third-pass code. FineWeb/FineMath must stay first-pass;
new length replay proves enough FineMath for the largest requested exposure.
No silent mixture changes or document caps if capacity fails.

| Candidate | PT/SFT updates | PT %B | Web/math/code %B | SFT %B | SFT mixture/order |
|---|---|---:|---|---:|---|
|pt-heavy|6256/768|84.606399|16.921269/46.073713/21.611417|10.386463|control, native|
|balanced|5915/1109|79.994702|15.998940/42.384344/21.611417|14.998161|control, native|
|repeat-native|5545/1479|74.990806|14.998161/38.381228/21.611417|20.002056|2x control finite pool, native|
|unique-first|5545/1479|74.990806|14.998161/38.381228/21.611417|20.002056|same 2x pool, occurrence layers|
|math85|6285/739|84.998597|13.999997/49.387182/21.611417|9.994266|control, native|

First four configurations keep web20% of PT tokens, bounded code and residual
math. Fifth retains web14%B and gives more exposure to unique math. These are
near the best combined mixture with the later user requirement to cap code at
two passes. Code repeat capacity is not reinterpreted as unique-token coverage;
native cropping discards long-document tails. Consumed source positions and
reader states are audited before SFT, separately from encoded/prefetched tokens.

## SFT mixture and coverage

Control finite mixture:
`gsm8k_full:2,mbpp_full:2,tinygsm_full:1,metamathqa_full:1,magicoder_full:1,smoltalk_full:1`.
Twenty-percent arms use exactly twice those counts:
`gsm8k_full:4,mbpp_full:4,tinygsm_full:2,metamathqa_full:2,magicoder_full:2,smoltalk_full:2`.
These numbers are **catalog copies, not compute shares**. The control's observed
occupied positions at768 are GSM0.434285%, MBPP0.024384%, TinyGSM28.655692%,
MetaMath9.194204%, Magicoder4.513135%, SmolTalk57.178300%. Exact shares at each
new horizon/order are measured and gated by the unchanged observer before any
policy update; maximum deviation from the control pool target2.5 percentage
points per source. Supervised positions and padding are reported separately.

All sources use unchanged full eligible catalog train pools and frozen holdouts.
The original one-copy large-source pool supports1109 updates under previous
native proofs; new replay rechecks it. Longer1479 cannot be justified by merely
increasing num_iterations: the native trainer stops after its finite mixture.
Hence the explicit, bounded repeat expansion. The repetition arm is a deliberate
user-authorized exception to default coverage-first policy, not unique scaling.

The ordering pair imports one **identical** new5545-step pretrained model,
metadata and optimizer from the sealed shared-parent attempt. No duplicated
pretraining for that contrast. Both start fresh SFT and use the same finite
mixture and hyperparameters. Repeat-native preserves original seeded native
shuffle. Unique-first stably partitions that same shuffled order by physical
source-row occurrence: all first occurrences, then second, etc. No examples are
removed/rewritten, no validation order changes, no masks/targets/packer edits.
The original100-conversation best-fit buffer can defer at most100 distinct rows
at an occurrence boundary; the native CPU consumption replay enforces this
global and per-source allowance. Full unique coverage is the aim, with measured
repeat positions rather than a claim that fetching equals consumption.

Implementation: [budget95_sft.py](../../scripts/budget95_sft.py) temporarily wraps
the standard registry constructor in its own process, changing only train.order,
then executes the unmodified native SFT module. It restores the constructor on
exit. The observer uses exactly the same wrapper, saves the order hash and checks
training's runtime order receipt. Native numerical training code remains fixed.

## Hyperparameter scaling and comparisons

Keep control LR flag values including SFT init_lr_frac0.8, loaded parent optimizer,
SFT warmdown0.5/final0, PT warmup40/warmdown0.65/final0.05. Global batch stays512;
do not apply a hardware-driven LR multiplier. Longer horizons change the native
normalized schedule and token-horizon weight-decay scaling; disclose resolved
values from saved configuration/optimizer evidence rather than claiming the same
per-step LR or weight decay. The half-LR arm previously scored28.7797%, so no
evidence supports automatically lowering the LR for this sweep.

Allocation arms jointly change parent duration, relative mixture and SFT horizon;
their result is a complete recipe comparison at matched cumulative compute,
not a causal pretraining:SFT ratio optimum. Repeat-native versus unique-first is
the clean ordering contrast. Math85 also changes web/math mix, not simply29
additional PT updates versus pt-heavy. No intermediate checkpoint promotions.

## Hardware investigation

Latest user permits H100/multiGPU investigation, superseding older hardware-only
restrictions. Live `scontrol show partition h100` reports `DenyQos=academic`;
one/four-H100 `sbatch --test-only` requests return Invalid qos specification.
Do not evade cs-433 accounting by switching to another account/QOS.
SCITAS documents h100/l40s availability, but live permissions take precedence:
https://scitas-doc.epfl.ch/supercomputers/kuma/ .

Test-only estimates at investigation:4L40S23:46,2L40S00:28 next day,
1L40S23:17 on9 December; estimates are not reservations or promises. More
importantly, current `nanochat.compute_mixture.compute_mixture_loader` explicitly
rejects world sizes other than1. Changing distributed source accounting/sharded
optimizer/packing is outside this matched study and not a safe sbatch-only speedup.
Use oneL40S/8CPU/cs-433/academic per job, pinned existing environment. Parallel
independent jobs are allowed as resources become available; no guaranteed
simultaneous start. H100/multiGPU not silently claimed as tested training.

## Jobs and evidence

Fresh provided full smoke and a two-update tiny unique-order GPU smoke precede
preparation. Smoke tokenizer/model are never candidate ancestors. Both actual
FLOP checks retain default thresholds. Preparation seals same-byte data admission,
first-pass math capacity and all five exact native SFT packing/coverage proofs.
Use the standard recorder/online W&B/storage wrapper throughout.

Dependency graph: smoke -> preparation -> pt-heavy, balanced, math85, shared-parent;
shared-parent -> repeat-native and unique-first SFT jobs in parallel. This is
five final experiments, four PT parents, six policy-stage jobs plus two gates.
Sharing the parent saves5545 updates without changing either lineage's budget.
Only hash-pinned recipe JSON is committed after preparation/parent sealing;
all executable bytes must match smoke. Each attempt has a fresh immutable clone,
output directory, attempt ID and online W&B telemetry. No running checkout edits.

Every selected final is evaluated on all638 problems with original default
solver/greedy decoding, oneGPU, batch256, raw outputs saved. Admission/final
gates reconcile cumulative ancestor ledger, model/optimizer/tokenizer/source
hashes, copy counts, finite steps, effective LR, order receipt and budgets. Keep
scratch checkpoints and archives; scratch is temporary without backup. Export
compact evidence to home and Git, fill reviews, update shared/owner summaries
including failures and all4 subset counts. Scientific review remains pending.
No synthetic data/model selection FLOPs: C_data=0. Lifetime exploration usage is
incomplete; this study records incremental policy FLOPs separately in its spec.

Submission receipt, actual job IDs and validation outcomes are appended only
after they exist. No candidate score is known at design time.


## Submission

[Exact sbatch commands/IDs](../launches/20261209-budget95-launch.json).
Source848bfbea817a04d854e2a57dccf9513ff434d132. All eight stage submissions
accepted; first live scheduler check confirms smoke running and all descendants
waiting on successful dependencies. Local18 and pinned Kuma18 focused checks
passed; native budget calculator validates all plans. Gates still pending.
No training-quality measurement or independent scientific sign-off yet.


## Revision2: diagnostic smoke recovery

Initial smoke5247914 passed the native provided end-to-end smoke and both FLOP
checks, then failed in added order-wrapper smoke at its first intermediate save:
--eval-every=-1 left val_bpb undefined. Native checkpoint code was unchanged.
The smoke configuration was incorrect; this is not a failure of the five
scientific designs. All seven descendants canceled with zero runtime. Failed
source/recipe/logs/weights and archive retained; compact18 indexed files verified.

New [v2 spec](../../configs/studies/20261209-budget95-v2.json) uses fresh a02 IDs
for every stage, enables diagnostic likelihood evaluation every step/16384 tokens,
and otherwise keeps all plans/data/mixtures/hyperparameters unchanged. Added
regression requires a loss value before any intermediate smoke checkpoint. A
fresh provided and wrapper smoke at the new executable source gates all jobs.
No candidate policy training occurred in the failed cohort.


## Revision3: full input-handoff validation

Prep5248111 failed before any stage when a correct source allocation.json was
copied under another basename. File tree hashes include the basename. All six
policy descendants canceled at zero runtime; old record/archives stay unchanged.
Current settings are [v3](../../configs/studies/20261209-budget95-v3.json), fresh
a03 IDs. Copy the proof to audit/prior_code/allocation.json; keep its exact source
hash. Planning rejects known file renames from actual paths or compact producer
indexes, and rejects guaranteed destination conflicts before creating an attempt.
The indexed-input builder independently rejects a basename change. No hash
convention, scientific setting, protected file or old artifact index is changed.

45 related local tests include actual recorder copies, early failed-rename
rejection, actual producer-index checks and generation/planning of all six policy
recipes against real fixture indexes and hashes, including shared-parent files.
The new recorded smoke reruns its recorder/recipe preflight and imports the actual
capacity-proof file before the full provided and wrapper GPU smoke. Verify real
preparation admission before reporting production recovery; all capacity/coverage
gates stay strict. Scientific review remains pending.


## Revision4: active-source denominator and bounded proof reuse

Current [v4 settings](../../configs/studies/20261209-budget95-v4.json). a03
passed imports/budgets/capacity/native packing then false-failed global unique
coverage because two unused filtered aliases inflated the expected population by
299297. Six active sources total1417378. No source ordering or scientific setting
changes. The100-row buffer and row-copy bounds are unchanged; observed counts
are now written before guards. The failed global count was not saved, so corrected
unique-first acceptance requires a new exact replay.

Reuse only original passed allocation/native768/native1109/native1479 proof bytes.
New preparation imports the four proofs, original run/source hashes/source tar by
recorded hashes. Recovery requires exact original data/tokenizer/profile input
descriptors, unchanged reader/renderer/packer/native hashes, capacity/quota function
AST equality, identical scientific allocations, and each original stage exit0.
Original proof source hashes remain intact; a separate reuse receipt binds the
old observer and current verifier. Missing unique-first1479/math85739 checks run
fresh after a new full source smoke. No failed stage is promoted or fabricated.
47 local related checks include real catalog alias regression and recovery using
actual prior records/source; independent scientific review remains pending.
