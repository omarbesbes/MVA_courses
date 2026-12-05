"""Part 2b of the Lecture 4 film, scenes S21 to S27: gradient ascent on the semi-discrete dual and quantization
(end of chapter 6), the W1 distance (chapter 7), generative models and Wasserstein GANs (chapter 8), and the
summary of the lecture. Every number on screen comes from data/l4.json, data/cells.npz or data/critic.npz
(data/compute.py), or is an exact fraction stated in the narration (1/3, 1/12, 5/18, ...)."""

import os

from l4lib import *

CELLS = load_npz("cells.npz")      # Laguerre cells on the square: Y, b, masses, E, v, lab0 ... lab40
CRIT = load_npz("critic.npz")      # toy WGAN: data, gens, crit, W1
LY = np.array(D["lc_Y"])           # the five depots
LB = np.array(D["lc_b"])           # their shares
KEEP = [int(k) for k in D["lc_keep"]]
GRID = (3 * np.arange(300) + 0.5) / 900          # pixel centres of the label images of cells.npz


def rgb_of(c):
    h = ManimColor(c).to_hex()
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], dtype=float)


# one light tint of the target colour per depot (cells); walls drawn in MUTED
TINTS = [interpolate_color(ManimColor(BG), ManimColor(TGT), a) for a in (0.20, 0.40, 0.58, 0.30, 0.48)]
TINT_RGB = np.array([rgb_of(c) for c in TINTS])


def f2(x, nd=2):
    """A number with a fixed number of decimals (0.40 stays 0.40)."""
    return f"{float(x):.{nd}f}"


# ---------------------------------------------------------------- the scene class of this file
class R2(RScene):
    """RScene plus:
    cue(phrase)  wait until the voice reaches a phrase of the current beat (estimated from the text);
    at(frac)     wait until a fraction of the current clip has passed;
    a fallback clip length (words / 2.5) for beats whose voice is not recorded yet;
    L4_SNAP_DIR  (environment variable) saves a still frame at the end of every beat, to check layouts."""

    def dur(self, key):
        clip = VOICE.get(key)
        if clip:
            return clip["duration"]
        return max(2.0, len(NARRATION.get(key, "x").split()) / 2.5)

    def say(self, key):
        super().say(key)
        self._key, self._t0 = key, self.renderer.time
        self._len = max(self.voice_end - self._t0, 0.1)

    def sync(self, gap=None):
        super().sync(gap)
        if getattr(self, "_key", None) is not None and getattr(self, "_snapped", None) != self._key:
            self._snapped = self._key
            self.snap()

    def at(self, frac, lead=0.0):
        self.hold(self._t0 + self._len * frac - lead - self.renderer.time)

    def cue(self, phrase, lead=0.25):
        txt = NARRATION.get(self._key, "")
        i = txt.find(phrase)
        if i < 0:
            print(f"[cue] {type(self).__name__} {self._key}: '{phrase}' not in the narration", flush=True)
            return
        self.at(i / max(len(txt), 1), lead)

    def tcue(self, phrase):
        """The (estimated) time at which the voice reaches a phrase of the current beat."""
        txt = NARRATION.get(self._key, "")
        i = txt.find(phrase)
        if i < 0:
            print(f"[cue] {type(self).__name__} {self._key}: '{phrase}' not in the narration", flush=True)
            return self.renderer.time
        return self._t0 + self._len * i / max(len(txt), 1)

    def snap(self):
        out = os.environ.get("L4_SNAP_DIR")
        if not out or getattr(self, "_key", None) is None:
            return
        self._nsnap = getattr(self, "_nsnap", 0) + 1
        self.renderer.update_frame(self, ignore_skipping=True)
        Path(out).mkdir(parents=True, exist_ok=True)
        self.renderer.camera.get_image().save(Path(out) / f"{type(self).__name__}_{self._nsnap:02d}_{self._key}.png")

    def end(self, linger=1.0):
        self.check_layout()
        self.hold(linger)
        self.sync(-0.3)
        self.clear_all()
        self.wait(0.3)

    def swap_header(self, head, number, title):
        new = self.section(number, title)
        self.play(FadeOut(head), FadeIn(new), run_time=0.6)
        return new


# ---------------------------------------------------------------- pictures
class Square2:
    """The unit square drawn with its lower left corner at `corner` and the given side; p(x, y) is a scene point."""

    def __init__(self, center, side):
        self.c = np.array([center[0], center[1], 0.0])
        self.side = side

    def p(self, x, y):
        return self.c + self.side * np.array([x - 0.5, y - 0.5, 0.0])

    def frame(self, color=DIM, sw=2):
        return Square(self.side, color=color, stroke_width=sw).move_to(self.c)


def laguerre_labels(v, Y=LY):
    """Labels of the Laguerre cells for prices v on the pixel grid of cells.npz (row = y, column = x)."""
    gx, gy = np.meshgrid(GRID, GRID)
    P = np.stack([gx.ravel(), gy.ravel()], 1)
    cost = ((P[:, None, :] - Y[None]) ** 2).sum(-1) - np.asarray(v)[None]
    return cost.argmin(1).reshape(len(GRID), len(GRID))


def cell_image(lab, side, walls=True):
    """Laguerre cells as one raster image: one tint per depot, walls in MUTED."""
    lab = np.flipud(np.asarray(lab))
    rgb = TINT_RGB[lab].copy()
    if walls:
        e = np.zeros(lab.shape, bool)
        dv = lab[:-1, :] != lab[1:, :]
        dh = lab[:, :-1] != lab[:, 1:]
        e[:-1, :] |= dv
        e[1:, :] |= dv
        e[:, :-1] |= dh
        e[:, 1:] |= dh
        rgb[e] = rgb_of(MUTED)
    img = ImageMobject(rgb.astype(np.uint8))
    img.height = side
    return img


def mask_image(mask, side, color=ACC, alpha=0.5):
    """A transparent image, coloured where mask is true (mask indexed like the label images)."""
    m = np.flipud(np.asarray(mask, bool))
    img = np.zeros(m.shape + (4,))
    img[..., :3] = rgb_of(color)
    img[..., 3] = 255 * alpha * m
    mob = ImageMobject(img.astype(np.uint8))
    mob.height = side
    return mob


def depot_dots(sq, Y=LY, r=0.1):
    return VGroup(*[Circle(radius=r, color=INK, stroke_width=2, fill_color=TGT, fill_opacity=1).move_to(sq.p(*y))
                    for y in Y])


def outlined(t):
    t.set_stroke(BG, width=5, background=True)
    return t


def cell_masses(lab):
    return np.bincount(np.asarray(lab).ravel(), minlength=5) / np.asarray(lab).size


class MassBars:
    """Vertical bars: attracted mass of each cell (orange fill) inside its wanted share (a blue outline)."""

    def __init__(self, x0=1.25, dx=1.15, y0=0.0, scale=6.0, width=0.52):
        self.x0, self.dx, self.y0, self.scale, self.w = x0, dx, y0, scale, width

    def x(self, j):
        return self.x0 + j * self.dx

    def bars(self, m):
        return VGroup(*[Rectangle(width=self.w - 0.08, height=max(self.scale * mj, 0.01), stroke_width=0,
                                  fill_color=SRC, fill_opacity=0.85).move_to([self.x(j), self.y0, 0], aligned_edge=DOWN)
                        for j, mj in enumerate(m)])

    def wanted(self, b=LB):
        return VGroup(*[Rectangle(width=self.w, height=self.scale * bj, color=TGT, stroke_width=4, fill_opacity=0)
                        .move_to([self.x(j), self.y0, 0], aligned_edge=DOWN) for j, bj in enumerate(b)]).set_z_index(2)

    def nums(self, m, b=LB):
        out = VGroup()
        for j, mj in enumerate(m):
            top = self.y0 + self.scale * max(mj, b[j])
            out.add(T(f2(mj), size=22, color=SRC).move_to([self.x(j), top + 0.25, 0]))
        return out

    def base(self):
        g = VGroup(Line([self.x(0) - 0.55, self.y0, 0], [self.x(4) + 0.55, self.y0, 0], color=DIM, stroke_width=2))
        for j in range(5):
            g.add(T(str(j + 1), size=22, color=TGT, weight=BOLD).move_to([self.x(j), self.y0 - 0.28, 0]))
        return g


def tangent_bowl(P, pts=(-1.0, -0.5, 0.0, 0.5, 1.0), half=0.55):
    """An upside-down bowl drawn as the minimum of straight lines (tangents of -x^2): (lines, envelope)."""
    lines = VGroup(*[Line(P.p(a - half, a * a - 2 * a * (a - half)), P.p(a + half, a * a - 2 * a * (a + half)),
                          color=MUTED, stroke_width=2, stroke_opacity=0.6) for a in pts])
    xs = np.linspace(P.x0, P.x1, 121)
    env = np.min([a * a - 2 * a * xs for a in pts], axis=0)
    curve = VMobject(color=ACC, stroke_width=5).set_points_as_corners(P.ps(xs, env))
    return lines, curve, (lambda x: float(np.min([a * a - 2 * a * x for a in pts])))


