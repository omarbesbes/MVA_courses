# Lecture 4 film: learning design

Film about Lecture 4 of *Optimal Transport for Machine Learning* (MVA / IASD 2026–2027, lecture of
J. Delon, 21 October 2026): duality, c-transforms, Brenier's theorem, semi-discrete transport, W₁ and
Wasserstein GANs.

## Sources

- The handwritten notes of the lecture, *Séance 4 — Dualité, c-transformées, semi-discret, W1 et WGAN*
  (`../../OT_notes_manuscrites_annotees.pdf`, pages 50–58). This fixes what was taught and in which order:
  discrete dual through the Lagrangian (min–max swap), complementary slackness, Kantorovich duality for
  measures, c-transforms and their Lipschitz regularity, the quadratic case (Legendre transform, link with
  Brenier), semi-discrete transport (φ_v, E(v), Laguerre cells, gradient b_j − α(L_j(v))), W₁
  (Kantorovich–Rubinstein), WGAN (critic, weight clipping, gradient penalty, JS saturates).
- The course book *Optimal Transport for Machine Learners* (OT4ML, `../../ressources/OT4ML.pdf`): §5.1
  (Prop. 5.2 discrete duality, Prop. 5.3 complementary slackness), §5.2 (Prop. 5.5 Kantorovich duality,
  Prop. 5.7), c-transforms (Def. 5.8, Prop. 5.9, 5.10, 5.14), Prop. 5.12 and Remark 5.13 (Brenier), §6.3
  (Laguerre cells Def. 6.7, gradient Prop. 6.9, stochastic ascent Prop. 6.10), §6.4 (quantization,
  Prop. 6.12, 6.13), §6.5 (Prop. 6.17, Kantorovich–Rubinstein), §7.1 (TV as a dual norm), §7.4 (GANs via
  duality, Remark 7.26 on weight clipping).
- The exercise sheet *Wasserstein Distances and duality* (3 exercises: TV and the 0/1 cost; W₁ against TV
  on a finite space; the algebra of c-transforms).
- The study deck `../../slides/Lecture04_Duality.tex` and the study guide `../../v2/` (Lesson 4), which
  give the running examples (shipping 3 → 3 with value 4.4, U[0,1] → ⅓δ₀ + ⅔δ₁, the two bells) and solve
  the sheet.

What belongs to the course (lecture, book, sheet) and what was computed for this film (`data/compute.py`:
the colleague's plan and its cycle, alternating best answers, the rate −2, the 2-D Laguerre ascent, the
Lloyd trap, the toy critic) is kept apart in the narration ("the course book proves" against "one can
check", "in this toy").

Not covered, said in the report: the study guide's extra lessons on φ-divergences beyond KL and JS, MMD,
and Gaussian mixtures (MW₂); they are not in the handwritten lecture.

## Audience and conventions (decided here; say so in the report)

- A student who knows school mathematics: sums, derivatives and integrals, the line and the plane, the bell
  curve. The notions of Lectures 1–3 that are needed (discrete distribution, transport plan, cost matrix,
  linear program, coupling, W_p, monotone plans on the line, the W₂ formula for two bells) get a short
  recap with a picture where they are first needed.
- English. Prices f (source side) and g (target side), admissible when f(x) + g(y) ≤ c(x, y); the bill is
  ⟨f, a⟩ + ⟨g, b⟩ (∫f dα + ∫g dβ). Semi-discrete prices are a vector v (as in the lecture), v_j = g(y_j).
- Quadratic cost c(x, y) = |x − y|² (no ½). Brenier potential φ = (|x|² − f)/2 and ψ = (|y|² − g)/2, so
  that admissibility reads φ(x) + ψ(y) ≥ ⟨x, y⟩ and ψ = φ* (the lecture writes c = −⟨x, y⟩, φ = −f:
  the same up to the constant terms).
- Two parts (two files, each under 100 MB). Part 1: prices that certify a plan (chapters 1–4). Part 2:
  what duality gives (chapters 5–8).

## End state: at the end, the viewer can explain …

1. the discrete transport problem (supplies a, demands b, cost matrix C, plan P with row and column sums,
   cost ⟨C, P⟩, a linear program) and why checking that a plan is optimal is a real question;
2. the dual problem as a shipping company's price list (loading f_i, unloading g_j, the rule
   f_i + g_j ≤ C_ij, the bill ⟨f, a⟩ + ⟨g, b⟩), with the shipping example: 3.6 (cheap), 4.9 (inadmissible),
   4.4 (best);
3. weak duality in one line (bill = Σ(f_i + g_j)P_ij ≤ Σ C_ij P_ij) and why a matching bill is a
   certificate of optimality; strong duality (Prop. 5.2) and where the dual comes from (the Lagrangian:
   a max that acts as a wall, then swapping min and max);
4. complementary slackness (goods only on zero-slack routes), how to compute the prices from a plan by
   walking along its routes, and how a negative slack refutes a plan and shows the improving cycle
   (4.6 → 4.4);
