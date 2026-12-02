# Speaker notes for `tutor_presentation.pdf`

Read this next to the slides. For each slide: what the listener already knows when it appears, what to say,
the one thing that must stay, how to move on, and what you may be asked.

The deck has 30 slides and 4 appendix slides. Slide numbers are the ones printed bottom right.

## Before you start

**The thread, in six sentences.**

1. A large model writes one token per pass; a small model can write ahead and the large one checks a whole block in one pass.
2. With the exact check, the output is the large model's own text, but the speed is capped by how often the two models agree.
3. Judges make the check tolerant: they accept some tokens the large model would not have written, when these look harmless.
4. Six judges exist; they differ by where the notion of "harmless" comes from.
5. All are evaluated on speed and on a benchmark score; none checks, answer by answer, that the answer is still the large model's.
6. We propose to measure that, under one protocol, and to find out which tolerated tokens do the damage and how far the judges are from a perfect one.

**Words you introduce, in this order.** Never use one before its slide.

| Word | Slide | Meaning |
|---|:-:|---|
| forward pass | 3 | one full run through the network; produces one token |
| draft model, target model | 3 | the small model that proposes; the large model whose answer we want |
| block, γ | 3 | the γ tokens the draft proposes in one go |
| target pass | 3 | one run of the target, which checks a whole block |
| the target's choice | 4 | its most probable next token (greedy decoding) |
| exact rule | 4 | accept a drafted token only if it is the target's choice |
| mismatch | 4 | a position where the drafted token is not the target's choice |
| harmless / harmful mismatch | 6 | one that does not / does change the final answer |
| lossy | 7 | the output is no longer guaranteed to be the target's |
| judge, relaxed token | 9 | the extra test that rescues a mismatch; a token kept only because of it |
| flip | 19 | a final answer that is not the one the target gives alone |
| noise floor | 22 | the flips you get with the exact rule, from rounding alone |
| target passes saved | 24 | the speed measure of the study |
| culprit | 25 | the relaxed token after which the target's answer is lost |
| oracle | 27 | a judge that reads AutoJudge's labels instead of guessing them |

**If you are short of time**, skip in this order: 13 (SelfJudge), 14 (Pivot-aware SD), 28 (the experimental
grid). Never skip 6, 8, 9, 12, 19, 22, 24: the rest of the talk leans on them.

**Slides where people get lost** (take your time): 6, 12, 19, 22, 24, 27.

**Two things the slides no longer say, so you must say them aloud.**
- The figures on slides 24 and 27 are sketches of what we expect to produce. There is no data yet.
- On slide 18, a hollow dot means "partly": one figure, a small sample, or only as a training label. A blank means we did not find it in the paper.

---

## 1 · Title

**Say.** "We work on making large language models answer faster. Today: what we read, the gap we see, and
the study we propose." Give the title question in one breath: do judges keep the target's answer? Say that
every word of it will be defined in the next ten minutes.

## 2 · Outline

**They know.** What an LLM is. Nothing about speculative decoding.

**Say.**
- Thirty seconds, no more. One sentence to hold the room: "We study methods that make large language models answer faster, and we ask whether the answers are still the same."
- Then the five parts: background, the six judges, the gap, our study, expected outputs and risks.
- "Speculative decoding" and "judges" are only names at this point. Do not define them here. Say that the background takes five slides, and that the idea of the whole talk is stated on one slide right after it (slide 8).

**Must stay.** The order of the talk.

**Next.** "First, why is generation slow at all?"

## 3 · Why generation is slow, and the idea of speculative decoding

**They know.** The plan of the talk. Still nothing about speculative decoding.

**Say.**
- One token per forward pass, and each token needs the previous ones: the passes cannot be run in parallel.
- The key fact: checking tokens that are already written is cheap. A pass that scores six tokens takes about as long as a pass that produces one, because the time goes into reading the weights from memory.
- So: a small draft model writes six tokens, one after the other, cheaply. The large target checks all six in one pass.
- Walk through the picture with the running example. Question: Anna has 3 boxes of 4 apples. The text so far is "Thus she has". The draft proposes "3 × 4 = 13 apples". The target agrees with the first four, disagrees on "13", writes "12" itself. The token "apples" after it is thrown away.
- Result: five tokens for one pass of the target, where the target alone would have needed five passes.

**Must stay.** Draft proposes a block; target checks the block in one pass.

**Next.** "What exactly does 'the target agrees' mean?"

**If asked.**
- *Why is checking cheap?* The cost of a pass is dominated by moving the weights through memory, which is the same for one token or for a few. Leviathan et al.: inference is "not bottlenecked on arithmetic operations, but rather on memory bandwidth and communication".
- *Is the draft model free?* No. It is small, so each of its tokens is cheap, but it counts. We come back to it with the speed metric.

## 4 · The exact rule: the same text as the target alone

**They know.** Draft, target, block, one pass.

**Say.**
- One sentence of recap first, since the slide no longer shows it: a small model proposes a block, the large one checks it in one pass.
- We work in greedy decoding: at each position the target's choice is its most probable token.
- The exact rule: a drafted token is accepted if and only if it is the target's choice.
- At the first rejection the target's own token is written, and the rest of the block is thrown away, because it was written after a token that is no longer there.
- New word: a mismatch is a position where the drafted token is not the target's choice. We will use this word until the end.
- The guarantee: the text is exactly the one the target would have written alone. Only the number of target passes changes.
- One sentence on sampling: the same guarantee exists with a probabilistic rule, and the draft is then accepted as often as the two models agree (one minus the total variation distance).

**Must stay.** Exact rule = same text as the target, fewer passes. Mismatch = the draft's token is not the target's choice.

**Next.** "So the speed depends on how often the draft is accepted. Can we just raise that?"

