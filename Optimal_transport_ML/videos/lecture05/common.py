"""
Style and narration timing shared by all scenes (scenes_*.py).

RScene is manim's Scene plus narration timing:
  say(key)          start clip voice/<key>.wav (first waits for the previous clip to end); logs the beat
  sync(gap)         wait until the current clip is over, plus a short gap
  hold(t)           wait t seconds, but never past the end of the current clip
  reveal(key, mobs) start a clip and fade the mobjects in one by one, spread over the clip
  end()             let the last clip finish, then fade everything out
Each scene writes timeline/<Scene>.json (beats with start, end and layout warnings); make_srt.py turns it
into subtitles. Always render with --disable_caching: manim's cache shifts its clock for reused animations,
which would put the narration in the wrong place.
"""

import json
import os
from pathlib import Path

import numpy as np
from manim import *

HERE = Path(__file__).resolve().parent
DATA = Path(os.environ.get("DATA_DIR", HERE / "data"))   # result files the scenes read their numbers from

# ---------------------------------------------------------------- style
# Give every colour ONE meaning and keep it for the whole film (write the meanings here).
BG = "#0E1117"
INK = "#E6E9EF"      # normal text
MUTED = "#9AA3B2"    # secondary text
DIM = "#5C6370"      # frames, grid lines
ACC = "#FFD54F"      # highlights, section numbers, the key result of a beat
C1 = "#4FC3F7"       # meaning 1 (e.g. the first object or hypothesis)
C2 = "#FF8A50"       # meaning 2
C3 = "#B388FF"       # meaning 3
C4 = "#69F0AE"       # meaning 4
BAD = "#EF5350"      # red: a counterexample, a wrong method, an error
GOOD = "#66BB6A"
# meanings in this film (design.md): one colour per concept, the whole film
SRC = C2             # orange: mu, the first distribution: its points, its slices, generated samples, the moving cloud
TGT = C1             # blue: nu, the second distribution: its points and slices, the data
PLAN = C4            # green: a matching or transport plan: pairs, arrows of moved mass, flow paths
DIR = C3             # purple: a direction theta, the line it spans, the circle of directions, random directions
SLICED = "#2BBBAD"   # teal: sliced quantities: the per-direction cost profile, SW and its estimates
COST = "#8C95A6"     # grey: exact transport: W, the cost of a plan, the cost matrix
FLOW = PLAN          # (default curve colour of common.py helpers)
FONT = "Inter"       # any installed sans-serif font (check with: fc-list | grep -i inter)

config.background_color = BG
MathTex.set_default(color=INK)
Tex.set_default(color=INK)

VOICE_DIR = HERE / "voice"
try:
    VOICE = json.loads((VOICE_DIR / "durations.json").read_text())
except FileNotFoundError:
    VOICE = {}
try:
    from narration import NARRATION
except ImportError:
    NARRATION = {}
TIMELINE_DIR = Path(os.environ.get("TIMELINE_DIR", HERE / "timeline"))
FRAME_X, FRAME_Y = config.frame_width / 2, config.frame_height / 2   # 7.11 and 4.0 at 16:9
SAFE = 0.2           # text closer than this to the frame edge is reported
MIN_FONT = 19.5      # effective font size (after any scaling) below this is reported


# ---------------------------------------------------------------- text and shapes
def T(text, size=28, color=INK, weight=NORMAL, **kw):
    return Text(text, font=FONT, font_size=size, color=color, weight=weight, **kw)


def M(tex, size=40, color=INK, **kw):
    return MathTex(tex, font_size=size, color=color, **kw)


def para(lines, size=26, color=INK, buff=0.18, align=LEFT):
    """Several lines of text, left-aligned; para(...)[i] is line i (colour or reveal lines one by one)."""
    g = VGroup(*[T(s, size=size, color=color) if isinstance(s, str) else s for s in lines])
    return g.arrange(DOWN, buff=buff, aligned_edge=align)


def bullets(items, size=26, color=INK, buff=0.28, bullet_color=ACC):
    rows = []
    for it in items:
        txt = T(it, size=size, color=color) if isinstance(it, str) else it
        rows.append(VGroup(Dot(radius=0.05, color=bullet_color), txt).arrange(RIGHT, buff=0.22))
    g = VGroup(*rows).arrange(DOWN, buff=buff, aligned_edge=LEFT)
    for r in g:
        r[0].align_to(g, LEFT)
    return g


