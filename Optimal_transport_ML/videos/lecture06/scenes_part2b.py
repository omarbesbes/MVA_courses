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

    def fit_times(self, times, keep=0.3, lo=0.25):
        """Scale a list of run times down so that they all fit in what is left of the clip."""
        k = min(1.0, max(self.remaining() - keep, 0.0) / max(sum(times), 1e-6))
        return [max(t * k, lo) for t in times]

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
        q2 = fit(T("Is it the cheapest motion?", 28, ACC), 4.4)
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
        n1 = VGroup(T("variances add:", 24, MUTED), T("independent draws", 24, MUTED)) \
            .arrange(DOWN, buff=0.08).next_to(f1, DOWN, buff=0.2)
        f2_ = M(r"v_t(x) = a_t\,x + b_t", 36, FLOW).move_to([RX, 0.75, 0])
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
        k1 = T("trajectories keep their order", 24).move_to([RX, -0.6, 0])
        mp = VGroup(T("flow map", 28, FLOW), M(r"x \mapsto 4 + 2x", 38)).arrange(RIGHT, buff=0.25)
        mp.move_to([RX, -1.2, 0])
        opt = tag("the optimal map!", OPT, size=24).move_to([RX, -1.8, 0])
        self.beat("cc_map")
        self.play(FadeOut(n2), run_time=0.4)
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
        w1 = T("width at t = ½", 26).move_to([RX, -2.5, 0])
        w2 = VGroup(T(f"flow {D['fm_sigma_half']:.2f}", 26, FLOW), T("not", 26),
                    T(f"McCann {D['mc_sigma_half']:.1f}", 26, OPT)).arrange(RIGHT, buff=0.22)
        w2.next_to(w1, DOWN, buff=0.18)
        w3 = T("first shrinks, then expands", 26, FLOW).next_to(w2, DOWN, buff=0.18)
        self.beat("cc_paths")
        self.play(FadeOut(n1), FadeOut(f2_), FadeOut(k1), FadeOut(segs), run_time=0.4)
        self.play(LaggedStart(*[Create(l) for l in mc], lag_ratio=0.08), run_time=1.4)
        self.cue("At time one half")
        self.play(Create(half), FadeIn(hl), trails.animate.set_stroke(opacity=0.45),
                  mc.animate.set_stroke(opacity=0.45), FadeIn(gb), FadeIn(pb), FadeIn(w1), run_time=0.7)
        self.play(FadeIn(w2), run_time=0.5)
        self.cue("the cloud first", lead=0.6)
        r1, r2, r3 = self.fit_times([0.6, 1.8, 0.6], keep=0.0)
        self.play(FadeIn(w3), t2.animate.set_value(0.0), run_time=r1)
        self.play(t2.animate.set_value(1.0), run_time=r2, rate_func=linear)
        self.play(t2.animate.set_value(0.5), run_time=r3)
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
        dec = VGroup(M(f"{D['fm_pairs_cost']:.0f} =", 40, PAIR), M("16", 40), M("+", 40), M("1", 40), M("+", 40),
                     M("4", 40)).arrange(RIGHT, buff=0.3).move_to([0, -1.35, 0])
        b1 = Brace(dec[1], DOWN, buff=0.12, color=MUTED)
        b2 = Brace(VGroup(*dec[3:]), DOWN, buff=0.12, color=MUTED)
        dl1 = VGroup(b1, T("means", 24, MUTED).next_to(b1, DOWN, buff=0.1))
        dl2 = VGroup(b2, T("variances", 24, MUTED).next_to(b2, DOWN, buff=0.1))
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
        brl = T("C", 28, ACC).next_to(br, DOWN, buff=0.1)
        LX = -6.0
        n21 = f"{D['fm_pairs_cost']:.0f}"
        L1 = T(f"pairs move straight at constant speed: action = cost = {n21}", 26, PAIR)
        L2 = VGroup(T(f"{n21} = action of the flow + C", 28),
                    T("property two; times uniform in [0, 1]", 24, MUTED)).arrange(RIGHT, buff=0.45)
        L3 = VGroup(T("C = π", 28, ACC), T("computed exactly: a sum of two arctangents", 24, MUTED)) \
            .arrange(RIGHT, buff=0.45)
        L4 = T(f"action of the flow = {n21} − π = {D['fm_action']:.2f}", 28, FLOW)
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
        ch = VGroup(T("W₂²", 30, OPT), T("≤", 30), T("cost of the flow map", 30, FLOW), T("≤", 30),
                    T("action of the flow", 30, FLOW), T("≤", 30), T("cost of the pairs", 30, PAIR))
        ch.arrange(RIGHT, buff=0.25)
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
        brl2 = T(f"C = {D['ta_pairs_cost']:.0f} − {f2(D['ta_action'])} = {f2(D['ta_floor'])}", 26, ACC)
        brl2.next_to(br2, DOWN, buff=0.1).align_to(bp, RIGHT)
        fin = T("optimal destinations, along curved trajectories", 26, ACC).move_to([0, -2.7, 0])
        self.beat("cc_atoms")
        self.play(FadeOut(VGroup(chart, ctitle, br, brl, m1, m2, m3)), run_time=0.6)
        self.play(FadeIn(ctitle2), *grow_bars(VGroup(chart2[0])), run_time=0.7)
        self.cue("the flow map also costs")
        self.play(*grow_bars(VGroup(chart2[1])), run_time=0.6)
        self.cue("The action, computed")
        self.play(*grow_bars(VGroup(chart2[2])), run_time=0.6)
        self.cue("and the pairs cost")
        self.play(*grow_bars(VGroup(chart2[3])), run_time=0.6)
        self.cue("The loss floor")
        self.play(GrowFromCenter(br2), FadeIn(brl2), run_time=0.7)
        self.cue("Optimal destinations")
        self.play(FadeIn(fin), run_time=0.6)
        self.sync()

        # ---- cc_recap: the chapter in three lines
        rec = boxed(VGroup(T("average the straight trips", 30, FLOW),
                           T("right densities, no crossings, least squares", 30),
                           T("never above its pairs; can exceed W₂²", 30, OPT))
                    .arrange(DOWN, buff=0.32), color=ACC, buff=0.4)
        fit(rec, 12.0).move_to(0.2 * DOWN)
        self.beat("cc_recap")
        self.play(FadeOut(self.others(head)), run_time=0.6)
        self.play(FadeIn(rec[0]), FadeIn(rec[1][0], shift=0.1 * UP), run_time=0.7)
        self.cue("The averaged field")
        self.play(FadeIn(rec[1][1], shift=0.1 * UP), run_time=0.6)
        self.cue("It never costs")
        self.play(FadeIn(rec[1][2], shift=0.1 * UP), run_time=0.6)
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
        dfn = VGroup(T("score", 34, SCORE), M(r"= \nabla \log \rho", 42), M(r"= \frac{\nabla \rho}{\rho}", 42)) \
            .arrange(RIGHT, buff=0.18).move_to([RX2, 1.9, 0])
        dn = VGroup(T("an arrow pointing towards", 26, SCORE), T("higher density", 26, SCORE)) \
            .arrange(DOWN, buff=0.1).next_to(dfn, DOWN, buff=0.3)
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
        pl = M(r"\log \rho", 34).move_to(Pl.p(3.0, -1.6))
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
        tb = VGroup(T("two separated bumps:", 28),
                    VGroup(T("arrows point to the bump", 26, SCORE), T("on their side", 26, SCORE)).arrange(DOWN, buff=0.1),
                    T("sign change in the valley", 26, ACC)).arrange(DOWN, buff=0.3).move_to([RX2, -0.2, 0])
        self.beat("sc_twobumps")
        self.play(FadeOut(VGroup(par, pl, mu_l, mu, g1, g1n, g2, g3, arr2)), run_time=0.6)
        self.play(ReplacementTransform(dens2, dens3), run_time=0.7)
        self.play(LaggedStart(*[GrowArrow(a) for a in arr3], lag_ratio=0.1), FadeIn(tb[0]), FadeIn(tb[1]),
                  run_time=1.1)
        self.cue("changes sign")
        self.play(Create(val), FadeIn(vl), FadeIn(tb[2]), run_time=0.6)
        self.end()


