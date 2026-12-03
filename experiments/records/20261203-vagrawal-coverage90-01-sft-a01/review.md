# Completed: 20261203-vagrawal-coverage90-01-sft-a01

Execution: executed; every recorder stage exit0 and wrapper exit0. Slurm
COMPLETED/exit0:0. Destination scratch archive was verified by the wrapper; its
artifact-index anchor was rechecked on Kuma, with compact indexed files
SHA256-checked on Kuma and locally. Scratch is user-authorized temporary storage,
not a durable backup. Independent scientific review pending.

Original full638 official evaluation, oneGPU/batch256/default solver and
decoding. All counts below are from official aggregate JSON; a fresh per-problem
comparison/uncertainty audit has not been performed in this status check.

code/mbpp_easy: 9/91 (9.8901%); code/python_math: 135/200 (67.5000%); math/arithmetic: 32/200 (16.0000%); math/gsm8k_easy: 48/147 (32.6531%). Overall **31.510793%**.

Preselected final step1109, SHA256 `c91a2d4550c093257fee4fe3be508ad670e054bdcbb5cc70b17359b63da0bb08`.
Parent base:20261202-vagrawal-scale90-01-integration-a03:5545, with inherited optimizer.
C_pretrain=2.249724193186775e+18, C_SFT=4.49944838637355e+17,
C_RL=0, C_total=2.69966903182413e+18 (89.988968% B), C_data=0.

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
