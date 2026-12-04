"""Part 6 of "Box or Simplex?": contributions 4 and 5, and the conclusion (S21-S23)."""

from common import *

T4 = load_npz("t4_hexagon.npz")
R6 = load_json("r6_position_additive.json")["results"]
R6P = load_npz("r6_position_plane.npz")

# triangle of side 1 centred at the origin (centroid), top corner up
TRI = np.array([[0.0, 1 / np.sqrt(3)], [-0.5, -0.5 / np.sqrt(3)], [0.5, -0.5 / np.sqrt(3)]])


def chapter(scene, number, title, sub, key, hold=None):
    card_ = scene.chapter_card(f"Contribution {number}", title, sub, key=key)
    if hold is None:
        scene.sync(-0.2)
    else:
        scene.hold(hold)
    scene.play(FadeOut(card_), run_time=0.6)


def support(points, u):
    return float(np.max(np.asarray(points) @ np.asarray(u)))


# ================================================================== S21
class S21_Identifiability(RScene):
    def construct(self):
        chapter(self, 4, "Identifiability", "can concepts be recovered from the tokens?", "id_claim", hold=4.5)
        head = self.section("C4", "The paper's claim")
        claim = para(["a Minkowski sum can be written as a sum in many ways",
                      "→ concepts cannot be recovered from the tokens of one layer"], size=28)
        claim.move_to(0.4 * UP)
        self.play(FadeIn(head), FadeIn(claim[0]), run_time=0.8)
        self.hold(2.0)
        self.play(FadeIn(claim[1]), run_time=0.7)
        self.sync()

        # the support function
        h2 = self.section("C4", "The support function")
        self.play(FadeOut(claim), ReplacementTransform(head, h2), run_time=0.6)
        sc, C = 2.6, np.array([-3.2, -0.6])
        V = C + sc * TRI
        tri = poly(V, color=MINK, fill=0.2)
        org = Dot(p3(C), radius=0.06, color=MUTED)
        ang = ValueTracker(np.deg2rad(60))

        def u():
            return np.array([np.cos(ang.get_value()), np.sin(ang.get_value())])

        def hval():
            return support(sc * TRI, u())

        uarr = always_redraw(lambda: arrow_vec(p3(C), p3(C + 1.0 * u()), color=ACC, sw=5))
        sline = always_redraw(lambda: Line(p3(C + hval() * u() - 3.0 * np.array([-u()[1], u()[0]])),
                                           p3(C + hval() * u() + 3.0 * np.array([-u()[1], u()[0]])),
                                           color=LIN, stroke_width=3))
        reach = always_redraw(lambda: DashedLine(p3(C), p3(C + hval() * u()), color=LIN, stroke_width=3))
        df = VGroup(M(r"h(u) = \max_{x \in \text{shape}} \langle x, u \rangle", size=40),
                    T("how far the shape reaches in direction u", size=24, color=LIN)).arrange(DOWN, buff=0.3)
        df.to_edge(RIGHT, buff=0.6).shift(0.8 * UP)
        self.say("id_support")
        self.play(FadeIn(tri), FadeIn(org), run_time=0.7)
        self.add(uarr)
        self.play(FadeIn(df[0]), run_time=0.8)
        self.add(reach, sline)
        self.play(FadeIn(df[1]), run_time=0.5)
        self.play(ang.animate.set_value(np.deg2rad(60 + 300)), run_time=max(self.remaining() - 0.5, 3.0),
                  rate_func=linear)
        self.sync()

        add = M(r"h_{A \oplus B}(u) \;=\; h_A(u) + h_B(u)", size=42, color=ACC).next_to(df, DOWN, buff=0.7)
        self.say("id_add")
        self.play(Write(add), run_time=1.2)
        self.sync()
        add2 = T("a shape as a sum  =  its support function\nsplit into a sum of support functions", size=24)
        add2.next_to(add, DOWN, buff=0.4)
        self.say("id_add2")
        self.play(FadeIn(add2), run_time=0.7)
        self.sync()

        # sublinear functions
        self.remove(uarr, reach, sline)
        self.play(FadeOut(VGroup(tri, org, df, add2)), add.animate.scale(0.8).to_edge(UP, buff=1.1), run_time=0.7)
        th = VGroup(T("support functions = exactly the sublinear functions", size=28, color=ACC),
                    VGroup(M(r"h(\lambda u) = \lambda\, h(u), \quad \lambda \ge 0", size=38),
                           T("scaling the direction scales the value", size=22, color=MUTED)).arrange(DOWN, buff=0.15),
                    VGroup(M(r"h(u + v) \le h(u) + h(v)", size=38),
                           T("subadditivity (like the triangle inequality)", size=22, color=MUTED)).arrange(DOWN,
                                                                                                         buff=0.15))
        th.arrange(DOWN, buff=0.5).move_to(0.2 * DOWN)
        self.say("id_sublinear")
        self.play(FadeIn(th[0]), run_time=0.7)
        self.hold(2.5)
        self.play(FadeIn(th[1]), run_time=0.7)
        self.hold(2.0)
        self.play(FadeIn(th[2]), run_time=0.7)
        self.sync()

        # the proof step and its gap
        h3 = self.section("C4", "The gap in the proof")
        self.play(FadeOut(VGroup(th, add)), ReplacementTransform(h2, h3), run_time=0.6)
        st = VGroup(M(r"s \text{ sublinear}, \quad 0 \le s \le h", size=40),
                    M(r"h \;=\; (h - s) \;+\; s", size=48),
                    T("“so s gives a piece of the sum”", size=26, color=MUTED)).arrange(DOWN, buff=0.45)
        st.move_to(0.6 * UP)
        self.say("id_step")
        self.play(FadeIn(st[0]), run_time=0.7)
        self.hold(1.5)
        self.play(Write(st[1]), run_time=1.0)
        self.hold(1.0)
        self.play(FadeIn(st[2]), run_time=0.6)
        self.sync()
        gap = VGroup(T("but h − s need not be sublinear", size=30, color=BAD, weight=BOLD),
                     T("a difference of sublinear functions is not sublinear in general", size=24, color=BAD))
        gap.arrange(DOWN, buff=0.2).next_to(st, DOWN, buff=0.6)
        box = SurroundingRectangle(st[1][0][2:7], color=BAD, buff=0.08)
        self.say("id_gap")
        self.play(Create(box), FadeIn(gap[0]), run_time=0.8)
        self.hold(2.0)
        self.play(FadeIn(gap[1]), run_time=0.6)
        self.sync()

        # counterexample
        h4 = self.section("C4", "A counterexample")
        self.play(FadeOut(VGroup(st, gap, box)), ReplacementTransform(h3, h4), run_time=0.6)
        sc, C = 3.6, np.array([-3.4, -1.0])
        tri = poly(C + sc * TRI, color=MINK, fill=0.18)
        seg = Line(p3(C + sc * np.array([-0.1, 0])), p3(C + sc * np.array([0.1, 0])), color=LIN, stroke_width=8)
        segl = M(r"[-0.1,\ 0.1]", size=28, color=LIN).next_to(seg, DOWN, buff=0.2)
        tril = T("triangle of side 1, centred at the origin", size=22, color=MINK).next_to(tri, DOWN, buff=0.25)
        sdef = M(r"s = \text{support function of the segment}", size=34)
        sok = T("sublinear, and 0 ≤ s ≤ h (the segment is inside)", size=22, color=GOOD)
        VGroup(sdef, sok).arrange(DOWN, buff=0.2).to_edge(RIGHT, buff=0.5).shift(2.0 * UP)
        self.say("id_counter")
        self.play(FadeIn(tri), FadeIn(tril), run_time=0.8)
        self.hold(1.5)
        self.play(Create(seg), FadeIn(segl), run_time=0.7)
        self.hold(1.0)
        self.play(FadeIn(sdef), run_time=0.6)
        self.hold(1.5)
        self.play(FadeIn(sok), run_time=0.6)
        self.sync()

        uu = np.array([np.cos(PI / 3), np.sin(PI / 3)])
        vv = np.array([np.cos(2 * PI / 3), np.sin(2 * PI / 3)])
        ua = arrow_vec(p3(C), p3(C + 1.4 * uu), color=ACC, sw=5)
        va = arrow_vec(p3(C), p3(C + 1.4 * vv), color=TILE_C, sw=5)
        ul = M("u", size=34, color=ACC).next_to(ua.get_end(), RIGHT, buff=0.1)
        vl = M("v", size=34, color=TILE_C).next_to(va.get_end(), LEFT, buff=0.1)
        tab = VGroup(
            M(r"h(u) = 0.5,\quad s(u) = 0.05 \;\Rightarrow\; (h-s)(u) = 0.45", size=32),
            M(r"h(v) = 0.5,\quad s(v) = 0.05 \;\Rightarrow\; (h-s)(v) = 0.45", size=32)).arrange(DOWN, buff=0.3)
        tab.to_edge(RIGHT, buff=0.4).shift(0.3 * UP)
        self.say("id_uv")
        self.play(GrowArrow(ua), GrowArrow(va), FadeIn(ul), FadeIn(vl), run_time=0.8)
        self.hold(1.5)
        self.play(FadeIn(tab), run_time=0.8)
        self.sync()

        w = uu + vv
        wa = arrow_vec(p3(C), p3(C + 1.4 * w), color=INK, sw=5)
        wl = M("u+v", size=30).next_to(wa.get_end(), RIGHT, buff=0.1)
        top = Dot(p3(C + sc * TRI[0]), color=ACC, radius=0.09)
        sm = VGroup(M(r"|u+v| \approx 1.73, \quad \text{top corner at height } 0.58", size=30),
                    M(r"h(u+v) = 1.73 \times 0.58 = 1,\quad s(u+v) = 0", size=32),
                    M(r"(h-s)(u+v) = 1", size=36, color=ACC)).arrange(DOWN, buff=0.25)
        sm.next_to(tab, DOWN, buff=0.5)
        self.say("id_sum")
        self.play(GrowArrow(wa), FadeIn(wl), FadeIn(top, scale=1.5), run_time=0.8)
        self.play(FadeIn(sm[0]), run_time=0.6)
        self.hold(3.0)
        self.play(FadeIn(sm[1]), run_time=0.6)
        self.hold(2.0)
        self.play(FadeIn(sm[2]), run_time=0.6)
        self.sync()

        fail = VGroup(M(r"1 \;\le\; 0.45 + 0.45 = 0.9 \;?", size=44, color=BAD),
                      T("fails: h − s is not a support function", size=26, color=BAD)).arrange(DOWN, buff=0.25)
        fail.next_to(sm, DOWN, buff=0.4)
        self.say("id_fail")
        self.play(FadeOut(VGroup(sdef, sok)), FadeIn(fail[0]), run_time=0.7)
        self.hold(2.5)
        self.play(FadeIn(fail[1]), Indicate(seg, color=BAD), run_time=0.8)
        # a triangle = sum of smaller triangles of the same shape
        cs = np.array([3.4, -0.4])
        small = VGroup(poly(cs + 0.5 * sc * TRI + np.array([-1.9, 0]), color=MINK, fill=0.3),
                       M(r"\oplus", size=40).move_to(p3(cs + np.array([-0.9, 0]))),
                       poly(cs + 0.5 * sc * TRI + np.array([0.1, 0]), color=MINK, fill=0.3),
                       M("=", size=40).move_to(p3(cs + np.array([1.1, 0]))),
                       poly(cs + 0.5 * sc * TRI * 1.0 + np.array([2.5, 0]), color=MINK, fill=0.15))
        small[4].scale(2.0, about_point=small[4].get_center())
        small[4].move_to(p3(cs + np.array([2.6, 0])))
        self.hold(3.0)
        st_ = T("a triangle is a sum only of smaller triangles of its shape", size=22, color=MINK)
        st_.next_to(small, DOWN, buff=0.5)
        self.play(FadeOut(VGroup(tab, sm, fail)), run_time=0.5)
        self.play(FadeIn(small), FadeIn(st_), run_time=0.8)
        self.sync()

        # what does hold
        h5 = self.section("C4", "What does hold")
        self.play(FadeOut(VGroup(tri, seg, segl, tril, ua, va, ul, vl, wa, wl, top, small, st_)),
                  ReplacementTransform(h4, h5), run_time=0.7)
        hb = bullets(["shift two pieces in opposite directions:  (A + t) ⊕ (B − t)",
                      "half-size copies:  A = ½A ⊕ ½A",
                      "even pieces that are not sums: the hexagon = 3 segments = 2 triangles"], size=24)
        hb.move_to(1.2 * UP)
        G, Tv = T4["G"], T4["T"]
        hx1 = VGroup(poly(np.array([-2.0, -1.8]) + 0.9 * minkowski2d(minkowski2d(
            np.array([-G[0] / 2, G[0] / 2]), np.array([-G[1] / 2, G[1] / 2])), np.array([-G[2] / 2, G[2] / 2])),
            color=ACC, fill=0.12), *[Line(p3(np.array([-2.0, -1.8]) - 0.45 * g), p3(np.array([-2.0, -1.8]) + 0.45 * g),
                                      color=LIN, stroke_width=5) for g in G])
        hx2 = VGroup(poly(np.array([2.0, -1.8]) + 0.9 * minkowski2d(Tv, -Tv), color=ACC, fill=0.12),
                     poly(np.array([2.0, -1.8]) + 0.9 * Tv, color=TILE_B, fill=0.2),
                     poly(np.array([2.0, -1.8]) - 0.9 * Tv, color=TILE_C, fill=0.2))
        eq = M("=", size=48).move_to(np.array([0, -1.8, 0]))
        self.say("id_holds")
        self.play(FadeIn(hb[0]), run_time=0.6)
        self.hold(2.0)
        self.play(FadeIn(hb[1]), run_time=0.6)
        self.hold(2.5)
        self.play(FadeIn(hb[2]), run_time=0.6)
        self.play(FadeIn(hx1), FadeIn(eq), FadeIn(hx2), run_time=0.9)
        self.sync()

        nar = para(["but: this concerns the set, with all tiles active",
                    "if all pieces are segments, the sum determines",
                    "their directions and their total lengths"], size=24)
        nar.to_edge(DOWN, buff=0.3)
        nar[0].set_color(ACC)
        self.say("id_narrow")
        self.play(FadeOut(VGroup(hx1, hx2, eq)), run_time=0.4)
        self.play(FadeIn(nar[0]), run_time=0.6)
        self.hold(2.0)
        self.play(FadeIn(nar[1:]), run_time=0.7)
        self.sync()

        # identifiability in practice
        self.play(FadeOut(VGroup(hb, nar)), run_time=0.5)
        cL, cR = np.array([-3.4, -0.9]), np.array([3.4, -0.9])
        imL = scatter_image(T4["X_lin"], cL, 1.5, color=LIN, half_extent=1.05, dot=3, alpha=0.4)
        imR = scatter_image(T4["X_blk"], cR, 1.5, color=TILE_B, half_extent=1.05, dot=3, alpha=0.4)
        rec = para(["recoverable in practice: not from the set,",
                    "from sparsity and the joint distribution of the codes"], size=26).move_to(2.2 * UP)
        rec[1].set_color(ACC)
        one = T("one set, two clouds you can tell apart at a glance", size=22, color=MUTED).move_to(np.array([0, -3.2, 0]))
        self.say("id_identify")
        self.play(FadeIn(rec), run_time=0.8)
        self.hold(3.5)
        self.play(FadeIn(imL), FadeIn(imR), FadeIn(one), run_time=1.0)
        self.sync()

        self.play(FadeOut(Group(imL, imR, one, rec)), run_time=0.6)
        ver = VGroup(T("“concepts cannot be recovered from one layer”: too strong as stated", size=26, color=BAD),
                     T("practical advice still stands:", size=26, color=GOOD),
                     T("the attention weights are exactly the weights of each head's\naverage, and they are available",
                       size=24)).arrange(DOWN, buff=0.35).move_to(0.6 * UP)
        self.say("id_verdict")
        self.play(FadeIn(ver[0]), run_time=0.7)
        self.hold(2.5)
        self.play(FadeIn(ver[1:]), run_time=0.8)
        self.sync()
        conj = VGroup(T("Conjecture", size=26, color=ACC, weight=BOLD),
                                   T("a tile that is sometimes active alone shows up as a visible piece of the set;",
                                     size=22),
                                   T("whether sparsity identifies tiles in general remains open", size=22))
        conj.arrange(DOWN, buff=0.18)
        cb = VGroup(card(conj, color=ACC, buff=0.3), conj).next_to(ver, DOWN, buff=0.6)
        self.say("id_conj")
        self.play(FadeIn(cb), run_time=0.8)
        self.end()


