"""Part 1 of the Lecture 6 film: dynamic optimal transport (scenes S00 to S14).
Every number on screen comes from data/l6.json or a data/*.npz file (data/compute.py).
1-D pictures: space across, time up (t = 0 at the bottom, t = 1 at the top)."""

from common import *

D = load_json("l6.json")
NORM_Q = np.array([-1.2816, -0.8416, -0.5244, -0.2533, 0.0, 0.2533, 0.5244, 0.8416, 1.2816])  # deciles of N(0, 1)


def f2(x):
    return f"{x:.2f}"


def toy_cloud(k, center=ORIGIN, scale=0.62, color=None):
    """The 2-D toy cloud of the flow-matching flow at frame k (0..40, float), as one image; orange at the
    start, blue at the end, green in between."""
    z = load_npz("toy2d.npz")
    c = z["cloud"]
    k = float(np.clip(k, 0, len(c) - 1))
    i = int(min(np.floor(k), len(c) - 2))
    pts = (1 - (k - i)) * c[i] + (k - i) * c[i + 1]
    col = color or (SRC if k < 0.5 else TGT if k > len(c) - 1.5 else FLOW)
    return scatter_image(pts, center, scale, color=col, half_extent=4.6, dot=2, alpha=0.6)


def bell_pair(P, scale=2.2):
    """Orange alpha_0 = N(0,1) hanging below the line t = 0 and blue alpha_1 = N(4, 2^2) above t = 1."""
    xs = np.linspace(P.x0, P.x1, 300)
    a0 = P.density(xs, gauss(xs, 0, 1), 0, scale, SRC, down=True)
    a1 = P.density(xs, gauss(xs, 4, 2), 1, scale, TGT)
    return a0, a1


def space_time(P, ticks=(-2, 0, 2, 4, 6, 8)):
    """Frame of a space-time diagram: the lines t = 0 and t = 1 and the labels."""
    l0 = axis_line(P, 0, ticks)
    l1 = P.hline(1)
    t0 = T("t = 0", size=22, color=MUTED).next_to(P.p(P.x0, 0), LEFT, buff=0.2)
    t1 = T("t = 1", size=22, color=MUTED).next_to(P.p(P.x0, 1), LEFT, buff=0.2)
    return VGroup(l0, l1, t0, t1)


# ================================================================== S00
class S00_Intro(RScene):
    def construct(self):
        sup = T("Optimal Transport for Machine Learning  ·  Lecture 6", size=28, color=MUTED)
        t1 = T("Dynamic optimal transport", size=58, weight=BOLD)
        t2 = T("and flow matching", size=58, weight=BOLD)
        title = VGroup(sup, t1, t2).arrange(DOWN, buff=0.3)
        self.say("intro_hello")
        self.play(FadeIn(sup), run_time=0.8)
        self.play(FadeIn(t1, shift=0.2 * UP), FadeIn(t2, shift=0.2 * UP), run_time=1.0)
        self.sync()

        book = boxed(para(["Course book", "Optimal Transport for Machine Learners", "chapters 14, 16 (and 12)"],
                          size=26), color=DIM)
        book[1][0].set_color(ACC)
        sheet = boxed(para(["Exercise sheet", "Flow matching and", "dynamic optimal transport"], size=26),
                      color=DIM)
        sheet[1][0].set_color(ACC)
        cards = VGroup(book, sheet).arrange(RIGHT, buff=0.8).shift(0.6 * DOWN)
        self.say("intro_source")
        self.play(FadeOut(sup), VGroup(t1, t2).animate.scale(0.6).to_edge(UP, buff=0.5), run_time=0.9)
        title.remove(sup)
        self.play(FadeIn(book, shift=0.1 * UP), run_time=0.7)
        self.hold(2.5)
        self.play(FadeIn(sheet, shift=0.1 * UP), run_time=0.7)
        self.sync()

        # static transport: arrows from start to end, nothing in between
        P = Plane(-4, 10, 0, 1, -5.0, 5.4, -2.4, 1.3)
        a0, a1 = bell_pair(P)
        frame = space_time(P)
        arrows = VGroup(*[Arrow(P.p(z, 0), P.p(4 + 2 * z, 1), buff=0.05, color=PAIR, stroke_width=3,
                                max_tip_length_to_length_ratio=0.06) for z in NORM_Q])
        cap_static = T("static: where each bit of mass ends up", size=28, color=INK).to_edge(DOWN, buff=0.35)
        self.say("intro_static")
        self.play(FadeOut(cards), FadeIn(frame), FadeIn(a0), FadeIn(a1), run_time=0.9)
        self.play(LaggedStart(*[GrowArrow(a) for a in arrows], lag_ratio=0.12), run_time=1.6)
        self.play(FadeIn(cap_static), run_time=0.5)
        self.sync()

        # dynamic: the bell climbs; trajectories are drawn as it goes
        tt = ValueTracker(0.0)
        xs = np.linspace(P.x0, P.x1, 300)
        moving = always_redraw(lambda: P.density(xs, gauss(xs, 4 * tt.get_value(), 1 + tt.get_value()),
                                                 tt.get_value(), 2.2, FLOW, fill=0.25))
        trails = VGroup(*[always_redraw(lambda z=z: Line(P.p(z, 0), P.p(z + tt.get_value() * (4 + z),
                                                                        tt.get_value()), color=FLOW,
                                                         stroke_width=3)) for z in NORM_Q])
        cap_dyn = T("dynamic: how it travels", size=28, color=FLOW).to_edge(DOWN, buff=0.35)
        self.say("intro_motion")
        self.play(FadeOut(arrows), FadeOut(cap_static), run_time=0.6)
        self.add(moving, trails)
        self.play(tt.animate.set_value(1.0), FadeIn(cap_dyn), run_time=3.2, rate_func=linear)
        self.sync()
        # freeze
        moving.clear_updaters(); [m.clear_updaters() for m in trails]

        q1 = VGroup(tag("Question 1", ACC), T("What is the cheapest motion", size=32),
                    T("from one distribution to another?", size=32)).arrange(DOWN, buff=0.22)
        bb = T("Benamou–Brenier", size=34, color=OPT, weight=BOLD)
        self.say("intro_q1")
        self.play(FadeOut(VGroup(frame, a0, a1, moving, trails, cap_dyn)), run_time=0.7)
        q1.move_to(0.4 * UP)
        self.play(FadeIn(q1, shift=0.1 * UP), run_time=0.8)
        self.hold(2.5)
        bb.next_to(q1, DOWN, buff=0.5)
        self.play(FadeIn(bb, shift=0.1 * UP), run_time=0.7)
        self.sync()

        q2 = VGroup(tag("Question 2", ACC), T("How do generative models", size=30),
                    T("choose the motion", size=30), T("from noise to data?", size=30)).arrange(DOWN, buff=0.2)
        q2.move_to([-3.4, 0.0, 0])
        k = ValueTracker(0.0)
        cloud = always_redraw(lambda: toy_cloud(k.get_value(), center=[3.4, -0.4, 0]))
        self.say("intro_q2")
        self.play(FadeOut(q1), FadeOut(bb), run_time=0.6)
        self.play(FadeIn(q2, shift=0.1 * UP), run_time=0.7)
        self.add(cloud)
        self.play(k.animate.set_value(40), run_time=min(5.0, max(self.remaining() - 1.5, 2.0)), rate_func=smooth)
        self.sync()
        cloud.clear_updaters()

        p1 = boxed(para(["Part 1", "moving mass,", "the cheapest motion"], size=30), color=OPT)
        p2 = boxed(para(["Part 2", "flow matching, diffusion,", "and when they are optimal"], size=30), color=FLOW)
        for c in (p1, p2):
            c[1][0].set_color(ACC)
        parts = VGroup(p1, p2).arrange(RIGHT, buff=1.0)
        self.say("intro_parts")
        self.play(FadeOut(q2), FadeOut(cloud), run_time=0.6)
        self.play(FadeIn(p1, shift=0.1 * UP), run_time=0.7)
        self.hold(2.5)
        self.play(FadeIn(p2, shift=0.1 * UP), run_time=0.7)
        self.sync()

        plan = bullets(["1  A short recap of optimal transport",
                        "2  Moving mass: velocities and the continuity equation",
                        "3  The cheapest motion: Benamou–Brenier",
                        "4  Making it computable"], size=30)
        head = T("Part 1", size=34, color=ACC, weight=BOLD).next_to(plan, UP, buff=0.5).align_to(plan, LEFT)
        self.play(FadeOut(parts), run_time=0.5)
        self.reveal("intro_plan1", [head] + list(plan))
        self.end()


# ================================================================== S01
class S01_Distributions(RScene):
    def construct(self):
        head = self.section("1", "What optimal transport says")
        self.say("dist_title")
        self.play(FadeIn(head), run_time=0.7)
        sub = T("a recap of the earlier lectures", size=28, color=MUTED).move_to(0.5 * UP)
        self.play(FadeIn(sub), run_time=0.6)
        self.sync()

        P = Plane(-4.5, 4.5, 0, 0.5, -5.6, 5.6, -2.3, 1.9)
        ax = axis_line(P, 0, (-4, -2, 0, 2, 4))
        xs = np.linspace(-4.5, 4.5, 400)
        f = lambda x: 0.6 * gauss(x, -1.2, 0.8) + 0.4 * gauss(x, 1.6, 1.1)    # a pile with two humps
        edges = np.linspace(-4, 4, 33)
        bars = VGroup(*[Rectangle(width=P.sx(0.25) * 0.92, height=P.sy(f(0.5 * (a + b))), stroke_width=0,
                                  fill_color=SRC, fill_opacity=0.75).move_to(P.p(0.5 * (a + b), 0),
                                                                             aligned_edge=DOWN)
                        for a, b in zip(edges[:-1], edges[1:])])
        self.say("dist_mass")
        self.play(FadeOut(sub), FadeIn(ax), run_time=0.6)
        self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.03), run_time=1.8)
        lab = T("sand", size=26, color=SRC).move_to(P.p(-3.4, 0.36))
        self.play(FadeIn(lab), run_time=0.5)
        self.sync()

        curve = P.curve(xs, f(xs), color=SRC, sw=4)
        rho = M(r"\rho", size=46, color=SRC).move_to(P.p(-2.6, 0.38))
        total = T("total area = 1", size=28).move_to(P.p(3.0, 0.42))
        sel = (xs >= 0.5) & (xs <= 2.5)
        area = Polygon(P.p(0.5, 0), *P.ps(xs[sel], f(xs[sel])), P.p(2.5, 0), stroke_width=0, fill_color=ACC,
                       fill_opacity=0.45)
        from scipy.stats import norm
        amass = 0.6 * (norm.cdf(2.5, -1.2, 0.8) - norm.cdf(0.5, -1.2, 0.8)) + \
            0.4 * (norm.cdf(2.5, 1.6, 1.1) - norm.cdf(0.5, 1.6, 1.1))
        alab = T(f"mass {amass:.2f}", size=26, color=ACC).move_to(P.p(1.5, -0.13))
        self.say("dist_density")
        self.play(Create(curve), bars.animate.set_fill(opacity=0.25), FadeOut(lab), run_time=1.2)
        self.play(FadeIn(rho), run_time=0.5)
        self.hold(0.8)
        self.play(FadeIn(total), run_time=0.6)
        self.hold(1.5)
        self.play(FadeIn(area), FadeIn(alab), run_time=0.8)
        self.sync()

        rng = np.random.default_rng(1)
        pts = []
        for _ in range(260):          # dots spread under the curve (rejection sampling)
            x = rng.uniform(-4, 4)
            y = rng.uniform(0, 0.33)
            if y < f(x) * 0.97:
                pts.append(Dot(P.p(x, y), radius=0.035, color=SRC))
        parts = VGroup(*pts)
        self.say("dist_particles")
        self.play(FadeOut(area), FadeOut(alab), FadeOut(bars), run_time=0.5)
        self.play(LaggedStart(*[FadeIn(d) for d in parts], lag_ratio=0.004), run_time=1.5)
        self.sync()

        samp = np.r_[rng.normal(-1.2, 0.8, 1200), rng.normal(1.6, 1.1, 800)]
        rng.shuffle(samp)
        hb = np.linspace(-4, 4, 41)
        def hist_mob(n):
            h, _ = np.histogram(samp[:n], bins=hb)
            dens = h / max(n, 1) / (hb[1] - hb[0])
            return VGroup(*[Rectangle(width=P.sx(0.2) * 0.9, height=max(P.sy(d), 0.001), stroke_width=0,
                                      fill_color=SRC, fill_opacity=0.5).move_to(P.p(0.5 * (a + b), 0),
                                                                                aligned_edge=DOWN)
                            for a, b, d in zip(hb[:-1], hb[1:], dens)])
        ticks = VGroup(*[Line(P.p(x, 0) + 0.12 * DOWN, P.p(x, 0) + 0.32 * DOWN, color=SRC, stroke_width=2)
                         for x in samp[:40]])
        nn = ValueTracker(40)
        hist = always_redraw(lambda: hist_mob(int(nn.get_value())))
        self.say("dist_samples")
        self.play(FadeOut(parts), run_time=0.4)
        self.play(LaggedStart(*[FadeIn(t, shift=0.2 * DOWN) for t in ticks], lag_ratio=0.08), run_time=2.0)
        self.add(hist)
        self.play(nn.animate.set_value(2000), FadeOut(ticks), run_time=max(min(self.remaining() - 0.8, 4), 1.5),
                  rate_func=rush_into)
        self.sync()
        hist.clear_updaters()

        # a random variable and its average
        X = M("X", size=40, color=ACC)
        dot = Dot(P.p(samp[0], 0), color=ACC, radius=0.09)
        X.next_to(dot, DOWN, buff=0.35)
        mean_x = float(0.6 * -1.2 + 0.4 * 1.6)
        EX = M(r"\mathbb{E}[X] = \text{average}", size=36).move_to(P.p(2.9, 0.42))
        mline = DashedLine(P.p(mean_x, 0), P.p(mean_x, 0.36), color=ACC, stroke_width=3)
        self.say("dist_rv")
        self.play(FadeIn(dot, scale=1.5), FadeIn(X), FadeOut(total), run_time=0.6)
        self.hold(2.5)
        self.play(Create(mline), FadeIn(EX), run_time=0.8)
        self.sync()

        # the Gaussian
        g = P.density(xs, gauss(xs, 0, 1), 0, P.sy(1), SRC, fill=0.3)
        mu = DashedLine(P.p(0, 0), P.p(0, 0.4), color=ACC, stroke_width=3)
        mul = M(r"\mu", size=38, color=ACC).next_to(P.p(0, 0), DOWN, buff=0.45)
        br = DoubleArrow(P.p(0, 0.242), P.p(1, 0.242), buff=0, color=ACC, stroke_width=3, tip_length=0.15)
        sl = M(r"\sigma", size=36, color=ACC).next_to(br, UP, buff=0.08)
        nm = M(r"\mathcal{N}(\mu, \sigma^2)", size=44).move_to(P.p(3.0, 0.4))
        self.say("dist_gauss")
        self.play(FadeOut(VGroup(hist, curve, rho, dot, X, mline, EX)), run_time=0.6)
        self.play(FadeIn(g), run_time=0.8)
        self.hold(1.2)
        self.play(Create(mu), FadeIn(mul), run_time=0.6)
        self.hold(0.8)
        self.play(GrowFromCenter(br), FadeIn(sl), run_time=0.6)
        self.play(FadeIn(nm), run_time=0.6)
        self.sync()

        # the running example
        P2 = Plane(-4, 11, 0, 0.5, -5.6, 5.6, -2.3, 1.9)
        ax2 = axis_line(P2, 0, (-2, 0, 2, 4, 6, 8, 10))
        xs2 = np.linspace(-4, 11, 400)
        b0 = P2.density(xs2, gauss(xs2, 0, 1), 0, P2.sy(1), SRC)
        b1 = P2.density(xs2, gauss(xs2, 4, 2), 0, P2.sy(1), TGT)
        l0 = M(r"\alpha_0 = \mathcal{N}(0, 1)", size=38, color=SRC).move_to(P2.p(-1.6, 0.46))
        l1 = M(r"\alpha_1 = \mathcal{N}(4, 2^2)", size=38, color=TGT).move_to(P2.p(7.6, 0.3))
        self.say("dist_running")
        self.play(FadeOut(VGroup(g, mu, mul, br, sl, nm)), ReplacementTransform(ax, ax2), run_time=0.7)
        self.play(FadeIn(b0), FadeIn(l0), run_time=0.7)
        self.hold(2.2)
        self.play(FadeIn(b1), FadeIn(l1), run_time=0.7)
        self.sync()

        # in the plane
        rng = np.random.default_rng(4)
        cl = rng.multivariate_normal([0, 0], [[1.0, 0.5], [0.5, 0.6]], 1500)
        img = scatter_image(cl, [-3.2, -0.3, 0], 0.75, color=SRC, half_extent=3.6, dot=3, alpha=0.8)
        u = np.linspace(-3.6, 3.6, 160)
        G1, G2 = np.meshgrid(u, u[::-1])
        Si = np.linalg.inv([[1.0, 0.5], [0.5, 0.6]])
        dens = np.exp(-0.5 * (Si[0, 0] * G1 ** 2 + 2 * Si[0, 1] * G1 * G2 + Si[1, 1] * G2 ** 2))
        rgb = np.zeros((160, 160, 4), dtype=np.uint8)
        rgb[..., :3] = [255, 138, 80]
        rgb[..., 3] = (230 * dens).astype(np.uint8)
        heat = ImageMobject(rgb)
        heat.height = 0.75 * 7.2
        heat.move_to([3.2, -0.3, 0])
        lc = T("a cloud of points", size=26, color=MUTED).next_to(img, DOWN, buff=0.1)
        ld = T("a density over the plane", size=26, color=MUTED).next_to(heat, DOWN, buff=0.1)
        self.say("dist_plane")
        self.play(FadeOut(VGroup(ax2, b0, b1, l0, l1)), run_time=0.6)
        self.play(FadeIn(img), FadeIn(lc), run_time=0.8)
        self.hold(1.0)
        self.play(FadeIn(heat), FadeIn(ld), run_time=0.8)
        self.end()