# ================================================================== S24
class S24_Tweedie(Beat):
    def construct(self):
        head = self.section("7", "Diffusion models")
        self.add(head)
        sig = 0.5                                           # the example of compute.py (Tweedie)
        Pd = Plane(-2.6, 2.6, 0, 0.5, -6.3, 0.5, 0.75, 2.55)        # noisy density
        Pq = Plane(-2.6, 2.6, -1.25, 1.25, -6.3, 0.5, -3.35, -0.45)  # denoiser
        ys = np.linspace(-2.6, 2.6, 300)
        bell = lambda y, s: gauss(y, s, sig)
        rhoY = lambda y: 0.5 * bell(y, -1) + 0.5 * bell(y, 1)
        CX = 4.15                                           # column centre (x from 1.5 to 6.8)

        # ---- tw_setup: Y = S + sigma noise
        ax = axis_line(Pd, 0, (-2, -1, 0, 1, 2))
        yl = M("y", 30, MUTED).next_to(Pd.p(2.6, 0), RIGHT, buff=0.12)
        stems = VGroup(*[VGroup(Line(Pd.p(s, 0), Pd.p(s, 0.25), color=TGT, stroke_width=5),
                                Dot(Pd.p(s, 0.25), color=TGT, radius=0.08)) for s in (-1, 1)])
        sl = T("clean values", 24, TGT).move_to(Pd.p(0, 0.47))
        dens = Pd.density(ys, rhoY(ys), 0, Pd.sy(1), FLOW, fill=0.25)
        dl = M(r"\rho_Y", 36, FLOW).move_to(Pd.p(-2.15, 0.25))
        c1 = M(r"Y = S + \sigma\cdot\text{noise}", 40).move_to([CX, 2.35, 0])
        c2 = VGroup(T("S: the clean signal", 24, TGT), T("noise: standard Gaussian,", 24, SRC),
                    T("independent of S", 24, SRC)).arrange(DOWN, buff=0.1).move_to([CX, 1.2, 0])
        self.beat("tw_setup")
        self.play(FadeIn(ax), FadeIn(yl), run_time=0.5)
        self.cue("Take a clean")
        self.play(FadeIn(stems), FadeIn(sl), run_time=0.6)
        self.cue("observe a noisy")
        self.play(FadeIn(c1), FadeIn(dens), FadeIn(dl), stems.animate.set_opacity(0.6), run_time=0.8)
        self.cue("standard Gaussian")
        self.play(FadeIn(c2), run_time=0.6)
        self.sync()

        # ---- tw_q: the denoiser, a conditional expectation
        qax = VGroup(Line(Pq.p(-2.6, 0), Pq.p(2.6, 0), color=DIM, stroke_width=2),
                     Line(Pq.p(-2.6, -1.25), Pq.p(-2.6, 1.25), color=DIM, stroke_width=2))
        for v in (-1, 1):
            qax.add(Line(Pq.p(-2.6, v) + 0.07 * LEFT, Pq.p(-2.6, v) + 0.07 * RIGHT, color=DIM, stroke_width=2))
            qax.add(T(f"{v:+d}".replace("-", "−"), 22, MUTED).next_to(Pq.p(-2.6, v), LEFT, buff=0.12))
        qyl = M("y", 30, MUTED).next_to(Pq.p(2.6, 0), RIGHT, buff=0.12)
        qtl = T("best guess of S", 22, MUTED).next_to(Pq.p(-2.6, 1.25), RIGHT, buff=0.15)
        den = Pq.curve(ys, np.tanh(ys / sig ** 2), color=TGT, sw=4)
        c3 = VGroup(T("denoiser", 28, TGT), M(r"\mathbb{E}[S \mid Y = y]", 38, TGT)).arrange(RIGHT, buff=0.25)
        c3.move_to([CX, 1.45, 0])
        c3n = T("the best guess of S from Y", 24, MUTED).next_to(c3, DOWN, buff=0.18)
        self.beat("tw_q")
        self.play(FadeOut(c2), FadeIn(qax), FadeIn(qyl), FadeIn(qtl), run_time=0.6)
        self.cue("the denoiser", lead=0.8)
        self.play(Create(den), FadeIn(c3), run_time=1.0)
        self.play(FadeIn(c3n), run_time=0.5)
        self.sync()

        # ---- tw_formula: Tweedie's identity
        tw = VGroup(M(r"\mathbb{E}[S \mid Y = y]", 38, TGT), M(r"= y +", 38), M(r"\sigma^2", 38),
                    M(r"\nabla\log\rho_Y(y)", 38, SCORE)).arrange(RIGHT, buff=0.12)
        twb = boxed(fit(tw, 4.85), color=ACC, buff=0.2).move_to([CX, 0.05, 0])
        twl = T("Tweedie's identity (course book)", 24, ACC).next_to(twb, DOWN, buff=0.15)
        diag = DashedLine(Pq.p(-1.25, -1.25), Pq.p(1.25, 1.25), color=MUTED, stroke_width=2)
        dgl = M("y", 28, MUTED).next_to(Pq.p(1.25, 1.25), DOWN, buff=0.1).shift(0.25 * RIGHT)
        pk = VGroup(*[Arrow(Pq.p(y, y), Pq.p(y, np.tanh(y / sig ** 2)), buff=0, color=SCORE, stroke_width=4,
                            tip_length=0.14, max_tip_length_to_length_ratio=0.4)
                      for y in (-0.75, -0.45, -0.15, 0.15, 0.45, 0.75)])
        pkl = T("σ² × score", 24, SCORE).move_to(Pq.p(1.75, -0.55))
        self.beat("tw_formula")
        self.play(FadeIn(twb), FadeIn(twl), run_time=0.8)
        self.cue("the denoiser equals y")
        self.play(Create(diag), FadeIn(dgl), run_time=0.6)
        self.cue("plus sigma squared")
        self.play(LaggedStart(*[GrowArrow(a) for a in pk], lag_ratio=0.1), FadeIn(pkl), run_time=1.0)
        self.sync()

        # ---- tw_example: y = 0.3
        y0 = 0.3
        e1 = VGroup(T("S = −1 or +1, equally likely;", 24), M(r"\sigma = \frac12,\quad \sigma^2 = \frac14", 34)) \
            .arrange(DOWN, buff=0.12).move_to([CX, -1.6, 0])
        mk = DashedLine(Pq.p(y0, -1.25), Pd.p(y0, 0.36), color=ACC, stroke_width=2.5)
        mkl = M("y = 0.3", 28, ACC).next_to(Pq.p(y0, -1.25), DOWN, buff=0.1)
        sc03 = D["tw_score_03"]
        e2 = M(r"\nabla\log\rho_Y(0.3) = " + f2(sc03), 36, SCORE).move_to([CX, -2.62, 0])
        e3 = M(r"0.3 + \tfrac14 \times " + f2(sc03) + " = " + f2(D["tw_denoised_03"]), 38, TGT).move_to([CX, -3.32, 0])
        dot = Dot(Pq.p(y0, D["tw_denoised_03"]), color=ACC, radius=0.08)
        dlab = T(f2(D["tw_denoised_03"]), 24, ACC).next_to(dot, LEFT, buff=0.15)
        self.beat("tw_example")
        self.play(FadeOut(c3n), FadeOut(pk), FadeOut(pkl), run_time=0.5)
        self.play(FadeIn(e1[0]), run_time=0.6)
        self.cue("so sigma squared")
        self.play(FadeIn(e1[1]), run_time=0.5)
        self.cue("At y equal")
        self.play(Create(mk), FadeIn(mkl), run_time=0.6)
        self.cue("the score of the noisy")
        self.play(FadeIn(e2), run_time=0.5)
        self.cue("So the best guess")
        self.play(FadeIn(e3), FadeIn(dot), FadeIn(dlab), run_time=0.7)
        self.sync()

        # ---- tw_check: tanh(y / sigma^2)
        e4 = VGroup(M(r"\tanh\!\big(y/\sigma^2\big) = \tanh\!\big(0.3/\tfrac14\big)", 36, TGT),
                    M(r"= \tanh 1.2 = " + f2(D["tw_tanh_03"]), 36, TGT)).arrange(DOWN, buff=0.15)
        e4n = T("Bayes' rule, directly:", 24, MUTED)
        VGroup(e4n, e4).arrange(DOWN, buff=0.15).move_to([CX, -1.75, 0])
        self.beat("tw_check")
        self.play(FadeOut(e1), FadeOut(e2), run_time=0.5)
        self.play(FadeIn(e4n), run_time=0.5)
        self.cue("of y over sigma")
        self.play(FadeIn(e4[0]), run_time=0.7)
        self.cue("that is, 1.2")
        self.play(FadeIn(e4[1]), run_time=0.6)
        self.cue("Its hyperbolic")
        self.play(Indicate(e4, color=ACC, scale_factor=1.04), Indicate(e3, color=ACC, scale_factor=1.04), run_time=1.0)
        self.sync()

        # ---- tw_why: a weighted sum of bells; the slope of one bell
        lower = VGroup(qax, qyl, qtl, den, diag, dgl, mk, mkl, dot, dlab, e3, e4, e4n)
        wb = VGroup(*[DashedVMobject(Pd.curve(ys, 0.5 * bell(ys, s), color=ACC, sw=2.5), num_dashes=60)
                      for s in (-1, 1)])
        wbl = VGroup(T("½ × bell at s = −1", 22, ACC).move_to(Pd.p(-1.45, 0.47)),
                     T("½ × bell at s = +1", 22, ACC).move_to(Pd.p(1.45, 0.47)))
        mk2 = DashedLine(Pd.p(y0, 0), Pd.p(y0, 0.4), color=ACC, stroke_width=2)

        def tangent(s, h):
            f0 = 0.5 * bell(y0, s)
            sl_ = f0 * (s - y0) / sig ** 2
            return VGroup(Line(Pd.p(y0 - h, f0 - h * sl_), Pd.p(y0 + h, f0 + h * sl_), color=ACC, stroke_width=4),
                          Dot(Pd.p(y0, f0), color=ACC, radius=0.06))
        tans = VGroup(tangent(-1, 0.2), tangent(1, 0.4))
        W1 = VGroup(M(r"\rho_Y(y) = \sum_s P(S{=}s)\;\text{bell}_s(y)", 38),
                    T("a weighted sum of bells", 24, MUTED)).arrange(RIGHT, buff=0.5)
        W2 = VGroup(M(r"\nabla\,\text{bell}_s(y) = \frac{s - y}{\sigma^2}\;\text{bell}_s(y)", 38),
                    T("slope of the bell centred at s", 24, MUTED)).arrange(RIGHT, buff=0.5)
        W1.move_to([-0.6, -0.9, 0])
        W2.move_to([-0.6, -2.3, 0]).align_to(W1, LEFT)
        self.beat("tw_why")
        self.play(FadeOut(lower), FadeOut(sl), FadeOut(c3), run_time=0.6)
        self.play(twb.animate.move_to([CX, 1.35, 0]), FadeOut(twl), run_time=0.5)
        self.cue("a weighted sum")
        self.play(Create(wb), FadeIn(wbl), FadeIn(W1), stems.animate.set_opacity(0.3), run_time=0.9)
        self.cue("The slope")
        self.play(Create(mk2), FadeIn(tans), FadeIn(W2), run_time=0.8)
        self.sync()

        # ---- tw_why2: add up, divide by the density, Bayes
        W3a = M(r"\nabla\log\rho_Y(y) = \frac{\nabla\rho_Y(y)}{\rho_Y(y)} = \sum_s \frac{s-y}{\sigma^2}\;", 36)
        W3b = M(r"\frac{P(S{=}s)\,\text{bell}_s(y)}{\rho_Y(y)}", 36)
        W3 = VGroup(W3a, W3b).arrange(RIGHT, buff=0.1).move_to([-0.4, -0.85, 0])
        bb3 = Brace(W3b, DOWN, buff=0.1, color=ACC)
        bl3 = VGroup(M(r"P(S = s \mid Y = y)", 32, ACC), T("Bayes' rule", 24, ACC)).arrange(RIGHT, buff=0.3)
        bl3.next_to(bb3, DOWN, buff=0.1)
        W5 = M(r"\nabla\log\rho_Y(y) = \frac{\mathbb{E}[S \mid Y = y] - y}{\sigma^2}", 38).move_to([-2.6, -3.0, 0])
        fin = tag("σ² × score = denoiser − y", ACC, size=26).next_to(W5, RIGHT, buff=0.6)
        self.beat("tw_why2")
        self.play(FadeOut(W1), FadeOut(W2), run_time=0.5)
        self.play(FadeIn(W3a), run_time=0.7)
        self.cue("Each weighted bell")
        self.play(FadeIn(W3b), run_time=0.5)
        self.cue("is the chance")
        self.play(GrowFromCenter(bb3), FadeIn(bl3), run_time=0.7)
        self.cue("So we get")
        self.play(FadeIn(W5), run_time=0.7)
        self.cue("That is the score")
        self.play(FadeIn(fin, scale=1.1), run_time=0.5)
        self.end()


