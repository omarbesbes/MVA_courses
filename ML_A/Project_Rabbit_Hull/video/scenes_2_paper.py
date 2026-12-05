"""Part 2 of "Box or Simplex?": the paper's hypothesis, its arguments, and the project's method (S08-S10)."""

from common import *

CREDIT = "Figure: Fel, Wang et al., Into the Rabbit Hull (ICLR 2026), CC BY 4.0"


def paper_figure(name, width):
    img = ImageMobject(str(HERE / name))
    img.width = width
    frame = SurroundingRectangle(img, buff=0.08, color=DIM, stroke_width=1.5)
    return Group(img, frame)


def mini_tile(points, color, labels, label_dirs, weights=None, scale=1.0):
    """A small tile polytope with named archetypes and (optionally) a weighted point."""
    P = np.asarray(points, float) * scale
    shape = poly(P, color=color, fill=0.18) if len(P) > 2 else Line(p3(P[0]), p3(P[1]), color=color, stroke_width=5)
    dots = VGroup(*[Dot(p3(p), color=color, radius=0.07) for p in P])
    labs = VGroup(*[T(l, size=18, color=color).next_to(p3(p), d, buff=0.08) for l, p, d in zip(labels, P, label_dirs)])
    g = VGroup(shape, dots, labs)
    if weights is not None:
        x = np.asarray(weights) @ P
        g.add(Dot(p3(x), color=ACC, radius=0.09))
    return g


