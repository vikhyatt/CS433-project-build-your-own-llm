# Independent PT25 audit — 13 December 2026

Recorded results and inspected method corroborated; both fresh canonical replays reproduce all638 answers and correctness exactly. Full from-scratch submission readiness is not established. No reference promotion or policy training was performed for this audit.

## Scope and immutable evidence

Audited branch `origin/pretraining/pt08-depth-anneal`, fetched head `e19dbba`; both actual attempts executed commit `c9dd6746add8c38402555eef898dc7e8f244b23f`. Current full runner was introduced in `3af6071`. Later PT26 TinyGSM changes are not ancestors of these results.

Attempts under `/scratch/amoussi/cs433-llm/attempts/`:
- `20261213-pretraining-pt25-combine-f1-a01`
- `20261213-pretraining-pt25-combine-f1r-a01`

[Collection inventory](collection.json) records source and selected binary hashes; [metrics](results.json) preserves the four official result JSONs. Small source snapshots, training-source snapshots and raw generations were inspected in `/tmp/20261213-pt25-audit-a01/`. Recoverable evidence package: `/home/vagrawal/cs433-llm/launches/20261213-pt25-audit-a01.tgz`, SHA256 `7e8df7f3e6dc233cc7178d71ee07ded280362dd367cfd4e546c3d24027886f62`. This is metadata/source evidence, not a checkpoint backup. Original weights remain on scratch with its deletion/retention risks.

Both recorders report all 17 stages exit zero. The actual four selected model binaries match their original artifact SHA256s. All 26 protected/reference snapshot files checked match our frozen reference, including README, handout, evaluation suite, RL, solver, inference, tokenizer code, six task adapters and lockfile. This audit does not infer whole-ancestor checkout identity solely from final source snapshots; ancestor lineage is checked through saved ledgers/manifests.

## What actually changed

1. Original random-initialized PT10-F1, 5176 updates, 70.000435% of B. Packed pretraining proportions: FineWeb20%, FineMath-rest22.857%, FineMath-calculation22.857%, CodeParrot34.286%. These are exposure proportions, not dataset sizes. This historical parent permits CodeParrot/calculation-source repetition and is not our later two-pass-cap design.
2. Existing F1/F1r control SFT768, six-source mixture `gsm8k_full:2,mbpp_full:2,tinygsm_full:1,metamathqa_full:1,magicoder_full:1,smoltalk_full:1`, inherited optimizer, LR fraction0.8. The two SFT realizations share one pretrained parent; they are not two independent pretraining replications.
3. A second, fresh-optimizer SFT (`--load-optimizer=0`) from those SFT768 checkpoints. Mixture `gsm8k_short:12,gsm8k_full:1,mbpp_full:4,tinygsm_full:0.04`; batch64, context1024, microbatch32, LR fraction0.3, warmup0.1, warmdown0.5, final fraction0. **Train a 120-step schedule, select checkpoint60.** Replacing this with a 60-step schedule changes the learning rates and is not faithful reproduction. The selected checkpoint has 3,932,160 occupied positions, costing only0.1014303% of B.
4. Unmodified native RL from finishing60: 20M math sampled tokens, zero code. Final token endpoints are RL438/F1 and RL445/F1r. Native problems, rewards, sampler, optimizer and LR are unchanged.

`short_solution` in `scripts/pt23_gsm_filter.py` selects existing GSM8K conversations containing one or two calculator calls. It does not generate arithmetic examples, rewrite answers, or necessarily select shortest token lengths. Selected `short` SFT uses `tool_start_weight=1.0`, original CE path. Sibling `w8`/`both` arms use an optional weighting intervention but are not ancestors of the quoted short results. Mixture weight12 is not proof of 12 completed epochs; exact packed repetition counts were not independently replayed here.

This starts from the **pre-RL SFT parent** of the earlier ~39% recipe. It does not continue its 39% RL checkpoint. The claim about small RL implementation changes is unsupported for these selected runs: the RL implementation is byte-identical. The ~44–47% scores occur after the second SFT, before RL.

## Official recorded results

All 638 problems, original solver, greedy one sample, max512 new tokens; official score is the macro-average of four subset accuracies, not the micro-average over638.

| Realization/stage | Arithmetic /200 | GSM /147 | Python-math /200 | MBPP /91 | Overall% |
|---|---:|---:|---:|---:|---:|
| F1 second SFT60 |146|44|133|5|43.7316|
| F1 +native RL20M |167|65|136|9|51.4019|
| F1r second SFT60 |139|52|144|9|46.6911|
| F1r +native RL20M |167|54|152|7|50.9818|

Final mean51.1918%. Counts/macros reconcile with per-problem outputs. Math outputs were independently rescored using the protected scorer and agree. Both complete model/code evaluations were independently rerun on Kuma with the unchanged canonical evaluator; all answers and correctness match the originals exactly.

Selected final SHA256:
- F1 RL438: `cfee368a6d8fb8c2f86a24ffc056ad135924d3ed5547bd31404f7ad2893a9b48`
- F1r RL445: `e65682ef5ba851dd71624590ad76b72a66a91fc6219ea5b04970a97a960ae894`

