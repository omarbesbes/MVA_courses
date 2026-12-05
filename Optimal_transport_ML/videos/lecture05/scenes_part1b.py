"""Part 1 of the Lecture 5 film, scenes S08 to S14: the sliced Wasserstein distance and why it is a distance.
Every number on screen comes from data/l5.json or data/*.npz (data/compute.py), through l5lib."""

from l5lib import *

CR = load_npz("cross_profile.npz")
CR_PHI, CR_COST = np.degrees(CR["phi"]), CR["cost"]
DG = load_npz("diag_profile.npz")
DG_PHI, DG_COST = np.degrees(DG["phi"]), DG["cost"]
CA, CB = np.array(D["cross_a"]), np.array(D["cross_b"])


def c4_cost(deg):
    u = unit(deg)
    return slice_costs_sorted(C4_MU @ u, C4_NU @ u)


def cross_cost(deg):
    return 1 - abs(np.sin(2 * np.radians(deg)))


def profile_curve(P, phis, costs, color=SLICED, sw=4, step=4):
    return P.curve(phis[::step], costs[::step], color=color, sw=sw)


def value_bars(rows, x0, y0, scale, width=0.55, gap=0.35, size=22):
    """Vertical bars standing on y0: rows = [(label, value, colour)]."""
    g = VGroup()
    for i, (lab, v, col) in enumerate(rows):
        r = Rectangle(width=width, height=max(v * scale, 0.02), stroke_width=0, fill_color=col, fill_opacity=0.9)
        r.move_to([x0 + i * (width + gap), y0, 0], aligned_edge=DOWN)
        t = T(lab, size=size, color=col).next_to(r, UP, buff=0.1)
        g.add(VGroup(r, t))
    return g


# ================================================================== S08
class S08_Define(RScene):
    def construct(self):
        head = chapter_card(self, 4, "The sliced Wasserstein distance", "sw_title", header=("4.1", "The definition"))
        P = Plane(-0.5, 6.0, -1.5, 4.0, -6.6, -0.8, -2.6, 2.3)
        mu, nu = dots(P, C4_MU, SRC), dots(P, C4_NU, TGT)
        nl = NumberLine1(-2, 7, 0.4, 6.6, y=1.0, ticks=range(-2, 8), label_buff=0.5)
        ang = ValueTracker(30.0)

        def line_grp():
            d = ang.get_value()
            ln = dir_line(P, d)
            f1, d1 = feet(P, C4_MU, d, SRC)
            f2, d2 = feet(P, C4_NU, d, TGT)
            return VGroup(ln, d1, d2, f1, f2)

        def slice_grp():
            u = unit(ang.get_value())
            a, b = C4_MU @ u, C4_NU @ u
            return VGroup(nl.dots(a, SRC), nl.dots(b, TGT, side=-1), nl.match(np.sort(a), np.sort(b)))

        def readout():
            return T(f"slice cost: {num(c4_cost(ang.get_value()))}", size=28, color=SLICED).move_to([3.5, -0.9, 0])

        lg = always_redraw(line_grp)
        sg = always_redraw(slice_grp)
        ro = always_redraw(readout)
        self.say("sw_idea")
        self.play(FadeIn(mu), FadeIn(nu), run_time=0.6)
        upto(self, "sw_idea", "Pick a direction")
        self.play(FadeIn(lg), run_time=0.7)
        upto(self, "sw_idea", "slice both")
        self.play(FadeIn(nl.axis), FadeIn(sg), run_time=0.8)
        upto(self, "sw_idea", "compute the transport")
        self.play(FadeIn(ro), run_time=0.5)
        upto(self, "sw_idea", "This cost depends")
        self.play(ang.animate.set_value(80), run_time=2.0)
        self.sync()

        # profile building over a full turn
        phis = np.linspace(0, 360, 361)
        costs = np.array([c4_cost(p) for p in phis])
        ymax = float(np.ceil(costs.max()))
        PP = profile_plane(0.6, 6.4, -3.0, -0.9, ymax=ymax)
        pax = profile_axes(PP, yticks=[0, int(ymax)], ylabel="slice cost W₂²")
        drawn = ValueTracker(0.0)

        def partial():
            m = max(int(drawn.get_value()), 1)
            return PP.curve(phis[:m + 1], costs[:m + 1], color=SLICED, sw=4)

        def mean_line():
            m = max(int(drawn.get_value()), 1)
            mv = costs[:m + 1].mean()
            return DashedLine(PP.p(0, mv), PP.p(360, mv), color=SLICED, stroke_width=2)

        cur = always_redraw(partial)
        ml = always_redraw(mean_line)
        avg = float(costs[:-1].mean())
        fine = float(np.mean([c4_cost(p) for p in np.linspace(0, 360, 3600, endpoint=False)]))
        claim(self, "sw_avg: the average of the drawn profile is the average over all directions",
              (round(avg, 3), round(fine, 3)), abs(avg - fine) < 0.01)
        mlab = T(f"running average → SW₂² ≈ {num(avg)}", size=22, color=SLICED).next_to(PP.p(360, ymax), UP, buff=0.1)
        mlab.shift(0.4 * UP).align_to(PP.p(360, ymax), RIGHT)
        root = T(f"p-th root (p = 2):  SW₂ ≈ {num(np.sqrt(avg))}", size=26, color=SLICED, weight=BOLD)
        root.move_to([-3.6, -3.2, 0])
        self.say("sw_avg")
        self.play(FadeOut(ro), FadeOut(nl.axis), FadeOut(sg), run_time=0.5)
        self.play(FadeIn(pax), run_time=0.5)
        ang.set_value(0)
        self.add(cur, ml)
        self.play(ang.animate.set_value(360), drawn.animate.set_value(360), run_time=max(self.dur("sw_avg") * 0.55, 4),
                  rate_func=linear)
        self.play(FadeIn(mlab), run_time=0.5)
        upto(self, "sw_avg", "and its p-th root")
        self.play(FadeIn(root), run_time=0.6)
        self.sync()

        cur.clear_updaters()
        ml.clear_updaters()
        lg.clear_updaters()
        f = M(r"SW_p^p(\mu, \nu) = \mathop{\mathbb{E}}_{\theta\ \text{uniform}} \Big[ W_p^p(\mu^\theta, \nu^\theta) \Big]",
              size=44)
        fl = T("average over a random direction θ of the slice cost", size=26, color=MUTED)
        fd = T("definition 2 of the notes (Rabin and co-authors)", size=24, color=MUTED)
        fg = VGroup(f, fl, fd).arrange(DOWN, buff=0.35).move_to([0, 0.4, 0])
        self.say("sw_formula")
        self.clear_all(keep=(head,))
        self.play(FadeIn(f), run_time=0.9)
        self.play(FadeIn(fl), run_time=0.6)
        upto(self, "sw_formula", "This is definition")
        self.play(FadeIn(fd), run_time=0.5)
        self.sync()

        C = Circle(radius=1.6, color=DIR, stroke_width=3).move_to([-3.2, -0.6, 0])
        rng = np.random.default_rng(11)
        rd = VGroup(*[Dot(C.get_center() + 1.6 * np.array([np.cos(a), np.sin(a), 0]), radius=0.07, color=DIR)
                      for a in rng.uniform(0, 2 * np.pi, 24)])
        ut = para(["in the plane: φ uniform", "between 0° and 360°"], size=26, color=DIR).move_to([-3.2, -2.85, 0])
        ua = para(["average over φ =", "area under the graph ÷ 360°"], size=24, color=ACC).move_to([3.0, -1.2, 0])
        self.say("sw_uniform")
        self.play(FadeOut(fl), FadeOut(fd), f.animate.scale(0.8).to_edge(UP, buff=1.2), run_time=0.6)
        self.play(Create(C), run_time=0.6)
        self.play(LaggedStart(*[FadeIn(d, scale=0.3) for d in rd], lag_ratio=0.08), run_time=1.6)
        self.play(FadeIn(ut), run_time=0.5)
        upto(self, "sw_uniform", "For a quantity")
        self.play(FadeIn(ua), run_time=0.6)
        self.sync()
        self.play(FadeOut(ua), run_time=0.4)

        S = Circle(radius=1.6, color=DIR, stroke_width=3).move_to([3.0, -0.6, 0])
        eq = Ellipse(width=3.2, height=0.8, color=DIR, stroke_width=2, stroke_opacity=0.6).move_to(S)
        mer = Ellipse(width=1.0, height=3.2, color=DIR, stroke_width=2, stroke_opacity=0.4).move_to(S)
        patch = Ellipse(width=0.7, height=0.45, color=ACC, fill_color=ACC, fill_opacity=0.5, stroke_width=2)
        patch.move_to(S.get_center() + [0.6, 0.8, 0])
        st = para(["in 3 dimensions: probability", "proportional to area;", "rotations do not change it"], size=24)
        st.move_to([3.0, -3.0, 0])
        self.say("sw_sphere3")
        self.play(Create(S), Create(eq), Create(mer), run_time=0.8)
        self.play(FadeIn(patch), FadeIn(st[0]), FadeIn(st[1]), run_time=0.7)
        upto(self, "sw_sphere3", "rotating the sphere")
        self.play(Rotate(VGroup(eq, mer, patch), angle=PI / 2, about_point=S.get_center()), FadeIn(st[2]),
                  run_time=1.5)
        self.sync()

        nl2 = NumberLine1(-1, 10, -5.5, 5.5, y=0.6, ticks=range(0, 10), label_ticks=False)
        o, b = nl2.dots(D["line_x"], SRC), nl2.dots(D["line_y"], TGT, side=-1)
        gaps = VGroup()
        for xa, xb in zip(D["line_x"], D["line_y"]):
            gaps.add(Line(nl2.x(xa) + 0.75 * DOWN, nl2.x(xb) + 0.75 * DOWN, color=PLAN, stroke_width=5))
        gl = T("gaps between points of the same rank", size=24, color=PLAN).next_to(gaps, DOWN, buff=0.3)
        cl = T("slice cost = average of gap to the power p;  then average over directions", size=26,
               color=SLICED).move_to([0, -2.4, 0])
        self.say("sw_clouds")
        self.clear_all(keep=(head,))
        self.play(FadeIn(nl2.axis), FadeIn(o), FadeIn(b), run_time=0.7)
        self.play(LaggedStart(*[Create(g) for g in gaps], lag_ratio=0.2), FadeIn(gl), run_time=1.2)
        upto(self, "sw_clouds", "average the p-th")
        self.play(FadeIn(cl), run_time=0.6)
        self.end()


