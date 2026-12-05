"""Part 1 of the Lecture 5 film, scenes S00 to S07: why slice, transport on the line, slicing a distribution.
Every number on screen comes from data/l5.json (data/compute.py), through l5lib."""

import math

import itertools

from l5lib import *

C4_P = Plane(-0.5, 6.0, -0.5, 3.5, -6.6, -0.6, -2.2, 1.5)    # the 4 + 4 clouds, left half (scale 0.92)
LX, LY = D["line_x"], D["line_y"]


def c4_clouds(P, r=0.1):
    return dots(P, C4_MU, SRC, r=r), dots(P, C4_NU, TGT, r=r)


def c4_match(P, color=PLAN, sw=4, angle=-0.7, shrink=0.13):
    """The best matching of the 4 + 4 clouds. Slightly bent arrows: two straight ones would run through
    other dots (x_2 lies on the segment from x_1 to y_1) and read as two arrows leaving one dot."""
    out = VGroup()
    for i in range(4):
        s, e = P.p(*C4_MU[i]), P.p(*C4_NU[int(C4_PERM[i])])
        d = (e - s) / np.linalg.norm(e - s)
        out.add(CurvedArrow(s + d * shrink, e - d * shrink, angle=angle, color=color, stroke_width=sw,
                            tip_length=0.18))
    return out


# ================================================================== S00
class S00_Intro(RScene):
    def construct(self):
        sup = T("Optimal Transport for Machine Learning  ·  Lecture 5", size=28, color=MUTED)
        t1 = T("Sliced optimal transport", size=66, weight=BOLD)
        sub = T("only school mathematics is assumed", size=26, color=MUTED)
        title = VGroup(sup, t1, sub).arrange(DOWN, buff=0.35)
        self.say("intro_hello")
        self.play(FadeIn(sup), run_time=0.8)
        self.play(FadeIn(t1, shift=0.2 * UP), run_time=1.0)
        self.hold(1.5)
        self.play(FadeIn(sub), run_time=0.6)
        self.sync()

        cards = VGroup(
            boxed(para(["Lecture notes, slides", "and exercise sheet", "K. Nadjahi"], size=26), color=DIM),
            boxed(para(["Course book OT4ML", "for results the", "notes only cite"], size=26), color=DIM),
            boxed(para(["Exercise sheet", "3 exercises,", "solved in chapter 6"], size=26), color=DIM),
        ).arrange(RIGHT, buff=0.5).shift(0.5 * DOWN)
        for c in cards:
            c[1][0].set_color(ACC)
        self.say("intro_source")
        self.play(FadeOut(sup), FadeOut(sub), t1.animate.scale(0.6).to_edge(UP, buff=0.6), run_time=0.9)
        for c in cards:
            self.play(FadeIn(c, shift=0.1 * UP), run_time=0.6)
            self.hold(1.2)
        self.sync()

        P = Plane(-0.5, 6.0, -0.5, 3.5, -3.6, 3.4, -2.6, 1.7)
        mu, nu = c4_clouds(P, r=0.11)
        arrows = c4_match(P)
        lab = T("least cost of moving one cloud onto the other", size=28, color=PLAN).to_edge(DOWN, buff=0.5)
        self.say("intro_problem")
        self.play(FadeOut(cards), FadeOut(t1), run_time=0.6)
        self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in mu], lag_ratio=0.15),
                  LaggedStart(*[FadeIn(d, scale=0.5) for d in nu], lag_ratio=0.15), run_time=1.2)
        self.hold(1.0)
        self.play(LaggedStart(*[Create(a) for a in arrows], lag_ratio=0.2), run_time=1.4)
        self.play(FadeIn(lab), run_time=0.6)
        self.sync()

        t_a = tag("slow for many points", BAD, size=26)
        t_b = tag("needs huge samples when points have many coordinates", BAD, size=26)
        tags = VGroup(t_a, t_b).arrange(DOWN, buff=0.25).to_edge(UP, buff=0.5)
        self.say("intro_obstacle")
        self.play(FadeIn(t_a, shift=0.1 * DOWN), run_time=0.6)
        upto(self, "intro_obstacle", "And when")
        self.play(FadeIn(t_b, shift=0.1 * DOWN), run_time=0.6)
        self.sync()

        cen = (C4_MU.sum(0) + C4_NU.sum(0)) / 8
        allp = np.vstack([C4_MU, C4_NU])

        def shadows(deg):
            ln = dir_line(P, deg, center=cen)
            f1, d1 = feet(P, C4_MU, deg, SRC, center=cen)
            f2, d2 = feet(P, C4_NU, deg, TGT, center=cen)
            return VGroup(ln, d1, d2, f1, f2)

        cap = T("average over many lines = the sliced Wasserstein distance", size=28, color=SLICED)
        cap.to_edge(DOWN, buff=0.5)
        self.say("intro_idea")
        self.play(FadeOut(tags), FadeOut(arrows), FadeOut(lab), run_time=0.6)
        sh = shadows(15)
        self.play(Create(sh[0]), run_time=0.8)
        self.play(Create(sh[1]), Create(sh[2]), run_time=0.8)
        self.play(FadeIn(sh[3]), FadeIn(sh[4]), run_time=0.6)
        upto(self, "intro_idea", "solve each")
        for deg in (70, 125):
            new = shadows(deg)
            self.play(ReplacementTransform(sh, new), run_time=1.2)
            sh = new
            self.hold(0.6)
        upto(self, "intro_idea", "This gives")
        self.play(FadeIn(cap), run_time=0.6)
        self.sync()

        qs = para(["Is this average a genuine distance?", "How does it compare with the exact distance?",
                   "How do we compute it?", "Why does it need so few samples?"], size=32, buff=0.35)
        for q in qs:
            q[0].set_color(ACC) if False else None
        qs.move_to(ORIGIN)
        self.clear_all()
        self.reveal("intro_question", list(qs))

        p1 = boxed(para(["Part 1", "the idea and the distance"], size=32), color=PLAN)
        p2 = boxed(para(["Part 2", "comparison, computation, uses"], size=32), color=SLICED)
        for c in (p1, p2):
            c[1][0].set_color(ACC)
        parts = VGroup(p1, p2).arrange(RIGHT, buff=1.0)
        self.say("intro_parts")
        self.play(FadeOut(qs), run_time=0.6)
        self.play(FadeIn(p1, shift=0.1 * UP), run_time=0.6)
        upto(self, "intro_parts", "Part 2")
        self.play(FadeIn(p2, shift=0.1 * UP), run_time=0.6)
        self.sync()

        plan = bullets(["1  Why slice? The price of exact transport",
                        "2  On the line, transport is a sort",
                        "3  Slicing a distribution",
                        "4  The sliced Wasserstein distance",
                        "5  SW is a distance"], size=30)
        head = T("Part 1", size=34, color=ACC, weight=BOLD).next_to(plan, UP, buff=0.5).align_to(plan, LEFT)
        self.play(FadeOut(parts), run_time=0.5)
        self.reveal("intro_plan1", [head] + list(plan))
        self.end()