Both end at167/200 arithmetic (83.5%). Raw special-token traces show calculator calls in182/200 F1 and165/200 F1r arithmetic answers. Of these,160 and157 respectively are correct. After finishing SFT alone, calculator-use counts were169 and146. These are answers containing a call, not total call counts. GSM final calls143/147 in each realization. The earlier F1 pre-RL parent was reported with zero arithmetic calls; its saved tool metrics corroborate this. We have not exhaustively demonstrated that every prior failure was specifically a correct expression followed by guessed arithmetic.

The jump is principally arithmetic/tool-use transfer, with GSM gains; MBPP remains7–9/91. This is not evidence of broad Python-function competence. It supports a task-specific usage bottleneck, not a claim that larger pretraining or RL alone caused this improvement. Sibling trials and validation-guided selection introduce selection optimism; these scores do not guarantee hidden-test performance.

## Budget reconciliation

Both four-stage ledgers retain the random-init PT UID `3e4a01e5dd2640ac8b533587649963ad` and exact prior-stage ancestry. Cost terms:

| Stage | FLOPs | % B |
|---|---:|---:|
| PT5176 |2.100013061124391e18|70.000435|
| First SFT768 |3.115939008778076e17|10.386463|
| Selected second SFT60 |3.042909188259840e15|0.101430|
| F1 RL20M |2.102702555512325e16|0.700901|
| F1r RL20M |2.104896003197981e16|0.701632|

F1 total `2.4356768967455816e18`,81.189230%B; F1r `2.4356988312224384e18`,81.189961%B. `data_flops=0` for rule-based selection. Training finishing steps61–120 is off selected ancestry; it consumes an additional0.10143%B of actual compute. Charging it too still leaves ample budget. Sibling exploratory models are exploration costs, not selected-checkpoint ancestry. No tolerance beyond B is needed.

## Data integrity and rule checks

Source pools: GSM-full7100 train/373 internal val; short2451 train/128 internal val (train:2065 two-call,386 one-call); MBPP446 train/23 val. Every short training conversation matches an unchanged full-source conversation exactly. The original decontamination functions applied to these three training pools against the released638 questions flagged zero overlaps; this is the project's matching test, not a proof against all semantic similarity. TinyGSM full content was not copied for a new full scan; do not generalize that scan to all ancestor corpora.

**Internal holdout defect:**133 short-training conversations occur in GSM-full's internal validation split, and124 short-validation conversations occur in GSM-full's training split. Independently splitting a filtered alias caused this. It can compromise internal validation-loss interpretation and our frozen-holdout discipline. It is distinct from training on official `data/val` problems; no such overlap was found in the audited GSM/MBPP pools. Future aliases should inherit a single canonical split before filtering.

README §7 and handout §§5.3.4–5.3.6/7 permit catalog filtering/reweighting/repetition, additional SFT, optimizer reset, SFT LR/batch changes and checkpoint selection. Fixed RL and official solver/evaluation remain unchanged in these runs. Thus the **inspected scientific method appears course-permitted**. Optional weighting code exists only in the unprotected SFT script and is inactive for selected short runs. No generated training text, external policy initialization or protected-file changes were found in inspected evidence.

Separate **team-protocol deviations/limitations**, not automatic course disqualification:
- `run=dummy` disables the mandatory online W&B logging used in our Kuma protocol.
- Finishing weights allow repetition beyond our two-copy GSM/MBPP policy; exact presentations require native packing replay. Repetition itself is course-permitted.
- Fresh full smoke and our exact packing/capacity admission gates are not demonstrated by these PT25 recorder recipes. Later tiny runner tests are a different check.
- Internal split leakage described above.
- Multiple exploratory arms/checkpoints informed selection. Preserve negative arms and disclose adaptive selection.

## Submission runner and remaining checks

Reviewed `runs/experiment.sh` at3af6071/current fetched head; `bash -n` and full dry-run passed. It prepares catalog inputs, trains default fixed tokenizer, rebuilds PT5176 and SFT768 from scratch, runs finishing120/selects60, runs native20M math RL, evaluates, packages and evaluates the packaged submission. No exploratory checkpoint imports in the full default path. `REPRO_SCALE=tiny` is a separate smoke mode, not submission quality evidence.

Full fresh rebuild5311323 is currently PENDING/Priority. Short tiny runner5311920 COMPLETED/0:0; earlier tiny5311240 also completed. Full packaged-model default evaluation and warning-free final data card are therefore not certified. Draft card still has `<team name>`. The runner accepts NPROC but explicitly forces1GPU even for NPROC4. The handout shows an NPROC4 example; I did not find an unambiguous prohibition on1GPU, so this is a reproducibility/grading compatibility question to clarify rather than a proven rule breach. Header mention of `scripts/verify_runner.py` is stale: that file is absent on the inspected branch.

Our read-only independent canonical replay is job5312886, attempt `20261213-vagrawal-pt25-01-diagnostic-a01`, executable commit01caa10, [recipe](../../../configs/experiments/20261213-vagrawal-pt25-audit-01.json). It imports hash-pinned selected weights/tokenizer and original outputs, reruns all638 with original settings for both models and checks output/correctness alignment. No policy updates. Both evaluation stages completed with zero answer or correctness drift across638 problems each. Job5312886 COMPLETED/0:0 in2m37s; both stages exited0. Destination archive was verified (24 indexed files), compact home export imported and all 11 locally present indexed files reconciled. [Replay record](../../records/20261213-vagrawal-pt25-01-diagnostic-a01/review.md), [destination receipt](archive_receipt.json). This audit has not changed original scores or marked the full submission verified.
