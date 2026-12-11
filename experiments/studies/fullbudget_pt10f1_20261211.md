# Campaign 7 (achkrou): full-budget PT10-F1 → control SFT → math RL 2e7

Status: awaiting independent scientific review. Branch `pt/pt10f1-fullbudget-achkrou` (local, from pushed
`rl/pt10f1-achkrou` `3f9a2a5`). Authorization: up to 8 GPU jobs (campaign-7 brief, 2026-12-11).

## 1. Repository and team survey (2026-12-11, before any compute)

`git fetch --all --prune`; branches changed since 2026-12-05 and the team's jobs (`squeue`/`sacct`):

- **`origin/pretraining/pt08-depth-anneal` (amoussi, `9b1eaec`, 2026-12-10)** — PT08–PT18. Directly relevant:
  - **PT16-D `20261210-pretraining-pt16-d-a01` (Slurm 5259861, COMPLETED, 9 h 34 min):** F1 data at d12 for
    **6480** steps (×1.252 tokens), CodeParrot kept at F1's absolute token count (~3 passes, as in F1), the freed share
    to FineWeb/finemath_rest/finemath_calc in F1's 14:16:16 ratio; then the unchanged control SFT768 (optimizer loaded)
    and the official evaluation in the same attempt: **39/61/140/11, 35.7711%**, ledger 2.9407e18 (**98.02% of B**).
    This is the full-budget PT10-F1 run this campaign was going to launch (recipe diff from F1: `--num-iterations`
    5176 → 6480 and the code-capped mixture that avoids repeating CodeParrot more than F1 did).
  - PT15-P1 (old data, d12, 6480 steps, 98% of B): 32.91%; PT16-C (F1 data, d14, 97.94%): 36.80%; PT16-A/F
    (finemath_calc dose, word-problem upweighting): 35.57 / 33.15%. amoussi's summary: "Extra budget (bigger model C,
    longer training D) bought nothing measurable"; pattern GSM8K up (60–62 vs 48/52), Arithmetic down (39–44 vs 49/56).
  - PT17 (calculator reachability under RL sampling, diagnostic) and PT18-PACK (keep document tails in packing,
    job 5268631 **RUNNING** at survey time; a packing change, not a duration run).
- **`origin/experiments/budget95-allocation-20261209` (vagrawal, `9429522`)** and `records/budget95-*`: five
  95%-of-B allocation candidates on the older 40/20/10 base (no F1): best 35.59% (balanced 80/15); PT-heavy 84.6%
  PT 34.76%. vagrawal has two held contract jobs (5229947/5229952, pending, not to be released).
- `origin/pretraining/pt-experiments` (amoussi PT01–PT06, 2026-12-09), achkrou's own branches (campaigns 1–5); no other
  team branch since 2026-12-05 changes pretraining for F1 or runs RL on a longer base.

**Decision (brief section 2.4):** a teammate already ran the full-budget PT10-F1 equivalent and it is finished and
verifiable, so it is **not duplicated** (no pretraining GPU jobs). PT16-D's control SFT768 is the parent of the
section-6 RL step (the brief's section 6.1 SFT already exists for this base, with the exact control flags).
Verification: PT16-D SFT stage args equal amoussi's PT15-F1 control SFT except the parent tag/step; evaluation args
identical; log shows the optimizer loaded from `optim_006480_rank0.pt`; ledger `base_train` 6480 (uid `417e5188…`) +
`sft` 768; SFT fingerprints equal ours; tokenizer tree `a0ad5a34…` equals the fixed one.

## 2. Calculator-in-pretraining rule check (no compute)

- Handout §7 Rule 2: "Pretraining datasets are for pretraining and the tokenizer only, post-training datasets for SFT
  only, and the RL problems are fixed."
- Handout §5.3.1: the catalog "has two disjoint parts: pretraining datasets, large text corpora read as documents
  (pretraining and tokenizer), and post-training datasets, problems with solutions and chat read as conversations (SFT)."
- README §8.2: "Pretraining datasets are only for pretraining (and the tokenizer), post-training datasets only for SFT".
  README §12 ("Teach the format early. Mixing instruction-formatted data into pretraining, tool use (the calculator)…")
  is an idea list; the handout is binding.
- `scripts/prepare_data.py` (fixed): `catalog = SOURCES if kind == "pretrain" else _sft_registry()` and asserts
  `spec.get("registry") in catalog` — a `pretrain` source can only be one of fineweb/finemath/codeparrot.

**Answer:** (1) No — GSM8K tool-call conversations are post-training data, SFT only. (2) No — the fixed pipeline
refuses a post-training registry in the pretrain section. The calculator cannot be taught in pretraining within the
rules; no calculator-in-pretraining arm.

## 3. Design

- **Main RL (GPU job 1):** `configs/experiments/20261211-achkrou-c7-rl-pt16d.json`, spec
  `configs/studies/20261211-achkrou-c7-rl-pt16d-v1.json`: frozen campaign-4 m20 arguments
  (`--math-tokens=20000000 --code-tokens=0 --save-every=100`) from PT16-D SFT step 768 (SHA256 `e0fa8edc…57257`,
  meta `1e4b68a6…87763`). Planned C_total 2.96156e18 (**98.72% of B**, < 3.0e18). Admission dry run passed.
  `scripts/rl_campaign.py` gains the optional `--spec` (default: the campaign-4 spec, behaviour unchanged).
- **Backups:** `~/cs433-llm/backups/20261210-pretraining-pt16-d-a01/` (base model+meta step 6480, SFT model+meta step
  768, tokenizer, recipe/run/metrics; 13/13 SHA256 OK; optimizer states only in the scratch import, home quota).
- **Section 7 (after the RL result, rationale written before submitting):** replicate if the result beats 39.06 by
  < 1.5 points; otherwise per the brief. No math RL above 2e7, no code RL, no new pretraining mixture.

## Results

(Filled in after each run.)
