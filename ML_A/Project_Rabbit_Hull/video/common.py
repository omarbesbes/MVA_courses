"""
Shared style and helpers for the scenes of "Box or Simplex?" (scenes_*.py).

RScene adds narration timing to manim's Scene:
  say(key)        start clip voice/<key>.wav; the next say() waits until it has finished
  sync(gap)       wait until the current clip is over (plus a short gap)
  hold(t)         wait t seconds, but never past the end of the current clip
  caption(text)   replace the caption at the bottom of the frame
  reveal(key, mobs)  start a clip and fade the mobjects in, spread over the clip
Every say() is logged (key, start time) to timeline/<Scene>.json, which make_srt.py turns into subtitles.
Render with --disable_caching: manim's cache shifts its clock for reused animations and would put the
narration in the wrong place (render.sh does it).
"""

import json
import os
from pathlib import Path

import numpy as np
from manim import *

HERE = Path(__file__).resolve().parent
RESULTS = HERE.parent / "code" / "results"

# ---------------------------------------------------------------- style
BG = "#0E1117"
INK = "#E6E9EF"
MUTED = "#9AA3B2"
DIM = "#5C6370"
ACC = "#FFD54F"      # highlights, section numbers
LIN = "#FF8A50"      # linear hypothesis: directions, box
MINK = "#4FC3F7"     # Minkowski hypothesis: polytopes, simplex
TILE_B = "#B388FF"   # a second tile
TILE_C = "#69F0AE"   # a third tile
BAD = "#EF5350"
GOOD = "#66BB6A"
# data sets in the experiments
C_DINO = "#4FC3F7"   # DINOv2 tokens
C_GAUSS = "#B0BEC5"  # Gaussian null model
C_PLANT = "#69F0AE"  # planted structure
C_TWIN = "#FF8A50"   # random-weights twin
FONT = "Inter"

config.background_color = BG
MathTex.set_default(color=INK)
Tex.set_default(color=INK)

VOICE_DIR = HERE / "voice"
try:
    VOICE = json.loads((VOICE_DIR / "durations.json").read_text())
except FileNotFoundError:
    VOICE = {}
TIMELINE_DIR = Path(os.environ.get("TIMELINE_DIR", HERE / "timeline"))


def T(text, size=28, color=INK, weight=NORMAL, **kw):
    return Text(text, font=FONT, font_size=size, color=color, weight=weight, **kw)


def M(tex, size=40, color=INK, **kw):
    return MathTex(tex, font_size=size, color=color, **kw)


def para(lines, size=26, color=INK, buff=0.18, align=LEFT):
    """Several lines of text, left-aligned."""
    g = VGroup(*[T(s, size=size, color=color) if isinstance(s, str) else s for s in lines])
    return g.arrange(DOWN, buff=buff, aligned_edge=align)


def bullets(items, size=26, color=INK, buff=0.28, bullet_color=ACC):
    rows = []
    for it in items:
        txt = T(it, size=size, color=color) if isinstance(it, str) else it
        dot = Dot(radius=0.05, color=bullet_color)
        rows.append(VGroup(dot, txt).arrange(RIGHT, buff=0.22))
    g = VGroup(*rows).arrange(DOWN, buff=buff, aligned_edge=LEFT)
    for r in g:
        r[0].align_to(g, LEFT)
    return g


def card(mob, color=DIM, buff=0.3, fill=0.0, corner=0.15, stroke=1.5):
    box = SurroundingRectangle(mob, buff=buff, corner_radius=corner, color=color, stroke_width=stroke)
    if fill:
        box.set_fill(color, opacity=fill)
    return box


def tag(text, color=ACC, size=22):
    """A small rounded label."""
    t = T(text, size=size, color=BG, weight=BOLD)
    box = RoundedRectangle(width=t.width + 0.35, height=t.height + 0.22, corner_radius=0.1,
                           fill_color=color, fill_opacity=1, stroke_width=0)
    t.move_to(box)
    return VGroup(box, t)


def arrow_vec(start, end, color=INK, sw=5, tip=0.22):
    return Arrow(start, end, buff=0, color=color, stroke_width=sw, max_tip_length_to_length_ratio=0.25,
                 tip_length=tip)


