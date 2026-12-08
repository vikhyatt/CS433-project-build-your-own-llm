# Fixed near-two-pass CodeParrot,14%B web, residual unique math — 8 December 2026

User explicitly authorizes exactly two fresh independent PT+controlSFT experiments.
Do not release the unrelated held contract-selection jobs5229947/5229952.
Prior math-heavy outcomes are encouraging, but all conditional overall95% intervals
include zero. No reference promotion or claim that math definitely improves accuracy.

| Arm | PT steps | Approx PT%B | SFT steps/%B | Total%B | Comparison |
|---|---:|---:|---|---:|---|
| budget70 |5176|70.000435|768/10.386463|80.386899|original combined14/32/24%B +controlSFT768|
| budget75 |5545|74.990806|768/10.386463|85.377270|prospective budget70, with extra exposure only in FineMath|

Every run: random initialization, fixed d12,width768,context1024,global512/micro32,
same tokenizer and permitted source pools. FineWeb14%B is fixed to the nearest
packed row in BOTH arms. CodeParrot's identical absolute quota is determined by
native best-fit/crop length replay before any policy outcomes. Remaining rows are
FineMath. Hence75 versus70 jointly changes total duration, relative mixture and
math exposure; the normalized LR horizon changes under the same native schedule
rule. It is not a schedule-isolated iso-FLOP comparison. Architecture, optimizer,
LR flag values, warmup40/warmdown0.65 and final fraction0.05 stay fixed.

## Code cap, novelty and arithmetic

Run the entire allowed ten-file CodeParrot catalog through original source reader
and tokenizer, replaying native packing lengths until first attempted third-pass
refill. Refuse third-pass batch before encoding. Record complete output rows only;
subtract1024 rows (two global batches) and round down to512-row granularity.
This selects the largest quota under this frozen conservative headroom policy.
The resulting near-two-pass quota deliberately reserves buffering/prefetch space;
it does not claim training every row/token twice. Source traversal, reader buffers,
actual packed rows and raw document-token totals differ. Native cropping discards
tails of long documents. Both complete catalog traversals must be demonstrated
before resolving the quota. Do not cap the document pool or silently relax safety.

Plan source weights are integer row quotas summing exactly PTsteps*512. This keeps
FineWeb and code absolute quotas constant, with all369*512 additional rows in the
75 arm assigned to FineMath. Row-rounding tolerance is1024 positions. All actual
consumed source positions and source-FLOPs are audited at the selected PT step.
Native `--max-source-epochs=2 --repeat-sources=` makes third-pass training a hard
failure; the unlimited code exception is removed. This global cap also admits
second web/math passes in principle, so separately prove their first-pass capacity
plus1024-row headroom and require final reader epoch1 before SFT. Code must be in
epoch2 and never3. Immutable inputs/unchanged native packing tie replay to training.
No protected/native file or numerical training implementation is modified.

Full first-pass FineMath capacity for the larger arm is replayed before either
training job. FineWeb capacity is bounded by recorded original first-pass consumed
positions. If capacity or native row quotas fail, stop BOTH candidates rather than
repeat math, truncate steps, change mixtures or install dependencies.

## SFT and evaluation

Exact existing coverage-first controlSFT768 source identities, native mixture
(GSM/MBPP2, four larger sources1), packing, parent optimizer-loading policy,
init_lr_frac0.8, schedules, batches/context and all other flags. Only own PT parent
identity/selected step differ. New model/optimizer bytes are consequences of new
PT treatment; the longer run uses parent5545 rather than5176. Fresh current-observer
CPU SFT replay must equal frozen control exposure counts. Larger SFT sources max1
presentation/row; GSM/MBPP max2. Final768 preselected; all638 original official
problems, default solver/greedy configuration,1GPU,batch256, raw outputs saved.
Do not import old SFT weights or switch to a half-LR/selection/RL recipe.

## Execution and evidence

Frozen source/config: configs/studies/20261208-codecap-two-pass-v1.json.
Fresh provided full smoke with native cap2 and no repeat exception, both FLOP
checks, pinned existing environment. No dependency installation. Tests verify
quota conservation, equal absolute web/code, only math absorbs extra rows, refusal
to encode epoch3, reserve and rounding, and exact native scientific command diff.
Local budget-tool import lacks rustbpe; run actual plan validation on pinned Kuma.

Shared prep seals allocation.json plus exact control_packing.json, including source
fingerprints/tokenizer/code/loader hashes. Dedicated policy clones generate and
commit their hash-pinned input recipe only after prep succeeds. All executable
hashes must match smoke and preparation. The recorder prints expanded commands
before training and refuses dirty trees. No running checkout may be modified.

Use cs-433/l40s/academic,1GPU/8CPU; online W&B for every attempt, scratch bulk/archive
policy, home logs/compact evidence. All4 pipeline jobs are smoke -> prep ->2models,
not extra training arms. Each model wall limit12h. Estimated allocated GPUhours:
smoke0.08–0.2,prep0.3–1.0,70arm6–7,75arm6.5–7.5. New policy-stage FLOPs are
(5176+5545+2*768)*405721225101312, with no imported policy ancestors/data-model/RL
cost. Lifetime exploration usage remains incomplete; report actual allocation hours
from accounting after attempts. Scratch is temporary, not backup; preserve failures.

After every completed/failed attempt: verify archive destination/receipts; export
compact home/Git records; fill counts, selected768 SHA, stage/total FLOPs, actual
source epochs/positions and optimizer flags/LRs; reconcile tokenizer/data lineage;
update shared SUMMARY/index/owner file. Retain full outputs and source archives.
Independent scientific review pending; no automatic reference promotion.
