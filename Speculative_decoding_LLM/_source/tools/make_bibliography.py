"""Generates Speculative_decoding_LLM/BIBLIOGRAPHY.md: references are numbered automatically, tables cite keys."""
import sys
from collections import OrderedDict

A = "https://arxiv.org/abs/"

def ax(i):
    return f"[arXiv {i}]({A}{i})"

# ---------------------------------------------------------------- references, in the order of the final list
GROUPS = OrderedDict()
GROUPS["Methods: a rule on the two distributions (token level)"] = [
 ("stern", f"Stern, Shazeer, Uszkoreit. *Blockwise Parallel Decoding for Deep Autoregressive Models.* NeurIPS 2018. {ax('1811.03115')}"),
 ("specdec", f"Xia, Ge et al. *Speculative Decoding: Exploiting Speculative Execution for Accelerating Seq2seq Generation.* Findings of EMNLP 2023. {ax('2203.16487')}"),
 ("lev", f"Leviathan, Kalman, Matias. *Fast Inference from Transformers via Speculative Decoding.* ICML 2023 (lenience: App. A.5). {ax('2211.17192')}"),
 ("bild", f"Kim et al. *Speculative Decoding with Big Little Decoder.* NeurIPS 2023. {ax('2302.07863')}"),
 ("mentored", "Tran-Thien. *An Optimal Lossy Variant of Speculative Decoding.* Blog post with proof, 2023 (not peer-reviewed). [link](https://vivien000.github.io/blog/journal/a-provably-optimal-lossy-variant-of-speculative-decoding.html)"),
 ("distillspec", f"Zhou et al. *DistillSpec: Improving Speculative Decoding via Knowledge Distillation.* ICLR 2024 (lenience functions). {ax('2310.08461')}"),
 ("scd", f"Yuan et al. *Speculative Contrastive Decoding.* Preprint, 2023. {ax('2311.08981')}"),
 ("medusa", f"Cai et al. *Medusa: Simple LLM Inference Acceleration Framework with Multiple Decoding Heads.* ICML 2024 (typical acceptance: §2.3.1). {ax('2401.10774')}"),
 ("cascades", f"Narasimhan et al. *Faster Cascades via Speculative Decoding.* ICLR 2025. {ax('2405.19261')}"),
 ("fsd", f"Holsman, Huang, Dhingra. *Fuzzy Speculative Decoding for a Tunable Accuracy-Runtime Tradeoff.* Findings of ACL 2025. {ax('2502.20704')}"),
 ("cos", f"Fu et al. *Fast Large Language Model Collaborative Decoding via Speculation* (CoS). Preprint, 2025. {ax('2502.01662')}"),
 ("reflect", f"Wang et al. *Think Before You Accept: Semantic Reflective Verification for Faster Speculative Decoding.* Preprint, 2025. {ax('2505.18629')}"),
 ("aasd", f"Wang et al. *Alignment-Augmented Speculative Decoding with Alignment Sampling and Conditional Verification* (AASD). EMNLP 2025. {ax('2505.13204')}"),
 ("ears", f"Sun et al. *EARS: Efficient Adaptive Rejection Sampling for Accelerating Speculative Decoding in Large Language Models.* Preprint, 2025. {ax('2512.13194')}"),
 ("easd", f"Su et al. *Entropy-Aware Token Rejection for Improving Speculative Decoding.* Preprint, 2025–2026. {ax('2512.23765')}"),
 ("mars", f"Song et al. *MARS: Unleashing the Power of Speculative Decoding via Margin-Aware Verification.* Findings of ACL 2026. {ax('2601.15498')}"),
 ("cactus", f"Hao, Mou. *Cactus: Accelerating Auto-Regressive Decoding with Constrained Acceptance Speculative Sampling.* ICLR 2026. {ax('2604.04987')}"),
 ("diversed", f"Wang, Kasa et al. *DIVERSED: Relaxed Speculative Decoding via Dynamic Ensemble Verification.* AISTATS 2026. {ax('2604.07622')}"),
 ("csd", f"Zhou et al. *Calibrated Speculative Decoding: Frequency-Guided Candidate Selection for Efficient Inference.* Preprint, 2026. {ax('2604.13634')}"),
 ("linguaspec", "Wang, Huang, Xu, Zhou, Yuan, Qian. *Training-Free Adaptive Speculative Decoding via Linguistic Priors* (LinguaSpec). Findings of ACL 2026. [PDF](https://aclanthology.org/2026.findings-acl.1065.pdf)"),
 ("asd", f"Feng et al. *Approximate Speculative Decoding* (ASD). Preprint, 2026. {ax('2608.03447')}"),
 ("adaptivespec", f"Urbán et al. *Margins, Not Windows: Training-Free Per-Step Lossy Speculative Decoding* (AdaptiveSpec). Workshop paper, 2026. {ax('2609.02897')}"),
 ("hibana", f"Emara et al. *Hibana: Fast Agentic Inference on Unified-Memory Devices.* Preprint, 2026 (relaxed acceptance with parameter s). {ax('2611.10469')}"),
]
GROUPS["Methods: judges and learned verifiers"] = [
 ("judge", f"Bachmann et al. *Judge Decoding: Faster Speculative Sampling Requires Going Beyond Model Alignment.* ICLR 2025 (oral). {ax('2501.19309')}"),
 ("sprinter", f"Zhong et al. *Speeding up Speculative Decoding via Sequential Approximate Verification* (SPRINTER). Preprint, 2025. {ax('2502.04557')}"),
 ("autojudge", f"Garipov et al. *AutoJudge: Judge Decoding Without Manual Annotation.* NeurIPS 2025. {ax('2504.20039')}"),
 ("pad", f"Ziashahabi et al. *Reject Only Critical Tokens: Pivot-Aware Speculative Decoding.* NeurIPS 2025 workshop. {ax('2511.00351')}"),
 ("selfjudge", f"Yoon et al. *SelfJudge: Faster Speculative Decoding via Self-Supervised Judge Verification.* ICML 2026. {ax('2510.02329')}"),
 ("fly", f"Li et al. *Training-Free Loosely Speculative Decoding: Accepting Semantically Correct Drafts Beyond Exact Match* (FLy). ICLR 2026. {ax('2511.22972')}"),
 ("judi", f"Sun et al. *Revisiting Judge Decoding from First Principles via Training-Free Distributional Divergence* (JuDi). Preprint, 2026. {ax('2601.04766')}"),
 ("trispec", f"Jiang et al. *TriSpec: Ternary Speculative Decoding via Lightweight Proxy Verification.* Preprint, 2026. {ax('2601.23180')}"),
 ("lbyl", "Kingetsu, Yokoo, Fukumizu, Kaul. *Look Before You Leap: A Lookahead Reasoning Quality Gate for Speculative Decoding.* EACL 2026. [PDF](https://aclanthology.org/2026.eacl-long.367.pdf)"),
 ("wisv", f"*WISV* (decision head for device–edge speculative decoding). Preprint, 2026. {ax('2604.17701')}"),
 ("cospec", f"Li et al. *Beyond the Target: From Imitation to Collaboration in Speculative Decoding* (CoSpec). Preprint, 2026. {ax('2605.24793')}"),
]
GROUPS["Methods: reasoning steps, thoughts, routing"] = [
 ("collm", f"Shen et al. *Learning to Decode Collaboratively with Multiple Language Models* (Co-LLM). ACL 2024. {ax('2403.03870')}"),
 ("rsd", f"Liao et al. *Reward-Guided Speculative Decoding for Efficient LLM Reasoning.* ICML 2025. {ax('2501.19324')}"),
 ("citer", f"Zheng et al. *CITER: Collaborative Inference for Efficient Large Language Model Decoding with Token-Level Routing.* COLM 2025. {ax('2502.01976')}"),
 ("cosd", f"Wang et al. *Speculate, then Collaborate: Fusing Knowledge of Language Models during Decoding* (CoSD). ICML 2025. {ax('2502.08020')}"),
 ("specreason", f"Pan et al. *SpecReason: Fast and Accurate Inference-Time Compute via Speculative Reasoning.* NeurIPS 2025. {ax('2504.07891')}"),
 ("specthinking", f"Yang, Yue, Chaudhary, Han. *Speculative Thinking: Enhancing Small-Model Reasoning with Large Model Guidance at Inference Time.* COLM 2025. {ax('2504.12329')}"),
 ("scot", f"Wang, Li, Hou, Yan, Wu, Zhang. *Efficient Reasoning for LLMs through Speculative Chain-of-Thought* (SCoT). Findings of ACL 2026. {ax('2504.19095')}"),
 ("specsearch", f"Wang et al. *Accelerating Large Language Model Reasoning via Speculative Search* (SpecSearch). ICML 2025. {ax('2505.02865')}"),
 ("ssr", f"Chu et al. *SSR: Speculative Parallel Scaling Reasoning in Test-time.* Preprint, 2025–2026. {ax('2505.15340')}"),
 ("r2r", f"Fu et al. *R2R: Efficiently Navigating Divergent Reasoning Paths with Small-Large Model Token Routing.* NeurIPS 2025. {ax('2505.21600')}"),
 ("gsi", f"Geuter, Mroueh, Alvarez-Melis. *Guided Speculative Inference for Efficient Test-Time Alignment of LLMs* (GSI). ICLR 2026. {ax('2506.04118')}"),
 ("specs", f"Cemri et al. *SPECS: Faster Test-Time Scaling through Speculative Drafts.* NeurIPS 2026. {ax('2506.15733')}"),
 ("lookahead", f"Fu, Ge, Shao, Deng, Zhang. *Scaling Speculative Decoding with Lookahead Reasoning.* NeurIPS 2025. {ax('2506.19830')}"),
 ("speccot", "Shi, Zhu, Shi, Zhao, Li, Jiang. *SpecCoT: Accelerating Chain-of-Thought Reasoning through Speculative Exploration.* Findings of EMNLP 2025. [PDF](https://aclanthology.org/2025.findings-emnlp.1326.pdf)"),
 ("relayllm", f"Huang et al. *RelayLLM: Efficient Reasoning via Collaborative Decoding.* Preprint, 2026. {ax('2601.05167')}"),
 ("semanticspec", f"Dong et al. *Beyond Tokens: Semantic-Aware Speculative Decoding for Efficient Inference by Probing Internal States* (SemanticSpec). Preprint, 2026. {ax('2602.03708')}"),
 ("relaygen", f"Song et al. *RelayGen: Intra-Generation Model Switching for Efficient Reasoning.* Preprint, 2026. {ax('2602.06454')}"),
 ("confspec", f"Liu, Cao, He. *ConfSpec: Efficient Step-Level Speculative Reasoning via Confidence-Gated Verification.* ACL 2026. {ax('2602.18447')}"),
 ("specguard", f"Purohit et al. *From Tokens to Steps: Verification-Aware Speculative Decoding for Efficient Multi-Step Reasoning* (SpecGuard). Preprint, 2026. {ax('2604.15244')}"),
 ("rlmcascade", f"Wu et al. *RLM-Cascade: Response-Level Speculative Decoding for Cost-Efficient LLM API Serving.* Preprint, 2026. {ax('2606.22840')}"),
 ("pyrodash", f"Lyu et al. *PyroDash: Cost-Efficient Token-Level Small-Large Language Model Collaborative Inference.* Preprint, 2026. {ax('2607.20327')}"),
]
GROUPS["Methods: images, speech, actions, video"] = [
 ("lantern", f"Jang et al. *LANTERN: Accelerating Visual Autoregressive Models with Relaxed Speculative Decoding.* ICLR 2025. {ax('2410.03355')}"),
 ("vadusa", f"Li et al. *Fast and High-Quality Auto-Regressive Speech Synthesis via Speculative Decoding* (VADUSA). ICASSP 2025. {ax('2410.21951')}"),
 ("lanternpp", f"Park et al. *LANTERN++: Enhancing Relaxed Speculative Decoding with Static Tree Drafting for Visual Auto-regressive Models.* ICLR 2025 workshop. {ax('2502.06352')}"),
 ("speechsd", f"Lin et al. *Accelerating Autoregressive Speech Synthesis Inference With Speech Speculative Decoding.* Interspeech 2025. {ax('2505.15380')}"),
 ("specvla", f"Wang et al. *Spec-VLA: Speculative Decoding for Vision-Language-Action Models with Relaxed Acceptance.* EMNLP 2025. {ax('2507.22424')}"),
 ("gsd", f"So et al. *Grouped Speculative Decoding for Autoregressive Image Generation.* ICCV 2025. {ax('2508.07747')}"),
 ("pcg", f"Yanuka et al. *Principled Coarse-Grained Acceptance for Speculative Decoding in Speech* (PCG). ICASSP 2026. {ax('2511.13732')}"),
 ("coolsd", f"Li, Zhang, Du, Ji. *Annealed Relaxation of Speculative Decoding for Faster Autoregressive Image Generation* (COOL-SD). AAAI 2026. {ax('2601.09212')}"),
 ("lvspec", f"Ji et al. *See the Forest for the Trees: Loosely Speculative Decoding via Visual-Semantic Guidance for Efficient Inference of Video LLMs* (LVSpec). ACL 2026. {ax('2604.05650')}"),
]
GROUPS["Exact methods: the baselines"] = [
 ("chen", f"Chen et al. *Accelerating Large Language Model Decoding with Speculative Sampling.* Preprint, 2023. {ax('2302.01318')}"),
 ("spectr", f"Sun et al. *SpecTr: Fast Speculative Decoding via Optimal Transport.* NeurIPS 2023. {ax('2310.15141')}"),
 ("pld", "Saxena. *Prompt Lookup Decoding.* Code repository, 2023. [link](https://github.com/apoorvumang/prompt-lookup-decoding)"),
 ("rest", f"He et al. *REST: Retrieval-Based Speculative Decoding.* NAACL 2024. {ax('2311.08252')}"),
 ("eagle", f"Li, Wei, Zhang, Zhang. *EAGLE: Speculative Sampling Requires Rethinking Feature Uncertainty.* ICML 2024. {ax('2401.15077')}"),
 ("sequoia", f"Chen et al. *Sequoia: Scalable and Robust Speculative Decoding.* NeurIPS 2024. {ax('2402.12374')}"),
 ("blockverif", f"Sun et al. *Block Verification Accelerates Speculative Decoding.* ICLR 2025. {ax('2403.10444')}"),
 ("specdecpp", f"Huang et al. *SpecDec++: Boosting Speculative Decoding via Adaptive Candidate Lengths.* COLM 2025. {ax('2405.19715')}"),
 ("eagle2", f"Li, Wei, Zhang, Zhang. *EAGLE-2: Faster Inference of Language Models with Dynamic Draft Trees.* EMNLP 2024. {ax('2406.16858')}"),
 ("suffix", f"Oliaro et al. *SuffixDecoding: Extreme Speculative Decoding for Emerging AI Applications.* NeurIPS 2025. {ax('2411.04975')}"),
 ("eagle3", f"Li, Wei, Zhang, Zhang. *EAGLE-3: Scaling up Inference Acceleration of Large Language Models via Training-Time Test.* NeurIPS 2025. {ax('2503.01840')}"),
 ("traversal", f"Weng et al. *Traversal Verification for Speculative Tree Decoding.* NeurIPS 2025. {ax('2505.12398')}"),
 ("dflash", f"Chen et al. *DFlash: Block Diffusion for Flash Speculative Decoding.* ICML 2026. {ax('2602.06036')}"),
 ("jetspec", f"*JetSpec.* Preprint, 2026. {ax('2606.18394')}"),
 ("dspark", f"*DSpark.* Preprint, 2026. {ax('2607.05147')}"),
]
GROUPS["Independent evaluations of lossy methods"] = [
 ("xia26", f"Xia, Ribar, Balanca. *A Practical Investigation of Training-free Relaxed Speculative Decoding.* Preprint, 2026. {ax('2607.08690')}"),
 ("wangzhou", f"Wang, Zhou, Li et al. *Revisiting Lossy Verification in Speculative Decoding: Mechanisms, Trade-offs, and Failure Modes.* Preprint, 2026. {ax('2607.26627')}"),
 ("secure", f"Zhang, Wang, Gong, Yang. *Secure Speculative Decoding for Large Language Models.* IEEE S&P 2027. {ax('2610.08678')}"),
 ("wangxu", f"Wang, Xu, Gu, Zhang. *Acceptance Is Not Speed: Length Inflation in Training-Free Lossy Speculative Decoding.* Preprint, 2026. {ax('2610.23818')}"),
]
GROUPS["Benchmarks and surveys (exact methods, efficiency)"] = [
 ("specbench", f"Xia et al. *Unlocking Efficiency in Large Language Model Inference: A Comprehensive Survey of Speculative Decoding* (Spec-Bench). Findings of ACL 2024. {ax('2401.07851')}"),
 ("vllm", f"Liu et al. *Speculative Decoding: Performance or Illusion?* Preprint, 2026. {ax('2601.11580')}"),
 ("mmspec", f"Shen et al. *MMSpec* (vision-language models). Preprint, 2026. {ax('2603.14989')}"),
 ("speedbench", f"Abramovich et al. *SPEED-Bench: A Unified and Diverse Benchmark for Speculative Decoding.* ICML 2026. {ax('2604.09557')}"),
 ("survey", f"Li et al. *Is Multimodal Speculative Decoding Ready for Diffusion-Based Parallel Drafting? A Survey and Empirical Diagnosis.* Preprint, 2026. {ax('2608.20743')}"),
]
GROUPS["Theory of the trade-off"] = [
 ("yin", f"Yin, Chen, Huang, Wang. *A Theoretical Perspective for Speculative Decoding Algorithm.* NeurIPS 2024. {ax('2411.00841')}"),
 ("sharma", f"Sharma. *When Is a Draft Accepted? A Theory of Acceptance in Speculative Decoding.* Preprint, 2026. {ax('2606.30265')}"),
]
GROUPS["Instruments from neighbouring work"] = [
 ("mauve", f"Pillutla, Swayamdipta, Zellers, Thickstun, Welleck, Choi, Harchaoui. *MAUVE: Measuring the Gap Between Neural Text and Human Text using Divergence Frontiers.* NeurIPS 2021. {ax('2102.01454')}"),
 ("dutta", f"Dutta, Krishnan, Kwatra, Ramjee. *Accuracy is Not All You Need.* NeurIPS 2024. {ax('2407.09141')}"),
 ("meek", f"Meek, Sprejer, Arcuschin, Brockmeier, Basart. *Measuring Chain-of-Thought Monitorability Through Faithfulness and Verbosity.* Preprint, 2025. {ax('2510.27378')}"),
 ("gorbett", f"Gorbett, Jana. *Cross-Model Disagreement as a Label-Free Correctness Signal.* Preprint, 2026. {ax('2603.25450')}"),
 ("mahmoud", f"Mahmoud. *Acceptance Dynamics Across Cognitive Domains in Speculative Decoding.* Preprint, 2026. {ax('2604.14682')}"),
 ("probing", "Zhang, Zhang, Shmatikov. *Speculative Probing: LLM Monitoring at Speculative-Decoding Cost.* Findings of EMNLP 2026. [PDF](https://aclanthology.org/2026.findings-emnlp.1239.pdf)"),
 ("koziev", f"Koziev et al. *Evaluating Losslessness in Speculative Decoding Under Finite-Precision Inference.* Preprint, 2026. {ax('2609.15504')}"),
 ("du", f"Du et al. *Greedy Decoding Is Not Precision-Invariant: Cross-Precision Output Divergence in LLM Inference.* TMLR 2026. {ax('2609.26621')}"),
]

