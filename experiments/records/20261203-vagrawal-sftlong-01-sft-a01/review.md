# Completed: 20261203-vagrawal-sftlong-01-sft-a01

Execution: executed. Slurm5187078 COMPLETED/exit0:0, elapsed01:30:05.
All recorder stages and wrapper exit0, no termination signals. No relaunch.
Destination temporary scratch archive verified by wrapper; archive-index anchor
rechecked on Kuma and locally. Compact indexed files and retained original
outputs/logs checked against sealed hashes. Independent scientific review pending.
Scratch retention is user-authorized for this project, not a durable backup.

Primary control:20261203-vagrawal-coverage768-01-sft-a01 (32.154762%).
Same immutable base5176 model/metadata/optimizer; prior SFT weights are not
ancestors. Changes: SFT horizon768 ->1109 with exact mixture and native LR schedule rule.

Preselected final step1109; SHA256
`549da64720613b59e380a1b9055825af34d93a65359e25114efbbae34af8c144`. It matches the sealed binary index and
producer final audit; model binaries were not downloaded/rehashed locally.

Original official full638, oneGPU, batch256, greedy1/sample512 cap, unchanged
solver/prompts/scoring/execution; all638 unique IDs, source-output SHA and
aggregate fractions independently reconciled locally.

| Subset | Correct / n | Accuracy |
|---|---:|---:|
| math/arithmetic | 33/200 | 16.5000% |
| math/gsm8k_easy | 50/147 | 34.0136% |
| code/python_math | 137/200 | 68.5000% |
| code/mbpp_easy | 9/91 | 9.8901% |

Final **32.225929%**; math25.256803%, code39.195055%.

C_pretrain=2.100013061124391e+18, C_SFT=4.49944838637355e+17, C_RL=0,
C_total=2.549957899761746e+18 (84.998597% B), C_data=0.
Actual horizon, batch512/micro32/context1024, model geometry, optimizer loading,
finite updates, bf16/SDPA/world-size1, parent-stage equality and source fingerprints
checked in producer audit and against retained metadata/logs locally. Protected
model/training/catalog/evaluation/lock/suite hashes match the control.

Native CPU replay reports zero repeated presentations in the four larger
sources; GSM/MBPP each at most2. This is exact-input/loader replay evidence, not
direct GPU row telemetry or semantic deduplication. Actual shares are retained
in the input-admission/mixture proof; all source-share admission gates passed.

Observed difference+0.0712pp versus control, paired-problem95%
interval[-2.9435,3.0713]pp,
10000 draws/seed0/equal-subset mean. Excludes training variance, one model per
treatment and no multiplicity adjustment. No independent reviewer sign-off.

[Completion/paired evidence](../../analysis/20261203-sft-followup-results.json).
