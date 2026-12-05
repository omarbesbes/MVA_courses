"""Part 2 of the Lecture 5 film, scenes S15 to S21: comparing SW with W, the exercise sheet, Monte Carlo.
Every number on screen comes from data/l5.json or data/*.npz (data/compute.py), through l5lib."""

import itertools

from l5lib import *

CR = load_npz("cross_profile.npz")
CR_PHI, CR_COST = np.degrees(CR["phi"]), CR["cost"]
CA, CB = np.array(D["cross_a"]), np.array(D["cross_b"])
TH30 = float(D["c4_theta_deg"])


def c4_plane():
    return Plane(-0.5, 6.0, -0.5, 3.5, -6.6, -1.0, -1.3, 2.1)


def c4_arrows(P, color=PLAN, sw=4, angle=-0.7, shrink=0.13):
    """The best matching of the 4 + 4 clouds, slightly bent so no arrow runs through another dot."""
    out = VGroup()
    for i in range(4):
        s, e = P.p(*C4_MU[i]), P.p(*C4_NU[int(C4_PERM[i])])
        d = (e - s) / np.linalg.norm(e - s)
        out.add(CurvedArrow(s + d * shrink, e - d * shrink, angle=angle, color=color, stroke_width=sw,
                            tip_length=0.18))
    return out


def mono(text, size=22, color=INK):
    return Text(text, font="DejaVu Sans Mono", font_size=size, color=color)


def stack_bar(parts, x, y0, scale, width=0.8):
    """A vertical stacked bar: parts = [(value, colour, opacity)] from the bottom up."""
    g, y = VGroup(), y0
    for v, c, op in parts:
        r = Rectangle(width=width, height=max(v * scale, 0.02), stroke_width=0, fill_color=c, fill_opacity=op)
        r.move_to([x, y, 0], aligned_edge=DOWN)
        g.add(r)
        y += v * scale
    return g


# ================================================================== S15
class S15_Intro2(RScene):
    def construct(self):
        sup = T("Optimal Transport for Machine Learning  ·  Lecture 5", size=28, color=MUTED)
        t1 = T("Sliced optimal transport", size=66, weight=BOLD)
        t2 = T("Part 2", size=40, color=SLICED, weight=BOLD)
        title = VGroup(sup, t1, t2).arrange(DOWN, buff=0.35)
        self.say("i2_hello")
        self.play(FadeIn(sup), FadeIn(t1, shift=0.2 * UP), run_time=1.0)
        self.play(FadeIn(t2), run_time=0.6)
        self.sync()

        P = c4_plane()
        mu = dots(P, C4_MU, SRC)
        ln = dir_line(P, TH30)
        fs, ds = feet(P, C4_MU, TH30, SRC)
        ar = theta_arrow(P, TH30, length=1.2)
        al = T("θ, length 1", size=22, color=DIR).next_to(ar, DOWN, buff=0.2).shift(0.4 * RIGHT)   # below the line, clear of the feet
        nl = NumberLine1(-0.5, 4.0, 0.6, 6.4, y=0.4, ticks=range(0, 5))
        pr = np.array(D["c4_proj_mu"])
        sl = nl.bars(pr, [0.25] * 4, SRC, scale=2.0)
        st = T("the slice μ^θ: each point moves to ⟨θ, x⟩", size=24, color=SRC).next_to(nl.line, DOWN, buff=0.7)
        st.align_to(nl.line, LEFT)
        self.say("i2_slice")
        self.play(FadeOut(title), run_time=0.6)
        self.play(FadeIn(mu), Create(ln), GrowArrow(ar), FadeIn(al), run_time=0.9)
        upto(self, "i2_slice", "The slice of")
        self.play(Create(ds), FadeIn(fs), run_time=0.8)
        self.play(FadeIn(nl.axis), FadeIn(sl), FadeIn(st), run_time=0.8)
        self.sync()

        f = M(r"SW_p^p(\mu, \nu) = \mathop{\mathbb{E}}_{\theta\ \text{uniform}} \Big[ W_p^p(\mu^\theta, \nu^\theta) \Big]",
              size=44)
        f2 = T("each slice cost: sort and match.   SW_p = its p-th root: a distance", size=26, color=MUTED)
        fg = VGroup(f, f2).arrange(DOWN, buff=0.4).move_to([0, 0.3, 0])
        self.say("i2_def")
        self.clear_all()
        self.play(FadeIn(f), run_time=0.9)
        upto(self, "i2_def", "SW p is its")
        self.play(FadeIn(f2), run_time=0.6)
        self.sync()

        X = Plane(-1.6, 1.6, -1.6, 1.6, -6.4, -3.2, -1.4, 1.8)
        cr = VGroup(Line(X.p(-1.5, 0), X.p(1.5, 0), color=DIM, stroke_width=1.5),
                    Line(X.p(0, -1.5), X.p(0, 1.5), color=DIM, stroke_width=1.5),
                    dots(X, CA, SRC, r=0.11), dots(X, CB, TGT, r=0.11))
        ct = T("the cross", size=26, color=ACC).next_to(X.p(0, 1.6), UP, buff=0.15)
        PP = profile_plane(-1.6, 6.0, -1.4, 1.6, ymax=1.0)
        pax = profile_axes(PP)
        cur = PP.curve(CR_PHI[::4], CR_COST[::4], color=SLICED, sw=4)
        ft = M(r"1 - |\sin 2\varphi|", size=32, color=SLICED).next_to(PP.p(180, 1.0), UP, buff=0.2)
        lvl = DashedLine(PP.p(0, D["cross_sw2sq"]), PP.p(360, D["cross_sw2sq"]), color=SLICED, stroke_width=3)
        res = T(f"SW₂² ≈ {num(D['cross_sw2sq'])}      W₂² = 2", size=30, color=SLICED).move_to([1.0, -2.8, 0])
        res[-5:].set_color(COST)
        self.say("i2_cross")
        self.play(FadeOut(fg), FadeIn(cr), FadeIn(ct), run_time=0.8)
        upto(self, "i2_cross", "The slice cost")
        self.play(FadeIn(pax), Create(cur), FadeIn(ft), run_time=1.2)
        upto(self, "i2_cross", "SW 2 squared")
        self.play(Create(lvl), FadeIn(res), run_time=0.8)
        self.sync()

        plan = bullets(["Chapter 6 · Comparing SW with W, and the exercise sheet",
                        "Chapter 7 · Computing SW in practice",
                        "Chapter 8 · A rate that does not depend on the dimension",
                        "Chapter 9 · Slicing at work"], size=30, buff=0.45).move_to([0, -0.2, 0])
        pt = T("Plan of part 2", size=36, color=ACC, weight=BOLD).next_to(plan, UP, buff=0.6)
        self.say("i2_plan")
        self.clear_all()
        self.play(FadeIn(pt), run_time=0.5)
        for i, ln_ in enumerate(plan):
            upto(self, "i2_plan", f"Chapter {6 + i}")
            self.play(FadeIn(ln_, shift=0.1 * UP), run_time=0.5)
        self.end()