NUM = {}

def c(*keys):
    return "[" + ", ".join(str(x) for x in sorted(NUM[k] for k in keys)) + "]"

# ---------------------------------------------------------------- method rows: T W S O L A C Sa X
F, H, B, _ = "●", "◐", "○", ""
RULES = [
 ("Top-$k$ and margin rules", "2018, 2023", ("stern", "specdec"), [F, F, F, H, _, _, _, _, _]),
 ("Lenience", "ICML 2023", ("lev",), [F, _, _, _, _, B, _, _, _]),
 ("BiLD", "NeurIPS 2023", ("bild",), [_, F, F, H, _, _, _, _, _]),
 ("Mentored decoding", "blog, 2023", ("mentored",), [_, F, F, H, _, B, _, _, _]),
 ("Speculative contrastive decoding", "preprint, 2023", ("scd",), [H, _, F, F, _, _, _, _, F]),
 ("Lenience functions (DistillSpec)", "ICLR 2024", ("distillspec",), [_, F, F, H, _, _, _, _, _]),
 ("Typical acceptance (Medusa)", "ICML 2024", ("medusa",), [F, _, _, H, _, _, _, _, _]),
 ("Speculative cascades", "ICLR 2025", ("cascades",), [_, F, F, H, _, B, _, _, _]),
 ("Fuzzy SD", "Findings ACL 2025", ("fsd",), [_, F, F, _, _, B, _, _, _]),
 ("CoS (speculative ensemble)", "preprint, 2025", ("cos",), [_, F, _, _, _, B, _, _, _]),
 ("Reflective verification", "preprint, 2025", ("reflect",), [F, F, F, _, _, _, _, _, _]),
 ("AASD", "EMNLP 2025", ("aasd",), [F, F, F, _, _, _, _, _, _]),
 ("EARS", "preprint, 2025", ("ears",), [F, F, F, _, _, _, _, _, _]),
 ("Entropy-aware token rejection", "preprint, 2025", ("easd",), [_, F, F, H, _, _, _, _, H]),
 ("MARS", "Findings ACL 2026", ("mars",), [F, F, F, F, _, H, _, _, H]),
 ("CACTUS", "ICLR 2026", ("cactus",), [F, F, F, _, _, B, _, _, _]),
 ("DIVERSED", "AISTATS 2026", ("diversed",), [F, _, F, H, _, B, _, _, _]),
 ("Calibrated SD", "preprint, 2026", ("csd",), [F, F, F, H, _, _, _, _, H]),
 ("LinguaSpec", "Findings ACL 2026", ("linguaspec",), [F, F, F, _, _, _, _, _, H]),
 ("Approximate SD (ASD)", "preprint, 2026", ("asd",), [F, F, F, H, H, F, _, _, _]),
 ("AdaptiveSpec", "workshop, 2026", ("adaptivespec",), [F, F, F, _, _, _, _, _, _]),
 ("Hibana (relaxed acceptance)", "preprint, 2026", ("hibana",), [F, H, F, _, H, B, _, _, _]),
]
JUDGES = [
 ("Judge Decoding", "ICLR 2025", ("judge",), [F, F, F, F, _, _, _, _, H]),
 ("SPRINTER", "preprint, 2025", ("sprinter",), [H, F, F, F, _, B, _, _, _]),
 ("AutoJudge", "NeurIPS 2025", ("autojudge",), [F, F, F, H, _, H, _, _, H]),
 ("Pivot-aware SD", "workshop, 2025", ("pad",), [_, F, F, _, _, _, _, _, H]),
 ("SelfJudge", "ICML 2026", ("selfjudge",), [F, F, F, H, _, _, _, _, H]),
 ("FLy", "ICLR 2026", ("fly",), [F, F, F, _, _, _, _, _, _]),
 ("JuDi", "preprint, 2026", ("judi",), [F, F, F, _, _, _, _, _, H]),
 ("TriSpec", "preprint, 2026", ("trispec",), [F, F, F, F, _, B, _, _, H]),
 ("Look Before You Leap", "EACL 2026", ("lbyl",), [_, F, F, _, H, _, _, _, _]),
 ("WISV", "preprint, 2026", ("wisv",), [F, H, F, _, _, _, _, _, _]),
 ("CoSpec", "preprint, 2026", ("cospec",), [F, F, F, F, _, _, _, _, H]),
]
STEPS = [
 ("Co-LLM", "ACL 2024", ("collm",), [_, _, F, _, _, _, _, _, _]),
 ("RSD", "ICML 2025", ("rsd",), [_, _, F, _, _, _, _, _, _]),
 ("CITER", "COLM 2025", ("citer",), [_, H, F, _, _, _, _, _, _]),
 ("CoSD", "ICML 2025", ("cosd",), [F, F, F, _, _, _, _, _, _]),
 ("SpecReason", "NeurIPS 2025", ("specreason",), [_, F, F, _, _, _, _, _, _]),
 ("Speculative Thinking", "COLM 2025", ("specthinking",), [_, _, F, _, F, _, _, _, _]),
 ("SpecSearch", "ICML 2025", ("specsearch",), [_, F, F, _, _, _, _, _, _]),
 ("R2R", "NeurIPS 2025", ("r2r",), [_, F, F, _, F, _, _, _, H]),
 ("Lookahead Reasoning", "NeurIPS 2025", ("lookahead",), [_, F, F, _, _, _, _, _, _]),
 ("SpecCoT", "Findings EMNLP 2025", ("speccot",), [_, F, F, _, _, _, _, _, _]),
 ("SSR", "preprint, 2025", ("ssr",), [_, F, F, _, _, _, _, _, H]),
 ("GSI", "ICLR 2026", ("gsi",), [F, F, F, _, _, B, _, _, _]),
 ("SPECS", "NeurIPS 2026", ("specs",), [_, F, F, _, _, B, _, _, _]),
 ("SCoT", "Findings ACL 2026", ("scot",), [_, F, F, _, _, _, _, _, _]),
 ("ConfSpec", "ACL 2026", ("confspec",), [_, F, F, _, _, _, _, _, _]),
 ("SemanticSpec", "preprint, 2026", ("semanticspec",), [_, F, F, _, F, _, _, _, H]),
 ("SpecGuard", "preprint, 2026", ("specguard",), [_, F, F, _, _, _, _, _, _]),
 ("RelayGen", "preprint, 2026", ("relaygen",), [_, F, F, _, _, H, _, _, _]),
 ("RelayLLM, PyroDash", "preprints, 2026", ("relayllm", "pyrodash"), [_, H, F, _, _, _, _, _, _]),
 ("RLM-Cascade", "preprint, 2026", ("rlmcascade",), [F, F, F, _, _, _, _, _, _]),
]
def reorder(group, rows):
    d = dict(GROUPS[group]); order = []
    for r in rows:
        for k in r[2]:
            if k not in order:
                order.append(k)
    assert set(order) == set(d), (group, set(order) ^ set(d))
    GROUPS[group] = [(k, d[k]) for k in order]

