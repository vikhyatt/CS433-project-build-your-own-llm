# Submission smoke and rebuild evaluation

Job 5332328 completed successfully in 6 min 47 s. Both FLOP checks, the provided pipeline smoke and native RL smoke passed. The original failed job never reached input staging, and its retry used the 2 GiB physical-allocation check for scratch-mode home metadata.

The default evaluator on the full fresh RL441 package independently reproduces 49.7668%, all 638 problems. Arithmetic146/200, GSM67/147, Python-math139/200, MBPP10/91. It reports within budget, with 81.1903% cumulative training FLOPs and zero declared data FLOPs. Package metadata and hashes are in the submission handoff. Tiny smoke weights are never submitted. Execution and package replay checked. Broader scientific and course sign-off are pending.
