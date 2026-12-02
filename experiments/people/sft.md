# SFT contributor summary

**Owner:** achkrou
**Last updated:** 2026-12-02
**Track:** SFT and Evaluation

## Research question
Can supervised fine-tuning data mixtures and optimization settings improve mathematical reasoning and code generation while respecting the compute budget?

## Current findings
Successfully reproduced the baseline SFT procedure using the pretrained d12 model at step 2520, with no intentional hyperparameter changes.

The reproduction achieved **6.8503%**, compared with the reference baseline's **5.9653%** (+0.885 pp). Since the configuration was unchanged, this difference is inconclusive and may reflect run-to-run variation.

The model remains weak on mathematical reasoning and MBPP Easy.

## Experiment history

| Attempt | Change | Final score | Outcome |
|---|---|---:|---|
| `20261201-achkrou-sft-control-a01` | Baseline reproduction | N/A | Failed: W&B authentication |
| `20261202-achkrou-sft-control-a02` | Same configuration; W&B fixed | **6.8503%** | Executed, review pending |

### Successful attempt details
- **Control:** `20261130-vagrawal-baseline-04-baseline-a01`
- **Mixture:** `gsm8k:4,mbpp:8,tinygsm:1,smoltalk:1`
- **Steps:** 85
- **Scores:** Arithmetic 5.00%, GSM8K 3.40%, Python Math 19.00%, MBPP 0.00%
- **New SFT FLOPs:** `3.448630e16`
- **Total lineage FLOPs:** `1.056904e18` (35.23% of budget)
- **Successful run GPU-hours:** 0.1533
- **Total exploration GPU-hours:** Pending failed `a01` accounting
- **Verification:** Archive integrity passed; scientific review pending

## Next experiment
Test a math-focused SFT mixture, for example `gsm8k:8,mbpp:4,tinygsm:2,smoltalk:1`, while keeping the pretrained checkpoint and other settings fixed. Check effective training steps and compute before submission.

## Handoff
The SFT-only workflow is operational, and the control reproduction is complete. Independent review is needed before treating the result as scientifically verified. Next, run a single-variable mixture ablation and compare all four subset scores against the control.
