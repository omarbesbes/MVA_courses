"""Part 1 of "Box or Simplex?": opening and background (S00-S07)."""

from common import *

PLANE_CFG = dict(background_line_style={"stroke_color": "#2A3140", "stroke_width": 1},
                 axis_config={"stroke_color": "#59627A", "stroke_width": 2})


def rabbit_picture(side=4.0):
    """A cartoon photo: a rabbit on grass, under a blue sky."""
    s = side
    sky = Square(s, fill_color="#3B6EA8", fill_opacity=1, stroke_width=0)
    grass = Rectangle(width=s, height=s * 0.38, fill_color="#3E8E41", fill_opacity=1, stroke_width=0)
    grass.align_to(sky, DOWN)
    sun = Circle(radius=s * 0.07, fill_color=ACC, fill_opacity=1, stroke_width=0)
    sun.move_to(sky.get_corner(UR) + s * np.array([-0.16, -0.16, 0]))
    fur = "#D9D4CC"
    c = sky.get_center()
    body = Ellipse(width=s * 0.36, height=s * 0.24, fill_color=fur, fill_opacity=1, stroke_width=0)
    body.move_to(c + s * np.array([-0.1, -0.17, 0]))
    tail = Circle(radius=s * 0.04, fill_color=WHITE, fill_opacity=1, stroke_width=0)
    tail.move_to(body.get_left() + s * np.array([0.01, 0.03, 0]))
    head = Circle(radius=s * 0.09, fill_color=fur, fill_opacity=1, stroke_width=0)
    head.move_to(body.get_center() + s * np.array([0.17, 0.1, 0]))
    ear1 = Ellipse(width=s * 0.055, height=s * 0.2, fill_color=fur, fill_opacity=1, stroke_width=0)
    ear1.move_to(head.get_center() + s * np.array([-0.03, 0.15, 0])).rotate(0.2)
    ear2 = ear1.copy().move_to(head.get_center() + s * np.array([0.035, 0.14, 0])).rotate(-0.45)
    inner = Ellipse(width=s * 0.022, height=s * 0.13, fill_color="#E9A8A8", fill_opacity=1, stroke_width=0)
    inner.move_to(ear1).rotate(0.2)
    eye = Dot(head.get_center() + s * np.array([0.035, 0.02, 0]), radius=s * 0.013, color="#1B1B1B")
    return VGroup(sky, grass, sun, body, tail, ear1, inner, ear2, head, eye)


def grid_lines(square, n=16, color=WHITE, opacity=0.55, sw=1):
    g = VGroup()
    x0, y0 = square.get_left()[0], square.get_bottom()[1]
    side = square.width
    for i in range(n + 1):
        t = side * i / n
        g.add(Line([x0 + t, y0, 0], [x0 + t, y0 + side, 0], stroke_width=sw, color=color, stroke_opacity=opacity))
        g.add(Line([x0, y0 + t, 0], [x0 + side, y0 + t, 0], stroke_width=sw, color=color, stroke_opacity=opacity))
    return g


def vector_column(n=12, h=3.0, w=0.32, seed=0, label=None):
    rng = np.random.default_rng(seed)
    cells = VGroup()
    for i in range(n):
        v = rng.uniform(0, 1)
        col = interpolate_color(ManimColor("#123A5A"), ManimColor("#BDE8FF"), v)
        cells.add(Rectangle(width=w, height=h / n, fill_color=col, fill_opacity=1, stroke_color=BG,
                            stroke_width=1))
    cells.arrange(DOWN, buff=0)
    if label:
        t = T(label, size=20, color=MUTED).next_to(cells, DOWN, buff=0.15)
        return VGroup(cells, t)
    return cells


# ================================================================== S00
class S00_Intro(RScene):
    def construct(self):
        title = T("Box or Simplex?", size=68, weight=BOLD)
        sub = T("A critical study of the Minkowski Representation Hypothesis", size=32, color=MUTED)
        who = T("Omar Besbes  ·  Master MVA  ·  project video", size=24, color=DIM)
        g = VGroup(title, sub, who).arrange(DOWN, buff=0.4)
        self.say("intro_hello")
        self.play(FadeIn(title, shift=0.2 * UP), run_time=1.0)
        self.play(FadeIn(sub), FadeIn(who), run_time=0.8)
        self.hold(2.5)
        self.sync()
        self.play(g.animate.scale(0.6).to_edge(UP, buff=0.4), run_time=0.8)

        paper = VGroup(
            T("Into the Rabbit Hull", size=40, weight=BOLD),
            T("From Task-Relevant Concepts in DINO to Minkowski Geometry", size=26, color=INK),
            T("T. Fel, B. Wang et al.  ·  ICLR 2026", size=24, color=MUTED),
        ).arrange(DOWN, buff=0.22)
        box = card(paper, color=MINK, buff=0.4)
        VGroup(paper, box).move_to(0.55 * UP)   # room below for the pipeline and the MRH line
        self.say("intro_paper")
        self.play(FadeIn(paper, shift=0.15 * UP), Create(box), run_time=1.0)
        self.sync()

        pic = rabbit_picture(1.6)
        model = RoundedRectangle(width=2.2, height=1.2, corner_radius=0.15, color=MINK, fill_opacity=0.12)
        mt = T("DINOv2", size=28, weight=BOLD).move_to(model)
        tok = vector_column(8, h=1.5, w=0.25)
        toks = VGroup(*[vector_column(8, h=1.5, w=0.25, seed=s) for s in range(4)]).arrange(RIGHT, buff=0.08)
        pipe = VGroup(pic, VGroup(model, mt), toks).arrange(RIGHT, buff=1.0)
        a1 = Arrow(pic.get_right(), model.get_left(), buff=0.15, color=MUTED)
        a2 = Arrow(model.get_right(), toks.get_left(), buff=0.15, color=MUTED)
        lab = T("tokens", size=22, color=MUTED).next_to(toks, DOWN, buff=0.15)
        diagram = VGroup(pipe, a1, a2, lab).scale(0.9).next_to(VGroup(paper, box), DOWN, buff=0.45)
        mrh = T("Minkowski Representation Hypothesis (MRH)", size=30, color=MINK, weight=BOLD)
        mrh.next_to(diagram, DOWN, buff=0.4)
        self.say("intro_paper2")
        self.play(FadeIn(pic), FadeIn(model), FadeIn(mt), GrowArrow(a1), run_time=0.9)
        self.play(GrowArrow(a2), FadeIn(toks), FadeIn(lab), run_time=0.9)
        self.hold(2.0)
        self.play(Write(mrh), run_time=1.2)
        self.sync()

        self.play(FadeOut(VGroup(paper, box, diagram)), mrh.animate.next_to(g, DOWN, buff=0.5), run_time=0.8)
        q1 = T("What does it really claim?", size=36)
        q2 = T("How far does the evidence go?", size=36)
        qs = VGroup(q1, q2).arrange(DOWN, buff=0.35).next_to(mrh, DOWN, buff=0.7)
        five = T("→  five contributions", size=34, color=ACC, weight=BOLD).next_to(qs, DOWN, buff=0.6)
        self.say("intro_question")
        self.play(FadeIn(q1, shift=0.1 * UP), run_time=0.7)
        self.hold(1.0)
        self.play(FadeIn(q2, shift=0.1 * UP), run_time=0.7)
        self.hold(1.6)
        self.play(FadeIn(five), run_time=0.7)
        self.sync()

        self.play(FadeOut(VGroup(mrh, qs, five)), run_time=0.6)
        plan_items = [
            ("1", "Background", "vectors, the vision model, concepts as directions"),
            ("2", "Geometry", "weighted averages, polytopes, sums of shapes"),
            ("3", "The paper", "the Minkowski hypothesis and its evidence"),
            ("4", "Five contributions", "one by one"),
            ("5", "What it adds up to", ""),
        ]
        rows = VGroup()
        for n, a, b in plan_items:
            r = VGroup(T(n, size=30, color=ACC, weight=BOLD), T(a, size=30, weight=BOLD),
                       T(b, size=24, color=MUTED)).arrange(RIGHT, buff=0.35)
            rows.add(r)
        rows.arrange(DOWN, buff=0.38, aligned_edge=LEFT).next_to(g, DOWN, buff=0.7)
        self.say("intro_plan")
        self.play(FadeIn(rows[0], shift=0.1 * RIGHT), run_time=0.6)
        self.hold(4.0)
        self.play(FadeIn(rows[1], shift=0.1 * RIGHT), run_time=0.6)
        self.say("intro_plan2")
        self.play(FadeIn(rows[2], shift=0.1 * RIGHT), run_time=0.6)
        self.hold(2.0)
        self.play(FadeIn(rows[3], shift=0.1 * RIGHT), run_time=0.6)
        self.hold(1.5)
        self.play(FadeIn(rows[4], shift=0.1 * RIGHT), run_time=0.6)
        self.end()


