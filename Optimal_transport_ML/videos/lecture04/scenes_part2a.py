"""Part 2 of the Lecture 4 film, scenes S15 to S20: the introduction of part 2, Brenier's theorem (chapter 5)
and the start of semi-discrete transport (chapter 6).
Every number on screen comes from data/l4.json or data/cells.npz (data/compute.py), through l4lib, or is a
simple exact fraction stated in the narration (1/3, 1/2, 2/3)."""

from l4lib import *
from narration import tts_text

THIRD = 1 / 3
# the running example (alpha = U[0, 1] -> 1/3 delta_0 + 2/3 delta_1): checks that the fractions written on
# screen are the computed values
assert abs(D["re_cost"] - 1 / 9) < 1e-9
assert abs(D["re_psi"][0]) < 1e-9 and abs(D["re_psi"][1] - THIRD) < 1e-9
assert abs(D["re_phistar_1"] - THIRD) < 1e-6
assert abs(D["brenier_split"][0] - 0.5) < 1e-9 and abs(D["brenier_split"][1] - 0.5) < 1e-9
CELLS = load_npz("cells.npz")
LC_Y = np.array(D["lc_Y"])
LC_B = np.array(D["lc_b"])
V_END = np.array(CELLS["v"][-1])          # the prices at the end of the gradient ascent (chapter 6)


def MM(*parts, size=40, color=INK):
    """A formula in several pieces (colour or reveal them one by one): MM(r"f(x)", r"+", r"g(y)")[2]."""
    return MathTex(*parts, font_size=size, color=color)


def rgb255(color):
    h = ManimColor(color).to_hex()
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], dtype=float)


def blob_image(side, color=SRC, alpha=0.8, n=180):
    """A smooth density in the plane, drawn as one raster image (orange, transparent where there is no mass)."""
    u = np.linspace(-1, 1, n)
    X, Y = np.meshgrid(u, -u)
    d = np.exp(-((X + 0.25) ** 2 + (Y - 0.2) ** 2) / 0.16) + 0.75 * np.exp(-((X - 0.35) ** 2 + (Y + 0.3) ** 2) / 0.1)
    d += 0.35 * np.exp(-((X - 0.3) ** 2 + (Y - 0.5) ** 2) / 0.08)
    d /= d.max()
    img = np.zeros((n, n, 4))
    img[..., :3] = rgb255(color)
    img[..., 3] = 255 * alpha * d
    mob = ImageMobject(img.astype(np.uint8))
    mob.height = side
    return mob


def laguerre_polys(Y, v):
    """The Laguerre cells in the unit square for the squared distance: cell j holds the points x with
    |x - y_j|^2 - v_j <= |x - y_k|^2 - v_k for every k, i.e. 2 <x, y_k - y_j> <= |y_k|^2 - |y_j|^2 + v_j - v_k.
    Returns one list of corners per depot (each cell is the unit square clipped by these half-planes)."""
    out = []
    for j in range(len(Y)):
        poly = [np.array(p, float) for p in ((0, 0), (1, 0), (1, 1), (0, 1))]
        for k in range(len(Y)):
            if k == j:
                continue
            a = 2 * (Y[k] - Y[j])
            b = Y[k] @ Y[k] - Y[j] @ Y[j] + v[j] - v[k]
            new = []
            for i in range(len(poly)):
                p, q = poly[i], poly[(i + 1) % len(poly)]
                fp, fq = a @ p - b, a @ q - b
                if fp <= 0:
                    new.append(p)
                if fp * fq < 0:
                    new.append(p + fp / (fp - fq) * (q - p))
            poly = new
            if not poly:
                break
        out.append(poly)
    return out


CELL_TINT = [0.12, 0.26, 0.40, 0.26, 0.12]   # one light tint of blue per depot (neighbours differ)


def cell_mobs(SQ, v, wall=INK, sw=2.0):
    g = VGroup()
    for j, poly in enumerate(laguerre_polys(LC_Y, v)):
        if len(poly) >= 3:
            g.add(Polygon(*[SQ.p(*p) for p in poly], stroke_color=wall, stroke_width=sw, stroke_opacity=0.85,
                          fill_color=TGT, fill_opacity=CELL_TINT[j]))
        else:
            g.add(VMobject())
    return g


def running_picture(cx, cy, w=4.4, hb=0.9, gap=2.0, names=True):
    """The running example: the source line below (orange block of height 1 on [0, 1]), the target line above
    (blue bars of masses 1/3 at 0 and 2/3 at 1), and the green arrows of the optimal plan (first third -> 0,
    the rest -> 1). Returns the Plane and a dict of the pieces."""
    P = Plane(-0.15, 1.15, 0, 1, cx - w / 2, cx + w / 2, cy - gap / 2, cy + gap / 2)
    d = {}
    d["axes"] = running_axes(P, 0, 1)
    d["block"] = uniform_block(P, 0, hb)
    d["bars"] = VGroup(atom(P, 0, 1, hb / 3), atom(P, 1, 1, 2 * hb / 3))
    d["blab"] = VGroup(T("1/3", size=22, color=TGT).next_to(d["bars"][0], UP, buff=0.1),
                       T("2/3", size=22, color=TGT).next_to(d["bars"][1], UP, buff=0.1))

    def arr(x, y):
        return Arrow(P.p(x, 0) + (hb + 0.08) * UP, P.p(y, 1) + 0.06 * DOWN, buff=0, color=PLAN, stroke_width=3,
                     tip_length=0.14, max_tip_length_to_length_ratio=0.2)
    d["a0"] = VGroup(*[arr(x, 0) for x in (0.04, 0.17, 0.3)])
    d["a1"] = VGroup(*[arr(x, 1) for x in (0.38, 0.53, 0.68, 0.83, 0.97)])
    if names:
        d["names"] = VGroup(M(r"\alpha", size=32, color=SRC).move_to(P.p(-0.15, 0) + 0.3 * LEFT + 0.45 * UP),
                            M(r"\beta", size=32, color=TGT).move_to(P.p(-0.15, 1) + 0.3 * LEFT + 0.3 * UP))
    return P, d


class P2(RScene):
    """RScene plus at(phrase): wait until the narration of the current beat reaches a phrase (its position is
    estimated from the share of the spoken text that comes before it)."""

    def at(self, phrase, lead=0.2):
        key, t0 = self._timeline[-1]["key"], self._timeline[-1]["t"]
        text = NARRATION[key]
        i = text.find(phrase)
        assert i >= 0, f"{phrase!r} is not in beat {key}"
        frac = len(tts_text(text[:i]).rstrip()) / max(len(tts_text(text)), 1)
        self.hold(t0 + frac * self.dur(key) - lead - self.renderer.time)

    def rest(self, x=1.0):
        """Wait until x seconds before the end of the current clip."""
        self.hold(max(self.remaining() - x, 0.3))

    def new_head(self, old, number, title, *also_out):
        head = self.section(number, title)
        self.play(FadeOut(old), *[FadeOut(m) for m in also_out], FadeIn(head), run_time=0.6)
        return head


# ================================================================== S15
class S15_Intro2(P2):
    def construct(self):
        sup = T("Optimal Transport for Machine Learning  ·  Lecture 4", size=28, color=MUTED)
        t1 = T("Duality", size=72, weight=BOLD)
        part = T("Part 2: what duality gives", size=40, color=ACC, weight=BOLD)
        title = VGroup(sup, t1, part).arrange(DOWN, buff=0.4)
        self.say("i2_hello")
        self.play(FadeIn(sup), run_time=0.8)
        self.play(FadeIn(t1, shift=0.2 * UP), run_time=0.8)
        self.at("what duality gives")
        self.play(FadeIn(part, shift=0.2 * UP), run_time=0.8)
        self.sync()

        # reminder of part 1
        head = self.section("Part 2", "A reminder of part 1")
        XL, XF = -6.4, -2.3

        def row(label, formula, y):
            lab = T(label, size=26, color=MUTED)
            lab.move_to([XL, y, 0], aligned_edge=LEFT)
            formula.move_to([XF, y, 0], aligned_edge=LEFT)
            return VGroup(lab, formula)

        f1 = MM(r"f(x)", r"+", r"g(y)", r"\le c(x, y)", size=40)
        f1[0].set_color(SRC)
        f1[2].set_color(TGT)
        f2 = MM(r"\int f\, d\alpha", r"+", r"\int g\, d\beta", size=40)
        f2[0].set_color(SRC)
        f2[2].set_color(TGT)
        f3 = boxed(M(r"\min\ \text{cost} = \max\ \text{bill}", size=40), color=ACC, buff=0.18)
        f4 = M(r"\text{mass only where } s = c - f - g = 0", size=38)
        f4[0].set_color(PLAN)
        f5 = VGroup(M(r"f^c(y) = \min_x\ c(x, y) - f(x)", size=38, color=TGT),
                    T("the c-transform", size=24, color=MUTED)).arrange(RIGHT, buff=0.4)
        rows = [row("admissible prices", f1, 2.15), row("the bill", f2, 1.15), row("duality", f3, 0.05),
                row("optimal prices", f4, -1.1), row("best answer to f", f5, -2.2)]
        self.say("i2_recall")
        self.play(FadeOut(title), FadeIn(head), run_time=0.7)
        self.at("Prices f and g")
        self.play(FadeIn(rows[0][0]), FadeIn(f1[0]), run_time=0.5)
        self.at("plus g of y")
        self.play(FadeIn(f1[1]), FadeIn(f1[2]), run_time=0.5)
        self.at("never exceeds")
        self.play(FadeIn(f1[3]), run_time=0.5)
        self.at("The bill is")
        self.play(FadeIn(rows[1][0]), FadeIn(f2[0]), run_time=0.6)
        self.at("plus the integral of g")
        self.play(FadeIn(f2[1]), FadeIn(f2[2]), run_time=0.6)
        self.at("The cheapest plan")
        self.play(FadeIn(rows[2]), run_time=0.7)
        self.sync()

        self.say("i2_recall2")
        self.hold(0.4)
        self.play(FadeIn(rows[3]), run_time=0.7)
        self.at("And the best g")
        self.play(FadeIn(rows[4][0]), FadeIn(f5[1]), run_time=0.6)
        self.at("the smallest value")
        self.play(FadeIn(f5[0]), run_time=0.7)
        self.sync()

        # the two examples
        sh = Shipping(xw=-5.0, xs=-2.2, y0=-0.1, dy=1.15, size=0.5)
        arrows = sh.plan_arrows(P_OPT, scale=22)
        st = T("shipping example", size=28, color=ACC, weight=BOLD).move_to([-3.6, 2.3, 0])
        sc = T(f"cheapest cost {num(D['sh_cost_opt'])}", size=28, color=PLAN).move_to([-3.6, -2.55, 0])
        P, rp = running_picture(3.7, -0.35, w=4.6)
        rt = T("running example", size=28, color=ACC, weight=BOLD).move_to([3.6, 2.3, 0])
        rc = T("cost 1/9 for the squared distance", size=28, color=PLAN).move_to([3.6, -2.55, 0])
        self.say("i2_running")
        self.play(FadeOut(VGroup(*rows)), run_time=0.6)
        self.at("The shipping example")
        self.play(FadeIn(st), FadeIn(sh), run_time=0.8)
        self.at("cheapest cost")
        self.play(LaggedStart(*[GrowArrow(a) for a in arrows], lag_ratio=0.15), FadeIn(sc), run_time=1.0)
        self.at("And the running example")
        self.play(FadeIn(rt), FadeIn(rp["axes"]), run_time=0.6)
        self.at("a uniform block")
        self.play(FadeIn(rp["block"]), FadeIn(rp["names"][0]), run_time=0.6)
        self.at("sent onto")
        self.play(FadeIn(rp["bars"]), FadeIn(rp["blab"]), FadeIn(rp["names"][1]), run_time=0.6)
        self.play(LaggedStart(*[GrowArrow(a) for a in [*rp["a0"], *rp["a1"]]], lag_ratio=0.08), run_time=1.0)
        self.at("with cost")
        self.play(FadeIn(rc), run_time=0.6)
        self.sync()

        plan = bullets(["5  Brenier's theorem, proved with duality",
                        "6  Transport onto finitely many points: Laguerre cells",
                        "7  The W1 distance and its dual",
                        "8  Generative models and Wasserstein GANs"], size=30)
        phead = T("Part 2", size=34, color=ACC, weight=BOLD).next_to(plan, UP, buff=0.5).align_to(plan, LEFT)
        self.say("i2_plan")
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.6)
        self.play(FadeIn(phead, shift=0.1 * UP), run_time=0.6)
        for k, item in enumerate(plan):
            self.at(f"Chapter {k + 5}")
            self.play(FadeIn(item, shift=0.1 * UP), run_time=0.6)
        self.end()


