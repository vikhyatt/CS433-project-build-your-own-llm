# Completed: 20261212-vagrawal-f1-01-scale95-a01

Execution: executed; every recorder stage exit0, Slurm COMPLETED/0:0.
Full scratch archive destination verified on Kuma; artifact-index receipt checked,
and downloaded compact indexed files SHA256/size checked locally. Scratch is
temporary, not a durable backup. Independent scientific review pending.

Exact source commit: `9e984e1e70e85c9a1fbdc08c7bbe42a3cc9c01a1`. See recorded recipe, source hashes and
[study](../../studies/f1_sft_rl_20261212.md). No protected-file or native reward/solver
changes. cs-433/l40s/academic1GPU, pinned environment and online W&B.

Preselected final step1109, SHA256 `5da30317f88015bf2a6c581cb41f5d306f1d7c76555f6293b4fe6a2fc38d7f38`.
Official unchanged638/default solver/greedy/max512, batch256/oneGPU.
Original raw traces and per-problem outputs hash-checked; counts/macro recomputed.

| Model | Arithmetic/200 | GSM/147 | Python-math/200 | MBPP/91 | Overall% | PT/SFT/RL/total%B |
|---|---:|---:|---:|---:|---:|---|
| F1 rebuild + SFT1109 | 42 | 56 | 141 | 12 | 35.6955 | 70.0004/14.9982/0.0000/84.9986 |
| F1 rebuild + SFT1109 + mathRL20M | 55 | 69 | 138 | 13 | 39.4311 | 70.0004/14.9982/0.6951/85.6937 |
| Scaled F1 + SFT1109 | 40 | 61 | 143 | 9 | 35.7217 | 79.2915/14.9982/0.0000/94.2896 |
| Scaled F1 + SFT1109 + mathRL20M | 64 | 68 | 130 | 11 | 38.8366 | 79.2915/14.9982/0.6920/94.9816 |

Own cumulative FLOPs: {"budget_flops": 3e+18, "data_flops": 0.0, "fraction_of_budget": 0.9428961271354491, "pretrain_flops": 2.378743542768992e+18, "rl_flops": 0.0, "sft_flops": 4.49944838637355e+17, "total_flops": 2.8286883814063473e+18, "within_budget": true}

Scale jointly changes horizon, source proportions and unique coverage. Calc hit its
predeclared first-pass cap: web15.8583/rest24.2540/calc17.5677/code21.6114%B.
No web/math repeats; code<=2. F1 reproduction alone permits code<=3.

No local binary weight rehash or independent reviewer sign-off. Full analysis:
[results](../../analysis/20261213-f1-results.md).
