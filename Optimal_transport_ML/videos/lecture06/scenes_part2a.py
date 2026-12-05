"""Part 2a of the Lecture 6 film: generative models and flow matching (scenes S15 to S21).
Every number on screen comes from data/l6.json or a data/*.npz file (data/compute.py).
1-D pictures: space across, time up (t = 0 at the bottom, t = 1 at the top), as in part 1."""

from common import *
from common import _box, _label, _text_leaves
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

    def check_layout(self):
        """RScene's check, but formulas count too: a MathTex reports a fill opacity of 0 at its top level (its
        glyphs carry the opacity), so RScene.check_layout skips every formula. Same rules otherwise."""
        if not getattr(self, "_timeline", None):
            return
        def visible(t):
            return max([m.get_fill_opacity() for m in t.family_members_with_points()] or [0.0]) > 0.05
        texts = [t for m in self.mobjects for t in _text_leaves(m) if visible(t)]
        found = []
        for t in texts:
            x0, x1, y0, y1 = _box(t)
            if x0 < -FRAME_X + SAFE or x1 > FRAME_X - SAFE or y0 < -FRAME_Y + SAFE or y1 > FRAME_Y - SAFE:
                found.append(f"at the frame edge: {_label(t)}")
            fs = getattr(t, "font_size", None)
            if fs is not None and fs < MIN_FONT:
                found.append(f"text too small ({fs:.0f}): {_label(t)}")
        for i, a in enumerate(texts):
            ax0, ax1, ay0, ay1 = _box(a)
            for b in texts[i + 1:]:
                if a in b.get_family() or b in a.get_family():
                    continue
                bx0, bx1, by0, by1 = _box(b)
                if min(ax1, bx1) - max(ax0, bx0) > 0.03 and min(ay1, by1) - max(ay0, by0) > 0.03:
                    found.append(f"text overlap: {_label(a)} / {_label(b)}")
        beat = self._timeline[-1]
        for w in found:
            if w not in beat.setdefault("warnings", []):
                beat["warnings"].append(w)
                print(f"[layout] {type(self).__name__} {beat['key']}: {w}", flush=True)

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

        def path_of(p0, n=330):
            pts, p = [p0], np.array(p0, float)
            while len(pts) < n and p[0] < R - 0.25:
                p = p + 0.025 * field(p)
                pts.append(p.copy())
            while len(pts) < n:
                pts.append(pts[-1].copy())
            return np.array(pts)
        paths = [path_of(np.array([L + 0.25, y, 0.0])) for y in np.linspace(B + 1.3, Tp - 0.45, 5)]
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
            box = RoundedRectangle(width=3.9, height=2.9, corner_radius=0.15, color=color, stroke_width=2)
            ttl_ = VGroup(T(n, size=30, color=ACC, weight=BOLD), T(title, size=28)).arrange(RIGHT, buff=0.2)
            icon.move_to(box.get_center() + 0.7 * UP)
            ttl_.move_to(box.get_center() + 0.15 * DOWN)
            sb = T(sub, size=24, color=MUTED).move_to(box.get_center() + 0.75 * DOWN)
            return VGroup(box, icon, ttl_, sb)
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
        RX, CW = 4.35, 4.9      # a slightly wider formula column in this scene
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
        Q = Plane(-0.5, 1.5, 0, 7, -3.5, 0.7, -2.7, 1.9)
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
        tab = VGroup(table, tline, tq).move_to([-5.75, -0.2, 0])
        dsm = cond(36).move_to([RX, 2.5, 0])

        def avg_bar(k, val, color=ACC):
            return Line(Q.p(k - 0.22, val), Q.p(k + 0.22, val), color=color, stroke_width=5)
        bar0, bar1 = avg_bar(0, D["ce_E0"]), avg_bar(1, D["ce_E1"])
        lb0 = T(num(D["ce_E0"]), size=26, color=ACC).next_to(bar0, RIGHT, buff=0.12)
        lb1 = T(num(D["ce_E1"]), size=26, color=ACC).next_to(bar1, RIGHT, buff=0.12)
        ys = {k: [y for x, y in CE_PAIRS if x == k] for k in (0, 1)}
        e0 = MathTex(r"X = 0:\ \ \frac{%d + %d}{2} =" % tuple(ys[0]), num(D["ce_E0"]), font_size=36)
        e1 = MathTex(r"X = 1:\ \ \frac{%d + %d}{2} =" % tuple(ys[1]), num(D["ce_E1"]), font_size=36)
        e0[1].set_color(ACC); e1[1].set_color(ACC)
        VGroup(e0, e1).arrange(DOWN, buff=0.45, aligned_edge=LEFT).move_to([RX, 0.8, 0])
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
        Qc = Plane(0, 4, -0.5, 5, -5.7, 0.8, -2.8, 1.9)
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
        s1 = VGroup(T("slice at x:", size=26), T("average the Y values in it", size=26)).arrange(DOWN, buff=0.12)
        s1.move_to([RX, 1.2, 0])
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
        p1t = T("property 1: the best guess", size=26, color=ACC).move_to([RX, 1.75, 0])
        g1 = T(f"guess {num(best[0])} and {num(best[1])}", size=26).move_to([RX, 1.15, 0])
        er1 = M(r"\text{error} = \frac{%s}{4} = %s" % (" + ".join(map(str, sq_best)), num(D["ce_mse_best"])),
                size=34).move_to([RX, 0.4, 0])
        g2 = T(f"guess {num(CE_OTHER[0])} when X = 0", size=26, color=BAD).move_to([RX, -0.45, 0])
        er2 = M(r"\text{error} = \frac{%s}{4} = %s" % (" + ".join(map(str, sq_oth)), num(D["ce_mse_other"])),
                size=34).move_to([RX, -1.2, 0])
        er3 = M(r"= %s + %s" % (num(D["ce_mse_best"]), num(D["ce_gap"])), size=36, color=ACC).move_to([RX, -2.0, 0])
        er3c = VGroup(T(f"{num(D['ce_gap'])} = average squared distance", size=24, color=MUTED),
                      T("between the two guesses", size=24, color=MUTED)).arrange(DOWN, buff=0.08).move_to([RX, -2.85, 0])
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
        c3 = VGroup(T("squared distance", size=24, color=MUTED), T("to the best guess", size=24, color=MUTED)) \
            .arrange(DOWN, buff=0.06)
        rule = VGroup(L1, c1, L2, c2, L3, c3).arrange(DOWN, buff=0.12)
        rule.move_to([RX, 0.2, 0])
        ls = VGroup(tag("least squares learns it", ACC, size=26),
                    T("the key to flow matching", size=26, color=ACC)).arrange(DOWN, buff=0.2).move_to([RX, -2.65, 0])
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
        p2t = VGroup(T("property 2:", size=26, color=ACC), T("averaging shrinks the energy", size=26, color=ACC)) \
            .arrange(DOWN, buff=0.1).move_to([RX, 1.6, 0])
        en = T("energy = average square", size=24, color=MUTED).move_to([RX, 0.9, 0])
        q1 = M(r"\mathbb{E}[Y^2] = " + num(D["ce_EY2"]), size=38).move_to([RX, 0.25, 0])
        q2 = M(r"\mathbb{E}\big[\mathbb{E}[Y|X]^2\big] = " + num(D["ce_EEY2"]), size=38).move_to([RX, -0.6, 0])
        q2s = T("smaller", size=24, color=MUTED).next_to(q2, DOWN, buff=0.12)
        q3 = M(r"%s = %s + %s" % (num(D["ce_EY2"]), num(D["ce_EEY2"]), num(D["ce_EY2"] - D["ce_EEY2"])),
               size=40, color=ACC).move_to([RX, -1.95, 0])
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
        why = VGroup(T("inside a slice, h(X) is constant,", size=24), T("so we may average Y first", size=24)) \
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
        n1 = M(r"\frac{%s}{4} = %s" % (" + ".join(f"{CE_H[x]}\\cdot {y}" for x, y in CE_PAIRS), num(D["ce_tower_lhs"])),
               size=34)
        n2 = M(r"\frac{%s}{4} = %s" % (" + ".join(f"{CE_H[x]}\\cdot {num(best[x])}" for x, y in CE_PAIRS),
                                      num(D["ce_tower_rhs"])), size=34)
        VGroup(n1, n2).arrange(DOWN, buff=0.3).move_to([RX, -1.3, 0])
        fit(n1, CW); fit(n2, CW)
        eq5 = M(r"%s = %s" % (num(D["ce_tower_lhs"]), num(D["ce_tower_rhs"])), size=48, color=ACC).move_to([RX, -3.1, 0])
        self.say("ce_p3num")
        self.play(FadeOut(why), ReplacementTransform(hl, hl2), run_time=0.7)
        self.play(FadeIn(n1), run_time=0.6)
        self.play(FadeIn(n2), run_time=0.6)
        self.at_text("both averages")
        self.play(FadeIn(eq5, scale=1.2), run_time=0.6)
        self.end()


