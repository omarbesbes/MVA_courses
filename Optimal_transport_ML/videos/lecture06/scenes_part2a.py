"""Part 2a of the Lecture 6 film: generative models and flow matching (scenes S15 to S21).
Every number on screen comes from data/l6.json or a data/*.npz file (data/compute.py).
1-D pictures: space across, time up (t = 0 at the bottom, t = 1 at the top), as in part 1."""

from common import *
from scenes_part1 import D, NORM_Q, toy_cloud, bell_pair, space_time, f2

RX, CW = 4.55, 4.6        # the formula column at the right of a space-time diagram: centre and width

# inputs of the small examples, as in data/compute.py (the results shown on screen are read from l6.json)
CE_PAIRS = [(0, 1), (0, 3), (1, 2), (1, 6)]      # the four equally likely pairs (X, Y)
CE_OTHER = {0: 3, 1: 4}                           # the other guess: 3 instead of 2 when X = 0
CE_H = {0: 1, 1: 2}                               # the function h of property three
EULER_STARTS = [-1.5, -0.3, 0.4, 2.0]             # the four starting points of the Euler schemes
assert all(abs(np.mean([y for x, y in CE_PAIRS if x == k]) - D[f"ce_E{k}"]) < 1e-12 for k in (0, 1))


def num(x):
    """A number as the narration says it: at most two decimals, no trailing zeros (2.0 -> 2, 0.3599 -> 0.36)."""
    s = f"{x:.2f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s.replace("-", "−")


def v2a(t, x):
    """Flow-matching field from N(0, 1) to the two points -1 and +1 (half each)."""
    return (np.tanh(t * x / (1 - t) ** 2) - x) / (1 - t)


def euler_path(x0, K):
    """The K points of the Euler scheme with K equal steps from x0 at t = 0, as (t, x) arrays."""
    ts, xs = [0.0], [x0]
    for k in range(K):
        xs.append(xs[-1] + (1 / K) * v2a(k / K, xs[-1]))
        ts.append((k + 1) / K)
    return np.array(ts), np.array(xs)


for _K in (1, 2, 4, 10):   # the polylines drawn must land where data/compute.py says
    assert np.allclose([euler_path(s, _K)[1][-1] for s in EULER_STARTS], D[f"ta_euler_{_K}"], atol=6e-4)


def digit_images():
    """Three tiny grey-level pictures (a 0, a 1 and a 7) of 12 x 12 pixels, values in [0, 1]. Pictorial."""
    yy, xx = np.mgrid[0:12, 0:12] + 0.5
    zero = np.exp(-((np.hypot((xx - 6) / 0.72, yy - 6) - 3.7) ** 2) / 0.9)
    one = np.exp(-((xx - 6.2 + 0.18 * (yy - 6)) ** 2) / 0.8) * ((yy > 1.5) & (yy < 10.6))
    seven = np.maximum(np.exp(-((yy - 2.6) ** 2) / 0.7) * ((xx > 2.4) & (xx < 9.6)),
                       np.exp(-((xx - (9.0 - 0.42 * (yy - 2.6))) ** 2) / 0.8) * ((yy > 2.2) & (yy < 10.6)))
    return [np.clip(a / a.max(), 0, 1) for a in (zero, one, seven)]


def pixel_mob(a, height=1.15, frame=DIM):
    v = (np.clip(a, 0, 1) * 235 + 12).astype(np.uint8)
    img = ImageMobject(np.stack([v, v, v], -1))
    img.set_resampling_algorithm(RESAMPLING_ALGORITHMS["nearest"])
    img.height = height
    return Group(img, SurroundingRectangle(img, buff=0, color=frame, stroke_width=1.5))


def atoms_frame(P):
    """Space-time diagram of the two-point example: lines t = 0 and t = 1, ticks, the orange bell below
    t = 0 and the two blue points -1 and +1 on t = 1 (with their mass, one half)."""
    xs = np.linspace(P.x0, P.x1, 300)
    base = VGroup(axis_line(P, 0, (-2, -1, 0, 1, 2)), P.hline(1),
                  T("t = 0", size=22, color=MUTED).next_to(P.p(P.x0, 0), LEFT, buff=0.2),
                  T("t = 1", size=22, color=MUTED).next_to(P.p(P.x0, 1), LEFT, buff=0.2))
    bell = P.density(xs, gauss(xs, 0, 1), 0, 1.5, SRC, down=True)
    atoms = VGroup()
    for s in (-1, 1):
        atoms.add(VGroup(Line(P.p(s, 1), P.p(s, 1) + 0.45 * UP, color=TGT, stroke_width=5),
                         Dot(P.p(s, 1), color=TGT, radius=0.1),
                         M(r"\tfrac12", size=30, color=TGT).next_to(P.p(s, 1) + 0.45 * UP, UP, buff=0.08)))
    return base, bell, atoms


class P2(RScene):
    """RScene plus timing by the words of the clip: at(f) waits until the fraction f of the clip,
    at_text(phrase) until the voice reaches that phrase (estimated in proportion to characters)."""

    def say(self, key):
        super().say(key)
        self._t0, self._key = self.renderer.time, key

    def at(self, frac):
        self.hold(self._t0 + frac * (self.voice_end - self._t0) - self.renderer.time)

    def at_text(self, phrase, lead=0.0):
        txt = NARRATION.get(self._key, "")
        i = txt.find(phrase)
        if i < 0:
            print(f"[timing] {type(self).__name__}: phrase not found in {self._key}: {phrase!r}", flush=True)
            return
        self.at(max(i / max(len(txt), 1) - lead, 0.0))


