"""Part 2c of the Lecture 6 film: when is the flow map optimal (S29 to S32), going further (S33, S34) and the
summary (S35). Every number on screen comes from data/l6.json or a data/*.npz file (data/compute.py).
1-D pictures: space across, time up (t = 0 at the bottom, t = 1 at the top). 2-D facts are drawn in 2-D."""

from fractions import Fraction

from common import *
from scenes_part1 import D, NORM_Q, toy_cloud, bell_pair, space_time, f2

RX, CW = 4.4, 4.6                      # the formula column on the right
LIGHT_OPT = interpolate_color(ManimColor(OPT), ManimColor(WHITE), 0.45)   # approximate optimal pairs


# ---------------------------------------------------------------- helpers
class PScene(RScene):
    """RScene plus cue(phrase): wait until the voice reaches a phrase of the current beat."""

    def say(self, key):
        super().say(key)
        self._key, self._t0 = key, self.renderer.time
        self._len = max(self.voice_end - self._t0, 0.1)

    def cue(self, phrase, lead=0.2):
        txt = NARRATION.get(self._key, "")
        i = txt.find(phrase)
        if i < 0:
            print(f"[cue] '{phrase}' not found in {self._key}", flush=True)
            return
        self.hold(self._t0 + self._len * i / max(len(txt), 1) - lead - self.renderer.time)


def sqrtm2(S):
    w, U = np.linalg.eigh(S)
    return U @ np.diag(np.sqrt(np.maximum(w, 0))) @ U.T


def fm_map(S0, S1, t=1.0):
    """Flow map at time t of the flow-matching field between centred Gaussians, independent pairs
    (course book Prop. 16.8; the same formula as data/compute.py)."""
    r0 = sqrtm2(S0)
    ir0 = np.linalg.inv(r0)
    C = ir0 @ S1 @ ir0
    return r0 @ sqrtm2((1 - t) ** 2 * np.eye(2) + t ** 2 * C) @ ir0


def nice(v, nd=2):
    v = float(v)
    if abs(v - round(v)) < 1e-6:
        return f"{int(round(v))}"
    return f"{v:.{nd}f}"


def mat(rows, size=32, color=INK, nd=2, h_buff=0.85, v_buff=0.55):
    """A 2 x 2 matrix in round brackets; numbers are formatted by nice()."""
    ent = [[r if isinstance(r, str) else nice(r, nd) for r in row] for row in rows]
    m = Matrix(ent, left_bracket="(", right_bracket=")", h_buff=h_buff, v_buff=v_buff,
               element_to_mobject_config={"font_size": size, "color": color})
    m.get_brackets().set_color(color)
    return m


def along(path, s):
    """The point at fractional index s of a polyline given as an array (n, 2)."""
    n = len(path) - 1
    s = float(np.clip(s, 0, n))
    i = int(min(np.floor(s), n - 1))
    w = s - i
    return (1 - w) * path[i] + w * path[i + 1]


class Box2:
    """A 2-D picture: the data point (x, y) is drawn at center + scale * (x, y) (same scale on both axes)."""

    def __init__(self, center, scale):
        self.c, self.s = p3(center), scale

    def p(self, x, y=None):
        if y is None:
            x, y = x[0], x[1]
        return self.c + self.s * np.array([x, y, 0.0])

    def ps(self, pts):
        return np.array([self.p(q) for q in pts])

    def poly(self, pts, color, sw=3):
        return VMobject(stroke_color=color, stroke_width=sw).set_points_as_corners(self.ps(pts))

    def ellipse(self, Sig, color, sw=3, k=1.0):
        """The k-standard-deviation ellipse of a covariance matrix."""
        a = np.linspace(0, 2 * np.pi, 181)
        pts = k * np.c_[np.cos(a), np.sin(a)] @ sqrtm2(np.asarray(Sig, float)).T
        return self.poly(pts, color, sw)


def legend_line(text, color, size=24, dashed=False):
    ln = Line(ORIGIN, 0.5 * RIGHT, color=color, stroke_width=4)
    if dashed:
        ln = DashedLine(ORIGIN, 0.5 * RIGHT, color=color, stroke_width=4, dash_length=0.08)
    return VGroup(ln, T(text, size=size, color=color)).arrange(RIGHT, buff=0.15)


def cost_bars(rows, width=1.8, size=26, fmts=None):
    """hbars with one number format per row."""
    chart = hbars(rows, max_value=max(r[1] for r in rows), width=width, size=size)
    for r, (_, v, c), fm in zip(chart, rows, fmts or ["{:.3f}"] * len(rows)):
        num = T(fm.format(v), size=size, color=c).next_to(r[1], RIGHT, buff=0.18)
        r.remove(r[2])
        r.add(num)
    return chart.center()


def show_bar(scene, row, run_time=0.7):
    scene.play(FadeIn(row[0]), GrowFromEdge(row[1], LEFT), FadeIn(row[2]), run_time=run_time)