# ================================================================== S16
class S16_Projected(RScene):
    def construct(self):
        head = chapter_card(self, 6, "Comparing SW with W", "cp_title", header=("6.1", "Projecting a plan"))
        q = T(f"the cross: {num(D['cross_sw2sq'])} against 2.   Is SW always the smaller one?", size=30)
        q.move_to([0, 0.6, 0])
        pr = tag("Proposition 1", color=ACC, size=26).next_to(q, DOWN, buff=0.5)
        pf = T("the proof projects a plan", size=26, color=MUTED).next_to(pr, DOWN, buff=0.35)
        self.say("cp_q")
        self.play(FadeIn(q), run_time=0.7)
        upto(self, "cp_q", "Proposition 1")
        self.play(FadeIn(pr), run_time=0.5)
        upto(self, "cp_q", "The proof")
        self.play(FadeIn(pf), run_time=0.5)
        self.sync()

        P = c4_plane()
        mu, nu = dots(P, C4_MU, SRC), dots(P, C4_NU, TGT)
        arr = c4_arrows(P)
        ct = T(f"best plan: cost {num(D['c4_w2sq'])}", size=26, color=PLAN).move_to([3.4, 1.8, 0])
        ex = T("each arrow carries mass from x to y", size=24, color=MUTED).next_to(ct, DOWN, buff=0.3)
        self.say("cp_plan")
        self.play(FadeOut(VGroup(q, pr, pf)), run_time=0.5)
        upto(self, "cp_plan", "Think of it")
        self.play(FadeIn(ex), run_time=0.5)
        upto(self, "cp_plan", "Here are")
        self.play(FadeIn(mu), FadeIn(nu), run_time=0.6)
        self.play(LaggedStart(*[Create(a) for a in arr], lag_ratio=0.2), FadeIn(ct), run_time=1.0)
        self.sync()

        ln = dir_line(P, TH30)
        fa, da = feet(P, C4_MU, TH30, SRC)
        fb, db = feet(P, C4_NU, TH30, TGT)
        pa, pb = np.array(D["c4_proj_mu"]), np.array(D["c4_proj_nu"])
        perm = [int(i) for i in C4_PERM]
        proj_cost = float(np.mean((pb[perm] - pa) ** 2))
        sort_cost = slice_costs_sorted(pa, pb)
        claim(self, "cp_bound: the drawn projected arrows cost 8.27, the sorted matching of the same slices 8.24",
              (round(proj_cost, 3), round(sort_cost, 3)), np.allclose(pa, C4_MU @ unit(30), atol=1e-5)
              and abs(proj_cost - D["c4_proj_plan_cost"]) < 1e-4 and abs(sort_cost - D["c4_slice_cost"]) < 1e-4
              and sort_cost <= proj_cost)
        nl = NumberLine1(-0.5, 6.5, -6.2, 2.6, y=-2.0, ticks=range(0, 7), label_ticks=False)
        nlt = VGroup(*[T(str(k), size=20, color=MUTED).next_to(nl.x(k), DOWN, buff=0.6) for k in (0, 2, 4, 6)])
        da_, db_ = nl.dots(pa, SRC), nl.dots(pb, TGT, side=-1)
        pj = nl.match(pa, pb[perm], off=0.57)     # steeper arrows: from the tops of the orange marks to below the blue
        tl = T("θ at 30°", size=24, color=DIR).move_to([3.4, 0.4, 0])
        pt = T("projected arrows: from ⟨θ, x⟩ to ⟨θ, y⟩, same mass", size=24, color=PLAN).move_to([3.0, -0.4, 0])
        fit(pt, 7.4)
        self.say("cp_project")
        self.play(Create(ln), FadeIn(tl), run_time=0.7)
        self.play(Create(da), Create(db), FadeIn(fa), FadeIn(fb), run_time=1.0)
        upto(self, "cp_project", "Each arrow becomes")
        self.play(FadeIn(nl.axis), FadeIn(nlt), FadeIn(da_), FadeIn(db_), run_time=0.6)
        self.play(LaggedStart(*[GrowArrow(a) for a in pj], lag_ratio=0.2), FadeIn(pt), run_time=1.0)
        self.sync()

        ba = nl.bars(pa, [0.25] * 4, SRC, scale=1.6)
        bb = nl.bars(pb, [0.25] * 4, TGT, side=-1, scale=1.6)
        it = para(["mass leaving the orange coordinates", "= the slice of μ;  mass arriving = the slice of ν",
                   "→ a plan between the slices"], size=24)
        it.move_to([3.3, -0.25, 0])
        ex2 = tag("exercise 2 (a)", color=ACC, size=24).move_to([3.4, 1.15, 0])
        self.say("cp_isplan")
        self.play(FadeOut(pt), FadeOut(ex), FadeOut(tl), ReplacementTransform(da_, ba), ReplacementTransform(db_, bb),
                  run_time=0.8)
        self.play(FadeIn(it), run_time=0.7)
        upto(self, "cp_isplan", "This is part a")
        self.play(FadeIn(ex2), run_time=0.5)
        self.sync()

        nl2 = NumberLine1(-0.5, 6.5, -6.2, 2.6, y=-3.25, ticks=range(0, 7), label_ticks=False)
        sa, sb = np.sort(pa), np.sort(pb)
        g2 = VGroup(nl2.axis, nl2.bars(pa, [0.25] * 4, SRC, scale=1.6), nl2.bars(pb, [0.25] * 4, TGT, side=-1, scale=1.6),
                    nl2.match(sa, sb, color=SLICED, off=0.57))
        c1 = T(f"projected arrows: {num(D['c4_proj_plan_cost'])}", size=24, color=PLAN).next_to(nl.line, RIGHT, buff=0.3)
        c2 = T(f"sorted matching: {num(D['c4_slice_cost'])}", size=24, color=SLICED).next_to(nl2.line, RIGHT, buff=0.3)
        ub = T("any plan ≥ the best plan", size=26, color=ACC).move_to([3.4, 0.4, 0])
        le = T(f"{num(D['c4_slice_cost'])} ≤ {num(D['c4_proj_plan_cost'])}   (p = 2, θ at 30°)", size=28,
               color=ACC, weight=BOLD).move_to([3.0, -0.4, 0])
        self.say("cp_bound")
        self.play(FadeOut(it), FadeOut(ex2), FadeOut(nlt), FadeIn(ub), run_time=0.6)
        upto(self, "cp_bound", "So, in every direction")
        self.play(FadeIn(c1), run_time=0.5)
        upto(self, "cp_bound", "Here, with p")
        self.play(FadeIn(g2), FadeIn(c2), run_time=0.9)
        self.play(FadeIn(le), run_time=0.6)
        self.end()