# ================================================================== S21
class S21_Gradient(R2):
    def construct(self):
        head = self.section("6.2", "Climbing E: the gradient")
        f1 = MathTex(r"\frac{\partial E}{\partial v_j}", "=", "b_j", "-", r"\alpha\big(L_j(v)\big)", font_size=50)
        f1[2].set_color(TGT)
        f1[4].set_color(SRC)
        f1.move_to([0, 1.4, 0])
        br1 = Brace(f1[2], DOWN, color=TGT, buff=0.15)
        br2 = Brace(f1[4], DOWN, color=SRC, buff=0.15)
        l1 = T("wanted share", size=26, color=TGT).next_to(br1, DOWN, buff=0.12).align_to(br1, RIGHT)
        l2 = T("attracted mass", size=26, color=SRC).next_to(br2, DOWN, buff=0.12).align_to(br2, LEFT)
        lj = T("L_j(v): the Laguerre cell of depot j", size=24, color=MUTED).move_to([0, -1.5, 0])
        prop = tag("course book, Proposition 6.9", ACC, size=24).move_to([0, -2.4, 0])
        self.say("gr_formula")
        self.play(FadeIn(head), run_time=0.6)
        self.play(Write(f1), run_time=1.4)
        self.cue("the share the depot")
        self.play(GrowFromCenter(br1), FadeIn(l1), run_time=0.6)
        self.cue("minus the share it")
        self.play(GrowFromCenter(br2), FadeIn(l2), FadeIn(lj), run_time=0.6)
        self.cue("The course book")
        self.play(FadeIn(prop, shift=0.1 * UP), run_time=0.5)
        self.sync()

        # why: raise v_j by h
        sq = Square2([-3.5, -0.6], 4.6)
        lab0 = CELLS["lab0"]
        img0 = cell_image(lab0, sq.side).move_to(sq.c)
        dots = depot_dots(sq)
        jl = outlined(T("depot j", size=22, color=INK)).next_to(dots[2], UP, buff=0.12)
        hl = mask_image(lab0 == 2, sq.side, ACC, 0.32).move_to(sq.c)
        h = 0.03
        lab_h = laguerre_labels([0, 0, h, 0, 0])
        strip = mask_image(lab_h != lab0, sq.side, ACC, 0.95).move_to(sq.c)
        mh = outlined(T("min − h", size=22, color=ACC)).move_to(sq.p(0.5, 0.42))
        ljl = outlined(M("L_j", size=34, color=ACC)).move_to(sq.p(0.67, 0.5))
        lines = [T("raise v_j by a small amount h:", size=26, color=ACC),
                 T("in L_j, the minimum drops by h", size=26),
                 T("near the walls: a strip of width ≈ h", size=26),
                 T("change there ≤ h: order h², negligible", size=26, color=MUTED),
                 T("the integral drops by h · α(L_j)", size=26, color=SRC),
                 T("Σ v_k b_k rises by h · b_j", size=26, color=TGT),
                 T("E changes by h (b_j − α(L_j)) + order h²", size=26, color=ACC)]
        why = VGroup(*lines).arrange(DOWN, buff=0.3, aligned_edge=LEFT).move_to([3.45, -0.75, 0])
        self.say("gr_why")
        self.play(FadeOut(VGroup(br1, br2, l1, l2, lj, prop)), f1.animate.scale(0.7).move_to([3.4, 2.55, 0]),
                  run_time=0.7)
        self.play(FadeIn(sq.frame()), FadeIn(img0), FadeIn(dots), FadeIn(jl), run_time=0.8)
        self.play(FadeIn(why[0]), run_time=0.5)
        self.cue("In the cell of depot j")
        self.play(FadeIn(hl), FadeIn(why[1]), FadeIn(mh), FadeIn(ljl), run_time=0.6)
        self.cue("except for points near")
        self.play(FadeIn(strip), FadeIn(why[2]), run_time=0.6)
        self.cue("where the change is at most")
        self.play(FadeIn(why[3]), run_time=0.5)
        self.cue("So the integral drops")
        self.play(FadeIn(why[4]), run_time=0.5)
        self.cue("while the sum")
        self.play(FadeIn(why[5]), run_time=0.5)
        self.hold(max(self.remaining() - 1.5, 0.3))
        self.play(FadeIn(why[6]), run_time=0.5)
        self.sync()
        pic = Group(*[m for m in self.mobjects if m not in (head, f1)])

        # concave
        Pb = Plane(-1.25, 1.25, -1.7, 0.45, -6.0, -1.2, -2.4, 1.2)
        tl, env, envf = tangent_bowl(Pb)
        el = T("E", size=28, color=ACC).next_to(Pb.p(-1.25, envf(-1.25)), LEFT, buff=0.3)
        ball = Dot(Pb.p(-0.95, envf(-0.95)), radius=0.11, color=TGT)
        cc = [T("E is concave: an upside-down bowl", size=26, color=ACC),
              T("built from minima of straight lines", size=26),
              T("climb along the gradient, small steps", size=26),
              T("top not unique: adding t to every v_j", size=26, color=MUTED),
              T("changes nothing", size=26, color=MUTED)]
        conc = VGroup(*cc).arrange(DOWN, buff=0.28, aligned_edge=LEFT).move_to([3.3, -0.3, 0])
        conc[4].shift(0.4 * RIGHT)
        self.say("gr_concave")
        self.play(FadeOut(pic), FadeOut(f1), run_time=0.6)
        self.play(Create(tl), run_time=0.8)
        self.play(Create(env), FadeIn(el), FadeIn(conc[0]), run_time=0.8)
        self.cue("because it is built")
        self.play(FadeIn(conc[1]), Indicate(tl, color=ACC, scale_factor=1.0), run_time=0.7)
        self.cue("So climbing")
        self.play(FadeIn(conc[2]), FadeIn(ball), run_time=0.5)
        self.play(MoveAlongPath(ball, VMobject().set_points_as_corners(
            Pb.ps(np.linspace(-0.95, -0.3, 20), [envf(x) for x in np.linspace(-0.95, -0.3, 20)]))), run_time=1.0)
        self.cue("The top is not unique")
        self.play(FadeIn(conc[3]), FadeIn(conc[4]), run_time=0.6)
        self.sync()

        top = Dot(Pb.p(0, 0), radius=0.11, color=TGT)
        g0 = T("∇E = 0", size=26, color=ACC).next_to(Pb.p(0, 0), UP, buff=0.25)
        oo = [T("at the top, the gradient is zero:", size=26),
              M(r"\alpha\big(L_j(v)\big) = b_j\ \ \text{for every } j", size=36),
              T("send each point of L_j to y_j:", size=26),
              T("α is moved onto β", size=26),
              T("every point travels along a contact:", size=26, color=PLAN),
              T("its own depot reaches the minimum", size=26, color=PLAN)]
        opt = VGroup(*oo).arrange(DOWN, buff=0.26, aligned_edge=LEFT).move_to([3.3, 0.1, 0])
        for k in (3, 5):
            opt[k].shift(0.4 * RIGHT)
        cst = tag("complementary slackness: the map is optimal", ACC, size=22).move_to([3.4, -2.55, 0])
        self.say("gr_optimum")
        self.play(FadeOut(conc), run_time=0.4)
        self.play(MoveAlongPath(ball, VMobject().set_points_as_corners(
            Pb.ps(np.linspace(-0.3, 0, 10), [envf(x) for x in np.linspace(-0.3, 0, 10)]))), run_time=0.6)
        self.play(FadeIn(g0), FadeIn(opt[0]), run_time=0.5)
        self.play(FadeIn(opt[1]), run_time=0.6)
        self.cue("Then sending")
        self.play(FadeIn(opt[2]), FadeIn(opt[3]), run_time=0.6)
        self.cue("And every point")
        self.play(FadeIn(opt[4]), FadeIn(opt[5]), run_time=0.6)
        self.cue("By complementary")
        self.play(FadeIn(cst, shift=0.1 * UP), run_time=0.5)
        self.sync()

        # the running example: one step
        P = Plane(0, 1, 0, 1, -5.3, -1.3, -0.2, 1.1)
        y0, H = -0.2, 1.3
        wt = ValueTracker(0.5)
        axis = VGroup(Line(P.p(-0.08, y0), P.p(1.08, y0), color=DIM, stroke_width=2))
        for tk, lb in ((0, "0"), (1 / 3, "1/3"), (0.5, "1/2"), (1, "1")):
            axis.add(Line(P.p(tk, y0) + 0.07 * UP, P.p(tk, y0) + 0.07 * DOWN, color=DIM, stroke_width=2))
            axis.add(T(lb, size=22, color=MUTED).next_to(P.p(tk, y0), DOWN, buff=0.2))
        block = Rectangle(width=P.sx(1), height=H, color=SRC, stroke_width=3).move_to(P.p(0, y0), aligned_edge=DL)
        alab = T("α: uniform on [0, 1]", size=24, color=SRC).next_to(block, UP, buff=0.55)

        def parts():
            w = wt.get_value()
            r0 = Rectangle(width=P.sx(w), height=H, stroke_width=0, fill_color=TINTS[0], fill_opacity=1)
            r1 = Rectangle(width=P.sx(1 - w), height=H, stroke_width=0, fill_color=TINTS[4], fill_opacity=1)
            r0.move_to(P.p(0, y0), aligned_edge=DL)
            r1.move_to(P.p(w, y0), aligned_edge=DL)
            wall = DashedLine(P.p(w, y0) + 0.15 * DOWN, P.p(w, y0) + (H + 0.2) * UP, color=ACC, stroke_width=4)
            return VGroup(r0, r1, wall)
        cells1 = always_redraw(parts)
        dep = VGroup(*[Circle(radius=0.13, color=INK, stroke_width=2, fill_color=TGT, fill_opacity=1)
                       .move_to(P.p(x, y0)) for x in (0, 1)])
        wants = VGroup(T("wants 1/3", size=24, color=TGT).next_to(P.p(0, y0), DOWN, buff=0.75),
                       T("wants 2/3", size=24, color=TGT).next_to(P.p(1, y0), DOWN, buff=0.75))
        m_bad = VGroup(T("mass 1/2", size=24, color=BAD).move_to(P.p(0.25, y0) + H / 2 * UP),
                       T("mass 1/2", size=24, color=BAD).move_to(P.p(0.75, y0) + H / 2 * UP))
        m_ok = VGroup(VGroup(T("mass", size=22, color=PLAN), T("1/3", size=22, color=PLAN)).arrange(DOWN, buff=0.08)
                      .move_to(P.p(1 / 6, y0) + H / 2 * UP),
                      T("mass 2/3", size=24, color=PLAN).move_to(P.p(2 / 3, y0) + H / 2 * UP))
        r0 = T("start: prices v = (0, 0), wall at 1/2", size=24, color=MUTED).move_to([3.5, 3.05, 0])
        r1 = M(r"x^* = \tfrac12\,(1 + v_1 - v_2)", size=36).move_to([3.5, 2.4, 0])
        r2 = M(r"\nabla E = \big(\tfrac13 - \tfrac12,\ \tfrac23 - \tfrac12\big)", size=36)
        r3 = M(r"= \big(-\tfrac16,\ +\tfrac16\big)", size=36, color=ACC)
        r4 = M(r"v = (0, 0) + 1\cdot\big(-\tfrac16,\ \tfrac16\big)", size=36)
        r5 = M(r"x^* = \tfrac12\,\big(1 - \tfrac16 - \tfrac16\big) = \tfrac13", size=36, color=ACC)
        r2.move_to([3.5, 1.25, 0])
        r3.next_to(r2, DOWN, buff=0.3).align_to(r2, LEFT).shift(0.9 * RIGHT)
        steplab = T("one step of size 1:", size=24, color=MUTED).next_to(r3, DOWN, buff=0.5).align_to(r2, LEFT)
        r4.next_to(steplab, DOWN, buff=0.2).align_to(r2, LEFT)
        r5.next_to(r4, DOWN, buff=0.45).align_to(r2, LEFT)
        r6 = VGroup(T("= the prices g of chapter 3,", size=24, color=PLAN),
                    T("g = (0, 1/3), lowered by 1/6", size=24, color=PLAN)).arrange(DOWN, buff=0.12, aligned_edge=LEFT)
        r6.next_to(r5, DOWN, buff=0.4).align_to(r2, LEFT)
        rr = VGroup(r2, r3, r4, r5, r6)
        self.say("gr_running")
        self.play(FadeOut(VGroup(tl, env, el, ball, g0, opt, cst)), run_time=0.5)
        self.play(FadeIn(block), FadeIn(cells1), FadeIn(axis), FadeIn(dep), FadeIn(alab), FadeIn(wants),
                  run_time=0.8)
        self.bring_to_front(block, dep)
        self.cue("start from prices")
        self.play(FadeIn(r0), FadeIn(r1), FadeIn(m_bad), run_time=0.6)
        self.cue("The gradient is")
        self.play(FadeIn(r2), run_time=0.6)
        self.cue("minus 1 sixth")
        self.play(FadeIn(r3), run_time=0.5)
        self.cue("Take one step")
        self.play(FadeIn(r4), FadeIn(steplab), run_time=0.6)
        self.cue("The wall moves")
        self.play(FadeOut(m_bad), wt.animate.set_value(1 / 3), run_time=1.2)
        self.play(FadeIn(r5), FadeIn(m_ok), run_time=0.5)
        self.cue("These are the prices")
        self.play(FadeIn(r6), run_time=0.6)
        self.sync()

        # E along v = (-d/2, d/2)
        ds, Es = np.array(D["re_E_d"]), np.array(D["re_E_curve"])
        Q = Plane(-0.6, 1.2, -0.12, 0.14, 0.9, 6.3, -2.9, 1.5)
        qax = plot_axes(Q, xticks=(0, 1), yticks=(), xlabel="d", ylabel="E")
        q13 = VGroup(Line(Q.p(1 / 3, -0.12) + 0.06 * UP, Q.p(1 / 3, -0.12) + 0.06 * DOWN, color=DIM, stroke_width=2),
                     T("1/3", size=22, color=MUTED).next_to(Q.p(1 / 3, -0.12), DOWN, buff=0.12))
        ecurve = Q.curve(ds, Es, color=ACC, sw=4)
        vd = T("prices v = (−d/2, d/2)", size=22, color=MUTED).move_to([3.6, 2.4, 0])
        e0 = Dot(Q.p(0, D["re_E0"]), radius=0.09, color=INK)
        e0l = T("E = 1/12", size=24).next_to(e0, DOWN + RIGHT, buff=0.08)
        e1 = Dot(Q.p(1 / 3, D["re_Ev1"]), radius=0.1, color=ACC)
        e1l = T("E = 1/9 = optimal cost", size=24, color=ACC).next_to(e1, UP, buff=0.2)
        jump = Arrow(e0.get_center(), e1.get_center(), buff=0.12, color=PLAN, stroke_width=4, tip_length=0.18)
        note = VGroup(T("one step suffices here only because", size=24, color=MUTED),
                      T("it moves the wall by exactly 1/6", size=24, color=MUTED),
                      T("in general: many steps", size=26, color=INK)).arrange(DOWN, buff=0.14)
        note.move_to([-3.3, -2.75, 0])
        self.say("gr_running2")
        self.play(FadeOut(VGroup(r0, r1, rr, steplab)), run_time=0.5)
        self.play(FadeIn(qax), FadeIn(q13), FadeIn(vd), Create(ecurve), run_time=1.2)
        self.cue("E has risen")
        self.play(FadeIn(e0), FadeIn(e0l), run_time=0.5)
        self.play(GrowArrow(jump), run_time=0.6)
        self.play(FadeIn(e1), FadeIn(e1l), run_time=0.5)
        self.cue("A single step")
        self.play(FadeOut(wants), FadeIn(note[0]), FadeIn(note[1]), run_time=0.6)
        self.cue("In general")
        self.play(FadeIn(note[2]), run_time=0.5)
        self.sync()

        # five depots in the square
        sq = Square2([-3.65, -0.5], 5.0)
        fr = sq.frame()
        mass = Square(sq.side, stroke_width=0, fill_color=SRC, fill_opacity=0.22).move_to(sq.c)
        dots = depot_dots(sq, r=0.11)
        offs = [DOWN, DOWN, DOWN, UP, UP]
        shares = VGroup(*[outlined(T(num(LB[j]), size=24, color=TGT, weight=BOLD)).next_to(dots[j], offs[j], buff=0.14)
                          for j in range(5)])
        nums_ = VGroup(*[outlined(T(str(j + 1), size=20, color=INK)).next_to(dots[j], LEFT, buff=0.12) for j in range(5)])
        ul = T("uniform mass on the unit square", size=24, color=SRC).next_to(fr, UP, buff=0.15)
        self.say("gr_2d")
        head = self.swap_header(head, "6.3", "Gradient ascent in the plane")
        self.play(FadeOut(Group(*[m for m in self.mobjects if m is not head])), run_time=0.6)
        self.play(FadeIn(fr), FadeIn(mass), FadeIn(ul), run_time=0.7)
        self.cue("five depots")
        self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in dots], lag_ratio=0.15), FadeIn(nums_), run_time=0.9)
        self.cue("The four depots")
        self.play(LaggedStart(*[FadeIn(shares[j]) for j in (0, 1, 3, 4)], lag_ratio=0.3), run_time=2.0)
        self.cue("The depot in the centre")
        self.play(FadeIn(shares[2], scale=1.2), run_time=0.6)
        self.sync()

        # equal prices: Voronoi cells, bars of the masses
        MB = MassBars(x0=1.25, dx=1.15, y0=0.0, scale=5.5)
        masses = CELLS["masses"]
        E = CELLS["E"]
        img = cell_image(CELLS["lab0"], sq.side).move_to(sq.c)
        base = MB.base()
        bars = MB.bars(masses[0])
        wanted = MB.wanted()
        bnum = MB.nums(masses[0])
        leg = VGroup(T("orange: attracted mass", size=22, color=SRC), T("blue: wanted share", size=22, color=TGT))
        leg.arrange(RIGHT, buff=0.4).move_to([3.55, -0.72, 0])
        hlc = SurroundingRectangle(VGroup(bars[2], wanted[2], bnum[2]), color=BAD, buff=0.1)
        cnt = T("step 0", size=26, color=ACC).move_to([-3.65, 2.35, 0])
        self.say("gr_2d_start")
        self.play(FadeOut(ul), FadeOut(shares), run_time=0.4)
        self.add_foreground_mobjects(dots, nums_)
        self.play(FadeIn(img), FadeIn(cnt), run_time=0.8)
        self.play(FadeIn(base), FadeIn(wanted), FadeIn(leg), run_time=0.6)
        self.cue("The central cell")
        self.play(GrowFromEdge(bars, DOWN), FadeIn(bnum), run_time=0.8)
        self.play(Create(hlc), run_time=0.5)
        self.sync()

        # the ascent
        Q = Plane(0, 80, 0.034, 0.052, 1.5, 5.9, -2.85, -1.55)
        qax = plot_axes(Q, xticks=(0, 40, 80), yticks=(), xlabel="step", ylabel="E")
        kt = ValueTracker(0)
        steps_all = np.arange(81)

        def ecur():
            k = max(int(round(kt.get_value())), 1)
            return VMobject(color=ACC, stroke_width=4).set_points_as_corners(Q.ps(steps_all[:k + 1], E[:k + 1]))
        ecv = always_redraw(ecur)
        rule = VGroup(T("each step: v ← v + 0.3 × mismatch", size=24),
                      T("mismatch = share − attracted mass", size=22, color=MUTED)).arrange(DOWN, buff=0.14)
        rule.move_to([3.55, 2.85, 0])
        self.say("gr_2d_run")
        self.play(FadeOut(hlc), FadeIn(rule), run_time=0.6)
        seq = KEEP[1:]
        stepdur = max((self.remaining() - 0.8) / len(seq), 0.6)
        cur = img
        for k in seq:
            t0 = self.renderer.time
            new = cell_image(CELLS[f"lab{k}"], sq.side).move_to(sq.c)
            ncnt = T(f"step {k}", size=26, color=ACC).move_to(cnt)
            self.play(FadeIn(new), Transform(bars, MB.bars(masses[k])), Transform(bnum, MB.nums(masses[k])),
                      Transform(cnt, ncnt), run_time=min(0.6, stepdur * 0.8))
            self.remove(cur)
            cur = new
            self.wait(max(stepdur - (self.renderer.time - t0), 0.02))
        self.sync()

        e0l = T(f"E = {num(E[0], 3)}", size=22, color=INK).next_to(Q.p(0, E[0]), RIGHT, buff=0.2).shift(0.12 * UP)
        e1l = T(f"E = {num(D['lc_E_end'], 4)}", size=22, color=ACC).next_to(Q.p(80, D["lc_E_end"]), UP, buff=0.12)
        e1l.align_to(Q.p(80, 0) + 0.3 * RIGHT, RIGHT)
        bill = VGroup(T(f"transport cost of the cells: {num(D['lc_primal_end'], 4)}", size=24, color=PLAN),
                      tag("the bill meets the cost", ACC, size=22))
        bill[0].move_to([3.6, 3.25, 0])
        bill[1].move_to([3.6, 2.72, 0])
        ok = T("all errors < 0.0001", size=22, color=PLAN).move_to([3.55, -0.72, 0])
        self.say("gr_2d_end")
        self.play(FadeOut(rule), Transform(bars, MB.bars(masses[80])), Transform(bnum, MB.nums(masses[80])),
                  Transform(cnt, T("step 80", size=26, color=ACC).move_to(cnt)), run_time=1.0)
        self.play(FadeOut(leg), FadeIn(ok), run_time=0.4)
        self.hold(0.8)
        self.cue("E has climbed")
        self.add(ecv)
        self.play(FadeIn(qax), kt.animate.set_value(80), run_time=1.2)
        self.play(FadeIn(e0l), FadeIn(e1l), run_time=0.6)
        self.cue("which is also")
        self.play(FadeIn(bill[0]), run_time=0.6)
        self.cue("the bill meets")
        self.play(FadeIn(bill[1]), run_time=0.5)
        self.sync()

        # stochastic ascent
        lab40 = CELLS["lab40"]
        flash = [mask_image(lab40 == j, sq.side, ACC, 0.45).move_to(sq.c) for j in range(5)]
        sgd = tag("stochastic gradient ascent", ACC, size=22).move_to([3.5, 2.6, 0])
        st0 = T("draw one random point x, find its cell j", size=24).move_to([3.5, 2.0, 0])
        bx_ = [1.55 + 0.95 * k for k in range(5)]
        yb_, sc_ = 0.55, 1.5
        ups = VGroup(*[Rectangle(width=0.3, height=sc_ * LB[k], stroke_width=0, fill_color=TGT, fill_opacity=0.85)
                       .move_to([bx_[k], yb_, 0], aligned_edge=DOWN) for k in range(5)])
        ubase = VGroup(Line([bx_[0] - 0.5, yb_, 0], [bx_[4] + 0.6, yb_, 0], color=DIM, stroke_width=2),
                       *[T(str(k + 1), size=22, color=TGT, weight=BOLD).move_to([bx_[k], yb_ - 0.25, 0]) for k in range(5)])
        upl = T("every price: + τ · b_j", size=22, color=TGT).move_to([3.5, 1.45, 0])

        def down_bar(j):
            return Rectangle(width=0.18, height=sc_, stroke_width=0, fill_color=SRC, fill_opacity=0.9).move_to(
                [bx_[j] + 0.25, yb_, 0], aligned_edge=UP)
        dnl = T("the chosen depot: − τ", size=22, color=SRC).move_to([3.5, -1.25, 0])
        upd = M(r"v \;\leftarrow\; v + \tau\,\big(b - e_j\big)", size=36).move_to([3.5, -1.9, 0])
        ejl = T("e_j: 1 at place j, 0 elsewhere", size=22, color=MUTED).move_to([3.5, -2.45, 0])
        shr = T("the steps τ shrink over time", size=24).move_to([3.5, -3.05, 0])
        sto = VGroup(st0, ups, ubase, upl, dnl, upd, ejl, shr)
        rng = np.random.default_rng(5)
        draws = rng.uniform(0.05, 0.95, size=(7, 2))
        cell_of = lambda xy: int(lab40[int(xy[1] * 300), int(xy[0] * 300)])
        self.say("gr_stoch")
        self.play(FadeOut(VGroup(base, bars, wanted, bnum, qax, ecv, e0l, e1l, bill, ok, cnt)), run_time=0.6)
        self.play(FadeIn(sgd), run_time=0.4)
        self.cue("Draw one random point")
        self.play(FadeIn(st0), run_time=0.5)
        for xy in draws[:3]:
            j = cell_of(xy)
            d = Dot(sq.p(*xy), radius=0.09, color=SRC)
            self.play(FadeIn(d, scale=2), FadeIn(flash[j]), run_time=0.35)
            self.play(FadeOut(d), FadeOut(flash[j]), run_time=0.35)
        j = cell_of(draws[2])
        dn = down_bar(j)
        self.cue("Raise every price")
        self.play(FadeIn(ubase), GrowFromEdge(ups, DOWN), FadeIn(upl), run_time=0.7)
        self.cue("and lower the price")
        self.play(GrowFromEdge(dn, UP), FadeIn(dnl), FadeIn(flash[j]), run_time=0.6)
        self.play(FadeIn(upd), FadeIn(ejl), FadeOut(flash[j]), run_time=0.6)
        for xy in draws[3:]:
            if self.remaining() < 2.4:
                break
            j = cell_of(xy)
            d = Dot(sq.p(*xy), radius=0.09, color=SRC)
            self.play(FadeIn(d, scale=2), FadeIn(flash[j]), Transform(dn, down_bar(j)), run_time=0.3)
            self.play(FadeOut(d), FadeOut(flash[j]), run_time=0.3)
        self.cue("The steps shrink")
        self.play(FadeIn(shr), run_time=0.5)
        self.sync()

        av = T("on average over the random point x:", size=24).move_to([3.5, 2.35, 0])
        unb = M(r"b - e_j\ \longrightarrow\ b - \big(\alpha(L_k)\big)_k = \nabla E", size=36).move_to([3.5, 1.65, 0])
        ub = tag("noisy, but unbiased", ACC, size=22).move_to([3.5, 0.95, 0])
        sto_ = np.array(D["lc_stoch"])
        rows = [("draws", "E"), ("1,000", f2(sto_[1][1], 4)), ("10,000", f2(sto_[2][1], 4)),
                ("optimum", f2(D["lc_E_end"], 4))]
        tab = VGroup()
        for i, (a_, b_) in enumerate(rows):
            col = MUTED if i == 0 else (ACC if i == 3 else INK)
            ra = T(a_, size=28, color=col).move_to([3.2, 0.1 - 0.6 * i, 0], aligned_edge=RIGHT)
            rb = T(b_, size=28, color=col).move_to([3.8, 0.1 - 0.6 * i, 0], aligned_edge=LEFT)
            tab.add(VGroup(ra, rb))
        hline = Line([1.4, -0.2, 0], [5.6, -0.2, 0], color=DIM, stroke_width=2)
        self.say("gr_stoch2")
        self.play(FadeOut(VGroup(sto, sgd, dn)), run_time=0.4)
        self.play(FadeIn(av), FadeIn(unb), run_time=0.8)
        self.cue("it is a noisy")
        self.play(FadeIn(ub), run_time=0.5)
        self.cue("In this example")
        self.play(FadeIn(tab[0]), Create(hline), run_time=0.5)
        self.cue("after 1,000")
        self.play(FadeIn(tab[1]), run_time=0.5)
        self.cue("and after 10,000")
        self.play(FadeIn(tab[2]), run_time=0.5)
        self.cue("against 0.0511")
        self.play(FadeIn(tab[3]), run_time=0.5)
        self.end()


# ================================================================== S22
def landscape(n=96):
    """A small synthetic picture (sky, sun, hills, lake) as an n x n x 3 float array, values 0..255."""
    yy, xx = np.mgrid[0:n, 0:n] / (n - 1.0)          # yy = 0 at the top
    rng = np.random.default_rng(2)
    sky_top, sky_low = np.array([40, 60, 140.0]), np.array([250, 150, 90.0])
    t = np.clip(yy / 0.6, 0, 1)[..., None]
    img = (1 - t) * sky_top + t * sky_low
    sun = (xx - 0.68) ** 2 + (yy - 0.42) ** 2 < 0.012
    img[sun] = [255, 225, 120]
    ridge = 0.58 + 0.06 * np.sin(7 * xx) + 0.03 * np.sin(17 * xx + 1)
    hill = yy > ridge
    shade = np.clip((yy - ridge) / 0.4, 0, 1)[..., None]
    img = np.where(hill[..., None], (1 - shade) * np.array([70, 140, 60.0]) + shade * np.array([20, 60, 30.0]), img)
    lake = (yy > 0.8) & ((xx - 0.35) ** 2 / 0.08 + (yy - 0.9) ** 2 / 0.006 < 1)
    img[lake] = [60, 110, 170]
    img = img + rng.normal(0, 8, img.shape)
    return np.clip(img, 0, 255)


def kmeans_colours(img, k=16, rounds=15, seed=0):
    """Lloyd's algorithm (k-means) on the pixel colours: (palette k x 3, labels n x n)."""
    X = img.reshape(-1, 3)
    rng = np.random.default_rng(seed)
    Yc = X[rng.choice(len(X), k, replace=False)]
    for _ in range(rounds):
        lab = ((X[:, None] - Yc[None]) ** 2).sum(-1).argmin(1)
        Yc = np.array([X[lab == j].mean(0) if (lab == j).any() else Yc[j] for j in range(k)])
    lab = ((X[:, None] - Yc[None]) ** 2).sum(-1).argmin(1)
    return Yc, lab.reshape(img.shape[:2])


def colour_plane(c):
    """Two coordinates of colour space for the picture of the colour cloud."""
    c = np.asarray(c, float) / 255.0
    return np.stack([c[..., 0] - c[..., 2], c[..., 1] - 0.5 * (c[..., 0] + c[..., 2])], -1)


