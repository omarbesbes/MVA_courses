"""
Voice-over script of "Box or Simplex?", one entry per beat, grouped by scene.

The scenes (scenes_*.py) call self.say(key) or self.caption(..., say=key): the clip starts and the picture
waits for it, so the timing follows the voice. make_voice.py synthesises voice/<key>.wav from tts_text(text);
make_srt.py turns the same lines into subtitles.

Text is written as it should read in subtitles (digits, symbols). tts_text() rewrites it for the speech
engine: numbers into words, a few respellings (TTS_FIX).
"""

import re

SCENES = [
    # ------------------------------------------------------------------ opening
    ("S00_Intro", {
        "intro_hello": "This video explains a research project, from the ground up. "
                       "No background is assumed: every idea is introduced when it is needed, with a picture.",
        "intro_paper": "The project studies a recent paper, Into the Rabbit Hull, by Thomas Fel, Binxu Wang and "
                       "colleagues, published at ICLR 2026.",
        "intro_paper2": "The paper looks inside a vision model called DINOv2, and proposes a new picture of how the "
                        "model stores concepts: the Minkowski representation hypothesis.",
        "intro_question": "My project asks a simple question about that hypothesis: what does it really claim, "
                          "and how far does the evidence go? Five contributions answer it.",
        "intro_plan": "Here is the plan. First, the background: vectors, the vision model, and the usual way of "
                      "reading concepts out of it. Then a little geometry: averages of points, polytopes, and "
                      "sums of shapes.",
        "intro_plan2": "Then the paper's hypothesis, and its evidence. And finally the five contributions, one by one, "
                       "and what they add up to.",
    }),
    # ------------------------------------------------------------------ part 1: background
    ("S01_Vectors", {
        "vec_list": "Let's start with the basic object: a vector. A vector is just a list of numbers. "
                    "This one has two numbers: 3, and 2.",
        "vec_point": "We can draw it as a point in a plane: 3 steps to the right, then 2 steps up. "
                     "Two numbers, two dimensions. We often draw an arrow from the origin, the point 0, 0, to the point.",
        "vec_more": "A list of three numbers is a point in space. And a list of 768 numbers is a point in a space "
                    "with 768 dimensions.",
        "vec_carry": "We cannot draw that space. But distances, straight lines and averages work there exactly as "
                     "they do in the plane. So every picture in this video is drawn in two dimensions, and the "
                     "ideas carry over.",
        "vec_add": "Two operations will matter. Adding two vectors: add them number by number. "
                   "In the picture, put the second arrow at the tip of the first.",
        "vec_scale": "And scaling: multiply every number by the same factor. The point slides along a straight line "
                     "through the origin. That line is a direction.",
        "vec_dist": "Finally, the distance between two points is the length of the straight segment that joins them.",
    }),
    ("S02_Model", {
        "mod_where": "Now, where do our vectors come from? From a vision model: a neural network that looks at "
                     "images. The one studied here is DINOv2, made by Meta.",
        "mod_patches": "The model first cuts the image, 224 pixels on a side, into a grid of 16 by 16 small squares "
                       "called patches, each 14 pixels wide. That makes 256 patches.",
        "mod_tokens": "Each patch becomes a vector of 768 numbers, called a token.",
        "mod_special": "The model adds five extra tokens that belong to no patch: a class token, which summarises "
                       "the whole image, and four register tokens, which serve as scratch space. "
                       "That is 261 tokens in all.",
        "mod_blocks": "The tokens then pass through 12 blocks, one after the other. Each block does two things. "
                      "First, attention: every token gathers information from the other tokens of the image.",
        "mod_mlp": "Then a small network called an MLP processes each token on its own.",
        "mod_residual": "Both steps add their result to the token; they don't replace it. So the token is a running "
                        "sum, called the residual stream. We will come back to this.",
        "mod_output": "At the very end, a normalisation step rescales every token. Each patch now has its output "
                      "token: a point in 768 dimensions that describes what the model sees at that place.",
        "mod_dino": "DINOv2 was trained without labels: it learned by making its outputs agree across different "
                    "crops and masked versions of the same image. Nobody told it what a rabbit is.",
        "mod_question": "So what did it learn, and how is it written in these 768 numbers?",
    }),
    ("S03_Linear", {
        "lin_question": "That is the question of interpretability. The most popular answer is called the linear "
                        "representation hypothesis.",
        "lin_dir": "It says: each concept is a direction in the space. For example, one direction for fur, one for "
                   "ear, one for grass.",
        "lin_sum": "And a token is a sum of a few concept directions, each with a strength that is zero or positive. "
                   "This token is mostly fur, with a bit of ear, and no grass.",
        "lin_formula": "In symbols: the token x is the sum of z j times d j. The d's are the concept directions, "
                       "called atoms; together they form a dictionary. The z's are the strengths, called the code.",
        "lin_sparse": "Most strengths are zero: only a few concepts are active in a given token. "
                      "This is called sparsity.",
        "lin_superpos": "There are many more concepts than dimensions: tens of thousands of concepts, in 768 "
                        "dimensions. At most 768 directions can be mutually perpendicular, so the concepts must "
                        "overlap.",
        "lin_superpos2": "But since only a few are active at a time, they can share the space with little "
                         "interference. Here, five directions share a plane. This is called superposition.",
    }),
    ("S04_Dictionary", {
        "dic_learn": "If concepts are directions, how do we find them? We collect many tokens, and we look for a "
                     "dictionary such that every token is rebuilt well from just a few of its atoms. "
                     "This is called dictionary learning.",
        "dic_sae": "The usual tool is a sparse autoencoder. An encoder reads the token and outputs its code, with "
                   "only a few non-zero entries.",
        "dic_sae2": "A decoder multiplies the code by the dictionary, to rebuild the token. Both are trained so that "
                    "the rebuilt token is as close as possible to the original.",
        "dic_family": "Two classic methods belong to the same family. In k-means, each token is replaced by the "
                      "nearest of K centres: its code has a single one.",
        "dic_pca": "In PCA, each token is replaced by its closest point in the best flat subspace: a line, a plane, "
                   "or a flat space of a few dimensions, spanned by perpendicular directions called principal "
                   "components. Keep k-means and PCA in mind: they will "
                   "come back as yardsticks.",
        "dic_paper": "The paper trains a sparse autoencoder with 32,000 atoms on the tokens of 1.4 million images, "
                     "with 8 atoms active per token. An extra constraint keeps every atom close to the real data: "
                     "it is called an archetypal sparse autoencoder.",
        "dic_found": "The first two parts of the paper study this dictionary with careful measurements: which "
                     "concepts each task relies on, concepts that fire around an object but not on it, and the "
                     "geometry of the atoms. My project takes these measurements as they are.",
        "dic_odd": "But some findings fit the linear picture badly. A few atoms, meaning left, right, or bottom of "
                   "the image, fire on about a quarter of all tokens: not sparse at all.",
        "dic_odd2": "Some atoms come in opposite pairs, pointing in opposite directions.",
        "dic_odd3": "And inside one image, the tokens vary smoothly, as if they were blends of a few prototypes.",
        "dic_bridge": "Blends of prototypes: to make that precise, we need a little geometry.",
    }),
    ("S05_Convex", {
        "cvx_avg": "Take two points, a and b. A weighted average of them is a times one weight, plus b times "
                   "another, where both weights are zero or positive, and they add up to one.",
        "cvx_segment": "As the weight moves from zero to one, the average slides from a to b. The weighted "
                       "averages of two points form exactly the segment between them.",
        "cvx_tri": "With three points, the weighted averages fill the triangle. The three weights tell you where "
                   "you are: near a corner, that corner's weight is close to one. These weights are called "
                   "barycentric coordinates.",
        "cvx_simplex": "The set of all valid weight vectors, non-negative and summing to one, is called the "
                       "simplex. For three weights it is itself a triangle.",
        "cvx_budget": "Remember the key feature of a simplex: the weights share a budget of one. "
                      "If one weight goes up, the others must go down.",
        "cvx_hull": "With many points, the weighted averages fill the smallest convex shape that contains them, "
                    "like a rubber band stretched around them. This is the convex hull.",
        "cvx_polytope": "For finitely many points the hull is a polygon; in higher dimension, a polytope. "
                        "Its corners are its vertices. In this story, they are called archetypes.",
        "cvx_convex": "A shape is convex when the segment between any two of its points stays inside it. "
                      "Every hull is convex. This shape is not: the segment leaves it.",
    }),
    ("S06_Minkowski", {
        "mk_def": "Next, a way to add shapes. The Minkowski sum of two shapes, A and B, is the set of all sums "
                  "a plus b, with a taken from A and b taken from B.",
        "mk_segs": "Take a horizontal segment and a slanted one. Add every point of one to every point of the "
                   "other: you get a parallelogram. Sliding one shape along the other sweeps out the sum.",
        "mk_tri": "A triangle plus a segment: the triangle sweeps along the segment, and gives a pentagon.",
        "mk_facts": "Two useful facts. The sum of convex shapes is convex. And its corners are sums of corners: "
                    "each vertex of the pentagon is a vertex of the triangle plus an end of the segment.",
        "mk_zono": "Three segments in three dimensions add up to a box. In general, a sum of segments is called "
                   "a zonotope.",
    }),
    ("S07_AA", {
        "aa_intro": "One last tool: archetypal analysis. It describes a cloud of points with K archetypes, which "
                    "must themselves lie inside the hull of the data.",
        "aa_fit": "Each point is replaced by the nearest weighted average of the archetypes: the nearest point "
                  "of the polytope they span. Points inside are kept as they are; points outside are pulled in.",
        "aa_err": "The quality of such a description is its reconstruction error: the average squared distance "
                  "between each point and its replacement.",
        "aa_compare": "Compare it with k-means, where each point is replaced by one of K centres, and with PCA, "
                      "where it is replaced by its projection on a flat subspace.",
        "aa_between": "Archetypal analysis sits in between: more flexible than single centres, more constrained "
                      "than a whole flat subspace. We will make this precise later.",
    }),
    # ------------------------------------------------------------------ part 2: the paper
    ("S08_MRH", {
        "mrh_motive": "We can now state the paper's proposal. It builds on an idea of the cognitive scientist "
                      "Peter Gärdenfors: a concept is a convex region of a space, organised around typical "
                      "examples, its prototypes.",
        "mrh_tiles": "Take a collection of archetypes: points in the space. Group them into tiles. "
                     "Each tile spans a polytope: the convex hull of its archetypes.",
        "mrh_point": "A token, says the hypothesis, is built like this. Pick a few active tiles. In each one, take "
                     "a weighted average of its archetypes: a point of its polytope. Then add these points.",
        "mrh_rabbit": "The paper's example: a rabbit token could be a mix from an animal tile, near the rabbit "
                      "archetype, plus a mix from a position tile, mostly left, plus a mix from a depth tile, "
                      "near the foreground.",
        "mrh_formula": "In symbols, the definition has two items. One: the set of all tokens is the Minkowski sum "
                       "of the tile polytopes.",
        "mrh_formula2": "Two: each token is a sum over a few active tiles, with weights in a simplex inside each "
                        "tile. These weights are the token's code; the paper calls this block-convex coding. "
                        "Together, this is the Minkowski representation hypothesis.",
        "mrh_figure": "Here is the paper's own illustration: two tile polytopes, and their sum, a box-like polytope.",
        "mrh_compare": "Compare with the linear picture. There, a concept is a direction, and more of the concept "
                       "means a larger coefficient, with no natural limit.",
        "mrh_compare2": "Here, a concept is a region with corners, and the weights inside a tile are capped: "
                        "they sum to one.",
    }),
    ("S09_PaperArgs", {
        "pa_why": "Why would a network compute such a thing? The paper's main argument comes from attention. "
                  "Let's see how attention works.",
        "pa_scores": "Each token produces three vectors: a query, a key and a value. A token's query is compared "
                     "with the key of every token by a dot product: multiply number by number, and add up. "
                     "That gives one score per token.",
        "pa_softmax": "A function called softmax turns the scores into weights that are positive and sum to one.",
        "pa_avg": "The output is the weighted average of value vectors, one value per token. Weights that are "
                  "non-negative and sum to one: so the output lies in the convex hull of the values.",
        "pa_heads": "There are 12 such heads working in parallel, each with its own hull. A fixed linear map takes "
                    "each head's output into the token space, and maps a hull to a hull. The results are "
                    "added. So the output of an attention layer lies in a Minkowski sum of 12 polytopes. "
                    "This is a theorem, and it is correct.",
        "pa_evidence": "The paper then offers three pieces of evidence, measured on DINOv2 tokens. "
                       "This is their figure.",
        "pa_e1": "First: walk along the straight line between two tokens, and track the distance to the nearest "
                 "token in the data. It rises to a peak in the middle. Along a path that hops from neighbour to "
                 "neighbour, it stays low.",
        "pa_e1b": "The paper reads this as: the tokens do not fill a single flat space; they are organised in "
                  "pieces.",
        "pa_e2": "Second: describe the tokens of one image with archetypal analysis. From about ten archetypes on, "
                 "the error is below the sparse autoencoder's.",
        "pa_e3": "Third: fit many archetypes on many tokens, and record which archetypes are used together. "
                 "This matrix has blocks along its diagonal, as if archetypes came in groups.",
        "pa_conseq": "From the hypothesis, the paper draws consequences. Concepts are regions, not directions. "
                     "Pushing a token toward a concept saturates at the archetype.",
        "pa_conseq2": "And concepts cannot be recovered from one layer alone, because a sum of shapes can be split "
                      "in many ways.",
        "pa_caution": "The authors are careful: they call it a working hypothesis, with compatible evidence, "
                      "not proof. My project asks how far that evidence really goes.",
    }),
    ("S10_Method", {
        "me_q": "The project asks three questions. What does the Minkowski hypothesis claim, beyond the linear "
                "one? What do its arguments really establish? And what observation could contradict it?",
        "me_principle": "One principle guides every test. A signature supports a hypothesis only if data without "
                        "that structure fail it. If a figure looks the same on data with no archetypes at all, "
                        "it cannot be evidence for archetypes.",
        "me_data": "So every test is run on four kinds of data. One: the real DINOv2 tokens.",
        "me_twin": "Two: a twin network, with the same architecture but random weights. It has learned nothing.",
        "me_null": "Three: a null model. A Gaussian, the familiar bell-shaped random cloud, with the same centre "
                   "and the same spread in every direction as the tokens. Same mean, same covariance, "
                   "no archetypes.",
        "me_planted": "Four: planted structure. Synthetic data in which we build the polytopes ourselves, "
                      "so we know the right answer.",
        "me_setup": "The model is DINOv2, base size, with registers. The images come from Imagenette: ten classes, "
                    "a thousand images, a hundred per class, plus two hundred held out, kept aside to check "
                    "the results. Every number in this "
                    "video comes from the project's scripts.",
        "me_plan": "Five contributions follow. One: box or simplex, how the two hypotheses relate. Two: what the "
                   "attention argument shows, and what the final normalisation does.",
        "me_plan2": "Three: the three signatures, against null models. Four: the identifiability claim. "
                    "Five: position, a structure we can actually observe.",
    }),
    # ------------------------------------------------------------------ contribution 1
    ("S11_Repair", {
        "rp_intro": "Contribution one: box or simplex. Before testing the hypothesis, we must read its definition "
                    "carefully. Its two items do not describe the same set.",
        "rp_clash": "Item one says the set of tokens is the full Minkowski sum: every token takes one point from "
                    "every tile. Item two says only a few tiles are active.",
        "rp_clash2": "The two agree only if an inactive tile contributes nothing.",
        "rp_example": "A small example shows the gap. Three tiles, each a segment from the origin along one axis "
                      "of 3D space. If each token uses one tile only, the tokens lie on three segments.",
        "rp_cube": "But the full Minkowski sum of the three segments is the whole cube.",
        "rp_convex": "There is a second problem. A Minkowski sum of convex shapes is convex. So under item one, a "
                     "straight line between two tokens could never leave the set: the paper's first piece of "
                     "evidence could not support it.",
        "rp_repair": "The repair is the one the paper's own text hints at, with the words: a union over attention "
                     "patterns.",
        "rp_repair2": "For each allowed group S of active tiles, take the Minkowski sum of those tiles. The set of "
                      "tokens is the union of all these pieces.",
        "rp_cones": "This is the exact counterpart of sparse coding, whose tokens fill a union of flat pieces, "
                    "one for each group of active atoms.",
        "rp_point": "This repair is not an objection. It makes the hypothesis precise enough to be tested.",
    }),
    ("S12_Nested", {
        "ns_q": "Now the central question: how does this hypothesis differ from the linear one? "
                "The answer is surprising: the linear hypothesis is a special case.",
        "ns_bound": "Take one linear feature: a direction d, with a strength z between zero and some maximum M. "
                    "Activations are bounded, so such a maximum always exists.",
        "ns_seg": "As z goes from zero to M, the point z times d slides along the segment from the origin to M d.",
        "ns_mix": "And every point of that segment is a weighted average of its two ends: one minus lambda times "
                  "the origin, plus lambda times M d, with lambda equal to z over M.",
        "ns_tile": "So a bounded feature is a tile with two archetypes, the origin and M d. Its weights, "
                   "one minus lambda and lambda, are in a simplex.",
        "ns_sum": "A sparse linear code adds a few bounded features. That is a sum over a few active tiles, "
                  "each one a segment: exactly the Minkowski hypothesis.",
        "ns_signed": "For a signed feature, between minus M and M, use the two ends minus M d and M d. "
                     "Same argument.",
        "ns_nest": "So the two hypotheses are nested: every sparse linear code is a Minkowski code with segment "
                   "tiles. And since a sum of segments is a zonotope, the tokens of a sparse autoencoder fill a "
                   "union of zonotopes.",
        "ns_converse": "Conversely, a tile with two archetypes, a and b, is just a bounded linear feature along "
                       "b minus a, shifted by a. So the two hypotheses can only differ at tiles with three "
                       "archetypes or more.",
    }),
    ("S13_Budget", {
        "bd_tile3": "So take a tile with three archetypes: a, b and c. Start from a; move a fraction lambda b of "
                    "the way toward b, and a fraction lambda c of the way toward c.",
        "bd_simplex": "Under the Minkowski hypothesis the weights are in a simplex: both fractions are non-negative, "
                      "and their sum is at most one. In the plane of the two fractions, that is a triangle.",
        "bd_box": "Under the linear hypothesis, the same two directions are two independent features. Each can go "
                  "from zero to one, whatever the other does. That is a square: a box.",
        "bd_point": "The point with fractions one half and one quarter is allowed by both. The point with three "
                    "quarters and three quarters is only in the box: its budget is one and a half.",
        "bd_budget": "That is the whole difference. Inside a tile, features share a unit budget. Across tiles, "
                     "they don't. The Minkowski hypothesis is the linear one, plus mutual exclusion inside groups "
                     "of features.",
        "bd_cat": "Think of a categorical variable, like which animal this is: a token cannot be fully rabbit and "
                  "fully dog at once. A tile is a category, relaxed to its simplex.",
        "bd_test": "So, to tell the two hypotheses apart, a test must look at the codes inside a group: "
                   "do they fill a box, or a simplex?",
    }),
    ("S14_Hexagon", {
        "hx_q": "Could we tell them apart by the shape of the set of tokens instead? Here is an example that "
                "says no.",
        "hx_segs": "Take three segments of length one, centred at the origin, at 0, 60 and 120 degrees. Their "
                   "Minkowski sum is a regular hexagon. This is a linear code: three bounded features, in "
                   "superposition in the plane.",
        "hx_tris": "Now take an equilateral triangle, and its mirror image through the centre. Their Minkowski "
                   "sum is the same regular hexagon. This is a block-convex code: two tiles of three archetypes.",
        "hx_why": "Why the same? The edges of a sum of polygons are the edges of the pieces, sorted by angle. "
                  "Both ways give six edges of length one, turning by 60 degrees. Numerically, the two hexagons "
                  "agree to within 10 to the minus 15.",
        "hx_clouds": "Same set, but not the same data. Draw 4,000 points each way. Sparse linear codes pile up at "
                     "the centre and along the three lines.",
        "hx_clouds2": "Codes that stay near archetypes pile up at the six corners, and at the centre.",
        "hx_lesson": "That is the lesson of contribution one. The shape of the set cannot separate the two "
                     "hypotheses. A test must bear on the joint law of the codes: how the weights inside a group "
                     "are distributed, together.",
    }),
    # ------------------------------------------------------------------ contribution 2
    ("S15_Attention", {
        "at_intro": "Contribution two: what the attention argument shows. Recall it: a head outputs a weighted "
                    "average of value vectors, so the output lies in their convex hull; heads add up, so the "
                    "layer's output lies in a Minkowski sum.",
        "at_ok": "The mathematics is right. The question is what it implies for the tokens. "
                 "There are four observations.",
        "at_rebuilt": "First: the polytopes are rebuilt for every image. The value vectors are computed from the "
                      "tokens of the current image. A new image gives new values, and new hulls.",
        "at_random": "So the statement holds for any network with attention: with random weights, even with pure "
                     "noise as input. On its own, it cannot explain anything that DINOv2 has learned. "
                     "The hypothesis needs more: a fixed dictionary of archetypes, shared by all images.",
        "at_fill": "Second: can the outputs fill the polytope? The paper's lemma says yes, if the scores can take "
                   "any pattern over the 261 tokens. But the scores are the keys multiplied by a query of only "
                   "64 numbers.",
        "at_rank": "So the patterns of scores live in a space of at most 64 dimensions, 65 counting a shift that "
                   "the softmax ignores. We measured the rank of the key matrix, the number of independent "
                   "directions, in every head of the last block: 64, every time. Filling the polytope would "
                   "need 261.",
        "at_one": "Also, each token has a single query. So one image produces only 261 points of each polytope.",
        "at_spread": "Attention is also spread out. In the last block, a patch token attends to the equivalent of "
                     "33 to 78 tokens, depending on the head.",
        "at_special": "And it puts 10 to 49 percent of its attention on the five special tokens, which are only 2 "
                      "percent of all tokens. Its output is a broad average, not a corner of the polytope.",
    }),
    ("S16_Residual", {
        "rs_third": "Third: a token is not an attention output. Remember the residual stream. The final token is "
                    "the initial embedding, the token as it enters the first block, plus the 12 attention "
                    "updates, plus the 12 MLP updates.",
        "rs_mlp": "The convexity argument covers the attention updates. It says nothing about the MLPs.",
        "rs_share": "We checked this identity on the model, to within rounding error. Then we measured each term's "
                    "share of the final token: the length of the term along the token, divided by the token's "
                    "length. The shares add up to one.",
        "rs_raw": "For the tokens as they are: attention, 65 percent. MLP, 35 percent.",
        "rs_centred": "But the evidence is about how tokens differ within an image. Remove the mean token of "
                      "each image, and the shares become: attention, 46 percent; MLP, 54 percent.",
        "rs_meaning": "So more than half of the within-image structure comes from maps that are not weighted "
                      "averages. And the last block alone carries 82 percent of the token.",
        "rs_caveat": "This is an accounting, not a causal claim. It does not say that MLPs destroy convex "
                     "structure; it says attention cannot be the whole story.",
        "rs_heads": "Fourth: every head contributes to every token. A token's update is spread over 5 to 11 of "
                    "the 12 heads, in every block. If tiles were heads, every tile would always be active: "
                    "no sparsity at all, while the hypothesis asks for few active tiles.",
    }),
    ("S17_LayerNorm", {
        "ln_intro": "There is one more step between the residual stream and the tokens the paper analyses: the "
                    "final normalisation, called layer normalisation. It turns out to matter a lot.",
        "ln_steps": "It does three things to a token. Centre: subtract the mean of its numbers. Scale: divide by "
                    "their standard deviation, the typical size of their deviations. Then stretch and shift each "
                    "coordinate by fixed learned factors, gamma and beta.",
        "ln_example": "An example in three dimensions: the token 1, 2, 6. The mean is 3. Subtract it: minus 2, "
                      "minus 1, 3. The standard deviation is the square root of 14 over 3, about 2.16. "
                      "Divide by it, and call the result u.",
        "ln_constraints": "This u always satisfies two constraints. Its numbers sum to zero, because we removed the "
                          "mean. And the sum of their squares equals the dimension, here 3, because we divided by "
                          "the standard deviation.",
        "ln_circle": "Sum zero: u lies in a plane through the origin. Fixed sum of squares: u lies on a sphere. "
                     "Both together: a circle. Every token, whatever it was, lands on this circle.",
        "ln_scale": "Doubling the token changes nothing: the scale is forgotten.",
        "ln_ellipse": "The last step, stretch and shift, is a fixed invertible map. It turns the circle into an "
                      "ellipse. In 768 dimensions: every normalised token lies on the surface of an ellipsoid.",
        "ln_measured": "We checked it on DINOv2: over 256,000 tokens, the constraint holds to one part in ten "
                       "million. The stretch factors range from 0.19 to 14.9; none is zero. The ellipsoid is real, "
                       "and very elongated.",
        "ln_chord": "Now the key fact. Take two points on a circle. The midpoint of the segment between them is "
                    "strictly inside the circle. So no segment lies on a circle, and the same holds for an ellipse.",
        "ln_proof": "Suppose the set of tokens were a Minkowski sum, and one tile contained two different points. "
                    "Fix one point in every other tile. Then sliding between the two points traces a whole "
                    "segment of sums, all in the set.",
        "ln_proof2": "But the set lies on the ellipsoid, which contains no segment. Contradiction.",
        "ln_prop": "So, a proposition: after layer normalisation, the set of tokens cannot be a Minkowski sum, "
                   "except a sum of single points. Neither the full sum, nor the union version.",
        "ln_depth": "How far inside is the midpoint? On a sphere, the depth is the tangent of a quarter of the "
                    "angle, times half the chord. For two tokens of the same image, the angle is about 56 degrees, "
                    "and on the real ellipsoid the depth is about 10 percent of the half chord.",
        "ln_scope": "What does this exclude? The exact claim about the set, after the final normalisation.",
        "ln_scope2": "What does it leave standing? The claim about each token: a token can still be a weighted "
                     "combination of archetypes. Earlier layers. And the hypothesis as an approximation, at "
                     "scales where the ellipsoid looks flat.",
    }),
    # ------------------------------------------------------------------ contribution 3
    ("S18_Chords", {
        "ch_intro": "Contribution three: the three signatures, against null models. First, the chords.",
        "ch_test": "Here is the paper's test again. Pick two tokens, and walk along the straight segment between "
                   "them. At each step, measure the distance to the nearest token in the data, and divide by the "
                   "length of the segment.",
        "ch_rho": "Call rho this value at the midpoint. Zero means that the midpoint lands right on a data point. "
                  "One half means that nothing is closer than the two ends.",
        "ch_low": "In two dimensions, with 20,000 points filling a triangle, the midpoint of a chord always has a "
                  "neighbour close by: rho is about 0.01.",
        "ch_high": "Now raise the dimension, and keep the shape convex, so that every chord stays inside it. "
                   "Rho climbs: about 0.25 in 10 dimensions, and 0.49 in 50. For a simplex, a cube and a Gaussian "
                   "alike.",
        "ch_why": "Why? In high dimension a finite sample is extremely sparse. Random points are all at about the "
                  "same distance from each other, and the midpoint of two samples is far from every other "
                  "sample. Even 100,000 points do not fill a 20-dimensional body.",
        "ch_lesson": "So the triangle says: the sample is finite and the dimension is high. Not: the shape is "
                     "curved, or made of pieces. And the graph path stays near the data by construction, since it "
                     "hops from data point to data point.",
        "ch_dino": "Now DINOv2, with 50,000 tokens. Straight path: rho is 0.50. Graph path: 0.16.",
        "ch_gauss": "A Gaussian with the same mean and covariance, which has no archetypes and a convex shape: "
                    "0.50 and 0.19. The same picture.",
        "ch_cluster": "What does differ is local density. The nearest neighbour of a token is at 0.35 chords; in "
                      "the Gaussian, at 0.80. Tokens are far more clustered than their covariance implies: real "
                      "structure, but clustering is not a Minkowski sum.",
        "ch_ellipsoid": "And the ellipsoid? A chord's midpoint lies only about a tenth of the half chord below it, "
                        "ten times less than the peak. The peak is a sampling effect.",
    }),
    ("S19_Sandwich", {
        "sw_intro": "Second signature: archetypal analysis on the tokens of one image beats the sparse "
                    "autoencoder's error from about ten archetypes on.",
        "sw_lemma": "A simple fact lies behind it; we call it the sandwich lemma. For any data and any K: the error "
                    "of PCA with K minus one components is at most the error of archetypal analysis with K "
                    "archetypes, which is at most the error of k-means with K centres.",
        "sw_left": "Why the left side? Weighted averages of K points lie in a flat space of dimension K minus one. "
                   "PCA finds the best flat space of that dimension, so it does at least as well.",
        "sw_right": "Why the right side? A k-means centre is an average of data points, so it is a valid "
                    "archetype. And replacing a point by its centre is a code with a single one, which is in the "
                    "simplex. So k-means is one of the options archetypal analysis can choose.",
        "sw_repro": "We reproduced the paper's errors: 0.32, 0.25 and 0.18, for 3, 5 and 10 archetypes, against the "
                    "paper's 0.32, 0.26 and 0.19.",
        "sw_others": "Now add the two sides of the sandwich. With 10 centres, k-means gives 0.21: also below the "
                     "autoencoder's 0.227. And PCA with 9 components gives 0.15.",
        "sw_meaning": "So beating the autoencoder is not specific to weighted averages. Any model refitted on each "
                      "image does it, while the autoencoder is a single dictionary for all images, with 8 atoms "
                      "per token.",
        "sw_gap": "The informative number is where archetypal analysis sits inside its sandwich. Call it the gap "
                  "ratio, g: zero if it is as good as PCA, one if it is as bad as k-means.",
        "sw_calib": "Calibrate it on data we know: 256 points in 50 dimensions. Built from a polytope with ten "
                    "vertices, g is 0.19. A Gaussian with exactly the same mean and covariance: 0.49. "
                    "A polytope sits low; a Gaussian, near the middle.",
        "sw_dino": "On DINOv2 images, with ten archetypes: a ten-vertex polytope planted in the image gives 0.26. "
                   "A Gaussian with the image's covariance gives 0.51. The real tokens: 0.47. "
                   "Much closer to the Gaussian.",
        "sw_limit": "What this excludes: the tokens of an image are not a polytope with about ten vertices. "
                    "What it does not exclude: a polytope with many more vertices, or a sum of several tiles.",
    }),
    ("S20_Blocks", {
        "bl_intro": "Third signature: the co-activation matrix has blocks on its diagonal. For each pair of "
                    "archetypes, it records how much the same tokens use both.",
        "bl_union": "Think about what a union of polytopes gives. Each token lives in one polytope, so it uses "
                    "only that polytope's archetypes. Archetypes of different polytopes are never used together: "
                    "blocks.",
        "bl_sum": "Now a Minkowski sum of two tiles. A token is p plus q: p in the first tile, with weights alpha, "
                  "and q in the second, with weights beta.",
        "bl_product": "Then p plus q is a weighted average of all the pairwise sums of archetypes, a i plus b j, "
                      "with weights alpha i times beta j. These products are non-negative, and they sum to one.",
        "bl_example": "For example, with alpha equal to 0.7 and 0.3, and beta to 0.4 and 0.6, the four weights "
                      "are 0.28, 0.42, 0.12 and 0.18. All non-zero.",
        "bl_dense": "So, in a sum, every archetype is used together with every other: the co-activation matrix "
                    "is dense, with no blocks.",
        "bl_toy": "We checked it on synthetic data, in 20 dimensions. A union of four triangles: 99.9 percent of "
                  "the co-activation lies inside the blocks.",
        "bl_toy2": "A sum of two triangles: 97 percent of the pairs of archetypes co-activate, and cutting the "
                   "matrix into blocks captures barely more than chance: 42 percent of the co-activation, "
                   "against 36.",
        "bl_dino": "On DINOv2: 200 archetypes, fitted on the tokens of 100 images. 95 percent of the archetypes "
                   "draw more than half of their use from a single class.",
        "bl_ami": "The blocks follow the classes. Their agreement with the classes, measured by adjusted mutual "
                  "information, from zero for chance to one for a perfect match, is 0.62.",
        "bl_lesson": "So the blocks say: tokens of similar objects share archetypes. That is a union of clusters, "
                     "the weakest form of the hypothesis. It is the opposite of what tiles that add up would "
                     "produce.",
    }),
    # ------------------------------------------------------------------ contribution 4
    ("S21_Identifiability", {
        "id_claim": "Contribution four: identifiability. The paper argues that a Minkowski sum can be split into "
                    "pieces in many ways, so concepts cannot be recovered from the activations of one layer.",
        "id_support": "The proof uses a tool called the support function. For a convex shape and a direction u, "
                      "h of u is how far the shape reaches in that direction: the largest dot product of a point "
                      "of the shape with u.",
        "id_add": "Its key property: under a Minkowski sum, support functions add. The reach of A plus B is the "
                  "reach of A plus the reach of B.",
        "id_add2": "So splitting a shape into a sum means splitting its support function into a sum of support "
                   "functions.",
        "id_sublinear": "Which functions are support functions? Exactly the sublinear ones. Scaling the direction "
                        "scales the value. And the value at a sum of two directions is at most the sum of the "
                        "two values, like the triangle inequality: this is called subadditivity.",
        "id_step": "The paper's proof takes any sublinear function s, between zero and h, and writes h as h minus "
                   "s, plus s. It concludes that s gives a piece of the shape.",
        "id_gap": "The gap: s is sublinear, but h minus s need not be. A difference of two sublinear functions is "
                  "not sublinear in general.",
        "id_counter": "A counterexample. Take a triangle of side one, centred at the origin, and a short "
                      "horizontal segment inside it, from minus 0.1 to 0.1. Let s be the segment's support "
                      "function. It is sublinear, and it lies between zero and h, since the segment is inside the "
                      "triangle.",
        "id_uv": "Take two directions: u at 60 degrees, and v at 120 degrees. The triangle reaches 0.5 in both; "
                 "the segment, 0.05. So h minus s equals 0.45 in both.",
        "id_sum": "Their sum, u plus v, points straight up. The triangle reaches 1 in it, and the segment 0. "
                  "So h minus s equals 1.",
        "id_fail": "Subadditivity would need 1 to be at most 0.45 plus 0.45, which is 0.9. It fails. So h minus s "
                   "is not a support function, and the segment is not a piece of the triangle. In fact, a "
                   "triangle splits only into smaller copies of itself.",
        "id_holds": "What does hold? Decompositions are never unique, for trivial reasons: shift two pieces in "
                    "opposite directions, or cut a shape into two smaller copies of itself. And even "
                    "indecomposable pieces are not unique: the hexagon is three segments, or two triangles.",
        "id_narrow": "But this concerns the set, with all tiles active. And within one family the ambiguity is "
                     "small: a sum of segments determines the directions, and the total lengths, of its segments.",
        "id_identify": "What makes dictionaries recoverable in practice is not the set: it is sparsity, and the "
                       "law of the codes. That is how sparse dictionaries are known to be identifiable, and "
                       "how independent component analysis separates mixed sources. Remember the hexagon: one set, two clouds you can "
                       "tell apart at a glance.",
        "id_verdict": "So the conclusion, that concepts cannot be recovered from one layer, is too strong as "
                      "stated. The paper's practical advice still stands: the attention weights are available, "
                      "and they are the codes of the decomposition. Whether sparse activity identifies tiles in "
                      "general remains a conjecture.",
    }),
    # ------------------------------------------------------------------ contribution 5
    ("S22_Position", {
        "po_intro": "Contribution five: a structure we can actually observe. So far, the tests were indirect, "
                    "because we don't know the true concepts of a token. But one factor has a known value for "
                    "every token: its position on the 16 by 16 grid.",
        "po_table": "For each grid position, average the final tokens found there over the thousand images, and "
                    "subtract the overall mean. This gives a table of 256 vectors: P i j, for row i and column j.",
        "po_additive": "The test: is this table additive? Is P i j a row effect r i, plus a column effect c j? If "
                       "so, position is a Minkowski sum: the set of row effects plus the set of column effects, "
                       "with no coupling between them.",
        "po_r2": "We score the fit by the share of variance it explains: 100 percent is a perfect fit, 0 percent "
                 "is no better than the mean.",
        "po_baseline": "What would chance give? After centring, a 16 by 16 table has 255 free entries, and the "
                       "additive model has 15 plus 15 parameters. A table with no structure would be fitted at "
                       "30 over 255: 11.8 percent.",
        "po_result": "The additive fit explains 97.4 percent. On held-out images, fitting on one half and scoring "
                     "on the other: 94.7 percent, against a ceiling of 95.2 set by noise. Nearly perfect.",
        "po_arcs": "Each set of effects lies on a curve. The 16 row effects put 72 percent of their variance "
                   "along one direction, and 96 percent on two; the columns, 77 and 97. Each summand is an arc, "
                   "ordered by the index.",
        "po_plane": "Here is the position plane. The dots are the measured positions; the lines are the additive "
                    "fit, row arcs plus column arcs.",
        "po_positive": "So position is a genuine Minkowski sum of two arcs: a positive result for the hypothesis. "
                       "The paper's two-dimensional position sheet is a row arc plus a column arc.",
        "po_limits": "Three reservations. It cannot tell a box from a simplex: a token has a single position, "
                     "never a mix, so the budget is never tested.",
        "po_limits2": "Position is only 4.8 percent of a token's variance. And the random twin is additive too, at "
                      "0.90: part of this comes with the architecture.",
        "po_atoms": "It also explains two oddities of the paper's dictionary. Position is a signed axis, like left "
                    "to right, on which every token has a value.",
        "po_atoms2": "A non-negative sparse code must split such an axis into two opposite atoms, left and right, "
                     "and one of them is active for almost every token. That gives the dense atoms, and the "
                     "antipodal pairs.",
    }),
    # ------------------------------------------------------------------ conclusion
    ("S23_Conclusion", {
        "co_intro": "Let's put it all together.",
        "co_stands": "What stands. The first two parts of the paper: careful measurements. The insight that a "
                     "non-negative sparse code is too narrow for some structure, like position.",
        "co_stands2": "The question the hypothesis raises: do features compete inside groups? The linear "
                      "hypothesis cannot even ask it. And additive composition, which holds for position.",
        "co_not": "What does not follow. The signatures: chords, archetypal error and blocks also appear in data "
                  "with no archetypes. The attention argument: it holds for any softmax, with polytopes rebuilt "
                  "for every image.",
        "co_not2": "An exact Minkowski geometry after the final normalisation: impossible, since tokens lie on an "
                   "ellipsoid. And non-identifiability from one layer: the proof has a gap, and what holds "
                   "concerns the set, not the codes.",
        "co_nested": "And the central fact: the two hypotheses are nested. A sparse linear code is a Minkowski "
                     "code with segment tiles. They differ by one thing only: inside a group of features, "
                     "a box, or a simplex.",
        "co_experiment": "So the decisive experiment is about codes, not sets. Take a group of features, ideally a "
                         "factor whose values we know. Look at the joint law of its codes: do they fill a box, or "
                         "respect a shared budget?",
        "co_experiment2": "Do it before the final normalisation, and head by head, with the attention weights "
                          "as codes.",
        "co_limits": "The project has its own limits: one model, a thousand images of ten classes, at most "
                     "50,000 tokens; null models that match two moments only; and no access to the paper's own "
                     "autoencoder.",
        "co_end": "Box or simplex: that is the question the Minkowski hypothesis really asks. "
                  "Thank you for watching.",
    }),
]

