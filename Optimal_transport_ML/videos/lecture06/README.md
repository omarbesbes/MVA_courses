# Lecture 6 explained in a film: dynamic optimal transport, flow matching (Manim)

A narrated, animated walk through Lecture 6 of *Optimal Transport for Machine Learning*, in two parts.
It assumes only school mathematics. The results of the earlier lectures that it needs (distributions,
transport maps, W₂, McCann's interpolation, Kantorovich potentials, Brenier's theorem) are recalled with a
picture where they are first used. Every idea is shown before it is named, and every chapter ends with a
short recap. Made with [Manim Community](https://www.manim.community/), following
[`video_creation/INSTRUCTIONS.md`](../../../video_creation/INSTRUCTIONS.md).

| Part | Film | Length | Size |
|---|---|---|---|
| 1 · Dynamic optimal transport | [`lecture06_part1_dynamic_ot.mp4`](lecture06_part1_dynamic_ot.mp4) | 29:57 | 49 MB |
| 2 · Flow matching and diffusion models | [`lecture06_part2_flow_matching.mp4`](lecture06_part2_flow_matching.mp4) | 33:38 | 67 MB |

Both films are 1080p30 H.264, with a narrated voice (mono AAC, −16 LUFS) and English subtitles as a soft
track. The same subtitles are in `lecture06_part1_dynamic_ot.srt` and `lecture06_part2_flow_matching.srt`.

## Chapters

Start times are the sums of the scene durations (ffprobe), as printed by `python tools/chapters.py
scenes_part1.txt` (and `scenes_part2.txt`).

### Part 1 · Dynamic optimal transport

| Starts at | Section | Scene |
|---|---|---|
| 0:00 | Introduction | Introduction: from static to dynamic optimal transport |
| 1:31 | 1 · What optimal transport says | Distributions as piles of mass |
| 3:05 | 1 · What optimal transport says | Maps, couplings and W₂² (the running example: 17) |
| 6:07 | 1 · What optimal transport says | McCann's interpolation, the shortest path |
| 7:44 | 2 · Moving mass | Particles and their velocity field |
| 9:50 | 2 · Moving mass | The continuity equation: mass is conserved |
| 12:39 | 2 · Moving mass | Many velocities move the same densities; gradients are the cheapest |
| 15:40 | 3 · The cheapest motion | One particle: action and squared distance |
| 17:15 | 3 · The cheapest motion | The Benamou–Brenier theorem |
| 18:12 | 3 · The cheapest motion | Why it holds: two inequalities |
| 19:21 | 3 · The cheapest motion | Five paths between two bells, five actions |
| 22:25 | 4 · Making it computable | Momentum makes the problem convex |
| 24:43 | 4 · Making it computable | A grid solver (Douglas–Rachford) |
| 26:17 | 4 · Making it computable | The dual: prices and the Hamilton–Jacobi inequality |
| 29:07 | Recap | Recap of part 1 |

### Part 2 · Flow matching and diffusion models

| Starts at | Section | Scene |
|---|---|---|
| 0:00 | Introduction | Introduction: generating new data |
| 0:43 | 5 · Generative models | Generative models: from noise to data |
| 2:29 | 5 · Generative models | Conditional expectation, the best guess |
| 4:39 | 6 · Flow matching | Flow matching: average the velocities of straight trips |
| 6:05 | 6 · Flow matching | Why the averaged field moves the right densities |
| 7:32 | 6 · Flow matching | Two points: the field computed exactly |
| 9:24 | 6 · Flow matching | Training and sampling |
| 11:10 | 6 · Flow matching | Is flow matching optimal transport? A chain of costs |
| 14:07 | 7 · Diffusion models | The score of a density |
| 15:05 | 7 · Diffusion models | Tweedie's formula: denoising is the score |
| 16:42 | 7 · Diffusion models | Score and velocity: one gives the other |
| 18:10 | 7 · Diffusion models | Sampling with or without noise; schedules |
| 20:21 | 8 · When is the flow map optimal? | Two questions; Brenier's test for linear maps |
| 22:17 | 8 · When is the flow map optimal? | On a line, flow matching is optimal |
| 23:08 | 8 · When is the flow map optimal? | Gaussians in the plane: the hidden rotation |
| 25:02 | 8 · When is the flow map optimal? | Changes of coordinates: flow matching follows them all, optimality does not |
| 26:35 | 8 · When is the flow map optimal? | Better couplings: optimal pairs in each batch, reflow |
| 28:24 | 8 · When is the flow map optimal? | Three points: the cells of the generated data |
| 29:58 | 9 · Going further | Schrödinger bridges: entropic optimal transport in motion |
| 31:21 | 9 · Going further | Many marginals and barycenters |
| 32:29 | Summary | Summary of the lecture |

## Sources, audience and conventions

- **Content.** The course book *Optimal Transport for Machine Learners* (`../../ressources/OT4ML.pdf`),
  §14.1–14.3 (continuity equation, Benamou–Brenier, convex form, dual, numerics, Schrödinger bridges),
  §16.1 (flow matching, Tweedie, diffusion, optimality) and §12.2 (multimarginal transport). Also the
  exercise sheet *Flow Matching and Dynamic Optimal Transport*. The narration keeps apart what the book
  proves ("the course book proves", "Prop. 16.3"), what the sheet asks ("exercise 3 of the sheet") and what
  was computed for this film ("one can check": the cost chain, the reflow fixed point, the three-point cells).
- **Numbers.** Every number on screen and in the voice is computed by `data/compute.py`, which writes
  `data/l6.json` and the `.npz` files that the scenes read. Examples:
  - running example N(0, 1) → N(4, 2²): W₂² = 17; actions 17, 18.33, 25, 22.67 and 46.07; the price
    p_t(x) = (x + 4)²/(1 + t) − 16;
  - flow matching on it: action 21 − π = 17.86;
  - two points: 0.404, 0.982, 1.018;
  - tilted ellipse: 0.901 against 0.771;
  - shear: 1.0 against 0.754;
  - three points: 5.7% of the mass elsewhere, +0.7% cost.
- **Audience.** An intelligent newcomer who knows school mathematics: derivatives and integrals, vectors and
  the dot product, the bell curve, averages.
- **Conventions.**
  - English. Noise at t = 0, data at t = 1, as in the sheet.
  - The action has no ½, as in the book, so its minimum is W₂².
  - Time derivatives are written d/dt or with a dot; the prime is used only for φ′.
- **Colours.** One meaning each, for the whole film:
  - orange: noise, start;
  - blue: data, target;
  - green: motion, the flow;
  - purple: optimal;
  - grey: training pairs;
  - pink: score;
  - red: wasteful, wrong;
  - yellow: highlight.

## Files

| File | Content |
|---|---|
| `narration.py` | the script: 36 scenes, 287 beats, one line per beat, keyed by name; `TTS_FIX` respells words for the speech engine only |
| `design.md`, `storyboard.md` | the learning design (end state, concept inventory, vocabulary, colours) and the picture of every beat (`tools/make_storyboard.py`) |
| `data/compute.py` | computes every number and data set of the film (`data/l6.json`, `data/*.npz`) |
| `make_voice.py` | speaks every line with Kokoro-82M (offline), writes `voice/*.wav` and `voice/durations.json` |
| `common.py` | colours, text helpers, plots, `RScene` (`say(key)` starts a clip; the layout check runs at every beat) |
| `scenes_part1.py` | S00–S14: part 1, dynamic optimal transport |
| `scenes_part2a.py` | S15–S21: generative models, conditional expectation, flow matching, two points, training |
| `scenes_part2b.py` | S22–S28: the cost chain, score, Tweedie, sampling, Brenier's test, the line |
| `scenes_part2c.py` | S29–S35: Gaussians, symmetry, couplings, three points, Schrödinger bridges, multimarginal, summary |
| `scenes_part1.txt`, `scenes_part2.txt`, `scenes.txt` | the order of the scenes of each part (and of the whole film) |
| `make_srt.py` | subtitles from the script and the beat times each scene logs in `timeline/` |
| `render.sh` | renders the scenes in parallel and joins them with the narration and the subtitles |
| `tools/` | `contact_sheet.py` (one frame per beat), `asr_check.py` (speech check), `av_check.py` (sync, silences, loudness, streams), `chapters.py` (the tables above) |

## Re-render

From this folder, with the shared environment of `video_creation/`:

```bash
source ../../../video_creation/env.sh     # Python venv with manim, kokoro-onnx, faster-whisper
python data/compute.py                    # only if the data change (about a minute)
python make_voice.py                      # only the lines whose text changed are spoken again
SCENES_FILE=scenes_part1.txt OUT=lecture06_part1_dynamic_ot.mp4 \
  TITLE="Lecture 6, part 1: dynamic optimal transport" ./render.sh
SCENES_FILE=scenes_part2.txt OUT=lecture06_part2_flow_matching.mp4 \
  TITLE="Lecture 6, part 2: flow matching and diffusion models" ./render.sh
```

To change one sentence:

1. Edit its line in `narration.py`. Keep the phrases that the scene times its animations on: part 2's
   `cue("…")` calls print `[cue] … not found` if a phrase disappears.
2. Run `python make_voice.py`.
3. Preview the scene: `manim -ql --disable_caching --media_dir media/S07_OneParticle scenes_part1.py
   S07_OneParticle`, then `python tools/contact_sheet.py S07_OneParticle --quality 480p15`.
4. Re-render that scene only and join the part again:
   `ONLY="S07_OneParticle" SCENES_FILE=scenes_part1.txt OUT=lecture06_part1_dynamic_ot.mp4 ./render.sh`.
5. Check it with `python tools/av_check.py lecture06_part1_dynamic_ot.mp4 --scenes scenes_part1.txt`, and
   update the chapter times with `python tools/chapters.py scenes_part1.txt`.

`render.sh` renders with `--disable_caching`, because manim's cache shifts its clock and would put the
narration in the wrong place. It gives each scene its own media folder, so parallel renders do not share a
LaTeX cache. Without `voice/`, the scenes still render, silent, with reading pauses instead.

## Checks (final render)

| Check | Part 1 | Part 2 | Target |
|---|---|---|---|
| Layout warnings (text overlap, text at the frame edge), every beat | 0 | 0 | 0 |
| Narration clips checked for sync (`tools/av_check.py`) | 131 | 154 | all |
| Median sync deviation | 0.05 s | 0.05 s | about 0.05 s |
| Clips off by more than 0.3 s | 0 | 0 | 0 |
| Silences over 4 s | none | none | none |
| Integrated loudness | −16.7 LUFS | −16.8 LUFS | −16 LUFS |
| True peak | −1.0 dBFS | −1.7 dBFS | up to about −1 dBFS |
| Length (film / sum of scenes) | 1796.6 s / 1796.5 s | 2018.4 s / 2018.3 s | equal |
| Subtitles | 503 | 547 | |
| Streams | h264 1920×1080 30 fps, AAC mono 48 kHz, mov_text (eng) | same | |

- **Speech check** (`tools/asr_check.py`, all 287 clips transcribed by Whisper and compared with the script):
  median word error rate 0.0. The largest, 0.14 (`mm_bar`), is "barycenter", which the voice says as
  "barry-center" and Whisper writes as "Berry Center". The others under 0.10 are spellings ("coursebook",
  "Kix", "Tweety", "Benemu-Brenier").
- **Joins.** Frames 0.4 s before and after each scene boundary were looked at: every scene fades out fully
  and the next opens on its section heading.
- **Contact sheets.** Every beat of every scene was looked at (one frame per beat) before the final render.
- Part 1 was joined with a true-peak target of −1.5 dBFS. `render.sh` now aims at −2.5 dBFS, because part 2
  came out at −0.2 dBFS with the old target; a new join of part 1 will come out a little lower.

## Credits

- **Voice.** [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M) (open weights, Apache-2.0), voice
  `af_heart` at speed 1.05, run offline through `kokoro-onnx`.
- **Speech check.** [faster-whisper](https://github.com/SYSTRAN/faster-whisper) (MIT), with the Whisper
  `small.en` model (MIT).
- **Animation.** [Manim Community](https://www.manim.community/) (MIT); font Inter (SIL Open Font License).
- **Figures.** None is reproduced. Every picture is drawn by the scenes from the data of `data/compute.py`,
  or as an illustration.
- **Content.** The lecture of the course *Optimal Transport for Machine Learning* (MVA / IASD 2026–2027), its
  course book and its exercise sheet.

## Limitations

- The voice is synthetic. Names are respelled for it (Benamou, Brenier, Schrödinger, Wasserstein,
  barycenter); it still reads some of them unusually.
- Subtitle timing is spread over each clip, not aligned word by word.
- A few illustrations are drawn by hand rather than computed:
  - the digit images and the regression cloud of chapter 5;
  - the bells of the barycenter;
  - the distributions of the Schrödinger bridge scene.
- Some statements are quoted from the course book without proof in the film (the Benamou–Brenier theorem,
  the dual, Prop. 16.3, Prop. 16.8, schedule invariance). The film says so where they occur.
