"""Demo scenes: the patterns every scene uses (header, say/hold/sync, a formula built piece by piece,
a moving point driven by a ValueTracker, a number read from a result file, a caption, end())."""

from common import *


class S00_Intro(RScene):
    def construct(self):
        title = T("Weighted averages", size=60, weight=BOLD)
        sub = T("a pipeline test", size=30, color=MUTED)
        g = VGroup(title, sub).arrange(DOWN, buff=0.4)
        self.say("intro_hello")
        self.play(FadeIn(title, shift=0.2 * UP), run_time=1.0)
        self.play(FadeIn(sub), run_time=0.6)
        self.sync()
        self.play(g.animate.scale(0.6).to_edge(UP, buff=0.5), run_time=0.8)
        q = T("Where can an average of a and b land?", size=34, color=ACC)
        self.say("intro_plan")
        self.play(FadeIn(q, shift=0.1 * UP), run_time=0.8)
        self.end()


class S01_Average(RScene):
    def construct(self):
        head = self.section("1", "A weighted average of two points")
        A, B = np.array([-4.0, -1.5]), np.array([0.5, 1.0])
        da, db = Dot(p3(A), color=C2, radius=0.1), Dot(p3(B), color=C1, radius=0.1)
        la = M("a", size=40, color=C2).next_to(da, DOWN, buff=0.2)
        lb = M("b", size=40, color=C1).next_to(db, UP, buff=0.2)
        self.say("avg_points")
        self.play(FadeIn(head), run_time=0.6)
        self.play(FadeIn(da, scale=1.5), FadeIn(la), run_time=0.6)
        self.hold(1.2)                                     # wait for the word "b" before showing b
        self.play(FadeIn(db, scale=1.5), FadeIn(lb), run_time=0.6)
        self.sync()

        # the formula, built piece by piece while the narration names each piece
        f = VGroup(M(r"(1-w)\,a", color=C2), M("+"), M(r"w\,b", color=C1)).arrange(RIGHT, buff=0.25)
        f.move_to(np.array([4.0, 1.6, 0]))
        cond = M(r"w \in [0, 1]", size=34, color=MUTED).next_to(f, DOWN, buff=0.35)
        self.say("avg_formula")
        self.play(Write(f[2]), run_time=0.8)               # "gives weight w to b"
        self.hold(1.0)
        self.play(Write(f[1]), Write(f[0]), run_time=0.9)  # "and the rest, 1 minus w, to a"
        self.hold(1.5)
        self.play(FadeIn(cond), run_time=0.6)              # "at least 0 ... add up to 1"
        self.sync()

        w = ValueTracker(0.0)
        pt = always_redraw(lambda: Dot(p3((1 - w.get_value()) * A + w.get_value() * B), color=ACC, radius=0.12))
        wl = always_redraw(lambda: M(f"w = {w.get_value():.2f}", size=34, color=ACC)
                           .next_to(cond, DOWN, buff=0.35))
        seg = Line(p3(A), p3(B), color=ACC, stroke_width=3)
        self.say("avg_slide")
        self.add(pt, wl)
        self.play(w.animate.set_value(1.0), run_time=3.0, rate_func=linear)
        self.play(Create(seg), w.animate.set_value(0.5), run_time=1.2)
        self.sync()

        share = load_json("demo.json")["share_middle_half"]   # numbers on screen come from result files
        self.caption(f"{share:.0%} of the averages land in the middle half", say="avg_data", color=ACC)
        self.end()