# ================================================================== S25
class S25_ScoreVelocity(Beat):
    def construct(self):
        head = self.section("7", "Diffusion models")
        self.add(head)

        # ---- sv_apply: clean signal t X_1, sigma = 1 - t
        r2 = VGroup(M("X_t", 46), M("=", 46), M(r"t\,X_1", 46, TGT), M("+", 46), M("(1-t)", 46, ACC),
                    M(r"\,X_0", 46, SRC)).arrange(RIGHT, buff=0.35).move_to([0.9, 0.1, 0])
        r1 = VGroup(M("Y", 46), M("=", 46), M("S", 46, TGT), M("+", 46), M(r"\sigma\ \cdot", 46, ACC),
                    M(r"\text{noise}", 46, SRC))
        for a, b in zip(r1, r2):
            a.move_to([b.get_x(), 1.5, 0])
        l1 = T("Tweedie", 26, MUTED).move_to([-4.6, 1.5, 0])
        l2 = T("flow matching", 26, MUTED).move_to([-4.6, 0.1, 0])
        b1 = Brace(r2[2], DOWN, buff=0.15, color=TGT)
        b1l = M(r"S = t\,X_1", 36, TGT).next_to(b1, DOWN, buff=0.12)
        b2 = Brace(r2[4], DOWN, buff=0.15, color=ACC)
        b2l = M(r"\sigma = 1 - t", 36, ACC).next_to(b2, DOWN, buff=0.12)
        cap = T("noise X₀: standard Gaussian, independent of the data", 26, SRC).move_to([0, -2.4, 0])
        self.beat("sv_apply")
        self.play(FadeIn(l1), FadeIn(r1), run_time=0.7)
        self.cue("with standard Gaussian")
        self.play(FadeIn(cap), run_time=0.6)
        self.cue("X t is t times")
        self.play(FadeIn(l2), FadeIn(r2), run_time=0.7)
        self.cue("So the clean signal")
        self.play(GrowFromCenter(b1), FadeIn(b1l), run_time=0.6)
        self.cue("and sigma is")
        self.play(GrowFromCenter(b2), FadeIn(b2l), run_time=0.6)
        self.sync()

        # ---- sv_formula: v = x/t + (1-t)/t score
        summ = M(r"S = t\,X_1,\quad \sigma = 1 - t", 32, MUTED).to_corner(UR, buff=0.5)
        L1 = VGroup(T("second form:", 24, MUTED),
                    M(r"v_t(x) = \frac{\mathbb{E}[X_1 \mid X_t = x] - x}{1 - t}", 38)).arrange(RIGHT, buff=0.35)
        L2a = VGroup(M(r"\mathbb{E}[X_1 \mid X_t = x] =", 36), M(r"\frac{\text{denoiser}}{t}", 36, TGT)) \
            .arrange(RIGHT, buff=0.15)
        L2b = VGroup(M(r"\text{denoiser}", 36, TGT), M(r"= x + (1-t)^2", 36), M(r"\nabla\log\rho_t(x)", 36, SCORE),
                     T("(Tweedie)", 24, MUTED)).arrange(RIGHT, buff=0.15)
        L3 = boxed(VGroup(M(r"v_t(x) = \frac{x}{t} +", 44, FLOW), M(r"\frac{1-t}{t}", 44),
                          M(r"\nabla\log\rho_t(x)", 44, SCORE)).arrange(RIGHT, buff=0.15), color=ACC, buff=0.25)
        L1.move_to([0, 1.55, 0])
        L2a.move_to([0, 0.35, 0])
        L2b.move_to([0, -0.55, 0])
        L3.move_to([0, -2.1, 0])
        alg = T("a few lines of algebra", 24, MUTED).next_to(L3, UP, buff=0.15)
        self.beat("sv_formula")
        self.play(FadeOut(VGroup(l1, l2, r1, r2, b1, b1l, b2, b2l, cap)), FadeIn(summ), run_time=0.6)
        self.play(FadeIn(L1), run_time=0.7)
        self.cue("Here the expected")
        self.play(FadeIn(L2a), run_time=0.6)
        self.play(FadeIn(L2b), run_time=0.6)
        self.cue("A few lines")
        self.play(FadeIn(alg), FadeIn(L3), run_time=0.8)
        self.sync()

        # ---- sv_check: two points, t = 1/2, x = 0.2
        k1 = T("two points ±1, at time t = ½ and place x = 0.2:", 26).move_to([0, -0.2, 0])
        k2 = VGroup(M(r"\frac{x}{t} = 0.4,", 38), M(r"\frac{1-t}{t} = 1,", 38),
                    M(r"\nabla\log\rho_t(0.2) = " + f2(D["sv_score"]), 38, SCORE)).arrange(RIGHT, buff=0.45)
        k2.move_to([0, -1.25, 0])
        k3 = VGroup(M(r"v = 0.4 + (" + f2(D["sv_score"]) + ") = " + f2(D["sv_velocity"]), 40, FLOW),
                    T(f"as in chapter 6: {f2(D['ta_v_05_02'])}", 24, MUTED)).arrange(RIGHT, buff=0.5)
        k3.move_to([0, -2.5, 0])
        self.beat("sv_check")
        self.play(FadeOut(VGroup(L1, L2a, L2b, alg)), L3.animate.move_to([0, 1.4, 0]), run_time=0.7)
        self.play(FadeIn(k1), run_time=0.5)
        self.cue("The fraction is 1")
        self.play(FadeIn(k2[0]), FadeIn(k2[1]), run_time=0.6)
        self.cue("the score there")
        self.play(FadeIn(k2[2]), run_time=0.5)
        self.cue("so the field")
        self.play(FadeIn(k3[0]), run_time=0.6)
        self.cue("as before")
        self.play(FadeIn(k3[1]), run_time=0.5)
        self.sync()

        # ---- sv_same: three faces of the same information
        nd = boxed(T("denoiser", 32, TGT), color=TGT, buff=0.25).move_to([-4.0, 1.2, 0])
        ns = boxed(T("score", 32, SCORE), color=SCORE, buff=0.25).move_to([4.0, 1.2, 0])
        nv = boxed(T("velocity", 32, FLOW), color=FLOW, buff=0.25).move_to([0, -1.4, 0])
        e_ds = DoubleArrow(nd.get_right(), ns.get_left(), buff=0.15, color=MUTED, stroke_width=3, tip_length=0.2)
        e_dsl = T("Tweedie", 24, MUTED).next_to(e_ds, UP, buff=0.12)
        e_sv = DoubleArrow(ns.get_bottom(), nv.get_right(), buff=0.15, color=MUTED, stroke_width=3, tip_length=0.2)
        e_svl = M(r"v = \frac{x}{t} + \frac{1-t}{t}\,\text{score}", 36, MUTED).move_to(e_sv.get_center() + [2.1, -0.75, 0])
        e_dv = DoubleArrow(nd.get_bottom(), nv.get_left(), buff=0.15, color=MUTED, stroke_width=3, tip_length=0.2)
        e_dvl = M(r"v = \frac{\text{denoiser}/t - x}{1 - t}", 36, MUTED).move_to(e_dv.get_center() + [-2.1, -0.75, 0])
        s1 = T("learn one, and you have the other two", 28, ACC).move_to([0, -2.75, 0])
        s2 = T("diffusion models learn the score, or the denoiser", 26).move_to([0, -3.35, 0])
        self.beat("sv_same")
        self.play(FadeOut(VGroup(L3, k1, k2, k3, summ)), run_time=0.6)
        self.play(FadeIn(nd), FadeIn(ns), FadeIn(nv), run_time=0.7)
        self.play(GrowFromCenter(e_ds), FadeIn(e_dsl), GrowFromCenter(e_sv), FadeIn(e_svl),
                  GrowFromCenter(e_dv), FadeIn(e_dvl), run_time=0.9)
        self.cue("Learn one")
        self.play(FadeIn(s1), run_time=0.6)
        self.cue("Diffusion models learn")
        self.play(FadeIn(s2), run_time=0.6)
        self.sync()

        # ---- sv_gradient: the field is a gradient
        G = VGroup(M(r"v_t = \nabla\Big(", 44, FLOW), M(r"\frac{|x|^2}{2t}", 44, FLOW), M("+", 44, FLOW),
                   M(r"\frac{1-t}{t}", 44, FLOW), M(r"\log\rho_t", 44, SCORE), M(r"\Big)", 44, FLOW)) \
            .arrange(RIGHT, buff=0.12).move_to([0, 1.7, 0])
        gb1 = Brace(G[1], DOWN, buff=0.1, color=MUTED)
        gb1l = M(r"\nabla = x/t", 32, MUTED).next_to(gb1, DOWN, buff=0.08)
        gb2 = Brace(G[4], DOWN, buff=0.1, color=MUTED)
        gb2l = M(r"\nabla = \text{score}", 32, MUTED).next_to(gb2, DOWN, buff=0.08)
        H1 = VGroup(T("part 1: for given densities, the cheapest velocity is a gradient", 26),
                    T("so this field is the cheapest velocity for its own densities", 26, FLOW)) \
            .arrange(DOWN, buff=0.15).move_to([0, -0.5, 0])
        H2 = VGroup(T("but those densities are not the cheapest path:", 26, BAD),
                    T(f"action {D['fm_action']:.2f}, not {D['re_W2sq']:.0f}", 26, BAD)).arrange(DOWN, buff=0.12)
        H2.move_to([0, -1.95, 0])
        H3 = tag("uses round Gaussian noise, independent of the data", ACC, size=24).move_to([0, -3.2, 0])
        self.beat("sv_gradient")
        self.play(FadeOut(VGroup(nd, ns, nv, e_ds, e_dsl, e_sv, e_svl, e_dv, e_dvl, s1, s2)), run_time=0.6)
        self.play(FadeIn(G), run_time=0.7)
        self.cue("x over t is")
        self.play(GrowFromCenter(gb1), FadeIn(gb1l), run_time=0.5)
        self.cue("and the score is")
        self.play(GrowFromCenter(gb2), FadeIn(gb2l), run_time=0.5)
        self.cue("So by the least")
        self.play(FadeIn(H1[0]), run_time=0.6)
        self.cue("it is the cheapest")
        self.play(FadeIn(H1[1]), run_time=0.6)
        self.cue("But those densities")
        self.play(FadeIn(H2), run_time=0.6)
        self.cue("The argument uses")
        self.play(FadeIn(H3), run_time=0.6)
        self.end()