# ================================================================== S15
class S15_Intro2(P2):
    def construct(self):
        sup = T("Optimal Transport for Machine Learning  ·  Lecture 6", size=28, color=MUTED)
        part = T("Part 2", size=40, color=ACC, weight=BOLD)
        t1 = T("Flow matching", size=58, weight=BOLD)
        t2 = T("and diffusion models", size=58, weight=BOLD)
        title = VGroup(sup, part, t1, t2).arrange(DOWN, buff=0.32)
        self.say("intro2_hello")
        self.play(FadeIn(sup), run_time=0.8)
        self.play(FadeIn(part, shift=0.2 * UP), run_time=0.6)
        self.at_text("flow matching")
        self.play(FadeIn(t1, shift=0.2 * UP), FadeIn(t2, shift=0.2 * UP), run_time=1.0)
        self.sync()

        # recap 1: particles follow a velocity field; the continuity equation
        head = self.section("Part 2", "Introduction")
        rtag = T("recap of part 1", size=26, color=MUTED).to_corner(UR, buff=0.5)
        box = RoundedRectangle(width=6.0, height=4.4, corner_radius=0.15, color=DIM, stroke_width=1.5)
        box.move_to([-3.5, -0.6, 0])
        L, R, B, Tp = box.get_left()[0], box.get_right()[0], box.get_bottom()[1], box.get_top()[1]

        def field(p):
            return np.array([0.95 + 0.3 * np.sin(1.1 * p[1]), 0.3 * np.cos(0.9 * p[0] + 0.4), 0.0])
        grid = [np.array([x, y, 0.0]) for x in np.arange(L + 0.45, R - 0.5, 0.75) for y in np.arange(B + 0.4, Tp - 0.3, 0.7)]
        arrows = VGroup(*[Arrow(p, p + 0.45 * field(p), buff=0, color=FLOW, stroke_width=3,
                                max_tip_length_to_length_ratio=0.3).set_opacity(0.55) for p in grid])

        def path_of(p0, n=240):
            pts, p = [p0], np.array(p0, float)
            while len(pts) < n and p[0] < R - 0.25:
                p = p + 0.025 * field(p)
                pts.append(p.copy())
            while len(pts) < n:
                pts.append(pts[-1].copy())
            return np.array(pts)
        paths = [path_of(np.array([L + 0.25, y, 0.0])) for y in np.linspace(B + 0.75, Tp - 0.75, 5)]
        assert all(B + 0.1 < P[:, 1].min() and P[:, 1].max() < Tp - 0.1 for P in paths)
        tt = ValueTracker(0)
        dots = VGroup(*[always_redraw(lambda P=P: Dot(P[int(tt.get_value())], radius=0.08, color=INK)) for P in paths])
        trails = VGroup(*[always_redraw(lambda P=P: VMobject(stroke_color=INK, stroke_width=2.5)
                                        .set_points_as_corners(P[:max(int(tt.get_value()), 1) + 1])) for P in paths])
        r1 = T("particles follow a velocity field", size=28)
        r2 = M(r"\frac{d}{dt}\,x(t) = v_t\big(x(t)\big)", size=38)
        r3 = T("mass is conserved:", size=28)
        r4 = boxed(M(r"\partial_t \rho + \operatorname{div}(\rho\, v) = 0", size=40), color=ACC, buff=0.22)
        r5 = T("the continuity equation", size=26, color=ACC)
        right = VGroup(r1, r2, r3, r4, r5).arrange(DOWN, buff=0.3).move_to([3.55, -0.5, 0])
        r3.shift(0.25 * DOWN); r4.shift(0.25 * DOWN); r5.shift(0.25 * DOWN)
        self.say("intro2_recap")
        self.play(FadeOut(title), FadeIn(head), FadeIn(rtag), run_time=0.7)
        self.play(Create(box), LaggedStart(*[GrowArrow(a) for a in arrows], lag_ratio=0.01), FadeIn(r1), run_time=1.2)
        self.add(trails, dots)
        self.play(tt.animate.set_value(len(paths[0]) - 1), FadeIn(r2), run_time=3.0, rate_func=linear)
        self.at_text("mass is conserved")
        self.play(FadeIn(r3), FadeIn(r4), run_time=0.7)
        self.play(FadeIn(r5), run_time=0.5)
        self.sync()
        for m in list(dots) + list(trails):
            m.clear_updaters()

        # recap 2: Benamou-Brenier, McCann's straight lines
        P = Plane(-4, 11, 0, 1, -5.9, 1.9, -2.3, 1.5)
        a0, a1 = bell_pair(P, scale=2.0)
        frame = space_time(P, (-2, 0, 2, 4, 6, 8, 10))
        l0 = M(r"\alpha_0", size=34, color=SRC).move_to(P.p(-3.2, 0) + 0.35 * DOWN)
        l1 = M(r"\alpha_1", size=34, color=TGT).move_to(P.p(-3.2, 1) + 0.3 * UP)
        lines = VGroup(*[Line(P.p(z, 0), P.p(4 + 2 * z, 1), color=OPT, stroke_width=3) for z in NORM_Q])
        s = ValueTracker(0.0)
        movers = VGroup(*[always_redraw(lambda z=z: Dot(P.p(z + s.get_value() * (4 + z), s.get_value()),
                                                         radius=0.07, color=ACC)) for z in NORM_Q[::2]])
        bb = T("Benamou–Brenier", size=30, color=ACC, weight=BOLD)
        st = VGroup(T("every particle goes straight", size=26, color=OPT),
                    T("to its optimal target,", size=26, color=OPT),
                    T("at constant speed", size=26, color=OPT)).arrange(DOWN, buff=0.12)
        la = M(r"\text{least action} = W_2^2", size=40, color=ACC)
        lc = T("the least transport cost", size=26, color=MUTED)
        col = VGroup(bb, st, la, lc).arrange(DOWN, buff=0.4).move_to([RX, 0.0, 0])
        lc.shift(0.25 * UP)
        self.say("intro2_recap2")
        self.play(FadeOut(VGroup(box, arrows, dots, trails, right)), run_time=0.6)
        self.play(FadeIn(frame), FadeIn(a0), FadeIn(a1), FadeIn(l0), FadeIn(l1), FadeIn(bb), run_time=0.8)
        self.at_text("moves every")
        self.play(LaggedStart(*[Create(l) for l in lines], lag_ratio=0.08), FadeIn(st), run_time=1.4)
        self.add(movers)
        self.play(s.animate.set_value(1.0), run_time=2.0, rate_func=linear)
        self.at_text("Its action")
        self.play(FadeIn(la, shift=0.1 * UP), run_time=0.7)
        self.at_text("the least transport")
        self.play(FadeIn(lc), run_time=0.5)
        self.sync()
        for m in movers:
            m.clear_updaters()

        plan = bullets(["5  Generative models",
                        "6  Flow matching",
                        "7  Diffusion models",
                        "8  Is the learned map the optimal one?",
                        "9  Going further: Schrödinger bridges, multimarginal transport"], size=28, buff=0.34)
        plan.move_to([0, -0.3, 0])
        self.say("intro2_plan")
        self.play(FadeOut(VGroup(rtag, frame, a0, a1, l0, l1, lines, movers, col)), run_time=0.6)
        for row, cue in zip(plan, ["generative models", "flow matching", "diffusion models", "the question",
                                   "two extensions"]):
            self.at_text(cue)
            self.play(FadeIn(row, shift=0.1 * UP), run_time=0.6)
        self.end()