# ================================================================== S01
class S01_Loss(RScene):
    def construct(self):
        head = chapter_card(self, 1, "Why slice? The price of exact transport", "why_title",
                            header=("1.1", "Transport as a loss"))
        P = C4_P
        mu, nu = c4_clouds(P)
        quarters = VGroup(*[T("¼", size=22, color=SRC).next_to(d, UL, buff=0.05) for d in mu])
        lmu = T("μ", size=34, color=SRC, weight=BOLD).next_to(mu[3], UP, buff=0.3)
        lnu = T("ν", size=34, color=TGT, weight=BOLD).next_to(nu[1], UP, buff=0.3)
        self.say("why_cloud")
        self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in mu], lag_ratio=0.2), run_time=1.0)
        upto(self, "why_cloud", "one quarter")
        self.play(FadeIn(quarters), run_time=0.6)
        upto(self, "why_cloud", "Such a cloud")
        self.caption("a distribution: a way of spreading a total mass of 1")
        upto(self, "why_cloud", "We call it")
        self.play(FadeIn(lmu), run_time=0.5)
        upto(self, "why_cloud", "A second cloud")
        self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in nu], lag_ratio=0.2), FadeIn(lnu), run_time=1.0)
        self.sync()

        arrows = c4_match(P)
        f1 = M(r"\text{cost} = \tfrac14 \sum_{i=1}^{4} |x_i - y_{\sigma(i)}|^2", size=38).move_to([3.6, 1.6, 0])
        f1n = T("y_σ(i): the blue partner of x_i", size=24, color=MUTED)
        fit(f1n, 6.0).next_to(f1, DOWN, buff=0.25)
        self.say("why_plan")
        self.play(LaggedStart(*[Create(a) for a in arrows], lag_ratio=0.3), run_time=1.6)
        upto(self, "why_plan", "a matching")
        self.caption("equal weights: a best plan is a matching", color=PLAN)
        upto(self, "why_plan", "Its cost")
        self.play(FadeIn(f1), FadeIn(f1n), run_time=0.8)
        self.sync()

        f2 = M(r"W_2^2(\mu, \nu) = \min_{\text{plans}} \text{cost} = " + num(D["c4_w2sq"]), size=36)
        f3 = M(r"W_2 = \sqrt{W_2^2}", size=34)
        f4 = para(["with |x − y|^p instead of the square:", "smallest cost = W_p to the power p,",
                   "and its p-th root W_p is a distance"], size=24, color=INK)
        exact = tag("the exact distances", COST, size=24)
        col = VGroup(f2, f3, f4, exact).arrange(DOWN, buff=0.3, aligned_edge=LEFT).move_to([3.7, -0.6, 0])
        self.say("why_w2")
        self.play(FadeOut(f1n), f1.animate.scale(0.8).move_to([3.6, 2.6, 0]), run_time=0.6)
        self.play(FadeIn(f2), run_time=0.8)
        upto(self, "why_w2", "Its square root")
        self.play(FadeIn(f3), run_time=0.6)
        upto(self, "why_w2", "With the p-th")
        self.play(FadeIn(f4), run_time=0.8)
        upto(self, "why_w2", "We call them")
        self.play(FadeIn(exact), run_time=0.5)
        self.sync()

        c1 = T("(0, 0)", size=22, color=SRC).next_to(mu[0], DOWN, buff=0.15)
        c2 = T("(5.5, 2)", size=22, color=TGT).next_to(nu[3], RIGHT, buff=0.15)
        img = ImageMobject(str(DATA / "ct_day.png"))
        img.set_resampling_algorithm(RESAMPLING_ALGORITHMS["nearest"])
        img.height = 1.5
        imcap = para(["32 × 32 pixels × 3 colours", f"= {D['ml_d_img']} numbers"], size=24)
        dlab = fit(T("d = number of coordinates: the dimension", size=26, color=ACC), 6.0)
        self.say("why_dims")
        self.play(FadeOut(VGroup(f1, col)), run_time=0.6)
        self.play(FadeIn(c1), FadeIn(c2), run_time=0.6)
        self.caption("in the plane: 2 coordinates per point")
        upto(self, "why_dims", "An image")
        grp = Group(img, imcap).arrange(RIGHT, buff=0.35)
        grp.scale_to_fit_width(min(grp.width, 6.0)).move_to([3.4, 1.2, 0])
        self.play(FadeIn(img), run_time=0.6)
        self.play(FadeIn(imcap), run_time=0.6)
        upto(self, "why_dims", "We write d")
        dlab.move_to([3.4, -0.6, 0])
        self.play(FadeIn(dlab), run_time=0.6)
        self.sync()

        # generator diagram
        rng = np.random.default_rng(5)
        noise = VGroup(*[Dot([-5.6 + 0.35 * a, 0.9 + 0.35 * b, 0], radius=0.05, color=MUTED)
                         for a, b in rng.standard_normal((25, 2))])
        nlab = T("random noise", size=24, color=MUTED).next_to(noise, DOWN, buff=0.3)
        box = boxed(para(["neural network", "(adjustable parameters)"], size=26, align=ORIGIN), color=ACC)
        box.move_to([-1.4, 0.9, 0])
        samp = VGroup(*[Dot([2.6 + 0.4 * a, 0.9 + 0.4 * b, 0], radius=0.07, color=SRC)
                        for a, b in rng.standard_normal((25, 2))])
        slab = T("generated samples", size=24, color=SRC).next_to(samp, DOWN, buff=0.3)
        a1 = Arrow(noise.get_right() + 0.2 * RIGHT, box.get_left(), color=MUTED, stroke_width=3)
        a2 = Arrow(box.get_right(), samp.get_left() + 0.2 * LEFT, color=MUTED, stroke_width=3)
        self.say("why_gen")
        self.clear_all(keep=(head,))
        self.play(FadeIn(noise), FadeIn(nlab), run_time=0.7)
        self.play(GrowArrow(a1), FadeIn(box), run_time=0.8)
        self.play(GrowArrow(a2), FadeIn(samp), FadeIn(slab), run_time=0.9)
        self.sync()

        data = VGroup(*[Cross(stroke_color=TGT, stroke_width=3, scale_factor=0.09).move_to(
            [5.5 + 0.4 * a, 0.9 + 0.4 * b, 0]) for a, b in rng.standard_normal((25, 2)) * [1.0, 0.8]])
        dlab2 = T("real data", size=24, color=TGT).next_to(data, DOWN, buff=0.3)
        goal = T("change the parameters to lower the distance between the two clouds", size=26)
        goal.move_to([0, -1.6, 0])
        t1_ = tag("Wasserstein GANs (generative adversarial networks)", COST, size=22)
        t2_ = tag("Wasserstein auto-encoders", COST, size=22)
        tg = VGroup(t1_, t2_).arrange(RIGHT, buff=0.4).move_to([0, -2.6, 0])
        self.say("why_loss")
        self.play(FadeIn(data), FadeIn(dlab2), run_time=0.8)
        upto(self, "why_loss", "So we need")
        self.play(FadeIn(goal), run_time=0.7)
        upto(self, "why_loss", "The slides cite")
        self.play(FadeIn(t1_), run_time=0.5)
        self.play(FadeIn(t2_), run_time=0.5)
        self.sync()

        steps = ["generate 256 samples", "take 256 real ones", "compute the distance", "adjust the parameters"]
        pos = [[-3.0, 1.2, 0], [3.0, 1.2, 0], [3.0, -1.4, 0], [-3.0, -1.4, 0]]
        bxs = VGroup(*[boxed(T(s, size=26), color=DIM).move_to(p) for s, p in zip(steps, pos)])
        arrs = VGroup(*[Arrow(bxs[i].get_center(), bxs[(i + 1) % 4].get_center(), buff=0.0, color=ACC,
                              stroke_width=3) for i in range(4)])
        for i, a in enumerate(arrs):
            s, e = bxs[i], bxs[(i + 1) % 4]
            d = e.get_center() - s.get_center()
            if abs(d[0]) > abs(d[1]):
                a.put_start_and_end_on(s.get_right() if d[0] > 0 else s.get_left(),
                                       e.get_left() if d[0] > 0 else e.get_right())
            else:
                a.put_start_and_end_on(s.get_bottom() if d[1] < 0 else s.get_top(),
                                       e.get_top() if d[1] < 0 else e.get_bottom())
        cnt = T("× tens of thousands of steps", size=28, color=ACC).move_to([0, -0.1, 0])
        self.say("why_step")
        self.clear_all(keep=(head,))
        for i in range(4):
            self.play(FadeIn(bxs[i]), GrowArrow(arrs[i - 1]) if i else Wait(0.01), run_time=0.6)
            self.hold(0.6)
        self.play(GrowArrow(arrs[3]), run_time=0.5)
        upto(self, "why_step", "tens of thousands")
        self.play(FadeIn(cnt, scale=0.8), run_time=0.6)
        self.end()