# ================================================================== S02
class S02_Maps(RScene):
    def construct(self):
        head = self.section("1", "What optimal transport says")
        self.add(head)
        P = Plane(-4, 11, 0, 1, -6.3, 1.6, -2.2, 1.5)
        xs = np.linspace(-4, 11, 300)
        a0, a1 = bell_pair(P, scale=2.0)
        frame = VGroup(axis_line(P, 0, (-2, 0, 2, 4, 6, 8, 10)), P.hline(1))
        l0 = M(r"\alpha_0", size=36, color=SRC).next_to(P.p(-4, 0), LEFT, buff=0.15)
        l1 = M(r"\alpha_1", size=36, color=TGT).next_to(P.p(-4, 1), LEFT, buff=0.15)
        RX = 4.45                      # centre of the formula column (x from 2.0 to 6.9)
        CW = 4.8

        # a single arrow x -> T(x)
        x1 = 1.0
        d0 = Dot(P.p(x1, 0), color=SRC, radius=0.08)
        d1 = Dot(P.p(4 + 2 * x1, 1), color=TGT, radius=0.08)
        ar = Arrow(P.p(x1, 0), P.p(4 + 2 * x1, 1), buff=0.08, color=INK, stroke_width=4,
                   max_tip_length_to_length_ratio=0.1)
        lx = M("x", size=34).next_to(d0, DOWN, buff=0.45)
        lT = M("T(x)", size=34).next_to(d1, UP, buff=0.12)
        self.say("map_def")
        self.play(FadeIn(frame), FadeIn(a0), FadeIn(a1), FadeIn(l0), FadeIn(l1), run_time=0.8)
        self.hold(1.5)
        self.play(FadeIn(d0), FadeIn(lx), run_time=0.5)
        self.play(GrowArrow(ar), FadeIn(d1), FadeIn(lT), run_time=0.8)
        self.sync()

        # T(x) = 4 + 2x: many arrows, the bell is transformed
        form = M(r"T(x) = 4 + 2x", size=40).move_to([RX, 2.4, 0])
        arrows = VGroup(*[Arrow(P.p(z, 0), P.p(4 + 2 * z, 1), buff=0.04, color=INK, stroke_width=3,
                                max_tip_length_to_length_ratio=0.07) for z in NORM_Q])
        tt = ValueTracker(0.0)
        morph = always_redraw(lambda: P.density(
            xs, gauss(xs, 4 * tt.get_value(), 1 + tt.get_value()), tt.get_value(), 2.0, INK, fill=0.12))
        self.say("map_example")
        self.play(FadeOut(VGroup(d0, d1, ar, lx, lT)), Write(form), run_time=0.8)
        self.play(LaggedStart(*[GrowArrow(a) for a in arrows], lag_ratio=0.08), run_time=1.5)
        self.hold(0.5)
        self.add(morph)
        self.play(tt.animate.set_value(1.0), run_time=2.5)
        self.sync()
        self.remove(morph)

        push = M(r"X \sim \alpha_0 \;\Rightarrow\; T(X) \sim \alpha_1", size=36).next_to(form, DOWN, buff=0.45)
        self.say("map_push")
        self.play(FadeIn(push, shift=0.1 * UP), run_time=0.8)
        self.sync()

        cost = M(r"\text{cost} = \mathbb{E}\,|T(X) - X|^2", size=36).next_to(push, DOWN, buff=0.35)
        exp17 = fit(M(r"\mathbb{E}\,(4+X)^2 = 16 + 8\,\mathbb{E}X + \mathbb{E}X^2", size=34), CW)
        exp17.next_to(cost, DOWN, buff=0.25)
        c17 = M(rf"= 16 + 0 + 1 = {D['re_W2sq']:.0f}", size=34).next_to(exp17, DOWN, buff=0.18)
        self.say("map_cost")
        self.play(FadeIn(cost, shift=0.1 * UP), run_time=0.8)
        self.hold(2.5)
        self.play(FadeIn(exp17), run_time=0.7)
        self.hold(max(self.remaining() - 2.0, 0.3))
        self.play(FadeIn(c17), run_time=0.6)
        self.sync()

        form2 = M(r"T(x) = 4 - 2x", size=40, color=BAD).move_to([RX, -1.2, 0])
        arrows2 = VGroup(*[Arrow(P.p(z, 0), P.p(4 - 2 * z, 1), buff=0.04, color=BAD, stroke_width=3,
                                 max_tip_length_to_length_ratio=0.07) for z in NORM_Q])
        c25 = fit(M(rf"\mathbb{{E}}\,(4-3X)^2 = 16 + 9 = {D['re_cost_minus']:.0f}", size=34, color=BAD), CW)
        c25.next_to(form2, DOWN, buff=0.2)
        self.say("map_other")
        self.play(arrows.animate.set_opacity(0.25), FadeIn(form2), run_time=0.7)
        self.play(LaggedStart(*[GrowArrow(a) for a in arrows2], lag_ratio=0.08), run_time=1.5)
        self.hold(1.0)
        self.play(FadeIn(c25), run_time=0.6)
        self.sync()

        w2 = M(r"W_2^2 = \text{least cost} = " + f"{D['re_W2sq']:.0f}", size=40, color=ACC)
        fit(w2, CW).move_to([RX, -3.1, 0])
        opt = tag("optimal", OPT).next_to(form, LEFT, buff=0.25)
        self.say("map_ot")
        self.play(arrows2.animate.set_opacity(0.25), arrows.animate.set_opacity(1).set_color(OPT),
                  form.animate.set_color(OPT), run_time=0.6)
        self.hold(1.0)
        self.play(FadeIn(w2, shift=0.1 * UP), run_time=0.8)
        self.hold(1.5)
        self.play(FadeIn(opt), run_time=0.5)
        self.sync()

        no = T("keeps the order", size=26, color=OPT).move_to(P.p(8.0, 0.5))
        yes = T("reverses it", size=26, color=BAD).move_to(P.p(-1.6, 0.5))
        Q = Plane(-0.4, 3.4, 0, 1, RX - 1.9, RX + 1.9, -0.9, 0.5)
        qax = VGroup(axis_line(Q, 0, (0, 1, 2, 3), size=22), axis_line(Q, 1, (0, 1, 2, 3), size=22, label_below=False))
        bad = VGroup(Arrow(Q.p(0, 0), Q.p(3, 1), buff=0.05, color=BAD, stroke_width=4, max_tip_length_to_length_ratio=0.12),
                     Arrow(Q.p(1, 0), Q.p(2, 1), buff=0.05, color=BAD, stroke_width=4, max_tip_length_to_length_ratio=0.12))
        good = VGroup(Arrow(Q.p(0, 0), Q.p(2, 1), buff=0.05, color=OPT, stroke_width=4, max_tip_length_to_length_ratio=0.12),
                      Arrow(Q.p(1, 0), Q.p(3, 1), buff=0.05, color=OPT, stroke_width=4, max_tip_length_to_length_ratio=0.12))
        cb = M(r"3^2 + 1^2 = 10", size=34, color=BAD).next_to(Q.p(1.5, 0), DOWN, buff=0.55)
        cg = M(r"2^2 + 2^2 = 8", size=34, color=OPT).move_to(cb)
        self.say("map_line")
        self.play(FadeOut(VGroup(push, cost, exp17, c17, form2, c25)), run_time=0.5)
        self.play(Indicate(arrows, color=OPT, scale_factor=1.03), FadeIn(no), run_time=1.0)
        self.hold(1.0)
        self.play(FadeIn(qax), GrowArrow(bad[0]), GrowArrow(bad[1]), run_time=0.8)
        self.hold(1.5)
        self.play(FadeIn(cb), run_time=0.5)
        self.hold(1.5)
        self.play(ReplacementTransform(bad, good), FadeOut(cb), FadeIn(cg), run_time=1.0)
        self.hold(max(self.remaining() - 2.0, 0.3))
        self.play(arrows2.animate.set_opacity(1), FadeIn(yes), run_time=0.7)
        self.sync()

        gform = M(r"W_2^2 = (\mu_0 - \mu_1)^2 + (\sigma_0 - \sigma_1)^2", size=34)
        gnum = M(r"= 4^2 + 1^2 = " + f"{D['re_W2sq']:.0f}", size=36, color=ACC)
        gg = VGroup(gform, gnum).arrange(DOWN, buff=0.25).move_to([RX, 0.3, 0])
        fit(gg, CW)
        self.say("map_gauss")
        self.play(FadeOut(VGroup(qax, good, cg, opt, arrows2, yes, no)), run_time=0.6)
        self.play(FadeIn(gform), run_time=0.7)
        self.hold(3.0)
        self.play(FadeIn(gnum), run_time=0.6)
        self.sync()

        # couplings: mass that must split
        self.say("map_coupling")
        self.play(FadeOut(VGroup(gg, arrows, form, w2, a0, a1)), run_time=0.6)
        bump0 = P.density(xs, gauss(xs, 2, 0.35), 0, 1.2, SRC, down=True)
        bump1 = P.density(xs, 0.5 * gauss(xs, -1, 0.35) + 0.5 * gauss(xs, 6, 0.35), 1, 1.2, TGT)
        split = VGroup(Arrow(P.p(2, 0), P.p(-1, 1), buff=0.08, color=INK, stroke_width=3),
                       Arrow(P.p(2, 0), P.p(6, 1), buff=0.08, color=INK, stroke_width=3))
        nomap = VGroup(T("one place, two destinations:", size=26), T("no map can do it", size=26, color=BAD)) \
            .arrange(DOWN, buff=0.15).move_to([RX, 1.7, 0])
        self.play(FadeIn(bump0), FadeIn(bump1), run_time=0.7)
        self.hold(1.0)
        self.play(GrowArrow(split[0]), GrowArrow(split[1]), FadeIn(nomap), run_time=0.8)
        self.hold(max(self.remaining() - 4.5, 0.5))
        pairs_def = VGroup(T("coupling: a rule to draw pairs", size=26, color=ACC),
                           M(r"(X_0, X_1),\; X_0 \sim \alpha_0,\; X_1 \sim \alpha_1", size=34)) \
            .arrange(DOWN, buff=0.25).move_to([RX, -0.2, 0])
        fit(pairs_def, CW)
        self.play(FadeIn(pairs_def, shift=0.1 * UP), run_time=0.8)
        self.sync()

        # independent pairs vs map pairs
        rng = np.random.default_rng(2)
        z0 = rng.normal(0, 1, 14)
        z1 = rng.normal(4, 2, 14)
        indep = VGroup(*[Line(P.p(a, 0), P.p(b, 1), color=PAIR, stroke_width=2.5) for a, b in zip(z0, z1)])
        mapp = VGroup(*[Line(P.p(a, 0), P.p(4 + 2 * a, 1), color=OPT, stroke_width=2.5) for a in z0])
        li = T("independent pairs", size=26, color=PAIR).move_to([RX, 2.2, 0])
        lm = VGroup(T("pairs of the map", size=26, color=OPT), M(r"X_1 = T(X_0)", size=34, color=OPT)) \
            .arrange(RIGHT, buff=0.2).move_to([RX, 1.6, 0])
        cpc = M(r"\text{cost} = \mathbb{E}\,|X_1 - X_0|^2", size=36).move_to([RX, 0.6, 0])
        self.say("map_coupling2")
        self.play(FadeOut(VGroup(bump0, bump1, split, nomap)), pairs_def.animate.move_to([RX, -1.6, 0]),
                  FadeIn(a0), FadeIn(a1), run_time=0.7)
        self.play(LaggedStart(*[Create(l) for l in indep], lag_ratio=0.05), FadeIn(li), run_time=1.4)
        self.hold(1.0)
        self.play(indep.animate.set_opacity(0.3), LaggedStart(*[Create(l) for l in mapp], lag_ratio=0.05),
                  FadeIn(lm), run_time=1.4)
        self.hold(1.0)
        self.play(FadeIn(cpc), run_time=0.7)
        self.sync()

        defw = VGroup(M(r"W_2^2 = \min_{\text{couplings}} \mathbb{E}\,|X_1 - X_0|^2", size=36, color=ACC),
                      T("every coupling costs ≥ W₂²", size=26),
                      VGroup(T("best coupling:", size=26, color=OPT),
                             T("the optimal map (Brenier)", size=26, color=OPT)).arrange(DOWN, buff=0.1)).arrange(DOWN, buff=0.3)
        defw.move_to([RX, -1.0, 0])
        self.say("map_w2")
        self.play(FadeOut(pairs_def), FadeIn(defw[0]), run_time=0.8)
        self.hold(2.0)
        self.play(FadeIn(defw[1]), run_time=0.6)
        self.hold(1.5)
        self.play(FadeIn(defw[2]), indep.animate.set_opacity(0.12), run_time=0.6)
        self.end()


# ================================================================== S03
class S03_McCann(RScene):
    def construct(self):
        head = self.section("1", "What optimal transport says")
        self.add(head)
        P = Plane(-4, 11, 0, 1, -5.9, 1.9, -2.3, 1.5)
        a0, a1 = bell_pair(P, scale=2.0)
        frame = space_time(P, (-2, 0, 2, 4, 6, 8, 10))
        qm = T("?", size=80, color=ACC).move_to(P.p(3.5, 0.5))
        self.say("mc_question")
        self.play(FadeIn(frame), FadeIn(a0), FadeIn(a1), run_time=0.8)
        self.play(FadeIn(qm, scale=1.3), run_time=0.6)
        self.sync()

        RX = 4.55
        CW = 4.6
        lines = VGroup(*[Line(P.p(z, 0), P.p(4 + 2 * z, 1), color=OPT, stroke_width=3) for z in NORM_Q])
        form = M(r"(1-t)\,x + t\,T(x)", size=38).move_to([RX, 1.6, 0])
        self.say("mc_def")
        self.play(FadeOut(qm), run_time=0.4)
        self.play(LaggedStart(*[Create(l) for l in lines], lag_ratio=0.08), run_time=1.8)
        self.hold(max(self.remaining() - 3.0, 0.3))
        self.play(Write(form), run_time=1.0)
        self.sync()

        z = 0.8416
        tt = ValueTracker(0.0)
        dot = always_redraw(lambda: Dot(P.p(z + tt.get_value() * (4 + z), tt.get_value()), color=ACC, radius=0.1))
        marks = VGroup(*[VGroup(DashedLine(P.p(-4, t), P.p(11, t), color=DIM, stroke_width=1.5),
                                T(lab, size=22, color=MUTED).next_to(P.p(11, t), RIGHT, buff=0.1))
                         for t, lab in ((0.5, "t = 1/2"),)])
        self.say("mc_time")
        self.add(dot)
        self.play(FadeIn(marks), run_time=0.4)
        self.play(tt.animate.set_value(0.5), run_time=1.6)
        self.wait(0.6)
        self.play(tt.animate.set_value(1.0), run_time=1.4)
        self.sync()
        self.remove(dot)

        xs = np.linspace(P.x0, P.x1, 300)
        tt.set_value(0.0)
        moving = always_redraw(lambda: P.density(xs, gauss(xs, 4 * tt.get_value(), 1 + tt.get_value()),
                                                 tt.get_value(), 2.0, OPT, fill=0.2))
        nform = M(r"\alpha_t = \mathcal{N}\big(4t,\,(1+t)^2\big)", size=36, color=OPT).move_to([RX, 0.7, 0])
        name = VGroup(T("McCann's", size=28, color=OPT, weight=BOLD),
                      T("interpolation", size=28, color=OPT, weight=BOLD)).arrange(DOWN, buff=0.1)
        name.move_to([RX, -0.2, 0])
        trip = fit(M(r"x + t\,(4+x) = 4t + (1+t)\,x", size=36), CW).move_to([RX, 1.6, 0])
        self.say("mc_gauss")
        self.play(FadeOut(marks), FadeOut(form), FadeIn(trip), run_time=0.6)
        self.hold(2.5)
        self.play(FadeIn(nform), run_time=0.6)
        self.add(moving)
        self.play(tt.animate.set_value(1.0), run_time=3.0, rate_func=linear)
        self.play(tt.animate.set_value(0.5), run_time=1.0)
        self.hold(max(self.remaining() - 2.0, 0.2))
        self.play(FadeIn(name), run_time=0.6)
        self.sync()
        moving.clear_updaters()

        # the mixture, in a small panel
        Q = Plane(-4, 11, 0, 1, 2.4, 6.7, -2.9, -1.6)
        qx = np.linspace(-4, 11, 200)
        mt = ValueTracker(0.0)
        mix = always_redraw(lambda: Q.density(qx, (1 - mt.get_value()) * gauss(qx, 0, 1) +
                                              mt.get_value() * gauss(qx, 4, 2), 0, 2.6, BAD, fill=0.3))
        qbase = Q.hline(0)
        qlab = T("the mixture", size=26, color=BAD).next_to(Q.p(3.5, 1), UP, buff=0.25)
        self.say("mc_mixture")
        self.play(FadeIn(qbase), FadeIn(qlab), run_time=0.5)
        self.add(mix)
        self.play(mt.animate.set_value(1.0), run_time=3.0, rate_func=linear)
        self.play(mt.animate.set_value(0.0), run_time=1.2)
        self.play(mt.animate.set_value(1.0), run_time=2.0, rate_func=linear)
        self.sync()
        mix.clear_updaters()

        geo = VGroup(tag("Lecture 3", ACC),
                     T("McCann: the shortest path", size=26, color=OPT),
                     T("its length is W₂", size=26, color=OPT),
                     T("the mixture is not", size=26, color=BAD)).arrange(DOWN, buff=0.18)
        fit(geo, CW).move_to([RX, 1.0, 0])
        self.say("mc_geodesic")
        self.play(FadeOut(VGroup(trip, nform, name)), run_time=0.5)
        self.play(FadeIn(geo, shift=0.1 * UP), run_time=0.8)
        self.sync()

        rec = bullets(["a distribution: mass of total 1",
                       "a map moves it",
                       "W₂²: the least average squared distance",
                       "McCann: straight to the optimal target"], size=28)
        rec.move_to(0.2 * DOWN)
        self.play(FadeOut(VGroup(frame, a0, a1, lines, moving, mix, qbase, qlab, geo)), run_time=0.7)
        self.reveal("mc_recap", list(rec))
        self.end()