5. that prices are defined up to a shift (f + t, g − t), that they are marginal costs (moving supply from
   warehouse 2 to warehouse 1 changes the optimal cost at rate f₁ − f₂ = −2), and that the optimal cost is
   convex in the supplies;
6. Kantorovich duality for distributions (compact spaces, continuous cost; potentials), on the running
   example U[0,1] → ⅓δ₀ + ⅔δ₁ (cost 1/9, prices g = (0, ⅓), f = min(x², (x − 1)² − ⅓), bill 1/9);
7. the slack landscape: the plan lives where the slack is zero; potentials do not move mass, they forbid
   routes (two bells: the valley y = 1 + 2x is the optimal map);
8. the c-transform as the best answer to a price list (column minima; lower envelope), the semi-dual,
   c-concave potentials, the rules of exercise 3, why alternating best answers can stall (4.2 < 4.4), and
   why c-transforms are as regular as the cost (Lipschitz lemma);
9. Brenier's theorem and its proof from duality: the quadratic cost reduces to the correlation, the
   c-transform becomes the Legendre transform, so the potential φ is convex, the plan lives on the contact
   set y ∈ ∂φ(x), and a density gives a map T = ∇φ (running example: φ = max(0, x − ⅓); counterexample
   δ₀ → ½δ₋₁ + ½δ₁);
10. semi-discrete transport: one price per atom, the concave function E(v), Laguerre cells (Voronoi when
    v = 0), the gradient b_j − α(L_j(v)) as a mass mismatch, gradient ascent (1-D: one step from 1/12 to
    1/9; 2-D: five cells), the stochastic version;
11. quantization (free weights give Voronoi cells, Lloyd's algorithm = k-means, 0.115 → 1/48, a trap with
    two fixed points, the m^(−1/d) rate);
12. W₁: c-transforms are 1-Lipschitz and f^c = −f, so W₁ = max over 1-Lipschitz f of ∫f dα − ∫f dβ
    (running example 5/18 by plan and by price); TV against W₁ (sheet exercises 1–2; δ_{1/n});
13. why generative models need a distance between distributions that works without densities, why
    Jensen–Shannon saturates at log 2 when supports are disjoint while W₁ keeps decreasing, and how a
    Wasserstein GAN trains a critic (a 1-Lipschitz potential) and a generator in alternation (toy: W₁ from
    2.53 to 0.16), with weight clipping and gradient penalty as approximate ways to keep the slope ≤ 1.

## Concept inventory (introduced at → used in)

| Concept | Introduced (beat) | Used in |
|---|---|---|
| discrete distribution (weights adding to 1), index i over sources, j over targets | S01 `tp_supply`, `tp_demand` | everywhere |
| cost matrix C | S01 `tp_cost` | S02–S06, S10, S12 |
| plan P, row/column sums, admissible plans U(a, b) | S01 `tp_plan`, `tp_rules` | S02–S06 |
| total cost ⟨C, P⟩ | S01 `tp_total` | everywhere |
| linear program, solver | S01 `tp_lp` | S04, S06 |
| certificate (a short proof that no plan is cheaper) | S01 `tp_check` | S03, S07 |
| prices f, g; route price f_i + g_j; admissible | S02 `pr_company`, `pr_rule` | everywhere |
| bill ⟨f, a⟩ + ⟨g, b⟩ | S02 `pr_bill` | everywhere |
| dual problem | S02 `pr_dual` | everywhere |
| weak duality | S03 | S04, S07, S23 |
| strong duality, Kantorovich duality | S04 `sd_claim`; S07 `ge_theorem` | S05–S27 |
| Lagrangian: max as a wall, min–max swap | S04 | — |
| slack s_ij, contact (zero slack), complementary slackness | S05 | S08, S19, S21, S26 |
| walking the used routes to get prices | S05 `cs_walk` | S05 `cs_refute` |
| cycle (improving move) | S05 `cs_cycle` | — |
| gauge (f + t, g − t) | S06 `ra_gauge` | S10 (v), S20 |
| prices as rates (marginal cost) | S06 `ra_rate` | S06 `ra_convex` |
| convex function (bowl, chord above, above tangents) | S06 `ra_convex` | S16–S19, S21 |
| distribution on the line (density, atoms), coupling, marginals | S07 `ge_dist`, `ge_coupling` | everywhere after |
| running example U[0,1] → ⅓δ₀ + ⅔δ₁, cost 1/9 | S07 `ge_running`, `ge_plan` | S08, S09, S17–S19, S20–S21, S23 |
| monotone plan on the line (earlier lecture) | S07 `ge_plan` | S23 |
| compact, continuous (hypotheses) | S07 `ge_theorem` | S13 |
| Kantorovich potentials | S07 `ge_theorem` | everywhere after |
| slack landscape, contact set | S08 | S19, S21 |
| two bells N(0,1) → N(1, 2²), W₂² = 2 | S08 `sl_bells` | — |
| c-transform (column minima, lower envelope), c̄-transform | S09 | S10–S13, S16–S18, S20, S23 |
| semi-dual, c-concave | S10 | S16, S18, S20 |
| rules (i)–(iv) of exercise 3 | S11 | S12 |
| alternating best answers; Sinkhorn (Lecture 7) | S12 | — |
| Lipschitz (slope at most L) | S13 `lip_def` | S23, S26 |
| transport map vs plan (splitting) | S16 `br_map` | S19, S21 |
| gradient ∇φ (in 2D: direction of steepest climb) | S16 `br_gradient` | S19, S21, S26 |
| correlation ⟨x, y⟩, φ and ψ | S17 | S18, S19 |
| Legendre transform φ*, Fenchel–Young, subdifferential (set of slopes at a kink) | S18 | S19 |
| almost everywhere / zero volume; density (no mass on small sets) | S19 `bp_ae` | S21 |
| ICNN (input-convex network) | S19 `bp_ml` | — |
| semi-discrete, price vector v, E(v) | S20 | S21, S22 |
| Laguerre cells, Voronoi cells | S20 `sm_cells` | S21, S22 |
| concave (upside-down bowl) | S21 `gr_concave` | — |
| gradient ascent, step size, stochastic gradient | S21 | S26 |
| quantization, centre of mass, Lloyd, k-means | S22 | — |
| W_p recalled, W₁ | S23 `kr_title` | S24–S26 |
| Kantorovich–Rubinstein | S23 | S24–S26 |
| total variation (TV), dual norm | S24 | S25 |
| generative model, noise, generator, empirical distribution | S25 | S26 |
| KL divergence (needs a density ratio), Jensen–Shannon | S25 | S26 |
| critic, alternating training, weight clipping, gradient penalty | S26 | S27 |

