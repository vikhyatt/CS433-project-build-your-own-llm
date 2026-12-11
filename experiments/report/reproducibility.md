# Reproducibility (rubric E; campaign 8, achkrou)

Status: **awaiting independent scientific review**. Quick start: [`../../REPRODUCE.md`](../../REPRODUCE.md).

## Runner

- **`runs/experiment.sh`** is amoussi's F1 runner, brought over unchanged from `pretraining/pt08-depth-anneal`
  (`bbe5e31`/`60a5256`, commit `9f4541d` here). achkrou extended it with:
  - the native RL stage (2e7 math tokens, 0 code);
  - the official evaluation;
  - `make_submission` + `evaluate --submission`;
  - `DRY_RUN=1`, which prints the commands;
  - `REPRO_SCALE=tiny`, an opt-in small-scale test.

  With no environment variables set, it runs the exact full recipe.
- **`scripts/verify_runner.py`** passes 40/40 checks. It dry-runs the runner and compares every command with:
  - the executed lineage recipes (`experiments/report/lineage/`, `experiments/records/20261210-achkrou-c4-rl-m20r-a01/`);
  - the checkpoint `user_config`s: default-off team extras are allowed explicitly (`fp8`, `anneal_*`,
    `tool_start_weight=1.0`);
  - the RL token budget against the ledger;
  - the official evaluation arguments.

  It also checks the ledger chain (< 3e18), the data fingerprints against the committed manifests and the candidate
  SHA256/step. Executed code may differ from this branch only in `DOCUMENTED_CODE_DIFFS`, and the protected files
  must be identical.
- **Other checks:**
  - `bash -n runs/experiment.sh`: OK.
  - `python -m scripts.check_flops --depth=12 --max-seq-len=1024 --window-pattern=L`: OK (train 7.9242e11, prefill
    2.6414e11, decode 2.3911e8; 0.00% error).

## Original stage times (1× L40S, from the recorder `run.json` files)

| Stage | Seconds | Source |
|---|---:|---|
| PT data preparation | 8383 | `lineage/20261209-pretraining-pt10-f1-a01/run.json` |
| Tokenizer | 68 | same |
| Pretraining, 5176 steps | 18104 | same |
| SFT, 768 steps | 2703 | `lineage/20261210-pretraining-pt15-f1-a01/run.json` |
| SFT evaluation | 39 | same |
| RL, 2e7 math tokens | 1529 | `experiments/records/20261210-achkrou-c4-rl-m20r-a01/run.json` |
| RL evaluation | 44 | same |

SFT and RL data preparation ran in earlier attempts; their times were not recorded with these runs.

## Kuma reproduction jobs (campaign 8; authorized cap 5 GPU jobs)

`runs/kuma/reproduce.sbatch`:
- clones the commit passed at submission into a fresh directory and checks the clone is clean;
- links the pinned environment and uses a fresh `NANOCHAT_BASE_DIR`;
- runs the runner with W&B online;
- saves `run_info.txt`, `SHA256SUMS`, `MANIFESTS.sha256`, the results, the submission JSONs and the checkpoint
  metadata under `/scratch/achkrou/cs433-llm/repro/<attempt>/`.

| # | Attempt | Job | Scale | Outcome |
|---|---|---:|---|---|
| 1 | `20261211-achkrou-c8-tiny-a01` | 5273306 | tiny | FAILED after 3 s: the clean-tree check found files I had written into the live checkout after submission. Fix: the job now clones the commit pinned at submission (`c7acd90`). No attempt directory was created. |
| 2 | `20261211-achkrou-c8-tiny-a02` | 5273330 | tiny | FAILED after 4 min 16 s at `tok_train`: the fixed tokenizer refuses a FineWeb source that is not exactly 4 shards. Fix (`eb6e8de`): tiny mode passes `--smoke-test --max-chars=50000000`, as `runs/smoke_cpu.sh` does; full mode is unchanged. Evidence in the attempt directory. |
| 3 | `20261211-achkrou-c8-tiny-a03` | 5273431 | tiny | FAILED after 10 min 18 s at RL start: `chat_rl --model-step=10` found no SFT step 10. The data, tokenizer, pretraining and SFT stages passed. With SFT batch = device batch (one micro-step per update), `chat_sft`'s prefetch sets `last_step` one update early, so SFT saved step 9. The full recipe has 16 micro-steps per update and saves step 768, as in the lineage. Fix (`1b6c675`): tiny SFT batch 64 = 2 × device batch; full mode unchanged. |
| 4 | `20261211-achkrou-c8-tiny-a04` | 5273506 | tiny | **COMPLETED** in 11 min 01 s, exit 0, on commit `1b6c675`. Every stage ran: data (4 pretraining + 6 SFT sources + RL problems), tokenizer (smoke-test mode), pretraining d4 20 steps, SFT 10 steps (saved step 10), RL 1e5 math tokens (step 3), official evaluation, `make_submission`, `evaluate --submission`. Both packaging steps printed `status: OK, within budget` (C_total 1.243e14). No data, runner or ledger warning; the only WARNING lines are the Flash-Attention-3 fallback notices. Score 0.00, as expected for a 4-layer model trained for seconds. |

All three failures were configuration errors in the tiny mode on my side, not infrastructure failures. None of them touched the full recipe.

## Full-scale rerun

Pending.