# ================================================================== S09
XP = Plane(-1.6, 1.6, -1.6, 1.6, -6.4, -2.6, -1.0, 2.8)       # the cross
SNL = dict(x0=-1.3, x1=1.3, left=-0.6, right=4.6, y=2.1)
PPC = profile_plane(-5.8, 3.4, -2.9, -1.1, ymax=1.0)


class S09_Cross(RScene):
    def construct(self):
        head = self.section("4.2", "An example: the cross")
        P = XP
        ax = VGroup(Line(P.p(-1.5, 0), P.p(1.5, 0), color=DIM, stroke_width=1.5),
                    Line(P.p(0, -1.5), P.p(0, 1.5), color=DIM, stroke_width=1.5))
        mu, nu = dots(P, CA, SRC, r=0.11), dots(P, CB, TGT, r=0.11)
        lab = VGroup(T("(−1, 0)", size=20, color=SRC).next_to(mu[0], DOWN, buff=0.12),
                     T("(1, 0)", size=20, color=SRC).next_to(mu[1], DOWN, buff=0.12),
                     T("(0, −1)", size=20, color=TGT).next_to(nu[0], RIGHT, buff=0.12),
                     T("(0, 1)", size=20, color=TGT).next_to(nu[1], RIGHT, buff=0.12))
        for l_ in lab:   # keep the labels legible when direction lines and arrows cross them later
            outlined(l_).set_z_index(5)
        halves = T("each point: weight ½", size=22, color=MUTED).next_to(P.p(0, -1.6), DOWN, buff=0.1)
        self.say("cr_setup")
        self.play(FadeIn(head), Create(ax), run_time=0.6)
        upto(self, "cr_setup", "Mu puts")
        self.play(FadeIn(mu), FadeIn(lab[:2]), run_time=0.7)
        upto(self, "cr_setup", "Nu puts")
        self.play(FadeIn(nu), FadeIn(lab[2:]), FadeIn(halves), run_time=0.7)
        self.sync()

        pl = VGroup(link(P, CA[0], CB[0]), link(P, CA[1], CB[1]))
        sq = VGroup(*[outlined(T("√2", size=20, color=PLAN)).move_to(a.get_center() + 0.25 * (LEFT if i == 0 else RIGHT))
                      for i, a in enumerate(pl)])
        w = para(["every plan costs 2:", "W₂² = 2,  W₂ ≈ 1.41"], size=26, color=COST).move_to([3.0, 0.6, 0])
        self.say("cr_w2")
        self.play(LaggedStart(*[GrowArrow(a) for a in pl], lag_ratio=0.3), FadeIn(sq), run_time=1.0)
        upto(self, "cr_w2", "so every plan")
        self.play(FadeIn(w), run_time=0.7)
        self.sync()

        ang = ValueTracker(25.0)
        nl = NumberLine1(SNL["x0"], SNL["x1"], SNL["left"], SNL["right"], y=SNL["y"], ticks=[-1, 0, 1])

        def line_grp():
            d = ang.get_value()
            f1, d1 = feet(P, CA, d, SRC)
            f2, d2 = feet(P, CB, d, TGT)
            return VGroup(dir_line(P, d), d1, d2, f1, f2)

        def slices():
            u = unit(ang.get_value())
            a, b = CA @ u, CB @ u
            return VGroup(nl.dots(a, SRC, r=0.09), nl.dots(b, TGT, side=-1, r=0.09))

        def matching():
            u = unit(ang.get_value())
            a, b = CA @ u, CB @ u
            return nl.match(np.sort(a), np.sort(b))

        lg, sg = always_redraw(line_grp), always_redraw(slices)
        tags = VGroup(T("orange: −cos φ, + cos φ", size=22, color=SRC), T("blue: −sin φ, + sin φ", size=22, color=TGT))
        tags.arrange(DOWN, buff=0.15, aligned_edge=LEFT).next_to(nl.line, DOWN, buff=0.6).align_to(nl.line, LEFT)
        self.say("cr_slice")
        self.play(FadeOut(pl), FadeOut(sq), FadeOut(w), FadeOut(halves), run_time=0.5)
        self.play(FadeIn(lg), run_time=0.7)
        self.play(FadeIn(nl.axis), FadeIn(sg), run_time=0.7)
        upto(self, "cr_slice", "The orange points")
        self.play(FadeIn(tags[0]), run_time=0.5)
        upto(self, "cr_slice", "The blue points")
        self.play(FadeIn(tags[1]), run_time=0.5)
        self.sync()

        mg = always_redraw(matching)
        gap = M(r"\text{gap} = \big|\, |\cos\varphi| - |\sin\varphi| \,\big|", size=32).move_to([2.0, 0.3, 0])
        self.say("cr_sort")
        self.play(FadeIn(mg), run_time=0.8)
        upto(self, "cr_sort", "Each pair")
        self.play(FadeOut(tags), FadeIn(gap), run_time=0.6)
        self.sync()

        f = VGroup(M(r"(|\cos\varphi| - |\sin\varphi|)^2", size=32),
                   M(r"= \cos^2\varphi + \sin^2\varphi - 2|\cos\varphi||\sin\varphi|", size=30),
                   M(r"= 1 - |\sin 2\varphi|", size=34, color=SLICED))
        f.arrange(DOWN, buff=0.18, aligned_edge=LEFT).move_to([2.6, 0.0, 0])
        self.say("cr_cost")
        self.play(FadeOut(gap), FadeIn(f[0]), run_time=0.6)
        upto(self, "cr_cost", "Expand the square")
        self.play(FadeIn(f[1]), run_time=0.7)
        upto(self, "cr_cost", "So the slice cost")
        self.play(FadeIn(f[2]), run_time=0.7)
        self.sync()

        def ro():
            d = ang.get_value()
            return T(f"φ = {int(round(d))}°:  slice cost {num(cross_cost(d))}", size=26, color=SLICED).move_to([2.6, -0.4, 0])

        r = always_redraw(ro)
        self.say("cr_angle")
        self.play(f.animate.scale(0.8).move_to([2.6, 0.75, 0]), run_time=0.5)
        self.play(FadeIn(r), run_time=0.4)
        upto(self, "cr_angle", "Along the axes")
        self.play(ang.animate.set_value(0), run_time=1.2)
        upto(self, "cr_angle", "At 45 degrees")
        self.play(ang.animate.set_value(45), run_time=1.2)
        self.sync()

        pax = profile_axes(PPC, yticks=[0, 1])
        curve = profile_curve(PPC, CR_PHI, CR_COST)
        mark = always_redraw(lambda: Dot(PPC.p(ang.get_value() % 360, cross_cost(ang.get_value())), radius=0.08,
                                         color=ACC))
        zeros = VGroup(*[Dot(PPC.p(z, 0), radius=0.07, color=ACC) for z in (45, 135, 225, 315)])
        direct = np.array([slice_costs_sorted(CA @ unit(p), CB @ unit(p)) for p in CR_PHI])
        at = lambda a: float(np.interp(a, CR_PHI, CR_COST))
        claim(self, "cr_profile: the drawn profile is the sorted slice cost of the drawn cross, 1 on the axes, "
              "0 at 45, 135, 225, 315 degrees", (round(float(np.abs(direct - CR_COST).max()), 6),
              [round(at(a), 3) for a in (0, 45, 90, 135, 180, 225, 270, 315)]),
              np.allclose(direct, CR_COST, atol=1e-6) and all(abs(at(a) - 1) < 1e-3 for a in (0, 90, 180, 270))
              and all(at(a) < 1e-3 for a in (45, 135, 225, 315)))
        claim(self, "cr_average: the average of the drawn profile is 1 - 2/pi = 0.36 (W2 squared is 2)",
              round(float(CR_COST[CR_PHI < 360].mean()), 4), abs(CR_COST[CR_PHI < 360].mean() - (1 - 2 / np.pi)) < 2e-3
              and abs(D["cross_sw2sq"] - (1 - 2 / np.pi)) < 1e-4 and D["cross_w2sq"] == 2)
        self.say("cr_profile")
        self.play(FadeIn(pax), run_time=0.5)
        self.add(mark)
        ang.set_value(0)
        self.play(Create(curve), ang.animate.set_value(360), run_time=4.0, rate_func=linear)
        upto(self, "cr_profile", "touches zero")
        self.play(FadeIn(zeros), run_time=0.5)
        self.sync()

        mark.clear_updaters()
        hump = PPC.curve(CR_PHI[::4], np.abs(np.sin(2 * np.radians(CR_PHI[::4]))), color=MUTED, sw=2)
        hump.set_stroke(opacity=0.7)
        xs = np.linspace(0, 90, 60)
        area = Polygon(PPC.p(0, 0), *[PPC.p(x, abs(np.sin(2 * np.radians(x)))) for x in xs], PPC.p(90, 0),
                       stroke_width=0, fill_color=ACC, fill_opacity=0.35)
        ht = para(["|sin 2φ|: one hump per 90°,", "same average as the sine over 0–180°:",
                   "area 2 (calculus), width π  →  2/π ≈ 0.64"], size=22, color=ACC)
        ht.move_to([2.6, 0.2, 0])
        lvl = DashedLine(PPC.p(0, D["cross_sw2sq"]), PPC.p(360, D["cross_sw2sq"]), color=SLICED, stroke_width=3)
        lvt = outlined(T(f"SW₂² ≈ {num(D['cross_sw2sq'])}", size=22, color=SLICED))
        lvt.next_to(PPC.p(225, D["cross_sw2sq"]), UP, buff=0.08)     # in a valley of the profile, clear of it
        lv2 = T(f"SW₂² = 1 − 0.64 ≈ {num(D['cross_sw2sq'])}", size=22, color=SLICED)
        lv2.next_to(ht, DOWN, buff=0.15, aligned_edge=LEFT)
        bars = value_bars([("W₂² = 2", D["cross_w2sq"], COST), (f"SW₂² = {num(D['cross_sw2sq'])}", D["cross_sw2sq"], SLICED)],
                          x0=4.2, y0=-2.9, scale=0.9, width=0.6, gap=0.9)
        self.say("cr_average")
        self.play(FadeOut(VGroup(f, r, lg, sg, mg, nl.axis, zeros)), run_time=0.6)
        self.play(Create(hump), run_time=0.8)
        self.play(FadeIn(area), FadeIn(ht[0]), run_time=0.7)
        upto(self, "cr_average", "and each hump")
        self.play(FadeIn(ht[1]), run_time=0.5)
        upto(self, "cr_average", "In radians")
        self.play(FadeIn(ht[2]), run_time=0.5)
        upto(self, "cr_average", "So SW 2 squared")
        self.play(Create(lvl), FadeIn(lvt), FadeIn(lv2), run_time=0.8)
        upto(self, "cr_average", "Compare with")
        self.play(*[GrowFromEdge(b[0], DOWN) for b in bars], *[FadeIn(b[1]) for b in bars], run_time=0.8)
        self.sync()

        own = []
        for deg in (10, 100):
            u = unit(deg)
            pa, pb = CA @ u, CB @ u
            j = int(np.argsort(np.argsort(pa))[0])        # rank of the orange point (-1, 0)
            partner = CB[np.argsort(pb)[j]]
            own.append((deg, partner))
        claim(self, "cr_own: sorting at 10 and 100 degrees sends (-1, 0) to (0, -1), then to (0, 1)",
              [tuple(int(v) for v in pr) for _, pr in own], np.allclose(own[0][1], [0, -1]) and np.allclose(own[1][1], [0, 1]))
        ln10 = dir_line(P, 10)
        a10 = link(P, CA[0], own[0][1], color=PLAN, sw=5)
        t10 = T("at 10°: (−1, 0) → (0, −1)", size=24, color=PLAN).move_to([2.4, 1.4, 0])
        ln100 = dir_line(P, 100)
        a100 = link(P, CA[0], own[1][1], color=PLAN, sw=5)
        t100 = T("at 100°: (−1, 0) → (0, 1)", size=24, color=PLAN).move_to([2.4, 0.8, 0])
        ot = T("an average over different matchings, not the cost of one plan", size=24, color=ACC).move_to([2.0, 0.1, 0])
        self.say("cr_own")
        self.play(FadeOut(VGroup(hump, area, ht, lv2)), run_time=0.5)
        self.play(Create(ln10), GrowArrow(a10), FadeIn(t10), run_time=0.9)
        upto(self, "cr_own", "At 100 degrees")
        self.play(ReplacementTransform(ln10, ln100), ReplacementTransform(a10, a100), FadeIn(t100), run_time=0.9)
        upto(self, "cr_own", "So SW is")
        self.play(FadeIn(ot), run_time=0.6)
        self.end()