# ================================================================== S29
class S29_Gaussians(PScene):
    def construct(self):
        head = self.section("8", "When is the flow map optimal?")
        self.add(head)
        z = load_npz("hidden_rotation.npz")
        S0 = z["sqrtS0"] @ z["sqrtS0"]
        S1 = z["sqrtS1"] @ z["sqrtS1"]
        ev, evec = np.linalg.eigh(S1)                      # variances along the axes of the target
        tilt = np.degrees(np.arctan2(evec[1, 1], evec[0, 1]))
        G = Box2((-3.0, -0.4), 1.5)

        # ---- a Gaussian cloud and its covariance
        C = Box2((-3.0, -0.4), 1.0)
        rng = np.random.default_rng(6)
        Sc = np.array([[1.2, 0.5], [0.5, 0.6]])            # any covariance, for the picture
        pts = rng.multivariate_normal([0, 0], Sc, 1800)
        pts = pts[(np.abs(pts[:, 0]) < 3.2) & (np.abs(pts[:, 1]) < 2.2)]
        cloud = scatter_image(pts, C.c, 1.0, color=SRC, half_extent=3.4, dot=3, alpha=0.55)
        shape = C.ellipse(Sc, ACC, sw=4, k=2.0)
        slab = T("the shape of the cloud", size=24, color=ACC).move_to(C.p(0, -2.55))
        Sig = mat([["a", "c"], ["c", "b"]], size=40)
        e = Sig.get_entries()
        e[1].set_color(ACC)
        e[2].set_color(ACC)
        sig = VGroup(M(r"\Sigma =", size=40), Sig).arrange(RIGHT, buff=0.25).move_to([RX, 1.9, 0])
        labs = VGroup(*[VGroup(M(s, size=34, color=c), T(w, size=26, color=c)).arrange(RIGHT, buff=0.25)
                        for s, w, c in (("a", "variance across", INK), ("b", "variance up", INK),
                                        ("c", "how they vary together", ACC))])
        labs.arrange(DOWN, buff=0.22, aligned_edge=LEFT).move_to([RX, 0.15, 0])
        name = VGroup(T("the covariance:", size=26, color=ACC),
                      T("a symmetric 2 × 2 matrix", size=26)).arrange(DOWN, buff=0.12).move_to([RX, -1.5, 0])
        self.say("ga_cov")
        self.play(FadeIn(cloud), run_time=0.8)
        self.cue("a variance across")
        self.play(FadeIn(sig[0]), FadeIn(Sig.get_brackets()), FadeIn(e[0]), FadeIn(labs[0]), run_time=0.6)
        self.cue("a variance up")
        self.play(FadeIn(e[3]), FadeIn(labs[1]), run_time=0.6)
        self.cue("and a third number")
        self.play(FadeIn(e[1]), FadeIn(e[2]), FadeIn(labs[2]), run_time=0.6)
        self.cue("These form")
        self.play(FadeIn(name), run_time=0.6)
        self.cue("drawn as an ellipse")
        self.play(Create(shape), run_time=1.0)
        self.play(FadeIn(slab), run_time=0.5)
        self.sync()

        # ---- a round start: always optimal
        circ = G.ellipse(np.eye(2), SRC, sw=4)
        anyt = G.ellipse(np.array([[1.3, -0.55], [-0.55, 0.75]]), TGT, sw=4)   # some Gaussian target
        rr = VGroup(T("standard start: a circle", size=26, color=SRC),
                    T("⇒ flow map optimal", size=26, color=OPT),
                    T("for any Gaussian target", size=26, color=OPT)).arrange(DOWN, buff=0.15)
        rr.move_to([RX, 1.4, 0])
        book = tag("course book", ACC, size=24).next_to(rr, DOWN, buff=0.3)
        notround = T("now: a start that is not round", size=24, color=ACC).move_to([RX, -1.4, 0])
        self.say("ga_round")
        self.play(FadeOut(Group(cloud, shape, slab, sig, labs, name)), run_time=0.6)
        self.play(Create(circ), FadeIn(rr[0]), run_time=0.8)
        self.cue("Then, the course book")
        self.play(Create(anyt), FadeIn(rr[1]), FadeIn(rr[2]), FadeIn(book), run_time=0.8)
        self.cue("So let us start")
        self.play(FadeIn(notround), run_time=0.5)
        self.sync()

        # ---- the example: diag(4, 1) -> tilted ellipse
        e0, e1 = G.ellipse(S0, SRC, sw=4), G.ellipse(S1, TGT, sw=4)
        l0 = M(r"\alpha_0", size=36, color=SRC).move_to(G.p(2.35, -0.5))
        l1 = M(r"\alpha_1", size=36, color=TGT).move_to(G.p(1.55, 1.5))
        s0 = VGroup(M(r"\Sigma_0 =", size=34, color=SRC), mat(S0, size=28, color=SRC, v_buff=0.5)).arrange(RIGHT, buff=0.2)
        n0 = T(f"variances {S0[0, 0]:.0f} across and {S0[1, 1]:.0f} up", size=24, color=SRC)
        s1 = VGroup(M(r"\Sigma_1 =", size=34, color=TGT), mat(S1, size=28, color=TGT, v_buff=0.5)).arrange(RIGHT, buff=0.2)
        n1 = T(f"tilted {tilt:.0f}°, variances {ev[1]:.0f} and {ev[0]:.0f}", size=24, color=TGT)
        s0.move_to([RX, 2.45, 0])
        n0.next_to(s0, DOWN, buff=0.12)
        s1.next_to(n0, DOWN, buff=0.32).set_x(RX)
        n1.next_to(s1, DOWN, buff=0.12)
        self.say("ga_ex")
        self.play(FadeOut(VGroup(rr, book, notround, anyt)), ReplacementTransform(circ, e0), run_time=0.8)
        self.play(FadeIn(s0), FadeIn(n0), FadeIn(l0), run_time=0.6)
        self.cue("Our target")
        self.play(Create(e1), FadeIn(l1), run_time=0.8)
        self.cue("tilted by")
        self.play(FadeIn(n1), run_time=0.5)
        self.cue("In the usual coordinates")
        self.play(FadeIn(s1), run_time=0.6)
        self.sync()

        fl = VGroup(T("independent pairs:", size=26), T("the field is linear", size=26, color=FLOW),
                    T("flow map: an exact formula", size=26)).arrange(DOWN, buff=0.14).move_to([RX, -1.6, 0])
        prop = tag("course book, Prop. 16.8", ACC, size=24).next_to(fl, DOWN, buff=0.25)
        self.say("ga_field")
        self.play(FadeIn(fl[0]), FadeIn(fl[1]), run_time=0.6)
        self.cue("and the course book")
        self.play(FadeIn(fl[2]), FadeIn(prop), run_time=0.6)
        self.sync()

        # ---- the verdict: optimal iff the axes are shared
        ver = boxed(VGroup(T("optimal ⇔ same axes", size=28, color=ACC),
                           T("(the covariances commute)", size=24, color=MUTED)).arrange(DOWN, buff=0.12),
                    color=ACC, buff=0.2).move_to([RX, -1.45, 0])
        u1, u2 = evec[:, 1], evec[:, 0]
        ax0 = VGroup(DashedLine(G.p(-2.45, 0), G.p(2.45, 0)), DashedLine(G.p(0, -1.3), G.p(0, 1.3))).set_color(SRC)
        ax1 = VGroup(DashedLine(G.p(-2.1 * u1), G.p(2.1 * u1)),
                     DashedLine(G.p(-1.3 * u2), G.p(1.3 * u2))).set_color(TGT)
        self.say("ga_test")
        self.play(FadeOut(VGroup(fl, prop)), run_time=0.4)
        self.play(FadeIn(ver[1][0]), Create(ver[0]), run_time=0.7)
        self.play(Create(ax0), Create(ax1), run_time=1.0)
        self.cue("Mathematicians")
        self.play(FadeIn(ver[1][1]), run_time=0.5)
        self.sync()

        # ---- twelve points: the flow (green) and the optimal map (purple)
        p0, fp, oe = z["p0"], z["fm_paths"], z["ot_end"]
        nT = fp.shape[0] - 1
        starts = VGroup(*[Dot(G.p(q), radius=0.07, color=SRC) for q in p0])
        k = ValueTracker(0.0)
        trails = VGroup(*[always_redraw(lambda i=i: G.poly(np.vstack([fp[:int(k.get_value()) + 1, i],
                                                                      along(fp[:, i], k.get_value())]), FLOW, sw=3))
                          for i in range(len(p0))])
        movers = VGroup(*[always_redraw(lambda i=i: Dot(G.p(along(fp[:, i], k.get_value())), radius=0.07,
                                                        color=FLOW)) for i in range(len(p0))])
        segs = VGroup(*[Line(G.p(a), G.p(b), color=OPT, stroke_width=3) for a, b in zip(p0, oe)])
        oends = VGroup(*[Dot(G.p(b), radius=0.07, color=OPT) for b in oe])
        leg = VGroup(legend_line("flow map", FLOW), legend_line("optimal map", OPT)).arrange(RIGHT, buff=0.6)
        leg.move_to([-3.0, -3.2, 0])
        note = T("here: not the same axes", size=24, color=BAD).next_to(ver, DOWN, buff=0.25)
        self.say("ga_anim")
        self.play(FadeIn(note), ax0.animate.set_opacity(0.3), ax1.animate.set_opacity(0.3), run_time=0.6)
        self.cue("Watch twelve")
        self.play(LaggedStart(*[FadeIn(d, scale=1.5) for d in starts], lag_ratio=0.08), run_time=1.0)
        self.add(trails, movers)
        self.play(k.animate.set_value(nT), FadeIn(leg[0]), run_time=2.5, rate_func=linear)
        for m in list(trails) + list(movers):
            m.clear_updaters()
        self.play(trails.animate.set_stroke(opacity=0.35), run_time=0.4)
        self.cue("Now the optimal map")
        self.play(LaggedStart(*[Create(s) for s in segs], lag_ratio=0.05), FadeIn(leg[1]), run_time=1.5)
        self.play(FadeIn(oends), run_time=0.4)
        self.sync()

        # ---- the flow map is not symmetric
        Tfm = np.array(D["hr_Tfm"])
        fmm = mat(Tfm, size=32)
        fmm.get_entries()[1].set_color(ACC)
        fmm.get_entries()[2].set_color(ACC)
        rot = VGroup(T("flow map", size=26, color=FLOW), M("=", size=36), fmm).arrange(RIGHT, buff=0.2)
        rot.move_to([RX, 2.2, 0])
        nsym = VGroup(M(nice(Tfm[0, 1]) + r" \neq " + nice(Tfm[1, 0]), size=34, color=ACC),
                      T("not symmetric", size=26, color=BAD)).arrange(RIGHT, buff=0.3).next_to(rot, DOWN, buff=0.3)
        hides = tag("it hides a rotation", BAD, size=24).next_to(nsym, DOWN, buff=0.3)
        self.say("ga_rot")
        self.play(FadeOut(VGroup(s0, n0, s1, n1, ver, note)), run_time=0.5)
        self.play(FadeIn(rot), run_time=0.7)
        self.cue("its two off-diagonal")
        self.play(Indicate(fmm.get_entries()[1], color=ACC), Indicate(fmm.get_entries()[2], color=ACC),
                  FadeIn(nsym), run_time=1.0)
        self.cue("It hides")
        self.play(FadeIn(hides), run_time=0.5)
        self.sync()

        rows = [("flow map", D["hr_cost_fm"], FLOW), ("W₂²", D["hr_W2sq"], OPT)]
        chart = cost_bars(rows).move_to([RX, -1.05, 0])
        ctit = T("cost", size=24, color=MUTED).next_to(chart, UP, buff=0.2)
        exc = tag(f"+{D['hr_excess_pct']:.0f}%", BAD, size=26).next_to(chart, DOWN, buff=0.3)
        self.say("ga_cost")
        self.play(FadeIn(ctit), run_time=0.3)
        show_bar(self, chart[0])
        self.cue("The optimal cost")
        show_bar(self, chart[1])
        self.cue("The flow map is")
        self.play(FadeIn(exc, scale=1.2), run_time=0.5)
        self.sync()

        # ---- shared axes: both maps agree (but the trajectories curve)
        H = Box2((-3.0, -0.4), 1.25)
        Tc = np.array(D["cm_Tfm"])
        S1c = Tc @ S0 @ Tc.T
        c0, c1 = H.ellipse(S0, SRC, sw=4), H.ellipse(S1c, TGT, sw=4)
        caxes = VGroup(DashedLine(H.p(-2.5, 0), H.p(2.5, 0)), DashedLine(H.p(0, -2.3), H.p(0, 2.3))).set_color(DIM)
        cps = [np.array([fm_map(S0, S1c, s) @ q for s in np.linspace(0, 1, 41)]) for q in p0]
        curves = VGroup(*[H.poly(c, FLOW, sw=3) for c in cps])
        cst = VGroup(*[Dot(H.p(q), radius=0.07, color=SRC) for q in p0])
        cend = VGroup(*[Dot(H.p(Tc @ q), radius=0.07, color=OPT) for q in p0])
        straight = VGroup(*[DashedLine(H.p(q), H.p(Tc @ q), color=OPT, stroke_width=2.5) for q in p0])
        r1 = T("ellipses with the same axes", size=26).move_to([RX, 2.4, 0])
        r2 = VGroup(T("both maps", size=26), M("=", size=36), mat(Tc, size=32, nd=1)).arrange(RIGHT, buff=0.2)
        r2.move_to([RX, 1.4, 0])
        r3 = T(f"across × {nice(Tc[0, 0], 1)},  up × {nice(Tc[1, 1], 1)}", size=26).move_to([RX, 0.4, 0])
        r4 = tag("optimal", OPT, size=26).move_to([RX, -0.3, 0])
        r5 = T("trajectories still curved", size=26, color=FLOW).move_to([RX, -1.0, 0])
        self.say("ga_commute")
        self.play(FadeOut(VGroup(e0, e1, l0, l1, ax0, ax1, starts, trails, movers, segs, oends, leg, rot, nsym,
                                 hides, chart, ctit, exc)), run_time=0.6)
        self.play(Create(c0), Create(c1), FadeIn(caxes), FadeIn(r1), FadeIn(cst), run_time=0.9)
        self.cue("both maps agree")
        self.play(FadeIn(r2), LaggedStart(*[Create(s) for s in straight], lag_ratio=0.05), run_time=1.0)
        self.play(FadeIn(cend), FadeIn(r3), run_time=0.5)
        self.cue("Optimal.")
        self.play(FadeIn(r4, scale=1.2), run_time=0.4)
        self.cue("Although")
        self.play(LaggedStart(*[Create(c) for c in curves], lag_ratio=0.05), FadeIn(r5), run_time=1.4)
        self.sync()

        sch = VGroup(T("tilted ellipses:", size=26), tag("no schedule helps", BAD, size=24),
                     T("(course book)", size=24, color=MUTED)).arrange(DOWN, buff=0.15)
        sch.move_to([RX, -2.35, 0])
        self.say("ga_sched")
        self.play(FadeIn(sch, shift=0.1 * UP), run_time=0.7)
        self.end()


