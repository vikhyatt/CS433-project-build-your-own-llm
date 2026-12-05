# Hybrid RL5M+5M — executed, awaiting independent scientific review

Job5210493 COMPLETED/0:0 in23m35s (0.393056 allocated GPUh),cs-433/l40s/
academic,oneGPU8CPU. Source96735a562d084a65daea287b428a6fea7ebad50b.
All6 stages exit0: same-commit smoke gate,parent/data admission,nominal cumulative
budget,d12 FLOPs,native RL,official full evaluation. No protocol/protected-source,
reward/sampling/optimizer/LR/data/architecture/tokenizer changes.

Preselected final native budget-exhaustion RL205, raw SHA256
`c55557d05cd72a935aa260083c904527e72eab9cb2e3312789449e5bb6d9731b`.
Exact parent controlSFT768, SHA256
`872f66f7ce9237d0447ee30771ca37fc8b238ab1a25f958defbc2bd9dc52953b`;
complete random-init base5176/SFT768 ledger retained. Native RL uses its fixed
fresh optimizer and saves no optimizer shards. Geometry d12/768/context1024,
original tokenizer treehasha0ad5a347ebb10977544a8249fa345f9814c0048dc2f6a708f8d7eed60c696db.
Fixed GSM/TinyGSM/MBPP fingerprints/exclusions pass admission. Independent restart
from control, not continuation of math10. Native RL16samples/T1/top50/max256.

Actual math5,026,241/code5,017,184 sampled tokens,205 updates. C_pretrain=
2.100013061124391e18,C_SFT=3.115939008778076e17,C_RL=1.0698166287518544e16,
including rollout2.268134057592144e15. Total2.422305128289717e18=80.7435043%B,
C_data=0. Both requested budgets exhausted with native step overshoot; strict
nominal cumulative budget and complete original ancestor prefix pass.

Original official full638,oneGPU,batch256,greedy1/max512,original solver/prompts/
tests/scoring: arithmetic25/200 (12.5%),GSM55/147 (37.4150%),Python-math127/200
(63.5%),MBPP14/91 (15.3846%). Overall32.1998953%; family math24.9574830%,
code39.4423077%. Compared with control32.1547619%, delta+0.0451334pp;
GSM+6,MBPP+1,arithmetic-3,Python-math-7 correct. Conditional paired20k-bootstrap
95% interval[-2.9985610,+3.1353365]pp. Vs math10 delta+0.4942439pp,
CI[-2.3445546,+3.3925971]pp. No established overall gain or superiority to
math-only; no training replicates/multiple-comparison adjustment. Keep control.

Destination archive verified by wrapper. Remote archive-index anchor, selected
raw weight/index identity and raw outputs checked. Local package hash, anchor,
16 present indexed compact files, output hash, all638 unique suite IDs/counts/
macro score and complete metadata ledger reconcile. Weights verified on Kuma,
not downloaded locally. Scratch is user-approved temporary storage, not a backup.
No new policy training or evaluation rerun during result audit.

[Audited comparison](../../analysis/20261205-rl-hybrid10-result.json).
Both50M results remain pending. Independent review unavailable; awaiting review.
