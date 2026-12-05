# Math-only RL10M — executed, awaiting independent scientific review

Job5210492 COMPLETED/0:0 in14m45s (0.245833 allocated GPUh), cs-433/l40s/
academic, oneGPU8CPU. Source96735a562d084a65daea287b428a6fea7ebad50b.
All6 recorder stages exit0: same-commit smoke gate, actual parent/data admission,
nominal cumulative budget, d12 FLOP check, fixed native RL, official evaluation.

Preselected final budget-exhaustion RL step210, raw weight SHA256
`5983d05e32dd4348516a8dd1e6f7edcdc9f81e2a8bb9764536f66e0838f299f2`.
Parent is original coverage-first SFT768, SHA256
`872f66f7ce9237d0447ee30771ca37fc8b238ab1a25f958defbc2bd9dc52953b`.
Full inherited random-init base5176/SFT768 ledger preserved; native RL constructs
its fixed fresh optimizer and does not save optimizer shards. Architecture stays
d12/width768/context1024; original tokenizer treehash
`a0ad5a347ebb10977544a8249fa345f9814c0048dc2f6a708f8d7eed60c696db`.
Fixed GSM8K RL fingerprint/exclusions pass admission; no code training. Native
RL samples16/problem,T1/top50/max256; original official evaluation remains
full638,oneGPU,batch256,greedy1/max512,unchanged solver/prompts/tests/scoring.

Requested10,000,000 math tokens; actual10,012,957 (native step overshoot), code0,
210 updates. C_pretrain=2.100013061124391e18,C_SFT=3.115939008778076e17,
C_RL=1.047995945820792e16 (rollout2.096209758171312e15),
C_total=2.4220869214604063e18=80.7362307%B,C_data=0. Strict nominal budget passes.
No protocol/protected-source/data/sampling/reward changes; no new training or
reevaluation was performed during this result audit.

Official counts: arithmetic19/200 (9.5%),GSM54/147 (36.7347%),
Python-math137/200 (68.5%),MBPP11/91 (12.0879%). Overall31.7056515%.
Family math23.1173469%,code40.2939560%. Against control32.1547619%, delta
-0.4491104pp: GSM+5,Python+3,arithmetic-9,MBPP-2 correct. Conditional paired
stratified20k-bootstrap95% interval[-2.8692455,+1.9709576]pp; no training
replicates or multiple-comparison correction. Do not conclude RL generally
fails or declare the small overall difference established. Control unchanged.

Wrapper verified full destination scratch archive; remote archive-index anchor,
selected raw weight/index identity and raw outputs checked. Locally package
SHA256, index anchor,16 present indexed compact files, raw output hash,
all638 unique suite IDs/subset counts/macro score and complete parent ledger
reconcile. Weights themselves were verified on Kuma, not downloaded locally.
Scratch remains user-authorized temporary storage, not a permanent backup.

[Audited result and paired uncertainty](../../analysis/20261205-rl-math10-result.json).
Other three RL arms remain in progress at this check. No independent reviewer
available; scientific status awaiting review, no sign-off invented.
