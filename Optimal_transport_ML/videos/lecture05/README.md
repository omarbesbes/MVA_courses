# Lecture 5 explained in a film: sliced optimal transport (Manim)

A narrated, animated walk through Lecture 5 of *Optimal Transport for Machine Learning*, in two parts:
why exact transport is a poor loss, sorting on the line, slices of a distribution, the sliced Wasserstein
distance and why it is a distance, how it compares with W, how it is computed with random directions, why its
error from samples does not depend on the dimension, and what it is used for (colour transfer, the sliced
flow, generative models). It assumes only school mathematics. The results of the earlier lectures that it
needs (a distribution as a cloud of weighted points, transport plans, W_p, monotone matching on the line, W₂
between two Gaussians) are recalled with a picture where they are first used. Every idea is shown before it
is named, every section has a numbered heading, every chapter opens with a title card and ends with a short
recap. Made with [Manim Community](https://www.manim.community/), following
[`video_creation/INSTRUCTIONS.md`](../../../video_creation/INSTRUCTIONS.md).

| Part | Film | Length | Size |
|---|---|---|---|
| 1 · The sliced distance | [`lecture05_part1_the_sliced_distance.mp4`](lecture05_part1_the_sliced_distance.mp4) | 34:56 | 57 MB |
| 2 · What slicing costs and gives | [`lecture05_part2_what_slicing_gives.mp4`](lecture05_part2_what_slicing_gives.mp4) | 32:56 | 54 MB |

Both films are 1080p30 H.264, with a narrated voice (mono AAC, −16 LUFS) and English subtitles as a soft
track. The same subtitles are in `lecture05_part1_the_sliced_distance.srt` and
`lecture05_part2_what_slicing_gives.srt`.

## Chapters

Start times are the sums of the scene durations (ffprobe), as printed by `python tools/chapters.py
scenes_part1.txt` (and `scenes_part2.txt`).

### Part 1 · The sliced distance

| Starts at | Chapter | Sections | Scene |
|---|---|---|---|
| 0:00 | Introduction |  | Introduction: transport along many lines |
| 1:52 | 1 · Why slice? The price of exact transport | 1.1 | Transport as a loss for generative models |
| 4:07 | 1 · Why slice? The price of exact transport | 1.2–1.3 | The price of exact transport; the curse of dimensionality |
| 7:08 | 1 · Why slice? The price of exact transport | 1.4 | Two ways out: smoothing, or slicing |
| 8:30 | 2 · On the line, transport is a sort | 2.1–2.4 | On the line, transport is a sort |
| 12:00 | 3 · Slicing a distribution | 3.1 | Directions and coordinates |
| 13:12 | 3 · Slicing a distribution | 3.2–3.3 | The slice of a distribution; two rules |
| 15:06 | 3 · Slicing a distribution | 3.4–3.5 | Gaussians, densities and the Radon transform |
| 18:02 | 4 · The sliced Wasserstein distance | 4.1 | The sliced Wasserstein distance |
| 19:44 | 4 · The sliced Wasserstein distance | 4.2 | An example: the cross (SW₂² ≈ 0.36, W₂² = 2) |
| 22:22 | 4 · The sliced Wasserstein distance | 4.3–4.4 | Why directions of length 1; four first computations |
| 25:41 | 5 · SW is a distance | 5.1–5.2 | SW is a distance: the triangle inequality |
| 28:45 | 5 · SW is a distance | 5.3 | Zero means equal: the Fourier transform |
| 31:33 | 5 · SW is a distance | 5.4 | A few fixed directions are not enough |
| 34:06 | Summary |  | Summary of part 1 |

### Part 2 · What slicing costs and gives

| Starts at | Chapter | Sections | Scene |
|---|---|---|---|
| 0:00 | Introduction |  | Introduction to part 2 |
| 1:18 | 6 · Comparing SW with W | 6.1 | Projecting a plan (exercise 2a) |
| 2:37 | 6 · Comparing SW with W | 6.2–6.3 | SW₂ ≤ W₂/√d, and when it is an equality |
| 4:38 | 6 · Comparing SW with W | 6.4–6.5 | The projected plan is not always best (exercise 2b); the other way round |
| 7:19 | 6 · Comparing SW with W | 6.6 | Gaussians: exercises 1 and 3 |
| 12:00 | 7 · Computing SW in practice | 7.1 | Computing SW with random directions |
| 13:24 | 7 · Computing SW in practice | 7.2 | Drawing a uniform direction |
| 15:04 | 7 · Computing SW in practice | 7.3 | Computing time and Monte Carlo error |
| 18:11 | 8 · A rate that does not depend on the dimension | 8.1–8.2 | A rate that does not depend on the dimension |
| 23:54 | 8 · A rate that does not depend on the dimension | 8.3 | The catch: shifts are diluted by √d |
| 25:43 | 9 · Slicing at work | 9.1–9.2 | Colour transfer and the sliced flow |
| 28:27 | 9 · Slicing at work | 9.3–9.4 | Generative models and max-sliced |
| 31:16 | Summary |  | Summary of the lecture |

## Sources, audience and conventions

- **Content.**
  - The lecturer's notes *Sliced Optimal Transport* (K. Nadjahi, lecture of 28 October 2026,
    `../../course material exercices and one slides/sliced_o_t_notes.pdf`). They fix what is taught and in
    which order: the slicing operator and the slice of a measure (Def. 1), the sliced distance (Def. 2,
    Remarks 1–3), SW_p is a distance (Thm. 1), SW_p^p ≤ c_{d,p} W_p^p (Prop. 1, Remark 4), Monte Carlo over
    K directions (§2, Prop. 2, Remark 5).
  - The lecturer's slides (`sliced_o_t_slides.pdf`): OT as a loss for generative models, the cost of the
    linear program, the curse of dimensionality, the Radon transform, colour transfer (Pitié et al. 2007),
    sliced GANs (Wu et al. 2019), the experiment W₂ against SW₂ on samples of N(0, I_d), the rate and the
    Monte Carlo error.
  - The exercise sheet (3 exercises): all three are solved in the film (exercise 2 in §6.1 and §6.4,
    exercises 1 and 3 in §6.6).
  - The course book *Optimal Transport for Machine Learners* (`../../ressources/OT4ML.pdf`), for what the
    notes only cite: κ_{d,2} = 1/d (Prop. 11.24), the dimension-free rate (Thm. 10.16, Remark 10.17), the
    Gaussian formula (Prop. 11.30), max-sliced (Def. 11.32), the sliced flow (§16.2).
  - The study deck `../../slides/Lecture05_Sliced.tex` and the study guide (Lesson 5), for the running
    examples.

  The narration keeps apart what the sources prove ("the notes prove", "a theorem of the course book") and
  what was computed for this film ("one can check", "in this toy"). Two slips of the sources are corrected on
  screen, with a check: the Monte Carlo bound of slide 12 lacks a square root (the error is the standard
  deviation over √K, not the variance over K; §7.3 measures it on the cross), and the second line of the
  notes' proof of the triangle inequality is an inequality, not an equality (§5.2).