# ================================================================== S01
class S01_Vectors(RScene):
    def construct(self):
        head = self.section("1", "Vectors")
        lst = M(r"(3,\ 2)", size=72)
        self.say("vec_list")
        self.play(FadeIn(head), FadeIn(lst, scale=0.9), run_time=0.9)
        self.sync()

        plane = NumberPlane(x_range=[-2, 7, 1], y_range=[-2, 4, 1], x_length=7.2, y_length=4.8, **PLANE_CFG)
        plane.to_edge(LEFT, buff=0.6).shift(0.3 * DOWN)
        o = plane.c2p(0, 0)
        p = plane.c2p(3, 2)
        self.say("vec_point")
        self.play(lst.animate.scale(0.6).to_corner(UR, buff=0.8), Create(plane), run_time=1.0)
        walk1 = DashedLine(o, plane.c2p(3, 0), color=ACC)
        walk2 = DashedLine(plane.c2p(3, 0), p, color=ACC)
        dot = Dot(p, color=ACC, radius=0.09)
        self.play(Create(walk1), run_time=0.9)
        self.play(Create(walk2), run_time=0.7)
        self.play(FadeIn(dot, scale=1.5), run_time=0.4)
        lab = M(r"(3,2)", size=34, color=ACC).next_to(dot, UR, buff=0.1)
        self.play(FadeIn(lab), run_time=0.4)
        self.hold(1.5)
        origin_lab = M(r"(0,0)", size=28, color=MUTED).next_to(o, DL, buff=0.1)
        arr = arrow_vec(o, p, color=ACC)
        self.play(FadeIn(origin_lab), GrowArrow(arr), FadeOut(walk1), FadeOut(walk2), run_time=1.0)
        self.sync()

        side = VGroup(
            VGroup(M(r"(3,\,2)", size=32), T("2 numbers  →  a point in a plane", size=24, color=MUTED)),
            VGroup(M(r"(1.2,\,-0.4,\,2.0)", size=32), T("3 numbers  →  a point in space", size=24, color=MUTED)),
            VGroup(M(r"(0.12,\,-1.3,\,0.8,\,\dots,\,0.05)", size=32),
                   T("768 numbers  →  a point in 768 dimensions", size=24, color=MUTED)),
        )
        for s in side:
            s.arrange(DOWN, buff=0.12, aligned_edge=LEFT)
        side.arrange(DOWN, buff=0.45, aligned_edge=LEFT).to_edge(RIGHT, buff=0.5).shift(0.2 * DOWN)
        self.say("vec_more")
        self.play(FadeOut(lst), FadeIn(side[0]), run_time=0.6)
        self.hold(1.2)
        self.play(FadeIn(side[1], shift=0.1 * UP), run_time=0.6)
        self.hold(1.4)
        self.play(FadeIn(side[2], shift=0.1 * UP), run_time=0.6)
        self.say("vec_carry")
        rule = T("distances, straight lines, averages:\nthe same rules in any dimension", size=26, color=ACC)
        rule.next_to(side, DOWN, buff=0.6).align_to(side, LEFT)
        self.play(FadeIn(rule), run_time=0.8)
        self.sync()

        self.play(FadeOut(side), FadeOut(rule), FadeOut(arr), FadeOut(dot), FadeOut(lab), run_time=0.6)
        u, v = np.array([3, 1]), np.array([1, 2])
        au = arrow_vec(o, plane.c2p(*u), color=LIN)
        av = arrow_vec(o, plane.c2p(*v), color=MINK)
        lu = M(r"(3,1)", size=30, color=LIN).next_to(au.get_end(), DOWN, buff=0.15)
        lv = M(r"(1,2)", size=30, color=MINK).next_to(av.get_end(), LEFT, buff=0.15)
        self.say("vec_add")
        self.play(GrowArrow(au), FadeIn(lu), GrowArrow(av), FadeIn(lv), run_time=1.0)
        self.hold(1.2)
        av2 = arrow_vec(plane.c2p(*u), plane.c2p(*(u + v)), color=MINK)
        self.play(TransformFromCopy(av, av2), run_time=1.2)
        asum = arrow_vec(o, plane.c2p(*(u + v)), color=ACC)
        lsum = M(r"(3,1)+(1,2)=(4,3)", size=34).to_edge(RIGHT, buff=0.7).shift(UP)
        self.play(GrowArrow(asum), Write(lsum), run_time=1.2)
        self.sync()

        self.play(FadeOut(VGroup(au, av, av2, asum, lu, lv, lsum)), run_time=0.6)
        w = np.array([2, 1])
        line = DashedLine(plane.c2p(-2, -1), plane.c2p(7, 3.5), color=DIM)
        tr = ValueTracker(1.0)
        aw = always_redraw(lambda: arrow_vec(o, plane.c2p(*(tr.get_value() * w)), color=ACC))
        lw = always_redraw(lambda: M(r"%.1f \times (2,1)" % tr.get_value(), size=34)
                           .to_edge(RIGHT, buff=0.7).shift(UP))
        self.say("vec_scale")
        self.add(aw, lw)
        self.play(tr.animate.set_value(2.0), run_time=1.5)
        self.play(tr.animate.set_value(0.5), run_time=1.2)
        self.play(Create(line), tr.animate.set_value(-0.8), run_time=1.5)
        dlab = T("a direction", size=26, color=MUTED).next_to(plane.c2p(6, 3), UP, buff=0.2)
        self.play(FadeIn(dlab), tr.animate.set_value(1.0), run_time=1.0)
        self.sync()

        self.remove(aw, lw)
        self.play(FadeOut(line), FadeOut(dlab), run_time=0.5)
        a, b = np.array([0.5, 2.5]), np.array([5, 0.5])
        da, db = Dot(plane.c2p(*a), color=LIN, radius=0.08), Dot(plane.c2p(*b), color=MINK, radius=0.08)
        seg = Line(da.get_center(), db.get_center(), color=ACC, stroke_width=5)
        nrm = np.array([2.0, 4.5, 0]) / np.linalg.norm([2.0, 4.5])
        dl = T("distance", size=28, color=ACC).move_to(seg.get_center() + 0.55 * nrm)
        brace = VGroup()
        self.say("vec_dist")
        self.play(FadeIn(da), FadeIn(db), run_time=0.5)
        self.play(Create(seg), run_time=1.0)
        self.play(FadeIn(brace), FadeIn(dl), run_time=0.6)
        self.end()


