"""One frame at the end of every beat of a scene, tiled into a contact sheet (with layout warnings).

usage: python tools/contact_sheet.py SCENE [--media media] [--quality 1080p30] [--width 480] [--full]
  writes sheets/<SCENE>.png; with --full, also sheets/<SCENE>_<nn>_<key>.png at full resolution.
Look at EVERY sheet, then open the full-size frames of anything that looks crowded."""
import argparse
import json
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent.parent
ap = argparse.ArgumentParser()
ap.add_argument("scene")
ap.add_argument("--media", default=str(HERE / "media"))
ap.add_argument("--quality", default="1080p30")
ap.add_argument("--width", type=int, default=480)
ap.add_argument("--cols", type=int, default=4)
ap.add_argument("--full", action="store_true")
a = ap.parse_args()

video = next(Path(a.media, a.scene, "videos").glob(f"*/{a.quality}/{a.scene}.mp4"))
tl = json.loads((HERE / "timeline" / f"{a.scene}.json").read_text())
beats = tl["beats"]
# the picture at the end of each beat: just before the next clip starts (or before the scene fades out)
times = [min(b["end"], nxt["t"]) - 0.15 for b, nxt in zip(beats, beats[1:])]
times.append(min(beats[-1]["end"], tl["duration"] - 1.3))
out = HERE / "sheets"
out.mkdir(exist_ok=True)
tiles = []
for i, (b, t) in enumerate(zip(beats, times)):
    f = out / f"{a.scene}_{i:02d}_{b['key']}.png"
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", f"{max(t, 0):.2f}", "-i", str(video),
                    "-frames:v", "1", str(f)], check=True)
    im = Image.open(f).convert("RGB")
    if not a.full:
        f.unlink()
    im = im.resize((a.width, round(a.width * im.height / im.width)))
    d = ImageDraw.Draw(im)
    d.text((4, 2), b["key"], fill=(255, 255, 0))
    for j, w in enumerate(b.get("warnings", [])):
        d.text((4, 14 + 11 * j), w[:70], fill=(255, 80, 80))
    tiles.append(im)
w, h = tiles[0].size
rows = (len(tiles) + a.cols - 1) // a.cols
sheet = Image.new("RGB", (w * a.cols, h * rows))
for i, im in enumerate(tiles):
    sheet.paste(im, ((i % a.cols) * w, (i // a.cols) * h))
sheet.save(out / f"{a.scene}.png")
n_warn = sum(len(b.get("warnings", [])) for b in beats)
print(out / f"{a.scene}.png", f"{len(beats)} beats, {n_warn} layout warnings")