# ================================================================== S02
class S02_Cost(RScene):
    def construct(self):
        head = self.section("1.2", "The cost of exact transport")
        digits = str(math.factorial(256))
        assert len(digits) == 507
        l1 = T("4 points: 24 matchings", size=32)
        l2 = T("256 points: 256 × 255 × … × 1 matchings =", size=32)
        dg = VGroup(*[T(digits[i:i + 60], size=22, color=MUTED) for i in range(0, 180, 60)])
        dg.arrange(DOWN, buff=0.1, aligned_edge=LEFT)
        dd = T(f"…  a number with {len(digits)} digits", size=28, color=BAD)
        col = VGroup(l1, l2, dg, dd).arrange(DOWN, buff=0.35, aligned_edge=LEFT).move_to([0, 0.2, 0])
        self.say("cost_all")
        self.play(FadeIn(head), run_time=0.6)
        self.play(FadeIn(l1), run_time=0.6)
        upto(self, "cost_all", "and for 256")
        self.play(FadeIn(l2), run_time=0.6)
        self.play(FadeIn(dg, lag_ratio=0.3), run_time=0.9)
        self.play(FadeIn(dd), run_time=0.5)
        self.sync()

        # the plan table
        n = 6
        cs = 0.52
        c0 = np.array([-3.2, 0.0, 0])
        grid = VGroup()
        for k in range(n + 1):
            grid.add(Line(c0 + [-n * cs / 2, (k - n / 2) * cs, 0], c0 + [n * cs / 2, (k - n / 2) * cs, 0],
                          color=DIM, stroke_width=1.5))
            grid.add(Line(c0 + [(k - n / 2) * cs, -n * cs / 2, 0], c0 + [(k - n / 2) * cs, n * cs / 2, 0],
                          color=DIM, stroke_width=1.5))
        rl = T("row i: orange point i", size=22, color=SRC).next_to(grid, LEFT, buff=0.2).rotate(PI / 2)
        rl.next_to(grid, LEFT, buff=0.25)
        cl = T("column j: blue point j", size=22, color=TGT).next_to(grid, UP, buff=0.2)
        cell = Square(side_length=cs, stroke_width=0, fill_color=PLAN, fill_opacity=0.7)
        cell.move_to(c0 + [(1.5 - n / 2 + 1) * cs, (n / 2 - 2.5) * cs, 0])
        clab = T("mass sent from orange i to blue j", size=22, color=PLAN)
        clab.next_to(grid, DOWN, buff=0.3)
        rs = VGroup(*[T("w", size=20, color=SRC).move_to(c0 + [n * cs / 2 + 0.3, (n / 2 - k - 0.5) * cs, 0])
                      for k in range(n)])
        csum = VGroup(*[T("w", size=20, color=TGT).move_to(c0 + [(k - n / 2 + 0.5) * cs, -n * cs / 2 - 0.3, 0])
                        for k in range(n)])
        rules = para(["each row adds up to the weight", "of its orange point;",
                      "each column, to the weight", "of its blue point"], size=24)
        rules.move_to([3.2, 1.0, 0])
        lp_t = tag("a linear program: n² unknowns", ACC, size=24).move_to([3.2, -1.2, 0])
        self.say("cost_lp")
        self.play(FadeOut(col), run_time=0.5)
        self.play(Create(grid), FadeIn(rl), FadeIn(cl), run_time=1.0)
        upto(self, "cost_lp", "the entry in row")
        self.play(FadeIn(cell), run_time=0.5)
        clab.next_to(grid, DOWN, buff=0.75)
        self.play(FadeIn(clab), run_time=0.5)
        upto(self, "cost_lp", "Each row")
        self.play(FadeIn(rs), FadeIn(csum), FadeIn(rules), run_time=0.8)
        upto(self, "cost_lp", "Finding the cheapest")
        self.play(FadeIn(lp_t), run_time=0.6)
        self.sync()

        strip = cost_strip([(f"exact transport, n = 256: n³ ≈ {sci(D['ml_n3'])} operations", D["ml_n3"], COST)],
                           left=-6.0, width=7.5, y0=1.0, kmax=13)
        scale = VGroup(*[T(pow_label(k), size=20, color=MUTED).move_to([-6.0 + 7.5 * k / 13, 0.35, 0])
                         for k in (0, 3, 6, 9, 12)])
        scale_t = T("operations (each mark: × 1000)", size=20, color=MUTED).next_to(scale, DOWN, buff=0.12)
        scale_t.align_to(scale, LEFT)
        every = tag("at every training step", BAD, size=26).move_to([-2.0, -1.4, 0])
        quote = T("“standard transport is too costly for machine learning” (slides)", size=24, color=MUTED)
        quote.move_to([0, -2.4, 0])
        self.say("cost_n3")
        self.play(FadeOut(VGroup(grid, rl, cl, cell, clab, rs, csum, rules, lp_t)), run_time=0.6)
        self.play(FadeIn(scale), FadeIn(scale_t), GrowFromEdge(strip[0][0], LEFT), run_time=1.0)
        self.play(FadeIn(strip[0][1]), run_time=0.5)
        upto(self, "cost_n3", "at every")
        self.play(FadeIn(every), run_time=0.5)
        upto(self, "cost_n3", "The slides conclude")
        self.play(FadeIn(quote), run_time=0.6)
        self.sync()

        mem = para(["table of costs: n² entries",
                    f"n = 100 000  →  10¹⁰ numbers  ≈  {num(D['mem_gb'])} gigabytes"], size=30)
        mem.move_to([0, -1.2, 0])
        self.say("cost_mem")
        self.play(FadeOut(every), FadeOut(quote), run_time=0.5)
        self.play(FadeIn(mem[0]), run_time=0.6)
        self.play(FadeIn(mem[1]), run_time=0.6)
        self.sync()

        # samples
        h2 = self.section("1.3", "The curse of dimensionality")
        P = Plane(-4, 4, -2.5, 2.5, -6.0, 2.0, -2.6, 2.4)
        tm = ellipse_contours(P, (-1.6, 0.0), 0.9, 1.3, color=SRC, levels=(0.7, 1.4, 2.1))
        tn = ellipse_contours(P, (1.6, 0.0), 1.2, 0.9, angle=30, color=TGT, levels=(0.7, 1.4, 2.1))
        tm.set_stroke(opacity=0.35)
        tn.set_stroke(opacity=0.35)
        rng = np.random.default_rng(7)
        sm = dots(P, rng.standard_normal((12, 2)) * [0.9, 1.3] + [-1.6, 0], SRC, r=0.07)
        R = np.array([[np.cos(0.52), -np.sin(0.52)], [np.sin(0.52), np.cos(0.52)]])
        sn = dots(P, (rng.standard_normal((12, 2)) * [1.2, 0.9]) @ R.T + [1.6, 0], TGT, r=0.07)
        tl = para(["true distributions", "(never seen)"], size=24, color=MUTED)
        sl = para(["samples: n random", "draws from each"], size=24)
        lab = VGroup(tl, sl).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        fit(lab, 4.3).move_to([4.55, 1.0, 0])
        want = fit(para(["we compute: W(samples)", "we want: W(true distributions)"], size=26), 4.3).move_to([4.55, -1.0, 0])
        self.say("cost_samples")
        self.play(FadeOut(VGroup(strip, scale, scale_t, mem)), FadeOut(head), FadeIn(h2), run_time=0.7)
        self.play(Create(tm), Create(tn), FadeIn(tl), run_time=1.0)
        upto(self, "cost_samples", "our cloud is n random")
        self.play(FadeIn(sm), FadeIn(sn), FadeIn(sl), run_time=0.8)
        upto(self, "cost_samples", "So we compute")
        self.play(FadeIn(want), run_time=0.7)
        self.sync()

        fc = M(r"\text{error} \approx \frac{1}{n^{1/d}} = \frac{1}{\sqrt[d]{n}}", size=46)
        fc_n = T("n = number of samples from each distribution", size=24, color=MUTED)
        fc_s = T("Dudley, 1969 (slides)", size=22, color=MUTED)
        fc_x = T("strictly: Dudley for W₁ with d ≥ 3;  later work: W_p with d > 2p", size=22, color=MUTED)
        fcol = VGroup(fc, fc_n, fc_s, fc_x).arrange(DOWN, buff=0.3).move_to([0, 0.0, 0])
        self.say("cost_curse")
        self.play(FadeOut(VGroup(tm, tn, sm, sn, lab, want)), run_time=0.6)
        self.play(FadeIn(fc), FadeIn(fc_s), run_time=0.8)
        upto(self, "cost_curse", "shrinks like")
        self.play(FadeIn(fc_n), run_time=0.5)
        upto(self, "cost_curse", "Strictly")
        self.play(FadeIn(fc_x), run_time=0.5)
        self.sync()

        LP = log_plane(0, 6, -3, 0, -6.0, -0.8, -2.5, 2.2)
        ax = log_axes(LP, range(0, 7, 2), range(-3, 1), xlabel="number of samples n", ylabel="error")
        curves = VGroup()
        labs = VGroup()
        slopes = []
        for d_, col_ in ((1, MUTED), (2, C1), (10, BAD)):
            xs = np.logspace(0, 6, 60)
            ys = xs ** (-1.0 / d_)
            keep = ys >= 1e-3
            c = log_curve(LP, xs[keep], ys[keep], col_, sw=4)
            curves.add(c)
            slopes.append(float(np.polyfit(np.log10(xs[keep]), np.log10(ys[keep]), 1)[0]))
            end = lp(LP, xs[keep][-1], ys[keep][-1])
            labs.add(outlined(T(f"d = {d_}", size=22, color=col_).next_to(end, UR if d_ < 10 else UP, buff=0.1)))
        claim(self, "cost_meaning: drawn lines for d = 1, 2, 10 have slope -1/d, flatter as d grows",
              [round(s_, 3) for s_ in slopes], np.allclose(slopes, [-1, -0.5, -0.1], atol=1e-6))
        claim(self, "cost_meaning: halving the error in d = 10 takes 2^10 times more samples", 2 ** 10,
              2 ** 10 == int(D["curse_factor"][1]))
        tab = VGroup(T("to halve the error:", size=26), T("multiply n by 2 to the power d", size=26),
                     T(f"d = 10:  × {int(D['curse_factor'][1])}", size=26, color=ACC),
                     T("d = 50:  × about 10¹⁵", size=26, color=ACC)).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        tab.move_to([3.9, 0.6, 0])
        curse = T("the curse of dimensionality", size=30, color=BAD, weight=BOLD).move_to([3.9, -1.6, 0])
        self.say("cost_meaning")
        self.play(FadeOut(fcol), run_time=0.5)
        self.play(FadeIn(ax), run_time=0.6)
        for c, l in zip(curves, labs):
            self.play(Create(c), FadeIn(l), run_time=0.8)
        upto(self, "cost_meaning", "To halve")
        self.play(FadeIn(tab[0]), FadeIn(tab[1]), run_time=0.6)
        upto(self, "cost_meaning", "That is 1024")
        self.play(FadeIn(tab[2]), run_time=0.5)
        upto(self, "cost_meaning", "and about")
        self.play(FadeIn(tab[3]), run_time=0.5)
        upto(self, "cost_meaning", "This is the curse")
        self.play(FadeIn(curse), run_time=0.6)
        self.sync()

        # three panels: 16 evenly spread points
        p1 = VGroup(Line([-6.0, 0, 0], [-2.6, 0, 0], color=DIM, stroke_width=2),
                    *[Dot([-6.0 + 3.4 * (k + 0.5) / 16, 0, 0], radius=0.06, color=SRC) for k in range(16)])
        p1l = T("segment: 1/16 apart", size=24).next_to(p1, DOWN, buff=1.2)
        sq = Square(side_length=2.4, color=DIM, stroke_width=2).move_to([0, 0, 0])
        p2 = VGroup(sq, *[Dot(sq.get_corner(DL) + 2.4 * np.array([(i + 0.5) / 4, (j + 0.5) / 4, 0]), radius=0.06,
                              color=SRC) for i in range(4) for j in range(4)])
        p2l = T("square: 1/4 apart", size=24).next_to(p2, DOWN, buff=0.4)
        o = np.array([3.6, -1.1, 0])
        ex, ey, ez = np.array([2.0, 0, 0]), np.array([0, 2.0, 0]), np.array([0.9, 0.6, 0])
        corners = [o + a * ex + b * ey + c * ez for a in (0, 1) for b in (0, 1) for c in (0, 1)]
        edges = VGroup()
        for i, a in enumerate(corners):
            for j, b in enumerate(corners):
                if j > i and bin(i ^ j).count("1") == 1:
                    edges.add(Line(a, b, color=DIM, stroke_width=2))
        lat = [(a, b, c) for a in (0.2, 0.5, 0.8) for b in (0.2, 0.5, 0.8) for c in (0.25, 0.75)][:16]
        p3 = VGroup(edges, *[Dot(o + a * ex + b * ey + c * ez, radius=0.06, color=SRC) for a, b, c in lat])
        p3l = T("cube: about 0.4 apart", size=24).next_to(p3, DOWN, buff=0.4)
        seg_gap = 1 / 16                                   # 16 points across a segment of length 1
        sq_gap = 1 / 4                                     # a 4 x 4 grid in the unit square
        cube_gaps = [0.3, 0.3, 0.5]                        # the drawn 3 x 3 x 2 lattice (16 of its 18 points)
        cube_gap = float(np.prod(cube_gaps) ** (1 / 3))
        claim(self, "cost_why: spacings 1/16, 1/4 and about 0.4 are 16 to the power -1/d",
              [seg_gap, sq_gap, round(cube_gap, 2)],
              seg_gap == 16 ** -1 and sq_gap == 16 ** -0.5 and abs(cube_gap - 16 ** (-1 / 3)) < 0.05
              and round(16 ** (-1 / 3), 1) == 0.4)
        rule = T("spacing ≈ 1 over the d-th root of n:  that much transport is unavoidable", size=26, color=ACC)
        rule.to_edge(DOWN, buff=1.0)
        rule2 = T("two samples of the same distribution: true distance 0, yet about one spacing apart",
                  size=24, color=ACC)
        fit(rule2, 13.0)
        rule2.next_to(rule, DOWN, buff=0.2)
        self.say("cost_why")
        self.play(FadeOut(VGroup(ax, curves, labs, tab, curse)), run_time=0.6)
        self.play(FadeIn(p1), run_time=0.6)
        upto(self, "cost_why", "On a segment")
        self.play(FadeIn(p1l), run_time=0.5)
        upto(self, "cost_why", "In a square")
        self.play(FadeIn(p2), FadeIn(p2l), run_time=0.7)
        upto(self, "cost_why", "In a cube")
        self.play(FadeIn(p3), FadeIn(p3l), run_time=0.7)
        upto(self, "cost_why", "In general")
        self.play(FadeIn(rule), run_time=0.6)
        upto(self, "cost_why", "Now take two samples")
        self.play(FadeIn(rule2), run_time=0.6)
        self.end()