# ================================================================== S16
class S16_Generative(P2):
    def construct(self):
        head = self.section("5", "Generative models")
        z = load_npz("toy2d.npz")
        noise, data, cent = z["noise"], z["data"], z["centers"]

        # images -> a list of numbers -> a point in a space with many dimensions
        arrs = digit_images()
        imgs = Group(*[pixel_mob(a) for a in arrs]).arrange(DOWN, buff=0.35).move_to([-5.7, -0.4, 0])
        vals = [f"{v:.2f}" for v in arrs[0][6][:6]]
        col = VGroup(*[T(s, size=24) for s in vals], M(r"\vdots", size=30)).arrange(DOWN, buff=0.13)
        colb = boxed(col, color=DIM, buff=0.18).move_to([-3.2, -0.4, 0])
        ar1 = Arrow(imgs[0].get_right(), colb.get_left() + 0.9 * UP, buff=0.12, color=MUTED, stroke_width=3)
        cap1 = T("one number per pixel", size=24, color=MUTED).next_to(colb, DOWN, buff=0.3)
        O = np.array([0.8, -1.9, 0])
        axes = VGroup(Arrow(O, O + 3.3 * UP, buff=0, color=DIM, stroke_width=2.5, max_tip_length_to_length_ratio=0.06),
                      Arrow(O, O + 4.6 * RIGHT, buff=0, color=DIM, stroke_width=2.5, max_tip_length_to_length_ratio=0.05),
                      Arrow(O, O + np.array([-0.9, -0.9, 0]), buff=0, color=DIM, stroke_width=2.5,
                            max_tip_length_to_length_ratio=0.15))
        pt = np.array([3.0, -0.3, 0])
        dot = Dot(pt, color=ACC, radius=0.1)
        ar2 = Arrow(colb.get_right(), pt + 0.15 * LEFT, buff=0.15, color=MUTED, stroke_width=3)
        lab_pt = T("one image = one point", size=26, color=ACC).move_to([3.5, 1.95, 0])
        cap2 = T("very many dimensions (3 axes drawn)", size=24, color=MUTED).move_to([3.3, -3.25, 0])
        rng = np.random.default_rng(4)
        cl = rng.normal(0, 1, (60, 2)) * [0.75, 0.5] + pt[:2]
        cloud = VGroup(*[Dot([x, y, 0], radius=0.05, color=TGT) for x, y in cl if y < 1.3 and x < 6.0])
        lab_cl = T("the data distribution", size=26, color=TGT).move_to([3.5, 1.45, 0])
        self.say("gen_goal")
        self.play(FadeIn(head), run_time=0.6)
        self.at_text("Imagine")
        self.play(LaggedStart(*[FadeIn(i, shift=0.1 * UP) for i in imgs], lag_ratio=0.25), run_time=1.2)
        self.at_text("Each image")
        self.play(imgs[0][1].animate.set_color(ACC), GrowArrow(ar1), run_time=0.6)
        self.play(FadeIn(colb), FadeIn(cap1), run_time=0.8)
        self.at_text("a point in")
        self.play(FadeIn(axes), GrowArrow(ar2), run_time=0.7)
        self.play(FadeIn(dot, scale=1.5), FadeIn(lab_pt), FadeIn(cap2), run_time=0.6)
        self.at_text("Together")
        self.play(LaggedStart(*[FadeIn(d) for d in cloud], lag_ratio=0.02), FadeIn(lab_cl),
                  ar2.animate.set_opacity(0.3), run_time=1.2)
        self.sync()

        # the toy in the plane
        C0, S0 = np.array([0, -0.6, 0]), 0.85
        dimg = scatter_image(data, C0, S0, color=TGT, half_extent=4.6, dot=2, alpha=0.6)
        lab_toy = T("toy data, drawn in the plane: three small clusters", size=28, color=TGT).move_to([0, 2.0, 0])
        self.say("gen_toy")
        self.play(FadeOut(Group(imgs, colb, ar1, cap1, axes, dot, ar2, lab_pt, cap2, cloud, lab_cl)), run_time=0.6)
        self.play(FadeIn(dimg), run_time=0.8)
        self.play(FadeIn(lab_toy), run_time=0.6)
        self.sync()

        rng = np.random.default_rng(11)
        newp = cent[rng.integers(0, 3, 12)] + 0.3 * rng.standard_normal((12, 2))
        news = VGroup(*[Dot(C0 + S0 * np.array([x, y, 0]), radius=0.08, color=TGT).set_stroke(ACC, 2.5)
                        for x, y in newp])
        lab_new = T("new samples that look like the data", size=28, color=ACC).move_to([0, -2.4, 0])
        self.say("gen_want")
        self.play(LaggedStart(*[FadeIn(d, scale=1.6) for d in news], lag_ratio=0.12), run_time=1.6)
        self.play(FadeIn(lab_new), run_time=0.6)
        self.sync()

        # the recipe: noise -> T -> data
        CL, CR, S1 = np.array([-3.9, -0.5, 0]), np.array([3.7, -0.5, 0]), 0.55
        nimg = scatter_image(noise, CL, S1, color=SRC, half_extent=4.6, dot=2, alpha=0.6)
        lab_n = T("noise: standard Gaussian", size=26, color=SRC).move_to([CL[0], 2.0, 0])
        lab_e = T("easy to draw", size=24, color=MUTED).next_to(lab_n, DOWN, buff=0.12)
        lab_d = T("data", size=26, color=TGT).move_to([CR[0], 2.0, 0])
        big = Arrow([-1.5, 0.3, 0], [1.1, 0.3, 0], buff=0, color=INK, stroke_width=5)
        lT = M("T", size=44).next_to(big, UP, buff=0.12)
        fl = z["flow"]
        i = int(np.argmin(np.abs(np.linalg.norm(fl[0], axis=1) - 1.0) + 3 * (fl[-1][:, 1] < 0.5)))
        p0 = CL + S1 * np.r_[fl[0][i], 0]
        p1 = CR + S1 * np.r_[fl[-1][i], 0]
        follow = Dot(p0, color=ACC, radius=0.1)
        arc = ArcBetweenPoints(p0, p1, angle=0.9, color=ACC, stroke_width=3)
        self.say("gen_recipe")
        self.play(FadeOut(VGroup(news, lab_new, lab_toy)), dimg.animate.scale(S1 / S0).move_to(CR), run_time=0.8)
        self.play(FadeIn(nimg), FadeIn(lab_n), FadeIn(lab_d), run_time=0.7)
        self.play(FadeIn(lab_e), run_time=0.4)
        self.at_text("Then push")
        self.play(GrowArrow(big), FadeIn(lT), run_time=0.8)
        self.at_text("Each noise")
        self.play(FadeIn(follow, scale=1.5), run_time=0.4)
        self.play(Create(arc), MoveAlongPath(follow, arc), run_time=1.6)
        self.sync()

        a0l = M(r"\alpha_0", size=44, color=SRC).move_to([CL[0], -2.95, 0])
        a1l = M(r"\alpha_1", size=44, color=TGT).move_to([CR[0], -2.95, 0])
        only = T("only samples of the data, not its density", size=26, color=MUTED).move_to([0, -3.45, 0])
        self.say("gen_transport")
        self.play(FadeOut(lab_e), FadeIn(a0l), run_time=0.6)
        self.at_text("the data is")
        self.play(FadeIn(a1l), run_time=0.6)
        self.at_text("But we only")
        self.play(FadeIn(only), run_time=0.6)
        self.sync()

        # three things a network can learn
        nn = T("neural network: a flexible function, fitted to examples", size=28).move_to([0, 2.0, 0])

        def card(n, title, sub, color, icon):
            body = VGroup(icon, VGroup(T(n, size=30, color=ACC, weight=BOLD), T(title, size=28)).arrange(RIGHT, buff=0.2),
                          T(sub, size=24, color=MUTED)).arrange(DOWN, buff=0.28)
            box = RoundedRectangle(width=3.9, height=2.9, corner_radius=0.15, color=color, stroke_width=2)
            return VGroup(box, body.move_to(box))
        ic1 = VGroup(Dot([-0.7, 0, 0], color=SRC, radius=0.1), Dot([0.7, 0, 0], color=TGT, radius=0.1),
                     Arrow([-0.55, 0, 0], [0.52, 0, 0], buff=0, color=INK, stroke_width=3))
        ic2 = VGroup(*[Arrow([x, y, 0], [x + 0.35, y + 0.12 * np.sin(3 * x + y), 0], buff=0, color=FLOW,
                             stroke_width=3, max_tip_length_to_length_ratio=0.35)
                       for x in (-0.8, -0.2, 0.4) for y in (-0.3, 0.3)])
        ic3 = VGroup(*[Arrow(np.array([np.cos(a), 0.55 * np.sin(a), 0]),
                             0.35 * np.array([np.cos(a), 0.55 * np.sin(a), 0]), buff=0, color=SCORE, stroke_width=3,
                             max_tip_length_to_length_ratio=0.35) for a in np.linspace(0, TAU, 8, endpoint=False)])
        cards = VGroup(card("1", "the map T", "GANs", DIM, ic1),
                       card("2", "a velocity field", "flow matching", FLOW, ic2),
                       card("3", "a score", "diffusion models", SCORE, ic3)).arrange(RIGHT, buff=0.35)
        cards.move_to([0, -0.7, 0])
        self.say("gen_three")
        self.play(FadeOut(Group(dimg, nimg, lab_n, lab_d, big, lT, follow, arc, a0l, a1l, only)), run_time=0.6)
        self.play(FadeIn(nn), run_time=0.7)
        for c, cue in zip(cards, ["One:", "Two:", "Three:"]):
            self.at_text(cue)
            self.play(FadeIn(c, shift=0.1 * UP), run_time=0.7)
        self.sync()

        # generative does not mean optimal: 4 + 2z against 4 - 2z
        PL = Plane(-4, 11, 0, 1, -6.4, -0.9, -1.4, 0.75)
        PR = Plane(-4, 11, 0, 1, 0.9, 6.4, -1.4, 0.75)
        title = T("generative ≠ optimal", size=34, color=ACC, weight=BOLD).move_to([0, 2.25, 0])
        panels = []
        for Pn, sgn, col_ in ((PL, 1, OPT), (PR, -1, BAD)):
            b0, b1 = bell_pair(Pn, scale=1.4)
            fr = VGroup(Pn.hline(0), Pn.hline(1))
            arr = VGroup(*[Arrow(Pn.p(q, 0), Pn.p(4 + sgn * 2 * q, 1), buff=0.03, color=col_, stroke_width=2.5,
                                 max_tip_length_to_length_ratio=0.08) for q in NORM_Q])
            panels.append((fr, b0, b1, arr))
        fL = M(r"z \mapsto 4 + 2z", size=38, color=OPT).move_to([PL.p(3.5, 0)[0], 1.45, 0])
        fR = M(r"z \mapsto 4 - 2z", size=38, color=BAD).move_to([PR.p(3.5, 0)[0], 1.45, 0])
        cL = T(f"cost {D['re_W2sq']:.0f}", size=30, color=OPT).move_to([PL.p(3.5, 0)[0], -2.6, 0])
        cR = T(f"cost {D['re_cost_minus']:.0f}", size=30, color=BAD).move_to([PR.p(3.5, 0)[0], -2.6, 0])
        both = T("both turn z ~ N(0, 1) into N(4, 2²)", size=26).move_to([0, -3.35, 0])
        self.say("gen_notopt")
        self.play(FadeOut(VGroup(nn, cards)), run_time=0.6)
        self.play(FadeIn(title), run_time=0.6)
        self.at_text("Recall")
        self.play(*[FadeIn(VGroup(fr, b0, b1)) for fr, b0, b1, _ in panels], run_time=0.8)
        self.at_text("Both 4")
        self.play(FadeIn(fL), LaggedStart(*[GrowArrow(a) for a in panels[0][3]], lag_ratio=0.06), run_time=1.2)
        self.play(FadeIn(fR), LaggedStart(*[GrowArrow(a) for a in panels[1][3]], lag_ratio=0.06), run_time=1.2)
        self.at_text("Both generate")
        self.play(FadeIn(both), run_time=0.6)
        self.at_text("One costs")
        self.play(FadeIn(cL), run_time=0.5)
        self.at_text("the other")
        self.play(FadeIn(cR), run_time=0.5)
        self.sync()

        q = T("Why not compute the optimal map directly?", size=32, color=ACC).move_to([0, 1.6, 0])
        r1 = T("noise → a million images: a huge transport problem", size=28).move_to([0, 0.55, 0])
        r2 = VGroup(T("optimal maps are hard to estimate", size=28),
                    T("from samples in high dimension", size=28)).arrange(DOWN, buff=0.12).move_to([0, -0.5, 0])
        ans = tag("learn a velocity instead: least squares", FLOW, size=28).move_to([0, -2.1, 0])
        self.say("gen_whynot")
        self.play(FadeOut(Group(*[m for m in self.mobjects if m is not head])), run_time=0.6)
        self.play(FadeIn(q), run_time=0.6)
        self.at_text("Between")
        self.play(FadeIn(r1), run_time=0.6)
        self.at_text("and optimal maps")
        self.play(FadeIn(r2), run_time=0.6)
        self.at_text("Learning")
        self.play(FadeIn(ans, shift=0.1 * UP), run_time=0.7)
        self.end()


