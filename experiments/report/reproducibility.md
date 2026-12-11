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

| 5 | `20261211-achkrou-c8-full-a01` | 5273567 | full | **COMPLETED** in 8 h 43 min 47 s (sacct elapsed), exit 0, on commit `4cf48ae`, node kl010, 1× L40S. Started 2026-12-11T03:13:11Z, finished 11:56:45Z (`run_info.txt`). |

## Full-scale rerun (`20261211-achkrou-c8-full-a01`)

Fresh `NANOCHAT_BASE_DIR` (`/scratch/achkrou/cs433-llm/repro/20261211-achkrou-c8-full-a01/base`), fresh clone of
`4cf48ae`, `runs/experiment.sh` with no environment switches (`repro_scale=full`). Every ancestor was rebuilt from
raw catalog downloads: pretraining data, tokenizer, pretraining 5176 steps, SFT data, SFT 768 steps, RL data, RL 2e7
math tokens (step 418), official evaluation, `make_submission`, `evaluate --submission`.

Comparison: `python -m scripts.report.compare_rerun --dir <attempt dir>`; full output in
[`data/rerun_20261211-achkrou-c8-full-a01.json`](data/rerun_20261211-achkrou-c8-full-a01.json). All six checks pass.

| Check | Criterion | Result |
|---|---|---|
| Data fingerprints | 11 manifests (fineweb, finemath_calc, finemath_rest, codeparrot; 6 SFT `*_full`; RL gsm8k) equal the lineage manifests: fingerprint and counts, exact | PASS, 11/11 |
| Tokenizer | `tokenizer.pkl`, `token_bytes.pt` SHA256 equal the PT10-F1 originals | PASS |
| Ledger | pretraining and SFT within 1e-6 relative, RL within 1%, total < 3e18 | PASS: base_train 2.100013061124391e18 and sft 3.115939008778076e17, both identical (rel. diff 0); rl 2.1011498e16 vs 2.1012874e16 (rel. diff 6.5e-5); total 2.4326185e18 vs 2.4326198e18; RL final step 418 as in the candidate |
| Score | paired bootstrap (10k, stratified, seed 0) rerun − candidate; 95% CI contains 0 | PASS: 39.45 vs 39.13, Δ +0.32, 95% CI [−3.04, +3.62], P(Δ ≤ 0) = 0.43 |
| No collapse | every subset ≥ candidate − 3 binomial SE | PASS |
| Packaging | `evaluate --submission` prints `status: OK, within budget`; no WARNING except the FA3 fallback | PASS; warnings found: only the 3 Flash-Attention-3 fallback lines |

Per-subset results (official evaluation, all 638 problems, batch 256; counts from the outputs):

| Subset | n | Candidate (correct, %) | Rerun (correct, %) | Rerun gained / lost vs candidate | 3-SE lower bound |
|---|---:|---:|---:|---:|---:|
| Arithmetic | 200 | 50 (25.00) | 50 (25.00) | 21 / 21 | 15.81 |
| GSM8K easy | 147 | 59 (40.14) | 71 (48.30) | 25 / 13 | 28.01 |
| Python Math | 200 | 152 (76.00) | 147 (73.50) | 16 / 21 | 66.94 |
| MBPP easy | 91 | 14 (15.38) | 10 (10.99) | 2 / 6 | 4.04 |
| **Final** | | **39.13** | **39.45** | | |

`evaluate --submission` on the packaged directory printed the same per-subset numbers and FINAL SCORE 39.45, with
C_pretrain 2.100e18 (70.00%), C_SFT 3.116e17 (10.39%), C_RL 2.101e16 (0.70%), C_total 2.433e18 (81.09% of B),
`status: OK, within budget`, C_data 0.

Observations:
- Data and tokenizer are bit-identical to the lineage; pretraining and SFT compute ledgers are identical because token
  counts are deterministic. Weights are not: the rerun's step-418 SHA256 is
  `dc9c0e6b2fe3eaa89ad31d398ad36e4cc4c8b599afedac19b45315ef8ac47a2b`, the candidate's is
  `ef939a2a4c5eb3be225f3293f4da950269c7d720d9c0eb66cb2bea69f1d2977d`. No bitwise GPU replay is claimed.
- The rerun's final score is within noise of the candidate's; 125 of 638 problems flip (64 gained, 61 lost; split per
  subset in the table above). GSM8K easy moved most (+8.2 points), MBPP easy −4.4 points; measured
  against the unpaired SE of a subset difference (about 5.7 and 5.0 points) these are 1.4 and 0.9 SE. A single
  retraining cannot separate training variance from evaluation noise; no effect is claimed.
- `chat_sft` printed an in-training validation of 35.98 at step 768. That is the trainer's 400-problem subset check,
  not the official 638-problem evaluation, and is not comparable with the lineage SFT score (36.26).
- Wall time 8 h 44 min against the lineage's stage sum of about 8 h 34 min (table above, without the SFT/RL data
  preparation, which was not recorded). Training loops: pretraining 286.89 min, SFT 41.53 min (trainer log).
- The package was built with the data card committed at `4cf48ae`, which still credits the control SFT to amoussi
  alone. The card was corrected afterwards (`ac21b60`: vagrawal's recipe, run by amoussi). **The final submission must
  be repackaged with the corrected card** (and the team name filled in).

Evidence:
- attempt directory (scratch, not durable): `/scratch/achkrou/cs433-llm/repro/20261211-achkrou-c8-full-a01/`;
- compact copies in Git: [`data/rerun_c8_full_a01/`](data/rerun_c8_full_a01/) (`run_info.txt`, `SHA256SUMS`,
  `MANIFESTS.sha256`, `submission.json`, `d12_f1_rl.json`, `BACKUP_SHA256SUMS`) and the per-problem outputs
  [`data/outputs/rerun_c8_full_a01.jsonl.gz`](data/outputs/rerun_c8_full_a01.jsonl.gz) (source hash in
  `data/outputs/SOURCES.sha256`);
- home backup: `~/cs433-llm/backups/20261211-achkrou-c8-full-a01/` (read-only): the full submission package
  (`policy/model_000418.pt`, `meta_000418.json`, tokenizer, data card, data manifest, runner, `submission.json`),
  RL `meta_000418.json`, `evidence/`, `logs/experiment.log`; 25 files, SHA256s computed on scratch and verified on the
  home copy (`sha256sum -c`: OK). The packaged policy is byte-identical to the rerun's RL step 418. Intermediate RL
  steps 100–400, the SFT checkpoint/optimizer and the pretraining checkpoint/optimizer stay on scratch only (home
  headroom was 4.32 GiB before the backup).

Note on the comparison script: its first run reported the 4 pretraining fingerprints as "missing in rerun". The
script looked for them under `base/data/pretrain/<name>/`; `prepare_data` writes pretraining sources to
`base/data/<name>/` (the `pretrain/` folder exists only in the committed lineage copies). The four manifests were
compared by hand first (fingerprint and counts equal), then the script's path was fixed; the criterion is unchanged.

Status: **awaiting independent scientific review**.