def poly(points, color=MINK, fill=0.25, sw=3):
    return Polygon(*[np.array([p[0], p[1], 0]) for p in points], color=color, fill_color=color,
                   fill_opacity=fill, stroke_width=sw)


def p3(p):
    p = np.asarray(p, dtype=float)
    return np.array([p[0], p[1], 0.0]) if p.shape[-1] == 2 else p


def hull2d(points):
    """Convex hull of 2-D points (monotone chain), counter-clockwise."""
    pts = sorted(set(map(tuple, np.round(np.asarray(points, float), 9))))
    if len(pts) <= 2:
        return np.array(pts)

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower, upper = [], []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 1e-12:
            lower.pop()
        lower.append(p)
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 1e-12:
            upper.pop()
        upper.append(p)
    return np.array(lower[:-1] + upper[:-1])


def minkowski2d(A, B):
    """Vertices of conv(A) + conv(B) for 2-D point sets."""
    A, B = np.asarray(A, float), np.asarray(B, float)
    return hull2d((A[:, None, :] + B[None, :, :]).reshape(-1, 2))


def cloud(points, color=MINK, radius=0.018, opacity=0.8):
    """Many small dots as one mobject (fast)."""
    g = VGroup(*[Dot(p3(p), radius=radius, color=color, fill_opacity=opacity, stroke_width=0) for p in points])
    return g


def heat_image(mat, height=4.0, cmap="blues", vmin=None, vmax=None, gamma=1.0):
    """A matrix as a pixel image (nearest-neighbour), dark background to bright colour."""
    m = np.asarray(mat, dtype=float)
    lo = np.nanmin(m) if vmin is None else vmin
    hi = np.nanmax(m) if vmax is None else vmax
    x = np.clip((m - lo) / max(hi - lo, 1e-12), 0, 1) ** gamma
    stops = {
        "blues": [(0.0, "#161B26"), (0.35, "#123A5A"), (0.7, "#2E86C1"), (1.0, "#BDE8FF")],
        "fire": [(0.0, "#161B26"), (0.4, "#5A1E12"), (0.75, "#E0662F"), (1.0, "#FFE7A3")],
    }[cmap]
    xs = np.array([s[0] for s in stops])
    cols = np.array([[int(c[i:i + 2], 16) for i in (1, 3, 5)] for _, c in stops], dtype=float)
    rgb = np.stack([np.interp(x, xs, cols[:, k]) for k in range(3)], axis=-1).astype(np.uint8)
    img = ImageMobject(rgb)
    img.set_resampling_algorithm(RESAMPLING_ALGORITHMS["nearest"])
    img.height = height
    return img


def hbars(rows, max_value=1.0, width=6.0, bar_h=0.42, size=24, fmt="{:.2f}", buff=0.22):
    """Horizontal bars: rows = [(label, value, colour)] -> VGroup of rows (label, bar, number)."""
    out = VGroup()
    for i, (lab, val, col) in enumerate(rows):
        y = -i * (bar_h + buff)
        l = T(lab, size=size, color=INK).move_to([0, y, 0], aligned_edge=RIGHT)
        bar = Rectangle(width=max(width * val / max_value, 0.02), height=bar_h, fill_color=col,
                        fill_opacity=0.9, stroke_width=0).move_to([0.3, y, 0], aligned_edge=LEFT)
        num = T(fmt.format(val), size=size, color=col).next_to(bar, RIGHT, buff=0.18)
        out.add(VGroup(l, bar, num))
    return out.center()


def grow_bars(group):
    return [GrowFromEdge(r[1], LEFT) for r in group] + [FadeIn(r[0]) for r in group] + \
           [FadeIn(r[2]) for r in group]


# ---------------------------------------------------------------- layout check
FRAME_X, FRAME_Y = config.frame_width / 2, config.frame_height / 2   # 7.11 and 4.0 at 16:9
SAFE = 0.2           # text closer than this to the frame edge is reported


def _text_leaves(mob):
    """The text objects inside mob: each Text, each whole formula, each number counts as one."""
    if isinstance(mob, (Text, MarkupText, SingleStringMathTex, DecimalNumber)):
        return [mob]
    out = []
    for s in mob.submobjects:
        out += _text_leaves(s)
    return out