# ================================================================== S17
class S17_Bound(RScene):
    def construct(self):
        head = self.section("6.2", "Average over directions")
        l1 = M(r"SW_p^p \le \text{average over } \theta \text{ of } \Big[\text{average over arrows of } "
               r"|\langle \theta, y - x \rangle|^p\Big]", size=30)
        l2 = M(r"= \text{average over arrows of } \Big[\text{average over } \theta \text{ of } "
               r"|\langle \theta, z \rangle|^p\Big], \quad z = y - x", size=30)
        for m in (l1, l2):
            fit(m, 12.6)
        ch = VGroup(l1, l2).arrange(DOWN, buff=0.3, aligned_edge=LEFT).move_to([0, 2.1, 0])
        self.say("bd_avg")
        self.play(FadeIn(head), FadeIn(l1), run_time=0.8)
        upto(self, "bd_avg", "and exchange")
        self.play(FadeIn(l2), run_time=0.8)
        self.sync()

        Q = Plane(-1.6, 1.6, -1.6, 1.6, -6.4, -3.0, -3.0, 0.4)
        z = np.array([1.25, 0.55])
        ax = VGroup(Line(Q.p(-1.5, 0), Q.p(1.5, 0), color=DIM, stroke_width=1),
                    Line(Q.p(0, -1.5), Q.p(0, 1.5), color=DIM, stroke_width=1))
        za = arrow_vec(Q.p(0, 0), Q.p(*z), color=WHITE_PT, sw=5)
        zl = T("z", size=26, color=WHITE_PT).next_to(Q.p(*z), UR, buff=0.05)
        ang = ValueTracker(70.0)

        def proj():
            d = ang.get_value()
            u = unit(d)
            c = float(z @ u)
            return VGroup(dir_line(Q, d), DashedLine(Q.p(*z), Q.p(*(c * u)), color=MUTED, stroke_width=2),
                          Line(Q.p(0, 0), Q.p(*(c * u)), color=PLAN, stroke_width=7))

        pg = always_redraw(proj)
        ro = always_redraw(lambda: T(f"projected length: {num(abs(float(z @ unit(ang.get_value()))))}", size=24,
                                     color=PLAN).move_to([-4.7, -3.45, 0]))
        a1 = M(r"\text{average over } \theta \text{ of } |\langle \theta, z \rangle|^p = c(d, p)\, |z|^p", size=34)
        a1.move_to([2.6, 0.2, 0])
        a2 = para(["the same for every direction of z:", "depends only on d and p"], size=24, color=MUTED)
        a2.next_to(a1, DOWN, buff=0.3)
        self.say("bd_arrow")
        self.play(Create(ax), GrowArrow(za), FadeIn(zl), run_time=0.7)
        self.add(pg, ro)
        self.play(ang.animate.set_value(250), run_time=4.0, rate_func=linear)
        upto(self, "bd_arrow", "The fraction does not")
        self.play(FadeIn(a1), run_time=0.7)
        upto(self, "bd_arrow", "It only depends")
        self.play(FadeIn(a2), run_time=0.6)
        self.sync()

        c2 = VGroup(M(r"p = 2: \ \text{average of } \langle \theta, z \rangle^2 = \frac{|z|^2}{d}", size=32),
                    M(r"\Rightarrow\ c(d, 2) = \frac{1}{d}", size=34, color=ACC)).arrange(RIGHT, buff=0.4)
        fit(c2, 8.8)
        c2.next_to(a2, DOWN, buff=0.45)
        t4 = T("(chapter 4)", size=22, color=MUTED).next_to(c2, DOWN, buff=0.15)
        self.say("bd_c2")
        self.play(FadeIn(c2[0]), FadeIn(t4), run_time=0.8)
        upto(self, "bd_c2", "So c(d, 2)")
        self.play(FadeIn(c2[1]), run_time=0.6)
        self.sync()

        pg.clear_updaters()
        ro.clear_updaters()
        res = boxed(VGroup(M(r"SW_p^p \le c(d, p)\, W_p^p", size=44, color=ACC),
                           M(r"SW_2 \le \frac{W_2}{\sqrt d}", size=44, color=ACC)).arrange(RIGHT, buff=1.2), color=ACC)
        res.move_to([0, -0.4, 0])
        self.say("bd_result")
        self.clear_all(keep=(head,))
        self.play(FadeIn(res[0]), FadeIn(res[1][0]), run_time=0.8)
        upto(self, "bd_result", "For p equal to 2")
        self.play(FadeIn(res[1][1]), run_time=0.7)
        self.sync()

        h2 = new_section(self, head, "6.3", "Checks and the equality case")
        k2, k10 = D["kappa_d2"], D["kappa_d10"]
        ph = np.linspace(0, 2 * np.pi, 7200, endpoint=False)
        c21, c22 = float(np.mean(np.abs(np.cos(ph)))), float(np.mean(np.cos(ph) ** 2))
        claim(self, "bd_c_values: over uniform directions of the plane, mean |cos| = 2/pi, mean cos^2 = 1/2; "
              "in d = 10, mean of a squared coordinate = 0.1", (round(c21, 4), round(c22, 4), round(D["kappa_d10_mc"][1], 4)),
              abs(c21 - k2[0]) < 1e-3 and abs(c22 - k2[1]) < 1e-3 and abs(k10[1] - 0.1) < 1e-6
              and abs(D["kappa_d10_mc"][1] - 0.1) < 0.005)
        rows = [("d = 2, p = 1", f"2/π ≈ {num(k2[0])}"), ("d = 2, p = 2", f"½ = {num(k2[1])}"),
                ("d = 10, p = 2", f"{num(k10[1], 1)}")]
        tab = VGroup()
        for a, b in rows:
            tab.add(VGroup(T(a, size=28, color=MUTED), T(b, size=28, color=ACC)).arrange(RIGHT, buff=0.8))
        tab.arrange(DOWN, buff=0.35, aligned_edge=LEFT).move_to([-3.0, 0.6, 0])
        tt = T("the fraction c(d, p)", size=28, color=ACC).next_to(tab, UP, buff=0.4).align_to(tab, LEFT)
        le1 = para(["always ≤ 1: a projected arrow", "is never longer than the arrow", "→ SW_p ≤ W_p"], size=26)
        le1.move_to([3.6, 0.6, 0])
        self.say("bd_c_values")
        self.play(FadeOut(res), FadeIn(tt), run_time=0.6)
        for i, ph in enumerate(["in the plane", "and one half", "In dimension 10"]):
            upto(self, "bd_c_values", ph)
            self.play(FadeIn(tab[i]), run_time=0.5)
        upto(self, "bd_c_values", "It is always")
        self.play(FadeIn(le1[:2]), run_time=0.6)
        upto(self, "bd_c_values", "So SW p")
        self.play(FadeIn(le1[2]), run_time=0.5)
        self.sync()

        chk = T(f"the cross:  {num(D['cross_check_lhs'])} ≤ ½ · 2 = {num(D['cross_check_rhs'], 0)}", size=32)
        claim(self, "bd_check: the cross, SW2 squared 0.36 <= c(2, 2) W2 squared = 1/2 x 2",
              round(float(CR_COST[CR_PHI < 360].mean()), 3), CR_COST[CR_PHI < 360].mean() <= 0.5 * D["cross_w2sq"]
              and D["cross_check_rhs"] == 0.5 * D["cross_w2sq"])
        tick = T("✓", size=40, color=GOOD).next_to(chk, RIGHT, buff=0.3)
        cg = VGroup(chk, tick).move_to([0, -2.2, 0])
        self.say("bd_check")
        self.play(FadeIn(chk), run_time=0.7)
        upto(self, "bd_check", "True")
        self.play(FadeIn(tick, scale=0.5), run_time=0.4)
        self.sync()

        Q2 = Plane(-1.0, 4.5, -1.0, 3.5, -6.6, -1.6, -2.8, 1.4)
        X0 = np.array(D["s3_X"])
        zz = np.array([1.6, -0.6])
        p0, p1 = dots(Q2, X0, SRC), dots(Q2, X0 + zz, TGT)
        zs = VGroup(*[link(Q2, q_, q_ + zz, color=PLAN, sw=3) for q_ in X0])
        eq = VGroup(M(r"W_2 \ge \sqrt d \cdot SW_2 = |z|", size=34),
                    T("moving every point by z costs |z|²", size=26),
                    M(r"\Rightarrow\ W_2 = |z|: \ \text{equality}", size=36, color=ACC)).arrange(DOWN, buff=0.4)
        eq.move_to([3.0, -0.6, 0])
        self.say("bd_equal")
        self.clear_all(keep=(h2,))
        self.play(FadeIn(p0), run_time=0.4)
        upto(self, "bd_equal", "Take a translation")
        self.play(LaggedStart(*[GrowArrow(a) for a in zs], lag_ratio=0.2), FadeIn(p1), run_time=1.0)
        upto(self, "bd_equal", "The bound gives")
        self.play(FadeIn(eq[0]), run_time=0.6)
        upto(self, "bd_equal", "And moving every")
        self.play(FadeIn(eq[1]), run_time=0.6)
        upto(self, "bd_equal", "So moving every")
        self.play(FadeIn(eq[2]), run_time=0.6)
        self.end()


# ================================================================== S18
def e2_cost(deg):
    c, s = np.cos(np.radians(deg)), np.sin(np.radians(deg))
    return np.minimum(c ** 2, 9 * s ** 2)