# ================================================================== S10
class S10_Sphere(RScene):
    def construct(self):
        head = self.section("4.3", "Why directions of length 1")
        P = Plane(-0.5, 4.0, -0.5, 3.0, -6.6, -1.6, -2.4, 1.5)
        o = P.p(0, 0)
        arrs = VGroup(*[arrow_vec(o, P.p(*(r * 0.95 * unit(35))), color=DIR, sw=5 - r) for r in (3, 2, 1)])
        labs = VGroup(*[T(s, size=22, color=DIR).next_to(arrs[2 - i].get_end(), UL, buff=0.05)
                        for i, s in enumerate(["θ", "2θ", "3θ"])])
        nl = NumberLine1(-1, 9, 0.2, 6.6, y=0.9, ticks=range(0, 10))
        base = np.array(D["s3_proj"])
        rows = VGroup()
        for i, r in enumerate((1, 2, 3)):
            y = 0.9 - 1.1 * i
            nl_r = NumberLine1(-1, 9, 0.2, 6.6, y=y, ticks=range(0, 10), label_ticks=False)
            rows.add(VGroup(nl_r.axis, nl_r.bars(r * base, [1 / 3] * 3, SRC, scale=1.6),
                            T(f"along {['θ', '2θ', '3θ'][i]}", size=22, color=DIR).next_to(nl_r.line, LEFT, buff=0.2)))
        ct = T("stretched by r: costs × r to the power p", size=26, color=ACC).move_to([3.4, -2.8, 0])
        self.say("sp_why")
        self.play(FadeIn(head), run_time=0.5)
        self.play(LaggedStart(*[GrowArrow(a) for a in arrs[::-1]], lag_ratio=0.3), FadeIn(labs), run_time=1.2)
        upto(self, "sp_why", "Projecting onto it")
        for rw in rows:
            self.play(FadeIn(rw), run_time=0.6)
        upto(self, "sp_why", "and multiplies")
        self.play(FadeIn(ct), run_time=0.6)
        self.sync()

        ray_pts = [1, 2, 3, 4]
        BP = Plane(0, 5, 0, 16, 0.6, 6.0, -3.0, 1.8)
        bars = VGroup()
        for r in ray_pts:
            b = Rectangle(width=0.6, height=BP.sy(r ** 2), fill_color=BAD, fill_opacity=0.8, stroke_width=0)
            b.move_to(BP.p(r, 0), aligned_edge=DOWN)
            bars.add(VGroup(b, T(f"r = {r}: × {r * r}", size=20, color=BAD).next_to(b, UP, buff=0.08)))
        inf = T("∞", size=60, color=BAD).move_to(BP.p(4.9, 13))
        circ = Circle(radius=1.1, color=DIR, stroke_width=3).move_to([-3.8, -0.3, 0])
        th1 = arrow_vec(circ.get_center(), circ.get_center() + 1.1 * np.array([*unit(35), 0]), color=DIR, sw=4)
        thl = T("θ", size=22, color=DIR).next_to(th1.get_end(), UR, buff=0.05)
        one = para(["one vector per direction:", "the circle of radius 1"], size=24, color=DIR).move_to([-3.8, -2.3, 0])
        nov = T("whole space: infinite volume, no uniform choice", size=22, color=MUTED).move_to([3.3, 2.6, 0])
        self.say("sp_diverge")
        self.play(FadeOut(rows), FadeOut(ct), run_time=0.5)
        for b in bars:
            self.play(GrowFromEdge(b[0], DOWN), FadeIn(b[1]), run_time=0.45)
        self.play(FadeIn(inf, scale=0.6), run_time=0.5)
        upto(self, "sp_diverge", "And the whole space")
        self.play(FadeIn(nov), run_time=0.5)
        upto(self, "sp_diverge", "Keeping one vector")
        self.play(FadeOut(arrs), FadeOut(labs), run_time=0.4)
        self.play(Create(circ), GrowArrow(th1), FadeIn(thl), FadeIn(one), run_time=0.9)
        self.sync()

        # four computations
        h2 = self.section("4.4", "Four first computations")
        c1 = T("1 · Dimension 1", size=30, color=ACC, weight=BOLD).move_to([-3.6, 2.3, 0])
        nl1 = NumberLine1(-3.5, 3.5, -6.4, -0.8, y=0.8, ticks=range(-3, 4), label_buff=0.5)
        a, b = [0.0, 1.0, 2.5], [0.5, 2.0, 3.0]
        g1 = VGroup(nl1.axis, nl1.dots(a, SRC), nl1.dots(b, TGT, side=-1),
                    T("direction +1", size=22, color=DIR).next_to(nl1.line, UP, buff=0.65))
        nl1b = NumberLine1(-3.5, 3.5, -6.4, -0.8, y=-1.4, ticks=range(-3, 4), label_buff=0.5)
        g2 = VGroup(nl1b.axis, nl1b.dots([-v for v in a], SRC), nl1b.dots([-v for v in b], TGT, side=-1),
                    T("direction −1: a mirror image, same cost", size=22, color=DIR).next_to(nl1b.line, UP, buff=0.65))
        res1 = T("on the line: SW = W", size=28, color=SLICED).move_to([-3.6, -2.9, 0])
        self.say("sp_dim1")
        self.clear_all()
        self.play(FadeIn(h2), FadeIn(c1), run_time=0.5)
        self.play(FadeIn(g1), run_time=0.6)
        upto(self, "sp_dim1", "and the slice along")
        self.play(FadeIn(g2), run_time=0.6)
        upto(self, "sp_dim1", "So on the line")
        self.play(FadeIn(res1), run_time=0.5)
        self.sync()

        c2 = T("2 · Two single points", size=30, color=ACC, weight=BOLD).move_to([3.4, 2.3, 0])
        Q = Plane(-1.0, 3.0, -1.5, 2.5, 0.8, 5.2, -2.6, 1.8)
        x, y = np.array([2.2, 1.6]), np.array([0.2, 0.4])
        xd, yd = Dot(Q.p(*x), radius=0.1, color=SRC), Dot(Q.p(*y), radius=0.1, color=TGT)
        xl = T("x", size=24, color=SRC).next_to(xd, UR, buff=0.05)
        yl = T("y", size=24, color=TGT).next_to(yd, DL, buff=0.05)
        za = link(Q, y, x, color=WHITE_PT, sw=3)
        zl = T("z = x − y", size=22, color=WHITE_PT).next_to(za.get_center(), UL, buff=0.1)
        deg = -20
        lnq = dir_line(Q, deg)
        fq, dq = feet(Q, [x, y], deg, MUTED)
        fz = M(r"SW_2^2 = \text{average of } \langle \theta, z \rangle^2", size=30).move_to([3.0, -3.0, 0])
        self.say("sp_dirac")
        self.play(FadeIn(c2), FadeIn(xd), FadeIn(yd), FadeIn(xl), FadeIn(yl), run_time=0.7)
        upto(self, "sp_dirac", "Their slices")
        self.play(Create(lnq), Create(dq), FadeIn(fq), run_time=0.8)
        upto(self, "sp_dirac", "So SW 2 squared")
        self.play(GrowArrow(za), FadeIn(zl), FadeIn(fz), run_time=0.8)
        self.sync()

        # the average of cos^2 and 1/d
        R = Plane(-1.4, 1.4, -1.4, 1.4, -6.4, -3.6, -1.2, 1.6)
        circ2 = Circle(radius=R.sx(1), color=DIR, stroke_width=2).move_to(R.p(0, 0))
        zz = arrow_vec(R.p(0, 0), R.p(1, 0), color=WHITE_PT, sw=4)
        zt = T("z = (1, 0)", size=22, color=WHITE_PT).next_to(circ2, DOWN, buff=0.15)
        CP2 = profile_plane(-2.8, 1.4, -1.0, 1.0, ymax=1.0)
        cax = profile_axes(CP2, yticks=[0, 0.5, 1], ylabel="cos² φ", size=20)
        cc = CP2.curve(np.linspace(0, 360, 181), np.cos(np.radians(np.linspace(0, 360, 181))) ** 2, color=SLICED, sw=3)
        half = DashedLine(CP2.p(0, 0.5), CP2.p(360, 0.5), color=ACC, stroke_width=2)
        ht = outlined(T("average ½", size=22, color=ACC)).next_to(CP2.p(360, 0.5), RIGHT, buff=0.1)
        dd = para(["d dimensions: θ₁² + … + θ_d² = 1,", "symmetric roles  →  each θ_k² averages 1/d"], size=24)
        dd.move_to([0, -3.0, 0])
        self.say("sp_avg")
        self.clear_all(keep=(h2,))
        self.play(Create(circ2), GrowArrow(zz), FadeIn(zt), run_time=0.7)
        self.play(FadeIn(cax), Create(cc), run_time=1.0)
        upto(self, "sp_avg", "the average of cos squared")
        self.play(Create(half), FadeIn(ht), run_time=0.6)
        upto(self, "sp_avg", "In d dimensions")
        self.play(FadeIn(dd), run_time=0.7)
        self.sync()

        key = boxed(M(r"\text{average of } \langle \theta, z \rangle^2 = \frac{|z|^2}{d}", size=40, color=ACC), color=ACC)
        key.move_to([3.9, 1.0, 0])
        self.say("sp_avg_rot")
        self.play(Rotate(zz, angle=PI / 3, about_point=R.p(0, 0)), FadeOut(zt), run_time=1.0)
        self.play(zz.animate.scale(1.4, about_point=R.p(0, 0)), run_time=0.6)
        upto(self, "sp_avg_rot", "for every vector z")
        self.play(FadeIn(key), run_time=0.8)
        self.sync()

        res = VGroup(M(r"SW_2(\text{single points } x, y) = \frac{|x - y|}{\sqrt d}", size=36, color=SLICED),
                     M(r"W_2 = |x - y|", size=36, color=COST)).arrange(DOWN, buff=0.3)
        res.move_to([0, 0.2, 0])
        self.say("sp_result")
        self.clear_all(keep=(h2, key))
        self.play(key.animate.scale(0.7).to_corner(UR, buff=0.5), run_time=0.5)
        self.play(FadeIn(res[0]), run_time=0.7)
        upto(self, "sp_result", "while W 2")
        self.play(FadeIn(res[1]), run_time=0.6)
        self.sync()

        c3 = T("3 · A translation", size=30, color=ACC, weight=BOLD).move_to([-3.4, 2.3, 0])
        Q2 = Plane(-1.0, 4.5, -1.0, 3.5, -6.6, -1.2, -2.8, 1.6)
        X0 = np.array(D["s3_X"])
        z = np.array([1.6, -0.6])
        p0 = dots(Q2, X0, SRC)
        p1 = dots(Q2, X0 + z, TGT)
        zs = VGroup(*[link(Q2, q, q + z, color=PLAN, sw=3) for q in X0])
        st = para(["each slice moves by ⟨θ, z⟩;", "a shift keeps the order, so the sorted", "matching moves every point by ⟨θ, z⟩"],
                  size=24).move_to([3.2, 0.3, 0])
        sr = M(r"SW_2 = \frac{|z|}{\sqrt d}", size=40, color=SLICED).move_to([3.2, -1.8, 0])
        self.say("sp_shift")
        self.play(FadeOut(res), FadeIn(c3), FadeIn(p0), run_time=0.6)
        self.play(LaggedStart(*[GrowArrow(a) for a in zs], lag_ratio=0.2), FadeIn(p1), run_time=1.0)
        upto(self, "sp_shift", "Each slice")
        self.play(FadeIn(st[0]), run_time=0.5)
        upto(self, "sp_shift", "On the line")
        self.play(FadeIn(st[1:]), run_time=0.6)
        upto(self, "sp_shift", "So SW 2")
        self.play(FadeIn(sr), run_time=0.6)
        self.sync()

        c4 = T("4 · High dimension", size=30, color=ACC, weight=BOLD).move_to([-3.4, 2.3, 0])
        nums = para([f"d = 100, shift of length 1:", f"W₂ = 1,   SW₂ = {num(D['shift_sw2'][3])}"], size=28)
        nums.move_to([-3.4, 1.2, 0])
        pz = load_npz("perp.npz")
        bins = pz["bins"]
        hists = VGroup()
        for i, (key_, dname, frac) in enumerate((("h2", "d = 2", D["perp_below02_d2"]),
                                                 ("h100", "d = 100", D["perp_below02_d100"]))):
            HP = Plane(0, 1, 0, 8, -6.2 + i * 6.4, -1.4 + i * 6.4, -3.0, -0.4)
            g = VGroup()
            for k in range(len(bins) - 1):
                h = float(pz[key_][k])
                col = ACC if bins[k + 1] <= 0.2 + 1e-9 else DIR
                r = Rectangle(width=HP.sx(bins[k + 1] - bins[k]) * 0.92, height=max(HP.sy(min(h, 8)), 0.01),
                              stroke_width=0, fill_color=col, fill_opacity=0.85)
                r.move_to(HP.p((bins[k] + bins[k + 1]) / 2, 0), aligned_edge=DOWN)
                g.add(r)
            share = float(np.sum(pz[key_][:len(bins) - 1] * np.diff(bins) * (bins[1:] <= 0.2 + 1e-9)))
            claim(self, f"sp_numbers: in {dname}, the yellow bars hold the share of directions shown",
                  round(share, 3), abs(share - frac) < 0.02)
            axh = plot_axes(HP, xticks=[0, 0.2, 1], size=20)
            tl = T(f"{dname}: {int(round(100 * frac))} % between −0.2 and 0.2", size=22, color=ACC)
            tl.next_to(HP.p(0.5, 8), UP, buff=0.12)
            hists.add(VGroup(g, axh, tl))
        xl = T("|coordinate of a random direction along the shift|", size=20, color=MUTED).move_to([0, -3.6, 0])
        self.say("sp_numbers")
        self.clear_all(keep=(h2, key))
        self.play(FadeIn(c4), FadeIn(nums), run_time=0.7)
        upto(self, "sp_numbers", "The reason")
        self.play(FadeIn(hists[0]), FadeIn(xl), run_time=0.8)
        upto(self, "sp_numbers", "In dimension 100, 95")
        self.play(FadeIn(hists[1]), run_time=0.8)
        self.sync()

        recap(self, "sw_recap", ["SW_p: the p-th root of the average slice cost over uniform directions.",
                                  "Directions have length 1: longer vectors only rescale.",
                                  "The cross: SW₂² = 1 − 2/π ≈ 0.36, against W₂² = 2.",
                                  "A translation by z: SW₂ = |z| / √d."])
        self.end()


