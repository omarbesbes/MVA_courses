# A context-dependent acceptance threshold on top of AutoJudge

**Question.** At equal accuracy, does a threshold that depends on the context beat AutoJudge's constant threshold?

**Short answer.** Worth trying as a small controlled study, with three changes: plan over the block instead of
thresholding each mismatch, count target passes per answer instead of tokens per pass, and fit the few
parameters by direct search before any reinforcement learning. Expect a small effect; the clearest contribution
is *which* context signal matters, not a new method. Closest prior work: ASD [14], CoSpec [3] and DIVERSED [2].

## 1. Formalisation

**Setting.** Greedy decoding, target $M_p$, drafter $M_q$, block of $\gamma$ drafted tokens $x_1,\dots,x_\gamma$.
One target pass gives the target's choice $y_j$ at every position, conditioned on the draft before it. The
mismatches are the positions $j_1<\dots<j_K$ where $x_j\neq y_j$; put $j_{K+1}=\gamma+1$. A frozen AutoJudge
classifier gives each mismatch a risk score $s_i\in(0,1)$, its estimate that keeping the drafted token changes
the final answer [1].

**The decision is a prefix.** Mismatch $i$ can be kept only if mismatches $1,\dots,i-1$ were kept. A round is
therefore one choice $k\in\{0,\dots,K\}$: keep the first $k$ mismatches, reject the next. It emits

$$n(k)=j_{k+1}\ \text{tokens},\qquad\text{at risk } R(k)=\sum_{i\le k}-\log(1-s_i).$$

| Rule | Choice of $k$ |
|---|---|
| Exact speculative decoding | $k=0$ |
| AutoJudge [1] | largest $k$ with $s_i\le\tau$ for all $i\le k$, $\tau$ constant |
| **Proposed policy** | largest $k$ with $s_i\le\tau_\theta(j_i,\ g_i,\ R_{\text{acc}})$ for all $i\le k$ |

with $g_i=j_{i+1}-j_i$ the tokens unlocked by keeping mismatch $i$ (known after the pass, at no cost) and
$R_{\text{acc}}$ the risk already accepted in the answer. A constant $\tau_\theta$ recovers AutoJudge.

**Objective.** One episode is one problem. With greedy decoding the trajectory is a deterministic function of
$\theta$. Let $A(\theta)\in\{0,1\}$ say whether the final answer is right and $N(\theta)$ be the number of target
passes used. The proposal maximises $\mathbb E[A]+\lambda\cdot\text{speed}$; "at equal accuracy" is the
constrained form, $\min\mathbb E[N]$ subject to $\mathbb E[A]\ge a_0$, of which $\lambda$ is the multiplier.

## 2. What an idealised model predicts

Assume calibrated scores and independent harms: the answer survives with probability $a_0e^{-R_{\text{acc}}}$.
Keeping mismatch $i$ saves about $g_i/\bar n$ passes ($\bar n$: mean tokens per pass) and loses
$a_0e^{-R_{\text{acc}}}s_i$ in accuracy. It pays when

$$s_i\ \le\ \frac{\lambda}{a_0\,\bar n}\; g_i\; e^{R_{\text{acc}}}.$$

1. **A constant threshold is optimal when every acceptance unlocks the same number of tokens.** All the gain
   available to a context-dependent rule comes from the spread of $g_i$, or from scores that are miscalibrated
   differently in different contexts.
2. **Tokens unlocked is the feature that matters, and the threshold should grow with it.** Position in the block
   adds nothing once $g_i$ is known, except through miscalibration.
3. **Accumulated risk enters with the opposite sign to the intuitive one.** Under this objective the rule gets
   *more* lenient as risk accumulates, because an answer that is probably lost has little left to lose. Only a
   per-answer risk cap makes it stricter. And near the target's accuracy $R_{\text{acc}}$ is a few hundredths, so
   $e^{R_{\text{acc}}}\approx1$: this feature should be inert in the regime of interest.
4. **A per-mismatch threshold is myopic.** Since the pass reveals every mismatch and score of the block, the
   exact form is to pick the prefix: $k^\star=\arg\max_k\ \lambda\,n(k)/\bar n-a_0e^{-R_{\text{acc}}}(1-e^{-R(k)})$.
   It can keep a risky mismatch that opens a long clean run and refuse a safe one that opens nothing. One
   parameter, no learning. A training-free version of this already exists: ASD [14] replaces "binary
   first-mismatch truncation with budgeted longest-prefix selection", with a budget on accumulated regret
   computed from the target's probabilities, not from a learned judge.

