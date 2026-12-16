# Submission repository instructions

Start with `SUBMISSION.md` for the selected model, download checksum and exact
reproduction. `SUBMISSION_CHECKLIST.md` records current checks and remaining work.
The selected model is the full rebuild, RL441,49.766811% at81.190291% of B.
The51.40/50.98% models are development results, not the submitted weights.

## Preserve the submission

- Read README and project handout; the PDF takes precedence. Do not edit their
  scientific rules, protected files or validation data.
- Preserve original catalog text, the fixed tokenizer, random-init ancestry,
  Muon/AdamW, native RL problems/rewards and default greedy evaluation.
- Do not change `runs/experiment.sh`, model/training/data pipeline or the frozen
  lockfile merely to fix documentation or old experimental assertions. Such a
  change requires fresh full smoke tests and a new validated package/lineage.
- The verified runner uses one GPU, even if NPROC requests more. The user accepted
  retaining this limitation. Do not claim multi-GPU compliance or staff approval.
- Do not overwrite historical recipes, source hashes, controls or failed records.
  Their source revisions are intentional; replay them at their recorded commit.
- Current source identity and package checks use `scripts.verify_submission`.
  A different allowed architecture/recipe can correctly fail an older study gate.
- Run tests from the repository root. `tests/README.md` explains current and
  historical checks; never weaken a gate just to obtain a green result.

## Cluster smoke and evidence

Use an immutable clean checkout, unique attempt, recorder and online W&B.
Source `runs/kuma/paths.sh`, use cs-433/l40s/academic with one GPU, and submit with
Slurm. Do no model/data compute on the login node. Keep code/logs in home and
bulk data/checkpoints in scratch; see `experiments/kuma.md`. Never synchronize an
environment while a job uses it. New smoke weights are diagnostics only.
Preserve failures, verify sealed archives and destination hashes, export compact
records and state what actually ran. Do not invent independent scientific review.

## Report and handoff

The report and figure inputs are under `experiments/report/`; the compiled PDF
and Overleaf ZIP are in `output/`. Pull the report GitHub mirror before editing,
merge coauthor changes, preserve numerical evidence and manually sync Overleaf.
Use `experiments/report/README.md` for analysis reproduction. Keep uncertainty,
validation-based selection and unavailable diagnostic traces disclosed.

The full historical experiment protocol and source remain at prepared commit
`fbf07e5` on `submission/cs433-20261217`. This concise submission guide does not
authorize new training experiments or a model promotion.