NARRATION = {k: v for _, beats in SCENES for k, v in beats.items()}
SCENE_ORDER = [name for name, _ in SCENES]

# ---------------------------------------------------------------------------------------------- speech engine
TTS_FIX = {
    "ICLR 2026": "I C L R, twenty twenty-six",
    "DINOv2": "dee-no vee two",
    "Binxu": "Bin-shoo",
    "Gärdenfors": "Gardenfors",
    "Imagenette": "Imagenet",
    "MLPs": "M L Pees",
    "MLP": "M L P",
    "PCA": "P C A",
    "k-means": "kay-means",
    "3D": "three-D",
    "10 to the minus 15": "ten to the minus fifteen",
    "z j times d j": "zee jay, times dee jay",
    "The d's": "The dees",
    "The z's": "The zees",
    "the token x": "the token ex",
    "strength z": "strength zee",
    "point z times d": "point zee times dee",
    "direction d": "direction dee",
    "M d": "em dee",
    "lambda b": "lambda bee",
    "lambda c": "lambda see",
    "Start from a;": "Start from eh;",
    "toward b,": "toward bee,",
    "toward c.": "toward see.",
    "a, b and c": "eh, bee, and see",
    "two archetypes, a and b": "two archetypes, eh and bee",
    "b minus a, shifted by a": "bee minus eh, shifted by eh",
    "points, a and b": "points, eh and bee",
    "is a times one weight, plus b times": "is eh times one weight, plus bee times",
    "slides from a to b": "slides from eh to bee",
    "shapes, A and B": "shapes, eh and bee",
    "sums a plus b, with a taken from A and b taken from B": "sums eh plus bee, with eh taken from shape eh, "
                                                            "and bee taken from shape bee",
    "reach of A plus B is the reach of A plus the reach of B": "reach of eh plus bee is the reach of eh, "
                                                               "plus the reach of bee",
    "group S": "group ess",
    "p plus q": "pee plus queue",
    "A token is p plus q": "A token is pee plus queue",
    "p in the first": "pee in the first",
    "and q in the second": "and queue in the second",
    "a i plus b j": "eh eye plus bee jay",
    "alpha i times beta j": "alpha eye times beta jay",
    "P i j": "pee eye jay",
    "row i and column j": "row eye and column jay",
    "row effect r i": "row effect, are eye",
    "column effect c j": "column effect, see jay",
    "call the result u": "call the result you",
    "This u always": "This you always",
    "zero: u lies": "zero: you lies",
    "squares: u lies": "squares: you lies",
    "direction u,": "direction you,",
    "h of u": "aitch of you",
    "with u.": "with you.",
    "u at 60 degrees, and v at 120": "you at sixty degrees, and vee at a hundred and twenty",
    "u plus v": "you plus vee",
    "h minus s": "aitch minus ess",
    "h minus\ns": "aitch minus ess",
    "between zero and h": "between zero and aitch",
    "writes h as h minus s, plus s": "writes aitch as aitch minus ess, plus ess",
    "that s gives": "that ess gives",
    "function s,": "function ess,",
    "s is sublinear": "ess is sublinear",
    "Let s be": "Let ess be",
    "ratio, g:": "ratio, gee:",
    "g is 0.19": "gee is 0.19",
    "K minus one": "kay minus one",
    "K archetypes": "kay archetypes",
    "K centres": "kay centres",
    "K points": "kay points",
    "any K": "any kay",
    "with K": "with kay",
    "maximum M": "maximum em",
    "minus M and M": "minus em and em",
    "minus M d and M d": "minus em dee, and em dee",
    "z over M": "zee over em",
    "z goes from zero to M": "zee goes from zero to em",
    "normalisation": "normalization",
    "normalised": "normalized",
    "summarises": "summarizes",
    "organised": "organized",
    "centred": "centered",
    "centre": "center",
    "centring": "centering",
    "neighbour": "neighbor",
}

