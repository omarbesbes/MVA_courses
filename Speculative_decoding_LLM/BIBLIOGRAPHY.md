# Lossy speculative decoding: what has been measured, and what has not

**Thesis.** 53 lossy methods for text are listed below (55 papers). Almost all report *a speed* and *a task score*, and the
token-level ones *how many draft tokens are kept*. What the relaxation does to **the answer itself** is measured by a handful of
them, each in its own way, and never the same way twice: is it the answer the target would have given, how long
is it, what changed in it, which accepted tokens caused the change. The independent comparisons are four
studies of 2026 with different rules, tasks and metrics. There is no shared benchmark.

State of the literature: end of November 2026. Numbers in brackets refer to the reference list.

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

| Method | Venue | Tokens kept | Wall-clock | Task score | Open-ended text | Length | vs. target's answer | What changed | Safety | Which tokens |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| Top-$k$ and margin rules [1, 2] | 2018, 2023 | ● | ● | ● | ◐ |  |  |  |  |  |
| Lenience [3] | ICML 2023 | ● |  |  |  |  | ○ |  |  |  |
| BiLD [4] | NeurIPS 2023 |  | ● | ● | ◐ |  |  |  |  |  |
| Mentored decoding [5] | blog, 2023 |  | ● | ● | ◐ |  | ○ |  |  |  |
| Speculative contrastive decoding [6] | preprint, 2023 | ◐ |  | ● | ● |  |  |  |  | ● |
| Lenience functions (DistillSpec) [7] | ICLR 2024 |  | ● | ● | ◐ |  |  |  |  |  |
| Typical acceptance (Medusa) [8] | ICML 2024 | ● |  |  | ◐ |  |  |  |  |  |
| Speculative cascades [9] | ICLR 2025 |  | ● | ● | ◐ |  | ○ |  |  |  |
| Fuzzy SD [10] | Findings ACL 2025 |  | ● | ● |  |  | ○ |  |  |  |
| CoS (speculative ensemble) [11] | preprint, 2025 |  | ● |  |  |  | ○ |  |  |  |
| Reflective verification [12] | preprint, 2025 | ● | ● | ● |  |  |  |  |  |  |
| AASD [13] | EMNLP 2025 | ● | ● | ● |  |  |  |  |  |  |
| EARS [14] | preprint, 2025 | ● | ● | ● |  |  |  |  |  |  |
| Entropy-aware token rejection [15] | preprint, 2025 |  | ● | ● | ◐ |  |  |  |  | ◐ |
| MARS [16] | Findings ACL 2026 | ● | ● | ● | ● |  | ◐ |  |  | ◐ |
| CACTUS [17] | ICLR 2026 | ● | ● | ● |  |  | ○ |  |  |  |
| DIVERSED [18] | AISTATS 2026 | ● |  | ● | ◐ |  | ○ |  |  |  |
| Calibrated SD [19] | preprint, 2026 | ● | ● | ● | ◐ |  |  |  |  | ◐ |
| LinguaSpec [20] | Findings ACL 2026 | ● | ● | ● |  |  |  |  |  | ◐ |
| Approximate SD (ASD) [21] | preprint, 2026 | ● | ● | ● | ◐ | ◐ | ● |  |  |  |
| AdaptiveSpec [22] | workshop, 2026 | ● | ● | ● |  |  |  |  |  |  |
| Hibana (relaxed acceptance) [23] | preprint, 2026 | ● | ◐ | ● |  | ◐ | ○ |  |  |  |

### 1b. Judges and learned verifiers

| Method | Venue | Tokens kept | Wall-clock | Task score | Open-ended text | Length | vs. target's answer | What changed | Safety | Which tokens |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| Judge Decoding [24] | ICLR 2025 | ● | ● | ● | ● |  |  |  |  | ◐ |
| SPRINTER [25] | preprint, 2025 | ◐ | ● | ● | ● |  | ○ |  |  |  |
| AutoJudge [26] | NeurIPS 2025 | ● | ● | ● | ◐ |  | ◐ |  |  | ◐ |
| Pivot-aware SD [27] | workshop, 2025 |  | ● | ● |  |  |  |  |  | ◐ |
| SelfJudge [28] | ICML 2026 | ● | ● | ● | ◐ |  |  |  |  | ◐ |
| FLy [29] | ICLR 2026 | ● | ● | ● |  |  |  |  |  |  |
| JuDi [30] | preprint, 2026 | ● | ● | ● |  |  |  |  |  | ◐ |
| TriSpec [31] | preprint, 2026 | ● | ● | ● | ● |  | ○ |  |  | ◐ |
| Look Before You Leap [32] | EACL 2026 |  | ● | ● |  | ◐ |  |  |  |  |
| WISV [33] | preprint, 2026 | ● | ◐ | ● |  |  |  |  |  |  |
| CoSpec [34] | preprint, 2026 | ● | ● | ● | ● |  |  |  |  | ◐ |

