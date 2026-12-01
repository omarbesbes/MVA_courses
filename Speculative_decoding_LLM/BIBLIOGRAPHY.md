# Lossy speculative decoding: what has been measured, and what has not

**Thesis.** Lossy speculative decoding is evaluated by *how many draft tokens are kept* and by *a task score*.
Almost nobody measures what the relaxation does to **the answer itself** (is it the answer the target would
have given, how long is it, what changed in it), and nobody explains **which accepted tokens caused the
change**. The comparisons that exist are three disjoint 2026 preprints; there is no shared benchmark.

State of the literature: November 2026. Numbers in brackets refer to the reference list at the end.

Legend: ● measured · ◐ partly, or only as a training signal · ○ formal bound per position, not measured on
answers · blank: not found in the paper's abstract and main results (not a proof of absence).

## 1. What each method's own paper measures

| | Method | Tokens kept per round | Wall-clock | Task score | Open-ended text | Answer length | Answer vs. the target's own answer | What changed (style, content) | Safety | Which tokens were relaxed, and why |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| **Rules on p, q** | Lenience [1] | ● | | | | | ○ | | | |
| | Typical acceptance [2] | ● | | | ◐ | | | | | |
| | BiLD [3] | | ● | ● | | | | | | |
| | Mentored decoding [4] | | ● | ● | | | ○ | | | |
| | Fuzzy SD [5] | | ● | ● | | | ○ | | | |
| | Speculative cascades [6] | | ● | ● | | | ○ | | | |
| | CACTUS [7] | ● | ● | ● | | | ○ | | | |
| | DIVERSED [8] | ● | | ● | | | ○ | | | |
| **Judges** | Judge Decoding [9] | ● | ● | ● | ● | | | | | ◐ |
| | AutoJudge [10] | ● | ● | ● | | | | | | ◐ |
| | SelfJudge [11] | ● | ● | ● | ◐ | | | | | ◐ |
| | FLy [12] | ● | ● | ● | | | | | | |
| | Pivot-aware SD [13] | | ● | ● | | | | | | ◐ |
| | JuDi [14] | ● | ● | ● | | | | | | ◐ |
| | CoSpec [41] | ● | ● | ● | | | | | | ◐ |
| **Steps, routing** | RSD [15] | | | ● | | | | | | |
| | SpecReason [16] | | ● | ● | | | | | | |
| | Lookahead Reasoning [17] | | ● | ● | | | | | | |
| | R2R [18] | | ● | ● | | ● | | | | ◐ |

Reading: the three left columns are full, the five right columns are almost empty. The ○ are per-position
guarantees (a cap, a KL or TV bound, a named surrogate distribution); none is checked on whole answers. The ◐
in the last column are *training labels* (which mismatches matter), never an analysis of what a rule let through.

## 2. Independent evaluations and benchmarks

| Study | Rules compared | Tasks | Tokens per round | Time per answer | Task score | Open-ended | Length | vs. target's answer | What changed | Safety | Which tokens | Code |
|---|---|---|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| Xia, Ribar, Balanca [19] | 6: CACTUS, mentored, fuzzy, cascade, ensemble, contrastive | AIME24, GPQA, LiveCodeBench | ● | ● | ● | | ● | | ◐ | | | ● |
| Wang, Zhou et al. [20] | 7: lenience, CoS, DIVERSED, fuzzy, AutoJudge, typical acceptance, cascade | MATH, MBPP+, INCLUDE, BFCL | ● | ◐ | ● | | | | | | ◐ | ● |
| Wang, Xu, Gu, Zhang [21] | 5: CACTUS, mentored, fuzzy, two cascade rules; 12 model pairs | GSM8K, AIME24, HumanEval, LiveCodeBench, MT-Bench, LongBench-v2 | ● | ● | ● | ◐ | ● | | ◐ | | ◐ | ● |
| Zhang et al. [22] | 6: additive, BiLD, cascade, fuzzy, FLy, MARS | HumanEval, GSM8K, jailbreak, prompt injection | ● | ◐ | ● | | | | | ● | ◐ | ● |
| Spec-Bench [23], SPEED-Bench [24], MMSpec [25], vLLM study [26] | exact methods only | chat, code, maths, RAG… | ● | ● | | | | | | | | ● |