**If asked.** *Why greedy?* It makes every run reproducible, which we need to compare answers one by one. Sampling is kept for a robustness check at the end.

## 5 · Exact decoding has a ceiling

**They know.** The exact rule; a rejection discards the rest of the block; the draft is accepted as often as the models agree.

**Say.**
- Read the "So far" line.
- There is a theorem: among all rules that keep the target's output, none rejects less often. The exact rule is already the best of its kind.
- And an experiment from the Judge Decoding paper: they let GPT-4o draft for a 405-billion-parameter Llama. GPT-4o's answers are excellent, yet only about two tokens are accepted before the first rejection. Human-written Wikipedia summaries: about three.
- The diagnosis in red: the exact rule checks whether the token is the one the target would have picked, not whether it is good.

**Must stay.** Exact verification measures alignment, not quality.

**Next.** "Let us see what that throws away, on our example."

**If asked.** *How much does the acceptance rate change the speed?* One rejection throws away the rest of the block. With blocks of five tokens, an 80% acceptance gives about 3.7 tokens per target pass, and 60% gives 2.4. The target alone writes one. This point was on the slide until the rehearsal; the formula is under "Removed from the slides".

## 6 · What exact verification throws away  *(take your time)*

**They know.** Mismatch; the first rejection ends the block.

**Say.**
- Same question about apples. Alone, the target would write "Thus she has 3 × 4 = 12".
- The draft proposes "So she has 3 × 4 = 12". Same computation, same answer. One word differs.
- Read the table row by row. Exact rule: mismatch at position 1, the target writes "Thus", and the seven other tokens are thrown away although they were right. One token for this pass.
- A tolerant rule would keep "So": eight tokens for this pass.
- This mismatch is harmless: the wording changes, the answer does not.
- But "13" where the target writes "12" is also a mismatch, and that one is harmful. A tolerant rule must still reject it.

**Must stay.** Some mismatches are harmless, some are harmful, and the exact rule treats them alike.

**Next.** "There are two ways to get past the ceiling."

## 7 · Relax the verification

**They know.** Harmless and harmful mismatches.

**Say.**
- First way: a better draft model. EAGLE-3 is the best known example: it trains a small drafting head for each target. Strong numbers, but one head per target, and the gain drops outside its training domain. And the test stays exact, so "So" against "Thus" is still rejected.
- The alternative, which is the one we study: change the test itself, and accept a mismatch when it is harmless.
- The methods that do this are called judges. They report 20 to 40 tokens accepted per target pass.
- The price: the output is no longer guaranteed to be the target's. This is what "lossy" means.
- Read the question in red. Everything that follows is about how each method answers it.

**Must stay.** Judges trade the guarantee for speed; the whole question is which mismatches to accept.

**Next.** "Before the six methods, the idea of the whole talk on one slide."

**If asked.** *Why not just use EAGLE-3?* The two are complementary: a judge can sit on top of any draft model. We study the verification side because it is the less measured one.

## 8 · Main idea

**They know.** Draft, target, the exact rule, mismatch, harmless and harmful, judges, lossy. Every word of the paragraph now has a meaning for them.

**Say.**
- Read the block slowly. It is the whole talk in five sentences.
- The first three are the recap of the last five slides: the model is slow, a small one writes ahead and the large one checks, judges make the check tolerant.
- The last two are our point: judges are evaluated on speed and on a benchmark score. Nobody measures whether the answers are still the large model's, nor which tolerated tokens changed them.
- Announce what follows: "The next slides show how each judge decides what is harmless. Then we come back to this missing measurement."

**Must stay.** Speed and score are measured; whether the answer is still the target's is not.

**Next.** "All judges share one structure."

## 9 · One template for all judges

**They know.** Exact rule, mismatch, harmless, lossy.

**Say.**
- One sentence of recap first: a mismatch is a drafted token that is not the target's choice; some are harmless, some change the answer.
- Every judge keeps the draft, the target and the single pass. Only the acceptance test changes.
- The boxed formula: keep the token if the exact rule accepts it, OR if the judge says it is harmless.
- Because of the OR, a judge only ever rescues tokens that the exact rule would reject. It never rejects more.
- New word: a relaxed token is a token that is in the answer only because of the judge. These are the tokens our study follows.
- Judges differ on two things: the signal the judge looks at, and where its training labels come from.

**Must stay.** keep = exact OR judge. Relaxed token = kept only thanks to the judge.

**Next.** "Six methods, one family tree."

## 10 · Who decides that a mismatch is harmless?

**They know.** The template; that judges differ by signal and by labels.

**Say.**
- Read the picture as a story. Judge Decoding: a human decides. AutoJudge automates it with the final answer. SelfJudge generalises it with the target's own likelihood. Pivot-aware SD changes the objective.
- In green, two rules with nothing to train: FLy reads the target's outputs, JuDi explains what AutoJudge learned.
- Say aloud how the next six slides are built, since the slide no longer says it: idea, rule, result, flaw. "I will go fast; the summary table comes right after."

**Must stay.** Each method replaces one source of labels by another.

## 11 · Judge Decoding

**Say.**
- Idea: when the target reads a wrong token, its internal state shows it. Their example: forced to write "the capital of France is Berlin", the model continues "just kidding, it's actually Paris".
- So a linear probe on the target's hidden state can tell a real error from a rewording.
- Labels: 500 examples annotated by hand.
- Result: about 20 tokens accepted per target pass instead of 6.
- Flaw: manual labels, nothing released, and "correct" is learned per domain.
- Why the drop: they retrained the probe without any code example and tested it on a code benchmark. A probe that has never seen code cannot tell a harmless code token from a harmful one, so it lets wrong code through, and the score falls from 86.6% to 80.4%. A judge can only add acceptances, so a lower score always means it accepted something harmful.