# ================================================================== S03
class S03_Idea(RScene):
    def construct(self):
        head = self.section("1.4", "Two ways out")
        c1 = boxed(para(["smooth the problem:", "entropic regularisation", "(lecture 7)"], size=28,
                        align=ORIGIN), color=DIM)
        c2 = boxed(para(["slicing", "(this lecture)"], size=32, align=ORIGIN), color=SLICED)
        cards = VGroup(c1, c2).arrange(RIGHT, buff=1.0)
        self.say("idea_two")
        self.play(FadeIn(head), run_time=0.6)
        upto(self, "idea_two", "One is")
        self.play(FadeIn(c1, shift=0.1 * UP), run_time=0.6)
        upto(self, "idea_two", "The other")
        self.play(FadeIn(c2, shift=0.1 * UP), run_time=0.6)
        self.play(c2[0].animate.set_stroke(width=4), run_time=0.4)
        self.sync()

        nl = NumberLine1(-1, 10, -5.5, 5.5, y=0.0, ticks=range(0, 10), label_ticks=False)
        o = nl.dots(LX, SRC)
        b = nl.dots(LY, TGT, side=-1)
        m = nl.match(LX, LY)
        cap = T("on a line: sort both lists and match by rank", size=28, color=PLAN).move_to([0, -1.6, 0])
        self.say("idea_line")
        self.play(FadeOut(cards), run_time=0.5)
        self.play(Create(nl.axis), FadeIn(o), FadeIn(b), run_time=0.8)
        self.play(LaggedStart(*[GrowArrow(a) for a in m], lag_ratio=0.2), run_time=1.0)
        self.play(FadeIn(cap), run_time=0.5)
        self.sync()

        P = Plane(-0.5, 6.0, -1.0, 3.5, -6.6, -0.6, -1.6, 2.6)
        mu, nu = c4_clouds(P)
        DEG = D["c4_theta_deg"]
        ln = dir_line(P, DEG)
        f1, d1 = feet(P, C4_MU, DEG, SRC)
        f2, d2 = feet(P, C4_NU, DEG, TGT)
        s1 = T("1 · project", size=30, color=DIR, weight=BOLD).move_to([3.4, 2.4, 0])
        self.say("idea_step1")
        self.play(FadeOut(VGroup(nl.axis, o, b, m, cap)), run_time=0.5)
        self.play(FadeIn(mu), FadeIn(nu), run_time=0.6)
        self.play(Create(ln), FadeIn(s1), run_time=0.8)
        self.play(Create(d1), Create(d2), run_time=0.8)
        self.play(FadeIn(f1), FadeIn(f2), run_time=0.6)
        upto(self, "idea_step1", "Both clouds")
        self.caption("both clouds become lists of numbers on a line")
        self.sync()

        pm, pn = np.array(D["c4_proj_mu"]), np.array(D["c4_proj_nu"])
        claim(self, "idea_step2: the two lists are the coordinates of the drawn points along 30 degrees",
              np.round(pm, 2).tolist(), np.allclose(pm, C4_MU @ unit(DEG), atol=1e-5)
              and np.allclose(pn, C4_NU @ unit(DEG), atol=1e-5))
        claim(self, "idea_step2: sorting and matching the drawn lists costs the number shown",
              round(slice_costs_sorted(pm, pn), 4), abs(slice_costs_sorted(pm, pn) - D["c4_slice_cost"]) < 1e-4)
        nl2 = NumberLine1(-0.5, 6.5, 0.4, 6.8, y=0.2, ticks=range(0, 7), label_ticks=False)
        o2 = nl2.dots(pm, SRC, off=0.5, r=0.08)
        b2 = nl2.dots(pn, TGT, side=-1, off=0.5, r=0.08)
        m2 = nl2.match(np.sort(pm), np.sort(pn), off=0.5)
        s2 = T("2 · sort and match", size=30, color=PLAN, weight=BOLD).move_to([3.4, 1.6, 0])
        cost1 = T(f"slice cost at {DEG}°: {num(D['c4_slice_cost'])}", size=26, color=SLICED).move_to([3.6, -1.2, 0])
        self.say("idea_step2")
        self.play(FadeIn(nl2.axis), run_time=0.5)
        self.play(TransformFromCopy(f1, o2), TransformFromCopy(f2, b2), run_time=1.2)
        self.play(FadeIn(s2), LaggedStart(*[GrowArrow(a) for a in m2], lag_ratio=0.2), run_time=1.2)
        self.play(FadeIn(cost1), run_time=0.5)
        self.sync()

        allc = []
        rows = VGroup()
        for i, deg in enumerate((DEG, 100, 160)):
            u = unit(deg)
            c = slice_costs_sorted(C4_MU @ u, C4_NU @ u)
            allc.append(c)
            rows.add(T(f"{deg}°:  {num(c)}", size=26, color=SLICED))
        rows.arrange(DOWN, buff=0.2, aligned_edge=LEFT).move_to([3.0, 0.6, 0])
        avg = T(f"average of the three: {num(np.mean(allc))}", size=26, color=SLICED, weight=BOLD)
        avg.next_to(rows, DOWN, buff=0.35, aligned_edge=LEFT)
        s3 = T("3 · average over directions", size=30, color=SLICED, weight=BOLD).move_to([3.4, 2.4, 0])
        self.say("idea_step3")
        self.play(FadeOut(VGroup(nl2.axis, o2, b2, m2, s2, cost1, s1)), FadeIn(s3), run_time=0.6)
        self.play(FadeIn(rows[0]), run_time=0.4)
        cur = VGroup(ln, d1, d2, f1, f2)
        for deg, r in zip((100, 160), rows[1:]):
            l_ = dir_line(P, deg)
            a_, da = feet(P, C4_MU, deg, SRC)
            b_, db = feet(P, C4_NU, deg, TGT)
            new = VGroup(l_, da, db, a_, b_)
            self.play(ReplacementTransform(cur, new), run_time=1.0)
            self.play(FadeIn(r), run_time=0.4)
            cur = new
        self.play(FadeIn(avg), run_time=0.5)
        upto(self, "idea_step3", "One direction")
        self.caption("one direction sees a shadow; all directions together see everything")
        self.sync()

        strip = cost_strip([(f"one direction: sort n = 256 numbers ≈ {int(D['ml_sort'])} steps", D["ml_sort"], SLICED),
                            (f"exact: n³ ≈ {sci(D['ml_n3'])} operations", D["ml_n3"], COST)],
                           left=-6.0, width=7.0, y0=1.0, kmax=13)
        extra = T("plus d × n multiplications to project", size=24, color=MUTED).next_to(strip, DOWN, buff=0.25)
        extra.align_to(strip, LEFT)
        part2 = T("and its error from samples shrinks at the same speed in every dimension (part 2)", size=26,
                  color=SLICED).move_to([0, -1.8, 0])
        self.say("idea_promise")
        self.clear_all(keep=(head,))
        for r in strip:
            self.play(GrowFromEdge(r[0], LEFT), FadeIn(r[1]), run_time=0.7)
        self.play(FadeIn(extra), run_time=0.5)
        upto(self, "idea_promise", "And, as part 2")
        self.play(FadeIn(part2), run_time=0.6)
        self.sync()

        recap(self, "why_recap", ["Transport compares a model with data.",
                                   "Exact: about n³ operations per evaluation;",
                                   "from samples, error ≈ 1 over the d-th root of n.",
                                   "Slicing: many problems on a line, each solved by sorting."])
        self.end()


