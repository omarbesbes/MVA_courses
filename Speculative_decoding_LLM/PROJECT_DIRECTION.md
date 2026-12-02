# Project direction: what to do, in what order, and what to tell the tutor

Reference numbers in brackets follow [BIBLIOGRAPHY.md](BIBLIOGRAPHY.md) in its current numbering.
Budget assumed: four months at two days a week, about 35 working days, one A100 or the DGX.

## 1. The decision

**Do a measurement study first, and decide on a new method only after one number is known.**

- **Core, in this order:** an answer-fidelity audit of the judges, a ranking of the signals they use, an oracle
  reference point, and an error analysis of the changed answers.
- **Conditional:** a new acceptance policy (the context-dependent threshold or the block-level rule) only if
  the oracle point shows room above the existing judges.
- **One sentence for the project:** *Do judges keep the target's answer, and which signal knows when they will not?*

## 2. The options

| # | Option | Question it answers | Days | Risk | What you have even if the result is flat |
|---|---|---|:-:|---|---|
| 1 | **Answer-fidelity audit** | At equal target passes, how many final answers differ from the target's, for each judge? | 14 | very low | "judges preserve answers" is a validation nobody has published |
| 2 | **Signal ranking** | Do learned heads rank mismatches better than free signals (KL, entropy, margin)? | 4 | low | a number for JuDi's claim, which rests on one plot without a coefficient [30] |
| 3 | **Oracle judge point** | How far are the judges from a judge that knows which mismatches are harmless? | 3 | low | tells whether method work is worth doing at all |
| 4 | **Error analysis of the changed answers** | Which accepted token caused each changed answer: one token, or several together? | 5 | low | an error analysis no judge paper reports; the test itself is AutoJudge's, applied to failures |
| 5 | New acceptance policy | Does a context-dependent threshold or a block-level prefix rule beat a constant one? | 8 | medium to high | weak: a small gain is hard to separate from noise, and ASD [21] and CoSpec [34] are close prior work |
| 6 | Judges on top of EAGLE-3 | Is there anything left to relax with a strong drafter? | 8 | medium | one extra table; needs the official drafter, Llama 8B only |
| 7 | Second model pair, open-ended task | Does it hold elsewhere? | 5 + 4 | low | generality |

**What "answer fidelity" means in option 1, and why accuracy does not show it.** Accuracy counts how many
answers are right. Fidelity asks, prompt by prompt, whether the final answer is the one the target gives when
it decodes alone. Take 100 problems on which the target is right 80 times. With a judge the system is also
right 80 times, but 6 answers went from right to wrong and 6 from wrong to right. Accuracy: unchanged. Answers
changed: 12%. Judge papers report the first number; the audit measures the second, for every judge, at the
same cost.

Options 1 to 4 total 26 days and share one decoding loop. With report and poster they fill the budget.

## 3. How to choose

- **If the horizon is 35 days:** options 1, 2, 3, 4. Nothing else.
- **If the horizon extends to June:** add option 7, then option 5 or 6 according to the rule below.
- **Option 5 goes ahead only if option 3 shows room.** If the best judge is already close to the oracle at the
  same rate of changed answers, a better policy cannot gain much: stop there and report it. If the gap is wide,
  option 5 has a target and a baseline (ASD).
- **Do not start with option 5.** Without the audit there is no trustworthy metric to judge it on.

## 4. The directive

**Scope.**

- Main pair: Llama-3.2-1B drafting for Llama-3.1-8B. Everything needed is released for it: AutoJudge's mined
  labels, SelfJudge's heads, JuDi's code, the official EAGLE-3 drafter.
- Tasks: GSM8K, then one of MATH500 or MBPP. Greedy decoding.
- Rules: exact, top-$k$, entropy, FLy [29], JuDi [30], AutoJudge [26], SelfJudge [28]. Add ASD [21] if time allows: it
  is the only method that already reports how often the text differs from exact decoding.
- Out of scope: Judge Decoding [24] (no code, no data), retraining any model, wall-clock speed.

**Conventions, fixed before any run.**

1. **One decoding loop of our own.** A rule is only an acceptance function plugged into it.
2. **Validate before measuring.** For each rule, reproduce one published number with the authors' code (JuDi:
   mean accepted tokens 10.61 → 17.35 on GSM8K with this pair).
3. **A changed answer is a changed *final answer***, extracted as the benchmark does. Not a changed text: ASD
   finds that more than 95% of texts differ, so the text-level rate says nothing.
4. **Speed is target passes per answer**, not tokens per pass, which rises when answers get longer [83].
5. **Noise floor.** Exact speculative decoding against plain decoding of the target, and 16-bit against 32-bit
   floats. Greedy decoding run twice on the same setup gives identical output and measures nothing.
