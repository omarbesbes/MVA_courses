"""Part 2 of the Lecture 5 film, scenes S22 to S27: cost and error, rates, colour transfer, generative models.
Every number on screen comes from data/l5.json or data/*.npz (data/compute.py), through l5lib."""

from l5lib import *
from scipy.stats import norm as _norm

CR = load_npz("cross_profile.npz")
CR_PHI, CR_COST = np.degrees(CR["phi"]), CR["cost"]


def rgb_hex(c):
    c = np.clip(np.asarray(c, float), 0, 1)
    return "#%02x%02x%02x" % tuple(int(round(255 * v)) for v in c)


def colour_dots(P, cols, r=0.035, pos=None):
    """Colours as points of a (red, blue) plot, each drawn in its own colour."""
    pos = cols if pos is None else pos
    return VGroup(*[Dot(P.p(p[0], p[2]), radius=r, color=rgb_hex(c)) for p, c in zip(pos, cols)])


def image(name, height):
    im = ImageMobject(str(DATA / name))
    im.height = height
    return im


def cdf_curve(P, f, lo, hi, color, sw=4, n=160):
    xs = np.linspace(lo, hi, n)
    return P.curve(xs, f(xs), color=color, sw=sw)


def staircase(P, samples, lo, hi, color=SRC, sw=4):
    xs = np.sort(samples)
    n = len(xs)
    pts = [P.p(lo, 0)]
    for i, x in enumerate(xs):
        pts += [P.p(x, i / n), P.p(x, (i + 1) / n)]
    pts.append(P.p(hi, 1))
    return VMobject(color=color, stroke_width=sw).set_points_as_corners(pts)