# ================================================================== S18
class S18_FMIdea(P2):
    def construct(self):
        head = self.section("6", "Flow matching")
        s1 = VGroup(tag("1", ACC, size=26), T("choose the motion", size=32)).arrange(RIGHT, buff=0.3)
        s2 = VGroup(tag("2", ACC, size=26), T("find a velocity field that produces it", size=32)).arrange(RIGHT, buff=0.3)
        steps = VGroup(s1, s2).arrange(DOWN, buff=0.5, aligned_edge=LEFT).move_to([0, 0.2, 0])
        self.say("fm_title")
        self.play(FadeIn(head), run_time=0.6)
        self.at_text("choose the motion")
        self.play(FadeIn(s1, shift=0.1 * UP), run_time=0.6)
        self.at_text("then find")
        self.play(FadeIn(s2, shift=0.1 * UP), run_time=0.6)
        self.sync()

        # independent pairs joined by straight segments
        P = Plane(-4, 11, 0, 1, -5.9, 1.9, -2.3, 1.5)
        a0, a1 = bell_pair(P, scale=2.0)
        frame = space_time(P, (-2, 0, 2, 4, 6, 8, 10))
        rng = np.random.default_rng(21)
        n = 16
        X0 = np.clip(rng.normal(0, 1, n), -2.6, 2.6)
        X1 = np.clip(rng.normal(4, 2, n), -2.5, 10.5)
        d0 = VGroup(*[Dot(P.p(a, 0), radius=0.06, color=SRC) for a in X0])
        d1 = VGroup(*[Dot(P.p(b, 1), radius=0.06, color=TGT) for b in X1])
        segs = VGroup(*[Line(P.p(a, 0), P.p(b, 1), color=PAIR, stroke_width=2.5) for a, b in zip(X0, X1)])
        c1 = T("independent coupling", size=28, color=PAIR).move_to([RX, 2.35, 0])
        c2 = MathTex(r"X_0 \sim \alpha_0", r",\quad", r"X_1 \sim \alpha_1", font_size=36, color=INK).move_to([RX, 1.75, 0])
        c2[0].set_color(SRC); c2[2].set_color(TGT)
        self.say("fm_pairs")
        self.play(FadeOut(steps), FadeIn(frame), FadeIn(a0), FadeIn(a1), run_time=0.7)
        self.play(LaggedStart(*[FadeIn(d, scale=1.5) for d in d0], lag_ratio=0.05), run_time=0.8)
        self.at_text("a data point")
        self.play(LaggedStart(*[FadeIn(d, scale=1.5) for d in d1], lag_ratio=0.05), run_time=0.8)
        self.at_text("independently")
        self.play(FadeIn(c2), run_time=0.5)
        self.at_text("that is the independent")
        self.play(FadeIn(c1), run_time=0.5)
        self.at_text("Join them")
        self.play(LaggedStart(*[Create(s) for s in segs], lag_ratio=0.06), run_time=1.4)
        self.sync()

        # one point moving along one segment
        k = int(np.argmin(np.abs(X0 + 0.6) + np.abs(X1 - 6.5) / 3))
        hi = Line(P.p(X0[k], 0), P.p(X1[k], 1), color=ACC, stroke_width=4)
        tt = ValueTracker(0.0)
        mover = always_redraw(lambda: Dot(P.p((1 - tt.get_value()) * X0[k] + tt.get_value() * X1[k], tt.get_value()),
                                          radius=0.1, color=ACC))
        mlab = always_redraw(lambda: M("X_t", size=32, color=ACC).next_to(mover, LEFT, buff=0.12))
        f1 = M(r"X_t = (1-t)\,X_0 + t\,X_1", size=38).move_to([RX, 0.85, 0])
        f2v = M(r"\frac{d}{dt}\,X_t = X_1 - X_0", size=38).move_to([RX, -0.15, 0])
        f2c = T("constant velocity", size=24, color=MUTED).next_to(f2v, DOWN, buff=0.15)
        self.say("fm_interp")
        self.play(segs.animate.set_opacity(0.4), Create(hi), run_time=0.6)
        self.add(mover, mlab)
        self.play(tt.animate.set_value(0.6), FadeIn(f1), run_time=1.6, rate_func=linear)
        self.at_text("moves along")
        self.play(tt.animate.set_value(1.0), run_time=1.0, rate_func=linear)
        self.play(tt.animate.set_value(0.6), FadeIn(f2v), FadeIn(f2c), run_time=1.0, rate_func=linear)
        self.sync()
        mover.clear_updaters(); mlab.clear_updaters()

        # many pairs: the motion alpha_t
        s = ValueTracker(0.0)
        xs = np.linspace(P.x0, P.x1, 300)
        movers = VGroup(*[always_redraw(lambda a=a, b=b: Dot(P.p((1 - s.get_value()) * a + s.get_value() * b,
                                                                 s.get_value()), radius=0.07, color=FLOW))
                          for a, b in zip(X0, X1)])
        sig = lambda t: np.sqrt((1 - t) ** 2 + 4 * t ** 2)     # alpha_t = N(4t, (1-t)^2 + 4t^2) for independent pairs
        dens = always_redraw(lambda: P.density(xs, gauss(xs, 4 * s.get_value(), sig(s.get_value())), s.get_value(),
                                               2.0, FLOW, fill=0.2))
        f3 = M(r"\alpha_t = \text{distribution of } X_t", size=34, color=FLOW).move_to([RX, -1.3, 0])
        f3t = tag("the motion we choose", FLOW, size=24).move_to([RX, -2.1, 0])
        self.say("fm_alphat")
        self.play(FadeOut(VGroup(hi, mover, mlab)), segs.animate.set_opacity(0.55), run_time=0.5)
        self.add(movers)
        self.play(s.animate.set_value(0.45), run_time=1.5)
        self.at_text("the points form")
        self.add(dens)
        self.play(FadeIn(f3), run_time=0.6)
        self.at_text("It starts")
        self.play(s.animate.set_value(0.0), run_time=1.0)
        self.play(s.animate.set_value(1.0), run_time=2.4, rate_func=linear)
        self.at_text("This is the motion")
        self.play(s.animate.set_value(0.5), FadeIn(f3t), run_time=1.0)
        self.sync()
        for m in list(movers) + [dens]:
            m.clear_updaters()

        # segments cross at one place and time: which velocity?
        xc, tc = 3.0, 0.5
        aa = np.array([-1.2, -0.4, 0.4, 1.2, 2.0])               # five pairs through (x, t) = (3, 1/2)
        bb = (xc - (1 - tc) * aa) / tc
        vel = bb - aa
        cross = VGroup(*[Line(P.p(a, 0), P.p(b, 1), color=INK, stroke_width=3) for a, b in zip(aa, bb)])
        ring = Circle(radius=0.22, color=ACC, stroke_width=3).move_to(P.p(xc, tc))
        panel = RoundedRectangle(width=4.4, height=2.45, corner_radius=0.15, color=ACC, stroke_width=1.5)
        panel.move_to([RX, 1.45, 0])
        ptitle = T("their velocities", size=24, color=MUTED).move_to([RX, 2.4, 0])
        x_st = RX - 1.95
        sc = 0.21
        varr = VGroup(*[Arrow([x_st, 2.02 - 0.23 * i, 0], [x_st + sc * v, 2.02 - 0.23 * i, 0], buff=0, color=PAIR,
                              stroke_width=3, max_tip_length_to_length_ratio=0.12) for i, v in enumerate(vel)])
        which = VGroup(T("one arrow per place:", size=26, color=ACC), T("which one?", size=26, color=ACC)) \
            .arrange(DOWN, buff=0.1).move_to([RX, -0.35, 0])
        self.say("fm_cross")
        self.play(FadeOut(VGroup(movers, dens, f1, f2v, f2c, f3, f3t, c1, c2)), segs.animate.set_opacity(0.3),
                  run_time=0.6)
        self.play(LaggedStart(*[Create(c) for c in cross], lag_ratio=0.1), run_time=1.0)
        self.at_text("At one place")
        self.play(Create(ring), FadeIn(panel), FadeIn(ptitle), run_time=0.6)
        self.at_text("with different")
        self.play(LaggedStart(*[GrowArrow(a) for a in varr], lag_ratio=0.12), run_time=1.0)
        self.at_text("A velocity field")
        self.play(FadeIn(which), run_time=0.6)
        self.sync()

        avg = Arrow([x_st, 0.72, 0], [x_st + sc * vel.mean(), 0.72, 0], buff=0, color=FLOW, stroke_width=6,
                    max_tip_length_to_length_ratio=0.15)
        avl = T("average", size=24, color=FLOW).next_to(avg, RIGHT, buff=0.15)
        fbox = boxed(M(r"v_t(x) = \mathbb{E}[\,X_1 - X_0 \mid X_t = x\,]", size=32, color=FLOW), color=FLOW, buff=0.2)
        fbox.move_to([RX, -1.25, 0])
        fcap = T("a conditional expectation", size=24, color=MUTED).next_to(fbox, DOWN, buff=0.18)
        self.say("fm_avg")
        self.play(FadeOut(which), run_time=0.4)
        self.play(GrowArrow(avg), FadeIn(avl), run_time=0.8)
        self.at_text("The flow-matching field")
        self.play(FadeIn(fbox), run_time=0.8)
        self.at_text("In symbols")
        self.play(FadeIn(fcap), run_time=0.5)
        self.sync()

        # second form: what remains of the segment, divided by the time left
        j = 2
        done = Line(P.p(aa[j], 0), P.p(xc, tc), color=INK, stroke_width=3)
        rest = Line(P.p(xc, tc), P.p(bb[j], 1), color=ACC, stroke_width=6)
        g1 = M(r"X_1 - X_t = (1-t)\,(X_1 - X_0)", size=32).move_to([RX, 0.75, 0])
        g1c = T("what remains of the segment", size=24, color=ACC).next_to(g1, DOWN, buff=0.15)
        g2 = M(r"v_t(x) = \frac{\mathbb{E}[\,X_1 \mid X_t = x\,] - x}{1 - t}", size=34, color=FLOW).move_to([RX, -1.05, 0])
        g2c = VGroup(T("expected destination minus x,", size=24, color=MUTED),
                     T("over the time left", size=24, color=MUTED)).arrange(DOWN, buff=0.08).next_to(g2, DOWN, buff=0.18)
        self.say("fm_form2")
        self.play(FadeOut(VGroup(panel, ptitle, varr, avg, avl, fcap)), fbox.animate.move_to([RX, 2.15, 0]),
                  cross.animate.set_opacity(0.35), run_time=0.7)
        self.play(FadeIn(done), Create(rest), run_time=0.7)
        self.play(FadeIn(g1), FadeIn(g1c), run_time=0.7)
        self.at_text("So the field")
        self.play(FadeIn(g2), run_time=0.8)
        self.at_text("the expected destination")
        self.play(FadeIn(g2c), run_time=0.5)
        self.sync()

        dest = bb.mean()                                          # E[X_1 | X_t = 3] = 5.6 here
        part = Dot(P.p(xc, tc), radius=0.11, color=FLOW)
        mark = Triangle(color=ACC, fill_color=ACC, fill_opacity=1, stroke_width=0).scale(0.13).rotate(PI)
        mark.move_to(P.p(dest, 1) + 0.13 * UP)
        head_ar = Arrow(P.p(xc, tc), P.p(dest, 1), buff=0.05, color=FLOW, stroke_width=5,
                        max_tip_length_to_length_ratio=0.12)
        rd = VGroup(T("a particle at x heads for", size=26), T("its expected destination,", size=26, color=ACC),
                    T("arriving exactly at t = 1", size=26)).arrange(DOWN, buff=0.1).move_to([RX, -2.5, 0])
        self.say("fm_read")
        self.play(FadeOut(VGroup(done, rest, cross, ring, g1, g1c, g2c)), run_time=0.5)
        self.play(FadeIn(part, scale=1.5), FadeIn(rd[0]), run_time=0.6)
        self.at_text("heads for")
        self.play(FadeIn(mark), FadeIn(rd[1]), run_time=0.6)
        self.play(GrowArrow(head_ar), run_time=0.8)
        self.at_text("at exactly")
        self.play(FadeIn(rd[2]), MoveAlongPath(part.copy(), Line(P.p(xc, tc), P.p(dest, 1))), run_time=1.2)
        self.end()


