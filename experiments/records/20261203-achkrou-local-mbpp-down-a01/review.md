# 20261203-achkrou-local-mbpp-down-a01 — MBPP down: 8:3:2:1

Status: **awaiting independent scientific review**. Execution: **completed per Slurm log; recorder archive no longer exists**.

## Experiment identity

- ID `20261203-achkrou-local-mbpp-down-a01`; owner `achkrou`; track SFT.
- Recipe `sft/local-experiments:configs/experiments/achkrou-local-mbpp-down-v1.json` (added in commit `a512304`, "Add local SFT configuration experiments").
  The recorded source commit is **unknown**, because `run.json` was in the deleted archive.
- Slurm job 5189112, `cs-433/l40s/academic`, 1×L40S, elapsed 00:08:31, state COMPLETED 0:0. Log
  `/home/achkrou/cs433-llm/slurm-logs/sft-local-5189112.out`.
- Archive: originally `/home/achkrou/cs433-llm/archives/20261203-achkrou-local-mbpp-down-a01` (named in the log's "Wrote …/metrics/final.json" line).
  **It is no longer present.** The saved copy of `final.json` is time-stamped 2026-12-03 21:33 (tinygsm-down) or
  21:54 (mbpp-down), which suggests the archive was removed after that point. Neither the deletion nor its reason
  is recorded. The 120-step attempts were failing on the home disk quota at the same time, so freeing quota is the
  likely reason, but this is inferred. No compact record was exported, so this directory holds only this review.
- Surviving evidence: `/home/achkrou/cs433-llm/saved-results/mbpp-down-final.json`
  (official evaluator output, model `sft:20261203-achkrou-local-mbpp-down-a01`, suite `data/val`), SHA256 `e5f950e66f5ed26c67002323c2dbfa40c9b22ac1f92f7ed08469097775b8f5ea`.

## Hypothesis

Test reduced MBPP sampling weight (from the recipe).

## Changes from the selected control

- Control: era-A math-focused `gsm8k:8,mbpp:4,tinygsm:2,smoltalk:1` (`20261202-achkrou-sft-math-a01`, 10.2501%), and the
  baseline-04 SFT `20261130-vagrawal-baseline-04-baseline-a01` (5.9651%).
- Mixture → `gsm8k:8,mbpp:3,tinygsm:2,smoltalk:1`; all other flags as the era-A recipes: parent baseline-04 step 2520 with optimizer loaded, 85 steps,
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
| Arithmetic | 7/200 | 3.50% |
| GSM8K Easy | 8/147 | 5.44% |
| Python Math | 47/200 | 23.50% |
| MBPP Easy | 0/91 | 0.00% |

- **Official final score 8.1105%**; families math 4.47%, code 11.75%.
- Change vs math-focused 8:4:2:1 (10.2501%): -2.1396pp. Change vs baseline-04 SFT
  (5.9651%): +2.1454pp.
- Checkpoint: final step 85; SHA256 **unknown**.

## Interpretation and conclusion

Lowering MBPP from 4 to 3 at TinyGSM 2 scored 2.14pp below 8:4:2:1. MBPP fell to 0/91. Raising TinyGSM back to 3 (8:3:3:1) gave the best era-A score.

## Limitations

The archive is missing: no hashes, recorded commit or lineage audit, so this result cannot be fully reproduced or
audited. It is a single era-A run; the same-configuration spread is roughly 0.4–0.9pp. The selection used the
validation suite.

## Review status

- Reviewer and date: none. **Awaiting independent scientific review.** Treat this as weak evidence because the archive
  is missing.
