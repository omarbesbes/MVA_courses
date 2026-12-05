"""Part 2b of the Lecture 6 film: the cost chain, diffusion models, and when the flow map is optimal
(scenes S22 to S28). Every number on screen comes from data/l6.json (D) or a data/*.npz file (data/compute.py).
1-D pictures: space across, time up (t = 0 at the bottom, t = 1 at the top)."""

from common import *
from scenes_part1 import D, NORM_Q, toy_cloud, bell_pair, space_time, f2

RX, CW = 4.55, 4.6                                     # right column of formulas (as in part 1)
XS7 = np.array([-1.6, -1.0, -0.5, 0.0, 0.5, 1.0, 1.6])  # starting points of the drawn trajectories


def sig_fm(t):
    """Width of alpha_t for independent pairs N(0, 1) -> N(4, 2^2): the variances add (compute.py, s2)."""
    return np.sqrt((1 - t) ** 2 + 4 * t ** 2)


def fm_traj(P, x0, t1=1.0, color=FLOW, sw=3):
    """Flow-matching trajectory of the running example from x0, up to time t1: x(t) = 4t + sigma_t x0."""
    t1 = max(t1, 0.01)
    tg = np.linspace(0, t1, max(int(100 * t1), 2) + 1)
    return P.curve(4 * tg + sig_fm(tg) * x0, tg, color=color, sw=sw)


def cost_rows(rows, width=6.0, bar_h=0.42, buff=0.22, size=26, max_value=1.0):
    """Horizontal bars with one text per bar: rows = [(label, value, colour, text)]. Label right edge at
    x = 0, bars from x = 0.3; returns VGroup of (label, bar, number), not centred (shift it yourself)."""
    out = VGroup()
    for i, (lab, val, col, txt) in enumerate(rows):
        y = -i * (bar_h + buff)
        l = (T(lab, size=size) if isinstance(lab, str) else lab).move_to([0, y, 0], aligned_edge=RIGHT)
        bar = Rectangle(width=max(width * val / max_value, 0.02), height=bar_h, fill_color=col,
                        fill_opacity=0.9, stroke_width=0).move_to([0.3, y, 0], aligned_edge=LEFT)
        num = T(txt, size=size, color=col).next_to(bar, RIGHT, buff=0.18)
        out.add(VGroup(l, bar, num))
    return out


def score_arrows(P, f, xs, y_row, k=0.22, cap=0.8, color=SCORE, sw=4):
    """Pink arrows of the score d/dx log f on a row below a 1-D plot (scene length k * score, capped)."""
    out = VGroup()
    for x in xs:
        h = 1e-4
        s = (np.log(f(x + h)) - np.log(f(x - h))) / (2 * h)
        L = float(np.clip(k * s, -cap, cap))
        if abs(L) < 0.08:
            continue
        p = np.array([P.p(x, 0)[0], y_row, 0.0])
        out.add(Arrow(p, p + L * RIGHT, buff=0, color=color, stroke_width=sw, tip_length=0.16,
                      max_tip_length_to_length_ratio=0.45, max_stroke_width_to_length_ratio=12))
    return out


class Beat(RScene):
    """RScene plus cues: place an animation at the moment a phrase of the current beat is spoken."""

    def beat(self, key):
        self.say(key)
        self._k, self._t0, self._d = key, self.renderer.time, self.remaining()

    def at(self, frac, lead=0.0):
        self.hold(self._t0 + frac * self._d - lead - self.renderer.time)

    def cue(self, phrase, lead=0.3):
        """Wait until the voice reaches `phrase` (estimated in proportion to the characters before it)."""
        txt = NARRATION.get(self._k, "")
        i = txt.find(phrase)
        if i < 0:
            print(f"[cue] {type(self).__name__} {self._k}: phrase not found: {phrase!r}", flush=True)
            return
        self.at(i / max(len(txt), 1), lead)

    def rt(self, t, keep=0.3, lo=0.4):
        """A run time of at most t that leaves `keep` seconds of the clip."""
        return max(min(t, self.remaining() - keep), lo)

    def others(self, *keep):
        return Group(*[m for m in self.mobjects if m not in keep])