# ================================================================== S11
class S11_Metric(RScene):
    def construct(self):
        head = chapter_card(self, 5, "SW is a distance", "me_title", header=("5.1", "Four rules"))
        w1 = T("a distance says when two things are close", size=30).move_to([0, 1.2, 0])
        w2 = T("if SW could be 0 between different distributions,", size=28, color=BAD).move_to([0, 0.0, 0])
        w3 = T("a generative model could reach zero loss without reproducing the data", size=28, color=BAD)
        w3.next_to(w2, DOWN, buff=0.25)
        self.say("me_why")
        self.play(FadeIn(w1), run_time=0.6)
        upto(self, "me_why", "If SW could")
        self.play(FadeIn(w2), run_time=0.6)
        self.play(FadeIn(w3), run_time=0.6)
        self.sync()

        rules = ["never negative", "symmetric: SW(μ, ν) = SW(ν, μ)",
                 "triangle inequality: SW(μ, ν) ≤ SW(μ, ξ) + SW(ξ, ν)", "zero only between equal distributions"]
        cards = VGroup(*[boxed(T(f"{i + 1}.  {r}", size=26), color=DIM) for i, r in enumerate(rules)])
        cards.arrange(DOWN, buff=0.25, aligned_edge=LEFT).move_to([-0.6, -0.1, 0])
        th = T("Theorem 1: SW_p obeys all four", size=26, color=ACC).to_edge(DOWN, buff=0.5)
        self.say("me_axioms")
        self.play(FadeOut(VGroup(w1, w2, w3)), run_time=0.5)
        phr = ["It is never", "It is symmetric", "It obeys the triangle", "And it is zero"]
        for c, ph in zip(cards, phr):
            upto(self, "me_axioms", ph)
            self.play(FadeIn(c, shift=0.1 * UP), run_time=0.5)
        upto(self, "me_axioms", "Theorem 1")
        self.play(FadeIn(th), run_time=0.5)
        self.sync()

        ticks = VGroup(*[T("✓", size=34, color=GOOD).next_to(cards[i], RIGHT, buff=0.3) for i in (0, 1)])
        self_ = T("and SW(μ, μ) = 0: equal slices", size=24, color=GOOD).next_to(ticks[1], RIGHT, buff=0.3)
        self.say("me_easy")
        self.play(FadeIn(ticks[0]), run_time=0.4)
        upto(self, "me_easy", "and each slice cost")
        self.play(FadeIn(ticks[1]), run_time=0.4)
        upto(self, "me_easy", "And a distribution")
        self.play(FadeIn(self_), run_time=0.5)
        self.sync()

        # triangle inequality
        h2 = self.section("5.2", "The triangle inequality")
        tri_pts = {"μ": ([-5.2, -1.6, 0], SRC), "ξ": ([-3.4, 1.4, 0], WHITE_PT), "ν": ([-1.6, -1.6, 0], TGT)}
        tri = VGroup()
        for nm, (p, c) in tri_pts.items():
            tri.add(VGroup(Dot(p, radius=0.12, color=c), T(nm, size=30, color=c).next_to(p, DOWN if nm != "ξ" else UP,
                                                                                    buff=0.15)))
        edges = VGroup(Line(tri_pts["μ"][0], tri_pts["ν"][0], color=MUTED), Line(tri_pts["μ"][0], tri_pts["ξ"][0], color=MUTED),
                       Line(tri_pts["ξ"][0], tri_pts["ν"][0], color=MUTED))
        st1 = T("step 1, in each direction θ:", size=26, color=ACC).move_to([2.9, 2.2, 0])
        f1 = M(r"W_p(\mu^\theta, \nu^\theta) \le W_p(\mu^\theta, \xi^\theta) + W_p(\xi^\theta, \nu^\theta)", size=32)
        f1.next_to(st1, DOWN, buff=0.3)
        sd = T("W_p between two slices = the slice distance", size=24, color=MUTED).next_to(f1, DOWN, buff=0.3)
        self.say("me_tri")
        self.clear_all()
        self.play(FadeIn(h2), Create(edges), FadeIn(tri), run_time=0.8)
        upto(self, "me_tri", "Step 1")
        self.play(FadeIn(st1), run_time=0.5)
        upto(self, "me_tri", "and W p, the p-th")
        self.play(FadeIn(f1), run_time=0.8)
        upto(self, "me_tri", "Call W p")
        self.play(FadeIn(sd), run_time=0.5)
        self.sync()

        st2 = T("step 2, over directions:", size=26, color=ACC).move_to([2.9, 0.15, 0])
        f2 = M(r"SW_p = \Big(\text{average of } (\text{slice distance})^p\Big)^{1/p}", size=30).next_to(st2, DOWN, buff=0.2)
        f3 = para(["= average size of the slice distance", "(p = 2: root mean square)"], size=22, color=MUTED)
        f3.next_to(f2, DOWN, buff=0.15)
        f4 = T("Minkowski: size of a sum ≤ sum of the sizes", size=26, color=SLICED).next_to(f3, DOWN, buff=0.25)
        f5 = M(r"SW_p(\mu, \nu) \le SW_p(\mu, \xi) + SW_p(\xi, \nu)", size=34, color=ACC).next_to(f4, DOWN, buff=0.3)
        self.say("me_mink")
        self.play(FadeIn(st2), FadeIn(f2), run_time=0.8)
        upto(self, "me_mink", "For p equal to 2")
        self.play(FadeIn(f3), run_time=0.6)
        upto(self, "me_mink", "And Minkowski")
        self.play(FadeIn(f4), run_time=0.6)
        upto(self, "me_mink", "Together")
        self.play(FadeIn(f5), run_time=0.6)
        self.sync()

        # why, for p = 2: arrows
        o = np.array([-5.6, -2.4, 0])
        fv, gv = np.array([2.6, 0.9, 0]), np.array([0.7, 2.4, 0])
        af = Arrow(o, o + fv, buff=0, color=SRC, stroke_width=6)
        ag = Arrow(o + fv, o + fv + gv, buff=0, color=TGT, stroke_width=6)
        afg = Arrow(o, o + fv + gv, buff=0, color=SLICED, stroke_width=6)
        lf = T("f", size=28, color=SRC).next_to(af.get_center(), DOWN, buff=0.15)
        lg_ = T("g", size=28, color=TGT).next_to(ag.get_center(), RIGHT, buff=0.15)
        lfg = T("f + g", size=28, color=SLICED).next_to(afg.get_center(), LEFT, buff=0.2)
        ex = para(["values of a function at many directions", "= coordinates of one long arrow;",
                   "root mean square = its length (up to a factor)"], size=24).move_to([2.6, 1.6, 0])
        L = [np.linalg.norm(fv), np.linalg.norm(gv), np.linalg.norm(fv + gv)]
        bars = value_bars([("|f|", L[0], SRC), ("|g|", L[1], TGT), ("|f + g|", L[2], SLICED)], x0=1.2, y0=-3.0, scale=0.45)
        tr = T("|f + g| ≤ |f| + |g|: the triangle inequality for arrows", size=24, color=ACC).move_to([2.6, 0.35, 0])
        ill = T("(an illustration)", size=20, color=MUTED).next_to(bars, RIGHT, buff=0.4)
        self.say("me_why2")
        self.clear_all(keep=(h2,))
        self.play(FadeIn(ex), run_time=0.8)
        upto(self, "me_why2", "The values of a sum")
        self.play(GrowArrow(af), FadeIn(lf), run_time=0.5)
        self.play(GrowArrow(ag), FadeIn(lg_), run_time=0.5)
        self.play(GrowArrow(afg), FadeIn(lfg), run_time=0.6)
        upto(self, "me_why2", "And the length")
        self.play(*[GrowFromEdge(b[0], DOWN) for b in bars], *[FadeIn(b[1]) for b in bars], FadeIn(ill), run_time=0.8)
        self.play(FadeIn(tr), run_time=0.5)
        self.sync()

        Q = Plane(-1.6, 1.6, -0.6, 1.6, -6.4, -1.6, -2.0, 1.3)
        pts = [(np.array([1.0, 0.0]), SRC, "(1, 0)"), (np.array([0.0, 1.0]), WHITE_PT, "(0, 1)"),
               (np.array([-1.0, 0.0]), TGT, "(−1, 0)")]
        dd = VGroup(*[VGroup(Dot(Q.p(*p), radius=0.11, color=c), T(t, size=22, color=c).next_to(Q.p(*p), DOWN if p[1] == 0 else UP,
                                                                                                buff=0.15))
                      for p, c, t in pts])
        direct = Line(Q.p(1, 0), Q.p(-1, 0), color=SLICED, stroke_width=4)
        leg1 = Line(Q.p(1, 0), Q.p(0, 1), color=ACC, stroke_width=4)
        leg2 = Line(Q.p(0, 1), Q.p(-1, 0), color=ACC, stroke_width=4)
        rr = M(r"SW_2 = \frac{\text{distance}}{\sqrt 2}", size=32).move_to([2.6, 2.0, 0])
        def sw2_points(x, y, n=3600):                       # SW2 between two single points, over drawn directions
            ph = np.linspace(0, 2 * np.pi, n, endpoint=False)
            return float(np.sqrt(np.mean(((y - x) @ np.array([np.cos(ph), np.sin(ph)])) ** 2)))
        x1, x0, x2 = (p_[0] for p_ in pts)
        sw_direct, sw_legs = sw2_points(x1, x2), (sw2_points(x1, x0), sw2_points(x0, x2))
        claim(self, "me_tri_ex: for the drawn points, SW2 direct = 1.41, through (0, 1) = 1 + 1",
              (round(sw_direct, 3), [round(v, 3) for v in sw_legs]),
              abs(sw_direct - D["tri_left"]) < 1e-3 and np.allclose(sw_legs, D["tri_right"], atol=1e-3)
              and sw_direct <= sum(sw_legs))
        r1 = T(f"direct: 2 / √2 = {num(D['tri_left'])}", size=26, color=SLICED).move_to([2.6, 0.8, 0])
        r2 = T(f"through (0, 1): √2/√2 + √2/√2 = {num(D['tri_right'][0])} + {num(D['tri_right'][1])} = 2", size=26,
               color=ACC).move_to([2.6, 0.0, 0])
        r3 = T(f"{num(D['tri_left'])} ≤ 2", size=32, color=ACC, weight=BOLD).move_to([2.6, -1.0, 0])
        self.say("me_tri_ex")
        self.clear_all(keep=(h2,))
        self.play(FadeIn(dd), run_time=0.7)
        upto(self, "me_tri_ex", "Recall from chapter 4")
        self.play(FadeIn(rr), run_time=0.6)
        upto(self, "me_tri_ex", "From (1, 0)")
        self.play(Create(direct), FadeIn(r1), run_time=0.8)
        upto(self, "me_tri_ex", "Through (0, 1)")
        self.play(Create(leg1), Create(leg2), FadeIn(r2), run_time=0.8)
        upto(self, "me_tri_ex", "Indeed")
        self.play(FadeIn(r3), run_time=0.5)
        self.sync()

        note = boxed(para(["For readers of the notes:", "in the written proof, line 2 has '='.",
                           "It should be '≤': step 1 only gives an upper bound.", "The conclusion is unchanged."],
                          size=26), color=DIM)
        note[1][0].set_color(ACC)
        note.move_to([0, -0.2, 0])
        self.say("me_note")
        self.clear_all(keep=(h2,))
        self.play(FadeIn(note), run_time=0.7)
        self.end()


