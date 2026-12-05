"""Part 1 of the Lecture 4 film, scenes S07 to S14: duality for distributions, c-transforms, summary of part 1.
Every number on screen comes from data/l4.json or data/*.npz (data/compute.py), through l4lib."""

from l4lib import *

THIRD = 1 / 3
ENV = load_npz("envelope.npz")
BELLS = load_npz("bells.npz")


# ---------------------------------------------------------------- the running example on two axes
class Running:
    """Source axis (bottom, orange block on [0, 1]) and target axis (top, blue bars at 0 and 1).
    Scene y is data y (the plane maps x only)."""

    def __init__(self, x0=-5.55, x1=-1.2, ys=-2.55, yt=0.85, bar=1.65):
        self.P = Plane(0.0, 1.0, -4.0, 4.0, x0, x1, -4.0, 4.0)
        self.ys, self.yt, self.bar = ys, yt, bar
        P = self.P
        ext = 0.13
        self.src_axis = VGroup(Line(P.p(-ext, ys), P.p(1 + ext, ys), color=DIM, stroke_width=2))
        for tk, lb in ((0, "0"), (THIRD, "1/3"), (1, "1")):
            pt = P.p(tk, ys)
            self.src_axis.add(Line(pt + 0.07 * UP, pt + 0.07 * DOWN, color=DIM, stroke_width=2))
            self.src_axis.add(T(lb, size=22, color=MUTED).next_to(pt, DOWN, buff=0.12))
        self.tgt_axis = VGroup(Line(P.p(-ext, yt), P.p(1 + ext, yt), color=DIM, stroke_width=2))
        self.block = uniform_block(P, ys, 1.2, color=SRC, fill=0.3)
        self.bars = VGroup(atom(P, 0, yt, bar / 3), atom(P, 1, yt, 2 * bar / 3))
        self.tl = VGroup(T("0", size=22, color=MUTED).next_to(P.p(0, yt), DOWN, buff=0.12).shift(0.25 * LEFT),
                         T("1", size=22, color=MUTED).next_to(P.p(1, yt), DOWN, buff=0.12).shift(0.25 * RIGHT))
        self.la = T("α", size=34, color=SRC).move_to(P.p(-ext, ys) + 0.45 * LEFT + 0.55 * UP)
        self.lb = T("β", size=34, color=TGT).move_to(P.p(-ext, yt) + 0.45 * LEFT + 0.55 * UP)
        self.src = VGroup(self.src_axis, self.block, self.la)
        self.tgt = VGroup(self.tgt_axis, self.bars, self.tl, self.lb)

    def arrows(self):
        P, g = self.P, VGroup()
        for x in (0.06, 0.17, 0.28, 0.42, 0.56, 0.70, 0.84, 0.96):
            y = 0.0 if x < THIRD else 1.0
            g.add(Arrow(P.p(x, self.ys + 1.25), P.p(y, self.yt - 0.05), buff=0, color=PLAN, stroke_width=3,
                        tip_length=0.16, max_stroke_width_to_length_ratio=20))
        return g


def fexample(x):
    return np.minimum(x * x, (x - 1) ** 2 - THIRD)