def lloyd_rounds(Y0, n):
    Ys = [np.array(Y0, float)]
    gx, gy = np.meshgrid(GRID, GRID)
    for _ in range(n):
        lab = laguerre_labels(np.zeros(len(Ys[-1])), Ys[-1])
        Ys.append(np.array([[gx[lab == j].mean(), gy[lab == j].mean()] for j in range(len(Ys[-1]))]))
    return Ys


class S22_Quantization(R2):
    def construct(self):
        head = self.section("6.4", "Quantization")
        prob = M(r"\min_{y_1, \dots, y_m,\ b}\ W_2^2\Big(\alpha,\ \sum_{j=1}^{m} b_j\,\delta_{y_j}\Big)", size=40)
        prob.move_to([0.9, 2.15, 0])
        pl = T("choose m points and their weights", size=24, color=MUTED).next_to(prob, DOWN, buff=0.2)
        pic = landscape()
        pal, plab = kmeans_colours(pic)
        im1 = ImageMobject(pic.astype(np.uint8))
        im1.height = 2.7
        im1.move_to([-4.6, -0.9, 0])
        im2 = ImageMobject(pal[plab].astype(np.uint8))
        im2.height = 2.7
        im2.move_to([4.6, -0.9, 0])
        box = Square(2.7, color=DIM, stroke_width=2).move_to([0, -0.9, 0])
        rng = np.random.default_rng(1)
        px = pic.reshape(-1, 3)[rng.choice(pic.shape[0] * pic.shape[1], 360, replace=False)]
        cp, pp = colour_plane(px), colour_plane(pal)
        lo, hi = np.minimum(cp.min(0), pp.min(0)), np.maximum(cp.max(0), pp.max(0))
        to_box = lambda q: np.array([-1.2 + 2.4 * (q[0] - lo[0]) / (hi[0] - lo[0]),
                                     -0.9 - 1.2 + 2.4 * (q[1] - lo[1]) / (hi[1] - lo[1]), 0.0])
        cloud = VGroup(*[Dot(to_box(q), radius=0.035, color=rgb_to_color(c / 255.0)) for q, c in zip(cp, px)])
        palette = VGroup(*[Circle(radius=0.09, color=INK, stroke_width=2, fill_color=rgb_to_color(c / 255.0),
                                  fill_opacity=1).move_to(to_box(q)) for q, c in zip(pp, pal)])
        sw = VGroup(*[Square(0.3, stroke_width=0, fill_color=rgb_to_color(c / 255.0), fill_opacity=1) for c in pal])
        sw.arrange_in_grid(2, 8, buff=0.04).next_to(im2, DOWN, buff=0.15)
        cap1 = T("an image", size=22, color=MUTED).next_to(im1, DOWN, buff=0.2)
        cap2 = T("α: its pixel colours, as points", size=22, color=SRC).next_to(box, DOWN, buff=0.2)
        cap3 = T("16 colours: the points y_j", size=22, color=TGT).next_to(box, DOWN, buff=0.6)
        cap3.set_x(0)
        a1 = Arrow([-3.1, -0.9, 0], [-1.5, -0.9, 0], buff=0, color=DIM, stroke_width=3, tip_length=0.18)
        a2 = Arrow([1.5, -0.9, 0], [3.1, -0.9, 0], buff=0, color=DIM, stroke_width=3, tip_length=0.18)
        self.say("qu_problem")
        self.play(FadeIn(head), run_time=0.6)
        self.play(Write(prob), run_time=1.4)
        self.play(FadeIn(pl), run_time=0.5)
        self.cue("For example")
        self.play(FadeIn(im1), FadeIn(cap1), run_time=0.7)
        self.cue("alpha is the cloud")
        self.play(GrowArrow(a1), FadeIn(box), LaggedStart(*[FadeIn(d) for d in cloud], lag_ratio=0.004),
                  FadeIn(cap2), run_time=1.2)
        self.play(LaggedStart(*[FadeIn(p, scale=0.5) for p in palette], lag_ratio=0.05), FadeIn(cap3), run_time=1.0)
        self.play(GrowArrow(a2), FadeIn(im2), FadeIn(sw), run_time=0.8)
        self.sync()
        intro = Group(im1, im2, box, cloud, palette, sw, cap1, cap2, cap3, a1, a2)

        # free weights: Voronoi cells
        sq = Square2([-3.6, -0.55], 4.7)
        Ys = lloyd_rounds([[0.12, 0.15], [0.36, 0.28], [0.18, 0.55], [0.55, 0.42], [0.86, 0.9]], 3)
        labs = [laguerre_labels(np.zeros(5), Yk) for Yk in Ys]
        img = cell_image(labs[0], sq.side).move_to(sq.c)
        fr = sq.frame()
        dots = depot_dots(sq, Ys[0], r=0.1)
        fw = [T("for fixed points, the cheapest transport", size=24),
              T("sends each bit of mass to its nearest point", size=24),
              T("(any other choice moves mass farther)", size=22, color=MUTED),
              T("Voronoi cells: best weights = their masses", size=24, color=ACC),
              T("Laguerre cells with all prices equal", size=24, color=TGT)]
        free = VGroup(*fw).arrange(DOWN, buff=0.26, aligned_edge=LEFT).move_to([3.55, 0.5, 0])
        p613 = tag("course book, Proposition 6.13", ACC, size=22).next_to(free, DOWN, buff=0.4)
        self.say("qu_free")
        self.play(FadeOut(intro), FadeOut(pl), prob.animate.scale(0.8).move_to([3.4, 2.75, 0]), run_time=0.7)
        self.play(FadeIn(fr), FadeIn(img), FadeIn(dots), FadeIn(free[0]), run_time=0.7)
        self.cue("is to send each bit")
        self.play(FadeIn(free[1]), run_time=0.5)
        self.cue("any other choice")
        self.play(FadeIn(free[2]), run_time=0.5)
        self.cue("So the weights")
        self.play(FadeIn(free[3]), FadeIn(p613), run_time=0.6)
        self.cue("In the language")
        self.play(FadeIn(free[4]), run_time=0.5)
        self.sync()

        # the best point of a cell: its mean
        j = int(np.argmax(np.linalg.norm(Ys[1] - Ys[0], axis=1)))
        hl = mask_image(labs[0] == j, sq.side, ACC, 0.3).move_to(sq.c)
        cx = Ys[1][j]
        cross = VGroup(Line(sq.p(*cx) + 0.14 * (UL), sq.p(*cx) + 0.14 * DR, color=ACC, stroke_width=5),
                       Line(sq.p(*cx) + 0.14 * UR, sq.p(*cx) + 0.14 * DL, color=ACC, stroke_width=5))
        cxl = outlined(T("centre of mass", size=22, color=ACC)).next_to(cross, DOWN, buff=0.12)
        mv = Arrow(sq.p(*Ys[0][j]), sq.p(*cx), buff=0.12, color=ACC, stroke_width=4, tip_length=0.18)
        mm = VGroup(T("for a fixed cell, the best point is", size=24),
                    T("its centre of mass: the average position", size=24, color=ACC),
                    T("recall from the two bells:", size=24, color=MUTED),
                    M(r"\text{average of } |x - p|^2 = |\text{mean} - p|^2 + \sigma^2", size=34),
                    T("so it is smallest at p = the mean", size=24, color=ACC))
        mm.arrange(DOWN, buff=0.25, aligned_edge=LEFT).move_to([3.4, 0.0, 0])
        self.say("qu_mean")
        self.play(FadeOut(free), FadeOut(p613), FadeIn(hl), run_time=0.6)
        self.play(FadeIn(mm[0]), FadeIn(mm[1]), FadeIn(cross), FadeIn(cxl), GrowArrow(mv), run_time=0.8)
        self.cue("Recall from the two bells")
        self.play(FadeIn(mm[2]), FadeIn(mm[3]), run_time=0.6)
        self.cue("So it is smallest")
        self.play(FadeIn(mm[4]), run_time=0.5)
        self.sync()

        # Lloyd's algorithm
        loop = VGroup(T("1. Voronoi cells of the points", size=26, color=TGT),
                      T("2. move each point to the centre", size=26, color=ACC),
                      T("of mass of its cell", size=26, color=ACC),
                      T("3. repeat", size=26)).arrange(DOWN, buff=0.22, aligned_edge=LEFT).move_to([3.4, -0.1, 0])
        loop[2].shift(0.36 * RIGHT)
        km = tag("on a cloud of samples: k-means", ACC, size=24).move_to([3.4, -1.9, 0])
        lt = T("Lloyd's algorithm", size=28, color=ACC, weight=BOLD).next_to(loop, UP, buff=0.4).align_to(loop, LEFT)
        self.say("qu_lloyd")
        self.play(FadeOut(mm), FadeOut(hl), FadeOut(cross), FadeOut(cxl), FadeOut(mv), run_time=0.5)
        self.play(FadeIn(lt), FadeIn(loop), run_time=0.6)
        cur = img
        rd = max((self.remaining() - 2.2) / 3, 1.0)
        for k in range(3):
            t0 = self.renderer.time
            arrows = VGroup(*[Arrow(sq.p(*a), sq.p(*b), buff=0.1, color=ACC, stroke_width=3, tip_length=0.14)
                              for a, b in zip(Ys[k], Ys[k + 1]) if np.linalg.norm(b - a) > 0.03])
            nd = depot_dots(sq, Ys[k + 1], r=0.1)
            self.play(FadeIn(arrows), run_time=0.3)
            self.play(Transform(dots, nd), FadeOut(arrows), run_time=min(0.6, rd * 0.4))
            new = cell_image(labs[k + 1], sq.side).move_to(sq.c)
            self.play(FadeIn(new), run_time=min(0.5, rd * 0.3))
            self.remove(cur)
            self.bring_to_front(dots)
            cur = new
            self.wait(max(rd - (self.renderer.time - t0), 0.02))
        self.cue("On a cloud")
        self.play(FadeIn(km), run_time=0.5)
        self.sync()

        # the interval: two points
        hist = np.array(D["ll_hist"])
        P = Plane(0, 1, 0, 1, -5.8, -0.6, -0.4, 0.8)
        y0, H = -0.4, 1.2
        ya, yb, wv = ValueTracker(hist[0][0]), ValueTracker(hist[0][1]), ValueTracker(hist[0][2])
        axis = VGroup(Line(P.p(-0.05, y0), P.p(1.05, y0), color=DIM, stroke_width=2))
        for tk, lb in ((0, "0"), (0.25, "1/4"), (0.5, "1/2"), (0.75, "3/4"), (1, "1")):
            axis.add(Line(P.p(tk, y0) + 0.07 * UP, P.p(tk, y0) + 0.07 * DOWN, color=DIM, stroke_width=2))
            axis.add(T(lb, size=22, color=MUTED).next_to(P.p(tk, y0), DOWN, buff=0.2))
        block = Rectangle(width=P.sx(1), height=H, color=SRC, stroke_width=3).move_to(P.p(0, y0), aligned_edge=DL)
        alab = T("α: uniform on [0, 1]", size=24, color=SRC).next_to(block, UP, buff=0.3)

        def cells():
            w = wv.get_value()
            r0 = Rectangle(width=P.sx(w), height=H, stroke_width=0, fill_color=TINTS[0], fill_opacity=1)
            r1 = Rectangle(width=P.sx(1 - w), height=H, stroke_width=0, fill_color=TINTS[4], fill_opacity=1)
            r0.move_to(P.p(0, y0), aligned_edge=DL)
            r1.move_to(P.p(w, y0), aligned_edge=DL)
            wall = DashedLine(P.p(w, y0), P.p(w, y0) + (H + 0.15) * UP, color=MUTED, stroke_width=3)
            pts = VGroup(*[Circle(radius=0.12, color=INK, stroke_width=2, fill_color=TGT, fill_opacity=1)
                           .move_to(P.p(t.get_value(), y0)) for t in (ya, yb)])
            return VGroup(r0, r1, wall, pts)
        cc = always_redraw(cells)
        hdr = VGroup(T("points", size=22, color=MUTED).move_to([2.55, 1.9, 0], aligned_edge=RIGHT),
                     T("average squared distance", size=22, color=MUTED).move_to([3.15, 1.9, 0], aligned_edge=LEFT))
        hl_ = Line([0.6, 1.62, 0], [6.6, 1.62, 0], color=DIM, stroke_width=2)

        def row(i, a_, b_, col=INK):
            y = 1.25 - 0.55 * i
            return VGroup(T(a_, size=26, color=col).move_to([2.55, y, 0], aligned_edge=RIGHT),
                          T(b_, size=26, color=col).move_to([3.15, y, 0], aligned_edge=LEFT))
        rows = [row(i, f"{num(hist[i][0], 4)}, {num(hist[i][1], 4)}", f2(hist[i][3], 3)) for i in range(4)]
        lim = row(4.25, "1/4, 3/4", f"1/48 ≈ {f2(D['ll_limit'], 4)}", ACC)
        self.say("qu_example")
        self.play(FadeOut(Group(*[m for m in self.mobjects if m not in (head, prob)])), FadeOut(prob), run_time=0.6)
        self.play(FadeIn(block), FadeIn(cc), FadeIn(axis), FadeIn(alab), run_time=0.8)
        self.bring_to_front(block)
        self.play(FadeIn(hdr), Create(hl_), FadeIn(rows[0]), run_time=0.6)
        self.cue("After each round")
        rd = max((self.dur("qu_example") * 0.42) / 3, 1.2)
        for i in range(1, 4):
            t0 = self.renderer.time
            self.play(ya.animate.set_value(hist[i][0]), yb.animate.set_value(hist[i][1]), run_time=0.6)
            self.play(wv.animate.set_value(hist[i][2]), run_time=0.4)
            self.play(FadeIn(rows[i]), run_time=0.3)
            self.wait(max(rd - (self.renderer.time - t0), 0.02))
        self.cue("It approaches")
        self.play(ya.animate.set_value(0.25), yb.animate.set_value(0.75), wv.animate.set_value(0.5), FadeIn(lim),
                  run_time=1.0)
        self.sync()

        # the trap
        def rect_pic(cx, Y, split, val, col):
            s = 2.25
            o = np.array([cx - s, -1.2, 0.0])
            q = lambda x, y: o + s * np.array([x, y, 0.0])
            if split == "v":
                c0 = Rectangle(width=s, height=s, stroke_width=0, fill_color=TINTS[0], fill_opacity=1).move_to(q(0, 0), aligned_edge=DL)
                c1 = Rectangle(width=s, height=s, stroke_width=0, fill_color=TINTS[4], fill_opacity=1).move_to(q(1, 0), aligned_edge=DL)
                wall = DashedLine(q(1, 0), q(1, 1), color=MUTED, stroke_width=3)
            else:
                c0 = Rectangle(width=2 * s, height=s / 2, stroke_width=0, fill_color=TINTS[0], fill_opacity=1).move_to(q(0, 0), aligned_edge=DL)
                c1 = Rectangle(width=2 * s, height=s / 2, stroke_width=0, fill_color=TINTS[4], fill_opacity=1).move_to(q(0, 0.5), aligned_edge=DL)
                wall = DashedLine(q(0, 0.5), q(2, 0.5), color=MUTED, stroke_width=3)
            out = Rectangle(width=2 * s, height=s, color=SRC, stroke_width=3).move_to(q(0, 0), aligned_edge=DL)
            pts = VGroup(*[Circle(radius=0.12, color=INK, stroke_width=2, fill_color=TGT, fill_opacity=1).move_to(q(*y))
                           for y in Y])
            word = "" if split == "v" else ": worse"
            lab = T(f"average squared distance {f2(val, 3)}{word}", size=24, color=col).next_to(out, DOWN, buff=0.25)
            fxl = T("fixed point: each point at its cell's centre", size=22, color=ACC).next_to(out, UP, buff=0.15)
            return VGroup(c0, c1, wall, out, pts), lab, fxl
        g1, l1, fx1 = rect_pic(-3.35, D["rect_good_Y"], "v", D["rect_good"], INK)
        g2, l2, fx2 = rect_pic(3.35, D["rect_bad_Y"], "h", D["rect_bad"], COST)
        tick = VMobject(color=ACC, stroke_width=6).set_points_as_corners([[-0.16, 0.02, 0], [-0.05, -0.1, 0],
                                                                         [0.18, 0.18, 0]])
        tick.next_to(l1, RIGHT, buff=0.2)
        rt = T("a 2 × 1 rectangle, uniform mass, two points", size=26).move_to([0, 2.15, 0])
        self.say("qu_trap")
        self.play(FadeOut(VGroup(block, cc, axis, alab, hdr, hl_, *rows, lim)), run_time=0.6)
        self.play(FadeIn(rt), run_time=0.5)
        self.cue("Splitting it into a left")
        self.play(FadeIn(g1), run_time=0.7)
        self.play(FadeIn(l1), FadeIn(tick), run_time=0.4)
        self.cue("Splitting it into a top")
        self.play(FadeIn(g2), run_time=0.7)
        self.play(FadeIn(l2), run_time=0.4)
        self.cue("Yet both")
        self.play(FadeIn(fx1), FadeIn(fx2), Indicate(g1[4], color=ACC),
                  Indicate(g2[4], color=ACC), run_time=0.8)
        self.sync()

        # the rate: 16 cells of width 1/16 on a line, 16 cells of width 1/4 in a square
        mt = T("m = 16 cells sharing a unit volume", size=26).move_to([0, 2.65, 0])
        cw = 0.3
        row1 = VGroup(*[Rectangle(width=cw, height=0.55, color=MUTED, stroke_width=1.5, fill_opacity=1,
                                  fill_color=TINTS[0] if i % 2 else TINTS[2]) for i in range(16)]).arrange(RIGHT, buff=0)
        row1.move_to([-3.6, 1.35, 0])
        w1m = Line(row1[0].get_corner(DL) + 0.12 * DOWN, row1[0].get_corner(DR) + 0.12 * DOWN, color=ACC, stroke_width=5)
        r1l = T("d = 1: each cell has width 1/16", size=24).move_to([-3.6, -0.05, 0])
        gs = 2.0
        grid = VGroup(*[Square(gs / 4, color=MUTED, stroke_width=1.5, fill_opacity=1,
                               fill_color=TINTS[0] if (i + j) % 2 else TINTS[2])
                        .move_to([3.8 + gs * (i - 1.5) / 4, 1.35 + gs * (j - 1.5) / 4, 0]) for i in range(4) for j in range(4)])
        w2m = Line(grid[0].get_corner(DL) + 0.12 * DOWN, grid[0].get_corner(DR) + 0.12 * DOWN, color=ACC, stroke_width=5)
        r2l = T("d = 2: each cell has width 1/4", size=24).move_to([3.8, -0.05, 0])
        rate = MathTex(r"\text{width} \approx m^{-1/d}", r"\quad\Rightarrow\quad",
                       r"W_2\big(\alpha,\ \text{best } m \text{ points}\big)\ \sim\ m^{-1/d}", font_size=40)
        rate.move_to([0, -1.05, 0])
        r10 = M(r"d = 10:\quad \text{half the distance} \ \Rightarrow\ 2^{10} \approx 1000 \times \text{more points}",
                size=36).move_to([0, -2.05, 0])
        cod = tag("the curse of dimensionality", BAD, size=24).move_to([0, -3.1, 0])
        self.say("qu_rate")
        self.play(FadeOut(VGroup(g1, g2, l1, l2, rt, fx1, fx2, tick)), run_time=0.6)
        self.play(FadeIn(cod), run_time=0.5)
        self.cue("In dimension d")
        self.play(FadeIn(mt), FadeIn(row1), FadeIn(grid), run_time=0.8)
        self.cue("each have a width")
        self.play(Create(w1m), FadeIn(r1l), Create(w2m), FadeIn(r2l), FadeIn(rate[0]), run_time=0.8)
        self.cue("So the distance W two")
        self.play(FadeIn(rate[1]), FadeIn(rate[2]), run_time=0.8)
        self.cue("In dimension 10")
        self.play(FadeIn(r10), run_time=0.8)
        self.sync()

        frame, items, box_ = recap_box(["finitely many target points: E(v) is concave, one price per point",
                                        "its cells: Laguerre cells (Voronoi when the prices are equal)",
                                        "gradient: wanted minus attracted mass, b_j − α(L_j)",
                                        "climbing it balances the cells and gives the optimal map",
                                        "quantization also chooses the points: Lloyd's algorithm"],
                                       title="Recap of chapter 6")
        box_.move_to(0.2 * DOWN)
        self.play(FadeOut(Group(*[m for m in self.mobjects if m is not head])), run_time=0.6)
        self.play(FadeIn(frame), run_time=0.4)
        self.reveal("sm_recap", items)
        self.end()