# ================================================================== S19
class S19_FMWhy(P2):
    def construct(self):
        head = self.section("6", "Flow matching")
        self.add(head)
        book = tag("course book, Prop. 16.3", ACC, size=26).move_to([0, 1.9, 0])
        it1 = M(r"\text{1}\quad v_t = \text{best least-squares fit of } X_1 - X_0 \text{ from } X_t", size=40)
        it1.move_to([0, 0.8, 0])
        it1c = T("property 1 of the conditional expectation", size=24, color=MUTED).next_to(it1, DOWN, buff=0.2)
        it2 = M(r"\text{2}\quad v_t \text{ moves } \alpha_t \text{ from noise to data}", size=40).move_to([0, -0.7, 0])
        it2c = T("it obeys the continuity equation", size=24, color=MUTED).next_to(it2, DOWN, buff=0.2)
        self.say("why_thm")
        self.play(FadeIn(book, shift=0.1 * UP), run_time=0.7)
        self.sync()
        self.say("why_1")
        self.play(FadeIn(it1), run_time=0.8)
        self.at_text("That is property")
        self.play(FadeIn(it1c), run_time=0.5)
        self.sync()
        self.say("why_2")
        self.play(FadeIn(it2), run_time=0.8)
        self.at_text("It obeys")
        self.play(FadeIn(it2c), run_time=0.5)
        self.sync()

        # the proof, on a line: a probe phi and one pair
        goal = VGroup(T("to show:", size=26, color=ACC), M(r"v_t \text{ moves } \alpha_t", size=36)).arrange(RIGHT, buff=0.25)
        goal.move_to([0, 2.35, 0])
        C = Plane(-4, 11, -1.2, 1.2, -6.5, -0.7, -2.5, 0.9)
        cx = np.linspace(-4, 11, 300)
        phi = lambda x: 0.85 * np.sin(0.55 * x + 0.4) * np.exp(-0.004 * (x - 3) ** 2)
        dphi = lambda x: (0.85 * 0.55 * np.cos(0.55 * x + 0.4) - 0.85 * 0.008 * (x - 3) * np.sin(0.55 * x + 0.4)) \
            * np.exp(-0.004 * (x - 3) ** 2)
        cax = C.hline(0, color=DIM)
        pc = C.curve(cx, phi(cx), color=ACC, sw=4)
        pl = M(r"\varphi", size=40, color=ACC).move_to(C.p(-3.0, 1.0))
        a, b = -1.0, 6.5
        tt = ValueTracker(0.0)
        xt = lambda: (1 - tt.get_value()) * a + tt.get_value() * b
        pdot = always_redraw(lambda: Dot(C.p(xt(), 0), color=INK, radius=0.09))
        plab = always_redraw(lambda: M("X_t", size=30).next_to(C.p(xt(), 0), DOWN, buff=0.15))
        pval = always_redraw(lambda: DashedLine(C.p(xt(), 0), C.p(xt(), phi(xt())), color=ACC, stroke_width=3))
        tang = always_redraw(lambda: Line(C.p(xt() - 1.2, phi(xt()) - 1.2 * dphi(xt())),
                                          C.p(xt() + 1.2, phi(xt()) + 1.2 * dphi(xt())), color=MUTED, stroke_width=2))
        e0 = Dot(C.p(a, 0), radius=0.07, color=SRC)
        e1 = Dot(C.p(b, 0), radius=0.07, color=TGT)
        pcap = M(r"\text{one pair: } X_t \text{ moves at velocity } X_1 - X_0", size=30, color=MUTED).move_to([-3.6, -3.2, 0])
        RP, WP = 3.55, 6.3
        pf1 = M(r"\frac{d}{dt}\,\varphi(X_t) = \varphi'(X_t)\,(X_1 - X_0)", size=36).move_to([RP, 1.15, 0])
        pf1c = T("chain rule, along one segment", size=24, color=MUTED).next_to(pf1, DOWN, buff=0.15)
        self.say("why_proof1")
        self.play(FadeOut(VGroup(book, it1, it1c, it2c)), ReplacementTransform(it2, goal), run_time=0.7)
        self.at_text("Take a probe")
        self.play(FadeIn(cax), Create(pc), FadeIn(pl), run_time=0.8)
        self.at_text("Along each")
        self.add(pval, tang, pdot, plab)
        self.play(FadeIn(e0), FadeIn(e1), FadeIn(pcap), run_time=0.4)
        self.play(tt.animate.set_value(0.7), run_time=max(min(self.remaining() - 1.2, 2.5), 1.0), rate_func=linear)
        self.play(FadeIn(pf1), FadeIn(pf1c), run_time=0.6)
        self.sync()
        for m in (pdot, plab, pval, tang):
            m.clear_updaters()

        # all pairs: property 3
        rng = np.random.default_rng(9)
        A = np.clip(rng.normal(0, 1, 6), -2.5, 2.5)
        B = np.clip(rng.normal(4, 2, 6), -3, 10.5)
        s = ValueTracker(0.0)
        many = VGroup(*[always_redraw(lambda a=a_, b=b_: Dot(C.p((1 - s.get_value()) * a + s.get_value() * b, 0),
                                                              color=INK, radius=0.07)) for a_, b_ in zip(A, B)])
        pf2 = M(r"\mathbb{E}\big[\varphi'(X_t)\,(X_1 - X_0)\big] = \mathbb{E}\big[\varphi'(X_t)\, v_t(X_t)\big]", size=32)
        fit(pf2, WP).move_to([RP, -0.25, 0])
        pf2c = M(r"\text{property 3: } \varphi'(X_t) \text{ depends only on } X_t", size=30, color=MUTED)
        pf2c.next_to(pf2, DOWN, buff=0.15)
        pcap2 = T("many pairs at once", size=26, color=MUTED).move_to(pcap)
        self.say("why_proof2")
        self.play(FadeOut(VGroup(pdot, plab, pval, tang, e0, e1)), ReplacementTransform(pcap, pcap2), run_time=0.5)
        self.add(many)
        self.play(s.animate.set_value(0.6), run_time=2.0, rate_func=linear)
        self.at_text("by property three")
        self.play(FadeIn(pf2), run_time=0.8)
        self.play(FadeIn(pf2c), run_time=0.5)
        self.sync()

        pf3 = boxed(M(r"\frac{d}{dt}\,\mathbb{E}\big[\varphi(X_t)\big] = \mathbb{E}\big[\varphi'(X_t)\, v_t(X_t)\big]",
                      size=36, color=ACC), color=ACC, buff=0.2)
        fit(pf3, WP).move_to([RP, -1.85, 0])
        pf3c = T("the continuity equation, probe form ✓", size=26, color=ACC).next_to(pf3, DOWN, buff=0.18)
        self.say("why_proof3")
        self.play(s.animate.set_value(1.0), run_time=1.2, rate_func=linear)
        self.play(FadeIn(pf3), run_time=0.8)
        self.at_text("That is exactly")
        self.play(FadeIn(pf3c), run_time=0.6)
        self.sync()
        for m in many:
            m.clear_updaters()

        # consequence: follow the field from noise and land on the data
        P = Plane(-4, 11, 0, 1, -5.9, 1.9, -2.3, 1.5)
        a0, a1 = bell_pair(P, scale=2.0)
        frame = space_time(P, (-2, 0, 2, 4, 6, 8, 10))
        tg = np.linspace(0, 1, 101)
        s2 = lambda t: (1 - t) ** 2 + 4 * t ** 2
        fans = load_npz("re_fans.npz")
        assert np.allclose(fans["fm"], 4 * fans["t"][:, None] + np.sqrt(s2(fans["t"]))[:, None] * fans["x0"], atol=1e-6)
        traj = VGroup(*[P.curve(4 * tg + np.sqrt(s2(tg)) * z, tg, color=FLOW, sw=3) for z in NORM_Q])
        c1 = VGroup(T("start from noise,", size=26), T("follow the field:", size=26),
                    T("land exactly on the data", size=26, color=FLOW)).arrange(DOWN, buff=0.12).move_to([RX, 1.4, 0])
        c2 = VGroup(T("training needs only pairs:", size=24, color=MUTED), T("no density, and no", size=24, color=MUTED),
                    T("differential equation to solve", size=24, color=MUTED)).arrange(DOWN, buff=0.1).move_to([RX, -0.2, 0])
        self.say("why_conseq")
        self.play(FadeOut(VGroup(goal, cax, pc, pl, many, pcap2, pf1, pf1c, pf2, pf2c, pf3, pf3c)), run_time=0.6)
        self.play(FadeIn(frame), FadeIn(a0), FadeIn(a1), FadeIn(c1[0]), run_time=0.7)
        self.at_text("follow the field")
        self.play(LaggedStart(*[Create(c) for c in traj], lag_ratio=0.08), FadeIn(c1[1]), run_time=1.8)
        self.at_text("and you land")
        self.play(FadeIn(c1[2]), Indicate(a1, color=TGT, scale_factor=1.02), run_time=0.8)
        self.at_text("Training needs")
        self.play(FadeIn(c2), run_time=0.7)
        self.sync()

        # the trajectories do not cross, unlike the segments
        rng = np.random.default_rng(5)
        partners = rng.permutation(4 + 2 * NORM_Q)
        segs = VGroup(*[Line(P.p(z, 0), P.p(w, 1), color=PAIR, stroke_width=2.5) for z, w in zip(NORM_Q, partners)])
        k = int(np.argmax(np.abs(partners - (4 + 2 * NORM_Q)) * (np.abs(NORM_Q) < 0.6)))
        own = P.curve(4 * tg + np.sqrt(s2(tg)) * NORM_Q[k], tg, color=FLOW, sw=6)
        seg_k = Line(P.p(NORM_Q[k], 0), P.p(partners[k], 1), color=INK, stroke_width=4)
        n1 = VGroup(T("the trajectories do not", size=26, color=FLOW), T("cross before t = 1", size=26, color=FLOW))\
            .arrange(DOWN, buff=0.1).move_to([RX, 1.6, 0])
        n2 = VGroup(T("(Gaussian noise: the field's", size=24, color=MUTED), T("steepness stays bounded)", size=24, color=MUTED))\
            .arrange(DOWN, buff=0.08).move_to([RX, 0.6, 0])
        n3 = VGroup(T("own destination (green)", size=24, color=FLOW), T("≠ training partner (white)", size=24))\
            .arrange(DOWN, buff=0.1).move_to([RX, -0.7, 0])
        self.say("why_nocross")
        self.play(FadeOut(VGroup(c1, c2)), run_time=0.5)
        self.play(LaggedStart(*[Create(sg) for sg in segs], lag_ratio=0.05), traj.animate.set_stroke(width=4), run_time=1.2)
        self.bring_to_front(traj)
        self.play(FadeIn(n1), run_time=0.6)
        self.at_text("with Gaussian")
        self.play(FadeIn(n2), run_time=0.6)
        self.at_text("Each noise point")
        self.play(segs.animate.set_stroke(opacity=0.25), traj.animate.set_stroke(opacity=0.35), Create(own), Create(seg_k),
                  run_time=1.0)
        self.play(FadeIn(n3), run_time=0.6)
        self.end()