# ================================================================== S08
class S08_MRH(RScene):
    def construct(self):
        head = self.section("3", "The paper's proposal: the Minkowski hypothesis")
        rng = np.random.default_rng(2)
        region = np.array([[-5.6, -1.6], [-3.2, -2.2], [-1.6, -0.4], [-2.6, 1.6], [-5.0, 1.2]])
        reg = poly(region, color=TILE_C, fill=0.15)
        w = rng.dirichlet([1] * 5, size=40)
        inside = cloud(w @ region, color=TILE_C, radius=0.05)
        protos = VGroup(*[Star(5, outer_radius=0.15, color=ACC, fill_opacity=1).move_to(p3(p)) for p in region])
        gt = para(["Gärdenfors: a concept is a convex region,", "organised around prototypes"], size=28)
        gt.to_edge(RIGHT, buff=0.8).shift(0.8 * UP)
        self.say("mrh_motive")
        self.play(FadeIn(head), run_time=0.7)
        self.play(FadeIn(reg), FadeIn(inside), run_time=1.0)
        self.play(FadeIn(gt), run_time=0.6)
        self.hold(2.5)
        self.play(FadeIn(protos, scale=1.4), run_time=0.7)
        self.sync()

        # tiles
        self.play(FadeOut(VGroup(reg, inside, protos, gt)), run_time=0.6)
        O = np.array([0.0, -0.6])
        t1 = np.array([[-5.4, 0.2], [-3.4, 0.4], [-4.6, 2.2]])
        t2 = np.array([[-1.2, 1.6], [0.8, 2.3]])
        t3 = np.array([[2.4, 0.6], [4.6, 0.9], [3.2, 2.5]])
        arch = np.concatenate([t1, t2, t3])
        adots = VGroup(*[Dot(p3(a), color=INK, radius=0.08) for a in arch])
        al = T("archetypes: points in the space", size=26, color=MUTED).to_edge(DOWN, buff=1.0)
        self.say("mrh_tiles")
        self.play(LaggedStart(*[FadeIn(d, scale=1.5) for d in adots], lag_ratio=0.1), FadeIn(al), run_time=1.3)
        self.hold(0.8)
        P1, P2, P3 = poly(t1, color=MINK), Line(p3(t2[0]), p3(t2[1]), color=TILE_B, stroke_width=6), \
            poly(t3, color=TILE_C)
        L1 = T("tile 1", size=24, color=MINK).next_to(P1, DOWN, buff=0.2)
        L2 = T("tile 2", size=24, color=TILE_B).next_to(P2, DOWN, buff=0.2)
        L3 = T("tile 3", size=24, color=TILE_C).next_to(P3, DOWN, buff=0.2)
        self.play(adots[:3].animate.set_color(MINK), adots[3:5].animate.set_color(TILE_B),
                  adots[5:].animate.set_color(TILE_C), run_time=0.8)
        self.play(FadeIn(P1), Create(P2), FadeIn(P3), FadeIn(L1), FadeIn(L2), FadeIn(L3), run_time=1.0)
        self.sync()

        # a token: one point in each active tile, then add
        z1, z2 = np.array([0.5, 0.3, 0.2]), np.array([0.3, 0.7])
        p1, p2 = z1 @ t1, z2 @ t2
        d1, d2 = Dot(p3(p1), color=ACC, radius=0.1), Dot(p3(p2), color=ACC, radius=0.1)
        origin = Dot(p3(O), color=MUTED, radius=0.06)
        ol = T("origin", size=20, color=MUTED).next_to(origin, DOWN, buff=0.1)
        self.say("mrh_point")
        act = T("active: tiles 1 and 2", size=26, color=ACC).to_edge(DOWN, buff=1.0)
        self.play(FadeOut(al), FadeIn(act), P3.animate.set_opacity(0.15), adots[5:].animate.set_opacity(0.3),
                  L3.animate.set_opacity(0.3), run_time=0.8)
        self.play(FadeIn(d1, scale=1.5), FadeIn(d2, scale=1.5), run_time=0.8)
        self.hold(1.5)
        self.play(FadeIn(origin), FadeIn(ol), run_time=0.4)
        a1 = arrow_vec(p3(O), p3(O + p1 * 0.42), color=MINK, sw=4)
        x_pt = O + 0.42 * p1 + 0.42 * p2
        a2 = arrow_vec(p3(O + 0.42 * p1), p3(x_pt), color=TILE_B, sw=4)
        xd = Dot(p3(x_pt), color=WHITE, radius=0.11)
        xl = M(r"x = p_1 + p_2", size=34).next_to(xd, RIGHT, buff=0.25)   # right: the arrows arrive from below
        note = T("(arrows drawn at reduced scale)", size=18, color=DIM).next_to(xl, DOWN, buff=0.1, aligned_edge=LEFT)
        self.play(GrowArrow(a1), run_time=0.8)
        self.play(GrowArrow(a2), run_time=0.8)
        self.play(FadeIn(xd, scale=1.5), FadeIn(xl), FadeIn(note), run_time=0.6)
        self.sync()

        # the rabbit example
        self.play(FadeOut(VGroup(adots, P1, P2, P3, L1, L2, L3, d1, d2, origin, ol, a1, a2, xd, xl, note, act)),
                  run_time=0.7)
        tri = np.array([[0, 0], [1.6, 0], [0.8, 1.35]])
        animal = mini_tile(tri, MINK, ["rabbit", "dog", "cat"], [DL, DR, UP], weights=[0.8, 0.1, 0.1])
        pos = mini_tile(tri, TILE_B, ["left", "centre", "right"], [DL, DR, UP], weights=[0.7, 0.3, 0.0])
        depth = mini_tile(np.array([[0, 0], [1.6, 0.0]]), TILE_C, ["foreground", "background"], [DOWN, DOWN],
                          weights=[0.9, 0.1])
        names = [T("animal tile", size=24, color=MINK), T("position tile", size=24, color=TILE_B),
                 T("depth tile", size=24, color=TILE_C)]
        tiles = VGroup(animal, pos, depth)
        plus1, plus2 = M("+", size=60), M("+", size=60)
        eqs = M("=", size=60)
        tok = VGroup(Dot(radius=0.14, color=WHITE), T("rabbit token", size=24)).arrange(DOWN, buff=0.15)
        row = VGroup(animal, plus1, pos, plus2, depth, eqs, tok).arrange(RIGHT, buff=0.4)
        row.scale_to_fit_width(min(row.width, 12.5)).move_to(0.2 * DOWN)
        for nm, t in zip(names, tiles):
            nm.next_to(t, UP, buff=0.5)
        self.say("mrh_rabbit")
        self.play(FadeIn(animal), FadeIn(names[0]), run_time=0.8)
        self.hold(1.6)
        self.play(FadeIn(plus1), FadeIn(pos), FadeIn(names[1]), run_time=0.8)
        self.hold(1.4)
        self.play(FadeIn(plus2), FadeIn(depth), FadeIn(names[2]), run_time=0.8)
        self.hold(1.0)
        self.play(FadeIn(eqs), FadeIn(tok), run_time=0.6)
        self.sync()

        # the definition
        self.play(FadeOut(VGroup(row, *names)), run_time=0.6)
        d0 = T("Definition (the paper)", size=28, color=ACC, weight=BOLD).move_to(2.3 * UP)
        i1 = VGroup(T("(i)", size=30, color=ACC), M(r"\mathcal X \;=\; \mathcal P_1 \oplus \mathcal P_2 \oplus "
                                                    r"\dots \oplus \mathcal P_m", size=44),
                    T("the set of all tokens is the sum of all tile polytopes", size=22, color=MUTED))
        i1[2].next_to(i1[1], DOWN, buff=0.15)
        i1[:2].arrange(RIGHT, buff=0.4)
        i1[2].next_to(i1[:2], DOWN, buff=0.15).align_to(i1[1], LEFT)
        i2 = VGroup(T("(ii)", size=30, color=ACC),
                    M(r"x \;=\; \sum_{i \in S} \; \sum_{j \in \text{tile } i} z_j\, a_j", size=44),
                    M(r"\text{weights of each tile} \in \text{simplex}, \qquad |S| \ll m", size=32, color=MUTED))
        i2[:2].arrange(RIGHT, buff=0.4)
        i2[2].next_to(i2[:2], DOWN, buff=0.2).align_to(i2[1], LEFT)
        defs = VGroup(i1, i2).arrange(DOWN, buff=0.6, aligned_edge=LEFT).next_to(d0, DOWN, buff=0.5)
        self.say("mrh_formula")
        self.play(FadeIn(d0), run_time=0.5)
        self.play(FadeIn(i1[0]), Write(i1[1]), run_time=1.3)
        self.play(FadeIn(i1[2]), run_time=0.5)
        self.say("mrh_formula2")
        self.play(FadeIn(i2[0]), Write(i2[1]), run_time=1.3)
        self.play(FadeIn(i2[2]), run_time=0.6)
        bc = tag("block-convex coding", color=MINK).next_to(defs, DOWN, buff=0.5)
        self.hold(2.5)
        self.play(FadeIn(bc), run_time=0.5)
        name = T("Minkowski Representation Hypothesis (MRH)", size=28, color=MINK, weight=BOLD)
        name.next_to(bc, DOWN, buff=0.3)
        self.hold(1.5)
        self.play(FadeIn(name), run_time=0.5)
        self.sync()

        # the paper's figure
        self.play(FadeOut(VGroup(d0, defs, bc, name)), run_time=0.6)
        fig = paper_figure("minko_hyp_left.png", 5.2).move_to(0.1 * DOWN)
        cr = T(CREDIT, size=16, color=DIM).next_to(fig, DOWN, buff=0.15)
        self.say("mrh_figure")
        self.play(FadeIn(fig), FadeIn(cr), run_time=1.0)
        self.sync()

        # side by side
        self.play(FadeOut(fig), FadeOut(cr), run_time=0.6)
        colL = VGroup(T("Linear hypothesis", size=30, color=LIN, weight=BOLD),
                      T("a concept is a direction", size=26),
                      T("more of it: a larger coefficient", size=26),
                      T("no natural limit", size=26, color=MUTED))
        colR = VGroup(T("Minkowski hypothesis", size=30, color=MINK, weight=BOLD),
                      T("a concept is a region with corners", size=26),
                      T("more of it: more weight on a corner", size=26),
                      T("weights in a tile sum to 1", size=26, color=MUTED))
        for c in (colL, colR):
            c.arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        cols = VGroup(colL, colR).arrange(RIGHT, buff=1.2, aligned_edge=UP).move_to(0.2 * DOWN)
        sep = Line(cols.get_top() + 0.2 * UP, cols.get_bottom() + 0.2 * DOWN, color=DIM).move_to(
            (colL.get_right() + colR.get_left()) / 2 * RIGHT + cols.get_center()[1] * UP)
        self.say("mrh_compare")
        self.play(FadeIn(colL[0]), run_time=0.5)
        self.play(FadeIn(colL[1]), run_time=0.5)
        self.hold(1.0)
        self.play(FadeIn(colL[2]), run_time=0.5)
        self.play(FadeIn(colL[3]), run_time=0.5)
        self.say("mrh_compare2")
        self.play(Create(sep), FadeIn(colR[0]), run_time=0.5)
        self.play(FadeIn(colR[1]), run_time=0.5)
        self.hold(1.0)
        self.play(FadeIn(colR[2]), FadeIn(colR[3]), run_time=0.6)
        self.end()