# ================================================================== S04
def river(p):
    """A smooth 2-D velocity field for the picture (a gently meandering river)."""
    x, y = p[0], p[1]
    return np.array([0.9 + 0.35 * np.sin(0.7 * y), 0.55 * np.cos(0.55 * x + 0.3), 0.0])


class S04_Velocity(RScene):
    def construct(self):
        head = self.section("2", "Moving mass")
        self.say("vel_title")
        self.play(FadeIn(head), run_time=0.7)
        self.sync()

        grid = [np.array([x, y, 0.0]) for x in np.arange(-6.0, 6.5, 1.0) for y in np.arange(-2.8, 2.4, 0.9)]
        arrows = VGroup(*[Arrow(p, p + 0.55 * river(p), buff=0, color=FLOW, stroke_width=3,
                                max_tip_length_to_length_ratio=0.3) for p in grid])
        p_hi = np.array([1.0, 0.8, 0.0])
        hi = Arrow(p_hi, p_hi + 0.55 * river(p_hi), buff=0, color=ACC, stroke_width=5,
                   max_tip_length_to_length_ratio=0.3)
        lab = M(r"v_t(x)", size=38, color=ACC).next_to(hi, UP, buff=0.12)
        self.say("vel_field")
        self.play(LaggedStart(*[GrowArrow(a) for a in arrows], lag_ratio=0.01), run_time=1.6)
        self.hold(1.5)
        self.play(GrowArrow(hi), FadeIn(lab), run_time=0.7)
        self.sync()

        # particles follow the arrows
        def path_of(p0, T=7.0, n=300):
            pts, p = [p0], np.array(p0, float)
            for _ in range(n):
                p = p + (T / n) * river(p)
                pts.append(p.copy())
            return np.array(pts)
        starts = [np.array([-6.0, y, 0.0]) for y in (-2.2, -1.1, 0.0, 1.1, 2.0)]
        paths = [path_of(s) for s in starts]
        tt = ValueTracker(0)
        dots = VGroup(*[always_redraw(lambda P=P: Dot(P[int(tt.get_value())], radius=0.08, color=INK))
                        for P in paths])
        trails = VGroup(*[always_redraw(lambda P=P: VMobject(stroke_color=INK, stroke_width=2.5)
                                        .set_points_as_corners(P[:max(int(tt.get_value()), 1) + 1]))
                          for P in paths])
        eq = boxed(M(r"\dot x(t) = \frac{d}{dt}\,x(t) = v_t\big(x(t)\big)", size=40), color=DIM, buff=0.2)
        eq[0].set_fill(BG, opacity=0.9)
        eq.to_corner(UR, buff=0.4)
        self.say("vel_follow")
        self.play(FadeOut(hi), FadeOut(lab), arrows.animate.set_opacity(0.45), run_time=0.5)
        self.add(trails, dots)
        self.play(tt.animate.set_value(150), run_time=min(3.0, self.remaining()), rate_func=linear)
        self.play(FadeIn(eq), run_time=0.6)
        self.sync()

        leaf_path = path_of(np.array([-5.5, -0.5, 0.0]), T=8.0, n=300)
        leaf_curve = VMobject(stroke_color=ACC, stroke_width=4).set_points_as_corners(leaf_path)
        leaf = Dot(leaf_path[0], radius=0.11, color=ACC)
        self.say("vel_ode")
        self.play(tt.animate.set_value(300), run_time=1.5, rate_func=linear)
        self.play(FadeIn(leaf, scale=1.5), run_time=0.4)
        self.play(Create(leaf_curve), MoveAlongPath(leaf, leaf_curve), run_time=2.5, rate_func=linear)
        self.sync()
        for m in list(dots) + list(trails):
            m.clear_updaters()

        # back to McCann's motion on the line
        P = Plane(-4, 11, 0, 1, -5.9, 1.9, -2.3, 1.5)
        a0, a1 = bell_pair(P, scale=2.0)
        frame = space_time(P, (-2, 0, 2, 4, 6, 8, 10))
        lines = VGroup(*[Line(P.p(z, 0), P.p(4 + 2 * z, 1), color=OPT, stroke_width=2.5).set_opacity(0.5)
                         for z in NORM_Q])
        z0 = -1.0
        one = Line(P.p(z0, 0), P.p(4 + 2 * z0, 1), color=ACC, stroke_width=4)
        x0l = M("x_0", size=34, color=ACC).next_to(P.p(z0, 0), DOWN, buff=0.45)
        RX, CW = 4.55, 4.6
        f1 = M(r"x(t) = 4t + (1+t)\,x_0", size=38).move_to([RX, 1.8, 0])
        f2 = M(r"\text{velocity} = 4 + x_0", size=38).move_to([RX, 1.0, 0])
        self.say("vel_example")
        self.play(FadeOut(VGroup(arrows, eq, leaf, leaf_curve, dots, trails)), run_time=0.6)
        self.play(FadeIn(frame), FadeIn(a0), FadeIn(a1), FadeIn(lines), run_time=0.7)
        self.play(Create(one), FadeIn(x0l), run_time=0.8)
        self.play(FadeIn(f1), run_time=0.6)
        self.hold(1.5)
        self.play(FadeIn(f2), run_time=0.6)
        self.sync()

        f3 = M(r"x_0 = \frac{x - 4t}{1+t}", size=38).move_to([RX, -0.1, 0])
        f4 = M(r"v_t(x) = 4 + \frac{x - 4t}{1+t}", size=40, color=FLOW).move_to([RX, -1.3, 0])
        half = DashedLine(P.p(-4, 0.5), P.p(11, 0.5), color=DIM, stroke_width=1.5)
        varr = VGroup(*[Arrow(P.p(x, 0.5), P.p(x + 0.45 * (4 + (x - 2) / 1.5), 0.5), buff=0, color=FLOW,
                              stroke_width=4, max_tip_length_to_length_ratio=0.25)
                        for x in (-1.0, 0.5, 2.0, 3.5, 5.0)])
        self.say("vel_field_ex")
        self.play(FadeIn(f3), run_time=0.7)
        self.hold(2.5)
        self.play(FadeIn(f4), Create(half), LaggedStart(*[GrowArrow(a) for a in varr], lag_ratio=0.1), run_time=1.2)
        self.sync()

        ring = Circle(radius=0.22, color=ACC, stroke_width=4).move_to(P.p(3.5, 0.5))
        chk = VGroup(M(r"x_0 = 1,\ \text{velocity } 5", size=34, color=ACC),
                     M(r"4 + \tfrac{1.5}{1.5} = 5", size=34, color=ACC)).arrange(DOWN, buff=0.2)
        chk.move_to([RX, -2.8, 0])
        line1 = Line(P.p(1, 0), P.p(6, 1), color=ACC, stroke_width=3)
        self.say("vel_check")
        self.play(Create(ring), run_time=0.5)
        self.play(Create(line1), FadeIn(chk[0]), run_time=0.8)
        self.hold(1.5)
        self.play(FadeIn(chk[1]), run_time=0.6)
        self.sync()

        xs = np.linspace(-4, 11, 300)
        bell_t = P.density(xs, gauss(xs, 2, 1.5), 0.5, 2.0, FLOW, fill=0.25)
        fm = VGroup(M(r"T_t(x_0) = \text{position at time } t", size=32),
                    M(r"\alpha_t = \alpha_0 \text{ pushed by } T_t", size=32, color=FLOW),
                    T("flow map = T₁ (start → end)", size=26)).arrange(DOWN, buff=0.3)
        fit(fm, CW).move_to([RX, 0.4, 0])
        self.say("vel_flowmap")
        self.play(FadeOut(VGroup(f1, f2, f3, f4, chk, ring, line1, varr, half, one, x0l)), run_time=0.6)
        self.play(FadeIn(fm[0]), run_time=0.6)
        self.hold(1.8)
        self.play(FadeIn(fm[2]), run_time=0.6)
        self.hold(1.5)
        self.play(FadeIn(bell_t), FadeIn(fm[1]), run_time=0.8)
        self.sync()

        # two trajectories cannot meet
        self.say("vel_nocross")
        self.play(FadeOut(VGroup(frame, a0, a1, lines, bell_t, fm)), run_time=0.6)
        c1 = ParametricFunction(lambda s: np.array([-4 + 4 * s, -2 + 2.2 * s - 0.6 * np.sin(np.pi * s), 0]),
                                t_range=[0, 1], color=FLOW, stroke_width=4)
        c2 = ParametricFunction(lambda s: np.array([-4 + 4 * s, 1.6 - 1.4 * s + 0.4 * np.sin(np.pi * s), 0]),
                                t_range=[0, 1], color=FLOW, stroke_width=4)
        meet = np.array([0.0, 0.2, 0])
        cross = VGroup(Line(meet + 0.25 * (UL), meet + 0.25 * (DR), color=BAD, stroke_width=6),
                       Line(meet + 0.25 * (UR), meet + 0.25 * (DL), color=BAD, stroke_width=6))
        fut = DashedLine(meet, meet + np.array([3.5, 0.6, 0]), color=MUTED, stroke_width=3)
        txt = VGroup(T("same place, same time", size=28),
                     T("→ same future, same past", size=28),
                     T("→ one particle", size=28, color=ACC)).arrange(DOWN, buff=0.2, aligned_edge=LEFT)
        txt.move_to([3.8, 1.6, 0])
        note = T("needs bounded steepness: neighbouring arrows differ little", size=26, color=MUTED).move_to([1.0, -2.6, 0])
        self.play(Create(c1), Create(c2), run_time=1.2)
        self.play(FadeIn(cross, scale=1.3), run_time=0.5)
        self.hold(0.5)
        self.play(Create(fut), FadeIn(txt[0]), run_time=0.7)
        self.hold(1.2)
        self.play(FadeIn(txt[1]), run_time=0.5)
        self.hold(1.2)
        self.play(FadeIn(txt[2]), run_time=0.5)
        self.hold(max(self.remaining() - 4.5, 0.3))
        self.play(FadeIn(note), run_time=0.6)
        self.sync()

        # on a line the order is kept
        Q = Plane(-4, 11, 0, 1, -6.0, 6.0, -1.0, 0.0)
        cols = [INK] * 5                      # neutral: the numbers carry the order
        zs = [-1.3, -0.6, 0.0, 0.7, 1.4]
        tq = ValueTracker(0)
        base = Q.hline(0, color=DIM)
        pts = VGroup(*[always_redraw(lambda z=z, c=c: Dot(Q.p(z + tq.get_value() * (4 + z), 0), radius=0.13,
                                                         color=c)) for z, c in zip(zs, cols)])
        nums = VGroup(*[always_redraw(lambda z=z, i=i: T(str(i + 1), size=24, color=MUTED)
                                      .next_to(Q.p(z + tq.get_value() * (4 + z), 0), UP, buff=0.2))
                        for i, z in enumerate(zs)])
        self.say("vel_order")
        self.play(FadeOut(VGroup(c1, c2, cross, fut, txt, note)), run_time=0.5)
        self.play(FadeIn(base), FadeIn(pts), FadeIn(nums), run_time=0.6)
        self.play(tq.animate.set_value(1.0), run_time=2.5)
        self.end()


