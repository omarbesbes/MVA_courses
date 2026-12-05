"""Part 3 of "Box or Simplex?": contribution 1, box or simplex (S11-S14)."""

from common import *

# oblique drawing of 3-D space
EX, EY, EZ = np.array([2.7, 0, 0]), np.array([0, 2.4, 0]), np.array([1.35, 0.95, 0])


def chapter(scene, number, title, sub, key):
    card_ = scene.chapter_card(f"Contribution {number}", title, sub, key=key)
    scene.sync(-0.2)
    scene.play(FadeOut(card_), run_time=0.6)


# ================================================================== S11
class S11_Repair(RScene):
    def construct(self):
        chapter(self, 1, "Box or simplex?", "how the two hypotheses relate", "rp_intro")
        head = self.section("C1", "Reading the definition carefully")
        i1 = VGroup(T("(i)", size=28, color=ACC),
                    M(r"\mathcal X = \mathcal P_1 \oplus \mathcal P_2 \oplus \dots \oplus \mathcal P_m", size=40))
        i1.arrange(RIGHT, buff=0.35)
        i1n = T("every token takes a point from every tile", size=24, color=MUTED)
        i2 = VGroup(T("(ii)", size=28, color=ACC), M(r"x = \sum_{i \in S} (\text{point of } \mathcal P_i),"
                                                     r"\qquad |S| \ll m", size=40)).arrange(RIGHT, buff=0.35)
        i2n = T("only a few tiles are active", size=24, color=MUTED)
        g = VGroup(VGroup(i1, i1n).arrange(DOWN, buff=0.15, aligned_edge=LEFT),
                   VGroup(i2, i2n).arrange(DOWN, buff=0.15, aligned_edge=LEFT)).arrange(DOWN, buff=0.5,
                                                                                         aligned_edge=LEFT)
        g.move_to(0.6 * UP)
        self.say("rp_clash")
        self.play(FadeIn(head), FadeIn(i1), run_time=0.8)
        self.play(FadeIn(i1n), run_time=0.5)
        self.hold(1.5)
        self.play(FadeIn(i2), FadeIn(i2n), run_time=0.8)
        self.sync()
        clash = T("(i) contains tokens with every tile active at once; (ii) forbids them", size=26, color=BAD)
        clash.next_to(g, DOWN, buff=0.6)
        self.say("rp_clash2")
        self.play(FadeIn(clash), run_time=0.7)
        self.sync()

        # three segments along the axes of 3-D space
        self.play(FadeOut(VGroup(g, clash)), run_time=0.6)
        O = np.array([-5.6, -2.9, 0])
        cols = [LIN, MINK, TILE_C]
        segs = VGroup(*[Line(O, O + e, color=c, stroke_width=7) for e, c in zip((EX, EY, EZ), cols)])
        rng = np.random.default_rng(0)
        on_segs = VGroup(*[Dot(O + t * e, radius=0.06, color=c) for e, c in zip((EX, EY, EZ), cols)
                           for t in rng.uniform(0, 1, 14)])
        lab = T("one active tile per token:\ntokens lie on three segments", size=26).to_edge(RIGHT, buff=0.8)
        lab.shift(1.2 * UP)
        self.say("rp_example")
        self.play(Create(segs), run_time=1.2)
        self.play(FadeIn(on_segs), FadeIn(lab), run_time=1.0)
        self.sync()
        corners = [O + i * EX + j * EY + k * EZ for i in (0, 1) for j in (0, 1) for k in (0, 1)]
        edges = VGroup()
        for p in corners:
            for e in (EX, EY, EZ):
                if any(np.allclose(p + e, c) for c in corners):
                    edges.add(Line(p, p + e, color=ACC, stroke_width=2.5))
        w = rng.uniform(0, 1, (90, 3))
        fill = VGroup(*[Dot(O + a * EX + b * EY + c * EZ, radius=0.035, color=ACC, fill_opacity=0.7)
                        for a, b, c in w])
        lab2 = T("full sum (i): the whole cube", size=26, color=ACC).next_to(lab, DOWN, buff=0.6).align_to(lab, LEFT)
        self.say("rp_cube")
        self.play(Create(edges), run_time=1.2)
        self.play(FadeIn(fill), FadeIn(lab2), run_time=1.0)
        self.sync()

        # convexity: a chord stays in the cube, leaves the three segments
        pa, pb = O + 0.8 * EX, O + 0.85 * EY
        chord = Line(pa, pb, color=WHITE, stroke_width=5)
        ends = VGroup(Dot(pa, color=WHITE, radius=0.08), Dot(pb, color=WHITE, radius=0.08))
        lab3 = para(["a sum of convex shapes is convex:", "the chord stays inside the cube,",
                     "but leaves the three segments"], size=24).next_to(lab2, DOWN, buff=0.6).align_to(lab, LEFT)
        lab3[2].set_color(BAD)
        self.say("rp_convex")
        self.play(FadeIn(ends), Create(chord), run_time=1.0)
        self.play(FadeIn(lab3[0]), run_time=0.5)
        self.hold(1.5)
        self.play(FadeIn(lab3[1]), run_time=0.5)
        self.hold(1.0)
        self.play(FadeIn(lab3[2]), Indicate(chord, color=BAD), run_time=0.8)
        self.sync()

        # the repair
        self.play(FadeOut(VGroup(segs, on_segs, lab, edges, fill, lab2, chord, ends, lab3)), run_time=0.6)
        quote = T("“… with a union over attention patterns …”", size=32, color=MINK).move_to(1.8 * UP)
        qsrc = T("the paper, right after its definition", size=22, color=MUTED).next_to(quote, DOWN, buff=0.15)
        self.say("rp_repair")
        self.play(FadeIn(quote), FadeIn(qsrc), run_time=0.9)
        self.sync()

        # a group S is a set of tile numbers
        self.play(FadeOut(VGroup(quote, qsrc)), run_time=0.5)
        kinds = {1: "quad", 2: "tri", 3: "seg", 4: "tri", 5: "quad", 6: "seg", 7: "seg", 8: "tri"}
        shapes = {"tri": [(-0.42, -0.32), (0.42, -0.32), (0.0, 0.4)],
                  "quad": [(-0.4, -0.3), (0.35, -0.38), (0.42, 0.3), (-0.3, 0.38)],
                  "seg": [(-0.4, -0.3), (0.4, 0.3)]}
        tiles, nums = VGroup(), VGroup()
        for k in range(1, 9):
            c = np.array([-5.25 + 1.5 * (k - 1), 1.35])
            pts = np.array(shapes[kinds[k]]) + c
            if kinds[k] == "seg":
                t_ = Line(p3(pts[0]), p3(pts[1]), color=INK, stroke_width=6)
            else:
                t_ = poly(pts, color=INK, fill=0.2)
            tiles.add(t_)
            nums.add(T(str(k), size=26, color=MUTED).move_to(p3(c + np.array([0, -0.75]))))
        mt = T("m tiles (here m = 8), numbered 1 to m", size=24, color=MUTED).move_to(2.45 * UP)
        sdef = VGroup(M(r"S = \{2,\ 7\}", size=44, color=ACC),
                      T("tiles 2 and 7 are active, all the others are off", size=24)).arrange(RIGHT, buff=0.5)
        sdef.move_to(0.45 * DOWN)
        self.say("rp_groups")
        self.play(LaggedStart(*[FadeIn(t_) for t_ in tiles], lag_ratio=0.1), FadeIn(nums), FadeIn(mt), run_time=1.4)
        self.hold(2.6)
        on = {2: TILE_B, 7: MINK}
        self.play(*[tiles[k - 1].animate.set_color(on[k]) if k in on else tiles[k - 1].animate.set_opacity(0.25)
                    for k in range(1, 9)],
                  *[nums[k - 1].animate.set_color(on[k]) for k in on], FadeIn(sdef), run_time=1.0)
        self.sync()
        allowed = VGroup(VGroup(M(r"\mathcal S", size=44, color=ACC), T("= the list of allowed groups", size=26))
                         .arrange(RIGHT, buff=0.25),
                         T("for example: all the groups of at most 3 tiles", size=24, color=MUTED),
                         M(r"\{4\},\ \ \{2,7\},\ \ \{1,5,8\},\ \ \{3,6\},\ \dots", size=34))
        allowed.arrange(DOWN, buff=0.22).move_to(2.2 * DOWN)
        self.say("rp_allowed")
        self.play(FadeIn(allowed[0]), run_time=0.7)
        self.hold(2.2)
        self.play(FadeIn(allowed[1]), run_time=0.5)
        self.play(FadeIn(allowed[2]), run_time=0.6)
        self.sync()

        # one allowed group -> one piece: the sum of its tiles
        self.play(FadeOut(VGroup(tiles, nums, mt, allowed)), sdef.animate.move_to(2.3 * UP), run_time=0.7)
        tri_pts = np.array([[-0.7, -0.55], [0.7, -0.55], [0.0, 0.6]])
        seg_v = np.array([0.9, 0.55])
        c_tri, c_seg, c_pen = np.array([-5.4, 0.0]), np.array([-3.4, -0.25]), np.array([-0.6, -0.1])
        ptri = poly(tri_pts + c_tri, color=TILE_B, fill=0.3)
        pseg = Line(p3(c_seg - seg_v / 2), p3(c_seg + seg_v / 2), color=MINK, stroke_width=7)
        pen = poly(minkowski2d(tri_pts, np.array([-seg_v / 2, seg_v / 2])) + c_pen, color=ACC, fill=0.25)
        oplus = M(r"\oplus", size=48).move_to(p3((c_tri + c_seg) / 2 + np.array([0.15, 0])))
        eq = M(r"=", size=48).move_to(p3((c_seg + c_pen) / 2 + np.array([0.1, 0])))
        ltri = T("tile 2", size=22, color=TILE_B).next_to(ptri, DOWN, buff=0.3)
        lseg = T("tile 7", size=22, color=MINK).next_to(pseg, DOWN, buff=0.45)
        lpen = T("the piece of the group {2, 7}", size=22, color=ACC).next_to(pen, DOWN, buff=0.3)
        pf = M(r"\bigoplus_{i \in S} \mathcal P_i \;=\; \mathcal P_2 \oplus \mathcal P_7", size=42)
        pf.move_to(np.array([4.2, -0.1, 0]))
        self.say("rp_piece")
        self.play(FadeIn(ptri), FadeIn(ltri), FadeIn(pseg), FadeIn(lseg), FadeIn(oplus), run_time=1.0)
        self.play(FadeIn(pf), run_time=0.7)
        self.hold(2.5)
        self.play(FadeIn(eq), FadeIn(pen), FadeIn(lpen), run_time=1.0)
        self.sync()

        # the union of all the pieces, written symbol by symbol
        self.play(FadeOut(VGroup(ptri, pseg, pen, oplus, eq, ltri, lseg, lpen, pf, sdef)), run_time=0.6)
        rep = MathTex(r"\mathcal X", r"\;=\;", r"\bigcup_{S \in \mathcal S}", r"\;\;\bigoplus_{i \in S} \mathcal P_i",
                      font_size=64).move_to(0.6 * UP)
        b_piece = Brace(rep[3], DOWN, color=MINK)
        t_piece = T("the piece of one allowed group S", size=24, color=MINK).next_to(b_piece, DOWN, buff=0.15)
        b_union = Brace(rep[2], UP, color=ACC)
        t_union = T("all the allowed pieces, put together", size=24, color=ACC).next_to(b_union, UP, buff=0.15)
        t_x = T("the set of tokens", size=24, color=MUTED).next_to(rep[0], DOWN, buff=0.5)
        self.say("rp_union")
        self.play(FadeIn(rep[3]), run_time=0.8)
        self.play(GrowFromCenter(b_piece), FadeIn(t_piece), run_time=0.7)
        self.hold(1.6)
        self.play(FadeIn(rep[2]), GrowFromCenter(b_union), FadeIn(t_union), run_time=0.9)
        self.hold(1.4)
        self.play(FadeIn(rep[0]), FadeIn(rep[1]), FadeIn(t_x), run_time=0.7)
        self.sync()

        # the three segments again: which groups are allowed decides the set
        self.play(FadeOut(VGroup(b_piece, t_piece, b_union, t_union, t_x)),
                  rep.animate.scale(0.55).to_corner(UR, buff=0.45), run_time=0.8)
        segs = VGroup(*[Line(O, O + e, color=c, stroke_width=7) for e, c in zip((EX, EY, EZ), cols)])
        snum = VGroup(*[T(str(i + 1), size=26, color=c).move_to(O + 1.12 * e + off)
                        for i, (e, c, off) in enumerate(zip((EX, EY, EZ), cols,
                                                             (0.25 * DOWN, 0.25 * LEFT, 0.2 * UP)))])
        faces = VGroup(*[Polygon(O, O + u, O + u + v, O + v, color=ACC, fill_color=ACC, fill_opacity=0.16,
                                 stroke_width=2) for u, v in ((EX, EY), (EX, EZ), (EY, EZ))])
        cube = VGroup()
        for p in corners:
            for e in (EX, EY, EZ):
                if any(np.allclose(p + e, c) for c in corners):
                    cube.add(Line(p, p + e, color=ACC, stroke_width=2.5))
        cube_fill = VGroup(*[Dot(O + a * EX + b * EY + c * EZ, radius=0.035, color=ACC, fill_opacity=0.7)
                             for a, b, c in w])
        l1 = VGroup(M(r"\mathcal S = \{\{1\},\{2\},\{3\}\}", size=34),
                    T("pieces: the 3 segments", size=24, color=MUTED)).arrange(DOWN, buff=0.15, aligned_edge=LEFT)
        l2 = VGroup(M(r"\mathcal S = \{\{1,2\},\{1,3\},\{2,3\}\}", size=34),
                    T("pieces: 3 squares, faces of the cube", size=24, color=MUTED)).arrange(DOWN, buff=0.15,
                                                                                         aligned_edge=LEFT)
        l3 = VGroup(M(r"\{1,2,3\} \in \mathcal S", size=34, color=ACC),
                    T("its piece: the whole cube = item (i)", size=24, color=ACC)).arrange(DOWN, buff=0.15,
                                                                                          aligned_edge=LEFT)
        ls = VGroup(l1, l2, l3).arrange(DOWN, buff=0.5, aligned_edge=LEFT).move_to(np.array([3.1, -0.6, 0]))
        self.say("rp_three")
        self.play(Create(segs), FadeIn(snum), run_time=1.0)
        self.play(FadeIn(l1), run_time=0.6)
        self.sync()
        self.say("rp_pairs")
        self.play(LaggedStart(*[FadeIn(f) for f in faces], lag_ratio=0.4), FadeIn(l2), run_time=1.6)
        self.sync()
        self.say("rp_all")
        self.play(Create(cube), run_time=1.0)
        self.play(FadeIn(cube_fill), FadeIn(l3), run_time=0.8)
        self.sync()

        # the union runs over groups, not data; a token's code
        nd = para(["the union runs over groups of tiles,", "not over data points"], size=26)
        nd[0].set_color(ACC)
        nd.move_to(np.array([3.1, 0.9, 0]))
        self.say("rp_notdata")
        self.play(FadeOut(VGroup(l1, l2, l3, cube, cube_fill)), run_time=0.6)
        self.play(FadeIn(nd), run_time=0.7)
        self.sync()
        a1, a2 = 0.62, 0.7
        tokp = O + a1 * EX + a2 * EY
        q1, q2 = O + a1 * EX, O + a2 * EY
        dsh = VGroup(DashedLine(q1, tokp, color=INK, stroke_width=2), DashedLine(q2, tokp, color=INK, stroke_width=2))
        tdots = VGroup(Dot(q1, radius=0.08, color=cols[0]), Dot(q2, radius=0.08, color=cols[1]),
                       Dot(tokp, radius=0.1, color=WHITE))
        tl = T("token", size=22).next_to(tokp, UR, buff=0.1)
        tf = VGroup(M(r"x = (\text{point of tile } 1) + (\text{point of tile } 2)", size=32),
                    T("its code: the group {1, 2}, and these two points", size=24, color=MUTED))
        tf.arrange(DOWN, buff=0.2, aligned_edge=LEFT).move_to(np.array([3.0, -1.0, 0]))
        self.say("rp_token")
        self.play(faces[0].animate.set_fill(opacity=0.4), faces[1].animate.set_fill(opacity=0.06),
                  faces[2].animate.set_fill(opacity=0.06), FadeIn(tdots[2]), FadeIn(tl), run_time=0.9)
        self.hold(2.5)
        self.play(Create(dsh), FadeIn(tdots[:2]), run_time=1.0)
        self.play(FadeIn(tf[0]), run_time=0.7)
        self.hold(1.5)
        self.play(FadeIn(tf[1]), run_time=0.6)
        self.sync()

        # the same pattern in the linear hypothesis (sparse form): a union of cones
        self.play(FadeOut(VGroup(segs, snum, faces, dsh, tdots, tl, tf, nd)), run_time=0.6)
        Oc = np.array([-4.6, -3.1, 0])
        dirs = [np.array([np.cos(a), np.sin(a), 0]) for a in (0.15, 0.75, 1.3, 2.1)]
        wedges = VGroup()
        for (u, v), col in zip([(dirs[0], dirs[1]), (dirs[2], dirs[3])], [LIN, TILE_B]):
            wedges.add(Polygon(Oc, Oc + 3.0 * u, Oc + 3.0 * v, color=col, fill_opacity=0.25, stroke_width=2))
        rays = VGroup(*[arrow_vec(Oc, Oc + 2.2 * d, color=INK, sw=4) for d in dirs])
        cone_h = para(["the linear hypothesis, sparse form", "(as in a sparse autoencoder):"], size=24, color=LIN)
        cone_t = para(["one group of active atoms gives a wedge (a cone);", "the tokens fill the union of the cones"],
                      size=22)
        cone_f = M(r"\bigcup_{|S| \le k} \mathrm{cone}\{d_j : j \in S\}", size=40, color=LIN)
        cone_g = VGroup(cone_h, cone_f, cone_t).arrange(DOWN, buff=0.3, aligned_edge=LEFT).move_to(np.array([0, 0.5, 0]))
        cone_g.shift((-0.6 - cone_g.get_left()[0]) * RIGHT)            # text column right of the wedges
        self.say("rp_cones")
        self.play(FadeIn(cone_h), run_time=0.6)
        self.play(LaggedStart(*[GrowArrow(r) for r in rays], lag_ratio=0.2), run_time=1.0)
        self.play(FadeIn(wedges), run_time=1.0)
        self.play(FadeIn(cone_f), FadeIn(cone_t), run_time=0.8)
        self.sync()
        cmp_ = VGroup(T("linear: a piece is a cone, unbounded", size=22, color=LIN),
                      T("Minkowski: a piece is a sum of tiles, bounded", size=22, color=MINK))
        cmp_.arrange(DOWN, buff=0.2, aligned_edge=LEFT).next_to(cone_g, DOWN, buff=0.5).align_to(cone_g, LEFT)
        self.say("rp_cones2")
        self.play(FadeIn(cmp_[0]), run_time=0.6)
        self.hold(1.5)
        self.play(FadeIn(cmp_[1]), Indicate(rep, color=MINK), run_time=0.8)
        self.sync()
        tg = tag("a repair, not an objection", color=GOOD).to_edge(DOWN, buff=0.4).set_x(2.8)
        self.say("rp_point")
        self.play(FadeIn(tg), run_time=0.6)
        self.end()