# ================================================================== S22
class S22_CostChain(Beat):
    def construct(self):
        head = self.section("6", "Flow matching")
        self.add(head)
        P = Plane(-4, 11, 0, 1, -5.9, 1.9, -2.3, 1.5)
        a0, a1 = bell_pair(P, scale=2.0)
        frame = space_time(P, (-2, 0, 2, 4, 6, 8, 10))
        xs = np.linspace(P.x0, P.x1, 300)

        # ---- cc_q: the question, on the running example with independent pairs
        q1 = T("The flow lands on the data.", 26)
        q2 = T("Is it the cheapest motion?", 30, ACC)
        qq = VGroup(q1, q2).arrange(DOWN, buff=0.25).move_to([RX, 2.1, 0])
        ex = VGroup(M(r"\mathcal{N}(0, 1)", 36, SRC), M(r"\to", 36), M(r"\mathcal{N}(4, 2^2)", 36, TGT)) \
            .arrange(RIGHT, buff=0.2).move_to([RX, 0.9, 0])
        rng = np.random.default_rng(5)
        z0, z1 = rng.normal(0, 1, 12), rng.normal(4, 2, 12)
        segs = VGroup(*[Line(P.p(a, 0), P.p(b, 1), color=PAIR, stroke_width=2.5) for a, b in zip(z0, z1)])
        lp = T("independent pairs", 26, PAIR).move_to([RX, 0.2, 0])
        self.beat("cc_q")
        self.play(FadeIn(frame), FadeIn(a0), FadeIn(a1), FadeIn(q1), run_time=0.8)
        self.cue("But is it")
        self.play(FadeIn(q2, shift=0.1 * UP), run_time=0.6)
        self.cue("Back to the running")
        self.play(FadeIn(ex), run_time=0.6)
        self.cue("with independent pairs")
        self.play(LaggedStart(*[Create(s) for s in segs], lag_ratio=0.06), FadeIn(lp), run_time=1.4)
        self.sync()

        # ---- cc_re: alpha_t is Gaussian, the field is a straight-line function of x
        f1 = fit(M(r"X_t \sim \mathcal{N}\big(4t,\ (1-t)^2 + 4t^2\big)", 34, FLOW), CW).move_to([RX, 2.3, 0])
        n1 = T("variances add: independent draws", 24, MUTED).next_to(f1, DOWN, buff=0.2)
        f2_ = M(r"v_t(x) = a_t\,x + b_t", 36, FLOW).move_to([RX, 0.95, 0])
        n2 = VGroup(T("a straight-line function of x", 24, MUTED),
                    T("(exercise 4 of the sheet)", 24, MUTED)).arrange(DOWN, buff=0.1).next_to(f2_, DOWN, buff=0.2)
        tt = ValueTracker(0.0)
        bell = always_redraw(lambda: P.density(xs, gauss(xs, 4 * tt.get_value(), sig_fm(tt.get_value())),
                                               tt.get_value(), 2.0, FLOW, fill=0.2))
        trails = VGroup(*[always_redraw(lambda x0=x0: fm_traj(P, x0, tt.get_value())) for x0 in XS7])
        self.beat("cc_re")
        self.play(FadeOut(qq), FadeOut(ex), FadeOut(lp), segs.animate.set_stroke(opacity=0.25), run_time=0.5)
        self.play(FadeIn(f1), run_time=0.6)
        self.add(bell, trails)
        self.play(tt.animate.set_value(1.0), run_time=self.rt(3.5, keep=4.0, lo=2.0), rate_func=linear)
        bell.clear_updaters()
        for m in trails:
            m.clear_updaters()
        self.play(FadeOut(bell), run_time=0.4)
        self.cue("their variances add")
        self.play(FadeIn(n1), run_time=0.5)
        self.cue("And the field")
        self.play(FadeIn(f2_), run_time=0.6)
        self.cue("exercise 4")
        self.play(FadeIn(n2), run_time=0.5)
        self.sync()

        # ---- cc_map: the flow map keeps the order: 4 + 2x, the optimal map
        d0 = VGroup(*[Dot(P.p(x0, 0), color=SRC, radius=0.07) for x0 in XS7])
        d1 = VGroup(*[Dot(P.p(4 + 2 * x0, 1), color=TGT, radius=0.07) for x0 in XS7])
        k1 = T("trajectories keep their order", 24).move_to([RX, -0.35, 0])
        mp = VGroup(T("flow map", 28, FLOW), M(r"x \mapsto 4 + 2x", 38)).arrange(RIGHT, buff=0.25)
        mp.move_to([RX, -1.0, 0])
        opt = tag("the optimal map!", OPT, size=24).move_to([RX, -1.65, 0])
        self.beat("cc_map")
        self.play(FadeIn(d0), FadeIn(k1), run_time=0.6)
        self.cue("so the flow map")
        self.play(FadeIn(d1), FadeIn(mp), run_time=0.7)
        self.cue("That is the optimal")
        self.play(FadeIn(opt, scale=1.1), run_time=0.5)
        self.sync()

        # ---- cc_paths: not McCann's lines; width at t = 1/2
        mc = VGroup(*[Line(P.p(x0, 0), P.p(4 + 2 * x0, 1), color=OPT, stroke_width=3) for x0 in XS7])
        half = DashedLine(P.p(-4, 0.5), P.p(11, 0.5), color=DIM, stroke_width=1.5)
        hl = T("t = ½", 22, MUTED).next_to(P.p(-4, 0.5), LEFT, buff=0.2)
        t2 = ValueTracker(0.5)
        gb = always_redraw(lambda: P.density(xs, gauss(xs, 4 * t2.get_value(), sig_fm(t2.get_value())),
                                             t2.get_value(), 2.0, FLOW, fill=0.3))
        pb = always_redraw(lambda: P.density(xs, gauss(xs, 4 * t2.get_value(), 1 + t2.get_value()),
                                             t2.get_value(), 2.0, OPT, fill=0.0))
        w1 = T("width at t = ½", 26).move_to([RX, -2.35, 0])
        w2 = VGroup(T(f"flow {D['fm_sigma_half']:.2f}", 26, FLOW), T("not", 26),
                    T(f"McCann {D['mc_sigma_half']:.1f}", 26, OPT)).arrange(RIGHT, buff=0.22)
        w2.next_to(w1, DOWN, buff=0.18)
        w3 = T("first shrinks, then expands", 26, FLOW).next_to(w2, DOWN, buff=0.18)
        self.beat("cc_paths")
        self.play(FadeOut(n1), FadeOut(n2), FadeOut(f2_), FadeOut(k1), run_time=0.4)
        self.play(LaggedStart(*[Create(l) for l in mc], lag_ratio=0.08), run_time=1.4)
        self.cue("At time one half")
        self.play(Create(half), FadeIn(hl), trails.animate.set_stroke(opacity=0.45),
                  mc.animate.set_stroke(opacity=0.45), FadeIn(gb), FadeIn(pb), FadeIn(w1), run_time=0.7)
        self.play(FadeIn(w2), run_time=0.5)
        self.cue("the cloud first")
        self.play(FadeIn(w3), t2.animate.set_value(0.0), run_time=0.8)
        self.play(t2.animate.set_value(1.0), run_time=2.4, rate_func=linear)
        self.play(t2.animate.set_value(0.5), run_time=0.8)
        self.sync()
        gb.clear_updaters()
        pb.clear_updaters()

        # ---- cc_numbers: four bars
        rows = [("W₂²", D["re_W2sq"], OPT, f"{D['re_W2sq']:.0f}"),
                ("flow map cost", D["re_W2sq"], FLOW, f"{D['re_W2sq']:.0f}"),
                ("action of the flow", D["fm_action"], FLOW, f"{D['fm_action']:.2f}"),
                ("pairs cost", D["fm_pairs_cost"], PAIR, f"{D['fm_pairs_cost']:.0f}")]
        OX, OY = -2.2, 2.0                         # label right edge, first row
        chart = cost_rows(rows, max_value=D["fm_pairs_cost"]).shift([OX, OY, 0])
        ctitle = T("running example, independent pairs", 24, MUTED).move_to([1.2, 2.7, 0])
        dec = VGroup(M(f"{D['fm_pairs_cost']:.0f} =", 38, PAIR), M("16", 38), M("+", 38), M("1", 38), M("+", 38),
                     M("4", 38)).arrange(RIGHT, buff=0.18).move_to([0, -1.4, 0])
        dl1 = T("means", 24, MUTED).next_to(dec[1], DOWN, buff=0.2)
        dl2 = T("the two variances", 24, MUTED).next_to(VGroup(dec[3], dec[5]), DOWN, buff=0.2)
        self.beat("cc_numbers")
        self.play(FadeOut(self.others(head)), run_time=0.6)
        self.play(FadeIn(ctitle), run_time=0.4)
        self.cue("The flow map costs")
        self.play(*grow_bars(VGroup(chart[0], chart[1])), run_time=0.8)
        self.cue("The independent pairs")
        self.play(*grow_bars(VGroup(chart[3])), run_time=0.7)
        self.cue("16 for the means")
        self.play(FadeIn(dec), FadeIn(dl1), run_time=0.6)
        self.cue("1 and 4")
        self.play(FadeIn(dl2), run_time=0.5)
        self.cue("And the action")
        self.play(*grow_bars(VGroup(chart[2])), run_time=0.8)
        self.sync()

        # ---- cc_floor: pairs action = flow action + C, C = pi
        bar_a, bar_p = chart[2][1], chart[3][1]
        br = BraceBetweenPoints([bar_a.get_right()[0], bar_p.get_bottom()[1] - 0.05, 0],
                                [bar_p.get_right()[0], bar_p.get_bottom()[1] - 0.05, 0], DOWN, color=ACC)
        brl = M("C", 34, ACC).next_to(br, DOWN, buff=0.1)
        LX = -6.0
        L1 = M(r"\text{pairs: action} = \text{cost} = " + f"{D['fm_pairs_cost']:.0f}", 34, PAIR)
        L2 = VGroup(M(f"{D['fm_pairs_cost']:.0f}" + r" = \text{action of the flow} + C", 34),
                    T("property two; times uniform in [0, 1]", 24, MUTED)).arrange(RIGHT, buff=0.4)
        L3 = VGroup(M(r"C = \pi", 38, ACC), T("computed exactly: a sum of two arctangents", 24, MUTED)) \
            .arrange(RIGHT, buff=0.4)
        L4 = M(r"\text{action} = " + f"{D['fm_pairs_cost']:.0f}" + r" - \pi = " + f"{D['fm_action']:.2f}", 38, FLOW)
        for L, y in ((L1, -1.25), (L2, -1.95), (L3, -2.7), (L4, -3.4)):
            L.move_to([0, y, 0]).align_to([LX, 0, 0], LEFT)
        self.beat("cc_floor")
        self.play(FadeOut(VGroup(dec, dl1, dl2)), run_time=0.4)
        self.cue("The pairs move")
        self.play(FadeIn(L1), run_time=0.6)
        self.cue("By property two")
        self.play(FadeIn(L2), GrowFromCenter(br), FadeIn(brl), run_time=0.7)
        self.cue("Computing C")
        self.play(FadeIn(L3), run_time=0.6)
        self.cue("So the action")
        self.play(FadeIn(L4), run_time=0.6)
        self.sync()

        # ---- cc_chain: W2^2 <= cost(flow map) <= action <= cost(pairs)
        ch = VGroup(M(r"W_2^2", 34, OPT), M(r"\le", 34), M(r"\text{cost of the flow map}", 34, FLOW), M(r"\le", 34),
                    M(r"\text{action of the flow}", 34, FLOW), M(r"\le", 34), M(r"\text{cost of the pairs}", 34, PAIR))
        ch.arrange(RIGHT, buff=0.2)
        fit(ch, 13.0).move_to([0, -1.45, 0])
        self.beat("cc_chain")
        self.play(FadeOut(VGroup(L1, L2, L3, L4)), run_time=0.5)
        self.cue("W two squared, at most")
        self.play(FadeIn(VGroup(*ch[:3]), shift=0.1 * UP), run_time=0.7)
        self.cue("That cost, at most")
        self.play(FadeIn(VGroup(*ch[3:5]), shift=0.1 * UP), run_time=0.6)
        self.cue("And that action")
        self.play(FadeIn(VGroup(*ch[5:]), shift=0.1 * UP), run_time=0.6)
        self.sync()

        # ---- cc_why1..3: the three links
        def link(i):
            return SurroundingRectangle(VGroup(*ch[2 * i:2 * i + 3]), color=ACC, buff=0.12, corner_radius=0.08)
        why = [VGroup(T("the flow map moves α₀ onto α₁:", 26), T("every such map costs at least W₂²", 26, OPT)),
               VGroup(T("one particle (part 1):", 26), T("action ≥ squared displacement", 26, FLOW)),
               VGroup(T("averaging shrinks the energy (property two);", 26),
                      T("the pairs move straight at constant speed: action = cost", 26, PAIR))]
        for w in why:
            w.arrange(DOWN, buff=0.15).move_to([0, -2.75, 0])
        box = link(0)
        self.beat("cc_why1")
        self.play(Create(box), run_time=0.6)
        self.play(FadeIn(why[0]), run_time=0.6)
        self.sync()
        self.beat("cc_why2")
        self.play(Transform(box, link(1)), FadeOut(why[0]), run_time=0.6)
        self.play(FadeIn(why[1]), run_time=0.6)
        self.sync()
        self.beat("cc_why3")
        self.play(Transform(box, link(2)), FadeOut(why[1]), run_time=0.6)
        self.play(FadeIn(why[2][0]), run_time=0.6)
        self.cue("And the pairs")
        self.play(FadeIn(why[2][1]), run_time=0.6)
        self.sync()

        # ---- cc_meaning
        m1 = tag("never worse than its pairs: action and map", FLOW, size=26)
        m2 = T("averaging untangles the crossings", 26)
        m3 = tag("but not always optimal: the map can cost more than W₂²", BAD, size=26)
        VGroup(m1, m2, m3).arrange(DOWN, buff=0.22).move_to([0, -2.75, 0])
        self.beat("cc_meaning")
        self.play(FadeOut(box), FadeOut(why[2]), run_time=0.5)
        self.play(FadeIn(m1), run_time=0.6)
        self.cue("averaging untangles")
        self.play(FadeIn(m2), run_time=0.5)
        self.cue("But its flow map")
        self.play(FadeIn(m3), run_time=0.6)
        self.sync()

        # ---- cc_atoms: the same four bars for the two points
        rows2 = [("W₂²", D["ta_W2sq"], OPT, f2(D["ta_W2sq"])),
                 ("flow map cost", D["ta_W2sq"], FLOW, f2(D["ta_W2sq"])),
                 ("action of the flow", D["ta_action"], FLOW, f2(D["ta_action"])),
                 ("pairs cost", D["ta_pairs_cost"], PAIR, f"{D['ta_pairs_cost']:.0f}")]
        chart2 = cost_rows(rows2, max_value=D["ta_pairs_cost"]).shift([OX, OY, 0])
        ctitle2 = T("two points, −1 and +1", 24, MUTED).move_to(ctitle)
        ba, bp = chart2[2][1], chart2[3][1]
        br2 = BraceBetweenPoints([ba.get_right()[0], bp.get_bottom()[1] - 0.05, 0],
                                 [bp.get_right()[0], bp.get_bottom()[1] - 0.05, 0], DOWN, color=ACC)
        brl2 = M(r"C = " + f"{D['ta_pairs_cost']:.0f} - {f2(D['ta_action'])} = {f2(D['ta_floor'])}", 32, ACC)
        brl2.next_to(br2, DOWN, buff=0.1).align_to(bp, RIGHT)
        fin = T("optimal destinations, along curved trajectories", 26, ACC).move_to([0, -2.7, 0])
        self.beat("cc_atoms")
        self.play(FadeOut(VGroup(chart, ctitle, br, brl, m1, m2, m3)), run_time=0.6)
        self.play(FadeIn(ctitle2), *grow_bars(VGroup(chart2[0])), run_time=0.7)
        self.cue("the flow map costs")
        self.play(*grow_bars(VGroup(chart2[1])), run_time=0.6)
        self.cue("the action, computed")
        self.play(*grow_bars(VGroup(chart2[2])), run_time=0.6)
        self.cue("and the pairs cost")
        self.play(*grow_bars(VGroup(chart2[3])), run_time=0.6)
        self.cue("The loss floor")
        self.play(GrowFromCenter(br2), FadeIn(brl2), run_time=0.7)
        self.cue("Optimal destinations")
        self.play(FadeIn(fin), run_time=0.6)
        self.end()