# ================================================================== S02
class S02_Model(RScene):
    def construct(self):
        head = self.section("1", "Where the vectors come from")
        pic = rabbit_picture(4.2).to_edge(LEFT, buff=0.9).shift(0.3 * DOWN)
        name = T("DINOv2  (Meta)", size=30, weight=BOLD, color=MINK).next_to(pic, UP, buff=0.3)
        self.say("mod_where")
        self.play(FadeIn(head), FadeIn(pic), run_time=1.0)
        self.hold(2.0)
        self.play(FadeIn(name), run_time=0.6)
        self.sync()

        grid = grid_lines(pic[0])
        facts = VGroup(T("224 × 224 pixels", size=28),
                       T("16 × 16 patches of 14 × 14 pixels", size=28),
                       T("256 patches", size=28, color=ACC, weight=BOLD)).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        facts.next_to(pic, RIGHT, buff=1.0).shift(UP)
        self.say("mod_patches")
        self.play(FadeIn(facts[0]), run_time=0.6)
        self.play(Create(grid), run_time=1.6)
        self.play(FadeIn(facts[1]), run_time=0.6)
        self.hold(1.5)
        self.play(FadeIn(facts[2]), run_time=0.6)
        self.sync()

        cell = pic[0].width / 16
        corner = pic[0].get_corner(UL)
        pr, pc = 9, 9   # a patch on the rabbit's head
        patch = Square(cell, color=ACC, stroke_width=4).move_to(corner + np.array([(pc + 0.5) * cell,
                                                                                   -(pr + 0.5) * cell, 0]))
        col = vector_column(12, h=3.2, w=0.36, seed=3)
        col.next_to(pic, RIGHT, buff=2.0).shift(0.6 * DOWN)
        brace = Brace(col, RIGHT, color=MUTED)
        bl = T("768 numbers", size=24, color=MUTED).next_to(brace, RIGHT, buff=0.1)
        tk = T("a token", size=28, color=ACC, weight=BOLD).next_to(col, UP, buff=0.25)
        arr = Arrow(patch.get_right(), col.get_left(), buff=0.1, color=ACC)
        self.say("mod_tokens")
        self.play(FadeOut(facts), Create(patch), run_time=0.7)
        self.play(GrowArrow(arr), FadeIn(col, shift=0.2 * RIGHT), run_time=1.0)
        self.play(FadeIn(brace), FadeIn(bl), FadeIn(tk), run_time=0.6)
        self.sync()

        # row of tokens: 5 special + patches
        self.play(FadeOut(VGroup(arr, col, brace, bl, tk, patch)), FadeOut(name),
                  VGroup(pic, grid).animate.scale(0.55).to_corner(UL, buff=0.5).shift(0.9 * DOWN), run_time=0.9)
        boxes = VGroup()
        labels = ["cls", "r1", "r2", "r3", "r4", "p1", "p2", "p3", "…", "p256"]
        for i, l in enumerate(labels):
            col_ = TILE_B if i == 0 else (TILE_C if i < 5 else MINK)
            if l == "…":
                boxes.add(T("…", size=30, color=MUTED))
                continue
            b = RoundedRectangle(width=0.82, height=0.6, corner_radius=0.08, color=col_, fill_opacity=0.18)
            b.add(T(l, size=20, color=col_).move_to(b))
            boxes.add(b)
        boxes.arrange(RIGHT, buff=0.12).to_edge(RIGHT, buff=0.5).shift(1.4 * UP)
        cls_lab = T("class token:\nthe whole image", size=20, color=TILE_B).next_to(boxes[0], DOWN, buff=0.3)
        reg_lab = T("4 registers:\nscratch space", size=20, color=TILE_C).next_to(VGroup(*boxes[1:5]), DOWN, buff=0.3)
        pat_lab = T("256 patch tokens", size=20, color=MINK).next_to(VGroup(*boxes[5:]), DOWN, buff=0.3)
        total = T("261 tokens", size=30, color=ACC, weight=BOLD).next_to(boxes, UP, buff=0.35)
        self.say("mod_special")
        self.play(LaggedStart(*[FadeIn(b) for b in boxes[5:]], lag_ratio=0.1), FadeIn(pat_lab), run_time=1.0)
        self.hold(1.5)
        self.play(FadeIn(boxes[0]), FadeIn(cls_lab), run_time=0.7)
        self.hold(1.8)
        self.play(LaggedStart(*[FadeIn(b) for b in boxes[1:5]], lag_ratio=0.15), FadeIn(reg_lab), run_time=0.9)
        self.hold(1.5)
        self.play(FadeIn(total), run_time=0.6)
        self.sync()

        # the 12 blocks
        self.play(FadeOut(VGroup(cls_lab, reg_lab, pat_lab, total)), run_time=0.5)
        row = boxes
        stack = VGroup()
        for i in range(12):
            r = RoundedRectangle(width=1.0, height=0.24, corner_radius=0.05, color=MUTED, fill_opacity=0.1)
            stack.add(r)
        # whole stack, zoom and the two update rules must fit under the token row
        stack.arrange(UP, buff=0.05).next_to(row, DOWN, buff=0.4).set_x(-3.4)
        blab = T("12 blocks", size=24, color=MUTED).next_to(stack, LEFT, buff=0.3)
        # zoom of one block: attention + MLP
        att = RoundedRectangle(width=3.0, height=1.0, corner_radius=0.12, color=MINK, fill_opacity=0.12)
        att_t = T("attention", size=26, color=MINK, weight=BOLD).move_to(att)
        mlp = RoundedRectangle(width=3.0, height=1.0, corner_radius=0.12, color=TILE_B, fill_opacity=0.12)
        mlp_t = T("MLP", size=26, color=TILE_B, weight=BOLD).move_to(mlp)
        inside = VGroup(VGroup(att, att_t), VGroup(mlp, mlp_t)).arrange(DOWN, buff=0.5)
        inside.next_to(stack, RIGHT, buff=1.0)
        zoom = DashedLine(stack[0].get_right(), inside.get_left(), color=DIM)
        att_note = T("tokens exchange information", size=20, color=MUTED).next_to(att, DOWN, buff=0.08)
        mlp_note = T("each token on its own", size=20, color=MUTED).next_to(mlp, DOWN, buff=0.08)
        self.say("mod_blocks")
        self.play(LaggedStart(*[FadeIn(s) for s in stack], lag_ratio=0.08), FadeIn(blab), run_time=1.3)
        self.play(Create(zoom), FadeIn(inside[0]), run_time=0.8)
        # exchange arcs between token boxes
        arcs = VGroup(*[CurvedArrow(row[i].get_bottom(), row[j].get_bottom(), angle=0.9, color=MINK,
                                    stroke_width=2, tip_length=0.12)
                        for i, j in [(5, 7), (7, 6), (9, 5), (6, 9), (0, 6)]])
        self.play(Create(arcs), FadeIn(att_note), run_time=1.5)
        self.say("mod_mlp")
        self.play(FadeOut(arcs), FadeIn(inside[1]), FadeIn(mlp_note), run_time=0.8)
        self.sync()

        res = M(r"x \;\leftarrow\; x + \mathrm{attention}(x)", size=36)
        res2 = M(r"x \;\leftarrow\; x + \mathrm{MLP}(x)", size=36)
        rr = VGroup(res, res2).arrange(DOWN, buff=0.3, aligned_edge=LEFT).next_to(inside, RIGHT, buff=0.7)
        rlab = T("residual stream:\na running sum", size=26, color=ACC).next_to(rr, DOWN, buff=0.4).align_to(rr, LEFT)
        self.say("mod_residual")
        self.play(Write(res), run_time=1.0)
        self.play(Write(res2), run_time=1.0)
        self.hold(1.2)
        self.play(FadeIn(rlab), run_time=0.6)
        self.sync()

        # output: normalisation, then one point per patch
        self.play(FadeOut(VGroup(stack, blab, zoom, inside, att_note, mlp_note, rr, rlab, row)), run_time=0.7)
        norm = RoundedRectangle(width=3.4, height=0.8, corner_radius=0.12, color=ACC, fill_opacity=0.1)
        norm_t = T("final normalisation", size=24, color=ACC).move_to(norm)
        normg = VGroup(norm, norm_t).move_to(1.6 * UP + 0.6 * RIGHT)
        rng = np.random.default_rng(1)
        pts = np.concatenate([rng.normal([1.5, 0.6], [0.5, 0.35], (30, 2)),
                              rng.normal([3.4, -0.6], [0.45, 0.35], (30, 2)),
                              rng.normal([2.2, -1.6], [0.6, 0.3], (30, 2))])
        cl = cloud(pts + np.array([1.5, -0.6]), color=MINK, radius=0.05)
        clab = T("one point per patch (drawn in 2D)", size=22, color=MUTED).next_to(cl, DOWN, buff=0.3)
        self.say("mod_output")
        self.play(FadeIn(normg), run_time=0.7)
        self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in cl], lag_ratio=0.02), run_time=2.0)
        self.play(FadeIn(clab), run_time=0.5)
        self.sync()

        self.play(FadeOut(VGroup(normg, cl, clab)), run_time=0.6)
        crop1 = pic.copy().scale(0.7)
        crop2 = pic.copy().scale(0.7)
        crops = VGroup(crop1, crop2).arrange(RIGHT, buff=0.8).move_to(1.0 * RIGHT + 0.6 * UP)
        mask = VGroup(*[Square(crop2[0].width / 4, fill_color=BG, fill_opacity=0.9, stroke_width=0)
                        .move_to(crop2[0].get_corner(UL) + crop2[0].width / 4 * np.array([i + 0.5, -(j + 0.5), 0]))
                        for i, j in [(0, 1), (2, 2), (3, 0), (1, 3)]])
        eq = T("same outputs", size=26, color=GOOD).next_to(crops, DOWN, buff=0.4)
        nolab = T("no labels", size=30, color=ACC, weight=BOLD).next_to(eq, DOWN, buff=0.4)
        self.say("mod_dino")
        self.play(FadeIn(crop1), FadeIn(crop2), FadeIn(mask), run_time=0.9)
        self.play(FadeIn(eq), run_time=0.6)
        self.hold(2.5)
        self.play(FadeIn(nolab), run_time=0.6)
        self.sync()

        q = T("What did it learn?\nHow is it written in these 768 numbers?", size=36, color=INK,
              line_spacing=1.2).move_to(0.8 * RIGHT)
        self.say("mod_question")
        self.play(FadeOut(VGroup(crop1, crop2, mask, eq, nolab)), FadeIn(q, shift=0.1 * UP), run_time=0.9)
        self.end()


