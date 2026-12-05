# Lecture 6 film: learning design

Film about Lecture 6 of *Optimal Transport for Machine Learning* (MVA / IASD 2026–2027, lecture of
J. Delon, 4 November 2026): dynamic optimal transport and flow matching.

## Sources

No lecture notes exist for this lecture. The content of the lecture, as given by the course resources:

- the course book *Optimal Transport for Machine Learners* (OT4ML, `../../ressources/OT4ML.pdf`): §14.1–14.3
  (continuity equation, Benamou–Brenier, convex form, dual, numerics, Schrödinger), §16.1 (flow matching,
  Tweedie, diffusion, optimality), §12.2 (multimarginal);
- the exercise sheet *Flow Matching and Dynamic Optimal Transport* (5 exercises);
- the course's study deck `../../slides/Lecture06_Dynamic_FlowMatching.tex` and the study guide
  `../../v2/` (Lesson 6), which quote the book and solve the sheet.

What is the course's (book or sheet) and what was derived by the study guide is kept apart in the narration:
"the course book proves", "exercise 3 of the sheet", against "one can check" for the cost chain, the reflow
fixed point and the three-atom cells (computed for this film, `data/compute.py`).

## Audience and conventions (decided here; say so in the report)

- A student who knows school mathematics: derivatives and integrals, vectors and the dot product, the bell
  curve, a random variable and its average. Nothing of optimal transport is assumed: the notions of
  Lectures 1–4 (distribution, transport map, cost, W₂, monotone maps, McCann's interpolation, Kantorovich
  potentials, symmetric matrices as optimal linear maps) get a short introduction with a picture where they
  are first needed.
- English. Noise at t = 0, data at t = 1 (as the sheet). The action has no ½ (as the book), so its minimum
  is W₂².
- Two parts (two files, each under 100 MB): Part 1 dynamic OT, Part 2 flow matching and diffusion.

## End state: at the end, the viewer can explain …

1. what a distribution in motion is, seen in two ways (particles following a velocity field; a density
   changing at fixed places), and why the continuity equation ∂ₜρ + div(ρv) = 0 says that mass is conserved
   (in 1D: what flows in at a minus what flows out at b);
2. that one motion of the density can be produced by many velocity fields (a Gaussian blob turning on
   itself), that on the line the velocity is unique, and that the cheapest one has no swirl (a gradient);
3. why one particle needs an action of at least |y − x|² to go from x to y in unit time, with equality only
   for the straight line at constant speed (square of the average ≤ average of the squares);
4. the Benamou–Brenier theorem (W₂² = least action of a motion from α₀ to α₁; the minimiser is McCann's
   interpolation) and its two-step proof;
5. on N(0,1) → N(4,2²): the (m, σ) plane, the actions 17, 18.33, 25, 22.67 and 46.07 of five motions, and
   why the action punishes changes of speed;
6. why the problem becomes convex with the momentum m = ρv, what the dual says (prices φ obeying a
   Hamilton–Jacobi inequality; optimal v = ½∇φ; Kantorovich potentials), and how a grid solver works;
7. what a generative model does (move noise onto data), the three things a network can learn, and why
   generative does not mean optimal (4 + 2z versus 4 − 2z: 17 against 25);
8. flow matching: pairs, segments, the averaged velocity E[X₁ − X₀ | Xₜ = x], why it moves the right
   distribution, why plain least squares learns it, why the loss stays above zero, and how sampling works
   (and why one Euler step lands on the data mean);
9. the two-atom example (tanh field, curved non-crossing trajectories, map sign(x)) and the cost chain
   W₂² ≤ cost of the flow map ≤ action ≤ cost of the pairs, with its three reasons;
10. diffusion models: the score, Tweedie's identity (denoiser = z + σ² × score), why score, denoiser and
    velocity carry the same information, ODE versus SDE sampling, and that schedules change the trajectories
    but not the final map;
11. when the flow map is optimal: always on the line; for Gaussians iff the covariances commute (hidden
    rotation: 0.901 against 0.771); with an optimal coupling; why it must fail sometimes (affine changes,
    sheet Ex. 1–2); what minibatch OT and reflow do (straight is not optimal); three atoms: 5.7% of the mass
    goes elsewhere;
12. what a Schrödinger bridge is (entropic coupling of the endpoints + Brownian bridges; ε → 0 gives
    McCann);
13. what multimarginal transport is, and why the barycenter of two distributions is McCann's interpolation.

## Concept inventory (introduced at → used in)

