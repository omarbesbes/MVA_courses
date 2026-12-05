#!/usr/bin/env bash
# Render the scenes listed in scenes.txt (in parallel), then join them into $OUT with the narration
# (loudness-normalised) and English subtitles (soft track in the mp4, and $OUT with .srt next to it).
#   ./render.sh                     -> 1080p30, the final film
#   QUALITY=l ./render.sh           -> quick 480p15 preview
#   ONLY="S03_X S07_Y" ./render.sh  -> re-render these scenes only, then join everything again
#   SKIP_RENDER=1 ./render.sh       -> only join the scenes already rendered
#   SCENES_FILE=scenes_part1.txt OUT=part1.mp4 ./render.sh   -> one part of the film (this film has two)
# Needs: manim, LaTeX (latex + dvisvgm), ffmpeg, the font of common.py; voice/ from make_voice.py.
set -euo pipefail
cd "$(dirname "$0")"

QUALITY="${QUALITY:-h}"
MANIM="${MANIM:-manim}"
MEDIA="${MEDIA:-media}"
OUT="${OUT:-film.mp4}"
TITLE="${TITLE:-Explainer}"
mkdir -p "$MEDIA"
MEDIA="$(cd "$MEDIA" && pwd)"
[ -f voice/durations.json ] || echo "warning: no voice/durations.json: scenes render silent (run make_voice.py)"
SCENES_FILE="${SCENES_FILE:-scenes.txt}"
mapfile -t SCENES < <(grep -v '^[[:space:]]*#' "$SCENES_FILE" | grep -v '^[[:space:]]*$')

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
  # layout warnings found while rendering (text overlaps, text at the frame edge): look at each one
  W=$(cat "$MEDIA"/log_*.txt 2>/dev/null | grep -ho "\[layout\].*" | sort -u || true)
  if [ -n "$W" ]; then echo "layout warnings:"; echo "$W"; fi
fi

LIST="$MEDIA/concat_$(basename "${OUT%.mp4}").txt"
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

# Each scene's audio track ends with its last clip, a little before its video. Pad every track to its
# video length before joining, or the voice drifts ahead of the picture, scene after scene.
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
# one video encode for the whole film: flat colours and text compress very well with -tune animation
ffmpeg -v error -y -f concat -safe 0 -i "$LIST" "${INPUTS[@]}" -i "${OUT%.mp4}.srt" \
  -filter_complex "$FILTER" -map 0:v -map "[a]" -map "$SRT_IDX:s" \
  -c:v libx264 -preset slow -tune animation -crf "${CRF:-24}" -pix_fmt yuv420p \
  -ac 1 -ar 48000 -c:a aac -b:a 96k \
  -c:s mov_text -metadata:s:s:0 language=eng -metadata title="$TITLE" \
  -movflags +faststart "$OUT"
ffprobe -v error -show_entries format=duration,size -of default=nw=1 "$OUT"