# ================================================================== S16
class S16_Brenier(P2):
    def construct(self):
        head = chapter_card(self, 5, "Brenier's theorem", "br_title", header=("5.1", "Maps, and Brenier's theorem"))

        # a coupling may split, a map never splits
        ys, yt = -1.5, 1.2

        def dot(x, y, col):
            return Dot([x, y, 0], radius=0.1, color=col)

        def link(x0, x1, sw=4):
            return Arrow([x0, ys + 0.12, 0], [x1, yt - 0.12, 0], buff=0, color=PLAN, stroke_width=sw,
                         tip_length=0.18, max_tip_length_to_length_ratio=0.15)
        lines_l = VGroup(Line([-6.3, ys, 0], [-0.8, ys, 0], color=DIM), Line([-6.3, yt, 0], [-0.8, yt, 0], color=DIM))
        lines_r = lines_l.copy().shift(7.1 * RIGHT)
        side = VGroup(T("source", size=22, color=SRC).next_to(lines_l[0], DOWN, buff=0.15).align_to(lines_l, LEFT),
                      T("target", size=22, color=TGT).next_to(lines_l[1], UP, buff=0.15).align_to(lines_l, LEFT))
        side_r = side.copy().shift(7.1 * RIGHT)
        divider = DashedLine([0, -2.4, 0], [0, 2.3, 0], color=DIM, stroke_width=2)
        sx = -3.5
        split = VGroup(dot(sx, ys, SRC), dot(-5.0, yt, TGT), dot(-2.0, yt, TGT))
        split_arrows = VGroup(link(sx, -5.0, 5), link(sx, -2.0, 3))
        ctitle = T("coupling: may split", size=28, color=PLAN).move_to([-3.5, 2.3, 0])
        xs_r = [1.3, 2.4, 3.5, 4.6, 5.7]
        ts_r = [1.0, 1.8, 3.1, 4.8, 6.0]
        mp = VGroup(*[dot(x, ys, SRC) for x in xs_r], *[dot(x, yt, TGT) for x in ts_r])
        mp_arrows = VGroup(*[link(x, t) for x, t in zip(xs_r, ts_r)])
        mtitle = VGroup(T("map:", size=28, color=PLAN), M(r"x \mapsto T(x)", size=38, color=PLAN))
        mtitle.arrange(RIGHT, buff=0.2).move_to([3.5, 2.3, 0])
        xl = M(r"x", size=32, color=SRC).next_to(mp[2], DOWN, buff=0.15)
        txl = M(r"T(x)", size=32, color=TGT).next_to(mp[7], UP, buff=0.15)
        self.say("br_map")
        self.play(Create(lines_l), FadeIn(side), Create(divider), run_time=0.8)
        self.at("one source point")
        self.play(FadeIn(split), run_time=0.5)
        self.play(LaggedStart(*[GrowArrow(a) for a in split_arrows], lag_ratio=0.3), FadeIn(ctitle), run_time=1.0)
        self.at("A transport map")
        self.play(Create(lines_r), FadeIn(side_r), FadeIn(mp), run_time=0.8)
        self.at("each source point x")
        self.play(LaggedStart(*[GrowArrow(a) for a in mp_arrows], lag_ratio=0.15), FadeIn(mtitle), run_time=1.2)
        self.at("T of x")
        self.play(FadeIn(xl), FadeIn(txl), Indicate(mp_arrows[2], color=ACC), run_time=0.8)
        self.sync()
        pics = VGroup(lines_l, lines_r, side, side_r, divider, split, split_arrows, ctitle, mp, mp_arrows, mtitle,
                      xl, txl)

        # the theorem
        b0 = T("Brenier's theorem", size=32, color=ACC, weight=BOLD)
        b1 = VGroup(T("cost", size=28), M(r"c(x, y) = |x - y|^2", size=38),
                    T("in any dimension", size=28, color=MUTED)).arrange(RIGHT, buff=0.3)
        b2 = T("α, β: finite average squared distance to the origin", size=24, color=MUTED)
        b3 = T("If α has a density, then the optimal coupling", size=28)
        b4 = VGroup(T("is a map,", size=28), T("it is unique,", size=28), T("and", size=28),
                    M(r"T = \nabla\varphi", size=40, color=PHI), T("with φ convex", size=28, color=PHI))
        b4.arrange(RIGHT, buff=0.22)
        b4[3].shift(0.04 * UP)
        thm = VGroup(b0, b1, b2, b3, b4).arrange(DOWN, buff=0.32, aligned_edge=LEFT).move_to(0.2 * DOWN)
        b2.shift(0.12 * UP)
        frame = SurroundingRectangle(thm, buff=0.35, corner_radius=0.15, color=ACC, stroke_width=2)
        self.say("br_statement")
        self.play(FadeOut(pics), run_time=0.6)
        self.play(Create(frame), FadeIn(b0), run_time=0.7)
        self.at("the squared distance")
        self.play(FadeIn(b1), run_time=0.6)
        self.at("for distributions with")
        self.play(FadeIn(b2), run_time=0.6)
        self.at("If the source has a density")
        self.play(FadeIn(b3), run_time=0.6)
        self.at("is a map")
        self.play(FadeIn(b4[0]), run_time=0.4)
        self.at("it is unique")
        self.play(FadeIn(b4[1]), run_time=0.4)
        self.at("and it is the gradient")
        self.play(FadeIn(b4[2:]), run_time=0.6)
        nxt = T("gradients: explained next", size=24, color=MUTED).next_to(frame, DOWN, buff=0.3)
        self.at("Gradients are explained")
        self.play(FadeIn(nxt), run_time=0.5)
        self.sync()

        # what a density means
        dh = T("α has a density: the mass is spread out", size=28).move_to([0, 2.3, 0])
        side_len = 2.6
        boxes = VGroup(*[Square(side_len, color=DIM, stroke_width=2).move_to([x, -0.15, 0]) for x in (-4.4, 0, 4.4)])
        blob = blob_image(side_len - 0.1).move_to(boxes[0])
        pm = Dot(boxes[1].get_center(), radius=0.13, color=SRC)
        seg = Line(boxes[2].get_corner(DL) + 0.45 * (UP + RIGHT), boxes[2].get_corner(UR) + 0.45 * (DOWN + LEFT),
                   color=SRC, stroke_width=8)

        def cross(c, r=0.55):
            return VGroup(Line(c + r * (UL), c + r * (DR), color=BAD, stroke_width=6),
                          Line(c + r * (DL), c + r * (UR), color=BAD, stroke_width=6))
        x1, x2 = cross(boxes[1].get_center()), cross(boxes[2].get_center(), 0.75)
        labs = VGroup(T("spread out: allowed", size=24, color=INK), T("a single point", size=24, color=BAD),
                      T("a line", size=24, color=BAD))
        for l, b in zip(labs, boxes):
            l.next_to(b, DOWN, buff=0.25)
        zero = T("no set of zero volume carries any mass", size=28, color=ACC).move_to([0, -2.95, 0])
        self.say("br_density")
        self.play(FadeOut(VGroup(frame, thm, nxt)), run_time=0.5)
        self.play(FadeIn(dh), FadeIn(boxes[0]), FadeIn(blob), FadeIn(labs[0]), run_time=0.8)
        self.at("no single point")
        self.play(FadeIn(boxes[1]), FadeIn(pm), run_time=0.4)
        self.play(Create(x1), FadeIn(labs[1]), run_time=0.4)
        self.at(" line, or")
        self.play(FadeIn(boxes[2]), Create(seg), run_time=0.4)
        self.play(Create(x2), FadeIn(labs[2]), run_time=0.4)
        self.at("carries any mass", lead=0.8)
        self.play(FadeIn(zero), run_time=0.5)
        self.sync()
        dens = Group(dh, boxes, blob, pm, seg, x1, x2, labs, zero)

        # convex functions
        G = Plane(-1.6, 1.6, -0.9, 2.5, -6.4, -1.3, -2.9, 2.1)

        def phi(x):
            return 0.55 * x * x + 0.1 * x + 0.3

        def dphi(x):
            return 1.1 * x + 0.1
        xs = np.linspace(-1.6, 1.6, 81)
        gax = VGroup(Line(G.p(-1.6, 0), G.p(1.6, 0), color=DIM, stroke_width=2),
                     M(r"x", size=30, color=MUTED).next_to(G.p(1.6, 0), RIGHT, buff=0.12))
        curve = G.curve(xs, phi(xs), color=PHI, sw=5)
        clab = M(r"\varphi", size=36, color=PHI).move_to(G.p(-1.42, phi(-1.42) + 0.42))
        bowl = T("convex: shaped like a bowl", size=26, color=PHI).move_to([-3.85, 2.45, 0])
        ca, cb = -1.2, 1.1
        chord = DashedLine(G.p(ca, phi(ca)), G.p(cb, phi(cb)), color=ACC, stroke_width=4)
        cdots = VGroup(Dot(G.p(ca, phi(ca)), radius=0.07, color=ACC), Dot(G.p(cb, phi(cb)), radius=0.07, color=ACC))
        chl = T("every chord lies above", size=24, color=ACC).move_to(G.p(-0.05, 1.4))
        x0 = 0.6
        tan = Line(G.p(-0.3, phi(x0) + dphi(x0) * (-0.3 - x0)), G.p(1.6, phi(x0) + dphi(x0) * (1.6 - x0)),
                   color=ACC, stroke_width=4)
        tdot = Dot(G.p(x0, phi(x0)), radius=0.07, color=ACC)
        tl = T("the graph lies above each tangent", size=24, color=ACC).move_to(G.p(0.05, -0.55))
        head2 = self.section("5.2", "Convex functions and gradients")
        self.say("br_convex")
        self.play(FadeOut(dens), FadeOut(head), FadeIn(head2), run_time=0.6)
        head = head2
        self.at("A function is convex")
        self.play(Create(gax), Create(curve), FadeIn(clab), run_time=1.0)
        self.play(FadeIn(bowl), run_time=0.5)
        self.at("every chord")
        self.play(Create(chord), FadeIn(cdots), FadeIn(chl), run_time=0.8)
        self.at("Equivalently")
        self.play(Create(tan), FadeIn(tdot), FadeIn(tl), run_time=0.8)
        self.sync()

        # the gradient: one slope per coordinate
        Q = Plane(-1.7, 1.7, -1.7, 1.7, 1.4, 5.9, -2.85, 1.35)
        levels = (0.3, 0.8, 1.5, 2.4)
        tt = np.linspace(0, TAU, 121)
        conts = VGroup(*[VMobject(stroke_color=PHI, stroke_width=2.5, stroke_opacity=0.35 + 0.15 * k)
                         .set_points_as_corners(Q.ps(np.sqrt(c) * np.cos(tt), np.sqrt(c / 2) * np.sin(tt)))
                         for k, c in enumerate(levels)])
        qax = VGroup(Line(Q.p(-1.7, 0), Q.p(1.7, 0), color=DIM, stroke_width=2),
                     Line(Q.p(0, -1.7), Q.p(0, 1.7), color=DIM, stroke_width=2),
                     M(r"x_1", size=30, color=MUTED).next_to(Q.p(1.7, 0), RIGHT, buff=0.1),
                     M(r"x_2", size=30, color=MUTED).next_to(Q.p(0, 1.7), UP, buff=0.1))
        qt = T("in the plane: contour lines of a bowl φ", size=24, color=PHI).move_to([3.2, 2.45, 0])
        px = np.array([-0.8, np.sqrt((1.5 - 0.64) / 2)])     # a point on the contour line phi = 1.5
        gvec = np.array([2 * px[0], 4 * px[1]]) * 0.42
        pdot = Dot(Q.p(*px), radius=0.08, color=INK)
        pl = M(r"x", size=30).next_to(pdot, UR, buff=0.06)
        a1 = arrow_vec(Q.p(*px), Q.p(px[0] + gvec[0], px[1]), color=INK, sw=4, tip=0.16)
        a2 = arrow_vec(Q.p(*px), Q.p(px[0], px[1] + gvec[1]), color=INK, sw=4, tip=0.16)
        a1l = T("slope along x1", size=22).next_to(a1, DOWN, buff=0.14).align_to(a1, RIGHT).shift(0.1 * LEFT)
        a2l = T("slope along x2", size=22).next_to(a2, RIGHT, buff=0.12).shift(0.15 * UP)
        for l in (a1l, a2l):
            l.set_stroke(BG, width=6, background=True)
        ga = arrow_vec(Q.p(*px), Q.p(*(px + gvec)), color=ACC, sw=6, tip=0.22)
        gl = M(r"\nabla\varphi(x)", size=34, color=ACC).next_to(ga.get_end(), LEFT, buff=0.12).shift(0.1 * UP)
        gl2 = T("steepest climb", size=22, color=ACC).next_to(gl, DOWN, buff=0.1).align_to(gl, RIGHT).shift(0.35 * LEFT)
        for l in (gl, gl2):
            l.set_stroke(BG, width=6, background=True)
        tk = ValueTracker(x0)

        def moving_tangent():
            x = tk.get_value()
            lo, hi = x - 0.75, x + 0.75
            return VGroup(Line(G.p(lo, phi(x) + dphi(x) * (lo - x)), G.p(hi, phi(x) + dphi(x) * (hi - x)),
                               color=ACC, stroke_width=4), Dot(G.p(x, phi(x)), radius=0.07, color=ACC))
        mt = always_redraw(moving_tangent)
        deriv = VGroup(T("on the line:", size=26, color=ACC), M(r"\nabla\varphi = \varphi'", size=34, color=ACC),
                       T("never decreases", size=26, color=ACC)).arrange(RIGHT, buff=0.2)
        deriv.move_to([-6.4, -3.35, 0], aligned_edge=LEFT)
        self.say("br_gradient")
        self.play(FadeIn(qt), Create(qax), Create(conts), run_time=1.0)
        self.at("one slope per coordinate")
        self.play(FadeIn(pdot), FadeIn(pl), GrowArrow(a1), FadeIn(a1l), run_time=0.7)
        self.play(GrowArrow(a2), FadeIn(a2l), run_time=0.7)
        self.at("The gradient of phi")
        self.play(GrowArrow(ga), FadeIn(gl), run_time=0.8)
        self.at("It points in the direction")
        self.play(FadeIn(gl2), run_time=0.5)
        self.at("On the line")
        self.play(FadeOut(VGroup(tan, tdot, tl, chord, cdots, chl)), FadeIn(mt), FadeIn(deriv), run_time=0.6)
        tk.set_value(x0)
        self.play(tk.animate.set_value(-1.1), run_time=0.8)
        self.play(tk.animate.set_value(1.25), run_time=max(self.remaining() - 0.6, 1.0), rate_func=linear)
        self.sync()
        mt.clear_updaters()

        # on the line: Brenier's map keeps the order
        ys2, yt2 = -1.9, 1.0
        lines2 = VGroup(Line([0.9, ys2, 0], [6.4, ys2, 0], color=DIM), Line([0.9, yt2, 0], [6.4, yt2, 0], color=DIM))
        side2 = VGroup(T("source", size=22, color=SRC).next_to(lines2[0], DOWN, buff=0.15).align_to(lines2, LEFT),
                       T("target", size=22, color=TGT).next_to(lines2[1], UP, buff=0.15).align_to(lines2, LEFT))
        xs2 = [1.3, 2.1, 2.9, 3.7, 4.5, 5.3, 6.0]
        ts2 = [1.1, 1.5, 2.3, 3.5, 4.4, 5.6, 6.2]
        ords = VGroup(*[Dot([x, ys2, 0], radius=0.08, color=SRC) for x in xs2],
                      *[Dot([t, yt2, 0], radius=0.08, color=TGT) for t in ts2])
        ord_arrows = VGroup(*[Arrow([x, ys2 + 0.1, 0], [t, yt2 - 0.1, 0], buff=0, color=PLAN, stroke_width=4,
                                    tip_length=0.16, max_tip_length_to_length_ratio=0.12) for x, t in zip(xs2, ts2)])
        ol = T("arrows never cross: the order is kept", size=24, color=PLAN).move_to([3.65, 2.05, 0])
        self.say("br_line")
        self.play(FadeOut(VGroup(qt, qax, conts, pdot, pl, a1, a2, a1l, a2l, ga, gl, gl2)), run_time=0.5)
        self.play(Create(lines2), FadeIn(side2), FadeIn(ords), run_time=0.6)
        self.at("never decreases")
        self.play(LaggedStart(*[GrowArrow(a) for a in ord_arrows], lag_ratio=0.12), run_time=1.2)
        self.at("it keeps the order")
        self.play(FadeIn(ol), run_time=0.5)
        self.sync()

        # the plan of the proof
        steps = bullets(["1  Simplify the cost",
                         "2  Meet the Legendre transform",
                         "3  Show that the potential φ is convex",
                         "4  Read the map off the contact set"], size=32, buff=0.4).move_to(0.2 * DOWN)
        lead = T("The proof uses duality", size=30, color=ACC).next_to(steps, UP, buff=0.55).align_to(steps, LEFT)
        head3 = self.section("5.3", "The proof, in four steps")
        self.say("br_steps")
        self.play(FadeOut(Group(*[m for m in self.mobjects if m is not head])), FadeOut(head), FadeIn(head3),
                  run_time=0.6)
        head = head3
        self.play(FadeIn(lead), run_time=0.5)
        for word, s in zip(("One:", "Two:", "Three:", "Four:"), steps):
            self.at(word)
            self.play(FadeIn(s, shift=0.1 * UP), run_time=0.5)
        self.end()