# ================================================================== S17
class S17_CondExp(P2):
    def construct(self):
        head = self.section("5", "Generative models")
        self.add(head)
        t_small = T("a tool from probability", size=30, color=MUTED).move_to([0, 0.7, 0])
        t_big = T("the conditional expectation", size=46, color=ACC, weight=BOLD).move_to([0, -0.1, 0])
        self.say("ce_intro")
        self.play(FadeIn(t_small), run_time=0.6)
        self.at_text("the conditional")
        self.play(FadeIn(t_big, shift=0.1 * UP), run_time=0.8)
        self.sync()

        def cond(size=48):
            m = MathTex(r"\mathbb{E}[\,Y \mid X =", r"x", r"\,]", font_size=size, color=INK)
            m[1].set_color(ACC)
            return m
        d1 = cond(52).move_to([0, 1.3, 0])
        d2 = MathTex(r"= \text{the average of } Y \text{ over the cases where } X =", r"x", font_size=38, color=INK)
        d2[1].set_color(ACC)
        d2.move_to([0, 0.2, 0])
        leg1 = MathTex(r"X,\ Y:\ \text{random}", font_size=36, color=MUTED)
        leg2 = MathTex(r"x", r":\ \text{a value}", font_size=36, color=MUTED)
        leg2[0].set_color(ACC)
        legs = VGroup(leg1, leg2).arrange(RIGHT, buff=1.2).move_to([0, -1.3, 0])
        self.say("ce_def")
        self.play(FadeOut(t_small), FadeOut(t_big), run_time=0.5)
        self.play(FadeIn(leg1), run_time=0.6)
        self.at_text("The conditional")
        self.play(FadeIn(d1), run_time=0.7)
        self.at_text("takes the value")
        self.play(FadeIn(leg2), run_time=0.5)
        self.at_text("is the average")
        self.play(FadeIn(d2), run_time=0.7)
        self.sync()

        # the four pairs: table and scatter plot
        Q = Plane(-0.5, 1.5, 0, 7, -3.4, 1.0, -2.7, 1.9)
        qax = VGroup(Line(Q.p(-0.5, 0), Q.p(1.5, 0), color=DIM, stroke_width=2),
                     Line(Q.p(-0.5, 0), Q.p(-0.5, 7), color=DIM, stroke_width=2))
        for k in (0, 1):
            qax.add(Line(Q.p(k, 0) + 0.07 * UP, Q.p(k, 0) + 0.07 * DOWN, color=DIM, stroke_width=2),
                    T(str(k), size=22, color=MUTED).next_to(Q.p(k, 0), DOWN, buff=0.12))
        for k in (0, 2, 4, 6):
            qax.add(Line(Q.p(-0.5, k) + 0.07 * LEFT, Q.p(-0.5, k) + 0.07 * RIGHT, color=DIM, stroke_width=2),
                    T(str(k), size=22, color=MUTED).next_to(Q.p(-0.5, k), LEFT, buff=0.12))
        qax.add(M("X", size=30, color=MUTED).next_to(Q.p(1.5, 0), RIGHT, buff=0.15),
                M("Y", size=30, color=MUTED).next_to(Q.p(-0.5, 7), UP, buff=0.12))
        dots = VGroup(*[Dot(Q.p(x, y), radius=0.09, color=INK) for x, y in CE_PAIRS])
        hdr = VGroup(M("X", size=34, color=MUTED), M("Y", size=34, color=MUTED)).arrange(RIGHT, buff=0.75)
        rows = VGroup(*[VGroup(T(str(x), size=28), T(str(y), size=28)) for x, y in CE_PAIRS])
        for r in rows:
            r[0].move_to([hdr[0].get_x(), 0, 0]); r[1].move_to([hdr[1].get_x(), 0, 0])
        table = VGroup(hdr, *rows).arrange(DOWN, buff=0.28)
        for r in rows:
            r[0].set_x(hdr[0].get_x()); r[1].set_x(hdr[1].get_x())
        tline = Line(hdr.get_corner(DL) + 0.12 * DOWN + 0.2 * LEFT, hdr.get_corner(DR) + 0.12 * DOWN + 0.2 * RIGHT,
                     color=DIM, stroke_width=1.5)
        tq = T("¼ each", size=24, color=MUTED).next_to(table, DOWN, buff=0.3)
        tab = VGroup(table, tline, tq).move_to([-5.6, -0.2, 0])
        dsm = cond(36).move_to([RX, 2.5, 0])

        def avg_bar(k, val, color=ACC):
            return Line(Q.p(k - 0.22, val), Q.p(k + 0.22, val), color=color, stroke_width=5)
        bar0, bar1 = avg_bar(0, D["ce_E0"]), avg_bar(1, D["ce_E1"])
        lb0 = T(num(D["ce_E0"]), size=26, color=ACC).next_to(bar0, RIGHT, buff=0.12)
        lb1 = T(num(D["ce_E1"]), size=26, color=ACC).next_to(bar1, RIGHT, buff=0.12)
        ys = {k: [y for x, y in CE_PAIRS if x == k] for k in (0, 1)}
        e0 = MathTex(r"X = 0:\ \ \tfrac{%d + %d}{2} =" % tuple(ys[0]), num(D["ce_E0"]), font_size=36)
        e1 = MathTex(r"X = 1:\ \ \tfrac{%d + %d}{2} =" % tuple(ys[1]), num(D["ce_E1"]), font_size=36)
        e0[1].set_color(ACC); e1[1].set_color(ACC)
        VGroup(e0, e1).arrange(DOWN, buff=0.4, aligned_edge=LEFT).move_to([RX, 1.0, 0])
        self.say("ce_example")
        self.play(FadeOut(VGroup(d2, legs)), ReplacementTransform(d1, dsm), run_time=0.7)
        self.play(FadeIn(tab), FadeIn(qax), run_time=0.7)
        self.play(LaggedStart(*[FadeIn(d, scale=1.5) for d in dots], lag_ratio=0.2), run_time=1.0)
        self.at_text("When X is 0")
        self.play(Indicate(VGroup(dots[0], dots[1]), color=ACC), FadeIn(e0[0]), run_time=0.9)
        self.at_text("the average is 2")
        self.play(Create(bar0), FadeIn(lb0), FadeIn(e0[1]), run_time=0.6)
        self.at_text("When X is 1")
        self.play(Indicate(VGroup(dots[2], dots[3]), color=ACC), FadeIn(e1[0]), run_time=0.9)
        self.at_text("the average is 4")
        self.play(Create(bar1), FadeIn(lb1), FadeIn(e1[1]), run_time=0.6)
        self.sync()

        # a cloud of pairs and the regression curve
        Qc = Plane(0, 4, -0.5, 5, -5.6, 1.2, -2.8, 1.9)
        cax = VGroup(Line(Qc.p(0, -0.5), Qc.p(4, -0.5), color=DIM, stroke_width=2),
                     Line(Qc.p(0, -0.5), Qc.p(0, 5), color=DIM, stroke_width=2),
                     M("X", size=30, color=MUTED).next_to(Qc.p(4, -0.5), RIGHT, buff=0.15),
                     M("Y", size=30, color=MUTED).next_to(Qc.p(0, 5), UP, buff=0.12))
        reg = lambda x: 1.0 + 0.55 * x + 0.7 * np.sin(1.6 * x)
        rng = np.random.default_rng(8)
        cx = rng.uniform(0.05, 3.95, 320)
        cy = reg(cx) + 0.45 * rng.standard_normal(320)
        keep = (cy > -0.4) & (cy < 4.9)
        cdots = VGroup(*[Dot(Qc.p(x, y), radius=0.035, color=INK).set_opacity(0.55) for x, y in zip(cx[keep], cy[keep])])
        xt = ValueTracker(0.35)
        slab = always_redraw(lambda: Rectangle(width=Qc.sx(0.14), height=Qc.sy(5.4), stroke_width=0, fill_color=ACC,
                                               fill_opacity=0.18).move_to(Qc.p(xt.get_value(), 2.25)))
        sdot = always_redraw(lambda: Dot(Qc.p(xt.get_value(), reg(xt.get_value())), radius=0.09, color=ACC))
        slx = always_redraw(lambda: M("x", size=32, color=ACC).next_to(Qc.p(xt.get_value(), -0.5), DOWN, buff=0.12))
        gx = np.linspace(0.35, 3.75, 120)
        trace = always_redraw(lambda: Qc.curve(gx[gx <= xt.get_value() + 1e-9] if xt.get_value() > 0.37 else gx[:2],
                                               reg(gx[gx <= xt.get_value() + 1e-9]) if xt.get_value() > 0.37 else reg(gx[:2]),
                                               color=ACC, sw=4))
        s1 = T("slice at x: average the Y values", size=26).move_to([RX, 1.2, 0])
        s2 = VGroup(T("as x moves:", size=26), T("the regression curve", size=28, color=ACC)).arrange(DOWN, buff=0.12)
        s2.move_to([RX, 0.0, 0])
        self.say("ce_slice")
        self.play(FadeOut(VGroup(tab, qax, dots, bar0, bar1, lb0, lb1, e0, e1)), run_time=0.6)
        self.play(FadeIn(cax), LaggedStart(*[FadeIn(d) for d in cdots], lag_ratio=0.003), run_time=1.0)
        self.at_text("take a thin")
        self.add(slab, slx)
        self.play(FadeIn(s1), run_time=0.5)
        self.at_text("average the Y")
        self.add(sdot, trace)
        self.at_text("As x moves")
        self.play(xt.animate.set_value(3.75), FadeIn(s2), run_time=max(min(self.remaining() - 0.6, 3.5), 1.5),
                  rate_func=linear)
        self.sync()
        for m in (slab, sdot, slx, trace):
            m.clear_updaters()

        # property one: best guess, errors as vertical bars
        def err_bars(g, color=BAD):
            return VGroup(*[Line(Q.p(x, y), Q.p(x, g[x]), color=color, stroke_width=5) for x, y in CE_PAIRS
                            if abs(y - g[x]) > 1e-9])
        best = {0: D["ce_E0"], 1: D["ce_E1"]}
        sq_best = [int(round((y - best[x]) ** 2)) for x, y in CE_PAIRS]
        sq_oth = [int(round((y - CE_OTHER[x]) ** 2)) for x, y in CE_PAIRS]
        bars_b = err_bars(best)
        p1t = T("property 1: the best guess", size=28, color=ACC).move_to([RX, 1.65, 0])
        g1 = T(f"guess {num(best[0])} and {num(best[1])}", size=26).move_to([RX, 1.0, 0])
        er1 = M(r"\text{error} = \tfrac{%s}{4} = %s" % (" + ".join(map(str, sq_best)), num(D["ce_mse_best"])),
                size=34).move_to([RX, 0.35, 0])
        g2 = T(f"guess {num(CE_OTHER[0])} when X = 0", size=26, color=BAD).move_to([RX, -0.5, 0])
        er2 = M(r"\text{error} = \tfrac{%s}{4} = %s" % (" + ".join(map(str, sq_oth)), num(D["ce_mse_other"])),
                size=34).move_to([RX, -1.15, 0])
        er3 = M(r"= %s + %s" % (num(D["ce_mse_best"]), num(D["ce_gap"])), size=36, color=ACC).move_to([RX, -1.85, 0])
        er3c = VGroup(T(f"{num(D['ce_gap'])}: average squared distance", size=24, color=MUTED),
                      T("between the two guesses", size=24, color=MUTED)).arrange(DOWN, buff=0.08).move_to([RX, -2.75, 0])
        bar0o = avg_bar(0, CE_OTHER[0], BAD)
        lb0o = T(num(CE_OTHER[0]), size=26, color=BAD).next_to(bar0o, LEFT, buff=0.12)
        self.say("ce_p1")
        self.play(FadeOut(VGroup(cax, cdots, slab, sdot, slx, trace, s1, s2)), run_time=0.6)
        self.play(FadeIn(qax), FadeIn(dots), FadeIn(p1t), run_time=0.6)
        self.at_text("Guessing 2")
        self.play(Create(bar0), Create(bar1), FadeIn(lb0), FadeIn(lb1), FadeIn(g1), run_time=0.7)
        self.play(Create(bars_b), run_time=0.6)
        self.at_text("gives an average")
        self.play(FadeIn(er1), run_time=0.6)
        self.at_text("Guess 3")
        self.play(FadeIn(bar0o), FadeIn(lb0o), FadeIn(g2), bar0.animate.set_opacity(0.35),
                  Transform(bars_b, err_bars({0: CE_OTHER[0], 1: best[1]})), run_time=0.9)
        self.at_text("the error grows")
        self.play(FadeIn(er2), run_time=0.6)
        self.at_text("that is 2.5")
        self.play(FadeIn(er3), run_time=0.6)
        self.at_text("plus the average")
        self.play(FadeIn(er3c), run_time=0.6)
        self.sync()

        # the general rule
        L1 = M(r"\mathbb{E}\,|Y - g(X)|^2", size=34)
        c1 = T("error of any guess g", size=24, color=MUTED)
        L2 = M(r"= \mathbb{E}\,\big|Y - \mathbb{E}[Y|X]\big|^2", size=34)
        c2 = T("error of the best guess", size=24, color=MUTED)
        L3 = M(r"+\ \mathbb{E}\,\big|g(X) - \mathbb{E}[Y|X]\big|^2", size=34)
        c3 = T("squared distance to the best guess", size=24, color=MUTED)
        rule = VGroup(L1, c1, L2, c2, L3, c3).arrange(DOWN, buff=0.12)
        for a, b in ((c1, L2), (c2, L3)):
            b.shift(0.0 * DOWN)
        rule.move_to([RX, 0.55, 0])
        ls = VGroup(tag("least squares learns the best guess", ACC, size=24),
                    T("the key to flow matching", size=26, color=ACC)).arrange(DOWN, buff=0.2).move_to([RX, -2.4, 0])
        self.say("ce_p1b")
        self.play(FadeOut(VGroup(p1t, g1, er1, g2, er2, er3, er3c)), run_time=0.5)
        self.play(FadeIn(VGroup(L1, c1)), run_time=0.6)
        self.at_text("is the error of the best")
        self.play(FadeIn(VGroup(L2, c2)), run_time=0.6)
        self.at_text("plus the squared")
        self.play(FadeIn(VGroup(L3, c3)), run_time=0.6)
        self.at_text("So the best")
        self.play(FadeIn(ls[0], shift=0.1 * UP), run_time=0.6)
        self.at_text("This is the key")
        self.play(FadeIn(ls[1]), run_time=0.5)
        self.sync()

        # property two: averaging shrinks the energy
        bars_best = err_bars(best)
        p2t = T("property 2: averaging shrinks the energy", size=26, color=ACC).move_to([RX, 1.65, 0])
        en = T("energy = average square", size=24, color=MUTED).move_to([RX, 1.15, 0])
        q1 = M(r"\mathbb{E}[Y^2] = " + num(D["ce_EY2"]), size=38).move_to([RX, 0.45, 0])
        q2 = M(r"\mathbb{E}\big[\mathbb{E}[Y|X]^2\big] = " + num(D["ce_EEY2"]), size=38).move_to([RX, -0.45, 0])
        q2s = T("smaller", size=24, color=MUTED).next_to(q2, DOWN, buff=0.12)
        q3 = M(r"%s = %s + %s" % (num(D["ce_EY2"]), num(D["ce_EEY2"]), num(D["ce_EY2"] - D["ce_EEY2"])),
               size=40, color=ACC).move_to([RX, -1.75, 0])
        q3c = T("gap = error of the best guess", size=24, color=MUTED).next_to(q3, DOWN, buff=0.15)
        assert abs(D["ce_EY2"] - D["ce_EEY2"] - D["ce_mse_best"]) < 1e-12
        self.say("ce_p2")
        self.play(FadeOut(VGroup(rule, ls, bar0o, lb0o)), bar0.animate.set_opacity(1),
                  ReplacementTransform(bars_b, bars_best), run_time=0.6)
        self.play(FadeIn(p2t), run_time=0.5)
        self.at_text("meaning")
        self.play(FadeIn(en), run_time=0.5)
        self.at_text("The average of Y")
        self.play(FadeIn(q1), run_time=0.6)
        self.at_text("The average of the squared")
        self.play(FadeIn(q2), run_time=0.6)
        self.at_text("smaller")
        self.play(FadeIn(q2s), run_time=0.4)
        self.at_text("The gap")
        self.play(FadeIn(q3), Indicate(bars_best, color=ACC), run_time=0.8)
        self.at_text("the error of")
        self.play(FadeIn(q3c), run_time=0.5)
        self.sync()

        # property three
        p3t = T("property 3", size=28, color=ACC).move_to([RX, 1.65, 0])
        f3 = fit(M(r"\mathbb{E}\big[h(X)\,Y\big] = \mathbb{E}\big[h(X)\,\mathbb{E}[Y|X]\big]", size=34), CW)
        f3.move_to([RX, 0.85, 0])
        f3c = T("for any function h", size=24, color=MUTED).next_to(f3, DOWN, buff=0.18)
        why = VGroup(T("inside a slice, h(X) is constant:", size=24), T("average Y first", size=24)) \
            .arrange(DOWN, buff=0.08).move_to([RX, -0.6, 0])
        slabs = VGroup(*[RoundedRectangle(width=Q.sx(0.5), height=Q.sy(6.6), corner_radius=0.1, stroke_width=0,
                                          fill_color=ACC, fill_opacity=0.12).move_to(Q.p(k, 3.5)) for k in (0, 1)])
        hl = VGroup(*[M(r"h(%d)" % k, size=30, color=ACC).next_to(Q.p(k, 7.0), UP, buff=0.12) for k in (0, 1)])
        self.say("ce_p3")
        self.play(FadeOut(VGroup(p2t, en, q1, q2, q2s, q3, q3c, bars_best)), run_time=0.5)
        self.play(FadeIn(p3t), run_time=0.4)
        self.at_text("for any function")
        self.play(FadeIn(f3c), run_time=0.4)
        self.at_text("the average of h")
        self.play(FadeIn(f3), run_time=0.8)
        self.at_text("Inside a slice")
        self.play(FadeIn(slabs), FadeIn(hl), FadeIn(why), run_time=0.8)
        self.sync()

        lhs = sum(CE_H[x] * y for x, y in CE_PAIRS) / 4
        rhs = sum(CE_H[x] * best[x] for x, y in CE_PAIRS) / 4
        assert abs(lhs - D["ce_tower_lhs"]) < 1e-12 and abs(rhs - D["ce_tower_rhs"]) < 1e-12
        hl2 = VGroup(*[M(r"h(%d) = %d" % (k, CE_H[k]), size=30, color=ACC).move_to(hl[k]) for k in (0, 1)])
        n1 = M(r"\tfrac{%s}{4} = %s" % (" + ".join(f"{CE_H[x]}\\cdot {y}" for x, y in CE_PAIRS), num(D["ce_tower_lhs"])),
               size=34)
        n2 = M(r"\tfrac{%s}{4} = %s" % (" + ".join(f"{CE_H[x]}\\cdot {num(best[x])}" for x, y in CE_PAIRS),
                                      num(D["ce_tower_rhs"])), size=34)
        VGroup(n1, n2).arrange(DOWN, buff=0.35).move_to([RX, -1.25, 0])
        fit(n1, CW); fit(n2, CW)
        eq5 = M(r"%s = %s" % (num(D["ce_tower_lhs"]), num(D["ce_tower_rhs"])), size=48, color=ACC).move_to([RX, -2.9, 0])
        self.say("ce_p3num")
        self.play(FadeOut(why), ReplacementTransform(hl, hl2), run_time=0.7)
        self.play(FadeIn(n1), run_time=0.6)
        self.play(FadeIn(n2), run_time=0.6)
        self.at_text("both averages")
        self.play(FadeIn(eq5, scale=1.2), run_time=0.6)
        self.end()