def _box(m):
    return m.get_left()[0], m.get_right()[0], m.get_bottom()[1], m.get_top()[1]


def _label(m):
    s = getattr(m, "original_text", None) or getattr(m, "tex_string", None) or type(m).__name__
    return repr(str(s).replace("\n", " ")[:40])


class RScene(Scene):
    cap = None
    head = None
    voice_end = -1.0  # no clip yet: the first one starts immediately
    GAP = 0.35        # silence between two narration clips

    # ------------------------------------------------ narration
    def say(self, key):
        """Start the clip of beat `key` once the previous clip is over."""
        self.sync()
        if not hasattr(self, "_timeline"):
            self._timeline = []
        self._timeline.append({"key": key, "t": round(self.renderer.time, 3)})
        clip = VOICE.get(key)
        if clip:
            self.add_sound(str(VOICE_DIR / f"{key}.wav"))
            self.voice_end = self.renderer.time + clip["duration"]
        else:
            self.voice_end = self.renderer.time + 0.4 * len(key)  # silent preview: a reading pause
        self._timeline[-1]["end"] = round(self.voice_end, 3)

    def dur(self, key):
        return VOICE.get(key, {}).get("duration", 3.0)

    def remaining(self):
        return max(self.voice_end - self.renderer.time, 0.0)

    def sync(self, gap=None):
        self.check_layout()
        rest = self.voice_end + (self.GAP if gap is None else gap) - self.renderer.time
        if rest > 0.02:
            self.wait(rest)

    def hold(self, t):
        t = min(t, self.voice_end + self.GAP - self.renderer.time)
        if t > 0.02:
            self.wait(t)

    def beat(self, key, *anims, run_time=1.0, lag=None):
        """Start a clip and play the animations at its start."""
        self.say(key)
        if anims:
            if lag is not None:
                self.play(LaggedStart(*anims, lag_ratio=lag), run_time=run_time)
            else:
                self.play(*anims, run_time=run_time)

    def reveal(self, key, mobs, anim=None, first=0.3, run_time=0.6, tail=0.8):
        """Start a clip and fade the mobjects in one after the other, spread over the clip."""
        self.say(key)
        n = len(mobs)
        span = max(self.dur(key) - first - tail, 0.5 * n)
        step = span / max(n, 1)
        self.hold(first)
        for m in mobs:
            t0 = self.renderer.time
            self.play(anim(m) if anim else FadeIn(m, shift=0.1 * UP), run_time=min(run_time, step))
            self.wait(max(step - (self.renderer.time - t0), 0.01))

    def tear_down(self):
        super().tear_down()
        if getattr(self, "_timeline", None):
            TIMELINE_DIR.mkdir(exist_ok=True)
            out = {"scene": type(self).__name__, "duration": round(self.renderer.time, 3),
                   "beats": self._timeline}
            (TIMELINE_DIR / f"{type(self).__name__}.json").write_text(json.dumps(out, indent=1))

    # ------------------------------------------------ layout
    def check_layout(self):
        """Report text that overlaps other text or comes too close to the frame edge (into the timeline)."""
        if not getattr(self, "_timeline", None):
            return
        key = self._timeline[-1]["key"]
        texts = [t for m in self.mobjects for t in _text_leaves(m) if t.get_fill_opacity() > 0.05]
        found = []
        for t in texts:
            x0, x1, y0, y1 = _box(t)
            if x0 < -FRAME_X + SAFE or x1 > FRAME_X - SAFE or y0 < -FRAME_Y + SAFE or y1 > FRAME_Y - SAFE:
                found.append(f"at the frame edge: {_label(t)}")
        for i, a in enumerate(texts):
            ax0, ax1, ay0, ay1 = _box(a)
            for b in texts[i + 1:]:
                bx0, bx1, by0, by1 = _box(b)
                if min(ax1, bx1) - max(ax0, bx0) > 0.03 and min(ay1, by1) - max(ay0, by0) > 0.03:
                    found.append(f"text overlap: {_label(a)} / {_label(b)}")
        beat = self._timeline[-1]
        for w in found:
            if w not in beat.setdefault("warnings", []):
                beat["warnings"].append(w)
                print(f"[layout] {type(self).__name__} {key}: {w}", flush=True)

    def caption(self, text, run_time=0.6, play=True, say=None, color=INK):
        if say:
            self.say(say)
        new = T(text, size=25, color=color)
        if new.width > 13.2:
            new.scale_to_fit_width(13.2)
        new.to_edge(DOWN, buff=0.32)
        anims = [FadeIn(new, shift=0.12 * UP)]
        if self.cap is not None:
            anims.append(FadeOut(self.cap, shift=0.12 * UP))
        self.cap = new
        if play:
            self.play(*anims, run_time=run_time)
        return anims

    def uncaption(self, run_time=0.4):
        if self.cap is not None:
            self.play(FadeOut(self.cap), run_time=run_time)
            self.cap = None

    def section(self, number, title, sub=None):
        num = T(number, size=30, color=ACC, weight=BOLD)
        txt = T(title, size=30, color=INK, weight=BOLD)
        g = VGroup(num, txt).arrange(RIGHT, buff=0.25)
        g.to_corner(UL, buff=0.45)
        line = Line(g.get_left(), g.get_left() + 3.2 * RIGHT, color=ACC, stroke_width=2)
        line.next_to(g, DOWN, buff=0.12, aligned_edge=LEFT)
        head = VGroup(g, line)
        if sub:
            s = T(sub, size=22, color=MUTED)
            s.next_to(g, RIGHT, buff=0.4).align_to(g, DOWN)
            head.add(s)
        self.head = head
        return head

    def clear_all(self, run_time=0.8, keep=()):
        mobs = [m for m in self.mobjects if m not in keep]
        if mobs:
            self.play(*[FadeOut(m) for m in mobs], run_time=run_time)
        self.cap = None if self.cap not in keep else self.cap

    def end(self, linger=1.0):
        """Scene end: let the last clip finish (minus a little), then fade everything."""
        self.check_layout()
        self.hold(linger)
        self.sync(-0.3)
        self.clear_all()
        self.wait(0.3)

    def chapter_card(self, number, title, sub=None, key=None):
        """Full-screen chapter title (number and title), optionally spoken."""
        n = T(number, size=34, color=ACC, weight=BOLD)
        t = T(title, size=52, color=INK, weight=BOLD)
        g = VGroup(n, t).arrange(DOWN, buff=0.35)
        if sub:
            s = T(sub, size=28, color=MUTED)
            g.add(s)
            g.arrange(DOWN, buff=0.35)
        if g.width > 12.6:
            g.scale_to_fit_width(12.6)
        if key:
            self.say(key)
        self.play(FadeIn(g, shift=0.2 * UP), run_time=0.9)
        return g


