"""
Writes storyboard.md: for every beat, the narration (from narration.py), the picture, and the source of every
number shown or spoken ([key] = data/l5.json, file.npz / file.png = data/). Edit PICTURES here, then run
    python tools/make_storyboard.py
Colours: orange = mu (first distribution, its points and slices, generated samples, the moving cloud); blue = nu
(second distribution, data); green = matching / plan / arrows of moved mass / flow paths; purple = a direction
theta, its line, the circle of directions; teal = sliced quantities (profile, SW, estimates); grey = exact
transport (W, plan costs); red = counterexample / wrong method / error; yellow = highlight, key result.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from narration import SCENES  # noqa: E402

LAYOUT = {
    "S00_Intro": "Title card; then two small clouds (orange, blue) with a green matching; then the same clouds "
                 "with a purple line and their shadows on it; question cards; part cards; plan list.",
    "S01_Loss": "Left: a plane with the 4 orange points of mu and the 4 blue points of nu [c4_mu, c4_nu], later "
                "the green matching. Right: text and formulas; later a generator diagram (noise -> network -> "
                "samples, compared with data crosses).",
    "S02_Cost": "First an n x n grid (the plan table) with counts; then a number line of operation counts; "
                "then a plot of n^(-1/d) curves and the 2^d table.",
    "S03_Idea": "Two cards (entropic / slicing); then the 4+4 clouds with a purple direction line: points "
                "project onto it (step 1), the two lists sort and match (step 2), three directions and an average "
                "(step 3).",
    "S04_Line": "A horizontal number line from -1 to 10 in the middle; orange dots above it, blue dots below; "
                "green arrows of the matching; on the right, a bar strip of the 24 matching costs.",
    "S05_Project": "Left: a plane with the unit circle and a purple direction theta; points and their "
                   "perpendicular feet. Right: formulas.",
    "S06_Slice": "Left: the plane with the three points [s3_X] and the purple line; below or on the line, the "
                 "slice drawn as bars on a horizontal axis (bar height = weight). Right: formulas.",
    "S07_Radon": "Left: a Gaussian blob (contour ellipses) with a purple line and the Gaussian slice curve; "
                 "then the uniform disk with chords and its half-ellipse slice; a schematic CT scanner (ring, "
                 "X-ray lines through a body outline). Right: formulas.",
    "S08_Define": "Formula built term by term in the centre; a small circle of directions with a moving purple "
                  "arrow at the left; a sphere sketch for 3D.",
    "S09_Cross": "Left: the cross (orange at (±1, 0), blue at (0, ±1)) with a purple line at angle phi and the "
                 "four projections; top right: the two slices on a line with the green sorted matching; bottom: "
                 "the teal profile 1 - |sin 2 phi| over 0-360 degrees with its average.",
    "S10_Sphere": "First a line with vectors theta, 2 theta, 3 theta and stretched slices; then formulas and "
                  "small pictures for the four computations; a unit circle with cos^2 averaging.",
    "S11_Metric": "Four rule cards; then the triangle picture (three distributions mu, xi, nu as dots in a "
                  "triangle) and the two-step argument; three Diracs e1, e2, -e1.",
    "S12_Separation": "A frequency plane: lines through the origin, each line lighting up as 'the fingerprint "
                      "revealed by the slice along theta'; wave pictures (cos stripes) at the start.",
    "S13_CramerWold": "Left: the unit square with orange corners (0,0), (1,1) and blue corners (1,0), (0,1); "
                      "slices on the two axes and on the diagonal; bottom: the teal profile min(cos^2, sin^2).",
    "S14_Recap1": "Summary box, lines revealed one by one; small icons.",
    "S15_Intro2": "Title; the slice picture; the definition formula; the cross and its profile; plan list.",
    "S16_Projected": "Left: the 4+4 clouds with the green best matching [c4_perm]; a purple line at 30 degrees "
                     "[c4_theta_deg]; the arrows projected onto the line. Right: formulas.",
    "S17_Bound": "Formulas built in the centre; one arrow z with a turning purple direction and its projected "
                 "length; values of c_{d,p}.",
    "S18_Strict": "Left: the exercise 2 pair [e2_a, e2_b] with the two horizontal green arrows; projection on "
                  "the first axis with crossing arrows (red); a circle of directions coloured green (projected "
                  "plan best) or red. Right: formulas, then the reverse bound.",
    "S19_Gaussians": "Two round Gaussian blobs (contour circles, orange small, blue large) and their slices; "
                     "formulas; then two clouds of three points for exercise 3 with their means.",
    "S20_MonteCarlo": "Three step cards (sample, project, sort and average); the cross profile with three "
                      "sampled directions marked; a code box.",
    "S21_Directions": "Left: a 2D Gaussian cloud with circular contours, points normalised onto the circle; "
                      "then the square with points pushed to the circle (red), and the histogram of angles "
                      "[angles.npz]. Right: text.",
    "S22_Error": "First an operation count comparison; then the log-log error plot [mc_error.npz]: dots "
                 "(measured), teal line sqrt(Var/K), red dashed Var/K.",
    "S23_Rates": "Log-log plot of distance against n [rates.npz]: grey W2 curves for d = 2, 10, 50, teal SW2 "
                 "curves; then the slice-of-a-sample picture; the empirical CDF staircase against the true CDF "
                 "[ecdf.npz].",
    "S24_Signal": "Bar chart of measured SW2 for the shift (teal) against noise level (grey) and the true value "
                  "1/sqrt(d) for d = 2, 10, 50; then the error budget formula.",
    "S25_Colour": "Two pictures (day, dusk) [ct_day.png, ct_dusk.png]; a 2D drawing of their colour clouds "
                  "[colour.npz]; the recoloured picture after 1 and 30 rounds [ct_it1.png, ct_it30.png]; then the "
                  "blob-to-ring flow [flow.npz].",
    "S26_Generative": "The generator diagram; the toy generator: data (blue) and generated cloud (orange) at "
                      "steps 0, 10, 30, 200 [generator.npz], loss curve; FID table from slide 10; max-sliced on "
                      "the cross profile (gold dot at the maximum).",
    "S27_Summary": "Summary box, lines revealed one by one; final card with the next lecture.",
}

PICTURES = {
    # ---------------------------------------------------------------- S00
    "intro_hello": "Title 'Sliced optimal transport' (large); above it 'Optimal Transport for Machine Learning · "
                   "Lecture 5'; below 'only school mathematics assumed'.",
    "intro_source": "Three cards: 'lecture notes, slides and exercise sheet of K. Nadjahi (28 October 2026)', "
                    "'course book OT4ML (for results the notes cite)', 'exercise sheet: 3 exercises'.",
    "intro_problem": "Two small clouds appear (orange, blue) [c4_mu, c4_nu]; green arrows of the best matching "
                     "draw in; label 'W₂: least cost of moving one cloud onto the other'.",
    "intro_obstacle": "Two red tags appear: 'slow: n³ operations', 'needs huge samples in high dimension'.",
    "intro_idea": "A purple line crosses the clouds; the points drop perpendicular shadows onto it; the shadows "
                  "sort and pair (green); the line turns to two other angles; caption 'average over many lines = "
                  "sliced Wasserstein distance' (teal).",
    "intro_question": "Four question lines appear one by one: 'a genuine distance?', 'compared with W?', 'how to "
                      "compute it?', 'why so few samples?'.",
    "intro_parts": "Two cards: 'Part 1: the idea and the distance' / 'Part 2: what slicing costs and gives'.",
    "intro_plan1": "Five numbered lines revealed as spoken: 1 why slice / 2 the line: a sort / 3 slicing / 4 the "
                   "sliced Wasserstein distance / 5 a distance.",
    # ---------------------------------------------------------------- S01
    "why_title": "Chapter card 'Chapter 1 · Why slice? The price of exact transport'; then header '1.1 Transport "
                 "as a loss'.",
    "why_cloud": "Plane on the left; 4 orange dots [c4_mu] appear, each labelled '¼'; caption 'a distribution: "
                 "total mass 1'; label 'μ'; then 4 blue dots [c4_nu] with label 'ν'.",
    "why_plan": "Green arrows of the best matching [c4_perm] draw in one by one; formula 'cost = ¼ Σ |x_i − "
                "y_σ(i)|²' on the right.",
    "why_w2": "Formula 'W₂²(μ, ν) = min over plans of the cost' with '= 10.44' [c4_w2sq]; below 'W_p: p-th power "
              "of the length'; tag 'exact distance' (grey).",
    "why_dims": "Each point gets its coordinates '(x¹, x²)'; then a tiny 32×32 image icon with the caption "
                "'32 × 32 pixels × 3 colours = 3072 numbers' [ml_d_img]; 'd = dimension' in yellow.",
    "why_gen": "Generator diagram on the right: 'noise z' → box 'network T(w)' → orange sample points; 'w = "
               "weights'.",
    "why_loss": "Blue crosses 'data' next to the orange generated points; formula 'min over w of D(μ(w), data)'; "
                "two small tags 'Wasserstein GANs', 'Wasserstein auto-encoders' (slide 3).",
    "why_step": "A loop arrow: 'generate 256 → take 256 real → distance → adjust w' with a counter running up to "
                "'× 10 000s of steps' [ml_n].",
    # ---------------------------------------------------------------- S02
    "cost_lp": "Header '1.2 The cost of exact transport'. An n × n grid labelled 'plan: n × n numbers'; row sums "
               "and column sums marked; tag 'linear program: n² unknowns, 2n constraints' (slide 5).",
    "cost_n3": "Formula 'cost ∝ n³'; 'n = 256 → 256³ ≈ 17 million operations' [ml_n3]; red stamp 'every step'; "
               "quote 'too costly in ML' (slide 6).",
    "cost_mem": "'n² entries: n = 100 000 → 10¹⁰ numbers ≈ 40 GB' [mem_gb].",
    "cost_samples": "Header '1.3 The curse of dimensionality'. Two smooth blobs (true distributions, faint) and "
                    "two clouds of sample dots drawn from them; 'we compute W(samples), we want W(true)'.",
    "cost_curse": "Formula 'E |W_p(μ_n, ν_n) − W_p(μ, ν)| = O(n^(−1/d))' (slide 7, Dudley 1969); small note 'for "
                  "W₁; for W_p it needs d > 2p'.",
    "cost_meaning": "Table: 'halve the error → multiply n by 2^d'; rows d = 2: 4, d = 10: 1024, d = 50: ≈ 10¹⁵ "
                    "[curse_factor]; title 'curse of dimensionality' in red.",
    "cost_why": "A square filled with n dots and a typical empty gap circled: 'gap ∝ n^(−1/d)'.",
    # ---------------------------------------------------------------- S03
    "idea_two": "Header '1.4 Two ways out'. Two cards: 'entropic regularisation (lecture 7)' and 'slicing (this "
                "lecture)'; the second highlighted.",
    "idea_line": "A number line with two sorted lists and green pairs; caption 'on a line: sort'.",
    "idea_step1": "The 4+4 clouds; a purple line; perpendicular dashes from each point to the line; the shadows "
                  "appear as dots on the line; '1 · project'.",
    "idea_step2": "The shadows drop onto a horizontal axis, sort, and pair with green arcs; '2 · sort and match'.",
    "idea_step3": "Two more lines at other angles, each with its cost; an average bar in teal; '3 · average over "
                  "directions'.",
    "idea_promise": "'n log n per direction instead of n³' and 'error from samples: same speed in every "
                    "dimension (part 2)'.",
    "why_recap": "Recap box with four lines revealed as spoken.",
    # ---------------------------------------------------------------- S04
    "line_title": "Chapter card 'Chapter 2 · On the line, transport is a sort'; header '2.1 Sort and match'.",
    "line_setup": "Number line −1 … 10; orange dots at 0, 3, 5, 6 above it, blue dots at 1, 2, 4, 9 below it "
                  "[line_x, line_y]; each labelled '¼'.",
    "line_rule": "Rank labels 1st, 2nd, 3rd, 4th above both lists; green arrows 0→1, 3→2, 5→4, 6→9 draw in one "
                 "by one.",
    "line_cost": "Squared lengths '1, 1, 1, 9' under the arrows; 'average = 3 = W₂²' [line_w2sq] in yellow.",
    "line_check": "On the right, 24 thin bars sorted by cost [line_all_costs]; the shortest (3) green, the "
                  "longest (29) red [line_max]; label '24 matchings'.",
    "line_note": "The arrow 3→2 flashes yellow; caption 'moves left'.",
    "line_why": "Header '2.2 Why sorting is optimal'. Two orange dots 0, 3 and two blue dots 1, 4; crossed red "
                "arrows 0→4, 3→1; '16 + 4 = 20' [unc_crossed].",
    "line_uncross": "Arrows uncross into green 0→1, 3→4; '1 + 1 = 2' [unc_straight]; identity 'crossed − "
                    "uncrossed = 2 (x′ − x)(y − y′) = 2·3·3 = 18' [unc_diff].",
    "line_conclude": "Text: 'a crossing can be removed → the best matching has none → it is the sorted one'; "
                     "'same for |x − y|^p, p > 1'.",
    "line_fast": "'sorting n numbers: ≈ n log₂ n steps'; '256 numbers: ≈ 2 000 comparisons' [ml_sort] against "
                 "'≈ 17 000 000' [ml_n3].",
    "line_2d": "Header '2.3 No sorting in the plane'. Plane with orange (0, 0), (1, 3) and blue (1, 0), (0, 3) "
               "[e2_a, e2_b]; red arrows of the 'sort by first coordinate' matching, 'cost 9' [e2_sortfirst]; then "
               "green straight arrows, 'cost 1' [e2_w2sq].",
    "line_2d_lesson": "Caption 'no ordering of points fits the cost'; tag 'returns in exercise 2'.",
    "line_recap": "Recap box with three lines.",
    # ---------------------------------------------------------------- S05
    "sl_title": "Chapter card 'Chapter 3 · Slicing a distribution'; header '3.1 Directions and coordinates'.",
    "sl_dir": "Unit circle; a purple arrow θ at angle φ; 'θ = (cos φ, sin φ)'; the arrow sweeps around the "
              "circle; label 'all directions: the circle'.",
    "sl_dot": "A point x (white); the purple line through the origin along θ; the perpendicular from x to the "
              "line (dashed) and its foot; formula '⟨θ, x⟩ = θ¹x¹ + θ²x²'.",
    "sl_dot_ex": "θ = (3/5, 4/5) [s3_theta]; points (2, 1) and (1, 3) and the origin with their feet; the sum "
                 "'3/5·2 + 4/5·1 = 2' and '= 3', '= 0' [s3_proj].",
    "sl_dot_geo": "The foot positions on the line marked 0, 2, 3; name 'slicing operator p_θ(x) = ⟨θ, x⟩' "
                  "(notes, Def. 1).",
    "sl_dims": "'in ℝ^d: ⟨θ, x⟩ = Σ θ^(i) x^(i)', 'θ ∈ sphere of radius 1' with a small sphere sketch.",
    # ---------------------------------------------------------------- S06
    "sl_cloud": "Header '3.2 The slice of a distribution'. Three points with '⅓' [s3_X]; the purple line; the "
                "feet; then a horizontal axis below with bars of height ⅓ at 0, 2, 3 [s3_proj]; label 'slice'.",
    "sl_weights": "The line turns to θ′ = (1, −2)/√5 [s3_theta2]; two points land on 0; the bar at 0 doubles to "
                  "'⅔'; bar '⅓' at −2.24 [s3_proj2].",
    "sl_push": "Formula '(p_θ)♯μ = μ^θ' with the words 'push every piece of mass through p_θ'; small diagram "
               "point → foot with its weight.",
    "sl_random": "'X ∼ μ  ⇒  ⟨θ, X⟩ ∼ μ^θ'; a few random orange points flash and their feet light up.",
    "sl_change": "Formula (1): '∫ g d(μ^θ) = ∫ g(⟨θ, x⟩) dμ(x)'; then with g(s) = s: 'mean of μ^θ = ⟨θ, mean of "
                 "μ⟩'.",
    "sl_mean_ex": "Mean point (1, 4/3) [s3_mean] marked with a cross; its foot at 5/3 [s3_mean_proj]; '(0 + 2 + "
                  "3)/3 = 5/3' in yellow.",
    # ---------------------------------------------------------------- S07
    "sl_gauss": "Header '3.3 Slices of Gaussians and densities'. A bell curve on a line with mean and standard "
                "deviation marked; then a 2D blob with elliptic contours; 'mean m, covariance Σ'.",
    "sl_gauss_slice": "Purple line through the blob; the slice bell drawn along the line; formula 'μ^θ = N(⟨θ, "
                      "m⟩, θᵀΣθ)'; readout of the slice standard deviation as the line turns: 2, 1.58, 1 [g_sd_axes, "
                      "g_sd_45].",
    "sl_density": "Uniform disk (filled); chords perpendicular to θ; the slice curve '(2/π)√(1 − s²)' as a "
                  "half-ellipse; same curve for another θ [disk_val05].",
    "sl_radon": "Schematic CT scanner: a ring, a body outline, parallel X-ray lines at one angle with the profile "
                "they produce, then at another angle; 'Radon transform = all the slices' (slide 8).",
    "sl_radon_claim": "Caption 'all slices together determine the distribution (chapter 5)'.",
    "sl_shift": "Header '3.4 Two rules'. A small cloud and its translate by z (arrow); both slices, the second "
                "shifted by '⟨θ, z⟩'.",
    "sl_stretch": "Line along θ and along 2θ: the slice stretched by 2; 'costs × 4 (p = 2)' [stretch_cost_factor_p2]; "
                  "'so |θ| = 1'.",
    "sl_recap": "Recap box with five lines.",
    # ---------------------------------------------------------------- S08
    "sw_title": "Chapter card 'Chapter 4 · The sliced Wasserstein distance'; header '4.1 Average over "
                "directions'.",
    "sw_idea": "Two clouds (the cross preview, or the 4+4 clouds), a purple line, both slices on a line with a "
               "green sorted matching; 'slice cost W_p^p(μ^θ, ν^θ)' in teal, depends on θ.",
    "sw_avg": "The line turns; the slice cost changes; a running average bar (teal).",
    "sw_formula": "Formula built term by term: 'SW_p^p(μ, ν) = E_θ∼U(S^(d−1)) [ W_p^p(μ^θ, ν^θ) ]', each piece "
                  "coloured as named; 'definition 2 (Rabin et al.)'.",
    "sw_uniform": "Circle of directions; random purple arrows appear at uniform angles; 'φ uniform on [0°, "
                  "360°)'.",
    "sw_sphere3": "A sphere sketch with equal-area patches; 'probability ∝ area; rotation does not change it'.",
    "sw_clouds": "Formula 'SW_p^p = average over θ of (1/n) Σ_i |sorted ⟨θ, x⟩_(i) − sorted ⟨θ, y⟩_(i)|^p'.",
    # ---------------------------------------------------------------- S09
    "cr_setup": "Header '4.2 The cross'. Orange dots at (−1, 0), (1, 0), blue at (0, −1), (0, 1) [cross_a, "
                "cross_b], each '½'.",
    "cr_w2": "All four orange–blue segments drawn grey, each 'length √2'; 'W₂² = 2, W₂ ≈ 1.41' [cross_w2sq, "
             "cross_w2].",
    "cr_slice": "A purple line at angle φ (≈ 25°); the four feet; labels '±cos φ' (orange), '±sin φ' (blue).",
    "cr_sort": "Top right: the two slices on a horizontal line; green arcs pairing lower with lower, upper with "
               "upper; gap '| |cos φ| − |sin φ| |'.",
    "cr_cost": "Formula '(|cos φ| − |sin φ|)² = 1 − 2|cos φ sin φ| = 1 − |sin 2φ|'.",
    "cr_angle": "The line turns to 25° ('0.23' [cross_cost_25]), 0° ('1' [cross_cost_0]: blue slice collapses "
                "to 0), 45° ('0' [cross_cost_45]: slices coincide).",
    "cr_profile": "Bottom: the teal profile over 0–360° [cross_profile.npz]; a dot runs along it as the line "
                  "turns; zeros at 45, 135, 225, 315 marked.",
    "cr_average": "Dashed teal line at the average '1 − 2/π ≈ 0.36' [cross_sw2sq]; 'SW₂ ≈ 0.60' [cross_sw2]; grey "
                  "reference 'W₂² = 2'.",
    "cr_own": "The line at 10° then 100°: the green pair of (−1, 0) switches from (0, −1) to (0, 1) "
              "[cross_partner_10, cross_partner_100]; caption 'each direction has its own matching'.",
    # ---------------------------------------------------------------- S10
    "sp_why": "Header '4.3 Why the sphere'. Vectors θ, 2θ, 3θ on one line; the slice along 2θ stretched by 2; "
              "'cost × r^p'.",
    "sp_diverge": "An integral over ℝ^d sketched with growing weights 'r^p · r^(d−1)' and '= ∞' in red; then "
                  "'keep |θ| = 1' (notes, Remark 2).",
    "sp_dim1": "Header '4.4 First computations'. A line with directions +1 and −1; a slice and its mirror "
               "image; 'd = 1: SW_p = W_p'.",
    "sp_dirac": "Two points x, y and z = x − y; their slices, gap '⟨θ, z⟩'; 'SW₂² = average of ⟨θ, z⟩²'.",
    "sp_avg": "Unit circle; z along the first axis; '⟨θ, z⟩ = cos φ'; cos² curve with average ½ [cos2_mean]; "
              "then 'd coordinates, squares sum to 1 → each averages 1/d'.",
    "sp_avg_rot": "'E[θθᵀ] = I/d' boxed.",
    "sp_result": "'SW₂(δ_x, δ_y) = |x − y|/√d   vs   W₂ = |x − y|'.",
    "sp_shift": "A cloud and its translate by z; each slice translated by ⟨θ, z⟩; 'SW₂ = |z|/√d'.",
    "sp_numbers": "Table d = 2, 3, 10, 100 → SW₂ = 0.71, 0.58, 0.32, 0.1 for |z| = 1 [shift_sw2]; 'W₂ = 1' "
                  "throughout.",
    "sw_recap": "Recap box with four lines.",
    # ---------------------------------------------------------------- S11
    "me_title": "Chapter card 'Chapter 5 · SW is a distance'; header '5.1 Four rules'.",
    "me_why": "A loss curve reaching 0 with a red question 'model ≠ data?'.",
    "me_axioms": "Four rule cards revealed as spoken: '≥ 0', 'symmetric', 'triangle: SW(μ, ν) ≤ SW(μ, ξ) + "
                 "SW(ξ, ν)', 'zero only if μ = ν'; tag 'Theorem 1'.",
    "me_easy": "The first two cards tick green.",
    "me_tri": "Header '5.2 The triangle inequality'. Three dots μ, ξ, ν at the corners of a triangle; along θ: "
              "'W_p(μ^θ, ν^θ) ≤ W_p(μ^θ, ξ^θ) + W_p(ξ^θ, ν^θ)'.",
    "me_mink": "'SW_p = (average of f^p)^(1/p)' with f(θ) = slice cost; Minkowski: '(avg (f+g)^p)^(1/p) ≤ (avg "
               "f^p)^(1/p) + (avg g^p)^(1/p)'.",
    "me_tri_ex": "Three dots at e₁, e₂, −e₁; 'SW₂(e₁, −e₁) = √2 ≈ 1.41' [tri_left]; legs '1' and '1' "
                 "[tri_right]; '1.41 ≤ 2' in yellow.",
    "me_note": "Small tag 'notes, proof of (b): the second line should read ≤, not ='.",
    # ---------------------------------------------------------------- S12
    "se_goal": "Header '5.3 Separation'. 'SW_p(μ, ν) = 0  ⇒  μ = ν ?' large.",
    "se_ae": "The slice-cost profile around the circle: zero everywhere except possibly isolated points; then "
             "'continuous in θ → zero everywhere'.",
    "se_equal": "'μ^θ = ν^θ for every θ' ; 'tool: the Fourier transform'.",
    "se_fourier": "A distribution on a line with a cos wave overlaid; 'F μ(ω): averages of cos 2πωs and sin "
                  "2πωs'; then in the plane, stripes of a wave along an arrow.",
    "se_inject": "'F μ = F ν everywhere  ⇒  μ = ν' with a fingerprint icon.",
    "se_slice_id": "'F(μ^θ)(ω) = F μ(ωθ)' built term by term; a purple line through the origin of the frequency "
                   "plane, the point ωθ on it.",
    "se_fill": "The frequency plane: many lines through the origin light up one by one until the plane is "
               "covered.",
    "se_conclude": "'all slices equal → F μ = F ν → μ = ν'; tag 'Cramér–Wold'.",
    # ---------------------------------------------------------------- S13
    "cw_trap": "Header '5.4 All directions are needed'. Unit square with orange corners (0,0), (1,1) and blue "
               "(1,0), (0,1) [diag_a, diag_b].",
    "cw_axes": "Slices on the first axis (bars ½ at 0 and 1 for both) and on the second axis (same); 'same "
               "slices'.",
    "cw_diag": "Slice on the diagonal: orange bars at 0 and 1.41, blue bar 1 at 0.71 [diag_slice45_a, "
               "diag_slice45_b]; 'different'.",
    "cw_profile": "Teal profile min(cos² φ, sin² φ) [diag_profile.npz] with zeros on the axes; average '≈ 0.18' "
                  "[diag_sw2sq]; grey 'W₂² = 1' [diag_w2sq].",
    "cw_lesson": "Two purple axis arrows with a red cross 'only the axes: pseudo-distance'; random arrows 'fine'.",
    "cw_recap": "Recap box with four lines.",
    # ---------------------------------------------------------------- S14
    "r1_intro": "Title 'Part 1 · summary'.",
    "r1_why": "Line 1: 'exact: n³ per evaluation; error n^(−1/d)'.",
    "r1_line": "Line 2: 'on a line: sort'.",
    "r1_slice": "Line 3: 'slice = projection on a direction; Gaussians → Gaussians; Radon'.",
    "r1_def": "Line 4: 'SW_p^p = average of slice costs; cross: 0.36 vs 2' [cross_sw2sq, cross_w2sq].",
    "r1_metric": "Line 5: 'a distance (Fourier)'.",
    "r1_next": "Card 'Part 2: what slicing costs and gives' with four topics.",
    # ---------------------------------------------------------------- S15
    "i2_hello": "Title 'Sliced optimal transport · Part 2'.",
    "i2_slice": "Plane with a cloud, a purple line, the slice bars; '⟨θ, x⟩'.",
    "i2_def": "Definition formula 'SW_p^p = E_θ[W_p^p(μ^θ, ν^θ)]'.",
    "i2_cross": "The cross and its teal profile with the average 0.36 [cross_sw2sq]; 'W₂² = 2'.",
    "i2_plan": "Four numbered lines: 6 comparing SW with W / 7 in practice / 8 statistics / 9 at work.",
    # ---------------------------------------------------------------- S16
    "cp_title": "Chapter card 'Chapter 6 · Comparing SW with W'; header '6.1 Projecting a plan'.",
    "cp_q": "'0.36 vs 2: always smaller?' ; tag 'Proposition 1'.",
    "cp_plan": "The 4+4 clouds [c4_mu, c4_nu] with green arrows of the best matching [c4_perm].",
    "cp_project": "Purple line at 30° [c4_theta_deg]; each arrow's ends drop onto the line; projected green arrows "
                  "on a horizontal axis below.",
    "cp_isplan": "Orange ends form the slice of μ, blue ends the slice of ν (bars); tag 'exercise 2(a)'; "
                 "'(X, Y) ∼ plan ⇒ (⟨θ, X⟩, ⟨θ, Y⟩) has laws μ^θ, ν^θ'.",
    "cp_bound": "'W_p^p(μ^θ, ν^θ) ≤ average of |⟨θ, x − y⟩|^p'; numbers at 30°: '8.24 ≤ 8.27' [c4_slice_cost, "
                "c4_proj_plan_cost].",
    # ---------------------------------------------------------------- S17
    "bd_avg": "Header '6.2 Average over directions'. Formula chain line 1: 'SW_p^p ≤ average over arrows of "
              "average over θ of |⟨θ, z⟩|^p'.",
    "bd_arrow": "One arrow z; a purple direction turning, the projected length shown; 'average = c_{d,p} |z|^p'.",
    "bd_c2": "'p = 2: average of ⟨θ, z⟩² = |z|²/d (chapter 4) → c_{d,2} = 1/d'.",
    "bd_result": "Boxed: 'SW_p^p ≤ c_{d,p} W_p^p' and 'SW₂ ≤ W₂/√d'.",
    "bd_c_values": "'c_{d,p} = (1/d) E ‖θ‖_p^p ≤ 1' (notes); small table: d = 2: 0.64 (p = 1), 0.5 (p = 2) "
                   "[kappa_d2]; d = 10, p = 2: 0.1 [kappa_d10]; 'p ≥ 2: ≤ 1/d'.",
    "bd_check": "'cross: 0.36 ≤ ½ · 2 = 1' [cross_check_lhs, cross_check_rhs] with a tick.",
    "bd_equal": "Header '6.3 When is it an equality?'. A cloud and its translate; projected arrows all parallel "
                "on the line (a translation); 'equality: SW₂ = |z|/√d'.",
    # ---------------------------------------------------------------- S18
    "st_q": "Header '6.4 The projected plan is not always best'. Tag 'exercise 2(b)'.",
    "st_pair": "Plane with orange (0, 0), (1, 3), blue (1, 0), (0, 3) [e2_a, e2_b]; two green horizontal arrows; "
               "'cost 1' [e2_w2sq].",
    "st_e1": "Projection on the first axis: orange at 0, 1; blue at 1, 0 [e2_proj_e1_a, e2_proj_e1_b]; the "
             "projected arrows cross (red), 'cost 1' [e2_proj_cost_e1].",
    "st_zero": "Bars of both slices identical; 'best plan: stay, cost 0'; red 'not optimal'.",
    "st_frac": "Circle of directions coloured green between 18° and 162° (and opposite) and red elsewhere; "
               "'≈ 80 % best' [e2_frac_opt, e2_angle].",
    "st_values": "'SW₂² = 0.36 < ½ W₂² = 0.5' [e2_sw2sq, e2_bound].",
    "st_reverse": "Header '6.5 The other way round'. 'support in a ball of radius R: W_p^p ≤ C R^(p − 1/(d+1)) "
                  "SW_p^(1/(d+1))' (notes, Remark 4).",
    "st_reverse_meaning": "Plot of s ↦ s^(1/(d+1)) for d = 2 and d = 10 rising steeply near 0; caption 'same "
                          "convergent sequences (OT4ML), not proportional'.",
    "st_lesson": "Red-crossed tag 'SW ≈ W' ; green tag 'a different distance, same convergence'.",
    # ---------------------------------------------------------------- S19
    "ga_ex1": "Header '6.6 Gaussians: exercises 1 and 3'. Two round blobs (orange σ small, blue τ large) as "
              "contour circles; tag 'exercise 1'.",
    "ga_slices": "Purple line; both slices are bells N(0, σ²), N(0, τ²); formula 'line: W₂² = (m₁ − m₂)² + (s₁ − "
                 "s₂)²'.",
    "ga_sw": "'every slice: (σ − τ)² → SW₂ = |σ − τ|'.",
    "ga_w": "Arrows scaling the blob by τ/σ; 'W₂ = √d |σ − τ|'.",
    "ga_num": "Table σ = 0.5, τ = 1.5 [ex1_sigma, ex1_tau]: SW₂ = 1 [ex1_sw2]; W₂ = 1.73 (d = 3) [ex1_w2_d3], "
              "10 (d = 100) [ex1_w2_d100]; 'equality in Prop. 1'.",
    "ga_general": "'SW₂² = |m_μ − m_ν|²/d + average over θ of (σ_μ(θ) − σ_ν(θ))²' (OT4ML Prop. 11.30).",
    "ga_ex3": "Tag 'exercise 3'. Two clouds of three points [ex3_mu, ex3_nu] with their means u, v (crosses); "
              "their centred copies μ₀, ν₀ at the origin.",
    "ga_ex3_ab": "'(a) mean of μ^θ = ⟨θ, u⟩'; '(b) (μ₀)^θ = (μ^θ)₀'.",
    "ga_ex3_line": "Two sorted lists on a line; gaps 'mean difference + centred gap'; 'cross term averages to 0'.",
    "ga_ex3_c": "'line: W₂² = (a − b)² + W₂²(centred)'; 'average of ⟨θ, u − v⟩² = |u − v|²/d'.",
    "ga_ex3_num": "Boxed 'SW₂² = |u − v|²/d + SW₂²(μ₀, ν₀)'; '8.20 = 8 + 0.20' [ex3_sw2sq, ex3_mean_term, "
                  "ex3_sw2sq_c].",
    "ga_ex3_lesson": "'W₂² = 16.67 = 16 + 0.67' [ex3_w2sq, ex3_w2sq_c] in grey; 'slicing divides a shift by d'.",
    "cp_recap": "Recap box with five lines.",
    # ---------------------------------------------------------------- S20
    "mc_title": "Chapter card 'Chapter 7 · Computing SW in practice'; header '7.1 Random directions'.",
    "mc_problem": "Circle of directions: 'infinitely many'; then K purple random arrows; 'Monte Carlo'.",
    "mc_steps": "Three cards 'sample', 'project', 'sort and average' (notes §2).",
    "mc_formula": "'SŴ_p^p = (1/K) Σ_k W_p^p(μ^θk, ν^θk)'.",
    "mc_cross": "The cross profile with dots at 0°, 30°, 60°: values 1, 0.13, 0.13 [mc3_terms]; average 0.42 "
                "[mc3_value] against the dashed exact 0.36.",
    "mc_code": "A code box (NumPy, 6 lines): G = rng.normal(size=(K, d)); θ = G / norm; Xp = sort(X @ θ.T); Yp = "
               "sort(Y @ θ.T); sw = mean(|Xp − Yp|^p) ** (1/p).",
    # ---------------------------------------------------------------- S21
    "di_q": "Header '7.2 Drawing a uniform direction'. 'θ = G/|G|, G with d independent Gaussian numbers' "
            "(Proposition 2).",
    "di_why": "Left: a 2D Gaussian cloud with circular contours; each point slides along its ray onto the unit "
              "circle; the angles fill the circle evenly.",
    "di_proof": "'x = r θ: Gaussian density = (radius part) × (direction part)'.",
    "di_cube": "A square [−1, 1]² of uniform points slides onto the circle (red); clumps at the diagonals.",
    "di_cube_num": "Histogram of angles over 0–90° [angles.npz]: red (square) bulging at 45°, teal (Gaussian) "
                   "flat; '0.040 vs 0.028' [cube_p45, unif_p45].",
    "di_angles": "Sphere sketch with points piled at the poles (red): 'uniform angles in 3D: wrong'; 'in 2D: "
                 "uniform angle is fine'.",
    # ---------------------------------------------------------------- S22
    "er_cost": "Header '7.3 Cost and error'. 'project: K d n' + 'sort: K n log n' vs 'exact: n³' (notes, Remark "
               "5).",
    "er_cost_ex": "n = 10⁴, d = 3, K = 100: '≈ 1.6 · 10⁷' vs '10¹²'; '≈ 60 000 × fewer' [cost_exact, cost_proj, "
                  "cost_sort, cost_ratio].",
    "er_cond": "'needs n ≫ d and moderate K'.",
    "er_unbiased": "Profile with random dots; their mean converging to the dashed exact average; 'unbiased'.",
    "er_var": "'Var of the slice cost'; 'average of K: Var/K'; 'typical error = √(Var/K)'.",
    "er_cross": "'cross: Var = 0.095, sd = 0.31 [cross_var, cross_sd]; K = 100 → 0.031' [mc_K100_rms].",
    "er_plot": "Log-log plot [mc_error.npz]: x = K from 1 to 1024, y = mean absolute error; white dots "
               "(measured) along the teal line √(Var/K), slope −½.",
    "er_slide": "Red dashed line Var/K added below the dots (slide 12); readout at K = 1024: '0.0076 vs "
                "0.00009' [mc_err, mc_slide].",
    "er_root": "'average W_p^p, then take the root'; 'K = 1: E[root] = 0.53 vs 0.60' [mc_root_mean, cross_sw2].",
    "mc_recap": "Recap box with four lines.",
    # ---------------------------------------------------------------- S23
    "ra_title": "Chapter card 'Chapter 8 · A rate that does not depend on the dimension'; header '8.1 The "
                "experiment of slide 11'.",
    "ra_setup": "Two clouds sampled from the same round Gaussian (drawn in 2D); 'true distance = 0'.",
    "ra_axes": "Empty log-log axes: x = n (10 … 1000), y = distance; 'lower is better'.",
    "ra_w": "Grey curves W₂ for d = 2, 10, 50 drawn one by one [rates.npz]; end labels 0.20, 2.06, 7.59 "
            "[rate_w2_d2, rate_w2_d10, rate_w2_d50].",
    "ra_sw": "Teal curves SW₂ for the three d, on top of each other; end label 0.08 [rate_sw2_d50].",
    "ra_slopes": "Slope readouts: SW ≈ −0.46; W (d = 50) ≈ −0.03 [rate_slope_sw_d10, rate_slope_w_d50].",
    "ra_why1": "Header '8.2 Why'. A cloud in the plane, a purple line, the slice of the sample = sample of the "
               "slice (dots on the line under the bell N(0, 1)).",
    "ra_why2": "A smooth CDF curve (blue) and the staircase of a sample of 20 points (orange) [ecdf.npz]; the area "
               "between them shaded: 'W₁ = area'.",
    "ra_why3": "At one position s: 'n F̂(s) = number of points ≤ s (binomial)'; 'error ≈ √(F(1 − F)/n) ≤ 1/(2√n)'; "
               "'n = 100: ≤ 0.05' [binom_err].",
    "ra_why4": "'E SW₁(samples, μ) ≤ R/√n' (OT4ML Thm. 10.16); 'no d'.",
    "ra_slide": "'slide 11: O(n^(−1/(2p)))'; 'p = 1: n^(−1/2)'; 'p > 1: worst case'.",
    # ---------------------------------------------------------------- S24
    "sg_caveat": "Header '8.3 The catch'. 'shift of length 1: SW₂ = 1/√d'.",
    "sg_exp": "Bars for d = 2, 10, 50: measured 0.72, 0.33, 0.18 (teal) [sig_measured] with ticks at the true "
              "values 0.71, 0.32, 0.14 [sig_true].",
    "sg_noise": "A grey band at the noise level ≈ 0.11 [sig_noise]; the d = 50 bar barely above it.",
    "sg_budget": "'error ≤ 1/√K + 1/√n + 1/√m' (OT4ML (10.7), radius 1); 'take K of the order of n'.",
    "ra_recap": "Recap box with four lines.",
    # ---------------------------------------------------------------- S25
    "uw_title": "Chapter card 'Chapter 9 · Slicing at work'; header '9.1 Colour transfer'.",
    "uw_history": "Timeline: 2006–07 colour transfer (Pitié et al.), 2011 sliced distance (Rabin et al.), 2013 "
                  "Bonnotte's thesis (slide 9).",
    "uw_pixels": "The day picture [ct_day.png]; a few pixels highlighted and sent to points of a colour plot "
                 "(drawn in 2D: red and blue values) [colour.npz]; '≈ 10 000 pixels' [ct_pixels].",
    "uw_goal": "The dusk picture [ct_dusk.png] and its colour cloud beside the day cloud; 'photo: 10⁶ pixels → "
               "10¹⁸ operations' [ct_n3_photo].",
    "uw_idt": "In the colour plot, a purple direction; both clouds' coordinates sorted and matched; the day cloud "
              "moves; 'repeat with new directions'.",
    "uw_result": "Day picture after 1 round [ct_it1.png] and after 30 rounds [ct_it30.png]; 'SW: 0.30 → < 0.001' "
                 "[ct_sw_start, ct_sw_end].",
    "uw_prop": "Zoom box on the purple specks in the sky.",
    "uw_flow": "Header '9.2 The sliced flow'. Formula 'x_i ← x_i + τ · (partner of the same rank − ⟨θ, x_i⟩) θ' "
               "averaged over directions.",
    "uw_flow_demo": "60 orange points in a blob, 60 blue on a ring [flow.npz]; animation of the flow with green "
                    "trails.",
    "uw_flow_end": "Final state on the ring; '0.06 % more than the best matching' [flow_extra_pct]; '38 of 60 "
                   "partners differ' [flow_differ].",
    # ---------------------------------------------------------------- S26
    "gm_loss": "Header '9.3 Generative models'. Generator diagram with the loss 'SŴ₂²(batch, data)'.",
    "gm_grad": "A generated point pulled along a purple direction towards its same-rank data point (green "
               "arrow).",
    "gm_toy": "Plane: blue data [generator.npz]; orange generated cloud at steps 0, 10, 30, 200; small loss curve "
              "falling from 4.9 to 0.02 [gen_loss0, gen_loss_end].",
    "gm_real": "Table from slide 10: CelebA-HQ 7.5 (WGAN) vs 5.5 (sliced), LSUN 8.4 vs 8.0 [fid_celeba, "
               "fid_lsun]; 'FID: lower is better'; credit 'Wu et al. 2019'.",
    "gm_max": "Header '9.4 Max-sliced'. The cross profile with a gold dot at its maximum 1 [cross_max]; "
              "'SW ≤ MaxSW ≤ W'; '0.36 ≤ 1 ≤ 2'.",
    "gm_more": "Four tags: 'comparing datasets', 'domain adaptation', '3D point clouds', 'textures'; three ticks "
               "'cheap', 'no d in the error', 'easy gradient'.",
    "uw_recap": "Recap box with four lines.",
    # ---------------------------------------------------------------- S27
    "su_intro": "Title 'The lecture in a few sentences'.",
    "su_why": "Line 1.",
    "su_line": "Line 2.",
    "su_def": "Line 3 with the definition formula.",
    "su_compare": "Line 4: 'SW_p^p ≤ c_{d,p} W_p^p; SW₂ ≤ W₂/√d'.",
    "su_compute": "Line 5: 'K d n + K n log n; error √(Var/K)'.",
    "su_stats": "Line 6: 'n^(−1/2) in every dimension; shifts / √d'.",
    "su_reflex": "Reflex card: 'slice by slice, then average'; 'E[θθᵀ] = I/d'; 'test: d = 1, Diracs, "
                 "translations, the cross'.",
    "su_next": "Card 'Next: Lecture 6 · dynamic optimal transport and flow matching'.",
}


# ---------------------------------------------------------------- review round 1 (storyboard + newcomer reviews)
# Conventions added: white (INK) = a measured or neutral object (a single point x, measured error dots, xi);
# 'E = average' is written once on screen (sl_change) next to the first E; means are always u and v; tau is only a
# standard deviation (the flow step is h); single points are written 'single point x', never delta_x; a sum of
# squared lengths is labelled 'sum', an average 'average'; every plot names its axes in the narration or a label.
LAYOUT.update({
    "S02_Cost": "First the matching count; then an n x n grid (the plan table); then a log-scale bar strip of "
                "operation counts (reused in S04, S03, S22); then the log-log plot of 1/n^(1/d) for d = 1, 2, 10; "
                "then three panels (segment, square, cube) with 16 evenly spread points.",
    "S09_Cross": "Left: the cross with the purple line and the four projections; top right: the two slices with the "
                 "green sorted matching; formulas in the top-right region (cr_cost), which the slices panel leaves "
                 "when the profile arrives; bottom: the teal profile over 0-360 degrees (axes: angle, slice cost); "
                 "grey and teal bars for W2^2 = 2 and SW2^2 = 0.36 beside the profile.",
    "S11_Metric": "Four rule cards; then the triangle picture (mu orange, xi white, nu blue) and the two-step "
                  "argument; then three single points (1, 0), (0, 1), (-1, 0) and three root-mean-square bars.",
    "S12_Separation": "Left: the cloud of points with wave stripes perpendicular to theta, the theta line and the "
                      "feet; right: the plane of frequency vectors (axes omega1, omega2), lines through the origin "
                      "lighting up one by one.",
    "S21_Directions": "Left: a 2D Gaussian cloud with circular contours, points normalised onto the circle; then "
                      "the square with points pushed to the circle (red), and the histogram of angles over 0-90 "
                      "degrees [angles.npz] (axes: angle, fraction of directions), the uniform level as a purple "
                      "dashed reference line. Right: text.",
    "S22_Error": "First an operation count comparison (the bar strip of S02); then a histogram of the cross's slice "
                 "costs with mean and +-sd; then the log-log error plot [mc_error.npz]: white dots (measured RMS "
                 "error), teal line sd/sqrt(K), red dashed Var/K; then the root-bias picture on one axis.",
    "S24_Signal": "Bar chart of measured SW2 for the shift (teal) against the true value 1/sqrt(d) (teal outline) "
                  "and the noise level (hatched neutral band) for d = 2, 10, 50; then the error budget formula.",
    "S26_Generative": "The generator diagram; the toy generator: data (blue) and the generated cloud (orange) in "
                      "four small panels labelled step 0, 10, 30, 200 [generator.npz]; loss curve (axes: step, "
                      "loss, zero line); FID table from slide 10; max-sliced on the cross profile (yellow dot).",
})
PICTURES.update({
    "intro_problem": "Two small clouds appear (orange, blue) [c4_mu, c4_nu]; green arrows of the best matching draw "
                     "in; label 'least cost of moving one cloud onto the other'.",
    "intro_obstacle": "Two red tags appear: 'slow for many points', 'needs huge samples when points have many "
                      "coordinates'.",
    "why_w2": "Formula 'W₂²(μ, ν) = smallest cost over plans' with '= 10.44' [c4_w2sq]; then 'W₂ = √(...)'; below "
              "'W_p^p = smallest cost with |x − y|^p, W_p = its p-th root'; tag 'exact distance' (grey).",
    "why_dims": "Two of the points get their coordinates '(x¹, x²)' (only two, to avoid clutter); then a tiny 32×32 "
                "image icon with the caption '32 × 32 pixels × 3 colours = 3072 numbers' [ml_d_img]; 'd = dimension' "
                "in yellow.",
    "why_gen": "Generator diagram on the right: 'noise' → box 'network (parameters)' → orange sample points.",
    "why_loss": "Blue crosses 'data' next to the orange generated points; 'change the parameters to lower the "
                "distance'; two small tags 'Wasserstein GANs (generative adversarial networks)', 'Wasserstein "
                "auto-encoders' (slide 3).",
    "why_step": "A loop arrow: 'generate 256 → take 256 real → distance → adjust parameters' with a counter running "
                "up to '× 10 000s of steps' [ml_n].",
    "cost_all": "Header '1.2 The cost of exact transport'. '4 points: 24 matchings' [line_nmatch]; '256 points: a "
                "number with 507 digits' [perm256_digits].",
    "cost_lp": "An n × n grid with row i and column j labelled; one cell highlighted 'mass from orange i to blue j'; "
               "the row sums (orange) and column sums (blue) marked; tag 'linear program: n² unknowns' (slide 5).",
    "cost_n3": "The log-scale bar strip appears: one bar 'exact, n = 256: n³ ≈ 1.7 × 10⁷' [ml_n3]; red stamp 'every "
               "step'; quote 'too costly in ML' (slide 6).",
    "cost_mem": "'table of costs: n² entries; n = 100 000 → 10¹⁰ numbers ≈ 40 GB' [mem_gb].",
    "cost_curse": "Formula 'error ≈ 1/n^(1/d)' with 'samples: n points from each distribution' (slide 7, Dudley "
                  "1969); small note 'W₁, d ≥ 3; W_p: d > 2p'.",
    "cost_meaning": "Log-log plot (axes: 'number of samples n', 'error'): lines 1/n^(1/d) for d = 1, 2, 10, labelled; "
                    "the d = 10 line is almost flat. Then the table 'halve the error → multiply n by 2^d': d = 10: "
                    "1024, d = 50: ≈ 10¹⁵ [curse_factor]; 'curse of dimensionality' in red.",
    "cost_why": "Three panels with 16 evenly spread points: a segment (spacing 1/16), a 4 × 4 square grid (spacing "
                "1/4), a cube drawn in perspective (spacing ≈ 0.4); under them 'spacing ≈ 1/n^(1/d)'.",
    "idea_promise": "The bar strip again: 'per direction: d n + n log n' beside 'exact: n³'; then 'error from samples: "
                    "same speed in every dimension (part 2)'.",
    "line_check": "The rank labels and '¼' labels fade first. Bar strip on the right: 24 bars sorted by cost, axes "
                  "'matchings, sorted by cost' (across) and 'average cost' (up), ticks at 3 and 29 [line_all_costs]; "
                  "the first bar green 'sorted: 3', the last red 'reversed: 29' [line_max].",
    "line_why": "The 8 points of line_setup fade; on a fresh line, orange 0 and 3, blue 1 and 4; crossing arrows (red) "
                "0 → 4, 3 → 1; 'sum: 16 + 4 = 20' [unc_crossed].",
    "line_uncross": "The arrows uncross (green): 'sum: 1 + 1 = 2' [unc_straight]; formula 'crossed − straight = 2 · "
                    "(gap orange) · (gap blue) = 2 · 3 · 3 = 18' [unc_diff].",
    "line_cdf": "Two smooth densities on the line (orange above, blue below); their cumulative distribution curves F "
                "and G rise from 0 to 1 in a small panel (axes: position s, fraction of mass to the left); green "
                "horizontal links at the fractions ¼, ½, ¾ join the two curves and drop to arrows between the "
                "matching positions.",
    "line_2d": "Small plane on the right: orange (0,0), (1,3); blue (1,0), (0,3) [e2_a, e2_b]; red arrows of the "
               "sort-by-first-coordinate matching, 'average 9' [e2_sortfirst]; then green straight arrows, "
               "'average 1' [e2_w2sq].",
    "line_2d_lesson": "Green tag 'sort by second coordinate: 1' on the pair; then the pair turns a quarter turn "
                      "(orange (0,0), (−3,1); blue (0,1), (−3,0)) and sorting by the second coordinate draws red "
                      "arrows, 'average 9'; caption 'every fixed ordering fails on some pair'.",
    "line_recap": "Recap box with four lines.",
    "sl_weights": "A second purple line, perpendicular to the segment from (0,0) to (2,1); the first two points drop "
                  "to the same spot (bar of height ⅔) and the third to −2.24 [s3_proj2]; label '−√5 ≈ −2.24'.",
    "sl_change": "Formula 1: 'average of g over μ^θ = average of g(⟨θ, x⟩) over μ', with 'E = average' written "
                 "once beside the symbolic form 'E_{μ^θ}[g] = E_μ[g(⟨θ, X⟩)]'.",
    "sl_gauss": "Left: a bell curve on a line, mean and standard deviation marked; then an elliptic blob (orange "
                "contours) in the plane, wider along the first axis.",
    "sl_gauss_slice": "A purple line through the blob turns 0° → 90° → 45°; the bell-curve slice beside it updates; "
                      "readouts in the order spoken: 'spread 2' (0°), 'spread 1' (90°), 'spread ≈ 1.58' (45°) "
                      "[g_sd_45]; formula 'variance = 4 cos²φ + sin²φ'.",
    "sw_idea": "The 4+4 clouds [c4_mu, c4_nu] with a purple line; both slices drawn on the line (orange above, blue "
               "below); the green sorted matching; a teal number 'slice cost' that changes as the line turns.",
    "sw_avg": "As the line turns through 360°, a teal curve builds on a small plot (axes: angle 0–360°, slice cost "
              "W_p^p); a teal dashed running mean labelled 'SW_p^p'; then a separate readout 'p-th root → SW_p'.",
    "sw_clouds": "S04's sorted lists reappear on a line, with the gaps between points of the same rank marked and "
                 "'average of gap^p'.",
    "cr_w2": "Green arrows of one plan (all plans cost the same), each labelled '√2'; 'W₂² = 2' (grey) [cross_w2sq].",
    "cr_cost": "The slices panel moves aside; formula region top right: '(|cos φ| − |sin φ|)² = 1 − 2|cos φ||sin φ| "
               "= 1 − |sin 2φ|' built step by step.",
    "cr_profile": "The teal profile is drawn across 0–360° (axes labelled 'angle φ' and 'slice cost'), touching zero "
                  "at 45, 135, 225, 315 [cross_profile.npz].",
    "cr_average": "One arch of |sin 2φ| shaded, area '2', width 'π' → '2/π'; teal dashed level 'SW₂² = 1 − 2/π ≈ "
                  "0.36' [cross_sw2sq]; beside the plot, a grey bar 'W₂² = 2' and a teal bar 'SW₂² = 0.36' on the "
                  "same scale.",
    "sp_diverge": "On one ray, points rθ for r = 1, 2, 3, 4 with cost bars rᵖ growing without bound; a red '∞'; then "
                  "the ray collapses to its unit point on the circle: 'one vector per direction'.",
    "sp_avg_rot": "The arrow z turns; the average stays '|z|²/d'; yellow box 'average of ⟨θ, z⟩² = |z|²/d'.",
    "sp_numbers": "'d = 100: W₂ = 1, SW₂ = 0.1'; two histograms of the coordinate of a random direction along the "
                  "shift (axes: |coordinate| from 0 to 1, fraction of directions) [perp.npz]: spread for d = 2, a "
                  "spike near 0 for d = 100; shaded part below 0.2: '13 %' and '95 %' [perp_below02_d2, "
                  "perp_below02_d100].",
    "me_tri": "Triangle with corners μ (orange), ξ (white), ν (blue); along a purple θ, three slices; 'W_p(μ^θ, ν^θ) "
              "≤ W_p(μ^θ, ξ^θ) + W_p(ξ^θ, ν^θ)'.",
    "me_mink": "For p = 2: two small profiles f(θ) and g(θ) (slice distances μ→ξ, ξ→ν) and their sum; three bars "
               "'RMS of f', 'RMS of g', 'RMS of f + g' showing RMS(f + g) ≤ RMS(f) + RMS(g); the general statement "
               "in words: 'average size of a sum ≤ sum of average sizes'.",
    "me_tri_ex": "Three single points (1,0) orange, (0,1) white, (−1,0) blue; 'SW₂ = distance/√2'; direct: '2/√2 = "
                 "1.41'; legs '√2/√2 = 1' each; '1.41 ≤ 2' (yellow).",
    "se_slice_id": "Left: points of μ with cos stripes perpendicular to θ; the θ line and the feet; the stripe value "
                   "read at each foot equals the wave of the slice; formula 'Fourier of μ^θ at ω = Fourier of μ at "
                   "ωθ'.",
    "se_fill": "The plane of frequency vectors (axes ω₁, ω₂, title 'frequency vectors'): one line through the origin "
               "lights up per direction until the plane is covered.",
    "cw_axes": "Slices on each axis: orange bars above the axis line, blue bars below, so equal slices do not hide "
               "each other; 'same'.",
    "cw_profile": "Teal profile min(cos², sin²) over 0–360° (axes: angle, slice cost), zero on the axes [diag_profile."
                  "npz]; dashed level 0.18 [diag_sw2sq]; beside it a grey bar 'W₂² = 1' and a teal bar '0.18'.",
    "cw_random": "On the profile, K purple dots at random angles land mostly where the profile is positive; the two "
                 "fixed axis directions marked red at the zeros; tag 'fixed directions can be blind; random ones "
                 "almost never'.",
    "cp_isplan": "On the line, orange bars above (slice of μ) and blue bars below (slice of ν), with the projected "
                 "green arrows joining them; tag 'exercise 2 (a)'.",
    "cp_bound": "Two copies of the line, one above the other: the projected arrows '8.27' [c4_proj_plan_cost] and "
                "the sorted matching of the slices '8.24' [c4_slice_cost]; '8.24 ≤ 8.27'.",
    "bd_c_values": "Small table: 'd = 2, p = 1: 2/π ≈ 0.64'; 'd = 2, p = 2: ½'; 'd = 10, p = 2: 0.1' [kappa_d2, "
                   "kappa_d10]; 'always ≤ 1 → SW_p ≤ W_p'.",
    "st_zero": "Orange bars above the axis line and blue bars below, at 0 and 1: 'equal slices: cost 0'; the crossing "
               "projected arrows in red 'cost 1'.",
    "st_values": "The pair's icon beside the number 'SW₂² ≈ 0.36 (this pair)' [e2_sw2sq]; the pair's profile "
                 "min(cos²φ, 9 sin²φ) in teal against the projected-plan cost cos²φ in grey, with the gap shaded in "
                 "the red sectors; '0.36 < ½ · 1 = 0.5'.",
    "st_reverse_meaning": "Plot (axes: SW across, bound on W_p^p up) of s^(1/11) against the line y = s "
                          "('proportional'); point at s = 10⁻⁶ reading '≈ 0.28' [rev_example].",
    "ga_sw": "The purple line turns while both bell slices stay unchanged; 'every slice costs (σ − τ)²'.",
    "ga_general": "Formula 'SW₂² = |u − v|²/d + average over θ of (σ_θ(μ) − σ_θ(ν))²' (course book).",
    "ga_ex3": "The two 3-point clouds with their means u, v (crosses); the originals fade before the centred copies "
              "μ₀, ν₀ appear at the origin.",
    "ga_ex3_ab": "The sl_shift picture again: shifting then slicing = slicing then shifting.",
    "ga_ex3_lesson": "Two stacked bars: teal '8 + 0.20' (SW₂²) and grey '16 + 0.67' (W₂²) [ex3_*]; the mean parts "
                     "highlighted: 'divided by d = 2'.",
    "mc_cross": "The cross profile; three purple dots at 0°, 30°, 60° with values 1, 0.13, 0.13 [mc3_terms]; average "
                "0.42 against teal 0.36 [mc3_value].",
    "mc_code": "Code box: 'theta = rng.standard_normal((K, d)); theta /= norm(theta, axis=1, keepdims=True)'; 'Xp = "
               "np.sort(X @ theta.T, axis=0); Yp = np.sort(Y @ theta.T, axis=0)'; 'sw_p = np.mean(np.abs(Xp - "
               "Yp)**p) ** (1/p)'.",
    "di_cube_num": "Histogram over 0–90° (axes: angle, fraction of directions): red bars (square) rise near 45°, the "
                   "purple dashed uniform level; window ±5° shaded: '0.16 against 0.11' [cube_q45, unif_q45].",
    "di_angles": "A sphere with latitude–longitude grid; dots drawn with uniform angles crowd at the poles (red).",
    "er_var": "Histogram of the cross's slice costs (teal), mean 0.36 and ± sd 0.31 marked [cross_var, cross_sd]; "
              "'typical error = sd/√K'.",
    "er_plot": "Log-log plot (axes: K, RMS error): white dots (measured over 4000 runs) [mc_err] on the teal line "
               "sd/√K [mc_sqrt]; slope triangle '−½'.",
    "er_slide": "The red dashed line Var/K [mc_slide] added well below; at K = 1024: '0.0095 against 0.00009'.",
    "er_root": "One axis: teal tick 'root of the average: 0.60' and red tick 'average of the roots (K = 1): 0.53' "
               "[mc_root_mean].",
    "ra_why2": "One distribution only: its true cumulative curve in solid teal-free neutral white, and a sample "
               "staircase in light white; then two CDF curves (orange, blue) with green horizontal segments between "
               "them and the area between them shaded: 'W₁ = area'.",
    "ra_why4": "Between the true CDF and the staircase, a band of height 1/(2√n) over the width 2R: 'area ≤ R/√n'.",
    "sg_exp": "Bars: measured 0.72, 0.33, 0.18 [sig_measured] (teal) beside the true 0.71, 0.32, 0.14 (teal outline).",
    "sg_noise": "A hatched neutral band at 0.11 [sig_noise]; '0.14² + 0.11² ≈ 0.18²'.",
    "uw_prop": "Zoom box (yellow frame) on the purple specks at the top of the sky; two share bars: 'dusk: dark purple "
               "43 %' and 'day: green hills 37 %' [ct_dusk_purple, ct_day_green]; arrow 'the rest comes from the sky'.",
    "uw_flow": "One point, the coordinate of its same-rank partner on a purple line, a short green step along θ; "
               "formula 'x ← x − h · (⟨θ, x⟩ − partner) θ' (h = step size).",
    "gm_toy": "Four small panels labelled 'step 0, 10, 30, 200': blue data and the orange generated cloud [generator."
              "npz]; loss curve (axes: step, loss; zero line) from 4.9 to 0.02 [gen_loss0, gen_loss_end].",
    "gm_max": "Header '9.4 Max-sliced'. The cross profile with a yellow dot at its maximum 1 [cross_max]; 'SW ≤ "
              "MaxSW ≤ W'; '0.36 ≤ 1 ≤ 2'.",
    "su_reflex": "Reflex card: 'slice by slice, then average'; 'average of ⟨θ, z⟩² = |z|²/d'; 'test: d = 1, single "
                 "points, translations, the cross'.",
})


PICTURES.update({   # review round 2
    "me_why2": "Two arrows f and g (values of two slice-distance profiles at many directions, drawn as arrows) and "
               "their sum f + g closing a triangle; three bars 'length of f', 'length of g', 'length of f + g'.",
    "se_fourier": "A wave cos(2π ω s) on a line; then in the plane, stripes perpendicular to a frequency vector "
                  "arrow (white), 'value at x = cos(2π ⟨frequency vector, x⟩)'.",
    "se_slice_id": "Left: the cloud with stripes perpendicular to θ; the θ line with the feet; formula chain "
                   "'cos(2π ω ⟨θ, x⟩) = cos(2π ⟨ω θ, x⟩)'; 'Fourier of μ^θ at ω = Fourier of μ at ω θ'.",
    "sl_gauss": "Left: a bell curve, mean and standard deviation marked, 'variance = average squared distance to the "
                "mean; standard deviation = its square root'; then the elliptic blob (orange contours).",
    "cr_average": "One hump of |sin 2φ| shaded over 90°, then the same as the sine hump over 0–180°: 'area 2, width π "
                  "(radians) → 2/π ≈ 0.64'; teal dashed level 'SW₂² = 1 − 0.64 ≈ 0.36' [cross_sw2sq]; grey bar 'W₂² = "
                  "2' and teal bar 'SW₂² = 0.36'.",
    "cw_random": "On the diagonal pair's profile, K purple dots at random angles, mostly where the profile is "
                 "positive; the two fixed axis directions marked red at the zeros; tag 'blind directions: probability "
                 "zero (bounded region)'.",
    "di_why": "'e^(−x²/2)' for one coordinate; 'product → e^(−|x|²/2)': circular contours of a 2D Gaussian cloud; "
              "points normalised onto the circle.",
    "uw_prop": "Zoom box (yellow frame) on the purple specks at the top of the sky; two share bars: 'dusk: dark purple "
               "43 %' and 'day: green hills (darkest) 37 %' [ct_dusk_purple, ct_day_green]; arrow 'the rest: the next "
               "darkest, the top of the sky'.",
    "gm_grad": "One generated point (orange) and its same-rank data point (blue) on a purple line; the gap; a green "
               "pull arrow proportional to the gap; 'derivative of gap² = 2 × gap'.",
})


PICTURES.update({   # review round 3
    "er_root": "One axis: teal tick 'average the squares, root at the end → 0.60' and red tick 'root per direction, "
               "then average → 0.53 for every K' [mc_root_mean]; the dots of mc_root_mean approaching 0.60 as K grows.",
    "bd_equal": "Translation by z: 'W₂ ≥ √d · SW₂ = |z|' and 'moving every point by z costs |z|²' → 'W₂ = |z|, equality'.",
    "cost_why": "Three panels with 16 evenly spread points: segment (spacing 1/16), 4 × 4 square (1/4), cube (≈ 0.4); "
                "under them 'spacing ≈ 1/n^(1/d): the distance between sample clouds is off by about that much'.",
    "cost_samples": "Header '1.3 The curse of dimensionality'. Faint contours of two true distributions; n random draws "
                    "(dots) from each; 'mass = probability'; 'we compute W(samples), we want W(true distributions)'.",
    "ra_why4": "A ball of radius R centred at 0 and its slices in [−R, R]; between the true CDF and the staircase, a band "
               "of height 1/(2√n) over the width 2R: 'area ≤ R/√n per sample'.",
})


PICTURES.update({   # review round 4
    "me_mink": "Right column, step 2: 'SW_p = (average of (slice distance)^p)^(1/p)', '= average size of the slice "
               "distance (p = 2: root mean square)', 'Minkowski: size of a sum ≤ sum of the sizes', then the yellow "
               "conclusion 'SW_p(μ, ν) ≤ SW_p(μ, ξ) + SW_p(ξ, ν)'.",
    "se_fourier": "A wave cos(2π ω s) on the line; 'average both over the distribution, for every frequency ω: the "
                  "Fourier transform'; a square of stripes perpendicular to a white frequency vector; 'value at x = "
                  "cos(2π ⟨freq. vector, x⟩)'; 'average it, and the sine wave, over μ: the Fourier transform at that "
                  "frequency vector'.",
    "cw_profile": "Profile min(cos²φ, sin²φ) [diag_profile]; teal level 'SW₂² = ½ − 1/π ≈ 0.18' [diag_sw2sq]; grey "
                  "bar 'W₂² = 1' (each orange corner at distance 1 from each blue corner) and teal bar 'SW₂² = 0.18'.",
    "ga_slices": "One slice pair on a line: two bells (orange σ, blue τ); a point t standard deviations above the mean "
                 "of each, joined by a green link; 'gap = (difference of means) + t × (σ − τ)'; 't averages 0, t² "
                 "averages 1' → 'W₂² = (difference of means)² + (σ − τ)²'.",
    "ga_w": "Orange blob scaled by τ/σ onto the blue blob (arrows from a few points); 'this plan costs d (σ − τ)²'; "
            "'Proposition 1: W₂ ≥ √d · SW₂ = √d |σ − τ|' → 'W₂ = √d |σ − τ|'.",
    "st_reverse_meaning": "'d = 10: power 1/11'; 'SW_p = 10⁻⁶ → W_p^p ≤ about 0.28 × constant'; then two "
                          "lines: 'bounded region: a sequence approaches a limit in SW exactly when it does in W' and "
                          "'but the values are not proportional'.",
    "ra_why2": "Header note 'proof for p = 1'; two CDF curves on the line; horizontal segments between the curves at "
               "equal fractions; the area between the curves shaded: 'W₁ = area between the CDFs'.",
    "ra_why4": "A ball of radius R centred at 0 and its slices in [−R, R]; between the true CDF and the staircase, a band "
               "of height 1/(2√n) over the width 2R: 'area ≤ R/√n per sample, so ≤ 2R/√n in total'.",
    "cost_why": "Three panels with 16 evenly spread points: segment (spacing 1/16), 4 × 4 square (1/4), cube (≈ 0.4); "
                "under them 'spacing ≈ 1/n^(1/d)' and 'triangle inequality: replacing each distribution by its samples "
                "changes W by about that much'.",
})


PICTURES.update({   # review round 5
    "cost_why": "Three panels with 16 evenly spread points: segment (spacing 1/16), 4 × 4 square (1/4), cube (≈ 0.4); "
                "under them 'spacing ≈ 1/n^(1/d)' and 'two samples of the same distribution: true distance 0, yet about "
                "one spacing apart'.",
    "ra_why2": "Header note 'proof for p = 1'; two CDF curves F and G on the line; horizontal segments between the "
               "curves at equal fractions; the area between them shaded: 'W₁ = area between the CDFs'; then the same "
               "area cut into vertical strips: '= integral over s of |F(s) − G(s)|'.",
    "ra_why3": "The true CDF and the staircase of a sample of 20 points [ecdf.npz]; at one position s the vertical gap; "
               "'number of points left of s: n coin tosses'; 'variance of one toss F(1 − F), of the average F(1 − F)/n'; "
               "'typical error √(F(1 − F)/n) ≤ 1/(2√n)'; 'n = 100: ≤ 0.05' [binom_err].",
    "st_reverse_meaning": "'d = 10: power 1/11'; 'SW_p = 10⁻⁶ → W_p^p ≤ about 0.28 × constant'; 'a much weaker "
                          "guarantee'; then two lines: 'bounded region: a sequence approaches a limit in SW exactly when "
                          "it does in W' and 'but the values are not proportional'.",
})


PICTURES.update({   # review round 6
    "cw_profile": "Profile min(cos²φ, sin²φ) [diag_profile]; yellow note 'the cross, turned by 45°, shrunk by √2: every "
                  "squared length halved'; teal level 'SW₂² = ½ − 1/π ≈ 0.18' [diag_sw2sq]; grey bar 'W₂² = 1' and "
                  "teal bar 'SW₂² = 0.18'.",
    "ra_why4": "The true CDF and the sample staircase; lines built one by one: 'one sample against its own truth: W₁ = "
               "area between the two curves'; a band of height 1/(2√n): 'average error ≤ 1/(2√n) at every s'; the ends "
               "−R and R: 'ball of radius R: slices live in [−R, R]'; '× width 2R → ≤ R/√n per sample'; 'triangle "
               "inequality, two samples: ≤ 2R/√n. No d.'",
})


PICTURES.update({   # review round 7
    "ra_why4": "The true CDF F and the sample staircase F_n; 'one sample against its own truth: W₁ = area between F "
               "and F_n'; a band of height 1/(2√n) around F: 'average error ≤ 1/(2√n) at every s'.",
    "ra_why5": "The ends −R and R: 'ball of radius R: slices live in [−R, R]'; '× width 2R → ≤ R/√n per sample'; "
               "'detour through the true distributions: two samples ≤ 2R/√n. No d.'",
    "cw_profile": "Yellow note 'the cross, turned by 45°, shrunk by √2: every squared length halved'; then the profile "
                  "min(cos²φ, sin²φ) [diag_profile]; teal level 'SW₂² = ½ − 1/π ≈ 0.18' [diag_sw2sq]; grey bar 'W₂² = "
                  "1' and teal bar 'SW₂² = 0.18'.",
})


PICTURES.update({   # review round 8
    "sw_uniform": "Circle of directions; purple dots at uniform random angles; 'in the plane: φ uniform between 0° and "
                  "360°'; then, at 'For a quantity', yellow 'average over φ = area under the graph ÷ 360°'.",
    "cr_average": "One hump of |sin 2φ| shaded over 90°, then the same as the sine hump over 0–180°: 'area 2 "
                  "(calculus), width π → 2/π ≈ 0.64'; teal dashed level 'SW₂² = 1 − 0.64 ≈ 0.36' [cross_sw2sq]; grey "
                  "bar 'W₂² = 2' and teal bar 'SW₂² = 0.36'.",
    "gm_grad": "One generated point (orange) and its same-rank data point (blue) on a line; brace 'gap'; 'gap shrinks "
               "by h: gap² drops by ≈ 2 × gap × h'; a green pull arrow proportional to the gap; 'small move: same "
               "order → the true gradient'; 'back-propagation → the parameters'.",
    "er_slide": "The red dashed line 'variance / K (slide 12)' [mc_slide] well below the dots; at K = 1024: '0.0095 "
                "against 0.00009'; red note 'it is the average squared error, not the error'.",
    "ra_why5": "The ends −R and R: 'ball of radius R: slices live in [−R, R]'; at 'Inside, the area': '× width 2R → "
               "≤ R/√n per sample'; 'detour through the true distributions: two samples ≤ 2R/√n. No d.'",
    "ra_why3": "On the CDF picture at a position s: 'points left of s: n coin tosses'; 'variance: F(1 − F) → "
               "F(1 − F)/n'; 'typical error = √(F(1 − F)/n) ≤ 1/(2√n)'; 'n = 100: at most 0.05' [binom_err].",
})


def main():
    out = ["# Lecture 5 film: storyboard", "",
           "Generated by `tools/make_storyboard.py` from `narration.py` (narration) and the picture notes in the "
           "script. Numbers in [brackets] are keys of `data/l5.json`; `.npz` and `.png` files are in `data/`.", ""]
    missing = []
    for name, beats in SCENES:
        out += [f"## {name}", "", f"*Layout:* {LAYOUT.get(name, '?')}", ""]
        for k, v in beats.items():
            pic = PICTURES.get(k)
            if pic is None:
                missing.append(k)
                pic = "?"
            out += [f"- **{k}** — {v}", f"  - *Picture:* {pic}"]
        out.append("")
    (HERE / "storyboard.md").write_text("\n".join(out))
    extra = set(PICTURES) - {k for _, b in SCENES for k in b}
    print(f"storyboard.md written; missing pictures: {missing}; unused: {sorted(extra)}")


if __name__ == "__main__":
    main()