# ================================================================== S23
def lip_f(x):
    """A 1-Lipschitz function for the pictures (slope at most 0.96)."""
    return 0.7 * np.sin(1.2 * np.asarray(x, float)) + 0.12 * np.asarray(x, float) + 0.6


class OneAxis:
    """The running example on ONE axis, drawn at slope-1 scale: x in [0, 1] -> scene x = xl + W x; the uniform
    block (orange) and the two point masses 1/3 at 0 and 2/3 at 1 (blue) stand on the axis at height ya; the tent
    f(x) = -|x - 1/3| is drawn above, with its value 0 at height yp, so that a drop of d is a scene drop of W d."""

    def __init__(self, xl=-5.6, W=4.2, ya=-2.3, yp=2.2, hb=0.75, k=1.2):
        self.xl, self.W, self.ya, self.yp, self.hb, self.k = xl, W, ya, yp, hb, k

    def X(self, x):
        return self.xl + self.W * x

    def axis(self):
        g = VGroup(Line([self.X(-0.06), self.ya, 0], [self.X(1.08), self.ya, 0], color=DIM, stroke_width=2))
        for tk, lb in ((0, "0"), (1 / 3, "1/3"), (1, "1")):
            g.add(Line([self.X(tk), self.ya + 0.07, 0], [self.X(tk), self.ya - 0.07, 0], color=DIM, stroke_width=2))
            g.add(T(lb, size=22, color=MUTED).move_to([self.X(tk), self.ya - 0.32, 0]))
        return g

    def block(self):
        return Rectangle(width=self.W, height=self.hb, color=SRC, fill_color=SRC, fill_opacity=0.25,
                         stroke_width=3).move_to([self.X(0), self.ya, 0], aligned_edge=DL)

    def bars(self):
        return VGroup(*[Rectangle(width=0.16, height=self.k * m, stroke_width=0, fill_color=TGT, fill_opacity=0.95)
                        .move_to([self.X(x), self.ya, 0], aligned_edge=DOWN) for x, m in ((0, 1 / 3), (1, 2 / 3))])

    def labels(self):
        return VGroup(T("α", size=28, color=SRC).move_to([self.X(0.5), self.ya + self.hb + 0.3, 0]),
                      T("β: 1/3 at 0, 2/3 at 1", size=22, color=TGT).move_to([self.X(0.5), self.ya - 0.75, 0]))

    def f(self, x):
        return -abs(x - 1 / 3)

    def tp(self, x):
        return np.array([self.X(x), self.yp + self.W * self.f(x), 0.0])

    def tent(self, color=PHI, sw=5):
        return VMobject(color=color, stroke_width=sw).set_points_as_corners([self.tp(0), self.tp(1 / 3), self.tp(1)])

    def piece(self, a, b, color=PLAN, sw=8):
        xs = sorted([a, b])
        return Line(self.tp(xs[0]), self.tp(xs[1]), color=color, stroke_width=sw)

    def scores(self):
        """Dots of the tent above the two bars, joined to the bars by dashed lines."""
        g = VGroup()
        for x, m in ((0, 1 / 3), (1, 2 / 3)):
            g.add(DashedLine([self.X(x), self.ya + self.k * m + 0.05, 0], self.tp(x), color=TGT, stroke_width=2,
                             dash_length=0.08))
            g.add(Dot(self.tp(x), radius=0.09, color=TGT))
        return g

    def arc(self, x, y, color=PLAN, sw=4):
        a = 0.45 * PI if y < x else -0.45 * PI
        return CurvedArrow([self.X(x), self.ya + 0.06, 0], [self.X(y), self.ya + 0.06, 0], angle=a, color=color,
                           stroke_width=sw, tip_length=0.16)

    def triangle(self, x, y):
        """The slope-1 triangle of the tent between a point x of the block and its target y."""
        c = np.array([self.X(y), self.tp(x)[1], 0.0])
        return VGroup(Line(self.tp(x), c, color=ACC, stroke_width=3), Line(c, self.tp(y), color=ACC, stroke_width=3))

    def shade(self):
        """The area between the level 0 of the tent and the tent over [0, 1]: its size is -(integral of f)."""
        return Polygon([self.X(0), self.yp, 0], [self.X(1), self.yp, 0], self.tp(1), self.tp(1 / 3), self.tp(0),
                       stroke_width=0, fill_color=SRC, fill_opacity=0.16)


class S23_KR(R2):
    def construct(self):
        head = chapter_card(self, 7, "The W1 distance", "kr_title",
                            header=("7.1", "The Kantorovich–Rubinstein formula"))
        wp = M(r"W_p(\alpha, \beta)^p \;=\; \min_{\pi}\ \int |x - y|^p\, d\pi(x, y)", size=42).move_to([0, 1.5, 0])
        pin = T("π: a coupling of α and β (Lecture 3)", size=24, color=MUTED).next_to(wp, DOWN, buff=0.3)
        w1 = M(r"p = 1:\qquad W_1(\alpha, \beta) \;=\; \min_{\pi}\ \int |x - y|\, d\pi(x, y)", size=42)
        w1.move_to([0, -0.7, 0])
        nr = tag("no root: the cheapest cost for the distance itself", ACC, size=24).next_to(w1, DOWN, buff=0.45)
        self.say("kr_recall")
        self.play(Write(wp), run_time=1.4)
        self.play(FadeIn(pin), run_time=0.5)
        self.cue("For p equal to 1")
        self.play(Write(w1), run_time=1.2)
        self.play(FadeIn(nr), run_time=0.5)
        self.sync()

        # 1-Lipschitz potentials: the slope-1 cone
        F = Plane(0, 4, -1.7, 2.9, -6.3, -1.0, -3.1, 2.1)
        xs = np.linspace(0, 4, 161)
        fc = F.curve(xs, lip_f(xs), color=PHI, sw=5)
        zero = F.hline(0, color=DIM, sw=2)
        y0 = 1.6
        fy = float(lip_f(y0))
        ytk = VGroup(Line(F.p(y0, 0) + 0.07 * UP, F.p(y0, 0) + 0.07 * DOWN, color=DIM, stroke_width=2),
                     T("y", size=24, color=MUTED).next_to(F.p(y0, 0), DR, buff=0.08))
        fl = T("f", size=28, color=PHI).next_to(F.p(4, lip_f(4)), RIGHT, buff=0.12)
        pt = Dot(F.p(y0, fy), radius=0.08, color=PHI)
        cone = VGroup(DashedLine(F.p(y0 - 1.3, fy - 1.3), F.p(y0 + 1.3, fy + 1.3), color=ACC, stroke_width=3),
                      DashedLine(F.p(y0 - 1.3, fy + 1.3), F.p(y0 + 1.3, fy - 1.3), color=ACC, stroke_width=3))
        sl = T("slopes ±1", size=22, color=ACC).next_to(F.p(y0 + 1.3, fy + 1.3), RIGHT, buff=0.1)
        lp = VGroup(T("with this cost, every c-transform", size=26),
                    T("is 1-Lipschitz (chapter 4):", size=26),
                    M(r"|f(x) - f(y)| \le |x - y|", size=38, color=PHI),
                    T("by symmetry, also the transforms in x", size=24, color=MUTED),
                    T("f can be replaced by its double", size=24, color=MUTED),
                    T("transform, itself a transform", size=24, color=MUTED),
                    T("both potentials 1-Lipschitz: slope ≤ 1", size=26, color=ACC))
        lp.arrange(DOWN, buff=0.22, aligned_edge=LEFT).move_to([3.5, -0.1, 0])
        lp[2].shift(0.3 * RIGHT)
        self.say("kr_lip")
        self.play(FadeOut(VGroup(wp, pin, nr)), w1.animate.scale(0.7).move_to([3.3, 2.55, 0]), run_time=0.7)
        self.play(FadeIn(lp[0]), FadeIn(lp[1]), Create(zero), Create(fc), FadeIn(fl), run_time=1.0)
        self.play(FadeIn(lp[2]), run_time=0.5)
        self.cue("and by symmetry")
        self.play(FadeIn(lp[3]), run_time=0.5)
        self.cue("And f can be replaced")
        self.play(FadeIn(lp[4]), FadeIn(lp[5]), run_time=0.6)
        self.cue("So both potentials")
        self.play(FadeIn(pt), Create(cone), FadeIn(sl), FadeIn(ytk), run_time=0.8)
        self.play(FadeIn(lp[6]), run_time=0.5)
        self.sync()

        # the c-transform of a 1-Lipschitz f is -f
        upV = F.curve(np.linspace(y0 - 1.3, y0 + 1.3, 3), fy + np.abs(np.linspace(y0 - 1.3, y0 + 1.3, 3) - y0),
                      color=ACC, sw=3)
        upV = VMobject(color=ACC, stroke_width=4).set_points_as_corners(
            [F.p(y0 - 1.3, fy + 1.3), F.p(y0, fy), F.p(y0 + 1.3, fy + 1.3)])
        hc = F.curve(xs, np.abs(xs - y0) - lip_f(xs), color=COST, sw=4)
        hl = T("|x − y| − f(x)", size=24, color=COST).next_to(F.p(4, abs(4 - y0) - lip_f(4)), UP, buff=0.15)
        hl.shift(0.5 * LEFT)
        mn = Dot(F.p(y0, -fy), radius=0.1, color=ACC)
        mnl = T("−f(y)", size=24, color=ACC).next_to(mn, UL, buff=0.08)
        mline = DashedLine(F.p(0, -fy), F.p(4, -fy), color=ACC, stroke_width=2, dash_length=0.08)
        vline = DashedLine(F.p(y0, -fy), F.p(y0, fy), color=MUTED, stroke_width=2, dash_length=0.08)
        tr = [M(r"f^c(y) = \min_x\ |x - y| - f(x)", size=36),
              T("x = y gives −f(y)", size=26),
              T("f cannot rise faster than the distance:", size=24, color=ACC),
              M(r"f(x) \le f(y) + |x - y|", size=36, color=ACC),
              M(r"\Rightarrow\ |x - y| - f(x) \ge -f(y)", size=36, color=COST),
              M(r"f^c = -f", size=44, color=PHI)]
        trick = VGroup(*tr).arrange(DOWN, buff=0.26, aligned_edge=LEFT).move_to([3.5, -0.4, 0])
        for k in (3, 4):
            tr[k].shift(0.3 * RIGHT)
        tr[5].set_x(3.5)
        fbox = SurroundingRectangle(tr[5], color=PHI, buff=0.15, corner_radius=0.1)
        self.say("kr_trick")
        self.play(FadeOut(lp), FadeOut(cone), FadeOut(sl), run_time=0.5)
        self.play(FadeIn(tr[0]), run_time=0.7)
        self.cue("so we may take x equal")
        self.play(FadeIn(tr[1]), Create(hc), FadeIn(hl), run_time=0.8)
        self.play(FadeIn(mn), FadeIn(mnl), Create(vline), run_time=0.5)
        self.cue("Any other x")
        self.play(Create(upV), FadeIn(tr[2]), FadeIn(tr[3]), run_time=0.8)
        self.cue("which is at least")
        self.play(FadeIn(tr[4]), Create(mline), run_time=0.7)
        self.hold(max(self.remaining() - 1.6, 0.3))
        self.play(FadeIn(tr[5]), Create(fbox), run_time=0.6)
        self.sync()

        # the theorem
        pair = T("the pair (f, −f) does the job: the dual has a single function", size=28).move_to([0, 1.7, 0])
        kr = M(r"W_1(\alpha, \beta) \;=\; \max_{f\ 1\text{-Lipschitz}}\ \int f\, d\alpha \;-\; \int f\, d\beta", size=48)
        kr.move_to([0, 0.2, 0])
        krb = SurroundingRectangle(kr, color=ACC, buff=0.3, corner_radius=0.12)
        krt = tag("the Kantorovich–Rubinstein formula", ACC, size=26).next_to(krb, DOWN, buff=0.35)
        self.say("kr_theorem")
        self.play(FadeOut(Group(*[m for m in self.mobjects if m is not head])), run_time=0.6)
        self.play(FadeIn(pair), run_time=0.6)
        self.cue("W one of alpha")
        self.play(Write(kr), run_time=1.6)
        self.play(Create(krb), run_time=0.5)
        self.cue("This is the Kantorovich")
        self.play(FadeIn(krt, shift=0.1 * UP), run_time=0.5)
        self.sync()

        # f as a test: a score for each place, over the running example
        A = OneAxis()
        ax_, blk, brs, labs_ = A.axis(), A.block(), A.bars(), A.labels()
        tent, sc = A.tent(), A.scores()
        tlab = T("a test f: a score for each place", size=24, color=PHI).move_to([A.X(0.5), A.yp + 0.4, 0])
        mg = VGroup(T("every test f, with slope ≤ 1:", size=26),
                    M(r"\int f\, d\alpha - \int f\, d\beta \ \le\ W_1(\alpha, \beta)", size=38),
                    T("the best test reaches it", size=28, color=ACC)).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        mg.move_to([3.5, -0.3, 0])
        self.say("kr_meaning")
        self.play(FadeOut(pair), FadeOut(krt), VGroup(kr, krb).animate.scale(0.58).move_to([3.5, 2.15, 0]),
                  run_time=0.7)
        self.play(FadeIn(ax_), FadeIn(blk), FadeIn(brs), FadeIn(labs_), run_time=0.6)
        self.play(Create(tent), FadeIn(tlab), run_time=0.8)
        self.caption("f is a test: it gives a score to each place, with slope at most 1", color=PHI)
        self.play(FadeIn(sc), run_time=0.5)
        self.cue("The difference")
        self.play(FadeIn(mg[0]), FadeIn(mg[1]), run_time=0.6)
        self.cue("and the best test")
        self.play(FadeIn(mg[2]), run_time=0.5)
        self.sync()

        # running example with the distance as cost: the ordered plan, as arcs along the axis
        arcs = VGroup(*[A.arc(x, 0) for x in (0.1, 0.25)], *[A.arc(x, 1) for x in (0.45, 0.6, 0.8)])
        split = DashedLine([A.X(1 / 3), A.ya, 0], [A.X(1 / 3), A.ya + A.hb, 0], color=PLAN, stroke_width=3)
        cost_c = T("cost c(x, y) = |x − y|", size=26, color=COST)
        rp = [T("the same ordered plan:", size=26),
              M(r"\big[0, \tfrac13\big] \to 0, \qquad \big[\tfrac13, 1\big] \to 1", size=36, color=PLAN),
              M(r"\int_0^{1/3} x\, dx + \int_{1/3}^{1} (1 - x)\, dx", size=36, color=PLAN),
              M(r"= \tfrac{1}{18} + \tfrac{4}{18} = \tfrac{5}{18}", size=40, color=PLAN),
              T("optimal too? A price will tell.", size=26, color=ACC)]
        run = VGroup(cost_c, *rp).arrange(DOWN, buff=0.36, aligned_edge=LEFT).move_to([3.5, 0.5, 0])
        self.say("kr_running")
        self.play(FadeOut(VGroup(kr, krb, mg, self.cap, tent, tlab, sc)), run_time=0.6)
        self.cap = None
        self.play(FadeIn(cost_c), run_time=0.5)
        self.cue("The same ordered plan")
        self.play(FadeIn(rp[0]), FadeIn(rp[1]), Create(split), LaggedStart(*[Create(a) for a in arcs], lag_ratio=0.2),
                  run_time=1.2)
        self.cue("costs the integral")
        self.play(FadeIn(rp[2]), run_time=0.8)
        self.cue("That is 5 over 18")
        self.play(FadeIn(rp[3]), run_time=0.6)
        self.cue("Is it optimal")
        self.play(FadeIn(rp[4]), run_time=0.5)
        self.sync()

        # the tent certifies the plan
        lvl = DashedLine([A.X(0), A.yp, 0], [A.X(1), A.yp, 0], color=PHI, stroke_width=2, dash_length=0.08)
        lvl_l = T("f = 0", size=22, color=PHI).next_to(lvl, RIGHT, buff=0.15)
        shade = A.shade()
        pieces = VGroup(A.piece(0.25, 0, sw=6), A.piece(0.6, 1, sw=6)).set_stroke(opacity=0.55)
        tris = VGroup(A.triangle(0.25, 0), A.triangle(0.6, 1))
        dl1 = outlined(T("drop = distance", size=20, color=ACC)).move_to([A.X(0.27), A.tp(0.1)[1] - 0.75, 0])
        dl2 = outlined(T("drop = distance", size=20, color=ACC)).move_to([A.X(0.62), A.tp(0.8)[1] - 0.55, 0])
        hl_arcs = VGroup(
                         *[DashedLine([A.X(x), A.ya + A.hb, 0], A.tp(x), color=PLAN, stroke_width=2, dash_length=0.08)
                           for x in (0.25, 0.6)])
        wt = [M(r"f(x) = -\big|x - \tfrac13\big|", size=36, color=PHI),
              T("slopes +1 and −1", size=24, color=PHI),
              M(r"\int f\, d\alpha = -\tfrac{5}{18}", size=36, color=SRC),
              M(r"\int f\, d\beta = \tfrac13\cdot\big(-\tfrac13\big) + \tfrac23\cdot\big(-\tfrac23\big) = -\tfrac59",
                size=34, color=TGT),
              M(r"\text{difference} = -\tfrac{5}{18} + \tfrac59 = \tfrac{5}{18}", size=36, color=ACC)]
        wit = VGroup(*wt).arrange(DOWN, buff=0.3, aligned_edge=LEFT).move_to([3.5, -0.45, 0])
        both = tag("plan cost = price bill: both certified", ACC, size=24).move_to([3.5, -3.05, 0])
        self.say("kr_witness")
        self.play(FadeOut(VGroup(cost_c, rp[0], rp[1], rp[2], rp[4])),
                  rp[3].animate.move_to([3.5, 2.45, 0]).set_color(PLAN), run_time=0.6)
        self.play(Create(tent), Create(lvl), FadeIn(lvl_l), FadeIn(wt[0]), run_time=0.9)
        self.cue("with slopes")
        self.play(FadeIn(wt[1]), run_time=0.4)
        self.play(Create(pieces), Create(tris), FadeIn(dl1), FadeIn(dl2), FadeIn(hl_arcs), run_time=0.9)
        self.cue("Its average under alpha")
        self.play(FadeIn(shade), FadeIn(wt[2]), run_time=0.6)
        self.cue("Under beta")
        self.play(FadeIn(sc), FadeIn(wt[3]), run_time=0.6)
        self.cue("The difference")
        self.play(FadeIn(wt[4]), run_time=0.5)
        self.cue("Both are certified")
        self.play(FadeIn(both, shift=0.1 * UP), run_time=0.5)
        self.end()