# ================================================================== S07
class S07_General(RScene):
    def construct(self):
        head = chapter_card(self, 3, "Duality for distributions", "ge_title",
                            header=("3.1", "Distributions, couplings and prices"))

        # a density and atoms
        Pd = Plane(-3, 3, 0, 0.45, -6.2, -1.2, -1.6, 1.6)
        xs = np.linspace(-3, 3, 200)
        dens = 0.6 * gauss(xs, -0.6, 0.7) + 0.4 * gauss(xs, 1.2, 0.6)
        dcurve = Pd.curve(xs, dens, color=SRC, sw=3)
        dax = Pd.hline(0)
        xa, xb = -0.9, 0.4
        msk = (xs >= xa) & (xs <= xb)
        shade = Polygon(Pd.p(xa, 0), *[Pd.p(x, d) for x, d in zip(xs[msk], dens[msk])], Pd.p(xb, 0),
                        stroke_width=0, fill_color=SRC, fill_opacity=0.45)
        sl = T("area = mass between two places", size=22, color=SRC).next_to(Pd.p(0, 0), DOWN, buff=0.3)
        dl = T("a density", size=26, color=SRC).next_to(Pd.p(0, 0.45), UP, buff=0.1)
        Pa = Plane(0, 4, 0, 1, 1.2, 6.0, -1.6, 1.6)
        aax = Pa.hline(0)
        masses = [(0.5, 0.2), (1.6, 0.45), (2.4, 0.1), (3.5, 0.25)]
        ats = VGroup(*[atom(Pa, x, 0, 2.6 * m, color=SRC, width=0.14) for x, m in masses])
        atl = VGroup(*[T(num(m), size=22, color=SRC).next_to(Pa.p(x, -1.6 + 2.6 * m) if False else
                                                                 ats[k], UP, buff=0.1) for k, (x, m) in enumerate(masses)])
        al = T("atoms: point masses", size=26, color=SRC).move_to(Pa.p(2, 1.0) + 0.6 * UP)
        tot = T("total mass 1", size=24, color=MUTED).move_to([0, -2.7, 0])
        names = VGroup(T("source: α", size=28, color=SRC), T("target: β", size=28, color=TGT)) \
            .arrange(RIGHT, buff=1.2).move_to([0, -3.3, 0])
        self.say("ge_dist")
        self.play(Create(dax), Create(dcurve), FadeIn(dl), run_time=1.0)
        self.hold(max(self.dur("ge_dist") * 0.25 - 1.0, 0.3))
        self.play(FadeIn(shade), FadeIn(sl), run_time=0.7)
        self.hold(max(self.dur("ge_dist") * 0.2 - 0.7, 0.3))
        self.play(Create(aax), LaggedStart(*[GrowFromEdge(a, DOWN) for a in ats], lag_ratio=0.2), FadeIn(al),
                  FadeIn(atl), run_time=1.0)
        self.play(FadeIn(tot), run_time=0.4)
        self.hold(max(self.remaining() - 1.0, 0.3))
        self.play(FadeIn(names), run_time=0.5)
        self.sync()

        R = Running()
        la = T("α = uniform on [0, 1]", size=24, color=SRC).next_to(R.block, RIGHT, buff=0.35).shift(0.25 * UP)
        lb = T("β: ⅓ at 0, ⅔ at 1", size=24, color=TGT).next_to(R.bars[1], RIGHT, buff=0.3)
        self.say("ge_running")
        self.play(FadeOut(VGroup(dax, dcurve, dl, shade, sl, aax, ats, atl, al, tot, names)), run_time=0.5)
        self.play(FadeIn(R.src_axis), FadeIn(R.la), GrowFromEdge(R.block, DOWN), run_time=0.8)
        self.play(FadeIn(la), run_time=0.4)
        self.hold(max(self.dur("ge_running") * 0.5 - 1.7, 0.3))
        self.play(FadeIn(R.tgt_axis), FadeIn(R.tl), FadeIn(R.lb),
                  LaggedStart(*[GrowFromEdge(b, DOWN) for b in R.bars], lag_ratio=0.3), run_time=0.9)
        self.play(FadeIn(lb), run_time=0.4)
        self.sync()

        cost = M(r"c(x, y) = (x - y)^2", size=40).move_to([3.7, 2.45, 0])
        w2 = VGroup(T("cheapest cost =", size=26), M(r"W_2^2", size=36)).arrange(RIGHT, buff=0.15)
        w2.next_to(cost, DOWN, buff=0.3)
        self.say("ge_cost")
        self.play(FadeOut(la), FadeOut(lb), run_time=0.3)
        self.play(Write(cost), run_time=1.0)
        self.hold(max(self.remaining() - 2.5, 0.3))
        self.play(FadeIn(w2), run_time=0.6)
        self.sync()

        arr = R.arrows()
        order = T("keeps the mass in order (Lecture 3)", size=24, color=PLAN).move_to([3.7, 0.9, 0])
        self.say("ge_plan")
        self.play(FadeOut(w2), FadeIn(order), run_time=0.5)
        self.hold(max(self.dur("ge_plan") * 0.55 - 0.5, 0.3))
        self.play(LaggedStart(*[GrowArrow(a) for a in arr], lag_ratio=0.1), run_time=1.4)
        self.sync()

        pc = M(r"\int_0^{1/3} x^2\,dx + \int_{1/3}^{1} (1 - x)^2\,dx", size=34).move_to([3.7, -0.3, 0])
        pc2 = M(r"= \tfrac{1}{81} + \tfrac{8}{81} = \tfrac{1}{9}", size=36).next_to(pc, DOWN, buff=0.3)
        pc2.set_color(PLAN)
        Qc = Plane(0, 1, 0, 0.5, 2.3, 5.7, -3.3, -1.85)
        xq1, xq2 = np.linspace(0, THIRD, 30), np.linspace(THIRD, 1, 50)
        axc = VGroup(Line(Qc.p(0, 0), Qc.p(1.04, 0), color=DIM, stroke_width=2),
                     Line(Qc.p(0, 0), Qc.p(0, 0.5), color=DIM, stroke_width=2))
        tkc = VGroup(*[T(lb_, size=20, color=MUTED).next_to(Qc.p(x, 0), DOWN, buff=0.1)
                       for x, lb_ in ((0, "0"), (THIRD, "1/3"), (1, "1"))])
        ylc = T("cost of each arrow", size=22, color=MUTED).next_to(Qc.p(0, 0.45), LEFT, buff=0.15)
        cc1, cc2 = Qc.curve(xq1, xq1 ** 2, color=PLAN, sw=3), Qc.curve(xq2, (1 - xq2) ** 2, color=PLAN, sw=3)
        ac1 = Polygon(Qc.p(0, 0), *[Qc.p(x, x * x) for x in xq1], Qc.p(THIRD, 0), stroke_width=0,
                      fill_color=PLAN, fill_opacity=0.45)
        ac2 = Polygon(Qc.p(THIRD, 0), *[Qc.p(x, (1 - x) ** 2) for x in xq2], Qc.p(1, 0), stroke_width=0,
                      fill_color=PLAN, fill_opacity=0.3)
        lc1 = T("1/81", size=20, color=PLAN).next_to(Qc.p(THIRD / 2, 1 / 9), UP, buff=0.1)
        lc2 = T("8/81", size=20, color=PLAN).move_to(Qc.p(0.55, 0.09))
        self.say("ge_plan_cost")
        self.play(Write(pc), FadeIn(axc), FadeIn(tkc), FadeIn(ylc), run_time=1.2)
        self.play(Create(cc1), FadeIn(ac1), run_time=0.6)
        upto(self, "ge_plan_cost", "plus the integral")
        self.play(Create(cc2), FadeIn(ac2), run_time=0.6)
        upto(self, "ge_plan_cost", "That is 1 over 81")
        self.play(FadeIn(lc1), run_time=0.3)
        self.play(FadeIn(lc2), Write(pc2), run_time=0.9)
        self.sync()
        pcplot = VGroup(axc, tkc, ylc, cc1, cc2, ac1, ac2, lc1, lc2)
        planc = T("cost of the plan: 1/9", size=26, color=PLAN).move_to([3.7, 1.5, 0])

        # the square of pairs: each arrow becomes a point (x, y)
        Q = Plane(-0.15, 1.15, -0.2, 1.2, 1.7, 5.2, -2.75, 0.75)
        sq = Rectangle(width=Q.sx(1.3), height=Q.sy(1.4), color=DIM, stroke_width=2).move_to(Q.p(0.5, 0.5))
        qx = T("x: source", size=22, color=SRC).next_to(sq, DOWN, buff=0.15)
        qy = T("y: target", size=22, color=TGT).next_to(sq, LEFT, buff=0.15).shift(0.3 * UP)
        qt = VGroup(T("0", size=20, color=MUTED).next_to(Q.p(-0.15, 0), LEFT, buff=0.08),
                    T("1", size=20, color=MUTED).next_to(Q.p(-0.15, 1), LEFT, buff=0.08))
        seg0 = Line(Q.p(0, 0), Q.p(THIRD, 0), color=PLAN, stroke_width=8)
        seg1 = Line(Q.p(THIRD, 1), Q.p(1, 1), color=PLAN, stroke_width=8)
        xa = (0.06, 0.17, 0.28, 0.42, 0.56, 0.70, 0.84, 0.96)
        pdots = VGroup(*[Dot(Q.p(x, 0.0 if x < THIRD else 1.0), color=PLAN, radius=0.07) for x in xa])
        strip = Rectangle(width=Q.sx(0.2), height=Q.sy(1.4), stroke_width=0, fill_color=ACC,
                          fill_opacity=0.25).move_to(Q.p(0.6, 0.5))
        strl = T("carries α's mass there", size=22, color=ACC).move_to([3.45, -3.45, 0])
        band = Rectangle(width=Q.sx(1.3), height=Q.sy(0.14), stroke_width=0, fill_color=ACC,
                         fill_opacity=0.3).move_to(Q.p(0.5, 0))
        bandl = T("carries ⅓ = β's mass at 0", size=22, color=ACC).move_to([3.45, -3.45, 0])
        cl = T("coupling π", size=26, color=PLAN).next_to(sq, UP, buff=0.1).align_to(sq, RIGHT)
        self.say("ge_coupling")
        self.play(FadeOut(VGroup(order, pc, pc2, pcplot)), FadeIn(planc), run_time=0.5)
        self.play(Create(sq), FadeIn(qx), FadeIn(qy), FadeIn(qt), FadeIn(cl), run_time=0.8)
        self.hold(max(self.dur("ge_coupling") * 0.2 - 1.3, 0.3))
        self.play(LaggedStart(*[ReplacementTransform(a.copy(), d) for a, d in zip(arr, pdots)], lag_ratio=0.1),
                  run_time=1.6)
        self.play(Create(seg0), Create(seg1), FadeOut(pdots), run_time=0.8)
        self.hold(max(self.dur("ge_coupling") * 0.25 - 0.8, 0.3))
        self.play(FadeIn(strip), FadeIn(strl), run_time=0.6)
        self.hold(max(self.dur("ge_coupling") * 0.2 - 0.6, 0.3))
        self.play(FadeOut(strip), FadeOut(strl), FadeIn(band), FadeIn(bandl), run_time=0.6)
        self.sync()

        # prices are functions
        xs = np.linspace(0, 1, 80)
        fg = 0.55 + 0.25 * np.sin(2 * PI * xs + 0.5)
        fcur = R.P.curve(xs, R.ys + fg, color=SRC, sw=4)
        fl = T("some f(x)", size=22, color=SRC).next_to(R.P.p(1, R.ys + fg[-1]), RIGHT, buff=0.1)
        gt = VGroup(T("g(0)", size=22, color=TGT).next_to(R.bars[0], LEFT, buff=0.12).shift(0.25 * UP),
                    T("g(1)", size=22, color=TGT).next_to(R.bars[1], RIGHT, buff=0.12))
        rule = M(r"f(x) + g(y) \le c(x, y)", size=38).move_to([3.7, 0.4, 0])
        rule2 = T("for every x and every y", size=24, color=MUTED).next_to(rule, DOWN, buff=0.2)
        adm = tag("admissible", ACC, size=22).next_to(rule2, DOWN, buff=0.25)
        self.say("ge_prices")
        self.play(FadeOut(VGroup(sq, qx, qy, qt, seg0, seg1, band, bandl, cl)), FadeOut(arr),
                  R.block.animate.set_fill(opacity=0.12), run_time=0.6)
        self.play(Create(fcur), FadeIn(fl), run_time=0.9)
        self.hold(max(self.dur("ge_prices") * 0.3 - 1.5, 0.3))
        self.play(FadeIn(gt), run_time=0.5)
        self.hold(max(self.dur("ge_prices") * 0.2 - 0.5, 0.3))
        self.play(Write(rule), run_time=0.9)
        self.play(FadeIn(rule2), FadeIn(adm), run_time=0.5)
        self.sync()

        bill = M(r"\text{bill} = \int f\,d\alpha + \int g\,d\beta", size=38).move_to([3.7, 0.4, 0])
        bill[0][5:12].set_color(SRC)
        bill[0][13:].set_color(TGT)
        avg = T("∫ f dα: the average of f over the mass of α", size=22, color=MUTED).next_to(bill, DOWN, buff=0.25)
        farea = Polygon(R.P.p(0, R.ys), *[R.P.p(x, R.ys + v) for x, v in zip(xs, fg)], R.P.p(1, R.ys),
                        stroke_width=0, fill_color=SRC, fill_opacity=0.45)
        d1 = T("density:  ∫ f(x) · 1 dx", size=24, color=SRC).move_to([3.7, -1.35, 0])
        d2 = T("atoms:  ⅓ · g(0) + ⅔ · g(1)", size=24, color=TGT).move_to([3.7, -1.95, 0])
        self.say("ge_bill")
        self.play(FadeOut(VGroup(rule, rule2, adm)), run_time=0.4)
        self.play(Write(bill), run_time=1.1)
        self.hold(max(self.dur("ge_bill") * 0.3 - 1.5, 0.3))
        self.play(FadeIn(avg), run_time=0.5)
        self.hold(max(self.dur("ge_bill") * 0.18 - 0.5, 0.3))
        self.play(FadeIn(farea), FadeIn(d1), run_time=0.7)
        self.hold(max(self.remaining() - 2.2, 0.3))
        self.play(Indicate(R.bars, color=TGT, scale_factor=1.1), FadeIn(d2), run_time=0.8)
        self.sync()

        # weak and strong duality
        head2 = self.section("3.2", "Weak and strong duality")
        wk = VGroup(M(r"\int f\,d\alpha + \int g\,d\beta", size=36),
                    M(r"= \int \big(f(x) + g(y)\big)\,d\pi", size=36),
                    M(r"\le \int c(x, y)\,d\pi", size=36)).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        wk.move_to([3.4, -0.4, 0])
        wn1 = VGroup(T("since π has marginals α and β:", size=22, color=MUTED),
                     T("each small interval carries the same mass", size=22, color=MUTED),
                     T("under π as under α (or β)", size=22, color=MUTED)).arrange(DOWN, buff=0.1, aligned_edge=LEFT)
        wn1.next_to(wk, DOWN, buff=0.3)
        self.say("ge_weak")
        self.play(FadeOut(head), FadeIn(head2), FadeOut(VGroup(bill, avg, farea, d1, d2, fcur, fl, gt)),
                  R.block.animate.set_fill(opacity=0.3), run_time=0.6)
        self.play(Write(wk[0]), run_time=0.8)
        upto(self, "ge_weak", "Since the coupling")
        self.play(FadeIn(wn1[0]), run_time=0.4)
        upto(self, "ge_weak", "cut the line")
        self.play(FadeIn(wn1[1:]), run_time=0.5)
        upto(self, "ge_weak", "So the bill is")
        self.play(Write(wk[1]), run_time=1.0)
        upto(self, "ge_weak", "And that is at most")
        self.play(Write(wk[2]), run_time=0.8)
        self.sync()

        th = VGroup(T("compact spaces, c continuous", size=26),
                    T("⇒  min cost = max bill", size=30, color=ACC, weight=BOLD),
                    T("and best prices exist", size=26)).arrange(DOWN, buff=0.18)
        thb = SurroundingRectangle(th, color=ACC, buff=0.3, corner_radius=0.12)
        thg = VGroup(thb, th).move_to([3.4, 0.0, 0])
        thr = T("course book, Proposition 5.5", size=20, color=MUTED).next_to(thg, DOWN, buff=0.15)
        kp = tag("Kantorovich potentials", PHI, size=24).next_to(thr, DOWN, buff=0.3)
        self.say("ge_theorem")
        self.play(FadeOut(VGroup(wk, wn1)), run_time=0.4)
        self.play(Create(thb), FadeIn(th[0]), run_time=0.8)
        self.hold(max(self.dur("ge_theorem") * 0.5 - 1.2, 0.3))
        self.play(FadeIn(th[1]), FadeIn(thr), run_time=0.6)
        self.hold(max(self.remaining() - 2.6, 0.3))
        self.play(FadeIn(th[2]), run_time=0.4)
        self.play(FadeIn(kp), run_time=0.5)
        self.sync()

        short = T("min cost = max bill", size=28, color=ACC, weight=BOLD).move_to([3.4, 0.85, 0])
        note = VGroup(M(r"c = |x - y|^2:", size=34),
                      T("also on the whole line or the plane,", size=24),
                      T("if the average squared distances", size=24),
                      T("to the origin are finite", size=24)).arrange(DOWN, buff=0.14, aligned_edge=LEFT)
        note.move_to([3.4, -0.95, 0])
        nr = T("course book, Proposition 5.12", size=20, color=MUTED).next_to(note, DOWN, buff=0.2)
        self.say("ge_theorem2")
        self.play(FadeOut(VGroup(thb, th[0], th[2], thr, kp)), ReplacementTransform(th[1], short), run_time=0.7)
        self.play(FadeIn(note[0]), run_time=0.5)
        self.play(FadeIn(note[1:]), FadeIn(nr), run_time=0.8)
        self.sync()

        # potentials for the running example
        head3 = self.section("3.3", "Potentials for the running example")
        gv = VGroup(T("g(0) = 0", size=24, color=TGT).next_to(R.bars[0], RIGHT, buff=0.15).shift(0.2 * UP),
                    T("g(1) = 1/3", size=24, color=TGT).next_to(R.bars[1], RIGHT, buff=0.12))
        self.say("ge_example_g")
        self.play(FadeOut(head2), FadeIn(head3), FadeOut(VGroup(short, note, nr, cost, planc)), run_time=0.6)
        self.hold(max(self.dur("ge_example_g") * 0.5 - 0.6, 0.3))
        self.play(LaggedStart(*[FadeIn(g) for g in gv], lag_ratio=0.4), run_time=1.0)
        self.sync()

        Q = Plane(0, 1, -0.4, 1.0, 1.4, 5.8, -2.7, 1.1)
        xx = np.linspace(0, 1, 120)
        qax = plot_axes(Q, xticks=((THIRD), 1), yticks=(0,), fmt="{:.2g}")
        qax = VGroup(Line(Q.p(0, -0.4), Q.p(0, 1.0), color=DIM, stroke_width=2),
                     Line(Q.p(0, 0), Q.p(1, 0), color=DIM, stroke_width=2),
                     T("0", size=20, color=MUTED).next_to(Q.p(0, 0), LEFT, buff=0.1),
                     T("1", size=20, color=MUTED).next_to(Q.p(1, 0), DOWN, buff=0.1),
                     T("x", size=22, color=MUTED).next_to(Q.p(1, 0), RIGHT, buff=0.12))
        p1 = Q.curve(xx, xx * xx, color=COST, sw=2)
        p2 = Q.curve(xx, (xx - 1) ** 2 - THIRD, color=COST, sw=2)
        p1l = M(r"x^2", size=30, color=COST).next_to(Q.p(1, 1.0), LEFT, buff=0.1).shift(0.15 * DOWN)
        p2l = M(r"(x-1)^2 - \tfrac13", size=28, color=COST).next_to(Q.p(0, 2 / 3), RIGHT, buff=0.12).shift(0.1 * UP)
        fc = Q.curve(xx, fexample(xx), color=SRC, sw=5)
        fcl = T("f", size=28, color=SRC, weight=BOLD).next_to(Q.p(0.75, fexample(0.75)), DOWN, buff=0.12)
        cross = DashedLine(Q.p(THIRD, -0.4), Q.p(THIRD, 1 / 9), color=MUTED, stroke_width=2)
        crl = T("1/3", size=20, color=MUTED).next_to(Q.p(THIRD, -0.4), DOWN, buff=0.08)
        self.say("ge_example_f")
        self.play(FadeIn(qax), run_time=0.5)
        self.play(Create(p1), FadeIn(p1l), run_time=0.7)
        self.play(Create(p2), FadeIn(p2l), run_time=0.7)
        self.hold(max(self.dur("ge_example_f") * 0.45 - 1.9, 0.3))
        self.play(Create(fc), FadeIn(fcl), run_time=0.9)
        self.hold(max(self.remaining() - 1.2, 0.3))
        self.play(Create(cross), FadeIn(crl), run_time=0.5)
        self.sync()

        a1 = M(r"f(x) + g(0) \le x^2 = c(x, 0)", size=32).move_to([3.6, 2.45, 0])
        a2 = M(r"f(x) + g(1) \le (x-1)^2 = c(x, 1)", size=32).move_to([3.6, 1.85, 0])
        fit(a2, 6.4)
        admt = tag("admissible", ACC, size=22).next_to(R.bars[1], RIGHT, buff=0.15).shift(0.8 * UP)
        self.say("ge_example_adm")
        self.hold(max(self.dur("ge_example_adm") * 0.25, 0.3))
        self.play(FadeIn(a1), p1.animate.set_stroke(color=ACC, width=4), run_time=0.6)
        self.hold(max(self.dur("ge_example_adm") * 0.3 - 0.6, 0.3))
        self.play(FadeIn(a2), p1.animate.set_stroke(color=COST, width=2), p2.animate.set_stroke(color=ACC, width=4),
                  run_time=0.6)
        self.hold(max(self.remaining() - 1.2, 0.3))
        self.play(p2.animate.set_stroke(color=COST, width=2), FadeIn(admt), run_time=0.5)
        self.sync()

        xa1, xa2 = np.linspace(0, THIRD, 40), np.linspace(THIRD, 1, 60)
        ar1 = Polygon(Q.p(0, 0), *[Q.p(x, x * x) for x in xa1], Q.p(THIRD, 0), stroke_width=0, fill_color=SRC,
                      fill_opacity=0.5)
        par2 = DashedVMobject(Q.curve(xa2, (xa2 - 1) ** 2, color=COST, sw=2), num_dashes=24)
        ar2 = Polygon(Q.p(THIRD, 0), *[Q.p(x, (x - 1) ** 2) for x in xa2], Q.p(1, 0), stroke_width=0, fill_color=SRC,
                      fill_opacity=0.35)
        strip = Rectangle(width=Q.sx(2 / 3), height=Q.sy(THIRD), stroke_width=0, fill_color=TGT,
                          fill_opacity=0.4).move_to(Q.p(THIRD, 0), aligned_edge=UL)
        t1 = T("1/81", size=22, color=SRC).next_to(Q.p(THIRD / 2, 1 / 9), UP, buff=0.12)
        t2 = T("8/81", size=22, color=SRC).move_to(Q.p(0.5, 0.11))
        t3 = T("− 2/9", size=22, color=TGT).move_to(Q.p(0.67, -THIRD / 2))
        bl = VGroup(M(r"\int_0^1 f = \tfrac{1}{81} + \tfrac{8}{81} - \tfrac{2}{3}\cdot\tfrac{1}{3} = -\tfrac{1}{9}", size=32,
                      color=SRC),
                    M(r"\tfrac13 \cdot 0 + \tfrac23 \cdot \tfrac13 = \tfrac{2}{9}", size=32, color=TGT),
                    M(r"\text{bill} = -\tfrac19 + \tfrac29 = \tfrac19", size=36, color=ACC)) \
            .arrange(DOWN, buff=0.3, aligned_edge=LEFT).move_to([-3.6, 0.2, 0])
        cert = T("= cost of the plan:  certified", size=26, color=ACC).next_to(bl, DOWN, buff=0.3)
        nxt = T("where these prices come from: chapter 4", size=22, color=MUTED).next_to(cert, DOWN, buff=0.3)
        self.say("ge_example_bill")
        self.play(FadeOut(VGroup(R.src, R.tgt, gv, admt, a1, a2)), run_time=0.5)
        K = "ge_example_bill"
        upto(self, K, "1 eighty-first")
        self.play(FadeIn(ar1), FadeIn(t1), run_time=0.6)
        upto(self, K, "8 eighty-firsts")
        self.play(Create(par2), FadeIn(ar2), FadeIn(t2), run_time=0.7)
        upto(self, K, "and minus a strip")
        self.play(FadeIn(strip), FadeIn(t3), run_time=0.6)
        upto(self, K, "In total")
        self.play(FadeIn(bl[0]), run_time=0.6)
        upto(self, K, "The target part")
        self.play(FadeIn(bl[1]), run_time=0.6)
        upto(self, K, "The bill is 1 ninth")
        self.play(FadeIn(bl[2]), run_time=0.6)
        upto(self, K, "The plan is certified")
        self.play(FadeIn(cert), run_time=0.5)
        upto(self, K, "Where these prices")
        self.play(FadeIn(nxt), run_time=0.4)
        self.end()