# ================================================================== S30
class S30_Symmetry(PScene):
    def construct(self):
        head = self.section("8", "When is the flow map optimal?")
        self.add(head)
        q = VGroup(T("tilted ellipses: an accident?", size=30),
                   T("a deeper reason", size=40, color=ACC, weight=BOLD),
                   T("exercise sheet, exercises 1 and 2", size=26, color=MUTED)).arrange(DOWN, buff=0.35)
        q.move_to(0.4 * UP)
        self.say("sym_q")
        self.play(FadeIn(q[0]), run_time=0.6)
        self.cue("The exercise sheet")
        self.play(FadeIn(q[1], shift=0.1 * UP), FadeIn(q[2]), run_time=0.7)
        self.sync()

        # ---- exercise 1: the flow follows any affine change of coordinates
        TL = M(r"\alpha_0", size=44, color=SRC).move_to([-4.7, 1.3, 0])
        TR = M(r"g(\alpha_0)", size=44, color=SRC).move_to([-1.4, 1.3, 0])
        BL = M(r"\alpha_1", size=44, color=TGT).move_to([-4.7, -1.6, 0])
        BR = M(r"g(\alpha_1)", size=44, color=TGT).move_to([-1.4, -1.6, 0])
        top = Arrow(TL.get_right(), TR.get_left(), buff=0.25, color=INK, stroke_width=4)
        bot = Arrow(BL.get_right(), BR.get_left(), buff=0.25, color=INK, stroke_width=4)
        gt = M("g", size=38).next_to(top, UP, buff=0.12)
        gb = M("g", size=38).next_to(bot, DOWN, buff=0.12)
        left = Arrow(TL.get_bottom(), BL.get_top(), buff=0.25, color=FLOW, stroke_width=4)
        right = Arrow(TR.get_bottom(), BR.get_top(), buff=0.25, color=FLOW, stroke_width=4)
        ml = VGroup(T("flow map", size=24, color=FLOW), M("M", size=38, color=FLOW)).arrange(DOWN, buff=0.1)
        ml.next_to(left, LEFT, buff=0.15)
        mr = M(r"g \circ M \circ g^{-1}", size=38, color=FLOW).next_to(right, RIGHT, buff=0.15)
        uar = T("undo g, apply M, redo g", size=26, color=ACC).move_to([-2.9, -2.9, 0])
        RC = 4.3
        gdef = VGroup(M(r"g(x) = Lx + b", size=38),
                      T("a linear map L, then a shift b", size=24, color=MUTED)).arrange(DOWN, buff=0.15)
        gdef.move_to([RC, 2.2, 0])
        gtr = T("g transforms:", size=26, color=ACC).move_to([RC, 0.9, 0])
        items = bullets(["every segment", "every average of velocities", "the whole flow"], size=26)
        items.next_to(gtr, DOWN, buff=0.3)
        self.say("sym_ex1")
        self.play(FadeOut(q), run_time=0.5)
        self.play(FadeIn(TL), FadeIn(BL), GrowArrow(left), FadeIn(ml), run_time=0.8)
        self.cue("Change coordinates")
        self.play(GrowArrow(top), FadeIn(gt), FadeIn(TR), GrowArrow(bot), FadeIn(gb), FadeIn(BR), run_time=0.9)
        self.play(FadeIn(gdef), run_time=0.6)
        self.cue("Every segment")
        self.play(FadeIn(gtr), FadeIn(items[0]), run_time=0.5)
        self.cue("so is every average")
        self.play(FadeIn(items[1]), run_time=0.5)
        self.cue("and so is the whole")
        self.play(FadeIn(items[2]), run_time=0.5)
        self.cue("Its final map")
        self.play(GrowArrow(right), FadeIn(mr), run_time=0.8)
        self.play(FadeIn(uar), run_time=0.5)
        self.sync()

        # ---- exercise 2: the optimal map follows only rigid motions, uniform scalings and shifts
        cA, cB, rad = np.array([-4.7, -0.4, 0]), np.array([-1.4, -0.4, 0]), 0.95
        angs = np.linspace(0, 2 * np.pi, 11)[:-1] + 0.3
        def ring(c):
            return VGroup(*[Dot(c + rad * np.array([np.cos(a), np.sin(a), 0]), radius=0.06, color=INK) for a in angs])
        ringA, ringB = ring(cA), ring(cB)
        segA = Line(ringA[1].get_center(), ringA[6].get_center(), color=ACC, stroke_width=4)
        segB = Line(ringB[1].get_center(), ringB[6].get_center(), color=ACC, stroke_width=4)
        ghost = Circle(radius=rad, color=DIM, stroke_width=2).move_to(cB)
        labA = VGroup(T("rotation:", size=24, color=OPT), T("distances kept", size=24, color=OPT))
        labA.arrange(DOWN, buff=0.08).move_to(cA + 2.0 * DOWN)
        labB = VGroup(T("shear:", size=24, color=BAD), T("distances changed", size=24, color=BAD))
        labB.arrange(DOWN, buff=0.08).move_to(cB + 2.0 * DOWN)
        RC2 = 4.4
        okk = VGroup(T("rotation, mirror,", size=26), T("uniform scaling, shift:", size=26),
                     T("the optimal map follows", size=26, color=OPT)).arrange(DOWN, buff=0.12).move_to([RC2, 1.7, 0])
        nok = VGroup(T("a general linear map", size=26), T("distorts distances:", size=26),
                     T("optimality may be lost", size=26, color=BAD)).arrange(DOWN, buff=0.12).move_to([RC2, -0.8, 0])
        shear = np.array([[1.0, 0.7], [0.0, 1.0]])
        self.say("sym_ex2")
        self.play(FadeOut(VGroup(TL, TR, BL, BR, top, bot, gt, gb, left, right, ml, mr, uar, gdef, gtr, items)),
                  run_time=0.6)
        self.cue("A rotation")
        self.play(FadeIn(ringA), Create(segA), FadeIn(okk[0]), FadeIn(okk[1]), run_time=0.7)
        self.play(Rotate(VGroup(ringA, segA), angle=0.9, about_point=cA), run_time=1.2)
        self.play(FadeIn(labA), FadeIn(okk[2]), run_time=0.5)
        self.cue("But a general")
        self.play(FadeIn(ghost), FadeIn(ringB), Create(segB), FadeIn(nok[0]), run_time=0.7)
        self.play(ApplyMatrix(shear, VGroup(ringB, segB), about_point=cB), FadeIn(nok[1]), run_time=1.2)
        self.play(segB.animate.set_color(BAD), FadeIn(labB), FadeIn(nok[2]), run_time=0.5)
        self.sync()

        # ---- the counterexample: a round start, a wide target, then a shear of both sides
        K = Box2((-3.0, -0.35), 0.85)
        grid = VGroup(*[Line(K.p(-2.6, y), K.p(2.6, y), color=DIM, stroke_width=1.5)
                        for y in np.arange(-1.5, 1.51, 0.5)],
                      *[Line(K.p(x, -1.5), K.p(x, 1.5), color=DIM, stroke_width=1.5)
                        for x in np.arange(-2.5, 2.51, 0.5)])
        hl = Line(K.p(-2.6, 1.0), K.p(2.6, 1.0), color=ACC, stroke_width=3)
        circ = K.ellipse(np.eye(2), SRC, sw=4)
        wide = K.ellipse(np.diag([4.0, 1.0]), TGT, sw=4)
        sh = np.array(D["sh_map"])
        Ash = np.array([[1.0, 1.0], [0.0, 1.0]])           # the shear: each horizontal line slides by its height
        Ts = np.linalg.inv(Ash) @ sh @ Ash                 # the stretch across (data: sh_map = shear . stretch . shear^-1)
        th = np.linspace(0, 2 * np.pi, 9)[:-1] + np.pi / 8
        maps = VGroup(*[Arrow(K.p(np.cos(a), np.sin(a)), K.p(Ts[0, 0] * np.cos(a), np.sin(a)), buff=0, color=OPT,
                              stroke_width=3, max_tip_length_to_length_ratio=0.35, tip_length=0.14) for a in th])
        RC3 = 4.4
        c1 = T("round start, wide target", size=26).move_to([RC3, 2.4, 0])
        c2 = VGroup(T("optimal map", size=26, color=OPT), M("=", size=36), mat(Ts, size=28, color=OPT))
        c2.arrange(RIGHT, buff=0.2).move_to([RC3 - 0.15, 1.45, 0])
        c3 = T("flow matching finds it", size=26, color=FLOW).move_to([RC3, 0.5, 0])
        c4 = VGroup(T("shear", size=26, color=ACC), M("g =", size=36, color=ACC), mat(Ash, size=30, color=ACC))
        c4.arrange(RIGHT, buff=0.2).move_to([RC3, -0.85, 0])
        c5 = T("each line slides by its height", size=24, color=MUTED).move_to([RC3, -1.75, 0])
        self.say("sym_counter")
        self.play(FadeOut(VGroup(ringA, segA, ringB, segB, ghost, labA, labB, okk, nok)), run_time=0.6)
        self.play(FadeIn(grid), Create(circ), FadeIn(c1), run_time=0.8)
        self.play(Create(wide), run_time=0.7)
        self.cue("The optimal map")
        self.play(LaggedStart(*[GrowArrow(a) for a in maps], lag_ratio=0.08), FadeIn(c2), run_time=1.0)
        self.cue("and flow matching")
        self.play(FadeIn(c3), run_time=0.5)
        self.cue("Now apply a shear")
        self.play(FadeIn(c4), FadeIn(hl), run_time=0.6)
        self.play(ApplyMatrix(Ash, VGroup(grid, hl, circ, wide, maps), about_point=K.c), FadeIn(c5), run_time=2.0)
        self.sync()

        r1 = T("flow matching follows g:", size=26, color=FLOW).move_to([RC3, 2.4, 0])
        r2 = VGroup(M("g", size=34), mat(Ts, size=30, h_buff=0.65), M(r"g^{-1} =", size=34),
                    mat(sh, size=30, color=FLOW, h_buff=0.65))
        r2.arrange(RIGHT, buff=0.15)
        fit(r2, 4.8).move_to([RC3 - 0.05, 1.4, 0])
        r2[3].get_entries()[1].set_color(BAD)
        r2[3].get_entries()[2].set_color(BAD)
        r2b = T("(undo the shear, stretch, redo it)", size=24, color=MUTED).next_to(r2, DOWN, buff=0.15)
        r3 = T("not symmetric → not optimal", size=26, color=BAD).move_to([RC3, -0.1, 0])
        rows = [("flow map", D["sh_cost_map"], FLOW), ("W₂²", D["sh_W2sq"], OPT)]
        chart = cost_bars(rows, size=26, fmts=["{:.1f}", "{:.3f}"]).move_to([RC3, -1.3, 0])
        exc = tag(f"+{D['sh_excess_pct']:.0f}%", BAD, size=26).next_to(chart, DOWN, buff=0.3)
        self.say("sym_res")
        self.play(FadeOut(VGroup(c1, c2, c3, c4, c5, hl)), maps.animate.set_color(FLOW), run_time=0.6)
        self.play(FadeIn(r1), FadeIn(r2), FadeIn(r2b), run_time=0.8)
        self.cue("The result is not")
        self.play(FadeIn(r3), run_time=0.5)
        self.cue("It costs")
        show_bar(self, chart[0])
        self.cue("while the optimal")
        show_bar(self, chart[1])
        self.cue("33%" if "33%" in NARRATION.get("sym_res", "") else "more.")
        self.play(FadeIn(exc, scale=1.2), run_time=0.5)
        self.sync()

        m1 = VGroup(T("flow matching follows", size=30, color=FLOW, weight=BOLD),
                    T("every affine change of coordinates", size=30)).arrange(DOWN, buff=0.15)
        m2 = VGroup(T("optimal transport follows", size=30, color=OPT, weight=BOLD),
                    T("rigid motions, uniform scalings, shifts", size=30)).arrange(DOWN, buff=0.15)
        mor = VGroup(m1, m2).arrange(DOWN, buff=0.6).move_to(0.6 * UP)
        concl = tag("independent pairs cannot always find the optimal map", BAD, size=26)
        concl.next_to(mor, DOWN, buff=0.6)
        self.say("sym_moral")
        self.play(FadeOut(VGroup(grid, circ, wide, maps, r1, r2, r2b, r3, chart, exc)), run_time=0.6)
        self.play(FadeIn(m1, shift=0.1 * UP), run_time=0.6)
        self.cue("but optimal transport")
        self.play(FadeIn(m2, shift=0.1 * UP), run_time=0.6)
        self.cue("So flow matching")
        self.play(FadeIn(concl, scale=1.05), run_time=0.6)
        self.end()


