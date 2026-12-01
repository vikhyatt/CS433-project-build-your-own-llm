# Analysis: 20261201-vagrawal-webmathcode-01-data-a02

Mechanical integrity/score audit passed. Independent scientific review: pending.

Commit: `d0a7b3eb730c0df48bee80412aacfe1a87ded230`. Final score: **14.060%**.
Selected SFT step: 85; model SHA256: `0206b204921458c690d09892b859c33a9582be17598062493db7203203adc778`.

| Subset | Correct / n | Accuracy (%) |
| --- | --- | --- |
| code/mbpp_easy | 4 / 91 | 4.396 |
| code/python_math | 80 / 200 | 40.000 |
| math/arithmetic | 6 / 200 | 3.000 |
| math/gsm8k_easy | 13 / 147 | 8.844 |

| Budget term | FLOPs |
| --- | --- |
| pretrain_flops | 2.100013e+18 |
| sft_flops | 3.448630e+16 |
| rl_flops | 0.000000e+00 |
| total_flops | 2.134499e+18 |
| data_flops | 0.000000e+00 |

## Error indicators

These counts describe solver-normalized saved outputs, not raw generations. The official solver extracts code (removing fences) and normally reduces math to a final answer; absent fences and missing reasoning cannot diagnose generation formatting or reasoning quality. Missing extracted answers remain observable.

- code/mbpp_easy: incorrect=87, empty_output=0, missing_extracted_answer=0, over_allowance=0, no_code_fence=87
- code/python_math: incorrect=120, empty_output=0, missing_extracted_answer=0, over_allowance=0, no_code_fence=120
- math/arithmetic: incorrect=194, empty_output=0, missing_extracted_answer=0, over_allowance=0, no_hash_answer_marker=0
- math/gsm8k_easy: incorrect=134, empty_output=0, missing_extracted_answer=0, over_allowance=0, no_hash_answer_marker=0

## Next decision

1. Inspect representative incorrect outputs alongside the saved extracted answers. Separate wrong reasoning, incomplete generation, invalid code and formatting symptoms; do not infer a need for more math/code data from accuracy alone.
2. Inspect pretraining validation loss and per-source epoch counters in `logs/pretrain.log`. One endpoint cannot establish saturation.
3. Compare the predeclared 2x-exposure experiment with this baseline at identical evaluation and SFT settings. It changes training duration and compute; it does not measure a data-quality gain at equal compute.
4. Use both results to choose the next fixed-token data-mixture comparison. Keep SFT fixed for this data study.