# ================================================================== S08
class S08_Slack(RScene):
    def construct(self):
        head = self.section("3.4", "The slack landscape")
        sdef = M(r"s(x, y) = c(x, y) - f(x) - g(y) \ \ge 0", size=36).move_to([2.9, 2.3, 0])
        # the running example in the square of pairs: slack drawn as a height over the lines y = 0 and y = 1
        Q2 = Plane(-0.15, 1.15, -0.2, 1.2, -5.9, -1.9, -2.9, 1.3)
        sq = Rectangle(width=Q2.sx(1.3), height=Q2.sy(1.4), color=DIM, stroke_width=2).move_to(Q2.p(0.5, 0.5))
        hx = T("x: source", size=22, color=SRC).next_to(sq, DOWN, buff=0.15)
        hy = T("y: target", size=22, color=TGT).next_to(sq, UP, buff=0.12).align_to(sq, LEFT)
        lines2 = VGroup(Line(Q2.p(0, 0), Q2.p(1, 0), color=DIM, stroke_width=2),
                        Line(Q2.p(0, 1), Q2.p(1, 1), color=DIM, stroke_width=2))
        ylab = VGroup(T("y = 0", size=20, color=MUTED).next_to(Q2.p(-0.15, 0), LEFT, buff=0.1),
                      T("y = 1", size=20, color=MUTED).next_to(Q2.p(-0.15, 1), LEFT, buff=0.1))
        xx = np.linspace(0, 1, 121)
        s0 = np.where(xx <= THIRD, 0.0, 2 * xx - 2 / 3)
        s1 = np.where(xx <= THIRD, 2 / 3 - 2 * xx, 0.0)
        smax = 4 / 3

        def band(y, sv):
            """The line of height y in the square, shaded by its slack (grey, dark = 0), with a thin outline."""
            w, hb = Q2.sx(1.0) / 60, 0.26
            cells = VGroup(*[Rectangle(width=w * 1.02, height=hb, stroke_width=0,
                                       fill_color=slack_color((float(np.interp((k + 0.5) / 60, xx, sv)) / smax) ** 0.6),
                                       fill_opacity=1).move_to(Q2.p((k + 0.5) / 60, y)) for k in range(60)])
            out = Rectangle(width=Q2.sx(1.0), height=hb, color=DIM, stroke_width=1.5).move_to(Q2.p(0.5, y))
            return VGroup(cells, out)
        h0, h1 = band(0, s0), band(1, s1)
        land = VGroup(T("a shade over the square of pairs:", size=24, color=MUTED),
                      T("dark where the slack is zero", size=24, color=MUTED),
                      T("running example: only y = 0 and y = 1 matter", size=24, color=MUTED)) \
            .arrange(DOWN, buff=0.12, aligned_edge=LEFT).move_to([2.9, 1.0, 0])
        bar = VGroup(*[Rectangle(width=0.16, height=0.3, stroke_width=0, fill_color=slack_color((k / 11) ** 0.6),
                                 fill_opacity=1) for k in range(12)]).arrange(RIGHT, buff=0)
        hl = VGroup(T("s = 0", size=20, color=MUTED), bar, T("large", size=20, color=MUTED)).arrange(RIGHT, buff=0.12)
        hl.next_to(sq, UP, buff=0.12).align_to(sq, RIGHT)
        self.say("sl_def")
        self.play(FadeIn(head), run_time=0.6)
        self.play(Write(sdef), run_time=1.2)
        upto(self, "sl_def", "Picture it")
        self.play(Create(sq), FadeIn(hx), FadeIn(land[:2]), FadeIn(hl), run_time=0.8)
        upto(self, "sl_def", "In the running example")
        self.play(FadeIn(ylab), FadeIn(land[2]), run_time=0.5)
        self.play(FadeIn(h0), FadeIn(h1), run_time=0.9)
        self.sync()

        rl = VGroup(T("for optimal f, g:", size=26),
                    T("every optimal π puts mass", size=26, color=PLAN),
                    T("only where s = 0", size=26, color=PLAN)).arrange(DOWN, buff=0.12, aligned_edge=LEFT)
        rl.move_to([2.9, -0.95, 0])
        rr = T("course book, Proposition 5.7", size=20, color=MUTED).next_to(rl, DOWN, buff=0.15)
        cst = tag("contact set = {s = 0}", PLAN, size=22).next_to(rr, DOWN, buff=0.3)
        self.say("sl_rule")
        self.play(FadeIn(rl[0]), run_time=0.5)
        upto(self, "sl_rule", "Then every optimal coupling")
        self.play(FadeIn(rl[1:]), FadeIn(rr), run_time=0.7)
        upto(self, "sl_rule", "This zero set")
        self.play(FadeIn(cst), run_time=0.5)
        self.sync()
        landscape = VGroup(sq, hx, hy, ylab, h0, h1, hl, land)

        # the running example: two curves
        Q = Plane(0, 1, 0, 1.4, -5.6, -0.8, -2.6, 1.0)
        xx = np.linspace(0, 1, 121)
        s0 = np.where(xx <= THIRD, 0.0, 2 * xx - 2 / 3)
        s1 = np.where(xx <= THIRD, 2 / 3 - 2 * xx, 0.0)
        qax = VGroup(Line(Q.p(0, 0), Q.p(1, 0), color=DIM, stroke_width=2),
                     Line(Q.p(0, 0), Q.p(0, 1.4), color=DIM, stroke_width=2),
                     *[VGroup(Line(Q.p(t, 0) + 0.06 * UP, Q.p(t, 0) + 0.06 * DOWN, color=DIM, stroke_width=2),
                              T(lb, size=20, color=MUTED).next_to(Q.p(t, 0), DOWN, buff=0.1))
                       for t, lb in ((0, "0"), (THIRD, "1/3"), (1, "1"))],
                     T("x", size=22, color=MUTED).next_to(Q.p(1, 0), RIGHT, buff=0.12))
        c0 = Q.curve(xx[xx >= THIRD], s0[xx >= THIRD], color=COST, sw=3)
        c1 = Q.curve(xx[xx <= THIRD], s1[xx <= THIRD], color=COST, sw=3)
        z0 = Line(Q.p(0, 0.0) + 0.04 * UP, Q.p(THIRD, 0) + 0.04 * UP, color=PLAN, stroke_width=7)
        z1 = Line(Q.p(THIRD, 0) + 0.04 * DOWN, Q.p(1, 0) + 0.04 * DOWN, color=PLAN, stroke_width=7)
        l0 = T("s(x, 0): going to 0", size=22, color=COST).next_to(Q.p(1, 4 / 3), LEFT, buff=0.1).shift(0.05 * UP)
        l1 = T("s(x, 1): going to 1", size=22, color=COST).next_to(Q.p(0, 2 / 3), RIGHT, buff=0.15).shift(0.2 * UP)
        two = T("the slack along the two lines y = 0 and y = 1", size=24, color=MUTED).move_to([-3.2, 1.8, 0])
        self.say("sl_running")
        self.play(FadeOut(landscape), FadeOut(VGroup(rl, rr, cst)), sdef.animate.move_to([2.9, 2.6, 0]), run_time=0.6)
        self.play(FadeIn(two), FadeIn(qax), run_time=0.6)
        upto(self, "sl_running", "For going to 0")
        self.play(Create(z0), Create(c0), FadeIn(l0), run_time=0.9)
        upto(self, "sl_running", "For going to 1")
        self.play(Create(c1), Create(z1), FadeIn(l1), run_time=0.9)
        self.sync()

        R = Running(x0=1.6, x1=5.6, ys=-2.4, yt=0.3, bar=1.2)
        arr = R.arrows()
        cs = T("contact set = our plan", size=24, color=PLAN).move_to([3.6, 1.95, 0])
        self.say("sl_running_plan")
        self.play(FadeIn(R.src_axis), FadeIn(R.block), FadeIn(R.tgt_axis), FadeIn(R.bars), FadeIn(R.tl), run_time=0.6)
        self.play(LaggedStart(*[GrowArrow(a) for a in arr], lag_ratio=0.1), run_time=1.2)
        self.hold(max(self.remaining() - 1.0, 0.3))
        self.play(FadeIn(cs), run_time=0.5)
        self.sync()

        # two bells
        Bp = Plane(-4, 6, 0, 0.42, -6.0, 1.0, -0.6, 2.0)
        xb = np.linspace(-4, 6, 300)
        b0 = Bp.density(xb, gauss(xb, 0, 1), 0, Bp.sy(1.0), SRC, fill=0.3)
        b1 = Bp.density(xb, gauss(xb, 1, 2), 0, Bp.sy(1.0), TGT, fill=0.3)
        bax = Bp.hline(0)
        b0l = T("mean 0, sd 1", size=22, color=SRC).next_to(Bp.p(0, gauss(0, 0, 1)), UP, buff=0.1).shift(0.9 * LEFT)
        b1l = T("mean 1, sd 2", size=22, color=TGT).next_to(Bp.p(3.4, gauss(3.4, 1, 2)), UP, buff=0.1).shift(0.9 * RIGHT)
        fb = M(r"f(x) = -x^2 - 2x", size=34, color=SRC).move_to([3.9, 0.9, 0])
        gb = M(r"g(y) = y^2 - \tfrac12 (y - 1)^2", size=34, color=TGT).next_to(fb, DOWN, buff=0.3)
        self.say("sl_bells")
        self.play(FadeOut(VGroup(two, qax, c0, c1, z0, z1, l0, l1, R.src_axis, R.block, R.tgt_axis, R.bars, R.tl,
                                 arr, cs)), run_time=0.6)
        spread = VGroup(DoubleArrow(Bp.p(-1, 0.05), Bp.p(1, 0.05), buff=0, color=SRC, stroke_width=3,
                                    tip_length=0.15),
                        T("spread: ±1", size=20, color=SRC).next_to(Bp.p(0, 0.05), DOWN, buff=0.1))
        self.play(Create(bax), FadeIn(b0), FadeIn(b0l), run_time=0.8)
        upto(self, "sl_bells", "onto a bell with mean 1")
        self.play(FadeIn(b1), FadeIn(b1l), run_time=0.8)
        upto(self, "sl_bells", "The standard deviation measures")
        self.play(GrowFromCenter(spread), run_time=0.6)
        upto(self, "sl_bells", "f of x equals")
        self.play(Write(fb), run_time=0.8)
        upto(self, "sl_bells", "And g of y")
        self.play(Write(gb), run_time=0.9)
        self.sync()

        img2 = slack_image(BELLS["S"][::-1], height=4.5, gamma=0.45)
        img2.stretch_to_fit_width(2.4)
        img2.move_to([-3.3, -0.2, 0])
        H = Plane(-2.5, 2.5, -4, 6, img2.get_left()[0], img2.get_right()[0], img2.get_bottom()[1], img2.get_top()[1])
        xs2 = np.linspace(-2.5, 2.5, 120)
        bx = VMobject(color=SRC, stroke_width=3).set_points_smoothly(
            [H.p(x, -4) + DOWN * (0.15 + 1.6 * gauss(x, 0, 1)) for x in xs2[::4]])
        ys2 = np.linspace(-4, 6, 120)
        by = VMobject(color=TGT, stroke_width=3).set_points_smoothly(
            [H.p(-2.5, y) + LEFT * (0.15 + 3.0 * gauss(y, 1, 2)) for y in ys2[::4]])
        hx2 = T("x: source", size=22, color=SRC).next_to(H.p(2.5, -4), RIGHT, buff=0.2).shift(0.35 * DOWN)
        hy2 = T("y: target", size=22, color=TGT).next_to(H.p(-2.5, 6), UP, buff=0.12).shift(0.6 * LEFT)
        sf = M(r"s = \tfrac12\,(y - 1 - 2x)^2", size=36).move_to([3.4, 1.6, 0])
        val2 = Line(H.p(-2.5, -4.0), H.p(2.5, 6.0), color=PLAN, stroke_width=5)
        vl = M(r"y = 1 + 2x", size=32, color=PLAN).next_to(sf, DOWN, buff=0.35)
        self.say("sl_bells_slack")
        self.play(FadeOut(VGroup(bax, b0, b1, b0l, b1l, fb, gb, spread)), sdef.animate.move_to([3.4, 2.6, 0]), run_time=0.6)
        self.play(FadeIn(img2), Create(bx), Create(by), FadeIn(hx2), FadeIn(hy2), run_time=1.0)
        self.play(Write(sf), run_time=0.9)
        self.hold(max(self.remaining() - 2.0, 0.3))
        self.play(Create(val2), FadeIn(vl), run_time=0.8)
        self.sync()

        xsP = (-1.5, -0.9, -0.3, 0.3, 0.9, 1.5)
        parcels = VGroup(*[Dot(H.p(x, -4), radius=0.08, color=SRC) for x in xsP])
        ups = VGroup(*[DashedLine(H.p(x, -4), H.p(x, 1 + 2 * x), color=SRC, stroke_width=2, dash_length=0.08)
                       for x in xsP])
        lefts = VGroup(*[DashedLine(H.p(x, 1 + 2 * x), H.p(-2.5, 1 + 2 * x), color=TGT, stroke_width=2,
                                    dash_length=0.08) for x in xsP])
        mmap = M(r"T(x) = 1 + 2x", size=34, color=PLAN).move_to([3.6, 0.6, 0])
        mnote = VGroup(T("x goes up to the valley,", size=24, color=MUTED),
                       T("then across to y = 1 + 2x", size=24, color=MUTED),
                       T("spacing 0.6 becomes 1.2: stretched by 2", size=24, color=MUTED)) \
            .arrange(DOWN, buff=0.12, aligned_edge=LEFT).next_to(mmap, DOWN, buff=0.35)
        K = "sl_bells_map"
        self.say(K)
        self.play(FadeOut(sf), vl.animate.move_to([3.6, 1.6, 0]), run_time=0.5)
        self.play(Write(mmap), FadeIn(parcels), run_time=0.7)
        upto(self, K, "it sends each x")
        self.play(*[Create(u) for u in ups], *[d.animate.move_to(H.p(x, 1 + 2 * x)) for d, x in zip(parcels, xsP)],
                  FadeIn(mnote[0]), run_time=1.2)
        self.play(*[Create(l_) for l_ in lefts], *[d.animate.move_to(H.p(-2.5, 1 + 2 * x)).set_color(TGT)
                                                   for d, x in zip(parcels, xsP)], FadeIn(mnote[1]), run_time=1.2)
        upto(self, K, "which stretches")
        self.play(FadeIn(mnote[2]), run_time=0.5)
        upto(self, K, "All the mass moves")
        self.play(Indicate(val2, color=PLAN, scale_factor=1.03), run_time=0.9)
        self.sync()

        bb = VGroup(M(r"\text{average of a square} = \text{mean}^2 + \text{sd}^2", size=30, color=INK),
                    M(r"\int f\,d\alpha = -(0 + 1) - 2\cdot 0 = -1", size=30, color=SRC),
                    M(r"\int g\,d\beta = (1 + 4) - \tfrac12\cdot 4 = 3", size=30, color=TGT),
                    M(r"\text{bill} = -1 + 3 = 2", size=30, color=ACC),
                    M(r"\text{cost: average of } (1 + x)^2 = 1 + 1 = 2", size=30, color=PLAN)) \
            .arrange(DOWN, buff=0.25, aligned_edge=LEFT).move_to([3.4, 0.0, 0])
        K = "sl_bells_bill"
        self.say(K)
        self.play(FadeOut(Group(*[m for m in self.mobjects if m not in (head, img2, bx, by, hx2, hy2, val2, sdef)])),
                  run_time=0.5)
        upto(self, K, "The standard deviation squared")
        self.play(FadeIn(bb[0]), run_time=0.6)
        upto(self, K, "Under the first bell")
        self.play(FadeIn(bb[1]), run_time=0.6)
        upto(self, K, "Under the second bell")
        self.play(FadeIn(bb[2]), run_time=0.6)
        upto(self, K, "The bill is minus 1")
        self.play(FadeIn(bb[3]), run_time=0.6)
        upto(self, K, "The map moves x")
        self.play(FadeIn(bb[4]), run_time=0.6)
        self.sync()

        fz = T("forbidden", size=24, color=COST).move_to(H.p(0.7, -2.2))
        fz.set_stroke(BG, width=6, background=True)
        fz2 = T("forbidden", size=24, color=COST).move_to(H.p(-0.6, 4.6))
        fz2.set_stroke(BG, width=6, background=True)
        lives = T("the plan lives here", size=24, color=PLAN).next_to(H.p(2.5, 6.0), RIGHT, buff=0.2).shift(0.5 * DOWN)
        fzn = T("positive slack: no optimal plan goes there", size=22, color=COST) \
            .next_to(lives, DOWN, buff=0.2, aligned_edge=LEFT)
        self.say("sl_forbid")
        self.play(FadeOut(bb), run_time=0.4)
        self.hold(max(self.dur("sl_forbid") * 0.3 - 0.4, 0.3))
        self.play(FadeIn(fz), FadeIn(fz2), FadeIn(fzn), run_time=0.6)
        self.hold(max(self.remaining() - 2.0, 0.3))
        self.play(FadeIn(lives), Indicate(val2, color=PLAN, scale_factor=1.02), run_time=0.8)
        self.sync()

        frame, items, box = recap_box(["prices are functions: f(x) + g(y) ≤ c(x, y)",
                                       "bill = ∫ f dα + ∫ g dβ  ≤  the cost of any coupling",
                                       "compact spaces, continuous cost: min cost = max bill",
                                       "best prices: Kantorovich potentials",
                                       "the plan lives where the slack is zero"])
        box.move_to(0.2 * DOWN)
        self.play(FadeOut(Group(*[m for m in self.mobjects if m is not head])), run_time=0.6)
        self.play(FadeIn(frame), run_time=0.4)
        self.reveal("sl_recap", items)
        self.end()