reorder("Methods: a rule on the two distributions (token level)", RULES)
reorder("Methods: judges and learned verifiers", JUDGES)
reorder("Methods: reasoning steps, thoughts, routing", STEPS)
n = 0
for g, items in GROUPS.items():
    for k, _unused in items:
        n += 1
        assert k not in NUM, k
        NUM[k] = n
TOTAL = n

HEAD = "| Method | Venue | Tokens kept | Wall-clock | Task score | Open-ended text | Length | vs. target's answer | What changed | Safety | Which tokens |\n|---|---|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|\n"

def table(rows):
    s = HEAD
    for name, venue, keys, cells in rows:
        s += f"| {name} {c(*keys)} | {venue} | " + " | ".join(cells) + " |\n"
    return s

ALL = RULES + JUDGES + STEPS
COLS = ["tokens kept", "wall-clock", "task score", "open-ended text", "length", "vs. target's answer", "what changed", "safety", "which tokens"]
def count(i, syms):
    return sum(1 for r in ALL if r[3][i] in syms)
NM = len(ALL)

out = []
w = out.append
w(f"""# Lossy speculative decoding: what has been measured, and what has not

**Thesis.** {NM} lossy methods for text are listed below ({NM + 2} papers). Almost all report *a speed* and *a task score*, and the
token-level ones *how many draft tokens are kept*. What the relaxation does to **the answer itself** is measured by a handful of
them, each in its own way, and never the same way twice: is it the answer the target would have given, how long
is it, what changed in it, which accepted tokens caused the change. The independent comparisons are four
studies of 2026 with different rules, tasks and metrics. There is no shared benchmark.

State of the literature: end of November 2026. Numbers in brackets refer to the reference list. Exact
methods (EAGLE, block drafters and others) are in §1e: they are the baselines, not rows of the coverage tables.

Legend: ● measured · ◐ partly (one figure, a small sample, an automatic overlap score, or a training signal
only) · ○ formal bound on the distance to the target, not measured on answers · blank: not found in what was
read (not a proof of absence).

## 1. What each method's own paper measures

**Columns.** *Open-ended text*: ● judged by people or by an LLM judge, ◐ scored only by an automatic
measure such as BLEU or ROUGE, or shown in a single figure.
*vs. target's answer*: the lossy output is compared with what the target writes for the same prompt. *What
changed*: content or style of the difference. *Which tokens*: which accepted tokens the relaxation let through,
and why.

### 1a. A rule on the two distributions (token level, mostly training-free)

{table(RULES)}
### 1b. Judges and learned verifiers

{table(JUDGES)}
### 1c. Reasoning steps, thoughts and routing

Here the unit is a step or a segment, or the large model is not run on what is accepted.

{table(STEPS)}
**Count over the {NM} rows** (● or ◐): task score {count(2, (F, H))}, wall-clock {count(1, (F, H))}, tokens kept {count(0, (F, H))};
open-ended text {count(3, (F, H))}, of which scored by an LLM judge {count(3, (F,))} and by people 0; length {count(4, (F, H))}; compared with the target's
answer {count(5, (F, H))}; what changed {count(6, (F, H))}; safety {count(7, (F, H))}; which tokens {count(8, (F, H))}. Formal bound only (○): {count(5, (B,))}.

### 1d. Other outputs, for contrast

| Method | Output | Task or perceptual score | Distribution-level metric | Human rating | Bound |
|---|---|:-:|:-:|:-:|:-:|
| LANTERN {c('lantern')}, LANTERN++ {c('lanternpp')} | images | ● | ● FID; precision and recall in {c('lantern')} | | ○ per step |
| GSD {c('gsd')} | images | ● | ● FID | | |
| COOL-SD {c('coolsd')} | images | ● | ● FID | | ○ whole sequence |
| VADUSA {c('vadusa')} | speech | ● word error rate | | | |
| Speech SD {c('speechsd')}, PCG {c('pcg')} | speech | ● word error rate | | ● listening panel | ○ per group {c('pcg')} |
| Spec-VLA {c('specvla')} | robot actions | ● success rate | | | |
| LVSpec {c('lvspec')} | text about video | ● | | | |

Image papers report a distance between *sets of outputs* as a matter of course, and it is there that the cost
shows (recall 0.56 → 0.45 in {c('lantern')}). Text papers have no equivalent habit.

### 1e. The exact methods underneath

Exact methods change the drafter or the bookkeeping, never the output distribution, so they are not rows of
§1a–c. They are the baseline a lossy rule must beat, and increasingly the drafter it runs on.

| Exact method | What it changes | Reported by its authors, one request at a time | Lossy methods built on it, or compared with it |
|---|---|---|---|
| The exact rule {c('lev', 'chen')} | accept with probability min(1, p/q), else resample from the residual | 2–3× | what every rule of §1 relaxes |
| Separate small drafter; distilled {c('distillspec')} | an independent small model | 1.9× in the EAGLE tables | drafter of most lossy papers (Judge Decoding, AutoJudge, FLy, fuzzy SD, CACTUS, cascades, Calibrated SD, CoSpec) and of all four studies of §2 |
| **EAGLE, EAGLE-2, EAGLE-3** {c('eagle', 'eagle2', 'eagle3')} | a one-layer head fed by the target's hidden states; a draft tree rebuilt each round | 3.07× → 4.26× → 5.58× on a 13B chat model; 3.02× when measured by Spec-Bench | drafter under MARS, AdaptiveSpec, LinguaSpec, EARS, TriSpec and ASD; baseline of CoSpec; one model pair in {c('wangzhou')}. In FLy's own table EAGLE-3 is faster than FLy on one 70B model (3.83× against 2.63×) |
| Medusa heads {c('medusa')} | independent heads on the target; exact only with greedy decoding | 1.4–2.1× when measured by others | origin of typical acceptance; one drafter of ASD |
| Block drafters: DFlash, JetSpec, DSpark {c('dflash', 'jetspec', 'dspark')} | the whole draft in one pass | 4.9× on average; up to 9.6× on mathematics | DSpark drafters in ASD; the FLy option of vLLM is documented with DSpark and built-in heads |
| Lookups: prompt lookup, REST, SuffixDecoding {c('pld', 'rest', 'suffix')} | no drafter model | up to 5.3× on repetitive workloads | AASD relaxes a lookup drafter; the token-level baseline of Lookahead Reasoning |
| Better exact verification: SpecTr, Sequoia, block and traversal verification {c('spectr', 'sequoia', 'blockverif', 'traversal')} | more tokens per call from the same draft | +5–8% for block verification | ASD's prefix selection is its lossy counterpart |
| Adaptive draft length: SpecDec++ {c('specdecpp')} | when to stop drafting | +7–11% | {c('xia26')} finds draft length matters as much as relaxation |

Two consequences for the gap. First, a lossy rule should be compared with the best exact method on the same
drafter, and many method papers compare only with a separate small drafter at a fixed draft length. Second, relaxation behaves differently
on head drafters: on EAGLE-3 "per-token acceptance collapses with draft depth, to below 10% by depths 7–9" {c('adaptivespec')},
and drafting heads are "unsuited to relaxed spec-dec, precisely due to the fact that they are weak general
language models" {c('xia26')}. In §2, {c('wangzhou')} includes EAGLE-3 pairs and {c('xia26')} a model with built-in drafting heads.

## 2. Independent evaluations and benchmarks

| Study | Rules compared | Tasks | Tokens kept | Time per answer | Task score | Open-ended | Length | vs. target's answer | What changed | Safety | Which tokens | Code |
|---|---|---|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| Xia, Ribar, Balanca {c('xia26')} | 6: CACTUS, mentored, fuzzy, cascade, ensemble, contrastive | AIME24, GPQA, LiveCodeBench | ● | ● | ● | | ● | | ◐ | | | ● |
| Wang, Zhou et al. {c('wangzhou')} | 7: lenience, CoS, DIVERSED, fuzzy, AutoJudge, typical acceptance, cascade | MATH, MBPP+, INCLUDE, BFCL | ● | ◐ | ● | | | | | | ◐ | ● |
| Wang, Xu, Gu, Zhang {c('wangxu')} | 5: CACTUS, mentored, fuzzy, two cascade rules; 12 model pairs | GSM8K, AIME24, HumanEval, LiveCodeBench, MT-Bench, LongBench-v2 | ● | ● | ● | ◐ | ● | | ◐ | | ◐ | ● |
| Zhang et al. {c('secure')} | 6: additive lenience, BiLD, cascade, fuzzy, FLy, MARS | HumanEval, GSM8K, jailbreak, prompt injection | ● | ◐ | ● | | | | | ● | ◐ | ● |
| Spec-Bench {c('specbench')}, SPEED-Bench {c('speedbench')}, MMSpec {c('mmspec')}, vLLM study {c('vllm')} | exact methods only | chat, code, maths, RAG… | ● | ● | | | | | | | | ● |

- **Coverage.** Of the {NM} methods of §1, fuzzy SD and cascades are in all four studies; CACTUS, mentored
  decoding and the ensemble rule (CoS) in two; lenience, DIVERSED, typical acceptance, AutoJudge, FLy, BiLD,
  MARS and contrastive decoding in one. The other {NM - 13} are evaluated only by their authors, or as a
  baseline in a competitor's paper. No study covers a step-level method.
- **Closest to the gap: {c('wangxu')}.** Answers are 1.54× longer at the loosest settings, the extra text is
  reasoning, and tokens accepted only by relaxation have low target probability. It compares aggregates, not
  answers.
- **No benchmark.** {c('specbench', 'speedbench', 'mmspec', 'vllm')} contain exact methods and speed only. A 2026 survey asks for a shared one {c('survey')}.

## 3. Who has looked at the answer, and how

Every measurement beyond tokens, speed and task score found in the {NM} papers and four studies:

| What | Who | How | Limit |
|---|---|---|---|
| Is the output the target's output? | ASD {c('asd')} | share of outputs whose text differs from exact greedy decoding: above 95% on GSM8K and MATH-500 | string identity only; says nothing about *how* they differ |
| | MARS {c('mars')} | defines a "Precision" of agreement with plain decoding | values not found in the text read |
| | AutoJudge {c('autojudge')} | LLM-judged equivalence with the target's answer, as mining label; over 70% of mismatches change a creative-writing answer | a training signal, not an evaluation of the method |
| | RelayGen {c('relaygen')} | small model's final answers equal the large model's in 727 of 728 cases | answer stage only |
| How long is it? | {c('wangxu')}, {c('xia26')}; R2R {c('r2r')}, SemanticSpec {c('semanticspec')}, Speculative Thinking {c('specthinking')} | mean completion length | token-level method papers almost never report it |
| What changed? | {c('wangxu')} | extra text is reasoning; repeated passages counted | aggregates |
| Which tokens were let through? | contrastive decoding {c('scd')} | rejected tokens are sentence starts, numbers, named entities | a rule that changes the target on purpose |
| | Calibrated SD {c('csd')} | 100 accepted tokens sorted into four groups: formatting, punctuation, synonyms, connectives | one sample of 100 |
| | CoSpec {c('cospec')} | mismatches split into draft better, target better, both right, both wrong | categories of outcome, not of token |
| | MARS {c('mars')}, TriSpec {c('trispec')}, {c('wangxu')} | probability or margin of accepted tokens | no link to the outcome |
| Is it still safe? | {c('secure')} only | jailbreak and prompt-injection benchmarks | six rules, greedy decoding |
| Do people prefer it? | nobody, for text | listening panels exist for speech {c('speechsd', 'pcg')}, preference votes for images in 2018 {c('stern')} | LLM judges only, in {count(3, (F,))} papers |

## 4. Instruments that exist elsewhere and were not applied here

| Instrument | Where it comes from | What it showed there | Applied to lossy text SD |
|---|---|---|---|
| **Flips** and KL to the baseline model {c('dutta')} | model compression | accuracy within 0–2% while up to 13.6% of answers flip | no |
| Distance between two *sets of texts* (MAUVE {c('mauve')}) | evaluation of decoding algorithms | — | once {c('scd')}, against human text, not against the target's text |
| Sequence-level TV bound for a relaxed rule {c('coolsd')} | image SD | relaxing early positions costs less than late ones | no |
| Chain-of-thought monitorability {c('meek')} | reasoning models | a trace can look faithful and still be hard to monitor | no: hybrid traces of §1c |
| Noise floor: exact SD and plain decoding do not reproduce themselves {c('vllm', 'koziev', 'du')} | numerics, batching | 49–100% of prompts diverge between two 16-bit formats | needed by any paired comparison |
| Token-level signals: counterfactual importance {c('autojudge', 'pad', 'r2r')}, drafter–target divergence {c('judi', 'gorbett')}, acceptance by domain {c('mahmoud')}, probes on the drafting head {c('probing')}, token role {c('linguaspec')} | lossy SD itself, uncertainty estimation | each built to accept more tokens or to monitor | never used to explain what another rule accepted |

## 5. The gap, in four lines

1. **Answer-level fidelity.** For the same prompt, does the lossy system give the target's answer? Four papers
   touch it (§3), with four incompatible measures. The one that measures string identity finds that more than
   95% of outputs differ, so identity is the wrong question: what is missing is the *kind* of difference
   (final answer flipped, content, length, style), against the noise floor of the exact method.
2. **Explanation of the choices.** Which tokens were accepted only because of the relaxation, and which of
   them changed the outcome. Five papers describe accepted tokens (§3); none links them to the outcome, and
   none does it for a rule other than its own.
3. **Open-ended text.** {count(3, (F,))} of {NM} method papers use an LLM judge, mostly one MT-Bench score; none uses human
   raters. One comparison study includes it {c('wangxu')}; another excludes it explicitly {c('wangzhou')}.
4. **One harness.** {NM} methods, four studies, thirteen methods ever compared by someone other than their
   authors, no leaderboard.

The authors say so themselves:

- {c('wangzhou')}: "our evaluation excludes open-ended generation and dialogue".
- {c('wangxu')}: "accepted tokens per round alone is an unreliable measure of decoding speed under relaxed
  verification. Completion length and verifier rounds must also be reported".
- {c('xia26')}: existing works "often neglect the impact of overall generation length on speed-up".
- {c('secure')}: lossy methods "are still primarily evaluated through the efficiency–utility trade-off".
- {c('asd')}: "token mismatch is only an imperfect proxy for task quality."
- A reviewer of {c('judge')}: "less binary (correct vs incorrect) metrics like reward model scores or chatbot ELO
  scores … the writing style of models is more important in that setting."
- {c('survey')}: "A shared benchmark should span architectures, modalities, input lengths, task uncertainty, output
  lengths, batch sizes, hardware, and backends."

## References
""")
for g, items in GROUPS.items():
    w(f"\n**{g}**\n\n")
    for k, t in items:
        w(f"{NUM[k]}. {t}\n")