6. **Matched operating points.** Sweep each rule's knob and compare at equal target passes, not at defaults.
7. **Log per answer:** target passes, length, final answer, and every token accepted only by the relaxation.

**Work packages and gates.**

| When | Work | Gate to pass |
|---|---|---|
| December (8 days) | Decoding loop; exact rule; reproduce JuDi's and SelfJudge's GSM8K numbers | exact rule equals plain decoding in 32-bit on 100 problems; one published number reproduced |
| January (9 days) | All rules; noise floor; audit on GSM8K | first table of changed answers; poster |
| February (8 days) | Signal ranking against AutoJudge's released labels (held-out split); oracle point; error analysis | report and code for 28 February |
| March (9 days) | Second task; decision on option 5 from the oracle gap; draft of the paper | go or no-go on a method; workshop draft |

**How options 2, 3 and 4 are done.**

- *Signal ranking.* Each signal scores each mismatch; the released labels say which mismatches change the
  answer; report the ranking quality of each signal. No rollouts needed.
- *Oracle point.* Decode while accepting exactly the mismatches the released labels mark harmless. This is a
  point reached by real decoding, not a model: the acceptance a perfect judge would get with no changed answer.
- *Error analysis.* For each changed answer, revert the relaxed acceptances one at a time and decode again.
  Greedy decoding makes this deterministic. This is the test AutoJudge uses to build its labels, run the
  other way and after decoding: AutoJudge swaps a drafted token into the target's own answer, here an
  accepted token is taken back out of an answer that a rule changed. Report whether a change comes from one
  token (a better score would have caught it) or from several that are each needed (the harm is joint, the
  case where a threshold that counts the risk already accepted can help), and what those tokens are.

## 5. What to present to the tutor

**Pitch.**

> Judges relax verification, and they are evaluated by speed and a task score. Nobody reports how often the
> answer is no longer the target's, at equal cost, across judges. We measure that under one protocol, find
> which signal predicts it, and locate the judges against an oracle. Whether a new method is worth building
> is decided by that last number.

**The story in five lines.**

1. Exact speculative decoding is capped by the overlap of the two models; a strong drafter such as EAGLE-3 [75]
   raises it, yet falls from 3.83× to 1.56× out of domain in FLy's measurements [29].
2. Judges accept mismatches that do not matter. Their history is a sequence of label sources: humans [24],
   counterfactual search [26], the target's own likelihood [28], rollouts [27].
3. Training-free rules then matched them [29, 30], which suggests the judge mostly learned model disagreement.
4. All are scored by tokens kept and task accuracy. Four papers touch the answer itself, each differently,
   and the four independent studies [80–83] cover almost no judge.
5. In model compression, accuracy within 0–2% hid up to 13.6% of changed answers [92]. Nobody has run the
   equivalent measurement here.

**The table the tutor should expect by the end of January** (one row per rule and setting):

| Rule | Target passes per answer | Accuracy | Answers changed: right → wrong | wrong → right | Length ratio | Changes traced to one token |
|---|:-:|:-:|:-:|:-:|:-:|:-:|
| exact (noise floor) | 1.00 | | | | 1.00 | — |
| JuDi, FLy, AutoJudge, SelfJudge, … | | | | | | |

**Decisions to ask of the tutor.**

1. Agreement that the first deliverable is a measurement, and that a method comes only if the oracle gap is wide.
2. The second task: MATH500 (harder mathematics, where judges are known to transfer badly) or MBPP (code).
3. Compute: an 8B target for roughly 100 to 150 GPU-hours over the project (my estimate, not measured).
4. The target venue, which sets the March deadline: a workshop on efficient inference, or Findings.

**Risks to state openly.**

- *Someone publishes it first.* Three comparison studies appeared in 2026. The audit should be out early.
- *The effect is small.* Then the result is "judges preserve answers", still new for these methods.
- *The novelty claim rests on partial reading.* See the checklist below.

## 6. To verify before presenting

- [ ] Read in full: "Acceptance Is Not Speed" [83], ASD [21], MARS [16] (it defines an agreement measure whose
      values I did not find), "Accuracy is Not All You Need" [92]. Confirm none reports final-answer changes
      against the target across lossy rules.
- [ ] Open the repositories listed in the team plan and confirm the released heads and mined labels load.
- [ ] Accept the Llama licences; confirm the 8B target fits in 32-bit floats on the available GPU.
- [ ] Update the team plan: its reference numbers predate the current bibliography, and three of its claims are
      outdated (a budget across positions exists in ASD; some papers do look at the answer; block-level
      selection is not new).