# ================================================================== S12
class S12_Separation(RScene):
    def construct(self):
        head = self.section("5.3", "Zero means equal")
        q = T("If SW_p(μ, ν) = 0, must μ equal ν?", size=40, color=ACC).move_to([0, 0.5, 0])
        self.say("se_goal")
        self.play(FadeIn(head), FadeIn(q, shift=0.1 * UP), run_time=0.8)
        self.sync()

        PP = profile_plane(-5.8, 3.4, -2.6, 0.2, ymax=1.0)
        pax = profile_axes(PP, yticks=[0, 1])
        xs = np.linspace(0, 360, 361)
        bump = 0.8 * np.exp(-0.5 * ((xs - 150) / 12) ** 2)
        cb = PP.curve(xs, bump, color=BAD, sw=4)
        cz = PP.curve(xs, 0 * xs, color=SLICED, sw=5)
        bt = para(["positive at one direction  →", "positive for nearby directions  →", "average > 0"], size=22, color=BAD)
        bt.move_to([5.3, -0.6, 0])
        zt = T("so the slice cost is zero for every direction", size=26, color=SLICED).move_to([0, 1.6, 0])
        self.say("se_ae")
        self.play(q.animate.scale(0.7).move_to([0, 2.5, 0]), FadeIn(pax), run_time=0.7)
        upto(self, "se_ae", "If it were positive")
        self.play(Create(cb), FadeIn(bt), run_time=1.0)
        upto(self, "se_ae", "So it is zero")
        self.play(ReplacementTransform(cb, cz), FadeOut(bt), FadeIn(zt), run_time=0.9)
        self.sync()

        eq = M(r"\mu^\theta = \nu^\theta \quad \text{for every } \theta", size=40, color=SLICED).move_to([0, -0.3, 0])
        tool = T("tool: the Fourier transform", size=30, color=ACC).move_to([0, -1.8, 0])
        self.say("se_equal")
        self.clear_all(keep=(head, q))
        self.play(FadeIn(eq), run_time=0.7)
        upto(self, "se_equal", "We need a tool")
        self.play(FadeIn(tool), run_time=0.6)
        self.sync()

        W = Plane(-2.0, 2.0, -1.2, 1.2, -6.4, -0.6, -1.6, 1.4)
        ss = np.linspace(-2, 2, 200)
        wave = W.curve(ss, np.cos(2 * np.pi * 0.75 * ss), color=INK, sw=3)
        wl = M(r"\cos(2\pi\,\omega\, s),\ \ \sin(2\pi\,\omega\, s)", size=30).next_to(W.p(0, 1.2), UP, buff=0.15)
        ft = para(["average both over the distribution,", "for every frequency ω:", "the Fourier transform"], size=24)
        ft[2].set_color(ACC)
        ft.move_to([-3.5, -2.8, 0])
        sq = Square(side_length=3.2, color=DIM, stroke_width=2).move_to([3.4, 0.0, 0])
        fvec = np.array([0.8, 0.5])
        fdir = fvec / np.linalg.norm(fvec)
        stripes = VGroup()
        for k in range(-4, 5):
            c = sq.get_center() + 0.36 * k * np.array([fdir[0], fdir[1], 0])
            perp = np.array([-fdir[1], fdir[0], 0])
            # clip each stripe to the square by intersecting the line with its edges (parametric)
            ts = []
            for t in np.linspace(-3, 3, 601):
                p = c + t * perp
                if abs(p[0] - sq.get_center()[0]) <= 1.6 and abs(p[1] - sq.get_center()[1]) <= 1.6:
                    ts.append(t)
            if ts:
                stripes.add(Line(c + ts[0] * perp, c + ts[-1] * perp, color=SRC if k % 2 == 0 else MUTED,
                                 stroke_width=7 if k % 2 == 0 else 2, stroke_opacity=0.7))
        fa = arrow_vec(sq.get_center(), sq.get_center() + 1.2 * np.array([fdir[0], fdir[1], 0]), color=WHITE_PT, sw=5)
        fl = T("frequency vector", size=22, color=WHITE_PT).next_to(sq, UP, buff=0.15)
        fw = M(r"\text{value at } x = \cos\!\big(2\pi \langle \text{freq. vector}, x \rangle\big)", size=30)
        fw.next_to(sq, DOWN, buff=0.3)
        self.say("se_fourier")
        self.clear_all(keep=(head,))
        self.play(Create(wave), FadeIn(wl), run_time=1.0)
        upto(self, "se_fourier", "These two numbers")
        self.play(FadeIn(ft), run_time=0.7)
        upto(self, "se_fourier", "In the plane")
        self.play(Create(sq), FadeIn(stripes), run_time=0.8)
        self.play(GrowArrow(fa), FadeIn(fl), run_time=0.6)
        upto(self, "se_fourier", "its value at x")
        self.play(FadeIn(fw), run_time=0.6)
        ft2 = para(["average it, and the sine wave, over μ:", "the Fourier transform at that frequency vector"], size=22,
                   color=ACC).next_to(fw, DOWN, buff=0.25)
        upto(self, "se_fourier", "Averaging this wave")
        self.play(FadeIn(ft2), run_time=0.6)
        self.sync()

        fp = boxed(para(["A classical theorem:", "same Fourier transform at every frequency", "→ same distribution",
                         "(a fingerprint)"], size=28, align=ORIGIN), color=ACC)
        fp[1][0].set_color(ACC)
        self.say("se_inject")
        self.clear_all(keep=(head,))
        self.play(FadeIn(fp, shift=0.1 * UP), run_time=0.8)
        self.sync()

        # the key identity
        Pl = Plane(-1.0, 3.0, -1.0, 3.0, -6.6, -2.6, -2.2, 1.8)
        X = np.array(D["s3_X"])
        pts = dots(Pl, X, SRC, r=0.1)
        deg = TH_DEG = float(np.degrees(np.arctan2(*np.array(D["s3_theta"])[::-1])))
        u = unit(deg)
        ln = dir_line(Pl, deg)
        fs, ds = feet(Pl, X, deg, SRC)
        stripes2 = VGroup()
        for k in range(-3, 6):
            c = np.array([0.0, 0.0]) + 0.5 * k * u
            perp = np.array([-u[1], u[0]])
            seg = []
            for t in np.linspace(-6, 6, 1201):
                p = c + t * perp
                if Pl.x0 <= p[0] <= Pl.x1 and Pl.y0 <= p[1] <= Pl.y1:
                    seg.append(p)
            if seg:
                stripes2.add(Line(Pl.p(*seg[0]), Pl.p(*seg[-1]), color=ACC, stroke_width=5 if k % 2 == 0 else 1.5,
                                  stroke_opacity=0.45))
        chain = VGroup(M(r"\cos\!\big(2\pi\,\omega\,\langle \theta, x \rangle\big) = \cos\!\big(2\pi\,\langle \omega\theta, x \rangle\big)",
                         size=30),
                       T("= the flat wave with frequency vector ω·θ  (same for sine)", size=22, color=MUTED),
                       T("formula 1: average over the slice = average over μ", size=22, color=MUTED),
                       M(r"\widehat{\mu^\theta}(\omega) = \widehat{\mu}(\omega\theta)", size=40, color=ACC))
        fit(chain[0], 7.6)
        fit(chain[3], 7.6)
        chain.arrange(DOWN, buff=0.3).move_to([2.7, 0.0, 0])
        hat = T("(hat = Fourier transform)", size=20, color=MUTED).next_to(chain[3], DOWN, buff=0.15)
        self.say("se_slice_id")
        self.clear_all(keep=(head,))
        self.play(FadeIn(pts), Create(ln), run_time=0.7)
        self.play(FadeIn(stripes2), Create(ds), FadeIn(fs), run_time=0.9)
        upto(self, "se_slice_id", "Read at the coordinate")
        self.play(FadeIn(chain[0]), run_time=0.8)
        upto(self, "se_slice_id", "So it is the flat wave")
        self.play(FadeIn(chain[1]), run_time=0.5)
        upto(self, "se_slice_id", "By formula 1")
        self.play(FadeIn(chain[2]), run_time=0.5)
        upto(self, "se_slice_id", "So the Fourier transform")
        self.play(FadeIn(chain[3]), FadeIn(hat), run_time=0.7)
        self.sync()

        F = Plane(-2, 2, -2, 2, -2.0, 2.0, -2.9, 1.1)
        fax = VGroup(Arrow(F.p(-2, 0), F.p(2, 0), buff=0, color=DIM, stroke_width=2, tip_length=0.15),
                     Arrow(F.p(0, -2), F.p(0, 2), buff=0, color=DIM, stroke_width=2, tip_length=0.15),
                     T("ω₁", size=24, color=MUTED).next_to(F.p(2, 0), DOWN, buff=0.1),
                     T("ω₂", size=24, color=MUTED).next_to(F.p(0, 2), LEFT, buff=0.1))
        ftitle = T("the plane of frequency vectors", size=26, color=ACC).next_to(F.p(0, 2), UP, buff=0.25)
        lines = VGroup(*[Line(F.p(*(-1.9 * unit(a))), F.p(*(1.9 * unit(a))), color=ACC, stroke_width=3, stroke_opacity=0.8)
                         for a in np.arange(0, 180, 12)])
        lt = para(["slice along θ: the fingerprint", "on the line of θ"], size=24, color=ACC).move_to([4.6, 0.6, 0])
        self.say("se_fill")
        self.clear_all(keep=(head,))
        self.play(FadeIn(fax), FadeIn(ftitle), run_time=0.6)
        self.play(Create(lines[0]), FadeIn(lt), run_time=0.7)
        upto(self, "se_fill", "Every frequency vector")
        self.play(LaggedStart(*[Create(l) for l in lines[1:]], lag_ratio=0.15), run_time=2.2)
        self.sync()

        concl = VGroup(T("all slices agree  →  fingerprints agree everywhere  →  μ = ν", size=30),
                       T("SW_p is a distance", size=34, color=GOOD, weight=BOLD),
                       T("the Cramér–Wold theorem: a distribution is determined by all its projections on lines", size=24,
                         color=MUTED)).arrange(DOWN, buff=0.4).move_to([0, -0.2, 0])
        self.say("se_conclude")
        self.clear_all(keep=(head,))
        self.play(FadeIn(concl[0]), run_time=0.8)
        upto(self, "se_conclude", "SW p is a distance")
        self.play(FadeIn(concl[1]), run_time=0.6)
        upto(self, "se_conclude", "This is also known")
        self.play(FadeIn(concl[2]), run_time=0.6)
        self.end()