- **Numbers.** Every number on screen and in the voice is computed by `data/compute.py`, which writes
  `data/l5.json`, the `.npz` files and the colour-transfer pictures that the scenes read. Examples:
  - a batch of 256 points: about 17 million operations for a general transport problem, about 2 thousand
    comparisons for a sort;
  - four orange and four blue points in the plane: W₂² = 10.44; along 30°, the projected plan costs 8.27
    and the sorted slices 8.24;
  - on the line, 0, 3, 5, 6 against 1, 2, 4, 9: of the 24 matchings, sorting is the cheapest (3, the most
    expensive costs 29);
  - the cross (±e₁ against ±e₂): along the angle φ the slice cost is 1 − |sin 2φ|, so SW₂² = 1 − 2/π ≈ 0.36
    (SW₂ ≈ 0.60), against W₂² = 2;
  - a shift of length 1: SW₂ = 1/√d, so 0.71, 0.58, 0.32 and 0.10 in dimensions 2, 3, 10 and 100;
  - exercise 1: σ = 0.5, τ = 1.5 give SW₂ = 1 in every dimension, W₂ = √d (1.73 in dimension 3, 10 in
    dimension 100);
  - exercise 3: SW₂² = 8 + 0.20 = 8.20 for two clouds of three points whose means are 4 apart;
  - Monte Carlo on the cross: three directions (0°, 30°, 60°) give 0.42 against 0.36; the slice costs have
    a standard deviation of 0.31, so the typical error with K directions is 0.31/√K (0.031 for K = 100);
  - samples of N(0, I_d), 10 to 1000 points (slide 11, recomputed): SW₂ between two samples falls with
    slope about −0.46 in dimensions 2, 10 and 50, while W₂ at 1000 points is still 2.06 in dimension 10 and
    7.59 in dimension 50 (slope −0.03);
  - shifts measured on 500 points: SW₂ = 0.72, 0.33, 0.18 in dimensions 2, 10, 50 (true 0.71, 0.32, 0.14),
    with a noise floor of about 0.11;
  - colour transfer: SW₂ between the two clouds of colours falls from 0.29 to below 0.001 in 30 rounds;
  - the sliced flow: 60 points reach the ring in 300 steps; the matching found costs 0.06 % more than the
    best one, yet 38 of the 60 points have a different partner;
  - a toy generator trained with K = 32 directions per step: the sliced loss falls from 4.9 to about 0.02 in
    200 steps.