# ================================================================== S22
class S22_Error(RScene):
    def construct(self):
        head = self.section("7.3", "Cost and error")
        rows = VGroup(T("project: K directions × n points × d multiplications = K d n", size=28),
                      T("sort: K sorts of n numbers = K n log n", size=28),
                      T("exact transport: about n³   (Remark 5)", size=28, color=COST))
        rows.arrange(DOWN, buff=0.4, aligned_edge=LEFT).move_to([0, 0.8, 0])
        self.say("er_cost")
        self.play(FadeIn(head), run_time=0.5)
        upto(self, "er_cost", "Projecting:")
        self.play(FadeIn(rows[0]), run_time=0.6)
        upto(self, "er_cost", "Sorting:")
        self.play(FadeIn(rows[1]), run_time=0.6)
        upto(self, "er_cost", "Remark 5")
        self.play(FadeIn(rows[2]), run_time=0.6)
        self.sync()

        fast = D["cost_proj"] + D["cost_sort"]
        cond = T(f"n = {int(D['cost_n']):,} points, d = {D['cost_d']}, K = {D['cost_K']} directions".replace(",", " "),
                 size=26, color=MUTED).move_to([0, -1.0, 0])
        strip = cost_strip([(f"sliced: about {sci(fast)}", fast, SLICED),
                            (f"exact plan: about {sci(D['cost_exact'])}", D["cost_exact"], COST)],
                           left=-6.0, width=7.0, y0=-1.8)
        ratio = T(f"about {int(round(D['cost_ratio'], -4)):,} times fewer; no n² table in memory".replace(",", " "),
                  size=26, color=ACC).move_to([0, -3.2, 0])
        self.say("er_cost_ex")
        self.play(FadeIn(cond), run_time=0.5)
        self.play(*[GrowFromEdge(r[0], LEFT) for r in strip], *[FadeIn(r[1]) for r in strip], run_time=1.0)
        upto(self, "er_cost_ex", "That is about 60")
        self.play(FadeIn(ratio), run_time=0.6)
        self.sync()

        cn = boxed(para(["needs n much larger than d, and a moderate K;", "few points in very high dimension:",
                         "n³ is small, the advantage shrinks"], size=26), color=DIM)
        cn[1][0].set_color(ACC)
        cn.move_to([0, 0.2, 0])
        self.say("er_cond")
        self.clear_all(keep=(head,))
        self.play(FadeIn(cn[0]), FadeIn(cn[1][0]), run_time=0.7)
        upto(self, "er_cond", "With few points")
        self.play(FadeIn(cn[1][1:]), run_time=0.7)
        self.sync()

        PP = profile_plane(-5.8, 2.6, -2.6, 0.8, ymax=1.0)
        pax = profile_axes(PP)
        cur = PP.curve(CR_PHI[::4], CR_COST[::4], color=SLICED, sw=3)
        lvl = DashedLine(PP.p(0, D["cross_sw2sq"]), PP.p(360, D["cross_sw2sq"]), color=SLICED, stroke_width=3)
        lt = T(f"exact average {num(D['cross_sw2sq'])}", size=22, color=SLICED).next_to(PP.p(360, D["cross_sw2sq"]),
                                                                                     RIGHT, buff=0.15)
        rng = np.random.default_rng(21)
        angs = rng.uniform(0, 360, 30)
        vals = 1 - np.abs(np.sin(2 * np.radians(angs)))
        dts = VGroup(*[Dot(PP.p(a, v), radius=0.07, color=DIR) for a, v in zip(angs, vals)])
        kk = ValueTracker(1)
        ro = always_redraw(lambda: T(f"average of the first {int(kk.get_value())}: "
                                     f"{num(vals[:int(kk.get_value())].mean())}", size=24, color=DIR)
                           .move_to([4.6, -0.6, 0]))
        ub = T("right on average: unbiased", size=26, color=ACC).move_to([4.6, -2.4, 0])
        self.say("er_unbiased")
        self.clear_all(keep=(head,))
        self.play(FadeIn(pax), Create(cur), run_time=0.9)
        self.add(ro)
        self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in dts], lag_ratio=0.08), kk.animate.set_value(30),
                  run_time=2.4, rate_func=linear)
        upto(self, "er_unbiased", "Their average over all")
        self.play(Create(lvl), FadeIn(lt), run_time=0.6)
        upto(self, "er_unbiased", "So the estimate")
        self.play(FadeIn(ub), run_time=0.5)
        self.sync()

        ro.clear_updaters()
        HP = Plane(0, 1, 0, 3.5, -5.8, 0.6, -2.8, 0.9)
        cnt, edges = np.histogram(CR_COST, bins=20, range=(0, 1), density=True)
        hb = VGroup()
        for k in range(20):
            r = Rectangle(width=HP.sx(0.05) * 0.9, height=max(HP.sy(min(cnt[k], 3.5)), 0.01), stroke_width=0,
                          fill_color=SLICED, fill_opacity=0.8)
            r.move_to(HP.p((edges[k] + edges[k + 1]) / 2, 0), aligned_edge=DOWN)
            hb.add(r)
        hax = plot_axes(HP, xticks=[0, 0.5, 1], size=20, xlabel="slice cost", xlab_pos="below")
        m, sd = D["cross_sw2sq"], D["cross_sd"]
        mline = DashedLine(HP.p(m, 0), HP.p(m, 3.5), color=ACC, stroke_width=3)
        sdl = DoubleArrow(HP.p(m - sd, 3.0), HP.p(m + sd, 3.0), buff=0, color=ACC, stroke_width=3, tip_length=0.15)
        mt = T(f"mean {num(m)}", size=22, color=ACC).next_to(HP.p(m, 3.5), UP, buff=0.1)
        st = outlined(T(f"± standard deviation {num(sd)}", size=22, color=ACC)).next_to(sdl, DOWN, buff=0.1)
        vk = para(["average of K independent copies:", "variance divided by K"], size=26).move_to([3.9, 1.0, 0])
        te = M(r"\text{typical error} = \frac{\text{standard deviation}}{\sqrt K}", size=34, color=ACC)
        te.move_to([3.9, -0.6, 0])
        self.say("er_var")
        self.clear_all(keep=(head,))
        self.play(FadeIn(hax), LaggedStart(*[GrowFromEdge(b, DOWN) for b in hb], lag_ratio=0.03), run_time=1.0)
        self.play(Create(mline), FadeIn(mt), GrowFromCenter(sdl), FadeIn(st), run_time=0.8)
        upto(self, "er_var", "A classical fact")
        self.play(FadeIn(vk), run_time=0.6)
        upto(self, "er_var", "So the typical error")
        self.play(FadeIn(te), run_time=0.7)
        self.sync()

        cx = para([f"the cross: variance {num(D['cross_var'], 3)},", f"standard deviation {num(sd)}",
                   f"K = 100:  {num(sd)} / 10 ≈ {num(D['mc_K100_rms'], 3)}"], size=26, color=ACC)
        cx.next_to([1.3, -1.4, 0], DR, buff=0)     # right of the histogram, below the formula
        cx[1].align_to(cx[0], LEFT)
        self.say("er_cross")
        self.play(FadeIn(cx[:2]), run_time=0.6)
        upto(self, "er_cross", "With 100 directions")
        self.play(FadeIn(cx[2]), run_time=0.6)
        self.sync()

        Ks = np.array(D["mc_K"])
        LP = log_plane(0, 3.1, -4.5, 0.2, -5.0, 1.6, -2.9, 2.2)
        lax = log_axes(LP, [0, 1, 2, 3], [-4, -3, -2, -1, 0], xlabel="number of directions K",
                       ylabel="error (root mean square)")
        sq = log_curve(LP, Ks, D["mc_sqrt"], SLICED, sw=4)
        sqt = T("standard deviation / √K", size=22, color=SLICED).next_to(lp(LP, 1024, D["mc_sqrt"][-1]), RIGHT,
                                                                           buff=0.15)
        pts = VGroup(*[Dot(lp(LP, k, e), radius=0.07, color=WHITE_PT) for k, e in zip(Ks, D["mc_err"])])
        ptt = T("measured over 4000 runs", size=22, color=WHITE_PT).move_to([4.4, 2.3, 0])
        a0, a1 = lp(LP, 10, 0.3), lp(LP, 100, 0.3)
        b1 = lp(LP, 100, 0.3 / np.sqrt(10))
        tri = VGroup(Line(a0, a1, color=MUTED, stroke_width=2), Line(a1, b1, color=MUTED, stroke_width=2),
                     Line(a0, b1, color=MUTED, stroke_width=2))
        trt = T("slope −½", size=22, color=MUTED).next_to(Line(a0, b1).get_center(), DL, buff=0.05)
        tens = para(["error ÷ 10", "⇔ 100 × more directions"], size=24, color=ACC).move_to([4.6, 1.4, 0])
        nod = T("no dimension in the rule", size=24, color=ACC).next_to(tens, DOWN, buff=0.3)
        self.say("er_plot")
        self.clear_all(keep=(head,))
        self.play(FadeIn(lax), run_time=0.6)
        self.play(LaggedStart(*[FadeIn(p, scale=0.5) for p in pts], lag_ratio=0.1), FadeIn(ptt), run_time=1.2)
        upto(self, "er_plot", "It follows the predicted")
        self.play(Create(sq), FadeIn(sqt), Create(tri), FadeIn(trt), run_time=1.0)
        self.play(FadeIn(tens), run_time=0.5)
        upto(self, "er_plot", "The rule involves")
        self.play(FadeIn(nod), run_time=0.5)
        self.sync()

        sl = log_curve(LP, Ks, D["mc_slide"], BAD, sw=3)
        sl.set_stroke(opacity=0.9)
        slt = T("variance / K  (slide 12)", size=22, color=BAD).next_to(lp(LP, 1024, D["mc_slide"][-1]), RIGHT, buff=0.15)
        hi = Circle(radius=0.2, color=ACC, stroke_width=3).move_to(lp(LP, 1024, D["mc_err"][-1]))
        hit = T(f"K = 1024:  {num(D['mc_err'][-1], 4)} against {num(D['mc_slide'][-1], 5)}", size=24, color=ACC)
        fit(hit, 4.8)
        hit.move_to([4.2, 1.8, 0])
        cb = para(["it is the average squared", "error, not the error"], size=22, color=BAD).next_to(hit, DOWN,
                                                                                                        buff=0.3)
        self.say("er_slide")
        self.play(FadeOut(VGroup(tens, nod, ptt)), Create(sl), FadeIn(slt), run_time=0.9)
        upto(self, "er_slide", "The variance over K is")
        self.play(FadeIn(cb), run_time=0.5)
        upto(self, "er_slide", "On the cross, the measured")
        self.play(Create(hi), FadeIn(hit), run_time=0.6)
        self.sync()

        RP = Plane(0, 3.1, 0.45, 0.65, -5.0, 2.4, -2.6, 1.6)
        rax = plot_axes(RP, xticks=[(0, "1"), (1, "10"), (2, "100"), (3, "1000")], yticks=[0.5, 0.55, 0.6],
                        size=20, xlabel="number of directions K", xlab_pos="below")
        true_ = float(np.sqrt(D["cross_sw2sq"]))
        tl = DashedLine(RP.p(0, true_), RP.p(3.1, true_), color=SLICED, stroke_width=3)
        tlt = T(f"true SW₂ ≈ {num(true_)}", size=22, color=SLICED).next_to(RP.p(3.1, true_), RIGHT, buff=0.15)
        rd = D["mc_root_mean"]
        rdots = VGroup(*[Dot(RP.p(np.log10(k), v), radius=0.07, color=SLICED) for k, v in zip(Ks, rd)])
        rdt = T("average the squares, root at the end", size=22, color=SLICED).move_to([3.0, 2.6, 0])
        bad = DashedLine(RP.p(0, rd[0]), RP.p(3.1, rd[0]), color=BAD, stroke_width=3)
        bdt = T(f"root per direction, then average: {num(rd[0])} for every K", size=22, color=BAD)
        bdt.next_to(RP.p(1.55, rd[0]), DOWN, buff=0.15)
        self.say("er_root")
        self.clear_all(keep=(head,))
        self.play(FadeIn(rax), Create(tl), FadeIn(tlt), run_time=0.7)
        self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in rdots], lag_ratio=0.1), FadeIn(rdt), run_time=1.2)
        upto(self, "er_root", "Taking the root")
        self.play(Create(bad), FadeIn(bdt), run_time=0.8)
        self.sync()

        recap(self, "mc_recap", ["K directions from normalised Gaussian vectors; project, sort, average.",
                                  "Computing time: about K d n + K n log n operations.",
                                  "The estimate is unbiased.",
                                  "Typical error: standard deviation of the slice costs / √K."],
              title="Recap of chapter 7")
        self.end()