# ================================================================== S04
class S04_Line(RScene):
    def construct(self):
        head = chapter_card(self, 2, "On the line, transport is a sort", "line_title",
                            header=("2.1", "Sort and match"))
        nl = NumberLine1(-1, 10, -6.0, 4.5, y=1.6, ticks=range(-1, 11), label_ticks=False)
        o = nl.dots(LX, SRC)
        b = nl.dots(LY, TGT, side=-1)
        ol = VGroup(*[T(num(v), size=24, color=SRC).next_to(d, UP, buff=0.12) for v, d in zip(LX, o)])
        bl = VGroup(*[T(num(v), size=24, color=TGT).next_to(d, DOWN, buff=0.12) for v, d in zip(LY, b)])
        qu = T("each point: weight ¼", size=24, color=MUTED).move_to([3.6, 3.0, 0])
        self.say("line_setup")
        self.play(Create(nl.axis), run_time=0.6)
        self.play(LaggedStart(*[FadeIn(VGroup(d, l)) for d, l in zip(o, ol)], lag_ratio=0.2), run_time=1.0)
        upto(self, "line_setup", "and 4 blue")
        self.play(LaggedStart(*[FadeIn(VGroup(d, l)) for d, l in zip(b, bl)], lag_ratio=0.2), run_time=1.0)
        self.play(FadeIn(qu), run_time=0.5)
        self.sync()

        ranks_o = VGroup(*[T(s, size=20, color=MUTED).next_to(l, UP, buff=0.08) for s, l in
                           zip(["1st", "2nd", "3rd", "4th"], ol)])
        ranks_b = VGroup(*[T(s, size=20, color=MUTED).next_to(l, DOWN, buff=0.08) for s, l in
                           zip(["1st", "2nd", "3rd", "4th"], bl)])
        m = nl.match(LX, LY)
        self.say("line_rule")
        self.play(FadeIn(ranks_o), FadeIn(ranks_b), run_time=0.8)
        upto(self, "line_rule", "Here, 0")
        for a in m:
            self.play(GrowArrow(a), run_time=0.6)
            self.hold(0.4)
        self.sync()

        sq = [(y - x) ** 2 for x, y in zip(LX, LY)]
        claim(self, "line_cost: the drawn sorted matching costs (1 + 1 + 1 + 9)/4 = 3", float(np.mean(sq)),
              list(LX) == sorted(LX) and list(LY) == sorted(LY) and np.mean(sq) == D["line_w2sq"] == 3)
        sql = VGroup()
        for s_, a in zip(sq, m):   # each squared gap beside its arrow, on the upper side, off the axis
            d = a.get_end() - a.get_start()
            nrm = np.array([-d[1], d[0], 0]) / np.linalg.norm(d)
            nrm = nrm if nrm[1] > 0 else -nrm
            sql.add(outlined(T(num(s_), size=22, color=PLAN)).move_to(a.get_center() + 0.32 * nrm))
        fw = M(r"W_2^2 = \tfrac{1 + 1 + 1 + 9}{4} = " + num(D["line_w2sq"]), size=40, color=ACC)
        fw.move_to([0, -0.6, 0])
        self.say("line_cost")
        self.play(FadeIn(sql), run_time=0.8)
        self.play(FadeIn(fw), run_time=0.8)
        self.sync()

        costs = D["line_all_costs"]
        BP = Plane(0, 24, 0, 30, -5.0, 4.0, -3.0, -0.7)
        bars = VGroup()
        for i, c in enumerate(costs):
            col = GOOD if i == 0 else (BAD if i == len(costs) - 1 else COST)
            r = Rectangle(width=BP.sx(0.7), height=max(BP.sy(c), 0.02), stroke_width=0, fill_color=col,
                          fill_opacity=0.9)
            r.move_to(BP.p(i + 0.5, 0), aligned_edge=DOWN)
            bars.add(r)
        bax = plot_axes(BP, yticks=[(3, "3"), (29, "29")], size=20)
        allm = sorted(float(np.mean([(y - x) ** 2 for x, y in zip(LX, pm_)])) for pm_ in itertools.permutations(LY))
        rev = float(np.mean([(y - x) ** 2 for x, y in zip(LX, sorted(LY, reverse=True))]))
        claim(self, "line_check: the bars are the costs of all 24 matchings; sorted is the cheapest, reversed the dearest",
              (len(allm), allm[0], allm[-1]), len(allm) == len(costs) == 24 and np.allclose(allm, costs)
              and allm[0] == float(np.mean(sq)) == D["line_min"] and allm[-1] == rev == D["line_max"])
        bxl = T("the 24 matchings, sorted by cost", size=20, color=MUTED).next_to(BP.p(12, 0), DOWN, buff=0.15)
        byl = T("average cost", size=20, color=MUTED).next_to(BP.p(0, 30), UP, buff=0.1).align_to(BP.p(0, 30), LEFT)
        g1 = outlined(T(f"sorted: {num(D['line_min'])}", size=22, color=GOOD)).next_to(bars[0], UP, buff=0.55)
        g1.align_to(bars[0], LEFT)
        g2 = outlined(T(f"reversed: {num(D['line_max'])}", size=22, color=BAD)).next_to(bars[-1], UP, buff=0.1)
        self.say("line_check")
        self.play(FadeOut(ranks_o), FadeOut(ranks_b), FadeOut(qu), fw.animate.scale(0.75).move_to([5.0, 3.35, 0]),
                  run_time=0.6)
        self.play(FadeIn(bax), FadeIn(bxl), FadeIn(byl), run_time=0.5)
        self.play(LaggedStart(*[GrowFromEdge(r, DOWN) for r in bars], lag_ratio=0.05), run_time=1.6)
        upto(self, "line_check", "The sorted matching")
        self.play(FadeIn(g1), run_time=0.5)
        upto(self, "line_check", "The worst")
        self.play(FadeIn(g2), run_time=0.5)
        self.sync()

        self.say("line_note")
        self.play(m[1].animate.set_color(ACC), run_time=0.5)
        note = T("3 goes to 2, to its left: sorting does not mean moving right", size=24, color=ACC)
        note.move_to([0.8, 2.8, 0])
        self.play(FadeIn(note), run_time=0.5)
        self.sync()

        # why sorting wins
        h2 = self.section("2.2", "Why sorting wins")
        nl2 = NumberLine1(-1, 6, -5.0, 2.0, y=0.6, ticks=range(-1, 7), label_ticks=False)
        xa, xb = [0, 3], [1, 4]
        o2 = nl2.dots(xa, SRC)
        b2 = nl2.dots(xb, TGT, side=-1)
        ol2 = VGroup(*[T(num(v), size=24, color=SRC).next_to(d, UP, buff=0.12) for v, d in zip(xa, o2)])
        bl2 = VGroup(*[T(num(v), size=24, color=TGT).next_to(d, DOWN, buff=0.12) for v, d in zip(xb, b2)])
        cr = nl2.match([0, 3], [4, 1], color=BAD)
        crt = T(f"sum: 16 + 4 = {D['unc_crossed']}", size=28, color=BAD).move_to([4.4, 1.2, 0])
        crossed = (xa[0] - xb[1]) ** 2 + (xa[1] - xb[0]) ** 2
        straight = (xa[0] - xb[0]) ** 2 + (xa[1] - xb[1]) ** 2
        claim(self, "line_why: the drawn crossing costs 16 + 4, straight 1 + 1, the difference 2 x 3 x 3",
              (crossed, straight), crossed == D["unc_crossed"] == 20 and straight == D["unc_straight"] == 2
              and crossed - straight == 2 * (xa[1] - xa[0]) * (xb[1] - xb[0]) == D["unc_diff"])
        self.say("line_why")
        self.clear_all(keep=(head,))
        self.play(FadeOut(head), FadeIn(h2), run_time=0.5)
        self.play(Create(nl2.axis), FadeIn(o2), FadeIn(b2), FadeIn(ol2), FadeIn(bl2), run_time=0.8)
        upto(self, "line_why", "For example")
        self.play(LaggedStart(*[GrowArrow(a) for a in cr], lag_ratio=0.3), run_time=1.0)
        upto(self, "line_why", "In total")
        self.play(FadeIn(crt), run_time=0.5)
        self.sync()

        st = nl2.match([0, 3], [1, 4])
        stt = T(f"sum: 1 + 1 = {D['unc_straight']}", size=28, color=PLAN).move_to([4.4, 0.4, 0])
        f = M(r"\text{crossed} - \text{straight} = 2 \cdot (3 - 0) \cdot (4 - 1) = " + str(D["unc_diff"]), size=36)
        f.move_to([0, -1.8, 0])
        fn = T("2 × (gap between orange points) × (gap between blue points)", size=22, color=MUTED)
        fn.next_to(f, DOWN, buff=0.25)
        self.say("line_uncross")
        self.play(ReplacementTransform(cr, st), run_time=1.0)
        self.play(FadeIn(stt), run_time=0.5)
        upto(self, "line_uncross", "In general")
        self.play(FadeIn(f), run_time=0.8)
        self.play(FadeIn(fn), run_time=0.5)
        self.sync()

        concl = bullets(["a crossing can always be removed, and it lowers the cost",
                         "so the best matching has no crossing: it is the sorted one",
                         "the same for every power p > 1;",
                         "for p = 1, sorting is still a best matching (maybe not the only one)"], size=26)
        concl.move_to([0, -1.9, 0])
        self.say("line_conclude")
        self.play(FadeOut(f), FadeOut(fn), run_time=0.5)
        for k, it in enumerate(concl):
            if k == 2:
                upto(self, "line_conclude", "A similar argument")
            if k == 3:
                upto(self, "line_conclude", "For p equal")
            self.play(FadeIn(it, shift=0.1 * UP), run_time=0.5)
            self.hold(0.6)
        self.sync()

        # continuous distributions
        h3 = self.section("2.3", "Continuous distributions")
        nl3 = NumberLine1(-1, 10, -6.0, 5.0, y=1.0, ticks=range(0, 10, 2))
        ma, sa, mb, sb = 2.5, 0.9, 6.0, 1.4
        da = bell(nl3, ma, sa, SRC, scale=2.0)
        db = bell(nl3, mb, sb, TGT, scale=2.0, down=True)
        CP = Plane(-1, 10, 0, 1, -6.0, 5.0, -3.4, -1.3)
        xs = np.linspace(-1, 10, 200)
        from scipy.stats import norm as _norm
        Fa, Fb = _norm.cdf(xs, ma, sa), _norm.cdf(xs, mb, sb)
        ca = CP.curve(xs, Fa, color=SRC, sw=4)
        cb = CP.curve(xs, Fb, color=TGT, sw=4)
        cax = plot_axes(CP, yticks=[(0, "0"), (0.5, "½"), (1, "1")], size=20)
        cyl = T("F(s): fraction of mass to the left of s   (G: the same for ν)", size=22, color=MUTED).next_to(CP.p(-1, 1), UP, buff=0.1)
        cyl.align_to(CP.p(-1, 1), LEFT)
        links, arrs = VGroup(), VGroup()
        for q in (0.25, 0.5, 0.75):
            xa_, xb_ = _norm.ppf(q, ma, sa), _norm.ppf(q, mb, sb)
            links.add(DashedLine(CP.p(xa_, q), CP.p(xb_, q), color=PLAN, stroke_width=3))
            links.add(T({0.25: "¼", 0.5: "½", 0.75: "¾"}[q], size=20, color=PLAN).next_to(CP.p(xb_, q), RIGHT, buff=0.1))
            arrs.add(Arrow(nl3.x(xa_) + 0.15 * UP, nl3.x(xb_) + 0.15 * DOWN, buff=0, color=PLAN, stroke_width=4,
                           tip_length=0.16, max_tip_length_to_length_ratio=0.2))
        self.say("line_cdf")
        self.clear_all(keep=(h2,))
        self.play(FadeOut(h2), FadeIn(h3), run_time=0.5)
        self.play(Create(nl3.axis), FadeIn(da), FadeIn(db), run_time=0.8)
        upto(self, "line_cdf", "The rank")
        self.play(FadeIn(cax), FadeIn(cyl), Create(ca), Create(cb), run_time=1.2)
        upto(self, "line_cdf", "Matching by rank")
        self.play(Create(links), run_time=1.0)
        self.play(LaggedStart(*[GrowArrow(a) for a in arrs], lag_ratio=0.3), run_time=1.0)
        self.sync()

        strip = cost_strip([(f"sorting 256 numbers: about {int(round(D['ml_sort'], -3)):,} comparisons".replace(",", " "),
                             D["ml_sort"], PLAN),
                            (f"general transport: about {sci(D['ml_n3'])} operations", D["ml_n3"], COST)],
                           left=-6.0, width=7.0, y0=0.6, kmax=13)
        cap = T("sorting n numbers: about n log n steps", size=28, color=PLAN).move_to([0, 2.0, 0])
        self.say("line_fast")
        self.clear_all(keep=(h3,))
        self.play(FadeIn(cap), run_time=0.5)
        for r in strip:
            self.play(GrowFromEdge(r[0], LEFT), FadeIn(r[1]), run_time=0.7)
        self.sync()

        # the plane
        h4 = self.section("2.4", "No sorting in the plane")
        P = Plane(-0.5, 1.5, -0.5, 3.5, -5.6, -3.4, -2.6, 1.8)
        A, B = np.array(D["e2_a"]), np.array(D["e2_b"])
        da_, db_ = dots(P, A, SRC, r=0.11), dots(P, B, TGT, r=0.11)
        la = VGroup(*[T(f"({int(p[0])}, {int(p[1])})", size=22, color=SRC).next_to(d, LEFT if p[0] == 0 else RIGHT,
                                                                                    buff=0.12) for p, d in zip(A, da_)])
        lb = VGroup(*[T(f"({int(p[0])}, {int(p[1])})", size=22, color=TGT).next_to(d, RIGHT if p[0] == 1 else LEFT,
                                                                                    buff=0.12) for p, d in zip(B, db_)])
        bad = VGroup(link(P, A[0], B[1], color=BAD), link(P, A[1], B[0], color=BAD))
        badt = T(f"sorted by first coordinate: average {num(D['e2_sortfirst'])}", size=24, color=BAD)
        good = VGroup(link(P, A[0], B[0]), link(P, A[1], B[1]))
        goodt = T(f"straight matching: average {num(D['e2_w2sq'])}", size=24, color=PLAN)
        by_x_a, by_x_b = A[np.argsort(A[:, 0])], B[np.argsort(B[:, 0])]
        c_sorted = float(np.mean(np.sum((by_x_a - by_x_b) ** 2, axis=1)))
        c_bad = float(np.mean([np.sum((A[0] - B[1]) ** 2), np.sum((A[1] - B[0]) ** 2)]))
        c_good = float(np.mean([np.sum((A[0] - B[0]) ** 2), np.sum((A[1] - B[1]) ** 2)]))
        claim(self, "line_2d: the red pairs are sorted by first coordinate (average 9), the green ones cost 1, the best",
              (c_sorted, c_bad, c_good), c_sorted == c_bad == D["e2_sortfirst"] and c_good == D["e2_w2sq"]
              and c_good < c_bad)
        txt = VGroup(badt, goodt).arrange(DOWN, buff=0.3, aligned_edge=LEFT).move_to([0.6, 2.3, 0])
        self.say("line_2d")
        self.clear_all(keep=(h3,))
        self.play(FadeOut(h3), FadeIn(h4), run_time=0.5)
        self.play(FadeIn(da_), FadeIn(db_), FadeIn(la), FadeIn(lb), run_time=0.8)
        upto(self, "line_2d", "Sorting both")
        self.play(LaggedStart(*[GrowArrow(a) for a in bad], lag_ratio=0.3), run_time=1.0)
        self.play(FadeIn(badt), run_time=0.5)
        upto(self, "line_2d", "But the straight")
        self.play(LaggedStart(*[GrowArrow(a) for a in good], lag_ratio=0.3), run_time=1.0)
        self.play(FadeIn(goodt), run_time=0.5)
        self.sync()

        ok = tag("sorted by second coordinate: average 1", GOOD, size=22).move_to([-4.5, -3.3, 0])
        P2 = Plane(-3.5, 0.5, -0.5, 1.5, 0.6, 4.6, -2.2, -0.2)
        A2, B2 = np.array([[0, 0], [-3, 1]]), np.array([[0, 1], [-3, 0]])
        da2, db2 = dots(P2, A2, SRC, r=0.11), dots(P2, B2, TGT, r=0.11)
        la2 = VGroup(*[T(f"({int(p[0])}, {int(p[1])})".replace("-", "−"), size=22, color=SRC).next_to(d, DOWN if p[1] == 0 else UP, buff=0.12)
                       for p, d in zip(A2, da2)])
        lb2 = VGroup(*[T(f"({int(p[0])}, {int(p[1])})".replace("-", "−"), size=22, color=TGT).next_to(d, UP if p[1] == 1 else DOWN, buff=0.12)
                       for p, d in zip(B2, db2)])
        # sorted by second coordinate: orange (0, 0) with blue (-3, 0); orange (-3, 1) with blue (0, 1)
        bad2 = VGroup(link(P2, A2[0], B2[1], color=BAD), link(P2, A2[1], B2[0], color=BAD))
        turn = T("a quarter turn later", size=24, color=MUTED).move_to([2.6, 0.5, 0])
        bt2 = T("sorted by second coordinate: average 9", size=24, color=BAD).move_to([2.6, -2.9, 0])
        every = T("in the plane, sorting along an axis cannot give the best matching", size=26, color=ACC)
        every.move_to([0.6, -3.45, 0])
        self.say("line_2d_lesson")
        self.play(FadeIn(ok), run_time=0.5)
        upto(self, "line_2d_lesson", "But turn")
        self.play(FadeIn(turn), FadeIn(da2), FadeIn(db2), FadeIn(la2), FadeIn(lb2), run_time=0.8)
        self.play(LaggedStart(*[GrowArrow(a) for a in bad2], lag_ratio=0.3), run_time=1.0)
        self.play(FadeIn(bt2), run_time=0.5)
        upto(self, "line_2d_lesson", "In the plane, the best")
        self.play(FadeOut(ok), run_time=0.3)
        self.play(FadeIn(every), run_time=0.6)
        self.sync()

        recap(self, "line_recap", ["On a line: sort both lists and match by rank.",
                                    "This is the best plan, found in about n log n steps.",
                                    "Continuous distributions: rank = fraction of mass to the left.",
                                    "In two or more dimensions: no such shortcut."])
        self.end()


