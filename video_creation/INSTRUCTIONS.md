# Making explanation videos: instructions for an agent

You will make narrated, animated explanation videos (a paper, a lecture, a research project, a single
concept) that a viewer with no background can follow from the first second to the last and understand
completely. These instructions describe the method that produced a 52-minute film explaining a research
project from scratch: how to think about the teaching, and exactly how to build, check and deliver the film.
Everything you need is in this folder, `video_creation/`: `setup.sh` installs the tools and tests them,
and `template/` is a tested starting point for a film (script, style, timing, voice, subtitles, rendering
and checks). Appendix A describes every file.

---

## 0. Read this first: there is no time limit

**The video has no length limit.** Its length is whatever a newcomer needs to understand the subject
completely: 10 minutes, 45 minutes, two hours. Never shorten, merge or skip an explanation to make the film
shorter, and never propose a shorter version unless the requester asks for one. A film that is understood
is worth more than a short one that is not. The reference film runs 52 minutes over 258 narration beats.
Even so, the requester's questions afterwards showed five places where it still explained too little,
and one picture that contradicted its own narration (Section 3.7).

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
| 6 | Scenes | `scenes_*.py`, `scenes.txt` | every scene renders; every number comes from a data file; every claim about a picture is asserted on the drawn array |
| 7 | Preview and frame review | 480p renders; a contact sheet per scene | every beat-end frame looks right; no layout warnings left |
| 8 | Final render and join | the film and the `.srt` | render exit 0 |
| 9 | Verification | the checks of Section 5 | all numbers within targets, or the exceptions explained |
| 10 | Delivery | README, commit, report | the requester has the file and the report |
| 11 | Feedback | fixed beats | each question from a viewer has become a fix in the film |

No phase has a time budget. Go back to an earlier phase whenever a later one reveals a problem. For
example, a frame that cannot be drawn clearly usually means the beat's idea is not clear yet.

Start `setup.sh` (Section 4.1) at the very beginning, in the background: it installs and tests the tools
while you study.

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
  exactly that idea. The reference film has 258 beats over 52 minutes.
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

6. **A picture that contradicted the narration.** The DINOv2 co-activation matrix was meant to show
   blocks that follow the image classes: archetypes sorted by class, a yellow square around each class,
   and "52 percent of the co-activation lies inside the squares". The results file stored the matrix
   already sorted, and the scene sorted it a second time. The picture was shuffled: its squares held
   10 percent, exactly what chance gives, while the voice said the blocks follow the classes. On top of
   that, "dominant class" was never defined on screen. The viewer: "I didn't understand this slide: what
   did we do and what did we find?". No check could see it: the layout was clean and the picture looked
   plausible. Only computing the number from the drawn array showed it.
   - The fix: compute every claim from the exact array the scene draws, and assert it in the scene code
     (Section 5, item 3). Define each term on screen when the voice first uses it (here: an archetype's
     use, class by class, and the class that uses it most).
   - The same audit found two more mismatches in beats nobody had asked about. A narration line said the
     tokens "pile up at the six corners" of a hexagon: computed, 13 percent lay near a corner, where a
     uniform spread gives 10. The line now says what is true: 13 percent, against 0.1 percent for the
     other code. And "180, 300 and 60 degrees" was spoken so it sounded like "three hundred and sixty"
     (the speech check caught it; reordering the numbers fixed it).

Lessons 1 to 5 are the same failure: a step that was obvious to the author was not on the screen. Hunt
for these steps in every review pass. Lesson 6 is worse, because the film was wrong and looked right:
check every picture against the numbers, not only against the eye.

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

- The house style is built into the template's `common.py`:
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

The tools:
- Manim Community Edition (tested with 0.22) for the animation, with LaTeX for formulas, Cairo and Pango
  for drawing and text, and the Inter font;
- Kokoro-82M through `kokoro-onnx`, an offline text-to-speech model (Apache-2.0), for the voice;
- `faster-whisper`, an offline speech recogniser, for the speech check;
- ffmpeg for joining, encoding and checking; Python 3.10 or later with `soundfile`, `scipy` and Pillow.

One command installs all of them and tests the whole chain. Run it from the root of the repository:

```bash
bash video_creation/setup.sh
```

It:
1. installs the system packages with apt (Debian or Ubuntu, as root or with sudo). `SKIP_APT=1` skips this
   step. On another system, install the packages listed at the top of the script yourself, following
   Manim's installation guide;
2. creates a Python environment in `video_creation/.venv` with the packages of `requirements.txt`, at the
   versions tested together;