# ================================================================== S23
class S23_Rates(RScene):
    def construct(self):
        head = chapter_card(self, 8, "A rate that does not depend on the dimension", "ra_title",
                            header=("8.1", "The experiment of slide 11"))
        P = Plane(-3, 3, -3, 3, -6.4, -1.8, -2.6, 2.0)
        rng = np.random.default_rng(8)
        a, b = rng.standard_normal((40, 2)), rng.standard_normal((40, 2))
        da, db = dots(P, a, SRC, r=0.06), dots(P, b, TGT, r=0.06)
        st = para(["two samples of n points,", "same round Gaussian, dimension d", "(drawn here in the plane)"], size=24)
        st.move_to([2.8, 1.2, 0])
        tz = T("true distance = 0: everything measured is error", size=24, color=ACC).move_to([2.6, -0.6, 0])
        fit(tz, 7.4)
        self.say("ra_setup")
        upto(self, "ra_setup", "Draw two independent")
        self.play(FadeIn(da), FadeIn(db), FadeIn(st), run_time=0.9)
        upto(self, "ra_setup", "The true distance is 0")
        self.play(FadeIn(tz), run_time=0.6)
        self.sync()

        LP = log_plane(1, 3, -1.4, 1.1, -5.2, 2.6, -2.8, 1.5)
        lax = log_axes(LP, [1, 2, 3], [-1, 0, 1], xlabel="number of points n", ylabel="computed distance")
        lb = T("lower is better", size=22, color=MUTED).move_to([4.8, -2.6, 0])
        ns = D["rate_n"]
        self.say("ra_axes")
        self.clear_all(keep=(head,))
        self.play(FadeIn(lax), run_time=0.7)
        upto(self, "ra_axes", "Lower is better")
        self.play(FadeIn(lb), run_time=0.4)
        self.sync()

        wc = VGroup()
        wl = VGroup()
        for d_, sw_ in ((2, 4), (10, 4), (50, 4)):
            ys = D[f"rate_w2_d{d_}"]
            c = log_curve(LP, ns, ys, COST, sw=sw_)
            wc.add(c)
            wl.add(T(f"W₂, d = {d_}: {num(ys[-1])}", size=22, color=COST).next_to(lp(LP, 1000, ys[-1]), RIGHT, buff=0.15))
        self.say("ra_w")
        for i, ph in enumerate(["In dimension 2", "In dimension 10", "and in dimension 50"]):
            upto(self, "ra_w", ph)
            self.play(Create(wc[i]), FadeIn(wl[i]), run_time=0.8)
        upto(self, "ra_w", "This is the curse")
        curse = T("the curse of dimensionality", size=24, color=COST).move_to([0.6, 2.3, 0])
        self.play(FadeIn(curse), run_time=0.5)
        self.sync()

        sc = VGroup(*[log_curve(LP, ns, D[f"rate_sw2_d{d_}"], SLICED, sw=4) for d_ in (2, 10, 50)])
        sl = T(f"SW₂, d = 2, 10, 50: {num(D['rate_sw2_d50'][-1])}", size=22, color=SLICED)
        sl.next_to(lp(LP, 1000, D["rate_sw2_d50"][-1]), RIGHT, buff=0.15)
        sk = T("500 random directions", size=22, color=SLICED).move_to([-1.3, -2.4, 0])
        self.say("ra_sw")
        self.play(LaggedStart(*[Create(c) for c in sc], lag_ratio=0.3), FadeIn(sk), run_time=1.4)
        upto(self, "ra_sw", "The three curves")
        self.play(FadeIn(sl), run_time=0.5)
        self.sync()

        sp = para([f"SW₂: slope ≈ {num(D['rate_slope_sw_d10'])}  (about −½)",
                   f"W₂, d = 50: slope ≈ {num(D['rate_slope_w_d50'])}  (chapter 1 rule: −1/50 = −0.02)"], size=24)
        fit(sp, 8.6)
        sp.move_to([1.6, 2.35, 0])
        sp[0].set_color(SLICED)
        sp[1].set_color(COST)
        self.say("ra_slopes")
        self.play(FadeOut(curse), FadeIn(sp[0]), run_time=0.6)
        upto(self, "ra_slopes", "In dimension 50")
        self.play(FadeIn(sp[1]), run_time=0.6)
        self.sync()

        # why
        h2 = self.section("8.2", "Why")
        Q = Plane(-3, 3, -3, 3, -6.4, -2.0, -2.4, 1.8)
        g = rng.standard_normal((30, 2))
        dq = dots(Q, g, SRC, r=0.06)
        deg = 25
        lnq = dir_line(Q, deg)
        fq, ddq = feet(Q, g, deg, SRC, r=0.05)
        nl = NumberLine1(-3.2, 3.2, 0.4, 6.4, y=-1.2, ticks=[-2, 0, 2])
        pr = g @ unit(deg)
        sd_ = nl.dots(pr, SRC, r=0.06)
        bl = bell(nl, 0, 1, MUTED, scale=2.4)
        w1 = T("slice of a sample = sample of the slice", size=26, color=ACC).move_to([3.4, 2.0, 0])
        w2 = T("every slice: the standard Gaussian, whatever d", size=22, color=MUTED).move_to([3.4, 1.4, 0])
        self.say("ra_why1")
        self.clear_all()
        self.play(FadeIn(h2), FadeIn(dq), Create(lnq), run_time=0.7)
        upto(self, "ra_why1", "Projecting n random")
        self.play(Create(ddq), FadeIn(fq), FadeIn(nl.axis), FadeIn(sd_), FadeIn(w1), run_time=1.0)
        upto(self, "ra_why1", "Here, every slice")
        self.play(FadeIn(bl), FadeIn(w2), run_time=0.7)
        self.sync()

        CP = Plane(-3, 3.5, 0, 1, -6.0, 0.8, -2.6, 1.4)
        F = lambda x: _norm.cdf(x, 0, 1)
        G = lambda x: _norm.cdf(x, 0.9, 0.7)
        cax = plot_axes(CP, xticks=[-2, 0, 2], yticks=[(0, "0"), (0.5, "½"), (1, "1")], size=20)
        cf, cg = cdf_curve(CP, F, -3, 3.5, SRC), cdf_curve(CP, G, -3, 3.5, TGT)
        cl = VGroup(T("F", size=26, color=SRC).next_to(CP.p(-1.6, F(-1.6)), UP, buff=0.15),
                    T("G", size=26, color=TGT).next_to(CP.p(1.7, G(1.7)), RIGHT, buff=0.15))
        hs = VGroup(*[DashedLine(CP.p(_norm.ppf(q), q), CP.p(_norm.ppf(q, 0.9, 0.7), q), color=PLAN, stroke_width=3)
                      for q in (0.15, 0.3, 0.5, 0.7, 0.85)])
        xs = np.linspace(-3, 3.5, 120)
        area = Polygon(*[CP.p(x, F(x)) for x in xs], *[CP.p(x, G(x)) for x in xs[::-1]], stroke_width=0,
                       fill_color=PLAN, fill_opacity=0.3)
        vs = VGroup(*[Line(CP.p(x, F(x)), CP.p(x, G(x)), color=ACC, stroke_width=2) for x in np.linspace(-1.6, 2.6, 22)])
        p1 = tag("proof for p = 1", color=ACC, size=22).move_to([4.2, 2.4, 0])
        t1 = T("W₁ = area between the two curves", size=24, color=PLAN).move_to([4.0, 0.6, 0])
        t2 = M(r"= \int |F(s) - G(s)|\, ds", size=34, color=ACC).next_to(t1, DOWN, buff=0.3)
        t3 = T("(vertical strips)", size=22, color=ACC).next_to(t2, DOWN, buff=0.15)
        self.say("ra_why2")
        self.clear_all(keep=(h2,))
        self.play(FadeIn(p1), run_time=0.5)
        upto(self, "ra_why2", "Recall the cumulative")
        self.play(FadeIn(cax), Create(cf), Create(cg), FadeIn(cl), run_time=1.0)
        upto(self, "ra_why2", "Matching by rank")
        self.play(LaggedStart(*[Create(h) for h in hs], lag_ratio=0.15), run_time=0.9)
        upto(self, "ra_why2", "W 1 averages")
        self.play(FadeIn(area), FadeIn(t1), run_time=0.7)
        upto(self, "ra_why2", "The same area")
        self.play(FadeOut(hs), LaggedStart(*[Create(v) for v in vs], lag_ratio=0.04), FadeIn(t2), FadeIn(t3), run_time=1.0)
        self.sync()

        samp = load_npz("ecdf.npz")["samples"]
        ec = staircase(CP, samp, -3, 3.5, color=SRC)
        tc = cdf_curve(CP, F, -3, 3.5, WHITE_PT, sw=3)
        s0 = 0.2
        Fs = float(F(s0))
        Es = float(np.mean(samp <= s0))
        gap = Line(CP.p(s0, Fs), CP.p(s0, Es), color=ACC, stroke_width=6)
        sl0 = T("s", size=22, color=ACC).next_to(CP.p(s0, 0), DOWN, buff=0.4)
        b1 = T("points left of s: n coin tosses", size=24).move_to([3.9, 1.6, 0])
        b2 = M(r"\text{variance: } F(1 - F) \ \to\ \frac{F(1 - F)}{n}", size=30).next_to(b1, DOWN, buff=0.3)
        b3 = M(r"\text{typical error} = \sqrt{\frac{F(1 - F)}{n}} \le \frac{1}{2\sqrt n}", size=30, color=ACC)
        b3.next_to(b2, DOWN, buff=0.3)
        b4 = T(f"n = {D['binom_n']}:  at most {num(D['binom_err'])}", size=26, color=ACC).next_to(b3, DOWN, buff=0.3)
        lbl = T("true F (white), sample of 20 points (orange)", size=20, color=MUTED).next_to(CP.p(0.25, 1), UP,
                                                                                         buff=0.15)
        self.say("ra_why3")
        self.play(FadeOut(VGroup(cf, cg, cl, area, vs, t1, t2, t3, p1)), run_time=0.5)
        self.play(Create(tc), Create(ec), FadeIn(lbl), run_time=1.0)
        self.play(Create(gap), FadeIn(sl0), FadeIn(b1), run_time=0.6)
        upto(self, "ra_why3", "One toss")
        self.play(FadeIn(b2), run_time=0.6)
        upto(self, "ra_why3", "So the typical")
        self.play(FadeIn(b3), run_time=0.6)
        upto(self, "ra_why3", "For 100 points")
        self.play(FadeIn(b4), run_time=0.5)
        self.sync()

        R = 2.5
        band = Polygon(*[CP.p(x, min(F(x) + 0.08, 1)) for x in np.linspace(-R, R, 60)],
                       *[CP.p(x, max(F(x) - 0.08, 0)) for x in np.linspace(R, -R, 60)], stroke_width=0, fill_color=ACC,
                       fill_opacity=0.3)
        ends = VGroup(DashedLine(CP.p(-R, 0), CP.p(-R, 1), color=MUTED, stroke_width=2),
                      DashedLine(CP.p(R, 0), CP.p(R, 1), color=MUTED, stroke_width=2))
        rl = VGroup(T("−R", size=22, color=MUTED).next_to(CP.p(-R, 0), DOWN, buff=0.45),
                    T("R", size=22, color=MUTED).next_to(CP.p(R, 0), DOWN, buff=0.45))
        c0 = para(["one sample against its own truth:", "W₁ = area between F and F_n"], size=22)
        c1 = T("ball of radius R: slices live in [−R, R]", size=22)
        c2 = T("average gap size ≤ 1/(2√n) at every s", size=22)
        c3 = T("× width 2R  →  ≤ R/√n per sample", size=22, color=ACC)
        c4 = para(["detour through the true distributions:", "two samples ≤ 2R/√n.  No d."], size=22, color=ACC)
        cc = VGroup(c0, c1, c2, c3, c4).arrange(DOWN, buff=0.3, aligned_edge=LEFT).move_to([4.0, 0.6, 0])
        self.say("ra_why4")
        self.play(FadeOut(VGroup(b1, b2, b3, b4, gap, sl0, lbl)), run_time=0.5)
        self.play(FadeIn(c0), run_time=0.6)
        upto(self, "ra_why4", "At each s")
        self.play(FadeIn(band), FadeIn(c2), run_time=0.7)
        self.sync()

        self.say("ra_why5")
        self.play(Create(ends), FadeIn(rl), FadeIn(c1), run_time=0.7)
        upto(self, "ra_why5", "Inside, the area")
        self.play(FadeIn(c3), run_time=0.6)
        upto(self, "ra_why5", "Finally, a detour")
        self.play(FadeIn(c4), run_time=0.6)
        self.sync()

        sl_ = VGroup(M(r"\text{slide 11: error} \sim n^{-1/(2p)}", size=36),
                     T("p = 1: 1/√n, the rate just proved", size=28, color=GOOD),
                     T("p = 2: n to the power −¼, a worst case", size=28, color=BAD),
                     T("our Gaussians: slope −½, observed", size=28, color=SLICED),
                     T("in every case, no dimension", size=28, color=ACC)).arrange(DOWN, buff=0.35)
        sl_.move_to([0, -0.2, 0])
        self.say("ra_slide")
        self.clear_all(keep=(h2,))
        self.play(FadeIn(sl_[0]), run_time=0.7)
        for i, ph in enumerate(["For p equal to 1", "For p equal to 2", "For the Gaussians", "In every case"]):
            upto(self, "ra_slide", ph)
            self.play(FadeIn(sl_[i + 1]), run_time=0.5)
        self.end()