# ================================================================== S22
def grid16(side=4.2, color=DIM):
    s = side / 16
    g = VGroup()
    for i in range(16):
        for j in range(16):
            g.add(Square(s, stroke_width=0.8, stroke_color=color).move_to(np.array([(j - 7.5) * s, (7.5 - i) * s, 0])))
    return g


class S22_Position(RScene):
    def construct(self):
        chapter(self, 5, "Position: a structure we can observe", "the one factor whose value we know", "po_intro",
                hold=4.0)
        head = self.section("C5", "The position table")
        gr = grid16().move_to(np.array([-3.4, -0.4, 0]))
        cell = gr[16 * 4 + 10].copy().set_fill(ACC, opacity=0.9)
        gl = T("16 × 16 grid of patches", size=22, color=MUTED).next_to(gr, DOWN, buff=0.25)
        self.play(FadeIn(head), FadeIn(gr), FadeIn(gl), run_time=0.8)
        self.play(FadeIn(cell), run_time=0.5)
        self.sync()

        pf = VGroup(M(r"P_{ij} = \text{mean over 1,000 images of the token at } (i, j)", size=30),
                    M(r"\;-\; \text{overall mean}", size=30)).arrange(DOWN, buff=0.15, aligned_edge=LEFT)
        pf.to_edge(RIGHT, buff=0.4).shift(1.4 * UP)
        pn = T("a table of 256 vectors", size=24, color=ACC).next_to(pf, DOWN, buff=0.3)
        ij = VGroup(M("i", size=30, color=ACC).next_to(gr, LEFT, buff=0.15).set_y(cell.get_y()),
                    M("j", size=30, color=ACC).next_to(gr, UP, buff=0.15).set_x(cell.get_x()))
        self.say("po_table")
        self.play(FadeIn(pf), FadeIn(ij), run_time=0.9)
        self.hold(3.0)
        self.play(FadeIn(pn), run_time=0.5)
        self.sync()

        add = M(r"P_{ij} \;\approx\; r_i + c_j", size=46, color=ACC).next_to(pn, DOWN, buff=0.6)
        rowb = SurroundingRectangle(VGroup(*gr[16 * 4:16 * 5]), color=LIN, buff=0.02)
        colb = SurroundingRectangle(VGroup(*[gr[16 * k + 10] for k in range(16)]), color=TILE_B, buff=0.02)
        al = para(["row effect r_i + column effect c_j:", "position = a Minkowski sum of the two sets,",
                   "with no coupling"], size=22).next_to(add, DOWN, buff=0.3)
        self.say("po_additive")
        self.play(Write(add), run_time=1.0)
        self.play(Create(rowb), Create(colb), run_time=0.8)
        self.hold(1.0)
        self.play(FadeIn(al), run_time=0.7)
        self.sync()

        # R^2
        self.play(FadeOut(VGroup(gr, gl, cell, ij, rowb, colb, pf, pn, al)), add.animate.move_to(2.2 * UP), run_time=0.6)
        r2 = M(r"R^2 = 1 - \frac{\| P - \text{fit} \|^2}{\| P \|^2}", size=44).move_to(0.6 * UP)
        r2n = VGroup(T("share of the variance explained", size=24, color=MUTED),
                     T("variance: average squared distance to the mean", size=22, color=MUTED),
                     T("100% = perfect fit;  0% = no better than the mean", size=24)).arrange(DOWN, buff=0.2)
        r2n.next_to(r2, DOWN, buff=0.4)
        self.say("po_r2")
        self.play(Write(r2), FadeIn(r2n[0]), run_time=1.0)
        self.hold(1.5)
        self.play(FadeIn(r2n[1]), run_time=0.5)
        self.hold(1.5)
        self.play(FadeIn(r2n[2]), run_time=0.5)
        self.sync()

        base = VGroup(T("chance level", size=26, color=ACC),
                      M(r"\text{free entries: } 255, \quad \text{additive model: } 15 + 15", size=32),
                      M(r"\text{random table: } 30 / 255 \approx 11.8\%", size=36, color=MUTED)).arrange(DOWN, buff=0.3)
        base.move_to(0.4 * DOWN)
        self.say("po_baseline")
        self.play(FadeOut(VGroup(r2, r2n)), run_time=0.4)
        self.play(FadeIn(base[0]), FadeIn(base[1]), run_time=0.8)
        self.hold(5.0)
        self.play(FadeIn(base[2]), run_time=0.6)
        self.sync()

        post = R6["trained_postnorm"]
        sh = post["split_half"]["a_to_b"]
        bars = hbars([("additive fit", post["r2_additive"], ACC),
                      ("fitted on half, scored on the other", sh["r2_additive_fit_of_other_half"], GOOD),
                      ("ceiling: one half's exact table", sh["r2_ceiling_other_half_table"], C_GAUSS),
                      ("random table (chance)", post["r2_additive_null_generic_table"], DIM)],
                     max_value=1.0, width=5.0, fmt="{:.1%}", size=22)
        bars.move_to(np.array([0.8, -0.6, 0]))
        self.say("po_result")
        self.play(FadeOut(base), run_time=0.4)
        self.play(*grow_bars(bars[:1]), FadeIn(bars[3]), run_time=0.9)
        self.hold(2.5)
        self.play(*grow_bars(bars[1:2]), run_time=0.8)
        self.hold(3.0)
        self.play(*grow_bars(bars[2:3]), run_time=0.8)
        self.sync()

        # arcs and the position plane
        h2 = self.section("C5", "Row arc + column arc")
        self.play(FadeOut(VGroup(bars, add)), ReplacementTransform(head, h2), run_time=0.6)
        F = R6P["coords_F"].reshape(16, 16, 2)
        Pm = R6P["coords_P"]
        scl = 0.38
        mean = F.mean((0, 1))
        rows = F.mean(1) - mean
        cols = F.mean(0) - mean
        cr, cc = np.array([-5.0, 0.2]), np.array([-1.6, 0.2])
        rdots = VGroup(*[Dot(p3(cr + scl * r), radius=0.06, color=LIN) for r in rows])
        cdots = VGroup(*[Dot(p3(cc + scl * c), radius=0.06, color=TILE_B) for c in cols])
        rline = VMobject(color=LIN, stroke_width=3).set_points_smoothly([p3(cr + scl * r) for r in rows])
        cline = VMobject(color=TILE_B, stroke_width=3).set_points_smoothly([p3(cc + scl * c) for c in cols])
        rl = T("16 row effects", size=22, color=LIN).move_to(p3(cr + np.array([0, -2.3])))
        cl_ = T("16 column effects", size=22, color=TILE_B).move_to(p3(cc + np.array([0, -2.3])))
        rows_s, cols_s = post["rows"], post["columns"]
        at = VGroup(T(f"rows: {rows_s['var_share_pc1']:.0%} on one direction, {rows_s['var_share_pc1_2']:.0%} on two",
                      size=22, color=LIN),
                    T(f"columns: {cols_s['var_share_pc1']:.0%} and {cols_s['var_share_pc1_2']:.0%}", size=22,
                      color=TILE_B),
                    T("each summand: an arc, ordered by the index", size=24, color=ACC))
        at.arrange(DOWN, buff=0.25, aligned_edge=LEFT).to_edge(RIGHT, buff=0.4).shift(0.6 * UP)
        self.say("po_arcs")
        self.play(LaggedStart(*[FadeIn(d, scale=1.5) for d in rdots], lag_ratio=0.05), FadeIn(rl), run_time=1.0)
        self.play(Create(rline), FadeIn(at[0]), run_time=0.8)
        self.hold(1.5)
        self.play(LaggedStart(*[FadeIn(d, scale=1.5) for d in cdots], lag_ratio=0.05), FadeIn(cl_), run_time=1.0)
        self.play(Create(cline), FadeIn(at[1]), run_time=0.8)
        self.hold(1.0)
        self.play(FadeIn(at[2]), run_time=0.6)
        self.sync()

        # the plane: measured dots + additive lattice
        self.play(FadeOut(VGroup(rdots, cdots, rline, cline, rl, cl_, at)), run_time=0.6)
        cp = np.array([-3.2, -0.5])
        sp = 0.52
        lat = VGroup()
        for i in range(16):
            lat.add(VMobject(color=LIN, stroke_width=2, stroke_opacity=0.8)
                    .set_points_as_corners([p3(cp + sp * F[i, j]) for j in range(16)]))
        for j in range(16):
            lat.add(VMobject(color=TILE_B, stroke_width=2, stroke_opacity=0.8)
                    .set_points_as_corners([p3(cp + sp * F[i, j]) for i in range(16)]))
        dots = VGroup(*[Dot(p3(cp + sp * p), radius=0.04, color=INK) for p in Pm])
        pl = VGroup(T("dots: measured positions", size=22),
                    T("lines: additive fit (row arcs + column arcs)", size=22, color=ACC)).arrange(DOWN, buff=0.2,
                                                                                                aligned_edge=LEFT)
        pl.to_edge(RIGHT, buff=0.4).shift(1.6 * UP)
        self.say("po_plane")
        self.play(FadeIn(dots), FadeIn(pl[0]), run_time=1.0)
        self.play(Create(lat), FadeIn(pl[1]), run_time=2.0)
        self.sync()

        pos = para(["position = row arc ⊕ column arc", "the paper's two-dimensional sheet",
                    "a positive result for additive composition"], size=24).next_to(pl, DOWN, buff=0.6)
        pos.align_to(pl, LEFT)
        pos[2].set_color(GOOD)
        self.say("po_positive")
        self.play(FadeIn(pos[0]), run_time=0.6)
        self.hold(2.0)
        self.play(FadeIn(pos[1]), run_time=0.5)
        self.hold(1.5)
        self.play(FadeIn(pos[2]), run_time=0.5)
        self.sync()

        cur = para(["but the summands are arcs, not simplices:", "two signed directions per factor",
                    "describe them as well as", "tiles of 16 archetypes", "what holds: additive composition,",
                    "shared by both hypotheses"], size=22).move_to(pos, aligned_edge=UL)
        cur[4:].set_color(ACC)
        self.say("po_curves")
        self.play(FadeOut(pos), run_time=0.4)
        self.play(FadeIn(cur[0]), run_time=0.5)
        self.hold(2.0)
        self.play(FadeIn(cur[1:4]), run_time=0.6)
        self.hold(2.5)
        self.play(FadeIn(cur[4:]), run_time=0.5)
        self.sync()

        # limits
        h3 = self.section("C5", "Limits, and two oddities explained")
        self.play(FadeOut(VGroup(dots, lat, pl, cur)), ReplacementTransform(h2, h3), run_time=0.6)
        lim = bullets(["a token has one position, never a mix: box vs simplex is never tested",
                       f"position: only {post['position_share_of_token_variance']:.1%} of a token's variance",
                       f"the random twin is additive too: {R6['random_postnorm']['r2_additive']:.0%}"], size=24)
        lim.move_to(0.6 * UP)
        self.say("po_limits")
        self.play(FadeIn(lim[0]), run_time=0.7)
        self.sync()
        self.say("po_limits2")
        self.play(FadeIn(lim[1]), run_time=0.6)
        self.hold(2.0)
        self.play(FadeIn(lim[2]), run_time=0.6)
        self.sync()

        # signed axis -> two opposite dense atoms
        self.play(FadeOut(lim), run_time=0.5)
        ax_ = NumberLine(x_range=[-1, 1, 0.5], length=8.0, color=MUTED, include_numbers=False).move_to(1.2 * UP)
        lt = T("left", size=24, color=LIN).next_to(ax_, LEFT, buff=0.2)
        rt = T("right", size=24, color=TILE_B).next_to(ax_, RIGHT, buff=0.2)
        rng = np.random.default_rng(3)
        vals = rng.uniform(-1, 1, 40)
        tks = VGroup(*[Dot(ax_.n2p(v), radius=0.06, color=INK) for v in vals])
        sa = T("a signed axis: every token has a value", size=24).next_to(ax_, UP, buff=0.5)
        self.say("po_atoms")
        self.play(Create(ax_), FadeIn(lt), FadeIn(rt), FadeIn(sa), run_time=0.8)
        self.play(LaggedStart(*[FadeIn(t, scale=1.5) for t in tks], lag_ratio=0.03), run_time=1.2)
        self.sync()
        L = VGroup(*[Rectangle(width=0.1, height=1.2 * max(-v, 0) + 0.01, stroke_width=0, fill_color=LIN,
                               fill_opacity=0.85).move_to(np.array([-6.2 + 0.13 * k, -2.4 + 0.6 * max(-v, 0), 0]))
                     for k, v in enumerate(vals)])
        R = VGroup(*[Rectangle(width=0.1, height=1.2 * max(v, 0) + 0.01, stroke_width=0, fill_color=TILE_B,
                               fill_opacity=0.85).move_to(np.array([0.9 + 0.13 * k, -2.4 + 0.6 * max(v, 0), 0]))
                     for k, v in enumerate(vals)])
        Ll = T("atom “left”: active on about half the tokens", size=20, color=LIN).next_to(L, DOWN, buff=0.2)
        Rl = T("atom “right”: the other half", size=20, color=TILE_B).next_to(R, DOWN, buff=0.2)
        nn = T("a non-negative sparse code must split it in two:", size=24).move_to(np.array([0, -0.3, 0]))
        ex_ = T("→ dense atoms, and opposite pairs", size=26, color=ACC, weight=BOLD).to_edge(DOWN, buff=0.25)
        self.say("po_atoms2")
        self.play(FadeIn(nn), run_time=0.6)
        self.play(FadeIn(L), FadeIn(R), FadeIn(Ll), FadeIn(Rl), run_time=1.0)
        self.hold(3.0)
        self.play(FadeIn(ex_), run_time=0.6)
        self.end()


