# 20261210-achkrou-c2-t085s095-a01 — tiny085-smol095 (C2-1: SmolTalk share in the 57–58.5% band, more MetaMath share)

Status: **awaiting independent scientific review**. Execution: **executed**.

## Experiment identity

- ID `20261210-achkrou-c2-t085s095-a01`; owner `achkrou`; track SFT; campaign 2, GPU run 1 of the 12 authorized.
- Recipe [`configs/experiments/achkrou-mixture-tiny085-smol095-v1.json`](../../../configs/experiments/achkrou-mixture-tiny085-smol095-v1.json).
- Source commit `18adcfe973924079a30d3883a29a159517b443fa` (branch `sft/mixture-optimization-achkrou`).
- Slurm job 5260822, `cs-433/l40s/academic`, 1×L40S, host kl003, elapsed 00:58:38, state COMPLETED 0:0.
- Recorder start/finish (UTC): 2026-12-10T09:00:38 / 2026-12-10T09:48:31.
- Archive `/scratch/achkrou/cs433-llm/archives/20261210-achkrou-c2-t085s095-a01`; artifact-index SHA256 `a370769232a352501cc936594a9a43f0e6685ff144d0334d379426f3105f2f23`; storage policy scratch (not a durable backup).
- W&B run id `bdn1y8e2` (local telemetry under the SFT log; credentials not recorded).

## Hypothesis

C2-1: keeping the SmolTalk occupied share inside the 57–58.5% band where no arm has lost much, while slightly raising MetaMath's share (amoussi found MetaMathQA important), is neutral-to-positive. Predeclared: run as two order variants; a mean >= 32.15 supports C2-1, a mean < 30.6 contradicts it.

## Changes from the selected control

- Control: `20261203-vagrawal-coverage768-01-sft-a01` (32.154762%).
- SFT mixture only: `tinygsm_full` 1 → 0.85 and `smoltalk_full` 1 → 0.95; the other weights are unchanged (`gsm8k_full:2,mbpp_full:2,metamathqa_full:1,magicoder_full:1`).
- Realized occupied-position shares (Stage A proof from `20261210-achkrou-mixture-screen-04-a02`): GSM8K 0.470%, MBPP 0.026%, TinyGSM 26.221%, MetaMath 9.925%, Magicoder 4.830%, SmolTalk 58.527%. Supervised-token shares: 0.37/0.02/25.05/9.49/3.27/61.80%.
- Parent checkpoint, optimizer loading, architecture, LRs and schedule, batch, context, 768 steps and official evaluation are unchanged. The whole native training order is reshuffled, since TaskMixture uses seed 42 over the changed pool.

## Reproducibility

- SFT flags: `source=base`, `model-tag=20261201-vagrawal-webmathcode-01-data-a02`, `model-step=5176`, `load-optimizer=1`, mixture as above, `num-iterations=768`, `init-lr-frac=0.8`; all other flags identical to the control template.
- Evaluation: `--suite=data/val --families=math,code --max-problems=-1 --batch-size=256 --data-flops=0`, on all 638 problems.
- Input proof `audit/screen/tiny085-smol095.json`, sha256 `2dd70057f298a968b3bbd1db2e6e8724b2af6e6dcc500e6a8caea00484f655a8`.
- Compute: C_pretrain 2.100e18 (5176 steps), C_SFT 3.116e17 (768 steps), cumulative 2.4116e18 FLOPs (80.39% of 3e18); C_data 0.

## Validation

- Stages: `budget`, `budget-detail`, `flops`, `packing-admission`, `sft`, `evaluate`, `execution-audit`. All passed.
- `packing-admission` passed: the pinned proof was re-checked, and the 8-step native prefix replay reproduced its digest.
- Execution audit passed. Unique rows / presentations / max presentations per row:

  | Source | Unique rows | Presentations | Max per row |
  |---|---:|---:|---:|
  | GSM8K | 6623 | 10459 | 2 |
  | MBPP | 414 | 659 | 2 |
  | TinyGSM | 426958 | 426958 | 1 |
  | MetaMath | 172787 | 172787 | 1 |
  | Magicoder | 27949 | 27949 | 1 |
  | SmolTalk | 323387 | 323387 | 1 |

  First repeats: GSM8K at step 12, MBPP at step 22.
- Archive integrity: `scripts.experiments verify` checked 140 files on 2026-12-10. This covers integrity only.

## Results

| Subset | Correct | Accuracy | Control |
|---|---:|---:|---:|
| Arithmetic | 24/200 | 12.00% | 28 |
| GSM8K Easy | 41/147 | 27.89% | 49 |
| Python Math | 138/200 | 69.00% | 134 |
| MBPP Easy | 6/91 | 6.59% | 13 |

- **Official final score 28.8711%**. Families: math 19.95%, code 37.80%.
- Change vs the control (32.1548%): **−3.2836pp**. Change vs the best observed (33.754971%): −4.8839pp.
- Selected checkpoint: the preselected final SFT step 768, model SHA256 `be5dd206ec07079f0aacf5833fd30ff46c0f8c3693d4ec03842eca2a79c7d8b3`.
- Mean inference tokens per problem: 167.2 (max 802; 0 over allowance).

## Interpretation and conclusion

Observation: 28.87%, below the predeclared contradiction bound (30.6) on a single run, and below all three control-mixture runs (32.15/32.17/30.64). Python Math rose (138 vs 134); MBPP (6/91), GSM8K (41 vs 49) and Arithmetic (24 vs 28) fell.

Interpretation (unreviewed): C2-1 is contradicted on the evidence available. This is the third arm of the "less TinyGSM, slightly less SmolTalk" family; the earlier two scored 31.54 and 30.53. All six mixture down-weightings tried so far score below the control-mixture mean of 31.66. The planned second order variant (`tiny085-smol0949`) was not run. One more run could not raise the two-run mean above 30.6 without scoring at least 32.33 (reaching the 32.15 support bound would need 35.44), more than any non-control arm in the search, so its information value was judged low.

## Limitations

This is a single training run, evaluated once on 638 problems (binomial SE ≈1.7pp). Order noise alone spans ≈1.5pp in control-mixture runs (SD≈0.88pp), and amoussi saw 2.8pp between identical runs on another base. Candidates were chosen adaptively from earlier validation scores, which introduces selection bias. Observations come from the recorded JSON and logs; interpretations are the author's own and unreviewed.

## Review status

- Reviewer and date: none. **Awaiting independent scientific review.**