# ================================================================== S17
class S17_Simplify(P2):
    def construct(self):
        head = self.section("5.4", "Step 1: simplify the cost")
        e = MM(r"|x - y|^2", r"=", r"|x|^2", r"+", r"|y|^2", r"-", r"2\langle x, y\rangle", size=48)
        e[6].set_color(ACC)
        e.move_to([0, 2.05, 0])
        n1 = VGroup(M(r"|x|^2 = x_1^2 + x_2^2", size=38), T("the squared length of x", size=24, color=MUTED))
        n2 = VGroup(M(r"\langle x, y\rangle = x_1 y_1 + x_2 y_2", size=38),
                    T("coordinates pair by pair, then add", size=24, color=MUTED))
        n3 = VGroup(T("on the line:", size=26), M(r"\langle x, y\rangle = x\,y", size=38))
        for n in (n1, n2, n3):
            n.arrange(RIGHT, buff=0.4)
        vec = T("for vectors, in the plane:", size=26, color=MUTED)
        notes = VGroup(vec, n1, n2, n3).arrange(DOWN, buff=0.4, aligned_edge=LEFT).move_to([0, -0.5, 0])
        n3.shift(0.25 * DOWN)
        self.say("co_expand")
        self.play(FadeIn(head), run_time=0.5)
        self.play(Write(e[0]), run_time=0.8)
        self.at("equals x squared")
        self.play(FadeIn(e[1]), FadeIn(e[2]), run_time=0.5)
        self.at("plus y squared")
        self.play(FadeIn(e[3]), FadeIn(e[4]), run_time=0.5)
        self.at("minus 2 times")
        self.play(FadeIn(e[5]), FadeIn(e[6]), run_time=0.6)
        self.at("For vectors")
        self.play(FadeIn(vec), FadeIn(n1), run_time=0.6)
        self.at("and the dot product")
        self.play(FadeIn(n2), run_time=0.6)
        self.at("On the line")
        self.play(FadeIn(n3), run_time=0.6)
        self.sync()

        k1 = VGroup(M(r"\int |x|^2\, d\pi = \int |x|^2\, d\alpha", size=38),
                    T("depends only on α", size=24, color=MUTED)).arrange(RIGHT, buff=0.45)
        k2 = VGroup(M(r"\int |y|^2\, d\pi = \int |y|^2\, d\beta", size=38),
                    T("depends only on β", size=24, color=MUTED)).arrange(RIGHT, buff=0.45)
        ks = VGroup(k1, k2).arrange(DOWN, buff=0.5, aligned_edge=LEFT).move_to([0, -0.55, 0])
        anyc = T("π: any coupling of α and β", size=24, color=PLAN).next_to(ks, DOWN, buff=0.5)
        br = Brace(e[6], DOWN, color=ACC, buff=0.12)
        brl = T("the only term that depends on π", size=24, color=ACC).next_to(br, DOWN, buff=0.1)
        self.say("co_constant")
        self.play(FadeOut(notes), run_time=0.5)
        self.at("the average of x squared")
        self.play(FadeIn(k1[0]), FadeIn(anyc), run_time=0.7)
        self.at("it only depends")
        self.play(FadeIn(k1[1]), run_time=0.5)
        self.at("The same holds")
        self.play(FadeIn(k2), run_time=0.7)
        self.at("So only the last term")
        self.play(e[2].animate.set_color(DIM), e[4].animate.set_color(DIM), GrowFromCenter(br), FadeIn(brl),
                  run_time=0.8)
        self.sync()

        m1 = MM(r"\min_\pi \int |x - y|^2\, d\pi", r"\iff", r"\max_\pi \int \langle x, y\rangle\, d\pi", size=40)
        m1[2].set_color(ACC)
        m1.move_to([0, 0.15, 0])
        ys_, yt_ = -3.0, -1.55
        xs_ = [-3.2, -2.0, -0.8, 0.4, 1.6]
        ts_ = [-2.8, -1.5, -0.1, 0.9, 2.1]
        axes1 = VGroup(Line([-3.6, ys_, 0], [2.5, ys_, 0], color=DIM), Line([-3.6, yt_, 0], [2.5, yt_, 0], color=DIM))
        sdots = VGroup(*[Dot([x, ys_, 0], radius=0.08, color=SRC) for x in xs_])
        tdots = VGroup(*[Dot([t, yt_, 0], radius=0.08, color=TGT) for t in ts_])
        pairs = VGroup(*[Arrow([x, ys_ + 0.1, 0], [t, yt_ - 0.1, 0], buff=0, color=PLAN, stroke_width=4,
                               tip_length=0.15, max_tip_length_to_length_ratio=0.2) for x, t in zip(xs_, ts_)])
        nm = VGroup(M(r"x", size=30, color=SRC).next_to(axes1[0], LEFT, buff=0.2),
                    M(r"y", size=30, color=TGT).next_to(axes1[1], LEFT, buff=0.2))
        pl = VGroup(T("on the line:", size=24), T("large x with large y", size=24, color=PLAN),
                    T("small with small", size=24, color=PLAN)).arrange(DOWN, buff=0.12, aligned_edge=LEFT)
        pl.move_to([4.6, -2.25, 0])
        self.say("co_max")
        self.play(FadeOut(ks), FadeOut(anyc), run_time=0.5)
        self.play(Write(m1[0]), run_time=0.9)
        self.at("is the same as maximising")
        self.play(FadeIn(m1[1]), Write(m1[2]), run_time=0.9)
        self.at("The best coupling pairs")
        self.play(Create(axes1), FadeIn(nm), FadeIn(sdots), FadeIn(tdots), run_time=0.7)
        self.at("on the line, large values")
        self.play(LaggedStart(*[GrowArrow(a) for a in pairs], lag_ratio=0.15), FadeIn(pl), run_time=1.2)
        self.sync()

        p1 = MM(r"f(x)", r"= |x|^2 - 2", r"\varphi(x)", size=40)
        p1[0].set_color(SRC)
        p1[2].set_color(PHI)
        p2 = MM(r"g(y)", r"= |y|^2 - 2", r"\psi(y)", size=40)
        p2[0].set_color(TGT)
        p2[2].set_color(TGT)
        p1.move_to([-3.4, 2.1, 0])
        p2.move_to([3.4, 2.1, 0])
        p3 = MM(r"f(x)", r"+", r"g(y)", r"\le |x - y|^2", size=40)
        p3[0].set_color(SRC)
        p3[2].set_color(TGT)
        p3.move_to([0, 0.95, 0])
        p4 = M(r"|x|^2 - 2\varphi(x) + |y|^2 - 2\psi(y) \le |x|^2 + |y|^2 - 2\langle x, y\rangle", size=36)
        p4.move_to([0, -0.05, 0])
        p5c = MM(r"\iff", r"\varphi(x)", r"+", r"\psi(y)", r"\ge \langle x, y\rangle", size=46)
        p5c[1].set_color(PHI)
        p5c[3].set_color(TGT)
        p5 = boxed(p5c, color=ACC, buff=0.22).move_to([0, -1.35, 0])
        self.say("co_prices")
        self.play(FadeOut(VGroup(e, br, brl, m1, axes1, nm, sdots, tdots, pairs, pl)), run_time=0.6)
        self.at("Write f of x")
        self.play(FadeIn(p1), run_time=0.7)
        self.at("and g of y")
        self.play(FadeIn(p2), run_time=0.7)
        self.at("Then the rule")
        self.play(FadeIn(p3), run_time=0.6)
        self.play(FadeIn(p4), run_time=0.8)
        self.at("becomes")
        self.play(FadeIn(p5), run_time=0.8)
        self.sync()

        b1 = M(r"\text{bill} = \int f\, d\alpha + \int g\, d\beta = \text{const} - 2\Big(\int \varphi\, d\alpha + "
               r"\int \psi\, d\beta\Big)", size=36).move_to([0, -0.45, 0])
        b2 = boxed(M(r"\max\ \text{bill} \iff \min\ \int \varphi\, d\alpha + \int \psi\, d\beta", size=42, color=ACC),
                   color=ACC, buff=0.22).move_to([0, -2.0, 0])
        tl = T("the problem turns around", size=24, color=MUTED).next_to(b2, DOWN, buff=0.25)
        self.say("co_bill")
        self.play(FadeOut(p3), FadeOut(p4), p5.animate.move_to([0, 0.95, 0]), run_time=0.6)
        self.play(Write(b1), run_time=1.4)
        self.at("becomes minimising")
        self.play(FadeIn(b2), FadeIn(tl), run_time=0.7)
        self.sync()

        r1 = M(r"\varphi(x) = \frac{x^2 - f(x)}{2}", size=40)
        r2 = M(r"f(x) = \min\big(x^2,\ (x - 1)^2 - \tfrac13\big)", size=34, color=SRC)
        r2l = T("f of the running example (chapter 3)", size=22, color=MUTED)
        r3 = M(r"\varphi(x) = \max\big(0,\ x - \tfrac13\big)", size=42, color=PHI)
        r4 = M(r"\psi(0) = 0, \quad \psi(1) = \tfrac13", size=38, color=TGT)
        col = VGroup(r1, r2, r2l, r3, r4).arrange(DOWN, buff=0.32).move_to([-3.4, -0.9, 0])
        r2l.shift(0.15 * UP)
        R = Plane(-0.12, 1.15, -0.12, 0.75, 0.9, 6.3, -2.6, 0.9)
        rax = VGroup(Line(R.p(-0.12, 0), R.p(1.15, 0), color=DIM, stroke_width=2),
                     Line(R.p(0, 0), R.p(0, 0.75), color=DIM, stroke_width=2))
        for tk, lb in ((0, "0"), (THIRD, "1/3"), (1, "1")):
            rax.add(Line(R.p(tk, 0) + 0.06 * UP, R.p(tk, 0) + 0.06 * DOWN, color=DIM, stroke_width=2))
            rax.add(T(lb, size=22, color=MUTED).next_to(R.p(tk, 0), DOWN, buff=0.12))
        rax.add(M(r"x", size=30, color=MUTED).next_to(R.p(1.15, 0), RIGHT, buff=0.1))
        graph = VMobject(stroke_color=PHI, stroke_width=5).set_points_as_corners(
            [R.p(0, 0), R.p(THIRD, 0), R.p(1, 2 * THIRD)])
        flat = T("flat", size=24, color=PHI).next_to(R.p(THIRD / 2, 0), UP, buff=0.18)
        s1 = T("slope 1", size=24, color=PHI).next_to(R.p(0.7, 0.7 - THIRD), RIGHT, buff=0.3).shift(0.15 * DOWN)
        glab = M(r"\varphi", size=36, color=PHI).next_to(R.p(1, 2 * THIRD), UR, buff=0.08)
        self.say("co_running")
        self.play(FadeOut(VGroup(p5, b1, b2, tl)), run_time=0.6)
        self.play(FadeIn(r1), run_time=0.6)
        self.play(FadeIn(r2), FadeIn(r2l), run_time=0.6)
        self.at("This gives phi")
        self.play(FadeIn(r3), run_time=0.7)
        self.play(Create(rax), run_time=0.6)
        self.at("flat, then")
        self.play(Create(graph), FadeIn(glab), run_time=1.0)
        self.play(FadeIn(flat), FadeIn(s1), run_time=0.5)
        self.at("And psi of 0")
        self.play(FadeIn(r4), run_time=0.7)
        self.end()


def clipped_line(P, x0, y0, slope, xlo, xhi, color=ACC, sw=4, opacity=1.0, dashed=False):
    """The line through (x0, y0) with the given slope, between xlo and xhi, cut to the y-range of the Plane."""
    lo, hi = xlo, xhi
    if abs(slope) > 1e-12:
        a, b = x0 + (P.y0 - y0) / slope, x0 + (P.y1 - y0) / slope
        lo, hi = max(lo, min(a, b)), min(hi, max(a, b))
    p, q = P.p(lo, y0 + slope * (lo - x0)), P.p(hi, y0 + slope * (hi - x0))
    if dashed:
        return DashedLine(p, q, color=color, stroke_width=sw, stroke_opacity=opacity, dash_length=0.12)
    return Line(p, q, color=color, stroke_width=sw, stroke_opacity=opacity)