# ================================================================== S23
class S23_Conclusion(RScene):
    def construct(self):
        t = T("Putting it together", size=48, weight=BOLD)
        self.say("co_intro")
        self.play(FadeIn(t, shift=0.2 * UP), run_time=0.8)
        self.sync()
        self.play(FadeOut(t), run_time=0.5)

        stands = VGroup(T("What stands", size=30, color=GOOD, weight=BOLD),
                        bullets(["the paper's careful measurements (its first two parts)",
                                 "non-negative sparse codes are too narrow for some structure (position)",
                                 "the question it raises: do features compete inside groups?",
                                 "additive composition: holds for position"], size=22, bullet_color=GOOD))
        stands.arrange(DOWN, buff=0.3, aligned_edge=LEFT).to_edge(UP, buff=0.6).to_edge(LEFT, buff=0.8)
        self.say("co_stands")
        self.play(FadeIn(stands[0]), run_time=0.5)
        self.play(FadeIn(stands[1][0]), run_time=0.5)
        self.hold(2.0)
        self.play(FadeIn(stands[1][1]), run_time=0.5)
        self.sync()
        self.say("co_stands2")
        self.play(FadeIn(stands[1][2]), run_time=0.5)
        self.hold(3.5)
        self.play(FadeIn(stands[1][3]), run_time=0.5)
        self.sync()

        nots = VGroup(T("What does not follow", size=30, color=BAD, weight=BOLD),
                      bullets(["chords and archetypal error: also in data with no archetypes",
                               "blocks: clusters only",
                               "attention argument: any softmax, polytopes rebuilt per image",
                               "exact Minkowski geometry after the final normalisation: impossible",
                               "non-identifiability: the proof has a gap; what holds is about sets"],
                              size=22, bullet_color=BAD))
        nots.arrange(DOWN, buff=0.3, aligned_edge=LEFT).next_to(stands, DOWN, buff=0.5).align_to(stands, LEFT)
        self.say("co_not")
        self.play(FadeIn(nots[0]), run_time=0.5)
        for k in range(3):
            self.play(FadeIn(nots[1][k]), run_time=0.5)
            self.hold(1.8)
        self.sync()
        self.say("co_not2")
        self.play(FadeIn(nots[1][3]), run_time=0.5)
        self.hold(3.0)
        self.play(FadeIn(nots[1][4]), run_time=0.5)
        self.sync()

        # nested + box or simplex
        self.play(FadeOut(VGroup(stands, nots)), run_time=0.6)
        big = Ellipse(width=6.4, height=3.6, color=MINK, fill_opacity=0.08).move_to(np.array([-3.4, -0.2, 0]))
        small = Ellipse(width=3.2, height=1.7, color=LIN, fill_opacity=0.15).move_to(np.array([-4.0, -0.6, 0]))
        bt = T("Minkowski codes", size=24, color=MINK).next_to(big.get_top(), DOWN, buff=0.3)
        st = T("sparse linear codes\n= segment tiles", size=20, color=LIN).move_to(small)
        ax1 = Square(2.2, color=LIN, fill_opacity=0.15).move_to(np.array([2.0, -0.4, 0]))
        tri = Polygon(ax1.get_corner(DL), ax1.get_corner(DR), ax1.get_corner(UL), color=MINK,
                      fill_opacity=0.15).shift(3.0 * RIGHT)
        bl = T("box", size=26, color=LIN).next_to(ax1, DOWN, buff=0.25)
        sl = T("simplex", size=26, color=MINK).next_to(tri, DOWN, buff=0.25)
        q = T("inside a group of features: a box, or a simplex?", size=28, color=ACC, weight=BOLD).to_edge(UP, buff=0.8)
        self.say("co_nested")
        self.play(FadeIn(big), FadeIn(bt), run_time=0.6)
        self.play(FadeIn(small), FadeIn(st), run_time=0.6)
        self.hold(3.0)
        self.play(FadeIn(ax1), FadeIn(bl), FadeIn(tri), FadeIn(sl), FadeIn(q), run_time=1.0)
        self.sync()

        # the decisive experiment
        self.play(FadeOut(VGroup(big, small, bt, st, ax1, tri, bl, sl)), q.animate.to_edge(UP, buff=0.5), run_time=0.6)
        exp = VGroup(T("The decisive experiment: about codes, not sets", size=30, color=ACC, weight=BOLD),
                     bullets(["take a group of features, ideally a factor whose values we know",
                              "look at the joint distribution of its codes",
                              "do they fill a box, or respect a shared budget?",
                              "before the final normalisation",
                              "head by head, with the attention weights as codes"], size=24))
        exp.arrange(DOWN, buff=0.4, aligned_edge=LEFT).move_to(0.2 * DOWN)
        self.say("co_experiment")
        self.play(FadeOut(q), FadeIn(exp[0]), run_time=0.6)
        for k in range(3):
            self.play(FadeIn(exp[1][k]), run_time=0.5)
            self.hold(2.2)
        self.sync()
        self.say("co_experiment2")
        self.play(FadeIn(exp[1][3]), run_time=0.5)
        self.hold(1.5)
        self.play(FadeIn(exp[1][4]), run_time=0.5)
        self.sync()

        self.play(FadeOut(exp), run_time=0.5)
        lim = VGroup(T("The project's own limits", size=28, color=MUTED, weight=BOLD),
                     bullets(["one model; 1,000 images of 10 classes; at most 50,000 tokens",
                              "null models that match only the mean and the covariance",
                              "no access to the paper's own autoencoder"], size=24, bullet_color=MUTED))
        lim.arrange(DOWN, buff=0.35, aligned_edge=LEFT).move_to(0.3 * UP)
        self.say("co_limits")
        self.play(FadeIn(lim[0]), run_time=0.5)
        for k in range(3):
            self.play(FadeIn(lim[1][k]), run_time=0.5)
            self.hold(2.6)
        self.sync()

        self.play(FadeOut(lim), run_time=0.5)
        fin = VGroup(T("Box or simplex?", size=60, weight=BOLD, color=ACC),
                     T("the question the Minkowski hypothesis really asks", size=28, color=MUTED),
                     T("Thank you for watching", size=30)).arrange(DOWN, buff=0.45)
        self.say("co_end")
        self.play(FadeIn(fin[0], scale=0.9), run_time=1.0)
        self.play(FadeIn(fin[1]), run_time=0.7)
        self.hold(2.5)
        self.play(FadeIn(fin[2]), run_time=0.7)
        self.end(linger=2.5)
        self.wait(1.0)