# ================================================================== S03
class S03_Linear(RScene):
    def construct(self):
        head = self.section("1", "The linear representation hypothesis")
        lq = VGroup(T("how is a concept written in 768 numbers?", size=34),
                    T("the most popular answer: the linear representation hypothesis", size=28, color=ACC))
        lq.arrange(DOWN, buff=0.45)
        self.say("lin_question")
        self.play(FadeIn(head), FadeIn(lq[0]), run_time=0.8)
        self.hold(2.2)
        self.play(FadeIn(lq[1]), run_time=0.6)
        self.sync()
        self.play(FadeOut(lq), run_time=0.4)

        o = np.array([-3.5, -1.8, 0])
        dirs = {"fur": (np.array([0.94, 0.34]), LIN), "ear": (np.array([0.17, 0.98]), TILE_B),
                "grass": (np.array([-0.8, 0.6]), TILE_C)}
        arrows, labels = VGroup(), VGroup()
        for name, (d, col) in dirs.items():
            a = arrow_vec(o, o + 2.0 * p3(d), color=col)
            arrows.add(a)
            labels.add(T(name, size=26, color=col).next_to(a.get_end(), p3(d), buff=0.15))
        rule = T("a concept  =  a direction", size=30, color=ACC).to_edge(RIGHT, buff=0.9).shift(2 * UP)
        self.say("lin_dir")
        self.play(LaggedStart(*[GrowArrow(a) for a in arrows], lag_ratio=0.3), run_time=1.5)
        self.play(FadeIn(labels), FadeIn(rule), run_time=0.7)
        self.sync()

        zf, ze = 1.6, 0.6
        df, de = p3(dirs["fur"][0]) * 2.0, p3(dirs["ear"][0]) * 2.0
        s1 = arrow_vec(o, o + zf * df, color=LIN, sw=6)
        s2 = arrow_vec(o + zf * df, o + zf * df + ze * de, color=TILE_B, sw=6)
        tokd = Dot(o + zf * df + ze * de, color=ACC, radius=0.1)
        tokl = T("token", size=26, color=ACC).next_to(tokd, UP, buff=0.15)
        bars = hbars([("fur", zf, LIN), ("ear", ze, TILE_B), ("grass", 0.0, TILE_C)], max_value=2.0, width=3.0,
                     size=24, fmt="{:.1f}").to_edge(RIGHT, buff=1.2).shift(0.2 * UP)
        btitle = T("strengths (≥ 0)", size=24, color=MUTED).next_to(bars, UP, buff=0.3)
        self.say("lin_sum")
        self.play(TransformFromCopy(arrows[0], s1), run_time=1.0)
        self.play(TransformFromCopy(arrows[1], s2), run_time=1.0)
        self.play(FadeIn(tokd, scale=1.5), FadeIn(tokl), run_time=0.5)
        self.play(FadeIn(btitle), FadeIn(bars), run_time=0.8)
        self.sync()

        f = M(r"x \;=\; \sum_j z_j\, d_j", size=56).to_edge(RIGHT, buff=1.2).shift(2.2 * DOWN)
        n1 = M(r"d_j:\ \text{atoms (the dictionary)}", size=30, color=MUTED)
        n2 = M(r"z_j \ge 0:\ \text{the code}", size=30, color=MUTED)
        notes = VGroup(n1, n2).arrange(DOWN, buff=0.12, aligned_edge=LEFT).next_to(f, DOWN, buff=0.25)
        self.say("lin_formula")
        self.play(FadeOut(rule), Write(f), run_time=1.2)
        self.play(FadeIn(n1), run_time=0.5)
        self.hold(2.0)
        self.play(FadeIn(n2), run_time=0.5)
        self.sync()

        self.play(FadeOut(VGroup(arrows, labels, s1, s2, tokd, tokl, bars, btitle)), VGroup(f, notes).animate
                  .move_to(1.5 * UP), run_time=0.8)
        n = 40
        rng = np.random.default_rng(4)
        active = {5: 0.9, 17: 0.5, 31: 0.75}
        cells = VGroup(*[Square(0.27, stroke_color=DIM, stroke_width=1,
                                fill_color=ACC if i in active else BG,
                                fill_opacity=active.get(i, 0.0)) for i in range(n)]).arrange(RIGHT, buff=0.03)
        cells.move_to(0.9 * DOWN)
        clab = T("the code of one token: most entries are zero", size=24, color=MUTED).next_to(cells, DOWN, buff=0.3)
        sp = T("sparsity", size=32, color=ACC, weight=BOLD).next_to(clab, DOWN, buff=0.35)
        self.say("lin_sparse")
        self.play(FadeIn(cells), run_time=0.8)
        self.play(FadeIn(clab), run_time=0.5)
        self.hold(1.2)
        self.play(FadeIn(sp), run_time=0.5)
        self.sync()

        self.play(FadeOut(VGroup(cells, clab, sp, f, notes)), run_time=0.6)
        big = VGroup(T("tens of thousands of concepts", size=32), T("768 dimensions", size=32),
                     T("at most 768 directions can be mutually perpendicular", size=26, color=MUTED))
        big[0].set_color(ACC)
        big.arrange(DOWN, buff=0.35).move_to(0.5 * UP)
        self.say("lin_superpos")
        self.play(FadeIn(big[0]), run_time=0.6)
        self.play(FadeIn(big[1]), run_time=0.6)
        self.hold(1.5)
        self.play(FadeIn(big[2]), run_time=0.6)
        self.sync()

        self.play(FadeOut(big), run_time=0.5)
        c = np.array([-2.5, -0.3, 0])
        five = VGroup(*[arrow_vec(c, c + 2.2 * np.array([np.cos(a), np.sin(a), 0]),
                                  color=[LIN, TILE_B, TILE_C, MINK, ACC][i])
                        for i, a in enumerate(np.pi / 2 + 2 * np.pi * np.arange(5) / 5)])
        circ = Circle(radius=2.2, color=DIM).move_to(c)
        txt = para(["5 directions in 2 dimensions", "only a few active at a time", "→ little interference"],
                   size=28).next_to(circ, RIGHT, buff=1.3)
        txt[2].set_color(ACC)
        sup = T("superposition", size=34, color=ACC, weight=BOLD).next_to(txt, DOWN, buff=0.5).align_to(txt, LEFT)
        self.say("lin_superpos2")
        self.play(Create(circ), LaggedStart(*[GrowArrow(a) for a in five], lag_ratio=0.15), run_time=1.5)
        self.play(FadeIn(txt[0]), run_time=0.5)
        self.hold(1.0)
        self.play(FadeIn(txt[1]), FadeIn(txt[2]), run_time=0.6)
        self.hold(1.5)
        self.play(FadeIn(sup), run_time=0.5)
        self.end()