| Concept | Introduced (beat) | Used in |
|---|---|---|
| distribution, density, mass 1, samples | S01 `dist_*` | everywhere |
| Gaussian N(m, σ²) | S01 `dist_gauss` | everywhere |
| random variable, average E | S01 `dist_rv` | S05, S08, S17+ |
| transport map, push-forward | S02 `map_*` | S04, S09, S16, S27 |
| cost of a map, optimal map, W₂² | S02 `map_cost`… | S08–S10, S22, S29 |
| monotone map on the line (no crossing) | S02 `map_line` | S04, S28 |
| W₂² of two Gaussians on the line | S02 `map_gauss` | S10 |
| coupling (rule to draw pairs), independent | S02 `map_coupling` | S09, S18, S31 |
| McCann's interpolation vs mixture | S03 | S08–S10, S31, S34 |
| time t ∈ [0,1], velocity field, trajectory, ODE | S04 | everywhere after |
| flow map T_t | S04 `vel_flowmap` | S09, S19, S22 |
| trajectories never cross | S04 `vel_nocross` | S19, S28 |
| partial derivative ∂ₜ, density at a fixed place | S05 `cont_eulerian` | S05–S06, S13 |
| flux ρv, mass balance, continuity equation | S05 | S06, S11, S19 |
| divergence (2D) | S05 `cont_2d` | S06, S11 |
| probe function, expectation form | S05 `cont_probe` | S13, S19 |
| gradient ∇f | S06 `many_gradient` | S06, S13, S23–S25 |
| non-uniqueness (rotation), 1D uniqueness | S06 | S25 |
| kinetic energy, action | S07 | S08–S10, S22 |
| square of average ≤ average of squares (Jensen) | S07 `one_jensen` | S09, S22 |
| Benamou–Brenier | S08 | S09–S13, S31 |
| (m, σ) plane, energy ṁ² + σ̇² (dot = rate of change) | S10 `gp_particle` | S10 |
| length of a motion (∫ √energy), action ≥ length² | S10 `gp_recap` | S10 |
| convex function | S11 `cvx_bowl` | S11–S12 |
| momentum m = ρv, perspective m²/ρ | S11 | S12 |
| staggered grid, splitting, projection | S12 | — |
| potentials (prices), Hamilton–Jacobi | S13 | — |
| Kantorovich potentials (Lecture 4) | S13 `dual_kanto` (re-anchor) | — |
| generative model, noise, three representations | S16 | S17–S35 |
| conditional expectation + 3 properties | S17 | S18–S25 |
| interpolation X_t, segments, FM field | S18 | S19–S35 |
| least squares, loss floor C | S21 | S31 |
| Euler steps | S21 `tr_euler` | S31 |
| cost chain | S22 | S28, S31 |
| score ∇log ρ | S23 | S24–S26 |
| Tweedie, denoiser | S24 | S25 |
| SDE, random kicks, schedule | S26 | S33 |
| Brenier's theorem (named) | S02 `map_w2` | S27 `opt_test` |
| Brenier test: symmetric, positive stretches | S27 (re-anchor L1) | S29–S31 |
| matrix as linear map (rows dot x), symmetric = stretch along perpendicular axes | S27 `opt_matrix`, `opt_sym` | S29–S31 |
| covariance ellipse | S29 `ga_cov` | S29–S31 |
| commuting covariances (shared axes) | S29 | S30 |
| minibatch OT, reflow | S31 | — |
| cells (which atom), Laguerre cells (L4) | S32 | — |
| Brownian motion, bridge, entropic OT | S33 | — |
| barycenter, multimarginal | S34 | — |

## Conclusions and their support

| Conclusion | Supported in |
|---|---|
| W₂² = least action (BB) | S07 (one particle), S09 (proof), S10 (numbers) |
| least-energy velocity is a gradient | S06 (rotation costs energy, sum of energies) |
| problem convex in (ρ, m) | S11 (counterexample in (ρ, v), level sets) |
| optimal v = ½∇φ, potentials are Kantorovich | S13 (Young, equality case; running example 17) |
| FM field moves α_t | S17 (tower), S19 (proof) |
| least squares learns the field; loss floor > 0 | S17 (best predictor), S21 (Pythagoras) |
| one Euler step → data mean | S21 (v₀ = E[X₁] − x) |
| cost chain | S07/S09 (Jensen), S17 (averaging shrinks energy), S22 |
| score, denoiser, velocity same information | S24 (Tweedie proof), S25 (formula, check 0.36) |
| 1D: always optimal | S04 (no crossing), S02 (monotone optimal), S28 |
| Gaussians optimal iff commute | S29 (book's Prop. 16.8 stated, example computed) |
| FM must fail sometimes | S30 (Ex. 1 symmetry, Ex. 2 shear, numbers) |
| OT coupling → McCann, C = 0 | S31 (no crossing, nothing to average) |
| reflow can stop at a non-optimal map | S31 (positive eigenvalues, no crossing, numbers) |

## Colours (one meaning each, the whole film; in common.py)

| Colour | Meaning |
|---|---|
| orange `SRC` | the starting distribution α₀ / the noise |
| blue `TGT` | the target distribution α₁ / the data |
| green `FLOW` | a motion: flow trajectories, velocity arrows, intermediate densities, learned flow |
| purple `OPT` | the optimal motion / map: McCann, Brenier, the geodesic |
| grey `PAIR` | training pairs and their straight segments |
| pink `SCORE` | the score and the denoiser |
| red `BAD` | a useless or wasteful thing: the swirl, the mixture path, a non-optimal excess |
| yellow `ACC` | section numbers, highlights, the key result of a beat |

## Vocabulary (one word per concept)

particle (a bit of mass) · trajectory (of a particle) · motion (of a distribution, α_t from α₀ to α₁) ·
velocity field · flow map · density · flux · energy (at one time) · action (energy summed over time) ·
cost (average squared displacement of a map or a coupling) · coupling (a rule to draw pairs) · segment
(straight line of a pair) · McCann's interpolation · flow-matching field · score · denoiser · momentum ·
potential.