# ================================================================== S24
class S24_Signal(RScene):
    def construct(self):
        head = self.section("8.3", "The catch")
        c = M(r"\text{shift of length 1: } SW_2 = \frac{1}{\sqrt d}", size=40, color=ACC).move_to([0, 2.0, 0])
        self.say("sg_caveat")
        self.play(FadeIn(head), run_time=0.5)
        upto(self, "sg_caveat", "A shift of length 1")
        self.play(FadeIn(c), run_time=0.7)
        self.sync()

        BP = Plane(0, 3, 0, 0.8, -4.6, 2.6, -2.8, 0.9)
        bax = plot_axes(BP, yticks=[0, 0.2, 0.4, 0.6, 0.8], size=20, ylabel="SW₂")
        dims, meas, true_ = D["sig_dims"], D["sig_measured"], D["sig_true"]
        bars = VGroup()
        for i, (d_, mv, tv) in enumerate(zip(dims, meas, true_)):
            x = 0.5 + i
            tb = Rectangle(width=BP.sx(0.3), height=BP.sy(tv), stroke_color=SLICED, stroke_width=3, fill_opacity=0)
            tb.move_to(BP.p(x - 0.17, 0), aligned_edge=DOWN)
            mb = Rectangle(width=BP.sx(0.3), height=BP.sy(mv), stroke_width=0, fill_color=SLICED, fill_opacity=0.85)
            mb.move_to(BP.p(x + 0.17, 0), aligned_edge=DOWN)
            tt = T(num(tv), size=20, color=SLICED).next_to(tb, UP, buff=0.08)
            mt = T(num(mv), size=20, color=INK).next_to(mb, UP, buff=0.08)
            dl = T(f"d = {int(d_)}", size=22, color=MUTED).next_to(BP.p(x, 0), DOWN, buff=0.15)
            bars.add(VGroup(tb, tt, mb, mt, dl))
        leg = VGroup(T("outline: true 1/√d", size=22, color=SLICED), T("filled: measured, 500 points", size=22))
        leg.arrange(DOWN, buff=0.15, aligned_edge=LEFT).move_to([4.9, 0.4, 0])
        self.say("sg_exp")
        self.play(c.animate.scale(0.75).move_to([3.9, 2.4, 0]), FadeIn(bax), run_time=0.6)
        upto(self, "sg_exp", "The true SW 2")
        self.play(*[FadeIn(VGroup(b[0], b[1], b[4])) for b in bars], FadeIn(leg[0]), run_time=0.8)
        upto(self, "sg_exp", "We measured")
        self.play(*[GrowFromEdge(b[2], DOWN) for b in bars], *[FadeIn(b[3]) for b in bars], FadeIn(leg[1]), run_time=0.8)
        self.sync()

        nz = float(np.mean(D["sig_noise"]))
        band = Rectangle(width=BP.sx(3), height=BP.sy(nz), stroke_width=0, fill_color=MUTED, fill_opacity=0.25)
        band.move_to(BP.p(0, 0), aligned_edge=DL)
        bt = para(["noise: two samples of the", f"same distribution, about {num(nz)}"], size=22, color=MUTED)
        bt.move_to([4.6, -0.5, 0])
        sq = M(r"0.14^2 + 0.11^2 \approx 0.18^2", size=32, color=ACC).move_to([4.6, -1.5, 0])
        dl = T("d = 50: barely above the noise", size=22, color=BAD).next_to(sq, DOWN, buff=0.22)
        self.say("sg_noise")
        self.play(FadeIn(band), FadeIn(bt), run_time=0.7)
        upto(self, "sg_noise", "Roughly")
        self.play(FadeIn(sq), run_time=0.6)
        upto(self, "sg_noise", "In dimension 50")
        self.play(FadeIn(dl), run_time=0.5)
        self.sync()

        eb = M(r"\text{error of } SW_1 \le \frac{1}{\sqrt K} + \frac{1}{\sqrt n} + \frac{1}{\sqrt n}", size=40)
        eb.move_to([0, 0.6, 0])
        ec = T("(ball of radius 1; course book)", size=22, color=MUTED).next_to(eb, DOWN, buff=0.3)
        bal = T("balance: K about n; fewer directions are often enough", size=26, color=ACC).move_to([0, -1.6, 0])
        self.say("sg_budget")
        self.clear_all(keep=(head,))
        upto(self, "sg_budget", "The course book combines")
        self.play(FadeIn(eb), FadeIn(ec), run_time=0.8)
        upto(self, "sg_budget", "The two errors balance")
        self.play(FadeIn(bal), run_time=0.6)
        self.sync()

        recap(self, "ra_recap", ["From samples, the error of SW does not depend on the dimension.",
                                  "1/√n for SW₁; at worst n^(−1/(2p)) for SW_p.",
                                  "Slice of a sample = sample of the slice; on the line, samples are accurate.",
                                  "W suffers from the curse of dimensionality.",
                                  "But differences living in few directions are diluted by √d."],
              title="Recap of chapter 8")
        self.end()