# ================================================================== S13
class S13_CramerWold(RScene):
    def construct(self):
        head = self.section("5.4", "A few directions are not enough")
        P = Plane(-0.5, 1.5, -0.5, 1.5, -6.4, -3.4, -0.6, 2.4)     # high enough to leave room for the profile
        A, B = np.array(D["diag_a"]), np.array(D["diag_b"])
        sq = Polygon(P.p(0, 0), P.p(1, 0), P.p(1, 1), P.p(0, 1), color=DIM, stroke_width=1.5)
        da, db = dots(P, A, SRC, r=0.12), dots(P, B, TGT, r=0.12)
        la = VGroup(T("(0, 0)", size=20, color=SRC).next_to(da[0], LEFT, buff=0.1),     # off the diagonal
                    T("(1, 1)", size=20, color=SRC).next_to(da[1], RIGHT, buff=0.1))
        lb = VGroup(T("(1, 0)", size=20, color=TGT).next_to(db[0], DR, buff=0.05),
                    T("(0, 1)", size=20, color=TGT).next_to(db[1], UL, buff=0.05))
        self.say("cw_trap")
        self.play(FadeIn(head), Create(sq), run_time=0.6)
        upto(self, "cw_trap", "Mu puts")
        self.play(FadeIn(da), FadeIn(la), run_time=0.6)
        upto(self, "cw_trap", "Nu puts")
        self.play(FadeIn(db), FadeIn(lb), run_time=0.6)
        self.sync()

        def slice_row(y, xa, xb, label, wa=(0.5, 0.5), wb=(0.5, 0.5)):
            nl = NumberLine1(-0.5, 2.0, -1.8, 3.4, y=y, ticks=[0, 1])
            return VGroup(nl.axis, nl.bars(xa, wa, SRC, scale=1.2), nl.bars(xb, wb, TGT, side=-1, scale=1.2),
                          T(label, size=22, color=DIR).next_to(nl.line, RIGHT, buff=0.25))

        r1 = slice_row(2.0, [0, 1], [1, 0], "first axis")
        r2 = slice_row(0.2, [0, 1], [0, 1], "second axis")
        ax_same = [np.allclose(np.sort(A @ unit(a_)), np.sort(B @ unit(a_))) for a_ in (0, 90)]
        claim(self, "cw_axes: along both axes the slices of the drawn mu and nu are the same",
              ax_same, all(ax_same) and np.allclose(np.sort(A @ unit(0)), [0, 1]) and np.allclose(np.sort(B @ unit(0)), [0, 1]))
        same = T("same", size=26, color=BAD, weight=BOLD).move_to([5.6, 1.1, 0])
        self.say("cw_axes")
        self.play(FadeIn(r1), run_time=0.7)
        upto(self, "cw_axes", "Along the second")
        self.play(FadeIn(r2), run_time=0.7)
        upto(self, "cw_axes", "Both axes")
        self.play(FadeIn(same), run_time=0.5)
        self.sync()

        s45a, s45b = D["diag_slice45_a"], D["diag_slice45_b"]
        claim(self, "cw_diag: along the diagonal, mu lands at 0 and 1.41, nu twice at 0.71",
              ((A @ unit(45)).round(3).tolist(), (B @ unit(45)).round(3).tolist()),
              np.allclose(np.sort(A @ unit(45)), s45a, atol=1e-5) and np.allclose(B @ unit(45), s45b, atol=1e-5))
        r3 = slice_row(-1.6, s45a, [s45b[0]], "diagonal", wb=(1.0,))
        nums = T(f"μ: 0 and {num(s45a[1])};  ν: both at {num(s45b[0])}", size=22, color=MUTED).next_to(r3, DOWN, buff=0.35)
        ldg = dir_line(P, 45)
        self.say("cw_diag")
        self.play(Create(ldg), FadeIn(r3), run_time=0.8)
        self.play(FadeIn(nums), run_time=0.5)
        self.sync()

        PP = profile_plane(-5.8, 2.6, -3.0, -1.0, ymax=0.5)
        pax = profile_axes(PP, yticks=[0, 0.5], ylabel="slice cost")
        cur = profile_curve(PP, DG_PHI, DG_COST)
        lvl = DashedLine(PP.p(0, D["diag_sw2sq"]), PP.p(360, D["diag_sw2sq"]), color=SLICED, stroke_width=3)
        lvt = outlined(T(f"SW₂² = ½ − 1/π ≈ {num(D['diag_sw2sq'])}", size=22, color=SLICED))
        lvt.next_to(PP.p(360, 0.5), UP, buff=0.1).align_to(PP.p(360, 0), RIGHT)
        bars = value_bars([("W₂² = 1", D["diag_w2sq"], COST), (f"SW₂² = {num(D['diag_sw2sq'])}", D["diag_sw2sq"], SLICED)],
                          x0=4.2, y0=-3.0, scale=1.6, width=0.6, gap=1.0)
        mn = M(r"\min(\cos^2\varphi,\ \sin^2\varphi)", size=30, color=SLICED).move_to([0.0, -0.3, 0])
        lands = T("along φ:  μ → 0 and cos φ + sin φ;   ν → cos φ and sin φ", size=22, color=MUTED)
        lands.move_to([2.4, 0.45, 0])
        direct = np.array([slice_costs_sorted(A @ unit(p), B @ unit(p)) for p in DG_PHI])
        mins = np.minimum(np.cos(np.radians(DG_PHI)) ** 2, np.sin(np.radians(DG_PHI)) ** 2)
        zero_at = DG_PHI[(DG_COST < 1e-9) & (DG_PHI < 360)]
        claim(self, "cw_profile: the drawn profile is the sorted slice cost of the drawn pair, min(cos^2, sin^2), "
              "zero only on the axes", (round(float(np.abs(direct - DG_COST).max()), 6), zero_at.round(1).tolist()),
              np.allclose(direct, DG_COST, atol=1e-6) and np.allclose(DG_COST, mins, atol=1e-6)
              and all(min(abs(z - a_) for a_ in (0, 90, 180, 270)) < 0.5 for z in zero_at))
        avg_dg = float(DG_COST[DG_PHI < 360].mean())
        claim(self, "cw_profile: its average is half the cross's, 1/2 - 1/pi = 0.18, and W2 squared is 1",
              round(avg_dg, 4), abs(avg_dg - (0.5 - 1 / np.pi)) < 2e-3 and abs(avg_dg - CR_COST[CR_PHI < 360].mean() / 2) < 2e-3
              and abs(D["diag_sw2sq"] - (0.5 - 1 / np.pi)) < 1e-4 and D["diag_w2sq"] == 1)
        hn = para(["the cross, turned by 45°, shrunk by √2:", "every squared length halved"], size=24, color=ACC)
        hn.move_to([2.4, 1.3, 0])
        self.say("cw_profile")
        self.play(FadeOut(VGroup(r1, r2, r3, same, nums)), run_time=0.5)
        self.play(FadeIn(hn), run_time=0.6)
        upto(self, "cw_profile", "Along the angle phi")
        self.play(FadeIn(lands), run_time=0.6)
        upto(self, "cw_profile", "so the slice cost")
        self.play(FadeIn(pax), FadeIn(mn), Create(cur), run_time=1.4)
        upto(self, "cw_profile", "SW 2 squared is half")
        self.play(Create(lvl), FadeIn(lvt), run_time=0.7)
        upto(self, "cw_profile", "while W 2 squared")
        self.play(*[GrowFromEdge(b[0], DOWN) for b in bars], *[FadeIn(b[1]) for b in bars], run_time=0.8)
        self.sync()

        blind = VGroup(*[Dot(PP.p(a, 0), radius=0.1, color=BAD) for a in (0, 90, 180, 270, 360)])
        bt = T("the two axes see nothing", size=24, color=BAD).move_to([2.6, 1.7, 0])
        pd = para(["any fixed finite set of directions:", "a similar pair can be built",
                   "→ only a pseudo-distance"], size=24, color=BAD).move_to([2.6, 0.6, 0])
        self.say("cw_lesson")
        self.play(FadeOut(mn), FadeOut(hn), FadeOut(lands), FadeIn(blind), FadeIn(bt), run_time=0.7)
        upto(self, "cw_lesson", "And for any fixed")
        self.play(FadeIn(pd), run_time=0.8)
        self.sync()

        rng = np.random.default_rng(4)
        rnd = rng.uniform(0, 360, 14)
        rd = VGroup(*[Dot(PP.p(a, min(np.cos(np.radians(a)) ** 2, np.sin(np.radians(a)) ** 2)), radius=0.08, color=DIR)
                      for a in rnd])
        rt = para(["fresh random directions, drawn after the pair:", "blind ones have probability zero",
                   "(bounded region)"], size=24, color=DIR).move_to([2.6, 0.6, 0])
        self.say("cw_random")
        self.play(FadeOut(pd), FadeOut(bt), run_time=0.4)
        self.play(LaggedStart(*[FadeIn(d, scale=0.4) for d in rd], lag_ratio=0.1), run_time=1.4)
        upto(self, "cw_random", "For two different")
        self.play(FadeIn(rt), run_time=0.6)
        self.sync()

        recap(self, "cw_recap", ["SW_p is a distance.", "Symmetry is immediate.",
                                  "Triangle inequality: slice by slice, then Minkowski over directions.",
                                  "Separation: the slices reveal the Fourier transform on every line.",
                                  "A fixed, finite set of directions is not enough."])
        self.end()


