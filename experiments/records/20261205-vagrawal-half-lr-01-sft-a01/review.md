# Half-LR SFT768 — executed, awaiting independent review

Job5211767 COMPLETED/0:0 in1h06m55s (1.1153 allocated GPUh),cs-433/l40s/academic.
All9 stages pass;source23634f6;fresh provided smoke completed separately. Original
base5176 model/optimizer,all six source bytes,tokenizer,native packing and trainer,
768 steps,batches/context,precision/world size,schedule and official evaluation
fixed. Only init_lr_frac0.8→0.4. Fresh packing exactly matches control exposure.
All768 losses finite; optimizer loading confirmed. Saved optimizer audit confirms
all10 initial-LR groups exactly halved and other group metadata unchanged.

Full638 official original solver,oneGPU,batch256,greedy1/max512. Correct counts:
{'math/arithmetic': 25, 'math/gsm8k_easy': 44, 'code/python_math': 119, 'code/mbpp_easy': 12}. Overall28.77969649%,control32.15476190%,change-3.37506541pp.
Conditional paired95% interval:[-6.655613880167452, -0.03931024332810056]pp;excludes
training variance/multiplicity. Single treatment does not establish universal LR
optimality. Keep original0.8 control;no retrospective checkpoint promotion.

Preselected final768 SHA256:
6f79d78b80b4bfa3917790d0dba82187c9ceaf0a3bcee05dc86f02d9928bf094.
P=2.100013061124391e18,S=3.115939008778076e17,RL0,total2.4116069620021985e18,
80.386899%B,C_data0. Complete original parent ledger and source fingerprints pass.
147 sealed destination files verified by wrapper;67 compact/raw hashes rechecked
locally,archive anchor reconciles. Raw outputs/logs retained in scratch and compact
home evidence package;SHA in linked result. Scratch temporary,user-authorized.

[Full result/comparison](../../analysis/20261205-half-lr-result.json).
No relaunch required;all experiments/gates completed. Independent reviewer:none;
leave awaiting review. Calculator audit is separate and Python-contract work deferred.
