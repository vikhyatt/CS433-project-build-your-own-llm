# Report outline (4 pages + references; team draft)

Marks: **[TEAM WRITES]** = prose the team must write; **[MATERIAL]** = numbers, figures or text ready in this folder.
All numbers must be copied from the linked files and never retyped from memory. Status of every experiment:
**awaiting independent scientific review**. Before submission, confirm the final submission choice and
attributions with all three contributors.

## 1. Introduction (~0.4 page) [TEAM WRITES]
- Task: a d12 model from scratch under B = 3e18 FLOPs, scored on Math and Code (handout §1–2).
- Contribution summary. One line per contributor:
  - **amoussi:** PT10-F1 pretraining mixture, PT15-F1 SFT start, PT16-D.
  - **vagrawal:** data pipeline studies, coverage-first control SFT, earlier native RL and its collapse diagnosis.
  - **achkrou:** SFT mixture study, calculator study, native RL dose study, RL on PT16-D, report material and
    reproducibility.
- Headline (from [`results_tables.md`](results_tables.md)): the candidate m20r scores 39.13% on validation, with
  SE 1.75 ([`data/noise.json`](data/noise.json)), at 81.09% of B ([`compute.md`](compute.md)).

## 2. Setup (~0.5 page)
- Model, tokenizer, optimizer and the evaluation protocol. [MATERIAL] [`methodology.md`](methodology.md) §0.
- Data: catalog sources, the standard pipeline and decontamination. [MATERIAL] [`analysis.md`](analysis.md) §6,
  [`data_card_draft.json`](data_card_draft.json).
- The compute ledger and budget table. [MATERIAL] [`compute.md`](compute.md).

## 3. Method: the lineage and how we chose it (~1.2 pages)
- Pretraining: PT10-F1 mixture and filter. **[TEAM WRITES: amoussi]**, using
  `experiments/studies/f1_worked_calculations_20261210.md`.
- SFT: the coverage-first control, plus the mixture study as a negative result. [MATERIAL] `methodology.md` §1;
  **[TEAM WRITES: vagrawal]** for the coverage-first design.
- Calculator study: diagnosis → mask → no unlock. [MATERIAL] `methodology.md` §2, `analysis.md` §5.
- Native RL dose study and selection rule. [MATERIAL] `methodology.md` §3.
- Decision procedure and use of validation. [MATERIAL] `methodology.md` §5.
- Figure 1: [`figures/fig1_lineage_final.pdf`](figures/fig1_lineage_final.pdf).

## 4. Results and analysis (~1.3 pages)
- Table: lineage scores with all four subset counts and budget. [MATERIAL] `results_tables.md`, `compute.md`.
- Noise: SE, paired bootstrap, replicates. [MATERIAL] `analysis.md` §1.
- Per-subset errors: Arithmetic digit errors, 0 calculator calls, MBPP. [MATERIAL] `analysis.md` §2,
  `figures/fig2_subsets`, `figures/fig5_calculator`.
- RL dose response and collapse; MBPP shortcut. [MATERIAL] `analysis.md` §3–4, `figures/fig3_rl_dose`,
  `figures/fig6_rl_reward`.
- Mixture study. [MATERIAL] `figures/fig4_mixture`.
- Longer pretraining gives no gain (PT16-D). [MATERIAL] `analysis.md` §5.
- **[TEAM WRITES]** the interpretation paragraph tying these together.

## 5. Reproducibility (~0.2 page)
- `runs/experiment.sh`, `scripts/verify_runner.py`, the tiny test and the full-scale rerun. [MATERIAL]
  [`reproducibility.md`](reproducibility.md).

## 6. Limitations and conclusion (~0.4 page)
- [MATERIAL] [`limitations.md`](limitations.md). **[TEAM WRITES]** the conclusion and future work.

## References
- [MATERIAL] [`related_work.md`](related_work.md). Check every citation.

## Team to-dos before 17 December
- Independent scientific review of the candidate and the key comparisons, recorded in each `review.md`.
- Agree on the final submission (m20r is our candidate; amoussi's and vagrawal's results may change it). Then merge
  the needed branches into the submission branch, rebuild on a fresh base directory, tag and package. The
  campaign-8 rerun reproduced m20r within noise, but its package carries the pre-correction data card: repackage
  with the corrected card.
- Fill the remaining data-card fields (`data_card_draft.json`: team names and final notes).
- Write the prose sections marked above and fit everything into 4 pages.