### 1c. Reasoning steps, thoughts and routing

Here the unit is a step or a segment, or the large model is not run on what is accepted.

| Method | Venue | Tokens kept | Wall-clock | Task score | Open-ended text | Length | vs. target's answer | What changed | Safety | Which tokens |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| Co-LLM [35] | ACL 2024 |  |  | ● |  |  |  |  |  |  |
| RSD [36] | ICML 2025 |  |  | ● |  |  |  |  |  |  |
| CITER [37] | COLM 2025 |  | ◐ | ● |  |  |  |  |  |  |
| CoSD [38] | ICML 2025 | ● | ● | ● |  |  |  |  |  |  |
| SpecReason [39] | NeurIPS 2025 |  | ● | ● |  |  |  |  |  |  |
| Speculative Thinking [40] | COLM 2025 |  |  | ● |  | ● |  |  |  |  |
| SpecSearch [41] | ICML 2025 |  | ● | ● |  |  |  |  |  |  |
| R2R [42] | NeurIPS 2025 |  | ● | ● |  | ● |  |  |  | ◐ |
| Lookahead Reasoning [43] | NeurIPS 2025 |  | ● | ● |  |  |  |  |  |  |
| SpecCoT [44] | Findings EMNLP 2025 |  | ● | ● |  |  |  |  |  |  |
| SSR [45] | preprint, 2025 |  | ● | ● |  |  |  |  |  | ◐ |
| GSI [46] | ICLR 2026 | ● | ● | ● |  |  | ○ |  |  |  |
| SPECS [47] | NeurIPS 2026 |  | ● | ● |  |  | ○ |  |  |  |
| SCoT [48] | Findings ACL 2026 |  | ● | ● |  |  |  |  |  |  |
| ConfSpec [49] | ACL 2026 |  | ● | ● |  |  |  |  |  |  |
| SemanticSpec [50] | preprint, 2026 |  | ● | ● |  | ● |  |  |  | ◐ |
| SpecGuard [51] | preprint, 2026 |  | ● | ● |  |  |  |  |  |  |
| RelayGen [52] | preprint, 2026 |  | ● | ● |  |  | ◐ |  |  |  |
| RelayLLM, PyroDash [53, 54] | preprints, 2026 |  | ◐ | ● |  |  |  |  |  |  |
| RLM-Cascade [55] | preprint, 2026 | ● | ● | ● |  |  |  |  |  |  |

**Count over the 53 rows** (● or ◐): task score 50, wall-clock 46, tokens kept 27;
open-ended text 18, of which scored by an LLM judge 6 and by people 0; length 6; compared with the target's
answer 4; what changed 0; safety 0; which tokens 15. Formal bound only (○): 12.

### 1d. Other outputs, for contrast

| Method | Output | Task or perceptual score | Distribution-level metric | Human rating | Bound |
|---|---|:-:|:-:|:-:|:-:|
| LANTERN [56], LANTERN++ [58] | images | ● | ● FID; precision and recall in [56] | | ○ per step |
| GSD [61] | images | ● | ● FID | | |
| COOL-SD [63] | images | ● | ● FID | | ○ whole sequence |
| VADUSA [57] | speech | ● word error rate | | | |
| Speech SD [59], PCG [62] | speech | ● word error rate | | ● listening panel | ○ per group [62] |
| Spec-VLA [60] | robot actions | ● success rate | | | |
| LVSpec [64] | text about video | ● | | | |

Image papers report a distance between *sets of outputs* as a matter of course, and it is there that the cost
shows (recall 0.56 → 0.45 in [56]). Text papers have no equivalent habit.

## 2. Independent evaluations and benchmarks