# ================================================================== S12
class S12_Nested(RScene):
    def construct(self):
        head = self.section("C1", "A bounded linear feature is a tile")
        q = M(r"\text{linear hypothesis} \;\subset\; \text{Minkowski hypothesis}\ ?", size=44).move_to(0.5 * UP)
        self.say("ns_q")
        self.play(FadeIn(head), run_time=0.6)
        self.play(Write(q), run_time=1.2)
        self.sync()
        self.play(FadeOut(q), run_time=0.5)

        O = np.array([-5.0, -1.8, 0])
        d = np.array([1.0, 0.55, 0]) / np.linalg.norm([1.0, 0.55])
        Mv = 4.6
        darrow = arrow_vec(O, O + 1.3 * d, color=LIN)
        dl = M("d", color=LIN).next_to(darrow.get_end(), UP, buff=0.12)
        od = Dot(O, color=MUTED, radius=0.07)
        ol = M("0", size=34, color=MUTED).next_to(od, DOWN, buff=0.12)
        bound = M(r"0 \le z \le M", size=44)
        bnote = T("on any finite set of tokens,\nthe strength has a largest value M", size=22, color=MUTED)
        VGroup(bound, bnote).arrange(DOWN, buff=0.25).move_to(np.array([3.6, 2.2, 0]))
        self.say("ns_bound")
        self.play(FadeIn(od), FadeIn(ol), GrowArrow(darrow), FadeIn(dl), run_time=0.9)
        self.play(Write(bound), run_time=0.8)
        self.hold(2.0)
        self.play(FadeIn(bnote), run_time=0.6)
        self.sync()

        z = ValueTracker(0.0)
        pt = always_redraw(lambda: Dot(O + z.get_value() * d, color=ACC, radius=0.1))
        tr = always_redraw(lambda: Line(O, O + max(z.get_value(), 1e-3) * d, color=ACC, stroke_width=6))
        zl = always_redraw(lambda: M(r"z = %.1f" % z.get_value(), size=34, color=ACC).next_to(
            O + z.get_value() * d, DR, buff=0.15))
        end = Dot(O + Mv * d, color=LIN, radius=0.08)
        endl = M(r"M d", size=36, color=LIN).next_to(end, RIGHT, buff=0.15)
        self.say("ns_seg")
        self.add(tr, pt, zl)
        self.play(z.animate.set_value(Mv), run_time=2.6, rate_func=smooth)
        self.play(FadeIn(end), FadeIn(endl), run_time=0.5)
        self.sync()

        f = VGroup(M(r"z\,d \;=\; (1-\lambda)\cdot 0 \;+\; \lambda \cdot (M d)", size=38),
                   M(r"\lambda = z / M", size=38)).arrange(DOWN, buff=0.25)
        f.move_to(np.array([3.6, 0.0, 0]))
        self.say("ns_mix")
        self.play(Write(f), run_time=1.5)
        self.play(z.animate.set_value(0.35 * Mv), run_time=1.5)
        self.sync()

        stars = VGroup(Star(5, outer_radius=0.2, color=ACC, fill_opacity=1).move_to(O),
                       Star(5, outer_radius=0.2, color=ACC, fill_opacity=1).move_to(O + Mv * d))
        tile_t = M(r"\text{tile } \{\,0,\; M d\,\}, \quad (1-\lambda,\ \lambda) \in \text{simplex}", size=36,
                   color=MINK).next_to(f, DOWN, buff=0.6)
        self.say("ns_tile")
        self.play(FadeIn(stars, scale=1.5), run_time=0.7)
        self.play(FadeIn(tile_t), run_time=0.8)
        self.sync()

        # two features: a sum of segment tiles
        self.remove(tr, pt, zl)
        self.play(FadeOut(VGroup(darrow, dl, end, endl, stars, bound, bnote, f, tile_t, od, ol)), run_time=0.6)
        O2 = np.array([-6.0, -2.8, 0])
        d1, d2 = np.array([3.2, 0.5, 0]), np.array([0.8, 2.6, 0])
        s1 = Line(O2, O2 + d1, color=LIN, stroke_width=7)
        s2 = Line(O2, O2 + d2, color=TILE_B, stroke_width=7)
        par = Polygon(O2, O2 + d1, O2 + d1 + d2, O2 + d2, color=ACC, fill_opacity=0.18, stroke_width=3)
        xpt = Dot(O2 + 0.6 * d1 + 0.4 * d2, color=WHITE, radius=0.1)
        sumf = M(r"x = \sum_{j \in S} z_j d_j = \sum_{j \in S} \big[(1-\lambda_j)\cdot 0 + \lambda_j\,(M d_j)\big]",
                 size=34)
        sumf.scale_to_fit_width(min(sumf.width, 8.2)).to_edge(RIGHT, buff=0.4).shift(1.6 * UP)
        sumn = T("a sum over a few active tiles, each a segment", size=24, color=MINK).next_to(sumf, DOWN, buff=0.3)
        self.say("ns_sum")
        e1 = M(r"M d_1", size=30, color=LIN).next_to(O2 + d1, DOWN, buff=0.12)
        e2 = M(r"M d_2", size=30, color=TILE_B).next_to(O2 + d2, LEFT, buff=0.12)
        self.play(Create(s1), Create(s2), FadeIn(e1), FadeIn(e2), run_time=0.9)
        self.play(FadeIn(par), FadeIn(xpt), run_time=0.8)
        self.play(Write(sumf), run_time=1.4)
        self.play(FadeIn(sumn), run_time=0.5)
        self.sync()

        signed = M(r"-M \le z \le M:\quad \text{tile } \{-M d,\; M d\}", size=36).next_to(sumn, DOWN, buff=0.5)
        self.say("ns_signed")
        self.play(FadeIn(signed), run_time=0.8)
        self.sync()

        # nested sets
        self.play(FadeOut(VGroup(s1, s2, e1, e2, par, xpt, sumf, sumn, signed)), run_time=0.6)
        big = Ellipse(width=8.5, height=4.6, color=MINK, fill_opacity=0.08).move_to(0.3 * DOWN)
        small = Ellipse(width=4.2, height=2.2, color=LIN, fill_opacity=0.15).move_to(0.9 * DOWN + 1.2 * LEFT)
        bt = T("Minkowski codes", size=28, color=MINK).next_to(big.get_top(), DOWN, buff=0.35)
        st = T("sparse linear codes\n= segment tiles", size=24, color=LIN).move_to(small)
        zt = T("tokens of a sparse autoencoder: a union of zonotopes", size=24, color=ACC).to_edge(DOWN, buff=0.6)
        self.say("ns_nest")
        self.play(FadeIn(big), FadeIn(bt), run_time=0.7)
        self.play(FadeIn(small), FadeIn(st), run_time=0.8)
        self.hold(2.0)
        self.play(FadeIn(zt), run_time=0.6)
        self.sync()

        conv = M(r"(1-\lambda)\,a + \lambda\, b \;=\; a + \lambda\,(b - a)", size=38)
        conv_t = T("two archetypes = a bounded feature\nalong b − a, shifted by a", size=22, color=MUTED)
        VGroup(conv, conv_t).arrange(DOWN, buff=0.25).move_to(np.array([3.6, 0.0, 0]))
        diff = T("the two can differ only at tiles with 3 archetypes or more", size=28, color=ACC, weight=BOLD)
        diff.to_edge(DOWN, buff=0.6)
        self.say("ns_converse")
        self.play(VGroup(big, small, bt, st).animate.scale(0.75).move_to(np.array([-3.6, -0.2, 0])), FadeOut(zt),
                  run_time=0.7)
        self.play(Write(conv), FadeIn(conv_t), run_time=1.2)
        self.hold(2.0)
        self.play(FadeIn(diff), run_time=0.6)
        self.end()