class S18_Strict(RScene):
    def construct(self):
        head = self.section("6.4", "The projected plan is not always best")
        q = T("Is the projected plan always the best plan between the slices?", size=30).move_to([0, 0.8, 0])
        ex = tag("exercise 2 (b)", color=ACC, size=26).next_to(q, DOWN, buff=0.45)
        no = T("No.", size=40, color=BAD, weight=BOLD).next_to(ex, DOWN, buff=0.45)
        self.say("st_q")
        self.play(FadeIn(head), FadeIn(q), run_time=0.7)
        upto(self, "st_q", "This is part b")
        self.play(FadeIn(ex), run_time=0.5)
        upto(self, "st_q", "The answer")
        self.play(FadeIn(no), run_time=0.5)
        self.sync()

        E = Plane(-0.6, 1.6, -0.5, 3.5, -6.4, -4.0, -1.5, 2.6)
        A, B = np.array(D["e2_a"]), np.array(D["e2_b"])
        da, db = dots(E, A, SRC, r=0.11), dots(E, B, TGT, r=0.11)
        la = VGroup(T("(0, 0)", size=20, color=SRC).next_to(da[0], LEFT, buff=0.12),
                    T("(1, 3)", size=20, color=SRC).next_to(da[1], RIGHT, buff=0.12))
        lb = VGroup(T("(1, 0)", size=20, color=TGT).next_to(db[0], RIGHT, buff=0.12),
                    T("(0, 3)", size=20, color=TGT).next_to(db[1], LEFT, buff=0.12))
        best = VGroup(link(E, A[0], B[0]), link(E, A[1], B[1]))
        bc = T(f"best plan: cost {num(D['e2_w2sq'], 0)}", size=24, color=PLAN).next_to(E.p(0.5, -0.5), DOWN, buff=0.15)
        self.say("st_pair")
        self.play(FadeOut(VGroup(q, ex, no)), run_time=0.5)
        self.play(FadeIn(da), FadeIn(db), FadeIn(la), FadeIn(lb), run_time=0.8)
        upto(self, "st_pair", "The best plan")
        self.play(LaggedStart(*[GrowArrow(a) for a in best], lag_ratio=0.3), FadeIn(bc), run_time=0.9)
        self.sync()

        nl = NumberLine1(-0.5, 1.5, -6.6, -3.8, y=-2.6, ticks=[0, 1], label_ticks=False)
        tks = VGroup(T("0", size=20, color=MUTED).next_to(nl.x(0), DOWN, buff=0.5).shift(0.25 * LEFT),
                     T("1", size=20, color=MUTED).next_to(nl.x(1), DOWN, buff=0.5).shift(0.25 * RIGHT))
        pa, pb = D["e2_proj_e1_a"], D["e2_proj_e1_b"]
        dpa, dpb = nl.dots(pa, SRC), nl.dots(pb, TGT, side=-1)
        cross = nl.match(pa, pb, color=BAD)
        e1 = T("first axis", size=22, color=DIR).next_to(nl.line, RIGHT, buff=0.25)
        cc = T(f"projected arrows cross: cost {num(D['e2_proj_cost_e1'], 0)}", size=24, color=BAD).move_to([0.6, -2.0, 0])
        self.say("st_e1")
        self.play(FadeIn(nl.axis), FadeIn(e1), FadeIn(tks), run_time=0.5)
        upto(self, "st_e1", "The orange points land")
        self.play(FadeIn(dpa), FadeIn(dpb), run_time=0.6)
        upto(self, "st_e1", "The projected arrows go")
        self.play(LaggedStart(*[GrowArrow(a) for a in cross], lag_ratio=0.3), FadeIn(cc), run_time=0.9)
        self.sync()

        ba = nl.bars(pa, [0.5, 0.5], SRC, scale=1.0)
        bb = nl.bars(pb, [0.5, 0.5], TGT, side=-1, scale=1.0)
        z0 = T("equal slices: the best plan costs 0", size=24, color=GOOD).move_to([0.6, -1.3, 0])
        self.say("st_zero")
        self.play(ReplacementTransform(dpa, ba), ReplacementTransform(dpb, bb), run_time=0.7)
        upto(self, "st_zero", "The best plan between")
        self.play(FadeIn(z0), run_time=0.6)
        self.sync()

        C0 = np.array([-1.6, 0.6, 0])
        R0 = 1.4
        a0 = D["e2_angle"]
        E2A, E2B = np.array(D["e2_a"]), np.array(D["e2_b"])
        phs = np.linspace(0, 360, 7200, endpoint=False)
        sorted_c = np.array([slice_costs_sorted(E2A @ unit(p), E2B @ unit(p)) for p in phs])
        plan_c = np.array([np.mean(((E2B - E2A) @ unit(p)) ** 2) for p in phs])     # (0,0)->(1,0), (1,3)->(0,3)
        best = np.isclose(sorted_c, plan_c, atol=1e-9)
        claim(self, "st_frac: for the drawn pair, the projected plan is best on about 80 % of directions, "
              "from 18 to 162 degrees and the opposite ones", (round(float(best.mean()), 3),
              round(float(phs[best & (phs < 90)].min()), 1)), abs(best.mean() - D["e2_frac_opt"]) < 0.005
              and abs(phs[best & (phs < 90)].min() - a0) < 0.1 and int(round(100 * best.mean())) == 80)
        claim(self, "st_profile: the drawn slice cost is min(cos^2, 9 sin^2), the projected plan cos^2; SW2 squared 0.36 < 1/2",
              round(float(sorted_c.mean()), 3), np.allclose(sorted_c, e2_cost(phs), atol=1e-9)
              and np.allclose(plan_c, np.cos(np.radians(phs)) ** 2, atol=1e-9)
              and abs(sorted_c.mean() - D["e2_sw2sq"]) < 1e-3 and sorted_c.mean() < D["e2_bound"])
        arcs = VGroup()
        for lo, hi, col in ((a0, 180 - a0, GOOD), (180 - a0, 180 + a0, BAD), (180 + a0, 360 - a0, GOOD),
                            (-a0, a0, BAD)):
            arcs.add(Arc(radius=R0, start_angle=np.radians(lo), angle=np.radians(hi - lo), arc_center=C0,
                         color=col, stroke_width=10))
        fr = para(["projected plan best:", f"≈ {int(round(100 * D['e2_frac_opt']))} % of directions",
                   f"{int(round(a0))}° to {int(round(180 - a0))}°, and the opposite ones"], size=24)
        fr.next_to(arcs, RIGHT, buff=0.5)
        fr[:2].set_color(GOOD)
        rc = T("elsewhere they cross", size=24, color=BAD).next_to(fr, DOWN, buff=0.3).align_to(fr, LEFT)
        self.say("st_frac")
        self.play(FadeOut(VGroup(cc, z0)), run_time=0.4)
        self.play(Create(arcs), run_time=1.2)
        self.play(FadeIn(fr), run_time=0.6)
        upto(self, "st_frac", "For the others")
        self.play(FadeIn(rc), run_time=0.5)
        self.sync()

        PP = profile_plane(-1.5, 6.2, -2.8, -0.9, ymax=1.0)     # clear of the 'first axis' label on the left
        pax = profile_axes(PP, ylabel=None)                    # the legend above names both curves
        xs = np.linspace(0, 360, 721)
        sc = e2_cost(xs)
        pc = np.cos(np.radians(xs)) ** 2
        cur = PP.curve(xs, sc, color=SLICED, sw=4)
        cur2 = PP.curve(xs, pc, color=COST, sw=2.5)
        gaps = VGroup()
        for lo, hi in ((0, a0), (180 - a0, 180 + a0), (360 - a0, 360)):
            g = np.linspace(lo, hi, 40)
            gaps.add(Polygon(*[PP.p(x, np.cos(np.radians(x)) ** 2) for x in g],
                             *[PP.p(x, e2_cost(x)) for x in g[::-1]], stroke_width=0, fill_color=BAD,
                             fill_opacity=0.45))
        leg = VGroup(T("slice cost min(cos²φ, 9 sin²φ)", size=22, color=SLICED),
                     T("projected plan: cos²φ", size=22, color=COST)).arrange(RIGHT, buff=0.6)
        leg.next_to(PP.p(180, 1.0), UP, buff=0.35)
        val = T(f"SW₂² ≈ {num(D['e2_sw2sq'])} (this pair)  <  ½ · 1 = {num(D['e2_bound'], 1)}", size=26, color=ACC)
        val.move_to([1.9, 0.7, 0])
        self.say("st_values")
        self.play(FadeOut(VGroup(arcs, fr, rc)), run_time=0.5)
        self.play(FadeIn(pax), Create(cur2), Create(cur), FadeIn(leg), run_time=1.4)
        self.play(FadeIn(gaps), run_time=0.6)
        upto(self, "st_values", "It is strictly")
        self.play(FadeIn(val), run_time=0.6)
        self.sync()

        h2 = self.section("6.5", "The other way round")
        rq = T("Does a small SW force a small W?", size=32).move_to([0, 2.0, 0])
        rb = M(r"\text{in a ball of radius } R: \quad W_p^p \le C_{d,p}\, R^{\,p - \frac{1}{d+1}}\, SW_p^{\frac{1}{d+1}}",
               size=40, color=ACC).move_to([0, 0.6, 0])
        rr = T("Remark 4 of the notes: only in a bounded region, and only weakly", size=24, color=MUTED)
        rr.next_to(rb, DOWN, buff=0.4)
        self.say("st_reverse")
        self.clear_all()
        self.play(FadeIn(h2), FadeIn(rq), run_time=0.6)
        upto(self, "st_reverse", "Remark 4")
        self.play(FadeIn(rr), run_time=0.5)
        upto(self, "st_reverse", "For distributions in a ball")
        self.play(FadeIn(rb), run_time=0.9)
        self.sync()

        m1 = T("d = 10: power 1/11", size=28).move_to([0, -0.9, 0])
        m2 = M(r"SW_p = 10^{-6} \ \Rightarrow\ W_p^p \le \text{about } 0.28 \times \text{constant}", size=34)
        claim(self, "st_reverse_meaning: in dimension 10, (one millionth) to the power 1/11 is about 0.28",
              round((1e-6) ** (1 / 11), 4), abs((1e-6) ** (1 / 11) - D["rev_example"]) < 1e-4 and num(D["rev_example"]) == "0.28")
        m2.next_to(m1, DOWN, buff=0.3)
        m3 = T("bounded region: a sequence approaches a limit in SW exactly when it does in W", size=24, color=GOOD)
        m4 = T("but the values are not proportional", size=24, color=BAD)
        mm = VGroup(m3, m4).arrange(DOWN, buff=0.2).next_to(m2, DOWN, buff=0.4)
        self.say("st_reverse_meaning")
        self.play(FadeOut(rq), FadeOut(rr), rb.animate.move_to([0, 1.6, 0]), run_time=0.5)
        self.play(FadeIn(m1), run_time=0.5)
        upto(self, "st_reverse_meaning", "Then a sliced distance")
        self.play(FadeIn(m2), run_time=0.7)
        upto(self, "st_reverse_meaning", "Such a sequence")
        self.play(FadeIn(m3), run_time=0.6)
        upto(self, "st_reverse_meaning", "But the values")
        self.play(FadeIn(m4), run_time=0.5)
        self.sync()

        bad = T("SW ≈ W", size=40, color=BAD, weight=BOLD)
        xline = Line(bad.get_corner(DL), bad.get_corner(UR), color=BAD, stroke_width=5)
        bg = VGroup(bad, xline).move_to([-3.2, -0.2, 0])
        good = para(["a different distance:", "smaller by at least √d (p = 2),", "the same convergent sequences"],
                    size=28, color=GOOD).move_to([2.6, -0.2, 0])
        self.say("st_lesson")
        self.clear_all(keep=(h2,))
        self.play(FadeIn(bad), Create(xline), run_time=0.7)
        upto(self, "st_lesson", "It is a different")
        self.play(FadeIn(good), run_time=0.8)
        self.end()