- **Audience.** An intelligent newcomer who knows school mathematics: sums and averages, the plane and
  vectors, angles, cos and sin, the bell curve, a little probability (an average, a variance).
- **Conventions.**
  - English. The two distributions are μ (orange) and ν (blue), as in the notes and slides. A direction is a
    vector θ of length 1; the coordinate of x along θ is ⟨θ, x⟩; the slice of μ along θ is μ^θ (the notes'
    (p_θ)♯μ). W_p is the exact distance, W_p^p its cost, SW_p the sliced distance. K directions, n points,
    dimension d.
  - Quadratic cost |x − y|² for W₂, with no ½. The average over directions is the average over the uniform
    law on the sphere, as in the notes (no normalising constant in front).
- **Colours.** One meaning each, for the whole film:
  - orange: μ, its points and slices, generated samples, the moving cloud;
  - blue: ν, its points and slices, the data;
  - green: a matching or a transport plan (pairs, arrows of moved mass, flow paths);
  - purple: a direction θ, the line it spans, the circle of directions, random directions;
  - teal: sliced quantities (the cost per direction, SW and its estimates);
  - grey: exact transport (W, the cost of a plan);
  - red: counterexamples, wrong methods, errors;
  - yellow: section numbers, highlights and results.

## Files

| File | Content |
|---|---|
| `narration.py` | the script: 28 scenes, 227 beats, one line per beat, keyed by name; `TTS_FIX` respells words for the speech engine only |
| `design.md`, `storyboard.md` | the learning design (end state, concept inventory, vocabulary, colours) and the picture of every beat (`tools/make_storyboard.py`) |
| `data/compute.py` | computes every number and data set of the film (`data/l5.json`, `data/*.npz`, `data/ct_*.png`) |
| `make_voice.py` | speaks every line with Kokoro-82M (offline), writes `voice/*.wav` and `voice/durations.json` |
| `common.py` | colours, text helpers, `RScene` (`say(key)` starts a clip; the layout check runs at every beat) |
| `l5lib.py` | drawings shared by the scenes: chapter cards, recap boxes, number lines with matchings, directions and projections, profile and log plots, `upto` (wait for a phrase of the narration) |
| `scenes_part1a.py` | S00–S07: introduction, transport as a loss, the price of exact transport, two ways out, the line, directions, slices, Gaussians and the Radon transform |
| `scenes_part1b.py` | S08–S14: the sliced distance, the cross, directions of length 1, the triangle inequality, the Fourier transform, fixed directions, summary |
| `scenes_part2a.py` | S15–S21: projected plans, SW₂ ≤ W₂/√d, exercise 2, Gaussians (exercises 1 and 3), random directions, drawing a direction |
| `scenes_part2b.py` | S22–S27: computing time and error, the rate, the catch, colour transfer and the sliced flow, generative models, summary |
| `scenes_part1.txt`, `scenes_part2.txt`, `scenes.txt` | the order of the scenes of each part (and of the whole film) |
| `make_srt.py` | subtitles from the script and the beat times each scene logs in `timeline/` |
| `render.sh` | renders the scenes in parallel and joins them with the narration and the subtitles |
| `tools/` | `contact_sheet.py` (one frame per beat), `asr_check.py` (speech check), `av_check.py` (sync, silences, loudness, streams), `chapters.py` (the tables above), `make_storyboard.py` |