# ================================================================== S13
class S13_Budget(RScene):
    def construct(self):
        head = self.section("C1", "Three archetypes: a box or a simplex")
        A, B, C = np.array([-6.0, -2.3, 0]), np.array([-1.6, -2.0, 0]), np.array([-4.4, 1.2, 0])
        lb, lc = ValueTracker(0.5), ValueTracker(0.25)

        def P():
            return A + lb.get_value() * (B - A) + lc.get_value() * (C - A)

        tri = Polygon(A, B, C, color=MINK, fill_opacity=0.15, stroke_width=3)
        vd = VGroup(*[Dot(p, color=col, radius=0.09) for p, col in ((A, INK), (B, LIN), (C, TILE_B))])
        vl = VGroup(M("a").next_to(A, DL, buff=0.1), M("b", color=LIN).next_to(B, DR, buff=0.1),
                    M("c", color=TILE_B).next_to(C, UP, buff=0.1))
        ab = always_redraw(lambda: arrow_vec(A, A + lb.get_value() * (B - A) + 1e-3 * RIGHT, color=LIN, sw=4))
        ac = always_redraw(lambda: arrow_vec(A + lb.get_value() * (B - A),
                                             P() + 1e-3 * UP, color=TILE_B, sw=4))
        pd = always_redraw(lambda: Dot(P(), color=ACC, radius=0.1))
        f = M(r"a + \lambda_b\,(b-a) + \lambda_c\,(c-a)", size=36).move_to(np.array([-3.8, 2.3, 0]))
        self.say("bd_tile3")
        self.play(FadeIn(head), Create(tri), FadeIn(vd), FadeIn(vl), run_time=1.0)
        self.add(ab, ac, pd)
        self.play(Write(f), run_time=1.2)
        self.sync()

        # code plane (lambda_b, lambda_c)
        ax = Axes(x_range=[0, 1.6, 0.5], y_range=[0, 1.6, 0.5], x_length=4.4, y_length=4.4,
                  axis_config={"color": MUTED, "include_ticks": True, "include_numbers": True,
                               "font_size": 24}, tips=False).scale(0.9).move_to(np.array([3.0, -0.9, 0]))
        axl = VGroup(M(r"\lambda_b", size=34, color=LIN).next_to(ax.x_axis, RIGHT, buff=0.15),
                     M(r"\lambda_c", size=34, color=TILE_B).next_to(ax.y_axis.get_top(), LEFT, buff=0.2))
        simplex = Polygon(ax.c2p(0, 0), ax.c2p(1, 0), ax.c2p(0, 1), color=MINK, fill_opacity=0.3, stroke_width=3)
        box = Polygon(ax.c2p(0, 0), ax.c2p(1, 0), ax.c2p(1, 1), ax.c2p(0, 1), color=LIN, fill_opacity=0.12,
                      stroke_width=3)
        st = M(r"\lambda_b, \lambda_c \ge 0,\ \ \lambda_b + \lambda_c \le 1", size=30, color=MINK)
        st.next_to(ax, UP, buff=0.35)
        cpt = always_redraw(lambda: Dot(ax.c2p(lb.get_value(), lc.get_value()), color=ACC, radius=0.09))
        wa = M(r"\text{weight on } a = 1 - \lambda_b - \lambda_c \ge 0", size=30, color=MUTED)
        wa.next_to(st, UP, buff=0.15)
        self.say("bd_simplex")
        self.play(Create(ax), FadeIn(axl), run_time=1.0)
        self.add(cpt)
        self.play(FadeIn(wa), run_time=0.6)
        self.hold(2.0)
        self.play(FadeIn(st), FadeIn(simplex), run_time=0.9)
        tl = T("simplex: a triangle", size=24, color=MINK).move_to(ax.c2p(0.12, 1.5), aligned_edge=LEFT)
        self.play(FadeIn(tl), run_time=0.5)
        self.sync()

        par = Polygon(A, B, B + C - A, C, color=LIN, fill_opacity=0.08, stroke_width=3)
        bl_ = T("box: a square", size=24, color=LIN).next_to(tl, DOWN, buff=0.15).align_to(tl, LEFT)
        self.say("bd_box")
        self.play(FadeIn(box), FadeIn(par), FadeIn(bl_), run_time=1.0)
        self.play(lb.animate.set_value(0.9), lc.animate.set_value(0.85), run_time=1.6)
        self.play(lb.animate.set_value(0.5), lc.animate.set_value(0.25), run_time=1.2)
        self.sync()

        # two test points
        ok_p = Dot(ax.c2p(0.5, 0.25), color=GOOD, radius=0.1)
        ok_l = T("(1/2, 1/4): both", size=22, color=GOOD).move_to(ax.c2p(1.05, 0.25), aligned_edge=LEFT)
        bad_p = Dot(ax.c2p(0.75, 0.75), color=BAD, radius=0.1)
        bad_l = T("(3/4, 3/4): box only,\nbudget 1.5 > 1", size=22, color=BAD).move_to(ax.c2p(1.05, 0.8),
                                                                                   aligned_edge=LEFT)
        self.say("bd_point")
        self.play(FadeIn(ok_p, scale=1.5), FadeIn(ok_l), run_time=0.7)
        self.hold(1.5)
        self.play(lb.animate.set_value(0.75), lc.animate.set_value(0.75), run_time=1.0)
        self.play(FadeIn(bad_p, scale=1.5), FadeIn(bad_l), run_time=0.7)
        self.sync()

        # the whole difference
        self.remove(ab, ac, pd, cpt)
        self.play(FadeOut(VGroup(tri, vd, vl, f, par, ax, axl, simplex, box, st, wa, tl, bl_, ok_p, ok_l, bad_p,
                                 bad_l)), run_time=0.7)
        l1 = T("inside a tile: features share a unit budget", size=32, color=MINK)
        l2 = T("across tiles: they don't", size=32, color=LIN)
        l3 = M(r"\text{Minkowski} \;=\; \text{linear} \;+\; \text{mutual exclusion inside groups}", size=40, color=ACC)
        grp = VGroup(l1, l2, l3).arrange(DOWN, buff=0.45).move_to(0.6 * UP)
        self.say("bd_budget")
        self.play(FadeIn(l1), run_time=0.6)
        self.play(FadeIn(l2), run_time=0.6)
        self.hold(1.5)
        self.play(Write(l3), run_time=1.2)
        self.sync()

        b1 = M(r"\text{bounded linear code} \;=\; \text{Minkowski code with two-point tiles}", size=34)
        b2 = M(r"\text{Minkowski code} \;=\; \text{linear code on the archetypes, with } "
               r"\textstyle\sum_{j \in \text{tile}} z_j = 1", size=34)
        both = VGroup(b1, b2).arrange(DOWN, buff=0.3).next_to(grp, DOWN, buff=0.6)
        self.say("bd_both")
        self.play(FadeIn(b1), run_time=0.7)
        self.hold(2.0)
        self.play(FadeIn(b2), run_time=0.7)
        self.sync()

        self.play(FadeOut(VGroup(grp, both)), run_time=0.6)
        tri2 = np.array([[0, 0], [2.4, 0], [1.2, 2.0]])
        T2 = poly(tri2 - np.array([1.2, 0.8]), color=MINK, fill=0.15).move_to(2.5 * LEFT + 0.3 * DOWN)
        names = ["rabbit", "dog", "cat"]
        V2 = [T2.get_vertices()[i] for i in range(3)]
        labs = VGroup(*[T(n, size=24, color=MINK).next_to(v, d, buff=0.12) for n, v, d in zip(names, V2, (DL, DR, UP))])
        mix = Dot(0.6 * V2[0] + 0.3 * V2[1] + 0.1 * V2[2], color=ACC, radius=0.1)
        ct = para(["a categorical variable:", "which animal is this?", "not fully rabbit and fully dog",
                   "a tile = a category, relaxed to its simplex"], size=26).next_to(T2, RIGHT, buff=1.2)
        ct[3].set_color(ACC)
        self.say("bd_cat")
        self.play(FadeIn(T2), FadeIn(labs), FadeIn(mix), FadeIn(ct[:2]), run_time=1.0)
        self.hold(2.0)
        self.play(FadeIn(ct[2]), run_time=0.5)
        self.hold(1.0)
        self.play(FadeIn(ct[3]), run_time=0.5)
        self.sync()
        test = T("Test: do the codes inside a group fill a box, or a simplex?", size=32, color=ACC, weight=BOLD)
        test.to_edge(DOWN, buff=0.8)
        self.say("bd_test")
        self.play(FadeIn(test, shift=0.1 * UP), run_time=0.7)
        self.end()