# ================================================================== S09
class S09_PaperArgs(RScene):
    def construct(self):
        head = self.section("3", "The paper's argument: attention")
        wq = VGroup(T("why would a network compute such a thing?", size=34),
                    T("the paper's answer: attention", size=28, color=ACC)).arrange(DOWN, buff=0.45)
        self.say("pa_why")
        self.play(FadeIn(head), run_time=0.7)
        self.play(FadeIn(wq[0]), run_time=0.6)
        self.hold(1.6)
        self.play(FadeIn(wq[1]), run_time=0.6)
        self.sync()
        self.play(FadeOut(wq), run_time=0.4)

        n = 5
        toks = VGroup(*[RoundedRectangle(width=1.0, height=0.6, corner_radius=0.08, color=MINK, fill_opacity=0.15)
                        for _ in range(n)]).arrange(RIGHT, buff=0.35).move_to(2.0 * UP + 1.6 * LEFT)
        for i, t in enumerate(toks):
            t.add(T(f"token {i + 1}", size=16, color=MINK).move_to(t))
        q = 2  # the query token
        qkv = VGroup(T("query", size=20, color=ACC), T("key", size=20, color=TILE_B), T("value", size=20,
                                                                                         color=TILE_C))
        qkv.arrange(RIGHT, buff=0.3).next_to(toks, UP, buff=0.3)
        scores = np.array([1.2, -0.4, 2.0, 0.6, -1.0])
        self.say("pa_scores")
        self.play(FadeIn(toks), run_time=0.7)
        self.play(FadeIn(qkv), run_time=0.6)
        self.hold(1.5)
        self.play(toks[q].animate.set_stroke(ACC, width=5), run_time=0.5)
        sbars = VGroup()
        base_y = 0.2
        for i, (t, s) in enumerate(zip(toks, scores)):
            h = 0.45 * abs(s)
            r = Rectangle(width=0.6, height=max(h, 0.02), fill_color=TILE_B, fill_opacity=0.85, stroke_width=0)
            r.move_to([t.get_center()[0], base_y + np.sign(s) * h / 2, 0])
            sbars.add(r)
        axis = Line([toks.get_left()[0], base_y, 0], [toks.get_right()[0], base_y, 0], color=DIM)
        sl = T("scores\nquery · key", size=20, color=TILE_B).next_to(axis, LEFT, buff=0.3)
        dotf = M(r"q \cdot k = q_1 k_1 + q_2 k_2 + \dots", size=30, color=MUTED).to_edge(RIGHT, buff=0.5).shift(2.0 * UP)
        self.play(Create(axis), FadeIn(sl), FadeIn(dotf), run_time=0.7)
        self.play(LaggedStart(*[GrowFromEdge(b, DOWN if s > 0 else UP) for b, s in zip(sbars, scores)],
                              lag_ratio=0.15), run_time=1.3)
        self.sync()

        alpha = np.exp(scores) / np.exp(scores).sum()
        wbars = VGroup()
        wy = -2.4
        for t, a in zip(toks, alpha):
            r = Rectangle(width=0.6, height=3.0 * a, fill_color=ACC, fill_opacity=0.9, stroke_width=0)
            r.move_to([t.get_center()[0], wy + 1.5 * a, 0])
            wbars.add(r)
        waxis = Line([toks.get_left()[0], wy, 0], [toks.get_right()[0], wy, 0], color=DIM)
        wl = T("weights\nsoftmax", size=20, color=ACC).next_to(waxis, LEFT, buff=0.3)
        sm = M(r"\alpha_j = \frac{e^{s_j}}{\sum_k e^{s_k}}", size=40).to_edge(RIGHT, buff=0.8).shift(0.2 * DOWN)
        props = M(r"\alpha_j > 0, \qquad \textstyle\sum_j \alpha_j = 1", size=32, color=ACC).next_to(sm, DOWN, buff=0.3)
        self.say("pa_softmax")
        self.play(Write(sm), run_time=1.0)
        self.play(Create(waxis), FadeIn(wl), *[TransformFromCopy(s, w) for s, w in zip(sbars, wbars)], run_time=1.4)
        self.play(FadeIn(props), run_time=0.6)
        self.sync()

        # weighted average of values lies in their hull
        self.play(FadeOut(VGroup(toks, qkv, sbars, axis, sl, dotf, wbars, waxis, wl, sm, props)), run_time=0.7)
        V = np.array([[-5.2, -1.2], [-3.0, -2.2], [-1.4, -0.6], [-2.2, 1.6], [-4.6, 1.2]])
        vd = VGroup(*[Dot(p3(v), color=TILE_C, radius=0.09) for v in V])
        vl = VGroup(*[M(f"v_{i + 1}", size=30, color=TILE_C).next_to(p3(v), p3(v - V.mean(0)) / np.linalg.norm(
            v - V.mean(0)), buff=0.12) for i, v in enumerate(V)])
        hull = poly(hull2d(V), color=TILE_C, fill=0.12)
        sc = ValueTracker(0.0)
        S_path = [scores, np.array([3.0, -1, -1, -1, 0.5]), np.array([-1, 0.5, 0.3, 3.0, 0.2]), scores]

        def cur_alpha():
            s = sc.get_value()
            i = min(int(s), len(S_path) - 2)
            t = s - i
            sv = (1 - t) * S_path[i] + t * S_path[i + 1]
            return np.exp(sv) / np.exp(sv).sum()

        out = always_redraw(lambda: Dot(p3(cur_alpha() @ V), color=ACC, radius=0.12))
        f = M(r"\text{output} = \sum_j \alpha_j\, v_j", size=40).to_edge(RIGHT, buff=1.0).shift(1.2 * UP)
        f2 = T("always inside the convex hull\nof the values", size=26, color=ACC).next_to(f, DOWN, buff=0.35)
        f2.to_edge(RIGHT, buff=0.5)
        self.say("pa_avg")
        self.play(FadeIn(vd), FadeIn(vl), run_time=0.7)
        self.play(Write(f), run_time=1.0)
        self.add(out)
        self.play(Create(hull), run_time=0.8)
        self.play(sc.animate.set_value(3.0), FadeIn(f2), run_time=4.0, rate_func=linear)
        self.sync()

        # heads add: Minkowski sum
        self.play(FadeOut(VGroup(vd, vl, f, f2)), FadeOut(out), hull.animate.scale(0.55).move_to(4.8 * LEFT + 0.6 * DOWN),
                  run_time=0.8)
        self.remove(out)
        H2 = np.array([[0, 0], [1.2, 0.3], [0.5, 1.1]])
        h2 = poly(H2 - H2.mean(0), color=TILE_B, fill=0.15).move_to(2.6 * LEFT + 0.6 * DOWN)
        hl1 = T("head 1", size=22, color=TILE_C).next_to(hull, UP, buff=0.2)
        hl2 = T("head 2", size=22, color=TILE_B).next_to(h2, UP, buff=0.2)
        dots = T("…  head 12", size=22, color=MUTED).next_to(h2, RIGHT, buff=0.4)
        A_ = hull2d(V) * 0.55
        B_ = H2 - H2.mean(0)
        S_ = minkowski2d(A_ - A_.mean(0), B_)
        ssum = poly(S_, color=ACC, fill=0.15).move_to(3.4 * RIGHT + 0.6 * DOWN)
        sl_ = T("their Minkowski sum", size=22, color=ACC).next_to(ssum, UP, buff=0.2)
        thm = M(r"\text{layer output} \;\in\; \bigoplus_{h=1}^{12} W_O^{(h)}\, \mathrm{conv}\{v_{h,j}\}", size=36)
        thm.to_edge(DOWN, buff=0.9)
        ok = tag("a theorem: correct", color=GOOD).next_to(thm, DOWN, buff=0.2)
        lin = M(r"W\,(\textstyle\sum_j \alpha_j v_j) = \sum_j \alpha_j\, (W v_j)", size=34, color=MUTED)
        lin.to_edge(UP, buff=1.3).shift(1.5 * RIGHT)
        lin_t = T("a linear map sends a hull to a hull", size=24, color=MUTED).next_to(lin, DOWN, buff=0.2)
        self.say("pa_heads")
        self.play(FadeIn(hl1), FadeIn(h2), FadeIn(hl2), FadeIn(dots), run_time=0.9)
        self.hold(2.5)
        self.play(Write(lin), run_time=1.2)
        self.play(FadeIn(lin_t), run_time=0.5)
        self.say("pa_heads2")
        self.play(TransformFromCopy(VGroup(hull, h2), ssum), FadeIn(sl_), run_time=1.4)
        self.play(Write(thm), run_time=1.2)
        self.hold(1.0)
        self.play(FadeIn(ok), run_time=0.5)
        self.sync()

        # the evidence figure
        self.play(FadeOut(VGroup(hull, h2, hl1, hl2, dots, ssum, sl_, thm, ok, lin, lin_t)), run_time=0.6)
        fig = paper_figure("arh_empirical.jpg", 13.0).move_to(0.6 * UP)
        cr = T(CREDIT, size=16, color=DIM).next_to(fig, DOWN, buff=0.12)
        self.say("pa_evidence")
        self.play(FadeIn(fig), FadeIn(cr), run_time=1.0)
        self.sync()
        w3 = fig.width / 3
        boxes = [Rectangle(width=w3 * f_, height=fig.height + 0.1, color=ACC, stroke_width=4)
                 .move_to(fig.get_left() + (x0 + w3 * f_ / 2) * RIGHT) for x0, f_ in
                 ((0.0, 1.03), (w3 * 1.03, 0.98), (w3 * 2.0, 1.0))]
        notes = [
            "1. straight line between two tokens: far from the data in the middle; graph path: close",
            "2. archetypal analysis per image: below the sparse autoencoder from ~10 archetypes",
            "3. which archetypes are used together: blocks on the diagonal",
        ]
        nt = [T(s, size=22, color=INK).next_to(fig, DOWN, buff=0.75) for s in notes]
        self.say("pa_e1")
        self.play(Create(boxes[0]), FadeIn(nt[0]), run_time=0.8)
        self.sync()
        e1b = T("the paper: not one flat space, but pieces", size=24, color=ACC).next_to(nt[0], DOWN, buff=0.25)
        self.say("pa_e1b")
        self.play(FadeIn(e1b), run_time=0.6)
        self.sync()
        self.say("pa_e2")
        self.play(ReplacementTransform(boxes[0], boxes[1]), FadeOut(nt[0]), FadeOut(e1b), FadeIn(nt[1]),
                  run_time=0.8)
        self.sync()
        self.say("pa_e3")
        self.play(ReplacementTransform(boxes[1], boxes[2]), FadeOut(nt[1]), FadeIn(nt[2]), run_time=0.8)
        self.sync()

        # consequences
        self.play(FadeOut(fig), FadeOut(cr), FadeOut(boxes[2]), FadeOut(nt[2]), run_time=0.6)
        cons = bullets(["concepts are regions, not directions",
                        "steering a token toward a concept saturates at the archetype",
                        "concepts cannot be recovered from one layer alone"], size=28)
        ct = T("Consequences drawn by the paper", size=30, color=ACC, weight=BOLD)
        VGroup(ct, cons).arrange(DOWN, buff=0.5, aligned_edge=LEFT).move_to(0.4 * UP)
        self.say("pa_conseq")
        self.play(FadeIn(ct), FadeIn(cons[0]), run_time=0.7)
        self.hold(1.5)
        self.play(FadeIn(cons[1]), run_time=0.6)
        self.say("pa_conseq2")
        self.play(FadeIn(cons[2]), run_time=0.6)
        self.sync()
        quote = VGroup(T("“a working hypothesis”", size=32, color=MINK),
                       T("“compatible evidence, not proof”", size=32, color=MINK)).arrange(DOWN, buff=0.25)
        quote.next_to(VGroup(ct, cons), DOWN, buff=0.7)
        self.say("pa_caution")
        self.play(FadeIn(quote, shift=0.1 * UP), run_time=0.8)
        self.end()