# ================================================================== S31
class S31_Couplings(PScene):
    def construct(self):
        head = self.section("8", "When is the flow map optimal?")
        self.add(head)
        P = Plane(-4, 11, 0, 1, -5.9, 1.9, -2.3, 1.5)
        a0, a1 = bell_pair(P, scale=2.0)
        frame = space_time(P, (-2, 0, 2, 4, 6, 8, 10))
        lines = VGroup(*[Line(P.p(z, 0), P.p(4 + 2 * z, 1), color=OPT, stroke_width=3) for z in NORM_Q])
        RC = 4.55
        qq = T("better pairs?", size=28, color=ACC).move_to([RC, 2.4, 0])
        oc = VGroup(T("optimal coupling:", size=26, color=OPT), M(r"X_1 = T(X_0)", size=36, color=OPT))
        oc.arrange(RIGHT, buff=0.2)
        fit(oc, CW).move_to([RC, 1.7, 0])
        tdef = T("T: the optimal map", size=24, color=MUTED).next_to(oc, DOWN, buff=0.15)
        self.say("cp_ot")
        self.play(FadeIn(frame), FadeIn(a0), FadeIn(a1), FadeIn(qq), run_time=0.8)
        self.cue("Take the optimal")
        self.play(LaggedStart(*[Create(l) for l in lines], lag_ratio=0.08), FadeIn(oc), run_time=1.4)
        self.play(FadeIn(tdef), run_time=0.4)
        self.sync()

        half = DashedLine(P.p(-4, 0.5), P.p(11, 0.5), color=DIM, stroke_width=1.5)
        hl = T("t = 1/2", size=22, color=MUTED).next_to(P.p(11, 0.5), RIGHT, buff=0.1)
        cross = VGroup(*[Dot(P.p(z + 0.5 * (4 + z), 0.5), radius=0.07, color=ACC) for z in NORM_Q])
        n1 = VGroup(T("one segment per place:", size=26), T("nothing to average", size=26, color=ACC))
        n1.arrange(DOWN, buff=0.12).move_to([RC, 0.3, 0])
        vf = M(r"v_t(X_t) = T(X_0) - X_0", size=34, color=FLOW).move_to([RC, -0.8, 0])
        tt = ValueTracker(0.0)
        movers = VGroup(*[always_redraw(lambda z=z: Dot(P.p(z + tt.get_value() * (4 + z), tt.get_value()),
                                                        radius=0.07, color=FLOW)) for z in NORM_Q])
        self.say("cp_nocross")
        self.play(FadeOut(qq), Create(half), FadeIn(hl), run_time=0.6)
        self.play(LaggedStart(*[FadeIn(d, scale=1.4) for d in cross], lag_ratio=0.06), run_time=0.8)
        self.cue("At each place")
        self.play(FadeIn(n1), run_time=0.6)
        self.cue("the field carries")
        self.play(FadeIn(vf), FadeOut(cross), run_time=0.5)
        self.add(movers)
        self.play(tt.animate.set_value(1.0), run_time=min(2.2, max(self.remaining() - 0.3, 1.2)), rate_func=linear)
        self.sync()
        for m in movers:
            m.clear_updaters()

        res = bullets(["McCann's interpolation", "flow map = T", "loss floor C = 0",
                       "one Euler step is exact"], size=26, buff=0.2)
        res.move_to([RC, 0.15, 0])
        act = T(f"pairs (z, 4 + 2z): action {D['re_W2sq']:.0f}", size=26, color=ACC).move_to([RC, -1.9, 0])
        self.say("cp_mccann")
        self.play(FadeOut(VGroup(n1, vf, half, hl, movers, tdef)), run_time=0.5)
        self.play(FadeIn(res[0]), run_time=0.5)
        self.cue("The flow map is")
        self.play(FadeIn(res[1]), run_time=0.4)
        self.cue("the loss floor")
        self.play(FadeIn(res[2]), run_time=0.4)
        self.cue("and one Euler")
        self.play(FadeIn(res[3]), run_time=0.4)
        self.cue("In the running")
        self.play(FadeIn(act), run_time=0.6)
        self.sync()

        catch = tag("needs the optimal coupling", BAD, size=26).move_to([RC, -2.8, 0])
        self.say("cp_catch")
        self.play(FadeIn(catch, scale=1.1), run_time=0.6)
        self.sync()

        # ---- minibatch optimal transport (2-D toy batch)
        tz = load_npz("toy2d.npz")
        X0, X1, sig = tz["X0"], tz["X1"], tz["sig_ot"]
        n = len(X0)
        B = Box2((-2.75, -0.5), 0.88)
        d0 = VGroup(*[Dot(B.p(q), radius=0.08, color=SRC) for q in X0])
        d1 = VGroup(*[Dot(B.p(q), radius=0.08, color=TGT) for q in X1])
        rand = VGroup(*[Line(B.p(a), B.p(b), color=PAIR, stroke_width=2.5) for a, b in zip(X0, X1)])
        match = VGroup(*[DashedLine(B.p(X0[i]), B.p(X1[sig[i]]), color=LIGHT_OPT, stroke_width=3,
                                    dash_length=0.1) for i in range(n)])
        RC2 = 4.3
        nzc, dtc = tz["noise"], tz["data"]
        inb = lambda a: a[(np.abs(a[:, 0]) < 4.0) & (np.abs(a[:, 1]) < 3.4)]
        fn = scatter_image(inb(nzc), B.c, B.s, color=SRC, half_extent=4.1, dot=2, alpha=0.3)
        fd = scatter_image(inb(dtc), B.c, B.s, color=TGT, half_extent=4.1, dot=2, alpha=0.3)
        mt = T("minibatch optimal transport", size=28, color=ACC).move_to([RC2, 2.4, 0])
        lc = VGroup(VGroup(Dot(radius=0.06, color=SRC), T("noise", size=24, color=SRC)).arrange(RIGHT, buff=0.12),
                    VGroup(Dot(radius=0.06, color=TGT), T("data: three clusters", size=24, color=TGT))
                    .arrange(RIGHT, buff=0.12)).arrange(RIGHT, buff=0.4).move_to([RC2, 1.8, 0])
        mb = T(f"big dots: a batch of {n} + {n}", size=24).move_to([RC2, 1.25, 0])
        lr = legend_line("random pairs", PAIR, size=24).move_to([RC2, 0.6, 0])
        mm = VGroup(T("pair them: least total", size=26, color=LIGHT_OPT),
                    T("squared distance", size=26, color=LIGHT_OPT),
                    T("(assignment problem, Lecture 2)", size=24, color=MUTED)).arrange(DOWN, buff=0.12)
        mm.move_to([RC2, -0.3, 0])
        self.say("cp_mini")
        self.play(FadeOut(VGroup(frame, a0, a1, lines, oc, res, act, catch)), run_time=0.6)
        self.play(FadeIn(mt), FadeIn(fn), FadeIn(fd), FadeIn(lc), run_time=0.7)
        self.cue("In each training")
        self.play(LaggedStart(*[FadeIn(d) for d in d0], lag_ratio=0.04),
                  LaggedStart(*[FadeIn(d) for d in d1], lag_ratio=0.04), FadeIn(mb), run_time=1.0)
        self.play(LaggedStart(*[Create(l) for l in rand], lag_ratio=0.05), FadeIn(lr), run_time=1.0)
        self.cue("pair them so")
        self.play(FadeIn(mm), run_time=0.6)
        self.sync()

        rows = [("random pairs", D["toy_pairs_cost_indep"], PAIR), ("matched", D["toy_pairs_cost_ot"], LIGHT_OPT)]
        chart = cost_bars(rows, size=26, fmts=["{:.1f}", "{:.1f}"]).move_to([RC2, -0.2, 0])
        ctit = T("average squared length", size=24, color=MUTED).next_to(chart, UP, buff=0.2)
        lm = legend_line("matched pairs", LIGHT_OPT, size=24, dashed=True).move_to([RC2, 1.3, 0])
        papers = VGroup(T("papers: straighter trajectories,", size=24),
                        T("fewer sampling steps", size=24)).arrange(DOWN, buff=0.1).move_to([RC2, -1.45, 0])
        appr = tag("only approximately optimal", BAD, size=24).move_to([RC2, -2.4, 0])
        self.say("cp_mini2")
        self.play(FadeOut(VGroup(mm, mb, lr)), rand.animate.set_stroke(opacity=0.15), run_time=0.5)
        self.play(LaggedStart(*[Create(l) for l in match], lag_ratio=0.05), FadeIn(lm), run_time=1.2)
        self.cue("In this batch")
        self.play(FadeIn(ctit), run_time=0.3)
        show_bar(self, chart[0], 0.5)
        show_bar(self, chart[1], 0.5)
        self.cue("Papers report")
        self.play(FadeIn(papers), run_time=0.5)
        self.cue("But it only")
        self.play(FadeIn(appr), run_time=0.5)
        self.sync()

        # ---- reflow
        def card(lines_, color):
            return boxed(VGroup(*[T(s, size=26) for s in lines_]).arrange(DOWN, buff=0.1), color=color, buff=0.22)
        k1 = card(["train the flow"], FLOW).move_to([-2.9, 1.8, 0])
        k2 = card(["generate pairs:", "noise → destination"], PAIR).move_to([-0.25, -1.9, 0])
        k3 = card(["train again", "on these pairs"], FLOW).move_to([-5.45, -1.9, 0])
        ar1 = CurvedArrow(k1.get_right() + 0.15 * RIGHT, k2.get_top() + 0.15 * UP, angle=-PI / 3, color=INK)
        ar2 = CurvedArrow(k2.get_left() + 0.15 * LEFT, k3.get_right() + 0.15 * RIGHT, angle=-PI / 3, color=INK)
        ar3 = CurvedArrow(k3.get_top() + 0.15 * UP, k1.get_left() + 0.15 * LEFT, angle=-PI / 3, color=INK)
        rt = VGroup(T("reflow", size=30, color=ACC, weight=BOLD),
                    T("(rectified-flow papers)", size=24, color=MUTED)).arrange(DOWN, buff=0.12).move_to([RC2, 2.2, 0])
        self.say("cp_reflow")
        self.play(FadeOut(Group(fn, fd, lc, d0, d1, rand, match, mt, lm, chart, ctit, papers, appr)), run_time=0.6)
        self.play(FadeIn(rt), run_time=0.5)
        self.cue("after training")
        self.play(FadeIn(k1), run_time=0.5)
        self.cue("generate pairs")
        self.play(Create(ar1), FadeIn(k2), run_time=0.7)
        self.cue("and train again")
        self.play(Create(ar2), FadeIn(k3), run_time=0.7)
        self.play(Create(ar3), run_time=0.5)
        self.sync()

        f1 = VGroup(T("new pairs cost no more", size=26), T("(the cost chain)", size=24, color=MUTED))
        f1.arrange(DOWN, buff=0.1).move_to([RC2, 0.7, 0])
        f2 = T("trajectories: straighter", size=26, color=FLOW).move_to([RC2, -0.3, 0])
        f3 = tag("straight ≠ optimal", BAD, size=26).move_to([RC2, -1.3, 0])
        self.say("cp_reflow2")
        self.play(FadeIn(f1), run_time=0.6)
        self.cue("and the trajectories")
        self.play(FadeIn(f2), run_time=0.5)
        self.cue("But straight")
        self.play(FadeIn(f3, scale=1.1), run_time=0.5)
        self.sync()

        # ---- reflow can stop at a map that is not optimal: the tilted ellipse
        z = load_npz("hidden_rotation.npz")
        S0 = z["sqrtS0"] @ z["sqrtS0"]
        S1 = z["sqrtS1"] @ z["sqrtS1"]
        p0, fe = z["p0"], z["fm_end"]
        G = Box2((-3.0, -0.4), 1.5)
        e0, e1 = G.ellipse(S0, SRC, sw=4), G.ellipse(S1, TGT, sw=4)
        st = VGroup(*[Dot(G.p(q), radius=0.07, color=SRC) for q in p0])
        segs = VGroup(*[Line(G.p(a), G.p(b), color=FLOW, stroke_width=3) for a, b in zip(p0, fe)])
        uu = ValueTracker(0.0)
        mv = VGroup(*[always_redraw(lambda a=a, b=b: Dot(G.p((1 - uu.get_value()) * a + uu.get_value() * b),
                                                         radius=0.07, color=FLOW)) for a, b in zip(p0, fe)])
        g1 = T("back to the tilted ellipse", size=26, color=ACC).move_to([RC2, 2.4, 0])
        g2 = VGroup(T("straight segments,", size=26, color=FLOW),
                    T("start → end of the flow map:", size=26, color=FLOW),
                    T("no crossing before t = 1", size=26)).arrange(DOWN, buff=0.1).move_to([RC2, 1.2, 0])
        g3 = VGroup(T("reflow: nothing to average,", size=26), T("the same map", size=26))
        g3.arrange(DOWN, buff=0.1).move_to([RC2, -0.3, 0])
        rows = [("flow map", D["hr_cost_fm"], FLOW), ("W₂²", D["hr_W2sq"], OPT)]
        chart2 = cost_bars(rows).move_to([RC2, -1.75, 0])
        self.say("cp_fixed")
        self.play(FadeOut(VGroup(k1, k2, k3, ar1, ar2, ar3, rt, f1, f2, f3)), run_time=0.6)
        self.play(Create(e0), Create(e1), FadeIn(st), FadeIn(g1), run_time=0.8)
        self.cue("One can check")
        self.play(LaggedStart(*[Create(s) for s in segs], lag_ratio=0.05), FadeIn(g2[0]), FadeIn(g2[1]), run_time=1.2)
        self.add(mv)
        self.play(uu.animate.set_value(1.0), FadeIn(g2[2]), run_time=2.0, rate_func=linear)
        for m in mv:
            m.clear_updaters()
        self.cue("So reflow")
        self.play(FadeIn(g3), run_time=0.6)
        self.cue("still costing")
        show_bar(self, chart2[0], 0.5)
        show_bar(self, chart2[1], 0.5)
        self.end()