# ================================================================== S26
YS2, WS2 = np.array([-2.0, 1.0]), np.array([0.3, 0.7])      # the data of the sampling chapter (compute.py)


def ode_path(x0):
    """Trajectory of the flow (straight schedule) from x0, for the data 30% at -2, 70% at +1 (as compute.py)."""
    t, x, rec_t, rec = 0.0, float(x0), [0.0], [float(x0)]
    while t < 0.999:
        dt = min(2e-3, 0.03 * (1 - t) ** 2, 0.999 - t)
        lw = np.log(WS2) - 0.5 * (x - t * YS2) ** 2 / (1 - t) ** 2
        w = np.exp(lw - lw.max())
        w /= w.sum()
        x = x + dt * (w @ YS2 - x) / (1 - t)
        t += dt
        if t - rec_t[-1] > 0.004 or t >= 0.999:
            rec_t.append(t)
            rec.append(x)
    return np.array(rec_t), np.array(rec)


def atom_frame(P, bell_scale=1.4):
    """A space-time diagram for the sampling chapter: noise bell below t = 0, the two atoms above t = 1."""
    xs = np.linspace(P.x0, P.x1, 200)
    base = axis_line(P, 0, (-2, -1, 0, 1, 2))
    top = P.hline(1)
    t0 = T("t = 0", 22, MUTED).next_to(P.p(P.x0, 0), LEFT, buff=0.15)
    t1 = T("t = 1", 22, MUTED).next_to(P.p(P.x0, 1), LEFT, buff=0.15)
    bell = P.density(xs, gauss(xs, 0, 1), 0, bell_scale, SRC, down=True)
    atoms = VGroup()
    for y, w, lab in ((-2, 0.3, "30%"), (1, 0.7, "70%")):
        st = Line(P.p(y, 1), P.p(y, 1) + w * UP, color=TGT, stroke_width=6)
        atoms.add(VGroup(st, T(lab, 22, TGT).next_to(st, UP, buff=0.1)))
    return VGroup(base, top, t0, t1), bell, atoms


def traj_curves(P, t, X, color=FLOW, sw=2.5):
    return VGroup(*[P.curve(X[:, i], t, color=color, sw=sw) for i in range(X.shape[1])])