3. downloads the voice model (Kokoro-82M, about 350 MB, checksums verified) and the speech-recognition
   model (`small.en`, about 450 MB) into `video_creation/models/`;
4. writes `video_creation/env.sh`;
5. runs `selftest.sh`: it makes the 35-second demo film in a temporary copy of the template, runs the
   checks of Section 5 on it, and prints PASS or FAIL for each. Where it was tested, every
   check passed, at 480p and at 1080p: median sync deviation 0.05 s, no clip off by more than 0.3 s,
   loudness -16.6 LUFS, a word error rate of 0 in the speech check, and no layout warnings. With the
   limiter added later, the 480p self-test gave a true peak of -1.5 dBFS.

A cloud container starts empty: run `setup.sh` again in every new one. On a machine that is already set up
it is quick, because it skips what is there. The details of each step go to `video_creation/setup.log`.
If the network blocks a host, ask for access rather than switching silently to a worse tool.

Then, in every new shell:

```bash
source video_creation/env.sh
```

This activates the Python environment, tells the tools where the models are (`KOKORO_DIR`,
`ASR_MODEL_DIR`), and sets `VIDEO_TEMPLATE` to the path of the template.

Start each film from a copy of the template, next to the material it explains:

```bash
cp -r "$VIDEO_TEMPLATE" path/to/project/video
```

- Never work inside `video_creation/template/` itself: it is the clean starting point of every film.
- Read `scenes_demo.py` in your copy to see the patterns. Then delete the demo: `scenes_demo.py`,
  `data/demo.json`, the demo beats in `narration.py` and the demo lines in `scenes.txt`.

### 4.2 Project layout

A film folder (your copy of the template) looks like this:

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
  voice/ timeline/ media/ sheets/   generated, not committed (see .gitignore)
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

`scenes_demo.py` in the template shows the patterns. For richer ones, see the reference film's scenes:
formulas built piece by piece, plots driven by result files, worked numerical examples, side-by-side
comparisons.

- One class per scene (5 to 15 beats). A header from `self.section(number, title)`. Then for each beat:
  build the mobjects → `say(key)` → `play` and `hold` → `sync()`. End every scene with `self.end()`.
- **Numbers on screen are read from data files** (`load_json`, `load_npz`) when the scene renders. Never
  type a measured number by hand.
- **Assert what the picture is meant to show** (Section 5, item 3). When the narration says a picture
  shows something ("the blocks follow the classes"), compute it from the array you are about to draw and
  `assert` it next to the drawing code. Read the docs of a results file before reordering anything in it:
  a matrix may be stored already sorted.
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
- **ffmpeg reads its standard input.** Inside a shell `while read` loop, it swallows the next lines of the
  loop. Give it `-nostdin` (the tools do), or loop over an array instead.
- **Long renders:** run them in the background with a generous time limit and poll the log; do not block.
  A job killed half-way loses its work. If background jobs have a time cap, render in batches
  (`ONLY="..."`), then join with `SKIP_RENDER=1 ./render.sh`.
- **File size:** GitHub refuses files over 100 MB. At CRF 24 with `-tune animation` and mono AAC at
  96 kb/s, 52 minutes of 1080p30 came to 95 MB, just under the limit. If a film is longer, split it into
  parts (each with its own `.srt`). Never shorten the content to fit a size limit.

### 4.6 Rendering and joining

- `QUALITY=l ./render.sh` renders 480p15 previews quickly. `./render.sh` renders the final 1080p30.
  `JOBS=4` scenes render in parallel.
- The join:
  1. concatenates the scene videos;
  2. pads each scene's audio to its video length, concatenates, and normalises loudness (EBU R128:
     -16 LUFS integrated, -1.5 dBTP true peak), then limits the level to -2 dBFS;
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
3. **Each picture's claim, computed.** List every beat where the narration states something a picture
   shows: "the blocks follow the classes", "the tokens reach the corners", "52 percent inside the
   squares", "both hexagons agree".
   - Compute that statement from the exact array the scene draws, after every reordering, scaling and
     selection, not from the results file.
   - Assert it in the scene code, so that a wrong picture stops the render:
     `assert inside_share(drawn, labels) > 0.3`. Write on screen the number the computation gives.
   - Compare it with the obvious baseline (chance, a uniform spread, a shuffled order). A picture whose
     number is close to the baseline shows nothing, whatever it looks like.
   - Beware data stored already sorted (a matrix saved together with its order): applying the order
     again shuffles it, and the result still looks like a matrix.