# ================================================================== S32
def border_rows(lab, u, i, j, box, win=7):
    """The border between cells i and j as x(y), one point per grid row (these borders run from the top of the
    picture to its bottom), lightly smoothed."""
    pts = []
    for r in range(lab.shape[0]):
        if abs(u[r]) > box[1]:
            continue
        row = lab[r]
        c = np.nonzero(((row[:-1] == i) & (row[1:] == j)) | ((row[:-1] == j) & (row[1:] == i)))[0]
        if len(c):
            pts.append((0.5 * (u[c].mean() + u[c + 1].mean()), u[r]))
    pts = np.array(pts)
    if len(pts) > win:
        k = np.ones(win) / win
        sm = np.convolve(pts[:, 0], k, "same")
        h = win // 2
        pts[h:-h, 0] = sm[h:-h]
    return pts[np.abs(pts[:, 0]) <= box[0]]


class S32_Atoms(PScene):
    def construct(self):
        head = self.section("8", "When is the flow map optimal?")
        self.add(head)
        cz = load_npz("cells.npz")
        u, lab_fm, lab_ot, gL, CEN = cz["u"], cz["lab_fm"], cz["lab_ot"], cz["g"], cz["centers"]
        nK = len(CEN)
        BX, BY = 4.5, 4.0                                  # the visible part of the noise plane
        Z = Box2((-2.6, -0.45), 0.72)
        frame = Rectangle(width=2 * BX * Z.s, height=2 * BY * Z.s, color=DIM, stroke_width=1.5).move_to(Z.c)
        tz = load_npz("toy2d.npz")
        nz = tz["noise"]
        nz = nz[(np.abs(nz[:, 0]) < BX - 0.05) & (np.abs(nz[:, 1]) < BY - 0.05)]
        noise = scatter_image(nz, Z.c, Z.s, color=SRC, half_extent=4.5, dot=3, alpha=0.6)
        pts = VGroup(*[Dot(Z.p(c), radius=0.12, color=TGT) for c in CEN])
        wtxt = f"1/{nK}"
        wl = VGroup(*[M(rf"({nice(c[0])},\ {nice(c[1])})", size=30, color=INK)
                      .next_to(d, UP if c[1] > 0.5 else DOWN, buff=0.15) for d, c in zip(pts, CEN)])
        RC = 4.3
        s1 = VGroup(T("noise: round, standard", size=26, color=SRC),
                    T(f"data: {nK} points, weight {wtxt} each", size=26, color=TGT)).arrange(DOWN, buff=0.15)
        s1.move_to([RC, 2.2, 0])
        s2 = T("(a few examples)", size=24, color=MUTED).next_to(s1, DOWN, buff=0.2)
        self.say("at_setup")
        self.play(FadeIn(frame), FadeIn(noise), FadeIn(s1[0]), run_time=0.8)
        self.cue("to three data")
        self.play(LaggedStart(*[FadeIn(d, scale=1.5) for d in pts], lag_ratio=0.2), FadeIn(wl), FadeIn(s1[1]),
                  run_time=1.0)
        self.cue("This is what")
        self.play(FadeIn(s2), run_time=0.5)
        self.sync()

        # ---- the field: a Bayes-weighted average of the directions to the three points
        t_, x_ = 0.2, np.array([0.7, -1.3])
        lw = -((x_[None] - t_ * CEN) ** 2).sum(1) / (2 * (1 - t_) ** 2)
        w = np.exp(lw - lw.max())
        w /= w.sum()
        part = Dot(Z.p(x_), radius=0.1, color=ACC)
        dirs = VGroup(*[Arrow(Z.p(x_), Z.p(c), buff=0.1, color=TGT, stroke_width=2 + 4 * wk / w.max(),
                              max_tip_length_to_length_ratio=0.06).set_opacity(0.25 + 0.75 * wk / w.max())
                        for c, wk in zip(CEN, w)])
        dest = x_ + (w[:, None] * (CEN - x_)).sum(0)
        avg = Arrow(Z.p(x_), Z.p(dest), buff=0.05, color=FLOW, stroke_width=6, max_tip_length_to_length_ratio=0.15)
        fv = VGroup(M(r"v_t(x) =", size=36, color=FLOW), T("Bayes-weighted average", size=26, color=FLOW),
                    T("of directions", size=26, color=FLOW)).arrange(DOWN, buff=0.12).move_to([RC, 0.0, 0])
        ex5 = tag("exercise 5", ACC, size=24).next_to(fv, DOWN, buff=0.3)
        wnote = T("arrow width: weight", size=24, color=MUTED).next_to(ex5, DOWN, buff=0.3)
        self.say("at_field")
        self.play(FadeOut(VGroup(s2)), noise.animate.set_opacity(0.25), FadeIn(part, scale=1.5), run_time=0.6)
        self.cue("a weighted average")
        self.play(LaggedStart(*[GrowArrow(a) for a in dirs], lag_ratio=0.2), FadeIn(fv), run_time=1.0)
        self.cue("with weights")
        self.play(GrowArrow(avg), FadeIn(ex5), FadeIn(wnote), run_time=0.8)
        self.sync()

        # ---- the trajectories: first towards the mean, then each to one point
        t3, tr = cz["t3"], cz["traj3"]
        kk = ValueTracker(0.0)
        trails = VGroup(*[always_redraw(lambda i=i: Z.poly(np.vstack([tr[:int(kk.get_value()) + 1, i],
                                                                      along(tr[:, i], kk.get_value())]), FLOW, sw=2))
                          for i in range(tr.shape[1])])
        heads = VGroup(*[always_redraw(lambda i=i: Dot(Z.p(along(tr[:, i], kk.get_value())), radius=0.045,
                                                       color=FLOW)) for i in range(tr.shape[1])])
        mean = CEN.mean(0)
        mx = VGroup(Line(Z.p(mean) + 0.12 * (UL), Z.p(mean) + 0.12 * (DR)),
                    Line(Z.p(mean) + 0.12 * (UR), Z.p(mean) + 0.12 * (DL))).set_stroke(ACC, 5)
        i_mid = int(np.searchsorted(t3, 0.5))
        e1 = VGroup(T("early: weights almost equal,", size=26), T("→ heads for the mean ×", size=26, color=ACC))
        e1.arrange(DOWN, buff=0.1).move_to([RC, 1.0, 0])
        e2 = VGroup(T("late: all or nothing,", size=26), T("→ lands on one point", size=26, color=TGT))
        e2.arrange(DOWN, buff=0.1).move_to([RC, -0.6, 0])
        self.say("at_early")
        self.play(FadeOut(VGroup(part, dirs, avg, fv, ex5, wnote, s1)), FadeIn(mx), FadeIn(e1), FadeOut(wl),
                  run_time=0.6)
        self.add(trails, heads)
        self.play(kk.animate.set_value(i_mid), run_time=2.0, rate_func=linear)
        self.cue("Near the end")
        self.play(kk.animate.set_value(len(t3) - 1), FadeIn(e2), run_time=2.0, rate_func=linear)
        self.sync()
        for m in list(trails) + list(heads):
            m.clear_updaters()

        # ---- the cells of the flow (three shades of blue) and their green borders
        jx = np.abs(u) <= BX
        iy = np.abs(u) <= BY
        def cells_image(lab, cols, alpha):
            L = lab[np.ix_(iy, jx)][::-1]
            rgb = np.zeros(L.shape + (4,), dtype=np.uint8)
            for kk_, c in enumerate(cols):
                rgb[L == kk_, :3] = [int(c[i:i + 2], 16) for i in (1, 3, 5)]
            rgb[..., 3] = alpha
            im = ImageMobject(rgb)
            du = u[1] - u[0]
            im.stretch_to_fit_width(jx.sum() * du * Z.s)
            im.stretch_to_fit_height(iy.sum() * du * Z.s)
            return im.move_to(Z.c)
        shades = ["#11304F", "#1E5D91", "#3B88C4"]
        cim = cells_image(lab_fm, shades, 200)
        fmb = VGroup(*[Z.poly(border_rows(lab_fm, u, i, j, (BX, BY)), FLOW, sw=4) for i, j in ((0, 2), (1, 2))])
        c1 = VGroup(T("cells: the noise that", size=26), T("lands on each point", size=26)).arrange(DOWN, buff=0.1)
        c1.move_to([RC, 1.6, 0])
        c2 = legend_line("borders of the flow's cells", FLOW, size=24).move_to([RC, 0.6, 0])
        self.say("at_cells")
        self.play(FadeOut(VGroup(trails, heads, mx, e1, e2)), FadeOut(noise), run_time=0.6)
        self.play(FadeIn(cim), FadeIn(c1), FadeIn(wl), run_time=0.8)
        self.bring_to_front(pts, wl)
        self.cue("In green")
        self.play(*[Create(b) for b in fmb], FadeIn(c2), run_time=1.0)
        self.sync()

        # ---- the optimal map: Laguerre cells with straight borders (exact lines from the weights g)
        def lag_border(i, j, kk_):
            # 2 z.(c_j - c_i) = |c_j|^2 - |c_i|^2 - (g_j - g_i); the ray from the triple point away from cell kk_
            A_ = np.array([2 * (CEN[j] - CEN[i]), 2 * (CEN[kk_] - CEN[i])])
            b_ = np.array([CEN[j] @ CEN[j] - CEN[i] @ CEN[i] - (gL[j] - gL[i]),
                           CEN[kk_] @ CEN[kk_] - CEN[i] @ CEN[i] - (gL[kk_] - gL[i])])
            p_ = np.linalg.solve(A_, b_)
            dvec = np.array([-(CEN[j] - CEN[i])[1], (CEN[j] - CEN[i])[0]])
            dvec /= np.linalg.norm(dvec)
            psi = lambda q, m: ((q - CEN[m]) ** 2).sum() - gL[m]
            if psi(p_ + dvec, kk_) < psi(p_ + dvec, i):
                dvec = -dvec
            s_max = min((np.sign(dvec[a]) * bb - p_[a]) / dvec[a] for a, bb in ((0, BX), (1, BY))
                        if abs(dvec[a]) > 1e-9)
            return DashedLine(Z.p(p_), Z.p(p_ + s_max * dvec), color=OPT, stroke_width=4, dash_length=0.12)
        otb = VGroup(lag_border(0, 1, 2), lag_border(0, 2, 1), lag_border(1, 2, 0))
        o1 = VGroup(T("optimal map: three cells", size=26, color=OPT),
                    T("with straight borders", size=26, color=OPT)).arrange(DOWN, buff=0.1).move_to([RC, -0.6, 0])
        o2 = legend_line("Laguerre cells (Lecture 4)", OPT, size=24, dashed=True).move_to([RC, -1.6, 0])
        self.say("at_ot")
        self.play(FadeIn(o1), run_time=0.6)
        self.cue("These are the Laguerre")
        self.play(*[Create(b) for b in otb], FadeIn(o2), run_time=1.0)
        self.sync()

        # ---- where they differ
        L1 = lab_fm[np.ix_(iy, jx)][::-1]
        L2 = lab_ot[np.ix_(iy, jx)][::-1]
        rgb = np.zeros(L1.shape + (4,), dtype=np.uint8)
        rgb[..., :3] = [239, 83, 80]
        rgb[..., 3] = np.where(L1 != L2, 235, 0).astype(np.uint8)
        diff = ImageMobject(rgb)
        du = u[1] - u[0]
        diff.stretch_to_fit_width(jx.sum() * du * Z.s)
        diff.stretch_to_fit_height(iy.sum() * du * Z.s)
        diff.move_to(Z.c)
        d1 = T(f"both: {wtxt} of the mass per point", size=26).move_to([RC, 2.4, 0])
        d2 = VGroup(T(f"{D['cells_diff_pct']:.1f}% of the noise mass", size=26, color=BAD),
                    T("lands on another point", size=26, color=BAD)).arrange(DOWN, buff=0.1).move_to([RC, 0.0, 0])
        d3 = T(f"cost: +{D['cells_excess_pct']:.1f}% above W₂²", size=26, color=BAD).move_to([RC, -1.0, 0])
        self.say("at_diff")
        self.play(FadeOut(VGroup(c1, o1)), c2.animate.move_to([RC, 1.5, 0]), o2.animate.move_to([RC, 1.0, 0]),
                  run_time=0.6)
        self.cue("Both give")
        self.play(FadeIn(d1), run_time=0.5)
        self.cue("But 5.7%" if "But 5.7%" in NARRATION.get("at_diff", "") else "of the noise mass")
        self.add(diff)
        self.bring_to_front(fmb, otb, pts, wl)
        self.play(FadeIn(diff), FadeIn(d2), run_time=0.8)
        self.cue("and the flow costs")
        self.play(FadeIn(d3), run_time=0.5)
        self.sync()

        mo1 = tag("Gaussian noise is not enough", BAD, size=26).move_to([RC, -2.0, 0])
        mo2 = VGroup(T("good transport maps,", size=26), T("but not the optimal one", size=26))
        mo2.arrange(DOWN, buff=0.1).move_to([RC, -2.95, 0])
        self.say("at_moral")
        self.play(FadeIn(mo1, scale=1.1), run_time=0.6)
        self.cue("Flow matching and")
        self.play(FadeIn(mo2), run_time=0.6)
        self.sync()

        # ---- recap of chapter 8
        rows = VGroup(T("chapter 8 in short", size=30, color=ACC, weight=BOLD),
                      T("optimal: on a line; Gaussians with commuting covariances", size=28, color=OPT),
                      T("not in general: tilted ellipse, three points", size=28, color=BAD),
                      T("better couplings: straighter, not optimal", size=28, color=FLOW)).arrange(DOWN, buff=0.32)
        rec = boxed(rows, color=ACC, buff=0.4)
        fit(rec, 12.0).move_to(0.35 * DOWN)
        self.say("at_recap")
        self.play(FadeOut(Group(*[m for m in self.mobjects if m is not head])), run_time=0.6)
        self.play(FadeIn(rec[0]), FadeIn(rows[0]), run_time=0.6)
        self.cue("the flow map is optimal")
        self.play(FadeIn(rows[1], shift=0.1 * UP), run_time=0.6)
        self.cue("In general it is not")
        self.play(FadeIn(rows[2], shift=0.1 * UP), run_time=0.6)
        self.cue("Better couplings")
        self.play(FadeIn(rows[3], shift=0.1 * UP), run_time=0.6)
        self.end()


