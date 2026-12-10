# 20261203-achkrou-local-tinygsm-down-a01 — TinyGSM down: 8:4:1:1

Status: **awaiting independent scientific review**. Execution: **completed per Slurm log; recorder archive no longer exists**.

## Experiment identity

- ID `20261203-achkrou-local-tinygsm-down-a01`; owner `achkrou`; track SFT.
- Recipe `sft/local-experiments:configs/experiments/achkrou-local-tinygsm-down-v1.json` (added in commit `a512304`, "Add local SFT configuration experiments").
  The recorded source commit is **unknown**, because `run.json` was in the deleted archive.
- Slurm job 5189023, `cs-433/l40s/academic`, 1×L40S, elapsed 00:09:21, state COMPLETED 0:0. Log
  `/home/achkrou/cs433-llm/slurm-logs/sft-local-5189023.out`.
- Archive: originally `/home/achkrou/cs433-llm/archives/20261203-achkrou-local-tinygsm-down-a01` (named in the log's "Wrote …/metrics/final.json" line).
  **It is no longer present.** The saved copy of `final.json` is time-stamped 2026-12-03 21:33 (tinygsm-down) or
  21:54 (mbpp-down), which suggests the archive was removed after that point. Neither the deletion nor its reason
  is recorded. The 120-step attempts were failing on the home disk quota at the same time, so freeing quota is the
  likely reason, but this is inferred. No compact record was exported, so this directory holds only this review.
- Surviving evidence: `/home/achkrou/cs433-llm/saved-results/tinygsm-down-final.json`
  (official evaluator output, model `sft:20261203-achkrou-local-tinygsm-down-a01`, suite `data/val`), SHA256 `c29af71478225456f831212519aa6711319173766fc4993e492322297aafd15f`.

## Hypothesis

Test reduced TinyGSM sampling weight (from the recipe).

## Changes from the selected control

- Control: era-A math-focused `gsm8k:8,mbpp:4,tinygsm:2,smoltalk:1` (`20261202-achkrou-sft-math-a01`, 10.2501%), and the
  baseline-04 SFT `20261130-vagrawal-baseline-04-baseline-a01` (5.9651%).
- Mixture → `gsm8k:8,mbpp:4,tinygsm:1,smoltalk:1`; all other flags as the era-A recipes: parent baseline-04 step 2520 with optimizer loaded, 85 steps,
  batch 512, context 1024, init_lr_frac 0.8, warmdown 0.5.

## Reproducibility

- Recipe recoverable from Git (branch above). The source commit, environment, input hashes and checkpoint hashes are
  **missing**, because the archive was deleted. The log shows 85/85 steps completed (`lrm: 0.00` at step 85).
- Declared compute: same plan as the other era-A runs, 1.057e18 cumulative (35.23% B).

## Validation

- No packing, capacity or novelty gate existed for era-A runs. The legacy four-source mixture repeats rows freely.
- Archive integrity **cannot be verified**, because the archive is missing. The evaluation JSON is unanchored to an
  artifact index.

## Results

| Subset | Correct | Accuracy |
|---|---:|---:|
| Arithmetic | 3/200 | 1.50% |
| GSM8K Easy | 10/147 | 6.80% |
| Python Math | 36/200 | 18.00% |
| MBPP Easy | 0/91 | 0.00% |

- **Official final score 6.5757%**; families math 4.15%, code 9.00%.
- Change vs math-focused 8:4:2:1 (10.2501%): -3.6744pp. Change vs baseline-04 SFT
  (5.9651%): +0.6106pp.
- Checkpoint: final step 85; SHA256 **unknown**.

## Interpretation and conclusion

Lowering TinyGSM from 2 to 1 reduced Python Math (36 vs 60) and the overall score by 3.67pp relative to 8:4:2:1.

## Limitations

The archive is missing: no hashes, recorded commit or lineage audit, so this result cannot be fully reproduced or
audited. It is a single era-A run; the same-configuration spread is roughly 0.4–0.9pp. The selection used the
validation suite.

## Review status

- Reviewer and date: none. **Awaiting independent scientific review.** Treat this as weak evidence because the archive
  is missing.