## Re-render

From this folder, with the shared environment of `video_creation/`:

```bash
source ../../../video_creation/env.sh     # Python venv with manim, kokoro-onnx, faster-whisper
python data/compute.py                    # only if the data change
python make_voice.py                      # only the lines whose text changed are spoken again
SCENES_FILE=scenes_part1.txt OUT=lecture05_part1_the_sliced_distance.mp4 \
  TITLE="Lecture 5, part 1: the sliced distance" ./render.sh
SCENES_FILE=scenes_part2.txt OUT=lecture05_part2_what_slicing_gives.mp4 \
  TITLE="Lecture 5, part 2: what slicing costs and gives" ./render.sh
```

To change one sentence:

1. Edit its line in `narration.py`. Keep the phrases that the scene times its animations on:
   `upto(self, key, "…")` stops the render with an error if its phrase disappears from the beat.
2. Run `python make_voice.py`, then `python tools/asr_check.py KEY` to hear it back through Whisper.
3. Preview the scene: `ONLY="S09_Cross" QUALITY=l SCENES_FILE=scenes_part1.txt OUT=/tmp/preview.mp4
   ./render.sh`, then `python tools/contact_sheet.py S09_Cross --quality 480p15`.
4. Re-render that scene only and join the part again:
   `ONLY="S09_Cross" SCENES_FILE=scenes_part1.txt OUT=lecture05_part1_the_sliced_distance.mp4 ./render.sh`.
5. Check it with `python tools/av_check.py lecture05_part1_the_sliced_distance.mp4 --scenes
   scenes_part1.txt`, and update the chapter times with `python tools/chapters.py scenes_part1.txt`.

`render.sh` renders with `--disable_caching`, because manim's cache shifts its clock and would put the
narration in the wrong place. It gives each scene its own media folder, so parallel renders do not share a
LaTeX cache. Without `voice/`, the scenes still render, silent, with reading pauses instead.

## Checks (final render)

| Check | Part 1 | Part 2 | Target |
|---|---|---|---|
| Layout warnings (text overlap, text at the frame edge, text too small), every beat | 0 | 0 | 0 |
| Picture checks (`claim` in the scenes, see below): failures | 0 | 0 | 0 |
| Narration clips checked for sync (`tools/av_check.py`; the clip at 0:00 has no silence before it) | 121 of 122 | 104 of 105 | all |
| Median sync deviation | 0.05 s | 0.05 s | about 0.05 s |
| Largest sync deviation | 0.15 s | 0.08 s | at most 0.3 s |
| Silences over 4 s | none | none | none |
| Integrated loudness | −16.8 LUFS | −16.6 LUFS | −16 LUFS |
| True peak | −0.8 dBFS | −1.5 dBFS | about −1.5 dBFS, at most −0.5 |
| Length (film / sum of scenes) | 2095.6 s / 2095.5 s | 1975.6 s / 1975.6 s | equal |
| Subtitles | 564 | 519 | |
| Streams | h264 1920×1080 30 fps, AAC mono 48 kHz, mov_text (eng) | same | |

- **Picture checks.** Every statement the narration makes about a picture is computed from the array the
  scene draws and asserted next to the drawing code (`claim` in `l5lib.py`), so a wrong picture stops the
  render. 54 checks in 21 scenes, all true in the final render; each run writes them to
  `timeline/claims_<scene>.txt`, with a baseline where one exists. Examples: the slice costs and spacings
  of chapter 1; the share of directions where the projected plan is best (80 %, 18° to 162°); the points
  drawn with a uniform latitude, 33 % beyond 60° against 13 % on a uniform sphere; the Monte Carlo errors on
  their slope −½; the three SW curves of chapter 8 within a factor 1.22 of each other, where the W curves
  differ by a factor 8 or more; the colour pictures (SW₂ 0.29 → 0.0007, measured on the PNGs; 25 % dark
  purple inside the box, against 0 % in the day picture; brightness ranks kept, rank correlation 0.98);
  the sliced flow (every point on a ring point, 0.06 % above the best matching, 38 of 60 partners
  different, against 24 % above for a random matching).