# ================================================================== S19
class S19_Gaussians(RScene):
    def construct(self):
        head = self.section("6.6", "Gaussians: exercises 1 and 3")
        sg, ta = D["ex1_sigma"], D["ex1_tau"]
        claim(self, "ga: for the drawn Gaussians (spreads 0.5 and 1.5), SW2 = |sigma - tau| = 1, W2 = root d (1.73, 10)",
              (abs(sg - ta), round(np.sqrt(3) * abs(sg - ta), 3), np.sqrt(100) * abs(sg - ta)),
              abs(sg - ta) == D["ex1_sw2"] and abs(np.sqrt(3) * abs(sg - ta) - D["ex1_w2_d3"]) < 1e-5
              and np.sqrt(100) * abs(sg - ta) == D["ex1_w2_d100"])
        G = Plane(-3, 3, -3, 3, -6.6, -1.8, -2.6, 2.2)
        oc = ellipse_contours(G, (0, 0), sg, sg, color=SRC)
        bc = ellipse_contours(G, (0, 0), ta, ta, color=TGT)
        lt = VGroup(T("σ (small)", size=24, color=SRC), T("τ (large)", size=24, color=TGT)).arrange(RIGHT, buff=0.6)
        lt.next_to(G.p(0, -3), DOWN, buff=0.05)
        ex1 = tag("exercise 1", color=ACC, size=24).move_to([2.8, 2.4, 0])
        rd = T("round Gaussians centred at 0, in dimension d", size=24, color=MUTED).next_to(ex1, DOWN, buff=0.3)
        self.say("ga_ex1")
        self.play(FadeIn(head), FadeIn(ex1), run_time=0.5)
        self.play(Create(oc), Create(bc), FadeIn(lt), FadeIn(rd), run_time=1.2)
        self.sync()

        nl = NumberLine1(-4.5, 4.5, 0.2, 6.6, y=-0.1, ticks=[0], label_ticks=False)
        bo = bell(nl, 0, sg, SRC, scale=1.5)
        bb = bell(nl, 0, ta, TGT, scale=1.5, down=True)
        t = 1.0
        po = Dot(nl.x(t * sg), radius=0.08, color=SRC)
        pb = Dot(nl.x(t * ta), radius=0.08, color=TGT)
        lk = Arrow(nl.x(t * sg) + 0.1 * UP, nl.x(t * ta) + 0.1 * DOWN, buff=0, color=PLAN, stroke_width=4,
                   tip_length=0.15)
        tl = T("t standard deviations above the mean", size=20, color=PLAN).move_to([4.0, 1.35, 0])
        g1 = T("same bell curve, shifted and stretched", size=22, color=MUTED).move_to([3.4, 1.9, 0])
        g2 = M(r"\text{gap} = (\text{difference of means}) + t\,(\sigma - \tau)", size=28).move_to([3.4, -1.5, 0])
        g3 = M(r"t \text{ averages } 0, \ \ t^2 \text{ averages } 1", size=28).next_to(g2, DOWN, buff=0.25)
        g4 = M(r"W_2^2 = (\text{difference of means})^2 + (\sigma - \tau)^2", size=28, color=ACC).next_to(g3, DOWN,
                                                                                                       buff=0.25)
        for m in (g2, g3, g4):
            fit(m, 6.6)
        self.say("ga_slices")
        self.play(FadeOut(ex1), FadeOut(rd), FadeIn(nl.axis), FadeIn(bo), FadeIn(bb), run_time=0.8)
        upto(self, "ga_slices", "On the line, all")
        self.play(FadeIn(g1), run_time=0.5)
        upto(self, "ga_slices", "So the point t")
        self.play(FadeIn(po), FadeIn(pb), GrowArrow(lk), FadeIn(tl), run_time=0.8)
        upto(self, "ga_slices", "Their gap is")
        self.play(FadeIn(g2), run_time=0.6)
        upto(self, "ga_slices", "Square it")
        self.play(FadeIn(g3), run_time=0.6)
        upto(self, "ga_slices", "So W 2 squared, on the line")
        self.play(FadeIn(g4), run_time=0.6)
        self.sync()

        ang = ValueTracker(20.0)
        ln = always_redraw(lambda: dir_line(G, ang.get_value()))
        s1 = M(r"\text{every slice costs } (\sigma - \tau)^2", size=30).move_to([3.4, 2.4, 0])
        s2 = M(r"SW_2 = |\sigma - \tau| \ \text{ in every dimension}", size=30, color=SLICED).next_to(s1, DOWN, buff=0.25)
        self.say("ga_sw")
        self.play(FadeOut(VGroup(g1, tl, g2, g3, g4)), run_time=0.5)
        self.add(ln)
        self.play(ang.animate.set_value(160), FadeIn(s1), run_time=2.0)
        upto(self, "ga_sw", "and SW 2 is")
        self.play(FadeIn(s2), run_time=0.6)
        self.sync()

        ln.clear_updaters()
        angs = np.linspace(0, 2 * np.pi, 9)[:-1] + 0.2
        src_pts = [0.6 * np.array([np.cos(a), np.sin(a)]) for a in angs]
        sc_arr = VGroup(*[link(G, p, p * ta / sg, color=PLAN, sw=3, shrink=0.05) for p in src_pts])
        w1 = T("scale every point by τ/σ", size=26, color=PLAN).move_to([3.4, 0.9, 0])
        w2 = M(r"\text{this plan costs } d\,(\sigma - \tau)^2", size=30).next_to(w1, DOWN, buff=0.3)
        w3 = M(r"\text{Prop. 1: } W_2 \ge \sqrt d\, SW_2 = \sqrt d\, |\sigma - \tau|", size=30).next_to(w2, DOWN, buff=0.3)
        w4 = M(r"W_2 = \sqrt d\, |\sigma - \tau|", size=36, color=COST).next_to(w3, DOWN, buff=0.35)
        self.say("ga_w")
        self.play(FadeOut(VGroup(nl.axis, bo, bb, po, pb, lk)), FadeOut(ln), run_time=0.5)
        self.play(LaggedStart(*[GrowArrow(a) for a in sc_arr], lag_ratio=0.1), FadeIn(w1), run_time=1.0)
        upto(self, "ga_w", "A coordinate x goes")
        self.play(FadeIn(w2), run_time=0.6)
        upto(self, "ga_w", "And no plan")
        self.play(FadeIn(w3), run_time=0.6)
        upto(self, "ga_w", "So W 2 is root d")
        self.play(FadeIn(w4), run_time=0.6)
        self.sync()

        tb = VGroup(T(f"σ = {sg},  τ = {ta}", size=28, color=MUTED),
                    T(f"SW₂ = {num(D['ex1_sw2'], 0)} in every dimension", size=28, color=SLICED),
                    T(f"W₂ = {num(D['ex1_w2_d3'])} for d = 3,   {num(D['ex1_w2_d100'], 0)} for d = 100", size=28, color=COST),
                    T("equality in Proposition 1", size=28, color=ACC)).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        tb.move_to([2.9, -0.2, 0])
        self.say("ga_num")
        self.play(FadeOut(VGroup(s1, s2, w1, w2, w3, w4)), run_time=0.5)
        self.play(FadeIn(tb[0]), FadeIn(tb[1]), run_time=0.7)
        upto(self, "ga_num", "while W 2 is")
        self.play(FadeIn(tb[2]), run_time=0.6)
        upto(self, "ga_num", "So the bound")
        self.play(FadeIn(tb[3]), run_time=0.5)
        self.sync()

        gen = M(r"SW_2^2 = \frac{|u - v|^2}{d} + \text{average over } \theta \text{ of } "
                r"\big(\sigma_\theta(\mu) - \sigma_\theta(\nu)\big)^2", size=32)
        fit(gen, 12.4)
        gt = T("general Gaussians, means u and v (course book); σ_θ: standard deviation of the slice", size=22,
               color=MUTED)
        fit(gt, 12.4)
        gg = VGroup(gen, gt).arrange(DOWN, buff=0.3).move_to([0, 0.0, 0])
        self.say("ga_general")
        self.clear_all(keep=(head,))
        self.play(FadeIn(gen), run_time=0.9)
        self.play(FadeIn(gt), run_time=0.5)
        self.sync()

        H = Plane(-1.5, 6.5, -1.6, 3.5, -6.6, 0.0, -2.0, 2.4)
        M3, N3 = np.array(D["ex3_mu"]), np.array(D["ex3_nu"])
        U, V = np.array(D["ex3_u"]), np.array(D["ex3_v"])
        phs3 = np.linspace(0, 360, 7200, endpoint=False)
        sw_c = float(np.mean([slice_costs_sorted((M3 - U) @ unit(p), (N3 - V) @ unit(p)) for p in phs3]))
        sw_t = float(np.mean([slice_costs_sorted(M3 @ unit(p), N3 @ unit(p)) for p in phs3]))
        w_t = min(np.mean(np.sum((M3 - N3[list(q)]) ** 2, axis=1)) for q in itertools.permutations(range(3)))
        w_c = min(np.mean(np.sum((M3 - U - (N3 - V)[list(q)]) ** 2, axis=1)) for q in itertools.permutations(range(3)))
        claim(self, "ga_ex3_num: for the drawn clouds, SW2 squared = |u - v|^2 / 2 + centred part = 8 + 0.20 = 8.20; "
              "W2 squared = 16 + 0.67", (round(sw_t, 3), round(float(np.sum((U - V) ** 2) / 2), 3), round(sw_c, 3),
              round(float(w_t), 3), round(float(w_c), 3)),
              np.allclose(U, M3.mean(axis=0)) and np.allclose(V, N3.mean(axis=0))
              and abs(np.sum((U - V) ** 2) / 2 - D["ex3_mean_term"]) < 1e-9 and abs(sw_c - D["ex3_sw2sq_c"]) < 1e-3
              and abs(sw_t - D["ex3_sw2sq"]) < 1e-3 and abs(w_t - D["ex3_w2sq"]) < 1e-6 and abs(w_c - D["ex3_w2sq_c"]) < 1e-6
              and abs(w_t - np.sum((U - V) ** 2) - w_c) < 1e-6)
        dm, dn = dots(H, M3, SRC), dots(H, N3, TGT)

        def cross_mark(p, c):
            q = H.p(*p)
            return VGroup(Line(q + 0.13 * (UL), q + 0.13 * DR, color=c, stroke_width=4),
                          Line(q + 0.13 * UR, q + 0.13 * DL, color=c, stroke_width=4))

        mu_, mv_ = cross_mark(U, SRC), cross_mark(V, TGT)
        lu = T("u", size=24, color=SRC).next_to(H.p(*U), DOWN, buff=0.15)
        lv = T("v", size=24, color=TGT).next_to(H.p(*V), DOWN, buff=0.15)
        c0m, c0n = dots(H, M3 - U, SRC, opacity=0.9), dots(H, N3 - V, TGT, opacity=0.9)
        c0l = T("μ₀, ν₀: centred at 0", size=22, color=MUTED).next_to(H.p(0, -1.6), DOWN, buff=0.1)
        e3 = tag("exercise 3", color=ACC, size=24).move_to([3.6, 2.4, 0])
        self.say("ga_ex3")
        self.clear_all(keep=(head,))
        self.play(FadeIn(e3), FadeIn(dm), FadeIn(dn), run_time=0.7)
        upto(self, "ga_ex3", "Again, let u")
        self.play(FadeIn(mu_), FadeIn(mv_), FadeIn(lu), FadeIn(lv), run_time=0.6)
        upto(self, "ga_ex3", "We write mu nought")
        self.play(dm.animate.set_opacity(0.25), dn.animate.set_opacity(0.25), run_time=0.4)
        self.play(TransformFromCopy(dm, c0m), TransformFromCopy(dn, c0n), FadeIn(c0l), run_time=1.0)
        self.sync()

        ab = VGroup(T("(a)  mean of the slice μ^θ = ⟨θ, u⟩   (formula 1)", size=24),
                    T("(b)  slice of μ₀ = slice of μ, shifted by −⟨θ, u⟩", size=24),
                    T("shift then project = project then shift", size=22, color=MUTED))
        ab.arrange(DOWN, buff=0.3, aligned_edge=LEFT).move_to([3.6, 0.9, 0])
        fit(ab, 6.4)
        self.say("ga_ex3_ab")
        self.play(FadeIn(ab[0]), run_time=0.7)
        upto(self, "ga_ex3_ab", "Part b")
        self.play(FadeIn(ab[1]), run_time=0.6)
        self.play(FadeIn(ab[2]), run_time=0.5)
        self.sync()

        th = unit(TH30)
        sa_, sb_ = M3 @ th, N3 @ th
        nl3 = NumberLine1(-0.5, 6.5, 0.3, 6.6, y=-1.15, ticks=[0, 3, 6], label_ticks=False)
        d3a, d3b = nl3.dots(sa_, SRC, off=0.6, r=0.08), nl3.dots(sb_, TGT, side=-1, off=0.6, r=0.08)
        m3 = nl3.match(np.sort(sa_), np.sort(sb_), off=0.6)
        ma = Line(nl3.x(sa_.mean()) + 0.3 * UP, nl3.x(sa_.mean()), color=SRC, stroke_width=6)
        mb = Line(nl3.x(sb_.mean()) + 0.3 * DOWN, nl3.x(sb_.mean()), color=TGT, stroke_width=6)
        lt3 = T("slices at 30°; ticks: the means", size=20, color=MUTED).next_to(nl3.line, DOWN, buff=0.85)
        gp = para(["gap = (difference of means) + (centred gap)", "cross term: centred gaps average to 0"], size=22)
        gp.move_to([3.4, -3.0, 0])
        self.say("ga_ex3_line")
        self.play(FadeOut(ab), run_time=0.4)
        self.play(FadeIn(nl3.axis), FadeIn(d3a), FadeIn(d3b), FadeIn(ma), FadeIn(mb), FadeIn(lt3), run_time=0.8)
        upto(self, "ga_ex3_line", "So each gap")
        self.play(FadeIn(m3), FadeIn(gp[0]), run_time=0.7)
        upto(self, "ga_ex3_line", "When we square")
        self.play(FadeIn(gp[1]), run_time=0.6)
        self.sync()

        c1 = M(r"\text{line: } W_2^2 = (\text{difference of means})^2 + W_2^2(\text{centred})", size=30)
        c2 = M(r"\text{average of } \langle \theta, u - v \rangle^2 = \frac{|u - v|^2}{d}", size=32, color=ACC)
        cg = VGroup(c1, c2).arrange(DOWN, buff=0.35)
        fit(cg, 12.4)
        cg.move_to([0, 0.6, 0])
        self.say("ga_ex3_c")
        self.clear_all(keep=(head,))
        self.play(FadeIn(c1), run_time=0.8)
        upto(self, "ga_ex3_c", "Averaging over directions")
        self.play(FadeIn(c2), run_time=0.8)
        self.sync()

        bx = boxed(M(r"SW_2^2(\mu, \nu) = \frac{|u - v|^2}{d} + SW_2^2(\mu_0, \nu_0)", size=40, color=ACC), color=ACC)
        bx.move_to([0, 1.2, 0])
        nm = T(f"three-point clouds:  {num(D['ex3_sw2sq'])} = {num(D['ex3_mean_term'], 0)} + {num(D['ex3_sw2sq_c'])}",
               size=30).move_to([0, -0.6, 0])
        self.say("ga_ex3_num")
        self.play(FadeOut(cg), FadeIn(bx), run_time=0.8)
        upto(self, "ga_ex3_num", "A check with")
        self.play(FadeIn(nm), run_time=0.7)
        self.sync()

        sc = 0.17
        b1 = stack_bar([(D["ex3_mean_term"], SLICED, 0.9), (D["ex3_sw2sq_c"], SLICED, 0.45)], -1.6, -3.4, sc)
        b2 = stack_bar([(D["ex3_w2sq"] - D["ex3_w2sq_c"], COST, 0.9), (D["ex3_w2sq_c"], COST, 0.45)], 1.6, -3.4, sc)
        t1 = T(f"SW₂²: {num(D['ex3_mean_term'], 0)} + {num(D['ex3_sw2sq_c'])}", size=24, color=SLICED).next_to(b1, LEFT,
                                                                                                            buff=0.3)
        t2 = T(f"W₂²: {num(D['ex3_w2sq'] - D['ex3_w2sq_c'], 0)} + {num(D['ex3_w2sq_c'])}", size=24, color=COST).next_to(
            b2, RIGHT, buff=0.3)
        dv = T("mean part divided by d = 2", size=24, color=ACC).next_to(b1, UP, buff=0.25).align_to(b1, RIGHT)
        self.say("ga_ex3_lesson")
        self.play(nm.animate.move_to([0, -0.4, 0]), run_time=0.4)
        self.play(GrowFromEdge(b1, DOWN), GrowFromEdge(b2, DOWN), FadeIn(t1), FadeIn(t2), run_time=1.0)
        upto(self, "ga_ex3_lesson", "Slicing divides")
        self.play(FadeOut(nm), FadeIn(dv), run_time=0.6)
        self.sync()

        recap(self, "cp_recap", ["Projecting a best plan gives a plan for every slice.",
                                  "So SW_p^p ≤ c(d, p) W_p^p, and SW₂ ≤ W₂ / √d.",
                                  "Equality for translations and round Gaussians.",
                                  "The projected plan need not be the best one.",
                                  "Same convergent sequences, but values not proportional."], title="Recap of chapter 6")
        self.end()