**Must stay.** The first judge: a probe trained on human labels.

**If asked.** *16.4k parameters?* It is one weight per dimension of the hidden state of the 405B model.

## 12 · AutoJudge  *(take your time: everything later reuses it)*

**Say.**
- Idea: no annotator. Take the target's own answer. At a mismatch, put the draft's token instead, let the target finish, and compare the final answers. If the answer changed, the mismatch is "important", that is, harmful.
- Insist on the two stages. Stage one happens offline: a search applies this test to the training problems and produces labels. It is slow, about a minute per problem.
- Stage two happens during decoding: a small classifier looks at the hidden state and guesses the label. It cannot run the test, because the rest of the answer does not exist yet.
- "Keep these two apart: the labels are reliable but slow, the classifier is fast but guesses."
- Result: over 40 tokens per target pass for at most one point of accuracy.
- Flaw: needs an answer a program can check; the search is expensive; and the labels are unstable.

**Must stay.** Labels (slow search, reliable) are not the judge (fast classifier, guesses).

**If asked.**
- *Unstable labels?* JuDi re-ran the search four times: only 25.4% of the tokens kept the same label.
- *What is the threshold?* Set so that the classifier catches at least 90% of the important tokens.

## 13 · SelfJudge  *(can be shortened)*

**They know.** AutoJudge's test: put the draft's token, let the target finish, compare the final answers (12).