# ================================================================== S05
class S05_Continuity(RScene):
    def construct(self):
        head = self.section("2", "Moving mass")
        self.add(head)
        # left: the density of McCann's motion over space and time, as an image; right: rho_t(2) against t
        P = Plane(-4, 11, 0, 1, -5.8, 0.6, -2.6, 1.8)
        xs = np.linspace(-4, 11, 340)
        ts = np.linspace(0, 1, 160)
        Z = np.array([gauss(xs, 4 * t, 1 + t) for t in ts[::-1]])
        img = heat_image(Z, height=P.T - P.B)
        img.stretch_to_fit_width(P.R - P.L)
        img.move_to([(P.L + P.R) / 2, (P.B + P.T) / 2, 0])
        frame = VGroup(axis_line(P, 0, (-2, 0, 2, 4, 6, 8, 10)), P.hline(1),
                       T("t = 0", size=22, color=MUTED).next_to(P.p(-4, 0), LEFT, buff=0.15),
                       T("t = 1", size=22, color=MUTED).next_to(P.p(-4, 1), LEFT, buff=0.15))
        xfix = 2.0
        vl = Line(P.p(xfix, 0), P.p(xfix, 1), color=ACC, stroke_width=4)
        Q = Plane(0, 1, 0, 0.42, 1.6, 6.4, -1.6, 1.4)
        qax = VGroup(Line(Q.p(0, 0), Q.p(1, 0), color=DIM), Line(Q.p(0, 0), Q.p(0, 0.42), color=DIM),
                     T("time t", size=22, color=MUTED).next_to(Q.p(0.85, 0), DOWN, buff=0.12),
                     M(r"\rho_t(2)", size=34, color=ACC).next_to(Q.p(0, 0.42), UP, buff=0.1))
        tt = ValueTracker(0.0)
        trace = always_redraw(lambda: Q.curve(np.linspace(0, max(tt.get_value(), 1e-3), 80),
                                              gauss(xfix, 4 * np.linspace(0, max(tt.get_value(), 1e-3), 80),
                                                    1 + np.linspace(0, max(tt.get_value(), 1e-3), 80)),
                                              color=ACC, sw=4))
        mark = always_redraw(lambda: Dot(P.p(xfix, tt.get_value()), color=ACC, radius=0.08))
        self.say("cont_eulerian")
        self.play(FadeIn(img), FadeIn(frame), run_time=0.8)
        self.play(Create(vl), FadeIn(qax), run_time=0.7)
        self.add(trace, mark)
        self.play(tt.animate.set_value(1.0), run_time=min(4.0, max(self.remaining() - 0.5, 1.5)), rate_func=linear)
        self.sync()
        trace.clear_updaters(); mark.clear_updaters()

        dt = VGroup(M(r"\partial_t \rho", size=48, color=ACC), T("x held fixed", size=26, color=MUTED)) \
            .arrange(DOWN, buff=0.2).move_to([4.0, 2.4, 0])
        self.say("cont_partial")
        self.play(FadeIn(dt[0], scale=1.2), run_time=0.7)
        self.hold(1.5)
        self.play(Indicate(dt[0][0][0], color=ACC), FadeIn(dt[1]), run_time=1.0)
        self.sync()

        # flux: a slab of mass crossing a point
        A = Plane(-4, 6, 0, 1, -5.5, 5.5, -1.2, 1.8)
        axis = A.hline(0, color=DIM)
        pt = A.p(2, 0)
        pmark = VGroup(Line(pt + 0.25 * DOWN, pt + 2.2 * UP, color=ACC, stroke_width=3))
        slab = Rectangle(width=A.sx(3), height=1.3, fill_color=SRC, fill_opacity=0.6, stroke_width=0)
        slab.move_to(A.p(0.5, 0), aligned_edge=DOWN)
        hlab = T("density 0.2", size=26, color=SRC).next_to(slab, LEFT, buff=0.2)
        vlab = VGroup(Arrow(A.p(-1, 0) + 1.6 * UP, A.p(2, 0) + 1.6 * UP, buff=0, color=FLOW, stroke_width=4),
                      T("velocity 3", size=26, color=FLOW))
        vlab[1].next_to(vlab[0], UP, buff=0.1)
        res = VGroup(T("in one unit of time: 0.2 × 3 = 0.6 crosses", size=28),
                     M(r"\text{flux} = \rho\, v", size=44, color=ACC)).arrange(DOWN, buff=0.3).move_to([0, -2.4, 0])
        self.say("cont_flux")
        self.play(FadeOut(Group(img, frame, vl, qax, trace, mark, dt)), run_time=0.6)
        self.play(FadeIn(axis), FadeIn(pmark), FadeIn(slab), FadeIn(hlab), run_time=0.7)
        self.play(GrowArrow(vlab[0]), FadeIn(vlab[1]), run_time=0.6)
        self.hold(1.0)
        self.play(slab.animate.shift(A.sx(3) * RIGHT), run_time=2.0, rate_func=linear)
        self.play(FadeIn(res[0]), run_time=0.6)
        self.hold(1.0)
        self.play(FadeIn(res[1]), run_time=0.6)
        self.sync()

        # mass balance on an interval, McCann at t = 1/2
        B = Plane(-3, 7, 0, 0.3, -6.0, 3.0, -1.6, 1.9)
        bx = np.linspace(-3, 7, 300)
        dens = B.density(bx, gauss(bx, 2, 1.5), 0, B.sy(1), FLOW, fill=0.15)
        bax = axis_line(B, 0, (-2, 0, 1, 2, 3, 4, 6))
        sel = (bx >= 1) & (bx <= 3)
        area = Polygon(B.p(1, 0), *B.ps(bx[sel], gauss(bx[sel], 2, 1.5)), B.p(3, 0), stroke_width=0,
                       fill_color=FLOW, fill_opacity=0.45)
        ain = Arrow(B.p(0.0, 0.06), B.p(1.0, 0.06), buff=0, color=INK, stroke_width=5)
        aout = Arrow(B.p(3.0, 0.06), B.p(4.0, 0.06), buff=0, color=INK, stroke_width=5)
        lin = T("in", size=26).next_to(ain, UP, buff=0.1)
        lout = T("out", size=26).next_to(aout, UP, buff=0.1).align_to(aout, LEFT).shift(0.1 * RIGHT)
        la, lb = M("a", size=32).next_to(B.p(1, 0), DOWN, buff=0.45), M("b", size=32).next_to(B.p(3, 0), DOWN, buff=0.45)
        RX = 5.0
        bal = M(r"\frac{d}{dt}\,\text{mass} = \text{in}(a) - \text{out}(b)", size=34).move_to([RX, 1.6, 0])
        fit(bal, 3.8)
        self.say("cont_balance")
        self.play(FadeOut(VGroup(axis, pmark, slab, hlab, vlab, res)), run_time=0.6)
        self.play(FadeIn(bax), FadeIn(dens), run_time=0.6)
        self.play(FadeIn(area), FadeIn(la), FadeIn(lb), run_time=0.6)
        self.hold(1.5)
        self.play(GrowArrow(ain), GrowArrow(aout), FadeIn(lin), FadeIn(lout), run_time=0.8)
        self.play(FadeIn(bal), run_time=0.6)
        self.sync()

        n_in = VGroup(T(f"{D['mb_rho_a']:.3f} × {D['mb_v_a']:.2f} = {D['mb_flux_in']:.2f}", size=26)
                      ).move_to([RX, 0.5, 0])
        n_out = T(f"{D['mb_rho_b']:.3f} × {D['mb_v_b']:.2f} = {D['mb_flux_out']:.2f}", size=26).move_to([RX, -0.1, 0])
        n_rate = T(f"rate {D['mb_flux_in']:.2f} − {D['mb_flux_out']:.2f} = {D['mb_dmass']:.2f}", size=26,
                   color=ACC).move_to([RX, -0.9, 0])
        fit(n_rate, 3.6)
        n_in_l = T("in:", size=26, color=MUTED).next_to(n_in, LEFT, buff=0.15)
        n_out_l = T("out:", size=26, color=MUTED).next_to(n_out, LEFT, buff=0.15)
        n_dir = VGroup(T("direct, from the bell:", size=24, color=MUTED),
                       M(r"\tfrac{d}{dt}\,\text{mass}[1,3] = " + f"{D['mb_dmass']:.2f}" + r"\ \checkmark", size=32)) \
            .arrange(DOWN, buff=0.12).move_to([RX, -1.75, 0])
        self.say("cont_numbers")
        self.play(FadeIn(n_in_l), FadeIn(n_in), run_time=0.6)
        self.hold(2.5)
        self.play(FadeIn(n_out_l), FadeIn(n_out), run_time=0.6)
        self.hold(2.0)
        self.play(FadeIn(n_rate), run_time=0.6)
        self.hold(max(self.remaining() - 2.5, 0.2))
        self.play(FadeIn(n_dir), run_time=0.5)
        self.sync()

        eq = boxed(M(r"\partial_t \rho + \partial_x(\rho\, v) = 0", size=48), color=ACC, buff=0.25)
        eq.move_to([0, -2.7, 0])
        self.say("cont_equation")
        self.play(area.animate.set_fill(opacity=0.2), run_time=0.5)
        self.hold(max(self.dur("cont_equation") - 5.0, 0.5))
        self.play(FadeIn(eq, shift=0.1 * UP), run_time=0.8)
        self.sync()

        rd = VGroup(T("density goes up", size=26, color=ACC), T("⇔ more in than out", size=26, color=ACC)) \
            .arrange(DOWN, buff=0.1).move_to([RX, -1.7, 0])
        self.say("cont_read")
        self.play(FadeOut(n_dir), FadeIn(rd), run_time=0.6)
        self.sync()

        # in the plane: a small square
        self.say("cont_2d")
        self.play(FadeOut(VGroup(bax, dens, area, ain, aout, lin, lout, la, lb, bal, n_in, n_out, n_rate, n_in_l,
                                 n_out_l, rd)), eq.animate.move_to([3.3, -2.6, 0]).fade(0.6), run_time=0.6)
        sq = Square(side_length=2.0, color=INK, stroke_width=3).move_to([-3.2, 0.2, 0])
        c = sq.get_center()
        fl = VGroup(Arrow(c + 2.2 * LEFT, c + 1.0 * LEFT, buff=0, color=FLOW, stroke_width=5),
                    Arrow(c + 1.0 * RIGHT, c + 2.4 * RIGHT, buff=0, color=FLOW, stroke_width=5),
                    Arrow(c + 1.0 * UP, c + 1.8 * UP, buff=0, color=FLOW, stroke_width=5),
                    Arrow(c + 1.9 * DOWN, c + 1.0 * DOWN, buff=0, color=FLOW, stroke_width=5))
        dv = VGroup(M(r"\operatorname{div}(\rho v)", size=44, color=FLOW),
                    T("net flow out, per unit of area", size=26)).arrange(DOWN, buff=0.2).move_to([3.0, 1.2, 0])
        eq2 = boxed(M(r"\partial_t \rho + \operatorname{div}(\rho\, v) = 0", size=48), color=ACC, buff=0.25)
        eq2.move_to([3.0, -0.6, 0])
        self.play(Create(sq), run_time=0.6)
        self.play(LaggedStart(*[GrowArrow(a) for a in fl], lag_ratio=0.15), run_time=1.0)
        self.hold(1.0)
        self.play(FadeIn(dv), run_time=0.7)
        self.hold(max(self.remaining() - 4.5, 0.3))
        self.play(FadeOut(eq), FadeIn(eq2), run_time=0.8)
        self.sync()

        left = VGroup(T("particles follow v", size=28), M(r"\tfrac{d}{dt}x = v_t(x)", size=40)).arrange(DOWN, buff=0.25)
        right = VGroup(T("density obeys", size=28), M(r"\partial_t \rho + \operatorname{div}(\rho v) = 0", size=40)) \
            .arrange(DOWN, buff=0.25)
        both = VGroup(left, M(r"\Longleftrightarrow", size=56, color=ACC), right).arrange(RIGHT, buff=0.6).move_to(0.6 * UP)
        fit(both, 12.5)
        cav = T("for a field of bounded steepness (course book)", size=26, color=MUTED).next_to(both, DOWN, buff=0.6)
        self.say("cont_same")
        self.play(FadeOut(VGroup(sq, fl, dv, eq2)), run_time=0.5)
        self.play(FadeIn(left), run_time=0.6)
        self.hold(1.5)
        self.play(FadeIn(both[1]), FadeIn(right), run_time=0.7)
        self.hold(1.0)
        self.play(FadeIn(cav), run_time=0.5)
        self.sync()

        # the probe form
        C = Plane(-4, 4, -1.2, 1.2, -6.0, 1.0, -2.2, 1.6)
        cx = np.linspace(-4, 4, 200)
        phi = lambda x: np.sin(0.9 * x) * np.exp(-0.06 * x * x)
        dphi = lambda x: (0.9 * np.cos(0.9 * x) - 0.12 * x * np.sin(0.9 * x)) * np.exp(-0.06 * x * x)
        cax = C.hline(0, color=DIM)
        pc = C.curve(cx, phi(cx), color=ACC, sw=4)
        pl = M(r"\varphi", size=40, color=ACC).move_to(C.p(-3.2, 1.0))
        xp = ValueTracker(-2.5)
        pdot = always_redraw(lambda: Dot(C.p(xp.get_value(), 0), color=INK, radius=0.09))
        pval = always_redraw(lambda: DashedLine(C.p(xp.get_value(), 0), C.p(xp.get_value(), phi(xp.get_value())),
                                                color=ACC, stroke_width=3))
        tangent = always_redraw(lambda: Line(C.p(xp.get_value() - 0.8, phi(xp.get_value()) - 0.8 * dphi(xp.get_value())),
                                             C.p(xp.get_value() + 0.8, phi(xp.get_value()) + 0.8 * dphi(xp.get_value())),
                                             color=MUTED, stroke_width=2))
        pf = M(r"\frac{d}{dt}\,\varphi(X_t) = \varphi'(X_t)\times\text{velocity}", size=36).move_to([4.2, 1.2, 0])
        fit(pf, 5.6)
        self.say("cont_probe")
        self.play(FadeOut(VGroup(both, cav)), run_time=0.5)
        self.hold(1.5)
        self.play(FadeIn(cax), Create(pc), FadeIn(pl), run_time=0.9)
        self.add(pval, pdot)
        self.hold(1.0)
        self.add(tangent)
        self.play(xp.animate.set_value(1.5), run_time=min(3.0, max(self.remaining() - 2.0, 1.0)))
        self.play(FadeIn(pf), run_time=0.6)
        self.sync()
        for m in (pdot, pval, tangent):
            m.clear_updaters()

        pf2 = M(r"\frac{d}{dt}\,\mathbb{E}\big[\varphi(X_t)\big] = \mathbb{E}\big[\varphi'(X_t)\, v_t(X_t)\big]",
                size=38, color=ACC).move_to([4.0, -0.4, 0])
        fit(pf2, 5.6)
        every = T("for every probe φ", size=26).next_to(pf2, DOWN, buff=0.3)
        rng = np.random.default_rng(5)
        cloud = VGroup(*[Dot(C.p(x, 0), radius=0.05, color=SRC) for x in rng.normal(-0.5, 1.2, 30)])
        nod = T("works for clouds of points too", size=26, color=MUTED).next_to(every, DOWN, buff=0.3)
        self.say("cont_probe2")
        self.play(FadeOut(VGroup(pdot, pval, tangent)), run_time=0.3)
        self.play(FadeIn(pf2, shift=0.1 * UP), run_time=0.8)
        self.hold(2.5)
        self.play(FadeIn(every), run_time=0.5)
        self.hold(max(self.remaining() - 3.5, 0.3))
        self.play(LaggedStart(*[FadeIn(d) for d in cloud], lag_ratio=0.03), FadeIn(nod), run_time=1.0)
        self.end()


# ================================================================== S06
def blob_image(center, size, color_rgb=(255, 138, 80), n=180, extent=3.0, sx=1.0, sy=1.0):
    """A Gaussian density in the plane as a soft image (orange by default)."""
    u = np.linspace(-extent, extent, n)
    G1, G2 = np.meshgrid(u, u[::-1])
    d = np.exp(-0.5 * ((G1 / sx) ** 2 + (G2 / sy) ** 2))
    rgb = np.zeros((n, n, 4), dtype=np.uint8)
    rgb[..., :3] = color_rgb
    rgb[..., 3] = (210 * d).astype(np.uint8)
    img = ImageMobject(rgb)
    img.height = size
    return img.move_to(p3(center))