- **Closest to the gap: [21].** It measures length (answers 1.54× longer at the loosest settings), finds that the
  extra text is reasoning, and that tokens accepted only by relaxation have low target probability. It still
  compares aggregates, not answers: no agreement rate, no similarity, no account of style; open-ended text is one
  judge's first-turn score on MT-Bench.
- **Coverage is disjoint.** Fuzzy SD and cascades appear in all four studies; typical acceptance, AutoJudge,
  FLy and BiLD in one each; Judge Decoding, SelfJudge, pivot-aware SD, JuDi and every step-level method
  [15–18] in none.
- **No benchmark.** [23–26] contain exact methods and speed only. A 2026 survey asks for a shared one [27].

## 3. Instruments that exist elsewhere and were not applied here

| Instrument | Where it comes from | What it showed there | Applied to lossy text SD |
|---|---|---|---|
| **Flips** and KL to the baseline model [31] | model compression | accuracy within 0–2% while up to 13.6% of answers flip | no |
| Distance between two *sets of texts* (MAUVE [32]); FID and recall for images | decoding algorithms; image SD already reports FID and recall [34] | diversity falls where alignment scores do not move | no |
| Sequence-level TV bound for a relaxed rule [29] | image SD | relaxing early positions costs less than late ones | no |
| Chain-of-thought monitorability [33] | reasoning models | a trace can look faithful and still be hard to monitor | no: hybrid traces of [15–18] |
| Noise floor: exact SD and plain decoding do not reproduce themselves [26, 39, 40] | numerics, batching | 49–100% of prompts diverge between two 16-bit formats | needed by any paired comparison |
| Token-level signals: counterfactual importance [10, 13, 18], drafter–target divergence [14, 35], acceptance by domain [36], probes on the drafting head [37], token role [38] | lossy SD itself, uncertainty estimation | each built to accept more tokens or to monitor | never used to explain what a rule accepted |

## 4. The gap, in four lines

1. **Answer-level fidelity.** For the same prompt, does the lossy system give the target's answer? Flip rate,
   length, content and style of the difference, measured against the noise floor of the exact method. Absent
   from §1 and §2 except length in [19, 21].
2. **Explanation of the choices.** Which tokens were accepted only because of the relaxation, what they are
   (position, role, target probability), and which of them changed the outcome. Pieces exist as training
   labels [10, 13] and as aggregates [21, 22]; no causal account.
3. **Open-ended text.** Excluded, or reduced to one automatic score: MT-Bench with an LLM judge in [9, 21], one
   figure in [2], a consistency score on summaries in [11]. No human evaluation.
4. **One harness.** Four families (§1), four studies with different rules, drafters, tasks and metrics (§2),
   no leaderboard.

The authors say so themselves:

- [20]: "our evaluation excludes open-ended generation and dialogue".
- [21]: "accepted tokens per round alone is an unreliable measure of decoding speed under relaxed verification.
  Completion length and verifier rounds must also be reported".
- [19]: existing works "often neglect the impact of overall generation length on speed-up".
- [22]: lossy methods "are still primarily evaluated through the efficiency–utility trade-off".
- A reviewer of [9]: "less binary (correct vs incorrect) metrics like reward model scores or chatbot ELO scores
  … the writing style of models is more important in that setting."
- [27]: "A shared benchmark should span architectures, modalities, input lengths, task uncertainty, output
  lengths, batch sizes, hardware, and backends."

## References

**Methods: a rule on the two distributions**

