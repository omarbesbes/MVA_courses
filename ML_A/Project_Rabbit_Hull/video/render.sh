#!/usr/bin/env bash
# Render the 25 scenes of "Box or Simplex?" (in parallel), then join them into box_or_simplex.mp4
# with the narration (loudness-normalised) and English subtitles (also written to box_or_simplex.srt).
# Needs: manim (CE >= 0.18), numpy, a LaTeX install (latex + dvisvgm), ffmpeg, the Inter font,
#        and the project's results in ../code/results.
# Narration: run make_voice.py first (writes voice/); without it the scenes render silent.
#   ./render.sh               -> 1080p30
#   QUALITY=l ./render.sh     -> quick 480p15 preview
#   SKIP_RENDER=1 ./render.sh -> only join the scenes already rendered in $MEDIA
#   ONLY="S12_Nested S13_Budget" ./render.sh -> re-render these scenes, then join everything
set -euo pipefail
cd "$(dirname "$0")"

QUALITY="${QUALITY:-h}"
MANIM="${MANIM:-manim}"
MEDIA="${MEDIA:-media}"
OUT="${OUT:-box_or_simplex.mp4}"
mkdir -p "$MEDIA"
MEDIA="$(cd "$MEDIA" && pwd)"
[ -f voice/durations.json ] || echo "warning: no voice/durations.json, rendering without narration (run make_voice.py)"

# scene -> source file, in film order
SCENES=(
  scenes_1_background:S00_Intro scenes_1_background:S01_Vectors scenes_1_background:S02_Model
  scenes_1_background:S03_Linear scenes_1_background:S04_Dictionary scenes_1_background:S05_Convex
  scenes_1_background:S06_Minkowski scenes_1_background:S07_AA
  scenes_2_paper:S08_MRH scenes_2_paper:S09_PaperArgs scenes_2_paper:S10_Method
  scenes_3_c1:S11_Repair scenes_3_c1:S12_Nested scenes_3_c1:S13_Budget scenes_3_c1:S14_Hexagon scenes_3_c1:S14b_Clouds
  scenes_4_c2:S15_Attention scenes_4_c2:S16_Residual scenes_4_c2:S17_LayerNorm
  scenes_5_c3:S18_Chords scenes_5_c3:S19_Sandwich scenes_5_c3:S20_Blocks
  scenes_6_c45:S21_Identifiability scenes_6_c45:S22_Position scenes_6_c45:S23_Conclusion
)

case "$QUALITY" in
  l) FLAGS="-ql"; SUB=480p15 ;;
  m) FLAGS="-qm"; SUB=720p30 ;;
  h) FLAGS="-qh --frame_rate 30"; SUB=1080p30 ;;
  *) echo "QUALITY must be l, m or h"; exit 1 ;;
esac

# one media folder per scene: parallel runs must not share manim's LaTeX cache
if [ -z "${SKIP_RENDER:-}" ]; then
  TODO=()
  for e in "${SCENES[@]}"; do
    s="${e#*:}"
    if [ -z "${ONLY:-}" ] || [[ " $ONLY " == *" $s "* ]]; then TODO+=("$e"); fi
  done
  printf '%s\n' "${TODO[@]}" | xargs -P "${JOBS:-4}" -I{} sh -c '
    f="${1%%:*}"; s="${1#*:}"
    '"$MANIM $FLAGS"' --disable_caching --media_dir "'"$MEDIA"'/$s" "$f.py" "$s" > "'"$MEDIA"'/log_$s.txt" 2>&1 \
      || { echo "scene $s failed, see '"$MEDIA"'/log_$s.txt"; exit 255; }
    echo "rendered $s"' _ {}
fi

LIST="$MEDIA/concat.txt"
: > "$LIST"
VIDEOS=()
for e in "${SCENES[@]}"; do
  f="${e%%:*}"; s="${e#*:}"
  v="$MEDIA/$s/videos/$f/$SUB/$s.mp4"
  [ -f "$v" ] || { echo "missing $v"; exit 1; }
  echo "file '$v'" >> "$LIST"
  VIDEOS+=("$v")
done

python3 make_srt.py "${OUT%.mp4}.srt" "${VIDEOS[@]}"

# Each scene's audio track ends with its last clip, a little before its video. Pad every track
# to its video length before joining, or the voice drifts ahead of the picture scene after scene.
INPUTS=(); FILTER=""; LABELS=""; i=1
for v in "${VIDEOS[@]}"; do
  d=$(ffprobe -v error -select_streams v:0 -show_entries stream=duration -of csv=p=0 "$v")
  INPUTS+=(-i "$v")
  if ffprobe -v error -select_streams a -show_entries stream=index -of csv=p=0 "$v" | grep -q .; then
    FILTER+="[$i:a]aresample=48000,apad=whole_dur=$d,atrim=0:$d[a$i];"
  else
    FILTER+="anullsrc=r=48000:cl=mono,atrim=0:$d[a$i];"
  fi
  LABELS+="[a$i]"
  i=$((i + 1))
done
# loudness to -16 LUFS, then a limiter at -2 dBFS: the AAC encoder can push a sharp transient
# about 1.5 dB above the level it is given, past 0 dBFS (true peak)
FILTER+="${LABELS}concat=n=${#VIDEOS[@]}:v=0:a=1,loudnorm=I=-16:TP=-1.5:LRA=11,alimiter=limit=0.79:level=disabled:latency=true[a]"
SRT_IDX=$i
# one video encode for the whole film: still frames and text compress very well at this setting
ffmpeg -v error -y -f concat -safe 0 -i "$LIST" "${INPUTS[@]}" -i "${OUT%.mp4}.srt" \
  -filter_complex "$FILTER" -map 0:v -map "[a]" -map "$SRT_IDX:s" \
  -c:v libx264 -preset slow -tune animation -crf "${CRF:-24}" -pix_fmt yuv420p \
  -ac 1 -ar 48000 -c:a aac -b:a 96k \
  -c:s mov_text -metadata:s:s:0 language=eng -metadata title="Box or Simplex? A critical study of the Minkowski Representation Hypothesis" \
  -movflags +faststart "$OUT"
ffprobe -v error -show_entries format=duration,size -of default=nw=1 "$OUT"
