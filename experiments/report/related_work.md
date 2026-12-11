# Related work (report material; the team should trim and cite in their own words)

References relevant to what we did. Check each citation against the paper before using it in the report. The
summaries are short paraphrases, not quotations.

| Work | Relevance to our study |
|---|---|
| Kaplan et al., 2020, *Scaling Laws for Neural Language Models* (arXiv:2001.08361) | Loss scales as a power law in compute, data and parameters; the frame for a fixed-B budget. |
| Hoffmann et al., 2022, *Training Compute-Optimal Large Language Models* ("Chinchilla", arXiv:2203.15556) | Compute-optimal tokens per parameter (~20). Our d12 pretrains on 2.71e9 tokens (PT10-F1 ledger `tokens` 2,713,714,688); the team should compute tokens/parameter from the model's parameter count before claiming a regime. Longer PT (PT16-D) gave no measurable gain. |
| Karpathy, *nanochat* (GitHub, 2025) | The starter code base: tokenizer, GPT, Muon/AdamW, SFT, native RL. |
| Jordan et al., 2024, *Muon optimizer* (blog/code) | The matrix optimizer used in all stages. |
| Gunasekar et al., 2023, *Textbooks Are All You Need* (phi-1, arXiv:2306.11644) | Data quality over quantity for small models; motivates source selection/reweighting (mixture study, PT10-F1 worked-calculation split). |
| Liu et al., 2023, *TinyGSM* (arXiv:2312.09241) | Synthetic GSM8K-style problems with Python solutions for small models; a catalog SFT source and the format of Python Math. |
| Yu et al., 2023, *MetaMath* (arXiv:2309.12284) | Bootstrapped/rephrased GSM8K/MATH questions; catalog SFT source; halving it cost GSM8K and Arithmetic in our mixture study. |
| Wei et al., 2023, *Magicoder: Source Code Is All You Need* (OSS-Instruct, arXiv:2312.02120) | Catalog code SFT source. |
| Ben Allal et al., 2025, *SmolLM2* (arXiv:2502.02737; smol-smoltalk, FineMath) | Catalog chat SFT source; chat share affected Python Math. |
| Penedo et al., 2024, *FineWeb* (arXiv:2406.17557); FineMath is described in the SmolLM2 paper | Catalog pretraining sources. |
| Cobbe et al., 2021, *Training Verifiers to Solve Math Word Problems* (GSM8K, arXiv:2110.14168) | GSM8K and its calculator annotations; RL problems. |
| Austin et al., 2021, *Program Synthesis with Large Language Models* (MBPP, arXiv:2108.07732) | MBPP subset. |
| Gao et al., 2023, *PAL: Program-aided Language Models* (arXiv:2211.10435) | Offloading computation to code/tools; Python Math and the calculator. |
| Schick et al., 2023, *Toolformer* (arXiv:2302.04761) | Learning when to call tools from demonstrations; relevant to why the model never starts calculator calls on bare arithmetic. |
| Shao et al., 2024, *DeepSeekMath* (GRPO, arXiv:2402.03300) | Group-relative policy optimization with verifiable rewards; the family of the native RL. |
| Ouyang et al., 2022, *InstructGPT* (arXiv:2203.02155) and Gao et al., 2023, *Scaling Laws for Reward Model Overoptimization* (arXiv:2210.10760) | Over-optimization: more RL can lower the true objective; cf. our 3e7 collapse. |
| Skalse et al., 2022, *Defining and Characterizing Reward Hacking* (arXiv:2209.13085) | The MBPP visible-answer shortcut under code RL. |
| Lee et al., 2022, *Deduplicating Training Data Makes Language Models Better* (arXiv:2107.06499) and Brown et al., 2020 (GPT-3, 13-gram overlap) | n-gram decontamination practice. |
| Bouthillier et al., 2021, *Accounting for Variance in ML Benchmarks* (arXiv:2103.03098) | Reporting variance; motivates replicates and paired bootstrap. |
