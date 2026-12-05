# Box or Simplex? — the project explained in a video (Manim)

A narrated, animated walk through the project, from the ground up: no background is assumed, every
idea (vectors, the vision model, dictionaries, weighted averages, polytopes, Minkowski sums, archetypal
analysis) is introduced with a picture before it is used, and then the paper and the five contributions
are explained one step at a time. Written with [Manim Community](https://www.manim.community/).

Video: [`box_or_simplex.mp4`](box_or_simplex.mp4) (1080p30, 51 min 37 s, 95 MB, narrated, English
subtitles as a soft track; the same subtitles in [`box_or_simplex.srt`](box_or_simplex.srt)).

Chapters:

| Starts at | Part | Scene |
|---|---|---|
| 0:00 |  | Introduction: the paper, the question, the plan |
| 1:01 | Background | Vectors: lists of numbers as points |
| 2:13 | Background | Where the vectors come from: DINOv2 and its tokens |
| 3:50 | Background | The linear representation hypothesis |
| 5:02 | Background | Finding the directions: dictionary learning |
| 7:10 | Geometry | Weighted averages, simplices, convex hulls |
| 8:29 | Geometry | Adding shapes: the Minkowski sum |
| 9:18 | Geometry | Archetypal analysis |
| 10:05 | The paper | The Minkowski representation hypothesis |
| 11:38 | The paper | The attention argument and the three signatures |
| 14:24 | The paper | The project: questions and method (null models) |
| 16:01 | Contribution 1 | Reading the definition carefully |
| 19:30 | Contribution 1 | A bounded linear feature is a tile |
| 21:08 | Contribution 1 | Three archetypes: a box or a simplex |
| 22:45 | Contribution 1 | One set, two hypotheses: the hexagon |
| 24:51 | Contribution 1 | Same set, different data: two point clouds |
| 27:17 | Contribution 2 | The attention argument: rebuilt polytopes, rank, spread attention |
| 29:22 | Contribution 2 | A token is not an attention output; are heads the tiles? |
| 31:00 | Contribution 2 | The last step: layer normalisation |
| 34:20 | Contribution 3 | Chords, against null models |
| 36:36 | Contribution 3 | Archetypal analysis in its sandwich |
| 39:23 | Contribution 3 | Blocks in the co-activation matrix |
| 42:58 | Contribution 4 | Identifiability: the gap in the proof, a counterexample |
| 46:45 | Contribution 5 | Position: an additive structure we can observe |
| 49:49 |  | Putting it together |

All numbers on screen come from the project's result files in `../code/results` (read when the scenes
render) or from the report; the paper's own numbers are said to be the paper's. The two paper figures
(`arh_empirical.jpg`, `minko_hyp_left.png`) are from Fel, Wang et al., *Into the Rabbit Hull* (ICLR 2026),
CC BY 4.0, credited on screen.

## Files

| File | Content |
|---|---|
| `narration.py` | the script: 25 scenes, 258 beats, one line per beat, keyed by name; `TTS_FIX` respells words for the speech engine only |
| `make_voice.py` | speaks every line with Kokoro-82M (offline), writes `voice/*.wav` and `voice/durations.json` |
| `common.py` | colours, text helpers, `RScene` (`say(key)` starts a clip and holds the picture until it ends) |
| `scenes_1_background.py` | S00–S07: introduction, vectors, DINOv2, the linear hypothesis, dictionaries, weighted averages, Minkowski sums, archetypal analysis |
| `scenes_2_paper.py` | S08–S10: the Minkowski hypothesis, the paper's arguments and evidence, the method |
| `scenes_3_c1.py` | S11–S14b: contribution 1, box or simplex, the hexagon and its two point clouds |
| `scenes_4_c2.py` | S15–S17: contribution 2, the attention argument and layer normalisation |
| `scenes_5_c3.py` | S18–S20: contribution 3, chords, sandwich lemma, blocks |
| `scenes_6_c45.py` | S21–S23: contribution 4 (identifiability), contribution 5 (position), conclusion |
| `make_srt.py` | subtitles from the script and the beat times each scene logs in `timeline/` |
| `render.sh` | renders the scenes in parallel and joins them with the narration and the subtitles |

## Voice-over

The voice is [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M) (open weights, Apache-2.0), voice
`af_heart` at speed 1.05, run offline through `kokoro-onnx`.

```bash
pip install kokoro-onnx soundfile
# model files (~350 MB): kokoro-v1.0.onnx and voices-v1.0.bin, e.g. from
# https://huggingface.co/fastrtc/kokoro-onnx, into ./models (or point KOKORO_DIR at them)
python make_voice.py          # writes voice/*.wav and voice/durations.json (only changed lines)
```

Without `voice/` the scenes still render, silent, with reading pauses instead.

## Render

```bash
pip install manim numpy scipy  # also needs LaTeX (latex, dvisvgm), ffmpeg and the Inter font
./render.sh                    # 1080p30 -> box_or_simplex.mp4 and box_or_simplex.srt
QUALITY=l ./render.sh          # quick 480p15 preview
ONLY="S12_Nested" ./render.sh  # re-render one scene, then join everything again
```

`render.sh` renders with `--disable_caching` (manim's cache shifts its clock for reused animations,
which would put the narration in the wrong place) and gives each scene its own media folder, so that
parallel renders do not share a LaTeX cache. For a single scene:
`manim -ql --disable_caching scenes_3_c1.py S12_Nested`.