class S06_ManyVelocities(RScene):
    def construct(self):
        head = self.section("2", "Moving mass")
        self.add(head)
        P = Plane(-4, 11, 0, 1, -6.0, 2.0, -2.4, 1.8)
        xs = np.linspace(-4, 11, 300)
        snaps = VGroup(*[P.density(xs, gauss(xs, 4 * t, 1 + t), t, 1.6, FLOW, fill=0.12)
                         for t in (0, 0.25, 0.5, 0.75, 1.0)])
        q = VGroup(T("we see only the densities", size=28), T("which velocity?", size=30, color=ACC)) \
            .arrange(DOWN, buff=0.25).move_to([4.6, 0.3, 0])
        self.say("many_q")
        self.play(LaggedStart(*[FadeIn(s) for s in snaps], lag_ratio=0.2), run_time=1.5)
        self.play(FadeIn(q[0]), run_time=0.5)
        self.hold(1.0)
        self.play(FadeIn(q[1]), run_time=0.5)
        self.sync()

        # on a line: the mass on the left of x fixes the flux at x
        B = Plane(-3, 7, 0, 0.3, -6.2, 1.8, -1.8, 1.6)
        bx = np.linspace(-3, 7, 300)
        dens = B.density(bx, gauss(bx, 2, 1.5), 0, B.sy(1), FLOW, fill=0.12)
        xm = 3.0
        sel = bx <= xm
        left = Polygon(B.p(-3, 0), *B.ps(bx[sel], gauss(bx[sel], 2, 1.5)), B.p(xm, 0), stroke_width=0,
                       fill_color=FLOW, fill_opacity=0.5)
        xl = M("x", size=34).next_to(B.p(xm, 0), DOWN, buff=0.2)
        arr = Arrow(B.p(xm - 0.6, 0.05), B.p(xm + 0.9, 0.05), buff=0, color=INK, stroke_width=5)
        txt = VGroup(T("mass on the left changes", size=26), T("only by crossing x", size=26),
                     T("→ flux at x is fixed", size=26, color=ACC),
                     T("→ velocity = flux ÷ density", size=26, color=ACC)).arrange(DOWN, buff=0.18, aligned_edge=LEFT)
        txt.move_to([4.6, 0.2, 0])
        self.say("many_line")
        self.play(FadeOut(snaps), FadeOut(q), run_time=0.5)
        self.play(FadeIn(axis_line(B, 0, ())), FadeIn(dens), FadeIn(left), FadeIn(xl), run_time=0.7)
        self.play(FadeIn(txt[0]), FadeIn(txt[1]), GrowArrow(arr), run_time=0.8)
        self.hold(1.2)
        self.play(FadeIn(txt[2]), run_time=0.5)
        self.hold(1.2)
        self.play(FadeIn(txt[3]), run_time=0.5)
        self.sync()

        # in the plane: the rotation of a round blob
        C = np.array([-2.6, -0.4, 0])
        R0 = 0.95          # scene units per unit of the blob
        blob = blob_image(C, 6 * R0)
        rng = np.random.default_rng(8)
        pts = rng.standard_normal((26, 2)) * 0.95
        ang = ValueTracker(0.0)
        def rot(p, a):
            ca, sa = np.cos(a), np.sin(a)
            return np.array([ca * p[0] - sa * p[1], sa * p[0] + ca * p[1]])
        dots = VGroup(*[always_redraw(lambda p=p: Dot(C + R0 * p3(rot(p, ang.get_value())), radius=0.07,
                                                     color=BAD)) for p in pts])
        lab = VGroup(T("every particle turns", size=26), T("the density never changes", size=26, color=ACC)) \
            .arrange(DOWN, buff=0.2).move_to([3.4, 1.0, 0])
        self.say("many_rot")
        self.play(FadeOut(Group(*[m for m in self.mobjects if m is not head])), run_time=0.5)
        self.play(FadeIn(blob), run_time=0.6)
        self.add(dots)
        self.play(ang.animate.set_value(2.2), FadeIn(lab[0]), run_time=2.4, rate_func=linear)
        self.play(ang.animate.set_value(4.4), FadeIn(lab[1]), run_time=2.4, rate_func=linear)
        self.sync()

        circles = VGroup(*[DashedVMobject(Circle(radius=r * R0, color=MUTED, stroke_width=2), num_dashes=40).move_to(C)
                           for r in (0.8, 1.6, 2.4)])
        tang = VGroup(*[Arrow(C + R0 * r * np.array([np.cos(a), np.sin(a), 0]),
                              C + R0 * r * np.array([np.cos(a), np.sin(a), 0])
                              + 0.45 * r * np.array([-np.sin(a), np.cos(a), 0]),
                              buff=0, color=BAD, stroke_width=4, max_tip_length_to_length_ratio=0.3)
                        for r in (0.8, 1.6, 2.4) for a in np.linspace(0, 2 * np.pi, 6, endpoint=False) + 0.3 * r])
        why = VGroup(T("arrows along the circles", size=26), T("of constant density;", size=26),
                     T("no squeezing, no stretching", size=26)).arrange(DOWN, buff=0.15).move_to([3.4, -0.9, 0])
        self.say("many_rot_why")
        self.play(ang.animate.set_value(6.0), run_time=1.0, rate_func=linear)
        for d in dots:
            d.clear_updaters()
        self.play(FadeOut(dots), Create(circles), run_time=0.8)
        self.play(LaggedStart(*[GrowArrow(a) for a in tang], lag_ratio=0.03), FadeIn(why[:2]), run_time=1.2)
        self.hold(1.0)
        self.play(FadeIn(why[2]), run_time=0.5)
        self.sync()

        sw = VGroup(T("swirl:", size=30, color=BAD, weight=BOLD),
                    T("moves the particles,", size=26), T("not the density", size=26)).arrange(DOWN, buff=0.15)
        sw.move_to([3.4, 1.0, 0])
        add = M(r"v \;+\; \text{swirl}", size=40).move_to([3.4, -0.9, 0])
        add[0][1:].set_color(BAD)
        same = T("same motion of the density", size=26, color=ACC).next_to(add, DOWN, buff=0.25)
        self.say("many_add")
        self.play(FadeOut(lab), FadeOut(why), run_time=0.4)
        self.play(FadeIn(sw), run_time=0.7)
        self.hold(max(self.remaining() - 4.0, 0.5))
        self.play(FadeIn(add), run_time=0.6)
        self.play(FadeIn(same), run_time=0.5)
        self.sync()

        en = VGroup(T("energy = average squared speed", size=26)).move_to([3.4, 2.2, 0])
        chart = hbars([("standing still", 0.0, MUTED), ("rotation", D["rot_energy"], BAD)], max_value=2.0,
                      width=2.4, fmt="{:.0f}", size=24)
        chart.move_to([3.6, 0.6, 0])
        note = VGroup(T("speed = distance to the centre", size=24, color=MUTED),
                      T("average squared distance: 1 + 1 = 2", size=24, color=MUTED)).arrange(DOWN, buff=0.12)
        note.next_to(chart, DOWN, buff=0.35)
        self.say("many_cost")
        self.play(FadeOut(VGroup(sw, add, same)), run_time=0.4)
        self.play(FadeIn(en), run_time=0.5)
        self.hold(1.8)
        self.play(*grow_bars(chart), run_time=1.0)
        self.play(FadeIn(note[0]), run_time=0.5)
        self.hold(2.0)
        self.play(FadeIn(note[1]), run_time=0.5)
        self.sync()

        # gradient of a hill
        self.say("many_grad_def")
        self.play(FadeOut(Group(blob, circles, tang, en, chart, note)), run_time=0.5)
        H = np.array([-2.6, -0.4, 0])
        f = lambda x, y: np.exp(-0.5 * ((x - 0.3) ** 2 / 1.6 + (y + 0.2) ** 2 / 0.8))
        contours = VGroup()
        for lev in (0.15, 0.35, 0.55, 0.75, 0.92):
            r = np.sqrt(-2 * np.log(lev))
            contours.add(Ellipse(width=2 * r * np.sqrt(1.6), height=2 * r * np.sqrt(0.8), color=MUTED,
                                 stroke_width=2).move_to(H + np.array([0.3, -0.2, 0])))
        def grad(x, y):
            v = f(x, y)
            return np.array([-(x - 0.3) / 1.6 * v, -(y + 0.2) / 0.8 * v, 0])
        garr = VGroup(*[Arrow(H + np.array([x, y, 0]), H + np.array([x, y, 0]) + 1.3 * grad(x, y), buff=0,
                              color=FLOW, stroke_width=4, max_tip_length_to_length_ratio=0.35)
                        for x in np.arange(-2.4, 3.0, 0.8) for y in np.arange(-2.0, 1.9, 0.75)
                        if np.linalg.norm(grad(x, y)) > 0.08])
        gl = VGroup(M(r"\nabla f", size=44, color=FLOW), T("points where f grows fastest;", size=26),
                    T("length = the steepest slope", size=26)).arrange(DOWN, buff=0.2).move_to([3.4, 0.6, 0])
        self.play(Create(contours), run_time=1.0)
        self.hold(1.0)
        self.play(LaggedStart(*[GrowArrow(a) for a in garr], lag_ratio=0.02), FadeIn(gl), run_time=1.4)
        self.sync()

        gp = M(r"\frac{d}{dt}\,\mathbb{E}\big[\varphi(X_t)\big] = \mathbb{E}\big[\nabla\varphi(X_t)\cdot v_t(X_t)\big]",
               size=34).move_to([3.4, -2.2, 0])
        fit(gp, 6.6)
        dp = VGroup(T("dot product:", size=24, color=MUTED), M(r"a \cdot b = a_1 b_1 + a_2 b_2", size=32)) \
            .arrange(RIGHT, buff=0.2).move_to([3.4, -3.15, 0])
        self.say("many_grad_probe")
        self.play(FadeIn(gp, shift=0.1 * UP), run_time=0.8)
        self.hold(max(0.55 * self.dur("many_grad_probe") - 0.8, 0.3))
        self.play(FadeIn(dp), run_time=0.6)
        self.sync()

        box = boxed(VGroup(T("least energy", size=30, color=ACC),
                           T("⇔ a gradient field, at each time", size=28)).arrange(DOWN, buff=0.2), color=ACC)
        box.move_to([0, 1.2, 0])
        cb = T("course book", size=22, color=MUTED).next_to(box, DOWN, buff=0.15)
        self.say("many_gradient")
        self.play(FadeOut(VGroup(contours, garr, gl, dp)), gp.animate.move_to([0, -2.6, 0]), run_time=0.6)
        self.hold(max(self.dur("many_gradient") - 4.5, 0.5))
        self.play(FadeIn(box), FadeIn(cb), run_time=0.8)
        self.sync()

        w1 = M(r"v = \nabla\psi + w", size=40).move_to([-3.2, 0.6, 0])
        w1[0][-1].set_color(BAD)
        lw = T("w = v − ∇ψ moves no density: a swirl", size=24, color=BAD).next_to(w1, DOWN, buff=0.2)
        w2 = M(r"\mathbb{E}\big[\nabla\varphi\cdot w\big] = 0", size=38).move_to([-3.2, -0.8, 0])
        w2b = M(r"\varphi = \psi:\ \ \mathbb{E}\big[\nabla\psi\cdot w\big] = 0", size=38).move_to([-3.2, -0.8, 0])
        lperp = T("perpendicular on average", size=24, color=MUTED).next_to(w2b, DOWN, buff=0.2)
        A, B, C = np.array([1.9, -1.2, 0]), np.array([5.3, -1.2, 0]), np.array([5.3, 0.9, 0])
        tri = VGroup(Line(A, B, color=FLOW, stroke_width=5), Line(B, C, color=BAD, stroke_width=5),
                     Line(A, C, color=INK, stroke_width=4),
                     Square(side_length=0.25, color=MUTED, stroke_width=2).move_to(B + np.array([-0.125, 0.125, 0])))
        tl = VGroup(M(r"\nabla\psi", size=34, color=FLOW).next_to(Line(A, B), DOWN, buff=0.15),
                    M(r"w", size=34, color=BAD).next_to(Line(B, C), RIGHT, buff=0.15),
                    M(r"v", size=34).move_to((A + C) / 2 + np.array([-0.3, 0.3, 0])))
        w3 = M(r"\text{energy}(v) = \text{energy}(\nabla\psi) + \text{energy}(w)", size=36, color=ACC)
        w3.move_to([-0.6, -2.3, 0])
        lp = T("Pythagoras", size=24, color=MUTED).next_to(w3, RIGHT, buff=0.3)
        self.say("many_why")
        self.play(FadeOut(gp), box.animate.move_to([0, 2.2, 0]), FadeOut(cb), run_time=0.5)
        self.play(FadeIn(w1), run_time=0.6)
        self.hold(1.5)
        self.play(FadeIn(lw), run_time=0.6)
        self.hold(1.5)
        self.play(FadeIn(w2), run_time=0.6)
        self.hold(3.5)
        self.play(ReplacementTransform(w2, w2b), run_time=0.8)
        self.play(FadeIn(lperp), Create(tri), FadeIn(tl), run_time=1.0)
        self.hold(max(self.remaining() - 3.0, 0.3))
        self.play(FadeIn(w3), FadeIn(lp), run_time=0.7)
        self.sync()

        trap = tag("a motion of the density does not fix v (except on a line)", BAD, size=24).move_to([0, -3.2, 0])
        self.say("many_trap")
        self.play(FadeIn(trap), run_time=0.6)
        self.sync()

        rec = bullets(["a velocity field moves the particles",
                       "density: continuity equation, mass conserved",
                       "many fields move the same densities",
                       "the gradient field has the least energy"], size=28)
        rec.move_to(0.2 * DOWN)
        self.play(FadeOut(Group(*[m for m in self.mobjects if m is not head])), run_time=0.6)
        self.reveal("many_recap", list(rec))
        self.end()


# ================================================================== S07
class S07_OneParticle(RScene):
    def construct(self):
        head = self.section("3", "The cheapest motion")
        P = Plane(-4, 11, 0, 1, -5.0, 5.0, -2.0, 1.6)
        a0, a1 = bell_pair(P, scale=2.0)
        l0 = M(r"\alpha_0", size=36, color=SRC).next_to(P.p(-4, 0), LEFT, buff=0.15)
        l1 = M(r"\alpha_1", size=36, color=TGT).next_to(P.p(-4, 1), LEFT, buff=0.15)
        qm = T("which motion costs the least?", size=30, color=ACC).move_to(P.p(3.5, 0.5))
        self.say("one_title")
        self.play(FadeIn(head), run_time=0.6)
        hl = VGroup(P.hline(0), P.hline(1))
        self.play(FadeIn(VGroup(hl, a0, a1, l0, l1)), run_time=0.7)
        self.hold(1.5)
        self.play(FadeIn(qm), run_time=0.6)
        self.sync()

        # one particle from x to y
        L = Plane(0, 1, 0, 1, -5.5, 5.5, 1.3, 1.3)
        track = Line(L.p(0, 0), L.p(1, 0), color=DIM, stroke_width=3)
        dx = Dot(L.p(0, 0), color=SRC, radius=0.1)
        dy = Dot(L.p(1, 0), color=TGT, radius=0.1)
        lx = M("x", size=36, color=SRC).next_to(dx, DOWN, buff=0.15)
        ly = M("y", size=36, color=TGT).next_to(dy, DOWN, buff=0.15)
        clock = T("time from 0 to 1", size=26, color=MUTED).next_to(track, UP, buff=0.3)
        self.say("one_start")
        self.play(FadeOut(VGroup(hl, a0, a1, l0, l1, qm)), run_time=0.5)
        self.play(Create(track), FadeIn(dx), FadeIn(dy), FadeIn(lx), FadeIn(ly), run_time=0.7)
        mover = Dot(L.p(0, 0), color=ACC, radius=0.09)
        self.add(mover)
        self.play(mover.animate.move_to(L.p(1, 0)), FadeIn(clock), run_time=1.5)
        self.sync()

        en = M(r"\text{energy} = \text{velocity}^2", size=40).move_to([0, 0.2, 0])
        nohalf = T("(no factor ½, as in the course book)", size=24, color=MUTED).next_to(en, DOWN, buff=0.25)
        self.say("one_energy")
        self.play(FadeIn(en), run_time=0.7)
        self.hold(1.5)
        self.play(FadeIn(nohalf), run_time=0.5)
        self.sync()

        # graph of energy against time
        G = Plane(0, 1, 0, 4.4, -5.6, -1.0, -3.2, 0.2)
        gax = VGroup(Line(G.p(0, 0), G.p(1.05, 0), color=DIM), Line(G.p(0, 0), G.p(0, 4.4), color=DIM),
                     T("t", size=24, color=MUTED).next_to(G.p(1.05, 0), RIGHT, buff=0.1),
                     T("energy", size=24, color=MUTED).next_to(G.p(0, 4.4), UP, buff=0.1))
        tt = np.linspace(0, 1, 100)
        e_curve = 1.0 + 1.2 * np.sin(2 * np.pi * tt) ** 2
        area = Polygon(G.p(0, 0), *G.ps(tt, e_curve), G.p(1, 0), stroke_width=0, fill_color=ACC, fill_opacity=0.35)
        ecv = G.curve(tt, e_curve, color=ACC, sw=3)
        act = VGroup(T("action", size=30, color=ACC, weight=BOLD),
                     M(r"= \int_0^1 \text{velocity}^2 \, dt", size=40)).arrange(RIGHT, buff=0.2).move_to([3.0, -1.4, 0])
        self.say("one_action")
        self.play(FadeOut(nohalf), en.animate.scale(0.8).move_to([3.0, 0.0, 0]), run_time=0.5)
        self.play(FadeIn(gax), Create(ecv), run_time=0.8)
        self.hold(0.8)
        self.play(FadeIn(area), FadeIn(act), run_time=0.8)
        self.sync()

        # two trips
        self.say("one_trips")
        self.play(FadeOut(VGroup(gax, ecv, area, act, en, track, dx, dy, lx, ly, clock, mover)), run_time=0.5)
        G1 = Plane(0, 1, 0, 4.4, -6.0, -1.4, -2.8, 0.6)
        G2 = Plane(0, 1, 0, 4.4, 1.0, 5.6, -2.8, 0.6)
        def axes(G):
            return VGroup(Line(G.p(0, 0), G.p(1.05, 0), color=DIM), Line(G.p(0, 0), G.p(0, 4.4), color=DIM),
                          T("t", size=22, color=MUTED).next_to(G.p(1.05, 0), RIGHT, buff=0.1),
                          T("energy", size=22, color=MUTED).next_to(G.p(0, 4.4), UP, buff=0.1))
        r1 = Polygon(G1.p(0, 0), G1.p(0, 1), G1.p(1, 1), G1.p(1, 0), stroke_width=2, color=OPT, fill_color=OPT,
                     fill_opacity=0.35)
        r2 = Polygon(G2.p(0, 0), G2.p(0, 4), G2.p(0.5, 4), G2.p(0.5, 0), stroke_width=2, color=BAD, fill_color=BAD,
                     fill_opacity=0.35)
        t1 = T(f"constant velocity 1: action {D['trip_const']:.0f}", size=26, color=OPT).next_to(G1.p(0.5, 0), DOWN, buff=0.4)
        t2 = T(f"velocity 2, then 0: action {D['trip_halfstop']:.0f}", size=26, color=BAD).next_to(G2.p(0.5, 0), DOWN, buff=0.4)
        # small tracks with moving dots
        k1 = Line(G1.p(0, 4.9), G1.p(1, 4.9), color=DIM)
        k2 = Line(G2.p(0, 4.9), G2.p(1, 4.9), color=DIM)
        s = ValueTracker(0)
        d1 = always_redraw(lambda: Dot(G1.p(s.get_value(), 4.9), color=OPT, radius=0.09))
        d2 = always_redraw(lambda: Dot(G2.p(min(2 * s.get_value(), 1.0), 4.9), color=BAD, radius=0.09))
        self.play(FadeIn(axes(G1)), FadeIn(axes(G2)), FadeIn(k1), FadeIn(k2), run_time=0.6)
        self.add(d1, d2)
        self.play(s.animate.set_value(1), run_time=2.0, rate_func=linear)
        self.play(FadeIn(r1), FadeIn(t1), run_time=0.7)
        self.hold(2.5)
        self.play(FadeIn(r2), FadeIn(t2), run_time=0.7)
        self.sync()
        d1.clear_updaters(); d2.clear_updaters()

        j = VGroup(M(r"(\text{average})^2 \;\le\; \text{average of the squares}", size=38, color=ACC),
                   M(r"2 \text{ and } 0:\quad 1^2 = 1 \;\le\; \tfrac{4 + 0}{2} = 2", size=36),
                   T("difference = average squared distance to the average ≥ 0", size=26, color=MUTED)) \
            .arrange(DOWN, buff=0.35).move_to([0, 0.3, 0])
        fit(j, 12.5)
        self.say("one_jensen")
        self.play(FadeOut(Group(*[m for m in self.mobjects if m is not head])), run_time=0.5)
        self.play(FadeIn(j[0]), run_time=0.8)
        self.hold(2.5)
        self.play(FadeIn(j[1]), run_time=0.7)
        self.hold(2.0)
        self.play(FadeIn(j[2]), run_time=0.6)
        self.sync()

        ap = M(r"\int_0^1 \text{velocity}^2\,dt \;\ge\; \Big(\int_0^1 \text{velocity}\,dt\Big)^2 = |y - x|^2", size=40)
        ap.move_to([0, -2.1, 0])
        fit(ap, 12.5)
        self.say("one_apply")
        self.play(j.animate.shift(0.7 * UP), run_time=0.5)
        self.hold(max(self.dur("one_apply") - 4.0, 0.5))
        self.play(FadeIn(ap, shift=0.1 * UP), run_time=0.8)
        self.sync()

        eqc = VGroup(T("equality ⇔ constant velocity:", size=28, color=OPT),
                     T("a straight line at constant speed", size=28, color=OPT)).arrange(DOWN, buff=0.15)
        eqc.move_to([0, -3.1, 0])
        self.say("one_equal")
        self.play(ap.animate.shift(0.4 * UP), run_time=0.4)
        self.play(FadeIn(eqc), run_time=0.7)
        self.end()