# ================================================================== S14
class S14_Hexagon(RScene):
    def construct(self):
        head = self.section("C1", "One set, two hypotheses: the hexagon")
        d = load_npz("t4_hexagon.npz")
        G, Tv = d["G"], d["T"]
        sc = 1.6
        cL, cR = np.array([-3.4, -0.5]), np.array([3.4, -0.5])
        q = T("Can the shape of the set tell them apart?", size=32).move_to(0.5 * UP)
        self.say("hx_q")
        self.play(FadeIn(head), FadeIn(q), run_time=0.8)
        self.sync()
        self.play(FadeOut(q), run_time=0.4)

        # three segments -> hexagon
        segs = VGroup(*[Line(p3(cL - sc * g / 2), p3(cL + sc * g / 2), color=c, stroke_width=6)
                        for g, c in zip(G, (LIN, MINK, TILE_C))])
        tL = T("three segments  (linear code)", size=24, color=LIN).move_to(p3(cL + np.array([0, 2.3])))
        hexL = poly(cL + sc * minkowski2d(minkowski2d(np.array([-G[0] / 2, G[0] / 2]),
                                                       np.array([-G[1] / 2, G[1] / 2])),
                                          np.array([-G[2] / 2, G[2] / 2])), color=ACC, fill=0.15)
        par = poly(cL + sc * minkowski2d(np.array([-G[0] / 2, G[0] / 2]), np.array([-G[1] / 2, G[1] / 2])),
                   color=ACC, fill=0.1)
        self.say("hx_segs")
        self.play(FadeIn(tL), Create(segs), run_time=1.2)
        self.hold(1.0)
        self.play(FadeIn(par), run_time=1.0)
        self.play(ReplacementTransform(par, hexL), run_time=1.2)
        self.sync()

        # triangle + mirror -> same hexagon
        tri = poly(cR + sc * Tv, color=TILE_B, fill=0.25)
        mtri = poly(cR - sc * Tv, color=TILE_C, fill=0.25)
        tR = T("triangle + mirror image  (block-convex)", size=24, color=TILE_B).move_to(p3(cR + np.array([0, 2.3])))
        hexR = poly(cR + sc * minkowski2d(Tv, -Tv), color=ACC, fill=0.15)
        self.say("hx_tris")
        self.play(FadeIn(tR), FadeIn(tri), run_time=0.9)
        self.play(FadeIn(mtri), run_time=0.9)
        self.hold(1.2)
        self.play(FadeIn(hexR), tri.animate.set_fill(opacity=0.08), mtri.animate.set_fill(opacity=0.08), run_time=1.2)
        self.sync()

        # why the same hexagon? edges as arrows
        self.play(FadeOut(VGroup(segs, hexL, tL, tri, mtri, hexR, tR)), run_time=0.6)
        s_ = 1.4                                    # drawing scale: the side of the triangle
        A = Tv * s_                                 # corners a, b, c, counterclockwise
        Mv = -A[[1, 2, 0]]                          # the mirror's corners -b, -c, -a, counterclockwise
        cT, cM, cP, cH = (np.array(v, float) for v in ([-5.3, -0.1], [-2.6, -0.1], [0.9, -0.1], [4.6, -0.1]))

        def ccw_edges(V):
            return [V[(i + 1) % len(V)] - V[i] for i in range(len(V))]

        def deg(v):
            return int(round(np.degrees(np.arctan2(v[1], v[0])))) % 360

        def edge_arrows(V, c, col):
            arr, labs = VGroup(), VGroup()
            for i, e in enumerate(ccw_edges(V)):
                a0 = c + V[i]
                arr.add(arrow_vec(p3(a0), p3(a0 + e), color=col, sw=5, tip=0.2))
                n = np.array([e[1], -e[0]]) / np.linalg.norm(e)
                labs.add(T(f"{deg(e)}°", size=22, color=col).move_to(p3(a0 + e / 2 + 0.38 * n)))
            return arr, labs

        triT = poly(cT + A, color=TILE_B, fill=0.12)
        triM = poly(cM + Mv, color=TILE_C, fill=0.12)
        arT, lbT = edge_arrows(A, cT, TILE_B)
        arM, lbM = edge_arrows(Mv, cM, TILE_C)
        walker = Dot(p3(cT + A[0]), radius=0.08, color=WHITE)
        path = Polygon(*[p3(cT + v) for v in A])
        cap1 = T("walk around the polygon: each edge becomes an arrow", size=24).to_edge(DOWN, buff=0.6)
        self.say("hx_arrows")
        self.play(FadeIn(triT), FadeIn(walker), run_time=0.6)
        self.play(MoveAlongPath(walker, path), LaggedStart(*[GrowArrow(a) for a in arT], lag_ratio=1.0),
                  run_time=3.0, rate_func=linear)
        self.play(FadeOut(walker), FadeIn(cap1), run_time=0.5)
        self.sync()
        self.say("hx_angles")
        self.play(FadeIn(lbT), run_time=0.8)
        self.hold(2.2)
        self.play(FadeIn(triM), run_time=0.5)
        self.play(LaggedStart(*[GrowArrow(a) for a in arM], lag_ratio=0.5), FadeIn(lbM), run_time=1.4)
        self.sync()

        # the rule: pile, sort by angle, chain
        evs = ccw_edges(A) + ccw_edges(Mv)
        pile = VGroup(*[a.copy() for a in list(arT) + list(arM)])
        cap2 = T("the rule: pile the arrows, sort them by angle, chain them head to tail", size=24)
        cap2.to_edge(DOWN, buff=0.6)
        order = sorted(range(6), key=lambda i: deg(evs[i]))
        ranks = VGroup(*[T(str(r + 1), size=22, color=ACC).move_to(
            p3(cP + (s_ + 0.32) * evs[i] / np.linalg.norm(evs[i]))) for r, i in enumerate(order)])
        self.say("hx_rule")
        self.play(FadeOut(cap1), *[pile[i].animate.shift(p3(cP) - pile[i].get_start()) for i in range(6)],
                  run_time=1.4)
        self.play(LaggedStart(*[FadeIn(r) for r in ranks], lag_ratio=0.3), run_time=1.4)
        cur = cH + s_ * np.array([np.cos(np.deg2rad(240)), np.sin(np.deg2rad(240))])
        moves, hexpts = [], []
        for i in order:
            hexpts.append(cur.copy())
            moves.append(pile[i].animate.shift(p3(cur) - pile[i].get_start()))
            cur = cur + evs[i]
        hexo = poly(np.array(hexpts), color=ACC, fill=0.12, sw=0)
        self.play(LaggedStart(*moves, lag_ratio=0.7), run_time=3.2)
        self.play(FadeIn(hexo), FadeOut(ranks), FadeIn(cap2), run_time=0.7)
        self.sync()

        # the reason: farthest points add up
        th = ValueTracker(np.deg2rad(70))
        hexV = s_ * np.c_[np.cos(np.deg2rad(np.arange(0, 360, 60))), np.sin(np.deg2rad(np.arange(0, 360, 60)))]

        def udir():
            return np.array([np.cos(th.get_value()), np.sin(th.get_value())])

        def far(V, c):
            return c + V[np.argmax(V @ udir())]

        def sline(V, c):
            f, t = far(V, c), np.array([-udir()[1], udir()[0]])
            return Line(p3(f - 0.75 * t), p3(f + 0.75 * t), color=MUTED, stroke_width=2)

        shapes3 = ((A, cT, TILE_B), (Mv, cM, TILE_C), (hexV, cH, ACC))
        dirc = Circle(radius=0.9, color=DIM, stroke_width=2).move_to(p3(cP))
        dira = always_redraw(lambda: arrow_vec(p3(cP), p3(cP + 0.9 * udir()), color=ACC, sw=5, tip=0.2))
        dirl = T("direction", size=22, color=ACC).next_to(dirc, UP, buff=0.15)
        fdots = VGroup(*[always_redraw(lambda V=V, c=c, col=col: Dot(p3(far(V, c)), radius=0.1, color=col))
                         for V, c, col in shapes3])
        slines = VGroup(*[always_redraw(lambda V=V, c=c: sline(V, c)) for V, c, _ in shapes3])
        sumar = always_redraw(lambda: VGroup(
            arrow_vec(p3(cH), p3(cH + far(A, cT) - cT), color=TILE_B, sw=4, tip=0.15),
            arrow_vec(p3(cH + far(A, cT) - cT), p3(cH + far(A, cT) - cT + far(Mv, cM) - cM), color=TILE_C,
                      sw=4, tip=0.15)))
        cap3 = T("farthest point of the sum = sum of the farthest points of the pieces", size=24)
        cap3.to_edge(DOWN, buff=0.6)
        self.say("hx_reason")
        self.play(FadeOut(VGroup(cap2, arT, arM, lbT, lbM)), pile.animate.set_opacity(0.25), run_time=0.6)
        self.play(Create(dirc), FadeIn(dirl), FadeIn(dira), run_time=0.8)
        self.play(FadeIn(slines), FadeIn(fdots[:2]), run_time=0.8)
        self.hold(1.5)
        self.play(FadeIn(sumar), FadeIn(fdots[2]), FadeIn(cap3), run_time=0.8)
        self.sync()
        trace = TracedPath(lambda: p3(far(hexV, cH)), stroke_color=ACC, stroke_width=6)
        self.add(trace)
        self.say("hx_reason2")
        self.hold(0.8)
        self.play(th.animate.set_value(np.deg2rad(70) + 2 * np.pi), run_time=max(self.dur("hx_reason2") - 2.0, 6.0),
                  rate_func=linear)
        self.sync()

        # the three segments give the same pile
        trace.clear_updaters()
        self.play(FadeOut(VGroup(triT, triM, pile, hexo, dirc, dirl, dira, fdots, slines, sumar, cap3, trace)),
                  run_time=0.7)
        s2, cS, cP1, cP2 = 1.2, np.array([-5.2, -0.1]), np.array([-2.3, -0.1]), np.array([2.3, -0.1])
        scol = (LIN, MINK, TILE_C)
        segarr, segvecs, segcols = VGroup(), [], []
        for g, col in zip(G, scol):
            n = np.array([-g[1], g[0]]) * 0.08
            for sgn in (1, -1):
                st = cS - sgn * s2 * g / 2 + sgn * n
                segarr.add(arrow_vec(p3(st), p3(st + sgn * s2 * g), color=col, sw=5, tip=0.18))
                segvecs.append(sgn * s2 * g)
                segcols.append(col)
        sglab = para(["each segment:", "out and back"], size=22, color=MUTED, align=ORIGIN)
        sglab.move_to(p3(cS + np.array([0, -1.45])))
        star1 = VGroup(*[a.copy() for a in segarr])
        alab1 = VGroup(*[T(f"{deg(v)}°", size=20, color=c).move_to(p3(cP1 + (s2 + 0.35) * v / s2))
                         for v, c in zip(segvecs, segcols)])
        self.say("hx_segarrows")
        self.play(LaggedStart(*[GrowArrow(a) for a in segarr], lag_ratio=0.25), FadeIn(sglab), run_time=2.0)
        self.hold(1.5)
        self.play(*[star1[i].animate.shift(p3(cP1) - star1[i].get_start()) for i in range(6)], run_time=1.2)
        self.play(FadeIn(alab1), run_time=0.8)
        self.sync()

        # same pile both ways -> the same hexagon
        tvecs = [s2 * e for e in ccw_edges(Tv) + ccw_edges(-Tv[[1, 2, 0]])]
        tcols = [TILE_B] * 3 + [TILE_C] * 3
        star2 = VGroup(*[arrow_vec(p3(cP2), p3(cP2 + v), color=c, sw=5, tip=0.18) for v, c in zip(tvecs, tcols)])
        alab2 = VGroup(*[T(f"{deg(v)}°", size=20, color=c).move_to(p3(cP2 + (s2 + 0.35) * v / s2))
                         for v, c in zip(tvecs, tcols)])
        miniT = poly(np.array([5.7, 0.75]) + 0.75 * Tv, color=TILE_B, fill=0.2)
        miniM = poly(np.array([5.7, -0.95]) - 0.75 * Tv, color=TILE_C, fill=0.2)
        eqs = M(r"=", size=60).move_to(p3((cP1 + cP2) / 2))
        same1 = T("six arrows of length 1, one every 60°", size=24).to_edge(DOWN, buff=1.0)
        same2 = T("both hexagons agree to within 10⁻¹⁵", size=24, color=GOOD).next_to(same1, DOWN, buff=0.2)

        def chain_moves(star, vecs, c):
            cur_, mv, pts = c + s2 * np.array([np.cos(np.deg2rad(240)), np.sin(np.deg2rad(240))]), [], []
            for i in sorted(range(6), key=lambda i: deg(vecs[i])):
                pts.append(cur_.copy())
                mv.append(star[i].animate.shift(p3(cur_) - star[i].get_start()))
                cur_ = cur_ + vecs[i]
            return mv, poly(np.array(pts), color=ACC, fill=0.15, sw=0)

        mv1, hx1 = chain_moves(star1, segvecs, cP1)
        mv2, hx2 = chain_moves(star2, tvecs, cP2)
        self.say("hx_same")
        self.play(FadeIn(miniT), FadeIn(miniM), LaggedStart(*[GrowArrow(a) for a in star2], lag_ratio=0.15),
                  FadeIn(alab2), run_time=1.4)
        self.play(FadeIn(eqs), FadeIn(same1), run_time=0.6)
        self.hold(1.0)
        self.play(FadeOut(alab1), FadeOut(alab2), run_time=0.4)
        self.play(LaggedStart(*mv1, lag_ratio=0.5), LaggedStart(*mv2, lag_ratio=0.5), run_time=2.6)
        self.play(FadeIn(hx1), FadeIn(hx2), FadeIn(same2), run_time=0.7)
        self.end()