# ================================================================== S20
class S20_MonteCarlo(RScene):
    def construct(self):
        head = chapter_card(self, 7, "Computing SW in practice", "mc_title", header=("7.1", "Random directions"))
        C0 = np.array([-3.4, -0.4, 0])
        R0 = 1.8
        circ = Circle(radius=R0, color=DIR, stroke_width=3).move_to(C0)
        inf = T("all directions: infinitely many", size=24, color=MUTED).next_to(circ, DOWN, buff=0.3)
        rng = np.random.default_rng(7)
        K = 8
        ka = rng.uniform(0, 2 * np.pi, K)
        arrs = VGroup(*[Arrow(C0, C0 + R0 * np.array([np.cos(a), np.sin(a), 0]), buff=0, color=DIR, stroke_width=4,
                              tip_length=0.18) for a in ka])
        kt = T(f"K random directions (here K = {K})", size=26, color=DIR).move_to([3.0, 0.6, 0])
        mt = T("a Monte Carlo estimate", size=28, color=ACC).next_to(kt, DOWN, buff=0.4)
        self.say("mc_problem")
        self.play(Create(circ), FadeIn(inf), run_time=0.8)
        upto(self, "mc_problem", "So we draw K")
        self.play(LaggedStart(*[GrowArrow(a) for a in arrs], lag_ratio=0.15), FadeIn(kt), run_time=1.4)
        upto(self, "mc_problem", "This is called")
        self.play(FadeIn(mt), run_time=0.5)
        self.sync()

        names = [("1 · Sample", "K directions,", "independent, uniform"),
                 ("2 · Project", "the slices of both", "clouds along each"),
                 ("3 · Sort and average", "each slice cost by", "sorting; average the K")]
        cards = VGroup(*[boxed(para(list(n), size=26, align=ORIGIN), color=DIM) for n in names])
        for c in cards:
            c[1][0].set_color(ACC)
        cards.arrange(RIGHT, buff=0.45).move_to([0, 0.0, 0])
        fit(cards, 12.8)
        nt = T("section 2 of the notes", size=22, color=MUTED).next_to(cards, DOWN, buff=0.4)
        self.say("mc_steps")
        self.clear_all(keep=(head,))
        self.play(FadeIn(nt), run_time=0.4)
        for c, ph in zip(cards, ["Sample:", "Project:", "Sort and average:"]):
            upto(self, "mc_steps", ph)
            self.play(FadeIn(c, shift=0.1 * UP), run_time=0.5)
        self.sync()

        f = M(r"\widehat{SW}_p^{\,p} = \frac{1}{K} \sum_{k=1}^{K} W_p^p\big(\mu^{\theta_k}, \nu^{\theta_k}\big)", size=46)
        f.move_to([0, 0.2, 0])
        self.say("mc_formula")
        self.clear_all(keep=(head,))
        self.play(FadeIn(f), run_time=0.9)
        self.sync()

        PP = profile_plane(-5.6, 3.0, -2.6, 0.6, ymax=1.0)
        pax = profile_axes(PP, ylabel=None)
        cur = PP.curve(CR_PHI[::4], CR_COST[::4], color=SLICED, sw=3)
        cur.set_stroke(opacity=0.8)
        terms = D["mc3_terms"]
        on_curve = [float(np.interp(a, CR_PHI, CR_COST)) for a in (0, 30, 60)]
        claim(self, "mc_cross: the drawn profile at 0, 30, 60 degrees gives 1, 0.13, 0.13, average 0.42 (exact 0.36)",
              ([round(v, 3) for v in on_curve], round(float(np.mean(on_curve)), 3)), np.allclose(on_curve, terms, atol=1e-3)
              and abs(np.mean(on_curve) - D["mc3_value"]) < 1e-3)
        pts = VGroup(*[Dot(PP.p(a, v), radius=0.1, color=DIR) for a, v in zip((0, 30, 60), terms)])
        vls = VGroup(*[outlined(T(num(v), size=22, color=DIR)).next_to(PP.p(a, v), side, buff=0.15)
                       for a, v, side in zip((0, 30, 60), terms, (RIGHT, LEFT, RIGHT))])   # apart from each other
        avg = T(f"average: {num(D['mc3_value'])}", size=26, color=DIR).move_to([5.0, 0.4, 0])
        ex = T(f"exact: {num(D['cross_sw2sq'])}", size=26, color=SLICED).next_to(avg, DOWN, buff=0.3)
        lvl = DashedLine(PP.p(0, D["cross_sw2sq"]), PP.p(360, D["cross_sw2sq"]), color=SLICED, stroke_width=2)
        la = DashedLine(PP.p(0, D["mc3_value"]), PP.p(360, D["mc3_value"]), color=DIR, stroke_width=2)
        ct = T("slice cost of the cross; three directions: 0°, 30°, 60°", size=24, color=MUTED).next_to(PP.p(180, 1.0), UP, buff=0.3)
        rough = T("a rough estimate", size=26, color=ACC).next_to(ex, DOWN, buff=0.4)
        self.say("mc_cross")
        self.play(f.animate.scale(0.75).move_to([2.0, 2.3, 0]), run_time=0.5)
        self.play(FadeIn(pax), Create(cur), FadeIn(ct), run_time=1.0)
        upto(self, "mc_cross", "The slice costs")
        self.play(LaggedStart(*[FadeIn(p, scale=0.5) for p in pts], lag_ratio=0.3), FadeIn(vls), run_time=1.0)
        upto(self, "mc_cross", "Their average")
        self.play(Create(la), FadeIn(avg), run_time=0.6)
        self.play(Create(lvl), FadeIn(ex), run_time=0.6)
        upto(self, "mc_cross", "A handful")
        self.play(FadeIn(rough), run_time=0.5)
        self.sync()

        code = ["theta = rng.standard_normal((K, d))",
                "theta /= np.linalg.norm(theta, axis=1, keepdims=True)",
                "Xp = np.sort(X @ theta.T, axis=0)",
                "Yp = np.sort(Y @ theta.T, axis=0)",
                "sw_p = np.mean(np.abs(Xp - Yp) ** p) ** (1 / p)"]
        lines = VGroup(*[mono(c, size=22) for c in code]).arrange(DOWN, buff=0.22, aligned_edge=LEFT)
        box = SurroundingRectangle(lines, buff=0.35, corner_radius=0.12, color=DIM, stroke_width=1.5,
                                   fill_color="#151A24", fill_opacity=1.0)
        cb = VGroup(box, lines).move_to([0, -0.2, 0])
        self.say("mc_code")
        self.clear_all(keep=(head,))
        self.play(FadeIn(box), run_time=0.4)
        for i, ph in enumerate(["draw a table", "divide each row", "take the dot product", None, "and average"]):
            if ph:
                upto(self, "mc_code", ph)
            self.play(FadeIn(lines[i]), run_time=0.4)
        self.end()