# ================================================================== S04
class S04_Dictionary(RScene):
    def construct(self):
        head = self.section("1", "Finding the directions: dictionary learning")
        rng = np.random.default_rng(7)
        pts = rng.normal(size=(120, 2)) * [1.4, 0.7]
        cl = cloud(pts * 0.9 + np.array([-3.5, -0.4]), color=MINK, radius=0.04)
        eq = M(r"\text{tokens} \;\approx\; \text{codes} \times \text{dictionary}", size=38)
        eq2 = M(r"\text{each token uses only a few atoms}", size=32, color=MUTED)
        g = VGroup(eq, eq2).arrange(DOWN, buff=0.3).to_edge(RIGHT, buff=0.8)
        self.say("dic_learn")
        self.play(FadeIn(head), FadeIn(cl), run_time=0.9)
        self.play(Write(eq), run_time=1.2)
        self.play(FadeIn(eq2), run_time=0.6)
        self.sync()

        self.play(FadeOut(VGroup(cl, g)), run_time=0.6)
        x_in = vector_column(10, h=2.6, w=0.34, seed=2, label="token")
        enc = Polygon([-1, 1.3, 0], [1, 0.6, 0], [1, -0.6, 0], [-1, -1.3, 0], color=MINK, fill_opacity=0.15)
        enc_t = T("encoder", size=24, color=MINK).move_to(enc)
        code = VGroup(*[Square(0.26, stroke_color=DIM, stroke_width=1, fill_color=ACC,
                               fill_opacity=(0.9 if i in (2, 7) else 0)) for i in range(12)]).arrange(DOWN, buff=0.02)
        code_l = T("code", size=20, color=MUTED).next_to(code, DOWN, buff=0.15)
        dec = Polygon([-1, 0.6, 0], [1, 1.3, 0], [1, -1.3, 0], [-1, -0.6, 0], color=TILE_B, fill_opacity=0.15)
        dec_t = T("decoder\n× dictionary", size=22, color=TILE_B).move_to(dec)
        x_out = vector_column(10, h=2.6, w=0.34, seed=2, label="rebuilt")
        chain = VGroup(x_in, VGroup(enc, enc_t), VGroup(code, code_l), VGroup(dec, dec_t), x_out)
        chain.arrange(RIGHT, buff=0.6).move_to(0.2 * DOWN)
        sae = T("sparse autoencoder", size=32, color=ACC, weight=BOLD).next_to(chain, UP, buff=0.5)
        self.say("dic_sae")
        self.play(FadeIn(sae), FadeIn(x_in), run_time=0.7)
        self.play(FadeIn(chain[1]), run_time=0.6)
        self.play(FadeIn(chain[2]), run_time=0.7)
        self.say("dic_sae2")
        self.play(FadeIn(chain[3]), run_time=0.6)
        self.play(FadeIn(x_out), run_time=0.6)
        goal = M(r"\text{rebuilt} \approx \text{original}", size=34, color=GOOD).next_to(chain, DOWN, buff=0.5)
        self.play(Write(goal), run_time=0.8)
        self.sync()

        # k-means and PCA panels
        self.play(FadeOut(VGroup(chain, sae, goal)), run_time=0.6)
        rng = np.random.default_rng(11)
        centres = np.array([[-1.6, 0.9], [1.4, 1.0], [0.0, -1.2]])
        data = np.concatenate([c + 0.38 * rng.normal(size=(25, 2)) for c in centres])
        left_c = np.array([-3.6, -0.3])
        dk = cloud(data + left_c, color=MINK, radius=0.045)
        stars = VGroup(*[Star(5, outer_radius=0.17, color=ACC, fill_opacity=1).move_to(p3(c + left_c))
                         for c in centres])
        x = data[3] + left_c
        link = Line(p3(x), p3(centres[0] + left_c), color=ACC, stroke_width=3)
        kt = T("k-means", size=30, color=ACC, weight=BOLD).next_to(dk, UP, buff=0.4)
        kc = M(r"\text{code} = (1,\,0,\,0)", size=32).next_to(dk, DOWN, buff=0.4)
        self.say("dic_family")
        self.play(FadeIn(kt), FadeIn(dk), run_time=0.7)
        self.play(LaggedStart(*[FadeIn(s, scale=1.4) for s in stars], lag_ratio=0.2), run_time=1.0)
        self.play(Create(link), FadeIn(kc), run_time=0.8)
        self.sync()

        right_c = np.array([3.3, -0.3])
        ang = 0.45
        R = np.array([[np.cos(ang), -np.sin(ang)], [np.sin(ang), np.cos(ang)]])
        el = (rng.normal(size=(60, 2)) * [1.5, 0.35]) @ R.T
        dp = cloud(el + right_c, color=MINK, radius=0.045)
        u = R @ np.array([1, 0])
        pline = Line(p3(right_c - 2.8 * u), p3(right_c + 2.8 * u), color=TILE_C, stroke_width=4)
        projs = VGroup(*[Line(p3(e + right_c), p3(right_c + (e @ u) * u), color=TILE_C, stroke_width=1.5,
                              stroke_opacity=0.7) for e in el[:25]])
        pt = T("PCA", size=30, color=TILE_C, weight=BOLD).next_to(dp, UP, buff=0.4).align_to(kt, UP)
        pc = T("best flat subspace\n(principal components)", size=22, color=MUTED).next_to(dp, DOWN, buff=0.3)
        pc.align_to(kc, UP)
        self.say("dic_pca")
        self.play(FadeIn(pt), FadeIn(dp), run_time=0.7)
        self.play(Create(pline), run_time=0.8)
        self.play(Create(projs), FadeIn(pc), run_time=1.2)
        yard = T("yardsticks for later", size=26, color=ACC).to_edge(DOWN, buff=0.5)
        self.hold(1.5)
        self.play(FadeIn(yard), run_time=0.5)
        self.sync()

        self.play(FadeOut(VGroup(dk, stars, link, kt, kc, dp, pline, projs, pt, pc, yard)), run_time=0.6)
        nums = VGroup(
            VGroup(T("32,000", size=44, color=ACC, weight=BOLD), T("atoms", size=24, color=MUTED)),
            VGroup(T("1.4 million", size=44, color=ACC, weight=BOLD), T("images", size=24, color=MUTED)),
            VGroup(T("8", size=44, color=ACC, weight=BOLD), T("active atoms per token", size=24, color=MUTED)),
        )
        for n_ in nums:
            n_.arrange(DOWN, buff=0.15)
        nums.arrange(RIGHT, buff=1.2).move_to(0.6 * UP)
        arch = T("archetypal sparse autoencoder: atoms kept close to the real data", size=26)
        arch.next_to(nums, DOWN, buff=0.7)
        self.say("dic_paper")
        self.play(LaggedStart(*[FadeIn(n_, shift=0.1 * UP) for n_ in nums], lag_ratio=0.5), run_time=2.5)
        self.hold(1.5)
        self.play(FadeIn(arch), run_time=0.6)
        self.sync()

        self.play(FadeOut(VGroup(nums, arch)), run_time=0.5)
        found = bullets(["which concepts each task relies on",
                         "concepts that fire around an object, not on it",
                         "the geometry of the atoms"], size=28).move_to(0.6 * UP)
        ft = T("Parts I and II of the paper: measurements", size=30, weight=BOLD).next_to(found, UP, buff=0.5)
        ok = tag("taken as they are", color=GOOD).next_to(found, DOWN, buff=0.6)
        self.reveal("dic_found", [ft] + list(found), tail=2.5)
        self.play(FadeIn(ok), run_time=0.5)
        self.sync()

        # anomalies
        self.play(FadeOut(VGroup(found, ft, ok)), run_time=0.5)
        at = T("Findings that fit the linear picture badly", size=30, weight=BOLD, color=ACC).to_edge(UP, buff=1.3)

        def atom_map(kind):
            m = np.zeros((16, 16))
            if kind == "left":
                m[:, :4] = 1
            elif kind == "right":
                m[:, 12:] = 1
            else:
                m[12:, :] = 1
            m = m * (0.75 + 0.25 * np.random.default_rng(len(kind)).random((16, 16)))
            img = heat_image(m, height=1.5, cmap="fire")
            return Group(img, SurroundingRectangle(img, buff=0, color=DIM, stroke_width=1.5))

        maps = Group(*[Group(atom_map(k), T(k, size=22, color=MUTED)).arrange(DOWN, buff=0.15)
                       for k in ("left", "right", "bottom")]).arrange(RIGHT, buff=0.3)
        maps.move_to(4.0 * LEFT + 0.1 * UP)
        mt = T("dense atoms: fire on about\na quarter of all tokens", size=22, color=INK).next_to(maps, DOWN, buff=0.35)
        self.say("dic_odd")
        self.play(FadeIn(at), run_time=0.5)
        self.play(FadeIn(maps), run_time=1.0)
        self.play(FadeIn(mt), run_time=0.5)
        sheet = T("and position, in the last layers:\na two-dimensional sheet", size=22, color=MUTED)
        sheet.next_to(mt, DOWN, buff=0.35)
        self.hold(2.0)
        self.play(FadeIn(sheet), run_time=0.5)
        self.sync()
        c2 = np.array([0.9, -0.2, 0])
        a1 = arrow_vec(c2, c2 + np.array([1.2, 0.7, 0]), color=LIN)
        a2 = arrow_vec(c2, c2 - np.array([1.2, 0.7, 0]), color=MINK)
        anti = T("opposite pairs:\none signed axis would do", size=22).next_to(VGroup(a1, a2), DOWN, buff=0.35).align_to(mt, DOWN)
        self.say("dic_odd2")
        self.play(GrowArrow(a1), GrowArrow(a2), run_time=0.9)
        self.play(FadeIn(anti), run_time=0.5)
        self.sync()
        protos = np.array([[0, 1.1], [-1.0, -0.7], [1.1, -0.6]])
        rng = np.random.default_rng(5)
        w = rng.dirichlet([0.6, 0.6, 0.6], size=110)
        blend = w @ protos + 0.05 * rng.normal(size=(110, 2))
        c3 = np.array([4.7, 0.0])
        bc = cloud(blend + c3, color=MINK, radius=0.04)
        ps = VGroup(*[Star(5, outer_radius=0.15, color=ACC, fill_opacity=1).move_to(p3(p + c3)) for p in protos])
        bt = T("smooth blends of\na few prototypes?", size=22).next_to(bc, DOWN, buff=0.35).align_to(mt, DOWN)
        self.say("dic_odd3")
        self.play(FadeIn(bc), run_time=1.0)
        self.play(FadeIn(ps), FadeIn(bt), run_time=0.7)
        self.sync()
        geo = T("→ we need a little geometry", size=32, color=ACC, weight=BOLD).to_edge(DOWN, buff=0.25)
        self.say("dic_bridge")
        self.play(FadeIn(geo), Indicate(ps, color=ACC), run_time=1.0)
        self.end()