# ================================================================== S09
class S09_CTransform(RScene):
    def construct(self):
        head = chapter_card(self, 4, "c-transforms: the best answer", "ct_title",
                            header=("4.1", "The best answer to a price list"))
        sh = Shipping()
        ftg = sh.f_tags(["f1", "f2", "f3"], prefix=False)
        ftg = VGroup(*[T(f"f{i + 1}", size=24, color=SRC).next_to(sh.wa[i], LEFT, buff=0.3) for i in range(3)])
        gq = VGroup(*[T(f"g{j + 1} = ?", size=24, color=TGT).next_to(sh.sb[j], RIGHT, buff=0.3) for j in range(3)])
        fixed = T("fixed", size=22, color=SRC).next_to(ftg, UP, buff=0.3)
        self.say("ct_question")
        self.play(FadeIn(sh), FadeIn(ftg), FadeIn(fixed), run_time=0.8)
        self.hold(max(self.dur("ct_question") * 0.35 - 0.8, 0.3))
        self.play(FadeIn(gq), run_time=0.6)
        self.hold(max(self.remaining() - 2.0, 0.3))
        rj = VGroup(*[sh.route(i, 0, color=ACC, sw=4, opacity=1) for i in range(3)])
        self.play(Create(rj), run_time=0.6)
        self.sync()

        tc = Table3(C, center=[3.4, 0.9, 0], color=COST, title="cost C", title_color=COST)
        mf = tc.row_sums(["− f1", "− f2", "− f3"], color=SRC, size=24)
        gj = M(r"g_j = \min_i\ \big(C_{ij} - f_i\big)", size=36).move_to([3.4, -2.2, 0])
        gj[0][0:2].set_color(TGT)
        r1 = M(r"g_j \le C_{ij} - f_i \ \text{ for every } i", size=32).move_to([3.4, -1.55, 0])
        self.say("ct_discrete")
        self.play(FadeOut(rj), FadeIn(tc), run_time=0.6)
        self.play(FadeIn(r1), run_time=0.6)
        self.hold(max(self.dur("ct_discrete") * 0.4 - 1.2, 0.3))
        self.play(FadeIn(mf), run_time=0.6)
        self.hold(max(self.remaining() - 2.2, 0.3))
        self.play(FadeOut(r1), Write(gj), run_time=0.9)
        self.sync()

        f0 = np.zeros(3)
        f1 = np.array(F_OPT)
        def circles(M_):
            return VGroup(*[Circle(radius=0.3, color=TGT, stroke_width=3).move_to(tc.cell(int(np.argmin(M_[:, j])), j))
                            for j in range(3)])
        cm0 = circles(C - f0[:, None])
        e1, _ = tc.new_entries(C - f1[:, None], color=COST)
        cm1 = circles(C - f1[:, None])
        mf0 = tc.row_sums(["− 0", "− 0", "− 0"], color=SRC, size=24)
        mf1 = tc.row_sums([f"− {num(v)}" for v in f1], color=SRC, size=24)
        ft0, ft1 = sh.f_tags(f0), sh.f_tags(f1)
        g0, g1 = sh.g_tags(D["sh_cheap_g"]), sh.g_tags(G_OPT)
        res0 = T("minima 4, 4, 2: the cheap prices", size=24, color=TGT).move_to([3.4, -1.45, 0])
        res1 = T("minima 3, 4, 1: our best g", size=24, color=TGT).move_to([3.4, -1.45, 0])
        self.say("ct_example")
        self.play(*[Transform(ftg[i], ft0[i]) for i in range(3)], Transform(mf, mf0), FadeOut(fixed), run_time=0.6)
        self.play(Create(cm0), *[Transform(gq[j], g0[j]) for j in range(3)], FadeIn(res0), run_time=0.8)
        self.hold(max(self.dur("ct_example") * 0.45 - 1.4, 0.3))
        self.play(*[Transform(ftg[i], ft1[i]) for i in range(3)], Transform(mf, mf1), Transform(tc.entries, e1),
                  FadeOut(cm0), FadeOut(res0), run_time=0.9)
        self.hold(max(self.remaining() - 2.0, 0.3))
        self.play(Create(cm1), *[Transform(gq[j], g1[j]) for j in range(3)], FadeIn(res1), run_time=0.8)
        self.sync()

        # definition for distributions
        head2 = self.section("4.2", "c-transforms and lower envelopes")
        d1 = M(r"f^{c}(y) = \min_{x}\ c(x, y) - f(x)", size=42).move_to([0, 1.3, 0])
        d1l = T("a function of the target point y: the best g", size=24, color=TGT).next_to(d1, DOWN, buff=0.2)
        d2 = M(r"g^{\bar c}(x) = \min_{y}\ c(x, y) - g(y)", size=42).move_to([0, -0.9, 0])
        d2l = T("the bar: the way back, the best f for g", size=24, color=SRC).next_to(d2, DOWN, buff=0.2)
        self.say("ct_def")
        self.play(FadeOut(head), FadeIn(head2), FadeOut(VGroup(sh, ftg, gq, tc, mf, gj, cm1, res1)), run_time=0.6)
        self.play(Write(d1), run_time=1.0)
        self.hold(max(self.dur("ct_def") * 0.3 - 1.6, 0.3))
        self.play(FadeIn(d1l), run_time=0.5)
        self.hold(max(self.dur("ct_def") * 0.2 - 0.5, 0.3))
        self.play(Write(d2), run_time=1.0)
        self.hold(max(self.remaining() - 2.5, 0.3))
        self.play(FadeIn(d2l), run_time=0.5)
        self.sync()

        # the lower envelope
        xi, fi, yy = ENV["xi"], ENV["fi"], ENV["y"]
        E = Plane(0, 4.8, -1.4, 3.0, -6.0, 0.6, -2.9, 2.2)
        eax = VGroup(Line(E.p(0, -1.4), E.p(4.8, -1.4), color=DIM, stroke_width=2),
                     T("y", size=22, color=MUTED).next_to(E.p(4.8, -1.4), RIGHT, buff=0.1))
        dots = VGroup(*[Dot(E.p(x, -1.4), color=SRC, radius=0.08) for x in xi])
        dl = VGroup(*[T(f"x{k + 1}", size=20, color=SRC).next_to(d, DOWN, buff=0.1) for k, d in enumerate(dots)])

        def clipped(vals, color, sw):
            v = np.clip(vals, -1.4, 3.0)
            return E.curve(yy, v, color=color, sw=sw)
        vs = VGroup(*[clipped(np.abs(x - yy) - f, COST, 2) for x, f in zip(xi, fi)])
        envV = clipped(ENV["envV"], TGT, 5)
        vl = VGroup(M(r"\text{curve } i:\ \ c(x_i, y) - f_i", size=32),
                    T("c = distance: each curve is a V", size=24, color=MUTED)).arrange(DOWN, buff=0.2)
        vl.move_to([3.9, 1.3, 0])
        el = VGroup(M(r"f^c = \text{lower envelope}", size=34, color=TGT),
                    T("the lowest curve at each y", size=24, color=TGT)).arrange(DOWN, buff=0.15)
        el.move_to([3.9, -0.6, 0])
        self.say("ct_envelope")
        self.play(FadeOut(VGroup(d1, d1l, d2, d2l)), run_time=0.4)
        self.play(FadeIn(eax), LaggedStart(*[FadeIn(d) for d in dots], lag_ratio=0.15), FadeIn(dl), run_time=0.9)
        self.hold(max(self.dur("ct_envelope") * 0.3 - 1.3, 0.3))
        self.play(FadeIn(vl[0]), LaggedStart(*[Create(v) for v in vs], lag_ratio=0.15), run_time=1.4)
        self.play(FadeIn(vl[1]), run_time=0.4)
        self.hold(max(self.remaining() - 2.2, 0.3))
        self.play(Create(envV), FadeIn(el), run_time=1.0)
        self.sync()

        ps = VGroup(*[clipped((x - yy) ** 2 - f, COST, 2) for x, f in zip(xi, fi)])
        envP = clipped(ENV["envP"], TGT, 5)
        pl = T("c = squared distance: parabolas", size=24, color=MUTED).move_to(vl[1])
        self.say("ct_envelope2")
        self.play(Transform(vs, ps), Transform(envV, envP), Transform(vl[1], pl), run_time=1.5)
        self.sync()

        Q = Plane(0, 1, -0.4, 1.0, -5.6, -0.8, -2.6, 1.6)
        xx = np.linspace(0, 1, 120)
        qax = VGroup(Line(Q.p(0, -0.4), Q.p(0, 1.0), color=DIM, stroke_width=2),
                     Line(Q.p(0, 0), Q.p(1, 0), color=DIM, stroke_width=2),
                     T("0", size=20, color=MUTED).next_to(Q.p(0, 0), LEFT, buff=0.1),
                     T("1", size=20, color=MUTED).next_to(Q.p(1, 0), DOWN, buff=0.1),
                     T("x", size=22, color=MUTED).next_to(Q.p(1, 0), RIGHT, buff=0.12))
        p1 = Q.curve(xx, xx * xx, color=COST, sw=2)
        p2 = Q.curve(xx, (xx - 1) ** 2 - THIRD, color=COST, sw=2)
        fcur = Q.curve(xx, fexample(xx), color=SRC, sw=5)
        rg = VGroup(T("g(0) = 0,  g(1) = 1/3", size=26, color=TGT),
                    M(r"f(x) = \min\big(x^2 - 0,\ (x-1)^2 - \tfrac13\big)", size=32, color=SRC),
                    T("= the f of chapter 3", size=26, color=SRC)).arrange(DOWN, buff=0.25)
        rg.move_to([3.4, 0.4, 0])
        self.say("ct_running")
        self.play(FadeOut(VGroup(eax, dots, dl, vs, envV, vl, el)), run_time=0.5)
        self.play(FadeIn(rg[0]), FadeIn(qax), run_time=0.6)
        self.hold(max(self.dur("ct_running") * 0.35 - 1.1, 0.3))
        self.play(Create(p1), Create(p2), FadeIn(rg[1]), run_time=1.0)
        self.hold(max(self.remaining() - 2.2, 0.3))
        self.play(Create(fcur), FadeIn(rg[2]), run_time=0.9)
        self.sync()

        fc = T("f^c(0) = 0,  f^c(1) = 1/3", size=26, color=TGT).move_to([3.4, -1.9, 0])
        loop = VGroup(T("f", size=34, color=SRC, weight=BOLD), T("g", size=34, color=TGT, weight=BOLD)) \
            .arrange(RIGHT, buff=2.2).move_to([3.4, -3.0, 0])
        a1 = CurvedArrow(loop[0].get_top() + 0.1 * UP, loop[1].get_top() + 0.1 * UP, angle=-PI / 3, color=TGT)
        a2 = CurvedArrow(loop[1].get_bottom() + 0.1 * DOWN, loop[0].get_bottom() + 0.1 * DOWN, angle=-PI / 3, color=SRC)
        self.say("ct_running2")
        self.play(FadeIn(fc), run_time=0.6)
        self.hold(max(self.dur("ct_running2") * 0.5 - 0.6, 0.3))
        self.play(FadeIn(loop), Create(a1), Create(a2), run_time=0.9)
        self.end()