_ONES = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven",
         "twelve", "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen"]
_TENS = ["", "", "twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"]


def int_words(n: int) -> str:
    if n < 20:
        return _ONES[n]
    if n < 100:
        return _TENS[n // 10] + ("" if n % 10 == 0 else "-" + _ONES[n % 10])
    if n < 1000:
        rest = n % 100
        return _ONES[n // 100] + " hundred" + ("" if rest == 0 else " " + int_words(rest))
    if n < 1_000_000:
        rest = n % 1000
        return int_words(n // 1000) + " thousand" + ("" if rest == 0 else " " + int_words(rest))
    rest = n % 1_000_000
    return int_words(n // 1_000_000) + " million" + ("" if rest == 0 else " " + int_words(rest))


def number_words(tok: str) -> str:
    tok = tok.replace(",", "")
    if "." in tok:
        whole, frac = tok.split(".")
        return int_words(int(whole or 0)) + " point " + " ".join(_ONES[int(c)] for c in frac)
    return int_words(int(tok))


def tts_text(text: str) -> str:
    for k in sorted(TTS_FIX, key=len, reverse=True):  # longest first: "minus M d and M d" before "M d"
        text = text.replace(k, TTS_FIX[k])
    text = text.replace("%", " percent")
    # numbers: 256,000 / 0.45 / 97.4 / 768 (a comma inside a number has no space after it)
    text = re.sub(r"\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+\.\d+|\d+", lambda m: number_words(m.group(0)), text)
    return text


if __name__ == "__main__":
    import sys
    words = sum(len(v.split()) for v in NARRATION.values())
    print(f"{len(SCENES)} scenes, {len(NARRATION)} beats, {words} words "
          f"(~{words / 150:.0f} min at 150 words per minute)")
    if len(sys.argv) > 1:
        for k, v in NARRATION.items():
            if sys.argv[1] in k:
                print(k, "->", tts_text(v))