def load_json(name):
    return json.loads((RESULTS / name).read_text())


def load_npz(name):
    return np.load(RESULTS / name, allow_pickle=True)


def scatter_image(points, center, scale, color=MINK, px_per_unit=110, half_extent=None, dot=2, alpha=0.55):
    """Draw many 2-D points as one raster image (fast for thousands of points).

    points: data coordinates; a data point p is shown at scene position center + scale * p."""
    pts = np.asarray(points, float)
    if half_extent is None:
        half_extent = np.abs(pts).max() * 1.05
    n = int(2 * half_extent * scale * px_per_unit)
    img = np.zeros((n, n, 4), dtype=float)
    col = np.array([int(ManimColor(color).to_hex()[i:i + 2], 16) for i in (1, 3, 5)], dtype=float)
    ij = ((pts + half_extent) / (2 * half_extent) * (n - 1)).round().astype(int)
    acc = np.zeros((n, n))
    for di in range(dot):
        for dj in range(dot):
            ii = np.clip(n - 1 - ij[:, 1] - di, 0, n - 1)
            jj = np.clip(ij[:, 0] + dj, 0, n - 1)
            np.add.at(acc, (ii, jj), 1.0)
    a = 1 - (1 - alpha) ** acc
    img[..., :3] = col
    img[..., 3] = 255 * a
    mob = ImageMobject(img.astype(np.uint8))
    mob.width = 2 * half_extent * scale
    mob.move_to(p3(center))
    return mob
