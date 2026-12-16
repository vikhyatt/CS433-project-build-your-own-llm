# Pretraining-heavy — completed10 December2026

Execution executed, every recorder stage exit0; Slurm5249919/7h11m00s COMPLETED0:0.
Full638 official/default greedy evaluation, oneGPU/batch256, original suite/config
and raw outputs. math/arithmetic: 30/200, math/gsm8k_easy: 53/147, code/python_math: 143/200, code/mbpp_easy: 15/91. Overall **34.759485%**, equal mean of four
subset accuracies. Source commit7305ec946d6cdeaa06cb37277c93a1c8b224ad46; runtime branch
records/budget95-pt-heavy-a04. Exact recipe is recipe.json in this record.

Control: 20261203-vagrawal-coverage768-01-sft-a01. PT/SFT steps6256/768, selected
final SFT768; SHA25677753f355d79699a04c8891ea2ebfcebaf1d9ca454224989dc9a409795eb35ca. Parent
base:20261209-vagrawal-budget95-01-pt-heavy-integration-a04:6256. Recorded lineage/architecture/tokenizer,
source fingerprints, geometry, optimizer loading/effective LRs, finite steps,
ordering receipt and cumulative ledger pass execution audit. Pretraining source
audit: FineWeb/FineMath epoch1, CodeParrot epoch2. All SFT source coverage/copy
counts in final_protocol_audit.json, measured by exact native CPU replay.

C_PT=2.538191984233808e+18, C_SFT=3.115939008778076e+17, C_RL=0, C_data=0;
C_total=2.8497858851116155e+18 (94.992863%B), within
nominal budget. No preselected step changed after scores.

Destination archive receipt/index checked live; every available indexed compact
file and all638 raw output rows SHA256/size checked. Raw outputs reconcile all
counts/IDs and macro score. Selected weight SHA matches the sealed archive index;
model binaries were not downloaded/rehashed locally. Scratch is temporary, not
backup. Collection receipt in experiments/launches/20261210-budget95-results-collection.json.

Paired comparisons and limitations: experiments/analysis/20261210-budget95-results.md.
No training replicates or adaptive/multiple-comparison correction. Independent
scientific review pending; execution/mechanical checks are not a sign-off or
automatic operational-reference promotion.
