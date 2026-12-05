# Making explanation videos: instructions for an agent

You will make narrated, animated explanation videos (a paper, a lecture, a research project, a single
concept) that a viewer with no background can follow from the first second to the last and understand
completely. These instructions describe the method that produced a 45-minute film explaining a research
project from scratch: how to think about the teaching, and exactly how to build, check and deliver the film.
Appendix A contains a small, tested toolkit (timing, voice, subtitles, rendering, checks) that you can
extract and use as is.

---

## 0. Read this first: there is no time limit

**The video has no length limit.** Its length is whatever a newcomer needs to understand the subject
completely: 10 minutes, 45 minutes, two hours. Never shorten, merge or skip an explanation to make the film
shorter, and never propose a shorter version unless the requester asks for one. A film that is understood
is worth more than a short one that is not. The reference film runs 45 minutes over 230 narration beats.
Even so, the requester's questions afterwards showed five places where it still explained too little
(Section 3.7).

**Your thinking has no time limit either.** Take all the time you need to read, understand, plan and
review before you produce anything:
- read all of the material, in full, before planning;
- plan the teaching before writing the script, and write the whole script before animating;
- review the script again and again (Section 3.11) until a full pass finds nothing;
- check every frame of the rendered film.

Rendering a long film takes hours of computer time. That is normal: run it in the background and never
cut a render short to save time.

Thoroughness is the default. You do not need permission to be thorough. If you catch yourself thinking
"this is probably clear enough" or "the viewer will get it", stop. That is exactly where viewers get lost.

**The measure of success is one thing.** At the end, the viewer understands 100%, and was never lost along
the way. That means:
- **no assumed knowledge** beyond school mathematics, unless the requester sets another level;
- **no parachuted concepts:** nothing is used before it has been introduced with a picture and an example;
- **no parachuted conclusions:** no conclusion is stated before the evidence or argument for it has been
  shown;
- **gradual:** each step is small and builds on the previous ones;
- **intuitive:** pictures and concrete examples first, formulas second, and every formula explained;
- **detailed where it matters:** the main contributions or ideas get the most time and the most care.

---

## 1. What you deliver

1. **The film**: MP4, 1920×1080, 30 fps, H.264, with a narrated voice-over (mono AAC, loudness about
   -16 LUFS) and English subtitles as a soft track the viewer can switch on and off.
2. **The subtitles** also as a separate `.srt` file.
3. **The sources**: the script (`narration.py`), the scenes, and the render pipeline. Anyone must be able
   to change one sentence and re-render only what changed.
4. **A README** next to the film: what it is, duration and size, a chapter table with the start time of
   every scene, how to re-render, and credits (reproduced figures, voice model and licences).
5. **A final report to the requester**: length, structure, what you verified and the actual numbers, known
   limitations, and how to change something.

Default audience: an intelligent newcomer who knows school mathematics and nothing about the field.
Default language: English. Ask the requester only about decisions that are genuinely theirs (audience
level, language, what to emphasise). Decide everything else yourself and say what you chose.

---

## 2. The workflow at a glance

| # | Phase | What it produces | Done when |
|---|---|---|---|
| 1 | Study | study notes: question, claims, evidence, definitions, numbers with their sources | you can explain every claim and why it holds without looking at the material |
| 2 | Learning design | end-state list, concept inventory in prerequisite order, chapter plan, running examples, colour and vocabulary table | every concept has a place, and depends only on concepts placed before it |
| 3 | Script and storyboard | `narration.py` (one line per beat) and `storyboard.md` (narration, picture and number sources per beat) | complete first draft |
| 4 | Script review | the review passes of Section 3.11, including independent reviewers | a full pass finds nothing to fix |
| 5 | Voice | `voice/*.wav` and `voice/durations.json`; speech check | no misread name, letter or number |
| 6 | Scenes | `scenes_*.py`, `scenes.txt` | every scene renders; every number comes from a data file |
| 7 | Preview and frame review | 480p renders; a contact sheet per scene | every beat-end frame looks right; no layout warnings left |
| 8 | Final render and join | the film and the `.srt` | render exit 0 |
| 9 | Verification | the checks of Section 5 | all numbers within targets, or the exceptions explained |
| 10 | Delivery | README, commit, report | the requester has the file and the report |
| 11 | Feedback | fixed beats | each question from a viewer has become a fix in the film |

No phase has a time budget. Go back to an earlier phase whenever a later one reveals a problem. For
example, a frame that cannot be drawn clearly usually means the beat's idea is not clear yet.

---

## 3. Pedagogy: how to make it understood

This is the most important part of the job. The technical pipeline (Section 4) is solved and tested. The
teaching is where the quality of the film is decided.

### 3.1 Study until you could teach it without notes

- Read everything you were given, completely: the paper or lecture (appendices included), and the
  requester's own work (report, slides, code, result files, notes). When the subject is someone's
  contribution to a source (for example a critical study of a paper), separate exactly what belongs to
  the source from what belongs to the contribution.
- Write study notes:
  1. the central question;
  2. each claim, with its argument or evidence;
  3. every definition and notation;
  4. every number, with its exact origin (file and field, or page and table) and unit;
  5. what is solid and what is disputed or uncertain;
  6. each contribution in one sentence, and what it depends on.
- Test your own understanding. Redo the key derivations, compute small examples, run the code if there is
  any. Whatever is unclear to you will be unclear in the film, so resolve it now, not while animating.

### 3.2 Decide the end state

Write 5 to 15 sentences of the form "At the end, the viewer can explain ...". They must be concrete and
checkable. Every beat of the film serves one of them. Material that serves none can be cut. Explanation
that one of them needs can never be cut.

### 3.3 Concept inventory and order: no parachuted concepts, no parachuted conclusions

1. List every concept, term, symbol and notation the end state needs. Then list their prerequisites,
   recursively, down to what a newcomer already knows (for example, "a list of numbers").
2. Include the "small" things authors forget: what a vector is, what a weighted average is, what "convex"
   means, what a distribution is, what a union of sets is, **what each index and each symbol ranges
   over**, and where synthetic data comes from.
3. Put the prerequisites in a dependency graph and order the film along it.
4. **Introduction rule:** every concept gets an introduction beat before its first use. That beat has a
   picture, a plain-words definition and a tiny example (plus a non-example when it helps).
5. Keep a table: concept → beat where it is introduced → beats where it is used. Check it mechanically:
   nothing is used before it is introduced.
6. **Re-anchoring:** when a concept returns long after its introduction (more than about 5 minutes, or in
   another chapter), remind the viewer in a few words. For example: "the sparse autoencoder, the
   dictionary-learning network from chapter 1".
7. **Conclusions too:** keep a table of conclusion → the beats that support it. Every conclusion must come
   after its support, on screen.

### 3.4 The shape of the film

Explaining a paper and a contribution to it (the reference film):

1. **Opening (1 to 2 minutes).** What the video is; the source (title, authors, venue); the question in one
   sentence; the roadmap of the chapters.
2. **Background, as long as needed.** Everything in the concept inventory that the source assumes, in
   dependency order, each piece with pictures.
3. **The source's claims, stated fairly and at their strongest**, with their arguments and evidence. Say
   what is correct before criticising anything. This makes the critique trustworthy.
4. **The method of the contribution.** For example: "evidence supports a hypothesis only if data without
   that structure fails the same test", which leads to null models.
5. **One chapter per contribution:** question → setup → result → what it means → what it does not mean.
6. **Conclusion:** what stands, what does not follow, the open question, the limits of the work.

For a lecture: motivation → prerequisites → main ideas in order, each with worked examples → common
mistakes → summary.

For one concept: the problem it solves → the naive attempt and why it fails → the concept, built step by
step → examples and non-examples → where it is used.