# ================================================================== S08
class S08_Theorem(RScene):
    def construct(self):
        head = self.section("3", "The cheapest motion")
        self.add(head)
        P = Plane(-4, 11, 0, 1, -5.9, 1.9, -2.3, 1.5)
        a0, a1 = bell_pair(P, scale=2.0)
        frame = space_time(P, (-2, 0, 2, 4, 6, 8, 10))
        z = load_npz("re_fans.npz")
        tg, fm = z["t"], z["fm"]
        idx = np.linspace(0, fm.shape[1] - 1, 9).round().astype(int)
        curves = VGroup(*[P.curve(fm[:, i], tg, color=FLOW, sw=3) for i in idx])
        RX, CW = 4.55, 4.6
        lab = VGroup(T("action of the motion", size=26), T("= average of the", size=26),
                     T("particles' actions", size=26)).arrange(DOWN, buff=0.12).move_to([RX, 1.2, 0])
        self.say("bb_action")
        self.play(FadeIn(frame), FadeIn(a0), FadeIn(a1), run_time=0.7)
        self.play(LaggedStart(*[Create(c) for c in curves], lag_ratio=0.1), run_time=2.0)
        self.play(FadeIn(lab), run_time=0.6)
        self.sync()

        form = fit(M(r"\int_0^1 \mathbb{E}_{X \sim \alpha_t} |v_t(X)|^2 \, dt", size=40), CW).move_to([RX, -0.3, 0])
        sub = VGroup(T("average over α_t,", size=24, color=MUTED), T("then add up over time", size=24, color=MUTED)) \
            .arrange(DOWN, buff=0.08).next_to(form, DOWN, buff=0.2)
        self.say("bb_formula")
        self.play(FadeIn(form), run_time=0.8)
        self.hold(1.5)
        self.play(FadeIn(sub), run_time=0.5)
        self.sync()

        thm = boxed(VGroup(T("Benamou–Brenier (2000)", size=28, color=ACC, weight=BOLD),
                           M(r"\min_{\text{motions } \alpha_0 \to \alpha_1} \text{action} = W_2^2", size=40))
                    .arrange(DOWN, buff=0.25), color=ACC, buff=0.3)
        fit(thm, CW + 0.2).move_to([RX, 1.0, 0])
        self.say("bb_theorem")
        self.play(FadeOut(VGroup(lab, form, sub)), run_time=0.5)
        self.play(FadeIn(thm, shift=0.1 * UP), run_time=0.9)
        self.sync()

        lines = VGroup(*[Line(P.p(zz, 0), P.p(4 + 2 * zz, 1), color=OPT, stroke_width=3)
                         for zz in NORM_Q])
        mn = T("minimiser: McCann", size=28, color=OPT).next_to(thm, DOWN, buff=0.45)
        self.say("bb_minimiser")
        self.play(curves.animate.set_stroke(opacity=0.25), run_time=0.4)
        self.play(LaggedStart(*[Create(l) for l in lines], lag_ratio=0.08), FadeIn(mn), run_time=1.6)
        self.sync()

        mean = VGroup(T("where? (static)", size=26), T("how? (dynamic)", size=26),
                      T("same answer: the optimal map", size=26, color=ACC)).arrange(DOWN, buff=0.15)
        fit(mean, CW).next_to(mn, DOWN, buff=0.4)
        self.say("bb_meaning")
        self.play(FadeOut(curves), run_time=0.4)
        self.play(FadeIn(mean[0]), run_time=0.5)
        self.hold(1.5)
        self.play(FadeIn(mean[1]), run_time=0.5)
        self.hold(1.5)
        self.play(FadeIn(mean[2]), run_time=0.5)
        self.end()


# ================================================================== S09
class S09_Proof(RScene):
    def construct(self):
        head = self.section("3", "The cheapest motion")
        self.add(head)
        RX, CW = 4.55, 4.6
        t1 = tag("1  no motion does better", ACC, size=24)
        t2 = tag("2  McCann reaches W₂²", OPT, size=24)
        tags = VGroup(t1, t2).arrange(DOWN, buff=0.3, aligned_edge=LEFT).move_to([RX, 2.3, 0])
        self.say("pf_two")
        self.play(FadeIn(t1), run_time=0.5)
        self.play(FadeIn(t2), run_time=0.5)
        self.sync()

        P = Plane(-4, 11, 0, 1, -5.9, 1.9, -2.3, 1.5)
        a0, a1 = bell_pair(P, scale=2.0)
        frame = space_time(P, (-2, 0, 2, 4, 6, 8, 10))
        rng = np.random.default_rng(3)
        tg = np.linspace(0, 1, 60)
        x0s = np.array([-1.6, -0.9, -0.3, 0.3, 0.9, 1.6])
        x1s = np.array([1.5, 6.5, 3.0, 8.0, 0.8, 5.0])
        wig = VGroup(*[P.curve((1 - tg) * a + tg * b + 1.3 * np.sin(np.pi * tg) * np.sin(3 * np.pi * tg + k),
                               tg, color=FLOW, sw=3) for k, (a, b) in enumerate(zip(x0s, x1s))])
        ends = VGroup(*[VGroup(Dot(P.p(a, 0), color=SRC, radius=0.07), Dot(P.p(b, 1), color=TGT, radius=0.07))
                        for a, b in zip(x0s, x1s)])
        l0 = M("X_0", size=32, color=SRC).next_to(P.p(x0s[0], 0), LEFT, buff=0.3).shift(0.3 * UP)
        l1 = M("X_1", size=32, color=TGT).next_to(P.p(x1s[3], 1), UP, buff=0.15)
        self.say("pf_ge1")
        self.play(FadeIn(frame), FadeIn(a0), FadeIn(a1), t2.animate.set_opacity(0.35), run_time=0.7)
        self.play(LaggedStart(*[Create(c) for c in wig], lag_ratio=0.1), run_time=1.6)
        self.play(FadeIn(ends), FadeIn(l0), FadeIn(l1), run_time=0.6)
        self.sync()

        c1 = M(r"\text{action} \ge \mathbb{E}\,|X_1 - X_0|^2", size=38).move_to([RX, 0.9, 0])
        why1 = VGroup(T("one particle:", size=24, color=MUTED), T("action ≥ squared distance", size=24, color=MUTED)) \
            .arrange(DOWN, buff=0.08).next_to(c1, DOWN, buff=0.15)
        segs = VGroup(*[DashedLine(P.p(a, 0), P.p(b, 1), color=MUTED, stroke_width=2) for a, b in zip(x0s, x1s)])
        self.say("pf_ge2")
        self.play(Create(segs), run_time=0.8)
        self.hold(1.5)
        self.play(FadeIn(c1), FadeIn(why1), run_time=0.7)
        self.sync()

        c2 = M(r"\ge W_2^2", size=40, color=ACC).move_to([RX, -0.4, 0])
        why2 = T("(X₀, X₁) is a coupling", size=24, color=MUTED).next_to(c2, DOWN, buff=0.15)
        self.say("pf_ge3")
        self.hold(max(self.dur("pf_ge3") - 3.0, 0.5))
        self.play(FadeIn(c2), FadeIn(why2), run_time=0.7)
        self.sync()

        lines = VGroup(*[Line(P.p(zz, 0), P.p(4 + 2 * zz, 1), color=OPT, stroke_width=3) for zz in NORM_Q])
        c3 = VGroup(T("McCann:", size=26, color=OPT),
                    M(r"\text{action} = \mathbb{E}\,|T(X) - X|^2 = W_2^2", size=34, color=OPT)).arrange(DOWN, buff=0.12)
        fit(c3, CW).move_to([RX, -1.9, 0])
        self.say("pf_le")
        self.play(FadeOut(VGroup(wig, ends, l0, l1, segs)), t2.animate.set_opacity(1), t1.animate.set_opacity(0.35),
                  run_time=0.6)
        self.play(LaggedStart(*[Create(l) for l in lines], lag_ratio=0.08), run_time=1.4)
        self.hold(max(self.remaining() - 3.0, 0.3))
        self.play(FadeIn(c3), run_time=0.7)
        self.sync()

        det = VGroup(T("one velocity per place:", size=24), T("the lines never meet before t = 1", size=24, color=OPT)) \
            .arrange(DOWN, buff=0.1)
        fit(det, CW).move_to([RX, -3.05, 0])
        self.say("pf_detail")
        self.play(Indicate(lines, color=OPT, scale_factor=1.02), FadeIn(det), run_time=1.2)
        self.sync()

        box = boxed(VGroup(T("optimal motion =", size=30, color=ACC),
                           T("optimal coupling", size=30, color=OPT),
                           T("+ straight lines at constant speed", size=30, color=OPT)).arrange(DOWN, buff=0.2),
                    color=ACC)
        self.say("pf_read")
        self.play(FadeOut(Group(*[m for m in self.mobjects if m is not head])), run_time=0.6)
        self.play(FadeIn(box, shift=0.1 * UP), run_time=0.9)
        self.end()


# ================================================================== S10
class S10_Paths(RScene):
    def construct(self):
        head = self.section("3", "The cheapest motion")
        self.add(head)
        z = load_npz("paths.npz")
        # right top: the bell that moves along the chosen path
        B = Plane(-4, 11, 0, 1, 1.2, 6.8, 1.15, 2.3)
        bx = np.linspace(-4, 11, 300)
        bax = axis_line(B, 0, (0, 4, 8))
        mu, sg = ValueTracker(0.0), ValueTracker(1.0)
        bell = always_redraw(lambda: B.density(bx, gauss(bx, mu.get_value(), sg.get_value()), 0, 2.0, FLOW, fill=0.25))
        bname = M(r"\mathcal{N}(\mu_t,\ \sigma_t^2)", size=34, color=FLOW).move_to([4.0, 3.2, 0])
        self.say("gp_family")
        self.play(FadeIn(bax), FadeIn(bname), run_time=0.6)
        self.add(bell)
        self.play(mu.animate.set_value(2.0), sg.animate.set_value(1.7), run_time=1.6)
        self.play(mu.animate.set_value(4.0), sg.animate.set_value(1.2), run_time=1.4)
        self.play(mu.animate.set_value(0.0), sg.animate.set_value(1.0), run_time=1.2)
        self.sync()

        zz = 0.8
        dot = always_redraw(lambda: Dot(B.p(mu.get_value() + sg.get_value() * zz, 0), color=ACC, radius=0.08))
        LX = -3.4
        f1 = M(r"X_t = \mu_t + \sigma_t\, z", size=38).move_to([LX, 1.5, 0])
        f2 = M(r"\text{velocity} = \dot\mu_t + \dot\sigma_t\, z", size=38).move_to([LX, 0.6, 0])
        f2n = T("a dot over a letter: its rate of change in time", size=24, color=MUTED).next_to(f2, DOWN, buff=0.2)
        fit(f2n, 6.4)
        self.say("gp_particle")
        self.add(dot)
        self.play(FadeIn(f1), run_time=0.6)
        self.play(mu.animate.set_value(3.0), sg.animate.set_value(1.6), run_time=1.6)
        self.hold(max(self.remaining() - 5.0, 0.3))
        self.play(FadeIn(f2), run_time=0.6)
        self.hold(1.5)
        self.play(FadeIn(f2n), run_time=0.5)
        self.sync()

        f3 = M(r"\text{energy} = \mathbb{E}\big[(\dot\mu + \dot\sigma z)^2\big] = \dot\mu^2 + \dot\sigma^2", size=36)
        fit(f3, 6.6).move_to([LX, -1.0, 0])
        f3n = M(r"\mathbb{E}\,z = 0, \quad \mathbb{E}\,z^2 = 1", size=32, color=MUTED).next_to(f3, DOWN, buff=0.25)
        self.say("gp_energy")
        self.hold(1.0)
        self.play(FadeIn(f3n), run_time=0.6)
        self.hold(max(self.remaining() - 3.0, 0.3))
        self.play(FadeIn(f3), run_time=0.7)
        self.sync()

        # the (mu, sigma) plane, same scale on both axes
        G = Plane(-0.4, 4.6, 0.6, 2.6, -6.4, -0.9, -2.9, -0.7)
        gax = VGroup(Line(G.p(-0.4, 0.6), G.p(4.6, 0.6), color=DIM, stroke_width=2),
                     Line(G.p(-0.4, 0.6), G.p(-0.4, 2.6), color=DIM, stroke_width=2))
        for k in range(5):
            gax.add(Line(G.p(k, 0.6) + 0.07 * UP, G.p(k, 0.6) + 0.07 * DOWN, color=DIM, stroke_width=2),
                    T(str(k), size=22, color=MUTED).next_to(G.p(k, 0.6), DOWN, buff=0.12))
        for k in (1, 2):
            gax.add(Line(G.p(-0.4, k) + 0.07 * LEFT, G.p(-0.4, k) + 0.07 * RIGHT, color=DIM, stroke_width=2),
                    T(str(k), size=22, color=MUTED).next_to(G.p(-0.4, k), LEFT, buff=0.12))
        gax.add(M(r"\mu", size=34, color=MUTED).next_to(G.p(4.6, 0.6), RIGHT, buff=0.15),
                M(r"\sigma", size=34, color=MUTED).next_to(G.p(-0.4, 2.6), UP, buff=0.12))
        p0 = Dot(G.p(0, 1), color=SRC, radius=0.1)
        p1 = Dot(G.p(4, 2), color=TGT, radius=0.1)
        l0 = M(r"\alpha_0", size=32, color=SRC).next_to(p0, DOWN + RIGHT, buff=0.08)
        l1 = M(r"\alpha_1", size=32, color=TGT).next_to(p1, RIGHT, buff=0.12)
        en2 = M(r"\text{energy} = \dot\mu^2 + \dot\sigma^2", size=34).move_to([LX, 1.4, 0])
        en2n = T("= squared speed of the point", size=24, color=MUTED).next_to(en2, DOWN, buff=0.15)
        self.say("gp_plane")
        self.play(FadeOut(VGroup(f1, f2, f2n, f3n)), ReplacementTransform(f3, en2), FadeOut(dot),
                  mu.animate.set_value(0.0), sg.animate.set_value(1.0), run_time=0.7)
        self.play(FadeIn(gax), run_time=0.6)
        self.play(FadeIn(en2n), run_time=0.5)
        self.hold(max(self.remaining() - 2.5, 0.3))
        self.play(FadeIn(p0), FadeIn(l0), FadeIn(p1), FadeIn(l1), run_time=0.7)
        self.sync()

        rows = [("straight", D["path_straight_action"], OPT), ("bent", D["path_bent_action"], FLOW),
                ("corner", D["path_corner_action"], FLOW), ("slow, then fast", D["path_clock_action"], FLOW),
                ("mixture", D["path_mixture_action"], BAD)]
        chart = hbars(rows, max_value=D["path_mixture_action"], width=2.2, size=24, fmt="{:.2f}")
        for r, (_, v, _) in zip(chart, rows):          # whole numbers without decimals
            if abs(v - round(v)) < 1e-9:
                r[2].become(T(f"{v:.0f}", size=24, color=r[2].get_color()).move_to(r[2], aligned_edge=LEFT))
        fit(chart, 5.4).move_to([3.5, -1.5, 0])
        ctitle = T("action", size=26, color=MUTED).next_to(chart, UP, buff=0.3)
        mover = Dot(G.p(0, 1), color=ACC, radius=0.09)

        def run(path, color, run_time=2.4, dashed=False):
            curve = G.curve(path[:, 0], path[:, 1], color=color, sw=4)
            if dashed:
                curve = DashedVMobject(curve, num_dashes=40)
            n = len(path) - 1

            def upd(m, a):
                i = min(int(a * n), n - 1)
                w = a * n - i
                q = (1 - w) * path[i] + w * path[i + 1]
                mover.move_to(G.p(q[0], q[1]))
                mu.set_value(q[0]); sg.set_value(q[1])
            self.add(mover)
            self.play(Create(curve), UpdateFromAlphaFunc(mover, upd), run_time=run_time, rate_func=linear)
            return curve

        def show_row(i):
            r = chart[i]
            self.play(FadeIn(r[0]), GrowFromEdge(r[1], LEFT), FadeIn(r[2]), run_time=0.7)

        self.say("gp_straight")
        self.play(FadeIn(ctitle), run_time=0.4)
        c_str = run(z["straight"], OPT)
        self.hold(max(self.remaining() - 3.0, 0.3))
        show_row(0)
        self.sync()

        self.say("gp_bent")
        c_bent = run(z["bent"], FLOW)
        self.hold(max(self.remaining() - 1.5, 0.3))
        show_row(1)
        self.sync()

        self.say("gp_corner")
        self.play(c_bent.animate.set_stroke(opacity=0.3), run_time=0.3)
        c_cor = run(z["corner"], FLOW, dashed=True)
        self.hold(max(self.remaining() - 1.5, 0.3))
        show_row(2)
        self.sync()

        ticks = VGroup(*[Dot(G.p(*z["clock"][k]), color=ACC, radius=0.06) for k in range(0, 101, 10)])
        tlab = T("dots: equal steps of time", size=24, color=MUTED).next_to(G.p(2.1, 2.6), UP, buff=0.1)
        frac = M(r"= \tfrac{4}{3} \times 17", size=32, color=FLOW).next_to(chart[3], RIGHT, buff=0.2)
        self.say("gp_clock")
        self.play(c_cor.animate.set_stroke(opacity=0.3), c_str.animate.set_stroke(opacity=0.5), run_time=0.3)
        c_clk = run(z["clock"], FLOW, run_time=3.0)
        self.play(FadeIn(ticks), FadeIn(tlab), run_time=0.6)
        self.hold(max(self.remaining() - 4.0, 0.3))
        show_row(3)
        self.hold(1.0)
        self.play(FadeIn(frac), run_time=0.5)
        self.sync()

        unev = tag("uneven speed costs more", BAD, size=24).move_to([LX, 0.35, 0])
        self.say("gp_clock_why")
        self.play(FadeIn(unev), run_time=0.6)
        self.sync()

        nomix = T("the mixture: not Gaussian, no point here", size=24, color=BAD).move_to([LX, 0.35, 0])
        fit(nomix, 6.0)
        self.say("gp_mixture")
        self.play(FadeOut(unev), run_time=0.3)
        self.play(FadeIn(nomix), run_time=0.6)
        mlen = T(f"its length {D['path_mixture_length']:.2f} > W₂ = {D['path_straight_length']:.2f}", size=24,
                 color=BAD).move_to(tlab.get_center())
        fit(mlen, 6.0)
        self.hold(max(self.remaining() - 7.5, 0.3))
        show_row(4)
        self.hold(max(self.remaining() - 3.5, 0.3))
        self.play(FadeOut(ticks), FadeOut(tlab), FadeIn(mlen), run_time=0.6)
        self.sync()

        # energy of the mixture against time
        E = Plane(0, 1, 0, 130, -6.2, -0.9, -2.9, 0.9)
        et, ee = z["mix_t"], z["mix_e"]
        keep = ee <= 130
        eax = VGroup(Line(E.p(0, 0), E.p(1, 0), color=DIM, stroke_width=2),
                     Line(E.p(0, 0), E.p(0, 130), color=DIM, stroke_width=2),
                     T("t", size=24, color=MUTED).next_to(E.p(1, 0), RIGHT, buff=0.12),
                     T("energy", size=24, color=MUTED).next_to(E.p(0, 130), UP, buff=0.12),
                     T("0", size=22, color=MUTED).next_to(E.p(0, 0), DOWN, buff=0.12),
                     T("1", size=22, color=MUTED).next_to(E.p(1, 0), DOWN, buff=0.12))
        ecurve = E.curve(et[keep], ee[keep], color=BAD, sw=4)
        mline = DashedLine(E.p(0, 17), E.p(1, 17), color=OPT, stroke_width=3)
        mlab = T("McCann: 17 at every time", size=24, color=OPT).next_to(E.p(0.5, 0), UP, buff=0.08)
        top = T(f"{D['mix_energy_0.05']:.0f} at t = 0.05", size=24, color=BAD).next_to(E.p(0.05, D["mix_energy_0.05"]), RIGHT, buff=0.25)
        self.say("gp_mix_why")
        self.play(FadeOut(VGroup(gax, p0, p1, l0, l1, c_str, c_bent, c_cor, c_clk, mlen, nomix, en2, en2n)),
                  FadeOut(mover), run_time=0.5)
        self.play(FadeIn(eax), Create(mline), FadeIn(mlab), run_time=0.7)
        self.play(Create(ecurve), run_time=1.5)
        self.play(FadeIn(top), run_time=0.5)
        self.sync()

        box = boxed(VGroup(M(r"W_2^2 = \text{least action}", size=40, color=ACC),
                           T("reached by straight lines at constant speed", size=28, color=OPT),
                           M(r"\text{length} = \int_0^1 \sqrt{\text{energy}}\;dt", size=36),
                           T("replayed at a constant pace:  action = length² ≥ W₂²", size=28),
                           T("so McCann's interpolation is the shortest path", size=28, color=OPT))
                    .arrange(DOWN, buff=0.28), color=ACC, buff=0.35)
        fit(box, 12.5)
        self.say("gp_recap")
        t0, dd = self.renderer.time, self.dur("gp_recap")
        def until(frac):  # hold until this fraction of the clip
            self.hold(max(t0 + frac * dd - self.renderer.time, 0.0))
        bell.clear_updaters()
        self.play(FadeOut(Group(*[m for m in self.mobjects if m is not head])), run_time=0.6)
        self.play(FadeIn(box[0]), FadeIn(box[1][0]), run_time=0.7)
        until(0.12)
        self.play(FadeIn(box[1][1]), run_time=0.5)
        until(0.30)
        self.play(FadeIn(box[1][2]), run_time=0.6)
        until(0.52)
        self.play(FadeIn(box[1][3]), run_time=0.6)
        until(0.80)
        self.play(FadeIn(box[1][4]), run_time=0.5)
        self.end()