# ================================================================== S25
class S25_Colour(RScene):
    def construct(self):
        head = chapter_card(self, 9, "Slicing at work", "uw_title", header=("9.1", "Colour transfer"))
        tl = Line([-5.6, 0, 0], [5.6, 0, 0], color=DIM, stroke_width=3)
        evs = [(-4.0, "2006–07", "colour transfer by projections", "Pitié and co-authors"),
               (0.0, "2011", "the sliced distance", "Rabin and co-authors"),
               (4.0, "2013", "a thesis on sliced transport", "Bonnotte")]
        marks = VGroup()
        for x, yr, what, who in evs:
            marks.add(VGroup(Dot([x, 0, 0], radius=0.1, color=ACC), T(yr, size=28, color=ACC).move_to([x, 0.55, 0]),
                             para([what, who], size=22, align=ORIGIN).move_to([x, -0.85, 0])))
        self.say("uw_history")
        self.play(Create(tl), FadeIn(marks[0]), run_time=0.8)
        upto(self, "uw_history", "The sliced distance was")
        self.play(FadeIn(marks[1]), run_time=0.6)
        upto(self, "uw_history", "and studied by Bonnotte")
        self.play(FadeIn(marks[2]), run_time=0.6)
        self.sync()

        cz = load_npz("colour.npz")
        day = image("ct_day.png", 2.6).move_to([-4.3, 1.1, 0])
        dl = T("day", size=22, color=MUTED).next_to(day, DOWN, buff=0.12)
        CP = Plane(0, 1, 0, 1, 0.6, 5.4, -2.9, 1.9)
        cax = plot_axes(CP, xticks=[0, 1], yticks=[0, 1], size=20, xlabel="red", ylabel="blue")
        dd = colour_dots(CP, cz["day"])
        px = para([f"about {int(round(D['ct_pixels'], -3)):,} pixels:".replace(",", " "), "a cloud of colours"],
                  size=24, align=ORIGIN)
        px.move_to([-4.3, -1.15, 0])
        cs = para(["each pixel: (red, green, blue),", "a point of the colour cube"], size=22, color=MUTED, align=ORIGIN)
        cs.move_to([-4.3, -2.45, 0])
        sh = T("(drawn: red and blue values)", size=20, color=MUTED).next_to(CP.p(0.5, 1), UP, buff=0.45)
        self.say("uw_pixels")
        self.clear_all(keep=(head,))
        self.play(FadeIn(day), FadeIn(dl), run_time=0.7)
        upto(self, "uw_pixels", "Each pixel has")
        self.play(FadeIn(cax), FadeIn(cs), FadeIn(sh), run_time=0.6)
        self.play(LaggedStart(*[FadeIn(d) for d in dd], lag_ratio=0.002), run_time=1.2)
        upto(self, "uw_pixels", "Our day picture")
        self.play(FadeIn(px), run_time=0.5)
        self.sync()

        dusk = image("ct_dusk.png", 2.6).move_to([-4.3, 1.1, 0])
        ul = T("dusk", size=22, color=MUTED).next_to(dusk, DOWN, buff=0.12)
        ud = colour_dots(CP, cz["dusk"], r=0.03)
        ph = para(["photo of 10⁶ pixels:", "exact transport ≈ 10¹⁸ operations"], size=22, color=COST)
        ph.move_to([-4.3, -1.2, 0])     # where the pixel count stood
        self.say("uw_goal")
        self.play(FadeOut(px), day.animate.scale(0.6).move_to([-5.4, 2.1, 0]), FadeOut(dl), run_time=0.6)
        dusk.scale(0.6).move_to([-3.2, 2.1, 0])
        ul.next_to(dusk, DOWN, buff=0.1)
        self.play(FadeIn(dusk), FadeIn(ul), LaggedStart(*[FadeIn(d) for d in ud], lag_ratio=0.002), run_time=1.2)
        upto(self, "uw_goal", "For photographs")
        self.play(FadeIn(ph), run_time=0.5)
        self.sync()

        deg = 40
        u3 = np.array([np.cos(np.radians(deg)), 0, np.sin(np.radians(deg))])
        cen = np.array([0.5, 0.5, 0.5])
        ln = Line(CP.p(*(cen[[0, 2]] - 0.7 * u3[[0, 2]])), CP.p(*(cen[[0, 2]] + 0.7 * u3[[0, 2]])), color=DIR,
                  stroke_width=4)
        qs = np.linspace(0.08, 0.92, 6)       # six pixels of each picture, at evenly spaced ranks along the direction
        pa = np.quantile((cz["day"] - cen) @ u3, qs)
        pb = np.quantile((cz["dusk"] - cen) @ u3, qs)
        lo, hi = min(pa.min(), pb.min()) - 0.05, max(pa.max(), pb.max()) + 0.05
        nl = NumberLine1(lo, hi, -6.4, -0.8, y=-1.6, ticks=[], label_ticks=False)
        sa = nl.dots(pa, rgb_hex([0.9, 0.7, 0.3]), r=0.07, off=0.45)
        sb = nl.dots(pb, rgb_hex([0.5, 0.3, 0.7]), side=-1, r=0.07, off=0.45)
        mt = nl.match(pa, pb, off=0.45)
        it1 = colour_dots(CP, cz["it1"], pos=cz["it1"])
        st = para(["three directions at right angles;", "along each: sort both, give each day pixel",
                   "the value of the dusk pixel of the same rank"], size=22).move_to([-3.6, 0.2, 0])
        fit(st, 6.4)
        rp = T("then new directions, and repeat", size=22, color=ACC).move_to([-3.6, -2.6, 0])
        same = T("(equal pixel counts; otherwise ranks as fractions)", size=20, color=MUTED).next_to(rp, DOWN, buff=0.2)
        self.say("uw_idt")
        self.play(FadeOut(ph), FadeOut(cs), FadeOut(sh), Create(ln), FadeIn(st[0]), run_time=0.8)
        upto(self, "uw_idt", "Along each one")
        self.play(FadeIn(st[1:]), FadeIn(nl.axis), FadeIn(sa), FadeIn(sb), run_time=0.7)
        self.play(FadeIn(mt), run_time=0.6)
        self.play(Transform(dd, it1), run_time=1.2)
        upto(self, "uw_idt", "Then pick new")
        self.play(FadeIn(rp), run_time=0.5)
        upto(self, "uw_idt", "Here both pictures")
        self.play(FadeIn(same), run_time=0.5)
        self.sync()

        i1 = image("ct_it1.png", 2.9).move_to([-3.4, 0.6, 0])
        i30 = image("ct_it30.png", 2.9).move_to([3.4, 0.6, 0])
        l1 = T("after 1 round", size=24, color=MUTED).next_to(i1, DOWN, buff=0.15)
        l30 = T(f"after {D['ct_iters']} rounds", size=24, color=MUTED).next_to(i30, DOWN, buff=0.15)
        swt = T(f"SW between the colour clouds: {num(D['ct_sw_start'])} → below 0.001", size=26, color=SLICED)
        swt.move_to([0, -2.6, 0])
        self.say("uw_result")
        self.clear_all(keep=(head,))
        self.play(FadeIn(i1), FadeIn(l1), run_time=0.7)
        upto(self, "uw_result", "After 30 rounds")
        self.play(FadeIn(i30), FadeIn(l30), run_time=0.7)
        upto(self, "uw_result", "SW 2 between")
        self.play(FadeIn(swt), run_time=0.6)
        self.sync()

        zb = Rectangle(width=2.9, height=0.55, color=ACC, stroke_width=4).move_to(i30.get_top() + 0.33 * DOWN)
        pct_d, pct_g = D["ct_dusk_purple"], D["ct_day_green"]
        SB = Plane(0, 1, 0, 1, -6.0, -0.6, -3.1, -1.6)
        bd = Rectangle(width=SB.sx(pct_d), height=0.4, stroke_width=0, fill_color="#4B2E6B", fill_opacity=1)
        bd.move_to(SB.p(0, 0.8), aligned_edge=LEFT)
        bg = Rectangle(width=SB.sx(pct_g), height=0.4, stroke_width=0, fill_color="#3E6B35", fill_opacity=1)
        bg.move_to(SB.p(0, 0.15), aligned_edge=LEFT)
        td = T(f"dusk: dark purple {int(round(100 * pct_d))} %", size=22).next_to(bd, RIGHT, buff=0.15)
        tg = T(f"day: green hills, the darkest, {int(round(100 * pct_g))} %", size=22).next_to(bg, RIGHT, buff=0.15)
        kp = T("transport keeps proportions", size=26, color=ACC).move_to([0, 2.7, 0])
        rest = para(["the extra purple → the next darkest:", "the top of the sky"], size=22, color=ACC)
        rest.move_to([3.9, -1.95, 0])      # beside the dusk bar, clear of the day label
        self.say("uw_prop")
        self.play(FadeOut(swt), Create(zb), run_time=0.6)
        upto(self, "uw_prop", "Transport keeps")
        self.play(FadeIn(kp), run_time=0.5)
        upto(self, "uw_prop", "The dusk picture is 43")
        self.play(GrowFromEdge(bd, LEFT), FadeIn(td), run_time=0.6)
        self.play(GrowFromEdge(bg, LEFT), FadeIn(tg), run_time=0.6)
        upto(self, "uw_prop", "So the extra purple")
        self.play(FadeIn(rest), run_time=0.6)
        self.sync()

        # the sliced flow
        h2 = self.section("9.2", "The sliced flow")
        FP = Plane(-1.0, 3.0, -1.0, 2.0, -6.4, -1.0, -2.4, 1.6)
        x = np.array([0.2, 1.4])
        deg2 = 20
        u = unit(deg2)
        partner = 2.2
        lnf = dir_line(FP, deg2)
        xd = Dot(FP.p(*x), radius=0.1, color=SRC)
        fx = foot_pt(x, deg2)
        pp = partner * u
        fd = Dot(FP.p(*fx), radius=0.07, color=SRC)
        pd = Dot(FP.p(*pp), radius=0.09, color=TGT)
        dash = DashedLine(FP.p(*x), FP.p(*fx), color=MUTED, stroke_width=2)
        h = 0.35
        step = -h * (float(x @ u) - partner) * u
        sa_ = Arrow(FP.p(*x), FP.p(*(x + step)), buff=0, color=PLAN, stroke_width=5, tip_length=0.18)
        fl = M(r"x \leftarrow x - h\,\big(\langle \theta, x \rangle - \text{partner}\big)\,\theta", size=34)
        fl.move_to([3.2, 0.8, 0])
        ht = T("h: a small step size", size=22, color=MUTED).next_to(fl, DOWN, buff=0.25)
        pt = T("partner: same rank in the other cloud, along θ", size=22, color=TGT).next_to(ht, DOWN, buff=0.25)
        gr = para(["the fastest way down for SW₂²:", "the gradient (next section)"], size=22, color=ACC)
        gr.next_to(pt, DOWN, buff=0.35)
        self.say("uw_flow")
        self.clear_all()
        self.play(FadeIn(h2), FadeIn(xd), Create(lnf), run_time=0.6)
        upto(self, "uw_flow", "Along each one")
        self.play(Create(dash), FadeIn(fd), FadeIn(pd), FadeIn(pt), run_time=0.7)
        self.play(GrowArrow(sa_), FadeIn(fl), FadeIn(ht), run_time=0.8)
        upto(self, "uw_flow", "In the course book")
        self.play(FadeIn(gr), run_time=0.6)
        self.sync()

        fz = load_npz("flow.npz")
        traj, tgt = fz["traj"], fz["target"]
        GP = Plane(-2.3, 2.1, -1.4, 1.4, -5.6, 1.6, -3.0, 1.8)
        td_ = dots(GP, tgt, TGT, r=0.07)
        fr = ValueTracker(0)
        nF = traj.shape[0]

        def cur_pts():
            f = min(fr.get_value(), nF - 1)
            i0 = int(np.floor(f))
            i1 = min(i0 + 1, nF - 1)
            a = f - i0
            return (1 - a) * traj[i0] + a * traj[i1]

        mov = always_redraw(lambda: VGroup(*[Dot(GP.p(*p), radius=0.06, color=SRC) for p in cur_pts()]))

        def trails():
            f = int(min(fr.get_value(), nF - 1))
            g = VGroup()
            if f < 1:
                return g
            for j in range(traj.shape[1]):
                pts = [GP.p(*traj[k, j]) for k in range(0, f + 1, 2)]
                if len(pts) > 1:
                    g.add(VMobject(color=PLAN, stroke_width=1.5, stroke_opacity=0.6).set_points_as_corners(pts))
            return g

        trl = always_redraw(trails)
        info = para([f"{D['flow_m']} orange points: a blob", f"{D['flow_m']} blue points: a ring",
                     f"{D['flow_K']} directions per step"], size=24).move_to([4.6, 0.8, 0])
        bend = para(["paths bend: the sorted", "matchings change"], size=22, color=PLAN).move_to([4.6, -1.0, 0])
        self.say("uw_flow_demo")
        self.clear_all(keep=(h2,))
        self.play(FadeIn(td_), FadeIn(info), run_time=0.6)
        self.add(trl, mov)
        self.play(fr.animate.set_value(nF - 1), run_time=max(self.dur("uw_flow_demo") * 0.6, 5.0), rate_func=linear)
        upto(self, "uw_flow_demo", "The paths bend")
        self.play(FadeIn(bend), run_time=0.5)
        self.sync()

        e1 = para([f"after {D['flow_steps']} steps: every orange", "point sits on a ring point"], size=22)
        e1.move_to([4.6, 0.9, 0])
        e2 = para([f"cost: {num(D['flow_extra_pct'])} % above", "the best matching"], size=22, color=SLICED)
        e2.next_to(e1, DOWN, buff=0.3)
        e3 = T(f"{D['flow_differ']} of {D['flow_m']} partners differ", size=22, color=BAD).next_to(e2, DOWN, buff=0.2)
        e4 = T("reaches the target, not the best plan", size=24, color=ACC, weight=BOLD).move_to([0, 2.6, 0])
        self.say("uw_flow_end")
        self.play(FadeOut(bend), FadeOut(info), FadeIn(e1), run_time=0.5)
        upto(self, "uw_flow_end", "The matching it found")
        self.play(FadeIn(e2), run_time=0.5)
        upto(self, "uw_flow_end", "yet 38")
        self.play(FadeIn(e3), run_time=0.5)
        upto(self, "uw_flow_end", "The flow reaches")
        self.play(FadeIn(e4), run_time=0.5)
        self.end()


