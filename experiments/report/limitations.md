# Limitations (report material)

Status of every experiment: **awaiting independent scientific review**. No result here has been verified by a
second collaborator.

## Statistical

- **One validation set, many looks.** 28 achkrou checkpoints were scored on the same 638 problems, plus the
  teammates' runs. The candidate is the best of 5 native RL runs. With SE ≈ 1.75 per checkpoint
  (`data/noise.json`), the best observed validation score is biased upward. Expect the hidden-suite score to be
  lower than 39.13.
- **Few training replicates.**
  - 3 runs for the control SFT mixture (SD 0.88), 2 for PT10-F1 SFT (SD 0.25), 2 for RL 2e7 (SD 0.10, same seed).
  - The starter code has no configurable training seed. The RL replicate differs only by GPU nondeterminism, so it
    underestimates seed variance.
  - No interval for a single-run difference fully includes training noise.
- **Small subsets.** MBPP has 91 problems: one problem is 1.1 subset points and 0.27 final points. Every MBPP
  difference we observed is within noise.
- **The RL gain is borderline.** +2.87 (m20r) and +2.74 (m20) points, with 95% paired-bootstrap CIs touching 0.
  Two runs agree, but they share start and seed.

## Design

- **Confounded comparisons.**
  - PT10-F1 vs the 40/20/10 base changes the mixture, the math filter and the code repetition together (amoussi's
    design).
  - PT16-D vs PT10-F1 changes duration and the schedule horizon together.
  - rep48 changes two source weights at once.

  None of these is a one-factor ablation.
- **The calculator study was negative.** The mask did not produce Arithmetic calls (0/200). We did not test other
  routes within the rules, for example selecting catalog documents that show calculator use. The cause is an
  interpretation: no SFT row demonstrates a tool call on a bare arithmetic prompt.
- **RL dose.** Only 1e7+1e7, 2e7 and 3e7 tokens were tried, from one start. The collapse threshold lies between 2e7
  and 3e7 for this start. It may differ on the hidden suite or from another start; m20r's distance from the
  collapse is not known.
- **Campaign 0** (85-step SFT on an older base) is not comparable with later campaigns and is reported only for
  completeness.

## Evaluation and data

- **Decontamination covers `data/val` only.**
  - Pretraining/SFT decontamination (13/8-gram, pipeline) and our re-check compare against `data/val`.
  - `nanochat/rl_exclude.json` covers the full evaluation pools, but only for RL problems.
  - Overlap between pretraining/SFT text and hidden-suite items that are not in `data/val` cannot be measured by us.
- **The n-gram rule misses paraphrases.** Paraphrased or reformatted contamination (e.g. LLM-generated MetaMathQA
  rewrites of GSM8K) is not detected by exact n-grams. MetaMathQA and TinyGSM are catalog sources and allowed, but
  they may overlap in style and content with the GSM8K-derived evaluation subsets.
- **The MBPP shortcut** (returning the visible expected value) appears only with code RL (10 cases in h10x10).
  Hidden tests would fail these. Our candidate has 0 such cases, but the check is a heuristic: it only matches
  literal returns of the visible value.
- **Tool-call metrics** come from raw completions recaptured with `scripts/capture_eval.py`, a pass-through observer
  of the unchanged official evaluator. For runs without raw completions, calls on math subsets cannot be counted.
  The official math outputs keep only `#### <answer>`.

## Reproducibility

- **GPU nondeterminism.** A from-scratch rerun cannot be bitwise identical. We compare data fingerprints exactly,
  ledgers within rounding and scores within noise ([`reproducibility.md`](reproducibility.md)). The full rerun
  reproduced the candidate within noise (39.45 vs 39.13) with different weights; one rerun cannot separate
  training variance from evaluation noise.
- **Team code differs from this branch.** The candidate's pretraining and SFT stages ran amoussi's team code. Its
  extra features (anneal phases, `--tool-start-weight`) are off in the lineage. `scripts/verify_runner.py` checks
  that the runner's arguments equal the executed ones and that the protected files are identical. The remaining code
  differences are listed in `DOCUMENTED_CODE_DIFFS`.
- **Scratch storage.** Checkpoints and archives are on scratch: no backup, 30-day deletion. Only compact records
  and the rerun's submission package (home backup, SHA256-verified) are in home or Git; the rerun's pretraining and
  SFT checkpoints are on scratch only.

## Process

- Independent scientific review is still pending for all campaigns. Sign-offs are needed before anything is marked
  verified.
- Some early records lack Slurm IDs or commits ("not recorded" in `results_tables.md`). These are local or
  unexported attempts.