def phi_run(x):
    """The Brenier potential of the running example: phi(x) = max(0, x - 1/3)."""
    return max(0.0, x - THIRD)


# ================================================================== S18
class S18_Legendre(P2):
    def construct(self):
        head = self.section("5.5", "Step 2: the Legendre transform")

        # the best psi for a given phi
        q1 = MM(r"\psi(y)", r"\ge", r"xy - ", r"\varphi(x)", size=44)
        q1[0].set_color(TGT)
        q1[3].set_color(PHI)
        q1t = T("for every source point x", size=26, color=MUTED)
        q1g = VGroup(q1, q1t).arrange(RIGHT, buff=0.45).move_to([0, 1.75, 0])
        q1n = T("(here: every x between 0 and 1)", size=24, color=MUTED).next_to(q1g, DOWN, buff=0.25)
        q2f = MM(r"\psi(y)", r"= \max_x\ xy - ", r"\varphi(x)", size=44)
        q2f[0].set_color(TGT)
        q2f[2].set_color(PHI)
        q2 = VGroup(T("the smallest such ψ:", size=26), q2f).arrange(RIGHT, buff=0.4).move_to([0, 0.05, 0])
        self.say("le_question")
        self.play(FadeIn(head), run_time=0.5)
        self.at("It must satisfy")
        self.play(Write(q1), run_time=1.0)
        self.at("for every source point")
        self.play(FadeIn(q1t), run_time=0.5)
        self.at("here every x")
        self.play(FadeIn(q1n), run_time=0.5)
        self.at("The smallest such psi")
        self.play(FadeIn(q2[0]), run_time=0.5)
        self.play(Write(q2f), run_time=1.0)
        self.sync()

        def phistar_def(size):
            f = MM(r"\varphi^*(y)", r"= \max_x\ xy - ", r"\varphi(x)", size=size)
            f[0].set_color(TGT)
            f[2].set_color(PHI)
            return f
        q3 = boxed(phistar_def(48), color=ACC, buff=0.22)
        q3t = tag("Legendre transform", ACC, size=24)
        VGroup(q3, q3t).arrange(RIGHT, buff=0.4).move_to([0, -1.45, 0])
        q4 = VGroup(T("the c-transform, in the new prices:", size=24, color=MUTED),
                    M(r"f^c(y) = y^2 - 2\varphi^*(y)", size=36)).arrange(RIGHT, buff=0.35).move_to([0, -2.85, 0])
        self.say("le_name")
        self.play(FadeIn(q3), run_time=0.8)
        self.play(FadeIn(q3t), run_time=0.4)
        self.at("It is exactly the c-transform")
        self.play(FadeIn(q4), run_time=0.7)
        self.sync()

        # the picture: the line of slope y through the origin, the largest gap above the graph
        A = Plane(-0.4, 1.8, -0.9, 1.7, -6.4, -0.7, -3.3, 2.4)

        def axes_of(P, ticks=()):
            g = VGroup(Line(P.p(P.x0, 0), P.p(P.x1, 0), color=DIM, stroke_width=2),
                       Line(P.p(0, P.y0), P.p(0, P.y1), color=DIM, stroke_width=2))
            for tk, lb in ticks:
                g.add(Line(P.p(tk, 0) + 0.06 * UP, P.p(tk, 0) + 0.06 * DOWN, color=DIM, stroke_width=2))
                g.add(T(lb, size=22, color=MUTED).next_to(P.p(tk, 0), DOWN, buff=0.12)
                      .shift((0.16 * LEFT) if tk == 0 else ORIGIN))
            return g

        def phi_a(x):
            return 0.45 * (x - 0.25) ** 2 + 0.05
        y0 = 0.8
        xstar = 0.25 + y0 / 0.9
        xs = np.linspace(-0.4, 1.8, 89)
        ax_a = axes_of(A)
        ax_a.add(M(r"x", size=30, color=MUTED).next_to(A.p(1.8, 0), RIGHT, buff=0.1))
        curve = A.curve(xs, [phi_a(x) for x in xs], color=PHI, sw=5)
        clab = M(r"\varphi", size=36, color=PHI).next_to(A.p(-0.4, phi_a(-0.4)), UP, buff=0.12).shift(0.15 * RIGHT)
        line = clipped_line(A, 0, 0, y0, -0.4, 1.8)
        llab = M(r"\text{slope } y", size=30, color=ACC).next_to(A.p(1.35, y0 * 1.35), UL, buff=0.08)
        llab.set_stroke(BG, width=6, background=True)
        gx = [0.3, 0.6, xstar, 1.6]
        gaps = VGroup(*[Line(A.p(x, phi_a(x)), A.p(x, y0 * x), color=ACC if x == xstar else COST,
                             stroke_width=6 if x == xstar else 3) for x in gx])
        glab_t = M(r"\varphi^*(y)", size=32, color=ACC).move_to(A.p(0.3, 1.4))
        glab = VGroup(glab_t, DashedLine(glab_t.get_corner(DR) + 0.05 * DR, gaps[2].get_center() + 0.06 * LEFT,
                                         color=ACC, stroke_width=2, dash_length=0.07))
        q3s = boxed(phistar_def(38), color=ACC, buff=0.18)
        q3ts = tag("Legendre transform", ACC, size=22)
        VGroup(q3s, q3ts).arrange(DOWN, buff=0.22).move_to([3.6, 1.55, 0])
        n1 = VGroup(T("fix a slope y: the line through 0", size=24), T("with slope y", size=24))
        n2 = VGroup(T("φ*(y) = the largest height of", size=24), T("the line above the graph of φ", size=24))
        n3 = T("(negative if the line stays below)", size=22, color=MUTED)
        n4 = VGroup(T("y is now a slope: a point x will", size=24, color=ACC),
                    T("be sent to a slope of φ at x", size=24, color=ACC))
        for n in (n1, n2, n4):
            n.arrange(DOWN, buff=0.1, aligned_edge=LEFT)
        notes = VGroup(n1, n2, n3, n4).arrange(DOWN, buff=0.35, aligned_edge=LEFT).move_to([3.6, -1.35, 0])
        self.say("le_picture")
        self.play(FadeOut(VGroup(q1g, q1n, q2, q4)), ReplacementTransform(q3, q3s), ReplacementTransform(q3t, q3ts),
                  run_time=0.8)
        self.play(Create(ax_a), Create(curve), FadeIn(clab), run_time=1.0)
        self.at("Fix a slope y")
        self.play(Create(line), FadeIn(llab), FadeIn(n1), run_time=0.8)
        self.at("Phi star of y is the largest")
        self.play(LaggedStart(*[Create(g) for g in gaps], lag_ratio=0.2), FadeIn(n2), run_time=1.2)
        self.play(FadeIn(glab), run_time=0.4)
        self.at("negative if")
        self.play(FadeIn(n3), run_time=0.5)
        self.at("Yes, y is now")
        self.play(FadeIn(n4), run_time=0.6)
        self.sync()

        tan = clipped_line(A, xstar, phi_a(xstar), y0, -0.4, 1.8, dashed=True)
        tdot = Dot(A.p(xstar, phi_a(xstar)), radius=0.08, color=ACC)
        cut = Dot(A.p(0, phi_a(xstar) - y0 * xstar), radius=0.08, color=ACC)
        cutseg = Line(A.p(0, 0), A.p(0, phi_a(xstar) - y0 * xstar), color=ACC, stroke_width=6)
        cutl = M(r"-\varphi^*(y)", size=32, color=ACC).next_to(cut, DR, buff=0.1)
        cutl.set_stroke(BG, width=6, background=True)
        t1 = VGroup(T("the gap is largest where the graph", size=24),
                    T("runs parallel to the line:", size=24)).arrange(DOWN, buff=0.1, aligned_edge=LEFT)
        t2 = M(r"\text{slope of } \varphi \text{ at } x = y", size=36)
        t3 = VGroup(T("the tangent of slope y crosses", size=24), T("the vertical axis at −φ*(y)", size=24, color=ACC))
        t3.arrange(DOWN, buff=0.1, aligned_edge=LEFT)
        tcol = VGroup(t1, t2, t3).arrange(DOWN, buff=0.45, aligned_edge=LEFT).move_to([3.6, -1.1, 0])
        self.say("le_tangent")
        self.play(FadeOut(notes), run_time=0.4)
        self.play(FadeIn(t1), run_time=0.5)
        self.at("where the slope of phi")
        self.play(Create(tan), FadeIn(tdot), FadeIn(t2), run_time=0.9)
        self.at("Equivalently")
        self.play(FadeIn(cut), Create(cutseg), FadeIn(cutl), FadeIn(t3), run_time=0.9)
        self.sync()

        # an example: phi = x^2 / 2
        def phi_b(x):
            return 0.5 * x * x
        curve_b = A.curve(xs, [phi_b(x) for x in xs], color=PHI, sw=5)
        gap_b = Line(A.p(y0, phi_b(y0)), A.p(y0, y0 * y0), color=ACC, stroke_width=6)
        tick_b = VGroup(Line(A.p(y0, 0) + 0.08 * UP, A.p(y0, 0) + 0.08 * DOWN, color=ACC, stroke_width=3),
                        M(r"x = y", size=30, color=ACC).next_to(A.p(y0, 0), DOWN, buff=0.14))
        dash_b = DashedLine(A.p(y0, 0), A.p(y0, phi_b(y0)), color=ACC, stroke_width=2, dash_length=0.08)
        e1 = M(r"\varphi(x) = \tfrac12 x^2", size=40, color=PHI)
        e2 = M(r"xy - \tfrac12 x^2 \text{ is largest at } x = y", size=34)
        e3 = boxed(M(r"\varphi^*(y) = \tfrac12 y^2", size=44, color=TGT), color=ACC, buff=0.2)
        ecol = VGroup(e1, e2, e3).arrange(DOWN, buff=0.5).move_to([3.6, -1.1, 0])
        self.say("le_example")
        self.play(FadeOut(VGroup(tcol, tan, tdot, cut, cutseg, cutl, gaps, glab)), run_time=0.5)
        self.play(Transform(curve, curve_b), FadeIn(e1), run_time=1.0)
        self.at("The gap, x times y")
        self.play(FadeIn(e2), run_time=0.6)
        self.at("is largest at x equal to y")
        self.play(Create(gap_b), Create(dash_b), FadeIn(tick_b), run_time=0.8)
        self.at("So phi star of y")
        self.play(FadeIn(e3), run_time=0.7)
        self.sync()

        # the running example's phi; the line rotates, phi*(y) is traced on a separate axis of slopes y
        B = Plane(-0.3, 1.4, -0.55, 1.0, -6.4, -1.0, -3.3, 2.4)
        ax_b = axes_of(B, ((0, "0"), (THIRD, "1/3"), (1, "1")))
        axl = M(r"x", size=30, color=MUTED).next_to(B.p(1.4, 0), RIGHT, buff=0.1)
        graph = VMobject(stroke_color=PHI, stroke_width=5).set_points_as_corners(
            [B.p(0, 0), B.p(THIRD, 0), B.p(1, 2 * THIRD)])
        rlab = M(r"\varphi", size=36, color=PHI).next_to(B.p(1, 2 * THIRD), RIGHT, buff=0.12)
        kink = T("kink: x = 1/3", size=24, color=ACC).next_to(B.p(THIRD, 0), DOWN, buff=0.5)
        S = Plane(-0.3, 1.4, -0.4, 1.0, 1.0, 6.3, -3.0, 0.3)
        ax_s = VGroup(Line(S.p(-0.3, 0), S.p(1.4, 0), color=DIM, stroke_width=2),
                      Line(S.p(0, -0.4), S.p(0, 1.0), color=DIM, stroke_width=2))
        for tk, lb in ((0, "0"), (1, "1")):
            ax_s.add(Line(S.p(tk, 0) + 0.06 * UP, S.p(tk, 0) + 0.06 * DOWN, color=DIM, stroke_width=2))
            ax_s.add(T(lb, size=22, color=MUTED).next_to(S.p(tk, 0), DOWN, buff=0.12)
                     .shift((0.16 * LEFT) if tk == 0 else ORIGIN))
        ax_s.add(T("slope y", size=22, color=MUTED).next_to(S.p(1.4, 0), DOWN, buff=0.15).shift(0.3 * LEFT))
        sv = ValueTracker(0.5)

        def rotating():
            s_ = sv.get_value()
            g = VGroup(clipped_line(B, 0, 0, s_, -0.3, 1.4))
            for x in (1 / 6, 0.5, 2 / 3, 5 / 6):
                if s_ * x - phi_run(x) > 0.01:
                    g.add(Line(B.p(x, phi_run(x)), B.p(x, s_ * x), color=COST, stroke_width=3))
            if s_ > 0.01:
                g.add(Line(B.p(THIRD, 0), B.p(THIRD, s_ * THIRD), color=ACC, stroke_width=6))
            return g
        rot = always_redraw(rotating)
        rllab = M(r"\text{slope } y", size=30, color=ACC).move_to(B.p(-0.05, 0.75))
        trace = always_redraw(lambda: VGroup(
            Line(S.p(0, 0), S.p(max(sv.get_value(), 1e-3), max(sv.get_value(), 1e-3) / 3), color=TGT, stroke_width=5),
            Dot(S.p(sv.get_value(), sv.get_value() / 3), radius=0.08, color=TGT)))
        u3 = M(r"\varphi^*(y) = \frac{y}{3}", size=40, color=TGT).move_to(S.p(0.35, 0.78))
        u4 = M(r"\psi(0) = 0", size=30, color=TGT).next_to(S.p(0, 0), UP, buff=0.25).shift(0.35 * LEFT)
        u5 = M(r"\psi(1) = \tfrac13", size=30, color=TGT).next_to(S.p(1, THIRD), UP, buff=0.25)
        u6 = tag("= ψ", ACC, size=24).next_to(u5, RIGHT, buff=0.25)
        self.say("le_running")
        self.play(FadeOut(VGroup(ax_a, curve, clab, line, llab, gap_b, dash_b, tick_b, ecol)), run_time=0.6)
        self.play(Create(ax_b), FadeIn(axl), Create(graph), FadeIn(rlab), run_time=1.0)
        self.play(FadeIn(ax_s), run_time=0.6)
        self.at("and a slope y")
        self.play(FadeIn(rot), FadeIn(rllab), run_time=0.7)
        self.at("the gap is largest at the kink")
        self.play(sv.animate.set_value(0.9), run_time=1.0)
        self.play(FadeIn(kink), sv.animate.set_value(0.0), run_time=1.0)
        self.at("So phi star of y is y over 3")
        self.add(trace)
        self.play(sv.animate.set_value(1.0), FadeIn(u3), run_time=max(min(self.remaining() - 6.0, 3.0), 1.5),
                  rate_func=linear)
        self.at("0 at y equal to 0")
        self.play(FadeIn(u4), run_time=0.5)
        self.at("and one third at y equal to 1")
        self.play(FadeIn(u5), run_time=0.5)
        self.at("That is exactly psi")
        self.play(FadeIn(u6), run_time=0.6)
        self.sync()
        rot.clear_updaters()
        trace.clear_updaters()

        # phi* is convex: the largest of straight lines (on the axis of slopes)
        def lx(x):
            return clipped_line(S, 0, -phi_run(x), x, -0.3, 1.4, color=COST, sw=2, opacity=0.8)
        fam = VGroup(*[lx(x) for x in (0, 1 / 6, THIRD, 0.5, 2 / 3, 5 / 6, 1)])
        env = VMobject(stroke_color=TGT, stroke_width=6).set_points_as_corners(
            [S.p(-0.3, 0), S.p(0, 0), S.p(1, THIRD), S.p(1.4, 1.4 - 2 * THIRD)])
        v2 = VGroup(T("for each x, a line in y:", size=22, color=COST),
                    M(r"y \mapsto xy - \varphi(x)", size=32, color=COST)).arrange(DOWN, buff=0.12, aligned_edge=LEFT)
        v2.move_to(S.p(0.25, 0.68))
        v4 = tag("the largest of straight lines is convex", ACC, size=22).move_to([3.65, -3.45, 0])
        self.say("le_convex")
        self.play(FadeOut(VGroup(u3, u4, u5, u6, rot, rllab, kink)), run_time=0.5)
        self.at("For each x")
        self.play(FadeIn(v2), LaggedStart(*[Create(l) for l in fam], lag_ratio=0.12), run_time=1.4)
        self.at("and the largest of straight lines")
        self.play(ReplacementTransform(trace, env), run_time=0.9)
        self.play(FadeIn(v4), run_time=0.5)
        self.sync()

        # Fenchel-Young: the supporting line
        w1 = MM(r"\varphi(x)", r"+", r"\varphi^*(y)", r"\ge xy", size=42)
        w1[0].set_color(PHI)
        w1[2].set_color(TGT)
        w1t = tag("Fenchel–Young inequality", ACC, size=22)
        w2 = T("equality: the gap is largest at x", size=24)
        w3 = VGroup(T("then the line of slope y through the", size=24), T("point of the graph above x stays", size=24),
                    T("below the graph", size=24)).arrange(DOWN, buff=0.1, aligned_edge=LEFT)
        w4 = T("y is a slope of φ at x", size=28, color=ACC)
        wcol = VGroup(w1, w1t, w2, w3, w4).arrange(DOWN, buff=0.26, aligned_edge=LEFT).move_to([3.6, -1.5, 0])
        ys_ = 0.6
        fy_dot = Dot(B.p(THIRD, 0), radius=0.09, color=ACC)
        fy_line = clipped_line(B, THIRD, 0, ys_, -0.3, 1.4)
        fy_lab = M(r"\text{slope } y", size=30, color=ACC).next_to(B.p(1.25, ys_ * (1.25 - THIRD)), DOWN, buff=0.15) \
            .shift(0.15 * RIGHT)
        fy_lab.set_stroke(BG, width=6, background=True)
        fy_xt = T("the point above x", size=22, color=ACC).move_to(B.p(0.08, 0.62))
        fy_x = VGroup(fy_xt, Arrow(fy_xt.get_bottom() + 0.05 * DOWN, fy_dot.get_center() + 0.12 * UP,
                                   buff=0, color=ACC, stroke_width=3, tip_length=0.15))
        below = VGroup(*[Line(B.p(x, ys_ * (x - THIRD)), B.p(x, phi_run(x)), color=PLAN, stroke_width=3)
                         for x in (0.0, 0.15, 0.55, 0.8, 1.0)])
        bl = T("the graph stays above it", size=22, color=PLAN).next_to(B.p(0.9, 0), DOWN, buff=0.6)
        self.say("le_fy")
        self.play(FadeOut(VGroup(v2, v4, fam, env, ax_s)), run_time=0.6)
        self.play(Write(w1), run_time=1.0)
        self.at("This is the Fenchel-Young")
        self.play(FadeIn(w1t), run_time=0.5)
        self.at("Equality holds")
        self.play(FadeIn(w2), FadeIn(fy_dot), FadeIn(fy_x), run_time=0.6)
        self.at("Then the line of slope y")
        self.play(FadeIn(w3), Create(fy_line), FadeIn(fy_lab), run_time=1.0)
        self.play(LaggedStart(*[Create(l) for l in below], lag_ratio=0.15), FadeIn(bl), run_time=0.9)
        self.at("We say that")
        self.play(FadeIn(w4), run_time=0.6)
        self.sync()

        # the subdifferential at the kink
        sm1 = Dot(B.p(0.8, 0.8 - THIRD), radius=0.08, color=ACC)
        sm1l = T("one slope: 1", size=22, color=ACC).next_to(sm1, RIGHT, buff=0.15).shift(0.12 * DOWN)
        sm0 = Dot(B.p(0.12, 0), radius=0.08, color=ACC)
        sm0l = T("one slope: 0", size=22, color=ACC).next_to(sm0, UP, buff=0.2).shift(0.35 * RIGHT)
        for l in (sm1l, sm0l):
            l.set_stroke(BG, width=6, background=True)
        fan = VGroup(*[clipped_line(B, THIRD, 0, s_, -0.3, 1.4, sw=3, opacity=0.75)
                       for s_ in (0, 0.2, 0.4, 0.6, 0.8, 1.0)])
        s1 = VGroup(T("where φ is smooth: one slope,", size=24), T("its derivative", size=24))
        s2 = VGroup(T("at a kink: the slopes of all lines", size=24), T("through it that stay below the graph", size=24))
        for g in (s1, s2):
            g.arrange(DOWN, buff=0.1, aligned_edge=LEFT)
        s3 = M(r"\partial\varphi(\tfrac13) = [0, 1]", size=42, color=ACC)
        s3t = tag("the subdifferential", ACC, size=22)
        scol = VGroup(s1, s2, s3, s3t).arrange(DOWN, buff=0.38, aligned_edge=LEFT).move_to([3.6, -1.3, 0])
        self.say("le_subgradient")
        self.play(FadeOut(VGroup(wcol, fy_line, fy_lab, fy_x, below, bl)), run_time=0.5)
        self.play(FadeIn(s1), FadeIn(sm1), FadeIn(sm1l), run_time=0.6)
        self.play(FadeIn(sm0), FadeIn(sm0l), run_time=0.5)
        self.at("At a kink")
        self.play(FadeOut(VGroup(sm1, sm1l, sm0, sm0l)), FadeIn(s2), run_time=0.5)
        self.play(LaggedStart(*[Create(l) for l in fan], lag_ratio=0.15), run_time=1.2)
        self.at("They form the subdifferential")
        self.play(FadeIn(s3t), run_time=0.5)
        self.at("For our phi at one third")
        self.play(FadeIn(s3), run_time=0.7)
        self.sync()

        d1 = boxed(M(r"\varphi^{**} = \varphi", size=54, color=PHI), color=ACC, buff=0.25)
        d2 = T("φ convex, its graph without breaks", size=26, color=MUTED)
        d3 = VGroup(T("like the round trips of chapter 4:", size=24, color=MUTED), M(r"f^{c\bar c c} = f^c", size=36))
        d3.arrange(DOWN, buff=0.2)
        dcol = VGroup(d1, d2, d3).arrange(DOWN, buff=0.45).move_to([3.6, -1.2, 0])
        self.say("le_double")
        self.play(FadeOut(VGroup(scol, fan, fy_dot)), run_time=0.5)
        self.at("A convex function whose graph")
        self.play(FadeIn(d2), run_time=0.5)
        self.at("phi star star")
        self.play(FadeIn(d1), run_time=0.8)
        self.at("It is the counterpart")
        self.play(FadeIn(d3), run_time=0.7)
        self.end()


