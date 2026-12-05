#!/usr/bin/env bash
# Render the six scenes in 1080p60 (in parallel) and concatenate them into optimal_transport_3min.mp4.
# Needs: manim (CE >= 0.18), scipy, a LaTeX install (latex + dvisvgm), ffmpeg, the Inter font.
# Narration: run make_voice.py first (writes voice/); without it the video renders silent.
#   ./render.sh          -> 1080p60
#   QUALITY=l ./render.sh -> quick 480p15 preview
#   SKIP_RENDER=1 ./render.sh -> only join the scenes already rendered in $MEDIA
set -euo pipefail
cd "$(dirname "$0")"

QUALITY="${QUALITY:-h}"
MANIM="${MANIM:-manim}"
MEDIA="${MEDIA:-media}"
mkdir -p "$MEDIA"
MEDIA="$(cd "$MEDIA" && pwd)"
[ -f voice/durations.json ] || echo "warning: no voice/durations.json, rendering without narration (run make_voice.py)"
SCENES=(S1_Hook S2_Monge S3_Kantorovich S4_Wasserstein S5_Sinkhorn S6_Applications)

# one media folder per scene: parallel runs must not share manim's LaTeX cache
[ -n "${SKIP_RENDER:-}" ] || printf '%s\n' "${SCENES[@]}" |
  xargs -P "${JOBS:-4}" -I{} sh -c "$MANIM -q$QUALITY --disable_caching --media_dir $MEDIA/{} ot_explainer.py {} > $MEDIA/log_{}.txt 2>&1 || { echo 'scene {} failed, see $MEDIA/log_{}.txt'; exit 255; }"

case "$QUALITY" in
  l) SUB=480p15 ;; m) SUB=720p30 ;; h) SUB=1080p60 ;; p) SUB=1440p60 ;; k) SUB=2160p60 ;;
esac

LIST="$MEDIA/concat.txt"
: > "$LIST"
for s in "${SCENES[@]}"; do
  echo "file '$MEDIA/$s/videos/ot_explainer/$SUB/$s.mp4'" >> "$LIST"
done
if [ -f voice/durations.json ]; then
  # Each scene's audio track ends with its last clip, a little before its video. Pad every track
  # to its video length before joining, or the voice drifts ahead of the picture scene after scene.
  INPUTS=(); FILTER=""; LABELS=""; i=1
  for s in "${SCENES[@]}"; do
    f="$MEDIA/$s/videos/ot_explainer/$SUB/$s.mp4"
    d=$(ffprobe -v error -select_streams v:0 -show_entries stream=duration -of csv=p=0 "$f")
    INPUTS+=(-i "$f")
    FILTER+="[$i:a]apad=whole_dur=$d,atrim=0:$d[a$i];"
    LABELS+="[a$i]"
    i=$((i + 1))
  done
  # one audio encode for the whole film, loudness-normalised for speech
  FILTER+="${LABELS}concat=n=${#SCENES[@]}:v=0:a=1,loudnorm=I=-16:TP=-1.5:LRA=11[a]"
  ffmpeg -v error -y -f concat -safe 0 -i "$LIST" "${INPUTS[@]}" -filter_complex "$FILTER" \
    -map 0:v -map "[a]" -c:v copy -ar 48000 -c:a aac -b:a 160k -movflags +faststart optimal_transport_3min.mp4
else
  ffmpeg -v error -y -f concat -safe 0 -i "$LIST" -c copy -movflags +faststart optimal_transport_3min.mp4
fi
ffprobe -v error -show_entries format=duration -of csv=p=0 optimal_transport_3min.mp4