# ================================================================== S05
SP = Plane(-1.5, 3.5, -1.5, 3.5, -6.5, -0.5, -3.2, 2.8)      # the plane of chapter 3 (scale 1.2)
TH = np.array(D["s3_theta"])
TH_DEG = float(np.degrees(np.arctan2(TH[1], TH[0])))


def axes2(P, color=DIM):
    return VGroup(Arrow(P.p(P.x0, 0), P.p(P.x1, 0), buff=0, color=color, stroke_width=2, tip_length=0.15),
                  Arrow(P.p(0, P.y0), P.p(0, P.y1), buff=0, color=color, stroke_width=2, tip_length=0.15))


class S05_Project(RScene):
    def construct(self):
        head = chapter_card(self, 3, "Slicing a distribution", "sl_title", header=("3.1", "Projecting onto a direction"))
        P = SP
        ax = axes2(P)
        circ = Circle(radius=P.sx(1.0), color=DIR, stroke_width=2, stroke_opacity=0.6).move_to(P.p(0, 0))
        th = theta_arrow(P, TH_DEG)
        tl = T("θ", size=30, color=DIR, weight=BOLD).next_to(th.get_end(), UR, buff=0.05)
        arc = Arc(radius=0.45, start_angle=0, angle=np.radians(TH_DEG), color=ACC, stroke_width=3).move_to(
            P.p(0, 0), aligned_edge=DL).shift(0 * RIGHT)
        arc = Arc(radius=0.45, start_angle=0, angle=np.radians(TH_DEG), arc_center=P.p(0, 0), color=ACC, stroke_width=3)
        phl = T("φ", size=26, color=ACC).move_to(P.p(0, 0) + 0.7 * np.array([np.cos(np.radians(TH_DEG / 2)),
                                                                          np.sin(np.radians(TH_DEG / 2)), 0]))
        f1 = M(r"\theta = (\cos\varphi,\ \sin\varphi)", size=38, color=DIR).move_to([3.4, 2.2, 0])
        f1b = T("an arrow of length 1", size=24, color=MUTED).next_to(f1, DOWN, buff=0.2)
        cl = T("all directions: the circle of radius 1", size=24, color=DIR).next_to(f1b, DOWN, buff=0.35)
        self.say("sl_dir")
        self.play(FadeIn(ax), run_time=0.5)
        self.play(GrowArrow(th), FadeIn(tl), run_time=0.7)
        self.play(Create(arc), FadeIn(phl), FadeIn(f1), FadeIn(f1b), run_time=0.8)
        upto(self, "sl_dir", "All the directions")
        self.play(Create(circ), FadeIn(cl), run_time=0.8)
        self.sync()

        x = np.array([2.0, 1.0])
        xd = Dot(P.p(*x), radius=0.1, color=WHITE_PT)
        xl = T("x", size=28, color=WHITE_PT).next_to(xd, RIGHT, buff=0.1)
        ln = dir_line(P, TH_DEG)
        f2 = M(r"\langle \theta, x \rangle = \theta_1 x_1 + \theta_2 x_2", size=38).move_to([3.4, 0.4, 0])
        f2b = T("multiply the coordinates pairwise, and add", size=24, color=MUTED).next_to(f2, DOWN, buff=0.2)
        self.say("sl_dot")
        self.play(FadeOut(cl), Create(ln), run_time=0.7)
        self.play(FadeIn(xd), FadeIn(xl), run_time=0.5)
        upto(self, "sl_dot", "take the dot")
        self.play(FadeIn(f2), FadeIn(f2b), run_time=0.8)
        upto(self, "sl_dot", "is the coordinate")
        fx, dx = feet(P, [x], TH_DEG, WHITE_PT)
        self.play(Create(dx), FadeIn(fx), run_time=0.8)
        self.sync()

        y = np.array([1.0, 3.0])
        yd = Dot(P.p(*y), radius=0.1, color=WHITE_PT)
        fy, dy = feet(P, [y], TH_DEG, WHITE_PT)
        o = Dot(P.p(0, 0), radius=0.08, color=WHITE_PT)
        cx = outlined(T("2", size=26, color=ACC)).next_to(fx[0], DR, buff=0.08)
        cy = outlined(T("3", size=26, color=ACC)).next_to(fy[0], DR, buff=0.08)
        co = outlined(T("0", size=26, color=ACC)).next_to(o, DR, buff=0.08)
        ex = VGroup(M(r"\theta = (\tfrac35,\ \tfrac45)", size=34, color=DIR),
                    M(r"\langle \theta, (2,1) \rangle = \tfrac35 \cdot 2 + \tfrac45 \cdot 1 = 2", size=32),
                    M(r"\langle \theta, (1,3) \rangle = 3, \qquad \langle \theta, (0,0) \rangle = 0", size=32))
        ex.arrange(DOWN, buff=0.25, aligned_edge=LEFT).move_to([3.5, -1.8, 0])
        self.say("sl_dot_ex")
        self.play(FadeIn(ex[0]), run_time=0.5)
        upto(self, "sl_dot_ex", "The point (2, 1)")
        self.play(FadeIn(ex[1]), FadeIn(cx), run_time=0.7)
        upto(self, "sl_dot_ex", "The point (1, 3)")
        self.play(FadeIn(yd), Create(dy), FadeIn(fy), FadeIn(cy), run_time=0.8)
        upto(self, "sl_dot_ex", "and the origin")
        self.play(FadeIn(ex[2]), FadeIn(o), FadeIn(co), run_time=0.6)
        self.sync()

        ra = VGroup(right_angle(P, foot_pt(x, TH_DEG), TH_DEG, x), right_angle(P, foot_pt(y, TH_DEG), TH_DEG, y))
        op = M(r"p_\theta(x) = \langle \theta, x \rangle", size=38, color=DIR)
        opl = T("the slicing operator", size=24, color=MUTED)
        g = VGroup(op, opl).arrange(DOWN, buff=0.2).move_to([3.4, 0.4, 0])
        self.say("sl_dot_geo")
        self.play(Create(ra), run_time=0.6)
        self.caption("drop a perpendicular: the foot sits at the dot product")
        upto(self, "sl_dot_geo", "The notes call")
        self.play(FadeOut(VGroup(f2, f2b)), FadeIn(g), run_time=0.7)
        self.sync()

        fd = M(r"\langle \theta, x \rangle = \theta_1 x_1 + \theta_2 x_2 + \dots + \theta_d x_d", size=34)
        fs = M(r"|\theta| = 1:\ \theta \text{ is on the sphere of radius 1}", size=32, color=DIR)
        fdg = VGroup(fd, fs).arrange(DOWN, buff=0.3).move_to([3.3, -1.8, 0])
        fit(fdg, 6.4)
        self.say("sl_dims")
        self.play(FadeOut(ex), run_time=0.5)
        self.play(FadeIn(fd), run_time=0.6)
        self.play(FadeIn(fs), run_time=0.6)
        self.end()