# ================================================================== S19
class S19_BrenierProof(P2):
    def construct(self):
        head = self.section("5.6", "Steps 3 and 4: φ is convex, read the map")

        # step 3: phi is convex
        c1 = MM(r"\psi", r"= \varphi^*", r",\qquad", r"\varphi", r"= \psi^*", size=44)
        c1[0].set_color(TGT)
        c1[1].set_color(TGT)
        c1[3].set_color(PHI)
        c1[4].set_color(PHI)
        c1n = T("best prices can be chosen so, as in chapter 4", size=24, color=MUTED)
        c2 = MM(r"\Rightarrow\ \varphi \text{ is a Legendre transform}", r"\ \Rightarrow\ ", r"\varphi \text{ convex}",
                size=40)
        c2[2].set_color(ACC)
        c3 = MM(r"f(x)", r"= |x|^2 - 2", r"\varphi(x)", size=40)
        c3[0].set_color(SRC)
        c3[2].set_color(PHI)
        c3n = T("x² minus twice a convex function: apart from the x², a concave function", size=24, color=MUTED)
        c4f = MM(r"f \text{ c-concave}", r"\iff", r"|x|^2 - f \text{ convex}", size=40)
        c4f[0].set_color(SRC)
        c4 = boxed(c4f, color=ACC, buff=0.22)
        c4t = T("where the name comes from", size=24, color=ACC)
        col = VGroup(c1, c1n, c2, c3, c3n, c4, c4t).arrange(DOWN, buff=0.3).move_to([0, -0.4, 0])
        c1n.shift(0.1 * UP)
        c3n.shift(0.1 * UP)
        c4t.shift(0.1 * UP)
        self.say("bp_convex")
        self.play(FadeIn(head), run_time=0.5)
        self.at("Best prices can be chosen")
        self.play(Write(c1), run_time=1.0)
        self.play(FadeIn(c1n), run_time=0.4)
        self.at("So phi is a Legendre")
        self.play(FadeIn(c2[0]), run_time=0.6)
        self.at("and therefore convex")
        self.play(FadeIn(c2[1:]), run_time=0.5)
        self.at("Back in the original")
        self.play(FadeIn(c3), run_time=0.6)
        self.at("apart from the x squared")
        self.play(FadeIn(c3n), run_time=0.6)
        self.at("That is where the name")
        self.play(FadeIn(c4), FadeIn(c4t), run_time=0.7)
        self.sync()

        # step 4: the contact set
        ch = MM(r"s(x, y) = 0", r"\iff", r"\varphi(x) + \varphi^*(y) = \langle x, y\rangle", r"\iff",
                r"y \in \partial\varphi(x)", size=40)
        ch[0].set_color(PLAN)
        ch[4].set_color(ACC)
        ch.move_to([0, 1.95, 0])
        chl = VGroup(T("contact set", size=22, color=PLAN).next_to(ch[0], DOWN, buff=0.2),
                     T("Fenchel–Young: equality", size=22).next_to(ch[2], DOWN, buff=0.2),
                     T("y is a slope of φ at x", size=22, color=ACC).next_to(ch[4], DOWN, buff=0.2))
        h0 = VGroup(T("in the new prices:", size=24, color=MUTED),
                    M(r"s(x, y) = 2\big(\varphi(x) + \psi(y) - \langle x, y\rangle\big)", size=36))
        h0.arrange(RIGHT, buff=0.35).move_to([0, 0.35, 0])
        self.say("bp_contact")
        self.play(FadeOut(col), run_time=0.5)
        self.at("The optimal coupling lives")
        self.play(FadeIn(ch[0]), FadeIn(chl[0]), run_time=0.6)
        self.at("In the new prices")
        self.play(FadeIn(h0), run_time=0.7)
        self.at("that is where phi")
        self.play(FadeIn(ch[1]), FadeIn(ch[2]), FadeIn(chl[1]), run_time=0.7)
        self.at("By Fenchel-Young")
        self.play(FadeIn(ch[3]), FadeIn(ch[4]), FadeIn(chl[2]), run_time=0.7)
        self.sync()

        # where phi has no kink: one slope, one destination
        W = Plane(-1.5, 1.5, -0.3, 1.4, -6.2, -1.4, -3.2, 0.4)
        xs = np.linspace(-1.5, 1.5, 61)
        bowl = W.curve(xs, 0.6 * xs ** 2, color=PHI, sw=5)
        wax = Line(W.p(-1.5, 0), W.p(1.5, 0), color=DIM, stroke_width=2)
        bl = M(r"\varphi", size=34, color=PHI).next_to(W.p(-1.5, 1.35), RIGHT, buff=0.15)
        x0 = 0.6
        wt = clipped_line(W, x0, 0.6 * x0 ** 2, 1.2 * x0, -0.4, 1.5)
        wd = Dot(W.p(x0, 0.6 * x0 ** 2), radius=0.08, color=ACC)
        wl = T("one tangent", size=22, color=ACC).next_to(wd, DR, buff=0.12)
        sm1 = VGroup(T("where φ has no kink:", size=26), T("one slope, its gradient", size=26))
        sm1.arrange(DOWN, buff=0.12)
        sm2 = boxed(M(r"y = \nabla\varphi(x)", size=46, color=ACC), color=ACC, buff=0.22)
        sm3 = T("a single destination", size=26, color=PLAN)
        smc = VGroup(sm1, sm2, sm3).arrange(DOWN, buff=0.4).move_to([3.0, -1.4, 0])
        self.say("bp_smooth")
        self.play(FadeOut(h0), run_time=0.4)
        self.play(Create(wax), Create(bowl), FadeIn(bl), FadeIn(sm1), run_time=0.9)
        self.play(Create(wt), FadeIn(wd), FadeIn(wl), run_time=0.7)
        self.at("There, the contact set")
        self.play(FadeIn(sm2), run_time=0.6)
        self.at("a single destination")
        self.play(FadeIn(sm3), run_time=0.5)
        self.sync()

        # kinks are rare: on a segment, the jumps of the slope can be listed and covered
        thm = T("a theorem: the kinks of a convex function fill zero volume", size=26).move_to([0, 2.4, 0])
        S = Plane(0, 1, 0, 1, -1.6, 6.2, -1.45, 1.75)
        sax = VGroup(Line(S.p(0, 0), S.p(1, 0), color=DIM, stroke_width=2),
                     Line(S.p(0, 0), S.p(0, 1), color=DIM, stroke_width=2),
                     T("slope", size=22, color=MUTED).next_to(S.p(0, 1), RIGHT, buff=0.15).shift(0.12 * UP))
        # illustrative kinks of a convex function on a segment: position, jump of the slope (listed by size)
        kinks = [(0.45, 0.24), (0.2, 0.14), (0.72, 0.10), (0.9, 0.06), (0.08, 0.04), (0.6, 0.03)]

        def slope_at(x, left=False):
            return 0.1 + 0.25 * x + sum(j for k, j in kinks if (k < x if left else k <= x))
        cuts = [0.0] + sorted(k for k, _ in kinks) + [1.0]
        slope_curve = VGroup(*[Line(S.p(a, slope_at(a)), S.p(b, slope_at(b, left=True)), color=PHI, stroke_width=5)
                               for a, b in zip(cuts, cuts[1:])])
        lo, hi = slope_at(0), slope_at(1)
        band = VGroup(Rectangle(width=S.R - S.L, height=(hi - lo) * (S.T - S.B), stroke_width=0, fill_color=MUTED,
                                fill_opacity=0.1).move_to(S.p(0, lo), aligned_edge=DL),
                      DashedLine(S.p(0, lo), S.p(1, lo), color=MUTED, stroke_width=2, dash_length=0.08),
                      DashedLine(S.p(0, hi), S.p(1, hi), color=MUTED, stroke_width=2, dash_length=0.08))
        jumps = VGroup(*[Line(S.p(k, slope_at(k, left=True)), S.p(k, slope_at(k)), color=ACC, stroke_width=4)
                         for k, _ in kinks])
        kdots = VGroup(*[Dot(S.p(k, 0), radius=0.06, color=ACC) for k, _ in kinks])
        st = VGroup(T("on a segment: the slope of φ never decreases,", size=24),
                    T("and stays in a bounded range", size=24)).arrange(DOWN, buff=0.12).move_to([2.3, 2.5, 0])
        size_mark = 0.08
        sbar = Line(S.p(0.04, 0.55), S.p(0.04, 0.55 + size_mark), color=ACC, stroke_width=6)
        sbl = T("a size", size=22, color=ACC).next_to(sbar, RIGHT, buff=0.15)
        jsum = VGroup(T("all the jumps together:", size=22), T("at most the range", size=22)) \
            .arrange(DOWN, buff=0.1, aligned_edge=RIGHT).move_to(S.p(0.97, 0.33), aligned_edge=RIGHT)
        big = [i for i, (_, j) in enumerate(kinks) if j > size_mark]
        nums = VGroup(*[T(str(i + 1), size=20, color=ACC).next_to(S.p(k, 0), DOWN, buff=0.12)
                        for i, (k, _) in enumerate(kinks)])
        cy = -2.35
        cline = Line(S.p(0, 0) * RIGHT + cy * UP, S.p(1, 0) * RIGHT + cy * UP, color=DIM, stroke_width=2)
        cdots = VGroup(*[Dot(S.p(k, 0) * RIGHT + cy * UP, radius=0.06, color=ACC) for k, _ in kinks])
        eps = 0.2
        covers = VGroup(*[Rectangle(width=(S.R - S.L) * eps / 2 ** i, height=0.16, stroke_width=0, fill_color=ACC,
                                    fill_opacity=0.45).move_to(S.p(k, 0) * RIGHT + cy * UP)
                          for i, (k, _) in enumerate(kinks)])
        clabs = VGroup(*[M(lb, size=28, color=ACC).next_to(covers[i], DOWN, buff=0.12)
                         for i, lb in enumerate([r"\varepsilon", r"\varepsilon/2", r"\varepsilon/4", r"\varepsilon/8"])])
        rtt = T("total length of the intervals:", size=24, color=MUTED).move_to([-4.45, 1.5, 0])
        rt = MM(r"\varepsilon", r"+ \tfrac{\varepsilon}{2}", r"+ \tfrac{\varepsilon}{4} + \cdots", r"\le 2\varepsilon",
                size=40, color=ACC).move_to([-4.45, 0.8, 0])
        rts = T("as small as we like", size=24, color=ACC).move_to([-4.45, 0.15, 0])
        side_len = 1.9
        panel = Square(side_len, color=DIM, stroke_width=2).move_to([-5.45, -1.6, 0])
        blob = blob_image(side_len - 0.08).move_to(panel)
        crease = DashedLine(panel.get_corner(DL) + 0.25 * UP + 0.1 * RIGHT,
                            panel.get_corner(UR) + 0.45 * DOWN + 0.1 * LEFT, color=PHI, stroke_width=5, dash_length=0.12)
        pl = VGroup(T("in the plane:", size=22, color=MUTED), T("the kinks of φ,", size=22, color=PHI),
                    T("zero volume", size=22, color=PHI)).arrange(DOWN, buff=0.08, aligned_edge=LEFT)
        pl.next_to(panel, RIGHT, buff=0.25)
        nomass = tag("α has a density: the kinks carry no mass", ACC, size=24).move_to([0, -3.4, 0])
        self.say("bp_ae")
        self.play(FadeOut(VGroup(wax, bowl, bl, wt, wd, wl, smc, ch, chl)), run_time=0.5)
        self.at("A theorem says")
        self.play(FadeIn(thm), run_time=0.6)
        self.at("On a segment of the line")
        self.play(FadeOut(thm), FadeIn(st), Create(sax), run_time=0.6)
        self.play(FadeIn(band), run_time=0.4)
        self.play(LaggedStart(*[Create(p) for p in slope_curve], lag_ratio=0.3), FadeIn(jumps), run_time=1.2)
        self.at("So, for each size")
        self.play(FadeIn(sbar), FadeIn(sbl), run_time=0.5)
        self.play(*[jumps[i].animate.set_stroke(width=8) for i in big],
                  *[jumps[i].animate.set_stroke(opacity=0.4) for i in range(len(kinks)) if i not in big], run_time=0.6)
        self.at("because all the jumps")
        self.play(FadeIn(jsum), run_time=0.5)
        self.at("All the kinks can therefore")
        self.play(jumps.animate.set_stroke(width=4, opacity=1), FadeOut(sbar), FadeOut(sbl), run_time=0.4)
        self.play(LaggedStart(*[AnimationGroup(FadeIn(kdots[i]), FadeIn(nums[i])) for i in range(len(kinks))],
                              lag_ratio=0.4), run_time=1.4)
        self.play(Create(cline), FadeIn(cdots), run_time=0.5)
        self.at("Cover the first")
        self.play(FadeIn(covers[0]), FadeIn(clabs[0]), FadeIn(rtt), FadeIn(rt[0]), run_time=0.5)
        self.at("the second by one")
        self.play(FadeIn(covers[1]), FadeIn(clabs[1]), FadeIn(rt[1]), run_time=0.5)
        self.at("and so on")
        self.play(LaggedStart(*[FadeIn(c) for c in covers[2:]], *[FadeIn(lb) for lb in clabs[2:]], lag_ratio=0.25),
                  FadeIn(rt[2]), run_time=0.9)
        self.at("the total length")
        self.play(FadeIn(rt[3]), run_time=0.5)
        self.play(FadeIn(rts), run_time=0.5)
        self.at("Since alpha has a density")
        self.play(FadeIn(panel), FadeIn(blob), Create(crease), FadeIn(pl), run_time=0.8)
        self.play(FadeIn(nomass), run_time=0.5)
        self.sync()
        kinks_group = VGroup(panel, crease, pl, sax, band, jsum, slope_curve, jumps, kdots, nums, st, cline, cdots, covers,
                             clabs, rtt, rt, rts, nomass)

        # the map
        a1 = T("all source points, except a set carrying no mass,", size=28).move_to([0, 2.0, 0])
        a2 = T("have a single destination", size=28, color=PLAN).move_to([0, 1.4, 0])
        a3 = tag("almost every point", ACC, size=24).move_to([0, 0.6, 0])
        a4 = boxed(M(r"T = \nabla\varphi, \quad \varphi\ \text{convex}", size=56, color=ACC), color=ACC, buff=0.3)
        a4.move_to([0, -0.95, 0])
        a5 = tag("Brenier's theorem", ACC, size=26).move_to([0, -2.4, 0])
        self.say("bp_map")
        self.play(FadeOut(Group(blob, kinks_group)), run_time=0.6)
        self.play(FadeIn(a1), FadeIn(a2), run_time=0.7)
        self.at("We say")
        self.play(FadeIn(a3), run_time=0.5)
        self.at("The coupling is the map")
        self.play(FadeIn(a4), run_time=0.8)
        self.at("That is Brenier")
        self.play(FadeIn(a5), run_time=0.5)
        self.sync()

        u1 = T("fix one optimal pair of potentials, φ and φ*", size=28).move_to([0, 0.2, 0])
        u2 = VGroup(T("by complementary slackness,", size=28),
                    T("every optimal coupling lives on its contact set", size=28)).arrange(DOWN, buff=0.15)
        u2.move_to([0, -0.75, 0])
        u3 = T("so every optimal coupling is this same map: it is unique", size=28, color=ACC).move_to([0, -2.0, 0])
        self.say("bp_unique")
        self.play(FadeOut(VGroup(a1, a2, a3, a5)), a4.animate.move_to([0, 1.7, 0]), run_time=0.6)
        self.at("Fix one optimal")
        self.play(FadeIn(u1), run_time=0.6)
        self.at("By complementary slackness")
        self.play(FadeIn(u2), run_time=0.6)
        self.at("so every optimal coupling is")
        self.play(FadeIn(u3), run_time=0.6)
        self.sync()

        # the running example
        R = Plane(-0.15, 1.15, -0.2, 0.8, -6.3, -1.4, -1.9, 1.6)
        rax = VGroup(Line(R.p(-0.15, 0), R.p(1.15, 0), color=DIM, stroke_width=2),
                     Line(R.p(0, 0), R.p(0, 0.8), color=DIM, stroke_width=2))
        for tk, lb in ((0, "0"), (THIRD, "1/3"), (1, "1")):
            rax.add(Line(R.p(tk, 0) + 0.06 * UP, R.p(tk, 0) + 0.06 * DOWN, color=DIM, stroke_width=2))
            rax.add(T(lb, size=22, color=MUTED).next_to(R.p(tk, 0), DOWN, buff=0.12))
        rgraph = VMobject(stroke_color=PHI, stroke_width=5).set_points_as_corners(
            [R.p(0, 0), R.p(THIRD, 0), R.p(1, 2 * THIRD)])
        rtitle = M(r"\varphi(x) = \max\big(0,\ x - \tfrac13\big)", size=36, color=PHI).move_to([-3.85, 2.35, 0])
        flat = Line(R.p(0, 0), R.p(THIRD, 0), color=ACC, stroke_width=8)
        rise = Line(R.p(THIRD, 0), R.p(1, 2 * THIRD), color=ACC, stroke_width=8)
        s0 = T("slope 0", size=24, color=ACC).next_to(R.p(THIRD / 2, 0), UP, buff=0.25)
        s1 = T("slope 1", size=24, color=ACC).next_to(R.p(0.72, 0.72 - THIRD), RIGHT, buff=0.35).shift(0.2 * DOWN)
        kdot = Dot(R.p(THIRD, 0), radius=0.09, color=INK)
        P, rp = running_picture(3.75, -0.25, w=5.0)
        kd2 = Dot(P.p(THIRD, 0), radius=0.08, color=INK)
        kl = T("the kink: a single point, no mass", size=22).next_to(P.p(0.5, 0), DOWN, buff=0.6)
        head2 = self.section("5.7", "The running example, and a counterexample")
        self.say("bp_running")
        self.play(FadeOut(VGroup(a4, u1, u2, u3)), FadeOut(head), FadeIn(head2), run_time=0.6)
        head = head2
        self.play(FadeIn(rtitle), Create(rax), Create(rgraph), FadeIn(rp["axes"]), FadeIn(rp["block"]),
                  FadeIn(rp["bars"]), FadeIn(rp["blab"]), FadeIn(rp["names"]), run_time=1.0)
        self.at("Phi is flat")
        self.play(Create(flat), FadeIn(s0), run_time=0.6)
        self.at("so those points go to 0")
        self.play(LaggedStart(*[GrowArrow(a) for a in rp["a0"]], lag_ratio=0.2), run_time=0.8)
        self.at("After one third")
        self.play(Create(rise), FadeIn(s1), run_time=0.6)
        self.at("so those points go to 1")
        self.play(LaggedStart(*[GrowArrow(a) for a in rp["a1"]], lag_ratio=0.15), run_time=0.9)
        self.at("The kink at one third")
        self.play(FadeIn(kdot), FadeIn(kd2), FadeIn(kl), run_time=0.6)
        self.sync()
        running = VGroup(rtitle, rax, rgraph, flat, rise, s0, s1, kdot, kd2, kl, *rp.values())

        # the counterexample without a density
        ctitle = T("without a density, the theorem fails", size=28).move_to([0, 2.35, 0])
        C = Plane(-1.5, 1.5, 0, 1, -6.3, -1.2, -1.9, 0.9)
        cax = VGroup(C.hline(0), C.hline(1))
        for tk, lb in ((-1, "−1"), (0, "0"), (1, "1")):
            cax.add(Line(C.p(tk, 0) + 0.06 * UP, C.p(tk, 0) + 0.06 * DOWN, color=DIM, stroke_width=2))
            cax.add(T(lb, size=22, color=MUTED).next_to(C.p(tk, 0), DOWN, buff=0.12))
        hb = 1.0
        mass = atom(C, 0, 0, hb, color=SRC, width=0.16)
        half = D["brenier_split"]
        tb = VGroup(atom(C, -1, 1, hb * half[0], color=TGT, width=0.16), atom(C, 1, 1, hb * half[1], color=TGT, width=0.16))
        tbl = VGroup(*[T("1/2", size=22, color=TGT).next_to(b, UP, buff=0.1) for b in tb])
        cnames = VGroup(M(r"\alpha", size=32, color=SRC).next_to(mass, LEFT, buff=0.25),
                        M(r"\beta", size=32, color=TGT).move_to(C.p(-1.5, 1) + 0.35 * LEFT + 0.3 * UP))
        splits = VGroup(*[Arrow(C.p(0, 0) + (hb + 0.08) * UP, C.p(x, 1) + 0.06 * DOWN, buff=0, color=PLAN,
                                stroke_width=5, tip_length=0.18, max_tip_length_to_length_ratio=0.2) for x in (-1, 1)])
        ctag = tag("no map possible", BAD, size=24).move_to([-3.75, -3.0, 0])
        K = Plane(-1.5, 1.5, -0.2, 1.5, 0.9, 6.2, -1.9, 1.6)
        kax = VGroup(Line(K.p(-1.5, 0), K.p(1.5, 0), color=DIM, stroke_width=2))
        for tk, lb in ((-1, "−1"), (0, "0"), (1, "1")):
            kax.add(Line(K.p(tk, 0) + 0.06 * UP, K.p(tk, 0) + 0.06 * DOWN, color=DIM, stroke_width=2))
            kax.add(T(lb, size=22, color=MUTED).next_to(K.p(tk, 0), DOWN, buff=0.12))
        vee = VMobject(stroke_color=PHI, stroke_width=5).set_points_as_corners([K.p(-1.5, 1.5), K.p(0, 0), K.p(1.5, 1.5)])
        vl = M(r"\varphi(x) = |x|", size=36, color=PHI).move_to(K.p(0, 1.25))
        kmass = Dot(K.p(0, 0), radius=0.15, color=SRC)
        kml = T("all the mass sits on the kink", size=24, color=ACC).next_to(K.p(0, 0), DOWN, buff=0.75)
        self.say("bp_counter")
        self.play(FadeOut(running), run_time=0.6)
        self.play(FadeIn(ctitle), run_time=0.5)
        self.at("Send a single point mass")
        self.play(FadeIn(cax), FadeIn(mass), FadeIn(cnames[0]), run_time=0.7)
        self.at("onto half a mass")
        self.play(FadeIn(tb), FadeIn(tbl), FadeIn(cnames[1]), run_time=0.7)
        self.at("The mass must split")
        self.play(LaggedStart(*[GrowArrow(a) for a in splits], lag_ratio=0.2), run_time=0.8)
        self.play(FadeIn(ctag), run_time=0.5)
        self.at("Here phi can be taken")
        self.play(Create(kax), Create(vee), FadeIn(vl), run_time=0.9)
        self.at("All the mass sits")
        self.play(FadeIn(kmass, scale=0.5), FadeIn(kml), run_time=0.7)
        self.sync()
        counter = VGroup(ctitle, cax, mass, tb, tbl, cnames, splits, ctag, kax, vee, vl, kmass, kml)

        # input-convex networks
        layers = [1, 3, 3, 1]
        xs_n = [-5.6, -4.1, -2.6, -1.1]
        nodes = []
        for k, (n, x) in enumerate(zip(layers, xs_n)):
            col = SRC if k == 0 else (PHI if k == len(layers) - 1 else MUTED)
            nodes.append([Circle(radius=0.24, color=col, stroke_width=3, fill_color=col, fill_opacity=0.2)
                          .move_to([x, 0.3 + (i - (n - 1) / 2) * 1.0, 0]) for i in range(n)])
        edges = VGroup(*[Line(a.get_center(), b.get_center(), color=DIM, stroke_width=2, buff=0.24)
                         for L1, L2 in zip(nodes, nodes[1:]) for a in L1 for b in L2])
        net = VGroup(edges, *[c for L in nodes for c in L])
        nin = M(r"x", size=34, color=SRC).next_to(nodes[0][0], LEFT, buff=0.2)
        nout = M(r"\varphi_\theta(x)", size=34, color=PHI).next_to(nodes[-1][0], UP, buff=0.25)
        nl = VGroup(T("input-convex network", size=26), T("built to be convex in its input x", size=22, color=MUTED))
        nl.arrange(DOWN, buff=0.12).move_to([-3.35, -2.0, 0])
        arr = Arrow([-0.6, 0.3, 0], [1.6, 0.3, 0], buff=0, color=ACC, stroke_width=5)
        grad = M(r"\nabla\varphi_\theta", size=48, color=ACC).next_to(arr, RIGHT, buff=0.3)
        gl = T("a candidate optimal map", size=26, color=PLAN).next_to(grad, DOWN, buff=0.35)
        self.say("bp_ml")
        self.play(FadeOut(counter), run_time=0.6)
        self.play(FadeIn(net, lag_ratio=0.05), FadeIn(nin), FadeIn(nout), run_time=1.2)
        self.at("an input-convex network")
        self.play(FadeIn(nl), run_time=0.6)
        self.at("Its gradient")
        self.play(GrowArrow(arr), FadeIn(grad), run_time=0.7)
        self.play(FadeIn(gl), run_time=0.5)
        self.sync()

        frame, items, box = recap_box([
            VGroup(T("squared distance: only the average dot product", size=26), M(r"\langle x, y\rangle", size=34),
                   T("matters", size=26)).arrange(RIGHT, buff=0.15),
            "the c-transform becomes the Legendre transform φ*",
            "so the potential φ is convex",
            "the coupling lives where y is a slope of φ at x",
            VGroup(T("a density rules out the kinks: the optimal coupling is the map", size=26),
                   M(r"T = \nabla\varphi", size=34)).arrange(RIGHT, buff=0.15)])
        box.move_to(0.3 * DOWN)
        self.play(FadeOut(VGroup(net, nin, nout, nl, arr, grad, gl)), run_time=0.6)
        self.play(FadeIn(frame), run_time=0.4)
        self.reveal("br_recap", items)
        self.end()


