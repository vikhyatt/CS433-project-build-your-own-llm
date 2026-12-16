# Submission mechanism confirmation, 15 December

## Revision 2: input-hash recovery and finishing-duration ablation

Jobs5342142–45 failed at the first checkpoint import, before any stage or policy
update. Recipe generation incorrectly put the raw file SHA256 in the recorder's
tree-hash field. Even a single-file tree hash includes its basename, byte count
and raw content SHA256. Input bytes were not shown to have changed. Preserve
the original recipes and all four failed compact records.

The new `-v2.json` recipes change only that representation for the four recovery
arms; use fresh a02 attempts. `scripts.experiments check-inputs` now hashes every
real input before queue admission and as the first recorded smoke stage. Two
regression tests distinguish raw-file and tree hashes; the recorder suite has15
passing tests. Do not replace a correct tree-hash check with a raw digest check.

The user also requested further ablations. Add exactly two children:

| New arm | Saved parent | Question | Endpoint |
|---|---|---|---|
| finish120-short | Original canonical F1 short finishing120 | Does extending the same finishing trajectory past60 help or harm? | Official finishing120 score, then final native20M math/0code RL |
| finish120-general | Original canonical F1 general finishing120 | Is that duration effect specific to the selected data? | Same endpoints |

These reuse existing weights; no further SFT or pretraining is performed. Both
parents share their first60 updates with the corresponding completed controls.
The change includes both further exposure and progress through the original
120-step warmdown. RL restarts are independent and need not share a bitwise
prefix. All native rewards, sampling, optimization and full638 evaluation stay
fixed. The existing120-step plan is the exact conservative ancestry for these
two20M children. This is a mechanistic test with no automatic candidate promotion.
The finite repetition policy was already executed in the original120-step runs.

The bounded revision has six policy jobs plus one fresh shared smoke, around2.8
L40S GPU hours. Its frozen card is
`configs/studies/20261215-submission-confirmation-v2.json`. The new smoke includes
actual input hashes for every recipe, followed by the original pipeline/RL smoke,
FLOP checks and default full-package replay. No further retries without diagnosis.
The prior progress entries below remain chronological evidence.

User authorization: improve the report and submission and run additional ablations.
The original v1 study had four children and no new pretraining; revision2 above adds the two saved finishing120 children. The selected RL438 package
remains unchanged. Results support interpretation rather than retrospective
candidate promotion. Independent scientific review remains required.

## Questions fixed before execution

1. Does the canonical-split short/general finishing contrast persist on the
   saved second SFT realization? The current F1 matched pair gives +5.66 points
   before RL and +1.93 after RL, with the post-RL paired interval spanning zero.
   F1r is a second SFT parent, not a second pretrained model.
2. How does native math RL dose affect the same finishing checkpoints? Existing
   results cover zero and 20M tokens. Two fresh 10M-token restarts fill the gap.
   Their stochastic trajectories need not reproduce the initial prefixes of
   the earlier 20M runs. This is a dose comparison, not a controlled continuation.

| Arm | Exact parent | Change | Fixed selected endpoint |
|---|---|---|---|
| confirm-short | F1r SFT768 | Same short finishing recipe as the F1 matched arm | Finishing60, then final native20M math/0 code RL |
| confirm-general | Same F1r SFT768 | Same matched general finishing recipe | Finishing60, then final native20M math/0 code RL |
| dose10-short | Existing F1 canonical short finishing60 | RL token budget20M to10M | Final native10M math/0 code RL |
| dose10-general | Existing F1 canonical general finishing60 | RL token budget20M to10M | Final native10M math/0 code RL |

Recipes are `configs/experiments/20261215-vagrawal-{confirm,dose10}-{short,general}.json`.
The source study card is `configs/studies/20261215-submission-confirmation-v1.json`.
The dose plan includes the exact selected finishing60 ancestor; the confirmation
plan conservatively admits all120 executed finishing updates even though RL
inherits only60. Expected cumulative budget is about81.19% for20M and80.84% for10M.
Expected exploration is about1.8 L40S GPU hours including the shared smoke.

## Execution and validity gates

- Hash every imported checkpoint and metadata file; retain exact ancestry UIDs
  and source fingerprints. Saved F1r parent model SHA256 is
  `77fdd7fe8770dbed9c361e887113ac244bc4d309fdb92d92d390b1282682def5`.