# ================================================================== S06
S3X = np.array(D["s3_X"])


class S06_Slice(RScene):
    def construct(self):
        head = self.section("3.2", "The slice of a distribution")
        P = SP
        ax = axes2(P)
        pts = dots(P, S3X, SRC, r=0.11)
        thirds = VGroup(*[T("⅓", size=22, color=SRC).next_to(d, UL, buff=0.04) for d in pts])
        ln = dir_line(P, TH_DEG)
        fs, ds = feet(P, S3X, TH_DEG, SRC)
        nl = NumberLine1(-3, 4, 0.8, 6.6, y=1.3, ticks=range(-3, 5))
        bars = nl.bars(D["s3_proj"], [1 / 3] * 3, SRC, scale=2.4)
        claim(self, "sl_cloud: the bars sit at the dot products of the drawn points with theta = (3/5, 4/5)",
              (S3X @ TH).round(3).tolist(), np.allclose(D["s3_proj"], S3X @ TH, atol=1e-6)
              and np.allclose(S3X @ TH, [0, 2, 3]))
        bl = T("slice along θ = (⅗, ⅘)", size=24, color=SRC).next_to(nl.line, UP, buff=1.1)
        self.say("sl_cloud")
        self.play(FadeIn(head), FadeIn(ax), run_time=0.5)
        self.play(FadeIn(pts), FadeIn(thirds), run_time=0.7)
        upto(self, "sl_cloud", "Along the same theta")
        self.play(Create(ln), Create(ds), FadeIn(fs), run_time=1.0)
        upto(self, "sl_cloud", "The slice of")
        self.play(FadeIn(nl.axis), FadeIn(bl), run_time=0.5)
        self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.3), run_time=1.0)
        self.sync()

        T2 = np.array(D["s3_theta2"])
        d2 = float(np.degrees(np.arctan2(T2[1], T2[0])))
        seg = DashedLine(P.p(*S3X[0]), P.p(*S3X[1]), color=MUTED, stroke_width=2)
        ln2 = dir_line(P, d2, color=DIR)
        fs2, ds2 = feet(P, S3X, d2, SRC)
        nl2 = NumberLine1(-3, 4, 0.8, 6.6, y=-1.8, ticks=range(-3, 5))
        p2 = D["s3_proj2"]
        claim(self, "sl_weights: along the perpendicular direction two drawn points meet at 0, the third at -root 5",
              (S3X @ unit(d2)).round(3).tolist(), np.allclose(p2, S3X @ unit(d2), atol=1e-5)
              and np.allclose(sorted(S3X @ unit(d2)), [-np.sqrt(5), 0, 0], atol=1e-5))
        bars2 = VGroup(nl2.bars([0.0], [2 / 3], SRC, scale=2.4), nl2.bars([p2[2]], [1 / 3], SRC, scale=2.4))
        w23 = T("⅔", size=22, color=SRC).next_to(bars2[0], RIGHT, buff=0.08)
        w13 = T("⅓", size=22, color=SRC).next_to(bars2[1], RIGHT, buff=0.08)
        sq5 = T("−√5 ≈ −2.24", size=22, color=ACC).next_to(nl2.x(p2[2]), UP, buff=1.0)
        bl2 = T("slice along a perpendicular direction", size=24, color=SRC).next_to(nl2.line, UP, buff=1.75)
        self.say("sl_weights")
        upto(self, "sl_weights", "Take the direction")
        self.play(Create(seg), run_time=0.5)
        self.play(Create(ln2), Create(ds2), FadeIn(fs2), run_time=1.0)
        self.play(FadeIn(nl2.axis), FadeIn(bl2), run_time=0.5)
        upto(self, "sl_weights", "That slice")
        self.play(GrowFromEdge(bars2[0], DOWN), GrowFromEdge(bars2[1], DOWN), FadeIn(w23), FadeIn(w13), FadeIn(sq5),
                  run_time=0.8)
        self.sync()

        fp = M(r"\mu^\theta = (p_\theta)_\sharp\, \mu", size=44, color=SRC)
        fpl = para(["push-forward: push every piece of mass", "of μ through the map p_θ"], size=24, color=MUTED)
        g = VGroup(fp, fpl).arrange(DOWN, buff=0.25).move_to([3.4, 1.0, 0])
        self.say("sl_push")
        self.play(FadeOut(VGroup(seg, ln2, ds2, fs2, nl2.axis, bars2, w23, w13, sq5, bl2, nl.axis, bars, bl)),
                  run_time=0.6)
        self.play(FadeIn(fp), run_time=0.7)
        self.play(FadeIn(fpl), run_time=0.6)
        upto(self, "sl_push", "It is a distribution")
        self.caption("μ^θ: a distribution on the line", color=SRC)
        self.sync()

        fr = para(["X: a random point drawn from μ", "⟨θ, X⟩: a random number", "its distribution is μ^θ"],
                  size=26).move_to([3.4, -1.6, 0])
        self.say("sl_random")
        self.reveal_list = None
        for i, r in enumerate(fr):
            self.play(FadeIn(r, shift=0.1 * UP), run_time=0.6)
            self.hold(1.2)
        self.sync()

        h2 = self.section("3.3", "Averages over a slice")
        f1 = para(["formula 1:", "average of g over μ^θ", "  = average of g(⟨θ, x⟩) over μ"], size=26)
        f1[0].set_color(ACC)
        f1s = M(r"\mathbb{E}_{\mu^\theta}[g] = \mathbb{E}_{\mu}\big[g(\langle \theta, X \rangle)\big]", size=36)
        eav = T("E = average", size=24, color=MUTED)
        f1m = para(["g(s) = s: mean of the slice", "= coordinate of the mean"], size=26, color=ACC)
        g1 = VGroup(f1, f1s, eav, f1m).arrange(DOWN, buff=0.3, aligned_edge=LEFT).move_to([3.3, 0.3, 0])
        fit(g1, 6.6)
        self.say("sl_change")
        self.clear_all(keep=(head, ax, pts, thirds, ln, fs, ds))
        self.play(FadeOut(head), FadeIn(h2), run_time=0.5)
        self.play(FadeIn(f1), run_time=0.8)
        self.play(FadeIn(f1s), FadeIn(eav), run_time=0.8)
        upto(self, "sl_change", "With g of s")
        self.play(FadeIn(f1m), run_time=0.6)
        self.sync()

        mean = np.array(D["s3_mean"])
        claim(self, "sl_mean_ex: the mean of the drawn cloud is (1, 4/3) and its coordinate 5/3 is the slice mean",
              (mean.round(3).tolist(), round(float(mean @ TH), 4)), np.allclose(mean, S3X.mean(axis=0))
              and abs(mean @ TH - 5 / 3) < 1e-6 and abs(np.mean(S3X @ TH) - 5 / 3) < 1e-6)
        mx = Cross(stroke_color=WHITE_PT, stroke_width=4, scale_factor=0.13).move_to(P.p(*mean))
        ml = T("mean (1, 4/3)", size=22, color=WHITE_PT).next_to(mx, LEFT, buff=0.15)
        fm, dm = feet(P, [mean], TH_DEG, WHITE_PT)
        chk = VGroup(M(r"\langle \theta, (1, \tfrac43) \rangle = \frac35 + \frac45 \cdot \frac43 = \frac53", size=32),
                     M(r"\text{slice: } \frac{0 + 2 + 3}{3} = \frac53 \ \checkmark", size=32, color=GOOD))
        chk.arrange(DOWN, buff=0.2, aligned_edge=LEFT).move_to([3.3, -2.6, 0])
        self.say("sl_mean_ex")
        self.play(FadeIn(mx), FadeIn(ml), run_time=0.6)
        upto(self, "sl_mean_ex", "Its coordinate")
        self.play(Create(dm), FadeIn(fm), FadeIn(chk[0]), run_time=0.8)
        upto(self, "sl_mean_ex", "And the mean")
        self.play(FadeIn(chk[1]), run_time=0.6)
        self.end()