- **Speech check** (`tools/asr_check.py`, all 227 clips transcribed by Whisper and compared with the
  script): median word error rate 0.00, mean 0.028. The largest, 0.21 (`sw_avg`, `su_def`) and 0.19
  (`i2_def`), come from how Whisper writes symbols, not from the voice: it writes "p-th root" as "PTH route"
  and "SW p" as "SWP". In `r1_metric` (0.18) it hears "Fourier" as "4-year".
- **Joins.** Frames 0.4 s before and after each of the 26 scene boundaries were looked at: every scene
  fades out fully and the next opens on its chapter card or section heading.
- **Contact sheets.** Every beat of every scene was looked at, one frame per beat, in the 480p previews;
  the scenes changed in the last rounds (S02, S13, S18, S19, S21, S23, S25) were looked at again in the
  1080p render, and the frame of `uw_prop` at full size.
- **Script review.** Twelve rounds of review by fresh reviewers who were given only the script, until a
  round found nothing substantial (round 12).

## Credits

- **Voice.** [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M) (open weights, Apache-2.0), voice
  `af_heart` at speed 1.05, run offline through `kokoro-onnx`.
- **Speech check.** [faster-whisper](https://github.com/SYSTRAN/faster-whisper) (MIT), with the Whisper
  `small.en` model (MIT).
- **Animation.** [Manim Community](https://www.manim.community/) (MIT); font Inter (SIL Open Font License).
- **Figures.** None is reproduced. Every picture is drawn by the scenes from the data of `data/compute.py`,
  or as an illustration. The two pictures of the colour transfer (a day and a dusk landscape) are drawn by
  `data/compute.py`; they are not photographs. The FID scores of sliced GANs are quoted from the slides
  (Wu et al. 2019), as numbers, not as a figure.
- **Content.** The lecture of the course *Optimal Transport for Machine Learning* (MVA / IASD 2026–2027) by
  Kimia Nadjahi, its notes, slides and exercise sheet, and the course book.

## Limitations

- The voice is synthetic. Symbols are read letter by letter ("ess double-you two", "pee sub theta", "mew",
  "new"), and names are respelled for it (Wasserstein, Nadjahi, Cramér–Wold, Minkowski, Pitié, Radon,
  Fréchet); it still reads some of them unusually.
- Subtitle timing is spread over each clip, not aligned word by word.
- The true peak of part 1 is −0.8 dBFS: inside the limit of −0.5, but above the target of about −1.5. The
  limiter of `render.sh` holds the level at −2 dBFS, and the AAC encoder adds the rest on a few sharp
  consonants.
- Some pictures are illustrations, not data:
  - the CT scanner of §3.4 (a ring, a body and parallel rays);
  - the day and dusk pictures of §9.1, drawn by `data/compute.py` (about 10 thousand pixels each), not
    photographs; the colour transfer itself is computed on them;
  - the noise, network and batch diagram of §9.3.
- Some examples were chosen for this film: the four orange and four blue points of chapter 1, the numbers
  0, 3, 5, 6 and 1, 2, 4, 9 of chapter 2, the three-point cloud of chapter 3, the cross and the two diagonals of
  a square (from the study deck), the clouds of exercise 3, the blob and the ring of the sliced flow, and the
  tilted blob of the toy generator.
- Some statements are quoted without a full proof, and the film says so where they occur: slices of Gaussians
  are Gaussians, the Fourier transform determines a distribution, a fixed finite set of directions can always
  be fooled, random directions see any difference with probability one, the rate of Dudley, the reverse bound
  of Remark 4, the rate 1/n^(1/(2p)) for p > 1 (only p = 1 is proved, in §8.2), the slope −½ observed for
  Gaussians, and the polar-coordinates proof that normalised Gaussian vectors are uniform.
- Not covered: Radon barycenters, lifted plans and Min-SW, generalized slicing, the Gaussian closure of the
  sliced flow, the proof of the constant c_{d,p} (OT4ML Prop. 11.24, stated, not proved) and the Hilbert
  embedding of SW₂ (kernels).
