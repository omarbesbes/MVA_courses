"""Subtitles for the film, from the narration text and the beat timings logged by each scene.

Usage: python make_srt.py OUT.srt SCENE_VIDEO.mp4 [SCENE_VIDEO.mp4 ...]
The scene videos are given in film order; each one's duration (ffprobe) sets the offset of the next.
Each scene writes timeline/<Scene>.json when it renders: for every beat, the time its clip starts ("t")
and ends ("end"), in seconds from the start of the scene.
"""

import json
import re
import subprocess
import sys
from pathlib import Path

from narration import NARRATION

HERE = Path(__file__).resolve().parent
MAX_CHARS = 84   # per subtitle (two lines)
LINE = 44        # per line


def duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                         capture_output=True, text=True, check=True).stdout
    return float(out.strip())


def split_long(text):
    """Split a sentence longer than MAX_CHARS at a comma or colon near the middle, else at a space."""
    if len(text) <= MAX_CHARS:
        return [text]
    mid = len(text) // 2
    cands = [m.end() for m in re.finditer(r"[,;:] ", text)]
    if not cands:
        cands = [m.end() for m in re.finditer(r" ", text)]
    cut = min(cands, key=lambda c: abs(c - mid))
    return split_long(text[:cut].strip()) + split_long(text[cut:].strip())


def chunks(text):
    sents = re.split(r"(?<=[.?!])\s+", text.strip())
    out = []
    for s in sents:
        out += split_long(s)
    # merge very short pieces with the next one when it fits
    merged = []
    for c in out:
        if merged and len(merged[-1]) < 30 and len(merged[-1]) + 1 + len(c) <= MAX_CHARS:
            merged[-1] = merged[-1] + " " + c
        else:
            merged.append(c)
    return merged


def wrap(text):
    if len(text) <= LINE:
        return text
    words, best = text.split(" "), None
    for k in range(1, len(words)):
        a, b = " ".join(words[:k]), " ".join(words[k:])
        score = max(len(a), len(b))
        if best is None or score < best[0]:
            best = (score, a + "\n" + b)
    return best[1]


def stamp(t):
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def main():
    out, videos = Path(sys.argv[1]), sys.argv[2:]
    entries, offset = [], 0.0
    for v in videos:
        scene = Path(v).stem
        tl = json.loads((HERE / "timeline" / f"{scene}.json").read_text())
        for b in tl["beats"]:
            text = NARRATION[b["key"]]
            t0, t1 = offset + b["t"], offset + b["end"]
            parts = chunks(text)
            total = sum(len(p) for p in parts)
            t = t0
            for p in parts:
                dt = (t1 - t0) * len(p) / total
                entries.append((t, t + dt, wrap(p)))
                t += dt
        offset += duration(v)
    with out.open("w") as f:
        for i, (a, b, txt) in enumerate(entries, 1):
            f.write(f"{i}\n{stamp(a)} --> {stamp(max(b - 0.05, a + 0.3))}\n{txt}\n\n")
    print(f"{out}: {len(entries)} subtitles, {offset / 60:.1f} min")


if __name__ == "__main__":
    main()
