# Independent PT25 fixed-checkpoint replay

Execution: executed; Slurm5312886 COMPLETED/0:0,2m37s on13 December2026. Scientific review of our audit: awaiting independent review. Original colleague scores independently corroborated, not a new candidate or reference promotion.

Control: both colleague PT25 short_rl final checkpoints; no training or changed solver/evaluation. Executable01caa10, fixed default638/greedy/max512/batch256/oneGPU. Source and selected binary integrity checks in [audit](../../analysis/20261213-pt25-audit/report.md).

- F1 RL438 SHA256 `cfee368a6d8fb8c2f86a24ffc056ad135924d3ed5547bd31404f7ad2893a9b48`: arithmetic167/200,GSM65/147,Python-math136/200,MBPP9/91;51.401949%.
- F1r RL445 SHA256 `e65682ef5ba851dd71624590ad76b72a66a91fc6219ea5b04970a97a960ae894`: arithmetic167/200,GSM54/147,Python-math152/200,MBPP7/91;50.981750%.

Both638 answer strings and all correctness labels exactly match originals; alignment JSONs retained. PT2.100013061124391e18/SFT3.1463681006606746e17/RL2.102702555512325e16 or2.104896003197981e16; total81.189230%/81.189961%B,Cdata0. Replay adds no training FLOPs, but inference is exploration cost. Tokenizer identity and protected code checks preserved. No failures or checkpoint selection. Full fresh submission reconstruction remains a separate pending colleague job; internal split overlap and other methodological qualifications are documented in the audit.

Destination archive verified24 files; compact export retained in home/Git. Scratch archive is temporary, without backup. Reviewer: this audit executed by the primary agent; no second independent reviewer or submission-readiness sign-off.