# ================================================================== S24
class TwoBars:
    """Bar charts of two distributions on a few places: alpha (orange, left of each tick), beta (blue, right)."""

    def __init__(self, xpos, y0, scale, bw=0.42):
        self.xp, self.y0, self.s, self.bw = list(xpos), y0, scale, bw

    def cx(self, i, side):
        return self.xp[i] + side * (self.bw / 2 + 0.06)

    def bar(self, i, v, side, color, lo=0.0, fill=0.7):
        return Rectangle(width=self.bw, height=max(self.s * (v - lo), 0.01), stroke_width=0, fill_color=color,
                         fill_opacity=fill).move_to([self.cx(i, side), self.y0 + self.s * lo, 0], aligned_edge=DOWN)

    def bars(self, vals, side, color):
        return VGroup(*[self.bar(i, v, side, color) for i, v in enumerate(vals)])

    def nums(self, vals, side, color, size=22):
        return VGroup(*[T(num(v), size=size, color=color).move_to([self.cx(i, side), self.y0 + self.s * v + 0.22, 0])
                        for i, v in enumerate(vals)])

    def axis(self, labels):
        g = VGroup(Line([self.xp[0] - 0.75, self.y0, 0], [self.xp[-1] + 0.75, self.y0, 0], color=DIM, stroke_width=2))
        for x, lb in zip(self.xp, labels):
            g.add(T(lb, size=24, color=MUTED).move_to([x, self.y0 - 0.3, 0]))
        return g


class S24_TV(R2):
    def construct(self):
        head = self.section("7.2", "Total variation against W1")
        za, zb, zz = np.array(D["ex2_a"]), np.array(D["ex2_b"]), np.array(D["ex2_z"])
        PZ = Plane(-0.5, 3.5, 0, 1, -6.2, -0.9, 0, 1)
        TB = TwoBars([PZ.p(z, 0)[0] for z in zz], -2.2, 4.4)
        ax = TB.axis([num(z) for z in zz])
        ab, bb = TB.bars(za, -1, SRC), TB.bars(zb, 1, TGT)
        an, bn = TB.nums(za, -1, SRC), TB.nums(zb, 1, TGT)
        diff = VGroup()
        for i in range(3):
            lo, hi = sorted([za[i], zb[i]])
            side = -1 if za[i] > zb[i] else 1
            diff.add(TB.bar(i, hi, side, ACC, lo=lo, fill=0.75))
        leg = VGroup(T("α", size=26, color=SRC), T("β", size=26, color=TGT),
                     T("yellow: |α_i − β_i|", size=22, color=ACC)).arrange(RIGHT, buff=0.4).move_to([-3.6, 1.9, 0])
        pl = T("places 0, 1, 3", size=22, color=MUTED).next_to(ax, DOWN, buff=0.45)
        d1 = M(r"\mathrm{TV}(\alpha, \beta) = \sum_i |\alpha_i - \beta_i|", size=40).move_to([3.5, 1.4, 0])
        d2 = M(r"\text{densities:}\ \ \int |p(x) - q(x)|\, dx", size=36).move_to([3.5, 0.3, 0])
        d3 = T("some books divide by 2; here we do not", size=24, color=MUTED).move_to([3.5, -0.6, 0])
        dv = [num(abs(za[i] - zb[i])) for i in range(3)]
        d4 = T(f"here: {dv[0]} + {dv[1]} + {dv[2]} = {num(D['ex2_tv'])}", size=28, color=ACC).move_to([3.5, -1.6, 0])
        self.say("tv_def")
        self.play(FadeIn(head), run_time=0.6)
        self.play(FadeIn(ax), GrowFromEdge(ab, DOWN), GrowFromEdge(bb, DOWN), FadeIn(an), FadeIn(bn), FadeIn(leg[:2]),
                  FadeIn(pl), run_time=1.0)
        self.play(FadeIn(d1), run_time=0.6)
        self.cue("place by place")
        self.play(FadeIn(diff), FadeIn(leg[2]), FadeIn(d4), run_time=0.7)
        self.cue("For densities")
        self.play(FadeIn(d2), run_time=0.6)
        self.cue("Some books")
        self.play(FadeIn(d3), run_time=0.5)
        self.sync()
        chart = VGroup(ax, ab, bb, an, bn, diff, leg, pl)

        # dual norms
        tvd = M(r"\mathrm{TV}(\alpha, \beta) = \max_{-1 \le f \le 1}\ \int f\, d\alpha - \int f\, d\beta", size=40)
        w1d = M(r"W_1(\alpha, \beta) = \max_{\text{slope of } f\ \le\ 1}\ \int f\, d\alpha - \int f\, d\beta", size=40)
        tvd.move_to([1.1, 1.3, 0])
        w1d.move_to([1.1, -0.5, 0])
        band = VGroup(DashedLine([-6.2, 1.75, 0], [-3.8, 1.75, 0], color=DIM, stroke_width=2),
                      DashedLine([-6.2, 0.85, 0], [-3.8, 0.85, 0], color=DIM, stroke_width=2),
                      VMobject(color=PHI, stroke_width=4).set_points_as_corners(
                          [[-6.2, 1.1, 0], [-5.6, 1.1, 0], [-5.6, 1.7, 0], [-4.9, 1.7, 0], [-4.9, 0.9, 0], [-4.4, 0.9, 0],
                           [-4.4, 1.45, 0], [-3.8, 1.45, 0]]))
        bl = VGroup(T("1", size=20, color=MUTED).next_to(band[0], LEFT, buff=0.1),
                    T("−1", size=20, color=MUTED).next_to(band[1], LEFT, buff=0.1),
                    T("|f| ≤ 1: free to jump", size=22, color=PHI).move_to([-5.0, 0.5, 0]))
        slope = VMobject(color=PHI, stroke_width=4).set_points_as_corners(
            [[-6.2, -1.3, 0], [-5.6, -0.7, 0], [-4.9, -1.05, 0], [-4.4, -1.05, 0], [-3.8, -0.55, 0]])
        cones = VGroup(*[VGroup(DashedLine([cx_ - h_, cy_ - h_, 0], [cx_ + h_, cy_ + h_, 0], color=ACC, stroke_width=2,
                                           dash_length=0.07),
                                DashedLine([cx_ - h_, cy_ + h_, 0], [cx_ + h_, cy_ - h_, 0], color=ACC, stroke_width=2,
                                           dash_length=0.07))
                         for cx_, cy_, h_ in ((-5.6, -0.7, 0.6), (-4.4, -1.05, 0.55))])
        trl = T("slope ≤ 1: inside the cones", size=22, color=PHI).move_to([-4.95, -1.95, 0])
        dn = tag("dual norms: a norm measures a size, here the size of α − β", ACC, size=24).move_to([0, -2.8, 0])
        self.say("tv_dual")
        self.play(FadeOut(chart), FadeOut(VGroup(d1, d2, d3, d4)), run_time=0.6)
        self.play(FadeIn(band), FadeIn(bl), Write(tvd), run_time=1.2)
        self.cue("W one uses")
        self.play(Create(slope), Create(cones), FadeIn(trl), Write(w1d), run_time=1.2)
        self.cue("Both are called")
        self.play(FadeIn(dn, shift=0.1 * UP), run_time=0.6)
        self.sync()

        # exercise 1
        ex1 = tag("Exercise 1", ACC, size=24).move_to([5.5, 3.3, 0])
        e1 = M(r"c(x, y) = 1 \ \text{ if } x \ne y, \qquad c(x, x) = 0", size=38).move_to([0, 1.6, 0])
        e2 = M(r"\Rightarrow\quad \text{cheapest cost} = \tfrac12\,\mathrm{TV}(\alpha, \beta)", size=40, color=ACC)
        e2.move_to([0, 0.4, 0])
        e3 = T("the cost is simply the amount of mass that has to move", size=26, color=MUTED).move_to([0, -0.7, 0])
        self.say("tv_ex1")
        self.play(FadeOut(VGroup(tvd, w1d, band, bl, slope, cones, trl, dn)), run_time=0.6)
        self.play(FadeIn(ex1), Write(e1), run_time=1.0)
        self.cue("the transport cost")
        self.play(Write(e2), run_time=0.9)
        self.cue("The cost is simply")
        self.play(FadeIn(e3), run_time=0.5)
        self.sync()

        # its numbers
        a1, b1, kp = np.array(D["ex1_a"]), np.array(D["ex1_b"]), np.array(D["ex1_keep"])
        T1 = TwoBars([-5.2, -3.6, -2.0], -2.3, 5.0)
        ax1 = T1.axis(["place 1", "place 2", "place 3"])
        ab1, bb1 = T1.bars(a1, -1, SRC), T1.bars(b1, 1, TGT)
        an1, bn1 = T1.nums(a1, -1, SRC), T1.nums(b1, 1, TGT)
        keep = VGroup(*[T1.bar(i, kp[i], s, PLAN, fill=0.85) for i in range(3) for s in (-1, 1)])
        mv = CurvedArrow(np.array([T1.cx(0, -1), T1.y0 + T1.s * a1[0] + 0.45, 0]),
                         np.array([T1.cx(2, 1), T1.y0 + T1.s * b1[2] + 0.45, 0]), angle=-PI / 3, color=PLAN,
                         stroke_width=5)
        mvl = T(f"move {num(D['ex1_W'])}", size=24, color=PLAN).next_to(mv, UP, buff=0.1)
        r1 = [M(r"\alpha = (" + ",\\ ".join(num(v) for v in a1) + ")", size=36, color=SRC),
              M(r"\beta = (" + ",\\ ".join(num(v) for v in b1) + ")", size=36, color=TGT),
              T("keep in place: " + ", ".join(num(v) for v in kp), size=26, color=PLAN),
              T(f"move {num(D['ex1_W'])}, at cost 1", size=26),
              T(f"TV = {num(D['ex1_tv'])},   half of it = {num(D['ex1_W'])}", size=28, color=ACC)]
        rc1 = VGroup(*r1).arrange(DOWN, buff=0.3, aligned_edge=LEFT).move_to([3.6, 0.2, 0])
        self.say("tv_ex1_num")
        self.play(FadeOut(e1), FadeOut(e3), e2.animate.scale(0.75).move_to([3.4, 2.45, 0]), run_time=0.6)
        self.play(FadeIn(ax1), GrowFromEdge(ab1, DOWN), FadeIn(an1), FadeIn(r1[0]), run_time=0.8)
        self.cue("against 0.2")
        self.play(GrowFromEdge(bb1, DOWN), FadeIn(bn1), FadeIn(r1[1]), run_time=0.8)
        self.cue("Keep the common")
        self.play(FadeIn(keep), FadeIn(r1[2]), run_time=0.7)
        self.cue("That leaves")
        self.play(Create(mv), FadeIn(mvl), FadeIn(r1[3]), run_time=0.8)
        self.cue("The total variation is")
        self.play(FadeIn(r1[4]), run_time=0.6)
        self.sync()

        # the matching price
        fpr = (a1 > b1).astype(float)

        def mini_tag(text, color):
            t = T(text, size=22, color=BG, weight=BOLD)
            box = RoundedRectangle(width=t.width + 0.2, height=t.height + 0.16, corner_radius=0.08, fill_color=color,
                                   fill_opacity=1, stroke_width=0)
            return VGroup(box, t.move_to(box))
        ftag = VGroup(*[mini_tag(num(v), SRC).move_to([T1.cx(i, -1), T1.y0 + T1.s * a1[i] + 0.62, 0])
                        for i, v in enumerate(fpr)])
        gtag = VGroup(*[mini_tag(num(-v), TGT).move_to([T1.cx(i, 1), T1.y0 + T1.s * b1[i] + 0.62, 0])
                        for i, v in enumerate(fpr)])
        q = [T("loading price f: 1 where there is too much", size=24, color=SRC),
             T("unloading prices g = −f", size=24, color=TGT),
             T("route price f_i + g_j ≤ 1, and 0 when i = j", size=24),
             T("so these prices are admissible", size=24, color=MUTED),
             T(f"bill = 1 · {num(a1[0])} − 1 · {num(b1[0])} = {num(D['ex1_witness'])}", size=28, color=ACC)]
        qq = VGroup(*q).arrange(DOWN, buff=0.28, aligned_edge=LEFT).move_to([3.6, -0.3, 0])
        opt = tag("bill = cost: the plan is optimal", ACC, size=22).move_to([3.6, -2.75, 0])
        self.say("tv_ex1_price")
        self.play(FadeOut(rc1[2:]), FadeOut(mv), FadeOut(mvl),
                  rc1[:2].animate.arrange(RIGHT, buff=0.4).move_to([3.6, 1.65, 0]), run_time=0.6)
        self.cue("Take the loading")
        self.play(FadeIn(ftag), FadeIn(q[0]), run_time=0.6)
        self.cue("and unloading")
        self.play(FadeIn(gtag), FadeIn(q[1]), run_time=0.6)
        self.cue("A route price")
        self.play(FadeIn(q[2]), run_time=0.5)
        self.cue("these prices are admissible")
        self.play(FadeIn(q[3]), run_time=0.5)
        self.cue("Their bill")
        self.play(FadeIn(q[4]), run_time=0.5)
        self.play(FadeIn(opt), run_time=0.4)
        self.sync()

        # exercise 2
        ex2 = tag("Exercise 2", ACC, size=24).move_to([5.5, 3.3, 0])
        fs = T("on a finite set of places:", size=28).move_to([0, 2.0, 0])
        sq2 = M(r"\frac{d_{\min}}{2}\ \mathrm{TV}(\alpha, \beta)\ \le\ W_1(\alpha, \beta)\ \le\ "
                r"\frac{d_{\max}}{2}\ \mathrm{TV}(\alpha, \beta)", size=46).move_to([0, 0.8, 0])
        dd = T("d_min, d_max: the smallest and the largest distance between two places", size=24, color=MUTED)
        dd.move_to([0, -0.5, 0])
        self.say("tv_ex2")
        self.play(FadeOut(Group(*[m for m in self.mobjects if m is not head])), run_time=0.6)
        self.play(FadeIn(ex2), FadeIn(fs), run_time=0.5)
        self.play(Write(sq2), run_time=1.4)
        self.cue("half the smallest")
        self.play(FadeIn(dd), run_time=0.6)
        self.sync()

        # its numbers: places 0, 1, 3
        P2 = TwoBars(TB.xp, -2.6, 4.4)
        ax2 = P2.axis([num(z) for z in zz])
        ab2, bb2 = P2.bars(za, -1, SRC), P2.bars(zb, 1, TGT)
        an2, bn2 = P2.nums(za, -1, SRC), P2.nums(zb, 1, TGT)
        PZP = np.array(D["ex2_P"])
        top0 = np.array([P2.cx(0, -1), P2.y0 + P2.s * za[0] + 0.45, 0])
        m01 = CurvedArrow(top0, np.array([P2.cx(1, 1), P2.y0 + P2.s * zb[1] + 0.45, 0]), angle=-PI / 2.5,
                          color=PLAN, stroke_width=4)
        m03 = CurvedArrow(top0 + 0.1 * UP, np.array([P2.cx(2, 1), P2.y0 + P2.s * zb[2] + 0.45, 0]), angle=-PI / 3,
                          color=PLAN, stroke_width=4)
        l01 = T(num(PZP[0][1]), size=22, color=PLAN).move_to(m01.point_from_proportion(0.5) + 0.27 * DOWN)
        l03 = T(num(PZP[0][2]), size=22, color=PLAN).move_to(m03.point_from_proportion(0.5) + 0.27 * DOWN)
        n2 = [M(r"\alpha = (" + ",\\ ".join(num(v) for v in za) + ")", size=34, color=SRC),
              M(r"\beta = (" + ",\\ ".join(num(v) for v in zb) + ")", size=34, color=TGT),
              T(f"TV = {num(D['ex2_tv'])}", size=28),
              T(f"W1 = {num(PZP[0][1])} · 1 + {num(PZP[0][2])} · 3 = {num(D['ex2_W1'])}", size=28, color=PLAN)]
        VGroup(n2[0], n2[1]).arrange(DOWN, buff=0.2, aligned_edge=LEFT).move_to([-3.6, 1.35, 0])
        VGroup(n2[2], n2[3]).arrange(DOWN, buff=0.32, aligned_edge=LEFT).move_to([3.2, 0.75, 0])
        self.say("tv_ex2_num")
        self.play(FadeOut(fs), FadeOut(dd), sq2.animate.scale(0.7).move_to([0.6, 2.35, 0]), run_time=0.6)
        self.play(FadeIn(ax2), GrowFromEdge(ab2, DOWN), GrowFromEdge(bb2, DOWN), FadeIn(an2), FadeIn(bn2),
                  FadeIn(n2[0]), FadeIn(n2[1]), run_time=0.9)
        self.cue("The total variation")
        self.play(FadeIn(n2[2]), run_time=0.5)
        self.cue("move 0.1")
        self.play(Create(m01), FadeIn(l01), run_time=0.6)
        self.cue("and 0.2 from 0")
        self.play(Create(m03), FadeIn(l03), run_time=0.6)
        self.cue("the cost is")
        self.play(FadeIn(n2[3]), run_time=0.5)
        self.sync()

        # the certificate: the test f(x) = -x, drawn over the chart
        fy = lambda z: 0.42 - 0.2 * z
        fxs = lambda z: PZ.p(z, 0)[0]
        fline = Line([fxs(-0.3), fy(-0.3), 0], [fxs(3.3), fy(3.3), 0], color=PHI, stroke_width=4)
        fdots = VGroup(*[Dot([fxs(z), fy(z), 0], radius=0.08, color=PHI) for z in zz])
        fvals = VGroup(*[T(num(-z), size=22, color=PHI).move_to([fxs(z), fy(z) + 0.3, 0]) for z in zz])
        fname = T("f(x) = −x", size=24, color=PHI).move_to([fxs(2.0), fy(2.0) + 0.42, 0])
        cert = [T("the 1-Lipschitz test f(x) = −x:", size=26, color=PHI),
                T(f"averages {num(-zz @ za)} and {num(-zz @ zb)}", size=26, color=PHI),
                T(f"difference {num(-zz @ za)} − ({num(-zz @ zb)}) = {num(zz @ zb - zz @ za)}", size=26, color=ACC),
                M(r"\tfrac12\cdot " + num(D["ex2_tv"]) + r" = " + num(D["ex2_low"]) + r"\ \le\ " + num(D["ex2_W1"]) +
                  r"\ \le\ " + num(D["ex2_high"]) + r" = \tfrac32\cdot " + num(D["ex2_tv"]), size=32, color=ACC)]
        cg = VGroup(*cert).arrange(DOWN, buff=0.3, aligned_edge=LEFT).next_to(n2[3], DOWN, buff=0.45)
        cg.align_to(n2[3], LEFT)
        bl_ = T("the bounds", size=22, color=MUTED).next_to(cert[3], UP, buff=0.12).align_to(cert[3], LEFT)
        cert[3].shift(0.3 * DOWN)
        bl_.shift(0.3 * DOWN)
        self.say("tv_ex2_cert")
        self.play(FadeOut(VGroup(n2[2], m01, m03, l01, l03)), run_time=0.5)
        self.play(Create(fline), FadeIn(fdots), FadeIn(fvals), FadeIn(fname), FadeIn(cert[0]), run_time=0.8)
        self.cue("its averages")
        self.play(FadeIn(cert[1]), run_time=0.5)
        self.cue("which differ")
        self.play(FadeIn(cert[2]), run_time=0.5)
        self.cue("And 0.7 lies")
        self.play(FadeIn(bl_), FadeIn(cert[3]), run_time=0.6)
        self.sync()

        self.say("tv_ex2_meaning")
        self.caption("on a finite set: the two distances agree on which distributions are close", color=ACC)
        self.sync()

        # two point masses on the line: counters first, the two tests small below
        X_ = lambda x: -6.0 + 5.4 * x                  # the line [0, 1] from x = -6.0 to -0.6
        ym, hm = -0.35, 1.6
        nt = ValueTracker(1.0)
        line = VGroup(Line([X_(-0.06), ym, 0], [X_(1.08), ym, 0], color=DIM, stroke_width=2),
                      *[VGroup(Line([X_(x), ym + 0.07, 0], [X_(x), ym - 0.07, 0], color=DIM, stroke_width=2),
                               T(lb, size=22, color=MUTED).move_to([X_(x), ym - 0.3, 0])) for x, lb in ((0, "0"), (1, "1"))])
        b0 = Rectangle(width=0.16, height=hm, stroke_width=0, fill_color=TGT, fill_opacity=0.9)
        b0.move_to([X_(0), ym, 0], aligned_edge=DOWN)
        bn_ = always_redraw(lambda: Rectangle(width=0.16, height=hm, stroke_width=0, fill_color=SRC, fill_opacity=0.9)
                            .move_to([X_(1 / nt.get_value()), ym, 0], aligned_edge=DOWN))
        gap = always_redraw(lambda: Line([X_(0), ym - 0.62, 0], [X_(1 / nt.get_value()), ym - 0.62, 0], color=ACC,
                                         stroke_width=4))
        leg = VGroup(T("blue: mass 1 at 0", size=22, color=TGT), T("orange: mass 1 at 1/n", size=22, color=SRC))
        leg.arrange(RIGHT, buff=0.4).move_to([X_(0.5), 1.8, 0])
        nl = T("on the line, they can disagree", size=28, color=ACC).move_to([X_(0.5), 2.45, 0])

        def counters(n):
            fr_ = "1" if n == 1 else r"\tfrac{1}{" + str(n) + "}"
            return VGroup(T(f"n = {n}", size=30, color=ACC), M(r"W_1 = \tfrac1n = " + fr_, size=42, color=ACC))
        cnt = counters(1)
        cnt[0].move_to([3.6, 2.2, 0])
        cnt[1].move_to([3.6, 1.35, 0])
        w1n = T("→ 0: the mass barely moves", size=24, color=MUTED).move_to([3.6, 0.6, 0])
        tvn = M(r"\mathrm{TV} = 1 + 1 = " + num(D["tv_dirac"]), size=42, color=INK).move_to([3.6, -0.4, 0])
        tvn2 = T("for every n: the bars never overlap", size=24, color=MUTED).move_to([3.6, -1.15, 0])

        # the two tests of tv_dual, small: values -1 .. 1 drawn between y = -3.35 and -2.35
        def mini(cx):
            return lambda x, v: np.array([cx - 1.3 + 2.6 * x, -2.85 + 0.5 * v, 0.0])
        qj, ql = mini(-4.95), mini(-1.35)

        def jump_test():
            n = nt.get_value()
            h = 0.5 / n
            return VGroup(Line(qj(-0.05, -1), qj(h, -1), color=PHI, stroke_width=3),
                          DashedLine(qj(h, -1), qj(h, 1), color=PHI, stroke_width=1.5, dash_length=0.05),
                          Line(qj(h, 1), qj(1.05, 1), color=PHI, stroke_width=3),
                          Dot(qj(0, -1), radius=0.06, color=TGT), Dot(qj(1 / n, 1), radius=0.06, color=SRC))

        def slope_test():
            n = nt.get_value()
            return VGroup(Line(ql(-0.05, -0.55), ql(1.05, 0.55), color=PHI, stroke_width=3),
                          Dot(ql(0, -0.5), radius=0.06, color=TGT), Dot(ql(1 / n, 1 / n - 0.5), radius=0.06, color=SRC))
        jbox = VGroup(DashedLine(qj(-0.05, 1), qj(1.05, 1), color=DIM, stroke_width=1.5, dash_length=0.06),
                      DashedLine(qj(-0.05, -1), qj(1.05, -1), color=DIM, stroke_width=1.5, dash_length=0.06))
        jt_ = always_redraw(jump_test)
        st_ = always_redraw(slope_test)
        jtl = T("jumping test: differs by 2", size=20, color=PHI).move_to([-4.95, -1.95, 0])
        stl = T("slope-1 test: differs by 1/n", size=20, color=PHI).move_to([-1.35, -1.95, 0])
        dmg = VGroup(cnt, w1n, tvn, tvn2)
        self.say("tv_dirac")
        self.play(FadeOut(Group(*[m for m in self.mobjects if m is not head])), run_time=0.5)
        self.cap = None
        self.play(FadeIn(nl), FadeIn(line), FadeIn(b0), FadeIn(bn_), FadeIn(gap), FadeIn(leg), FadeIn(cnt[0]),
                  run_time=0.8)
        self.cue("W one is 1 over n")
        self.play(FadeIn(cnt[1]), FadeIn(st_), FadeIn(stl), run_time=0.6)
        for n in (2, 4):
            new = counters(n)
            new[0].move_to(cnt[0])
            new[1].move_to(cnt[1])
            self.play(nt.animate.set_value(n), Transform(cnt[0], new[0]), Transform(cnt[1], new[1]), run_time=0.8)
        self.cue("the mass barely")
        self.play(FadeIn(w1n), run_time=0.4)
        self.cue("The total variation")
        self.play(FadeIn(tvn), FadeIn(jbox), FadeIn(jt_), FadeIn(jtl), run_time=0.7)
        for n in (8, 16):
            if n == 16:
                self.cue("because the two masses")
            new = counters(n)
            new[0].move_to(cnt[0])
            new[1].move_to(cnt[1])
            anims = [FadeIn(tvn2)] if n == 16 else []
            self.play(nt.animate.set_value(n), Transform(cnt[0], new[0]), Transform(cnt[1], new[1]), *anims,
                      run_time=0.8)
        self.sync()

        mm = VGroup(T("TV: the masses place by place,", size=26, color=INK),
                    T("it ignores distances", size=26, color=INK),
                    T("W1: how far the mass must travel", size=26, color=ACC)).arrange(DOWN, buff=0.25,
                                                                                               aligned_edge=LEFT)
        mm[2].shift(0.3 * DOWN)
        mm.move_to([3.55, 0.2, 0])
        self.say("tv_meaning")
        self.play(FadeOut(dmg), run_time=0.5)
        self.play(FadeIn(mm[0]), FadeIn(mm[1]), run_time=0.6)
        self.cue("W one measures")
        self.play(FadeIn(mm[2]), run_time=0.6)
        self.sync()

        frame, items, box_ = recap_box(["distance as cost: the potentials are 1-Lipschitz",
                                        "for a 1-Lipschitz f, the c-transform is −f",
                                        "W1 = largest ∫ f dα − ∫ f dβ over 1-Lipschitz f",
                                        "unlike the total variation, W1 sees distances"],
                                       title="Recap of chapter 7")
        box_.move_to(0.2 * DOWN)
        self.play(FadeOut(Group(*[m for m in self.mobjects if m is not head])), run_time=0.6)
        self.play(FadeIn(frame), run_time=0.4)
        self.reveal("w1_recap", items)
        self.end()