class S26_Sampling(Beat):
    def construct(self):
        head = self.section("7", "Diffusion models")
        self.add(head)
        PL = Plane(-3.2, 2.6, 0, 1, -5.7, -0.9, -1.5, 1.2)
        PR = Plane(-3.2, 2.6, 0, 1, 1.5, 6.3, -1.5, 1.2)
        zs = load_npz("schedules.npz")
        ts = zs["t"]
        ts_k, lin, vp = ts, zs["linear"], zs["vp"]
        zd = load_npz("sde.npz")
        td, pd_ = zd["t"], zd["paths"]

        # ---- smp_ode: the data, then the deterministic sampler
        dlab = T("data: 30% at −2, 70% at +1", 26, TGT).to_corner(UR, buff=0.45)
        fL, bL, aL = atom_frame(PL)
        ttlL = T("1 · follow the velocity (ODE)", 26).move_to([PL.p(-0.3, 0)[0], 2.6, 0])
        odeL = traj_curves(PL, ts_k, lin)
        o1 = VGroup(T("no randomness: one destination", 24, FLOW),
                    T("per noise point, a transport map", 24, FLOW)).arrange(DOWN, buff=0.1)
        o1.move_to([PL.p(-0.3, 0)[0], -2.95, 0])
        self.beat("smp_ode")
        self.cue("We show them", lead=0.5)
        self.play(FadeIn(fL), FadeIn(bL), run_time=0.6)
        self.cue("30% at minus 2", lead=0.6)
        self.play(FadeIn(dlab), FadeIn(aL), run_time=0.6)
        self.cue("The first way")
        self.play(FadeIn(ttlL), LaggedStart(*[Create(c) for c in odeL], lag_ratio=0.05), run_time=1.6)
        self.cue("Each noise point")
        self.play(FadeIn(o1), run_time=0.6)
        self.sync()

        # ---- smp_sde: random kicks spread the mass, against the score
        fR, bR, aR = atom_frame(PR)
        ttlR = T("2 · add random kicks (SDE)", 26).move_to([PR.p(-0.3, 0)[0], 2.6, 0])
        sdeR = VGroup(*[PR.curve(pd_[:, i], td, color=FLOW, sw=2) for i in range(6, 12)])
        Pm = Plane(-3, 3, 0, 0.42, 2.2, 6.2, -3.5, -2.55)
        xm = np.linspace(-3, 3, 150)
        bump = VGroup(Pm.density(xm, gauss(xm, 0, 1), 0, Pm.sy(1), FLOW, fill=0.2), Pm.hline(0))
        XM = np.array([-2.3, -1.5, -0.7, 0.7, 1.5, 2.3])
        spread = VGroup(*[Arrow(Pm.p(x, 0.06), Pm.p(x, 0.06) + 0.32 * x * RIGHT, buff=0, color=INK, stroke_width=4,
                                tip_length=0.13, max_tip_length_to_length_ratio=0.45) for x in XM])
        s1 = VGroup(T("kicks spread the mass out, as heat spreads:", 24),
                    T("from dense to sparse, against the score", 24)).arrange(DOWN, buff=0.1)
        s1.move_to([-2.4, -2.95, 0])
        self.beat("smp_sde")
        self.play(FadeOut(o1), FadeIn(fR), FadeIn(bR), FadeIn(aR), FadeIn(ttlR), run_time=0.7)
        self.play(LaggedStart(*[Create(c) for c in sdeR], lag_ratio=0.15), run_time=2.0)
        self.cue("On average")
        self.play(FadeIn(bump), run_time=0.5)
        self.play(LaggedStart(*[GrowArrow(a) for a in spread], lag_ratio=0.08), FadeIn(s1[0]), run_time=0.9)
        self.cue("as if mass")
        self.play(FadeIn(s1[1]), run_time=0.6)
        self.sync()

        # ---- smp_fix: a push along the score; same alpha_t
        push = VGroup(*[Arrow(Pm.p(x, 0.17) + 0.32 * x * RIGHT, Pm.p(x, 0.17), buff=0, color=SCORE, stroke_width=4,
                              tip_length=0.13, max_tip_length_to_length_ratio=0.45) for x in XM])
        f1 = T("kicks: variance g² per unit of time", 24)
        f2_ = VGroup(T("push:", 24, SCORE), M(r"+\tfrac12\, g^2", 34, SCORE), T("× score", 24, SCORE)).arrange(RIGHT, buff=0.15)
        f3 = VGroup(T("they cancel: the same", 24, FLOW), M(r"\alpha_t", 32, FLOW), T("at every time", 24, FLOW)) \
            .arrange(RIGHT, buff=0.15)
        fx = VGroup(f1, f2_, f3).arrange(DOWN, buff=0.12, aligned_edge=LEFT).move_to([-2.4, -2.95, 0])
        edges = np.linspace(-3.2, 2.6, 30)

        def hist(P, x):
            h, _ = np.histogram(x, bins=edges)
            d = h / (len(x) * (edges[1] - edges[0]))
            return VGroup(*[Rectangle(width=P.sx(edges[1] - edges[0]) * 0.92, height=max(0.9 * v, 0.001),
                                      stroke_width=0, fill_color=FLOW, fill_opacity=0.75)
                            .move_to(P.p(0.5 * (a + b), 0.5), aligned_edge=DOWN)
                            for a, b, v in zip(edges[:-1], edges[1:], d)])
        hL, hR = hist(PL, zd["hist_ode"]), hist(PR, zd["hist_sde"])
        hlines = VGroup(DashedLine(PL.p(-3.2, 0.5), PL.p(2.6, 0.5), color=DIM, stroke_width=1.5),
                        DashedLine(PR.p(-3.2, 0.5), PR.p(2.6, 0.5), color=DIM, stroke_width=1.5))
        self.beat("smp_fix")
        self.play(FadeOut(s1), run_time=0.4)
        self.cue("add an extra push")
        self.play(LaggedStart(*[GrowArrow(a) for a in push], lag_ratio=0.08), run_time=0.8)
        self.cue("if the kicks add")
        self.play(FadeIn(f1), run_time=0.5)
        self.cue("the push is half")
        self.play(FadeIn(f2_), run_time=0.5)
        self.cue("The spreading and")
        self.play(FadeIn(f3), odeL.animate.set_stroke(opacity=0.3), sdeR.animate.set_stroke(opacity=0.3),
                  FadeIn(hlines), run_time=0.6)
        self.play(FadeIn(hL), FadeIn(hR), run_time=0.7)
        self.sync()

        # ---- smp_compare: six runs from the same start
        six = VGroup(*[PR.curve(pd_[:, i], td, color=FLOW, sw=2.5) for i in range(6)])
        st = Dot(PR.p(zd["starts"][0], 0), color=ACC, radius=0.08)
        lands = VGroup(*[Dot(PR.p(pd_[-1, i], td[-1]), color=ACC, radius=0.07) for i in range(6)])
        tO, xO = ode_path(zd["starts"][0])
        one = PL.curve(np.r_[xO, np.round(xO[-1])], np.r_[tO, 1.0], color=ACC, sw=4)
        oneS = Dot(PL.p(zd["starts"][0], 0), color=ACC, radius=0.08)
        c1 = T("same distributions at every time", 26, FLOW)
        c2 = T("kicks: a random destination  ·  no kicks: a fixed map, fewer steps", 24)
        VGroup(c1, c2).arrange(DOWN, buff=0.15).move_to([0, -2.95, 0])
        self.beat("smp_compare")
        self.play(FadeOut(VGroup(fx, bump, spread, push, hL, hR, hlines, sdeR)), run_time=0.6)
        self.play(FadeIn(c1), run_time=0.5)
        self.cue("With kicks")
        self.play(FadeIn(st), run_time=0.4)
        self.play(LaggedStart(*[Create(c) for c in six], lag_ratio=0.12), run_time=2.0)
        self.play(FadeIn(lands), run_time=0.4)
        self.cue("Without kicks")
        self.play(FadeIn(oneS), Create(one), FadeIn(c2), run_time=1.0)
        self.sync()

        # ---- smp_sched: the schedule; straight and cosine weights
        Pw = Plane(0, 1, 0, 1, -5.6, -1.4, -2.5, 1.5)
        wax = VGroup(Line(Pw.p(0, 0), Pw.p(1.06, 0), color=DIM, stroke_width=2),
                     Line(Pw.p(0, 0), Pw.p(0, 1.08), color=DIM, stroke_width=2),
                     T("t", 24, MUTED).next_to(Pw.p(1.06, 0), RIGHT, buff=0.1),
                     T("weight", 22, MUTED).next_to(Pw.p(0, 1.08), UP, buff=0.1),
                     T("0", 22, MUTED).next_to(Pw.p(0, 0), DL, buff=0.08),
                     T("1", 22, MUTED).next_to(Pw.p(1, 0), DOWN, buff=0.12),
                     T("1", 22, MUTED).next_to(Pw.p(0, 1), LEFT, buff=0.12))
        tw_ = np.linspace(0, 1, 60)
        sD = Pw.curve(tw_, tw_, color=TGT, sw=4)
        sN = Pw.curve(tw_, 1 - tw_, color=SRC, sw=4)
        cD = DashedVMobject(Pw.curve(tw_, np.sin(np.pi * tw_ / 2), color=TGT, sw=4), num_dashes=30)
        cN = DashedVMobject(Pw.curve(tw_, np.cos(np.pi * tw_ / 2), color=SRC, sw=4), num_dashes=30)
        wl = VGroup(T("data", 24, TGT).move_to(Pw.p(0.86, 0.55)),
                    T("noise", 24, SRC).move_to(Pw.p(0.15, 0.55)))
        leg = T("solid: straight   ·   dashed: cosine", 24, MUTED).move_to([Pw.p(0.5, 0)[0], -3.2, 0])
        SC = 3.3
        q0 = T("schedule: how fast noise is traded for data", 26).move_to([SC, 2.3, 0])
        q1 = VGroup(T("straight", 28, ACC),
                    VGroup(M(r"X_t =", 38), M(r"t\,X_1", 38, TGT), M("+", 38), M(r"(1-t)\,X_0", 38, SRC))
                    .arrange(RIGHT, buff=0.12)).arrange(DOWN, buff=0.2).move_to([SC, 1.0, 0])
        q2 = VGroup(T("cosine", 28, ACC),
                    VGroup(M(r"X_t =", 38), M(r"\sin\theta\; X_1", 38, TGT), M("+", 38), M(r"\cos\theta\; X_0", 38, SRC))
                    .arrange(RIGHT, buff=0.12),
                    T("the angle θ grows from 0 to 90°", 24, MUTED)).arrange(DOWN, buff=0.2).move_to([SC, -1.0, 0])
        self.beat("smp_sched")
        self.play(FadeOut(Group(*[m for m in self.mobjects if m not in (head, dlab)])), run_time=0.6)
        self.play(FadeIn(q0), FadeIn(wax), run_time=0.6)
        self.cue("Our weights")
        self.play(FadeIn(q1), Create(sD), Create(sN), FadeIn(wl), run_time=1.0)
        self.cue("Diffusion models often")
        self.play(FadeIn(q2), Create(cD), Create(cN), FadeIn(leg), run_time=1.0)
        self.sync()

        # ---- smp_sched2: the trajectories with both schedules
        fL2, bL2, aL2 = atom_frame(PL)
        fR2, bR2, aR2 = atom_frame(PR)
        tl2 = T("straight schedule", 26).move_to(ttlL)
        tr2 = T("cosine schedule", 26).move_to(ttlR)
        linC, vpC = traj_curves(PL, ts_k, lin), traj_curves(PR, ts_k, vp)
        self.beat("smp_sched2")
        self.play(FadeOut(VGroup(wax, sD, sN, cD, cN, wl, leg, q0, q1, q2)), run_time=0.6)
        self.play(FadeIn(VGroup(fL2, bL2, aL2, fR2, bR2, aR2)), run_time=0.6)
        self.cue("With the straight")
        self.play(FadeIn(tl2), LaggedStart(*[Create(c) for c in linC], lag_ratio=0.04), run_time=1.4)
        self.cue("and with the cosine")
        self.play(FadeIn(tr2), LaggedStart(*[Create(c) for c in vpC], lag_ratio=0.04), run_time=1.4)
        self.sync()

        # ---- smp_sched3: the same landing places; the lowest 30% go to -2
        b = D["sch_boundary"]
        bs = f"{b:.3f}".replace("-", "−")

        def low_part(P):
            xx = np.linspace(P.x0, b, 80)
            pts = [P.p(x, 0) + 1.4 * gauss(x, 0, 1) * DOWN for x in xx]
            area = Polygon(P.p(P.x0, 0), *pts, P.p(b, 0), stroke_width=0, fill_color=ACC, fill_opacity=0.55)
            tick = Line(P.p(b, 0) + 0.12 * UP, P.p(b, 0) + 1.4 * gauss(b, 0, 1) * DOWN, color=ACC, stroke_width=3)
            lab = T(bs, 22, ACC).next_to(P.p(b, 0) + 1.4 * gauss(b, 0, 1) * DOWN, DOWN, buff=0.12)
            return VGroup(area, tick, lab)
        lowL, lowR = low_part(PL), low_part(PR)
        low_idx = [i for i, q in enumerate(zs["q"]) if q < b]
        e1 = T("both send the lowest 30% of the noise to −2", 26)
        e2 = T("the schedule changes the trajectories, not the final map", 26, ACC)
        VGroup(e1, e2).arrange(DOWN, buff=0.15).move_to([0, -3.05, 0])
        self.beat("smp_sched3")
        self.cue("On a line")
        self.play(FadeIn(e1), run_time=0.6)
        self.cue("everything below")
        self.play(FadeIn(lowL), FadeIn(lowR), *[linC[i].animate.set_stroke(ACC) for i in low_idx],
                  *[vpC[i].animate.set_stroke(ACC) for i in low_idx], run_time=0.8)
        self.cue("The schedule changes")
        self.play(FadeIn(e2), run_time=0.6)
        self.sync()

        # ---- smp_recap: the chapter in four lines
        rec = boxed(VGroup(T("score: uphill on the density", 30, SCORE),
                           T("Tweedie: denoising ↔ score ↔ velocity", 30),
                           T("flow, or random kicks + score correction", 30, FLOW),
                           T("schedule: paths change, final map does not", 30))
                    .arrange(DOWN, buff=0.32), color=ACC, buff=0.4)
        fit(rec, 12.0).move_to(0.2 * DOWN)
        self.beat("smp_recap")
        self.play(FadeOut(self.others(head)), run_time=0.6)
        self.play(FadeIn(rec[0]), FadeIn(rec[1][0], shift=0.1 * UP), run_time=0.7)
        self.cue("Tweedie's formula")
        self.play(FadeIn(rec[1][1], shift=0.1 * UP), run_time=0.6)
        self.cue("Sampling can follow")
        self.play(FadeIn(rec[1][2], shift=0.1 * UP), run_time=0.6)
        self.cue("The schedule changes")
        self.play(FadeIn(rec[1][3], shift=0.1 * UP), run_time=0.6)
        self.end()


