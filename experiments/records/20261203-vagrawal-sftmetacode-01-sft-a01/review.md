# Completed: 20261203-vagrawal-sftmetacode-01-sft-a01

Execution: executed. Slurm5187079 COMPLETED/exit0:0, elapsed01:03:42.
All recorder stages and wrapper exit0, no termination signals. No relaunch.
Destination temporary scratch archive verified by wrapper; archive-index anchor
rechecked on Kuma and locally. Compact indexed files and retained original
outputs/logs checked against sealed hashes. Independent scientific review pending.
Scratch retention is user-authorized for this project, not a durable backup.

Primary control:20261203-vagrawal-coverage768-01-sft-a01 (32.154762%).
Same immutable base5176 model/metadata/optimizer; prior SFT weights are not
ancestors. Changes: Only declared finite source mixture; same768 horizon and native LR flags. Fractional source views map to physical pipeline rows.

Preselected final step768; SHA256
`77d1da10ba979bc33edfb7a1d45fa5b19a611fae2f3cc3cead61dec764614a66`. It matches the sealed binary index and
producer final audit; model binaries were not downloaded/rehashed locally.

Original official full638, oneGPU, batch256, greedy1/sample512 cap, unchanged
solver/prompts/scoring/execution; all638 unique IDs, source-output SHA and
aggregate fractions independently reconciled locally.

| Subset | Correct / n | Accuracy |
|---|---:|---:|
| math/arithmetic | 27/200 | 13.5000% |
| math/gsm8k_easy | 50/147 | 34.0136% |
| code/python_math | 130/200 | 65.0000% |
| code/mbpp_easy | 11/91 | 12.0879% |

Final **31.150379%**; math23.756803%, code38.543956%.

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

Observed difference-1.0044pp versus control, paired-problem95%
interval[-4.4928,2.5103]pp,
10000 draws/seed0/equal-subset mean. Excludes training variance, one model per
treatment and no multiplicity adjustment. No independent reviewer sign-off.

[Completion/paired evidence](../../analysis/20261203-sft-followup-results.json).