| Study | Rules compared | Tasks | Tokens kept | Time per answer | Task score | Open-ended | Length | vs. target's answer | What changed | Safety | Which tokens | Code |
|---|---|---|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| Xia, Ribar, Balanca [65] | 6: CACTUS, mentored, fuzzy, cascade, ensemble, contrastive | AIME24, GPQA, LiveCodeBench | ● | ● | ● | | ● | | ◐ | | | ● |
| Wang, Zhou et al. [66] | 7: lenience, CoS, DIVERSED, fuzzy, AutoJudge, typical acceptance, cascade | MATH, MBPP+, INCLUDE, BFCL | ● | ◐ | ● | | | | | | ◐ | ● |
| Wang, Xu, Gu, Zhang [68] | 5: CACTUS, mentored, fuzzy, two cascade rules; 12 model pairs | GSM8K, AIME24, HumanEval, LiveCodeBench, MT-Bench, LongBench-v2 | ● | ● | ● | ◐ | ● | | ◐ | | ◐ | ● |
| Zhang et al. [67] | 6: additive lenience, BiLD, cascade, fuzzy, FLy, MARS | HumanEval, GSM8K, jailbreak, prompt injection | ● | ◐ | ● | | | | | ● | ◐ | ● |
| Spec-Bench [69], SPEED-Bench [72], MMSpec [71], vLLM study [70] | exact methods only | chat, code, maths, RAG… | ● | ● | | | | | | | | ● |

- **Coverage.** Of the 53 methods of §1, fuzzy SD and cascades are in all four studies; CACTUS, mentored
  decoding and the ensemble rule (CoS) in two; lenience, DIVERSED, typical acceptance, AutoJudge, FLy, BiLD,
  MARS and contrastive decoding in one. The other 40 are evaluated only by their authors, or as a
  baseline in a competitor's paper. No study covers a step-level method.
- **Closest to the gap: [68].** Answers are 1.54× longer at the loosest settings, the extra text is
  reasoning, and tokens accepted only by relaxation have low target probability. It compares aggregates, not
  answers.
- **No benchmark.** [69, 70, 71, 72] contain exact methods and speed only. A 2026 survey asks for a shared one [73].

## 3. Who has looked at the answer, and how

Every measurement beyond tokens, speed and task score found in the 53 papers and four studies:

| What | Who | How | Limit |
|---|---|---|---|
| Is the output the target's output? | ASD [21] | share of outputs whose text differs from exact greedy decoding: above 95% on GSM8K and MATH-500 | string identity only; says nothing about *how* they differ |
| | MARS [16] | defines a "Precision" of agreement with plain decoding | values not found in the text read |
| | AutoJudge [26] | LLM-judged equivalence with the target's answer, as mining label; over 70% of mismatches change a creative-writing answer | a training signal, not an evaluation of the method |
| | RelayGen [52] | small model's final answers equal the large model's in 727 of 728 cases | answer stage only |
| How long is it? | [68], [65]; R2R [42], SemanticSpec [50], Speculative Thinking [40] | mean completion length | token-level method papers almost never report it |
| What changed? | [68] | extra text is reasoning; repeated passages counted | aggregates |
| Which tokens were let through? | contrastive decoding [6] | rejected tokens are sentence starts, numbers, named entities | a rule that changes the target on purpose |
| | Calibrated SD [19] | 100 accepted tokens sorted into four groups: formatting, punctuation, synonyms, connectives | one sample of 100 |
| | CoSpec [34] | mismatches split into draft better, target better, both right, both wrong | categories of outcome, not of token |
| | MARS [16], TriSpec [31], [68] | probability or margin of accepted tokens | no link to the outcome |
| Is it still safe? | [67] only | jailbreak and prompt-injection benchmarks | six rules, greedy decoding |
| Do people prefer it? | nobody, for text | listening panels exist for speech [59, 62], preference votes for images in 2018 [1] | LLM judges only, in 6 papers |

## 4. Instruments that exist elsewhere and were not applied here

| Instrument | Where it comes from | What it showed there | Applied to lossy text SD |
|---|---|---|---|
| **Flips** and KL to the baseline model [77] | model compression | accuracy within 0–2% while up to 13.6% of answers flip | no |
| Distance between two *sets of texts* (MAUVE [76]) | evaluation of decoding algorithms | — | once [6], against human text, not against the target's text |
| Sequence-level TV bound for a relaxed rule [63] | image SD | relaxing early positions costs less than late ones | no |
| Chain-of-thought monitorability [78] | reasoning models | a trace can look faithful and still be hard to monitor | no: hybrid traces of §1c |
| Noise floor: exact SD and plain decoding do not reproduce themselves [70, 82, 83] | numerics, batching | 49–100% of prompts diverge between two 16-bit formats | needed by any paired comparison |
| Token-level signals: counterfactual importance [26, 27, 42], drafter–target divergence [30, 79], acceptance by domain [80], probes on the drafting head [81], token role [20] | lossy SD itself, uncertainty estimation | each built to accept more tokens or to monitor | never used to explain what another rule accepted |

