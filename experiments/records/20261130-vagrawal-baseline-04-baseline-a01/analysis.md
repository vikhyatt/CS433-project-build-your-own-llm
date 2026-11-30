# Analysis: 20261130-vagrawal-baseline-04-baseline-a01

Mechanical integrity/score audit passed. Independent scientific review: pending.

Commit: `344f0019e27129db2bf02719a218d45b401427c6`. Final score: **5.965%**.
Selected SFT step: 85; model SHA256: `0735a02d41bbc5ff1243a725f6d9178ed4cd07b4fbf91e96cafb5e42dc84654e`.

| Subset | Correct / n | Accuracy (%) |
| --- | --- | --- |
| code/mbpp_easy | 0 / 91 | 0.000 |
| code/python_math | 39 / 200 | 19.500 |
| math/arithmetic | 6 / 200 | 3.000 |
| math/gsm8k_easy | 2 / 147 | 1.361 |

| Budget term | FLOPs |
| --- | --- |
| pretrain_flops | 1.022417e+18 |
| sft_flops | 3.448630e+16 |
| rl_flops | 0.000000e+00 |
| total_flops | 1.056904e+18 |
| data_flops | 0.000000e+00 |

## Error indicators

These are descriptive output-format indicators among incorrect answers. Missing `####` or a code fence does not itself imply a scoring failure: the official extractor accepts alternatives.

- code/mbpp_easy: incorrect=91, empty_output=0, missing_extracted_answer=0, over_allowance=0, no_code_fence=91
- code/python_math: incorrect=161, empty_output=0, missing_extracted_answer=0, over_allowance=0, no_code_fence=161
- math/arithmetic: incorrect=194, empty_output=0, missing_extracted_answer=3, over_allowance=0, no_hash_answer_marker=3
- math/gsm8k_easy: incorrect=145, empty_output=0, missing_extracted_answer=1, over_allowance=0, no_hash_answer_marker=1

## Next decision

1. Inspect representative incorrect outputs alongside the saved extracted answers. Separate wrong reasoning, incomplete generation, invalid code and formatting symptoms; do not infer a need for more math/code data from accuracy alone.
2. Inspect pretraining validation loss and per-source epoch counters in `logs/pretrain.log`. One endpoint cannot establish saturation.
3. Compare the predeclared 2x-exposure experiment with this baseline at identical evaluation and SFT settings. It changes training duration and compute; it does not measure a data-quality gain at equal compute.
4. Use both results to choose the next fixed-token data-mixture comparison. Keep SFT fixed for this data study.