# ================================================================== S27
def grid_lines(half=1.25, step=0.5, color=INK, sw=1.5, opacity=0.55):
    ks = np.arange(-half, half + 1e-9, step)
    g = VGroup(*[Line([k, -half, 0], [k, half, 0]) for k in ks], *[Line([-half, k, 0], [half, k, 0]) for k in ks])
    return g.set_stroke(color, sw, opacity)


def rot(a):
    return np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])


class S27_WhyCare(Beat):
    def construct(self):
        head = self.section("8", "When is the flow map optimal?")

        # ---- opt_title: two different questions
        sub = T("two different questions", 28, MUTED).move_to([0, 2.0, 0])
        r1 = VGroup(T("1   Is the motion the cheapest one?", 30), tag("no, in general", BAD, size=24)) \
            .arrange(RIGHT, buff=0.5)
        r2 = VGroup(T("2   Is the final map the optimal map?", 30), tag("the question now", ACC, size=24)) \
            .arrange(RIGHT, buff=0.5)
        VGroup(r1, r2).arrange(DOWN, buff=0.7, aligned_edge=LEFT).move_to([0, 0.0, 0])
        self.beat("opt_title")
        self.play(FadeIn(head), run_time=0.6)
        self.cue("There are two")
        self.play(FadeIn(sub), run_time=0.5)
        self.cue("Is the motion")
        self.play(FadeIn(r1[0]), run_time=0.6)
        self.cue("We saw")
        self.play(FadeIn(r1[1]), run_time=0.5)
        self.cue("Is the final map")
        self.play(FadeIn(r2[0]), run_time=0.6)
        self.cue("That is the question")
        self.play(FadeIn(r2[1]), run_time=0.5)
        self.sync()

        # ---- opt_care: three reasons
        def card(icon, lines, color):
            body = VGroup(icon, para(lines, size=26, align=ORIGIN)).arrange(DOWN, buff=0.4)
            fr = RoundedRectangle(width=3.9, height=4.0, corner_radius=0.15, color=color, stroke_width=1.5)
            return VGroup(fr, body.move_to(fr))
        ic1 = VGroup(*[VGroup(Dot([-0.9, y, 0], color=SRC, radius=0.08), Dot([0.9, y + 0.15, 0], color=TGT, radius=0.08),
                              Arrow([-0.8, y, 0], [0.8, y + 0.15, 0], buff=0, color=OPT, stroke_width=3, tip_length=0.15))
                       for y in (-0.5, 0.0, 0.5)])
        ic2 = VGroup(*[Line([-0.9 + d, -0.6, 0], [0.3 + d, 0.6, 0], color=OPT, stroke_width=3) for d in (0, 0.3, 0.6)])
        rng = np.random.default_rng(3)
        px = rng.uniform(-1, 1, 30)
        ic3 = VGroup(*[Dot([x, 0.5 * np.sin(2 * x) + rng.normal(0, 0.18), 0], color=PAIR, radius=0.04) for x in px],
                     ParametricFunction(lambda u: np.array([u, 0.5 * np.sin(2 * u), 0]), t_range=[-1.1, 1.1],
                                        color=FLOW, stroke_width=4))
        cards = VGroup(card(ic1, ["least motion", "of the noise"], OPT),
                       card(ic2, ["optimal pairs:", "straight motion,", "one-step sampling"], OPT),
                       card(ic3, ["what the regression", "really computes"], FLOW)).arrange(RIGHT, buff=0.35)
        cards.move_to([0, -0.5, 0])
        self.beat("opt_care")
        self.play(FadeOut(VGroup(sub, r1, r2)), run_time=0.5)
        self.cue("The optimal map moves")
        self.play(FadeIn(cards[0], shift=0.1 * UP), run_time=0.6)
        self.cue("Training on optimal")
        self.play(FadeIn(cards[1], shift=0.1 * UP), run_time=0.6)
        self.cue("And knowing")
        self.play(FadeIn(cards[2], shift=0.1 * UP), run_time=0.6)
        self.sync()

        # ---- opt_test: Brenier's theorem
        bt = tag("Brenier's theorem, Lecture 1", ACC, size=24).move_to([-2.6, 2.0, 0])
        e0 = VGroup(T("when α₀ has a density, a map T", 26), T("that pushes α₀ onto α₁ is:", 26)) \
            .arrange(DOWN, buff=0.1).move_to([-2.6, 0.9, 0])
        e1 = VGroup(T("optimal", 32, OPT), M(r"\iff", 44), M(r"T = \nabla(\text{convex function})", 42)) \
            .arrange(RIGHT, buff=0.3).move_to([-2.6, -0.4, 0])
        Bw = Plane(-1.5, 1.5, 0, 2.4, 2.6, 6.4, -2.0, 1.2)
        ub = np.linspace(-1.5, 1.5, 60)
        bowl = Bw.curve(ub, ub ** 2, color=OPT, sw=4)
        bl = T("a convex function: a bowl", 26, OPT).next_to(Bw.p(0, 0), DOWN, buff=0.35)
        self.beat("opt_test")
        self.play(FadeOut(cards), run_time=0.5)
        self.cue("Brenier's theorem")
        self.play(FadeIn(bt), run_time=0.5)
        self.cue("when alpha zero")
        self.play(FadeIn(e0), run_time=0.6)
        self.cue("is optimal exactly")
        self.play(FadeIn(e1), run_time=0.7)
        self.cue("a bowl")
        self.play(Create(bowl), FadeIn(bl), run_time=0.8)
        self.sync()

        # ---- opt_matrix: a linear map x -> A x
        Am = M(r"A = \begin{pmatrix} a & b \\ c & d \end{pmatrix}", 44).move_to([-3.6, 1.6, 0])
        Ax = M(r"x \mapsto A x = \begin{pmatrix} a\,x_1 + b\,x_2 \\ c\,x_1 + d\,x_2 \end{pmatrix}", 42)
        Ax.move_to([-3.2, -0.5, 0])
        rl1 = T("row 1 · x", 24, MUTED).next_to(Ax, RIGHT, buff=0.3).shift(0.3 * UP)
        rl2 = T("row 2 · x", 24, MUTED).next_to(Ax, RIGHT, buff=0.3).shift(0.3 * DOWN)
        GC = np.array([4.1, -0.3, 0])
        Apic = np.array([[1.0, 0.55], [0.2, 0.85]])         # a pictorial matrix (not displayed)
        grid = grid_lines(1.5, 0.5).move_to(GC)
        cell = Square(0.5, stroke_width=0, fill_color=ACC, fill_opacity=0.45).move_to(GC + np.array([0.25, 0.25, 0]))
        gl = T("a square grid → a grid of parallelograms", 24, MUTED).move_to([GC[0] - 0.4, -2.9, 0])
        self.beat("opt_matrix")
        self.play(FadeOut(VGroup(bt, e1, e0, bowl, bl)), run_time=0.5)
        self.cue("four numbers")
        self.play(FadeIn(Am), run_time=0.6)
        self.cue("It sends a point")
        self.play(FadeIn(Ax), run_time=0.7)
        self.cue("Its first coordinate")
        self.play(FadeIn(rl1), run_time=0.5)
        self.cue("its second coordinate")
        self.play(FadeIn(rl2), run_time=0.5)
        self.cue("It turns a square")
        self.play(FadeIn(grid), FadeIn(cell), run_time=0.5)
        M3 = np.eye(3)
        M3[:2, :2] = Apic
        self.play(grid.animate.apply_matrix(M3, about_point=GC), cell.animate.apply_matrix(M3, about_point=GC),
                  FadeIn(gl), run_time=self.rt(1.5, keep=0.0, lo=0.8))
        self.sync()

        # ---- opt_sym: symmetric = stretch along perpendicular axes; not symmetric = a twist
        th = np.pi / 6
        S = rot(th) @ np.diag([1.45, 0.6]) @ rot(-th)
        N = rot(0.6) @ S
        cL, cR = np.array([-3.5, -0.7, 0]), np.array([3.5, -0.7, 0])

        def panel(c, Mx, col):
            g = grid_lines(1.2, 0.4).move_to(c)
            circ = Circle(radius=1.05, color=INK, stroke_width=2).move_to(c)
            u1, u2 = np.array([np.cos(th), np.sin(th), 0]), np.array([-np.sin(th), np.cos(th), 0])
            axes0 = VGroup(DashedLine(c - 1.75 * u1, c + 1.75 * u1, color=MUTED, stroke_width=2),
                           DashedLine(c - 1.75 * u2, c + 1.75 * u2, color=MUTED, stroke_width=2))
            d1 = VGroup(Line(c - 1.05 * u1, c + 1.05 * u1, color=col, stroke_width=5),
                        Line(c - 1.05 * u2, c + 1.05 * u2, color=col, stroke_width=5))
            M3 = np.eye(3)
            M3[:2, :2] = Mx
            return g, circ, axes0, d1, M3
        gL, ciL, a0L, dL, ML = panel(cL, S, OPT)
        gR, ciR, a0R, dR, MR = panel(cR, N, BAD)
        tL = VGroup(T("symmetric: b = c", 28, OPT), T("stretch along two perpendicular axes", 24)).arrange(DOWN, buff=0.12)
        tL.move_to([cL[0], 2.15, 0])
        tR = VGroup(T("not symmetric: b ≠ c", 28, BAD), T("a twist: a hidden rotation", 24)).arrange(DOWN, buff=0.12)
        tR.move_to([cR[0], 2.15, 0])
        tw = CurvedArrow(cR + 1.85 * np.array([np.cos(th), np.sin(th), 0]),
                         cR + 1.85 * np.array([np.cos(th + 0.6), np.sin(th + 0.6), 0]), color=ACC, stroke_width=4,
                         tip_length=0.2)
        self.beat("opt_sym")
        self.play(FadeOut(VGroup(Am, Ax, rl1, rl2, grid, cell, gl)), run_time=0.5)
        self.play(FadeIn(tL[0]), FadeIn(VGroup(gL, ciL, a0L, dL)), run_time=0.7)
        self.cue("A symmetric matrix")
        self.play(FadeIn(tL[1]), *[m.animate.apply_matrix(ML, about_point=cL) for m in (gL, ciL, dL)], run_time=1.4)
        self.cue("A matrix that is not")
        self.play(FadeIn(tR[0]), FadeIn(VGroup(gR, ciR, a0R, dR)), run_time=0.6)
        self.play(*[m.animate.apply_matrix(MR, about_point=cR) for m in (gR, ciR, dR)], run_time=1.2)
        self.play(Create(tw), FadeIn(tR[1]), run_time=0.6)
        self.sync()

        # ---- opt_linear: the test for linear maps
        CXl = 3.4
        l1 = VGroup(M(r"T(x) = A x", 40), T("is optimal", 28, OPT)).arrange(RIGHT, buff=0.25).move_to([CXl, 1.9, 0])
        l2 = VGroup(M(r"\iff", 40), T("A symmetric,", 28), T("stretch factors ≥ 0", 28)).arrange(RIGHT, buff=0.2)
        fit(l2, 6.6).move_to([CXl, 1.05, 0])
        l3 = VGroup(T("the bowl:", 26), M(r"\tfrac12\, x \cdot A x", 40, OPT)).arrange(RIGHT, buff=0.3)
        l3.move_to([CXl, -0.2, 0])
        l4 = M(r"\nabla\big(\tfrac12\, x \cdot A x\big) = A x", 40).move_to([CXl, -1.35, 0])
        l5 = T("only when A is symmetric", 26, ACC).next_to(l4, DOWN, buff=0.2)
        self.beat("opt_linear")
        self.play(FadeOut(VGroup(tR, gR, ciR, a0R, dR, tw)), run_time=0.6)
        self.play(FadeIn(l1), run_time=0.6)
        self.cue("symmetric, with")
        self.play(FadeIn(l2), run_time=0.6)
        self.cue("Then the map")
        self.play(FadeIn(l3), run_time=0.6)
        self.cue("whose gradient")
        self.play(FadeIn(l4), run_time=0.6)
        self.cue("only when")
        self.play(FadeIn(l5), run_time=0.5)
        self.sync()

        # ---- opt_warn: gradients at every time do not make the final map a gradient
        w1 = boxed(VGroup(T("velocity: a gradient", 28, FLOW), T("at every time t", 28, FLOW)).arrange(DOWN, buff=0.12),
                   color=FLOW).move_to([-3.6, 0.6, 0])
        w2 = boxed(VGroup(T("final map:", 28), T("a gradient?", 28)).arrange(DOWN, buff=0.12), color=INK).move_to([3.6, 0.6, 0])
        wa = Arrow(w1.get_right(), w2.get_left(), buff=0.2, color=MUTED, stroke_width=4)
        xc = VGroup(Line(wa.get_center() + 0.3 * UL, wa.get_center() + 0.3 * DR, color=BAD, stroke_width=7),
                    Line(wa.get_center() + 0.3 * UR, wa.get_center() + 0.3 * DL, color=BAD, stroke_width=7))
        wn = T("following gradients one after another need not give a gradient", 26).move_to([0, -1.3, 0])
        wt = tag("test the final map itself", ACC, size=26).move_to([0, -2.3, 0])
        self.beat("opt_warn")
        self.play(FadeOut(Group(*[m for m in self.mobjects if m is not head])), run_time=0.6)
        self.play(FadeIn(w1), run_time=0.6)
        self.cue("That does not")
        self.play(GrowArrow(wa), FadeIn(w2), run_time=0.6)
        self.play(FadeIn(xc, scale=1.3), run_time=0.4)
        self.cue("following gradients")
        self.play(FadeIn(wn), run_time=0.6)
        self.cue("The test must")
        self.play(FadeIn(wt), run_time=0.5)
        self.end()


