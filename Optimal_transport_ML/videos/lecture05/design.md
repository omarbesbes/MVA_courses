# Lecture 5 film: learning design

Film about Lecture 5 of *Optimal Transport for Machine Learning* (MVA / IASD 2026–2027, lecture of
K. Nadjahi, 28 October 2026): sliced optimal transport.

## Sources

- The lecturer's notes *Sliced Optimal Transport* (`../../course material exercices and one slides/
  sliced_o_t_notes.pdf`, 5 pages). This fixes what is taught and in which order: the slicing operator
  p_u(x) = ⟨x, u⟩ and the slice of a measure (Def. 1, property (1)); the sliced distance as an average over
  the uniform law on the sphere (Def. 2, Remarks 1–3); SW_p is a distance (Thm. 1: symmetry, Minkowski,
  Fourier); SW_p^p ≤ c_{d,p} W_p^p by the projected plan (Prop. 1, Remark 4 with the reverse bound on a ball);
  Monte Carlo over K directions (§2: sample, project, sort and average), normalised Gaussian vectors are
  uniform on the sphere (Prop. 2), cost O(Kdn + Kn log n) (Remark 5).
- The lecturer's slides (`sliced_o_t_slides.pdf`, 12 numbered frames + references + one extra frame):
  OT as a loss for generative models (WGAN, WAE), sort and match on the line, OT as a linear program in
  O(n³) (~10⁷ operations for n = 256), the curse of dimensionality (Dudley, n^(−1/d)), the Radon transform and
  tomography, colour transfer (IDT, Pitié et al. 2007), sliced GANs (Wu et al. 2019, FID scores), the
  experiment W₂ vs SW₂ on samples of N(0, I_d), the dimension-free rate n^(−1/(2p)), the Monte Carlo error.
- The exercise sheet (3 exercises): isotropic Gaussians (SW₂ = |σ − τ|, W₂ = √d |σ − τ|); projected plans
  (a plan, but not always optimal); the translation decomposition SW₂² = ‖u − v‖²/d + SW₂²(μ₀, ν₀).
- The course book OT4ML (`../../ressources/OT4ML.pdf`) for what the notes only cite: c_{d,p} = κ_{d,p}
  with κ_{d,2} = 1/d (Prop. 11.24), the dimension-free rate and its proof for SW₁ (Thm. 10.16, Remark 10.17),
  the Gaussian formula (Prop. 11.30), max-sliced (Def. 11.32, Prop. 11.33), the sliced flow (§16.2).
- The study deck `../../slides/Lecture05_Sliced.tex` and the study guide `../../v2/` (Lesson 5), which give the
  running examples (the cross, the two diagonals of a square, the pair of exercise 2) and the notes on the
  sources.

What belongs to the course (notes, slides, sheet, book) and what was computed for this film
(`data/compute.py`: quadratures over the circle, the Monte Carlo error curve, the recomputed experiment of
slide 11, the shift signal, the blob-to-ring flow, the procedural colour transfer, the toy generator) is kept
apart in the narration ("the notes prove", "the slide shows", "one can check", "in this toy").

Two slips of the sources are corrected on screen, gently and with a check: the Monte Carlo error bound of
slide 12 lacks a square root (error √(Var/K), not Var/K: measured errors on the cross); and the second line of
the notes' triangle-inequality proof is an inequality, not an equality. The other notes on the sources (the
"d > 2" of Dudley is for W₁; the n^(−1/(2p)) rate is a worst case; the Fourier line (9)) are mentioned only
where they matter, or in the README.

Not covered, said in the report: Radon barycenters, lifted plans and Min-SW, generalized slicing, the
Gaussian closure of the sliced flow, the topology proof of OT4ML Prop. 11.24 (stated, not proved), the
Hilbert embedding of SW₂ (kernels).

## Audience and conventions (decided here; say so in the report)

- A student who knows school mathematics: sums, averages, the plane and vectors, angles, cos and sin, the
  bell curve, a little probability (an average, a variance). What is needed from Lectures 1–4 (a distribution
  as a cloud of weighted points, a transport plan, W_p, monotone matching on the line, the W₂ formula for two
  Gaussians) is recalled with a picture where it is first needed.
- English. The two distributions are μ (orange) and ν (blue), as in the notes and slides. A direction is a
  unit vector θ; the slice of μ along θ is (p_θ)♯μ, abbreviated μ^θ as on the slides. W_p is the exact
  distance, W_p^p its cost; SW_p the sliced distance. K directions, n points, dimension d; c_{d,p} as in the
  notes. Quadratic cost |x − y|² for W₂.
- Two parts (two files, each under 100 MB). Part 1: the idea and the distance (chapters 1–5). Part 2: what
  slicing costs and gives (chapters 6–9).

## End state: at the end, the viewer can explain …

1. why exact transport is a poor loss for machine learning: a linear program in O(n³) per evaluation
   (about 1.7·10⁷ for a batch of 256), and from samples an error that shrinks like n^(−1/d) (halving it
   needs 2^d times more points: 1024 in dimension 10);
2. why the line is the exception: sort both lists and match by rank (W₂² = 3 on {0, 3, 5, 6} vs
   {1, 2, 4, 9}, the best of 24 matchings, the worst costing 29), with the uncrossing argument; and that no
   such sorting exists in the plane (cost 9 against 1);
3. slicing: a direction θ, the coordinate ⟨θ, x⟩, the slice μ^θ as the push-forward (weights travel,
   collisions add up), the change of variables (mean of the slice = projection of the mean: 5/3), slices of
   a Gaussian N(⟨θ, m⟩, θᵀΣθ) and of a density, the Radon transform and the CT scanner;
4. the definition of SW_p (average of W_p^p over uniform directions on the sphere, then the p-th root), why
   the sphere (θ and 2θ give the same line but costs times 2^p; integrating over all vectors diverges), and
   how to compute it by hand on the cross (profile 1 − |sin 2φ|, SW₂² = 1 − 2/π ≈ 0.36 against W₂² = 2), on
   Diracs and translations (SW₂ = ‖z‖/√d, using E[θθᵀ] = I/d);
5. why SW_p is a distance: symmetry and triangle inequality slice by slice plus Minkowski; separation through
   the Fourier transform of the slices (Fourier slice identity, every frequency lies on one line through the
   origin, injectivity), and why finitely many directions are not enough (the two diagonals of a square:
   SW₂² = 1/2 − 1/π ≈ 0.18, both axes blind);
6. the comparison SW_p^p ≤ c_{d,p} W_p^p by projecting an optimal plan (exercise 2a) and averaging each
   arrow over directions (c_{d,2} = 1/d, so SW₂ ≤ W₂/√d, equality for translations and isotropic
   Gaussians); that the projected plan need not be optimal (exercise 2b: cost 1 against 0 along e₁; optimal
   for 79.5 % of directions); and that the reverse bound on a ball has a tiny power: same convergent
   sequences, not proportional values;
7. Gaussians: exercise 1 (SW₂ = |σ − τ|, W₂ = √d |σ − τ|: 1 against 10 in dimension 100) and exercise 3
   (SW₂² = ‖u − v‖²/d + SW₂² of the centred versions: 8.20 = 8 + 0.20);
8. the Monte Carlo estimate with K random directions (sample, project, sort and average; 3 directions give
   0.42 on the cross), why a normalised Gaussian vector is a uniform direction (the bell is round) and why a
   normalised cube point is not (0.040 against 0.028 near the diagonal), the cost O(Kdn + Kn log n) (1.6·10⁷
   against 10¹²), and the error √(Var/K) (cross: 0.31/√K; 10× more accuracy costs 100× more directions;
   the slide's Var/K is too small);
9. the dimension-free rate: on samples of N(0, I_d), W₂ stays at 7.6 in dimension 50 with 1000 points
   while SW₂ is 0.08 in every dimension; why (the slice of a sample is a sample of the slice; on the line
   the empirical CDF errs by at most 1/(2√n)); and the caveat (a unit shift has SW₂ = 1/√d: 0.18 measured
   in dimension 50 against a noise of 0.11);
10. what slicing is used for: colour transfer (IDT = iterated sort-and-match in rotated colour axes), the
    sliced flow (moving points by sorting reaches the target, not the optimal matching), generative models
    trained with a sliced loss (toy generator; slide 10: FID 5.5 against 7.5), and the max-sliced variant
    (SW ≤ MaxSW ≤ W).

## Concept inventory (introduced at → used in)

| Concept | Introduced (scene) | Used in |
|---|---|---|
| point cloud as a distribution (weights 1/n), μ orange, ν blue | S01 | everywhere |
| transport plan, matching (equal weights), cost, W₂ and W_p (recall) | S01 | everywhere |
| generative model (noise → network → samples), loss between model and data | S01 | S03, S26 |
| linear program, O(n³), operation counts | S02 | S04, S22 |
| samples, empirical distribution, estimation error, n^(−1/d) | S02 | S23–S24 |
| sort and match (rank), O(n log n) | S04 | S06, S09, S20, S25 |
| uncrossing | S04 | S18 |
| direction (unit vector), dot product, coordinate along θ | S05 | everywhere after |
| slice μ^θ = (p_θ)♯μ, weights travel, collisions | S06 | everywhere after |
| change of variables (average over the slice = average of g(⟨θ, x⟩)) | S06 | S16, S19 |
| random-variable view: X ∼ μ ⇒ ⟨θ, X⟩ ∼ μ^θ | S06 | S16, S23 |
| Gaussian in the plane, covariance, slice N(⟨θ, m⟩, θᵀΣθ) | S07 | S19, S21, S23 |
| density, slice of a density, Radon transform, tomography | S07 | S12 |
| slicing commutes with translation; stretching θ stretches the slice | S07 | S10, S17, S19 |
| uniform direction (angle uniform in the plane; sphere, area) | S08 | S10, S17, S21 |
| SW_p definition, p-th power then root | S08 | everywhere after |
| the cross (running example) and its profile 1 − abs(sin 2φ) | S09 | S11, S17, S20, S22, S26 |
| each direction has its own matching | S09 | S18, S25 |
| why the sphere | S10 | — |
| E[θθᵀ] = I/d (average of cos² is 1/2) | S10 | S17, S19, S24 |
| SW₂ of a translation = ‖z‖/√d | S10 | S17, S19, S24 |
| distance axioms; Minkowski (triangle inequality of an average) | S11 | S12, S23 |
| almost every direction; continuity in θ | S12 | S13 |
| Fourier transform (averages of waves), injectivity, Fourier slice identity | S12 | S13 |
| Cramér–Wold, the two diagonals; pseudo-distance with finitely many directions | S13 | S20 |
| projected plan (exercise 2a) | S16 | S17, S18 |
| c_{d,p}, rotation invariance, SW₂ ≤ W₂/√d | S17 | S18, S19, S24 |
| exercise 2b; projected plan not optimal | S18 | — |
| reverse bound on a ball; same convergent sequences | S18 | S27 |
| exercise 1 (isotropic Gaussians), exercise 3 (translation decomposition) | S19 | S24 |
| Monte Carlo estimate, unbiased, variance, √(Var/K) | S20, S22 | S23, S24 |
| normalised Gaussian vector; cube trap | S21 | S22 |
| cumulative distribution function (CDF), binomial count | S23 | — |
| colour cube, IDT | S25 | S26 |
| sliced flow (gradient of SW₂²) | S25 | S26 |
| sliced loss for a generator; FID | S26 | — |
| max-sliced | S26 | S27 |

## Conclusions and their support

| Conclusion | Supported in |
|---|---|
| exact transport is too costly for training (n³ ≈ 1.7·10⁷ per step) | S02 (LP size, counts) |
| from samples, W_p converges like n^(−1/d) | S02 (slide 7 statement, meaning of 2^d); S23 (measured curves) |
| sorting is optimal on the line | S04 (24 matchings; uncrossing identity) |
| the mean of the slice is the projection of the mean | S06 (property (1), 5/3) |
| SW₂² of the cross is 1 − 2/π | S09 (profile computed by sorting, average of abs(sin)) |
| integrating over ℝ^d diverges | S10 (costs ×r^p for the same line) |
| SW₂(translation) = ‖z‖/√d | S10 (E[θθᵀ] = I/d) |
| SW_p is a distance | S11 (slice-wise + Minkowski), S12 (Fourier) |
| finitely many directions do not separate | S13 (diagonals on the axes) |
| SW_p^p ≤ c_{d,p} W_p^p | S16 (projected plan), S17 (average of each arrow) |
| the bound can be strict | S18 (exercise 2b) |
| SW and W have the same convergent sequences, not proportional values | S18 (reverse bound with power 1/(d+1)) |
| SW₂ = |σ − τ| for isotropic Gaussians | S19 (every slice is N(0, σ²)) |
| normalised Gaussian vectors are uniform | S21 (round density) |
| Monte Carlo error ~ √(Var/K), not Var/K | S22 (variance of an average; measured curve) |
| SW₂ from samples converges at the same rate in every dimension | S23 (curves; slice of sample = sample of slice; binomial) |
| a shift is diluted by √d | S24 (measured 0.72, 0.33, 0.18) |
| the sliced flow reaches the target but not the optimal matching | S25 (22 of 60 agree) |

## Colours (one meaning each, the whole film; in common.py)

| Colour | Meaning |
|---|---|
| orange `SRC` | μ: the first distribution, its points, its slices, generated samples, the moving cloud |
| blue `TGT` | ν: the second distribution, its points and slices, the data |
| green `PLAN` | a matching or transport plan (pairs, arrows of moved mass, flow paths) |
| purple `DIR` | a direction θ, the line it spans, the circle of directions, random directions |
| teal `SLICED` | sliced quantities: the per-direction cost profile, SW and its estimates |
| grey `COST` | exact transport: W, the cost of a plan, the cost matrix |
| red `BAD` | a counterexample, a wrong method, an error |
| yellow `ACC` | section numbers, highlights, the key result of a beat |

## Vocabulary (one word per concept)

point cloud · distribution · direction (unit vector θ) · coordinate along θ · slice (the distribution on the
line) · project (a point) · sort and match · matching (pairs with equal weights) · plan · cost · exact
distance W · sliced distance SW · profile (cost per direction) · Gaussian · Monte Carlo estimate ·
random direction · sample · rate · flow.