# ================================================================== S25
PALE_SRC = interpolate_color(ManimColor(SRC), ManimColor(BG), 0.45)


def cloud(center, pts, scale, color, r=0.055):
    return VGroup(*[Dot([center[0] + scale * p[0], center[1] + scale * p[1], 0], radius=r, color=color) for p in pts])


def net_box(label, w=2.0, h=1.2, color=INK, size=40, tex=True):
    box = RoundedRectangle(width=w, height=h, corner_radius=0.15, color=color, stroke_width=3)
    t = M(label, size=size, color=color) if tex else T(label, size=size, color=color)
    return VGroup(box, t.move_to(box))


class S25_Generative(R2):
    def construct(self):
        head = chapter_card(self, 8, "Generative models and Wasserstein GANs", "gm_title",
                            header=("8.1", "Generative models"))
        rng = np.random.default_rng(3)
        z = np.clip(rng.normal(size=(40, 2)), -2.0, 2.0)
        noise = cloud([-5.4, 0.3], z, 0.3, MUTED, r=0.045)
        nl = T("noise z", size=24, color=MUTED).next_to(noise, DOWN, buff=0.3)
        nl2 = T("(a bell curve)", size=22, color=MUTED).next_to(nl, DOWN, buff=0.1)
        gen = net_box(r"T_\theta", w=2.0, h=1.3).move_to([-2.5, 0.3, 0])
        gen[1].shift(0.22 * UP)
        knobs = VGroup(*[VGroup(Circle(radius=0.11, color=MUTED, stroke_width=2),
                                Line([0, 0, 0], [0, 0.11, 0], color=INK, stroke_width=3)).move_to([-3.0 + 0.5 * i, -0.08, 0])
                         for i in range(3)])
        gl = T("generator", size=24).next_to(gen, UP, buff=0.2)
        gp = T("knobs: the parameters θ", size=22, color=MUTED).next_to(gen, DOWN, buff=0.2)
        a1 = Arrow([-4.4, 0.3, 0], [-3.6, 0.3, 0], buff=0, color=DIM, stroke_width=4, tip_length=0.18)
        a2 = Arrow([-1.4, 0.3, 0], [-0.6, 0.3, 0], buff=0, color=DIM, stroke_width=4, tip_length=0.18)
        tz = np.stack([0.5 * z[:, 0], 0.3 * z[:, 1] + 0.22 * z[:, 0] ** 2 - 0.35], 1)
        samp = cloud([0.9, 0.3], tz, 1.0, SRC)
        sl = T("samples T_θ(z)", size=24, color=SRC).move_to([0.9, 1.75, 0])
        at = M(r"\alpha_\theta", size=40, color=SRC).move_to([0.9, -1.5, 0])
        atl = T("their distribution", size=22, color=MUTED).next_to(at, DOWN, buff=0.12)
        self.say("gm_model")
        self.play(FadeIn(gen), FadeIn(gl), run_time=0.7)
        self.cue("its parameters")
        self.play(FadeIn(knobs), FadeIn(gp), run_time=0.5)
        self.cue("It turns random noise")
        self.play(LaggedStart(*[FadeIn(d) for d in noise], lag_ratio=0.02), FadeIn(nl), FadeIn(nl2), GrowArrow(a1),
                  run_time=1.0)
        self.cue("into a sample")
        self.play(GrowArrow(a2), LaggedStart(*[FadeIn(d) for d in samp], lag_ratio=0.02), FadeIn(sl), run_time=1.0)
        self.cue("Its outputs form")
        self.play(FadeIn(at), FadeIn(atl), run_time=0.6)
        tz2 = np.stack([0.42 * z[:, 0] + 0.1, 0.3 * z[:, 1] + 0.18 * z[:, 0] ** 2 - 0.45], 1)
        if self.remaining() > 1.3:
            self.play(Rotate(knobs[1][1], angle=-PI / 2, about_point=knobs[1][0].get_center()),
                      Transform(samp, cloud([0.9, 0.3], tz2, 1.0, SRC)), run_time=1.0)
        self.sync()

        ang = rng.uniform(0.2 * PI, 0.8 * PI, 25)
        rad = 1.0 + 0.08 * rng.normal(size=25)
        dat = np.stack([rad * np.cos(ang), rad * np.sin(ang) - 0.55], 1)
        data = cloud([4.6, 0.3], dat, 1.0, TGT)
        dl = T("data y_1, …, y_n", size=24, color=TGT).move_to([4.6, 1.75, 0])
        bt = M(r"\beta = \frac{1}{n}\sum_{j=1}^{n} \delta_{y_j}", size=38, color=TGT).move_to([4.6, -1.6, 0])
        self.say("gm_data")
        self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in data], lag_ratio=0.03), FadeIn(dl), run_time=1.0)
        self.cue("Putting mass")
        self.play(FadeIn(bt), run_time=0.7)
        self.sync()

        goal = T("training: choose θ so that α_θ is close to β", size=28, color=ACC).move_to([1.6, 2.6, 0])
        q = DoubleArrow([1.9, 0.3, 0], [3.5, 0.3, 0], buff=0, color=ACC, stroke_width=4, tip_length=0.18)
        ql = T("?", size=36, color=ACC, weight=BOLD).next_to(q, UP, buff=0.1)
        wd = T("which distance? It must be computable from samples of both", size=26).move_to([0, -3.1, 0])
        self.say("gm_goal")
        self.play(FadeIn(goal), run_time=0.6)
        self.cue("This needs")
        self.play(GrowFromCenter(q), FadeIn(ql), run_time=0.6)
        self.play(FadeIn(wd), run_time=0.6)
        self.sync()

        # maximum likelihood
        ml = [T("maximum likelihood:", size=28, color=ACC),
              M(r"\max_\theta\ \frac1n\sum_{j} \log p_\theta(y_j)", size=40),
              T("p_θ: the density of the model α_θ", size=22, color=MUTED),
              T("= minimising the Kullback–Leibler", size=26),
              T("divergence, a mismatch of data and model", size=24, color=MUTED),
              T("needs the density p_θ of α_θ", size=26, color=SRC),
              T("at each data point", size=26, color=SRC)]
        mlg = VGroup(*ml).arrange(DOWN, buff=0.24, aligned_edge=LEFT).move_to([-3.25, -0.15, 0])
        ml[1].shift(0.3 * RIGHT)
        bx = Rectangle(width=5.2, height=4.2, color=DIM, stroke_width=2).move_to([3.7, -0.3, 0])
        u = np.sort(rng.normal(size=60))
        thin = cloud([3.7, -0.3], np.stack([0.8 * u, 0.9 * np.sin(1.6 * u)], 1), 1.0, SRC, r=0.045)
        curve = VMobject(color=SRC, stroke_width=1.5, stroke_opacity=0.5).set_points_smoothly(
            [[3.7 + 0.8 * x, -0.3 + 0.9 * np.sin(1.6 * x), 0] for x in np.linspace(u.min(), u.max(), 40)])
        thl = T("few random numbers → a thin curve", size=22, color=MUTED).next_to(bx, UP, buff=0.12)
        nd = tag("no density", BAD, size=24).move_to([5.3, -2.0, 0])
        self.say("gm_kl")
        self.play(FadeOut(Group(*[m for m in self.mobjects if m is not head])), run_time=0.6)
        self.play(FadeIn(ml[0]), run_time=0.5)
        self.cue("by maximising the average")
        self.play(FadeIn(ml[1]), FadeIn(ml[2]), run_time=0.7)
        self.cue("This amounts")
        self.play(FadeIn(ml[3]), FadeIn(ml[4]), run_time=0.7)
        self.cue("it needs the density")
        self.play(FadeIn(ml[5]), FadeIn(ml[6]), run_time=0.6)
        self.cue("But a generator")
        self.play(FadeIn(bx), FadeIn(thl), Create(curve), LaggedStart(*[FadeIn(d) for d in thin], lag_ratio=0.02),
                  run_time=1.2)
        self.cue("with no density")
        self.play(FadeIn(nd, scale=1.1), run_time=0.5)
        self.sync()

        # the original GAN
        z2 = rng.normal(size=(18, 2))
        nz = cloud([-6.15, 0.6], np.clip(z2, -2.0, 2.0), 0.18, MUTED, r=0.035)
        g2 = net_box(r"T_\theta", w=1.5, h=1.0, size=34).move_to([-4.3, 0.6, 0])
        g2l = T("generator", size=22).next_to(g2, UP, buff=0.15)
        s2 = cloud([-2.0, 0.6], tz[:20] * 0.55, 1.0, SRC, r=0.045)
        d2 = cloud([-2.0, -1.55], (dat[:18] - [0, 0.0]) * 0.5, 1.0, TGT, r=0.045)
        s2l = T("generated", size=22, color=SRC).next_to(s2, UP, buff=0.2)
        d2l = T("real data", size=22, color=TGT).next_to(d2, DOWN, buff=0.2)
        disc = net_box("second network", w=3.0, h=1.0, size=24, tex=False).move_to([1.6, 0.0, 0])
        out = VGroup(T("real or", size=26, color=ACC), T("generated?", size=26, color=ACC)).arrange(
            DOWN, buff=0.12, aligned_edge=LEFT).next_to([3.65, 0.0, 0], RIGHT, buff=0.15)
        ar = VGroup(Arrow([-5.7, 0.6, 0], [-5.1, 0.6, 0], buff=0, color=DIM, stroke_width=3, tip_length=0.15),
                    Arrow([-3.5, 0.6, 0], [-2.8, 0.6, 0], buff=0, color=DIM, stroke_width=3, tip_length=0.15),
                    Arrow([-1.3, 0.55, 0], [0.05, 0.15, 0], buff=0, color=DIM, stroke_width=3, tip_length=0.15),
                    Arrow([-1.3, -1.45, 0], [0.05, -0.15, 0], buff=0, color=DIM, stroke_width=3, tip_length=0.15),
                    Arrow([3.15, 0.0, 0], [3.65, 0.0, 0], buff=0, color=DIM, stroke_width=3, tip_length=0.15))
        adv = tag("adversarial", ACC, size=24).move_to([1.6, 1.2, 0])
        jsg = VGroup(T("if the second network plays perfectly,", size=26, color=MUTED),
                     T("this game amounts to minimising the Jensen–Shannon divergence", size=26))
        jsg.arrange(DOWN, buff=0.18).move_to([0, -2.9, 0])
        self.say("gm_js")
        head = self.swap_header(head, "8.2", "Jensen–Shannon saturates")
        self.play(FadeOut(Group(*[m for m in self.mobjects if m is not head])), run_time=0.5)
        self.play(FadeIn(nz), FadeIn(g2), FadeIn(g2l), FadeIn(ar[0]), FadeIn(ar[1]), FadeIn(s2), FadeIn(s2l),
                  run_time=0.8)
        self.cue("against a second")
        self.play(FadeIn(disc), FadeIn(ar[2]), FadeIn(ar[3]), FadeIn(d2), FadeIn(d2l), run_time=0.8)
        self.cue("which tries")
        self.play(FadeIn(ar[4]), FadeIn(out), run_time=0.6)
        self.cue("When that second network")
        self.play(FadeIn(jsg[0]), run_time=0.5)
        self.cue("this adversarial")
        self.play(FadeIn(adv), run_time=0.5)
        self.cue("Jensen-Shannon")
        self.play(FadeIn(jsg[1]), run_time=0.6)
        self.sync()

        # definition
        PJ = Plane(-3.2, 3.4, 0, 0.62, -6.4, -0.7, -1.9, 1.6)
        xs = np.linspace(-3.2, 3.4, 200)
        pd, qd = gauss(xs, -0.9, 0.7), gauss(xs, 1.1, 0.8)
        pc = PJ.curve(xs, pd, color=SRC, sw=4)
        qc = PJ.curve(xs, qd, color=TGT, sw=4)
        mc = DashedVMobject(PJ.curve(xs, (pd + qd) / 2, color=MUTED, sw=3), num_dashes=40)
        base = PJ.hline(0, color=DIM)
        lbl = VGroup(T("p", size=28, color=SRC).move_to(PJ.p(-0.9, 0.62) + 0.1 * UP),
                     T("q", size=28, color=TGT).move_to(PJ.p(1.1, 0.55) + 0.1 * UP),
                     T("m, the average", size=24, color=MUTED).move_to(PJ.p(0.1, 0.0) + 0.55 * DOWN))
        jd = [M(r"m = \tfrac12\,(p + q)", size=38, color=MUTED),
              M(r"\mathrm{JS}(p, q) = \tfrac12\int p\,\log\frac{p}{m} \;+\; \tfrac12\int q\,\log\frac{q}{m}", size=38),
              M(r"p \le 2m \ \Rightarrow\ \log\frac{p}{m} \le \log 2", size=38),
              M(r"\Rightarrow\ \mathrm{JS} \le \log 2", size=40, color=ACC)]
        jdg = VGroup(*jd).arrange(DOWN, buff=0.4, aligned_edge=LEFT).move_to([3.3, 0.1, 0])
        fit(jdg, 6.9)
        self.say("gm_js_def")
        self.play(FadeOut(Group(*[m for m in self.mobjects if m is not head])), run_time=0.5)
        self.play(Create(base), Create(pc), Create(qc), FadeIn(lbl[0]), FadeIn(lbl[1]), run_time=1.0)
        self.cue("Let m be")
        self.play(Create(mc), FadeIn(lbl[2]), FadeIn(jd[0]), run_time=0.8)
        self.cue("Average the logarithm")
        self.play(FadeIn(jd[1]), run_time=0.8)
        self.cue("Since a density")
        self.play(FadeIn(jd[2]), run_time=0.6)
        self.cue("and so is the divergence")
        self.play(FadeIn(jd[3]), run_time=0.5)
        self.sync()

        # two blocks
        log2 = D["js_log2"]
        PB = Plane(-0.2, 2.7, 0, 1, -6.4, -0.7, -1.3, 0.0)
        yb, Hb = -1.3, 1.3
        tt = ValueTracker(0.4)
        bax = VGroup(PB.hline(yb, color=DIM))
        for tk in (0, 1, 2):
            bax.add(Line(PB.p(tk, yb) + 0.07 * UP, PB.p(tk, yb) + 0.07 * DOWN, color=DIM, stroke_width=2))
            bax.add(T(str(tk), size=22, color=MUTED).next_to(PB.p(tk, yb), DOWN, buff=0.15))
        qb = Rectangle(width=PB.sx(1), height=Hb, color=TGT, fill_color=TGT, fill_opacity=0.25, stroke_width=3)
        qb.move_to(PB.p(0, yb), aligned_edge=DL)

        def pblock():
            t = tt.get_value()
            r = Rectangle(width=PB.sx(1), height=Hb, color=SRC, fill_color=SRC, fill_opacity=0.25, stroke_width=3)
            r.move_to(PB.p(t, yb), aligned_edge=DL)
            lo0, hi0 = 0.0, min(t, 1.0)
            lo1, hi1 = max(1.0, t), 1.0 + t
            sh = VGroup(Rectangle(width=PB.sx(hi0 - lo0), height=Hb, stroke_width=0, fill_color=ACC,
                                  fill_opacity=0.4).move_to(PB.p(lo0, yb), aligned_edge=DL),
                        Rectangle(width=PB.sx(hi1 - lo1), height=Hb, stroke_width=0, fill_color=ACC,
                                  fill_opacity=0.4).move_to(PB.p(lo1, yb), aligned_edge=DL))
            tm = VGroup(Line(PB.p(t, yb) + 0.2 * DOWN, PB.p(t, yb) + 0.5 * DOWN, color=SRC, stroke_width=3),
                        T("t", size=24, color=SRC).next_to(PB.p(t, yb) + 0.5 * DOWN, DOWN, buff=0.08))
            return VGroup(sh, r, tm)
        pb = always_redraw(pblock)
        legb = VGroup(T("q: uniform on [0, 1]", size=24, color=TGT),
                      T("p: uniform on [t, 1 + t]", size=24, color=SRC)).arrange(DOWN, buff=0.15, aligned_edge=LEFT)
        legb.move_to([-3.6, 1.85, 0])
        halves = VGroup(T("½ t log 2", size=22, color=ACC).move_to(PB.p(0.2, yb) + (Hb + 0.3) * UP),
                        T("½ t log 2", size=22, color=ACC).move_to(PB.p(1.2, yb) + (Hb + 0.3) * UP))
        sat = [T("overlap: the densities agree, contribute 0", size=24),
               T("each part without overlap: ½ · t · log 2", size=24, color=ACC),
               M(r"\mathrm{JS} = t\,\log 2 \qquad (t \le 1)", size=38, color=ACC),
               M(r"\mathrm{JS} = \log 2 \qquad (t \ge 1)", size=38)]
        satg = VGroup(*sat).arrange(DOWN, buff=0.32, aligned_edge=LEFT).move_to([3.5, 1.0, 0])
        cnt = always_redraw(lambda: T(f"t = {tt.get_value():.2f}    JS = {min(tt.get_value(), 1) * log2:.2f}",
                                      size=26, color=INK).move_to([3.5, -1.4, 0]))
        self.say("gm_saturate")
        self.play(FadeOut(Group(*[m for m in self.mobjects if m is not head])), run_time=0.5)
        self.play(FadeIn(bax), FadeIn(qb), FadeIn(pb), FadeIn(legb), FadeIn(cnt), run_time=0.8)
        self.cue("Where they overlap")
        self.play(FadeIn(sat[0]), run_time=0.5)
        self.cue("Each of the two parts")
        self.play(FadeIn(halves), FadeIn(sat[1]), run_time=0.6)
        self.cue("So Jensen-Shannon equals")
        self.play(FadeIn(sat[2]), run_time=0.6)
        self.play(FadeOut(halves), tt.animate.set_value(1.0), run_time=1.6, rate_func=linear)
        self.cue("After that")
        self.play(FadeIn(sat[3]), tt.animate.set_value(1.5), run_time=1.4, rate_func=linear)
        self.sync()

        # JS against W1, as curves
        Qp = Plane(0, 2, 0, 2.1, 1.0, 5.9, -2.9, 1.3)
        qax = plot_axes(Qp, xticks=(0, 1, 2), yticks=(1, 2), xlabel="t")
        l2t = VGroup(Line(Qp.p(0, log2) + 0.06 * LEFT, Qp.p(0, log2) + 0.06 * RIGHT, color=DIM, stroke_width=2),
                     T("log 2", size=22, color=MUTED).next_to(Qp.p(0, log2), LEFT, buff=0.12))
        jsc = Qp.curve(np.array(D["js_t"]), np.array(D["js_curve"]), color=INK, sw=4)
        w1c = Line(Qp.p(0, 0), Qp.p(2, 2), color=ACC, stroke_width=5)
        jsl = T("JS: flat", size=24, color=INK).next_to(Qp.p(1.6, log2), DOWN, buff=0.15)
        w1l = T("W1 = t", size=24, color=ACC).next_to(Qp.p(1.55, 1.55), LEFT, buff=0.25)
        dj = always_redraw(lambda: Dot(Qp.p(tt.get_value(), min(tt.get_value(), 1) * log2), radius=0.09, color=INK))
        dw = always_redraw(lambda: Dot(Qp.p(tt.get_value(), tt.get_value()), radius=0.09, color=ACC))
        nodir = T("moving closer does not change it", size=24, color=MUTED).move_to([3.5, 2.3, 0])
        self.say("gm_flat")
        self.play(FadeOut(satg), FadeOut(cnt), run_time=0.5)
        self.play(FadeIn(qax), FadeIn(l2t), Create(jsc), FadeIn(jsl), FadeIn(dj), run_time=1.0)
        self.play(tt.animate.set_value(1.05), FadeIn(nodir), run_time=1.6)
        self.cue("W one, in contrast")
        self.play(Create(w1c), FadeIn(w1l), FadeIn(dw), run_time=0.8)
        self.play(tt.animate.set_value(0.3), run_time=max(min(self.remaining() - 0.8, 2.5), 0.8))
        self.sync()

        # two point masses
        PD = Plane(-0.2, 1.4, 0, 1, -6.2, -1.0, -1.3, 0.0)
        dax = PD.hline(-1.3, color=DIM)
        m0 = atom(PD, 0, -1.3, 1.3, color=TGT, width=0.14)
        m1 = atom(PD, 0.9, -1.3, 1.3, color=SRC, width=0.14)
        tl = VGroup(Line(PD.p(0, -1.3) + 0.3 * DOWN, PD.p(0.9, -1.3) + 0.3 * DOWN, color=ACC, stroke_width=3),
                    T("t", size=24, color=ACC).next_to(PD.p(0.45, -1.3) + 0.3 * DOWN, DOWN, buff=0.1))
        dd = VGroup(M(r"\mathrm{JS} = \log 2 \ \ \text{for any } t \ne 0", size=36, color=INK),
                    M(r"W_1 = |t|", size=36, color=ACC)).arrange(DOWN, buff=0.3).move_to([-3.6, 1.4, 0])
        self.say("gm_dirac")
        self.play(FadeOut(VGroup(bax, qb, pb, legb)), run_time=0.5)
        self.play(FadeIn(dax), FadeIn(m0), FadeIn(m1), FadeIn(tl), run_time=0.7)
        self.cue("Jensen-Shannon is")
        self.play(FadeIn(dd[0]), run_time=0.5)
        self.cue("while W one")
        self.play(FadeIn(dd[1]), run_time=0.5)
        self.end()