4. **Speech check:** `python tools/asr_check.py`.
   - Expect a median word error rate of about 0.03.
   - Read the 15 worst clips. Most differences are formatting ("65 percent" against "65%").
   - Fix real misreadings (a name, an acronym, a letter) with `TTS_FIX` and regenerate those clips.
5. **Sync and sound:** `python tools/av_check.py film.mp4`. Expect:
   - a median deviation of about 0.05 s between planned and actual clip starts, and no clip off by more
     than 0.3 s (except the very first clip, which has no silence before it);
   - no silence over 4 s;
   - integrated loudness of about -16 LUFS;
   - a true peak of about -1.5 dBFS, at most -0.5 (`render.sh` limits the level after the loudness
     normalisation, because the AAC encoder can push a sharp sound above 0 dBFS);
   - a film duration equal to the sum of the scenes.
6. **Streams:** h264 1920×1080 30 fps, AAC mono 48 kHz, mov_text subtitles tagged English (`av_check.py`
   prints them).
7. **Watch the joins:** play the transitions between chapters at full speed, plus the beginning and the
   end.

In your report, give the actual numbers. If a check failed or was skipped, say so.

---

## 6. Delivery

- **README** next to the film:
  - what it is, its duration and size;
  - the chapter table, with start times computed by adding up the scene durations (ffprobe);
  - how to re-render;
  - credits (reproduced figures and their licence, the voice model and its licence).
- **Commit** the sources, the film, the `.srt` and the README. `media/`, `voice/`, `timeline/` and
  `sheets/` are regenerated and stay out of the repository (the template's `.gitignore` does this).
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

The complete sources of the 52-minute reference film are in this repository, in
`ML_A/Project_Rabbit_Hull/video/`: 25 scenes and 258 beats, explaining a critical study of the paper
*Into the Rabbit Hull*. The film itself is `box_or_simplex.mp4` there. Read its `narration.py` to see the
level of detail and the gradual build-up this document asks for, and its scenes for richer animation
patterns. The template's `common.py` and `render.sh` are generalised from that film's.

---

## Appendix A: the files

In `video_creation/`:

| File | What it is | When to change it |
|---|---|---|
| `README.md` | the entry point: what is here, quick start | rarely |
| `INSTRUCTIONS.md` | this document | when a film teaches you something the next one should know |
| `setup.sh` | installs everything, then runs the self-test (Section 4.1) | when a tool changes |
| `selftest.sh` | makes the demo film in a temporary copy of the template, checks it, prints PASS or FAIL | rarely |
| `requirements.txt` | the Python packages, at the versions tested together | when you upgrade, and only if the self-test passes |
| `template/` | the starting point of every film: copy it, never work in it | when an improvement helps every film |

In `template/` (your copy of it is your film folder):

| File | What it does | Do you edit it? |
|---|---|---|
| `narration.py` | **The script.** `SCENES` lists the beats of every scene, in film order; `TTS_FIX` holds the respellings for the voice. `python narration.py` counts scenes, beats and words; `python narration.py KEY` prints what the voice will say for the beats whose key contains KEY. | yes: this is where you write the film |
| `scenes.txt` | the film order, one `file:SceneClass` per line; `render.sh`, `make_srt.py` and the checks read it | yes |
| `scenes_demo.py` | two demo scenes with the usual patterns: a formula built piece by piece, a moving point, a number read from a data file | read it, then delete it |
| `data/demo.json` | the demo's result file | delete it; put your own result files in `data/` |
| `common.py` | the house style (colours and their meanings, the font), text and shape helpers, and `RScene`: the narration timing (`say`, `hold`, `sync`, `reveal`, `end`) and the layout check | yes: the colour meanings, and helpers for patterns that repeat |
| `make_voice.py` | speaks every line of the script with Kokoro-82M and regenerates only the lines that changed; `VOICE` and `SPEED` choose the voice | rarely |
| `make_srt.py` | the subtitles, from the script and the timelines | no |
| `render.sh` | renders the scenes in parallel, then joins them into the film (Section 4.6); options `QUALITY`, `ONLY`, `SKIP_RENDER`, `JOBS`, `OUT`, `TITLE`, `CRF` | no |
| `tools/contact_sheet.py` | one frame at the end of every beat, tiled, with the layout warnings | no |
| `tools/asr_check.py` | the speech check: what a speech recogniser hears, against the script | no |
| `tools/av_check.py` | sync, silences, loudness and streams of the joined film | no |
| `.gitignore` | keeps the generated folders out of the repository | no |