# ================================================================== S23
class S23_Score(Beat):
    def construct(self):
        head = self.section("7", "Diffusion models")
        z = load_npz("toy2d.npz")
        noise, data = z["noise"], z["data"]
        SCL = 3.0 / 9.2
        SX = [-5.1, -1.7, 1.7, 5.1]

        def snap(t, x):
            col = TGT if t == 1 else SRC if t == 0 else FLOW
            return scatter_image(t * data + (1 - t) * noise, [x, 0.35, 0], SCL, color=col, half_extent=4.6,
                                 dot=2, alpha=0.6)

        # ---- sc_title: add noise little by little, then learn to remove it
        img1, img0 = snap(1.0, SX[0]), snap(0.0, SX[3])
        l1 = T("data", 26, TGT).move_to([SX[0], -1.45, 0])
        l0 = T("noise", 26, SRC).move_to([SX[3], -1.45, 0])
        sub = T("developed separately, in another language", 26, MUTED).move_to([0, 2.45, 0])
        fwd = Arrow([-3.3, 0.85, 0], [3.3, 0.85, 0], buff=0, color=INK, stroke_width=4)
        fwl = T("add noise, little by little", 26).next_to(fwd, UP, buff=0.15)
        bwd = Arrow([3.3, -0.25, 0], [-3.3, -0.25, 0], buff=0, color=FLOW, stroke_width=4)
        bwl = T("then learn to remove it", 26, FLOW).next_to(bwd, DOWN, buff=0.15)
        self.beat("sc_title")
        self.play(FadeIn(head), run_time=0.6)
        self.cue("developed separately")
        self.play(FadeIn(sub), run_time=0.5)
        self.cue("add noise")
        self.play(FadeIn(img1), FadeIn(l1), run_time=0.5)
        self.play(GrowArrow(fwd), FadeIn(fwl), FadeIn(img0), FadeIn(l0), run_time=0.8)
        self.cue("then learn")
        self.play(GrowArrow(bwd), FadeIn(bwl), run_time=0.7)
        self.sync()

        # ---- sc_noising: X_t = t X_1 + (1 - t) X_0, four snapshots
        form = VGroup(M("X_t =", 40), M("t", 40), M("X_1", 40, TGT), M("+", 40), M("(1-t)", 40),
                      M("X_0", 40, SRC)).arrange(RIGHT, buff=0.14).move_to([0, 2.4, 0])
        fl = VGroup(T("data", 22, TGT).next_to(form[2], DOWN, buff=0.12),
                    T("noise", 22, SRC).next_to(form[5], DOWN, buff=0.12))
        mid = [snap(0.7, SX[1]), snap(0.4, SX[2])]
        labs = VGroup(*[T(s, 24, c).move_to([x, -1.45, 0]) for s, c, x in
                        (("t = 1", TGT, SX[0]), ("t = 0.7", FLOW, SX[1]), ("t = 0.4", FLOW, SX[2]),
                         ("t = 0", SRC, SX[3]))])
        back = Arrow([-5.6, -2.2, 0], [5.6, -2.2, 0], buff=0, color=MUTED, stroke_width=3)
        bl = T("read backwards from t = 1: shrunk and blurred, until only noise", 24, MUTED)
        bl.next_to(back, DOWN, buff=0.15)
        self.beat("sc_noising")
        self.play(FadeOut(VGroup(sub, fwd, fwl, bwd, bwl)), run_time=0.5)
        self.play(FadeIn(form), FadeIn(fl), run_time=0.7)
        self.cue("Read backwards")
        self.play(ReplacementTransform(l1, labs[0]), ReplacementTransform(l0, labs[3]), run_time=0.5)
        self.play(FadeIn(mid[0]), FadeIn(labs[1]), run_time=0.7)
        self.play(FadeIn(mid[1]), FadeIn(labs[2]), run_time=0.7)
        self.play(GrowArrow(back), FadeIn(bl), run_time=0.7)
        self.sync()

        # ---- sc_def: the score on a 1-D density
        Pd = Plane(-4, 4, 0, 0.42, -6.2, 0.8, 0.3, 2.5)
        ax = Line(Pd.p(-4, 0), Pd.p(4, 0), color=DIM, stroke_width=2)
        axl = M("x", 30, MUTED).next_to(Pd.p(4, 0), RIGHT, buff=0.12)
        xs = np.linspace(-4, 4, 300)
        ROW = 0.0                                        # the row of score arrows, below the axis
        XA = np.arange(-3.5, 3.6, 1.0)
        rho_g = lambda x: 0.6 * gauss(x, -0.8, 0.9) + 0.4 * gauss(x, 1.3, 0.7)
        dens = Pd.density(xs, rho_g(xs), 0, Pd.sy(1), INK, fill=0.15)
        arr = score_arrows(Pd, rho_g, XA, ROW)
        rl = M(r"\rho", 38).move_to(Pd.p(-3.0, 0.2))
        RX2 = 4.3
        dfn = VGroup(M(r"\text{score}", 40, SCORE), M(r"= \nabla \log \rho", 40), M(r"= \frac{\nabla \rho}{\rho}", 40)) \
            .arrange(RIGHT, buff=0.15).move_to([RX2, 1.9, 0])
        dn = T("an arrow towards higher density", 26, SCORE).next_to(dfn, DOWN, buff=0.3)
        self.beat("sc_def")
        self.play(FadeOut(Group(img1, img0, *mid, labs, back, bl, form, fl)), run_time=0.6)
        self.play(FadeIn(ax), FadeIn(axl), FadeIn(dens), FadeIn(rl), run_time=0.6)
        self.cue("the score")
        self.play(FadeIn(dfn[0]), FadeIn(dfn[1]), run_time=0.6)
        self.cue("It equals")
        self.play(FadeIn(dfn[2]), run_time=0.6)
        self.cue("an arrow pointing")
        self.play(LaggedStart(*[GrowArrow(a) for a in arr], lag_ratio=0.1), FadeIn(dn), run_time=1.2)
        self.sync()

        # ---- sc_gauss: log of a Gaussian is a parabola; score (mu - x) / sigma^2
        Pl = Plane(-4, 4, -8.5, 0.5, -6.2, 0.8, -3.45, -0.95)
        g = lambda x: gauss(x, 0, 1)
        dens2 = Pd.density(xs, g(xs), 0, Pd.sy(1), INK, fill=0.15)
        arr2 = score_arrows(Pd, g, XA, ROW)
        xl = np.linspace(-3.8, 3.8, 200)
        par = Pl.curve(xl, np.log(g(xl)), color=INK, sw=3)
        pl = M(r"\log \rho", 34).next_to(Pl.p(-3.8, np.log(g(-3.8))), RIGHT, buff=0.25).shift(0.35 * UP)
        mu_l = DashedLine(Pl.p(0, np.log(g(0))), Pd.p(0, g(0)), color=ACC, stroke_width=2)
        mu = M(r"\mu", 34, ACC).next_to(Pl.p(0, np.log(g(0))), UP, buff=0.12).shift(0.25 * RIGHT)
        g1 = fit(M(r"\log\rho(x) = -\frac{(x-\mu)^2}{2\sigma^2} + c", 36), 5.0).move_to([RX2, 0.4, 0])
        g1n = T("an upside-down parabola", 24, MUTED).next_to(g1, DOWN, buff=0.18)
        g2 = boxed(M(r"\nabla\log\rho(x) = \frac{\mu - x}{\sigma^2}", 40, SCORE), color=SCORE, buff=0.2)
        g2.move_to([RX2, -1.35, 0])
        g3 = VGroup(T("points back to the centre,", 26), T("grows with the distance", 26)).arrange(DOWN, buff=0.12)
        g3.move_to([RX2, -2.75, 0])
        self.beat("sc_gauss")
        self.play(FadeOut(dn), FadeOut(arr), FadeOut(rl), ReplacementTransform(dens, dens2), run_time=0.7)
        self.cue("the logarithm")
        self.play(Create(par), FadeIn(pl), FadeIn(g1), FadeIn(g1n), run_time=0.9)
        self.play(Create(mu_l), FadeIn(mu), run_time=0.5)
        self.cue("So the score")
        self.play(FadeIn(g2), run_time=0.6)
        self.play(LaggedStart(*[GrowArrow(a) for a in arr2], lag_ratio=0.1), run_time=1.0)
        self.cue("It points back")
        self.play(FadeIn(g3), run_time=0.6)
        self.sync()

        # ---- sc_twobumps: two bumps, sign change in the valley
        bb = lambda x: 0.5 * gauss(x, -2, 0.6) + 0.5 * gauss(x, 2, 0.6)
        dens3 = Pd.density(xs, bb(xs), 0, Pd.sy(1), INK, fill=0.15)
        arr3 = score_arrows(Pd, bb, XA, ROW)
        val = DashedLine(Pd.p(0, 0) + 0.45 * DOWN, Pd.p(0, 0.3), color=ACC, stroke_width=3)
        vl = T("valley", 24, ACC).next_to(Pd.p(0, 0.3), UP, buff=0.1)
        tb = VGroup(T("two separated bumps:", 28), T("arrows point to the bump on their side", 26, SCORE),
                    T("sign change in the valley", 26, ACC)).arrange(DOWN, buff=0.25).move_to([RX2, -0.2, 0])
        fit(tb, 5.2)
        self.beat("sc_twobumps")
        self.play(FadeOut(VGroup(par, pl, mu_l, mu, g1, g1n, g2, g3, arr2)), run_time=0.6)
        self.play(ReplacementTransform(dens2, dens3), run_time=0.7)
        self.play(LaggedStart(*[GrowArrow(a) for a in arr3], lag_ratio=0.1), FadeIn(tb[0]), FadeIn(tb[1]),
                  run_time=1.1)
        self.cue("changes sign")
        self.play(Create(val), FadeIn(vl), FadeIn(tb[2]), run_time=0.6)
        self.end()