These are predictions to test, not results: harms are not independent and the scores are noisy.

## 3. Nearest prior work

| Work | What is learned or adapted | Signal | How | Difference from the proposal |
|---|---|---|---|---|
| AutoJudge [1] | nothing at inference: constant $\tau$, set for recall ≥ 90% | judge score | sweep | the baseline |
| **ASD** [14] (preprint) | nothing learned: which prefix of the block to keep | target probabilities of the mismatched tokens | longest prefix within a regret budget | no judge: risk is read from the target's probabilities; the proposal's §2.4 with a learned risk score |
| Look Before You Leap [15] | nothing learned: which prefix to keep | hidden-state geometry of the draft | longest prefix above a calibrated threshold | single model, no judge trained on outcomes |
| **CoSpec** [3] (preprint) | keep or reject each mismatch | prompt, prefix, draft block, target tokens | RL after a supervised warm-up; reward for the span accepted beyond the first mismatch | heavy policy (fine-tuned drafter backbone), no frozen judge, no ablation from a constant threshold |
| **DIVERSED** [2] | mixture weight per step | both hidden states | RL; reward = task score + λ × sum of per-step acceptance | sampling, not greedy; speed term is a sum of acceptances; trained per task |
| Learning to Draft [4] | draft depth, verification size | — | RL; reward = accepted tokens per cycle ÷ time | standard verification, nothing relaxed; shows RL on a per-cycle speed |
| SpecDec++ [5] | when to stop drafting | predicted rejection probability | derives a threshold policy for stopping | same structure, on the exact side |
| MARS [6], AdaptiveSpec [7], JuDi [8], FLy [9] | nothing learned | target margin, KL, entropy | one global threshold | context enters the score, not the threshold |
| Secure SD [10], COOL-SD [11] | schedule over position | position in answer; position in draft | fixed schedule | position already known to matter, in opposite directions |

One number sets expectations. On GSM8K with an 8B/1B pair, DIVERSED's context-dependent weight reaches 72.61%
acceptance against 69.49% for the constant weight, at the same accuracy [2]: three points.

## 4. Assessment