## Conclusions and their support

| Conclusion | Supported in |
|---|---|
| any admissible bill ≤ any plan's cost (weak duality) | S03 (one-line proof, numbers 3.6 ≤ 4.4 ≤ 4.6) |
| 4.4 is optimal | S03 (matching bill 4.4) |
| min = max (strong duality) | S04 (Lagrangian derivation, the swap stated as the theorem, Prop. 5.2) |
| optimal ⇔ goods only on zero-slack routes | S05 (the chain of S03 is tight iff each term is) |
| the colleague's plan is not optimal; cycle gains 0.2 | S05 (walk, slack −2, cycle arithmetic) |
| f₁ − f₂ = rate of change of the optimal cost | S06 (numbers: slope −2 on the plot) |
| optimal cost convex in (a, b) | S06 (maximum of linear functions: picture) |
| running example costs 1/9 and is optimal | S07 (plan integral 1/9 and bill 1/9) |
| the plan lies on the zero-slack set | S08 (running: two slack lines; bells: valley) |
| best g for f is f^c; replacing improves the bill | S09, S10 |
| f^{cc̄c} = f^c | S11 (proofs of (ii), (iv); example on {0, 1, 2}) |
| alternation can stall | S12 (4.2 stuck; coordinated move +0.2) |
| c-transforms inherit the Lipschitz constant | S13 (inequality chain, picture) |
| Brenier: plan = gradient of a convex function | S17 (correlation), S18 (Legendre convex, Fenchel–Young), S19 (contact set, density) |
| the gradient of E is b_j − α(L_j) | S21 (raise v_j a little: only cell j changes) |
| at the maximum the cells hold the right masses, the map is optimal | S21 (zero gradient + complementary slackness) |
| W₁ = max over 1-Lipschitz f | S13 (Lipschitz), S23 (f^c = −f proof) |
| W₁ and TV equivalent on finite sets, not on the line | S24 (exercise 2 numbers, δ_{1/n}) |
| JS saturates, W₁ does not | S25 (computed curves) |
| WGAN training reduces W₁ | S26 (toy numbers, exact critic) |

## Colours (one meaning each, the whole film; in common.py)

| Colour | Meaning |
|---|---|
| orange `SRC` | the source: warehouses, α, generated samples; its loading prices f |
| blue `TGT` | the target: shops, β, data; its unloading prices g (and v) |
| green `PLAN` | a transport plan, the used routes, contacts (zero slack), the moved mass |
| purple `PHI` | one potential doing the whole job: φ (Brenier), the 1-Lipschitz f (W₁), the critic |
| grey `COST` | costs: the cost matrix, the curves c(x, y) − f(x), the slack landscape |
| red `BAD` | a violated price (negative slack), a forbidden route, a counterexample |
| yellow `ACC` | section numbers, highlights, the key result of a beat |

## Vocabulary (one word per concept)

warehouse / shop (discrete source / target) · supply a, demand b · route (i, j) · plan · cost (of a plan) ·
price (loading f, unloading g) · route price f_i + g_j · admissible (prices obeying the rule) · bill ·
slack · contact (a zero-slack route or pair) · potential (an optimal price function) · c-transform (best
answer) · c-concave · semi-dual · Legendre transform · map (each x to one point) · Laguerre cell ·
Voronoi cell · critic.