# ================================================================== S10
class S10_Method(RScene):
    def construct(self):
        head = self.section("4", "The project: questions and method")
        qs = VGroup(*[VGroup(T(f"Q{i + 1}", size=30, color=ACC, weight=BOLD), T(s, size=30)).arrange(RIGHT, buff=0.35)
                      for i, s in enumerate(["What does MRH claim, beyond the linear hypothesis?",
                                             "What do its arguments really establish?",
                                             "What observation could contradict it?"])])
        qs.arrange(DOWN, buff=0.45, aligned_edge=LEFT).move_to(0.3 * UP)
        self.say("me_q")
        self.play(FadeIn(head), run_time=0.6)
        self.play(FadeIn(qs[0], shift=0.1 * RIGHT), run_time=0.6)
        self.hold(2.0)
        self.play(FadeIn(qs[1], shift=0.1 * RIGHT), run_time=0.6)
        self.hold(1.2)
        self.play(FadeIn(qs[2], shift=0.1 * RIGHT), run_time=0.6)
        self.sync()

        self.play(FadeOut(qs), run_time=0.5)
        pr = VGroup(T("A signature supports a hypothesis", size=38, weight=BOLD),
                    T("only if data without that structure fail it.", size=38, weight=BOLD)).arrange(DOWN, buff=0.2)
        box = card(pr, color=ACC, buff=0.45)
        pt = T("the principle", size=26, color=ACC).next_to(box, UP, buff=0.25)
        self.say("me_principle")
        self.play(FadeIn(pt), Create(box), FadeIn(pr), run_time=1.2)
        self.sync()

        # four kinds of data
        self.play(VGroup(pr, box, pt).animate.scale(0.55).to_edge(UP, buff=1.2), run_time=0.8)
        rng = np.random.default_rng(8)

        def panel(title, col, pts, extra=None):
            frame = RoundedRectangle(width=3.0, height=3.0, corner_radius=0.15, color=col, stroke_width=2)
            c = cloud(pts, color=col, radius=0.035).move_to(frame.get_center())
            t = T(title, size=22, color=col, weight=BOLD).next_to(frame, DOWN, buff=0.2)
            g = VGroup(frame, c, t)
            if extra is not None:
                extra.move_to(frame.get_center())
                g.add(extra)
            return g

        cl = np.concatenate([rng.normal(m, 0.18, (40, 2)) for m in ([-0.6, 0.5], [0.6, 0.4], [0.0, -0.6])])
        tw = rng.normal(0, 0.22, (120, 2)) + rng.normal(0, 0.15, (120, 1))
        ga = rng.normal(size=(120, 2)) @ np.array([[0.55, 0.15], [0.0, 0.35]])
        Pv = np.array([[-1.0, -0.8], [1.0, -0.7], [0.1, 1.0]])
        pl = rng.dirichlet([0.7] * 3, 120) @ Pv
        p_tri = poly(Pv, color=C_PLANT, fill=0.0, sw=2)
        panels = VGroup(panel("DINOv2 tokens", C_DINO, cl), panel("random twin", C_TWIN, tw),
                        panel("Gaussian null", C_GAUSS, ga), panel("planted structure", C_PLANT, pl, p_tri))
        panels.arrange(RIGHT, buff=0.4).move_to(0.7 * DOWN)
        subs = ["the real thing", "same network,\nrandom weights", "same mean and covariance,\nno archetypes",
                "we build the polytopes:\nwe know the answer"]
        sub = [T(s, size=18, color=MUTED).next_to(p, DOWN, buff=0.6) for s, p in zip(subs, panels)]
        for key, i in (("me_data", 0), ("me_twin", 1), ("me_null", 2), ("me_planted", 3)):
            self.say(key)
            self.play(FadeIn(panels[i], shift=0.1 * UP), run_time=0.8)
            self.play(FadeIn(sub[i]), run_time=0.5)
            self.sync()

        # setup
        self.play(FadeOut(VGroup(panels, *sub, pr, box, pt)), run_time=0.6)
        facts = bullets(["DINOv2 ViT-B/14 with 4 registers  ·  and its random-weights twin",
                         "Imagenette: 10 classes of objects (dogs, churches, parachutes, …)",
                         "1,000 images, 100 per class",
                         "our measurements: the project's scripts  ·  the paper's numbers: marked"], size=28)
        facts.move_to(0.3 * UP)
        self.reveal("me_setup", list(facts), tail=1.0)
        self.sync()

        self.play(FadeOut(facts), run_time=0.5)
        items = ["Box or simplex: how the two hypotheses relate",
                 "What the attention argument shows; the final normalisation",
                 "The three signatures against null models",
                 "The identifiability claim",
                 "Position: a structure we can observe"]
        rows = VGroup(*[VGroup(T(str(i + 1), size=32, color=ACC, weight=BOLD), T(s, size=26))
                        .arrange(RIGHT, buff=0.4) for i, s in enumerate(items)])
        rows.arrange(DOWN, buff=0.38, aligned_edge=LEFT).move_to(0.1 * DOWN)
        ttl = T("Five contributions", size=34, weight=BOLD).next_to(rows, UP, buff=0.5)
        self.say("me_plan")
        self.play(FadeIn(ttl), FadeIn(rows[0], shift=0.1 * RIGHT), run_time=0.7)
        self.hold(2.2)
        self.play(FadeIn(rows[1], shift=0.1 * RIGHT), run_time=0.6)
        self.say("me_plan2")
        self.play(FadeIn(rows[2], shift=0.1 * RIGHT), run_time=0.6)
        self.hold(1.5)
        self.play(FadeIn(rows[3], shift=0.1 * RIGHT), run_time=0.6)
        self.hold(1.0)
        self.play(FadeIn(rows[4], shift=0.1 * RIGHT), run_time=0.6)
        self.end()