# ================================================================== S14b
class S14b_Clouds(RScene):
    def construct(self):
        head = self.section("C1", "Same set, different data")
        d = load_npz("t4_hexagon.npz")
        G, Tv, tk, wp, wq = d["G"], d["T"], d["t_lin"], d["w_p"], d["w_q"]
        sc = 1.6
        cL, cR = np.array([-3.4, -0.5]), np.array([3.4, -0.5])
        hexV = minkowski2d(Tv, -Tv)
        n_on = (tk != 0).sum(1)
        fcol = (LIN, MINK, TILE_C)
        q = T("Same set. Same data?", size=36).move_to(1.0 * UP)
        steps = T("draw a code at random  →  turn it into a point  →  repeat", size=26, color=MUTED)
        steps.next_to(q, DOWN, buff=0.5)
        self.say("hx_data")
        self.play(FadeIn(head), FadeIn(q), run_time=0.8)
        self.hold(2.5)
        self.play(FadeIn(steps), run_time=0.7)
        self.sync()

        # the linear recipe
        hexL = poly(cL + sc * hexV, color=ACC, fill=0.05, sw=2)
        tL = T("linear code: three features", size=24, color=LIN).move_to(p3(cL + np.array([0, 2.3])))
        segL = VGroup(*[Line(p3(cL - sc * g / 2), p3(cL + sc * g / 2), color=c, stroke_width=3, stroke_opacity=0.35)
                        for g, c in zip(G, fcol)])
        dirs = VGroup(*[arrow_vec(p3(cL), p3(cL + sc * g / 2), color=c, sw=5, tip=0.18) for g, c in zip(G, fcol)])
        glab = VGroup(*[M(r"g_%d" % (i + 1), size=30, color=c).move_to(p3(cL + sc * g / 2 + 0.3 * g))
                        for i, (g, c) in enumerate(zip(G, fcol))])
        rec = para([T("for each of the 3 features:", size=26),
                    T("·  off, with probability 0.7", size=24, color=MUTED),
                    T("·  otherwise, a strength t drawn", size=24, color=MUTED),
                    T("   uniformly between −½ and ½", size=24, color=MUTED),
                    M(r"x = t_1 g_1 + t_2 g_2 + t_3 g_3", size=44)], buff=0.2)
        rec.move_to(np.array([3.4, 0.9, 0]))
        rec[3].shift(0.28 * RIGHT)                  # continues the bullet above
        self.say("hx_lin_recipe")
        self.play(FadeOut(VGroup(q, steps)), run_time=0.4)
        self.play(FadeIn(hexL), FadeIn(tL), FadeIn(segL), LaggedStart(*[GrowArrow(a) for a in dirs], lag_ratio=0.3),
                  FadeIn(glab), run_time=1.2)
        self.play(FadeIn(rec[0]), run_time=0.5)
        self.hold(1.8)
        self.play(FadeIn(rec[1]), run_time=0.5)
        self.hold(1.5)
        self.play(FadeIn(rec[2:4]), run_time=0.6)
        self.hold(2.0)
        self.play(FadeIn(rec[4]), run_time=0.6)
        self.sync()

        # three examples, built arrow by arrow
        i0 = int(np.flatnonzero(n_on == 0)[0])
        i1 = int(np.flatnonzero((n_on == 1) & (np.abs(tk).max(1) > 0.3))[0])
        i2 = int(np.flatnonzero((n_on == 2) & (np.sort(np.abs(tk), 1)[:, 1] > 0.25))[0])

        def code_str(t):
            return "(" + ", ".join("0" if v == 0 else f"{v:+.2f}".replace("-", "−") for v in t) + ")"

        def build(t):
            cur, arr = cL.copy(), VGroup()
            for k in range(3):
                if t[k] != 0:
                    arr.add(arrow_vec(p3(cur), p3(cur + sc * t[k] * G[k]), color=fcol[k], sw=5, tip=0.16))
                    cur = cur + sc * t[k] * G[k]
            return arr, Dot(p3(cur), radius=0.1, color=WHITE)

        ex_t = [T(f"{code_str(tk[i])}  →  {w}", size=22) for i, w in
                ((i0, "the centre"), (i1, "on a line"), (i2, "inside"))]
        exs = VGroup(*ex_t).arrange(DOWN, buff=0.18, aligned_edge=LEFT).next_to(rec, DOWN, buff=0.45)
        exs.align_to(rec, LEFT)
        k2 = np.flatnonzero(tk[i2])
        para2 = poly(cL + sc * minkowski2d(np.array([-G[k2[0]] / 2, G[k2[0]] / 2]),
                                           np.array([-G[k2[1]] / 2, G[k2[1]] / 2])), color=INK, fill=0.08, sw=1)
        self.say("hx_lin_points")
        built = VGroup()
        for j, i in enumerate((i0, i1, i2)):
            arr, dot = build(tk[i])
            anims = [FadeIn(ex_t[j])]
            if j == 2:
                anims.append(FadeIn(para2))
            self.play(*anims, run_time=0.5)
            if len(arr):
                self.play(LaggedStart(*[GrowArrow(a) for a in arr], lag_ratio=0.8), run_time=0.9)
            self.play(FadeIn(dot, scale=1.6), run_time=0.4)
            built.add(arr, dot)
            self.hold(1.6)
        self.sync()

        # the linear cloud
        imgL = scatter_image(d["X_lin"], cL, sc, color=LIN, half_extent=1.05, dot=3, alpha=0.4)
        nL = T("4,000 sparse linear codes", size=22, color=LIN).move_to(p3(cL + np.array([0, -2.1])))
        f0, f1 = float(np.mean(n_on == 0)), float(np.mean(n_on == 1))
        stats = para([f"{100 * f0:.0f}% exactly at the centre (all off)",
                      f"{100 * f1:.0f}% on one of the three lines (one on)",
                      "corners: all three on, at ±½: almost never"], size=24)
        stats.move_to(np.array([3.4, 0.2, 0]))
        self.say("hx_lin_cloud")
        self.play(FadeOut(VGroup(built, para2, exs, rec, dirs, glab)), run_time=0.6)
        self.play(FadeIn(imgL), FadeIn(nL), run_time=1.2)
        self.play(FadeIn(stats[0]), run_time=0.5)
        self.hold(2.0)
        self.play(FadeIn(stats[1]), run_time=0.5)
        self.hold(2.0)
        self.play(FadeIn(stats[2]), run_time=0.5)
        self.sync()

        # the block-convex recipe
        left = VGroup(hexL, tL, segL, nL)
        hexR = poly(cR + sc * hexV, color=ACC, fill=0.05, sw=2)
        tR = T("block-convex code: two tiles", size=24, color=TILE_B).move_to(p3(cR + np.array([0, 2.3])))
        triT = poly(cR + sc * Tv, color=TILE_B, fill=0.15)
        triM = poly(cR - sc * Tv, color=TILE_C, fill=0.15)
        names = ("a", "b", "c")
        clab = VGroup(*[M(n, size=36, color=TILE_B).move_to(p3(cR + sc * v + 0.24 * v / np.linalg.norm(v)))
                        for n, v in zip(names, Tv)],
                      *[M("-" + n, size=36, color=TILE_C).move_to(p3(cR - sc * v - 0.3 * v / np.linalg.norm(v)))
                        for n, v in zip(names, Tv)])
        brec = para([T("two tiles, both always active:", size=26),
                     T("the triangle: corners a, b, c", size=24, color=TILE_B),
                     T("its mirror: corners −a, −b, −c", size=24, color=TILE_C)], buff=0.2)
        brec.move_to(np.array([-3.4, 1.4, 0]))
        self.say("hx_blk_recipe")
        self.play(FadeOut(Group(stats, imgL, left)), run_time=0.6)
        self.play(FadeIn(hexR), FadeIn(tR), FadeIn(brec[0]), run_time=0.8)
        self.play(FadeIn(triT), FadeIn(clab[:3]), FadeIn(brec[1]), run_time=0.8)
        self.hold(1.2)
        self.play(FadeIn(triM), FadeIn(clab[3:]), FadeIn(brec[2]), run_time=0.8)
        self.sync()

        # Dirichlet weights: lopsided
        dtx = para([T("in each tile: 3 random weights,", size=24),
                    T("each ≥ 0, adding up to 1", size=24),
                    T("Dirichlet, parameter 0.3: lopsided", size=24, color=ACC)], buff=0.15)
        dtx.next_to(brec, DOWN, buff=0.5).align_to(brec, LEFT)
        charts = VGroup()
        for j in range(3):
            w = wp[j]
            base = np.array([-6.1 + 2.15 * j, -2.75, 0])
            bars = VGroup(*[Rectangle(width=0.3, height=max(1.1 * v, 0.02), stroke_width=0, fill_color=TILE_B,
                                      fill_opacity=0.9).move_to(base + np.array([0.38 * k, 0, 0]), aligned_edge=DOWN)
                            for k, v in enumerate(w)])
            letters = VGroup(*[M(n, size=24, color=MUTED).move_to(base + np.array([0.38 * k, -0.22, 0]))
                               for k, n in enumerate(names)])
            vals = T("  ".join(f"{v:.2f}" for v in w), size=16, color=INK).move_to(base + np.array([0.38, 1.45, 0]))
            charts.add(VGroup(bars, letters, vals))
        big = float(np.mean(wp.max(1) > 0.8))
        bigt = T(f"one weight above 0.8 in {100 * big:.0f}% of the draws", size=22, color=MUTED)
        bigt.next_to(charts, DOWN, buff=0.25).align_to(dtx, LEFT)
        self.say("hx_dirichlet")
        self.play(FadeIn(dtx[:2]), run_time=0.7)
        self.hold(2.0)
        self.play(FadeIn(dtx[2]), run_time=0.5)
        self.play(LaggedStart(*[FadeIn(c) for c in charts], lag_ratio=0.4), run_time=1.6)
        self.play(FadeIn(bigt), run_time=0.5)
        self.sync()

        # one token: p near a corner of the triangle, q near a corner of the mirror
        def pick(cp, cq):
            ok = (wp.argmax(1) == cp) & (wq.argmax(1) == cq) & (wp.max(1) > 0.9) & (wq.max(1) > 0.9)
            assert ok.any()
            return int(np.flatnonzero(ok)[0])

        def token(i, txts):
            p, q_ = wp[i] @ Tv, wq[i] @ (-Tv)
            pd = Dot(p3(cR + sc * p), radius=0.09, color=TILE_B)
            qd = Dot(p3(cR + sc * q_), radius=0.09, color=TILE_C)
            pl = M("p", size=30, color=TILE_B).next_to(pd, LEFT, buff=0.12)
            ql = M("q", size=30, color=TILE_C).next_to(qd, RIGHT, buff=0.12)
            a1 = arrow_vec(p3(cR), p3(cR + sc * p), color=TILE_B, sw=5, tip=0.16)
            a2 = arrow_vec(p3(cR + sc * p), p3(cR + sc * (p + q_)), color=TILE_C, sw=5, tip=0.16)
            xd = Dot(p3(cR + sc * (p + q_)), radius=0.11, color=WHITE)
            tx = para(txts, size=24).next_to(brec, DOWN, buff=0.6).align_to(brec, LEFT)
            return VGroup(pd, qd, pl, ql), VGroup(a1, a2), xd, tx

        i_bd = pick(1, 0)                           # p near b, q near -a
        pts1, arr1, x1, tx1 = token(i_bd, ["p near b, q near −a", "token = p + q ≈ b − a:",
                                           "one side of the triangle, length 1", "→ near a corner of the hexagon"])
        side = Line(p3(cR + sc * Tv[0]), p3(cR + sc * Tv[1]), color=ACC, stroke_width=8)
        self.say("hx_blk_point")
        self.play(FadeOut(VGroup(dtx, charts, bigt)), run_time=0.5)
        self.play(FadeIn(pts1), FadeIn(tx1[0]), run_time=0.8)
        self.hold(2.0)
        self.play(GrowArrow(arr1[0]), run_time=0.6)
        self.play(GrowArrow(arr1[1]), FadeIn(tx1[1]), run_time=0.6)
        self.play(FadeIn(x1, scale=1.6), run_time=0.4)
        self.hold(1.0)
        self.play(Create(side), FadeIn(tx1[2]), run_time=0.8)
        self.play(FadeIn(tx1[3]), Indicate(x1, scale_factor=1.8, color=ACC), run_time=0.8)
        self.sync()
        i_cc = pick(2, 2)                           # p near c, q near -c
        pts2, arr2, x2, tx2 = token(i_cc, ["p near c, q near −c:", "they cancel  →  near the centre"])
        self.say("hx_blk_point2")
        self.play(FadeOut(VGroup(pts1, arr1, x1, tx1, side)), run_time=0.4)
        self.play(FadeIn(pts2), FadeIn(tx2[0]), run_time=0.6)
        self.play(GrowArrow(arr2[0]), run_time=0.5)
        self.play(GrowArrow(arr2[1]), run_time=0.5)
        self.play(FadeIn(x2, scale=1.6), FadeIn(tx2[1]), run_time=0.5)
        self.sync()

        # the block-convex cloud, then both side by side
        imgR = scatter_image(d["X_blk"], cR, sc, color=TILE_B, half_extent=1.05, dot=3, alpha=0.4)
        nR = T("4,000 codes near archetypes", size=22, color=TILE_B).move_to(p3(cR + np.array([0, -2.1])))

        def near_corner(X):                         # share of the tokens within 0.2 of a corner of the hexagon
            return float(np.mean(np.linalg.norm(X[:, None, :] - hexV[None], axis=2).min(1) < 0.2))

        fb, fln = near_corner(d["X_blk"]), near_corner(d["X_lin"])
        assert 0.1 < fb < 0.16 and fln < 0.005      # the numbers the narration says: 13% and 0.1%

        def rings(c):
            return VGroup(*[Circle(radius=0.2 * sc, color=ACC, stroke_width=2).move_to(p3(c + sc * v)) for v in hexV])

        ringR, ringL = rings(cR), rings(cL)
        ncR = T(f"{100 * fb:.0f}% within 0.2 of a corner", size=22, color=ACC).next_to(nR, DOWN, buff=0.15)
        ncL = T(f"{100 * fln:.1f}% within 0.2 of a corner", size=22, color=ACC).next_to(nL, DOWN, buff=0.15)
        self.say("hx_blk_cloud")
        self.play(FadeOut(VGroup(pts2, arr2, x2, tx2, brec, triT, triM, clab)), run_time=0.5)
        self.play(FadeIn(imgR), FadeIn(nR), run_time=1.2)
        self.hold(1.5)
        self.play(Create(ringR), FadeIn(ncR), run_time=0.8)
        self.sync()
        self.say("hx_compare")
        self.play(FadeIn(VGroup(hexL, tL, nL)), FadeIn(imgL), run_time=1.0)
        self.play(Create(ringL), FadeIn(ncL), run_time=0.8)
        self.sync()
        lesson = T("Same set, different joint distribution of the codes", size=30, color=ACC, weight=BOLD)
        lesson.move_to(2.2 * UP)
        self.say("hx_lesson")
        self.play(FadeOut(tL), FadeOut(tR), FadeIn(lesson), run_time=0.8)
        self.end()