# ================================================================== S20
class S20_TwoAtoms(P2):
    def construct(self):
        head = self.section("6", "Flow matching")
        self.add(head)
        P = Plane(-3, 3, 0, 1, -5.6, 1.6, -2.3, 1.5)
        xs = np.linspace(P.x0, P.x1, 300)
        base, bell, atoms = atoms_frame(P)
        s1 = T("noise: N(0, 1)", size=26, color=SRC).move_to([RX, 1.5, 0])
        s2 = VGroup(T("data: −1 or +1,", size=26, color=TGT), T("probability ½ each", size=26, color=TGT)) \
            .arrange(DOWN, buff=0.1).move_to([RX, 0.55, 0])
        self.say("ta_setup")
        self.play(FadeIn(base), run_time=0.6)
        self.at_text("The noise")
        self.play(FadeIn(bell), FadeIn(s1), run_time=0.7)
        self.at_text("The data")
        self.play(FadeIn(atoms), FadeIn(s2), run_time=0.7)
        self.sync()

        # given the destination, X_t is a bell centred at +-t with width 1 - t
        def cone(sg):
            return Polygon(P.p(-1.5, 0), P.p(1.5, 0), P.p(sg, 1), stroke_color=PAIR, stroke_width=1.5,
                           fill_color=PAIR, fill_opacity=0.1)
        cp, cm = cone(1), cone(-1)
        th = 0.5
        tline = DashedLine(P.p(-3, th), P.p(3, th), color=DIM, stroke_width=1.5)
        tlab = T("t = ½", size=22, color=MUTED).next_to(P.p(-3, th), LEFT, buff=0.2)
        BS = 1.3
        bp = P.density(xs, gauss(xs, th, 1 - th), th, BS, PAIR, fill=0.18)
        bm = P.density(xs, gauss(xs, -th, 1 - th), th, BS, PAIR, fill=0.18)
        lp = T("if +1", size=24).move_to(P.p(2.25, 0.64))
        lm = T("if −1", size=24).move_to(P.p(-2.25, 0.64))
        g1 = M(r"X_1 = +1:\ \ X_t = t + (1-t)\,X_0", size=32).move_to([RX, 1.9, 0])
        g1c = T("a bell centred at t, width 1 − t", size=24, color=MUTED).next_to(g1, DOWN, buff=0.15)
        g2 = M(r"X_1 = -1:\ \ \text{centred at } -t", size=32).move_to([RX, 0.6, 0])
        self.say("ta_given")
        self.play(FadeOut(VGroup(s1, s2)), run_time=0.4)
        self.play(FadeIn(cp), FadeIn(g1), run_time=0.8)
        self.at_text("a bell centred")
        self.play(FadeIn(tline), FadeIn(tlab), FadeIn(bp), FadeIn(lp), FadeIn(g1c), run_time=0.8)
        self.at_text("If X one is minus")
        self.play(FadeIn(cm), FadeIn(bm), FadeIn(lm), FadeIn(g2), run_time=0.8)
        self.sync()

        # Bayes: compare the heights of the two bells at x
        xq = 0.2
        hp, hm = gauss(xq, th, 1 - th), gauss(xq, -th, 1 - th)
        xl = DashedLine(P.p(xq, th), P.p(xq, th) + BS * hp * UP, color=ACC, stroke_width=2.5)
        xd = Dot(P.p(xq, th), radius=0.08, color=ACC)
        xlab = M("x", size=32, color=ACC).next_to(xd, DOWN, buff=0.12)
        dp = Dot(P.p(xq, th) + BS * hp * UP, radius=0.07, color=ACC)
        dm = Dot(P.p(xq, th) + BS * hm * UP, radius=0.07, color=ACC)
        hpl = M("h_+", size=32, color=ACC).next_to(dp, UP, buff=0.08)
        hml = M("h_-", size=32, color=ACC).next_to(dm, RIGHT, buff=0.1).shift(0.06 * UP)
        bq = M(r"P_+ = \frac{h_+}{h_+ + h_-}", size=34).move_to([RX + 0.3, 2.35, 0])
        bqc = T("chance of +1, seeing x", size=24, color=MUTED).next_to(bq, DOWN, buff=0.12)
        self.say("ta_bayes")
        self.play(FadeOut(VGroup(g1, g1c, g2)), cp.animate.set_fill(opacity=0.04), cm.animate.set_fill(opacity=0.04),
                  run_time=0.5)
        self.play(FadeIn(xd), FadeIn(xlab), run_time=0.5)
        self.at_text("compare the heights")
        self.play(Create(xl), FadeIn(dp), FadeIn(dm), run_time=0.7)
        self.play(FadeIn(hpl), FadeIn(hml), run_time=0.6)
        self.at_text("The chance of plus")
        self.play(FadeIn(bq), FadeIn(bqc), run_time=0.8)
        self.sync()

        # the expected destination: a smooth step, tanh
        e1 = M(r"\mathbb{E}[X_1 \mid X_t = x] = P_+ - P_-", size=32).move_to([RX, 1.2, 0])
        e2 = M(r"= \tanh\!\Big(\frac{x\,t}{(1-t)^2}\Big)", size=32).move_to([RX + 0.6, 0.45, 0])
        S = Plane(-3, 3, -1, 1, RX - 1.6, RX + 1.9, -1.75, -0.45)
        sx = np.linspace(-3, 3, 200)
        step = VGroup(S.hline(0, color=DIM), Line(S.p(0, -1.05), S.p(0, 1.05), color=DIM, stroke_width=2),
                      DashedLine(S.p(-3, 1), S.p(3, 1), color=DIM, stroke_width=1),
                      DashedLine(S.p(-3, -1), S.p(3, -1), color=DIM, stroke_width=1),
                      S.curve(sx, np.tanh(th * sx / (1 - th) ** 2), color=ACC, sw=4),
                      T("+1", size=22, color=MUTED).next_to(S.p(-3, 1), LEFT, buff=0.1),
                      T("−1", size=22, color=MUTED).next_to(S.p(-3, -1), LEFT, buff=0.1),
                      T("t = ½", size=22, color=MUTED).next_to(S.p(3, -1), UP, buff=0.12).shift(0.1 * LEFT))
        e3 = M(r"v_t(x) = \frac{\tanh\big(x t/(1-t)^2\big) - x}{1-t}", size=32, color=FLOW).move_to([RX, -2.65, 0])
        self.say("ta_tanh")
        self.play(FadeOut(bqc), FadeIn(e1), run_time=0.7)
        self.at_text("It is a smooth")
        self.play(FadeIn(step), run_time=0.8)
        self.at_text("taken here")
        self.play(FadeIn(e2), run_time=0.7)
        self.at_text("The field follows")
        self.play(FadeIn(e3), run_time=0.8)
        self.sync()

        # two values of the field
        VS = 0.3                       # arrows: velocity times 0.3 (reduced scale)
        pts = [(0.5, 0.2, D["ta_v_05_02"]), (0.9, 0.5, D["ta_v_09_05"])]
        assert all(abs(v2a(t, x) - v) < 1e-9 for t, x, v in pts)
        dots = VGroup(*[Dot(P.p(x, t), radius=0.08, color=FLOW) for t, x, v in pts])
        arrs = VGroup(*[Arrow(P.p(x, t), P.p(x + VS * v, t), buff=0, color=FLOW, stroke_width=5, tip_length=0.12,
                              max_tip_length_to_length_ratio=0.5) for t, x, v in pts])
        vl1 = T(num(pts[0][2]), size=24, color=FLOW).next_to(dots[0], UP, buff=0.12)
        vl2 = T(num(pts[1][2]), size=24, color=FLOW).next_to(arrs[1], DOWN, buff=0.12)
        r1 = M(r"v_{1/2}(0.2) = " + num(pts[0][2]), size=34, color=FLOW).move_to([RX, 0.9, 0])
        r1c = T("a gentle drift", size=24, color=MUTED).next_to(r1, DOWN, buff=0.12)
        r2 = M(r"v_{0.9}(0.5) = " + num(pts[1][2]), size=34, color=FLOW).move_to([RX, -0.5, 0])
        r2c = T("decided: rushes to +1", size=24, color=MUTED).next_to(r2, DOWN, buff=0.12)
        note = T("arrows at reduced scale", size=22, color=MUTED).move_to([RX, -3.3, 0])
        self.say("ta_early")
        self.play(FadeOut(VGroup(bp, bm, lp, lm, xl, xd, xlab, dp, dm, hpl, hml, bq, e1, e2, step, cp, cm,
                                 tline, tlab)), e3.animate.move_to([RX, 2.3, 0]), run_time=0.7)
        self.play(FadeIn(dots[0]), GrowArrow(arrs[0]), FadeIn(vl1), FadeIn(r1), FadeIn(note), run_time=0.8)
        self.at_text("a gentle")
        self.play(FadeIn(r1c), run_time=0.4)
        self.at_text("At time 0.9")
        self.play(FadeIn(dots[1]), GrowArrow(arrs[1]), FadeIn(vl2), FadeIn(r2), run_time=0.8)
        self.at_text("the particle has")
        self.play(FadeIn(r2c), run_time=0.4)
        self.sync()

        # at t = 0 every particle heads for the data mean
        xs0 = np.array([-2.4, -1.8, -1.2, -0.6, 0.6, 1.2, 1.8, 2.4])
        a0s = VGroup(*[Arrow(P.p(x, 0.07), P.p(x + VS * v2a(0.0, x), 0.07), buff=0, color=FLOW, stroke_width=4,
                             tip_length=0.13, max_tip_length_to_length_ratio=0.4) for x in xs0])
        z1 = VGroup(T("at t = 0, the position", size=24), T("says nothing", size=24)).arrange(DOWN, buff=0.08)
        z1.move_to([RX, 1.15, 0])
        z2 = M(r"\mathbb{E}[X_1 \mid X_0 = x] = 0", size=32).move_to([RX, 0.3, 0])
        z2c = T("the data mean", size=24, color=MUTED).next_to(z2, DOWN, buff=0.12)
        z3 = M(r"v_0(x) = 0 - x = -x", size=36, color=FLOW).move_to([RX, -0.9, 0])
        z4 = T("first towards 0, then commit", size=24, color=MUTED).move_to([RX, -1.7, 0])
        self.say("ta_t0")
        self.play(FadeOut(VGroup(dots, arrs, vl1, vl2, r1, r1c, r2, r2c)), run_time=0.5)
        self.play(FadeIn(z1), run_time=0.5)
        self.at_text("The expected")
        self.play(FadeIn(z2), FadeIn(z2c), run_time=0.6)
        self.at_text("and the field")
        self.play(FadeIn(z3), LaggedStart(*[GrowArrow(a) for a in a0s], lag_ratio=0.06), run_time=1.0)
        self.at_text("Only later")
        self.play(FadeIn(z4), run_time=0.5)
        self.sync()

        # the trajectories
        z = load_npz("two_atoms.npz")
        traj = VGroup(*[P.curve(z["x"][:, i], z["t"], color=FLOW, sw=3) for i in range(z["x"].shape[1])])
        meet = VGroup(*[Circle(radius=0.2, color=ACC, stroke_width=3).move_to(P.p(sg, 1)) for sg in (-1, 1)])
        w1 = VGroup(T("they curve, and do not", size=26, color=FLOW), T("cross before t = 1", size=26, color=FLOW))\
            .arrange(DOWN, buff=0.1).move_to([RX, 1.0, 0])
        w2 = VGroup(T("flow map:", size=26, color=ACC), T("−1 below 0, +1 above 0", size=26, color=ACC))\
            .arrange(DOWN, buff=0.1).move_to([RX, -0.2, 0])
        w3 = VGroup(T("at t = 1 they meet:", size=24, color=BAD), T("the field is infinitely steep", size=24, color=BAD))\
            .arrange(DOWN, buff=0.08).move_to([RX, -1.4, 0])
        w4 = tag("the exception of part 1", ACC, size=24).move_to([RX, -2.4, 0])
        self.say("ta_traj")
        self.play(FadeOut(VGroup(a0s, z1, z2, z2c, z3, z4, note, e3)), run_time=0.5)
        self.play(LaggedStart(*[Create(c) for c in traj], lag_ratio=0.08), run_time=2.0)
        self.play(FadeIn(w1), run_time=0.5)
        self.at_text("Everything that starts")
        self.play(Indicate(VGroup(*traj[:4]), color=TGT, scale_factor=1.0), run_time=0.8)
        self.play(Indicate(VGroup(*traj[4:]), color=TGT, scale_factor=1.0), run_time=0.8)
        self.at_text("the flow map")
        self.play(FadeIn(w2), run_time=0.6)
        self.at_text("At time 1")
        self.play(Create(meet), FadeIn(w3), run_time=0.7)
        self.at_text("This is the exception")
        self.play(FadeIn(w4), run_time=0.5)
        self.end()


