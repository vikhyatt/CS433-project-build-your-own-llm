# Analysis: 20261201-vagrawal-fineweb8-01-data-a01

Mechanical integrity/score audit passed. Independent scientific review: pending.

Commit: `f728c39b638fd12ca1070b0b81bacdc19ea72f5f`. Final score: **8.371%**.
Selected SFT step: 85; model SHA256: `846400c64c7a47ca75897e16510128641d8d977b53a9ae8a56315f0ee8e317bf`.

| Subset | Correct / n | Accuracy (%) |
| --- | --- | --- |
| code/mbpp_easy | 0 / 91 | 0.000 |
| code/python_math | 50 / 200 | 25.000 |
| math/arithmetic | 2 / 200 | 1.000 |
| math/gsm8k_easy | 11 / 147 | 7.483 |

| Budget term | FLOPs |
| --- | --- |
| pretrain_flops | 2.044835e+18 |
| sft_flops | 3.448630e+16 |
| rl_flops | 0.000000e+00 |
| total_flops | 2.079321e+18 |
| data_flops | 0.000000e+00 |

## Error indicators

These counts describe solver-normalized saved outputs, not raw generations. The official solver extracts code (removing fences) and normally reduces math to a final answer; absent fences and missing reasoning cannot diagnose generation formatting or reasoning quality. Missing extracted answers remain observable.

- code/mbpp_easy: incorrect=91, empty_output=0, missing_extracted_answer=0, over_allowance=0, no_code_fence=91
- code/python_math: incorrect=150, empty_output=0, missing_extracted_answer=0, over_allowance=0, no_code_fence=150
- math/arithmetic: incorrect=198, empty_output=0, missing_extracted_answer=0, over_allowance=0, no_hash_answer_marker=0
- math/gsm8k_easy: incorrect=136, empty_output=0, missing_extracted_answer=1, over_allowance=0, no_hash_answer_marker=1

## Next decision

1. Inspect representative incorrect outputs alongside the saved extracted answers. Separate wrong reasoning, incomplete generation, invalid code and formatting symptoms; do not infer a need for more math/code data from accuracy alone.
2. Inspect pretraining validation loss and per-source epoch counters in `logs/pretrain.log`. One endpoint cannot establish saturation.
3. Compare the predeclared 2x-exposure experiment with this baseline at identical evaluation and SFT settings. It changes training duration and compute; it does not measure a data-quality gain at equal compute.
4. Use both results to choose the next fixed-token data-mixture comparison. Keep SFT fixed for this data study.