# ================================================================== S10
class S10_SemiDual(RScene):
    def construct(self):
        head = self.section("4.3", "One potential is enough: the semi-dual")
        xi, fi, yy = ENV["xi"], ENV["fi"], ENV["y"]
        E = Plane(0, 4.8, -1.6, 2.0, -6.0, 0.2, -2.6, 2.0)
        env = np.clip(ENV["envV"], -1.6, 2.0)
        gl = env - 0.35 - 0.2 * (1 + np.cos(2.2 * yy))
        eax = VGroup(Line(E.p(0, -1.6), E.p(4.8, -1.6), color=DIM, stroke_width=2),
                     T("y", size=22, color=MUTED).next_to(E.p(4.8, -1.6), RIGHT, buff=0.1))
        ec = E.curve(yy, env, color=TGT, sw=5)
        gc = DashedVMobject(E.curve(yy, np.clip(gl, -1.6, 2.0), color=TGT, sw=3), num_dashes=60)
        el = T("f^c: the largest admissible g", size=24, color=TGT).next_to(E.p(2.4, 2.0), UP, buff=0.0)
        gll = T("any admissible g ≤ f^c", size=24, color=TGT).move_to(E.p(2.4, -1.6) + 0.45 * DOWN)
        l1 = M(r"f(x) + f^c(y) \le c(x, y)", size=34).move_to([3.7, 1.2, 0])
        l1n = T("by definition: admissible", size=22, color=MUTED).next_to(l1, DOWN, buff=0.15)
        l2 = M(r"\text{bill}(f, f^c) \ \ge\ \text{bill}(f, g)", size=34).move_to([3.7, -0.5, 0])
        l2n = T("since f^c ≥ g and masses ≥ 0", size=22, color=MUTED).next_to(l2, DOWN, buff=0.15)
        self.say("sd2_improve")
        self.play(FadeIn(head), FadeIn(eax), Create(ec), FadeIn(el), run_time=1.0)
        self.hold(max(self.dur("sd2_improve") * 0.2 - 1.0, 0.3))
        self.play(Create(gc), FadeIn(gll), run_time=0.8)
        self.hold(max(self.dur("sd2_improve") * 0.25 - 0.8, 0.3))
        self.play(FadeIn(l2), FadeIn(l2n), run_time=0.6)
        self.hold(max(self.dur("sd2_improve") * 0.2 - 0.6, 0.3))
        self.play(FadeIn(l1), FadeIn(l1n), run_time=0.6)
        self.sync()

        sd = M(r"\max_{f}\ \int f\,d\alpha + \int f^{c}\,d\beta", size=42).move_to([0, 0.2, 0])
        sdt = tag("the semi-dual", ACC, size=26).next_to(sd, DOWN, buff=0.35)
        two = T("two unknown functions  →  one", size=26, color=MUTED).next_to(sdt, DOWN, buff=0.3)
        self.say("sd2_semidual")
        self.play(FadeOut(VGroup(eax, ec, gc, el, gll, l1, l1n, l2, l2n)), run_time=0.5)
        self.play(Write(sd), run_time=1.2)
        self.hold(max(self.dur("sd2_semidual") * 0.55 - 1.7, 0.3))
        self.play(FadeIn(sdt), run_time=0.5)
        self.hold(max(self.remaining() - 1.5, 0.3))
        self.play(FadeIn(two), run_time=0.5)
        self.end()