# ================================================================== S11
class S11_Convex(RScene):
    def construct(self):
        head = self.section("4", "Making it computable")
        self.say("cvx_title")
        self.play(FadeIn(head), run_time=0.7)
        sub = VGroup(T("Benamou–Brenier: transport = an optimisation over motions", size=28),
                     T("can a computer solve it?", size=28, color=ACC)).arrange(DOWN, buff=0.3).move_to(0.3 * UP)
        fit(sub, 12.5)
        self.play(FadeIn(sub[0]), run_time=0.6)
        self.hold(max(self.remaining() - 2.0, 0.3))
        self.play(FadeIn(sub[1]), run_time=0.5)
        self.sync()

        # convex versus not convex
        C1 = Plane(-2, 2, 0, 4, -6.2, -1.4, -2.6, 1.2)
        xs = np.linspace(-2, 2, 120)
        cv = C1.curve(xs, xs ** 2, color=FLOW, sw=4)
        a, b = -1.6, 1.1
        chord = Line(C1.p(a, a * a), C1.p(b, b * b), color=ACC, stroke_width=3)
        cdots = VGroup(Dot(C1.p(a, a * a), color=ACC, radius=0.07), Dot(C1.p(b, b * b), color=ACC, radius=0.07))
        clab = T("convex: the chord stays above", size=26, color=FLOW).next_to(C1.p(0, 0), DOWN, buff=0.35)
        C2 = Plane(-2, 2, -0.5, 3.5, 1.4, 6.2, -2.6, 1.2)
        g = lambda x: 0.35 * x ** 4 - 1.3 * x ** 2 + 0.45 * x + 1.4
        nc = C2.curve(xs, g(xs), color=BAD, sw=4)
        xm = xs[np.argmin(np.where(xs > 0, g(xs), 9))]
        fm = Dot(C2.p(xm, g(xm)), color=BAD, radius=0.08)
        nlab = T("not convex: a false minimum", size=26, color=BAD).next_to(C2.p(0, -0.5), DOWN, buff=0.35)
        self.say("cvx_bowl")
        self.play(FadeOut(sub), run_time=0.4)
        self.play(Create(cv), run_time=0.8)
        self.play(Create(nc), FadeIn(fm), FadeIn(nlab), run_time=0.8)
        self.hold(max(self.remaining() - 3.0, 0.3))
        self.play(FadeIn(cdots), Create(chord), FadeIn(clab), run_time=0.8)
        self.sync()

        # rho v^2 is not convex: along the segment from (2, 0) to (0, 2)
        efor = M(r"\text{energy} = \int \rho_t(x)\, v_t(x)^2 \, dx", size=38).move_to([3.4, 2.3, 0])
        one = M(r"\text{one place: } \rho\, v^2", size=36).next_to(efor, DOWN, buff=0.3)
        S = Plane(0, 1, -0.2, 1.3, -6.0, -1.0, -2.4, 1.0)
        ss = np.linspace(0, 1, 100)
        fs = (2 - 2 * ss) * (2 * ss) ** 2
        sax = VGroup(Line(S.p(0, 0), S.p(1, 0), color=DIM, stroke_width=2))
        scurve = S.curve(ss, fs, color=BAD, sw=4)
        sch = DashedLine(S.p(0, 0), S.p(1, 0), color=ACC, stroke_width=3)
        sl = VGroup(M(r"(2, 0)", size=30).next_to(S.p(0, 0), DOWN, buff=0.2),
                    M(r"(0, 2)", size=30).next_to(S.p(1, 0), DOWN, buff=0.2),
                    M(r"(1, 1)", size=30).next_to(S.p(0.5, 0), DOWN, buff=0.2))
        sv = VGroup(M(rf"{D['ncvx_f20']:.0f}", size=30, color=ACC).next_to(S.p(0, 0), UP, buff=0.15),
                    M(rf"{D['ncvx_f02']:.0f}", size=30, color=ACC).next_to(S.p(1, 0), UP, buff=0.15),
                    M(rf"{D['ncvx_f11']:.0f}", size=30, color=BAD).next_to(S.p(0.5, 1), UP, buff=0.15))
        stit = T("(density, velocity) along a segment", size=24, color=MUTED).next_to(S.p(0.5, 1.3), UP, buff=0.1)
        above = T("above the chord: not convex", size=26, color=BAD).move_to([3.4, -0.6, 0])
        self.say("cvx_fail")
        self.play(FadeOut(VGroup(cv, chord, cdots, clab, nc, fm, nlab)), run_time=0.5)
        self.play(FadeIn(efor), run_time=0.7)
        self.hold(2.5)
        self.play(FadeIn(one), run_time=0.6)
        self.play(FadeIn(sax), FadeIn(stit), FadeIn(sl[0]), FadeIn(sv[0]), run_time=0.6)
        self.hold(1.0)
        self.play(FadeIn(sl[1]), FadeIn(sv[1]), Create(sch), run_time=0.6)
        self.hold(1.0)
        self.play(Create(scurve), FadeIn(sl[2]), FadeIn(sv[2]), run_time=0.9)
        self.play(FadeIn(above), run_time=0.5)
        self.sync()

        ce = M(r"\partial_t \rho + \partial_x(\rho\, v) = 0", size=40).move_to([3.4, -1.6, 0])
        ce[0][4:8].set_color(BAD)
        nl = tag("a product of unknowns: not linear", BAD, size=24).next_to(ce, DOWN, buff=0.3)
        self.say("cvx_fail2")
        self.play(FadeIn(ce), run_time=0.7)
        self.hold(1.5)
        self.play(FadeIn(nl), run_time=0.5)
        self.sync()

        # the fix: momentum
        mom = VGroup(M(r"m = \rho\, v", size=48, color=ACC), T("momentum = the flux", size=28, color=MUTED)) \
            .arrange(DOWN, buff=0.25).move_to([-3.2, 1.9, 0])
        self.say("cvx_momentum")
        self.play(FadeOut(Group(*[m for m in self.mobjects if m is not head])), run_time=0.5)
        self.play(FadeIn(mom[0], scale=1.1), run_time=0.7)
        self.hold(2.0)
        self.play(FadeIn(mom[1]), run_time=0.5)
        self.sync()

        lin = M(r"\partial_t \rho + \operatorname{div} m = 0", size=44).move_to([-3.2, 0.2, 0])
        ltag = tag("linear", FLOW, size=24).next_to(lin, DOWN, buff=0.3)
        self.say("cvx_linear")
        self.play(FadeIn(lin), run_time=0.7)
        self.hold(max(self.remaining() - 2.0, 0.3))
        self.play(FadeIn(ltag), run_time=0.5)
        self.sync()

        # m^2/rho is the upper edge of planes (slice at rho = 1: tangent lines of m^2)
        J = Plane(-2.2, 2.2, -2.0, 4.8, 1.0, 6.4, -3.2, 0.6)
        ms = np.linspace(-2.2, 2.2, 100)
        en3 = M(r"\rho\, v^2 = \frac{m^2}{\rho}", size=42).move_to([-3.2, -2.0, 0])
        planes = VGroup(*[J.curve(ms, np.clip(2 * k * ms - k * k, -2.0, 4.8), color=MUTED, sw=2) for k in np.arange(-2, 2.01, 0.5)])
        env = J.curve(ms, ms ** 2, color=FLOW, sw=5)
        jl = M(r"\frac{m^2}{\rho} = \max_k \big(2km - k^2 \rho\big)", size=36).next_to(J.p(0, 4.8), UP, buff=0.25)
        jsl = T("slice at ρ = 1: each plane is a line", size=24, color=MUTED).next_to(J.p(0, -2.0), DOWN, buff=0.2)
        jid = M(r"\frac{m^2}{\rho} - \big(2km - k^2\rho\big) = \frac{(m - k\rho)^2}{\rho} \ge 0", size=30)
        jid.move_to([-3.2, -3.15, 0])
        fit(jid, 6.2)
        self.say("cvx_energy")
        t0 = self.renderer.time
        self.play(FadeIn(en3), run_time=0.7)
        self.hold(2.5)
        self.play(LaggedStart(*[Create(p) for p in planes], lag_ratio=0.1), FadeIn(jsl), run_time=1.5)
        self.play(FadeIn(jl), run_time=0.6)
        self.hold(max(t0 + 0.55 * self.dur("cvx_energy") - self.renderer.time, 0.3))
        self.play(FadeIn(jid), run_time=0.6)
        self.hold(max(self.remaining() - 2.5, 0.3))
        self.play(Create(env), run_time=1.0)
        self.sync()

        # check with numbers: along the segment from (rho, m) = (1, 2) to (3, 0)
        K = Plane(0, 1, -0.4, 4.6, 1.2, 6.2, -2.8, 0.6)
        gs = (2 - 2 * ss) ** 2 / (1 + 2 * ss)
        kax = Line(K.p(0, 0), K.p(1, 0), color=DIM, stroke_width=2)
        kc = K.curve(ss, gs, color=FLOW, sw=4)
        kch = DashedLine(K.p(0, 4), K.p(1, 0), color=ACC, stroke_width=3)
        kl = VGroup(M(r"(1, 2)", size=30).next_to(K.p(0, 0), DOWN, buff=0.2),
                    M(r"(3, 0)", size=30).next_to(K.p(1, 0), DOWN, buff=0.2),
                    M(r"(2, 1)", size=30).next_to(K.p(0.5, 0), DOWN, buff=0.2))
        kv = VGroup(M(rf"{D['J_12']:.0f}", size=30, color=FLOW).next_to(K.p(0, 4), LEFT, buff=0.15),
                    M(rf"{D['J_30']:.0f}", size=30, color=FLOW).next_to(K.p(1, 0), UP, buff=0.15),
                    M(rf"{D['J_21']:.1f} < 2", size=30, color=FLOW).move_to(K.p(0.5, 1.25)).shift(0.7 * RIGHT))
        kmid = VGroup(Dot(K.p(0.5, D['J_21']), color=FLOW, radius=0.07), Dot(K.p(0.5, 2.0), color=ACC, radius=0.07),
                      DashedLine(K.p(0.5, D['J_21']), K.p(0.5, 2.0), color=MUTED, stroke_width=2))
        ktit = T("(density, momentum) along a segment", size=24, color=MUTED).next_to(K.p(0.5, 4.6), UP, buff=0.1)
        self.say("cvx_check")
        self.play(FadeOut(VGroup(planes, env, jl, jsl, jid)), run_time=0.5)
        self.play(FadeIn(kax), FadeIn(ktit), FadeIn(kl[0]), FadeIn(kv[0]), run_time=0.6)
        self.hold(1.5)
        self.play(FadeIn(kl[1]), FadeIn(kv[1]), Create(kch), run_time=0.6)
        self.hold(1.5)
        self.play(Create(kc), FadeIn(kl[2]), FadeIn(kmid), FadeIn(kv[2]), run_time=0.9)
        self.sync()

        inf = VGroup(M(r"\rho = 0,\ m \neq 0:\ \ \frac{m^2}{\rho} = \infty", size=38),
                     T("no flux without mass", size=26, color=MUTED)).arrange(DOWN, buff=0.2).move_to([-3.2, 1.6, 0])
        self.say("cvx_inf")
        self.play(FadeOut(mom), FadeIn(inf), run_time=0.7)
        self.sync()

        box = boxed(VGroup(M(r"\text{minimise } \int_0^1\!\!\int \frac{m^2}{\rho}\, dx\, dt", size=42),
                           M(r"\text{subject to } \partial_t \rho + \operatorname{div} m = 0", size=40),
                           T("convex, and its minimum is W₂²", size=28, color=ACC)).arrange(DOWN, buff=0.3),
                    color=ACC, buff=0.35)
        self.say("cvx_problem")
        self.play(FadeOut(Group(*[m for m in self.mobjects if m is not head])), run_time=0.5)
        self.play(FadeIn(box[0]), FadeIn(box[1][0]), run_time=0.7)
        self.hold(1.5)
        self.play(FadeIn(box[1][1]), run_time=0.6)
        self.hold(max(self.remaining() - 2.5, 0.3))
        self.play(FadeIn(box[1][2]), run_time=0.5)
        self.end()


