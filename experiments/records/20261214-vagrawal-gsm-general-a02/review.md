# Canonical-split GSM finishing (general)

Execution completed, Slurm 5332330 COMPLETED/0:0. All nine recorder stages passed. Both arms share exact first two ledger UIDs and full F1 SFT768 parent. Fresh optimizer, batch64, context1024, LR0.3, schedule120/select60 and native20M math/0code RL. The original source alias is replaced with a canonical-training-only pool matched by 64-token length bins before its local split.

short_fin: [99, 52, 136, 8], 40.416340%, cumulative 80.488329%B

short_rl: [142, 59, 134, 9], 47.006541%, cumulative 81.188768%B

All 638 official questions, original defaults and source hashes preserved. Original packed quotas, repetition counts and occupied source shares are recorded in metrics/packing.json. Both aliases have2320 training rows; the general alias includes1362 one/two-call examples. Outcome supports a selection benefit at SFT and leaves the post-RL advantage inconclusive. See the source-hash checked paired results in experiments/final_handoff/matched_gsm_results.json. One training realization per arm. Alias-local validation is drawn from canonical training, not a new holdout from all earlier training.

Compact files checked against the sealed artifact index; archive locator hash verified. Temporary scratch archives retained. Independent scientific review awaits a teammate.