# ================================================================== S21
class S21_Directions(RScene):
    def construct(self):
        head = self.section("7.2", "Drawing a uniform direction")
        f = M(r"\theta = \frac{G}{|G|}", size=56, color=DIR).move_to([0, 0.8, 0])
        ft = T("G: d independent Gaussian numbers, mean 0, standard deviation 1", size=26).next_to(f, DOWN, buff=0.4)
        pr = tag("Proposition 2", color=ACC, size=24).next_to(ft, DOWN, buff=0.4)
        self.say("di_q")
        self.play(FadeIn(head), run_time=0.5)
        upto(self, "di_q", "Proposition 2")
        self.play(FadeIn(f), FadeIn(pr), run_time=0.8)
        upto(self, "di_q", "draw d independent")
        self.play(FadeIn(ft), run_time=0.6)
        self.sync()

        Gp = Plane(-3, 3, -3, 3, -6.6, -1.8, -2.8, 2.0)
        rng = np.random.default_rng(12)
        g = rng.standard_normal((220, 2))
        cl = dots(Gp, g, DIR, r=0.04, opacity=0.8)
        cont = VGroup(*[Circle(radius=Gp.sx(r), color=MUTED, stroke_width=2, stroke_opacity=0.7).move_to(Gp.p(0, 0))
                        for r in (0.8, 1.6, 2.4)])
        e1 = M(r"\text{one coordinate: } e^{-x^2/2}", size=32).move_to([3.0, 1.8, 0])
        e2 = M(r"d \text{ coordinates: } e^{-x_1^2/2} \cdots e^{-x_d^2/2} = e^{-|x|^2/2}", size=32).next_to(e1, DOWN,
                                                                                                         buff=0.35)
        fit(e2, 7.4)
        e3 = T("depends only on the distance to 0: circles", size=24, color=MUTED).next_to(e2, DOWN, buff=0.35)
        unitc = Circle(radius=Gp.sx(1), color=DIR, stroke_width=3).move_to(Gp.p(0, 0))
        normed = dots(Gp, g / np.linalg.norm(g, axis=1, keepdims=True), DIR, r=0.04, opacity=0.8)
        e4 = T("divide by the length: uniform on the circle", size=24, color=DIR).next_to(e3, DOWN, buff=0.35)
        self.say("di_why")
        self.play(FadeOut(VGroup(f, ft, pr)), run_time=0.5)
        self.play(FadeIn(e1), run_time=0.6)
        upto(self, "di_why", "For d independent")
        self.play(FadeIn(cl), FadeIn(e2), run_time=0.9)
        upto(self, "di_why", "So the density")
        self.play(Create(cont), FadeIn(e3), run_time=0.8)
        upto(self, "di_why", "After dividing")
        self.play(Create(unitc), Transform(cl, normed), FadeIn(e4), run_time=1.2)
        self.sync()

        pp = VGroup(M(r"x = r\,\theta:", size=34),
                    M(r"\text{Gaussian density} = (\text{radius part}) \times (\text{direction part})", size=34))
        pp.arrange(DOWN, buff=0.2, aligned_edge=LEFT)
        fit(pp, 7.4)
        pp.move_to([3.0, -2.5, 0])
        self.say("di_proof")
        self.play(FadeIn(pp), run_time=0.8)
        self.sync()

        Sq = Plane(-1.6, 1.6, -1.6, 1.6, -6.4, -2.0, -2.4, 2.0)
        sqr = Square(side_length=Sq.sx(2), color=DIM, stroke_width=2).move_to(Sq.p(0, 0))
        u = rng.uniform(-1, 1, (260, 2))
        ud = dots(Sq, u, BAD, r=0.04, opacity=0.8)
        un = dots(Sq, u / np.linalg.norm(u, axis=1, keepdims=True), BAD, r=0.04, opacity=0.8)
        cc = Circle(radius=Sq.sx(1), color=MUTED, stroke_width=2).move_to(Sq.p(0, 0))
        w1 = T("uniform in the square, then divide by the length", size=24, color=BAD).move_to([3.0, 1.9, 0])
        w2 = T("not uniform: the corners stick out", size=26, color=BAD).next_to(w1, DOWN, buff=0.3)
        self.say("di_cube")
        self.clear_all(keep=(head,))
        self.play(Create(sqr), FadeIn(ud), FadeIn(w1), run_time=0.8)
        upto(self, "di_cube", "This is not uniform")
        self.play(Create(cc), Transform(ud, un), run_time=1.2)
        upto(self, "di_cube", "The corners")
        self.play(FadeIn(w2), run_time=0.5)
        self.sync()

        az = load_npz("angles.npz")
        bins, hc = az["bins"], az["cube"] * 90.0
        HP = Plane(0, 90, 0, 1.8, -0.6, 6.4, -2.9, 0.6)
        win = Rectangle(width=HP.sx(10), height=HP.sy(1.8), stroke_width=0, fill_color=ACC, fill_opacity=0.15)
        win.move_to(HP.p(45, 0), aligned_edge=DOWN)
        hb = VGroup()
        for k in range(len(hc)):
            r = Rectangle(width=HP.sx(bins[k + 1] - bins[k]) * 0.9, height=max(HP.sy(hc[k]), 0.01), stroke_width=0,
                          fill_color=BAD, fill_opacity=0.85)
            r.move_to(HP.p((bins[k] + bins[k + 1]) / 2, 0), aligned_edge=DOWN)
            hb.add(r)
        hax = plot_axes(HP, xticks=[0, 45, 90], yticks=[0, 1], size=20, xlabel="angle (degrees)", xlab_pos="below",
                        ylabel="frequency (uniform = 1)")
        ul = DashedLine(HP.p(0, 1), HP.p(90, 1), color=DIR, stroke_width=3)
        nt = T(f"within 5° of 45°: {num(D['cube_q45'])} against {num(D['unif_q45'])}", size=24, color=ACC)
        inwin = (bins[:-1] >= 40 - 1e-9) & (bins[1:] <= 50 + 1e-9)
        share = float(np.sum(hc[inwin] * np.diff(bins)[inwin]) / 90.0)
        claim(self, "di_cube_num: the red bars within 5 degrees of 45 hold 0.16 of the directions, uniform 0.11",
              round(share, 3), abs(share - D["cube_q45"]) < 0.01 and share > 1.3 * D["unif_q45"],
              baseline=round(10 / 90, 3))
        nt.next_to(HP.p(45, 1.8), UP, buff=0.8)
        self.say("di_cube_num")
        self.play(FadeOut(w1), FadeOut(w2), run_time=0.4)
        self.play(FadeIn(hax), FadeIn(win), run_time=0.5)
        self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in hb], lag_ratio=0.02), run_time=1.2)
        self.play(Create(ul), FadeIn(nt), run_time=0.6)
        self.sync()

        S = Circle(radius=1.8, color=MUTED, stroke_width=2).move_to([-3.2, -0.4, 0])
        grid = VGroup()
        for lat in (-60, -30, 0, 30, 60):
            y = 1.8 * np.sin(np.radians(lat))
            w = 1.8 * np.cos(np.radians(lat))
            grid.add(Ellipse(width=2 * w, height=0.35 * w, color=DIM, stroke_width=1.5).move_to(S.get_center() + [0, y, 0]))
        for lon in (0, 45, 90, 135):
            e = Ellipse(width=3.6 * abs(np.cos(np.radians(lon))) + 0.05, height=3.6, color=DIM, stroke_width=1.5)
            grid.add(e.move_to(S))
        rng2 = np.random.default_rng(3)
        n_s = 150                                     # uniform latitude (one per equal band, placed at random in it)
        la_ = -90 + 180 * (np.arange(n_s) + rng2.uniform(0, 1, n_s)) / n_s
        lo_ = rng2.uniform(0, 180, n_s)               # uniform longitude, on the visible half of the sphere
        front = np.cos(np.radians(la_)) * np.sin(np.radians(lo_)) > 0          # the points drawn (front side)
        polar = float(np.mean(np.abs(la_[front]) > 60))
        sphere_polar = 1 - np.sin(np.radians(60))                             # share of a uniform sphere's area
        claim(self, "di_angles: uniform latitude and longitude put the drawn points beyond 60 degrees of latitude "
              "far more often than a uniform sphere does", (int(front.sum()), round(polar, 3)),
              polar > 2 * sphere_polar, baseline=round(sphere_polar, 3))
        pole_t = [f"beyond 60° of latitude: {int(round(100 * polar))} % of the points,",
                  f"against {int(round(100 * sphere_polar))} % on a uniform sphere"]
        sp = VGroup()
        for a, b in zip(la_, lo_):
            x3 = np.cos(np.radians(a)) * np.cos(np.radians(b))
            y3 = np.sin(np.radians(a))
            z3 = np.cos(np.radians(a)) * np.sin(np.radians(b))
            if z3 > 0:
                sp.add(Dot(S.get_center() + 1.8 * np.array([x3, y3, 0]), radius=0.035, color=BAD))
        st = para(["3 dimensions: uniform latitude and", "longitude crowd the poles", *pole_t,
                   "only in the plane is a uniform angle enough"], size=24).move_to([3.0, 0.0, 0])
        st[0].set_color(BAD)
        st[1].set_color(BAD)
        st[2].set_color(MUTED)
        st[3].set_color(MUTED)
        st[4].set_color(GOOD)
        self.say("di_angles")
        self.clear_all(keep=(head,))
        self.play(Create(S), Create(grid), run_time=0.8)
        self.play(FadeIn(sp), FadeIn(st[:2]), run_time=0.8)
        upto(self, "di_angles", "the circles of latitude")
        self.play(FadeIn(st[2:4]), run_time=0.6)
        upto(self, "di_angles", "Only in the plane")
        self.play(FadeIn(st[4]), run_time=0.5)
        self.end()