# ================================================================== S26
class S26_Generative(RScene):
    def construct(self):
        head = self.section("9.3", "Generative models")
        boxes = [("noise", MUTED), ("network\n(parameters)", ACC), ("batch", SRC)]
        bx = VGroup()
        for i, (t, c) in enumerate(boxes):
            bx.add(boxed(para(t.split("\n"), size=24, color=c, align=ORIGIN), color=c).move_to([-5.2 + 3.0 * i, 1.0, 0]))
        data = boxed(T("data", size=24, color=TGT), color=TGT).move_to([3.4, 2.6, 0])
        loss = boxed(M(r"\widehat{SW}_2^{\,2}(\text{batch}, \text{data})", size=30, color=SLICED), color=SLICED)
        loss.move_to([3.4, 1.0, 0])
        arr = VGroup(Arrow(bx[0].get_right(), bx[1].get_left(), buff=0.1, color=DIM),
                     Arrow(bx[1].get_right(), bx[2].get_left(), buff=0.1, color=DIM),
                     Arrow(bx[2].get_right(), loss.get_left(), buff=0.1, color=DIM),
                     Arrow(data.get_bottom(), loss.get_top(), buff=0.1, color=DIM))
        steps = T("draw K directions, project batch and data, sort, compare by rank", size=24, color=MUTED)
        steps.move_to([0, -0.8, 0])
        self.say("gm_loss")
        self.play(FadeIn(head), FadeIn(bx), FadeIn(arr[:2]), run_time=0.8)
        upto(self, "gm_loss", "generate a batch")
        self.play(FadeIn(data), FadeIn(loss), FadeIn(arr[2:]), run_time=0.8)
        self.play(FadeIn(steps), run_time=0.6)
        self.sync()

        nl = NumberLine1(-1, 5, -5.6, 1.0, y=-2.4, ticks=[], label_ticks=False)
        g0, d0 = 0.8, 3.4
        gp = Dot(nl.x(g0) + 0.32 * UP, radius=0.11, color=SRC)
        dp = Dot(nl.x(d0) + 0.32 * DOWN, radius=0.11, color=TGT)
        gl = T("generated point", size=20, color=SRC).next_to(gp, LEFT, buff=0.15)     # clear of the brace above
        dl = T("data point of the same rank", size=20, color=TGT).next_to(dp, DOWN, buff=0.15)
        brace = BraceBetweenPoints(nl.x(g0), nl.x(d0), direction=UP, color=MUTED).shift(0.6 * UP)
        gpt = T("gap", size=22, color=MUTED).next_to(brace, UP, buff=0.1)
        pull = Arrow(nl.x(g0) + 0.32 * UP, nl.x(g0 + 1.3) + 0.32 * UP, buff=0, color=PLAN, stroke_width=6,
                     tip_length=0.2)
        dg = para(["gap shrinks by h:", "gap² drops by ≈ 2 × gap × h"], size=24, color=ACC).move_to([4.2, -1.55, 0])
        tg = para(["small move: same order", "→ the true gradient"], size=22, color=MUTED).next_to(dg, DOWN, buff=0.3)
        cr = T("back-propagation → the parameters", size=22, color=MUTED).next_to(tg, DOWN, buff=0.2)
        self.say("gm_grad")
        self.play(steps.animate.shift(0.2 * UP), FadeIn(nl.axis), FadeIn(gp), FadeIn(dp), FadeIn(gl), FadeIn(dl),
                  run_time=0.7)
        upto(self, "gm_grad", "With the matching fixed")
        self.play(GrowFromCenter(brace), FadeIn(gpt), FadeIn(dg), run_time=0.7)
        upto(self, "gm_grad", "So, to lower")
        self.play(GrowArrow(pull), run_time=0.6)
        upto(self, "gm_grad", "A small move")
        self.play(FadeIn(tg), run_time=0.5)
        upto(self, "gm_grad", "The computer then")
        self.play(FadeIn(cr), run_time=0.5)
        self.sync()

        gz = load_npz("generator.npz")
        off = np.array([1.2, 0.3])
        panels = Group()
        for i, (key, lab) in enumerate((("x0", "step 0"), ("x10", "step 10"), ("x30", "step 30"), ("x200", "step 200"))):
            cx = -5.2 + 2.9 * i
            c = np.array([cx, 1.0, 0])
            fr = Square(side_length=2.7, color=DIM, stroke_width=1.5).move_to(c)
            im_d = scatter_image(gz["data"] - off, c, 0.27, color=TGT, half_extent=4.8, dot=2, alpha=0.6)
            im_g = scatter_image(gz[key] - off, c, 0.27, color=SRC, half_extent=4.8, dot=2, alpha=0.6)
            panels.add(Group(fr, im_d, im_g, T(lab, size=22, color=MUTED).next_to(fr, DOWN, buff=0.1)))
        LPp = Plane(0, 200, 0, 5, -5.2, 1.4, -3.3, -1.2)
        lax = plot_axes(LPp, xticks=[0, 100, 200], yticks=[0, 5], size=20, xlabel="step", ylabel="sliced loss")
        lc = LPp.curve(np.arange(len(gz["loss"])), np.minimum(gz["loss"], 5), color=SLICED, sw=3)
        lt = T(f"{num(D['gen_loss0'], 1)} → about {num(D['gen_loss_end'])}", size=24, color=SLICED).move_to([4.2, -2.0, 0])
        gt = para([f"generator: 6 numbers", f"data: {D['gen_n']} points", f"{D['gen_K']} directions per step"],
                  size=22).move_to([4.6, -2.4, 0])
        self.say("gm_toy")
        self.clear_all(keep=(head,))
        upto(self, "gm_toy", "The data are")
        for p in panels:
            self.play(FadeIn(p), run_time=0.5)
        upto(self, "gm_toy", "With 32 directions")
        self.play(FadeIn(lax), Create(lc), run_time=1.2)
        self.play(FadeIn(lt), run_time=0.5)
        self.sync()

        tab = VGroup(
            VGroup(T("", size=26), T("Wasserstein GAN", size=26, color=COST), T("sliced loss", size=26, color=SLICED)),
            VGroup(T("faces", size=26), T(num(D["fid_celeba"][0], 1), size=26, color=COST),
                   T(num(D["fid_celeba"][1], 1), size=26, color=SLICED)),
            VGroup(T("bedrooms", size=26), T(num(D["fid_lsun"][0], 1), size=26, color=COST),
                   T(num(D["fid_lsun"][1], 1), size=26, color=SLICED)))
        for r in tab:
            for j, cell in enumerate(r):
                cell.move_to([-3.0 + 3.4 * j, 0, 0])
        tab.arrange(DOWN, buff=0.45).move_to([0, 0.4, 0])
        ft = T("Fréchet inception distance (lower is better); Wu and co-authors, 2019; slide 10", size=22, color=MUTED)
        ft.next_to(tab, DOWN, buff=0.5)
        self.say("gm_real")
        self.clear_all(keep=(head,))
        upto(self, "gm_real", "Wu and co-authors")
        self.play(FadeIn(tab), run_time=0.8)
        upto(self, "gm_real", "Lower is better")
        self.play(FadeIn(ft), run_time=0.5)
        self.sync()

        h2 = new_section(self, head, "9.4", "Max-sliced")
        PP = profile_plane(-5.8, 2.4, -2.6, 0.6, ymax=1.0)
        pax = profile_axes(PP)
        cur = PP.curve(CR_PHI[::4], CR_COST[::4], color=SLICED, sw=4)
        lvl = DashedLine(PP.p(0, D["cross_sw2sq"]), PP.p(360, D["cross_sw2sq"]), color=SLICED, stroke_width=2)
        mx = Dot(PP.p(0, D["cross_max"]), radius=0.12, color=ACC)
        mx2 = Dot(PP.p(180, D["cross_max"]), radius=0.12, color=ACC)
        mt = para(["max-sliced:", "the largest slice cost"], size=24, color=ACC).move_to([4.7, 1.5, 0])
        ch = M(r"SW \le \text{MaxSW} \le W", size=36).move_to([4.7, 0.3, 0])
        cv = para(["squares, on the cross:", f"{num(D['cross_sw2sq'])} ≤ {num(D['cross_max'], 0)} ≤ 2"], size=24,
                  color=ACC).next_to(ch, DOWN, buff=0.3)
        tr = T("translation: MaxSW = W", size=24, color=MUTED).next_to(cv, DOWN, buff=0.3)
        self.say("gm_max")
        self.clear_all(keep=(h2,))
        self.play(FadeIn(pax), Create(cur), Create(lvl), run_time=1.0)
        upto(self, "gm_max", "The max-sliced")
        self.play(FadeIn(mx), FadeIn(mx2), FadeIn(mt), run_time=0.6)
        upto(self, "gm_max", "It lies between")
        self.play(FadeIn(ch), run_time=0.6)
        upto(self, "gm_max", "On the cross")
        self.play(FadeIn(cv), run_time=0.5)
        upto(self, "gm_max", "For a translation")
        self.play(FadeIn(tr), run_time=0.5)
        self.sync()

        tags = VGroup(*[tag(t, color=ACC, size=26) for t in ("comparing datasets", "domain adaptation",
                                                             "3D point clouds", "textures")])
        tags.arrange(RIGHT, buff=0.4).move_to([0, 1.0, 0])
        fit(tags, 12.8)
        ticks = VGroup(*[T(f"✓ {t}", size=28, color=GOOD) for t in ("sorting is cheap", "no dimension in the error",
                                                                    "the gradient is easy")])
        ticks.arrange(DOWN, buff=0.3, aligned_edge=LEFT).move_to([0, -1.2, 0])
        self.say("gm_more")
        self.clear_all(keep=(h2,))
        self.play(LaggedStart(*[FadeIn(t, shift=0.1 * UP) for t in tags], lag_ratio=0.3), run_time=1.4)
        upto(self, "gm_more", "Each relies")
        self.play(LaggedStart(*[FadeIn(t) for t in ticks], lag_ratio=0.3), run_time=1.0)
        self.sync()

        recap(self, "uw_recap", ["Iterated sort-and-match transfers colours and moves clouds.",
                                  "The sliced flow reaches the target, though not along the best plan.",
                                  "The Monte Carlo estimate is a cheap loss with an easy gradient.",
                                  "Max-sliced keeps the direction with the largest slice cost."],
              title="Recap of chapter 9")
        self.end()


