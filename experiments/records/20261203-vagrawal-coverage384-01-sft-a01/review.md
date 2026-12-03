# Completed: 20261203-vagrawal-coverage384-01-sft-a01

Execution: executed; every recorder stage exit0 and wrapper exit0. Slurm
COMPLETED/exit0:0. Destination scratch archive was verified by the wrapper; its
artifact-index anchor was rechecked on Kuma, with compact indexed files
SHA256-checked on Kuma and locally. Scratch is user-authorized temporary storage,
not a durable backup. Independent scientific review pending.

Original full638 official evaluation, oneGPU/batch256/default solver and
decoding. All counts below are from official aggregate JSON; a fresh per-problem
comparison/uncertainty audit has not been performed in this status check.

code/mbpp_easy: 9/91 (9.8901%); code/python_math: 116/200 (58.0000%); math/arithmetic: 21/200 (10.5000%); math/gsm8k_easy: 34/147 (23.1293%). Overall **25.379840%**.

Preselected final step384, SHA256 `0723d2a479b902177186d3726112e0d271877f4e1203e7cf180d6cb0a7347165`.
Parent base:20261201-vagrawal-webmathcode-01-data-a02:5176, with inherited optimizer.
C_pretrain=2.100013061124391e+18, C_SFT=1.557969504389038e+17,
C_RL=0, C_total=2.2558100115632947e+18 (75.193667% B), C_data=0.

Producer execution audit passed geometry/batches/context, complete finite
updates, optimizer loading, bf16/SDPA/world size, cumulative ancestor ledger and
SFT fingerprints. Selected weight SHA matches the sealed artifact index; actual
weight binaries were not downloaded or rehashed locally during this status check.
Native CPU packing replay reports zero repeated row presentations in all four
larger sources; GSM8K/MBPP never exceed two presentations per row. This is a
replay tied to the exact inputs/loader/mixture, not direct GPU row telemetry or
semantic deduplication across sources. Source proportions changed as declared.


[Completion snapshot](../../analysis/20261203-coverage-completion.json).
No retraining or relaunch was performed by this status check.