# ================================================================== S11
class S11_Algebra(RScene):
    def construct(self):
        head = self.section("4.4", "Rules of c-transforms (exercise 3)")
        ex = tag("Exercise 3", ACC, size=24).move_to([-4.6, 2.5, 0])
        fact = M(r"\min_k A_k \ \le\ A_j \quad\text{for every } j", size=38).move_to([1.5, 2.5, 0])
        self.say("al_intro")
        self.play(FadeIn(head), FadeIn(ex), run_time=0.6)
        self.hold(max(self.dur("al_intro") * 0.5 - 0.6, 0.3))
        self.play(Write(fact), run_time=1.0)
        self.sync()

        rules = VGroup(M(r"(1)\ \ f \le h \ \Rightarrow\ f^c \ge h^c", size=34),
                       M(r"(2)\ \ f^{c\bar c} \ge f", size=34),
                       M(r"(3)\ \ g^{\bar c c} \ge g", size=34),
                       M(r"(4)\ \ f^{c\bar c c} = f^c", size=34)).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        rules.move_to([-4.3, -0.4, 0])
        # rule 1 picture: V curves move down when f rises, and so does the envelope
        xi, fi, yy = ENV["xi"][:3], ENV["fi"][:3], ENV["y"]
        E = Plane(0, 3.2, -2.2, 1.6, 0.4, 6.4, -3.3, 1.2)
        sel = yy <= 3.2
        y3 = yy[sel]
        vf = VGroup(*[E.curve(y3, np.clip(np.abs(x - y3) - f, -2.2, 1.6), color=COST, sw=2) for x, f in zip(xi, fi)])
        envf = np.min([np.abs(x - y3) - f for x, f in zip(xi, fi)], axis=0)
        ef = E.curve(y3, np.clip(envf, -2.2, 1.6), color=TGT, sw=4)
        vh = VGroup(*[E.curve(y3, np.clip(np.abs(x - y3) - f - 0.6, -2.2, 1.6), color=COST, sw=2) for x, f in zip(xi, fi)])
        eh = DashedVMobject(E.curve(y3, np.clip(envf - 0.6, -2.2, 1.6), color=TGT, sw=4), num_dashes=50)
        r1l = VGroup(T("f^c", size=24, color=TGT).next_to(E.p(0, envf[0]), LEFT, buff=0.15),
                     T("h^c", size=24, color=TGT).next_to(E.p(0, envf[0] - 0.6), LEFT, buff=0.15))
        less = T("h = f + 0.6: higher loading prices, less room", size=24, color=MUTED).move_to([3.4, 1.65, 0])
        self.say("al_i")
        self.play(FadeOut(fact), FadeIn(rules[0]), run_time=0.6)
        self.play(LaggedStart(*[Create(v) for v in vf], lag_ratio=0.2), Create(ef), FadeIn(r1l[0]), run_time=1.0)
        self.hold(max(self.dur("al_i") * 0.4 - 1.6, 0.3))
        self.play(TransformFromCopy(vf, vh), Create(eh), FadeIn(r1l[1]), run_time=1.0)
        self.hold(max(self.remaining() - 1.5, 0.3))
        self.play(FadeIn(less), run_time=0.5)
        self.sync()

        pr = VGroup(M(r"f^c(y) \le c(x, y) - f(x)", size=32),
                    M(r"f(x) \le c(x, y) - f^c(y) \ \ \text{for every } y", size=32),
                    M(r"f(x) \le \min_y\ c(x, y) - f^c(y) = f^{c\bar c}(x)", size=32)) \
            .arrange(DOWN, buff=0.35, aligned_edge=LEFT).move_to([2.6, -0.3, 0])
        fit(pr, 7.6)
        prn = T("a minimum is below each term", size=22, color=MUTED).next_to(pr[0], UP, buff=0.15).align_to(pr[0], LEFT)
        self.say("al_ii")
        self.play(FadeOut(VGroup(vf, ef, vh, eh, r1l, less)), FadeIn(rules[1]), run_time=0.6)
        self.hold(max(self.dur("al_ii") * 0.18 - 0.6, 0.3))
        self.play(Write(pr[0]), FadeIn(prn), run_time=0.9)
        self.hold(max(self.dur("al_ii") * 0.3 - 0.9, 0.3))
        self.play(Write(pr[1]), run_time=0.9)
        self.hold(max(self.remaining() - 3.5, 0.3))
        self.play(Write(pr[2]), run_time=1.0)
        self.sync()

        sym = T("rule 2 with the two sides exchanged", size=24, color=MUTED).next_to(rules[2], RIGHT, buff=0.5)
        self.say("al_iii")
        self.play(FadeOut(VGroup(pr, prn)), FadeIn(rules[2]), run_time=0.6)
        self.play(FadeIn(sym), run_time=0.5)
        self.sync()

        iv = VGroup(M(r"f \le f^{c\bar c}", size=32), T("rule 2", size=22, color=MUTED),
                    M(r"\Rightarrow\ f^c \ge f^{c\bar c c}", size=32), T("rule 1", size=22, color=MUTED),
                    M(r"f^{c\bar c c} = (f^c)^{\bar c c} \ge f^c", size=32), T("rule 3, for g = f^c", size=22, color=MUTED))
        rows = VGroup(*[VGroup(iv[2 * k], iv[2 * k + 1]).arrange(RIGHT, buff=0.4) for k in range(3)]) \
            .arrange(DOWN, buff=0.35, aligned_edge=LEFT).move_to([2.6, -0.2, 0])
        eqt = tag("so the two are equal", ACC, size=22).next_to(rows, DOWN, buff=0.35)
        self.say("al_iv")
        self.play(FadeOut(sym), FadeIn(rules[3]), run_time=0.6)
        self.hold(max(self.dur("al_iv") * 0.15 - 0.6, 0.3))
        for k in range(3):
            self.play(FadeIn(rows[k]), run_time=0.6)
            self.hold(max(self.dur("al_iv") * 0.22 - 0.6, 0.3))
        self.play(FadeIn(eqt), run_time=0.4)
        self.sync()

        # check on three points
        tab = np.array(D["ct_table"])
        tt = Table3(tab, center=[2.8, 0.2, 0], color=COST, rows=("x=0", "x=1", "x=2"), cols=("y=0", "y=1", "y=2"),
                    title="c(x, y) − f(x)", title_color=COST)
        fv = VGroup(*[T(f"f = {num(v)}", size=22, color=SRC).move_to(tt.cell(i, 0) + LEFT * 1.75)
                      for i, v in enumerate(D["ct_f"])])
        circ = VGroup(*[Circle(radius=0.32, color=TGT, stroke_width=3).move_to(tt.cell(int(np.argmin(tab[:, j])), j))
                        for j in range(3)])
        fcv = tt.col_sums([num(v) for v in D["ct_fc"]], color=TGT, size=24)
        fcl = M(r"f^c", size=32, color=TGT).next_to(fcv, LEFT, buff=0.35)
        setup = T("points 0, 1, 2;  c = distance", size=24, color=MUTED).move_to([-3.6, 2.4, 0])
        self.say("al_example")
        self.play(FadeOut(VGroup(rows, eqt, ex)), rules.animate.shift(0.0), run_time=0.5)
        self.play(rules.animate.scale(1.0).move_to([-4.5, -0.6, 0]), FadeIn(setup), run_time=0.5)
        self.hold(max(self.dur("al_example") * 0.3 - 1.0, 0.3))
        self.play(FadeIn(tt), FadeIn(fv), run_time=0.8)
        self.hold(max(self.dur("al_example") * 0.3 - 0.8, 0.3))
        self.play(Create(circ), run_time=0.6)
        self.play(FadeIn(fcv), FadeIn(fcl), run_time=0.5)
        self.sync()

        ex2 = VGroup(VGroup(M(r"f = (0, 2, 1)", size=32, color=SRC), M(r"f^{c\bar c} = (1, 2, 1)", size=32, color=SRC),
                            T("higher: rule 2", size=22, color=MUTED)).arrange(RIGHT, buff=0.4),
                     VGroup(M(r"f^{c\bar c c} = (-1, -2, -1) = f^c", size=32, color=TGT),
                            T("rule 4", size=22, color=MUTED)).arrange(RIGHT, buff=0.4)) \
            .arrange(DOWN, buff=0.3, aligned_edge=LEFT).move_to([2.0, -2.85, 0])
        fit(ex2, 9.0)
        fcs = np.array(D["ct_fc"])
        tab2 = np.abs(np.arange(3)[:, None] - np.arange(3)[None, :]) - fcs[None, :]
        t2 = Table3(tab2, center=[-3.4, 0.7, 0], color=COST, rows=("x=0", "x=1", "x=2"), cols=("y=0", "y=1", "y=2"),
                    title="c(x, y) − f^c(y)", title_color=COST)
        rc2 = VGroup(*[Circle(radius=0.32, color=SRC, stroke_width=3).move_to(t2.cell(i, int(np.argmin(tab2[i, :]))))
                       for i in range(3)])
        rv2 = t2.row_sums([num(v) for v in D["ct_fcc"]], color=SRC, size=24)
        self.say("al_example2")
        self.play(FadeOut(rules), FadeOut(setup), tt.animate.shift(0.5 * UP), fv.animate.shift(0.5 * UP),
                  circ.animate.shift(0.5 * UP), fcv.animate.shift(0.5 * UP), fcl.animate.shift(0.5 * UP), run_time=0.6)
        self.play(FadeIn(t2), run_time=0.6)
        self.play(Create(rc2), FadeIn(rv2), run_time=0.7)
        self.play(FadeIn(ex2[0]), run_time=0.6)
        self.hold(max(self.dur("al_example2") * 0.55 - 2.5, 0.3))
        self.play(FadeIn(ex2[1]), run_time=0.6)
        self.sync()

        mean = VGroup(M(r"f \ \to\ f^{c\bar c}", size=40, color=SRC),
                      T("higher (rule 2), same best answer (rule 4)", size=26),
                      T("⇒  the bill can only grow", size=28, color=ACC)).arrange(DOWN, buff=0.3).move_to([0, 0.3, 0])
        self.say("al_meaning")
        self.play(FadeOut(VGroup(tt, fv, circ, fcv, fcl, ex2, t2, rc2, rv2)), run_time=0.5)
        self.play(FadeIn(mean[0]), run_time=0.5)
        self.hold(max(self.dur("al_meaning") * 0.4 - 1.0, 0.3))
        self.play(FadeIn(mean[1]), run_time=0.5)
        self.hold(max(self.remaining() - 1.5, 0.3))
        self.play(FadeIn(mean[2]), run_time=0.5)
        self.sync()

        dfn = VGroup(M(r"f = g^{\bar c} \ \text{ for some } g", size=38), T("is called c-concave", size=28, color=ACC)) \
            .arrange(DOWN, buff=0.25)
        dbox = SurroundingRectangle(dfn, color=ACC, buff=0.3, corner_radius=0.12)
        best = T("best prices: (f, f^c) with f c-concave", size=26, color=PHI).next_to(dbox, DOWN, buff=0.4)
        later = T("the name: chapter 5", size=22, color=MUTED).next_to(best, DOWN, buff=0.25)
        self.say("al_closed")
        self.play(FadeOut(mean), run_time=0.4)
        self.play(FadeIn(dfn), Create(dbox), run_time=0.8)
        self.hold(max(self.dur("al_closed") * 0.45 - 1.2, 0.3))
        self.play(FadeIn(best), run_time=0.5)
        self.hold(max(self.remaining() - 1.2, 0.3))
        self.play(FadeIn(later), run_time=0.4)
        self.end()