w(f"""
---

**How the list was built.** Candidates were harvested from the related-work sections and method tables of
{c('wangzhou', 'secure', 'asd', 'adaptivespec', 'cospec')}, from a community list of speculative decoding papers (its section on relaxed and lossy
acceptance), from the research notes of this guide, and from keyword searches. Every candidate confirmed as
lossy was then read with one fixed questionnaire, which is the set of columns of §1.

**How far each paper was read.** The reading tool returns the first part of a paper verbatim and a summary of
the rest. Cells that rest on the summary are the least certain; this concerns mainly the blank cells of the
2026 preprints. {c('linguaspec', 'lbyl', 'speccot', 'probing')} were read from the PDF, first pages and results only.
{c('relayllm', 'pyrodash')}, {c('meek', 'koziev', 'du', 'dutta')} at abstract level. The cells of {c('cos')} and {c('wisv')} are the weakest.

**Found and left out.** Not lossy, or not established as lossy from what was read: S⁴C (arXiv 2506.14158),
list-level distribution coupling (arXiv 2506.05632), HiSpec, Speculative Jacobi Decoding. Lossy but not read:
*Aggressive Speculative Decoding for Efficient CoT Reasoning* (2026, journal), SAIL (2026), GlimpRouter
(Findings of ACL 2026), GAD++ (2022), Hydra's use of typical acceptance, and for other outputs VVS, HeiSD,
KERV, CASCADE, MuLo-SD, Spatial SD and a self-speculative method for speech recognition. Systems and agent-level
speculation (TokenRouter, SpecAgent, Vanguard) are outside the scope.
""")

open(sys.argv[1], "w", encoding="utf-8").write("".join(out))
print("methods:", NM, "references:", TOTAL)
for i, name in enumerate(COLS):
    print(f"  {name}: full {count(i, (F,))}, partial {count(i, (H,))}, bound {count(i, (B,))}")
