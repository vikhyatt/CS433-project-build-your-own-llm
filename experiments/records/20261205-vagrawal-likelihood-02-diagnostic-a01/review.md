# Diagnostic execution complete — awaiting independent scientific review

Job5210168 COMPLETED/0:0, allocated463s (0.128611 GPUh),
cs-433/l40s/academic,oneGPU8CPU. Source `0eafcf9e16e4618dc3d88bcd77bce0a93b32d881`.
All3 recorder stages exit0, including unchanged-native/tokenizer
admission and2-problem inference smoke. Destination scratch archive fully verified
by wrapper; compact export anchor and locally downloaded indexed JSON/raw metrics
rehash successfully. Study-wide128 completed-download file checks in addition to
prior RL export checks. Scratch is temporary, not a backed-up archive.

Matched teacher-forced source losses across11 saved weights, same token/target hashes across weights; no parameter-version mutations. Parent optimizer groups/counters inspected without constructing optimizer updates. Original holdout source parquet hashes/fingerprints reconcile across all four parents.

Exact parent/step/weight identities and data manifest fingerprints are hash-pinned
in recipe inputs and original artifact indexes. Fixed tokenizer treehash
`a0ad5a347ebb10977544a8249fa345f9814c0048dc2f6a708f8d7eed60c696db`.
All models have original d12/width768/context1024 and native bf16 evaluation;
reference global training batch512/micro32, original LR/optimizer loading and
complete random-initialized lineage remain in imported metadata. No stage trains,
loads optimizer for updates, packages or selects a replacement policy. Actual
weights are verified on Kuma, not downloaded locally. Diagnostic imported model
file-input inventory hashes reconcile with original raw weight-file SHA256s.

New policy C_pretrain/C_SFT/C_RL=0; C_data=0. Original checkpoint ledgers remain
unchanged. Reference lineage:2.100013061124391e18 pretrain plus
3.115939008778076e17 SFT=2.4116069620021985e18 (80.386899%B).
Original reference32.154762%: arithmetic28/200,GSM49/147,Python-math134/200,
MBPP13/91. New intermediate counts/accuracies are diagnostic measurements only,
not new final selections; exact JSON is retained under metrics/.

[Research report](../../analysis/20261205-research-diagnostics/report.md) interprets
per-source likelihood, checkpoint curves, failure mechanisms and uncertainty.
No protected files, catalog content, prompts, decoding, scoring or policy weights
changed. No full training smoke was run because this is read-only inference;
inference smoke is infrastructure evidence only. Small retrospective differences
have no independent training replication or multiple-comparison correction.
Scientific status awaiting review; no reviewer/sign-off invented.