# ================================================================== S28
class S28_Line(Beat):
    def construct(self):
        head = self.section("8", "When is the flow map optimal?")
        self.add(head)

        # ---- line_always
        big = tag("on a line: always", OPT, size=40).move_to([0, 1.0, 0])
        cond = T("as long as the trajectories never meet before time 1", 28).move_to([0, -0.3, 0])
        ex3 = T("exercise 3 of the sheet", 26, MUTED).move_to([0, -1.1, 0])
        self.beat("line_always")
        self.play(FadeIn(big, scale=1.1), run_time=0.7)
        self.cue("as long as")
        self.play(FadeIn(cond), run_time=0.6)
        self.cue("That is exercise")
        self.play(FadeIn(ex3), run_time=0.5)
        self.sync()

        # ---- line_why: the order is kept, so the map is the optimal one
        Q = Plane(-4, 11, 0, 1, -6.0, 6.0, 0.8, 1.8)
        cols = [SRC, ACC, FLOW, OPT, TGT]
        zs_ = [-1.3, -0.6, 0.0, 0.7, 1.4]
        tq = ValueTracker(0.0)
        base = Q.hline(0, color=DIM)
        pts = VGroup(*[always_redraw(lambda z=z, c=c: Dot(Q.p(4 * tq.get_value() + sig_fm(tq.get_value()) * z, 0),
                                                         radius=0.13, color=c)) for z, c in zip(zs_, cols)])
        nums = VGroup(*[always_redraw(lambda z=z, i=i: T(str(i + 1), 24, MUTED).next_to(
            Q.p(4 * tq.get_value() + sig_fm(tq.get_value()) * z, 0), UP, buff=0.2)) for i, z in enumerate(zs_)])
        y1 = T("the trajectories do not cross: the order is kept", 26).move_to([0, -0.4, 0])
        y2 = T("keeps the order + right target = the optimal map", 28, OPT).move_to([0, -1.2, 0])
        y3 = T("as at the start of part 1", 24, MUTED).move_to([0, -1.85, 0])
        self.beat("line_why")
        self.play(FadeOut(VGroup(big, cond, ex3)), run_time=0.5)
        self.play(FadeIn(base), FadeIn(pts), FadeIn(nums), run_time=0.5)
        self.play(tq.animate.set_value(1.0), FadeIn(y1), run_time=self.rt(2.5, keep=4.0, lo=1.5))
        self.cue("And on a line")
        self.play(FadeIn(y2), run_time=0.6)
        self.cue("as we saw")
        self.play(FadeIn(y3), run_time=0.5)
        self.sync()
        for m in list(pts) + list(nums):
            m.clear_updaters()

        # ---- line_any: two examples
        P1 = Plane(-4, 11, 0, 1, -5.6, -0.8, -1.7, 1.1)
        P2 = Plane(-2.6, 2.6, 0, 1, 1.3, 6.2, -1.7, 1.1)
        a0, a1 = bell_pair(P1, scale=1.4)
        f1 = VGroup(axis_line(P1, 0, (0, 4, 8)), P1.hline(1),
                    T("t = 0", 22, MUTED).next_to(P1.p(-4, 0), LEFT, buff=0.15),
                    T("t = 1", 22, MUTED).next_to(P1.p(-4, 1), LEFT, buff=0.15))
        c1 = VGroup(*[fm_traj(P1, x0) for x0 in XS7])
        za = load_npz("two_atoms.npz")
        xb = np.linspace(-2.6, 2.6, 200)
        b2 = P2.density(xb, gauss(xb, 0, 1), 0, 1.4, SRC, down=True)
        f2_ = VGroup(axis_line(P2, 0, (-1, 0, 1)), P2.hline(1),
                     T("t = 0", 22, MUTED).next_to(P2.p(-2.6, 0), LEFT, buff=0.15),
                     T("t = 1", 22, MUTED).next_to(P2.p(-2.6, 1), LEFT, buff=0.15))
        at2 = VGroup(*[Dot(P2.p(s, 1), color=TGT, radius=0.1) for s in (-1, 1)])
        c2 = VGroup(*[P2.curve(za["x"][:, i], za["t"], color=FLOW, sw=3) for i in range(za["x"].shape[1])])
        h1 = T("running example", 26).move_to([P1.p(3.5, 0)[0], 2.15, 0])
        h2 = T("two points, −1 and +1", 26).move_to([P2.p(0, 0)[0], 2.15, 0])
        m1 = VGroup(T("flow map", 24, FLOW), M(r"x \mapsto 4 + 2x", 32)).arrange(RIGHT, buff=0.2)
        m1.move_to([P1.p(3.5, 0)[0], -2.85, 0])
        m2 = T("flow map: −1 below 0, +1 above", 24, FLOW).move_to([P2.p(0, 0)[0], -2.85, 0])
        top = T("independent pairs, Gaussian noise: the optimal map", 26, OPT).move_to([0, 2.75, 0])
        self.beat("line_any")
        self.play(FadeOut(VGroup(base, pts, nums, y1, y2, y3)), run_time=0.5)
        self.play(FadeIn(top), run_time=0.6)
        self.cue("Examples")
        self.play(FadeIn(VGroup(f1, a0, a1, h1)), LaggedStart(*[Create(c) for c in c1], lag_ratio=0.08),
                  run_time=1.2)
        self.play(FadeIn(m1), run_time=0.5)
        self.cue("and the jump")
        self.play(FadeIn(VGroup(f2_, b2, at2, h2)), LaggedStart(*[Create(c) for c in c2], lag_ratio=0.08),
                  run_time=1.2)
        self.play(FadeIn(m2), run_time=0.5)
        self.sync()

        # ---- line_but: the motion is not the cheapest
        st1 = VGroup(*[DashedLine(P1.p(x0, 0), P1.p(4 + 2 * x0, 1), color=OPT, stroke_width=2) for x0 in XS7])
        st2 = VGroup(*[DashedLine(P2.p(x0, 0), P2.p(np.sign(x0), 1), color=OPT, stroke_width=2)
                       for x0 in za["starts"]])
        k1 = T(f"action {D['fm_action']:.2f} instead of {D['re_W2sq']:.0f}", 26, BAD).move_to([m1.get_x(), -3.4, 0])
        k2 = T(f"action {f2(D['ta_action'])} instead of {f2(D['ta_W2sq'])}", 26, BAD).move_to([m2.get_x(), -3.4, 0])
        fin = T("right destinations, curved trajectories", 28, ACC).move_to(top)
        self.beat("line_but")
        self.play(Create(st1), Create(st2), run_time=0.8)
        self.cue("its action is")
        self.play(FadeIn(k1), run_time=0.5)
        self.cue("and 0.98")
        self.play(FadeIn(k2), run_time=0.5)
        self.cue("Right destinations")
        self.play(FadeOut(top), FadeIn(fin), run_time=0.6)
        self.end()