def boxed(mob, color=DIM, buff=0.3, fill=0.0, corner=0.15, stroke=1.5):
    """The mobject inside a rounded frame, as ONE group (fading the group fades both)."""
    box = SurroundingRectangle(mob, buff=buff, corner_radius=corner, color=color, stroke_width=stroke)
    if fill:
        box.set_fill(color, opacity=fill)
    return VGroup(box, mob)


def fit(mob, width):
    """Scale mob down (never up) so that it is at most `width` wide."""
    if mob.width > width:
        mob.scale_to_fit_width(width)
    return mob


def tag(text, color=ACC, size=22):
    """A small rounded label with dark text, e.g. tag("the mathematics is right", GOOD)."""
    t = T(text, size=size, color=BG, weight=BOLD)
    box = RoundedRectangle(width=t.width + 0.35, height=t.height + 0.22, corner_radius=0.1,
                           fill_color=color, fill_opacity=1, stroke_width=0)
    return VGroup(box, t.move_to(box))


def p3(p):
    p = np.asarray(p, dtype=float)
    return np.array([p[0], p[1], 0.0]) if p.shape[-1] == 2 else p


def arrow_vec(start, end, color=INK, sw=5, tip=0.22):
    return Arrow(p3(start), p3(end), buff=0, color=color, stroke_width=sw,
                 max_tip_length_to_length_ratio=0.25, tip_length=tip)


def poly(points, color=C1, fill=0.25, sw=3):
    return Polygon(*[p3(p) for p in points], color=color, fill_color=color, fill_opacity=fill, stroke_width=sw)


def hbars(rows, max_value=1.0, width=6.0, bar_h=0.42, size=24, fmt="{:.2f}", buff=0.22):
    """Horizontal bar chart: rows = [(label, value, colour), ...] -> VGroup of (label, bar, number)."""
    out = VGroup()
    for i, (lab, val, col) in enumerate(rows):
        y = -i * (bar_h + buff)
        l = T(lab, size=size, color=INK).move_to([0, y, 0], aligned_edge=RIGHT)
        bar = Rectangle(width=max(width * val / max_value, 0.02), height=bar_h, fill_color=col,
                        fill_opacity=0.9, stroke_width=0).move_to([0.3, y, 0], aligned_edge=LEFT)
        num = T(fmt.format(val), size=size, color=col).next_to(bar, RIGHT, buff=0.18)
        out.add(VGroup(l, bar, num))
    return out.center()


def grow_bars(chart):
    """Animations that grow an hbars chart: self.play(*grow_bars(chart))."""
    return [GrowFromEdge(r[1], LEFT) for r in chart] + [FadeIn(r[0]) for r in chart] + [FadeIn(r[2]) for r in chart]


def heat_image(mat, height=4.0, vmin=None, vmax=None, gamma=1.0):
    """A matrix as a pixel image (nearest neighbour), dark to bright blue. Fast for large matrices."""
    m = np.asarray(mat, dtype=float)
    lo = np.nanmin(m) if vmin is None else vmin
    hi = np.nanmax(m) if vmax is None else vmax
    x = np.clip((m - lo) / max(hi - lo, 1e-12), 0, 1) ** gamma
    stops = [(0.0, "#161B26"), (0.35, "#123A5A"), (0.7, "#2E86C1"), (1.0, "#BDE8FF")]
    xs = np.array([s[0] for s in stops])
    cols = np.array([[int(c[i:i + 2], 16) for i in (1, 3, 5)] for _, c in stops], dtype=float)
    rgb = np.stack([np.interp(x, xs, cols[:, k]) for k in range(3)], axis=-1).astype(np.uint8)
    img = ImageMobject(rgb)
    img.set_resampling_algorithm(RESAMPLING_ALGORITHMS["nearest"])
    img.height = height
    return img


