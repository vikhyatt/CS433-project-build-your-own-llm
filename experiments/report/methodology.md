# Methodology (report material, rubric B)

Owner of this file: achkrou. Status of every experiment: **awaiting independent scientific review**.
Numbers come from the files linked next to them; see [`results_tables.md`](results_tables.md) and
[`data/noise.json`](data/noise.json). Credit: **amoussi** did the PT10-F1 pretraining, the PT15-F1 SFT start and
PT16-D. **vagrawal** did the coverage-first control SFT and the earlier native RL runs. **achkrou** did the SFT
mixture study, the calculator study, the RL campaign on PT10-F1 and the RL check on PT16-D.

## 0. Common protocol (all studies)

- **Model.** d12 nanochat GPT: 12 layers, 768 wide, 6 heads, vocabulary 32768, context 1024. Muon + AdamW. Random
  initialization. The tokenizer is the fixed one (default `tok_train` on four FineWeb shards).
  Source: `experiments/report/lineage/20261209-pretraining-pt10-f1-a01/meta_005176.json` (`model_config`).
- **Budget accounting.** FLOPs come from the checkpoint ledger written by the unchanged training scripts. B = 3e18.
  Tables: [`compute.md`](compute.md).
- **Evaluation.** The official evaluator only: `scripts/evaluate.py` with the default solver, all 638 validation
  problems, math+code, batch size 256, one GPU, per-problem outputs saved. The final score is the mean of the two
  family scores; each family score is the mean of its two subset accuracies.
- **Records.** Every attempt has a unique ID, a frozen recipe, a recorder `run.json`, a sealed archive with SHA256s
  and an exported record in `experiments/records/<id>/`. Failed attempts are kept: 16 of the 44 achkrou records have no score
  (see [`results_tables.md`](results_tables.md)).
- **Gates before every policy update:**
  - a fresh provided smoke run on the executable commit;
  - a CPU replay of the native SFT packing (unique-row coverage and the per-source presentation limits from
    `AGENTS.md`);
  - checks of data fingerprints against the parent ledgers.

  Training never started after a failed gate. Example: the 8:3:3:1 mixture was stopped at its packing proof because
  of pool exhaustion (`experiments/records/20261209-achkrou-six-source-8331-768-a01/review.md`).

## 1. SFT mixture study (campaigns 1–2, achkrou)

- **Question.** Within the fixed SFT budget (768 updates × 512 rows × 1024 tokens, ~10.39% of B), does
  reweighting the six catalog SFT sources beat vagrawal's coverage-first control mixture?
  The control weights are `gsm8k:2, mbpp:2, tinygsm:1, metamathqa:1, magicoder:1, smoltalk:1`.
- **Fixed.** The 40/20/10 pretraining parent at step 5176 (vagrawal), its optimizer state, `init_lr_frac=0.8`,
  the schedule and the official evaluation.
- **Changed.** Source weights only, as epoch multipliers on uncapped catalog pools. Every arm's occupied-position
  shares come from a native packing replay; a weight is not a share.
- **Hypotheses, one per arm:**
  - H1: TinyGSM share is excessive (`tiny070`).
  - H3: moving TinyGSM share into the curated sources, with chat share held fixed (`tiny070-smol080`).
  - H4: MetaMath is harmful (`meta050`).
  - Plus less chat (`smoltalk09`), two combined reductions (`tiny080-smol090`, `tiny085-smol095`), and two **order
    replicates** of the control (`order0999`, `ordertiny`). An order replicate changes one weight by 0.001, so it
    shuffles the packing order while keeping shares within 0.03 pp.
- **Pre-screens.** CPU packing screens of the candidate weight vectors (`scripts/sft_mixture_screen.py`;
  records `20261210-achkrou-mixture-screen-0{1..5}`) choose arms that pass capacity and coverage before any GPU use.
- **Earlier work.** The campaign-0 SFT runs (2026-12-02/03; 85-step SFT on an older, smaller pretraining base,
  total 1.06e18 FLOPs) are listed separately: same 638-problem evaluation, but a different base and SFT length, so
  they are not comparable with campaigns 1–7.

## 2. Calculator study (campaigns 3 and 5, achkrou)

- **Observation (campaign 3, CPU only).** The model gets ~25% on Arithmetic and never calls the calculator there:
  0/200 calls in every official output we have. The tool is available on every subset.
  - At the position after `" = "`, SFT supervises written digits far more often (MetaMathQA + SmolTalk ≈ 1.5M
    times per pass) than GSM8K calculator calls (≈ 22.5k).
  - Source: [`../analysis/20261210-arith-tool-diagnostics/report.md`](../analysis/20261210-arith-tool-diagnostics/report.md).