# ================================================================== S21
class S21_Training(P2):
    def construct(self):
        head = self.section("6", "Flow matching")
        self.add(head)
        nn = M(r"\text{one network } v_\theta(x, t) \text{ for all times;}\quad \theta:\ \text{its adjustable numbers}", size=40)
        nn.move_to([0, 1.7, 0])
        loss = MathTex(r"L(\theta) = \mathbb{E}\,\big|\,", r"v_\theta(X_t, t)", r"-", r"(X_1 - X_0)", r"\,\big|^2",
                       font_size=52, color=INK).move_to([0, 0.1, 0])
        loss[1].set_color(FLOW); loss[3].set_color(PAIR)
        b1 = Brace(loss[1], DOWN, color=FLOW)
        b1l = VGroup(T("network output at", size=24, color=FLOW), M("X_t", size=32, color=FLOW)).arrange(RIGHT, buff=0.12)
        b1l.next_to(b1, DOWN, buff=0.12)
        b2 = Brace(loss[3], DOWN, color=PAIR)
        b2l = T("segment velocity", size=24, color=PAIR).next_to(b2, DOWN, buff=0.12)
        b1l.shift(0.6 * LEFT)
        self.say("tr_loss")
        self.play(FadeIn(nn), run_time=0.8)
        self.at_text("Training minimises")
        self.play(FadeIn(loss[0]), FadeIn(loss[4]), run_time=0.6)
        self.at_text("the network's output")
        self.play(FadeIn(loss[1]), GrowFromCenter(b1), FadeIn(b1l), run_time=0.7)
        self.at_text("and the segment")
        self.play(FadeIn(loss[2]), FadeIn(loss[3]), GrowFromCenter(b2), FadeIn(b2l), run_time=0.7)
        self.sync()

        steps = bullets([T("draw a batch of noise points X₀ and data points X₁", size=28),
                         T("draw times t uniform in [0, 1]", size=28),
                         VGroup(T("form", size=28), M(r"X_t = (1-t)\,X_0 + t\,X_1", size=36)).arrange(RIGHT, buff=0.2),
                         T("adjust θ a little, to reduce the error on the batch", size=28)], size=28, buff=0.35)
        for i, r in enumerate(steps):
            r[0].become(T(str(i + 1), size=28, color=ACC, weight=BOLD).move_to(r[0]))
        steps.move_to([0, -0.7, 0])
        self.say("tr_algo")
        self.play(FadeOut(VGroup(nn, b1, b1l, b2, b2l)), loss.animate.scale(0.75).move_to([0, 2.2, 0]), run_time=0.7)
        for r, cue in zip(steps, ["draw a batch", "and times", "Form the", "Then adjust"]):
            self.at_text(cue)
            self.play(FadeIn(r, shift=0.1 * UP), run_time=0.6)
        self.sync()

        # property one: the loss is the distance to the field plus a constant
        q = T("we never see the field itself: why does it work?", size=28, color=MUTED).move_to([0, 1.2, 0])
        py = MathTex(r"L(\theta) = ", r"\mathbb{E}\,\big|v_\theta(X_t, t) - v_t(X_t)\big|^2", r"+", r"C",
                     font_size=48, color=INK).move_to([0, -0.2, 0])
        py[1].set_color(FLOW); py[3].set_color(ACC)
        pb1 = Brace(py[1], DOWN, color=FLOW)
        pb1l = T("distance from the network to the field", size=24, color=FLOW).next_to(pb1, DOWN, buff=0.12)
        pb2 = Brace(py[3], DOWN, color=ACC)
        pb2l = VGroup(T("error of the best guess:", size=24, color=ACC), T("does not depend on θ", size=24, color=ACC)) \
            .arrange(DOWN, buff=0.06).next_to(pb2, DOWN, buff=0.12)
        pb1l.shift(0.5 * LEFT)
        pb2l.shift(1.2 * RIGHT).shift(0.6 * DOWN)
        p1 = tag("property 1", ACC, size=24).next_to(py, UP, buff=0.4)
        self.say("tr_pyth")
        self.play(FadeOut(steps), run_time=0.5)
        self.play(FadeIn(q), run_time=0.6)
        self.at_text("By property one")
        self.play(FadeOut(q), FadeIn(p1), FadeIn(py[0]), run_time=0.6)
        self.at_text("the average squared")
        self.play(FadeIn(py[1]), GrowFromCenter(pb1), FadeIn(pb1l), run_time=0.7)
        self.at_text("plus a constant")
        self.play(FadeIn(py[2]), FadeIn(py[3]), GrowFromCenter(pb2), FadeIn(pb2l), run_time=0.7)
        self.sync()

        # the loss floor
        G = Plane(0, 1, 0, 1.2, -5.9, 0.6, -2.7, 1.2)
        Cf = 0.42
        gax = VGroup(Line(G.p(0, 0), G.p(1.03, 0), color=DIM, stroke_width=2),
                     Line(G.p(0, 0), G.p(0, 1.2), color=DIM, stroke_width=2),
                     T("training steps", size=24, color=MUTED).next_to(G.p(0.5, 0), DOWN, buff=0.2),
                     T("loss", size=24, color=MUTED).next_to(G.p(0, 1.2), UP, buff=0.12),
                     T("0", size=22, color=MUTED).next_to(G.p(0, 0), LEFT, buff=0.12))
        rng = np.random.default_rng(3)
        gs = np.linspace(0, 1, 160)
        lc = Cf + 0.72 * np.exp(-6 * gs) + 0.025 * rng.standard_normal(160) * np.exp(-1.5 * gs)
        lcurve = G.curve(gs, lc, color=FLOW, sw=3)
        floor = DashedLine(G.p(0, Cf), G.p(1.03, Cf), color=ACC, stroke_width=2.5)
        flab = T("loss floor C", size=26, color=ACC).next_to(G.p(1.03, Cf), DOWN, buff=0.15, aligned_edge=RIGHT)
        f1 = VGroup(T("C: how much the segment", size=24), T("velocities disagree", size=24),
                    T("at each place", size=24)).arrange(DOWN, buff=0.08).move_to([RX, 0.9, 0])
        f2 = VGroup(T("C > 0 once segments cross:", size=24, color=ACC),
                    T("the position does not tell", size=24, color=ACC),
                    T("the segment's velocity", size=24, color=ACC)).arrange(DOWN, buff=0.08).move_to([RX, -0.55, 0])
        f3 = T("normal: it cannot go lower", size=26).move_to([RX, -1.9, 0])
        self.say("tr_floor")
        self.play(FadeOut(VGroup(p1, pb1, pb1l, pb2, pb2l, loss)), py.animate.scale(0.75).move_to([0, 2.25, 0]),
                  run_time=0.6)
        self.play(FadeIn(f1), run_time=0.6)
        self.at_text("It is above 0")
        self.play(FadeIn(f2), run_time=0.6)
        self.at_text("So a training")
        self.play(FadeIn(gax), Create(lcurve), run_time=1.6)
        self.play(FadeIn(f3), run_time=0.5)
        self.at_text("Call C")
        self.play(Create(floor), FadeIn(flab), run_time=0.7)
        self.sync()

        # sampling: Euler steps, on the two-point example
        P = Plane(-3, 3, 0, 1, -5.6, 1.6, -2.3, 1.5)
        base, bell, atoms = atoms_frame(P)
        za = load_npz("two_atoms.npz")
        ghost = VGroup(*[P.curve(za["x"][:, i], za["t"], color=FLOW, sw=2).set_stroke(opacity=0.3)
                         for i in range(za["x"].shape[1])])
        x_s = 0.9
        ts, xk = euler_path(x_s, 10)
        nd = Dot(P.p(x_s, 0), radius=0.09, color=SRC)
        poly10 = VMobject(color=FLOW, stroke_width=4).set_points_as_corners(P.ps(xk, ts))
        vdots = VGroup(*[Dot(P.p(x, t), radius=0.05, color=FLOW) for x, t in zip(xk[1:], ts[1:])])
        j = 3
        one = Line(P.p(xk[j], ts[j]), P.p(xk[j + 1], ts[j + 1]), color=ACC, stroke_width=7)
        eu = M(r"x \;\leftarrow\; x + h\, v_t(x)", size=40).move_to([RX, 1.2, 0])
        euh = T("h = step size", size=26, color=MUTED).next_to(eu, DOWN, buff=0.25)
        self.say("tr_sample")
        self.play(FadeOut(VGroup(py, gax, lcurve, floor, flab, f1, f2, f3)), run_time=0.6)
        self.play(FadeIn(base), FadeIn(bell), FadeIn(atoms), FadeIn(ghost), run_time=0.7)
        self.play(FadeIn(nd, scale=1.5), run_time=0.4)
        self.at_text("then follow")
        self.play(Create(poly10), LaggedStart(*[FadeIn(d) for d in vdots], lag_ratio=0.1), run_time=1.5)
        self.at_text("Each Euler")
        self.play(Create(one), FadeIn(eu), run_time=0.7)
        self.at_text("by the step size")
        self.play(FadeIn(euh), run_time=0.5)
        self.sync()

        # the trap: one single step lands on the data mean
        starts = VGroup(*[Dot(P.p(x, 0), radius=0.09, color=SRC) for x in EULER_STARTS])

        def polys(K, color):
            g = VGroup()
            for x0 in EULER_STARTS:
                t_, x_ = euler_path(x0, K)
                g.add(VMobject(color=color, stroke_width=3.5).set_points_as_corners(P.ps(x_, t_)))
                g.add(*[Dot(P.p(x, t), radius=0.05, color=color) for x, t in zip(x_[1:], t_[1:])])
            return g
        p1s = polys(1, BAD)
        mean = Dot(P.p(0, 1), radius=0.12, color=ACC)
        o1 = M(r"v_0(x) = \text{data mean} - x", size=32).move_to([RX, 0.25, 0])
        o2 = M(r"x + 1\cdot v_0(x) = \text{data mean}", size=32, color=BAD).move_to([RX, -0.5, 0])
        avg_img = pixel_mob(np.mean(digit_images(), axis=0), height=1.1).move_to([RX - 1.0, -1.85, 0])
        avg_l = VGroup(T("a blurry", size=24), T("average image", size=24)).arrange(DOWN, buff=0.06)
        avg_l.next_to(avg_img, RIGHT, buff=0.3)
        self.say("tr_onestep")
        self.play(FadeOut(VGroup(nd, poly10, vdots, one, euh)), eu.animate.move_to([RX, 2.3, 0]), run_time=0.6)
        self.play(FadeIn(starts), run_time=0.5)
        self.at_text("At time 0")
        self.play(FadeIn(o1), run_time=0.6)
        self.at_text("So one full")
        self.play(Create(p1s), FadeIn(o2), run_time=1.0)
        self.play(FadeIn(mean, scale=1.5), run_time=0.4)
        self.at_text("a single")
        self.play(FadeIn(avg_img), FadeIn(avg_l), run_time=0.6)
        self.sync()

        # 1, 2, 4, 10 steps
        Ks = (1, 2, 4, 10)
        cols = {1: BAD, 2: ACC, 4: TGT, 10: FLOW}
        TX, cw = 4.3, 1.3
        ttl = T("landing points after K steps", size=24, color=MUTED).move_to([TX, 1.35, 0])
        hdr = VGroup(*[M(r"K = %d" % K, size=28, color=cols[K]) for K in Ks])
        for i, h in enumerate(hdr):
            h.move_to([TX + (i - 1.5) * cw, 0.85, 0])
        num3 = lambda v: f"{v:.3f}".rstrip("0").rstrip(".").replace("-", "−").replace("−0", "−0") if abs(v) > 1e-9 else "0"
        cells = VGroup(*[VGroup(*[T(num3(v), size=24, color=cols[K]).move_to([TX + (i - 1.5) * cw, 0.35 - 0.42 * r, 0])
                                  for r, v in enumerate(D[f"ta_euler_{K}"])]) for i, K in enumerate(Ks)])
        groups = {1: p1s, 2: polys(2, cols[2]), 4: polys(4, cols[4]), 10: polys(10, cols[10])}
        self.say("tr_euler")
        self.play(FadeOut(Group(o1, o2, avg_img, avg_l, eu)), run_time=0.5)
        self.play(FadeIn(ttl), FadeIn(hdr[0]), FadeIn(cells[0]), run_time=0.6)
        for i, (K, cue) in enumerate(zip(Ks[1:], ["Two steps", "Four steps", "and ten steps"])):
            self.at_text(cue)
            self.play(*[m.animate.set_opacity(0.2) if isinstance(m, Dot) else m.animate.set_stroke(opacity=0.2)
                        for m in groups[Ks[i]]], mean.animate.set_opacity(0.3), run_time=0.3)
            self.play(Create(groups[K]), FadeIn(hdr[i + 1]), FadeIn(cells[i + 1]), run_time=0.9)
        self.at_text("Curved trajectories")
        self.play(ghost.animate.set_stroke(opacity=0.8), run_time=0.6)
        self.sync()

        # the toy in the plane
        zt = load_npz("toy2d.npz")
        fl, tgf = zt["flow"], zt["t"]
        C0, SC = np.array([0, -0.6, 0]), 0.82
        kk = ValueTracker(0.0)
        cloud = always_redraw(lambda: toy_cloud(kk.get_value(), center=C0, scale=SC))

        def trails():
            i = int(np.searchsorted(tgf, kk.get_value() / 40.0 + 1e-9))
            g = VGroup()
            for j in range(fl.shape[1]):
                pts = C0 + SC * np.c_[fl[:max(i, 2), j], np.zeros(max(i, 2))]
                g.add(VMobject(color=FLOW, stroke_width=2.5).set_points_as_corners(pts))
            return g
        tr = always_redraw(trails)
        ln = T("the noise cloud ...", size=30, color=SRC).move_to([-4.0, 2.3, 0])
        ld = T("... flows onto the three clusters", size=30, color=TGT).move_to([3.0, 2.3, 0])
        self.say("tr_2d")
        self.play(FadeOut(Group(*[m for m in self.mobjects if m is not head])), run_time=0.6)
        self.add(cloud)
        self.play(FadeIn(ln), run_time=0.5)
        self.add(tr)
        self.play(kk.animate.set_value(40), run_time=max(min(self.remaining() - 0.8, 4.5), 2.5), rate_func=smooth)
        cloud.clear_updaters(); tr.clear_updaters()
        self.play(FadeIn(ld), tr.animate.set_stroke(opacity=0.35), run_time=0.6)
        self.end()
