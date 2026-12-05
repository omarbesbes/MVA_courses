# Video creation

Everything an agent needs to make a narrated, animated explanation video of a paper, a lecture, a research
project or a single concept, that a viewer with no background can follow and fully understand. The method
and the tools come from the 52-minute reference film in `ML_A/Project_Rabbit_Hull/video/`.

## Read this first

- **Read `INSTRUCTIONS.md` completely before doing anything else.** It is the method: how to make the
  subject understood (the most important part), then how to build, check and deliver the film.
- **There is no limit on the length of the video.** It is as long as a newcomer needs to understand
  everything: 10 minutes, 45 minutes or two hours. Never shorten an explanation to make the film shorter.
- **There is no limit on your thinking time either.** Study all of the material, plan the teaching, and
  review the script again and again until a full pass finds nothing. The best plan matters more than speed.
- The only measure of success: at the end, the viewer understands 100% and was never lost on the way.

## What is here

| Path | What it is |
|---|---|
| `INSTRUCTIONS.md` | the method: pedagogy, technical pipeline, checks, delivery, viewer feedback |
| `setup.sh` | installs everything (system packages, Python environment, voice and speech models), then runs the self-test |
| `selftest.sh` | makes the 35-second demo film in a temporary folder and checks it: PASS or FAIL for each check |
| `requirements.txt` | the Python packages, at the versions tested together |
| `template/` | the starting point of every film: script, style, timing, voice, subtitles, rendering, checks and two demo scenes |

## Quick start

From the root of the repository:

1. Install and test everything, once per machine or container. Start it first, in the background, and
   study the material meanwhile:

   ```bash
   bash video_creation/setup.sh
   ```

2. In every new shell:

   ```bash
   source video_creation/env.sh
   ```

3. Start the film from a copy of the template, next to the material it explains (never work inside
   `template/` itself):

   ```bash
   cp -r "$VIDEO_TEMPLATE" path/to/project/video
   ```

4. Follow `INSTRUCTIONS.md`: study, learning design, script, script review, then voice, scenes, rendering,
   verification and delivery.

## Tested

In December 2026, in a cloud container (Ubuntu 24.04, Python 3.13; manim 0.22.1, kokoro-onnx 0.6.1,
faster-whisper 1.2.1):

- `setup.sh` from scratch (new Python environment, both models downloaded) took 1 min 51 s, self-test
  included. The system packages were already installed there; on a bare container, installing LaTeX adds
  several minutes. A second run on the ready machine took 1 min 16 s.
- The self-test passed at 480p and at 1080p: median sync deviation 0.05 s, no clip off by more than 0.3 s,
  loudness -16.6 LUFS, a word error rate of 0 in the speech check, no layout warnings. After a limiter
  was added to the join, the 480p self-test passed all 12 checks, with a true peak of -1.5 dBFS.
- The same pipeline made the 52-minute reference film.