| Issue | Why it matters | What to do |
|---|---|---|
| Effect size against noise | GSM8K test has 1,319 problems: accuracy has a standard error of 1.1–1.4 points. AutoJudge reports exact SD moving from 93.9% to 95.4% with the window size alone, on 132 problems [1]. | Compare whole curves, paired bootstrap over problems; run in 32-bit floats, affordable at this model size. |
| Speed metric | Tokens per pass rises when answers get longer; relaxed rules accept 1.34× more tokens and write 1.54× longer answers [12]. | Use target passes per answer $N$; report answer length. |
| Reward signal | A 1.5B target is often wrong on GSM8K; "correct" mixes its errors with the policy's. | Train on agreement with the target's own answer (AutoJudge's own notion); report accuracy separately. |
| Reinforcement learning | Greedy rollouts are deterministic and there are four parameters; a binary sparse reward gives a noisy gradient. | Grid or black-box search on a held-out split. Keep RL for a richer policy. |
| Miscalibration confound | A context-dependent threshold may only be repairing the judge's calibration by position. | Add the control "recalibrated score, constant threshold". |
| The model pair | Qwen2.5-0.5B has 24 layers, 1.5B has 28: drafter latency follows depth [13], so there is no wall-clock gain to show. AutoJudge paired 0.5B with 7B and 32B [1]. | Present results in target passes only; confirm on 0.5B/7B. |
| Label noise | Mined labels are unstable under sampling: 25.4% of tokens keep the same label over four trials [8]. | Stay greedy for mining; check score reliability. |
| Novelty | CoSpec already learns acceptance at mismatches by RL; DIVERSED already learns a context-dependent rule by RL; ASD already selects a prefix under a risk budget, without training. | Claim the combination that is missing: prefix selection driven by a *learned* risk score, and the ablation that separates each signal. Add ASD as a baseline. |

**Verdict.** The idea is sound and cheap, and the constant threshold as a special case gives a clean null. As
stated it is likely to show a small gain that is hard to separate from noise, and two of its four features
(position, accumulated risk) are predicted to carry little. The strongest version is the block-level prefix
rule of §2.4, which uses the same score and one parameter. It is not new as a mechanism: ASD [14] does it
with the target's probabilities as risk. What is untested is the same rule fed by AutoJudge's learned score,
and whether the learned score beats the probability-based one at equal accuracy.

## 5. Suggested ladder

Each step adds one thing; report target passes per answer against agreement with the target's answer.

1. Exact speculative decoding.
2. AutoJudge, constant $\tau$ swept.
3. Recalibrated score by position, constant $\tau$ (control).
4. Threshold proportional to tokens unlocked, $\tau\propto g^{\beta}$ (one parameter).
5. Block-level prefix choice (§2.4), compared with ASD [14]: the same rule with the target's probabilities as risk.
6. Accumulated risk added; check the sign against §2.3.
7. Free four-feature policy, fitted by search, then by RL.

Success: step 4 or 5 beats step 3 on the whole curve with a paired interval that excludes zero, and the gain
holds on 0.5B/7B. Informative failure: step 3 already captures everything, meaning the judge's calibration, not
the threshold, was the limit.

## References

1. Garipov et al. *AutoJudge: Judge Decoding Without Manual Annotation.* NeurIPS 2025. [arXiv 2504.20039](https://arxiv.org/abs/2504.20039)
2. Wang, Kasa et al. *DIVERSED: Relaxed Speculative Decoding via Dynamic Ensemble Verification.* AISTATS 2026. [arXiv 2604.07622](https://arxiv.org/abs/2604.07622)
3. *Beyond the Target: From Imitation to Collaboration in Speculative Decoding* (CoSpec). Preprint, 2026. [arXiv 2605.24793](https://arxiv.org/abs/2605.24793)
4. *Learning to Draft: Adaptive Speculative Decoding with Reinforcement Learning.* 2026. [arXiv 2603.01639](https://arxiv.org/abs/2603.01639)
5. Huang et al. *SpecDec++: Boosting Speculative Decoding via Adaptive Candidate Lengths.* COLM 2025. [arXiv 2405.19715](https://arxiv.org/abs/2405.19715)
6. *MARS: Unleashing the Power of Speculative Decoding.* Preprint, 2026. [arXiv 2601.15498](https://arxiv.org/abs/2601.15498)
7. *AdaptiveSpec: Margins, Not Windows.* Preprint, 2026. [arXiv 2609.02897](https://arxiv.org/abs/2609.02897)
8. Sun et al. *Revisiting Judge Decoding from First Principles via Training-Free Distributional Divergence* (JuDi). Preprint, 2026. [arXiv 2601.04766](https://arxiv.org/abs/2601.04766)
9. Li et al. *Training-Free Loosely Speculative Decoding* (FLy). ICLR 2026. [arXiv 2511.22972](https://arxiv.org/abs/2511.22972)
10. Zhang, Wang, Gong, Yang. *Secure Speculative Decoding for Large Language Models.* IEEE S&P 2027. [arXiv 2610.08678](https://arxiv.org/abs/2610.08678)
11. Li, Zhang, Du, Ji. *Annealed Relaxation of Speculative Decoding for Faster Autoregressive Image Generation* (COOL-SD). AAAI 2026. [arXiv 2601.09212](https://arxiv.org/abs/2601.09212)
12. Wang, Xu, Gu, Zhang. *Acceptance Is Not Speed: Length Inflation in Training-Free Lossy Speculative Decoding.* Preprint, 2026. [arXiv 2610.23818](https://arxiv.org/abs/2610.23818)
13. Yan, Agarwal, Venkataraman. *Decoding Speculative Decoding.* NAACL 2025. [arXiv 2402.01528](https://arxiv.org/abs/2402.01528)
14. Feng et al. *Approximate Speculative Decoding* (ASD). Preprint, 2026. [arXiv 2608.03447](https://arxiv.org/abs/2608.03447)
15. Kingetsu, Yokoo, Fukumizu, Kaul. *Look Before You Leap: A Lookahead Reasoning Quality Gate for Speculative Decoding.* EACL 2026. [PDF](https://aclanthology.org/2026.eacl-long.367.pdf)

---

Sourcing. [14] and [15] were found after the first version of this document, while completing the
bibliography; they change the novelty assessment and are now included. [1], [8], [10–13] from the research notes of this guide. [2–7] were read once for this document; for
[2] and [3] the later sections came back as a summary, so the reward details and the "block-level" future-work
sentence should be checked in the papers. §2 is my own derivation under the stated assumptions. The layer
counts are from the models' public configuration files.