# ================================================================== S07
class S07_Radon(RScene):
    def construct(self):
        head = self.section("3.4", "Gaussians, densities and the scanner")
        nl0 = NumberLine1(-4, 4, 1.2, 6.6, y=0.9, ticks=[0])
        b0 = bell(nl0, 0, 1, INK, scale=2.6)
        sdl = DoubleArrow(nl0.x(0) + 0.5 * UP, nl0.x(1) + 0.5 * UP, buff=0, color=ACC, stroke_width=3, tip_length=0.12)
        sdt = T("standard deviation (spread)", size=22, color=ACC).next_to(nl0.line, UP, buff=1.45)
        mt = T("mean", size=22, color=MUTED).next_to(nl0.x(0), DOWN, buff=0.45)
        P = Plane(-4, 4, -4, 4, -6.6, -0.6, -3.1, 2.9)
        blob = ellipse_contours(P, (0, 0), 2.0, 1.0, color=SRC, levels=(0.6, 1.2, 1.8))
        bt = para(["a Gaussian blob: elliptic contours;", "its spread depends on the direction"], size=24)
        bt.move_to([3.6, -1.5, 0])
        self.say("sl_gauss")
        self.play(FadeIn(head), run_time=0.5)
        self.play(FadeIn(nl0.axis), FadeIn(b0), run_time=0.8)
        self.play(GrowFromCenter(sdl), FadeIn(sdt), FadeIn(mt), run_time=0.7)
        upto(self, "sl_gauss", "In the plane")
        self.play(Create(blob), run_time=1.0)
        self.play(FadeIn(bt), run_time=0.6)
        self.sync()

        def gslice(deg):
            s = float(np.sqrt(4 * np.cos(np.radians(deg)) ** 2 + np.sin(np.radians(deg)) ** 2))
            ln = dir_line(P, deg)
            b = bell(nl0, 0, s, SRC, scale=2.6)
            t = T(f"angle {deg}°: spread {num(s)}", size=26, color=SRC).move_to([3.7, -0.6, 0])
            return VGroup(ln, b, t)

        fv = M(r"\text{variance} = 4\cos^2\varphi + \sin^2\varphi", size=34).move_to([3.7, -1.8, 0])
        cov = np.diag(np.array(D["g_sd_axes"]) ** 2)        # the drawn blob: spreads 2 and 1 along the axes
        s45 = float(np.sqrt(unit(45) @ cov @ unit(45)))
        claim(self, "sl_gauss_slice: the slice of the drawn blob at 45 degrees has spread 1.58", round(s45, 3),
              abs(s45 - D["g_sd_45"]) < 1e-4 and num(s45) == "1.58")
        self.say("sl_gauss_slice")
        self.play(FadeOut(VGroup(b0, sdl, sdt, mt, bt)), run_time=0.5)
        cur = gslice(0)
        self.play(Create(cur[0]), FadeIn(cur[1]), FadeIn(cur[2]), run_time=0.8)
        upto(self, "sl_gauss_slice", "The coordinate along")
        self.play(FadeIn(fv), run_time=0.6)
        for deg, ph in ((90, "1 along the second"), (45, "and about 1.58")):
            upto(self, "sl_gauss_slice", ph, lead=1.0)
            new = gslice(deg)
            self.play(ReplacementTransform(cur, new), run_time=1.0)
            cur = new
            self.hold(0.8)
        self.sync()

        disk = Circle(radius=P.sx(2.0), color=SRC, fill_color=SRC, fill_opacity=0.3, stroke_width=3).move_to(P.p(0, 0))
        chords = VGroup(*[Line(P.p(s, -np.sqrt(4 - s * s)), P.p(s, np.sqrt(4 - s * s)), color=SRC, stroke_width=2,
                               stroke_opacity=0.8) for s in (-1.5, -0.75, 0, 0.75, 1.5)])
        lnd = dir_line(P, 0)
        xs = np.linspace(-2, 2, 120)
        nl1 = NumberLine1(-4, 4, 0.8, 6.6, y=0.6, ticks=[-2, 0, 2])
        half = nl1.density(xs, np.sqrt(np.maximum(4 - xs ** 2, 0)) / (2 * np.pi), SRC, scale=5.0)
        dt = para(["slice at s: all the mass on the chord", "perpendicular to θ at s", "a half ellipse, the same in every direction"], size=24)
        dt.move_to([3.7, -1.6, 0])
        self.say("sl_density")
        self.play(FadeOut(VGroup(blob, cur, fv, nl0.axis)), run_time=0.6)
        self.play(FadeIn(disk), Create(lnd), run_time=0.7)
        upto(self, "sl_density", "at the point with coordinate")
        self.play(Create(chords), FadeIn(dt[0]), FadeIn(dt[1]), run_time=1.0)
        upto(self, "sl_density", "So the slice density")
        self.play(FadeIn(nl1.axis), FadeIn(half), FadeIn(dt[2]), run_time=0.8)
        self.play(Rotate(VGroup(lnd, chords), angle=PI / 3, about_point=P.p(0, 0)), run_time=1.5)
        self.sync()

        ring = Circle(radius=2.1, color=DIM, stroke_width=6).move_to([-3.4, -0.2, 0])
        body = Ellipse(width=2.2, height=1.5, color=SRC, fill_color=SRC, fill_opacity=0.35).move_to(ring)
        organ = Circle(radius=0.3, color=SRC, fill_color=SRC, fill_opacity=0.7, stroke_width=0).move_to(ring).shift(0.4 * RIGHT)
        rays = VGroup(*[Line(ring.get_center() + [-2.0, k * 0.3, 0], ring.get_center() + [2.0, k * 0.3, 0],
                             color=ACC, stroke_width=1.5, stroke_opacity=0.7) for k in range(-4, 5)])
        rays.rotate(np.radians(30), about_point=ring.get_center())
        rt1 = para(["Radon transform:", "the family of all slices"], size=24)
        rt2 = para(["CT scanner (slide 8):", "X-rays measure the total density", "along many lines; the body is",
                    "rebuilt from these slices"], size=24)
        rt = VGroup(rt1, rt2).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        rt1[0].set_color(ACC)
        rt2[0].set_color(ACC)
        rt = VGroup(*rt1, *rt2)
        VGroup(rt1, rt2).move_to([3.4, 0.0, 0])
        self.say("sl_radon")
        self.play(FadeOut(VGroup(disk, chords, lnd, nl1.axis, half, dt)), run_time=0.6)
        self.play(FadeIn(rt[:2]), run_time=0.6)
        upto(self, "sl_radon", "It is the mathematics")
        self.play(Create(ring), FadeIn(body), FadeIn(organ), run_time=0.8)
        self.play(Create(rays), FadeIn(rt[2:]), run_time=1.0)
        self.play(Rotate(rays, angle=PI / 2, about_point=ring.get_center()), run_time=2.0)
        self.sync()

        allsl = boxed(T("all the slices together determine the distribution  (proved in chapter 5)", size=28,
                        color=ACC), color=ACC)
        allsl.to_edge(DOWN, buff=0.5)
        self.say("sl_radon_claim")
        self.play(FadeIn(allsl, shift=0.1 * UP), run_time=0.7)
        self.sync()

        h2 = self.section("3.5", "Two rules")
        P2 = Plane(-1.5, 4.0, -1.5, 3.5, -6.6, -0.6, -2.9, 2.6)
        X0 = S3X
        z = np.array([1.5, -0.5])
        p0 = dots(P2, X0, SRC, r=0.1)
        p1 = dots(P2, X0 + z, SRC, r=0.1, opacity=0.5)
        za = link(P2, X0[2], X0[2] + z, color=WHITE_PT, sw=3)
        zl = T("z", size=26, color=WHITE_PT).next_to(za, UP, buff=0.05)
        ln = dir_line(P2, TH_DEG)
        nl = NumberLine1(-2, 5, 0.8, 6.6, y=0.8, ticks=range(-2, 6))
        pr0 = np.array(D["s3_proj"])
        sh_ = float(TH @ z)
        b0_ = nl.bars(pr0, [1 / 3] * 3, SRC, scale=2.2)
        b1_ = nl.bars(pr0 + sh_, [1 / 3] * 3, SRC, scale=2.2).set_fill(opacity=0.45)
        st = T(f"every slice moves by ⟨θ, z⟩ = {num(sh_)}", size=26, color=ACC).move_to([3.7, -0.6, 0])
        self.say("sl_shift")
        self.clear_all()
        self.play(FadeIn(h2), FadeIn(p0), Create(ln), FadeIn(nl.axis), FadeIn(b0_), run_time=0.8)
        self.play(GrowArrow(za), FadeIn(zl), FadeIn(p1), run_time=0.8)
        self.play(TransformFromCopy(b0_, b1_), run_time=0.9)
        self.play(FadeIn(st), run_time=0.5)
        self.sync()

        nl3 = NumberLine1(-2, 7, 0.8, 6.6, y=-2.0, ticks=range(-2, 8))
        b2_ = nl3.bars(2 * pr0, [1 / 3] * 3, SRC, scale=2.2)
        s2 = T("using 2θ: the slice is stretched by 2", size=24, color=SRC).next_to(nl3.line, UP, buff=0.95)
        s3 = T("to measure all slices on a common scale: directions have length 1", size=24, color=ACC).move_to([1.2, -3.45, 0])
        self.say("sl_stretch")
        self.play(FadeOut(VGroup(p1, za, zl, b1_, st)), run_time=0.5)
        self.play(FadeIn(nl3.axis), TransformFromCopy(b0_, b2_), FadeIn(s2), run_time=1.0)
        upto(self, "sl_stretch", "So, to measure")
        self.play(FadeIn(s3), run_time=0.6)
        self.sync()

        recap(self, "sl_recap", ["A direction θ: an arrow of length 1.",
                                  "The coordinate along θ: the dot product ⟨θ, x⟩.",
                                  "The slice μ^θ carries each piece of mass to its coordinate.",
                                  "Mean of the slice = coordinate of the mean.",
                                  "Slices of Gaussians are Gaussians; all slices = the Radon transform."])
        self.end()