# ================================================================== S05
class S05_Convex(RScene):
    def construct(self):
        head = self.section("2", "Weighted averages")
        a, b = np.array([-4.5, -1.5, 0]), np.array([-0.5, 1.5, 0])
        da, db = Dot(a, color=LIN, radius=0.09), Dot(b, color=MINK, radius=0.09)
        la = M("a", size=40, color=LIN).next_to(da, DL, buff=0.1)
        lb = M("b", size=40, color=MINK).next_to(db, UR, buff=0.1)
        f = M(r"w_a\, a + w_b\, b", size=46).to_edge(RIGHT, buff=1.2).shift(1.8 * UP)
        c1 = M(r"w_a,\, w_b \ge 0", size=36, color=MUTED)
        c2 = M(r"w_a + w_b = 1", size=36, color=ACC)
        cons = VGroup(c1, c2).arrange(DOWN, buff=0.2).next_to(f, DOWN, buff=0.35)
        self.say("cvx_avg")
        self.play(FadeIn(head), FadeIn(da), FadeIn(db), FadeIn(la), FadeIn(lb), run_time=0.8)
        self.play(Write(f), run_time=1.0)
        self.play(FadeIn(c1), run_time=0.5)
        self.hold(0.8)
        self.play(FadeIn(c2), run_time=0.5)
        self.sync()

        lam = ValueTracker(0.0)
        moving = always_redraw(lambda: Dot((1 - lam.get_value()) * a + lam.get_value() * b, color=ACC, radius=0.1))
        trace = always_redraw(lambda: Line(a, (1 - lam.get_value()) * a + lam.get_value() * b + 1e-4 * RIGHT,
                                           color=ACC, stroke_width=5))
        wl = always_redraw(lambda: M(r"w_b = %.2f" % lam.get_value(), size=36, color=ACC)
                           .next_to(cons, DOWN, buff=0.5))
        self.say("cvx_segment")
        self.add(trace, moving, wl)
        self.play(lam.animate.set_value(1.0), run_time=3.0, rate_func=smooth)
        seg_lab = T("the segment [a, b]", size=26, color=ACC).next_to(Line(a, b).get_center(), DR, buff=0.3)
        self.play(FadeIn(seg_lab), run_time=0.5)
        self.sync()

        # triangle with barycentric readout
        self.remove(moving, trace, wl)
        self.play(FadeOut(VGroup(da, db, la, lb, f, cons, seg_lab)), run_time=0.6)
        A, B, C = np.array([-5.0, -2.0, 0]), np.array([-0.6, -2.0, 0]), np.array([-2.8, 1.8, 0])
        tri = Polygon(A, B, C, color=MINK, fill_opacity=0.18, stroke_width=3)
        vd = VGroup(*[Dot(P, color=col, radius=0.09) for P, col in zip((A, B, C), (LIN, TILE_B, TILE_C))])
        vl = VGroup(M("a", color=LIN).next_to(A, DL, buff=0.1), M("b", color=TILE_B).next_to(B, DR, buff=0.1),
                    M("c", color=TILE_C).next_to(C, UP, buff=0.1))
        wt = ValueTracker(0.0)
        path = [np.array([1 / 3, 1 / 3, 1 / 3]), np.array([0.8, 0.1, 0.1]), np.array([0.1, 0.15, 0.75]),
                np.array([0.3, 0.5, 0.2])]

        def weights():
            s = wt.get_value()
            i = min(int(s), len(path) - 2)
            t = s - i
            return (1 - t) * path[i] + t * path[i + 1]

        pdot = always_redraw(lambda: Dot(sum(w_ * P for w_, P in zip(weights(), (A, B, C))), color=ACC, radius=0.1))

        def bar_group():
            w = weights()
            rows = hbars([("a", w[0], LIN), ("b", w[1], TILE_B), ("c", w[2], TILE_C)], max_value=1.0, width=3.0,
                         size=26)
            return rows.to_edge(RIGHT, buff=1.4).shift(0.6 * UP)

        bg = always_redraw(bar_group)
        btitle = T("barycentric coordinates", size=26, color=ACC).to_edge(RIGHT, buff=1.4).shift(2.1 * UP)
        self.say("cvx_tri")
        self.play(Create(tri), FadeIn(vd), FadeIn(vl), run_time=1.0)
        self.add(pdot, bg)
        self.play(wt.animate.set_value(1.0), run_time=1.6)
        self.play(wt.animate.set_value(2.0), run_time=1.6)
        self.play(FadeIn(btitle), wt.animate.set_value(3.0), run_time=1.6)
        self.sync()

        simplex_f = M(r"\Delta = \{\, w : w_i \ge 0,\ \ w_1 + w_2 + w_3 = 1 \,\}", size=36)
        simplex_f.to_edge(RIGHT, buff=0.6).shift(1.7 * DOWN)
        sname = T("the simplex", size=28, color=MINK, weight=BOLD).next_to(simplex_f, UP, buff=0.2)
        self.say("cvx_simplex")
        self.play(FadeIn(sname), Write(simplex_f), run_time=1.3)
        self.sync()

        self.say("cvx_budget")
        budget = T("a shared budget of 1", size=28, color=ACC).next_to(simplex_f, DOWN, buff=0.3)
        self.play(FadeIn(budget), run_time=0.5)
        path[:] = [np.array([0.3, 0.5, 0.2]), np.array([0.85, 0.1, 0.05]), np.array([0.3, 0.5, 0.2])]
        wt.set_value(0.0)
        self.play(wt.animate.set_value(1.0), run_time=2.0)
        self.play(wt.animate.set_value(2.0), run_time=1.6)
        self.sync()

        # convex vs not convex
        self.remove(pdot, bg)
        self.play(FadeOut(VGroup(tri, vd, vl, btitle, simplex_f, sname, budget)), run_time=0.6)
        good = poly(np.array([[-5.5, -1.5], [-2.5, -2.0], [-1.6, 0.4], [-3.4, 2.0], [-5.6, 0.8]]), color=GOOD, fill=0.2)
        gseg = Line(p3([-5.0, 0.6]), p3([-2.3, -1.2]), color=INK, stroke_width=4)
        bad_pts = np.array([[1.0, -2.0], [5.0, -2.0], [5.0, 2.0], [3.6, 2.0], [3.6, -0.6], [2.4, -0.6], [2.4, 2.0],
                            [1.0, 2.0]])
        bad = poly(bad_pts, color=BAD, fill=0.2)
        bseg = Line(p3([1.7, 1.5]), p3([4.3, 1.5]), color=INK, stroke_width=4)
        out_part = Line(p3([2.4, 1.5]), p3([3.6, 1.5]), color=BAD, stroke_width=7)
        tg = T("convex", size=28, color=GOOD).next_to(good, DOWN, buff=0.3)
        tb = T("not convex", size=28, color=BAD).next_to(bad, DOWN, buff=0.3)
        self.say("cvx_convex")
        self.play(FadeIn(good), FadeIn(bad), run_time=0.8)
        self.play(Create(gseg), FadeIn(tg), run_time=0.9)
        self.hold(1.0)
        self.play(Create(bseg), run_time=0.9)
        self.play(Create(out_part), FadeIn(tb), run_time=0.7)
        # convex hull
        self.sync()
        self.play(FadeOut(VGroup(good, bad, gseg, bseg, out_part, tg, tb)), run_time=0.6)
        rng = np.random.default_rng(21)
        P = rng.uniform([-2.6, -2.0], [2.6, 2.0], size=(14, 2))
        P = P[np.linalg.norm(P / [2.6, 2.0], axis=1) < 1.05]
        P = P + np.array([-1.5, -0.3])
        dots = VGroup(*[Dot(p3(p), color=INK, radius=0.07) for p in P])
        H = hull2d(P)
        band = Circle(radius=3.6, color=ACC, stroke_width=4).move_to(p3(P.mean(0)))
        hull = poly(H, color=ACC, fill=0.12, sw=4)
        self.say("cvx_hull")
        self.play(FadeIn(dots), run_time=0.7)
        self.play(Create(band), run_time=0.8)
        self.play(Transform(band, hull), run_time=1.8)
        ht = T("convex hull", size=30, color=ACC, weight=BOLD).move_to(np.array([2.4, 1.2, 0]), aligned_edge=LEFT)
        self.play(FadeIn(ht), run_time=0.5)
        self.sync()

        verts = VGroup(*[Dot(p3(h), color=ACC, radius=0.12) for h in H])
        vt = para(["polygon  →  polytope", "corners: vertices", "here: archetypes"], size=28).next_to(ht, DOWN, buff=0.4)
        vt.align_to(ht, LEFT)
        vt[2].set_color(ACC)
        self.say("cvx_polytope")
        self.play(FadeIn(vt[0]), run_time=0.5)
        self.hold(1.8)
        self.play(FadeIn(verts, scale=1.4), FadeIn(vt[1]), run_time=0.7)
        self.hold(1.0)
        self.play(FadeIn(vt[2]), Indicate(verts, color=ACC), run_time=0.9)
        self.sync()

        self.end()