def scatter_image(points, center, scale, color=C1, px_per_unit=110, half_extent=None, dot=2, alpha=0.55):
    """Thousands of 2-D points as ONE raster image (thousands of Dot mobjects are very slow).
    A data point p is drawn at scene position center + scale * p. Fade images with Group, not VGroup."""
    pts = np.asarray(points, float)
    if half_extent is None:
        half_extent = np.abs(pts).max() * 1.05
    n = int(2 * half_extent * scale * px_per_unit)
    col = np.array([int(ManimColor(color).to_hex()[i:i + 2], 16) for i in (1, 3, 5)], dtype=float)
    ij = ((pts + half_extent) / (2 * half_extent) * (n - 1)).round().astype(int)
    acc = np.zeros((n, n))
    for di in range(dot):
        for dj in range(dot):
            np.add.at(acc, (np.clip(n - 1 - ij[:, 1] - di, 0, n - 1), np.clip(ij[:, 0] + dj, 0, n - 1)), 1.0)
    img = np.zeros((n, n, 4))
    img[..., :3] = col
    img[..., 3] = 255 * (1 - (1 - alpha) ** acc)
    mob = ImageMobject(img.astype(np.uint8))
    mob.width = 2 * half_extent * scale
    return mob.move_to(p3(center))


def gauss(x, m, s):
    return np.exp(-0.5 * ((x - m) / s) ** 2) / (s * np.sqrt(2 * np.pi))


class Plane:
    """A rectangle of the scene that shows the data box [x0, x1] x [y0, y1]; p(x, y) is the scene point.
    For space-time diagrams: x across, y = time t from 0 (bottom) to 1 (top)."""

    def __init__(self, x0, x1, y0, y1, left, right, bottom, top):
        self.x0, self.x1, self.y0, self.y1 = x0, x1, y0, y1
        self.L, self.R, self.B, self.T = left, right, bottom, top

    def p(self, x, y):
        return np.array([self.L + (x - self.x0) / (self.x1 - self.x0) * (self.R - self.L),
                         self.B + (y - self.y0) / (self.y1 - self.y0) * (self.T - self.B), 0.0])

    def ps(self, xs, ys):
        xs, ys = np.broadcast_arrays(np.asarray(xs, float), np.asarray(ys, float))
        return np.stack([self.p(x, y) for x, y in zip(xs, ys)])

    def sx(self, dx):    # scene length of a data length across
        return dx / (self.x1 - self.x0) * (self.R - self.L)

    def sy(self, dy):
        return dy / (self.y1 - self.y0) * (self.T - self.B)

    def curve(self, xs, ys, color=FLOW, sw=3, **kw):
        return VMobject(color=color, stroke_width=sw, **kw).set_points_smoothly(self.ps(xs, ys)) \
            if len(xs) < 60 else VMobject(color=color, stroke_width=sw, **kw).set_points_as_corners(self.ps(xs, ys))

    def hline(self, y, color=DIM, sw=2):
        return Line(self.p(self.x0, y), self.p(self.x1, y), color=color, stroke_width=sw)

    def vline(self, x, color=DIM, sw=2):
        return Line(self.p(x, self.y0), self.p(x, self.y1), color=color, stroke_width=sw)

    def density(self, xs, dens, y, scale, color, fill=0.35, down=False, sw=3):
        """A density drawn as a filled curve sitting on the horizontal line at height y (upwards, or
        hanging down when down=True); scale = scene height per unit of density."""
        sgn = -1 if down else 1
        pts = [self.p(x, y) + sgn * scale * d * UP for x, d in zip(xs, dens)]
        top = VMobject(color=color, stroke_width=sw).set_points_as_corners(pts)
        area = Polygon(self.p(xs[0], y), *pts, self.p(xs[-1], y), stroke_width=0, fill_color=color,
                       fill_opacity=fill)
        return VGroup(area, top)


def axis_line(plane, y, ticks=(), size=22, color=DIM, label_below=True, fmt="{:g}"):
    """The horizontal line y of a Plane with tick labels."""
    g = VGroup(plane.hline(y, color=color))
    for tk in ticks:
        pt = plane.p(tk, y)
        g.add(Line(pt + 0.07 * UP, pt + 0.07 * DOWN, color=color, stroke_width=2))
        lab = T(fmt.format(tk), size=size, color=MUTED).next_to(pt, DOWN if label_below else UP, buff=0.12)
        lab.set_stroke(BG, width=6, background=True)  # stays legible over a filled density
        g.add(lab)
    return g