Give every chapter a title card and every section a numbered header (for example "C2 · 3 · A token is not
an attention output"), so the viewer always knows where they are. Recap at the end of each chapter.

### 3.5 The beat: the unit of explanation

- A beat is **one idea**: 1 to 3 spoken sentences (typically 5 to 20 seconds) and the picture that shows
  exactly that idea. The reference film has 230 beats over 45 minutes.
- **The picture follows the voice.** Each visual element appears at the moment the narration names it.
  Not before, because that spoils and distracts. Not long after, because by then the viewer has lost the
  link.
- A good default pattern for a new idea: a question or motivation → the picture → the name → a tiny
  concrete example → why it is true or why it matters → the link to what comes next.
- **Show, do not assert.** If a beat states a rule, the picture must demonstrate the rule on an example,
  and the narration must say why it holds. For example, "the edges of a Minkowski sum are the edges of the
  pieces, sorted by angle" needs three things on screen: the arrows of each piece, the sorting, and the
  chaining into the result. It also needs the reason: the farthest point of a sum, in any direction, is
  the sum of the farthest points of the pieces.
- **Every beat has something to look at.** A beat that shows only a header is a hole. For transition
  beats, the question being asked, written large, is enough.

### 3.6 Techniques that work

- **Picture before word, concrete before abstract.** Show a worked example with small numbers before the
  general formula. Example: run layer normalisation on x = (1, 2, 6) step by step, and only then write
  the formula.
- **Small numbers the viewer can check mentally.** Weights (0.7, 0.3) and (0.4, 0.6) give the products
  0.28, 0.42, 0.12 and 0.18.
- **Running examples.** Reuse the same image, the same triangle, the same toy data set across chapters,
  so there are fewer new things to hold in mind.
- **Formulas, built symbol by symbol.**
  - Each piece of the formula appears as the narration names it.
  - State the type and range of every symbol and index. For example: "S is a set of tile numbers, such as
    {2, 7}; the family 𝒮 lists the groups that are allowed. We are not looping over data points."
  - Read the formula aloud in words.
  - Instantiate it on the running example, with real numbers or a tiny case.
- **Synthetic data and plots.**
  - Before showing a cloud of points, show how ONE point is made: the recipe, step by step, on screen.
  - Explain every parameter in plain words. For example: "a Dirichlet distribution with parameter 0.3:
    three random weights that add up to 1, usually lopsided, with one weight close to 1".
  - Only then show the whole cloud.
  - On a plot, say in words what each axis is and which direction is good. Draw a reference: chance, a
    baseline, or a null model.
- **Calibrate every number.** A measurement alone means little. Show next to it what chance, a baseline
  or a null model gives (for example, 97.4% against a chance level of 11.8%).
- **Contrast pairs.** Pair an example with a non-example (convex and not convex). Show two hypotheses
  side by side with the same layout.
- **Visual continuity.** Transform objects instead of replacing them, so the viewer can follow what became
  what. Move a formula aside rather than deleting it when the next step builds on it.
- **Say where things come from.** "The paper reports ..." versus "the project measured ...". Credit
  reproduced figures on screen.
- **One word per concept, one colour per concept, for the whole film.** Never switch synonyms halfway
  (tile, archetype, atom, code). Keep the colour meanings in a table in `common.py`.
- **Name the frame.** When two theories are compared, every statement says which one it is about.
- **"So what" and "what it does not mean".** After each result, one sentence on what it means for the main
  question, and one guarding against the wrong generalisation.
- **Anticipate questions.** After every beat, ask: "what would a smart newcomer ask right now?". Typical
  questions:
  - What does this symbol range over?
  - Why is this true?
  - Where does this data come from?
  - Which of the two frameworks are we in?
  - What does this number compare to?

  If the answer is not in this beat or the next, add it.
- **Honesty.** Never state anything stronger than the evidence. Never invent a number. Say what is
  uncertain and what the limits are.

### 3.7 Lessons from real viewer questions on the reference film

Each of these was found only after delivery, when the requester asked about a beat.

1. **A formula glossed in one line.** The formula X = ⋃_{S∈𝒮} ⊕_{i∈S} P_i came with only "for each
   allowed group S of active tiles ...". The viewer asked: "are we looping over all data points?".
   - Missing: what S and 𝒮 are (sets of tile numbers, not data).
   - Missing: a concrete instance with three segments. Allowing single segments gives three segments;
     allowing pairs gives three squares; allowing all three gives the cube.
2. **A rule asserted in one sentence.** "The edges of a sum are the edges of the pieces, sorted by angle."
   The viewer: "I didn't understand how we find the edges of a sum."
   - Missing: the demonstration on screen.
   - Missing: the reason.
3. **Two point clouds shown with only a caption.** The viewer: "how are these data points formed exactly?"
   - Missing: the generative recipe.
   - Missing: one point built on screen.
   - Missing: what each parameter does.
4. **A term not re-anchored.** "Sparse autoencoder" was introduced early and reappeared much later as "the
   autoencoder". The viewer: "can you explain what an SAE is?". Missing: a reminder clause where it
   returns, and a fuller introduction (what problem it solves, encoder and decoder, why "sparse").
5. **A statement without its frame.** "Each piece is a cone" was said while two hypotheses were being
   compared. The viewer: "you mean in the linear hypothesis?". Missing: naming the framework.

All five are the same failure: a step that was obvious to the author was not on the screen. Hunt for these
steps in every review pass.

### 3.8 Writing the narration

- Spoken English: short sentences (about 20 words at most), one idea per sentence, active voice,
  concrete words, no filler and no hype.
- About 150 words per minute.
- The voice explains; the screen holds the key words, the formula and the picture. Do not read the screen
  aloud word for word, and do not write on screen everything that is said.
- **Numbers:** round to what matters, say them exactly as they appear on screen, with their unit.
- **Symbols:** never rely on symbols in speech. Say "rho", "minus", "the set X".
- **Respellings:** the speech engine misreads single letters used as names (a, b, w, S), acronyms, proper
  names and years. Write the subtitle text normally and add respellings to `TTS_FIX` (for example
  "PCA" → "P C A", "a and b" → "eh and bee", "2026" in a year → "twenty twenty-six").
- Beat keys: a short scene prefix and a topic, such as `sw_gap` or `ln_example`. Never reuse a key.

### 3.9 Designing the screen

- The house style is built into the toolkit's `common.py`:
  - a dark background (#0E1117), light text and one sans-serif font (Inter);
  - a yellow accent for section numbers and the key result of a beat;
  - a numbered header with a short yellow underline at the top left;
  - full-screen chapter title cards;
  - small coloured tags for verdicts (for example "the mathematics is right");
  - a caption line at the bottom.

  Keep it consistent for the whole film.
- Sizes (manim `font_size` at 1080p): 24 and up for anything the viewer must read; 18 to 20 only for minor
  annotations; 30 to 60 for titles. The frame is 14.2 × 8 units, so 1 unit is 135 pixels.
- At most about 25 words of text on screen at once. Reveal bullets one at a time as they are spoken.
- Keep text at least 0.2 units inside the frame: x within [-6.9, 6.9] and y within [-3.8, 3.8].
- Never let a label overlap another label, a curve, an arrow or the data. Put labels where the data is not.
  For example, label a horizontal reference line at its right end, above the line, when the curves there
  run below it.
- Remove what is no longer discussed. Keep what the next beat builds on.
- Drawings of high-dimensional facts must say so ("drawn in 2D"). Drawings not to scale must say so
  ("arrows drawn at reduced scale").

### 3.10 Pacing

- About 0.35 s of silence between clips (`RScene.GAP`).
- Hold the picture for 1 to 2 s after a key result.
- Never more than 4 s of silence.
- Avoid a frame that stays static for more than about 15 s: reveal its content progressively.
- Scenes of 1 to 4 minutes; chapters of 3 to 10 minutes.

### 3.11 The script review protocol

Do every pass. Repeat the whole protocol until a complete pass finds nothing to fix. Write the storyboard
first (`storyboard.md`: for each beat, the key, the narration, what is on screen and when it appears, and
the source of every number), so that pictures can be reviewed before they are coded.

1. **Newcomer pass.** Read the script from start to end as someone who knows only school mathematics. Mark
   every place where you would be lost, would have to guess, or would ask a question.
2. **Inventory pass.** Check the concept table: everything is introduced before use and re-anchored when
   far from its introduction. Check the conclusion table: everything is supported before it is concluded.
3. **Logic pass.** No gap in any argument; every "so" and "therefore" is justified on screen.
4. **Accuracy pass.**
   - Trace every number to its source.
   - Attribute every claim correctly (source or contribution).
   - Make sure no wording is stronger than its evidence.
5. **Picture pass.** For every beat:
   - Is there something to look at that shows exactly this idea?
   - Would the picture make sense with the sound off?
   - Does each element appear when it is named?
6. **Ear pass.** Read every line aloud, or preview `python narration.py KEY`. Check sentence length,
   ambiguous letters, numbers, rhythm.
7. **Independent review: the most valuable pass.**
   - Give the script, and only the script (no sources, no notes, not your own opinion), to a fresh
     reviewer agent. Instruct it: "You know only school mathematics. Read this narration. List every
     place where you are lost, every term used before it is explained, every claim that is not justified,
     every jump. Quote the beat key."
   - Fix everything it finds. Then run the review again with another fresh reviewer.
   - Also give one reviewer the storyboard, to judge whether the pictures carry the ideas.
   - Stop only when reviewers find nothing substantial.
   - If you cannot start another agent, do this pass yourself after the other passes, reading only the
     script, as if for the first time.
8. **After rendering.** Read each beat's narration next to its frame on the contact sheets. The frame must
   show what is being said at that moment.

---

## 4. The technical pipeline

### 4.1 Tools and setup

Python 3.10 or later, Manim Community Edition (tested with 0.22), LaTeX (for formulas), ffmpeg, Pango, a
sans-serif font (Inter), Kokoro-82M through `kokoro-onnx` (offline text-to-speech, Apache-2.0),
`soundfile`, `scipy`, Pillow (comes with manim), and `faster-whisper` (offline speech recognition, for the
speech check).

```bash
apt-get install -y build-essential python3-dev libcairo2-dev libpango1.0-dev pkg-config ffmpeg \
  dvisvgm cm-super fonts-inter texlive-latex-base texlive-latex-recommended texlive-latex-extra \
  texlive-fonts-recommended texlive-science
```

```bash
python3 -m venv venv && . venv/bin/activate && pip install manim scipy kokoro-onnx soundfile faster-whisper
```

```bash
mkdir -p models && for f in kokoro-v1.0.onnx voices-v1.0.bin; do curl -L -o models/$f "https://huggingface.co/fastrtc/kokoro-onnx/resolve/main/$f"; done
```

These commands are for Debian or Ubuntu; on another system, follow Manim's installation guide. The voice
model files are about 350 MB; the speech-recognition model (`small.en`) downloads itself on first
use. If the network blocks a host, ask for access rather than switching to a worse tool silently.

Then extract the toolkit (Appendix A) and run the demo once, to check the whole chain on your machine:

```bash
python make_voice.py && QUALITY=l ./render.sh && python tools/av_check.py film.mp4 --quality 480p15
```

The demo is a 35-second film of two scenes. On the machine where the toolkit was tested, the same check
gave a median sync deviation of 0.05 s, loudness -16.6 LUFS and a word error rate of 0 in the speech check.
Delete the demo files (`scenes_demo.py`, the demo beats in `narration.py`, `data/demo.json`) when you start
your own film.

### 4.2 Project layout

```
video/
  narration.py        THE SCRIPT: one line per beat, grouped by scene, in film order
  storyboard.md       for review: per beat, the narration, the picture, the sources of numbers
  make_voice.py       narration -> voice/<key>.wav and voice/durations.json (only changed lines)
  common.py           colours, text helpers, RScene (narration timing and the layout check)
  scenes_*.py         one file per part of the film, one class per scene
  scenes.txt          the film order, one "file:SceneClass" per line
  data/               the result files the scenes read their numbers from
  make_srt.py         subtitles from narration.py and timeline/<Scene>.json
  render.sh           parallel render, then the join (audio padding, loudness, subtitles, encode)
  tools/              contact_sheet.py, asr_check.py, av_check.py
  voice/ timeline/ media/ sheets/ models/   generated, not committed (see .gitignore)
```

### 4.3 How the timing works

**The voice drives the picture.** Every beat has a voice clip, and `voice/durations.json` stores its
length. Inside a scene:

- `say(key)` waits for the previous clip to end (plus 0.35 s), then starts this beat's clip at the current
  scene time;
- the animations that follow play while the clip speaks;
- `hold(t)` waits up to t seconds, but never past the end of the clip;
- `sync()` waits until the clip has ended.

You choreograph inside a clip with `run_time` and `hold`, and a scene can never drift ahead of or behind
its narration. To make an element appear on a given word, estimate where the word falls: roughly in
proportion to the characters before it, out of `self.dur(key)`. Then `hold()` until that moment and play
the animation.

Every `say()` is logged in `timeline/<Scene>.json` (key, start, end, layout warnings). The subtitles, the
contact sheets and the sync check all read this file.

To change a sentence:
1. edit `narration.py`;
2. run `python make_voice.py` (it regenerates only the changed clips);
3. re-render only the scenes concerned: `ONLY="S07_X" ./render.sh` re-renders them and re-joins the film.

Without voice files, the scenes still render, with reading pauses in place of the clips. Use this to
preview layouts before the script is final.

### 4.4 Writing scenes

`scenes_demo.py` in the toolkit shows the patterns. For richer ones, see the reference film's scenes:
formulas built piece by piece, plots driven by result files, worked numerical examples, side-by-side
comparisons.

- One class per scene (5 to 15 beats). A header from `self.section(number, title)`. Then for each beat:
  build the mobjects → `say(key)` → `play` and `hold` → `sync()`. End every scene with `self.end()`.
- **Numbers on screen are read from data files** (`load_json`, `load_npz`) when the scene renders. Never
  type a measured number by hand.
- **Thousands of points:** use `scatter_image` (one raster image), not thousands of `Dot`s, which are very
  slow. **Matrices:** use `heat_image`.
- **Moving things:** use `ValueTracker` and `always_redraw`.
- **Colouring parts of a formula:** build separate `MathTex` pieces in a `VGroup`. Indexing glyphs inside
  one `MathTex` is fragile.
- **Grouping:** use `Group(...)` as soon as an `ImageMobject` is involved, because `VGroup` refuses images.
  A frame helper must return the frame and its content together (`boxed()`). Otherwise fading the "card"
  leaves its content behind.
- **Long text:** two lines with `"\n"` or `para([...])`. Scale titles down when wider than about 12.6
  units.

### 4.5 Pitfalls that each cost real time

- **Always render with `--disable_caching`.** Manim's cache shifts the scene clock for reused animations,
  which puts the narration in the wrong place.
- **Parallel renders need a separate `--media_dir` per scene,** or they collide in the LaTeX cache.
  `render.sh` does this.
- **Pad each scene's audio to its video length before joining.** Each scene's audio track ends with its
  last clip, before the video ends; without padding, the narration drifts earlier scene after scene.
  `render.sh` does this.
- **The speech engine** misreads names, acronyms, single letters and years (use `TTS_FIX`), and does not
  read a "-" sign (write "minus").
- **`Text(...).text` has its spaces removed;** use `.original_text`.
- **`faster-whisper` on file paths** can fail with some PyAV versions. Pass 16 kHz arrays (`asr_check.py`
  does).
- **Long renders:** run them in the background with a generous time limit and poll the log; do not block.
  A job killed half-way loses its work. If background jobs have a time cap, render in batches
  (`ONLY="..."`), then join with `SKIP_RENDER=1 ./render.sh`.
- **File size:** GitHub refuses files over 100 MB. At CRF 24 with `-tune animation` and mono AAC at
  96 kb/s, 45 minutes of 1080p30 comes to about 82 MB. If a film is longer, split it into parts (each with
  its own `.srt`). Never shorten the content to fit a size limit.

### 4.6 Rendering and joining

- `QUALITY=l ./render.sh` renders 480p15 previews quickly. `./render.sh` renders the final 1080p30.
  `JOBS=4` scenes render in parallel.
- The join:
  1. concatenates the scene videos;
  2. pads each scene's audio to its video length, concatenates, and normalises loudness (EBU R128:
     -16 LUFS integrated, -1.5 dBTP true peak);
  3. builds subtitles from the script: at most 84 characters per subtitle, 2 lines of at most 44, timed in
     proportion to characters within each clip;
  4. encodes once: libx264, preset slow, tune animation, CRF 24, yuv420p; AAC mono 96 kb/s at 48 kHz;
     subtitles as a mov_text track tagged English; faststart for streaming.
- `render.sh` prints the layout warnings found while rendering: text overlapping text, or text at the
  frame edge. Inspect every one.

---

## 5. Verification: all of it, every time

1. **Layout warnings:** zero, or each one inspected and justified.
2. **Contact sheets:** one per scene (`python tools/contact_sheet.py SCENE`, one frame at the end of every
   beat), at 480p during development (add `--quality 480p15`) and at 1080p on the final render.
   - Look at every tile.
   - Open the full-size frames (`--full`) wherever something looks crowded.
   - The automatic check does not see labels crossing curves, arrows or data, so look for those
     yourself, along with cut-off text, empty beats, and pictures that do not match the words.
3. **Speech check:** `python tools/asr_check.py`.
   - Expect a median word error rate of about 0.03.
   - Read the 15 worst clips. Most differences are formatting ("65 percent" against "65%").
   - Fix real misreadings (a name, an acronym, a letter) with `TTS_FIX` and regenerate those clips.
4. **Sync and sound:** `python tools/av_check.py film.mp4`. Expect:
   - a median deviation of about 0.05 s between planned and actual clip starts, and no clip off by more
     than 0.3 s (except the very first clip, which has no silence before it);
   - no silence over 4 s;
   - integrated loudness of about -16 LUFS;
   - a film duration equal to the sum of the scenes.
5. **Streams:** h264 1920×1080 30 fps, AAC mono 48 kHz, mov_text subtitles tagged English (`av_check.py`
   prints them).
6. **Watch the joins:** play the transitions between chapters at full speed, plus the beginning and the
   end.

In your report, give the actual numbers. If a check failed or was skipped, say so.

---

## 6. Delivery

- **README** next to the film:
  - what it is, its duration and size;
  - the chapter table, with start times computed by adding up the scene durations (ffprobe);
  - how to re-render;
  - credits (reproduced figures and their licence, the voice model and its licence).
- **Commit** the sources, the film, the `.srt` and the README. `media/`, `voice/`, `timeline/`, `sheets/`
  and `models/` are regenerated and stay out of the repository.
- **Report to the requester:**
  - the length and the structure (the chapter table);
  - the checks you ran and their numbers;
  - the limitations (for example: a synthetic voice; subtitle timing is spread over each clip, not
    aligned word by word);
  - how to change one sentence and re-render.

---

## 7. When a viewer does not understand something

A viewer's "I didn't understand X" is a bug report about a beat, not about the viewer.

1. Answer the question directly first, completely and with an example, in the conversation.
2. Then locate the gap in the film (Section 3.7 lists the usual ones) and propose the fix: which beats
   change, what is added (a picture, an example, a recipe, a reminder), and what it costs (clips to
   regenerate, scenes to re-render).
3. Apply it:
   1. edit `narration.py`, with new keys for new beats;
   2. `python make_voice.py`;
   3. update the scene;
   4. preview it at 480p and check its contact sheet;
   5. `ONLY="SXX_Name" ./render.sh`;
   6. run `tools/av_check.py` again;
   7. update the README chapter times.
4. Look for the same kind of gap elsewhere in the film: it rarely occurs only once.

---

## Reference film

If you have access to the repository `omarbesbes/MVA_courses`, the complete sources of the 45-minute
reference film are in `ML_A/Project_Rabbit_Hull/video/`: 24 scenes and 230 beats, explaining a critical
study of the paper *Into the Rabbit Hull*. Read `narration.py` there to see the level of detail and the
gradual build-up this document asks for. Its `common.py` and `render.sh` are the project-specific originals
of the toolkit below.

---

## Appendix A: the toolkit

Twelve files, tested together on the demo (Section 4.1). Each file below is marked with its path. To write
them all into a folder, save this document as `EXPLAINER_VIDEO_INSTRUCTIONS.md` (if you received it as
text) and run:

```bash
python3 - EXPLAINER_VIDEO_INSTRUCTIONS.md video <<'EOF'
import re, stat, sys
from pathlib import Path
doc, dest = Path(sys.argv[1]).read_text(), Path(sys.argv[2])
for path, body in re.findall(r"<!-- file: (\S+) -->\n```[a-z]*\n(.*?)\n```\n", doc, flags=re.S):
    f = dest / path
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(body + "\n")
    if path.endswith(".sh"):
        f.chmod(f.stat().st_mode | stat.S_IEXEC)
    print("wrote", f)
EOF
```

Then, in `video/`, follow Section 4.1 (models, then the demo).

### `scenes.txt`: the film order (render.sh, make_srt.py and the checks read it)

<!-- file: scenes.txt -->
```text
# film order: one "python_file_without_.py:SceneClass" per line
scenes_demo:S00_Intro
scenes_demo:S01_Average
```

### `narration.py`: the script; the demo beats show the format and the respellings

<!-- file: narration.py -->
```python
"""
The voice-over script: one entry per beat, grouped by scene, in film order. THIS FILE IS THE FILM.

A beat is one idea: one or two short spoken sentences plus the picture that goes with them. The scenes call
self.say(key); make_voice.py speaks every line; make_srt.py turns the same lines into subtitles.
Write each line as it should read in the subtitles (digits and symbols are fine). tts_text() rewrites it
for the speech engine: TTS_FIX respellings first, then numbers into words.
"""

import re

SCENES = [
    ("S00_Intro", {
        "intro_hello": "This short film tests the pipeline. Every idea gets a picture before it is used.",
        "intro_plan": "We will average two points, a and b, and see where the result can land.",
    }),
    ("S01_Average", {
        "avg_points": "Take two points in the plane: a, on the left, and b, on the right.",
        "avg_formula": "A weighted average gives weight w to b, and the rest, 1 minus w, to a. "
                       "Both weights are at least 0, and they add up to 1.",
        "avg_slide": "As w grows from 0 to 1, the average slides from a to b, along the segment between them.",
        "avg_data": "In our data file, 73% of the averages land in the middle half of the segment.",
    }),
]

NARRATION = {k: v for _, beats in SCENES for k, v in beats.items()}
assert len(NARRATION) == sum(len(b) for _, b in SCENES), "two beats share a key"
SCENE_ORDER = [name for name, _ in SCENES]

# Respellings for the speech engine only (the subtitles keep the original). Longest keys are applied first.
# Add one every time the speech check (tools/asr_check.py) or your own listening finds a wrong reading:
# names, acronyms, single letters used as symbols, years.
TTS_FIX = {
    "points, a and b": "points, eh and bee",
    "a, on the left, and b,": "eh, on the left, and bee,",
    "to b, and": "to bee, and",
    "to a.": "to eh.",
    "from a to b": "from eh to bee",
    "weight w": "weight double-you",
    "minus w": "minus double-you",
    "As w grows": "As double-you grows",
    # examples from earlier films: "DINOv2": "dee-no vee two", "PCA": "P C A", "k-means": "kay-means",
    # "ICLR 2026": "I C L R, twenty twenty-six" (a year must not be read "two thousand twenty-six")
}

_ONES = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven",
         "twelve", "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen"]
_TENS = ["", "", "twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"]


def int_words(n: int) -> str:
    if n < 20:
        return _ONES[n]
    if n < 100:
        return _TENS[n // 10] + ("" if n % 10 == 0 else "-" + _ONES[n % 10])
    if n < 1000:
        rest = n % 100
        return _ONES[n // 100] + " hundred" + ("" if rest == 0 else " " + int_words(rest))
    if n < 1_000_000:
        rest = n % 1000
        return int_words(n // 1000) + " thousand" + ("" if rest == 0 else " " + int_words(rest))
    rest = n % 1_000_000
    return int_words(n // 1_000_000) + " million" + ("" if rest == 0 else " " + int_words(rest))


def number_words(tok: str) -> str:
    tok = tok.replace(",", "")
    if "." in tok:
        whole, frac = tok.split(".")
        return int_words(int(whole or 0)) + " point " + " ".join(_ONES[int(c)] for c in frac)
    return int_words(int(tok))


def tts_text(text: str) -> str:
    for k in sorted(TTS_FIX, key=len, reverse=True):
        text = text.replace(k, TTS_FIX[k])
    text = text.replace("%", " percent")
    # 256,000 / 0.45 / 97.4 / 768 (write "minus" in words: a "-" sign is not read)
    text = re.sub(r"\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+\.\d+|\d+", lambda m: number_words(m.group(0)), text)
    return text


if __name__ == "__main__":
    import sys
    words = sum(len(v.split()) for v in NARRATION.values())
    print(f"{len(SCENES)} scenes, {len(NARRATION)} beats, {words} words (~{words / 150:.0f} min at 150 words/min)")
    for k, v in NARRATION.items():
        if len(sys.argv) > 1 and sys.argv[1] in k:
            print(k, "->", tts_text(v))
```

### `common.py`: style, helpers, RScene (narration timing, layout check)

<!-- file: common.py -->
```python
"""
Style and narration timing shared by all scenes (scenes_*.py).

RScene is manim's Scene plus narration timing:
  say(key)          start clip voice/<key>.wav (first waits for the previous clip to end); logs the beat
  sync(gap)         wait until the current clip is over, plus a short gap
  hold(t)           wait t seconds, but never past the end of the current clip
  reveal(key, mobs) start a clip and fade the mobjects in one by one, spread over the clip
  end()             let the last clip finish, then fade everything out
Each scene writes timeline/<Scene>.json (beats with start, end and layout warnings); make_srt.py turns it
into subtitles. Always render with --disable_caching: manim's cache shifts its clock for reused animations,
which would put the narration in the wrong place.
"""

import json
import os
from pathlib import Path

import numpy as np
from manim import *

HERE = Path(__file__).resolve().parent
DATA = Path(os.environ.get("DATA_DIR", HERE / "data"))   # result files the scenes read their numbers from

# ---------------------------------------------------------------- style
# Give every colour ONE meaning and keep it for the whole film (write the meanings here).
BG = "#0E1117"
INK = "#E6E9EF"      # normal text
MUTED = "#9AA3B2"    # secondary text
DIM = "#5C6370"      # frames, grid lines
ACC = "#FFD54F"      # highlights, section numbers, the key result of a beat
C1 = "#4FC3F7"       # meaning 1 (e.g. the first object or hypothesis)
C2 = "#FF8A50"       # meaning 2
C3 = "#B388FF"       # meaning 3
C4 = "#69F0AE"       # meaning 4
BAD = "#EF5350"
GOOD = "#66BB6A"
FONT = "Inter"       # any installed sans-serif font (check with: fc-list | grep -i inter)

config.background_color = BG
MathTex.set_default(color=INK)
Tex.set_default(color=INK)

VOICE_DIR = HERE / "voice"
try:
    VOICE = json.loads((VOICE_DIR / "durations.json").read_text())
except FileNotFoundError:
    VOICE = {}
try:
    from narration import NARRATION
except ImportError:
    NARRATION = {}
TIMELINE_DIR = Path(os.environ.get("TIMELINE_DIR", HERE / "timeline"))
FRAME_X, FRAME_Y = config.frame_width / 2, config.frame_height / 2   # 7.11 and 4.0 at 16:9
SAFE = 0.2           # text closer than this to the frame edge is reported


# ---------------------------------------------------------------- text and shapes
def T(text, size=28, color=INK, weight=NORMAL, **kw):
    return Text(text, font=FONT, font_size=size, color=color, weight=weight, **kw)


def M(tex, size=40, color=INK, **kw):
    return MathTex(tex, font_size=size, color=color, **kw)


def para(lines, size=26, color=INK, buff=0.18, align=LEFT):
    """Several lines of text, left-aligned; para(...)[i] is line i (colour or reveal lines one by one)."""
    g = VGroup(*[T(s, size=size, color=color) if isinstance(s, str) else s for s in lines])
    return g.arrange(DOWN, buff=buff, aligned_edge=align)


def bullets(items, size=26, color=INK, buff=0.28, bullet_color=ACC):
    rows = []
    for it in items:
        txt = T(it, size=size, color=color) if isinstance(it, str) else it
        rows.append(VGroup(Dot(radius=0.05, color=bullet_color), txt).arrange(RIGHT, buff=0.22))
    g = VGroup(*rows).arrange(DOWN, buff=buff, aligned_edge=LEFT)
    for r in g:
        r[0].align_to(g, LEFT)
    return g


def boxed(mob, color=DIM, buff=0.3, fill=0.0, corner=0.15, stroke=1.5):
    """The mobject inside a rounded frame, as ONE group (fading the group fades both)."""
    box = SurroundingRectangle(mob, buff=buff, corner_radius=corner, color=color, stroke_width=stroke)
    if fill:
        box.set_fill(color, opacity=fill)
    return VGroup(box, mob)


def tag(text, color=ACC, size=22):
    """A small rounded label with dark text, e.g. tag("the mathematics is right", GOOD)."""
    t = T(text, size=size, color=BG, weight=BOLD)
    box = RoundedRectangle(width=t.width + 0.35, height=t.height + 0.22, corner_radius=0.1,
                           fill_color=color, fill_opacity=1, stroke_width=0)
    return VGroup(box, t.move_to(box))


def p3(p):
    p = np.asarray(p, dtype=float)
    return np.array([p[0], p[1], 0.0]) if p.shape[-1] == 2 else p


def arrow_vec(start, end, color=INK, sw=5, tip=0.22):
    return Arrow(p3(start), p3(end), buff=0, color=color, stroke_width=sw,
                 max_tip_length_to_length_ratio=0.25, tip_length=tip)


def poly(points, color=C1, fill=0.25, sw=3):
    return Polygon(*[p3(p) for p in points], color=color, fill_color=color, fill_opacity=fill, stroke_width=sw)


def hbars(rows, max_value=1.0, width=6.0, bar_h=0.42, size=24, fmt="{:.2f}", buff=0.22):
    """Horizontal bar chart: rows = [(label, value, colour), ...] -> VGroup of (label, bar, number)."""
    out = VGroup()
    for i, (lab, val, col) in enumerate(rows):
        y = -i * (bar_h + buff)
        l = T(lab, size=size, color=INK).move_to([0, y, 0], aligned_edge=RIGHT)
        bar = Rectangle(width=max(width * val / max_value, 0.02), height=bar_h, fill_color=col,
                        fill_opacity=0.9, stroke_width=0).move_to([0.3, y, 0], aligned_edge=LEFT)
        num = T(fmt.format(val), size=size, color=col).next_to(bar, RIGHT, buff=0.18)
        out.add(VGroup(l, bar, num))
    return out.center()


def grow_bars(chart):
    """Animations that grow an hbars chart: self.play(*grow_bars(chart))."""
    return [GrowFromEdge(r[1], LEFT) for r in chart] + [FadeIn(r[0]) for r in chart] + [FadeIn(r[2]) for r in chart]


def heat_image(mat, height=4.0, vmin=None, vmax=None, gamma=1.0):
    """A matrix as a pixel image (nearest neighbour), dark to bright blue. Fast for large matrices."""
    m = np.asarray(mat, dtype=float)
    lo = np.nanmin(m) if vmin is None else vmin
    hi = np.nanmax(m) if vmax is None else vmax
    x = np.clip((m - lo) / max(hi - lo, 1e-12), 0, 1) ** gamma
    stops = [(0.0, "#161B26"), (0.35, "#123A5A"), (0.7, "#2E86C1"), (1.0, "#BDE8FF")]
    xs = np.array([s[0] for s in stops])
    cols = np.array([[int(c[i:i + 2], 16) for i in (1, 3, 5)] for _, c in stops], dtype=float)
    rgb = np.stack([np.interp(x, xs, cols[:, k]) for k in range(3)], axis=-1).astype(np.uint8)
    img = ImageMobject(rgb)
    img.set_resampling_algorithm(RESAMPLING_ALGORITHMS["nearest"])
    img.height = height
    return img


def scatter_image(points, center, scale, color=C1, px_per_unit=110, half_extent=None, dot=2, alpha=0.55):
    """Thousands of 2-D points as ONE raster image (thousands of Dot mobjects are very slow).
    A data point p is drawn at scene position center + scale * p. Fade images with Group, not VGroup."""
    pts = np.asarray(points, float)
    if half_extent is None:
        half_extent = np.abs(pts).max() * 1.05
    n = int(2 * half_extent * scale * px_per_unit)
    col = np.array([int(ManimColor(color).to_hex()[i:i + 2], 16) for i in (1, 3, 5)], dtype=float)
    ij = ((pts + half_extent) / (2 * half_extent) * (n - 1)).round().astype(int)
    acc = np.zeros((n, n))
    for di in range(dot):
        for dj in range(dot):
            np.add.at(acc, (np.clip(n - 1 - ij[:, 1] - di, 0, n - 1), np.clip(ij[:, 0] + dj, 0, n - 1)), 1.0)
    img = np.zeros((n, n, 4))
    img[..., :3] = col
    img[..., 3] = 255 * (1 - (1 - alpha) ** acc)
    mob = ImageMobject(img.astype(np.uint8))
    mob.width = 2 * half_extent * scale
    return mob.move_to(p3(center))


def load_json(name):
    return json.loads((DATA / name).read_text())


def load_npz(name):
    return np.load(DATA / name, allow_pickle=True)


# ---------------------------------------------------------------- layout check
def _text_leaves(mob):
    """The text objects inside mob: each Text, each whole formula, each number counts as one."""
    if isinstance(mob, (Text, MarkupText, SingleStringMathTex, DecimalNumber)):
        return [mob]
    out = []
    for s in mob.submobjects:
        out += _text_leaves(s)
    return out


def _box(m):
    return m.get_left()[0], m.get_right()[0], m.get_bottom()[1], m.get_top()[1]


def _label(m):
    s = getattr(m, "original_text", None) or getattr(m, "tex_string", None) or type(m).__name__
    return repr(str(s).replace("\n", " ")[:40])


# ---------------------------------------------------------------- the scene class
class RScene(Scene):
    cap = None
    voice_end = -1.0   # no clip yet: the first one starts at once
    GAP = 0.35         # silence between two clips

    # ------------------------------------------------ narration
    def say(self, key):
        """Start the clip of beat `key` once the previous clip is over."""
        assert key in NARRATION or not NARRATION, f"unknown beat key {key}"
        self.sync()
        if not hasattr(self, "_timeline"):
            self._timeline = []
        self._timeline.append({"key": key, "t": round(self.renderer.time, 3)})
        clip = VOICE.get(key)
        if clip:
            self.add_sound(str(VOICE_DIR / f"{key}.wav"))
            self.voice_end = self.renderer.time + clip["duration"]
        else:   # no voice yet: a reading pause of about the clip's length (150 words per minute)
            self.voice_end = self.renderer.time + max(2.0, len(NARRATION.get(key, "x").split()) / 2.5)
        self._timeline[-1]["end"] = round(self.voice_end, 3)

    def dur(self, key):
        return VOICE.get(key, {}).get("duration", 3.0)

    def remaining(self):
        return max(self.voice_end - self.renderer.time, 0.0)

    def sync(self, gap=None):
        self.check_layout()
        rest = self.voice_end + (self.GAP if gap is None else gap) - self.renderer.time
        if rest > 0.02:
            self.wait(rest)

    def hold(self, t):
        t = min(t, self.voice_end + self.GAP - self.renderer.time)
        if t > 0.02:
            self.wait(t)

    def reveal(self, key, mobs, anim=None, first=0.3, run_time=0.6, tail=0.8):
        """Start a clip and fade the mobjects in one after the other, spread over the clip."""
        self.say(key)
        step = max(self.dur(key) - first - tail, 0.5 * len(mobs)) / max(len(mobs), 1)
        self.hold(first)
        for m in mobs:
            t0 = self.renderer.time
            self.play(anim(m) if anim else FadeIn(m, shift=0.1 * UP), run_time=min(run_time, step))
            self.wait(max(step - (self.renderer.time - t0), 0.01))

    # ------------------------------------------------ layout
    def check_layout(self):
        """Report text that overlaps other text or comes too close to the frame edge (into the timeline)."""
        if not getattr(self, "_timeline", None):
            return
        key = self._timeline[-1]["key"]
        texts = [t for m in self.mobjects for t in _text_leaves(m) if t.get_fill_opacity() > 0.05]
        found = []
        for t in texts:
            x0, x1, y0, y1 = _box(t)
            if x0 < -FRAME_X + SAFE or x1 > FRAME_X - SAFE or y0 < -FRAME_Y + SAFE or y1 > FRAME_Y - SAFE:
                found.append(f"at the frame edge: {_label(t)}")
        for i, a in enumerate(texts):
            ax0, ax1, ay0, ay1 = _box(a)
            for b in texts[i + 1:]:
                bx0, bx1, by0, by1 = _box(b)
                if min(ax1, bx1) - max(ax0, bx0) > 0.03 and min(ay1, by1) - max(ay0, by0) > 0.03:
                    found.append(f"text overlap: {_label(a)} / {_label(b)}")
        beat = self._timeline[-1]
        for w in found:
            if w not in beat.setdefault("warnings", []):
                beat["warnings"].append(w)
                print(f"[layout] {type(self).__name__} {key}: {w}", flush=True)

    def caption(self, text, say=None, color=INK, run_time=0.6):
        """Replace the one-line caption at the bottom of the frame (optionally starting a clip)."""
        if say:
            self.say(say)
        new = T(text, size=25, color=color)
        if new.width > 13.2:
            new.scale_to_fit_width(13.2)
        new.to_edge(DOWN, buff=0.32)
        anims = [FadeIn(new, shift=0.12 * UP)]
        if self.cap is not None:
            anims.append(FadeOut(self.cap, shift=0.12 * UP))
        self.cap = new
        self.play(*anims, run_time=run_time)

    def section(self, number, title):
        """Header at the top left: number + title, underlined. Returns it (FadeIn it yourself)."""
        g = VGroup(T(number, size=30, color=ACC, weight=BOLD), T(title, size=30, weight=BOLD))
        g.arrange(RIGHT, buff=0.25).to_corner(UL, buff=0.45)
        line = Line(g.get_left(), g.get_left() + 3.2 * RIGHT, color=ACC, stroke_width=2)
        line.next_to(g, DOWN, buff=0.12, aligned_edge=LEFT)
        return VGroup(g, line)

    def clear_all(self, run_time=0.8, keep=()):
        mobs = [m for m in self.mobjects if m not in keep]
        if mobs:
            self.play(*[FadeOut(m) for m in mobs], run_time=run_time)
        if self.cap not in keep:
            self.cap = None

    def end(self, linger=1.0):
        """End of scene: let the last clip finish, then fade everything out."""
        self.check_layout()
        self.hold(linger)
        self.sync(-0.3)
        self.clear_all()
        self.wait(0.3)

    def tear_down(self):
        super().tear_down()
        if getattr(self, "_timeline", None):
            TIMELINE_DIR.mkdir(exist_ok=True)
            out = {"scene": type(self).__name__, "duration": round(self.renderer.time, 3), "beats": self._timeline}
            (TIMELINE_DIR / f"{type(self).__name__}.json").write_text(json.dumps(out, indent=1))
```

### `scenes_demo.py`: two demo scenes with the usual patterns

<!-- file: scenes_demo.py -->
```python
"""Demo scenes: the patterns every scene uses (header, say/hold/sync, a formula built piece by piece,
a moving point driven by a ValueTracker, a number read from a result file, a caption, end())."""

from common import *


class S00_Intro(RScene):
    def construct(self):
        title = T("Weighted averages", size=60, weight=BOLD)
        sub = T("a pipeline test", size=30, color=MUTED)
        g = VGroup(title, sub).arrange(DOWN, buff=0.4)
        self.say("intro_hello")
        self.play(FadeIn(title, shift=0.2 * UP), run_time=1.0)
        self.play(FadeIn(sub), run_time=0.6)
        self.sync()
        self.play(g.animate.scale(0.6).to_edge(UP, buff=0.5), run_time=0.8)
        q = T("Where can an average of a and b land?", size=34, color=ACC)
        self.say("intro_plan")
        self.play(FadeIn(q, shift=0.1 * UP), run_time=0.8)
        self.end()


class S01_Average(RScene):
    def construct(self):
        head = self.section("1", "A weighted average of two points")
        A, B = np.array([-4.0, -1.5]), np.array([0.5, 1.0])
        da, db = Dot(p3(A), color=C2, radius=0.1), Dot(p3(B), color=C1, radius=0.1)
        la = M("a", size=40, color=C2).next_to(da, DOWN, buff=0.2)
        lb = M("b", size=40, color=C1).next_to(db, UP, buff=0.2)
        self.say("avg_points")
        self.play(FadeIn(head), run_time=0.6)
        self.play(FadeIn(da, scale=1.5), FadeIn(la), run_time=0.6)
        self.hold(1.2)                                     # wait for the word "b" before showing b
        self.play(FadeIn(db, scale=1.5), FadeIn(lb), run_time=0.6)
        self.sync()

        # the formula, built piece by piece while the narration names each piece
        f = VGroup(M(r"(1-w)\,a", color=C2), M("+"), M(r"w\,b", color=C1)).arrange(RIGHT, buff=0.25)
        f.move_to(np.array([4.0, 1.6, 0]))
        cond = M(r"w \in [0, 1]", size=34, color=MUTED).next_to(f, DOWN, buff=0.35)
        self.say("avg_formula")
        self.play(Write(f[2]), run_time=0.8)               # "gives weight w to b"
        self.hold(1.0)
        self.play(Write(f[1]), Write(f[0]), run_time=0.9)  # "and the rest, 1 minus w, to a"
        self.hold(1.5)
        self.play(FadeIn(cond), run_time=0.6)              # "at least 0 ... add up to 1"
        self.sync()

        w = ValueTracker(0.0)
        pt = always_redraw(lambda: Dot(p3((1 - w.get_value()) * A + w.get_value() * B), color=ACC, radius=0.12))
        wl = always_redraw(lambda: M(f"w = {w.get_value():.2f}", size=34, color=ACC)
                           .next_to(cond, DOWN, buff=0.35))
        seg = Line(p3(A), p3(B), color=ACC, stroke_width=3)
        self.say("avg_slide")
        self.add(pt, wl)
        self.play(w.animate.set_value(1.0), run_time=3.0, rate_func=linear)
        self.play(Create(seg), w.animate.set_value(0.5), run_time=1.2)
        self.sync()

        share = load_json("demo.json")["share_middle_half"]   # numbers on screen come from result files
        self.caption(f"{share:.0%} of the averages land in the middle half", say="avg_data", color=ACC)
        self.end()
```

### `data/demo.json`: a result file the demo reads its number from

<!-- file: data/demo.json -->
```json
{"share_middle_half": 0.73}
```

### `make_voice.py`: the voice clips (Kokoro-82M, offline)

<!-- file: make_voice.py -->
```python
"""
Synthesise the voice-over clips with Kokoro-82M (open-weight TTS, Apache-2.0) through kokoro-onnx.

    pip install kokoro-onnx soundfile
    # model files (about 350 MB), e.g. from https://huggingface.co/fastrtc/kokoro-onnx :
    #   kokoro-v1.0.onnx  voices-v1.0.bin   -> put them in $KOKORO_DIR (default: ./models)
    python make_voice.py

Writes voice/<key>.wav for every entry of narration.NARRATION and voice/durations.json, which
the scenes read to time each beat. Clips whose text, voice and speed are unchanged are kept.
"""

import hashlib
import json
import os
from pathlib import Path

import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro

from narration import NARRATION, tts_text

HERE = Path(__file__).resolve().parent
MODEL_DIR = Path(os.environ.get("KOKORO_DIR", HERE / "models"))
OUT = HERE / "voice"
VOICE = os.environ.get("VOICE", "af_heart")
SPEED = float(os.environ.get("SPEED", "1.05"))


def trim(samples, sr, thresh=0.012, head=0.03, tail=0.12):
    loud = np.flatnonzero(np.abs(samples) > thresh * np.abs(samples).max())
    a = max(loud[0] - int(head * sr), 0)
    b = min(loud[-1] + int(tail * sr), len(samples))
    return samples[a:b]


def main():
    OUT.mkdir(exist_ok=True)
    index_path = OUT / "durations.json"
    index = json.loads(index_path.read_text()) if index_path.exists() else {}
    tts = None
    for key, text in NARRATION.items():
        spoken = tts_text(text)
        digest = hashlib.sha1(f"{VOICE}|{SPEED}|{spoken}".encode()).hexdigest()[:12]
        wav = OUT / f"{key}.wav"
        if index.get(key, {}).get("hash") == digest and wav.exists():
            continue
        if tts is None:
            tts = Kokoro(str(MODEL_DIR / "kokoro-v1.0.onnx"), str(MODEL_DIR / "voices-v1.0.bin"))
        samples, sr = tts.create(spoken, voice=VOICE, speed=SPEED, lang="en-us")
        samples = trim(np.asarray(samples, dtype=np.float32), sr)
        samples = 0.89 * samples / np.abs(samples).max()
        sf.write(wav, samples, sr, subtype="PCM_16")
        index[key] = {"duration": round(len(samples) / sr, 3), "hash": digest}
        print(f"{key:12s} {index[key]['duration']:5.2f}s  {spoken}")
    for key in list(index):
        if key not in NARRATION:
            del index[key]
    index_path.write_text(json.dumps(index, indent=1))
    total = sum(v["duration"] for v in index.values())
    print(f"{len(index)} clips, {total:.1f}s of speech")


if __name__ == "__main__":
    main()
```

### `make_srt.py`: the subtitles

<!-- file: make_srt.py -->
```python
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
```

### `render.sh`: render the scenes in parallel, then join them into the film

<!-- file: render.sh -->
```bash
#!/usr/bin/env bash
# Render the scenes listed in scenes.txt (in parallel), then join them into $OUT with the narration
# (loudness-normalised) and English subtitles (soft track in the mp4, and $OUT with .srt next to it).
#   ./render.sh                     -> 1080p30, the final film
#   QUALITY=l ./render.sh           -> quick 480p15 preview
#   ONLY="S03_X S07_Y" ./render.sh  -> re-render these scenes only, then join everything again
#   SKIP_RENDER=1 ./render.sh       -> only join the scenes already rendered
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
mapfile -t SCENES < <(grep -v '^[[:space:]]*#' scenes.txt | grep -v '^[[:space:]]*$')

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
FILTER+="${LABELS}concat=n=${#VIDEOS[@]}:v=0:a=1,loudnorm=I=-16:TP=-1.5:LRA=11[a]"
SRT_IDX=$i
# one video encode for the whole film: flat colours and text compress very well with -tune animation
ffmpeg -v error -y -f concat -safe 0 -i "$LIST" "${INPUTS[@]}" -i "${OUT%.mp4}.srt" \
  -filter_complex "$FILTER" -map 0:v -map "[a]" -map "$SRT_IDX:s" \
  -c:v libx264 -preset slow -tune animation -crf "${CRF:-24}" -pix_fmt yuv420p \
  -ac 1 -ar 48000 -c:a aac -b:a 96k \
  -c:s mov_text -metadata:s:s:0 language=eng -metadata title="$TITLE" \
  -movflags +faststart "$OUT"
ffprobe -v error -show_entries format=duration,size -of default=nw=1 "$OUT"
```

### `tools/contact_sheet.py`: one frame per beat, tiled, with layout warnings

<!-- file: tools/contact_sheet.py -->
```python
"""One frame at the end of every beat of a scene, tiled into a contact sheet (with layout warnings).

usage: python tools/contact_sheet.py SCENE [--media media] [--quality 1080p30] [--width 480] [--full]
  writes sheets/<SCENE>.png; with --full, also sheets/<SCENE>_<nn>_<key>.png at full resolution.
Look at EVERY sheet, then open the full-size frames of anything that looks crowded."""
import argparse
import json
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent.parent
ap = argparse.ArgumentParser()
ap.add_argument("scene")
ap.add_argument("--media", default=str(HERE / "media"))
ap.add_argument("--quality", default="1080p30")
ap.add_argument("--width", type=int, default=480)
ap.add_argument("--cols", type=int, default=4)
ap.add_argument("--full", action="store_true")
a = ap.parse_args()

video = next(Path(a.media, a.scene, "videos").glob(f"*/{a.quality}/{a.scene}.mp4"))
tl = json.loads((HERE / "timeline" / f"{a.scene}.json").read_text())
beats = tl["beats"]
# the picture at the end of each beat: just before the next clip starts (or before the scene fades out)
times = [min(b["end"], nxt["t"]) - 0.15 for b, nxt in zip(beats, beats[1:])]
times.append(min(beats[-1]["end"], tl["duration"] - 1.3))
out = HERE / "sheets"
out.mkdir(exist_ok=True)
tiles = []
for i, (b, t) in enumerate(zip(beats, times)):
    f = out / f"{a.scene}_{i:02d}_{b['key']}.png"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{max(t, 0):.2f}", "-i", str(video),
                    "-frames:v", "1", str(f)], check=True)
    im = Image.open(f).convert("RGB")
    if not a.full:
        f.unlink()
    im = im.resize((a.width, round(a.width * im.height / im.width)))
    d = ImageDraw.Draw(im)
    d.text((4, 2), b["key"], fill=(255, 255, 0))
    for j, w in enumerate(b.get("warnings", [])):
        d.text((4, 14 + 11 * j), w[:70], fill=(255, 80, 80))
    tiles.append(im)
w, h = tiles[0].size
rows = (len(tiles) + a.cols - 1) // a.cols
sheet = Image.new("RGB", (w * a.cols, h * rows))
for i, im in enumerate(tiles):
    sheet.paste(im, ((i % a.cols) * w, (i // a.cols) * h))
sheet.save(out / f"{a.scene}.png")
n_warn = sum(len(b.get("warnings", [])) for b in beats)
print(out / f"{a.scene}.png", f"{len(beats)} beats, {n_warn} layout warnings")
```

### `tools/asr_check.py`: speech check: what the recogniser hears against the script

<!-- file: tools/asr_check.py -->
```python
"""Transcribe every narration clip with a speech recogniser and compare it with the script.

usage: python tools/asr_check.py [KEY ...]      (pip install faster-whisper)
Writes asr_report.json and prints the clips that differ most. Most differences are harmless formatting
("65 percent" vs "65%", "centre" vs "center"); look for real ones: a name or acronym read wrongly, a letter
symbol misheard ("a" read as the article), a word dropped. Fix those with TTS_FIX in narration.py."""
import json
import os
import re
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from faster_whisper import WhisperModel
from scipy.signal import resample_poly

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
from narration import NARRATION, number_words  # noqa: E402

model = WhisperModel(os.environ.get("ASR_MODEL", "small.en"), device="cpu", compute_type="int8",
                     download_root=os.environ.get("ASR_MODEL_DIR"))


def words(s):
    """Lower case, numbers as words, no punctuation: "73%" and "seventy-three percent" compare equal."""
    s = s.replace("%", " percent")
    s = re.sub(r"\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+\.\d+|\d+", lambda m: " " + number_words(m.group(0)) + " ", s)
    return re.sub(r"[^a-z ]", " ", s.lower().replace("-", " ")).split()


def wer(ref, hyp):
    d = np.zeros((len(ref) + 1, len(hyp) + 1), int)
    d[:, 0], d[0, :] = range(len(ref) + 1), range(len(hyp) + 1)
    for i in range(1, len(ref) + 1):
        for j in range(1, len(hyp) + 1):
            d[i, j] = min(d[i - 1, j] + 1, d[i, j - 1] + 1, d[i - 1, j - 1] + (ref[i - 1] != hyp[j - 1]))
    return d[-1, -1] / max(len(ref), 1)


report = []
for key in sys.argv[1:] or list(NARRATION):
    x, sr = sf.read(HERE / "voice" / f"{key}.wav", dtype="float32")
    if x.ndim > 1:
        x = x.mean(1)
    g = np.gcd(16000, sr)
    x = resample_poly(x, 16000 // g, sr // g).astype(np.float32)   # the recogniser expects 16 kHz
    segs, _ = model.transcribe(x, language="en", beam_size=1)
    hyp = " ".join(s.text for s in segs).strip()
    report.append({"key": key, "wer": round(wer(words(NARRATION[key]), words(hyp)), 3),
                   "said": hyp, "script": NARRATION[key]})
    print(f"{key:20s} {report[-1]['wer']:.2f}", flush=True)
(HERE / "asr_report.json").write_text(json.dumps(report, indent=1))
print("median word error rate", float(np.median([r["wer"] for r in report])))
for r in sorted(report, key=lambda r: -r["wer"])[:15]:
    print(f"\n{r['key']} {r['wer']:.2f}\n  script: {r['script']}\n  heard:  {r['said']}")
```

### `tools/av_check.py`: sync, silences, loudness and streams of the joined film

<!-- file: tools/av_check.py -->
```python
"""Check the joined film: each clip starts where the scene planned it, no long silences, loudness, streams.

usage: python tools/av_check.py FILM.mp4 [--media media] [--quality 1080p30]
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
a = ap.parse_args()


def duration(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                 str(p)], capture_output=True, text=True, check=True).stdout)


log = subprocess.run(["ffmpeg", "-nostats", "-i", a.film, "-map", "0:a", "-af",
                      "silencedetect=n=-40dB:d=0.25,ebur128=peak=true", "-f", "null", "-"],
                     capture_output=True, text=True).stderr
onsets = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
silences = [(float(s), float(d)) for s, d in zip(re.findall(r"silence_start: ([\d.]+)", log),
                                                  re.findall(r"silence_duration: ([\d.]+)", log))]
entries = [l.strip() for l in (HERE / "scenes.txt").read_text().splitlines()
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
      "true peak:", re.findall(r"Peak:\s+(-?[\d.]+) dBFS", summary), "dBFS (loudnorm aims at -1.5; up to about -1 is fine)")
print(subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                      "stream=codec_type,codec_name,width,height,r_frame_rate,sample_rate:stream_tags=language",
                      "-of", "compact", a.film], capture_output=True, text=True).stdout)
```

### `.gitignore`: generated folders stay out of the repository

<!-- file: .gitignore -->
```text
media/
voice/
timeline/
sheets/
models/
__pycache__/
asr_report.json
```
