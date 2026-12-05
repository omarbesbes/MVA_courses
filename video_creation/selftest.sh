#!/usr/bin/env bash
# Make the demo film in a temporary copy of template/ and run every check on it: voice, render, layout
# warnings, contact sheets, speech check, sync, silences, loudness, streams. Ends with PASSED or FAILED.
#
#   bash video_creation/selftest.sh             -> 480p preview quality, a minute or two
#   QUALITY=h bash video_creation/selftest.sh   -> the final 1080p30 quality
#
# Needs setup.sh to have run (it reads env.sh). The film, the contact sheets and the reports stay in the
# folder it prints: look at them. SELFTEST_DIR=dir puts that folder in dir.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
[ -f "$HERE/env.sh" ] || { echo "env.sh is missing: run setup.sh first"; exit 1; }
. "$HERE/env.sh"
QUALITY="${QUALITY:-l}"
case "$QUALITY" in
  l) SUB=480p15 ;;
  m) SUB=720p30 ;;
  h) SUB=1080p30 ;;
  *) echo "QUALITY must be l, m or h"; exit 1 ;;
esac
DIR="${SELFTEST_DIR:-$(mktemp -d)}/demo"
rm -rf "$DIR"
mkdir -p "$(dirname "$DIR")"
cp -r "$HERE/template" "$DIR"
cd "$DIR"
echo "demo film in $DIR"

echo "-- voice"
python make_voice.py | tail -1
echo "-- render"
QUALITY="$QUALITY" ./render.sh
echo "-- contact sheets"
mapfile -t SCENES < <(grep -v '^[[:space:]]*#' scenes.txt | grep -v '^[[:space:]]*$' | cut -d: -f2)
for scene in "${SCENES[@]}"; do
  python tools/contact_sheet.py "$scene" --quality "$SUB" < /dev/null
done
echo "-- speech check"
python tools/asr_check.py > asr.txt
grep "median word error rate" asr.txt
echo "-- sync and sound"
python tools/av_check.py film.mp4 --quality "$SUB" | tee av.txt

echo "-- results"
rc=0
python - << 'EOF' || rc=$?
import json
import re
import statistics
import sys
from pathlib import Path

av = Path("av.txt").read_text()
ok = []


def check(name, passed, value, target):
    ok.append(passed)
    print(f"{'PASS' if passed else 'FAIL'}  {name}: {value}   (target: {target})")


def number(pattern):
    m = re.search(pattern, av)
    return float(m.group(1)) if m else float("nan")


warnings = [w for f in sorted(Path("timeline").glob("*.json"))
            for b in json.loads(f.read_text())["beats"] for w in b.get("warnings", [])]
check("layout warnings", not warnings, len(warnings), "0")
wer = statistics.median(r["wer"] for r in json.loads(Path("asr_report.json").read_text()))
check("speech check, median word error rate", wer <= 0.1, wer, "about 0, at most 0.1")
med = number(r"median deviation ([\d.]+) s")
check("sync, median deviation of the clip starts", med <= 0.15, f"{med} s", "about 0.05 s, at most 0.15 s")
off = number(r"more than 0\.3 s: (\d+)")
check("sync, clips off by more than 0.3 s", off == 0, int(off) if off == off else "missing", "0")
check("silences over 4 s", "silences over 4 s: none" in av, "none" if "over 4 s: none" in av else "some", "none")
lufs = number(r"integrated loudness: \['(-?[\d.]+)'\]")
check("integrated loudness", -17.5 <= lufs <= -14.5, f"{lufs} LUFS", "-16 LUFS, within 1.5")
peak = number(r"true peak: \['(-?[\d.]+)'\]")
check("true peak", peak <= -0.5, f"{peak} dBFS", "about -1.5 dBFS, at most -0.5")
film, scenes = number(r"film ([\d.]+) s,"), number(r"sum of scenes ([\d.]+) s")
check("film duration against the sum of the scenes", abs(film - scenes) <= 0.3, f"{film} s, {scenes} s", "equal")
for stream in ("codec_name=h264", "codec_name=aac", "codec_name=mov_text", "language=eng"):
    check(f"stream {stream}", stream in av, "present" if stream in av else "missing", "present")
print("\nself-test", "PASSED" if all(ok) else "FAILED")
sys.exit(0 if all(ok) else 1)
EOF
echo "look at the film and the contact sheets: $DIR/film.mp4 and $DIR/sheets/"
exit $rc
