# Completed: 20261203-vagrawal-sfttiny-01-sft-a01

Execution: executed. Slurm5187080 COMPLETED/exit0:0, elapsed01:01:40.
All recorder stages and wrapper exit0, no termination signals. No relaunch.
Destination temporary scratch archive verified by wrapper; archive-index anchor
rechecked on Kuma and locally. Compact indexed files and retained original
outputs/logs checked against sealed hashes. Independent scientific review pending.
Scratch retention is user-authorized for this project, not a durable backup.

Primary control:20261203-vagrawal-coverage768-01-sft-a01 (32.154762%).
Same immutable base5176 model/metadata/optimizer; prior SFT weights are not
ancestors. Changes: Only declared finite source mixture; same768 horizon and native LR flags. Fractional source views map to physical pipeline rows.

Preselected final step768; SHA256
`fe8ea1bd39490b0749231eca6fe5ff169cc0ee7ce63d73c4c641fb9be44aff0b`. It matches the sealed binary index and
producer final audit; model binaries were not downloaded/rehashed locally.

Original official full638, oneGPU, batch256, greedy1/sample512 cap, unchanged
solver/prompts/scoring/execution; all638 unique IDs, source-output SHA and
aggregate fractions independently reconciled locally.

| Subset | Correct / n | Accuracy |
|---|---:|---:|
| math/arithmetic | 23/200 | 11.5000% |
| math/gsm8k_easy | 41/147 | 27.8912% |
| code/python_math | 136/200 | 68.0000% |
| code/mbpp_easy | 7/91 | 7.6923% |

Final **28.770866%**; math19.695578%, code37.846154%.

C_pretrain=2.100013061124391e+18, C_SFT=3.115939008778076e+17, C_RL=0,
C_total=2.4116069620021985e+18 (80.386899% B), C_data=0.
Actual horizon, batch512/micro32/context1024, model geometry, optimizer loading,
finite updates, bf16/SDPA/world-size1, parent-stage equality and source fingerprints
checked in producer audit and against retained metadata/logs locally. Protected
model/training/catalog/evaluation/lock/suite hashes match the control.

Native CPU replay reports zero repeated presentations in the four larger
sources; GSM/MBPP each at most2. This is exact-input/loader replay evidence, not
direct GPU row telemetry or semantic deduplication. Actual shares are retained
in the input-admission/mixture proof; all source-share admission gates passed.

Observed difference-3.3839pp versus control, paired-problem95%
interval[-6.4639,-0.3590]pp,
10000 draws/seed0/equal-subset mean. Excludes training variance, one model per
treatment and no multiplicity adjustment. No independent reviewer sign-off.

[Completion/paired evidence](../../analysis/20261203-sft-followup-results.json).
