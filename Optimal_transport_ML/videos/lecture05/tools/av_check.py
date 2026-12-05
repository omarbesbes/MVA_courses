"""Check the joined film: each clip starts where the scene planned it, no long silences, loudness, streams.

usage: python tools/av_check.py FILM.mp4 [--media media] [--quality 1080p30] [--scenes scenes.txt]
Speech onsets are the ends of silences (ffmpeg silencedetect); each planned clip start (timeline) is
matched to the nearest onset. Expect a median deviation of about 0.05 s; a clip at time 0 has no silence
before it and always shows a large deviation (ignore it)."""
import argparse
import json
import re
import statistics
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
ap = argparse.ArgumentParser()
ap.add_argument("film")
ap.add_argument("--media", default=str(HERE / "media"))
ap.add_argument("--quality", default="1080p30")
ap.add_argument("--scenes", default="scenes.txt", help="the scene list the film was joined from")
a = ap.parse_args()


def duration(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                 str(p)], capture_output=True, text=True, check=True).stdout)


log = subprocess.run(["ffmpeg", "-nostdin", "-nostats", "-i", a.film, "-map", "0:a", "-af",
                      "silencedetect=n=-40dB:d=0.25,ebur128=peak=true", "-f", "null", "-"],
                     capture_output=True, text=True).stderr
onsets = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
silences = [(float(s), float(d)) for s, d in zip(re.findall(r"silence_start: ([\d.]+)", log),
                                                  re.findall(r"silence_duration: ([\d.]+)", log))]
entries = [l.strip() for l in (HERE / a.scenes).read_text().splitlines()
           if l.strip() and not l.strip().startswith("#")]
offset, dev = 0.0, []
for e in entries:
    f, s = e.split(":")
    tl = json.loads((HERE / "timeline" / f"{s}.json").read_text())
    for b in tl["beats"]:
        t = offset + b["t"]
        if t > 0.5 and onsets:
            dev.append((round(min(abs(o - t) for o in onsets), 2), b["key"]))
    offset += duration(next(Path(a.media, s, "videos").glob(f"*/{a.quality}/{s}.mp4")))
dev.sort(reverse=True)
print(f"clips checked: {len(dev)}, median deviation {statistics.median(d for d, _ in dev):.2f} s, "
      f"worst: {dev[:5]}")
print(f"clips off by more than 0.3 s: {sum(d > 0.3 for d, _ in dev)}")
print(f"film {duration(a.film):.1f} s, sum of scenes {offset:.1f} s")
print("silences over 4 s:", [(round(s, 1), round(d, 1)) for s, d in silences if d > 4] or "none")
summary = log[log.rfind("Summary:"):]
print("integrated loudness:", re.findall(r"I:\s+(-?[\d.]+) LUFS", summary), "LUFS (target -16);",
      "true peak:", re.findall(r"Peak:\s+(-?[\d.]+) dBFS", summary), "dBFS (target: about -1.5, at most -0.5; above 0, sharp sounds may crackle)")
print(subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                      "stream=codec_type,codec_name,width,height,r_frame_rate,sample_rate:stream_tags=language",
                      "-of", "compact", a.film], capture_output=True, text=True).stdout)
