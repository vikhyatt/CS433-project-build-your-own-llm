# Reasoning, function contracts and pretraining mixtures — 7 December 2026

Authorized by the user; clarified FineWeb proportions refer to pretraining tokens.
Reference remains `working_reference_v2`, executed32.154762%, awaiting independent
scientific review. No promise of improvement or retrospective checkpoint selection.

| Candidate | FineWeb/FineMath/CodeParrot pretraining shares | SFT | Changed factor |
| --- | --- | --- | --- |
| more_code |30/28.5714/41.4286%|unchanged coverage768|replace web with code, fixed math exposure|
| more_math |30/55.7143/14.2857%|unchanged coverage768|replace web with math, fixed code exposure|
| both |20/45.7143/34.2857%|unchanged coverage768|combined math/code emphasis|
| contract |original40/20/10 budget allocation|768, matched occupied shares|within-Magicoder static function-contract selection|

Each lineage is5176 PT +768 SFT updates, context1024/global512/micro32,
fixed d12 width768/tokenizer, Muon+AdamW and native schedules. Estimated
PT2.100013061124391e18 + SFT3.115939008778076e17 =2.4116069620021985e18 FLOPs,
80.386899% of B, zero RL/data model FLOPs. Three PT arms start independently from
random initialization, not continued parents. Their optimizer states differ as a
consequence of the PT treatment; their SFT procedure is identical to control.
The contract arm imports exact original base5176 weights, metadata and optimizer.
Final SFT768 is preselected; full638 official evaluation, unchanged default solver,
one GPU and batch256. Native internal validation is diagnostic only.

Frozen specifications: `configs/studies/20261207-reasoning-contract-mixtures-v1.json`
and `configs/studies/20261207-python-contract-v1.json`. Recipes preserve every
control argument except declared PT mixture/parent identity or SFT selected alias
and finite epoch weights. No protected, native model/trainer, tokenizer, catalog,
solver, validation or optimizer implementation is changed.

## Gates and coverage

One fresh provided end-to-end smoke plus tiny/production FLOP checks gates all
jobs. Shared PT preparation replays exact current-observer control SFT packing;
compares all counts to frozen proof; separately checks native best-fit/crop source
capacity. Web/math first pass only; CodeParrot at most three passes of its complete
ten-file eligible catalog. Repetition must follow full source traversal. Raw
encoded tokens overstate usable coverage because native cropping drops tails.
Capacity requires target plus one full global batch of headroom. If FineMath or
CodeParrot capacity fails, do not train or silently alter weights/repetition.
Consumed source positions and source ledger are audited at5176 before SFT.

Contract audit examines only original training Magicoder and MBPP pools. AST
parameter use, valued returns, explicit requested function-name matches and
operation categories are evidence, not semantic correctness or difficulty.
No generated examples, validation-derived tags, reference rewriting or test repair.
Select85% retained token mass within length/truncation strata using frozen evidence
ranking and stable hashes; require >=2pp enrichment in strong evidence. Unknown
rows are not labeled wrong. Build a standard-pipeline allowlist alias only from
original training identities; exclude original heldout. Preserve other five source
bytes and occupied shares by recalibrating finite native epoch weights. Original
GSM/MBPP max2 presentations; larger sources max1. Record selected/rejected counts,
retained/supervised tokens, exact native packing, per-source unique/repeated rows,
first repeats and actual shares. Stop if pool/shares/coverage gates fail. Global
shuffle/packing, supervised density and new selected-source holdout may change.
This is not a claim to isolate semantic correctness from all correlated features.

## Reasoning diagnostic

Read-only control768 and halfLR768,373 internal GSM heldout rows. Pre-outcome
eligibility: first native call, binary arithmetic, expression appears exactly once
in immediately preceding source reasoning, complete reference fits, every prefix
<=512tokens. Same eligible IDs in all conditions. Measure reference-token loss at
first expression introduction versus inside-call expression. Generate greedily,
max512 new tokens/top50: question-only; genuine reference prefix ending before
expression introduction; genuine prefix ending before the first calculator call.
Never end priming inside an open tool call. Save raw tokens, completions, numeric
extraction, correctness and call counts. Oracle-prefix scores are diagnostics,
not official full-suite scores or proof of autonomous skill. Eligibility excludes
many rows and can bias the cohort. No generations become training data.

## Execution and evidence

Pinned existing environment; no installations. Every job uses cs-433/l40s/academic,
oneGPU/eightCPUs, W&B online, per-attempt clone and fresh output directory.
Code, Slurm/W&B logs and compact records in home; data/checkpoints/sealed archives
on user-authorized scratch (temporary, not a backup). Keep all failures.

`runs/kuma/train.sbatch` runs smoke/preparations/diagnostic. The dependency-gated
`runs/kuma/research.sbatch` runs each policy arm. After successful prep, it generates
and commits only its hash-pinned JSON recipe in its private clone, prints the
expanded recorder plan, and invokes the normal recorder/wrapper. Admission compares
all executable/lock/suite hashes to smoke and preparation; generated recipe commits
do not weaken this gate. Do not edit running clones. Require dependency success.

Estimates: each PT+SFT3–7GPUhours; contract SFT0.8–1.5; smoke0.08–0.25;
shared PT preparation0.5–2.5; contract prep0.25–1.5; reasoning0.15–0.8.
Incremental policy compute for this cohort is7.546414786884403e18 FLOPs (three full
lineages plus one SFT stage; existing parent counted in previous exploration only).
Lifetime exploration GPUhours remain unknown; do not confuse per-candidate B with
aggregate exploration. No independently reviewed promotion from this cohort yet.

After attempts: verify destination archives/receipts, export compact records,
retrieve generated recipe-only commits, fill actual selected hashes/runtime flags,
all four counts and stage budgets; update data/SFT owner files, index and SUMMARY.
Failures remain unknown quality outcomes. Independent scientific review pending.