# ================================================================== S20
def fmt2(x):
    return f"{x:.2f}".replace("-", "−")


def probe_values(x, v):
    """|x - y_j|^2 - v_j for the five depots (the cost of cells.npz is the squared distance)."""
    return ((LC_Y - np.asarray(x, float)) ** 2).sum(1) - np.asarray(v, float)


def wall_segment(SQ, v, j, k):
    """The wall between the Laguerre cells of depots j and k (0-based), as two scene points."""
    poly = laguerre_polys(LC_Y, v)[j]
    a = 2 * (LC_Y[k] - LC_Y[j])
    b = LC_Y[k] @ LC_Y[k] - LC_Y[j] @ LC_Y[j] + v[j] - v[k]
    on = sorted([p for p in poly if abs(a @ p - b) < 1e-9], key=lambda p: p[0])
    return SQ.p(*on[0]), SQ.p(*on[-1])


def vtag(j, size=30):
    t = M(f"v_{j}", size=size, color=BG)
    box = RoundedRectangle(width=t.width + 0.24, height=t.height + 0.16, corner_radius=0.08, fill_color=TGT,
                           fill_opacity=1, stroke_width=0)
    return VGroup(box, t.move_to(box))


XA, XB = np.array([0.56, 0.22]), np.array([0.70, 0.08])   # the probe point: in the cell of depot 3, then of depot 2
RAISE = 0.04                                             # illustrative raise of v_3 (not shown as a number)


