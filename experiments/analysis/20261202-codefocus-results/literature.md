# Research relevant to this project

Read on2026-12-02. Primary sources only. These inform experimental hypotheses;
none is a fitted allocation law for this286M model, fixed catalog and official
single-greedy math/code score. Published experimental regimes are not substitutes
for measured project controls. No external training datasets/models are introduced.

| Paper | What it supports | Limit for our study |
|---|---|---|
| [Hoffmann et al., Training Compute-Optimal Large Language Models](https://arxiv.org/abs/2203.15556) | Jointly choose model size and pretraining-token count under compute constraints; compare iso-compute designs. | Optimizes pretraining scaling, not our pretrain:SFT split. A heuristic token/parameter ratio is not a measured downstream ceiling. |
| [Hernandez et al., Scaling Laws for Transfer](https://arxiv.org/abs/2102.01293) | Transfer depends on model size, available target data and relationship between source/target distributions. | Unsupervised fine-tuning setting, not a universal supervised math/code compute ratio. |
| [Buna et al., Compute-Optimal Pretrain--Fine-tune in Ridge Gradient Descent](https://arxiv.org/abs/2609.16262) | Directly studies a fixed-compute two-stage split and shows its dependence on downstream prediction geometry. | A2026 theoretical ridge-regression/gradient-descent model, not an empirical Transformer-SFT ratio for our benchmark. |
| [Zhang et al., When Scaling Meets LLM Finetuning](https://arxiv.org/abs/2402.17193) | Fine-tuning behavior depends on data, model scale and method; task dependence matters. | Studied1B–16B bilingual models on translation/summarization, much larger/different tasks than ours. |
| [Longpre et al., The Flan Collection](https://arxiv.org/abs/2301.13688) | Task balancing and the composition of instruction data materially affect generalization. | Gives a reason to test mixture/coverage, not permission to import FLAN or change the fixed catalog/prompt format. |
| [Zhou et al., LIMA](https://arxiv.org/abs/2305.11206) | A strongly pretrained65B model can be aligned using1000 curated examples; data quality and existing capabilities matter. | Does not establish that1000 examples suffice for a286M model trained from scratch, or that our SFT only teaches style. |
| [Muennighoff et al., Scaling Data-Constrained Language Models](https://arxiv.org/abs/2305.16264) | Repetition has diminishing returns; a few epochs can still be valuable. | Pretraining-loss results, including modest repetition, do not establish that our second code pass or10 SFT passes are useless or optimal. |
| [Wei et al., Magicoder](https://arxiv.org/abs/2312.02120) | Diverse code instruction data can improve already capable code models. | Its up-to7B models and stronger pretrained starting points do not predict gains from raising our20K Python subset's weight. Use the already allowed catalog only; no new OSS-Instruct generation. |
| [Liu et al., TinyGSM](https://arxiv.org/abs/2312.09241) | Python-solution supervision is a plausible route to mathematical skill. | Its81.5% headline uses1.3B generator AND verifier with multiple candidates. Our fixed one-greedy evaluation cannot adopt that inference method or compare that number directly. |

The practical question is not whether a paper reports more fine-tuning helping.
We need a matched-total-compute response surface for the same architecture,
pretraining data proportions, SFT source/selection policy, optimizer procedure and
official evaluation. Current70+5 versus70+10 studies move the total budget too.
The next iso-total75.1937% contrast can use5176pretrain+384SFT versus4792pretrain+
768SFT, with a fresh native4792 pretraining schedule and the same existing common
SFT pool. Further longer-SFT contrasts require a larger common shuffled pool and
a fresh matched control if its order changes. Do not fit a complex scaling law
to a handful of confounded score points or treat val bpb as the task objective.