1. Leviathan, Kalman, Matias. *Fast Inference from Transformers via Speculative Decoding.* ICML 2023 (lenience: App. A.5). [arXiv 2211.17192](https://arxiv.org/abs/2211.17192)
2. Cai et al. *Medusa: Simple LLM Inference Acceleration Framework with Multiple Decoding Heads.* ICML 2024 (typical acceptance: §2.3.1). [arXiv 2401.10774](https://arxiv.org/abs/2401.10774)
3. Kim et al. *Speculative Decoding with Big Little Decoder.* NeurIPS 2023. [arXiv 2302.07863](https://arxiv.org/abs/2302.07863)
4. Tran-Thien. *An Optimal Lossy Variant of Speculative Decoding.* Blog post with proof, 2023 (not peer-reviewed). [link](https://vivien000.github.io/blog/journal/a-provably-optimal-lossy-variant-of-speculative-decoding.html)
5. Holsman, Huang, Dhingra. *Fuzzy Speculative Decoding for a Tunable Accuracy-Runtime Tradeoff.* Findings of ACL 2025. [arXiv 2502.20704](https://arxiv.org/abs/2502.20704)
6. Narasimhan et al. *Faster Cascades via Speculative Decoding.* ICLR 2025. [arXiv 2405.19261](https://arxiv.org/abs/2405.19261)
7. Hao, Mou. *Cactus: Accelerating Auto-Regressive Decoding with Constrained Acceptance Speculative Sampling.* ICLR 2026. [arXiv 2604.04987](https://arxiv.org/abs/2604.04987)
8. Wang, Kasa et al. *DIVERSED: Relaxed Speculative Decoding via Dynamic Ensemble Verification.* AISTATS 2026. [arXiv 2604.07622](https://arxiv.org/abs/2604.07622)

**Methods: judges**

9. Bachmann et al. *Judge Decoding: Faster Speculative Sampling Requires Going Beyond Model Alignment.* ICLR 2025 (oral). [arXiv 2501.19309](https://arxiv.org/abs/2501.19309)
10. Garipov et al. *AutoJudge: Judge Decoding Without Manual Annotation.* NeurIPS 2025. [arXiv 2504.20039](https://arxiv.org/abs/2504.20039)
11. Yoon et al. *SelfJudge: Faster Speculative Decoding via Self-Supervised Judge Verification.* ICML 2026. [arXiv 2510.02329](https://arxiv.org/abs/2510.02329)
12. Li et al. *Training-Free Loosely Speculative Decoding: Accepting Semantically Correct Drafts Beyond Exact Match* (FLy). ICLR 2026. [arXiv 2511.22972](https://arxiv.org/abs/2511.22972)
13. Ziashahabi et al. *Reject Only Critical Tokens: Pivot-Aware Speculative Decoding.* NeurIPS 2025 workshop. [arXiv 2511.00351](https://arxiv.org/abs/2511.00351)
14. Sun et al. *Revisiting Judge Decoding from First Principles via Training-Free Distributional Divergence* (JuDi). Preprint, 2026. [arXiv 2601.04766](https://arxiv.org/abs/2601.04766)

**Methods: reasoning steps and routing**

15. Liao et al. *Reward-Guided Speculative Decoding for Efficient LLM Reasoning.* ICML 2025. [arXiv 2501.19324](https://arxiv.org/abs/2501.19324)
16. Pan et al. *SpecReason: Fast and Accurate Inference-Time Compute via Speculative Reasoning.* NeurIPS 2025. [arXiv 2504.07891](https://arxiv.org/abs/2504.07891)
17. Fu, Ge, Shao, Deng, Zhang. *Scaling Speculative Decoding with Lookahead Reasoning.* NeurIPS 2025. [arXiv 2506.19830](https://arxiv.org/abs/2506.19830)
18. Fu et al. *R2R: Efficiently Navigating Divergent Reasoning Paths with Small-Large Model Token Routing.* NeurIPS 2025. [arXiv 2505.21600](https://arxiv.org/abs/2505.21600)

**Independent evaluations of lossy methods** (all 2026; [19–21] are preprints)

19. Xia, Ribar, Balanca. *A Practical Investigation of Training-free Relaxed Speculative Decoding.* [arXiv 2607.08690](https://arxiv.org/abs/2607.08690)
20. Wang, Zhou, Li et al. *Revisiting Lossy Verification in Speculative Decoding: Mechanisms, Trade-offs, and Failure Modes.* [arXiv 2607.26627](https://arxiv.org/abs/2607.26627)
21. Wang, Xu, Gu, Zhang. *Acceptance Is Not Speed: Length Inflation in Training-Free Lossy Speculative Decoding.* [arXiv 2610.23818](https://arxiv.org/abs/2610.23818)
22. Zhang, Wang, Gong, Yang. *Secure Speculative Decoding for Large Language Models.* IEEE S&P 2027. [arXiv 2610.08678](https://arxiv.org/abs/2610.08678)

**Benchmarks and surveys** (exact methods, efficiency)

23. Xia et al. *Unlocking Efficiency in Large Language Model Inference: A Comprehensive Survey of Speculative Decoding* (Spec-Bench). Findings of ACL 2024. [arXiv 2401.07851](https://arxiv.org/abs/2401.07851)
24. Abramovich et al. *SPEED-Bench: A Unified and Diverse Benchmark for Speculative Decoding.* ICML 2026. [arXiv 2604.09557](https://arxiv.org/abs/2604.09557)
25. Shen et al. *MMSpec* (vision-language models). Preprint, 2026. [arXiv 2603.14989](https://arxiv.org/abs/2603.14989)
26. Liu et al. *Speculative Decoding: Performance or Illusion?* Preprint, 2026. [arXiv 2601.11580](https://arxiv.org/abs/2601.11580)
27. Li et al. *Is Multimodal Speculative Decoding Ready for Diffusion-Based Parallel Drafting? A Survey and Empirical Diagnosis.* Preprint, 2026. [arXiv 2608.20743](https://arxiv.org/abs/2608.20743)

**Theory of the trade-off**

28. Yin, Chen, Huang, Wang. *A Theoretical Perspective for Speculative Decoding Algorithm.* NeurIPS 2024. [arXiv 2411.00841](https://arxiv.org/abs/2411.00841)
29. Li, Zhang, Du, Ji. *Annealed Relaxation of Speculative Decoding for Faster Autoregressive Image Generation* (COOL-SD). AAAI 2026. [arXiv 2601.09212](https://arxiv.org/abs/2601.09212)
30. Sharma. *When Is a Draft Accepted? A Theory of Acceptance in Speculative Decoding.* Preprint, 2026. [arXiv 2606.30265](https://arxiv.org/abs/2606.30265)

**Instruments from neighbouring work**

31. Dutta, Krishnan, Kwatra, Ramjee. *Accuracy is Not All You Need.* NeurIPS 2024. [arXiv 2407.09141](https://arxiv.org/abs/2407.09141)
32. Pillutla, Swayamdipta, Zellers, Thickstun, Welleck, Choi, Harchaoui. *MAUVE: Measuring the Gap Between Neural Text and Human Text using Divergence Frontiers.* NeurIPS 2021. [arXiv 2102.01454](https://arxiv.org/abs/2102.01454)
33. Meek, Sprejer, Arcuschin, Brockmeier, Basart. *Measuring Chain-of-Thought Monitorability Through Faithfulness and Verbosity.* Preprint, 2025. [arXiv 2510.27378](https://arxiv.org/abs/2510.27378)
34. Jang et al. *LANTERN: Accelerating Visual Autoregressive Models with Relaxed Speculative Decoding.* ICLR 2025. [arXiv 2410.03355](https://arxiv.org/abs/2410.03355)
35. Gorbett, Jana. *Cross-Model Disagreement as a Label-Free Correctness Signal.* Preprint, 2026. [arXiv 2603.25450](https://arxiv.org/abs/2603.25450)
36. Mahmoud. *Acceptance Dynamics Across Cognitive Domains in Speculative Decoding.* Preprint, 2026. [arXiv 2604.14682](https://arxiv.org/abs/2604.14682)
37. Zhang, Zhang, Shmatikov. *Speculative Probing: LLM Monitoring at Speculative-Decoding Cost.* Findings of EMNLP 2026. [PDF](https://aclanthology.org/2026.findings-emnlp.1239.pdf)
38. Wang, Huang, Xu, Zhou, Yuan, Qian. *Training-Free Adaptive Speculative Decoding via Linguistic Priors* (LinguaSpec). Findings of ACL 2026. [PDF](https://aclanthology.org/2026.findings-acl.1065.pdf)
39. Koziev et al. *Evaluating Losslessness in Speculative Decoding Under Finite-Precision Inference.* Preprint, 2026. [arXiv 2609.15504](https://arxiv.org/abs/2609.15504)
40. Du et al. *Greedy Decoding Is Not Precision-Invariant: Cross-Precision Output Divergence in LLM Inference.* TMLR 2026. [arXiv 2609.26621](https://arxiv.org/abs/2609.26621)

**Methods: learned acceptance policy** (added after the first version)

41. *Beyond the Target: From Imitation to Collaboration in Speculative Decoding* (CoSpec). Preprint, 2026. [arXiv 2605.24793](https://arxiv.org/abs/2605.24793)

---

How the tables were filled. §1 from the research notes of this guide (`_source/notes/`), which quote each paper.
§2 from a direct reading of [19–22]; for the later sections of [19–21] the reading tool returned a summary, not
the full text, so their blank cells are the least certain. [31, 33, 39, 40] were read at abstract level. [41]
was read once, its later sections as a summary. Other 2026 lossy methods are not in §1 because they were not
read closely enough to fill a row: MARS, AdaptiveSpec, WISV, SemanticSpec, TriSpec, reflective verification. A
blank means "not found in what was read".