# ================================================================== S12
class S12_Alternate(RScene):
    def construct(self):
        head = self.section("4.5", "Alternating best answers")
        lp = VGroup(M(r"f", size=40, color=SRC), M(r"g = f^c", size=40, color=TGT), M(r"f = g^{\bar c}", size=40, color=SRC),
                    M(r"\cdots", size=40)).arrange(RIGHT, buff=0.9).move_to([0, 1.2, 0])
        arrs = VGroup(*[Arrow(lp[k].get_right(), lp[k + 1].get_left(), buff=0.15, color=MUTED, stroke_width=3)
                        for k in range(3)])
        up = T("each step can only raise the bill", size=26, color=ACC).move_to([0, -0.2, 0])
        q = T("does it reach the optimum?", size=26, color=MUTED).move_to([0, -0.9, 0])
        self.say("alt_idea")
        self.play(FadeIn(head), run_time=0.5)
        self.play(FadeIn(lp[0]), run_time=0.4)
        self.hold(max(self.dur("alt_idea") * 0.2 - 0.9, 0.3))
        self.play(GrowArrow(arrs[0]), FadeIn(lp[1]), run_time=0.6)
        self.play(GrowArrow(arrs[1]), FadeIn(lp[2]), GrowArrow(arrs[2]), FadeIn(lp[3]), run_time=0.8)
        self.hold(max(self.dur("alt_idea") * 0.3 - 1.4, 0.3))
        self.play(FadeIn(up), run_time=0.5)
        self.hold(max(self.remaining() - 1.6, 0.3))
        self.play(FadeIn(q), run_time=0.5)
        self.sync()

        sh = Shipping(xw=-4.3, xs=-2.0, y0=0.0, dy=1.4, size=0.56)
        tc = Table3(C, center=[3.0, 0.5, 0], color=COST, title="cost C", title_color=COST, cw=1.0, ch=0.66)
        ft = sh.f_tags([0, 0, 0])
        gt = sh.g_tags(["?", "?", "?"])
        Pb = Plane(0, 1, 3.4, 4.6, 5.3, 6.1, -2.9, 1.9)
        bl = Line(Pb.p(0, 3.4), Pb.p(0, 4.6), color=DIM, stroke_width=2)
        opt = DashedLine(Pb.p(-0.2, 4.4), Pb.p(1.2, 4.4), color=ACC, stroke_width=3)
        optl = T("4.4", size=22, color=ACC).next_to(opt, UP, buff=0.08)
        bills = D["sh_alt_bills"]
        lvl = ValueTracker(3.4)
        bar = always_redraw(lambda: Rectangle(width=0.45, height=max(Pb.sy(lvl.get_value() - 3.4), 0.01), stroke_width=0,
                                              fill_color=ACC, fill_opacity=0.7).move_to(Pb.p(0.5, 3.4), aligned_edge=DOWN))
        bv = always_redraw(lambda: T(f"bill {lvl.get_value():.1f}", size=22, color=ACC)
                           .next_to(Pb.p(0.5, 3.4), DOWN, buff=0.15))

        def circles(M_, axis):
            if axis == 0:   # column minima
                return VGroup(*[Circle(radius=0.29, color=TGT, stroke_width=3).move_to(tc.cell(int(np.argmin(M_[:, j])), j))
                                for j in range(3)])
            return VGroup(*[Circle(radius=0.29, color=SRC, stroke_width=3).move_to(tc.cell(i, int(np.argmin(M_[i, :]))))
                            for i in range(3)])
        f0, g0 = np.zeros(3), np.array(D["sh_alt_g"])
        f1 = np.array(D["sh_alt_f"])
        cm0 = circles(C - f0[:, None], 0)
        e_g0, _ = tc.new_entries(C - g0[None, :], color=COST)
        rm1 = circles(C - g0[None, :], 1)
        lab0 = T("column minima of C − f", size=22, color=TGT).next_to(tc.grid, DOWN, buff=0.2)
        lab1 = T("row minima of C − g", size=22, color=SRC).next_to(tc.grid, DOWN, buff=0.2)
        self.say("alt_run")
        self.play(FadeOut(VGroup(lp, arrs, up, q)), run_time=0.4)
        self.play(FadeIn(sh), FadeIn(ft), FadeIn(gt), FadeIn(tc), FadeIn(bl), FadeIn(bar), FadeIn(bv), Create(opt),
                  FadeIn(optl), run_time=0.8)
        self.hold(max(self.dur("alt_run") * 0.25 - 1.2, 0.3))
        self.play(Create(cm0), FadeIn(lab0), *[Transform(gt[j], sh.g_tags(g0)[j]) for j in range(3)],
                  lvl.animate.set_value(bills[0]), run_time=0.9)
        self.hold(max(self.dur("alt_run") * 0.3 - 0.9, 0.3))
        self.play(FadeOut(cm0), FadeOut(lab0), Transform(tc.entries, e_g0), run_time=0.6)
        self.play(Create(rm1), FadeIn(lab1), *[Transform(ft[i], sh.f_tags(f1)[i]) for i in range(3)],
                  lvl.animate.set_value(bills[1]), run_time=0.9)
        self.sync()

        e_f1, _ = tc.new_entries(C - f1[:, None], color=COST)
        cm2 = circles(C - f1[:, None], 0)
        lab2 = T("column minima again: 4, 4, 2", size=22, color=TGT).next_to(tc.grid, DOWN, buff=0.2)
        stuck = tag("stuck at 4.2 < 4.4", BAD, size=22).move_to([3.0, -2.5, 0])
        self.say("alt_stuck")
        self.play(FadeOut(rm1), FadeOut(lab1), Transform(tc.entries, e_f1), run_time=0.6)
        self.play(Create(cm2), FadeIn(lab2), *[Indicate(gt[j], color=TGT) for j in range(3)], run_time=0.9)
        self.hold(max(self.remaining() - 1.5, 0.3))
        self.play(FadeIn(stuck), run_time=0.5)
        self.sync()

        e_c, _ = tc.new_entries(C, color=COST)
        tight = VGroup(tc.frame_cell(0, 0, color=PLAN, sw=4), tc.frame_cell(0, 2, color=PLAN, sw=4))
        tl = T("tight: route price = cost", size=22, color=PLAN).next_to(tc.grid, DOWN, buff=0.2)
        mv = VGroup(T("+1 to f1, f2;   −1 to g1, g3", size=24, color=ACC),
                    T("→ (1, 3, 0) and (3, 4, 1): the best prices", size=24, color=ACC),
                    T("bill: +0.5 + 0.3 − 0.4 − 0.2 = +0.2", size=24, color=ACC)).arrange(DOWN, buff=0.12, aligned_edge=LEFT)
        mv.move_to([2.3, -2.55, 0])
        self.say("alt_why")
        self.play(FadeOut(cm2), FadeOut(lab2), FadeOut(stuck), Transform(tc.entries, e_c), run_time=0.5)
        self.play(Create(tight), FadeIn(tl), run_time=0.6)
        self.hold(max(self.dur("alt_why") * 0.3 - 1.1, 0.3))
        self.play(FadeOut(tl), FadeIn(mv[0]), run_time=0.5)
        self.hold(max(self.dur("alt_why") * 0.25 - 0.5, 0.3))
        self.play(FadeIn(mv[1]), *[Transform(ft[i], sh.f_tags(F_OPT)[i]) for i in range(3)],
                  *[Transform(gt[j], sh.g_tags(G_OPT)[j]) for j in range(3)], run_time=0.8)
        self.hold(max(self.dur("alt_why") * 0.2 - 0.8, 0.3))
        self.play(FadeIn(mv[2]), lvl.animate.set_value(4.4), run_time=0.8)
        self.sync()

        st = VGroup(T(f"start f = (0, 0, 1)  →  stalls at {num(D['sh_alt_from001'])}", size=26),
                    T(f"start f = (1, 0, 0)  →  reaches {num(D['sh_alt_from100'])}", size=26)) \
            .arrange(DOWN, buff=0.3, aligned_edge=LEFT).move_to([0, 0.3, 0])
        st[0][-3:].set_color(BAD)
        st[1][-3:].set_color(PLAN)
        dep = T("the outcome depends on the start", size=24, color=MUTED).next_to(st, UP, buff=0.5)
        self.say("alt_start")
        self.play(FadeOut(VGroup(sh, ft, gt, tc, tight, mv, bl, opt, optl)), FadeOut(bar), FadeOut(bv), run_time=0.5)
        self.play(FadeIn(dep), run_time=0.5)
        self.hold(max(self.dur("alt_start") * 0.25 - 1.0, 0.3))
        self.play(FadeIn(st[0]), run_time=0.5)
        self.hold(max(self.dur("alt_start") * 0.3 - 0.5, 0.3))
        self.play(FadeIn(st[1]), run_time=0.5)
        self.sync()

        yy = ENV["y"]
        Vs = np.array([np.abs(x - yy) - f for x, f in zip(ENV["xi"], ENV["fi"])])
        epsm = 0.35
        softv = -epsm * np.log(np.exp(-Vs / epsm).sum(axis=0))
        Hm = Plane(0, 4.8, -2.2, 1.8, -5.6, 1.6, -3.0, 1.4)
        hcurve = Hm.curve(yy, np.clip(ENV["envV"], -2.2, 1.8), color=TGT, sw=4)
        scurve = DashedVMobject(Hm.curve(yy, np.clip(softv, -2.2, 1.8), color=TGT, sw=4), num_dashes=40)
        hard = T("hard minimum: corners", size=24, color=TGT).move_to([4.3, 0.6, 0])
        soft = T("soft minimum: rounded (dashed)", size=24, color=TGT).move_to([4.3, -0.1, 0])
        ar = VGroup()
        card = VGroup(T("Lecture 7", size=30, color=ACC, weight=BOLD),
                      T("entropic regularisation · Sinkhorn's algorithm", size=26),
                      T("converges to the softened optimum, close to 4.4", size=24, color=MUTED)).arrange(DOWN, buff=0.18)
        cb = SurroundingRectangle(card, color=ACC, buff=0.3, corner_radius=0.12)
        cg = VGroup(cb, card).move_to([0, -1.4, 0])
        self.say("alt_sinkhorn")
        self.play(FadeOut(VGroup(st, dep)), run_time=0.4)
        self.play(Create(hcurve), FadeIn(hard), run_time=0.8)
        upto(self, "alt_sinkhorn", "take a weighted average")
        self.play(Create(scurve), FadeIn(soft), run_time=0.8)
        upto(self, "alt_sinkhorn", "Then alternating best answers")
        self.play(FadeOut(VGroup(hard, soft, hcurve, scurve)), FadeIn(cg), run_time=0.8)
        self.end()


