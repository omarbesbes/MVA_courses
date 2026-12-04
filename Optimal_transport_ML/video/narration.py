"""
Voice-over script, one entry per beat. Keys are used by ot_explainer.py (self.say / caption(..., say=key))
and by make_voice.py, which synthesises voice/<key>.wav.

TTS_FIX respells words for the speech engine only (years as spoken, French and Italian names).
"""

NARRATION = {
    # 1. Hook
    "s1_intro": "Optimal transport: the mathematics of moving mass, cheaply.",
    "s1_monge": "It goes back to Gaspard Monge, in 1781. How do you move a pile of sand into a hole, with the least effort?",
    "s1_effort": "Effort means mass times distance, summed over every grain. So which grain should go where?",
    "s1_def": "That's optimal transport: turning one distribution of mass into another, at minimal cost.",
    # 2. Monge
    "s2_discrete": "The discrete case: n blue points and n orange points, equal masses. "
                   "Send each blue point to an orange one.",
    "s2_try": "Every matching has a cost: the total distance travelled. Let's try a few.",
    "s2_best": "The best one has no crossings. But there are n factorial matchings: "
               "brute force is hopeless.",
    "s2_monge": "In general, Monge looks for a map T that pushes alpha onto beta, with minimal total cost.",
    "s2_split": "But a map can't split mass: it can't send half of a point to one target, and half to another.",
    "s2_kanto": "Kantorovich's fix, in 1942: let the mass split. We look for a transport plan, not a map.",
    # 3. Kantorovich
    "s3_masses": "Now every point carries its own mass: a on the sources, b on the targets.",
    "s3_plan": "A transport plan P says how much mass flows from each source to each target.",
    "s3_matrix": "We store it as a matrix: rows are sources, columns are targets.",
    "s3_lp": "We minimise the total cost over all plans with the right marginals.",
    "s3_rows": "Each row sums to a: everything that leaves a source is shipped.",
    "s3_cols": "Each column sums to b: every target receives exactly what it needs.",
    "s3_lp2": "It's a linear program: convex, always solvable, and solved exactly by network simplex.",
    "s3_birkhoff": "With equal masses, some optimal plan is a permutation: Kantorovich really extends Monge.",
    # 4. Wasserstein
    "s4_wp": "With cost equal to distance to the power p, the optimal cost is the Wasserstein distance: "
             "a true metric on distributions.",
    "s4_exp": "Slide beta away from alpha by a distance tau, and measure the gap two ways.",
    "s4_sat": "Total variation saturates once the bumps stop overlapping. "
              "Wasserstein keeps growing with the distance moved.",
    "s4_avg": "Now, how do you average two distributions? Let t run from zero to one.",
    "s4_disp": "The mixture fades alpha out and beta in. Optimal transport slides the mass across: "
               "displacement interpolation.",
    # 5. Sinkhorn
    "s5_cost": "Exact solvers scale like n cubed. "
               "In 2013, Marco Cuturi proposed adding entropy.",
    "s5_gibbs": "The solution is then the Gibbs kernel K, rescaled by two vectors, u and v.",
    "s5_iter": "Sinkhorn's algorithm finds them by alternately fixing the row sums, and the column sums.",
    "s5_eps": "Here is the plan between two densities, as epsilon shrinks.",
    "s5_blur": "Large epsilon gives a blurry plan; as epsilon goes to zero, we recover the sharp optimal plan.",
    "s5_gpu": "And it only needs matrix-vector products: fast on GPUs, differentiable, and scalable.",
    # 6. Applications and recap
    "s6_gen": "Why does machine learning care? Generative models transport simple noise onto the data.",
    "s6_wgan": "Wasserstein GANs minimise a transport distance; OT flow matching moves samples along straight paths.",
    "s6_apps": "And since it compares distributions, it's everywhere: "
               "domain adaptation, colour transfer, shapes, single-cell biology.",
    "s6_recap": "To recap. Monge: the best map. Kantorovich: plans, and a linear program. "
                "Wasserstein: a geometry on distributions. Sinkhorn: fast and differentiable.",
    "s6_end": "Optimal transport: move mass cheaply, and get a geometry for free.",
}

TTS_FIX = {
    "1781": "seventeen eighty-one",
    "1942": "nineteen forty-two",
    "2013": "twenty thirteen",
    "Monge": "Monzh",
    "a on the sources, b on": "eh on the sources, B on",
    "Cuturi": "Koo-too-ree",
    "GANs": "gans",
    "OT flow": "oh-tee flow",
    "minimise": "minimize",
    "colour": "color",
}


def tts_text(text: str) -> str:
    for k, v in TTS_FIX.items():
        text = text.replace(k, v)
    return text
