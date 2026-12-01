# Analysis: 20261201-vagrawal-webmath-01-data-a02

Mechanical integrity/score audit passed. Independent scientific review: pending.

Commit: `66a9f3a96ca596c50d44f67065931c85d127f521`. Final score: **13.201%**.
Selected SFT step: 85; model SHA256: `1bd43da21a1b512033d219b75ecffb999c44cddfd1a0dc84210cb7702bd6e9a7`.

| Subset | Correct / n | Accuracy (%) |
| --- | --- | --- |
| code/mbpp_easy | 1 / 91 | 1.099 |
| code/python_math | 72 / 200 | 36.000 |
| math/arithmetic | 11 / 200 | 5.500 |
| math/gsm8k_easy | 15 / 147 | 10.204 |

| Budget term | FLOPs |
| --- | --- |
| pretrain_flops | 2.044835e+18 |
| sft_flops | 3.448630e+16 |
| rl_flops | 0.000000e+00 |
| total_flops | 2.079321e+18 |
| data_flops | 0.000000e+00 |

## Error indicators

These counts describe solver-normalized saved outputs, not raw generations. The official solver extracts code (removing fences) and normally reduces math to a final answer; absent fences and missing reasoning cannot diagnose generation formatting or reasoning quality. Missing extracted answers remain observable.

- code/mbpp_easy: incorrect=90, empty_output=0, missing_extracted_answer=0, over_allowance=0, no_code_fence=90
- code/python_math: incorrect=128, empty_output=0, missing_extracted_answer=0, over_allowance=0, no_code_fence=128
- math/arithmetic: incorrect=189, empty_output=0, missing_extracted_answer=0, over_allowance=0, no_hash_answer_marker=0
- math/gsm8k_easy: incorrect=132, empty_output=0, missing_extracted_answer=0, over_allowance=0, no_hash_answer_marker=0

## Next decision

1. Inspect representative incorrect outputs alongside the saved extracted answers. Separate wrong reasoning, incomplete generation, invalid code and formatting symptoms; do not infer a need for more math/code data from accuracy alone.
2. Inspect pretraining validation loss and per-source epoch counters in `logs/pretrain.log`. One endpoint cannot establish saturation.
3. Compare the predeclared 2x-exposure experiment with this baseline at identical evaluation and SFT settings. It changes training duration and compute; it does not measure a data-quality gain at equal compute.
4. Use both results to choose the next fixed-token data-mixture comparison. Keep SFT fixed for this data study.
