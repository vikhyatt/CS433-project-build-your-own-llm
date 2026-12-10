# F1: worked-calculation FineMath pages upweighted in pretraining

Status: **personal exploration, not yet reviewed by a teammate. Not submitted.** Owner: amoussi (pretraining track).
Date: 2026-12-10. Branch: `pretraining/pt08-depth-anneal`.

## Result

| Run | Arithmetic (n=200) | GSM8K easy (n=147) | Python math (n=200) | MBPP easy (n=91) | **Final** | Budget |
| --- | --- | --- | --- | --- | --- | --- |
| Vikhyat working reference (coverage768) | 28 | 49 | 134 | 13 | 32.15 | 80.39% |
| PT08-R0 (more math+code, same as Vikhyat's 33.75 recipe) | 37 | 53 | 135 | 14 | 34.36 | 80.39% |
| PT09-S4 (identical R0 recipe, second run) | 30 | 47 | 141 | 8 | 31.57 | 80.39% |
| **PT15-F1** | 49 | 48 | 145 | 14 | **36.26** | 80.39% |
| **PT15-F1r** (second SFT run, same F1 base) | 56 | 52 | 142 | 11 | **36.62** | 80.39% |

F1 mean 36.44 vs R0-recipe mean 32.97 (+3.5, above the ~3-point run-to-run noise). Paired tests vs R0: F1 +1.90
(95% CI [-1.57, +5.41]), F1r +2.26 (CI [-1.04, +5.66]); arithmetic F1r 56 vs 37, McNemar p = 0.001. The CIs ignore
training noise.

Arithmetic by type (official outputs, R0 -> F1 run 1): 2-digit plus 9 -> 11/39, 2-digit minus 7 -> 10/23, 2-digit
times 12 -> 14/43, subtraction with a negative result 0 -> 4/24, 3-digit plus 0 -> 4/35, 3-digit minus 0 -> 2/23,
parenthesized expressions 9 -> 4/13. Of the 151 wrong arithmetic answers of F1, 25 are within 10 of the answer and 52
within 20%.

## What changed compared with Vikhyat's baseline

Only the pretraining data mixture. Model (d12), steps, optimizers, learning rates, schedule, tokenizer, SFT and evaluation
are unchanged.

| Pretraining source (share of ~2.71B packed tokens) | Vikhyat reference | R0 (Vikhyat's more math+code) | **F1** |
| --- | --- | --- | --- |
| FineWeb (4 shards) | 57.1% | 20.0% | 20.0% |
| FineMath-4+ | 28.6% | 45.7% | 45.7%, split below |
| - pages with >= 2 worked calculations (`finemath_calc`, all 64 shards) | (natural share, ~19% of FineMath text) | (natural share) | 22.9% |
| - all other FineMath pages (`finemath_rest`, first 32 shards) | | | 22.9% |
| CodeParrot (10 shards) | 14.3% | 34.3% | 34.3% |

Selection rule (`scripts/pt10_math_filter.py`): a FineMath page is a worked-calculation page if it contains at least two
explicit numeric calculations with their result (e.g. `12 x 4 = 48`, `3/4 * 20 = 15`, `$45 - $12.50 = $32.50`).
On a 1,000-page sample this keeps ~15% of pages / ~19% of text. Select-only: documents are never modified; rule-based, so
`data_flops = 0`. The two sources are exact complements, so no page appears in both. `--repeat-sources=codeparrot,finemath_calc`
allows a partial second pass of the calculation pages if their first pass runs out (estimated not needed: ~0.62B positions
needed vs ~0.85B available; the actual epochs are in the base checkpoint's ledger and `logs/pretrain.log`).

Motivation: R0 failure audit (0/68 3-digit additions and subtractions, 0/24 negative results; 29% of the calculations
written inside GSM8K answers are wrong) and Lee et al. 2023, *Teaching Arithmetic to Small Transformers* (step-by-step
worked examples teach small transformers arithmetic far better than bare answers).

## Lineage and identities

| Stage | Attempt | Recipe | Key identities |
| --- | --- | --- | --- |
| Pretraining (70.00% of B) | `20261209-pretraining-pt10-f1-a01` | `configs/experiments/20261209-pretraining-pt10-f1.json` (commit 60a5256) | base step 5176: model tree hash `0b662a95...`, meta `00c71803...`, optimizer `196b8445...`; tokenizer `a0ad5a34...` (identical to Vikhyat's and R0's) |
| SFT + evaluation (10.39% of B) | `20261210-pretraining-pt15-f1-a01` | `configs/experiments/20261210-pretraining-pt15-f1.json` (commit cc505ed) | imports the base above by tree hash; SFT data `data/sft` from R0 (`9ff7c530...`) |
| Second SFT run | `20261210-pretraining-pt15-f1r-a01` | same recipe | separate run, not a retry |

Selected checkpoint: final SFT step 768 (preselected, never chosen on validation). Kuma artifacts:
`/scratch/amoussi/cs433-llm/attempts/<attempt>/` (logs, metrics, checkpoints). Scratch is not backed up and files older
than 30 days are deleted.

## How to reproduce

**A. From scratch (what graders may run):** `runs/experiment.sh` runs, in order and with the exact arguments of the two
recipes: pretraining data (`configs/data/20261209-pt10-f1.json`), the fixed tokenizer, SFT data
(`configs/data/20261203-sft-full-catalog-v1.json`, six full sources), d12 pretraining 5176 steps with
`configs/mixtures/20261209-pt10-f1.json`, SFT 768 steps, official evaluation and `make_submission`.

    NPROC=1 bash runs/experiment.sh        # from the repository root, on a fresh NANOCHAT_BASE_DIR

Not yet executed end to end. Expect about the F1 pretraining time plus ~50 min (1x L40S), and a final score within
~3 points of 36.4 (GPU nondeterminism; the F1 pretraining itself has been run once).

**B. With the recorder, as done for the results above:**

    python -m scripts.experiments run --recipe configs/experiments/20261209-pretraining-pt10-f1.json --id <new id> --output <dir>
    # then update the base hashes in a copy of configs/experiments/20261210-pretraining-pt15-f1.json and run it

**C. Package the existing checkpoint (not done; only when the team decides to submit):** build a `NANOCHAT_BASE_DIR`
that contains the PT15-F1 SFT checkpoint and tokenizer, the SFT data and the PT10-F1 pretraining data, then

    python -m scripts.make_submission --model sft:20261210-pretraining-pt15-f1-a01:768 --runner runs/experiment.sh --out submission/
    python -m scripts.evaluate --submission submission/    # must end with "status: OK, within budget"

and fill in `how_used` / `notes` in `submission/data_card.json`.

## Limitations

- One F1 pretraining run; the two scores are two SFT runs on the same base. Pretraining variability is not measured.
- Validation suite only; the hidden suite may differ.
- The selection rule was designed from the R0 failure audit on validation outputs (only the error *types*, never the
  problems themselves, informed the rule). No validation text is used in training.
- Independent scientific review pending.
