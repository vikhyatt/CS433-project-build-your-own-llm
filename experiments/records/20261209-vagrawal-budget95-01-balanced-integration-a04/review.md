# Balanced allocation — completed10 December2026

Execution executed, every recorder stage exit0; Slurm5249920/7h13m41s COMPLETED0:0.
Full638 official/default greedy evaluation, oneGPU/batch256, original suite/config
and raw outputs. math/arithmetic: 38/200, math/gsm8k_easy: 58/147, code/python_math: 137/200, code/mbpp_easy: 14/91. Overall **35.585099%**, equal mean of four
subset accuracies. Source commit06cbfd19d742bc25f6c2eeec31234858b8b440b2; runtime branch
records/budget95-balanced-a04. Exact recipe is recipe.json in this record.

Control: 20261203-vagrawal-coverage768-01-sft-a01. PT/SFT steps5915/1109, selected
final SFT1109; SHA25658d3206621c4ff57ddecfa034bf3f34d062805e5734ced0c372b7417d08e6296. Parent
base:20261209-vagrawal-budget95-01-balanced-integration-a04:5915. Recorded lineage/architecture/tokenizer,
source fingerprints, geometry, optimizer loading/effective LRs, finite steps,
ordering receipt and cumulative ledger pass execution audit. Pretraining source
audit: FineWeb/FineMath epoch1, CodeParrot epoch2. All SFT source coverage/copy
counts in final_protocol_audit.json, measured by exact native CPU replay.

C_PT=2.3998410464742605e+18, C_SFT=4.49944838637355e+17, C_RL=0, C_data=0;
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
