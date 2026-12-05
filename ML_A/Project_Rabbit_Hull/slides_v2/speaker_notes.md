# Speaker notes, talk V2: about 10 minutes, three equal parts

Context (slides 2–4), the authors' solution (5–7) and the limitations (8–11) each take about three minutes.
Numbers to remember are in bold.

## Context (about 3 minutes)

**2. What is in the features of DINOv2?** DINOv2 turns an image into 261 tokens of dimension 768. It is trained
without labels, by matching a teacher's distribution over learned prototypes, and used frozen: one linear layer
on top classifies, segments, estimates depth. Hence the question: what do the features contain, and how is it
organised? Attribution maps say where the model looks, not what it computes, and single neurons respond to
unrelated concepts, so interpretability looks for other variables.

**3. The working hypothesis.** The linear representation hypothesis: a token is a sparse sum of many unit
directions, more than the dimension. It is plausible because of superposition: near-orthogonality is cheap in high
dimension (random atoms: inner products **0.036** typically, **0.23** at most). And a dictionary is identifiable
from the statistics of its codes, their sparsity or their independence, not from the set of activations.

**4. Finding concepts is dictionary learning.** A ≈ Z D under a constraint: k-means, PCA, NMF, archetypal analysis,
sparse autoencoders. Each constraint presupposes a geometry (the figure). SAEs scale but are unstable; the
archetypal SAE keeps atoms in the hull of the data and is stable. Other work already moves beyond directions.

## The authors' solution (about 3 minutes)

**5. The dictionary and what it reveals.** 32,000 atoms, 8 active per token, R² above 88%. Part I: each task uses a
low-dimensional family of concepts; the "Elsewhere" concepts fire around the object, only if it is present.
Part II: dense positional concepts, clustered and antipodal atoms, smooth token clouds within an image. The
linear picture is too narrow.

**6. The proposal.** A token is a sum of one point from each of a few polytopes: the Minkowski representation
hypothesis. A concept becomes a point or a region; more of it means closer to an archetype.

**7. Why attention, what evidence, what consequences.** A head outputs a convex combination of its values; heads are
added, so outputs lie in a Minkowski sum. Three signatures: chords leave the data, archetypal analysis beats the
SAE, co-activations form blocks. Consequences: bounded steering, non-identifiability from one layer. The authors
call this compatible evidence, not proof.

## Limitations (about 3 minutes)

**8. Box or simplex.** A bounded linear feature is a tile with two archetypes, so the linear hypothesis is a special
case. The only difference is whether the codes of a group share a unit budget. The hexagon is three segments and
two triangles at once: the set cannot tell the hypotheses apart, only the codes can.

**9. No polytope after LayerNorm.** The attention argument holds for any softmax, even with random weights, and its
polytopes change with every image. After the last LayerNorm all tokens lie on an ellipsoid (**1 ± 1e-7**), which
contains no segment: no exact Minkowski sum.

**10. E1 and E2.** Chords leave any finite sample in high dimension, even inside a convex polytope; a Gaussian with the
tokens' covariance gives the paper's picture (**0.50** both). And k-means with ten centroids per image also beats the
SAE (**0.21 < 0.227**).

**11. E3.** Blocks mean one group per token: a union of clusters. A true sum activates all tiles together and gives a
dense matrix. On DINOv2 the blocks follow the image classes.

**12. Conclusion (30 s).** Context: features read as sparse directions. Solution: a stable dictionary, evidence that the
linear picture is too narrow, and a polytope hypothesis. Limitations: nested hypotheses, no exact polytope after
LayerNorm, signatures passed without archetypes. Decisive test: box or simplex, on the codes.

## Likely questions

- *Did you use the paper's SAE?* No; we reproduced its archetypal-analysis numbers and placed its SAE level on our
  axes. The box-or-simplex test on its codes remains to be done.
- *Doesn't nesting make the hypothesis empty?* No: it adds a testable constraint, the unit budget inside tiles.
- *Is the LayerNorm argument fair to an approximate hypothesis?* It rules out the exact statement; locally, where the
  ellipsoid is flat, the hypothesis can still be a good model.
- *Why a Gaussian null?* Convex support, no archetype, same first two moments as the tokens.