# ================================================================== S06
class S06_Minkowski(RScene):
    def construct(self):
        head = self.section("2", "Adding shapes: the Minkowski sum")
        f = M(r"A \oplus B \;=\; \{\, a + b \;:\; a \in A,\ b \in B \,\}", size=46).move_to(1.6 * UP)
        self.say("mk_def")
        self.play(FadeIn(head), run_time=0.6)
        self.play(Write(f), run_time=1.6)
        self.sync()
        self.play(f.animate.scale(0.7).to_corner(UR, buff=0.6), run_time=0.7)

        def sweep_demo(Avert, Bvert, origin, colA, colB, key, label_pos):
            """Slide shape B along segment A (A has 2 vertices)."""
            Avert, Bvert = np.asarray(Avert, float), np.asarray(Bvert, float)
            o2 = np.asarray(origin, float)
            segA = Line(p3(Avert[0] + o2), p3(Avert[1] + o2), color=colA, stroke_width=6)
            shapeB = (Line(p3(Bvert[0] + o2), p3(Bvert[1] + o2), color=colB, stroke_width=6) if len(Bvert) == 2
                      else poly(Bvert + o2, color=colB, fill=0.3))
            t = ValueTracker(0.0)

            def region():
                end = Avert[0] + t.get_value() * (Avert[1] - Avert[0])
                V = minkowski2d(np.array([Avert[0], end + 1e-6]), Bvert) + o2
                return poly(V, color=ACC, fill=0.22, sw=3)

            def moving():
                sh = Avert[0] + t.get_value() * (Avert[1] - Avert[0])
                if len(Bvert) == 2:
                    return Line(p3(Bvert[0] + o2 + sh), p3(Bvert[1] + o2 + sh), color=colB, stroke_width=6)
                return poly(Bvert + o2 + sh, color=colB, fill=0.35)

            return segA, shapeB, t, region, moving

        # two segments
        o = np.array([-4.8, -1.6])
        A = [[0, 0], [2.6, 0]]
        B = [[0, 0], [1.0, 1.8]]
        segA, segB, t, region, moving = sweep_demo(A, B, o, LIN, MINK, "mk_segs", None)
        segB.shift(p3([-1.4, 0.0]))
        la = M("A", color=LIN).next_to(segA, DOWN, buff=0.15)
        lb = M("B", color=MINK).next_to(segB, LEFT, buff=0.15)
        self.say("mk_segs")
        self.play(Create(segA), Create(segB), FadeIn(la), FadeIn(lb), run_time=1.0)
        self.hold(1.5)
        reg = always_redraw(region)
        mov = always_redraw(moving)
        self.add(reg, mov)
        self.play(FadeOut(segB), FadeOut(lb), run_time=0.3)
        self.play(t.animate.set_value(1.0), run_time=2.6, rate_func=smooth)
        pl = T("parallelogram", size=26, color=ACC).next_to(segA, DOWN, buff=0.7)
        self.play(FadeIn(pl), run_time=0.5)
        self.sync()

        # triangle + segment
        o2 = np.array([1.2, -1.8])
        A2 = [[0, 0], [2.2, 0.9]]
        Tri = [[0, 0], [1.6, 0], [0.5, 1.5]]
        segA2, tri, t2, region2, moving2 = sweep_demo(A2, Tri, o2, LIN, MINK, "mk_tri", None)
        self.say("mk_tri")
        self.play(Create(segA2), FadeIn(tri), run_time=0.9)
        self.hold(0.8)
        reg2 = always_redraw(region2)
        mov2 = always_redraw(moving2)
        self.add(reg2, mov2)
        self.play(t2.animate.set_value(1.0), run_time=2.4, rate_func=smooth)
        pent = T("pentagon", size=26, color=ACC).next_to(segA2, DOWN, buff=0.5)
        self.play(FadeIn(pent), run_time=0.5)
        self.sync()

        # vertices of the sum are sums of vertices
        V = minkowski2d(np.array(A2), np.array(Tri)) + o2
        vd = VGroup(*[Dot(p3(v), color=ACC, radius=0.1) for v in V])
        facts = para(["sum of convex shapes: convex", "corners = corner + corner"], size=26)
        facts.next_to(f, DOWN, buff=0.5).align_to(f, LEFT)
        self.say("mk_facts")
        self.play(FadeIn(facts[0]), run_time=0.6)
        self.hold(2.2)
        self.play(FadeIn(vd, scale=1.5), FadeIn(facts[1]), run_time=0.8)
        self.play(Indicate(vd, color=WHITE), run_time=1.0)
        self.sync()

        # zonotope: a box from three segments (oblique drawing)
        self.remove(reg, mov, reg2, mov2)
        self.play(FadeOut(VGroup(segA, la, pl, segA2, tri, pent, vd, facts)), run_time=0.6)
        ex, ey, ez = np.array([1.8, 0, 0]), np.array([0, 1.6, 0]), np.array([0.9, 0.6, 0])
        base = np.array([-3.6, -1.6, 0])
        segs = VGroup(Line(base, base + ex, color=LIN, stroke_width=6), Line(base, base + ey, color=MINK,
                                                                             stroke_width=6),
                      Line(base, base + ez, color=TILE_C, stroke_width=6))
        corners = [base + i * ex + j * ey + k * ez for i in (0, 1) for j in (0, 1) for k in (0, 1)]
        edges = VGroup()
        for p in corners:
            for e in (ex, ey, ez):
                q = p + e
                if any(np.allclose(q, c) for c in corners):
                    edges.add(Line(p, q, color=ACC, stroke_width=2.5))
        zt = para(["three segments  →  a box", "(slanted if they are)", "a sum of segments: a zonotope"], size=28)
        zt[1].set_color(MUTED)
        zt.next_to(edges, RIGHT, buff=1.0)
        self.say("mk_zono")
        self.play(Create(segs), run_time=1.0)
        self.play(Create(edges), run_time=1.6)
        self.play(FadeIn(zt), run_time=0.6)
        self.end()


