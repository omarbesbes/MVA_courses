# Speaker notes: progress report

One section per slide. Numbers come from `judge-audit/results/dce/` (Llama) and
`judge-audit/results/preliminary/` (Qwen); `judge-audit/HANDOFF.md` has the details.

**1. Title.** Progress since the bibliography deck: the harness, AutoJudge's labels, a first answer to Q4.

**2. Where we stand.** Five questions; everything that needs no GPU is done. Q4 has a first answer on
AutoJudge's own labels. Q1, Q2, Q5 and Q4 on new data are ready to run but need a GPU that holds both
models. Q3: the decoding logs already keep every relaxed token; the swap-back analysis is still to write.

**3. One harness for every rule.** The template of the bibliography deck, made into code: one loop, and
a rule only supplies J. The search and the oracle are part of it: the oracle's text is what the search
ends with, so its cost needs no extra run. Cost is counted in target passes.

**4. How we know the harness is right.** The point is that every number later comes from code whose
key properties are tested: exact rule = target, search = literal definition, oracle replay = search
cost. The real-pair numbers are one problem on a small pair: they show it runs, not what the oracle saves.

**5. AutoJudge's published labels.** Two files, about 150,000 labelled mismatches each, about one in
five harmful. Our prompts match theirs token for token, so our own searches will use the same prompt
their judge was trained on.

**6. Three things the labels do not say.** Each was found by checking the data against the models, not
from the paper. The common lesson: a label is one run of one pipeline. Step 1b will say how many labels
change when only the precision changes; JuDi reports large instability over repeated trials.

**7. Our judge matches the published one.** 0.791 on held-out problems; the published head 0.786. Say
that the published head may have seen these problems, so this supports our training rather than
proving it. The judge reads our float32 features almost exactly as it reads theirs (0.0008).

**8. The ranking.** Blue: judges that read hidden states. Orange: signals computed from the two
distributions. Read the right column: at a fixed recall of 90% of harmful mismatches, how many harmless
ones each signal lets through.

**9. What it says.** H4 is not supported on these labels: the trained judge keeps twice as many harmless
mismatches as the best free signal. Entropy alone is at chance, even inverted. Stress the caveats: this
tests entropy as a signal, not FLy as a method (FLy is tested by Q1), and the labels are AutoJudge's.

**10. Next.** Phase 1 first (shared with the course project), phase 2 starts by itself afterwards. The
blocker is hardware: a GPU of about 40 GB.

**11. Q5.** Schematic until steps 1c and 1d are in. Replace the dashed box with the costs figure.

**12. Q1 and Q2.** Schematic until phase 2 is in. Replace the dashed box with the summary figure.

**13. Summary.** Done, next, and what is needed.

**Appendix.** Full ranking table; the evidence that the published data is bfloat16.