## 5. The gap, in four lines

1. **Answer-level fidelity.** For the same prompt, does the lossy system give the target's answer? Four papers
   touch it (§3), with four incompatible measures. The one that measures string identity finds that more than
   95% of outputs differ, so identity is the wrong question: what is missing is the *kind* of difference
   (final answer flipped, content, length, style), against the noise floor of the exact method.
2. **Explanation of the choices.** Which tokens were accepted only because of the relaxation, and which of
   them changed the outcome. Five papers describe accepted tokens (§3); none links them to the outcome, and
   none does it for a rule other than its own.
3. **Open-ended text.** 6 of 53 method papers use an LLM judge, mostly one MT-Bench score; none uses human
   raters. One comparison study includes it [68]; another excludes it explicitly [66].
4. **One harness.** 53 methods, four studies, thirteen methods ever compared by someone other than their
   authors, no leaderboard.

The authors say so themselves:

- [66]: "our evaluation excludes open-ended generation and dialogue".
- [68]: "accepted tokens per round alone is an unreliable measure of decoding speed under relaxed
  verification. Completion length and verifier rounds must also be reported".
- [65]: existing works "often neglect the impact of overall generation length on speed-up".
- [67]: lossy methods "are still primarily evaluated through the efficiency–utility trade-off".
- [21]: "token mismatch is only an imperfect proxy for task quality."
- A reviewer of [24]: "less binary (correct vs incorrect) metrics like reward model scores or chatbot ELO
  scores … the writing style of models is more important in that setting."
- [73]: "A shared benchmark should span architectures, modalities, input lengths, task uncertainty, output
  lengths, batch sizes, hardware, and backends."

## References

**Methods: a rule on the two distributions (token level)**