- Run a fresh instance of the existing submission smoke recipe at the executable
  revision used here. It includes provided smoke, RL smoke, actual architecture
  FLOP checks and original full rebuild-package replay. Children depend on
  successful completion; failed smoke must not release them.
- Reuse the exact canonical-selection rule, 64-token length bins, deterministic
  hash order, all other source files, finite mixture and native packing audit.
  Preparation compares both pools before policy updates. No threshold tuning.
- Finishing uses fresh optimizer, batch64/context1024, LR fraction0.3, 120-step
  schedule and selected60. Native RL parameters remain fixed except token dose.
- Use the existing frozen environment; never synchronize dependencies used by
  another job. Separate committed clones and base directories for all attempts.
- Submit with `cs-433/l40s/academic`, one GPU, online W&B. Verify home headroom,
  scratch capacity and sealed destinations, then export compact records even
  after failure. Never overwrite an attempt or release held contract jobs.

## Analysis and stopping rule

Read all four official subset counts and macro scores at the predeclared
endpoints. Verify raw-output SHA256 against each artifact index. Use paired
per-subset bootstrap for selection contrasts and dose contrasts, explicitly
conditional on checkpoints. Compare arithmetic calls, correct-with-call,
correct-without-call and the Python trade-offs. Do not equate a conditional
interval with training-replicate uncertainty.

Report F1 and F1r contrasts separately; report shared PT and small sample size.
For the RL-dose arms, show0/10/20M on the exact corresponding finishing parents.
No intermediate checkpoint promotion, new sweep or automatic retries. Preserve
negative findings. Incorporate results that finish before **16 December12:00
Europe/Zurich**; preserve later results separately without delaying submission.

## Progress

- Prepared four frozen recipes. Confirmed parent readability and model/metadata
  SHA256 on Kuma. Scratch has121TiB shared free at preparation; this is not a
  personal quota guarantee. Source and scientific settings remain unchanged.
- Launch receipts and completed evidence will be linked from the submission plan.
- Submitted at source `f3df4ff0b2ae9338d08a7155c3eb9a4db7016480`:
  smoke5342141, confirm-short5342142, confirm-general5342143,
  dose10-short5342144 and dose10-general5342145. Smoke is pending priority;
  children are pending `afterok:5342141`. No policy update or outcome yet.
- The existing `runs/kuma/train.sbatch` is the entrypoint for all five jobs.
  Set the committed recipe path in `RECIPE` and a fresh unique `ATTEMPT_ID`;
  submit from that attempt's immutable checkout with
  `sbatch --account=cs-433 --partition=l40s --qos=academic --signal=B:USR1@120 --export=ALL runs/kuma/train.sbatch`.
  Children additionally require `--dependency=afterok:<successful-smoke-job>`
  and `--kill-on-invalid-dep=yes`. Walltime is45min for smoke,2h for confirmation
  and1h for dose10. Expanded plans are retained in the home `launches` directory.

- Smoke5342141 passed all stages and the sealed export was reconciled. The four
  children are now pending priority, with no training-quality outcomes yet.
  [Compact smoke review](../records/20261215-vagrawal-confirm-smoke-a01/review.md).

- **Revision2 execution:** Source30efb14; fresh smoke5343904 passed all six stages in7m06s, including actual-input admission for6 recipes/15 sources. Confirm-short/general5343905/06, dose10-short/general5343907/08 and finish120-short/general5343909/10 have cleared afterok dependencies. On16 December all six are PENDING/QOSGrpGRES with zero runtime. Immutable paths and attempts are in `experiments/final_handoff/kuma_launch.json`. No new quality result or automatic promotion.

- **Completion:** All six children5343905–10 COMPLETED/0:0. All scientific stages returned zero and all ten full638 endpoint payloads pass numerical/default-setting checks. Final short/general scores are49.5662/46.2769% (F1r confirmation),51.0561/47.3961% (10M mathRL),49.3205/48.3466% (finishing120+20M RL). Full counts, cumulative budgets, compact-index checks and selected final model hashes are in `experiments/final_handoff/ablation_status_20261216.json`. Paired raw-output analysis and independent scientific review remain pending; no promotion.

- **Completed analysis/report:** All ten new endpoints incorporated; all11 paired readouts and20 raw/scored hashes in `experiments/final_handoff/ablation_analysis_20261216.json`. Main report, complete table and seventh vector figure updated. No reference/candidate promotion; scientific review remains pending.