- **Intervention (campaign 5).** In SFT, mask the loss on inline arithmetic results in MetaMathQA and SmolTalk rows,
  and weight GSM8K calculator tokens 4×.
  - Training text, packing and fingerprints are unchanged; only the per-token loss mask differs.
  - Rule check: [`../studies/calcmask_20261210.md`](../studies/calcmask_20261210.md).
  - The features live in the **ablation-only** entry point `scripts/chat_sft_ablation.py`. It reduces
    byte-for-byte to the control `scripts/chat_sft.py` when they are off (`tests/test_chat_sft_ablation.py`).
- **Preregistered fallback.** If the calculator is not unlocked, run a repetition arm (`rep48`: GSM8K ×4,
  MBPP ×8), then RL on the better SFT.
- **Ruled out.** Adding calculator traces to pretraining needs new training text (handout §7 rule 3) or benchmark
  data (rule 2), so it was not done (campaign 7 survey, `experiments/people/sft.md`).

## 3. Native RL study (campaign 4 achkrou; campaign 7 check)

- **Fixed implementation.** The unchanged `scripts/chat_rl.py` / `nanochat/rl.py` with the fixed RL problems
  (catalog GSM8K, filtered by the pipeline and `nanochat/rl_exclude.json`) and the fixed rewards, sampling, optimizer
  and LR. The only lever is the math/code sampled-token budget (README §5.5).
- **Start.** amoussi's PT15-F1 SFT768 checkpoint, which is PT10-F1 + control SFT (36.26%). The SFT replicate
  PT15-F1r scored 36.62%. The start is preregistered as the first run, not the better replicate.
- **Doses, one per run:**
  - 1e7 math + 1e7 code (h10x10);
  - 2e7 math (m20, plus the replicate m20r);
  - 3e7 math (m30).

  The design came from vagrawal's earlier finding that 50M-token native RL collapses
  ([`../studies/rl_pt10f1_20261210.md`](../studies/rl_pt10f1_20261210.md)).
- **Selection rule (preregistered).** Only the final budget-exhaustion checkpoint of each run; the full official
  evaluation; differences under ~1.5 points are treated as noise. No intermediate checkpoint is selected.
- **Campaign 7.** The same 2e7 math RL on amoussi's PT16-D full-budget base + control SFT (35.77%) tests whether a
  longer-pretrained start gains more from RL. Total 98.72% of B.

## 4. Longer pretraining check (campaign 7)

amoussi's PT16-D (6480 steps of the F1 mixture, 87.64% of B in pretraining) was already trained. achkrou did not
duplicate it, and ran only the RL arm above
([`../studies/fullbudget_pt10f1_20261211.md`](../studies/fullbudget_pt10f1_20261211.md)).

## 5. Decision procedure and use of the validation set

- Each campaign was planned from the error analysis of the previous one and written down before running:
  hypothesis, control, changed variables, selection rule and a preregistered branch on outcomes.
- **The validation set chose among few candidates.** 28 scored achkrou checkpoints (10 of them from campaign 0, not comparable);
  the final candidate is one of 5 native RL runs. The ~1.75-point standard error per checkpoint
  ([`data/noise.json`](data/noise.json)) means the best observed score is biased upward (winner's curse). The
  hidden suite is drawn from the same pools and the same subsets, but its score will likely be lower. See
  [`limitations.md`](limitations.md).
- **The validation set is never training data.** It is used only for scoring and error analysis. Decontamination is
  covered in [`analysis.md`](analysis.md) §6.
- **The candidate is m20r, not m20.** The two are the same configuration (m20r is the replicate). The m20r
  checkpoint (step 418, SHA256 `ef939a2a…2977d`) was named in the campaign-4 conclusion. The difference
  (+0.14 points) is far below noise.

## 6. Small-scale experiments

- **CPU packing screens and replays** prove capacity and coverage for every SFT arm before any GPU time
  (`scripts/sft_mixture_screen.py`, `scripts/calcmask_campaign.py`).
- **Provided smoke runs** (`runs/kuma/smoke.sbatch`, CPU-scale d4) gate every pipeline change.
- **Read-only diagnostics on saved outputs** guided each next campaign without any GPU use: campaign-3 Phase A,
  error taxonomies (`scripts/report/errors.py`), and tool-call metrics re-computed from raw completions
  (`scripts/capture_eval.py`).
- **Tiny-scale runner test.** `REPRO_SCALE=tiny bash runs/experiment.sh` runs the whole lineage end to end, through
  packaging and `evaluate --submission`, in under an hour ([`reproducibility.md`](reproducibility.md)).