def load_json(name):
    return json.loads((DATA / name).read_text())


def load_npz(name):
    return np.load(DATA / name, allow_pickle=True)


# ---------------------------------------------------------------- layout check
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


# ---------------------------------------------------------------- the scene class
class RScene(Scene):
    cap = None
    voice_end = -1.0   # no clip yet: the first one starts at once
    GAP = 0.35         # silence between two clips

    # ------------------------------------------------ narration
    def say(self, key):
        """Start the clip of beat `key` once the previous clip is over."""
        assert key in NARRATION or not NARRATION, f"unknown beat key {key}"
        self.sync()
        if not hasattr(self, "_timeline"):
            self._timeline = []
        self._timeline.append({"key": key, "t": round(self.renderer.time, 3)})
        clip = VOICE.get(key)
        if clip:
            self.add_sound(str(VOICE_DIR / f"{key}.wav"))
            self.voice_end = self.renderer.time + clip["duration"]
        else:   # no voice yet: a reading pause of about the clip's length (150 words per minute)
            self.voice_end = self.renderer.time + max(2.0, len(NARRATION.get(key, "x").split()) / 2.5)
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

    def reveal(self, key, mobs, anim=None, first=0.3, run_time=0.6, tail=0.8):
        """Start a clip and fade the mobjects in one after the other, spread over the clip."""
        self.say(key)
        step = max(self.dur(key) - first - tail, 0.5 * len(mobs)) / max(len(mobs), 1)
        self.hold(first)
        for m in mobs:
            t0 = self.renderer.time
            self.play(anim(m) if anim else FadeIn(m, shift=0.1 * UP), run_time=min(run_time, step))
            self.wait(max(step - (self.renderer.time - t0), 0.01))

    # ------------------------------------------------ layout
    def check_layout(self):
        """Report text that overlaps other text or comes too close to the frame edge (into the timeline)."""
        if not getattr(self, "_timeline", None):
            return
        key = self._timeline[-1]["key"]
        # a formula reports a fill opacity of 0 at its top level (its glyphs carry it): look at the glyphs
        texts = [t for m in self.mobjects for t in _text_leaves(m)
                 if max([g.get_fill_opacity() for g in t.family_members_with_points()] or [0.0]) > 0.05]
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
                print(f"[layout] {type(self).__name__} {key}: {w}", flush=True)

    def caption(self, text, say=None, color=INK, run_time=0.6):
        """Replace the one-line caption at the bottom of the frame (optionally starting a clip)."""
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
        self.play(*anims, run_time=run_time)

    def section(self, number, title):
        """Header at the top left: number + title, underlined. Returns it (FadeIn it yourself)."""
        g = VGroup(T(number, size=30, color=ACC, weight=BOLD), T(title, size=30, weight=BOLD))
        g.arrange(RIGHT, buff=0.25).to_corner(UL, buff=0.45)
        line = Line(g.get_left(), g.get_left() + 3.2 * RIGHT, color=ACC, stroke_width=2)
        line.next_to(g, DOWN, buff=0.12, aligned_edge=LEFT)
        return VGroup(g, line)

    def clear_all(self, run_time=0.8, keep=()):
        mobs = [m for m in self.mobjects if m not in keep]
        if mobs:
            self.play(*[FadeOut(m) for m in mobs], run_time=run_time)
        if self.cap not in keep:
            self.cap = None

    def end(self, linger=1.0):
        """End of scene: let the last clip finish, then fade everything out."""
        self.check_layout()
        self.hold(linger)
        self.sync(-0.3)
        self.clear_all()
        self.wait(0.3)

    def tear_down(self):
        super().tear_down()
        if getattr(self, "_timeline", None):
            TIMELINE_DIR.mkdir(exist_ok=True)
            out = {"scene": type(self).__name__, "duration": round(self.renderer.time, 3), "beats": self._timeline}
            (TIMELINE_DIR / f"{type(self).__name__}.json").write_text(json.dumps(out, indent=1))