# ================================================================== S07
class S07_AA(RScene):
    def construct(self):
        head = self.section("2", "Archetypal analysis")
        rng = np.random.default_rng(3)
        protos = np.array([[-1.9, -1.2], [2.1, -1.0], [0.1, 1.9]])
        w = rng.dirichlet([1.0, 1.0, 1.0], size=140)
        X = w @ protos + 0.28 * rng.normal(size=(140, 2))
        c0 = np.array([-2.2, -0.2])
        dots = cloud(X + c0, color=MINK, radius=0.045)
        H = hull2d(X)
        hull = poly(H + c0, color=DIM, fill=0.0, sw=1.5)
        arch = protos * 0.9   # inside the hull of the data
        archd = VGroup(*[Star(5, outer_radius=0.17, color=ACC, fill_opacity=1).move_to(p3(a + c0)) for a in arch])
        tri = poly(arch + c0, color=ACC, fill=0.1, sw=3)
        txt = para(["K archetypes", "inside the hull of the data"], size=28).to_edge(RIGHT, buff=0.8).shift(1.5 * UP)
        txt[0].set_color(ACC)
        self.say("aa_intro")
        self.play(FadeIn(head), FadeIn(dots), run_time=0.8)
        self.play(Create(hull), run_time=0.8)
        self.play(FadeIn(archd, scale=1.4), Create(tri), FadeIn(txt), run_time=1.2)
        self.sync()

        # projection on the triangle
        def proj_tri(x, V):
            # nearest point of a triangle (check inside via barycentric, else nearest on edges)
            a, b, c = V
            M_ = np.array([b - a, c - a]).T
            l = np.linalg.solve(M_, x - a)
            if l[0] >= 0 and l[1] >= 0 and l.sum() <= 1:
                return x
            best, bd = None, 1e9
            for p, q in ((a, b), (b, c), (c, a)):
                t = np.clip((x - p) @ (q - p) / ((q - p) @ (q - p)), 0, 1)
                r = p + t * (q - p)
                if np.linalg.norm(x - r) < bd:
                    best, bd = r, np.linalg.norm(x - r)
            return best

        Xh = np.array([proj_tri(x, arch) for x in X])
        moved = np.linalg.norm(X - Xh, axis=1) > 1e-9
        links = VGroup(*[Line(p3(x + c0), p3(xh + c0), color=BAD, stroke_width=2)
                         for x, xh, m in zip(X, Xh, moved) if m])
        fit = para(["each point → nearest point", "of the polytope", "inside: kept", "outside: pulled in"], size=24)
        fit.next_to(txt, DOWN, buff=0.5).align_to(txt, LEFT)
        self.say("aa_fit")
        self.play(FadeIn(fit[0]), FadeIn(fit[1]), run_time=0.6)
        self.hold(1.5)
        self.play(FadeIn(fit[2]), run_time=0.5)
        self.play(Create(links), FadeIn(fit[3]), run_time=1.5)
        new_dots = cloud(Xh + c0, color=MINK, radius=0.045)
        self.play(Transform(dots, new_dots), run_time=1.5)
        self.sync()

        err = M(r"\text{error} = \text{average of } \| x - \hat x \|^2", size=34).next_to(fit, DOWN, buff=0.6)
        err.align_to(txt, LEFT)
        self.say("aa_err")
        self.play(Write(err), Indicate(links, color=BAD), run_time=1.3)
        self.sync()

        # three panels with K = 2 on the same elongated data
        self.play(FadeOut(VGroup(dots, hull, archd, tri, txt, links, fit, err)), run_time=0.6)
        ang = 0.35
        R = np.array([[np.cos(ang), -np.sin(ang)], [np.sin(ang), np.cos(ang)]])
        D = (rng.normal(size=(70, 2)) * [1.1, 0.32]) @ R.T
        u = R @ np.array([1.0, 0])
        cents = [-1.35, 0.0, 1.35]
        panels = VGroup()
        titles = ["k-means (K = 2)", "archetypal analysis (K = 2)", "PCA (1 component)"]
        cols = [LIN, ACC, TILE_C]
        km_c = np.array([D[(D @ u) < 0].mean(0), D[(D @ u) >= 0].mean(0)])
        s_proj = D @ u
        a_lo, a_hi = np.quantile(s_proj, 0.08), np.quantile(s_proj, 0.92)
        for i, cx in enumerate(cents):
            off = np.array([cx * 3.3, -0.1])
            pts = cloud(D + off, color=MINK, radius=0.035)
            if i == 0:
                rep = np.array([km_c[0] if (d @ u) < 0 else km_c[1] for d in D])
                extra = VGroup(*[Star(5, outer_radius=0.14, color=cols[i], fill_opacity=1).move_to(p3(c + off))
                                 for c in km_c])
            elif i == 1:
                rep = np.array([np.clip(d @ u, a_lo, a_hi) * u for d in D])
                extra = VGroup(Line(p3(a_lo * u + off), p3(a_hi * u + off), color=cols[i], stroke_width=5),
                               *[Star(5, outer_radius=0.14, color=cols[i], fill_opacity=1).move_to(p3(s * u + off))
                                 for s in (a_lo, a_hi)])
            else:
                rep = np.array([(d @ u) * u for d in D])
                extra = Line(p3(-2.2 * u + off), p3(2.2 * u + off), color=cols[i], stroke_width=4)
            lines = VGroup(*[Line(p3(d + off), p3(r + off), color=cols[i], stroke_width=1.2, stroke_opacity=0.6)
                             for d, r in zip(D, rep)])
            e = np.mean(np.sum((D - rep) ** 2, axis=1))
            tt = T(titles[i], size=24, color=cols[i], weight=BOLD).move_to(p3(off + np.array([0, 1.9])))
            et = M(r"\text{error} = %.2f" % e, size=30, color=cols[i]).move_to(p3(off + np.array([0, -1.5])))
            panels.add(VGroup(tt, pts, lines, extra, et))
        self.say("aa_compare")
        self.play(FadeIn(panels[0][:2]), FadeIn(panels[2][:2]), run_time=0.8)
        self.play(Create(panels[0][2]), FadeIn(panels[0][3]), run_time=1.2)
        self.play(Create(panels[2][2]), FadeIn(panels[2][3]), run_time=1.2)
        self.play(FadeIn(panels[0][4]), FadeIn(panels[2][4]), run_time=0.5)
        self.sync()
        self.say("aa_between")
        self.play(FadeIn(panels[1][:2]), run_time=0.6)
        self.play(Create(panels[1][2]), FadeIn(panels[1][3]), FadeIn(panels[1][4]), run_time=1.4)
        order = M(r"\text{PCA} \;\le\; \text{archetypal analysis} \;\le\; k\text{-means}", size=34, color=ACC)
        order.to_edge(DOWN, buff=0.45)
        sub = T("(errors; made precise later)", size=22, color=MUTED).next_to(order, DOWN, buff=0.12)
        order.shift(0.25 * UP)
        sub.shift(0.25 * UP)
        self.play(FadeIn(order), FadeIn(sub), run_time=0.8)
        self.end()