# ================================================================== S33
class S33_Schrodinger(PScene):
    def construct(self):
        head = self.section("9", "Going further")
        two = VGroup(boxed(VGroup(T("1", size=30, color=ACC, weight=BOLD), T("noisy paths:", size=28),
                                  T("Schrödinger bridges", size=28)).arrange(DOWN, buff=0.12), color=FLOW),
                     boxed(VGroup(T("2", size=30, color=ACC, weight=BOLD), T("averaging distributions:", size=28),
                                  T("multimarginal transport", size=28)).arrange(DOWN, buff=0.12), color=ACC))
        two.arrange(RIGHT, buff=0.9).move_to(0.2 * DOWN)
        self.say("sb_title")
        self.play(FadeIn(head), run_time=0.6)
        self.play(LaggedStart(FadeIn(two[0], shift=0.1 * UP), FadeIn(two[1], shift=0.1 * UP), lag_ratio=0.4),
                  run_time=1.0)
        self.sync()

        bz = load_npz("bridges.npz")
        tb, free, noise = bz["t"], bz["free"], bz["noise"]
        eps = D["sb_eps"]
        P = Plane(-1.8, 1.8, 0, 1, -5.8, 0.6, -2.4, 1.6)
        fr = VGroup(P.hline(0), P.hline(1),
                    T("t = 0", size=22, color=MUTED).next_to(P.p(-1.8, 0), LEFT, buff=0.15),
                    T("t = 1", size=22, color=MUTED).next_to(P.p(-1.8, 1), LEFT, buff=0.15))
        x00 = 0.0
        wig = VGroup(*[P.curve(x00 + free[:, i], tb, color=FLOW, sw=2.5) for i in range(free.shape[1])])
        env = VGroup(*[P.curve(x00 + s * 2 * np.sqrt(eps * tb), tb, color=ACC, sw=2) for s in (-1, 1)])
        env = VGroup(*[DashedVMobject(c, num_dashes=30) for c in env])
        RC = 4.3
        b1 = T("Brownian motion", size=30, color=ACC, weight=BOLD).move_to([RC, 2.2, 0])
        b2 = T("tiny random kicks", size=26).move_to([RC, 1.6, 0])
        b3 = M(r"\text{variance} = \varepsilon\, t", size=40).move_to([RC, 0.5, 0])
        b4 = T("ε: the rate", size=26, color=MUTED).next_to(b3, DOWN, buff=0.25)
        self.say("sb_brown")
        self.play(FadeOut(two), FadeIn(fr), run_time=0.6)
        self.play(FadeIn(b1), run_time=0.4)
        self.cue("at each instant")
        self.play(LaggedStart(*[Create(c) for c in wig], lag_ratio=0.06), FadeIn(b2), run_time=2.0,
                  rate_func=linear)
        self.cue("Its variance")
        self.play(Create(env[0]), Create(env[1]), FadeIn(b3), run_time=0.9)
        self.cue("the rate is")
        self.play(FadeIn(b4), run_time=0.4)
        self.sync()

        # ---- Schroedinger's question: seen at the start and at the end
        xs = np.linspace(-1.8, 1.8, 300)
        m0, s0, m1, s1 = -0.7, 0.3, 0.55, 0.45             # two distributions, for the picture
        h0 = P.density(xs, gauss(xs, m0, s0), 0, 0.55, SRC, down=True)
        h1 = P.density(xs, gauss(xs, m1, s1), 1, 0.55, TGT)
        qm = T("?", size=80, color=ACC).move_to(P.p(0, 0.5))
        q1 = VGroup(T("Schrödinger, 1931:", size=28, color=ACC),
                    T("seen: start and end", size=26),
                    T("the most likely way between?", size=26)).arrange(DOWN, buff=0.15).move_to([RC, 1.6, 0])
        self.say("sb_q")
        self.play(FadeOut(VGroup(wig, env, b1, b2, b3, b4)), run_time=0.5)
        self.play(FadeIn(q1[0]), run_time=0.5)
        self.cue("and we see")
        self.play(FadeIn(h0), FadeIn(h1), FadeIn(q1[1]), run_time=0.8)
        self.cue("what is the most")
        self.play(FadeIn(qm, scale=1.3), FadeIn(q1[2]), run_time=0.6)
        self.sync()

        d1 = VGroup(T("Schrödinger bridge:", size=28, color=FLOW, weight=BOLD),
                    T("right start and end,", size=26),
                    T("the most likely motion", size=26),
                    T("= closest to free wiggling", size=26, color=ACC),
                    T("(relative entropy)", size=24, color=MUTED)).arrange(DOWN, buff=0.15).move_to([RC, 0.0, 0])
        self.say("sb_def")
        self.play(FadeOut(q1[1:]), q1[0].animate.move_to([RC, 2.2, 0]), run_time=0.5)
        self.play(FadeIn(d1[0]), run_time=0.5)
        self.cue("among all random")
        self.play(FadeIn(d1[1]), run_time=0.5)
        self.cue("take the one")
        self.play(FadeIn(d1[2]), run_time=0.5)
        self.cue("Most likely is measured")
        self.play(FadeIn(d1[3]), FadeIn(d1[4]), run_time=0.6)
        self.sync()

        # ---- the answer, part 1: a soft pairing of the endpoints
        Tm = lambda x: m1 + s1 / s0 * (x - m0)             # the monotone (optimal) map between the two bells
        xa = -0.75
        ys = np.linspace(-1.2, 1.6, 17)
        pr = np.exp(-0.5 * (ys - Tm(xa)) ** 2 / 0.35 ** 2)
        pr /= pr.max()
        fan = VGroup(*[Line(P.p(xa, 0), P.p(y, 1), color=FLOW, stroke_width=3).set_stroke(opacity=0.08 + 0.92 * p)
                       for y, p in zip(ys, pr)])
        fdot = Dot(P.p(xa, 0), radius=0.09, color=SRC)
        edots = VGroup(*[Dot(P.p(y, 1), radius=0.06, color=TGT).set_opacity(0.15 + 0.85 * p) for y, p in zip(ys, pr)])
        sp = VGroup(T("endpoints paired softly:", size=26, color=FLOW),
                    T("one start, many ends", size=26),
                    T("line opacity = probability", size=24, color=MUTED)).arrange(DOWN, buff=0.12).move_to([RC, 1.4, 0])
        ent = VGroup(T("entropic optimal transport", size=26, color=ACC),
                     T("Sinkhorn: the next lecture", size=24, color=MUTED)).arrange(DOWN, buff=0.12).move_to([RC, -0.4, 0])
        self.say("sb_split")
        self.play(FadeOut(VGroup(qm, q1, d1)), run_time=0.5)
        self.cue("The endpoints")
        self.play(FadeIn(fdot, scale=1.4), LaggedStart(*[Create(l) for l in fan], lag_ratio=0.04), FadeIn(edots),
                  FadeIn(sp), run_time=1.4)
        self.cue("This is entropic")
        self.play(FadeIn(ent), run_time=0.6)
        self.sync()

        # ---- the answer, part 2: Brownian bridges between the pairs
        x_pairs = m0 + s0 * np.array([-1.3, -0.6, 0.0, 0.6, 1.3])
        rng = np.random.default_rng(2)
        y_soft = Tm(x_pairs) + rng.normal(0, 0.18, len(x_pairs))     # a soft pairing (for the picture)
        sc = ValueTracker(1.0)
        def br(i, s):
            yv = Tm(x_pairs[i]) + s * (y_soft[i] - Tm(x_pairs[i]))
            return (1 - tb) * x_pairs[i] + tb * yv + s * noise[:, i]
        bridges = VGroup(*[always_redraw(lambda i=i: P.curve(br(i, sc.get_value()), tb,
                                                            color=interpolate_color(ManimColor(OPT), ManimColor(FLOW),
                                                                                    sc.get_value()), sw=3))
                           for i in range(len(x_pairs))])
        pins = VGroup(*[always_redraw(lambda i=i: VGroup(Dot(P.p(x_pairs[i], 0), radius=0.07, color=SRC),
                                                         Dot(P.p(br(i, sc.get_value())[-1], 1), radius=0.07,
                                                             color=TGT))) for i in range(len(x_pairs))])
        bv = VGroup(T("Brownian bridge:", size=26, color=FLOW), T("a wiggle pinned at both ends", size=26))
        bv.arrange(DOWN, buff=0.12).move_to([RC, 1.6, 0])
        bf = M(r"\text{variance} = \varepsilon\, t\,(1 - t)", size=38).move_to([RC, 0.4, 0])
        bh = T("largest halfway", size=24, color=MUTED).next_to(bf, DOWN, buff=0.2)
        self.say("sb_bridge")
        self.play(FadeOut(VGroup(fan, fdot, edots, sp, ent)), run_time=0.5)
        self.add(bridges, pins)
        self.play(*[Create(b) for b in bridges], FadeIn(bv), run_time=1.4)
        self.cue("Its variance")
        self.play(FadeIn(bf), run_time=0.6)
        self.cue("epsilon, times")
        self.play(FadeIn(bh), run_time=0.4)
        self.sync()

        lim = VGroup(M(r"\varepsilon \to 0", size=40, color=ACC),
                     T("the pairing becomes optimal,", size=26),
                     T("the bridges straight segments:", size=26),
                     T("McCann's interpolation", size=28, color=OPT)).arrange(DOWN, buff=0.18).move_to([RC, -0.4, 0])
        self.say("sb_limit")
        self.play(FadeOut(VGroup(bv, bf, bh)), FadeIn(lim[0]), run_time=0.5)
        self.play(sc.animate.set_value(0.0), FadeIn(lim[1]), FadeIn(lim[2]),
                  run_time=min(3.0, max(self.remaining() - 1.5, 1.5)))
        self.play(FadeIn(lim[3]), run_time=0.5)
        self.sync()
        for m in list(bridges) + list(pins):
            m.clear_updaters()

        # ---- in machine learning: two sets of images joined directly
        def icon(c, palette, seed):
            r = np.random.default_rng(seed)
            sq = VGroup()
            for i in range(4):
                for j in range(4):
                    sq.add(Square(side_length=0.12, stroke_width=0,
                                  fill_color=palette[r.integers(len(palette))], fill_opacity=1)
                           .move_to(c + np.array([(j - 1.5) * 0.12, (1.5 - i) * 0.12, 0])))
            return VGroup(SurroundingRectangle(sq, buff=0.03, color=DIM, stroke_width=1.5), sq)
        warm = ["#FF8A50", "#FFB74D", "#E65100", "#FFCC80", "#8D4E2A"]
        cool = ["#4FC3F7", "#0288D1", "#B3E5FC", "#01579B", "#80DEEA"]
        Q = Plane(-3, 3, 0, 1, -5.6, 0.6, -2.4, 1.6)
        xa_ = np.array([-2.4, -1.2, 0.0, 1.2, 2.4])
        xb_ = np.array([-2.0, -0.8, 0.4, 1.6, 2.6])
        ia = VGroup(*[icon(Q.p(x, 0) + 0.45 * DOWN, warm, 10 + i) for i, x in enumerate(xa_)])
        ib = VGroup(*[icon(Q.p(x, 1) + 0.45 * UP, cool, 20 + i) for i, x in enumerate(xb_)])
        jb = VGroup(*[Q.curve((1 - tb) * a + tb * b + 1.6 * noise[:, i + 5], tb, color=FLOW, sw=3)
                      for i, (a, b) in enumerate(zip(xa_, xb_))])
        la = T("images of one kind", size=24, color=SRC).next_to(ia, DOWN, buff=0.15)
        lb = T("images of another kind", size=24, color=TGT).next_to(ib, UP, buff=0.15)
        ml = VGroup(T("in machine learning:", size=26, color=ACC), T("join two data sets directly", size=26))
        ml.arrange(DOWN, buff=0.12).move_to([RC, 0.9, 0])
        ng = tag("no Gaussian at either end", ACC, size=24).move_to([RC, -0.4, 0])
        self.say("sb_ml")
        self.play(FadeOut(VGroup(bridges, pins, fr, h0, h1, lim)), run_time=0.6)
        self.play(FadeIn(ia), FadeIn(la), FadeIn(ml), run_time=0.7)
        self.play(FadeIn(ib), FadeIn(lb), LaggedStart(*[Create(c) for c in jb], lag_ratio=0.1), run_time=1.4)
        self.cue("with no Gaussian")
        self.play(FadeIn(ng), run_time=0.5)
        self.end()