# ================================================================== S26
TOY = Plane(-2.35, 1.65, -2.2, 1.35, -6.5, -0.5, -3.35, 1.975)
TOY_DATA, TOY_GENS, TOY_CRIT, TOY_W1 = CRIT["data"], CRIT["gens"], CRIT["crit"], CRIT["W1"]
PHI_RAMP = [(0.0, "#141024"), (0.55, "#5B3F9A"), (1.0, "#E3D6FF")]


def critic_field(k, nx=240, ny=213):
    """The critic of step k extended to the plane: the smallest function with slope at most 1 and the LP values,
    F(x) = max_l (f_l - |x - z_l|). Returns (xs, ys, F) with F[iy, ix] (iy = 0 at the top)."""
    Z = np.vstack([TOY_DATA, TOY_GENS[k]])
    fz = TOY_CRIT[k]
    xs = np.linspace(TOY.x0, TOY.x1, nx)
    ys = np.linspace(TOY.y1, TOY.y0, ny)
    X, Y = np.meshgrid(xs, ys)
    P = np.stack([X.ravel(), Y.ravel()], 1)
    F = (fz[None, :] - np.linalg.norm(P[:, None, :] - Z[None], axis=-1)).max(1).reshape(ny, nx)
    return xs, ys, F


def critic_image(k, spacing=0.3):
    """The critic as a purple height map (dark = low, bright = high) with contour lines every `spacing`."""
    _, _, F = critic_field(k)
    lo, hi = F.min(), F.max()
    return _height_image(F, lo, hi, spacing)


def phi_colour(x):
    """The purple ramp at heights x in [0, 1] (array), as RGB 0..255."""
    xs_ = np.array([s for s, _ in PHI_RAMP])
    cols = np.array([rgb_of(c) for _, c in PHI_RAMP])
    return np.stack([np.interp(x, xs_, cols[:, c]) for c in range(3)], -1)


def _height_image(F, lo, hi, spacing):
    rgb = phi_colour((F - lo) / (hi - lo))
    ph = (F / spacing) % 1.0
    line = (ph < 0.07) | (ph > 0.93)
    rgb[line] = 0.55 * rgb[line] + 0.45 * rgb_of(INK)
    img = ImageMobject(rgb.astype(np.uint8))
    img.width = TOY.R - TOY.L
    img.move_to([(TOY.L + TOY.R) / 2, (TOY.B + TOY.T) / 2, 0])
    return img


def toy_dots(P, color, r=0.065):
    return VGroup(*[Circle(radius=r, color=BG, stroke_width=1.5, fill_color=color, fill_opacity=1).move_to(TOY.p(*p))
                    for p in P])


def partners(k=0):
    """For each generated point, its partner in the optimal plan: the data point on the ray of its step."""
    g0, g1 = TOY_GENS[k], TOY_GENS[k + 1]
    out = []
    for a, b in zip(g0, g1):
        d = (b - a) / np.linalg.norm(b - a)
        v = TOY_DATA - a
        cosang = (v @ d) / np.linalg.norm(v, axis=1)
        out.append(int(np.argmax(cosang)))
    return np.array(out)