**Say.**
- Idea: no answer checker either. Put the draft's token in place of the target's, and ask the target how likely its own next 20 tokens still are. If the likelihood barely moves, the token is labelled acceptable.
- One classifier for all tasks.
- Result: modest. About two more tokens per pass, for 1.6 points lost on average.
- The flaw is the word "local". The test reads the 20 tokens after the swap, and nothing beyond. What it says is "the text that follows still fits". It does not say "the final answer is the same".
- Give the picture of a token whose effect comes late (our example, not the paper's). The draft writes "each week" where the target wrote "each day". The sentence that follows reads just as well with both, so the score barely moves and the token passes. The word only matters at the last step, forty tokens further, where the total is computed: the final answer changes.
- One sentence for the rest: the gains are modest, and the cut-off on the score was set with AutoJudge's labels.

**Must stay.** SelfJudge checks the next 20 tokens, not the final answer.

**Short version.** "SelfJudge replaces the answer checker by the target's own likelihood over the next 20 tokens. It works on any task, with modest gains, but it never looks at the final answer."

**If asked.**
- *Why 20 tokens?* The paper reports that this length gave the best accuracy among those it tried.
- *Is the test not too strict, rather than too loose?* Both happen. The 20 tokens were written by the target after its own token, so they fit that token better than the draft's, and the score tends to underrate the draft's token. That is our reading; it was on the slide before the rehearsal. It may explain the modest gains. It does not remove the first problem.
- *What does "set with AutoJudge's labels" mean?* The cut-off on the score is chosen on 100 GSM8K questions, from the scores of the tokens that AutoJudge labels unacceptable, so that what AutoJudge rejects is rejected too. One task with a checkable answer is therefore still needed.

## 14 · Pivot-aware SD  *(can be shortened)*

**They know.** AutoJudge's test: put the draft's token, let the target finish once, compare the final answers (12).

**Say.**
- Idea: stop trying to keep the target's distribution; keep its chance of being right, called utility. A pivot is a token after which that chance drops.
- In practice, the labels are built like this. Take a drafted token that the exact rule rejects. Let the target finish the answer many times with this token, and many times without it. Count how often it ends on a correct answer in each case. If the success rate with the token falls clearly below the rate without, the token is a pivot.
- A small network is then trained to predict pivots, and during decoding it overrules a rejection when it predicts "not a pivot".
- The difference with AutoJudge, in one sentence: AutoJudge finishes the answer once and asks whether the answer changed; this method finishes it many times and asks whether the chance of a right answer dropped.
- Result on GSM8K: 2.46× against 1.57×, at 93 against 94.
- Two flaws. Say them one at a time, with the numbers of the slide.
- Flaw 1, the guarantee is conditional. The paper proves that nothing is lost if the network never misses a pivot (Lemma 1). A trained network misses some, and each missed pivot is a harmful token let through.
- Flaw 2, the rule itself lets some loss through. A token is "not a pivot" as long as the success rate with it stays above a fraction α of the rate without it. So a token that lowers the chance of a right answer a little is accepted. An answer contains many accepted tokens, each may take a little, and nothing limits the total.
- If a number helps (invented): ten accepted tokens that each keep 97% of the chance leave about 74% of it.
- The difference between the two: flaw 1 is about the network, which could be trained better. Flaw 2 is about the rule: a perfect network would still have it.
- What it gives on harder problems, same setting, AIME24: accuracy 57 against 73 for the exact rule. We cannot tell which of the two flaws weighs more in that drop.

**Must stay.** Many continuations and "is it still right?", where AutoJudge has one continuation and "is it still the same answer?". On an easy benchmark it looks free; on a hard one it is not.

**Short version.** "Pivot-aware SD labels a token as harmful when it lowers the target's chance of being right, measured over many sampled continuations. It looks free on GSM8K and loses 16 points on AIME24."

**If asked.**
- *How do the two notions differ on a concrete case?* A token that turns the target's wrong answer into a right one. For AutoJudge the answer changed: the token is important, rejected. For Pivot-aware SD the chance of being right went up: not a pivot, accepted. AutoJudge protects the target's answer; Pivot-aware SD protects correctness.
- *Which is cheaper?* AutoJudge: one continuation per mismatch. Pivot-aware SD: N continuations with the token and N without, for every rejected token.
- *What are N and the fraction?* The paper's main text gives only the symbols. A fraction of 0.8 is given in its appendix; we read that through a summary, not the text itself.
- *What else is in the labelling?* For a token labelled "not a pivot", an LLM reads one successful continuation and can turn the label into "pivot" if the reasoning is unsound. It never does the opposite.
- *Which is closer to our study?* Our flip metric is AutoJudge's notion (same answer as the target). Accuracy, which we report next to it, is this paper's notion.
- *Does Lemma 1 not rule out flaw 2?* No. The lemma is stated for the ideal definition, with zero tolerance. The labels used in practice tolerate a loss (the fraction α), so a network that reproduced them perfectly would still let small losses through. This is our reading of the paper.
- *And the speed on AIME24?* 2.51×. It was taken off the slide to keep the flaw short.

## 15 · FLy

**Say.**
- Nothing to train. The observation: after a real error the target keeps disagreeing with the draft; after a rewording it agrees again immediately.
- The rule in words: reject if the target is confident; otherwise accept the mismatch provisionally and look at the next six tokens; keep it if no new mismatch appears.
- No extra pass: everything is read from the pass that was run anyway.
- Result: at least 99% of the accuracy kept, 2.8× on a 70B target.
- Flaw: a heuristic; if draft and target follow the same wrong path, the test passes.

## 16 · JuDi

**Say.**
- JuDi looked at what AutoJudge's classifier had learned, and found that its score rises with the KL divergence between the two models' distributions.
- So their rule needs no classifier: accept the mismatch when the KL is small, unless the target is very confident.
- There is an argument for why: the KL and a linear judge are built from the same quantities (their Theorem 4.1; the computation is on appendix slide 32 if someone asks).
- Result: the number of accepted tokens roughly doubles for one to two points.
- Flaw: the KL measures how much the two models disagree, not what the disagreement does to the answer. Two mismatches with the same KL can be one harmless, one harmful.
- Keep for later, if asked: the evidence for "the judge was a KL" is one plot, without a correlation coefficient. Say it on slide 26.

**Must stay.** JuDi claims that the trained judges only rediscover model disagreement. We will test that claim (Q4).

## 17 · The six judges at a glance

**They know.** The six methods, one by one.

**Say.**
- Read one column: "harmless means". A human says so; the answer is unchanged; the meaning is preserved; the utility is preserved; the target re-aligns; the models agree.
- Read the trend line: the labels get more and more automatic, then disappear.
- Close the section with the red question: all six report gains. Gains measured how?

**Must stay.** Six definitions of "harmless", none with a guarantee.

## 18 · What each paper measures

**They know.** The six judges; that each reports more tokens per pass.

**Say.**
- One row per paper, one column per thing one could measure. Go through the columns once; the definitions are under the table.
- Three columns about speed and score. Tokens per pass: how many drafted tokens are kept each time the target runs. Wall-clock: the speed in seconds. Task score: the benchmark result. These three are full.
- Five columns about the answer itself. Open-ended: is the quality of free text checked, such as a chat reply or a summary, where there is no single right answer. Answer length: is the answer longer than the target's. Versus the target's answer: is it the answer the target gives alone. What changed: content or style. Which tokens and why: which tokens the judge let through and what they did.
- These five are almost empty.
- Say the key aloud, the slide only gives two words: a filled dot means measured, a hollow dot means partly (one figure, a small sample, or only as a training label), a blank means we did not find it in the paper.
- "Our study fills four of these five columns; open-ended text only through a similarity score on summaries."

**Must stay.** Speed and score everywhere; the answer itself almost nowhere.

**If asked.**
- *How was the table filled?* From our reading of the six papers. A blank means we did not find it, not that it is certainly absent.
- *Why is AutoJudge only "partly" on the target's answer?* It compares with the target's answer to build its training labels, not to evaluate the finished method.
- *Why "partly" under "which tokens"?* Five papers show something about the tokens they accept (examples, a figure), but none links those tokens to a changed answer.

## 19 · Same accuracy does not mean same answers  *(take your time)*

**They know.** Judges report a benchmark score close to the target's.

**Say.**
- "One might say: the score is the same, so the answers are the same. No."
- Invented example, 100 problems. The target alone is right on 80. With a judge, also 80.
- Read the table: 74 stayed right, 14 stayed wrong. But 6 went from right to wrong and 6 from wrong to right.
- Then the two sentences under the table, why flips matter. They show what the judge really changed, which the average hides. And nothing guarantees that the changes cancel: on harder tasks the answers lost may outnumber the answers gained.
- Accuracy sees 80 and 80. Twelve answers out of 100 changed.
- New word: a flip is a final answer that is not the one the target gives alone.
- This is documented in a neighbouring field, model compression: accuracy within 0 to 2%, while up to 13.6% of the answers flip.

**Must stay.** Accuracy counts right answers; it cannot see that they are not the same answers.

**If asked.**
- *Why care, if the score is the same?* Three reasons, in this order.
  1. *"Same accuracy" is a weak statement.* On 1,319 problems an accuracy is known to about one point. A judge can turn 30 right answers wrong and 10 wrong answers right: the score moves by 1.5 points, which looks like noise. Counted answer by answer, 30 against 10 is not noise (paired test, p ≈ 0.002). Flips see what the average hides.
  2. *The compensation may not last.* The answers that go from wrong to right are luck, not skill. On harder problems the luck goes and the damage stays: Pivot-aware SD is at 93 against 94 on GSM8K but 57 against 73 on AIME24, and an independent study finds 0.38 points lost on GSM8K against 6.67 on AIME. Flips on an easy benchmark may be the early sign of that. This is a hypothesis we can test, not an established fact.
  3. *Accuracy is one property among others.* An independent study finds that safety drops before accuracy does (0.74 of the target's score kept on attack tests, 0.90 on tasks). "Is the answer still the target's" covers what no benchmark score measures.
  - And be honest: if someone only wants a good average score on one benchmark, compensated flips do not matter to them. Our claim is not that flips are bad in themselves; it is that accuracy cannot tell whether a judge is harmless, and flips can. If the flip rate comes out at the noise floor, the judges are validated more strongly than any accuracy could do.
- *Do you compare the texts?* No. The texts almost always differ in wording. We compare the final answer, extracted as the benchmark does.

## 20 · Four shared blind spots

**They know.** The table of 18 and the example of 19.

**Say.**
- One: nobody compares the answers one by one. For each question there are two answers, the target's alone and the one written with a judge. The papers report how many of each are right; none counts how many differ. That count is the flips of the last slide, and "fidelity" is just its opposite: the share of questions where the answer stayed the target's.
- Two: the usual speed metric is biased. "Tokens per pass" goes up when the answer gets longer, and relaxed rules do write longer answers: 1.54 times longer at their loosest settings, in an independent study.
- Three: nobody explains which tolerated tokens changed the outcome.
- Four: no common protocol. Four comparison studies exist, and four of the six judges are in none of them.
- Read the red block: these are the words of the authors of those studies.

**Must stay.** Four gaps: fidelity, speed per answer, explanation, common protocol.

**Next.** "Each gap becomes one question of our study."

## 21 · Research questions and hypotheses

**They know.** The four blind spots.

**Say.**
- Q1, how often does each judge change the target's answer, at equal cost. "At equal cost" means: when the judges are set to save the same number of target passes. A judge can always look safer by accepting less, so they must be compared at the same speed.
- Q2, what does it save per answer. Q3, which relaxed tokens cause the changes.
- Q4, which signal tells a harmful mismatch from a harmless one. Q5, how far the judges are from a perfect judge.
- One hypothesis per question; read them. H4 is JuDi's claim, taken as a hypothesis to test.
- "Two expressions are not defined yet, noise floor and perfect judge. They come in the next slides."

**Must stay.** Five questions, each with its metric.

## 22 · Metric 1: answer fidelity (Q1)  *(take your time)*

**They know.** Flip, from slide 19.

**Say.**
- For each problem we have the answer of the target alone and the answer with a judge. Flip is the share of problems where the final answers differ.
- Now the noise floor. In theory the exact rule gives exactly the target's text. In practice the computer rounds numbers, and scoring a block in one pass does not round exactly like scoring token by token. When two tokens are almost tied, the winner can change, and the text continues differently.
- So even the exact rule produces a few flips. That number is the noise floor. A judge whose flip rate is at that level changes nothing we can detect.
- "Final answer" means a number in maths and the pass/fail results of the tests in code. For summaries there is no discrete answer; we use a similarity score instead.
- Last block: not all flips are alike. A flip is one of three kinds. Right to wrong: the judge broke a correct answer; that is the harmful kind. Wrong to right: the answer got better. Wrong to another wrong answer: accuracy does not move, but the answer is still not the target's.
- We always report the three counts. The change in accuracy is the second minus the first: accuracy only sees the difference, we show both terms.
- The total is used for one thing: the main figure, as the measure of "is it still the target's answer".

**Must stay.** Flip = changed final answers, split into harmful, beneficial and neutral. Noise floor = the flips of the exact rule, from rounding alone.

**If asked.**
- *Are the flips towards a right answer not a good thing?* For that answer, yes. The question is whether they can be relied on. If the small draft model really knows something the target does not, they are skill, and they should grow with the judge's tolerance in a stable way. If they are luck (the text drifted and landed well), they will not hold on another benchmark. We can tell the two apart: compare their rate with the rate of the harmful flips across tasks and thresholds, and look at them with the swap-back test. One paper, CoSpec, is built on the idea that the draft can be right against the target.
- *Then why count them as a loss of fidelity?* Fidelity and quality are two different questions. Fidelity: is this still the large model's answer? Quality: is the answer right? A flip towards a right answer is a loss on the first and a gain on the second. We report both and let the reader choose.
- *Which number would you put first?* The harmful flips, right to wrong: nobody wants them, whatever they care about.
- *Why not run the same decoder twice?* In greedy decoding the same run gives the same output; it would measure nothing. The floor has to come from changing the rule (exact against target alone) or the number format.
- *Is the floor large?* One published case: with exact speculative decoding, an accuracy moved from 93.9% to 95.4% when only the draft window changed (AutoJudge's appendix). We expect it near zero in 32-bit.

## 23 · Metric 2: speed per answer (Q2)

**They know.** A target pass; that relaxed answers can be longer.

**Say.**
- Three quantities. C-bar is the cost per answer: the mean number of target passes an answer needs. That is what the user waits for. Lambda is the length inflation: how much longer the answers are. Tau-bar is tokens per pass, the number the papers report.
- "At equal cost", in Q1 and on the main figure, means at equal C-bar.
- Tokens per pass is proportional to length divided by cost. Make the answer longer and it goes up, without any gain.
- Read the example: 100 tokens at 5 per pass is 20 passes. A judge at 8 per pass looks 1.6 times faster. If its answer is 150 tokens, it needs about 19 passes.

**Must stay.** We count target passes per answer (the cost), not tokens per pass.

**If asked.** *And the draft's time?* It does not depend on the acceptance rule for a given block size, so comparing rules by target passes is fair. Wall-clock is reported as a secondary number, all rules in the same code.

## 24 · The main figure of the study  *(take your time)*

**They know.** Flip and noise floor (22); target passes (23).

**Say.**
- "This is the figure the whole study produces. It is a sketch of what we expect; there is no data yet." Say it: the slide no longer carries that caption.
- Start with one dot. One dot is one run: one judge, with one value of its threshold, on all the problems of the benchmark. From that run we get two numbers. How many final answers differ from the target's: that is its height. How far its cost per answer is below the exact rule's: that is its position to the right.
- The black dot is the exact rule: nothing saved, and its height is the noise floor, drawn as the grey band.
- Each judge has a threshold. A strict threshold gives a dot close to the exact rule. A loose one gives a dot further right and higher: faster, more answers changed. Joining the dots of one judge gives its curve.
- Where do we want to be? Bottom right: many passes saved, no answer changed.
- How to compare two judges: at the same cost, on the dotted line, the lower curve is the better judge. The open circles are read off the curves; they are not runs.

**Must stay.** One dot = one run; one curve per judge; lower and further right is better.

**How a dot is computed** (invented numbers, in case someone asks):

| Run | Target passes per answer | Passes saved | Answers changed |
|---|:-:|:-:|:-:|
| exact rule | 20 | 0% | 0.5% (noise floor) |
| judge A, strict threshold | 18 | 10% | 0.6% |
| judge A, medium threshold | 15 | 25% | 2% |
| judge A, loose threshold | 12 | 40% | 6% |

Passes saved = 1 − 15 / 20 = 25%. Answers changed = number of problems whose final answer differs from the
target's, divided by the number of problems.

**If asked.**
- *Why a sketch with these shapes?* We expect a curve to stay flat near the exact rule and to rise when the threshold loosens. If the real curves stay inside the grey band, the judges keep the answers: that is also a result.
- *Why does the same figure come back on slide 27?* On purpose: there we add one point to it, the oracle.

## 25 · Metric 3: which relaxed tokens caused the change (Q3)

**They know.** Relaxed token (9); flip (19); AutoJudge's test (12).

**Say.**
- Take an answer that flipped. It contains some relaxed tokens, in order.
- The swap-back test: replay the answer, keep it up to the first relaxed token, then switch the judge off and let the exact rule finish. Does the target's answer come back? If yes, that token was harmless. Keep one more relaxed token and try again.
- The culprit is the first relaxed token after which the target's answer no longer comes back.
- Say it plainly: this is AutoJudge's test. AutoJudge uses it before decoding to build labels. We use it after decoding, on what each judge really accepted, to explain its failures.
- For each relaxed token we record what it is (a digit, an operator, a word) and what the signals said about it.
- Comparing culprits with harmless relaxed tokens tells us what a harmful token looks like.

**Must stay.** For each changed answer we find the token that changed it.

**If asked.**
- *Is that new?* The test is not. Applying it to the accepted tokens of several judges, as an error analysis, is what we did not find.
- *Cost?* A few completions per flipped answer, and only flipped answers.

## 26 · Q4: which signal knows that a mismatch is harmful?

**They know.** AutoJudge's two stages (12); the signals of each judge (15, 16).

**Say.**
- Read the "So far" line: the search gives reliable labels; every judge has to guess them.
- AutoJudge published the labels of its search on GSM8K. We use them as the truth.
- Each judge relies on one number computed at the mismatch: the KL for JuDi, the entropy for FLy, the score of a classifier for AutoJudge and SelfJudge.
- The test: sort the labelled mismatches by one signal. If the signal is good, the harmful ones are all at one end. The area under the ROC curve measures that: 0.5 is chance, 1 is perfect.
- Say why, the slide no longer does: JuDi claims the trained classifier only rediscovers the KL, on the evidence of one plot. This test puts a number on that claim, and tells whether training a judge adds anything to signals that cost nothing.

**Must stay.** One number per signal: how well it separates harmful from harmless.

**If asked.** *Is that not circular for AutoJudge's classifier?* It was trained on these labels, so it is evaluated only on problems kept apart.

## 27 · Q5: how far from a perfect judge?  *(take your time)*

**They know.** The main figure (24); labels against classifier (12).

**Say.**
- "You have seen this figure three slides ago. It is the same one, with one more point. Still a sketch, no data." Say it explicitly: the slide no longer does, and nobody should look for a difference in the curves.
- The new point is the oracle, in green. It is one more run: a judge that reads AutoJudge's labels instead of guessing them. It accepts every harmless mismatch and rejects every harmful one.
- Nobody can use it in practice: the labels need the complete answer. It is a reference.
- Where does it land? No more flips than the noise floor, and as many passes saved as these labels allow.
- On slide 24 we read the figure vertically: at the same cost, who changes fewer answers. Here we read it horizontally: at the same damage, none, who saves more passes.
- The open circle is the best a real judge does while staying at the noise floor. The distance from it to the green point is what a better judge could still gain.
- Small gap: the judges are near their limit, and that is the result. Wide gap: a better acceptance rule is possible.

**Must stay.** The oracle is the best a judge could do; the gap to it says whether a new method is worth building.

**If asked.**
- *So AutoJudge is the oracle?* No. Its labels are; its classifier guesses them, and its threshold is set cautiously, so it also rejects many harmless mismatches.
- *Is the oracle the true optimum?* No. It is the best under AutoJudge's definition of harmless and its greedy search.
- *What better rule do you have in mind?* A threshold that depends on the context instead of a constant one: see "Removed from the slides" below and appendix slide 34.

## 28 · Experimental grid

**Say.**
- Two model pairs, a 1B drafting for an 8B as the main one.
- GSM8K first, then harder maths, code, and summaries.
- Seven rules: the exact one as reference, two simple baselines, and the four judges whose material is public.
- The two baselines: top-k accepts a drafted token that is among the target's k most probable ones. The entropy gate accepts a mismatch whenever the target hesitates.
- Every rule is swept over a few thresholds, to draw its curve.
- Greedy decoding, the same block size for all.
- Judge Decoding is left out: nothing is released.

**Must stay.** Seven rules, one main pair, one loop.

**If asked.**
- *Are the entropy gate and FLy the same thing?* No. FLy is the entropy gate plus a second check: after accepting, it looks at the next six tokens and withdraws the acceptance if a new mismatch appears. Running the gate alone shows what that second check adds.
- *What code exists? How much compute?* See "Removed from the slides" below.

## 29 · Expected outputs and risks

**Say.** Outputs: the curves, the length inflation, the description of the harmful tokens, the judges against the oracle, and an open harness. Then the three risks: the effect is small, in which case the result is that judges keep the answers; GSM8K is too easy, hence harder tasks next; a small target is often wrong, hence agreement and accuracy reported separately.

## 30 · Summary

**Say.** Read the block. Then ask your questions aloud, since they are no longer on the slide: access to the DGX; which open-ended task; whether the supervisor knows a paper that already compares the answers of judges with the target's; where to publish.

---

## Appendix slides

- **31 · Reading list.** Sixteen papers.
- **32 · The KL as a quadratic form.** For the question "why would a KL replace a judge?". The last sentence matters: it shows the two can carry the same information, not that they do.
- **33 · The four independent studies.** For "has nobody compared these methods?". They compared mostly training-free rules, on scores and speed.
- **34 · One round is the choice of a prefix.** The formal version of the threshold idea, for "what better rule do you have in mind?".

## Removed from the slides, kept here for questions

Five slides were taken out at the review, and one point of slide 5 ("speed is agreement") at the rehearsal. Their content is what the supervisor is most likely to ask about.

**What exists (code and data).**

| Method | Repository | Provides | To do |
|---|---|---|---|
| JuDi | `sunshy-1/JuDi` | code for Llama 1B/8B on GSM8K and LiveCodeBench | nothing to train |
| FLy | `AMD-AGI/FLy` | code, a `fly` command line | nothing to train |
| AutoJudge | `garipovroma/autojudge` | search, training and evaluation code; the output of its search on Hugging Face (`mightyneighbor/Autojudge`, about 129 GB); no trained classifier | fit a logistic regression |
| SelfJudge | `naver-aics/SelfJudge` | code and trained classifiers for Llama 1B/8B and Qwen2.5 0.5B/7B | nothing to train |
| Pivot-aware SD | `amir-zsh/PAD` | partial code, no weights | redo ourselves, optional |
| Judge Decoding | none | nothing | excluded |

No large model is retrained. Datasets: GSM8K (1,319 test problems), MATH500, MBPP, 500 CNN/DailyMail articles.

**Compute (our estimates).** The GSM8K grid is 1,319 problems × 7 rules × about 4 thresholds × 2 pairs ≈ 74,000 answers, of the order of 100 to 150 GPU-hours with an 8B target. Redoing AutoJudge's search would cost about 136 GPU-hours for this pair (65.6 s per problem); we reuse its labels instead.

**Methodology, five rules.**
1. One decoding loop of our own, where a rule is only an acceptance function. The papers use different engines, so their published speeds are not comparable.
2. Each rule first reproduces one published number (JuDi: 10.61 → 17.35 accepted tokens on GSM8K, Llama 1B/8B).
3. Noise floor first: the exact rule against the target alone, in 16-bit and in 32-bit numbers.
4. Whole curves, not single points, with a paired bootstrap over problems.
5. Accuracy and flips reported separately.

**Steps, in order.** Setup; reproduce JuDi and SelfJudge with their code; write the common loop; plug the rules; noise floor; main grid on GSM8K (Q1, Q2); swap-back test (Q3); signal ranking and oracle (Q4, Q5); other tasks; robustness checks; write.

**The idea for a better rule (only if Q5 shows a wide gap).** AutoJudge keeps a mismatch when its risk score is below a threshold that is the same everywhere. A mismatch that unlocks nine clean tokens is worth more risk than one that unlocks two. So let the threshold depend on the context, first of all on the number of tokens the acceptance unlocks. A constant threshold is a special case, so we start from AutoJudge and add one thing at a time. Close prior work: ASD (2026) keeps the longest prefix within a risk budget without training; DIVERSED (2026) learns its rule and gains 3 points of acceptance. Without the audit there is no trustworthy metric to judge such a rule.

**How acceptance becomes speed.** With a block of γ tokens and a probability α that each drafted token is accepted, one target pass writes on average 1 + α + α² + … + α^γ tokens. For γ = 5: 3.69 at α = 0.8, 2.38 at α = 0.6.

**The two risks taken off the risks slide.** Someone publishes it first (three comparison studies appeared in 2026; our angle is fidelity to the target's answer, the judges, and the swap-back explanation). A paper we have not read already does it (ASD and MARS must be read in full first).

## Questions to expect

| Question | Answer |
|---|---|
| Why does it matter if accuracy is the same? | See the three reasons under slide 19: an accuracy is too coarse to see a judge's effect, the compensation may vanish on harder tasks, and accuracy is only one property. |
| Is AutoJudge the oracle? | No. Its offline labels are the reference; its classifier guesses them (slides 12 and 27). |
| Are the entropy gate and FLy the same? | No. FLy is the entropy gate plus a look-ahead check on the next six tokens (slide 28). |
| What if nothing changes? | Then "judges keep the target's answer" is a result that has not been published for these methods. |
| Why is GSM8K enough? | It is not: an independent study finds that the accuracy lost grows with difficulty (0.38 points on GSM8K, 6.67 on AIME). GSM8K is first because all released material is for it; harder tasks follow. |
| Why target passes and not seconds? | Seconds depend on the engine and the GPU; the papers use different engines. Passes are comparable. Seconds are reported too, in one code base. |
| Why not include Judge Decoding? | Neither code nor data is public; the later papers exclude it for the same reason. |
| Are you sure nobody did this? | No. None of the papers we read does. Two still have to be read in full (ASD, MARS). We ask the supervisor. |
| Will you propose a method? | Only if the gap to the oracle is wide (slide 27, and the notes above). |
| What does "relaxed" answers being longer mean? | With a tolerant rule the text drifts from the target's and tends to add reasoning; an independent study measured 1.54 times longer answers at the loosest settings. |

## Where each number on the slides comes from

Status: **paper** = read in the paper's text or tables; **abstract** = abstract only; **repo** = stated on the
repository or dataset page; **ours** = our own example or estimate.

| Slide | Number or statement | Source | Status |
|:-:|---|---|---|
| 3 | checking a few tokens costs about one | Chen et al. 2023; Leviathan et al. 2023 | paper |
| 5 | "any unbiased algorithm cannot have fewer rejections" | Yin et al., NeurIPS 2024, Theorem 2 | paper |
| 5 | GPT-4o: about 2 tokens; Wikipedia: about 3; reversed roles | Judge Decoding, Sec. 3.2 and Fig. 2 | paper |
| 7 | EAGLE-3: 5.58×; 3.02×; 3.83× → 1.56× | EAGLE-3 Table 1 (13B chat model); Spec-Bench; FLy Sec. 3.2 (70B target) | paper |
| 7 | 20 to 40 tokens per pass, about 6 with the exact rule | Judge Decoding 19.7 against 6.3; JuDi 30.55; AutoJudge over 40 | paper |
| 11 | 19.7 against 6.3; 129 against 59 tokens/s; 500 examples; 16.4k; 86.6 → 80.4 | Judge Decoding, Table 1 and Sec. 4 | paper |
| 11 | "it lets wrong code through" | our reading: a judge only adds acceptances, so a lower score means harmful tokens were accepted | ours |
| 12 | 65.6 s per problem; 90% recall; over 40 tokens for at most 1 point | AutoJudge, appendix, Sec. 3.3, Fig. 3 | paper |
| 12 | 2,700 GPU-hours; 25.4% | JuDi, Sec. 3.2 (its measurements of AutoJudge) | paper |
| 13 | 20 tokens; +2.2 tokens for −1.6 points; +23%, +46%; threshold set with AutoJudge's labels | SelfJudge, Sec. 4 and Tables 1, 3 | paper |
| 13 | a swapped token can pass the test and change the answer more than 20 tokens later | what a 20-token window cannot see | ours |
| 14 | 2.46× against 1.57×, 93 against 94; AIME24: 57 against 73 (its 2.51× is now only in these notes); Lemma 1 | Pivot-aware SD, Table 1 and Sec. 3.2 | paper |
| 14 | the losses add up and nothing limits the total | a tolerance applied token by token, with no budget for the whole answer | ours |
| 14 | labels from N continuations with and without the token; pivot if the rate with it is below a fraction of the rate without; only tokens the exact rule rejects | Pivot-aware SD, Sec. 3.3 | paper (the values of N and of the fraction are not in the text read) |
| 15 | θ = 0.3, W = 6; 99%; 2.8× and 5.1×; no extra pass | FLy, abstract, Sec. 2 and Table 1 | paper |
| 16 | 13.35 → 30.55 (about 1 point); 10.61 → 17.35 (about 2 points); the 0.9 condition; Theorem 4.1 | JuDi, Sec. 4 and 5.2 | paper |
| 16 | the exact form of the rule (KL below τ) | JuDi, appendix algorithm | read through a summary, not verbatim |
| 16 | venue EMNLP 2026 | JuDi's repository page | repo |
| 19 | the 100-problem table | invented illustration | ours |
| 19 | 0 to 2% accuracy, up to 13.6% flips | Dutta et al., NeurIPS 2024 | abstract |
| 20 | 1.34× more tokens, 1.54× longer | Wang, Xu, Gu, Zhang 2026 | abstract |
| 20 | the two quotations | Wang, Xu, Gu, Zhang 2026; Zhang et al. (IEEE S&P 2027) | paper |
| 23 | the 100 / 150 token example | invented illustration | ours (checked) |
| 28 | τ from 0.1 to 0.9 | JuDi, Table 1, 1B/8B pair | paper |
| 33 | 0.38 and 6.67 points; 0.74 and 0.90 | Wang, Zhou et al. 2026; Zhang et al. | paper |
| notes | 3.7 and 2.4 tokens per pass (blocks of 5, acceptance 80% and 60%) | computed: 1 + α + … + α⁵ | ours (checked) |
| notes | repositories and what they contain; 129 GB | the six pages, read on 2 December 2026 | repo |
| notes | 74k answers; 100 to 150 GPU-hours; 136 GPU-hours | 1,319 × 7 × 4 × 2; our estimate; 65.6 s × 7,473 problems | ours |
| notes | DIVERSED gains 3 points | DIVERSED, Table 1 (72.61% against 69.49%) | paper |

## To check yourselves before the meeting

- The cells of the table on slide 18 come from our reading of the six papers, partial for some. Skim the
  evaluation section of each before defending a blank cell.
- Slide 14, "the losses add up", and slide 13, the token that passes the test and changes the answer more than
  20 tokens later, are our own analysis, not statements of the papers. So is "biased against the draft's
  token", which is now only in these notes.
- The released AutoJudge files were not downloaded: check that they contain what the ranking of the signals
  and the oracle need (the texts and positions of the mismatches, not only hidden states). If not, the search
  has to be re-run on a few hundred problems (65.6 s each).
- Read ASD and MARS in full before saying that nobody compares answers with the target's.
- The names on the title page (authors, laboratory, supervisor) were taken from Houssem's slides.
