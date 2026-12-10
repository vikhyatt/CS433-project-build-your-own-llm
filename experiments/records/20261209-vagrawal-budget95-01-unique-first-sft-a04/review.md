# SFT unique-first — completed10 December2026

Execution executed, every recorder stage exit0; Slurm5249924/1h54m57s COMPLETED0:0.
Full638 official/default greedy evaluation, oneGPU/batch256, original suite/config
and raw outputs. math/arithmetic: 29/200, math/gsm8k_easy: 48/147, code/python_math: 154/200, code/mbpp_easy: 11/91. Overall **34.060243%**, equal mean of four
subset accuracies. Source commit2a7a3790a12ab7323e8923390fd4615609d4c0df; runtime branch
records/budget95-unique-a04. Exact recipe is recipe.json in this record.

Control: 20261209-vagrawal-budget95-01-repeat-native-sft-a04. PT/SFT steps5545/1479, selected
final SFT1479; SHA2560e0011f84b680f024695de9ba75921ba1181eec5c63ec798b3f38c2cc5827744. Parent
base:20261209-vagrawal-budget95-01-parent-pretrain-a04:5545. Recorded lineage/architecture/tokenizer,
source fingerprints, geometry, optimizer loading/effective LRs, finite steps,
ordering receipt and cumulative ledger pass execution audit. Pretraining source
audit: FineWeb/FineMath epoch1, CodeParrot epoch2. All SFT source coverage/copy
counts in final_protocol_audit.json, measured by exact native CPU replay.

C_PT=2.249724193186775e+18, C_SFT=6.000616919248404e+17, C_RL=0, C_data=0;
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