# ================================================================== S27
class S27_Summary(RScene):
    def construct(self):
        title = T("The lecture in a few sentences", size=40, color=ACC, weight=BOLD).to_edge(UP, buff=0.6)
        self.say("su_intro")
        self.play(FadeIn(title, shift=0.1 * DOWN), run_time=0.8)
        self.sync()
        items = [["Exact transport: about n³ operations;", "error from samples ≈ n to the power −1/d."],
                 ["On the line, transport is a sort."],
                 ["SW_p: the p-th root of the average slice cost W_p^p", "over uniform directions; a distance."],
                 ["SW_p^p ≤ c(d, p) W_p^p;  SW₂ ≤ W₂ / √d,", "with equality for translations."],
                 ["Computing: K d n + K n log n;  error: standard deviation / √K."],
                 ["From samples: no dimension in the error; shifts diluted by √d."]]
        lines = VGroup()
        for it in items:   # bullet dot level with the first line of each item
            txt = para(it, size=27, buff=0.1)
            dot = Dot(radius=0.05, color=ACC).next_to(txt[0], LEFT, buff=0.22)
            lines.add(VGroup(dot, txt))
        lines.arrange(DOWN, buff=0.3, aligned_edge=LEFT).move_to([0, -0.45, 0])
        for key, ln in zip(["su_why", "su_line", "su_def", "su_compare", "su_compute", "su_stats"], lines):
            self.say(key)
            self.play(FadeIn(ln, shift=0.1 * UP), run_time=0.7)
            self.sync()
        card = boxed(para(["Reflexes for the exam", "slice by slice, then average over directions",
                           "average of ⟨θ, z⟩² = |z|² / d",
                           "test: dimension 1, single points, translations, the cross"], size=28, align=ORIGIN), color=ACC)
        card[1][0].set_color(ACC)
        self.say("su_reflex")
        self.play(FadeOut(lines), FadeIn(card, shift=0.1 * UP), run_time=0.8)
        self.sync()
        nxt = boxed(para(["Next: Lecture 6", "dynamic optimal transport and flow matching"], size=32, align=ORIGIN),
                    color=SLICED)
        nxt[1][0].set_color(SLICED)
        thanks = T("Thank you for watching", size=30, color=MUTED).next_to(nxt, DOWN, buff=0.6)
        self.say("su_next")
        self.play(FadeOut(card), FadeOut(title), FadeIn(nxt), run_time=0.8)
        upto(self, "su_next", "Thank you")
        self.play(FadeIn(thanks), run_time=0.6)
        self.end()
