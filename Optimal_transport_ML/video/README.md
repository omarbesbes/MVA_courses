# Optimal Transport in 3 minutes (Manim)

A short animated explainer of optimal transport with a spoken voice-over, written with
[Manim Community](https://www.manim.community/). On-screen captions summarise each step, so it also
works with the sound off. Notation follows the course slides (α, β, T#α, P ∈ U(a,b), ⟨C,P⟩).

Video: [`optimal_transport_3min.mp4`](optimal_transport_3min.mp4) (1080p60, 3:14, 16 MB, narrated)

| Time | Scene | What it shows |
|------|-------|---------------|
| 0:00 | `S1_Hook` | Monge (1781): grains from a pile of sand flow into a hole |
| 0:24 | `S2_Monge` | Discrete Monge: 6 + 6 points, matchings and their cost, the optimal one has no crossings, the Monge problem, a map that cannot split mass |
| 0:57 | `S3_Kantorovich` | Transport plans with unequal masses, the coupling matrix with its marginals, the linear program L_C(a,b) |
| 1:33 | `S4_Wasserstein` | W_p; slide a bump away: TV saturates, W₂ = τ keeps growing; mixture vs displacement interpolation |
| 2:05 | `S5_Sinkhorn` | Entropic OT, P = diag(u) K diag(v), Sinkhorn iterations, the plan sharpening as ε → 0 |
| 2:37 | `S6_Applications` | Noise → two moons via an OT assignment, ML applications, recap |

## Voice-over

The script is in [`narration.py`](narration.py): one line per beat, keyed by name. The scenes call
`self.say(key)` (or `caption(..., say=key)`), which starts the clip and holds the picture until it ends,
so the timing follows the voice. Edit a line, regenerate, re-render.

The voice is [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M) (open weights, Apache-2.0), voice
`af_heart`, run offline through `kokoro-onnx`. `TTS_FIX` in `narration.py` respells a few words for the
speech engine only (years as spoken, "Monge", "Cuturi", the letter "a").

```bash
pip install kokoro-onnx soundfile
# model files (~350 MB): kokoro-v1.0.onnx and voices-v1.0.bin, e.g. from
# https://huggingface.co/fastrtc/kokoro-onnx, into ./models (or point KOKORO_DIR at them)
python make_voice.py               # writes voice/*.wav and voice/durations.json (only changed lines)
VOICE=am_michael python make_voice.py   # another Kokoro voice; SPEED=1.0 for slower speech
```

Without `voice/` the scenes still render, silent, with reading pauses instead.

## Render

```bash
pip install manim scipy        # also needs LaTeX (latex, dvisvgm), ffmpeg and the Inter font
./render.sh                    # 1080p60 -> optimal_transport_3min.mp4
QUALITY=l ./render.sh          # quick 480p15 preview
```

`render.sh` renders with `--disable_caching`: manim's cache shifts its clock for reused animations,
which would put the narration in the wrong place. For a single scene:
`manim -ql --disable_caching ot_explainer.py S3_Kantorovich`.

All numbers on screen are computed, not drawn by hand: brute force over the 720 matchings (Monge),
the north-west-corner plan (optimal in 1D for convex costs), the exact Gaussian TV and W₂, the
quantile-function (McCann) interpolation, log-domain Sinkhorn, and a Hungarian assignment for the point cloud.