# ================================================================== S34
class S34_Multimarginal(PScene):
    def construct(self):
        head = self.section("9", "Going further")
        self.add(head)
        ms, ss = np.array([-3.5, -1.0, 5.5]), np.array([0.5, 0.8, 0.9])  # three distributions (for the picture)
        lam = np.ones(3) / 3
        mb, sb = lam @ ms, lam @ ss                        # their barycenter (on a line: average means and widths)
        P = Plane(-5, 7.5, 0, 1, -6.2, 6.2, -2.6, 0.4)
        xs = np.linspace(-5, 7.5, 400)
        ax = axis_line(P, 0, (-4, -2, 0, 2, 4, 6))
        bells = VGroup(*[P.density(xs, gauss(xs, m, s), 0, 2.6, TGT, fill=0.25) for m, s in zip(ms, ss)])
        nl = VGroup(*[M(rf"\nu_{i + 1}", size=34, color=TGT).move_to(P.p(m, 0) + (2.6 * gauss(m, m, s) + 0.3) * UP)
                      for i, (m, s) in enumerate(zip(ms, ss))])
        bary = P.density(xs, gauss(xs, mb, sb), 0, 2.6, ACC, fill=0.3)
        blab = T("barycenter", size=24, color=ACC).move_to(P.p(mb, 0) + (2.6 * gauss(mb, mb, sb) + 0.3) * UP)
        bdef = VGroup(T("barycenter (Lecture 3):", size=26, color=ACC),
                      M(r"\text{minimises } \sum_k \lambda_k\, W_2^2(\,\cdot\,, \nu_k)", size=36)).arrange(DOWN, buff=0.15)
        bdef.move_to([2.6, 2.1, 0])
        self.say("mm_bary")
        self.play(FadeIn(ax), LaggedStart(*[FadeIn(b) for b in bells], lag_ratio=0.2), FadeIn(nl), run_time=1.0)
        self.cue("Lecture 3 defined")
        self.play(FadeIn(bdef[0]), run_time=0.5)
        self.cue("the distribution that")
        self.play(FadeIn(bdef[1]), FadeIn(bary), FadeIn(blab), run_time=0.8)
        self.sync()

        # ---- teams: one point per distribution, drawn jointly
        ys = [1.6, 0.45, -0.7]
        Ps = [Plane(-5, 7.5, 0, 1, -5.6, 1.6, y, y + 1) for y in ys]
        axes = VGroup(*[p.hline(0) for p in Ps])
        sb3 = VGroup(*[p.density(xs, gauss(xs, m, s), 0, 1.1, TGT, fill=0.2) for p, m, s in zip(Ps, ms, ss)])
        nl3 = VGroup(*[M(rf"\nu_{i + 1}", size=30, color=TGT).next_to(p.p(-5, 0), LEFT, buff=0.12)
                       for i, p in enumerate(Ps)])
        rng = np.random.default_rng(5)
        def team(xv, color, sw=2.5):
            g = VGroup(VMobject(stroke_color=color, stroke_width=sw).set_points_as_corners(
                [Ps[k].p(xv[k], 0) for k in range(3)]))
            g.add(*[Dot(Ps[k].p(xv[k], 0), radius=0.06, color=color) for k in range(3)])
            return g
        rteams = VGroup(*[team([rng.normal(m, s) for m, s in zip(ms, ss)], PAIR) for _ in range(6)])
        RC = 4.4
        t1 = VGroup(T("teams instead of pairs:", size=26, color=ACC), T("one point from each,", size=26),
                    T("drawn jointly", size=26)).arrange(DOWN, buff=0.12).move_to([RC, 1.5, 0])
        t2 = T("each team has a cost", size=26).move_to([RC, 0.0, 0])
        self.say("mm_def")
        self.play(FadeOut(VGroup(ax, bells, nl, bary, blab, bdef)), run_time=0.5)
        self.play(FadeIn(axes), FadeIn(sb3), FadeIn(nl3), run_time=0.7)
        self.cue("Instead of pairs")
        self.play(LaggedStart(*[FadeIn(t) for t in rteams], lag_ratio=0.15), FadeIn(t1), run_time=1.4)
        self.cue("Each team")
        self.play(FadeIn(t2), run_time=0.5)
        self.sync()

        Pm = Plane(-5, 7.5, 0, 1, -5.6, 1.6, -2.95, -1.95)
        maxis = Pm.hline(0)
        mlab = T("means", size=24, color=ACC).next_to(Pm.p(-5, 0), LEFT, buff=0.12)
        zq = NORM_Q
        oteams = VGroup(*[team(ms + ss * z, OPT) for z in zq])
        mdots = VGroup(*[Dot(Pm.p(mb + sb * z, 0), radius=0.07, color=ACC) for z in zq])
        mbell = Pm.density(xs, gauss(xs, mb, sb), 0, 1.1, ACC, fill=0.3)
        c1 = VGroup(T("team cost:", size=26), M(r"\sum_k \lambda_k\,(x_k - \bar x)^2", size=36)).arrange(RIGHT, buff=0.2)
        c1.move_to([RC, 1.9, 0])
        c2 = VGroup(M(r"\bar x = \sum_k \lambda_k\, x_k", size=36),
                    T("the weighted mean", size=24, color=MUTED)).arrange(DOWN, buff=0.12).move_to([RC, 0.8, 0])
        c3 = legend_line("the cheapest teams", OPT).move_to([RC, -0.4, 0])
        c4 = VGroup(T("their means are distributed", size=26, color=ACC),
                    T("as the barycenter", size=26, color=ACC),
                    T("(course book)", size=24, color=MUTED)).arrange(DOWN, buff=0.1)
        c4.move_to([RC, -1.75, 0])
        self.say("mm_bar")
        self.play(FadeOut(VGroup(t1, t2)), run_time=0.4)
        self.play(FadeIn(c1), run_time=0.6)
        self.cue("its weighted mean")
        self.play(FadeIn(c2), run_time=0.5)
        self.cue("Take the cheapest")
        self.play(FadeOut(rteams), LaggedStart(*[FadeIn(t) for t in oteams], lag_ratio=0.08), FadeIn(c3),
                  run_time=1.2)
        self.cue("and record")
        self.play(FadeIn(maxis), FadeIn(mlab), LaggedStart(*[FadeIn(d, shift=0.3 * DOWN) for d in mdots],
                                                          lag_ratio=0.08), run_time=1.0)
        self.cue("the course book shows")
        self.play(FadeIn(mbell), FadeIn(c4), run_time=0.8)
        self.sync()

        # ---- two distributions: the barycenter is McCann's interpolation
        S = Plane(-4, 11, 0, 1, -5.9, 1.9, -2.3, 1.5)
        a0, a1 = bell_pair(S, scale=2.0)
        frame = space_time(S, (-2, 0, 2, 4, 6, 8, 10))
        plines = VGroup(*[Line(S.p(z, 0), S.p(4 + 2 * z, 1), color=OPT, stroke_width=2.5) for z in NORM_Q])
        th = D["bar_t"]
        mid = VGroup(*[Dot(S.p(z + th * (4 + z), th), radius=0.07, color=ACC) for z in NORM_Q])
        sx = np.linspace(-4, 11, 300)
        hbell = S.density(sx, gauss(sx, D["bar_mean"], D["bar_sd"]), th, 2.0, ACC, fill=0.25)
        RC2 = 4.55
        w1 = M(r"\text{weights } 1 - t,\ t", size=34).move_to([RC2, 2.3, 0])
        w2 = M(r"\text{team cost} = t(1 - t)\,|x - y|^2", size=34, color=ACC)
        fit(w2, CW).move_to([RC2, 1.5, 0])
        w3 = VGroup(T("best teams: the optimal pairs", size=24, color=OPT),
                    T("means: McCann's points at t", size=24, color=OPT)).arrange(DOWN, buff=0.12).move_to([RC2, 0.4, 0])
        tfr = Fraction(th).limit_denominator(10)
        w4 = M(rf"t = \tfrac{{{tfr.numerator}}}{{{tfr.denominator}}}:\ \ \mathcal{{N}}({nice(D['bar_mean'])},\ "
               rf"{nice(D['bar_sd'], 1)}^2)", size=36, color=ACC).move_to([RC2, -0.8, 0])
        self.say("mm_two")
        self.play(FadeOut(VGroup(axes, sb3, nl3, oteams, maxis, mlab, mdots, mbell, c1, c2, c3, c4)), run_time=0.6)
        self.play(FadeIn(frame), FadeIn(a0), FadeIn(a1), FadeIn(w1), run_time=0.7)
        self.cue("the team cost is")
        self.play(FadeIn(w2), run_time=0.6)
        self.cue("So the best teams")
        self.play(LaggedStart(*[Create(l) for l in plines], lag_ratio=0.06), FadeIn(w3[0]), run_time=1.0)
        self.cue("and their weighted means")
        self.play(FadeIn(w3[1]), LaggedStart(*[FadeIn(d, scale=1.4) for d in mid], lag_ratio=0.06), run_time=0.8)
        self.cue("For the running")
        self.play(FadeIn(hbell), FadeIn(w4), run_time=0.8)
        self.sync()

        tt = ValueTracker(th)
        mbel = always_redraw(lambda: S.density(sx, gauss(sx, 4 * tt.get_value(), 1 + tt.get_value()), tt.get_value(),
                                               2.0, ACC, fill=0.25))
        mdot = always_redraw(lambda: VGroup(*[Dot(S.p(z + tt.get_value() * (4 + z), tt.get_value()), radius=0.07,
                                                  color=ACC) for z in NORM_Q]))
        lk = VGroup(T("the motion of part 1:", size=26),
                    T("at each time t, a weighted", size=26, color=ACC),
                    T("barycenter of start and end", size=26, color=ACC)).arrange(DOWN, buff=0.12).move_to([RC2, 0.0, 0])
        self.say("mm_link")
        self.remove(hbell, mid)
        self.add(mbel, mdot)
        self.play(FadeOut(VGroup(w1, w3, w4)), run_time=0.4)
        self.play(FadeIn(lk), run_time=0.6)
        self.play(tt.animate.set_value(1.0), run_time=1.5)
        self.play(tt.animate.set_value(0.0), run_time=2.0)
        self.play(tt.animate.set_value(0.5), run_time=1.2)
        mbel.clear_updaters()
        mdot.clear_updaters()
        self.end()