# ================================================================== S12
class S12_Solver(RScene):
    def construct(self):
        head = self.section("4", "Making it computable")
        self.add(head)
        nx, nt = 8, 5
        G = Plane(0, nx, 0, nt, -6.0, 0.0, -2.6, 1.8)
        cells = VGroup(*[Rectangle(width=G.sx(1), height=G.sy(1), color=DIM, stroke_width=2)
                         .move_to(G.p(i + 0.5, j + 0.5)) for i in range(nx) for j in range(nt)])
        xl = T("space x: cells", size=24, color=MUTED).next_to(G.p(nx / 2, 0), DOWN, buff=0.2)
        tl = T("time t: steps", size=24, color=MUTED).rotate(PI / 2).next_to(G.p(0, nt / 2), LEFT, buff=0.2)
        self.say("sol_grid")
        self.play(Create(cells), run_time=1.2)
        self.play(FadeIn(xl), FadeIn(tl), run_time=0.5)
        self.sync()

        rho_d = VGroup(*[Dot(G.p(i + 0.5, j + 0.5), color=INK, radius=0.07) for i in range(nx) for j in range(nt)])
        m_t = VGroup(*[Line(G.p(i, j + 0.5) + 0.12 * UP, G.p(i, j + 0.5) + 0.12 * DOWN, color=FLOW, stroke_width=5)
                       for i in range(nx + 1) for j in range(nt)])
        RX = 3.6
        leg = VGroup(VGroup(Dot(color=INK, radius=0.08), T("density ρ: cell centres", size=26)).arrange(RIGHT, buff=0.2),
                     VGroup(Line(0.15 * UP, 0.15 * DOWN, color=FLOW, stroke_width=5),
                            T("momentum m: walls", size=26)).arrange(RIGHT, buff=0.2)).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        leg.move_to([RX, 1.8, 0])
        ci, cj = 3, 2
        hi = Rectangle(width=G.sx(1), height=G.sy(1), color=ACC, stroke_width=4).move_to(G.p(ci + 0.5, cj + 0.5))
        ain = Arrow(G.p(ci - 0.45, cj + 0.5), G.p(ci + 0.1, cj + 0.5), buff=0, color=FLOW, stroke_width=5)
        aout = Arrow(G.p(ci + 0.9, cj + 0.5), G.p(ci + 1.45, cj + 0.5), buff=0, color=FLOW, stroke_width=5)
        bal = T("mass change of a cell = in − out", size=26, color=ACC).move_to([RX, 0.6, 0])
        name = T("a staggered grid", size=26, color=MUTED).next_to(bal, DOWN, buff=0.25)
        self.say("sol_staggered")
        self.play(FadeIn(rho_d), FadeIn(leg[0]), run_time=0.7)
        self.hold(1.0)
        self.play(FadeIn(m_t), FadeIn(leg[1]), run_time=0.7)
        self.hold(1.0)
        self.play(FadeIn(name), run_time=0.5)
        self.hold(max(self.remaining() - 3.0, 0.3))
        self.play(Create(hi), GrowArrow(ain), GrowArrow(aout), FadeIn(bal), run_time=0.8)
        self.sync()

        card1 = boxed(VGroup(T("step 1, at each grid point:", size=26, color=ACC),
                             T("lower m²/ρ, stay close", size=26),
                             T("(a cubic equation)", size=24, color=MUTED)).arrange(DOWN, buff=0.15), color=ACC)
        card1.move_to([RX, -0.7, 0])
        self.say("sol_split")
        self.play(FadeOut(VGroup(hi, ain, aout, bal, name)), run_time=0.4)
        nm = T("Douglas–Rachford: two steps, in turn", size=26).move_to([RX, 0.6, 0])
        self.play(FadeIn(nm), run_time=0.5)
        self.play(FadeIn(card1), run_time=0.6)
        self.play(LaggedStart(*[Indicate(d, color=ACC, scale_factor=1.6) for d in rho_d], lag_ratio=0.03),
                  run_time=min(4.0, max(self.remaining() - 0.5, 1.5)))
        self.sync()

        card2 = boxed(VGroup(T("step 2, global:", size=26, color=FLOW),
                             T("nearest grid that conserves mass", size=26),
                             T("(one linear system in x and t)", size=24, color=MUTED)).arrange(DOWN, buff=0.15), color=FLOW)
        card2.move_to([RX, -2.75, 0])
        fit(card2, 6.4)
        self.say("sol_proj")
        self.play(FadeIn(card2), run_time=0.6)
        self.hold(1.0)
        self.play(cells.animate.set_stroke(color=FLOW, width=3), run_time=0.6)
        self.play(cells.animate.set_stroke(color=DIM, width=2), run_time=0.6)
        self.sync()

        # the test case (bb.npz): two bumps merge into one
        z = load_npz("bb.npz")
        x, rho, mcc = z["x"], z["rho"], z["mccann"]
        nT = rho.shape[0] - 1
        P = Plane(x[0], x[-1], 0, 1, -5.6, 0.6, -2.6, 1.6)
        frame = VGroup(axis_line(P, 0, (-2, 0, 2, 4)), P.hline(1),
                       T("t = 0", size=22, color=MUTED).next_to(P.p(x[0], 0), LEFT, buff=0.15),
                       T("t = 1", size=22, color=MUTED).next_to(P.p(x[0], 1), LEFT, buff=0.15))
        sc = 1.1
        d0 = P.density(x, rho[0], 0, sc, SRC, down=True)
        d1 = P.density(x, rho[-1], 1, sc, TGT)
        info = T(f"{D['bb_N']:.0f} cells, {D['bb_T']:.0f} time steps", size=26, color=MUTED).move_to([RX, 2.4, 0])
        self.say("sol_demo")
        self.play(FadeOut(Group(*[m for m in self.mobjects if m is not head])), run_time=0.5)
        self.play(FadeIn(frame), FadeIn(d0), run_time=0.6)
        self.play(FadeIn(d1), run_time=0.6)
        self.play(FadeIn(info), run_time=0.5)
        self.sync()

        # convergence of the action (log scale of iterations)
        acts = z["actions"]
        its = np.arange(1, len(acts) + 1)
        okk = its >= 30
        lo, hi_ = 9.20, float(np.ceil(acts[okk].max() * 20) / 20)
        Q = Plane(np.log10(30), 3, lo, hi_, 1.7, 6.4, -1.6, 1.4)
        qax = VGroup(Line(Q.p(np.log10(30), lo), Q.p(3, lo), color=DIM, stroke_width=2),
                     Line(Q.p(np.log10(30), lo), Q.p(np.log10(30), hi_), color=DIM, stroke_width=2))
        for k in (50, 100, 1000):
            qax.add(T(str(k), size=22, color=MUTED).next_to(Q.p(np.log10(k), lo), DOWN, buff=0.12))
        qax.add(T("iterations", size=22, color=MUTED).next_to(Q.p(2.2, lo), DOWN, buff=0.45),
                T("action", size=22, color=MUTED).next_to(Q.p(np.log10(30), hi_), UP, buff=0.12))
        qc = Q.curve(np.log10(its[okk]), acts[okk], color=FLOW, sw=4)
        ref = DashedLine(Q.p(np.log10(30), D["bb_ref_W2sq"]), Q.p(3, D["bb_ref_W2sq"]), color=OPT, stroke_width=3)
        rl = T(f"exact W₂² = {D['bb_ref_W2sq']:.3f}", size=24, color=OPT).next_to(Q.p(2.0, D["bb_ref_W2sq"]), DOWN, buff=0.12)
        n50 = VGroup(Dot(Q.p(np.log10(50), D["bb_action_50"]), color=ACC, radius=0.07),
                     T(f"{D['bb_action_50']:.2f} at 50", size=24, color=ACC))
        n50[1].next_to(n50[0], RIGHT, buff=0.15)
        n1000 = VGroup(Dot(Q.p(3, D["bb_action_1000"]), color=ACC, radius=0.07),
                       T(f"{D['bb_action_1000']:.3f} at 1000", size=24, color=ACC))
        n1000[1].next_to(n1000[0], UP, buff=0.45).align_to(Q.p(3, 0), RIGHT)
        self.say("sol_conv")
        self.play(FadeOut(info), FadeIn(qax), run_time=0.5)
        self.play(Create(qc), run_time=1.2)
        self.play(FadeIn(n50), run_time=0.5)
        self.hold(1.5)
        self.play(FadeIn(n1000), run_time=0.5)
        self.hold(max(self.remaining() - 3.0, 0.3))
        self.play(Create(ref), FadeIn(rl), run_time=0.7)
        self.sync()

        # computed densities (green) against McCann (purple outlines)
        rows = VGroup()
        for k in (nT // 4, nT // 2, 3 * nT // 4):
            t = k / nT
            rows.add(P.density(x, rho[k], t, sc * 0.7, FLOW, fill=0.35))
            rows.add(P.curve(x, t + mcc[k] * sc * 0.7 / P.sy(1), color=OPT, sw=3))
        leg2 = VGroup(T("computed", size=26, color=FLOW), T("McCann", size=26, color=OPT)).arrange(RIGHT, buff=0.5)
        leg2.move_to([RX, 2.4, 0])
        self.say("sol_dens")
        self.play(LaggedStart(*[FadeIn(r) for r in rows], lag_ratio=0.15), FadeIn(leg2), run_time=1.6)
        self.sync()

        lim = VGroup(T("1, 2, 3 dimensions: a grid works", size=28, color=FLOW),
                     T("images: 100 000s of coordinates", size=28, color=BAD),
                     T("→ no grid: another road (part 2)", size=28, color=BAD)).arrange(DOWN, buff=0.25)
        lim.move_to([0, -0.2, 0])
        self.say("sol_limit")
        self.play(FadeOut(Group(*[m for m in self.mobjects if m is not head])), run_time=0.5)
        self.play(FadeIn(lim[0]), run_time=0.5)
        self.hold(2.0)
        self.play(FadeIn(lim[1]), run_time=0.5)
        self.hold(max(self.remaining() - 2.5, 0.3))
        self.play(FadeIn(lim[2]), run_time=0.5)
        self.end()


# ================================================================== S13
def price(x, t):
    """An optimal price for the running example: p_t(x) = (x + 4)^2 / (1 + t) - 16
    (= 8x - 16t + (x - 4t)^2 / (1 + t)); half its slope (x + 4)/(1 + t) is McCann's velocity."""
    return (x + 4) ** 2 / (1 + t) - 16


class S13_Dual(RScene):
    def construct(self):
        head = self.section("4", "Making it computable")
        self.add(head)
        q = VGroup(T("duality", size=34, color=ACC, weight=BOLD),
                   T("least action  =  largest gain with prices", size=28),
                   tag("Lecture 4: the static version", ACC, size=24)).arrange(DOWN, buff=0.3).move_to(0.6 * UP)
        self.say("dual_q")
        self.play(FadeIn(q[0]), run_time=0.5)
        self.hold(1.5)
        self.play(FadeIn(q[1]), run_time=0.6)
        self.hold(max(self.remaining() - 2.5, 0.3))
        self.play(FadeIn(q[2]), run_time=0.5)
        self.sync()

        # price landscape of the running example
        P = Plane(-3, 9, -30, 160, -6.3, -0.6, -2.8, 1.8)
        xs = np.linspace(-3, 9, 120)
        pax = VGroup(axis_line(P, -30, (-2, 0, 2, 4, 6, 8)),
                     T("price", size=24, color=MUTED).next_to(P.p(-3, 160), UP, buff=0.1))
        curves = VGroup(P.curve(xs, price(xs, 0), color=SRC, sw=4), P.curve(xs, price(xs, 0.5), color=MUTED, sw=3),
                        P.curve(xs, price(xs, 1), color=TGT, sw=4))
        clabs = VGroup(M(r"p_0", size=32, color=SRC).next_to(P.p(9, price(9, 0)), LEFT, buff=0.15).shift(0.1 * DOWN),
                       M(r"p_{1/2}", size=30, color=MUTED).next_to(P.p(9, price(9, 0.5)), RIGHT, buff=0.1),
                       M(r"p_1", size=32, color=TGT).next_to(P.p(9, price(9, 1)), RIGHT, buff=0.1))
        RX = 3.6
        def_ = M(r"p_t(x):\ \text{price at place } x,\ \text{time } t", size=34).move_to([RX, 2.4, 0])
        fit(def_, 6.2)
        gain = M(r"\text{gain} = \mathbb{E}_{\alpha_1}[p_1] - \mathbb{E}_{\alpha_0}[p_0]", size=38).move_to([RX, 1.3, 0])
        self.say("dual_price")
        self.play(FadeOut(q), run_time=0.4)
        self.play(FadeIn(def_), FadeIn(pax), run_time=0.6)
        self.play(LaggedStart(*[Create(c) for c in curves], lag_ratio=0.3), FadeIn(clabs), run_time=1.5)
        self.hold(max(self.remaining() - 3.0, 0.3))
        self.play(FadeIn(gain), run_time=0.7)
        self.sync()

        rule = VGroup(T("rule: along any trajectory, the price", size=26),
                      T("rises at most as fast as the energy", size=26)).arrange(DOWN, buff=0.1)
        rule.move_to([RX, 0.2, 0])
        rf = M(r"\Rightarrow\ \text{gain} \le \text{action of any motion}", size=34, color=ACC).move_to([RX, -0.8, 0])
        fit(rf, 6.2)
        self.say("dual_rule")
        self.play(FadeIn(rule), run_time=0.7)
        self.hold(max(self.remaining() - 3.5, 0.3))
        self.play(FadeIn(rf), run_time=0.6)
        self.sync()

        w1 = M(r"\frac{d}{dt}\, p_t(x_t) = \partial_t p + \nabla p \cdot v", size=40).move_to([0, 1.2, 0])
        self.say("dual_why1")
        self.play(FadeOut(Group(*[m for m in self.mobjects if m is not head])), run_time=0.5)
        self.play(FadeIn(w1), run_time=0.8)
        self.sync()

        w2 = M(r"\nabla p \cdot v \;\le\; |v|^2 + \tfrac14 |\nabla p|^2", size=40).move_to([0, 0.1, 0])
        w2n = M(r"\text{since } \big|v - \tfrac12 \nabla p\big|^2 \ge 0", size=34, color=MUTED).next_to(w2, DOWN, buff=0.25)
        self.say("dual_why2")
        self.play(FadeIn(w2), run_time=0.7)
        self.hold(max(self.remaining() - 3.0, 0.3))
        self.play(FadeIn(w2n), run_time=0.6)
        self.sync()

        hj = boxed(M(r"\partial_t p + \tfrac14 |\nabla p|^2 \le 0", size=44), color=ACC, buff=0.25)
        hjn = T("Hamilton–Jacobi", size=26, color=ACC).next_to(hj, RIGHT, buff=0.3)
        eq = M(r"\text{equality: } v = \tfrac12 \nabla p", size=38, color=OPT)
        VGroup(hj, hjn).move_to([0, -1.6, 0])
        eq.next_to(hj, DOWN, buff=0.35).align_to(hj, LEFT)
        self.say("dual_hj")
        self.play(FadeIn(hj), run_time=0.7)
        self.play(FadeIn(hjn), run_time=0.4)
        self.hold(max(self.remaining() - 3.0, 0.3))
        self.play(FadeIn(eq), run_time=0.6)
        self.sync()

        th = VGroup(M(r"\max \text{ gain} = W_2^2", size=44, color=ACC),
                    T("course book", size=24, color=MUTED),
                    M(r"\text{optimal } v = \tfrac12 \nabla p", size=40, color=OPT)).arrange(DOWN, buff=0.25)
        th.move_to([0, 0.4, 0])
        self.say("dual_thm")
        self.play(FadeOut(VGroup(w1, w2, w2n, hj, hjn, eq)), run_time=0.5)
        self.play(FadeIn(th[0]), FadeIn(th[1]), run_time=0.7)
        self.hold(max(self.remaining() - 3.0, 0.3))
        self.play(FadeIn(th[2]), run_time=0.6)
        self.sync()

        ex = VGroup(M(r"p_t(x) = \frac{(x + 4)^2}{1 + t} - 16", size=42),
                    M(r"\tfrac12\, \partial_x p = \frac{x + 4}{1 + t} \;=\; \text{McCann's velocity}", size=38, color=OPT),
                    M(rf"\text{{gain}} = {D['dual_E1']:.0f} - {D['dual_E0']:.0f} = {D['dual_value']:.0f} = W_2^2", size=40, color=ACC)) \
            .arrange(DOWN, buff=0.4).move_to([0, -0.2, 0])
        fit(ex, 12.5)
        self.say("dual_example")
        self.play(FadeOut(th), run_time=0.4)
        self.play(FadeIn(ex[0]), run_time=0.7)
        self.hold(2.5)
        self.play(FadeIn(ex[1]), run_time=0.7)
        self.hold(max(self.remaining() - 3.5, 0.3))
        self.play(FadeIn(ex[2]), run_time=0.6)
        self.sync()

        ka = VGroup(tag("Lecture 4", ACC, size=24),
                    M(r"f(x) + g(y) \le |x - y|^2", size=40),
                    T("best f, g: the Kantorovich potentials", size=26),
                    M(r"f = -p_0, \qquad g = p_1", size=40, color=OPT),
                    M(r"\text{straight trip: } p_1(y) - p_0(x) \le |y - x|^2", size=34, color=MUTED)) \
            .arrange(DOWN, buff=0.3).move_to([0, -0.3, 0])
        fit(ka, 12.5)
        self.say("dual_kanto")
        self.play(FadeOut(ex), run_time=0.4)
        self.play(FadeIn(ka[0]), FadeIn(ka[1]), run_time=0.7)
        self.hold(4.0)
        self.play(FadeIn(ka[2]), run_time=0.5)
        self.hold(2.5)
        self.play(FadeIn(ka[3]), run_time=0.6)
        self.hold(3.0)
        self.play(FadeIn(ka[4]), run_time=0.6)
        self.end()


# ================================================================== S14
class S14_Recap1(RScene):
    def construct(self):
        head = T("Part 1 in four lines", size=34, color=ACC, weight=BOLD).to_corner(UL, buff=0.5)
        rows = VGroup(T("particles and density: the continuity equation", size=28),
                      T("swirls cost energy: cheapest = a gradient", size=28),
                      T("least action = W₂²: McCann's straight lines", size=28, color=OPT),
                      T("convex in (ρ, m); dual: prices, Kantorovich", size=28)) \
            .arrange(DOWN, buff=0.55, aligned_edge=LEFT).move_to([0.9, -0.2, 0])
        icons = VGroup()
        for r in rows:
            icons.add(Dot(radius=0.07, color=ACC).next_to(r, LEFT, buff=0.3))
        self.play(FadeIn(head), run_time=0.5)
        for k, key in enumerate(["rec1_a", "rec1_b", "rec1_c", "rec1_d"]):
            self.say(key)
            self.play(FadeIn(icons[k]), FadeIn(rows[k], shift=0.1 * UP), run_time=0.7)
            self.sync()

        self.say("rec1_next")
        self.play(FadeOut(VGroup(head, rows, icons)), run_time=0.6)
        nxt = T("Part 2: from noise to data", size=34, color=ACC, weight=BOLD).move_to([0, 2.6, 0])
        self.play(FadeIn(nxt), run_time=0.5)
        kk = ValueTracker(0.0)
        cloud = always_redraw(lambda: toy_cloud(kk.get_value(), center=[0, -0.6, 0], scale=0.55))
        self.add(cloud)
        self.play(kk.animate.set_value(40), run_time=min(5.0, max(self.remaining() - 1.0, 2.0)), rate_func=smooth)
        cloud.clear_updaters()
        self.end()