# ================================================================== S14
class S14_Recap1(RScene):
    def construct(self):
        title = T("Part 1: the story so far", size=40, color=ACC, weight=BOLD).to_edge(UP, buff=0.7)
        self.say("r1_intro")
        self.play(FadeIn(title, shift=0.1 * DOWN), run_time=0.8)
        self.sync()
        items = [["Exact transport: about n³ operations;", "from samples, error ≈ 1 over the d-th root of n."],
                 ["On a line, transport is a sort."],
                 ["Slicing projects a distribution onto a direction;", "all the slices together: the Radon transform."],
                 ["SW averages the slice costs over uniform directions;", "the cross: SW₂² ≈ 0.36 against W₂² = 2."],
                 ["SW is a genuine distance, thanks to the Fourier transform."]]
        lines = VGroup()
        for it in items:   # bullet dot level with the first line of each item
            txt = para(it, size=28, buff=0.12)
            dot = Dot(radius=0.05, color=ACC).next_to(txt[0], LEFT, buff=0.22)
            lines.add(VGroup(dot, txt))
        lines.arrange(DOWN, buff=0.38, aligned_edge=LEFT).move_to([0, -0.4, 0])
        for key, ln in zip(["r1_why", "r1_line", "r1_slice", "r1_def", "r1_metric"], lines):
            self.say(key)
            self.play(FadeIn(ln, shift=0.1 * UP), run_time=0.7)
            self.sync()
        nxt = boxed(para(["Part 2", "how SW compares with W, how to compute it,",
                          "why it needs so few samples, what it is used for"], size=28, align=ORIGIN), color=SLICED)
        nxt[1][0].set_color(ACC)
        self.say("r1_next")
        self.play(FadeOut(lines), FadeIn(nxt, shift=0.1 * UP), run_time=0.8)
        self.end()