# ================================================================== S35
class S35_Summary(PScene):
    def construct(self):
        head = self.section("", "Summary")
        head[0].remove(head[0][0])                          # no chapter number: drop the empty text
        texts = ["continuity; cheapest: no swirl",
                 "least action = W₂²: McCann",
                 "flow matching: average segment velocities",
                 "W₂²  ≤  map  ≤  action  ≤  pairs",
                 "optimal: line, commuting, OT coupling"]
        rows = VGroup(*[T(s, size=30) for s in texts]).arrange(DOWN, buff=0.62, aligned_edge=LEFT)
        rows.move_to([0.9, -0.3, 0])
        rows[1].set_color(OPT)

        def icon(k):
            c = ORIGIN
            if k == 0:      # a cell with flux in and out
                sq = Square(0.42, color=INK, stroke_width=2)
                return VGroup(sq, Arrow(c + 0.6 * LEFT, c + 0.2 * LEFT, buff=0, color=FLOW, stroke_width=3,
                                        tip_length=0.12),
                              Arrow(c + 0.2 * RIGHT, c + 0.6 * RIGHT, buff=0, color=FLOW, stroke_width=3,
                                    tip_length=0.12))
            if k == 1:      # McCann's straight lines
                return VGroup(*[Line(c + np.array([x0, -0.25, 0]), c + np.array([0.15 + 2 * x0, 0.25, 0]),
                                     color=OPT, stroke_width=3) for x0 in (-0.3, -0.1, 0.1, 0.3)])
            if k == 2:      # crossing segments and their average
                return VGroup(Line(c + np.array([-0.45, -0.25, 0]), c + np.array([0.45, 0.25, 0]), color=PAIR,
                                   stroke_width=3),
                              Line(c + np.array([-0.45, 0.25, 0]), c + np.array([0.45, -0.25, 0]), color=PAIR,
                                   stroke_width=3),
                              Arrow(c + 0.45 * LEFT, c + 0.5 * RIGHT, buff=0, color=FLOW, stroke_width=4,
                                    tip_length=0.12))
            if k == 3:      # four bars that do not decrease
                hs, cs = [0.2, 0.3, 0.38, 0.5], [OPT, FLOW, FLOW, PAIR]
                return VGroup(*[Rectangle(width=0.16, height=h, fill_color=cc, fill_opacity=0.9, stroke_width=0)
                                .move_to(c + np.array([-0.3 + 0.2 * i, -0.25 + h / 2, 0]))
                                for i, (h, cc) in enumerate(zip(hs, cs))])
            # two ellipses with the same axes
            e1 = Ellipse(width=0.9, height=0.36, color=SRC, stroke_width=3)
            e2 = Ellipse(width=0.4, height=0.56, color=TGT, stroke_width=3)
            return VGroup(e1, e2).move_to(c)
        icons = VGroup(*[icon(k).move_to(r.get_left() + 0.75 * LEFT) for k, r in enumerate(rows)])
        notall = tag("not always", BAD, size=24).next_to(rows[4], RIGHT, buff=0.35)
        self.say("sum_1")
        self.play(FadeIn(head), run_time=0.6)
        self.sync()
        for k, key in enumerate(["sum_2", "sum_3", "sum_4", "sum_5", "sum_6"]):
            self.say(key)
            self.play(FadeIn(icons[k]), FadeIn(rows[k], shift=0.1 * UP), run_time=0.7)
            if key == "sum_6":
                self.cue("Not in general")
                self.play(FadeIn(notall, scale=1.1), run_time=0.5)
            self.sync()

        nxt = VGroup(T("Next lecture", size=30, color=ACC, weight=BOLD),
                     T("entropic optimal transport", size=36),
                     T("and Sinkhorn's algorithm", size=36),
                     T("the soft pairing of the Schrödinger bridge", size=26, color=MUTED)).arrange(DOWN, buff=0.25)
        nxt.move_to(0.5 * UP)
        thanks = T("Thank you for watching", size=30, color=INK).next_to(nxt, DOWN, buff=0.8)
        self.say("sum_next")
        self.play(FadeOut(VGroup(head, rows, icons, notall)), run_time=0.6)
        self.play(FadeIn(nxt[0]), FadeIn(nxt[1]), FadeIn(nxt[2]), run_time=0.7)
        self.cue("which computes")
        self.play(FadeIn(nxt[3]), run_time=0.5)
        self.cue("Thank you")
        self.play(FadeIn(thanks), run_time=0.6)
        self.end()