# ================================================================== S13
class S13_Lipschitz(RScene):
    def construct(self):
        head = self.section("4.6", "c-transforms are as regular as the cost")
        L = Plane(0, 4.8, -1.4, 2.6, -6.0, 0.4, -2.8, 2.2)
        yy = ENV["y"]
        h = 0.6 + 0.35 * np.sin(1.6 * yy) + 0.12 * yy
        hc = L.curve(yy, h, color=PHI, sw=4)
        y0 = 2.0
        h0 = 0.6 + 0.35 * np.sin(1.6 * y0) + 0.12 * y0
        Lc = 1.0
        cone = VGroup(Polygon(L.p(y0, h0), L.p(y0 + 1.6, h0 + Lc * 1.6), L.p(y0 + 1.6, h0 - Lc * 1.6), stroke_width=0,
                              fill_color=ACC, fill_opacity=0.15),
                      Polygon(L.p(y0, h0), L.p(y0 - 1.6, h0 + Lc * 1.6), L.p(y0 - 1.6, h0 - Lc * 1.6), stroke_width=0,
                              fill_color=ACC, fill_opacity=0.15),
                      Line(L.p(y0 - 1.6, h0 - 1.6), L.p(y0 + 1.6, h0 + 1.6), color=ACC, stroke_width=2),
                      Line(L.p(y0 - 1.6, h0 + 1.6), L.p(y0 + 1.6, h0 - 1.6), color=ACC, stroke_width=2))
        cd = Dot(L.p(y0, h0), color=ACC, radius=0.08)
        ld = VGroup(M(r"|h(y) - h(y')| \le L\,|y - y'|", size=34), T("never steeper than slope L", size=24, color=MUTED)) \
            .arrange(DOWN, buff=0.2).move_to([3.7, 0.8, 0])
        self.say("lip_def")
        self.play(FadeIn(head), Create(hc), run_time=1.0)
        self.hold(max(self.dur("lip_def") * 0.35 - 1.0, 0.3))
        self.play(FadeIn(cone), FadeIn(cd), FadeIn(ld[1]), run_time=0.8)
        self.hold(max(self.remaining() - 2.2, 0.3))
        self.play(Write(ld[0]), run_time=0.9)
        self.sync()

        xi, fi = ENV["xi"], ENV["fi"]
        vs = VGroup(*[L.curve(yy, np.clip(np.abs(x - yy) - f, -1.4, 2.6), color=COST, sw=2) for x, f in zip(xi, fi)])
        env = ENV["envV"]
        ec = L.curve(yy, np.clip(env, -1.4, 2.6), color=TGT, sw=5)
        cl = VGroup(T("lower envelope of", size=26), T("L-Lipschitz curves", size=26),
                    T("is L-Lipschitz", size=26, color=TGT)).arrange(DOWN, buff=0.12).move_to([3.7, 0.8, 0])
        self.say("lip_claim")
        self.play(FadeOut(VGroup(hc, cone, cd, ld)), run_time=0.4)
        self.play(LaggedStart(*[Create(v) for v in vs], lag_ratio=0.12), run_time=1.0)
        self.play(Create(ec), FadeIn(cl), run_time=0.8)
        self.sync()

        ya, yb = 1.7, 3.0
        k = int(np.argmin([abs(x - ya) - f for x, f in zip(xi, fi)]))
        ia, ib = int(np.argmin(np.abs(yy - ya))), int(np.argmin(np.abs(yy - yb)))
        ci = L.curve(yy, np.clip(np.abs(xi[k] - yy) - fi[k], -1.4, 2.6), color=ACC, sw=4)
        mk = VGroup(DashedLine(L.p(ya, -1.4), L.p(ya, env[ia]), color=MUTED, stroke_width=2),
                    DashedLine(L.p(yb, -1.4), L.p(yb, max(env[ib], -1.4)), color=MUTED, stroke_width=2),
                    T("y", size=24, color=MUTED).next_to(L.p(ya, -1.4), DOWN, buff=0.1),
                    T("y′", size=24, color=MUTED).next_to(L.p(yb, -1.4), DOWN, buff=0.1))
        chain = VGroup(M(r"\text{env}(y') \le \text{curve}_i(y')", size=30),
                       M(r"\le \text{curve}_i(y) + L\,|y - y'|", size=30),
                       M(r"= \text{env}(y) + L\,|y - y'|", size=30)).arrange(DOWN, buff=0.22, aligned_edge=LEFT)
        chain.move_to([3.6, 0.4, 0])
        ci_l = T("curve i: the lowest at y", size=22, color=ACC).next_to(chain, UP, buff=0.35)
        both = T("exchange y and y′: both ways", size=22, color=MUTED).next_to(chain, DOWN, buff=0.35)
        self.say("lip_proof")
        self.play(FadeOut(cl), FadeIn(mk), run_time=0.6)
        self.play(Create(ci), FadeIn(ci_l), run_time=0.7)
        self.hold(max(self.dur("lip_proof") * 0.2 - 1.3, 0.3))
        for r in chain:
            self.play(FadeIn(r), run_time=0.5)
            self.hold(max(self.dur("lip_proof") * 0.13 - 0.5, 0.3))
        self.hold(max(self.remaining() - 3.0, 0.3))
        self.play(FadeIn(both), run_time=0.5)
        self.sync()

        mm = VGroup(M(r"c(x, y) = |x - y|", size=34),
                    T("moving y changes it by at most the move", size=22, color=MUTED),
                    T("⇒ every c-transform is 1-Lipschitz", size=26, color=TGT)).arrange(DOWN, buff=0.22)
        mm.move_to([3.6, 0.4, 0])
        self.say("lip_meaning")
        self.play(FadeOut(VGroup(chain, ci_l, both, ci, mk)), run_time=0.5)
        self.hold(max(self.dur("lip_meaning") * 0.4 - 0.5, 0.3))
        self.play(FadeIn(mm[0]), FadeIn(mm[1]), run_time=0.7)
        self.hold(max(self.remaining() - 2.2, 0.3))
        self.play(FadeIn(mm[2]), Indicate(ec, color=TGT, scale_factor=1.0), run_time=0.8)
        self.sync()

        th = VGroup(T("better and better candidates:", size=24), T("same slope bound, bounded after a shift", size=24),
                    T("⇒ they settle on a limit:", size=26, color=ACC),
                    T("the best bill is reached", size=26, color=ACC)) \
            .arrange(DOWN, buff=0.13).move_to([3.6, -2.2, 0])
        rngc = np.random.default_rng(5)
        noise = rngc.uniform(-0.8, 0.8, len(fi))
        seq = []
        for k_, a_ in enumerate((1.0, 0.55, 0.3, 0.12)):
            e2 = np.min([np.abs(x - yy) - f for x, f in zip(xi, np.array(fi) + a_ * noise)], axis=0)
            seq.append(L.curve(yy, np.clip(e2, -1.4, 2.6), color=TGT, sw=2).set_stroke(opacity=0.35 + 0.12 * k_))
        bestl = T("the limit", size=22, color=ACC).next_to(ec.get_end(), RIGHT, buff=0.12)
        K = "lip_theory"
        self.say(K)
        self.play(mm.animate.shift(1.4 * UP), ec.animate.set_stroke(opacity=0.0), run_time=0.4)
        upto(self, K, "The candidates can be taken")
        self.play(FadeIn(th[0]), Create(seq[0]), run_time=0.7)
        for c_ in seq[1:]:
            self.play(Create(c_), run_time=0.45)
        upto(self, K, "On a bounded space")
        self.play(FadeIn(th[1]), run_time=0.4)
        upto(self, K, "A theorem of analysis")
        self.play(FadeIn(th[2]), run_time=0.5)
        upto(self, K, "their limit reaches it")
        self.play(ec.animate.set_stroke(opacity=1.0).set_color(ACC), FadeIn(bestl), FadeIn(th[3]), run_time=0.7)
        self.sync()

        frame, items, box = recap_box(["the c-transform f^c is the best answer to f",
                                       "discrete: column minima;  continuous: a lower envelope",
                                       "one potential is enough: the semi-dual",
                                       "a third transform adds nothing; best f can be c-concave",
                                       "alternating best answers can stall",
                                       "c-transforms are as regular as the cost"])
        box.move_to(0.2 * DOWN)
        self.play(FadeOut(Group(*[m for m in self.mobjects if m is not head])), run_time=0.6)
        self.play(FadeIn(frame), run_time=0.4)
        self.reveal("lip_recap", items)
        self.end()


# ================================================================== S14
class S14_Recap1(RScene):
    def construct(self):
        ttl = T("Summary of part 1", size=44, weight=BOLD).move_to([0, 3.0, 0])
        line = Line(LEFT * 2.2, RIGHT * 2.2, color=ACC, stroke_width=3).next_to(ttl, DOWN, buff=0.2)
        self.say("rc1_title")
        self.play(FadeIn(ttl), Create(line), run_time=0.8)
        self.sync()

        def row(icon, text, y):
            t = T(text, size=28)
            icon.move_to([-4.6, y, 0])
            t.next_to([-3.4, y, 0], RIGHT, buff=0)
            return VGroup(icon, t)
        ic1 = VGroup(T("4.4", size=26, color=ACC), T("=", size=26), T("4.4", size=26, color=PLAN)).arrange(RIGHT, buff=0.12)
        ic2 = VGroup(Line(LEFT * 0.9, RIGHT * 0.9, color=DIM, stroke_width=2),
                     Rectangle(width=0.9, height=0.12, stroke_width=0, fill_color=ACC, fill_opacity=0.6).move_to(0.45 * LEFT),
                     Rectangle(width=0.9, height=0.12, stroke_width=0, fill_color=PLAN, fill_opacity=0.6).move_to(0.45 * RIGHT),
                     Line(0.2 * UP, 0.2 * DOWN, color=ACC, stroke_width=4))
        xs = np.linspace(-1, 1, 30)
        ic3 = VGroup(VMobject(color=COST, stroke_width=3).set_points_smoothly([np.array([x * 0.8, 0.5 * x * x - 0.25, 0]) for x in xs]),
                     Dot([0, -0.25, 0], color=PLAN, radius=0.08))
        ic4 = VGroup(*[VMobject(color=COST, stroke_width=2).set_points_as_corners(
            [np.array([c - 0.5, 0.25 + 0.0, 0]), np.array([c, -0.25 + 0.15 * k, 0]), np.array([c + 0.5, 0.25, 0])])
            for k, c in enumerate((-0.45, 0.0, 0.45))])
        ic4.add(VMobject(color=TGT, stroke_width=4).set_points_as_corners(
            [np.array([-0.95, 0.25, 0]), np.array([-0.45, -0.25, 0]), np.array([-0.22, -0.02, 0]),
             np.array([0.0, -0.1, 0]), np.array([0.25, 0.12, 0]), np.array([0.45, 0.05, 0]), np.array([0.95, 0.25, 0])]))
        rows = [row(ic1, "a matching bill certifies the plan", 1.5),
                row(ic2, "min cost = max bill (Kantorovich duality)", 0.4),
                row(ic3, "with optimal prices, mass only where slack = 0", -0.7),
                row(ic4, "best answer = c-transform: one potential is enough", -1.8)]
        for key, r in zip(("rc1_certify", "rc1_duality", "rc1_slack", "rc1_ctrans"), rows):
            self.say(key)
            self.play(FadeIn(r[0]), FadeIn(r[1], shift=0.1 * RIGHT), run_time=0.7)
            self.sync()

        card = VGroup(T("Part 2", size=30, color=ACC, weight=BOLD),
                      T("Brenier · semi-discrete transport · W1 · Wasserstein GANs", size=26)).arrange(DOWN, buff=0.15)
        cb = SurroundingRectangle(card, color=ACC, buff=0.25, corner_radius=0.12)
        cg = VGroup(cb, card).move_to([0, -3.05, 0])
        self.say("rc1_next")
        self.play(FadeIn(cg), run_time=0.8)
        self.end()