class S20_SemiDiscrete(P2):
    def construct(self):
        head = chapter_card(self, 6, "Semi-discrete transport", "sm_title", header=("6.1", "One price per depot"))
        SQ = Plane(0, 1, 0, 1, -6.2, -1.4, -3.0, 1.8)
        side = SQ.R - SQ.L
        frame = Square(side, color=DIM, stroke_width=2).move_to(SQ.p(0.5, 0.5))
        pop = Square(side, stroke_width=0, fill_color=SRC, fill_opacity=0.22).move_to(SQ.p(0.5, 0.5))
        dots = VGroup(*[Circle(radius=0.1, color=INK, stroke_width=2, fill_color=TGT, fill_opacity=1)
                        .move_to(SQ.p(*y)) for y in LC_Y]).set_z_index(3)
        ylabs = VGroup(*[M(f"y_{j + 1}", size=30, color=TGT).next_to(d, DOWN, buff=0.12) for j, d in enumerate(dots)])
        vtags = VGroup(*[vtag(j + 1).next_to(d, UP, buff=0.1) for j, d in enumerate(dots)])
        CX = 2.75

        # the example: a population and five depots
        e1 = T("population α: uniform on the square", size=26, color=SRC)
        e2 = VGroup(T("m = 5 depots; depot j sits at", size=26), M(r"y_j", size=34, color=TGT)).arrange(RIGHT, buff=0.15)
        e3 = VGroup(T("and must serve a share", size=26), M(r"b_j", size=34, color=TGT)).arrange(RIGHT, buff=0.15)
        e4 = M(r"b = (" + ",\\ ".join(f"{x:g}" for x in LC_B) + ")", size=36, color=TGT)
        e5 = T("the shares add up to 1", size=22, color=MUTED)
        for m, y in ((e1, 1.6), (e2, 0.95), (e3, 0.35), (e4, -0.45), (e5, -1.05)):
            m.move_to([CX, y, 0])
        assert abs(sum(LC_B) - 1) < 1e-12
        self.say("sm_example")
        self.play(FadeIn(frame), FadeIn(pop), FadeIn(e1), run_time=0.8)
        self.at("to be served by")
        self.play(LaggedStart(*[GrowFromCenter(d) for d in dots], lag_ratio=0.15), run_time=0.8)
        self.at("Depot j sits")
        self.play(FadeIn(e2), FadeIn(ylabs), run_time=0.7)
        self.at("and must serve")
        self.play(FadeIn(e3), run_time=0.5)
        self.play(FadeIn(e4), FadeIn(e5), run_time=0.6)
        self.sync()

        # one price per depot
        v1 = T("unloading prices: m numbers, one per depot", size=26)
        v2 = M(r"v_1,\ \dots,\ v_m", size=40, color=TGT)
        v3 = boxed(M(r"v_j = g(y_j)", size=40, color=TGT), color=TGT, buff=0.2)
        v4 = T("the price at depot j", size=24, color=MUTED)
        for m, y in ((v1, 0.95), (v2, 0.25), (v3, -0.6), (v4, -1.35)):
            m.move_to([CX, y, 0])
        self.say("sm_v")
        self.play(FadeOut(VGroup(e1, e2, e3, e5)), e4.animate.move_to([CX, 1.75, 0]), run_time=0.6)
        self.play(FadeIn(v1), run_time=0.5)
        self.at("one per depot")
        self.play(LaggedStart(*[FadeIn(t, shift=0.1 * DOWN) for t in vtags], lag_ratio=0.15), run_time=0.9)
        self.at("we write them")
        self.play(FadeIn(v2), run_time=0.5)
        self.at("v j is the price")
        self.play(FadeIn(v3), FadeIn(v4), run_time=0.6)
        self.sync()

        # the loading prices: the c-bar-transform of the v_j
        f1 = VGroup(T("keep the target's prices", size=26, color=TGT), M(r"v_j", size=34, color=TGT))
        f1.arrange(RIGHT, buff=0.15)
        f2 = T("loading prices: their best answer", size=26, color=SRC)
        f3 = MM(r"f", r"= v^{\bar c}", size=44)
        f3[0].set_color(SRC)
        f3l = VGroup(M(r"\bar c", size=32, color=MUTED), T("-transform", size=24, color=MUTED)).arrange(RIGHT, buff=0.05)
        f5 = T("only m points: a minimum of m numbers", size=24, color=MUTED)
        f4 = MM(r"f(x)", r"= \min_j\ ", r"c(x, y_j)", r"- v_j", size=44)
        f4[0].set_color(SRC)
        f4[2].set_color(COST)
        f4[3].set_color(TGT)
        for m, y in ((f1, 0.95), (f2, 0.35), (f3, -0.4), (f5, -1.15), (f4, -2.1)):
            m.move_to([CX, y, 0])
        f3.shift(0.9 * LEFT)
        f3l.next_to(f3, RIGHT, buff=0.4)
        probe = Circle(radius=0.09, color=INK, stroke_width=2, fill_color=SRC, fill_opacity=1).move_to(SQ.p(*XA))
        probe.set_z_index(4)
        pxl = M(r"x", size=32, color=SRC).next_to(probe, LEFT, buff=0.15)
        plines = VGroup(*[Line(SQ.p(*XA), SQ.p(*y), color=COST, stroke_width=2.5) for y in LC_Y])
        self.say("sm_f")
        self.play(FadeOut(VGroup(v1, v2, v3, v4)), run_time=0.5)
        self.play(FadeIn(f1), run_time=0.5)
        self.at("and take the loading")
        self.play(FadeIn(f2), run_time=0.5)
        self.at("the c-bar-transform")
        self.play(FadeIn(f3), FadeIn(f3l), run_time=0.6)
        self.at("It is convenient")
        self.play(FadeIn(f5), run_time=0.5)
        self.at("So f of x")
        self.play(FadeIn(probe), FadeIn(pxl), run_time=0.4)
        self.play(Create(plines), FadeIn(f4), run_time=0.9)
        self.sync()

        # the semi-dual: a function of m numbers
        E1 = MM(r"E(v)", r"= \int \min_j \big(c(x, y_j) - v_j\big)\, d\alpha(x)", size=38)
        E1[0].set_color(ACC)
        E2 = M(r"+ \sum_j v_j\, b_j", size=38)
        E3 = VGroup(T("we maximise", size=26), M(r"E", size=34, color=ACC)).arrange(RIGHT, buff=0.15)
        E4 = VGroup(T("an optimisation over functions becomes one over", size=24), tag("m numbers", ACC, size=24))
        E4.arrange(DOWN, buff=0.2)
        for m, y in ((E1, 0.6), (E3, -1.35), (E4, -2.45)):
            m.move_to([CX, y, 0])
        E1.shift(0.1 * LEFT)
        E2.next_to(E1[1], DOWN, buff=0.25, aligned_edge=LEFT).shift(0.3 * RIGHT)
        self.say("sm_E")
        self.play(FadeOut(VGroup(f1, f2, f3, f3l, f5, e4, plines, probe, pxl)), f4.animate.move_to([CX, 1.75, 0]),
                  run_time=0.7)
        self.at("E of v equals")
        self.play(FadeIn(E1), run_time=0.8)
        self.at("plus the sum")
        self.play(FadeIn(E2), run_time=0.6)
        self.at("We maximise")
        self.play(FadeIn(E3), run_time=0.5)
        self.at("An optimisation over")
        self.play(FadeIn(E4), run_time=0.6)
        self.sync()

        # Laguerre cells: a probe point, its five values, the smallest wins
        t = ValueTracker(0.0)

        def probe_at():
            return XA + t.get_value() * (XB - XA)

        def probe_group():
            x = probe_at()
            vals = probe_values(x, V_END)
            jm = int(np.argmin(vals))
            g = VGroup()
            for j, y in enumerate(LC_Y):
                win = j == jm
                g.add(DashedLine(SQ.p(*x), SQ.p(*y), color=ACC if win else COST, stroke_width=4 if win else 2.5,
                                 dash_length=0.1))
            for j, y in enumerate(LC_Y):
                win = j == jm
                lab = T(fmt2(vals[j]), size=24 if win else 22, color=ACC if win else INK,
                        weight=BOLD if win else NORMAL)
                lab.set_stroke(BG, width=5, background=True)
                u = np.append(y - x, 0.0)
                u = u / np.linalg.norm(u)
                off = 0.27 + abs(u[0]) * lab.width / 2 + abs(u[1]) * lab.height / 2
                g.add(lab.move_to(SQ.p(*y) + off * u))
            dot = Circle(radius=0.09, color=INK, stroke_width=2, fill_color=SRC, fill_opacity=1).move_to(SQ.p(*x))
            g.add(dot.set_z_index(4), M(r"x", size=32, color=SRC).next_to(dot, DR, buff=0.04))
            return g
        pg = probe_group()
        jA = int(np.argmin(probe_values(XA, V_END))) + 1
        jB = int(np.argmin(probe_values(XB, V_END))) + 1
        assert (jA, jB) == (3, 2)
        c1 = T("at each depot, for this point x:", size=24, color=MUTED)
        c2 = MM(r"|x - y_j|^2", r"- v_j", size=40)
        c2[0].set_color(COST)
        c2[1].set_color(TGT)
        c3 = VGroup(T("the smallest wins: x goes to depot", size=26), T(str(jA), size=26, color=ACC, weight=BOLD))
        c3.arrange(RIGHT, buff=0.15)
        c3b = T(str(jB), size=26, color=ACC, weight=BOLD)
        c4 = boxed(VGroup(T("the points that choose depot j:", size=26),
                          VGroup(T("its Laguerre cell", size=26, color=ACC), M(r"L_j", size=34, color=ACC))
                          .arrange(RIGHT, buff=0.15)).arrange(DOWN, buff=0.12), color=DIM, buff=0.25)
        c5 = VGroup(T("each point: the trip's cost minus", size=24), T("the depot's price, the smallest", size=24))
        c5.arrange(DOWN, buff=0.1)
        for m, y in ((c1, 1.65), (c2, 1.0), (c3, 0.2), (c4, -1.0), (c5, -2.45)):
            m.move_to([CX, y, 0])
        c3b.move_to(c3[1])
        cells = cell_mobs(SQ, V_END)
        lpos = [(0.1, 0.08), (0.92, 0.08), (0.5, 0.79), (0.1, 0.56), (0.92, 0.56)]   # a free spot inside each cell
        assert [int(np.argmin(probe_values(q, V_END))) for q in lpos] == [0, 1, 2, 3, 4]
        lnames = VGroup(*[M(f"L_{j + 1}", size=32, color=INK).move_to(SQ.p(*q)) for j, q in enumerate(lpos)])
        for l in lnames:
            l.set_stroke(BG, width=5, background=True)
        head = self.new_head(head, "6.2", "Laguerre cells")
        self.say("sm_cells")
        self.play(FadeOut(VGroup(f4, E1, E2, E3, E4, ylabs, vtags)), run_time=0.6)
        self.play(FadeIn(pg), FadeIn(c1), FadeIn(c2), run_time=0.9)
        self.at("one depot achieves")
        self.play(FadeIn(c3), Indicate(pg[5 + jA - 1], color=ACC, scale_factor=1.3), run_time=0.8)
        self.at("The points that choose")
        self.play(FadeIn(cells), FadeOut(pop), FadeIn(c4), FadeIn(lnames), run_time=0.9)
        self.at("Each point goes")
        self.remove(pg)
        mover = always_redraw(probe_group)
        self.add(mover)
        self.play(t.animate.set_value(1.0), run_time=2.2, rate_func=smooth)
        mover.clear_updaters()
        self.play(FadeTransform(c3[1], c3b), FadeIn(c5), run_time=0.6)
        self.sync()

        # equal prices: Voronoi cells; the walls are straight lines
        s = ValueTracker(0.0)
        moving = always_redraw(lambda: cell_mobs(SQ, (1 - s.get_value()) * V_END))
        w1 = T("all prices equal: the nearest depot", size=26)
        w2 = tag("Voronoi cells", ACC, size=24)
        w3 = MM(r"|x - y_j|^2 - v_j", r"=", r"|x - y_k|^2 - v_k", size=36)
        w4 = M(r"\iff\ 2\langle x,\, y_k - y_j\rangle = |y_k|^2 - |y_j|^2 + v_j - v_k", size=32)
        w5 = T("the squared terms of x cancel: a straight line", size=24, color=ACC)
        w6 = T("Laguerre cells: polygons, like Voronoi cells", size=26)
        for m, y in ((w1, 1.65), (w2, 1.05), (w3, 0.1), (w4, -0.65), (w5, -1.35), (w6, -2.4)):
            m.move_to([CX, y, 0])
        p0, p1 = wall_segment(SQ, np.zeros(5), 2, 1)
        wall = Line(p0, p1, color=ACC, stroke_width=7).set_z_index(2)
        self.say("sm_voronoi")
        self.play(FadeOut(VGroup(mover, c1, c2, c3[0], c3b, c4, c5, lnames)), run_time=0.6)
        self.remove(cells)
        self.add(moving)
        self.play(FadeIn(w1), s.animate.set_value(1.0), run_time=1.8)
        self.at("These cells are called")
        self.play(FadeIn(w2), run_time=0.5)
        self.at("With the squared distance")
        self.play(FadeIn(w3), Create(wall), run_time=0.8)
        self.at("because the squared terms")
        self.play(FadeIn(w4), run_time=0.7)
        self.play(FadeIn(w5), run_time=0.5)
        self.at("So in the plane")
        self.play(FadeOut(wall), FadeIn(w6), s.animate.set_value(0.0), run_time=1.6)
        moving.clear_updaters()
        self.sync()

        # raising v_j makes depot j cheaper: its cell grows
        r = ValueTracker(0.0)
        bump = np.array([0, 0, 1.0, 0, 0])
        grow = always_redraw(lambda: cell_mobs(SQ, V_END + r.get_value() * RAISE * bump))
        old3 = DashedVMobject(Polygon(*[SQ.p(*p) for p in laguerre_polys(LC_Y, V_END)[2]], color=ACC, stroke_width=3),
                              num_dashes=60).set_z_index(2)
        b1 = MM(r"|x - y_j|^2", r"- v_j", size=44)
        b1[0].set_color(COST)
        b1[1].set_color(ACC)
        b1b = SurroundingRectangle(b1[1], buff=0.1, color=ACC, stroke_width=2, corner_radius=0.08)
        b2 = VGroup(T("careful with the sign:", size=24, color=MUTED), M(r"v_j", size=32, color=TGT),
                    T("is subtracted", size=24, color=MUTED)).arrange(RIGHT, buff=0.12)
        b3 = VGroup(T("raise", size=26), M(r"v_3", size=34, color=TGT), T(": depot 3 looks cheaper", size=26))
        b3.arrange(RIGHT, buff=0.12)
        b4 = T("its cell grows, its neighbours shrink", size=26, color=ACC)
        for m, y in ((b1, 1.4), (b2, 0.65), (b3, -0.4), (b4, -1.2)):
            m.move_to([CX, y, 0])
        b1b.move_to(b1[1])
        t3 = vtag(3).next_to(dots[2], UP, buff=0.1).set_z_index(3)
        up3 = Arrow(ORIGIN, 0.5 * UP, buff=0, color=ACC, stroke_width=5).next_to(t3, RIGHT, buff=0.1)
        self.say("sm_bonus")
        self.play(FadeOut(VGroup(w1, w2, w3, w4, w5, w6)), run_time=0.5)
        self.play(FadeIn(b1), run_time=0.5)
        self.at("the price v j is subtracted")
        self.play(Create(b1b), FadeIn(b2), run_time=0.6)
        self.at("So raising")
        self.remove(moving)
        self.add(grow)
        self.play(FadeIn(b3), FadeIn(t3), GrowArrow(up3), FadeIn(old3), run_time=0.7)
        self.at("its cell grows")
        self.play(r.animate.set_value(1.0), FadeIn(b4), run_time=1.8)
        grow.clear_updaters()
        self.sync()
        square_stuff = VGroup(frame, dots, grow, old3, t3, up3, b1, b1b, b2, b3, b4)

        # the running example on a line
        P = Plane(-0.15, 1.15, 0, 1, -4.4, 4.4, -2.0, 0.2)
        hb = 0.9
        axes = running_axes(P, 0, 1)
        block = uniform_block(P, 0, hb)
        bars = VGroup(atom(P, 0, 1, hb / 3), atom(P, 1, 1, 2 * hb / 3))
        blab = VGroup(T("1/3", size=22, color=TGT).next_to(bars[0], UP, buff=0.1),
                      T("2/3", size=22, color=TGT).next_to(bars[1], UP, buff=0.1))
        rtags = VGroup(vtag(1).next_to(blab[0], UP, buff=0.12), vtag(2).next_to(blab[1], UP, buff=0.12))
        names = VGroup(M(r"\alpha", size=32, color=SRC).move_to(P.p(-0.15, 0) + 0.35 * LEFT + 0.45 * UP),
                       M(r"\beta", size=32, color=TGT).move_to(P.p(-0.15, 1) + 0.35 * LEFT + 0.3 * UP))
        rf = MM(r"x^2 - v_1", r"=", r"(x - 1)^2 - v_2", r"\iff", r"\text{wall} = \frac12 + \frac{v_1 - v_2}{2}",
                size=38)
        rf[4].set_color(ACC)
        rf.move_to([0, 2.4, 0])
        rfl = T("on the wall, the two depots tie", size=22, color=MUTED).next_to(rf[:3], DOWN, buff=0.15)
        half = 0.5
        wall_r = DashedLine(P.p(half, 0) + 0.15 * DOWN, P.p(half, 1) + 0.1 * DOWN, color=ACC, stroke_width=4,
                            dash_length=0.12)
        cl0 = Rectangle(width=P.p(half, 0)[0] - P.p(0, 0)[0], height=0.12, stroke_width=0, fill_color=TGT,
                        fill_opacity=0.9).move_to(P.p(0, 0), aligned_edge=LEFT).set_z_index(2)
        cl1 = Rectangle(width=P.p(1, 0)[0] - P.p(half, 0)[0], height=0.12, stroke_width=0, fill_color=TGT,
                        fill_opacity=0.4).move_to(P.p(half, 0), aligned_edge=LEFT).set_z_index(2)
        wl = T("equal prices: the wall at 1/2", size=24, color=ACC).next_to(P.p(half, 1), UP, buff=0.25)
        br = Brace(VGroup(cl0), DOWN, buff=0.5, color=INK)
        brl = VGroup(T("cell of 0: mass", size=26), T("1/2", size=26, color=ACC, weight=BOLD)).arrange(RIGHT, buff=0.15)
        brl.next_to(br, DOWN, buff=0.15)
        want = tag("wanted: 1/3", ACC, size=24).next_to(brl, RIGHT, buff=0.4)
        self.say("sm_running")
        self.play(FadeOut(square_stuff), run_time=0.6)
        self.play(FadeIn(axes), FadeIn(block), FadeIn(names), run_time=0.6)
        self.at("the depots are 0 and 1")
        self.play(FadeIn(bars), FadeIn(blab), run_time=0.6)
        self.at("With prices")
        self.play(FadeIn(rtags), FadeIn(rf[:3]), FadeIn(rfl), run_time=0.7)
        self.at("the wall between")
        self.play(FadeIn(rf[3:]), run_time=0.7)
        self.at("With equal prices")
        self.play(Create(wall_r), FadeIn(cl0), FadeIn(cl1), FadeIn(wl), run_time=0.8)
        self.at("the cell of 0 holds")
        self.play(GrowFromCenter(br), FadeIn(brl), run_time=0.7)
        self.at("but it should hold")
        self.play(FadeIn(want), Indicate(blab[0], color=ACC, scale_factor=1.4), run_time=0.8)
        self.end()
