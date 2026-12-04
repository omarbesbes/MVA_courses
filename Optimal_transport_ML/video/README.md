# Optimal Transport in 3 minutes (Manim)

A 3-minute animated explainer of optimal transport, written with [Manim Community](https://www.manim.community/).
No voice-over: the story is carried by on-screen captions. Notation follows the course slides
(α, β, T#α, P ∈ U(a,b), ⟨C,P⟩).

Video: [`optimal_transport_3min.mp4`](optimal_transport_3min.mp4) (1080p60, 2:59, 11 MB)

| Time | Scene | What it shows |
|------|-------|---------------|
| 0:00 | `S1_Hook` | Monge (1781): grains from a pile of sand flow into a hole |
| 0:24 | `S2_Monge` | Discrete Monge: 6 + 6 points, matchings and their cost, the optimal one has no crossings, the Monge problem, a map that cannot split mass |
| 0:54 | `S3_Kantorovich` | Transport plans with unequal masses, the coupling matrix with its marginals, the linear program L_C(a,b) |
| 1:23 | `S4_Wasserstein` | W_p; slide a bump away: TV saturates, W₂ = τ keeps growing; mixture vs displacement interpolation |
| 1:58 | `S5_Sinkhorn` | Entropic OT, P = diag(u) K diag(v), Sinkhorn iterations, the plan sharpening as ε → 0 |
| 2:27 | `S6_Applications` | Noise → two moons via an OT assignment, ML applications, recap |

## Render

```bash
pip install manim scipy        # also needs LaTeX (latex, dvisvgm), ffmpeg and the Inter font
./render.sh                    # 1080p60 -> optimal_transport_3min.mp4
QUALITY=l ./render.sh          # quick 480p15 preview
```

Single scene: `manim -ql ot_explainer.py S3_Kantorovich`.

All numbers on screen are computed, not drawn by hand: brute force over the 720 matchings (Monge),
the north-west-corner plan (optimal in 1D for convex costs), the exact Gaussian TV and W₂, the
quantile-function (McCann) interpolation, log-domain Sinkhorn, and a Hungarian assignment for the point cloud.
