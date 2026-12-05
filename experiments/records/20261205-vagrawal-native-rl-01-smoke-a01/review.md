# Shared native RL smoke — executed, awaiting independent review

Job5210491 COMPLETED/0:0 in306s (0.085GPUh),cs-433/l40s/academic,oneGPU8CPU.
Source96735a562d084a65daea287b428a6fea7ebad50b. All4 stages exit0:
actual tiny FLOPs,d12 FLOPs,provided full tiny pipeline,native RL on tiny SFT
weights. Both measured FLOP checks report0.00% relative error at default5%
tolerance. Fixed native RL smoke exhausts100k math+100k code requested sampled
tokens, retains original model geometry/ancestor ledger and stays under nominal
budget. Exact diagnostic ledger and overshoot in [RL smoke JSON](metrics/rl_smoke.json).

All assets are diagnostic: tiny8k tokenizer/model never enter the four candidate
lineages. No quality improvement or full candidate score is claimed. Provided
smoke's partial evaluations/packaging remain infrastructure checks only. Pinned
environment reused without installs; native/protected source files unchanged.
Candidate architecture remains original d12/768/context1024/tokenizer32768.

Wrapper verified68 files at destination scratch archive and exported to home.
Local artifact-index anchor and23 present indexed compact files rehashed.
Scratch is user-approved temporary storage, not a durable backup. All four
candidate jobs passed this same-commit archive gate and reached actual RL steps;
[launch/start evidence](../../launches/20261205-native-rl-start-status-01.json).
No independent reviewer available; scientific status awaiting review.