1. Stern, Shazeer, Uszkoreit. *Blockwise Parallel Decoding for Deep Autoregressive Models.* NeurIPS 2018. [arXiv 1811.03115](https://arxiv.org/abs/1811.03115)
2. Xia, Ge et al. *Speculative Decoding: Exploiting Speculative Execution for Accelerating Seq2seq Generation.* Findings of EMNLP 2023. [arXiv 2203.16487](https://arxiv.org/abs/2203.16487)
3. Leviathan, Kalman, Matias. *Fast Inference from Transformers via Speculative Decoding.* ICML 2023 (lenience: App. A.5). [arXiv 2211.17192](https://arxiv.org/abs/2211.17192)
4. Kim et al. *Speculative Decoding with Big Little Decoder.* NeurIPS 2023. [arXiv 2302.07863](https://arxiv.org/abs/2302.07863)
5. Tran-Thien. *An Optimal Lossy Variant of Speculative Decoding.* Blog post with proof, 2023 (not peer-reviewed). [link](https://vivien000.github.io/blog/journal/a-provably-optimal-lossy-variant-of-speculative-decoding.html)
6. Yuan et al. *Speculative Contrastive Decoding.* Preprint, 2023. [arXiv 2311.08981](https://arxiv.org/abs/2311.08981)
7. Zhou et al. *DistillSpec: Improving Speculative Decoding via Knowledge Distillation.* ICLR 2024 (lenience functions). [arXiv 2310.08461](https://arxiv.org/abs/2310.08461)
8. Cai et al. *Medusa: Simple LLM Inference Acceleration Framework with Multiple Decoding Heads.* ICML 2024 (typical acceptance: §2.3.1). [arXiv 2401.10774](https://arxiv.org/abs/2401.10774)
9. Narasimhan et al. *Faster Cascades via Speculative Decoding.* ICLR 2025. [arXiv 2405.19261](https://arxiv.org/abs/2405.19261)
10. Holsman, Huang, Dhingra. *Fuzzy Speculative Decoding for a Tunable Accuracy-Runtime Tradeoff.* Findings of ACL 2025. [arXiv 2502.20704](https://arxiv.org/abs/2502.20704)
11. Fu et al. *Fast Large Language Model Collaborative Decoding via Speculation* (CoS). Preprint, 2025. [arXiv 2502.01662](https://arxiv.org/abs/2502.01662)
12. Wang et al. *Think Before You Accept: Semantic Reflective Verification for Faster Speculative Decoding.* Preprint, 2025. [arXiv 2505.18629](https://arxiv.org/abs/2505.18629)
13. Wang et al. *Alignment-Augmented Speculative Decoding with Alignment Sampling and Conditional Verification* (AASD). EMNLP 2025. [arXiv 2505.13204](https://arxiv.org/abs/2505.13204)
14. Sun et al. *EARS: Efficient Adaptive Rejection Sampling for Accelerating Speculative Decoding in Large Language Models.* Preprint, 2025. [arXiv 2512.13194](https://arxiv.org/abs/2512.13194)
15. Su et al. *Entropy-Aware Token Rejection for Improving Speculative Decoding.* Preprint, 2025–2026. [arXiv 2512.23765](https://arxiv.org/abs/2512.23765)
16. Song et al. *MARS: Unleashing the Power of Speculative Decoding via Margin-Aware Verification.* Findings of ACL 2026. [arXiv 2601.15498](https://arxiv.org/abs/2601.15498)
17. Hao, Mou. *Cactus: Accelerating Auto-Regressive Decoding with Constrained Acceptance Speculative Sampling.* ICLR 2026. [arXiv 2604.04987](https://arxiv.org/abs/2604.04987)
18. Wang, Kasa et al. *DIVERSED: Relaxed Speculative Decoding via Dynamic Ensemble Verification.* AISTATS 2026. [arXiv 2604.07622](https://arxiv.org/abs/2604.07622)
19. Zhou et al. *Calibrated Speculative Decoding: Frequency-Guided Candidate Selection for Efficient Inference.* Preprint, 2026. [arXiv 2604.13634](https://arxiv.org/abs/2604.13634)
20. Wang, Huang, Xu, Zhou, Yuan, Qian. *Training-Free Adaptive Speculative Decoding via Linguistic Priors* (LinguaSpec). Findings of ACL 2026. [PDF](https://aclanthology.org/2026.findings-acl.1065.pdf)
21. Feng et al. *Approximate Speculative Decoding* (ASD). Preprint, 2026. [arXiv 2608.03447](https://arxiv.org/abs/2608.03447)
22. Urbán et al. *Margins, Not Windows: Training-Free Per-Step Lossy Speculative Decoding* (AdaptiveSpec). Workshop paper, 2026. [arXiv 2609.02897](https://arxiv.org/abs/2609.02897)
23. Emara et al. *Hibana: Fast Agentic Inference on Unified-Memory Devices.* Preprint, 2026 (relaxed acceptance with parameter s). [arXiv 2611.10469](https://arxiv.org/abs/2611.10469)

**Methods: judges and learned verifiers**

24. Bachmann et al. *Judge Decoding: Faster Speculative Sampling Requires Going Beyond Model Alignment.* ICLR 2025 (oral). [arXiv 2501.19309](https://arxiv.org/abs/2501.19309)
25. Zhong et al. *Speeding up Speculative Decoding via Sequential Approximate Verification* (SPRINTER). Preprint, 2025. [arXiv 2502.04557](https://arxiv.org/abs/2502.04557)
26. Garipov et al. *AutoJudge: Judge Decoding Without Manual Annotation.* NeurIPS 2025. [arXiv 2504.20039](https://arxiv.org/abs/2504.20039)
27. Ziashahabi et al. *Reject Only Critical Tokens: Pivot-Aware Speculative Decoding.* NeurIPS 2025 workshop. [arXiv 2511.00351](https://arxiv.org/abs/2511.00351)
28. Yoon et al. *SelfJudge: Faster Speculative Decoding via Self-Supervised Judge Verification.* ICML 2026. [arXiv 2510.02329](https://arxiv.org/abs/2510.02329)
29. Li et al. *Training-Free Loosely Speculative Decoding: Accepting Semantically Correct Drafts Beyond Exact Match* (FLy). ICLR 2026. [arXiv 2511.22972](https://arxiv.org/abs/2511.22972)
30. Sun et al. *Revisiting Judge Decoding from First Principles via Training-Free Distributional Divergence* (JuDi). Preprint, 2026. [arXiv 2601.04766](https://arxiv.org/abs/2601.04766)
31. Jiang et al. *TriSpec: Ternary Speculative Decoding via Lightweight Proxy Verification.* Preprint, 2026. [arXiv 2601.23180](https://arxiv.org/abs/2601.23180)
32. Kingetsu, Yokoo, Fukumizu, Kaul. *Look Before You Leap: A Lookahead Reasoning Quality Gate for Speculative Decoding.* EACL 2026. [PDF](https://aclanthology.org/2026.eacl-long.367.pdf)
33. *WISV* (decision head for device–edge speculative decoding). Preprint, 2026. [arXiv 2604.17701](https://arxiv.org/abs/2604.17701)
34. Li et al. *Beyond the Target: From Imitation to Collaboration in Speculative Decoding* (CoSpec). Preprint, 2026. [arXiv 2605.24793](https://arxiv.org/abs/2605.24793)

**Methods: reasoning steps, thoughts, routing**

35. Shen et al. *Learning to Decode Collaboratively with Multiple Language Models* (Co-LLM). ACL 2024. [arXiv 2403.03870](https://arxiv.org/abs/2403.03870)
36. Liao et al. *Reward-Guided Speculative Decoding for Efficient LLM Reasoning.* ICML 2025. [arXiv 2501.19324](https://arxiv.org/abs/2501.19324)
37. Zheng et al. *CITER: Collaborative Inference for Efficient Large Language Model Decoding with Token-Level Routing.* COLM 2025. [arXiv 2502.01976](https://arxiv.org/abs/2502.01976)
38. Wang et al. *Speculate, then Collaborate: Fusing Knowledge of Language Models during Decoding* (CoSD). ICML 2025. [arXiv 2502.08020](https://arxiv.org/abs/2502.08020)
39. Pan et al. *SpecReason: Fast and Accurate Inference-Time Compute via Speculative Reasoning.* NeurIPS 2025. [arXiv 2504.07891](https://arxiv.org/abs/2504.07891)
40. Yang, Yue, Chaudhary, Han. *Speculative Thinking: Enhancing Small-Model Reasoning with Large Model Guidance at Inference Time.* COLM 2025. [arXiv 2504.12329](https://arxiv.org/abs/2504.12329)
41. Wang et al. *Accelerating Large Language Model Reasoning via Speculative Search* (SpecSearch). ICML 2025. [arXiv 2505.02865](https://arxiv.org/abs/2505.02865)
42. Fu et al. *R2R: Efficiently Navigating Divergent Reasoning Paths with Small-Large Model Token Routing.* NeurIPS 2025. [arXiv 2505.21600](https://arxiv.org/abs/2505.21600)
43. Fu, Ge, Shao, Deng, Zhang. *Scaling Speculative Decoding with Lookahead Reasoning.* NeurIPS 2025. [arXiv 2506.19830](https://arxiv.org/abs/2506.19830)
44. Shi, Zhu, Shi, Zhao, Li, Jiang. *SpecCoT: Accelerating Chain-of-Thought Reasoning through Speculative Exploration.* Findings of EMNLP 2025. [PDF](https://aclanthology.org/2025.findings-emnlp.1326.pdf)
45. Chu et al. *SSR: Speculative Parallel Scaling Reasoning in Test-time.* Preprint, 2025–2026. [arXiv 2505.15340](https://arxiv.org/abs/2505.15340)
46. Geuter, Mroueh, Alvarez-Melis. *Guided Speculative Inference for Efficient Test-Time Alignment of LLMs* (GSI). ICLR 2026. [arXiv 2506.04118](https://arxiv.org/abs/2506.04118)
47. Cemri et al. *SPECS: Faster Test-Time Scaling through Speculative Drafts.* NeurIPS 2026. [arXiv 2506.15733](https://arxiv.org/abs/2506.15733)
48. Wang, Li, Hou, Yan, Wu, Zhang. *Efficient Reasoning for LLMs through Speculative Chain-of-Thought* (SCoT). Findings of ACL 2026. [arXiv 2504.19095](https://arxiv.org/abs/2504.19095)
49. Liu, Cao, He. *ConfSpec: Efficient Step-Level Speculative Reasoning via Confidence-Gated Verification.* ACL 2026. [arXiv 2602.18447](https://arxiv.org/abs/2602.18447)
50. Dong et al. *Beyond Tokens: Semantic-Aware Speculative Decoding for Efficient Inference by Probing Internal States* (SemanticSpec). Preprint, 2026. [arXiv 2602.03708](https://arxiv.org/abs/2602.03708)
51. Purohit et al. *From Tokens to Steps: Verification-Aware Speculative Decoding for Efficient Multi-Step Reasoning* (SpecGuard). Preprint, 2026. [arXiv 2604.15244](https://arxiv.org/abs/2604.15244)
52. Song et al. *RelayGen: Intra-Generation Model Switching for Efficient Reasoning.* Preprint, 2026. [arXiv 2602.06454](https://arxiv.org/abs/2602.06454)
53. Huang et al. *RelayLLM: Efficient Reasoning via Collaborative Decoding.* Preprint, 2026. [arXiv 2601.05167](https://arxiv.org/abs/2601.05167)
54. Lyu et al. *PyroDash: Cost-Efficient Token-Level Small-Large Language Model Collaborative Inference.* Preprint, 2026. [arXiv 2607.20327](https://arxiv.org/abs/2607.20327)
55. Wu et al. *RLM-Cascade: Response-Level Speculative Decoding for Cost-Efficient LLM API Serving.* Preprint, 2026. [arXiv 2606.22840](https://arxiv.org/abs/2606.22840)

**Methods: images, speech, actions, video**

56. Jang et al. *LANTERN: Accelerating Visual Autoregressive Models with Relaxed Speculative Decoding.* ICLR 2025. [arXiv 2410.03355](https://arxiv.org/abs/2410.03355)
57. Li et al. *Fast and High-Quality Auto-Regressive Speech Synthesis via Speculative Decoding* (VADUSA). ICASSP 2025. [arXiv 2410.21951](https://arxiv.org/abs/2410.21951)
58. Park et al. *LANTERN++: Enhancing Relaxed Speculative Decoding with Static Tree Drafting for Visual Auto-regressive Models.* ICLR 2025 workshop. [arXiv 2502.06352](https://arxiv.org/abs/2502.06352)
59. Lin et al. *Accelerating Autoregressive Speech Synthesis Inference With Speech Speculative Decoding.* Interspeech 2025. [arXiv 2505.15380](https://arxiv.org/abs/2505.15380)
60. Wang et al. *Spec-VLA: Speculative Decoding for Vision-Language-Action Models with Relaxed Acceptance.* EMNLP 2025. [arXiv 2507.22424](https://arxiv.org/abs/2507.22424)
61. So et al. *Grouped Speculative Decoding for Autoregressive Image Generation.* ICCV 2025. [arXiv 2508.07747](https://arxiv.org/abs/2508.07747)
62. Yanuka et al. *Principled Coarse-Grained Acceptance for Speculative Decoding in Speech* (PCG). ICASSP 2026. [arXiv 2511.13732](https://arxiv.org/abs/2511.13732)
63. Li, Zhang, Du, Ji. *Annealed Relaxation of Speculative Decoding for Faster Autoregressive Image Generation* (COOL-SD). AAAI 2026. [arXiv 2601.09212](https://arxiv.org/abs/2601.09212)
64. Ji et al. *See the Forest for the Trees: Loosely Speculative Decoding via Visual-Semantic Guidance for Efficient Inference of Video LLMs* (LVSpec). ACL 2026. [arXiv 2604.05650](https://arxiv.org/abs/2604.05650)

**Independent evaluations of lossy methods**

65. Xia, Ribar, Balanca. *A Practical Investigation of Training-free Relaxed Speculative Decoding.* Preprint, 2026. [arXiv 2607.08690](https://arxiv.org/abs/2607.08690)
66. Wang, Zhou, Li et al. *Revisiting Lossy Verification in Speculative Decoding: Mechanisms, Trade-offs, and Failure Modes.* Preprint, 2026. [arXiv 2607.26627](https://arxiv.org/abs/2607.26627)
67. Zhang, Wang, Gong, Yang. *Secure Speculative Decoding for Large Language Models.* IEEE S&P 2027. [arXiv 2610.08678](https://arxiv.org/abs/2610.08678)
68. Wang, Xu, Gu, Zhang. *Acceptance Is Not Speed: Length Inflation in Training-Free Lossy Speculative Decoding.* Preprint, 2026. [arXiv 2610.23818](https://arxiv.org/abs/2610.23818)

**Benchmarks and surveys (exact methods, efficiency)**

69. Xia et al. *Unlocking Efficiency in Large Language Model Inference: A Comprehensive Survey of Speculative Decoding* (Spec-Bench). Findings of ACL 2024. [arXiv 2401.07851](https://arxiv.org/abs/2401.07851)
70. Liu et al. *Speculative Decoding: Performance or Illusion?* Preprint, 2026. [arXiv 2601.11580](https://arxiv.org/abs/2601.11580)
71. Shen et al. *MMSpec* (vision-language models). Preprint, 2026. [arXiv 2603.14989](https://arxiv.org/abs/2603.14989)
72. Abramovich et al. *SPEED-Bench: A Unified and Diverse Benchmark for Speculative Decoding.* ICML 2026. [arXiv 2604.09557](https://arxiv.org/abs/2604.09557)
73. Li et al. *Is Multimodal Speculative Decoding Ready for Diffusion-Based Parallel Drafting? A Survey and Empirical Diagnosis.* Preprint, 2026. [arXiv 2608.20743](https://arxiv.org/abs/2608.20743)

**Theory of the trade-off**

74. Yin, Chen, Huang, Wang. *A Theoretical Perspective for Speculative Decoding Algorithm.* NeurIPS 2024. [arXiv 2411.00841](https://arxiv.org/abs/2411.00841)
75. Sharma. *When Is a Draft Accepted? A Theory of Acceptance in Speculative Decoding.* Preprint, 2026. [arXiv 2606.30265](https://arxiv.org/abs/2606.30265)

**Instruments from neighbouring work**

76. Pillutla, Swayamdipta, Zellers, Thickstun, Welleck, Choi, Harchaoui. *MAUVE: Measuring the Gap Between Neural Text and Human Text using Divergence Frontiers.* NeurIPS 2021. [arXiv 2102.01454](https://arxiv.org/abs/2102.01454)
77. Dutta, Krishnan, Kwatra, Ramjee. *Accuracy is Not All You Need.* NeurIPS 2024. [arXiv 2407.09141](https://arxiv.org/abs/2407.09141)
78. Meek, Sprejer, Arcuschin, Brockmeier, Basart. *Measuring Chain-of-Thought Monitorability Through Faithfulness and Verbosity.* Preprint, 2025. [arXiv 2510.27378](https://arxiv.org/abs/2510.27378)
79. Gorbett, Jana. *Cross-Model Disagreement as a Label-Free Correctness Signal.* Preprint, 2026. [arXiv 2603.25450](https://arxiv.org/abs/2603.25450)
80. Mahmoud. *Acceptance Dynamics Across Cognitive Domains in Speculative Decoding.* Preprint, 2026. [arXiv 2604.14682](https://arxiv.org/abs/2604.14682)
81. Zhang, Zhang, Shmatikov. *Speculative Probing: LLM Monitoring at Speculative-Decoding Cost.* Findings of EMNLP 2026. [PDF](https://aclanthology.org/2026.findings-emnlp.1239.pdf)
82. Koziev et al. *Evaluating Losslessness in Speculative Decoding Under Finite-Precision Inference.* Preprint, 2026. [arXiv 2609.15504](https://arxiv.org/abs/2609.15504)
83. Du et al. *Greedy Decoding Is Not Precision-Invariant: Cross-Precision Output Divergence in LLM Inference.* TMLR 2026. [arXiv 2609.26621](https://arxiv.org/abs/2609.26621)

---

**How the list was built.** Candidates were harvested from the related-work sections and method tables of
[21, 22, 34, 66, 67], from a community list of speculative decoding papers (its section on relaxed and lossy
acceptance), from the research notes of this guide, and from keyword searches. Every candidate confirmed as
lossy was then read with one fixed questionnaire, which is the set of columns of §1.

**How far each paper was read.** The reading tool returns the first part of a paper verbatim and a summary of
the rest. Cells that rest on the summary are the least certain; this concerns mainly the blank cells of the
2026 preprints. [20, 32, 44, 81] were read from the PDF, first pages and results only.
[53, 54], [77, 78, 82, 83] at abstract level. The cells of [11] and [33] are the weakest.

**Found and left out.** Not lossy, or not established as lossy from what was read: S⁴C (arXiv 2506.14158),
list-level distribution coupling (arXiv 2506.05632), HiSpec, Speculative Jacobi Decoding. Lossy but not read:
*Aggressive Speculative Decoding for Efficient CoT Reasoning* (2026, journal), SAIL (2026), GlimpRouter
(Findings of ACL 2026), GAD++ (2022), Hydra's use of typical acceptance, and for other outputs VVS, HeiSD,
KERV, CASCADE, MuLo-SD, Spatial SD and a self-speculative method for speech recognition. Systems and agent-level
speculation (TokenRouter, SpecAgent, Vanguard) are outside the scope.