class S26_WGAN(R2):
    def construct(self):
        head = self.section("8.3", "Wasserstein GANs")
        loss = MathTex(r"\min_\theta\ \max_{f\ 1\text{-Lipschitz}}\ ", r"\text{mean}_j\, f(y_j)", r"\;-\;",
                       r"\text{mean}_k\, f\big(T_\theta(z_k)\big)", font_size=44)
        loss[1].set_color(TGT)
        loss[3].set_color(SRC)
        loss.move_to([0, 1.0, 0])
        b1 = Brace(loss[1], DOWN, color=TGT, buff=0.12)
        b3 = Brace(loss[3], DOWN, color=SRC, buff=0.12)
        l1 = T("on the data", size=24, color=TGT).next_to(b1, DOWN, buff=0.1)
        l3 = T("on the generated samples", size=24, color=SRC).next_to(b3, DOWN, buff=0.1)
        tg = tag("the loss: W1, through its dual formula", ACC, size=24).move_to([0, 2.4, 0])
        sw = T("replacing f by −f swaps the two terms: the order does not matter", size=24, color=MUTED)
        sw.move_to([0, -1.6, 0])
        self.say("wg_loss")
        self.play(FadeIn(head), FadeIn(tg), run_time=0.6)
        self.cue("It minimises")
        self.play(Write(loss), run_time=1.6)
        self.cue("of the average of f on the data")
        self.play(GrowFromCenter(b1), FadeIn(l1), run_time=0.6)
        self.cue("minus the average")
        self.play(GrowFromCenter(b3), FadeIn(l3), run_time=0.6)
        self.cue("The data come first")
        self.play(FadeIn(sw), run_time=0.6)
        self.sync()

        # the critic, in one dimension
        PC = Plane(-3, 3, -1.6, 1.6, -3.4, 3.4, -3.5, -0.9)
        cx = np.linspace(-3, 3, 61)
        crit1 = PC.curve(cx, np.clip(cx, -1.3, 1.3), color=PHI, sw=5)
        cax = PC.hline(-1.6, color=DIM)
        rng = np.random.default_rng(8)
        go = VGroup(*[Dot(PC.p(x, -1.6), radius=0.07, color=SRC) for x in rng.uniform(-2.8, -1.5, 7)])
        do = VGroup(*[Dot(PC.p(x, -1.6), radius=0.07, color=TGT) for x in rng.uniform(1.5, 2.8, 7)])
        lo = T("low on the samples", size=22, color=SRC).move_to(PC.p(-2.15, -1.3) + 0.5 * UP)
        hi = T("high on the data", size=22, color=TGT).move_to(PC.p(2.15, 1.3) + 0.35 * DOWN + 0.0 * UP)
        hi.next_to(PC.p(2.15, 1.3), DOWN, buff=0.3)
        slp = T("slope ≤ 1", size=22, color=PHI).next_to(PC.p(0, 0), RIGHT, buff=0.35)
        ck = tag("the critic f = a Kantorovich potential", PHI, size=24).move_to([0, -0.15, 0])
        self.say("wg_critic")
        self.play(FadeOut(VGroup(b1, b3, l1, l3, sw, tg)), loss.animate.move_to([0, 2.2, 0]), run_time=0.6)
        self.play(FadeIn(ck), run_time=0.5)
        self.cue("it gives high")
        self.play(FadeIn(cax), FadeIn(go), FadeIn(do), Create(crit1), FadeIn(lo), FadeIn(hi), run_time=1.0)
        self.cue("with a slope")
        self.play(FadeIn(slp), run_time=0.5)
        self.sync()

        # alternating training
        cb = net_box("critic: a few steps", w=4.2, h=1.1, size=26, tex=False, color=PHI).move_to([-3.3, 0.2, 0])
        gb = net_box("generator: one step", w=4.2, h=1.1, size=26, tex=False, color=SRC).move_to([3.3, 0.2, 0])
        cbl = T("widen the gap (max over f)", size=24, color=PHI).next_to(cb, DOWN, buff=0.2)
        gbl = T("shrink the gap (min over θ)", size=24, color=SRC).next_to(gb, DOWN, buff=0.2)
        top = CurvedArrow(cb.get_top() + 0.1 * UP, gb.get_top() + 0.1 * UP, angle=-PI / 4, color=MUTED, stroke_width=3)
        bot = CurvedArrow(gbl.get_bottom() + 0.15 * DOWN, cbl.get_bottom() + 0.15 * DOWN, angle=-PI / 4, color=MUTED,
                          stroke_width=3)
        up = T("each generated sample moves up the slope of the critic", size=26, color=ACC).move_to([0, -3.1, 0])
        self.say("wg_alt")
        self.play(FadeOut(VGroup(crit1, cax, go, do, lo, hi, slp, ck)), run_time=0.5)
        self.cue("A few steps")
        self.play(FadeIn(cb), FadeIn(cbl), run_time=0.6)
        self.cue("Then one step")
        self.play(Create(top), FadeIn(gb), FadeIn(gbl), run_time=0.7)
        self.play(Create(bot), run_time=0.5)
        self.cue("each generated sample")
        self.play(FadeIn(up), run_time=0.6)
        self.sync()

        # the toy in the plane
        dts = toy_dots(TOY_DATA, TGT)
        gns = toy_dots(TOY_GENS[0], SRC)
        frame_ = Rectangle(width=TOY.R - TOY.L, height=TOY.T - TOY.B, color=DIM, stroke_width=2)
        frame_.move_to([(TOY.L + TOY.R) / 2, (TOY.B + TOY.T) / 2, 0])
        Z0 = np.vstack([TOY_DATA, TOY_GENS[0]])
        F0 = critic_field(0)[2]
        hc = phi_colour((TOY_CRIT[0] - F0.min()) / (F0.max() - F0.min()))
        halos = VGroup(*[Circle(radius=0.17, stroke_width=0, fill_opacity=1, fill_color=rgb_to_color(c / 255))
                         .move_to(TOY.p(*z)) for z, c in zip(Z0, hc)])
        img0 = critic_image(0)
        tx = [T("30 data points on an arc", size=24, color=TGT),
              T("30 generated points, far away", size=24, color=SRC),
              T("the critic, exactly: a linear program", size=24, color=PHI),
              T("gives its values f_k at the 60 points z_k,", size=24, color=PHI),
              T("every difference ≤ the distance", size=24, color=PHI),
              T("in between: the smallest function with", size=24),
              T("slope ≤ 1 through these values =", size=24),
              M(r"F(x) = \max_k\ \big(f_k - |x - z_k|\big)", size=34, color=PHI)]
        txg = VGroup(*tx).arrange(DOWN, buff=0.18, aligned_edge=LEFT).move_to([3.4, -0.65, 0])
        tx[7].shift(0.3 * RIGHT)
        hl_ = T("halos: the critic's values (dark = low)", size=22, color=MUTED).move_to([-3.5, 2.4, 0])
        w1c = T(f"W1 = {f2(TOY_W1[0])}", size=30, color=ACC).move_to([3.4, 2.55, 0])
        self.say("wg_toy")
        self.play(FadeOut(VGroup(cb, gb, cbl, gbl, top, bot, up, loss)), run_time=0.6)
        self.play(FadeIn(frame_), run_time=0.3)
        self.cue("Thirty data points")
        self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in dts], lag_ratio=0.03), FadeIn(tx[0]), run_time=1.0)
        self.cue("Thirty generated")
        self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in gns], lag_ratio=0.03), FadeIn(tx[1]), run_time=1.0)
        self.cue("Here the critic")
        self.play(FadeIn(tx[2]), FadeIn(w1c), run_time=0.6)
        self.cue("a linear program finds")
        self.add(halos)
        self.bring_to_front(dts, gns)
        self.play(FadeIn(halos), FadeIn(hl_), FadeIn(tx[3]), FadeIn(tx[4]), run_time=0.8)
        self.cue("Between them")
        self.add(img0)
        self.bring_to_front(halos, dts, gns)
        self.play(FadeIn(img0), FadeIn(tx[5]), FadeIn(tx[6]), FadeIn(tx[7]), run_time=1.0)
        self.play(FadeOut(halos), FadeOut(hl_), run_time=0.5)
        self.sync()

        # contacts: each generated point and its partner; uphill = toward the partner
        part = partners(0)
        segs = VGroup(*[Line(TOY.p(*g), TOY.p(*TOY_DATA[part[k_]]), color=PLAN, stroke_width=2.5, stroke_opacity=0.8)
                        for k_, g in enumerate(TOY_GENS[0])])
        k0 = int(np.argmax(np.linalg.norm(TOY_DATA[part] - TOY_GENS[0], axis=1)))
        seg0 = Line(TOY.p(*TOY_GENS[0][k0]), TOY.p(*TOY_DATA[part[k0]]), color=PLAN, stroke_width=6)
        arrows = VGroup()
        for k_, g in enumerate(TOY_GENS[0]):
            d = TOY_DATA[part[k_]] - g
            d = d / np.linalg.norm(d)
            arrows.add(Arrow(TOY.p(*g), TOY.p(*(g + 0.55 * d)), buff=0.05, color=ACC, stroke_width=4,
                             tip_length=0.13, max_tip_length_to_length_ratio=0.35))
        cr = [T("low around the generated points,", size=24, color=PHI),
              T("high on the data", size=24, color=PHI),
              T("contact: a generated point and its", size=24, color=PLAN),
              T("partner; values differ by the distance", size=24, color=PLAN),
              T("along the green segment: slope exactly 1", size=24, color=PLAN),
              T("uphill = straight at the partner", size=24, color=ACC)]
        crg = VGroup(*cr).arrange(DOWN, buff=0.2, aligned_edge=LEFT).move_to([3.4, -0.4, 0])
        self.say("wg_toy_critic")
        self.play(FadeOut(txg), run_time=0.5)
        self.play(FadeIn(cr[0]), FadeIn(cr[1]), run_time=0.6)
        self.cue("A generated point and its partner")
        self.add(segs)
        self.bring_to_front(dts, gns)
        self.play(Create(segs), FadeIn(cr[2]), FadeIn(cr[3]), run_time=1.0)
        self.cue("rises at slope exactly 1")
        self.add(seg0)
        self.bring_to_front(dts, gns)
        self.play(Create(seg0), FadeIn(cr[4]), run_time=0.7)
        self.cue("So, at the generated point")
        self.play(LaggedStart(*[GrowArrow(a) for a in arrows], lag_ratio=0.03), FadeIn(cr[5]), run_time=1.2)
        self.sync()

        # the steps
        hist = VGroup(T(f"step 0:  W1 = {f2(TOY_W1[0])}", size=24, color=ACC))
        hist.move_to([2.9, 1.75, 0], aligned_edge=LEFT)
        st = T("each step: 0.45 straight toward the partner", size=24, color=PLAN).move_to([3.4, 2.55, 0])
        nts = [T("cost − 0.45 and bill − 0.45: W1 − 0.45", size=22, color=ACC),
               T("closer than 0.45: a point lands on its partner,", size=22, color=MUTED),
               T("so the later drops are smaller", size=22, color=MUTED)]
        ntg = VGroup(*nts).arrange(DOWN, buff=0.14, aligned_edge=LEFT).move_to([3.4, -2.2, 0])
        nts[1].shift(0.12 * DOWN)
        nts[2].shift(0.12 * DOWN)
        self.say("wg_toy_steps")
        self.play(FadeOut(crg), FadeOut(segs), FadeOut(seg0), FadeOut(w1c), run_time=0.5)
        self.play(FadeIn(st), FadeIn(hist), run_time=0.5)
        self.cue("The plan's cost")
        self.play(FadeIn(nts[0]), run_time=0.5)
        state = {"cur": img0}

        def step(s_, dur):
            t0 = self.renderer.time
            new = critic_image(s_ + 1)
            row = T(f"step {s_ + 1}:  W1 = {f2(TOY_W1[s_ + 1])}", size=24, color=ACC)
            row.next_to(hist[-1], DOWN, buff=0.16, aligned_edge=LEFT)
            hist.add(row)
            anims = [Transform(gns, toy_dots(TOY_GENS[s_ + 1], SRC)), FadeIn(row)]
            if s_ == 0:
                anims.append(FadeOut(arrows))
            self.play(*anims, run_time=min(0.7, dur * 0.5))
            self.add(new)
            self.remove(state["cur"])
            self.bring_to_front(dts, gns)
            state["cur"] = new
            self.wait(max(dur - (self.renderer.time - t0), 0.02))
        self.cue("from 2.53")
        d1 = max((self.tcue("A point closer") - self.renderer.time) / 3, 0.7)
        for s_ in range(3):
            step(s_, d1)
        self.cue("A point closer")
        self.play(FadeIn(nts[1]), FadeIn(nts[2]), run_time=0.5)
        self.cue("W one goes on to")
        d2 = max((self.tcue("and keeps falling") - self.renderer.time) / 3, 0.7)
        for s_ in range(3, 6):
            step(s_, d2)
        self.sync()

        # weight clipping
        layers = [3, 4, 4, 1]
        nodes = []
        for i, n in enumerate(layers):
            col = VGroup(*[Circle(radius=0.16, color=PHI, stroke_width=2, fill_color=BG, fill_opacity=1)
                           .move_to([-5.8 + 1.25 * i, 0.3 + 0.75 * (j - (n - 1) / 2), 0]) for j in range(n)])
            nodes.append(col)
        edges = VGroup(*[Line(a.get_center(), b.get_center(), color=DIM, stroke_width=1.5)
                         for i in range(3) for a in nodes[i] for b in nodes[i + 1]])
        netl = T("the critic, a network", size=24, color=PHI).move_to([-3.9, 2.2, 0])
        ws = np.array([-1.6, -0.9, -0.3, 0.2, 0.6, 1.4, 1.9])
        cl = 0.8
        NL = Plane(-2, 2, 0, 1, -5.9, -1.9, 0, 1)
        nline = VGroup(NL.hline(0, color=DIM), *[VGroup(
            Line(NL.p(x, 0) + 0.08 * UP, NL.p(x, 0) + 0.08 * DOWN, color=ACC, stroke_width=3),
            T(lb, size=22, color=ACC).next_to(NL.p(x, 0), DOWN, buff=0.15)) for x, lb in ((-cl, "−c"), (cl, "c"))])
        nline.shift(2.2 * DOWN)
        wdots = VGroup(*[Dot(NL.p(w, 0) + 2.2 * DOWN, radius=0.08, color=INK) for w in ws])
        wl = T("the weights", size=22, color=MUTED).next_to(nline, UP, buff=0.35)
        cp = [M(r"w \;\leftarrow\; \text{clip}(w, -c, c)", size=40),
              T("every weight kept in a small interval", size=24),
              T("the slope bound depends on the", size=24, color=MUTED),
              T("architecture, and it is not 1", size=24, color=MUTED)]
        cpg = VGroup(*cp).arrange(DOWN, buff=0.28, aligned_edge=LEFT).move_to([3.4, 0.6, 0])
        prox = tag("a proxy (course book, Remark 7.26)", ACC, size=24).move_to([3.4, -1.5, 0])
        keep_ = T("hard part: keep the critic 1-Lipschitz", size=28, color=ACC).move_to([0, 2.95, 0]).set_x(2.6)
        self.say("wg_clip")
        self.play(FadeOut(Group(*[m for m in self.mobjects if m is not head])), run_time=0.6)
        self.play(FadeIn(keep_), run_time=0.5)
        self.cue("The original method")
        self.play(FadeIn(edges), FadeIn(VGroup(*nodes)), FadeIn(netl), FadeIn(cp[0]), FadeIn(cp[1]), run_time=0.8)
        self.play(FadeIn(nline), FadeIn(wdots), FadeIn(wl), run_time=0.5)
        self.play(*[d.animate.move_to(NL.p(float(np.clip(w, -cl, cl)), 0) + 2.2 * DOWN) for d, w in zip(wdots, ws)],
                  run_time=0.8)
        self.cue("The course book")
        self.play(FadeIn(prox), run_time=0.5)
        self.cue("the resulting slope")
        self.play(FadeIn(cp[2]), FadeIn(cp[3]), run_time=0.6)
        self.sync()

        # gradient penalty
        A_, B_ = np.array([-5.6, -1.4, 0]), np.array([-1.6, 1.0, 0])
        segp = Line(A_, B_, color=DIM, stroke_width=3)
        pa = Dot(A_, radius=0.12, color=SRC)
        pb = Dot(B_, radius=0.12, color=TGT)
        pal = T("generated sample", size=22, color=SRC).next_to(pa, DOWN, buff=0.15)
        pbl = T("data point", size=22, color=TGT).next_to(pb, UP, buff=0.15)
        hx = [A_ + s * (B_ - A_) for s in (0.3, 0.55, 0.78)]
        hdots = VGroup(*[Dot(p, radius=0.09, color=ACC) for p in hx])
        grad = Arrow(hx[1], hx[1] + 0.9 * np.array([0.5, 0.86, 0]), buff=0, color=PHI, stroke_width=4, tip_length=0.15)
        gl = M(r"\nabla f(\hat x)", size=32, color=PHI).next_to(grad.get_end(), UP, buff=0.1)
        hxl = M(r"\hat x", size=32, color=ACC).next_to(hx[1], DR, buff=0.08)
        gp = [M(r"+\ \lambda\,\big(\,|\nabla f(\hat x)| - 1\big)^2", size=44, color=ACC),
              T("added to the critic's objective", size=24, color=MUTED),
              T("|∇f|: the length of the gradient,", size=24, color=PHI),
              T("the steepest slope", size=24, color=PHI),
              T("λ: a weight chosen by the user", size=24),
              T("x̂: random points between data and samples", size=24, color=ACC)]
        gpg = VGroup(*gp).arrange(DOWN, buff=0.24, aligned_edge=LEFT).move_to([3.3, 0.1, 0])
        gpt = tag("gradient penalty", ACC, size=24).next_to(gpg, DOWN, buff=0.35)
        self.say("wg_gp")
        self.play(FadeOut(VGroup(edges, *nodes, netl, nline, wdots, wl, cpg, prox, keep_)), run_time=0.6)
        self.play(FadeIn(gp[0]), FadeIn(gp[1]), FadeIn(gpt), run_time=0.8)
        self.cue("The length")
        self.play(FadeIn(gp[2]), FadeIn(gp[3]), run_time=0.6)
        self.cue("The penalty is lambda")
        self.play(FadeIn(gp[4]), run_time=0.5)
        self.cue("at random points")
        self.play(FadeIn(segp), FadeIn(pa), FadeIn(pb), FadeIn(pal), FadeIn(pbl), FadeIn(gp[5]), run_time=0.7)
        self.play(LaggedStart(*[FadeIn(d, scale=1.5) for d in hdots], lag_ratio=0.3), FadeIn(hxl), run_time=0.8)
        self.play(GrowArrow(grad), FadeIn(gl), run_time=0.5)
        self.sync()

        cv = VGroup(T("the critic: a network trained for a few steps", size=28),
                    T("so the loss only approximates W1", size=28)).arrange(DOWN, buff=0.2).move_to([0, 0.4, 0])
        self.say("wg_caveat")
        self.play(FadeOut(Group(*[m for m in self.mobjects if m is not head])), run_time=0.6)
        self.play(FadeIn(cv), run_time=0.6)
        self.cue("What the theory")
        self.caption("loss ≈ W1;  the target is a Kantorovich potential", color=ACC)
        self.sync()

        frame, items, box = recap_box(["a generator turns noise into samples",
                                       "maximum likelihood needs a density",
                                       "Jensen–Shannon: log 2 once apart, so no direction",
                                       "W1 shrinks with the distance",
                                       "WGAN: a 1-Lipschitz critic, a Kantorovich potential; move uphill"])
        box.move_to(0.2 * DOWN)
        self.play(FadeOut(Group(*[m for m in self.mobjects if m is not head])), run_time=0.6)
        self.cap = None
        self.play(FadeIn(frame), run_time=0.4)
        self.reveal("wg_recap", items)
        self.end()


# ================================================================== S27
def icon(k):
    """Small pictures of the chapters for the summary."""
    if k == 0:      # a bill meets a cost on a number line
        return VGroup(Line([-0.55, 0, 0], [0.55, 0, 0], color=DIM, stroke_width=2),
                      Line([-0.55, 0, 0], [0, 0, 0], color=ACC, stroke_width=6),
                      Line([0, 0, 0], [0.55, 0, 0], color=PLAN, stroke_width=6),
                      Dot([0, 0, 0], radius=0.08, color=INK))
    if k == 1:      # a slack curve touching zero where the mass travels
        xs = np.linspace(-0.55, 0.55, 30)
        return VGroup(Line([-0.6, -0.25, 0], [0.6, -0.25, 0], color=DIM, stroke_width=2),
                      VMobject(color=COST, stroke_width=3).set_points_smoothly([[x, -0.25 + 1.6 * x * x, 0] for x in xs]),
                      Dot([0, -0.25, 0], radius=0.08, color=PLAN))
    if k == 2:      # a lower envelope of V curves
        cs = [(-0.35, 0.1), (0.05, -0.05), (0.4, 0.12)]
        g = VGroup(*[VMobject(color=COST, stroke_width=2).set_points_as_corners(
            [[c - 0.3, h + 0.3, 0], [c, h, 0], [c + 0.3, h + 0.3, 0]]) for c, h in cs])
        xs = np.linspace(-0.6, 0.65, 60)
        env = np.min([[h + abs(x - c) for x in xs] for c, h in cs], axis=0)
        g.add(VMobject(color=TGT, stroke_width=4).set_points_as_corners([[x, e - 0.15, 0] for x, e in zip(xs, env)]))
        return g.move_to(ORIGIN)
    if k == 3:      # a convex bowl and its gradient
        xs = np.linspace(-0.55, 0.55, 30)
        return VGroup(VMobject(color=PHI, stroke_width=4).set_points_smoothly([[x, 1.2 * x * x - 0.25, 0] for x in xs]),
                      Arrow([0.3, 1.2 * 0.09 - 0.25, 0], [0.62, 1.2 * 0.09 - 0.25 + 0.23, 0], buff=0, color=ACC,
                            stroke_width=3, tip_length=0.1))
    if k == 4:      # Laguerre cells
        img = cell_image(CELLS["lab40"], 0.85, walls=True)
        return Group(img, Square(0.85, color=DIM, stroke_width=1.5))
    # two blocks and a tent between them
    return VGroup(Rectangle(width=0.4, height=0.3, stroke_width=0, fill_color=TGT, fill_opacity=0.8).move_to([-0.4, -0.25, 0]),
                  Rectangle(width=0.4, height=0.3, stroke_width=0, fill_color=SRC, fill_opacity=0.8).move_to([0.4, -0.25, 0]),
                  VMobject(color=PHI, stroke_width=4).set_points_as_corners([[-0.65, 0.05, 0], [0, 0.38, 0], [0.65, 0.05, 0]]))


class S27_Summary(R2):
    def construct(self):
        g = VGroup(T("Summary of Lecture 4", size=30, weight=BOLD))
        g.to_corner(UL, buff=0.45)
        line = Line(g.get_left(), g.get_left() + 3.2 * RIGHT, color=ACC, stroke_width=2)
        line.next_to(g, DOWN, buff=0.12, aligned_edge=LEFT)
        head = VGroup(g, line)
        texts = ["every transport problem has a dual: min cost = max bill",
                 "complementary slackness: mass only where the slack is 0",
                 "the c-transform: the best answer; one potential is enough",
                 "squared distance: Legendre transform, map T = ∇φ (Brenier)",
                 "finitely many target points: balance the Laguerre cells",
                 "W1: 1-Lipschitz duals; it sees distances (unlike TV, JS)"]
        cols = [INK, INK, INK, PHI, TGT, ACC]
        rows = VGroup(*[T(s, size=28, color=c) for s, c in zip(texts, cols)]).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        rows.move_to([0.75, -0.25, 0])
        icons = Group(*[icon(k).move_to(r.get_left() + 0.95 * LEFT) for k, r in enumerate(rows)])
        self.say("sum_title")
        self.play(FadeIn(head), run_time=0.6)
        self.sync()
        for k, key in enumerate(["sum_dual", "sum_slack", "sum_ctrans", "sum_brenier", "sum_semi", "sum_w1"]):
            self.say(key)
            self.play(FadeIn(icons[k]), FadeIn(rows[k], shift=0.1 * UP), run_time=0.7)
            self.sync()

        nxt = VGroup(T("Next: Lecture 5", size=30, color=ACC, weight=BOLD),
                     T("sliced optimal transport", size=40),
                     T("comparing distributions in many dimensions", size=26, color=MUTED),
                     T("through their projections onto lines", size=26, color=MUTED)).arrange(DOWN, buff=0.25)
        nxt.move_to([0, 0.9, 0])
        rng = np.random.default_rng(4)
        pts = rng.normal(size=(40, 2)) @ np.array([[0.5, 0.15], [0.15, 0.3]])
        dirn = np.array([np.cos(0.5), np.sin(0.5)])
        c0 = np.array([0, -1.75])
        cl_ = VGroup(*[Dot([c0[0] + p[0], c0[1] + p[1], 0], radius=0.04, color=TGT) for p in pts])
        ln = Line([c0[0] - 1.6 * dirn[0], c0[1] - 1.6 * dirn[1], 0], [c0[0] + 1.6 * dirn[0], c0[1] + 1.6 * dirn[1], 0],
                  color=ACC, stroke_width=3)
        proj = VGroup(*[Dot([c0[0] + (p @ dirn) * dirn[0], c0[1] + (p @ dirn) * dirn[1], 0], radius=0.035, color=ACC)
                        for p in pts])
        thanks = T("Thank you for watching", size=30).move_to([0, -3.3, 0])
        self.say("sum_next")
        self.play(FadeOut(Group(rows, icons, head)), run_time=0.6)
        self.play(FadeIn(nxt[0]), FadeIn(nxt[1]), run_time=0.7)
        self.cue("comparing distributions")
        self.play(FadeIn(nxt[2]), FadeIn(nxt[3]), FadeIn(cl_), run_time=0.7)
        self.cue("through their projections")
        self.play(Create(ln), *[TransformFromCopy(d, p) for d, p in zip(cl_, proj)], run_time=1.0)
        self.cue("Thank you")
        self.play(FadeIn(thanks), run_time=0.6)
        self.end()
