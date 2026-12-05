# Lecture 4 explained in a film: duality (Manim)

A narrated, animated walk through Lecture 4 of *Optimal Transport for Machine Learning*, in two parts:
duality, c-transforms, Brenier's theorem, semi-discrete transport, the W₁ distance and Wasserstein GANs.
It assumes only school mathematics. The results of the earlier lectures that it needs (discrete
distributions, transport plans, the cost matrix, couplings, W₂ for two bells, monotone plans on the line)
are recalled with a picture where they are first used. Every idea is shown before it is named, every
section has a numbered heading, every chapter opens with a title card and ends with a short recap. Made
with [Manim Community](https://www.manim.community/), following
[`video_creation/INSTRUCTIONS.md`](../../../video_creation/INSTRUCTIONS.md).

| Part | Film | Length | Size |
|---|---|---|---|
| 1 · Prices that certify a plan | [`lecture04_part1_duality.mp4`](lecture04_part1_duality.mp4) | 37:25 | 63 MB |
| 2 · What duality gives | [`lecture04_part2_what_duality_gives.mp4`](lecture04_part2_what_duality_gives.mp4) | 30:53 | 60 MB |

Both films are 1080p30 H.264, with a narrated voice (mono AAC, −16 LUFS) and English subtitles as a soft
track. The same subtitles are in `lecture04_part1_duality.srt` and `lecture04_part2_what_duality_gives.srt`.

## Chapters

Start times are the sums of the scene durations (ffprobe), as printed by `python tools/chapters.py
scenes_part1.txt` (and `scenes_part2.txt`).

### Part 1 · Prices that certify a plan

| Starts at | Chapter | Sections | Scene |
|---|---|---|---|
| 0:00 | Introduction |  | Introduction: how to check that a plan is the cheapest |
| 1:33 | 1 · The transport problem, recalled | 1.1 | The transport problem, recalled (the shipping example: 4.4) |
| 4:35 | 2 · Prices: the dual problem | 2.1 | A shipping company's prices: the dual problem |
| 7:34 | 2 · Prices: the dual problem | 2.2 | Weak duality: a bill never exceeds a cost |
| 10:02 | 2 · Prices: the dual problem | 2.3 | Strong duality, and where the dual comes from |
| 13:01 | 2 · Prices: the dual problem | 2.4 | Complementary slackness; improving a plan around a cycle |
| 17:11 | 2 · Prices: the dual problem | 2.5 | What prices mean: shifts and marginal costs |
| 20:24 | 3 · Duality for distributions | 3.1–3.3 | Duality for distributions (the running example: 1/9) |
| 24:58 | 3 · Duality for distributions | 3.4 | The slack landscape; two bells |
| 27:54 | 4 · c-transforms: the best answer | 4.1–4.2 | c-transforms: the best answer to a price list |
| 30:15 | 4 · c-transforms: the best answer | 4.3 | One potential is enough: the semi-dual |
| 30:51 | 4 · c-transforms: the best answer | 4.4 | Rules of c-transforms (exercise 3) |
| 33:08 | 4 · c-transforms: the best answer | 4.5 | Alternating best answers can stall |
| 34:50 | 4 · c-transforms: the best answer | 4.6 | c-transforms are as regular as the cost |
| 36:42 | Summary |  | Summary of part 1 |

### Part 2 · What duality gives

| Starts at | Chapter | Sections | Scene |
|---|---|---|---|
| 0:00 | Introduction |  | Introduction to part 2: what duality gives |
| 1:19 | 5 · Brenier's theorem | 5.1–5.3 | Brenier's theorem: the optimal plan is a gradient map |
| 2:49 | 5 · Brenier's theorem | 5.4 | Rewriting the dual for the squared distance |
| 4:21 | 5 · Brenier's theorem | 5.5 | The Legendre transform |
| 6:59 | 5 · Brenier's theorem | 5.6–5.7 | Why Brenier's theorem holds; a counterexample |
| 10:02 | 6 · Semi-discrete transport | 6.1–6.2 | Transport onto finitely many points: Laguerre cells |
| 12:02 | 6 · Semi-discrete transport | 6.3–6.4 | Finding the prices by gradient ascent |
| 15:32 | 6 · Semi-discrete transport | 6.5 | Quantization and Lloyd's algorithm |
| 18:11 | 7 · The W1 distance | 7.1 | The W1 distance and its dual (Kantorovich–Rubinstein) |
| 20:20 | 7 · The W1 distance | 7.2 | W1 against total variation (exercises 1 and 2) |
| 23:43 | 8 · Generative models and Wasserstein GANs | 8.1–8.2 | Generative models: why Jensen–Shannon fails |
| 26:23 | 8 · Generative models and Wasserstein GANs | 8.3 | Wasserstein GANs: the critic is a potential |
| 29:42 | Summary |  | Summary of the lecture |

## Sources, audience and conventions

- **Content.**
  - The handwritten notes of the lecture (21 October 2026, `../../OT_notes_manuscrites_annotees.pdf`,
    pages 50–58). They fix what is taught and in which order.
  - The course book *Optimal Transport for Machine Learners* (`../../ressources/OT4ML.pdf`): §5.1–5.2
    (Prop. 5.2 discrete duality, Prop. 5.3 complementary slackness, Prop. 5.5 Kantorovich duality,
    c-transforms), Prop. 5.12 (Brenier), §6.3–6.5 (Laguerre cells, Prop. 6.9 gradient, quantization,
    Kantorovich–Rubinstein), §7.1 (total variation) and §7.4 (GANs, Remark 7.26).
  - The exercise sheet *Wasserstein Distances and duality*: all three exercises are solved in the film
    (§4.4 and §7.2).
  - The study deck `../../slides/Lecture04_Duality.tex` and the study guide (Lesson 4), for the running
    examples.

  The narration keeps apart what the book proves ("the course book proves", "Proposition 5.2") and what
  was computed for this film ("one can check", "in this toy").
- **Numbers.** Every number on screen and in the voice is computed by `data/compute.py`, which writes
  `data/l4.json` and the `.npz` files that the scenes read. Examples:
  - shipping example (3 warehouses, 3 shops): cheapest cost 4.4;
  - price lists: bills 3.6 (admissible), 4.9 (not admissible) and 4.4 (the best);
  - a colleague's plan: cost 4.6, a slack of −2, and a cycle that saves 0.2;
  - prices as rates: slope −2, then −4 and +1 beyond the kinks;
  - running example, uniform on [0, 1] → ⅓ at 0 and ⅔ at 1: cost 1/9;
  - two bells N(0, 1) → N(1, 2²): bill = cost = 2;
  - 2-D gradient ascent on five depots: transport cost 0.0511 after 80 steps;
  - the Lloyd trap: 0.167 against 0.354;
  - exercise 2: W₁ = 0.7, between 0.3 and 0.9;
  - toy WGAN: W₁ falls from 2.53 to 0.16 in six steps.
- **Audience.** An intelligent newcomer who knows school mathematics: sums, derivatives and integrals, the
  line and the plane, the bell curve, averages.
- **Conventions.**
  - English. Prices f (source, loading) and g (target, unloading), admissible when f(x) + g(y) ≤ c(x, y);
    the bill is ⟨f, a⟩ + ⟨g, b⟩, or ∫f dα + ∫g dβ. Semi-discrete prices are a vector v, as in the
    lecture.
  - Quadratic cost |x − y|² with no ½. The Brenier potential is φ = (|x|² − f)/2, so that admissibility
    reads φ(x) + ψ(y) ≥ ⟨x, y⟩ and ψ = φ*. The lecture writes the cost as −⟨x, y⟩; this is the same up to
    terms that do not depend on the plan.
- **Colours.** One meaning each, for the whole film:
  - orange: the source (warehouses, α, generated samples) and its prices f;
  - blue: the target (shops, β, data) and its prices g;
  - green: plans, used routes, contacts (zero slack);
  - purple: one potential doing the whole job (φ, the 1-Lipschitz f, the critic);
  - grey: costs and the slack (dark where the slack is zero);
  - red: violations only;
  - yellow: highlights and results.

## Files

| File | Content |
|---|---|
| `narration.py` | the script: 28 scenes, 261 beats, one line per beat, keyed by name; `TTS_FIX` respells words for the speech engine only |
| `design.md`, `storyboard.md` | the learning design (end state, concept inventory, vocabulary, colours) and the picture of every beat (`tools/make_storyboard.py`) |
| `data/compute.py` | computes every number and data set of the film (`data/l4.json`, `data/*.npz`) |
| `make_voice.py` | speaks every line with Kokoro-82M (offline), writes `voice/*.wav` and `voice/durations.json` |
| `common.py` | colours, text helpers, plots, `RScene` (`say(key)` starts a clip; the layout check runs at every beat) |
| `l4lib.py` | drawings shared by the scenes: the shipping network, 3 × 3 tables, recap boxes, the slack shade, `upto` (wait for a phrase of the narration) |
| `scenes_part1a.py` | S00–S06: introduction, the transport problem, prices, weak and strong duality, complementary slackness, rates |
| `scenes_part1b.py` | S07–S14: distributions, the slack landscape, c-transforms, the semi-dual, exercise 3, alternating answers, regularity, summary |
| `scenes_part2a.py` | S15–S20: Brenier's theorem, the Legendre transform, the proof, a counterexample, semi-discrete transport |
| `scenes_part2b.py` | S21–S27: gradient ascent, quantization, W₁, total variation, generative models, WGANs, summary |
| `scenes_part1.txt`, `scenes_part2.txt`, `scenes.txt` | the order of the scenes of each part (and of the whole film) |
| `make_srt.py` | subtitles from the script and the beat times each scene logs in `timeline/` |
| `render.sh` | renders the scenes in parallel and joins them with the narration and the subtitles |
| `tools/` | `contact_sheet.py` (one frame per beat), `asr_check.py` (speech check), `av_check.py` (sync, silences, loudness, streams), `chapters.py` (the tables above) |

## Re-render

From this folder, with the shared environment of `video_creation/`:

```bash
source ../../../video_creation/env.sh     # Python venv with manim, kokoro-onnx, faster-whisper
python data/compute.py                    # only if the data change
python make_voice.py                      # only the lines whose text changed are spoken again
SCENES_FILE=scenes_part1.txt OUT=lecture04_part1_duality.mp4 \
  TITLE="Lecture 4, part 1: Duality - prices that certify a plan" ./render.sh
SCENES_FILE=scenes_part2.txt OUT=lecture04_part2_what_duality_gives.mp4 \
  TITLE="Lecture 4, part 2: Duality - what duality gives" ./render.sh
```

To change one sentence:

1. Edit its line in `narration.py`. Keep the phrases that the scene times its animations on:
   `upto(self, key, "…")` (part 1) and `at("…")` (S15–S20) stop with an error if their phrase disappears;
   `cue("…")` (S21–S27) prints `[cue] … not in the narration` and does not wait.
2. Run `python make_voice.py`, then `python tools/asr_check.py KEY` to hear it back through Whisper.
3. Preview the scene: `manim -ql --disable_caching --media_dir media/S05_Slackness scenes_part1a.py
   S05_Slackness`, then `python tools/contact_sheet.py S05_Slackness --quality 480p15`.
4. Re-render that scene only and join the part again:
   `ONLY="S05_Slackness" SCENES_FILE=scenes_part1.txt OUT=lecture04_part1_duality.mp4 ./render.sh`.
5. Check it with `python tools/av_check.py lecture04_part1_duality.mp4 --scenes scenes_part1.txt`, and
   update the chapter times with `python tools/chapters.py scenes_part1.txt`.

`render.sh` renders with `--disable_caching`, because manim's cache shifts its clock and would put the
narration in the wrong place. It gives each scene its own media folder, so parallel renders do not share a
LaTeX cache. Without `voice/`, the scenes still render, silent, with reading pauses instead.

## Checks (final render)

| Check | Part 1 | Part 2 | Target |
|---|---|---|---|
| Layout warnings (text overlap, text at the frame edge), every beat | 0 | 0 | 0 |
| Narration clips checked for sync (`tools/av_check.py`; the clip at 0:00 has no silence before it) | 144 of 145 | 115 of 116 | all |
| Median sync deviation | 0.05 s | 0.05 s | about 0.05 s |
| Clips off by more than 0.3 s | 0 | 0 | 0 |
| Silences over 4 s | none | none | none |
| Integrated loudness | −16.9 LUFS | −16.7 LUFS | −16 LUFS |
| True peak | −1.8 dBFS | −1.8 dBFS | up to about −1 dBFS |
| Length (film / sum of scenes) | 2245.1 s / 2245.1 s | 1853.1 s / 1853.1 s | equal |
| Subtitles | 589 | 490 | |
| Streams | h264 1920×1080 30 fps, AAC mono 48 kHz, mov_text (eng) | same | |

- **Speech check** (`tools/asr_check.py`, all 261 clips transcribed by Whisper and compared with the script):
  median word error rate 0.017, mean 0.037. The largest, 0.35 (`pr_bill`, `sd_regroup`) and 0.31
  (`gr_running`), come from how Whisper writes symbols and fractions, not from the voice: it writes
  "f i" as "EFFI", "P i j" as "Pij", "one third" as "1 3rd" and "one half" as "1 1/2".
- **Joins.** Frames 0.4 s before and after each of the 26 scene boundaries were looked at: every scene
  fades out fully and the next opens on its chapter card or section heading.
- **Contact sheets.** Every beat of every scene was looked at (one frame per beat): in the 480p previews,
  and for part 1 again in the 1080p render. Crowded frames were opened at full size and fixed, and the fixed
  scenes were checked again at 1080p.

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

- The voice is synthetic. Symbols are read letter by letter ("f i", "P i j", "W one"), and names are
  respelled for it (Kantorovich, Brenier, Legendre, Laguerre, Wasserstein, Lipschitz); it still reads some
  of them unusually.
- Subtitle timing is spread over each clip, not aligned word by word.
- Some pictures are illustrations, not data:
  - the kinks and jumps of the convex function in §5.6;
  - the noise, data and generator sketches of chapter 8;
  - the landscape picture of §6.4 (drawn by the scene; its 16 colours are found by k-means in the scene).
- Some examples were chosen for this film: the colleague's plan of §2.4, the five depots and their shares
  in §6.3 (shown at steps 0, 40 and 80), the 2 × 1 rectangle of the Lloyd trap, and the 30 + 30 points of
  the toy WGAN.
- Some statements are quoted without a full proof, and the film says so where they occur: strong duality
  (Prop. 5.2 and 5.5), the compactness theorem behind the existence of best prices, the zero volume of the
  kinks of a convex function, and the gradient penalty of WGANs.
- Not covered: the study guide's extra lessons on φ-divergences beyond KL and Jensen–Shannon, MMD, and
  mixtures of Gaussians. They are not in the handwritten lecture.
