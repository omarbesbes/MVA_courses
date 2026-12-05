"""
Writes storyboard.md: for every beat, the narration (from narration.py), the picture, and the source of every
number shown or spoken ([key] = data/l4.json, file.npz = data/). Edit PICTURES here, then run
    python tools/make_storyboard.py
Colours: orange = source (warehouses, alpha, generated samples) and its prices f; blue = target (shops, beta, data)
and its prices g, v; green = plan, used routes, contacts; purple = a single potential doing the whole job (phi,
1-Lipschitz f, critic); grey = costs, slack; red = violation / counterexample; yellow = highlight.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from narration import SCENES  # noqa: E402

LAYOUT = {
    "S00_Intro": "Title card; then the shipping picture (3 orange warehouses left, 3 blue shops right, green "
                 "arrows of the plan) with its cost; then a price tag picture; plan cards.",
    "S01_Transport": "Left half: the shipping diagram (warehouses W1-W3 as orange squares in a column at x = -5.2, "
                     "shops S1-S3 as blue circles at x = -2.2, amounts written next to them). Right half: the 3x3 "
                     "tables (cost C in grey, plan P in green), row labels orange, column labels blue.",
    "S02_Prices": "Same shipping diagram on the left, now with price tags (orange f_i at the warehouses, blue g_j "
                  "at the shops). Right: the cost table with the route prices f_i + g_j written in each cell "
                  "under the cost; bill formula below.",
    "S03_WeakDuality": "Formula chain in the centre (three lines, built one by one); then a horizontal number "
                       "line from 3 to 5.2 with bills (left, orange-blue) and plan costs (right, green).",
    "S04_StrongDuality": "Formulas only, centred, built term by term, with a red 'wall' picture (a graph of the "
                         "penalty: 0 at gap 0, infinite elsewhere) on the right in sd_wall.",
    "S05_Slackness": "Left: the shipping diagram with the plan's routes in green. Right: the slack table (grey "
                     "numbers, zero cells green, negative cells red).",
    "S06_Rates": "First the price lists (two rows of tags); then a plot of the optimal cost against t "
                 "(t across from -0.35 to 0.15, cost up from 4.1 to 5.3).",
    "S07_General": "A horizontal axis [−0.2, 1.2] near the bottom for the source (orange block) and the same "
                   "axis near the top for the target (blue bars at 0 and 1); green arrows of the plan between "
                   "them; formulas on the right third. Later a plot of f on [0, 1].",
    "S08_Slack": "Plot of the two slack curves over x in [0, 1]; then a heat map of the bells' slack over the "
                 "(x, y) plane with the valley line.",
    "S09_CTransform": "First the cost table with f subtracted row by row and the column minima highlighted; "
                      "then an envelope plot (curves in grey, envelope in blue).",
    "S10_SemiDual": "Formulas, with a small copy of the envelope plot at the top right.",
    "S11_Algebra": "The four rules as a list on the left; proofs on the right; then the 3x3 table example.",
    "S12_Alternate": "Two rows of price tags (f orange, g blue) updated in turn; a bill counter on the right "
                     "climbing 3.6 → 4.2 and stopping below a yellow line at 4.4.",
    "S13_Lipschitz": "One plot: a few V curves (grey), their lower envelope (blue); a slope-1 cone drawn at one "
                     "point.",
    "S14_Recap1": "Four bullet lines, each with a small icon picture from part 1.",
    "S15_Intro2": "Title card, reminder formulas, plan cards.",
    "S16_Brenier": "Left: 1-D picture of a split coupling vs a map; right: a convex bowl (graph) with a chord "
                   "and a tangent; a 2-D contour picture for the gradient.",
    "S17_Simplify": "Formulas built term by term in the upper half; the running example's phi plotted below.",
    "S18_Legendre": "One large plot of phi (purple) with the line of slope y through the origin (yellow) and the "
                    "gap marked; formulas on the right.",
    "S19_BrenierProof": "Plot of phi for the running example with its slopes, and the source/target axes with "
                        "arrows; then the counterexample (red).",
    "S20_SemiDiscrete": "A square region with five depots (blue dots) and their cells; then the running example "
                        "on a line with the wall.",
    "S21_Gradient": "The running example's E curve; then the 2-D square with Laguerre cells (raster image), the "
                    "masses as bars beside it, and E against the step number.",
    "S22_Quantization": "1-D interval with two points and their cells (Lloyd steps); the rectangle with two "
                        "splits; a small table of the rate.",
    "S23_KR": "Formulas; then the running example on the axis with the tent function f drawn in purple.",
    "S24_TV": "Bar charts of two distributions on three places; then two Diracs on a line with the two values "
              "as n grows.",
    "S25_Generative": "A generator diagram (noise → network → samples); then the JS and W1 curves against t.",
    "S26_WGAN": "The 2-D toy: blue data arc, orange generated points, the critic as a purple-shaded height map "
                "with contour lines; W1 counter at the right.",
    "S27_Summary": "Six bullet lines, then the next-lecture card.",
}

PICTURES = {
    # S00
    "intro_hello": "Title 'Duality' (large), above it 'Optimal Transport for Machine Learning · Lecture 4'; below "
                   "'only school mathematics assumed'.",
    "intro_source": "Three cards: 'handwritten notes of the lecture (21 October 2026)', 'course book OT4ML, "
                    "chapters 5–7', 'exercise sheet: Wasserstein distances and duality'.",
    "intro_problem": "The shipping diagram appears: 3 orange warehouses, 3 blue shops; green arrows of the plan "
                     "draw in; caption 'cost 4.4' [sh_cost_opt].",
    "intro_question": "A big question mark next to '4.4'; caption 'is it the cheapest?'.",
    "intro_answer": "Price tags appear on the warehouses (orange) and shops (blue); caption 'prices: the dual "
                    "problem'; the word 'potentials'.",
    "intro_why": "Four small cards appear one by one as named: 'Brenier: optimal maps', 'fast algorithms', 'the "
                 "W1 distance', 'generative networks (GANs)'.",
    "intro_parts": "Two cards: 'Part 1: prices that certify a plan' / 'Part 2: what duality gives'.",
    "intro_plan1": "Four numbered lines, revealed as spoken: 1 the transport problem / 2 prices / 3 distributions "
                   "/ 4 c-transforms.",
    # S01
    "tp_title": "Chapter card 'Chapter 1 · The transport problem, recalled'.",
    "tp_supply": "Three orange squares W1, W2, W3 with amounts 0.5, 0.3, 0.2 [sh_a]; the vector a = (0.5, 0.3, "
                 "0.2) written, then 'a_i, i = 1, 2, 3' with i highlighted.",
    "tp_demand": "Three blue circles S1, S2, S3 with 0.4, 0.4, 0.2 [sh_b]; b = (0.4, 0.4, 0.2), 'b_j, j = 1, 2, "
                 "3'.",
    "tp_sum": "'0.5 + 0.3 + 0.2 = 1' and '0.4 + 0.4 + 0.2 = 1' (yellow '= 1'); tag 'discrete distribution'.",
    "tp_cost": "All nine route lines between warehouses and shops in faint grey; the 3x3 cost table C "
               "[[4,8,2],[6,7,8],[5,4,3]] [sh_C] appears on the right with row labels W1-W3 (orange) and column "
               "labels S1-S3 (blue); then the cell C13 = 2 and the route W1→S3 are highlighted yellow.",
    "tp_plan": "An empty 3x3 table P (green frame) appears below the cost table; label 'P_ij = amount from i to "
               "j'.",
    "tp_rules": "Row sums at the right of P equal a (orange), column sums under P equal b (blue); 'P_ij ≥ 0'; "
                "the set name 'U(a, b): admissible plans'.",
    "tp_total": "Formula '⟨C, P⟩ = Σ_ij C_ij P_ij' (sum over all 9 routes).",
    "tp_example": "P fills with [[0.3,0,0.2],[0.1,0.2,0],[0,0.2,0]] [sh_P]; the five used routes draw in green "
                  "on the diagram, thickness ∝ amount; row and column sums tick.",
    "tp_example_cost": "The sum '0.3·4 + 0.2·2 + 0.1·6 + 0.2·7 + 0.2·4 = 4.4' builds term by term [sh_P_cost].",
    "tp_lp": "'min over P in U(a, b) of ⟨C, P⟩' with tag 'linear program'; 'solver: 4.4' [sh_cost_opt].",
    "tp_check": "Many faint alternative plans flicker behind (grey tables); caption 'certificate?' in yellow.",
    "tp_recap": "Recap box with four short lines revealed as spoken.",
    # S02
    "pr_title": "Chapter card 'Chapter 2 · Prices: the dual problem'.",
    "pr_company": "The shipping diagram (left); orange price tags 'f1, f2, f3' at the warehouses, blue tags 'g1, "
                  "g2, g3' at the shops.",
    "pr_route": "One route W1→S2 highlighted; label 'route price f_1 + g_2' along it.",
    "pr_bill": "Formula 'bill = Σ_i f_i a_i + Σ_j g_j b_j = ⟨f, a⟩ + ⟨g, b⟩' built term by term.",
    "pr_noplan": "The green plan arrows fade out while the bill formula stays; caption 'no plan needed'.",
    "pr_rule": "'f_i + g_j ≤ C_ij for every route (i, j)' with tag 'admissible'.",
    "pr_cheap": "Tags show f = (0, 0, 0), g = (4, 4, 2) [sh_cheap_g]; on the cost table the column minima are "
                "circled.",
    "pr_cheap_bill": "'0.4·4 + 0.4·4 + 0.2·2 = 3.6' [sh_cheap_bill].",
    "pr_greedy": "Tags f = (2, 3, 0), g = (3, 4, 1) [sh_bad_f]; bill 4.9 [sh_bad_bill]; cells (1,1) and (1,3) of "
                 "the table turn red with 'route price > cost' (5 > 4 and 3 > 2) [sh_bad_violations = 2].",
    "pr_dual": "'max over admissible (f, g) of ⟨f, a⟩ + ⟨g, b⟩' with tag 'dual problem'; '6 unknowns, 9 rules'.",
    "pr_best": "Tags f = (1, 3, 0), g = (3, 4, 1) [sh_f, sh_g]; each cell of the table shows 'route price / cost': "
               "[[4,5,2],[6,7,4],[3,4,1]] [sh_billed] against C, all ≤.",
    "pr_best_bill": "'0.5·1 + 0.3·3 + 0.2·0 + 0.4·3 + 0.4·4 + 0.2·1 = 4.4' [sh_bill]; '4.4 = cost of the plan' "
                    "in yellow with a question mark.",
    # S03
    "wd_claim": "Statement 'bill ≤ cost of any plan' (for admissible prices).",
    "wd_step1": "'Σ_i f_i a_i + Σ_j g_j b_j' with a_i replaced by 'Σ_j P_ij' (orange) and b_j by 'Σ_i P_ij' "
                "(blue).",
    "wd_step2": "Second line '= Σ_ij (f_i + g_j) P_ij'.",
    "wd_step3": "Third line '≤ Σ_ij C_ij P_ij = cost', with the reason under '≤': 'f_i + g_j ≤ C_ij and P_ij ≥ 0'.",
    "wd_words": "Caption 'paid route by route, never above cost'.",
    "wd_line": "Number line 3 to 5.2: bills as orange-blue ticks on the left (3.6 [sh_cheap_bill]), plan costs as "
               "green ticks on the right (4.6 [sh_col_cost]); a gap region between them.",
    "wd_certificate": "Ticks 4.4 (bill) and 4.4 (plan) meet in yellow; tag 'certificate of optimality'.",
    "wd_check": "Checklist: '9 inequalities ✓, 2 sums ✓'.",
    "wd_name": "'max bill ≤ min cost' with tag 'weak duality'.",
    # S04
    "sd_claim": "'min cost = max bill' with tag 'strong duality (Proposition 5.2)'.",
    "sd_where": "Caption 'replace each rule by a price for breaking it'.",
    "sd_wall": "Term 'f_i (a_i − Σ_j P_ij)'; a small graph: horizontal axis 'gap', vertical 'max over f_i': a "
               "red dot at 0 for gap 0, red arrows up to ∞ elsewhere.",
    "sd_wall2": "'max_f, g [...] = 0 if P is a plan, +∞ otherwise'.",
    "sd_lagrangian": "'min_{P ≥ 0} max_{f, g} ⟨C, P⟩ + Σ_i f_i(a_i − Σ_j P_ij) + Σ_j g_j(b_j − Σ_i P_ij)' with "
                     "tag 'Lagrangian'.",
    "sd_regroup": "'= ⟨f, a⟩ + ⟨g, b⟩ + Σ_ij P_ij (C_ij − f_i − g_j)' with the last bracket labelled 'slack'.",
    "sd_swap": "min and max swap places (animated); note 'equal for linear programs'.",
    "sd_inner": "Two cases: 'a slack < 0 → −∞' (red), 'all slacks ≥ 0 → P = 0, value = bill' (green).",
    "sd_result": "'max over admissible (f, g) of ⟨f, a⟩ + ⟨g, b⟩' boxed in yellow.",
    "sd_names": "Two labels: 'primal: plans', 'dual: prices'.",
    # S05
    "cs_question": "The chain of S03 recalled, the '≤' highlighted.",
    "cs_rule": "'P_ij > 0 ⇒ f_i + g_j = C_ij' with tag 'complementary slackness (Proposition 5.3)'.",
    "cs_slack": "'s_ij = C_ij − f_i − g_j ≥ 0'; slack table [[0,3,0],[0,0,4],[2,0,2]] [sh_slack].",
    "cs_contact": "Zero cells turn green; on the diagram the five used routes (green) overlay the zero cells.",
    "cs_meaning": "Two captions: 'used ⇒ exact price', 'cheaper ⇒ empty'.",
    "cs_walk_intro": "The diagram with only the five used routes (green), price tags blank.",
    "cs_walk": "Tags fill in as spoken, along a yellow path: f1 = 1, g1 = 3, g3 = 1, f2 = 3, g2 = 4, f3 = 0 "
               "[sh_walk].",
    "cs_walk_check": "The four unused cells show slacks 3, 4, 2, 2, each with a green tick.",
    "cs_colleague": "The colleague's plan [[0.4,0,0.1],[0,0.3,0],[0,0.1,0.1]] [sh_col_P], cost 4.6 "
                    "[sh_col_cost]; walk: f = (0, 4, 1), g = (4, 3, 2) [sh_col_f, sh_col_g].",
    "cs_violation": "Slack table of these prices [sh_col_slack]: cell (2,1) = −2 in red; route W2→S1 drawn red "
                    "dashed.",
    "cs_cycle": "A loop on the table, drawn cell by cell as named: +ε (2,1), −ε (1,1), +ε (1,3), −ε (3,3), +ε "
                "(3,2), −ε (2,2); row and column sums unchanged (ticks).",
    "cs_cycle_cost": "'Δcost = (6 − 4 + 2 − 3 + 4 − 7) ε = −2ε'; 'prices cancel around the cycle'; ε = 0.1 "
                     "[sh_col_theta]; '4.6 − 0.2 = 4.4' [sh_col_saving]; the table morphs into P*.",
    "cs_simplex": "Small loop icon: 'prices → negative slack → cycle → repeat' with label 'simplex method'.",
    # S06
    "ra_gauge": "Two rows of tags; '+t' on all orange tags and '−t' on all blue tags; route prices unchanged; "
                "'bill change = t·1 − t·1 = 0'.",
    "ra_gauge_ex": "Solver output f = (0, 2, −1), g = (4, 5, 2) [sh_f_lp, sh_g_lp] next to ours (1, 3, 0), (3, 4, "
                   "1); 'shift by 1'.",
    "ra_rate": "Supplies a(t) = (0.5 + t, 0.3 − t, 0.2) with t on a slider.",
    "ra_rate_plot": "Plot of the optimal cost against t [sh_rate_t, sh_rate_L]: the points at t in [−0.3, 0.1] on "
                    "a line of slope −2 (yellow) [sh_rate]; label 'slope = f1 − f2 = 1 − 3 = −2'.",
    "ra_rate_why": "'cost(t) = bill(t) = ⟨f, a(t)⟩ + ⟨g, b⟩ = 4.4 + (f1 − f2) t'.",
    "ra_kinks": "The rest of the curve: slope −4 for t < −0.3 and +1 for t > 0.1 [sh_rate_L]; the two kinks "
                "marked.",
    "ra_convex": "Several bill lines (thin grey) whose upper envelope is the cost curve (green); a chord above "
                 "the curve; tag 'convex'.",
    "ra_recap": "Recap box, five short lines revealed as spoken.",
    # S07
    "ge_title": "Chapter card 'Chapter 3 · Duality for distributions'.",
    "ge_dist": "An axis with a smooth density (area shaded = mass between two places) and next to it a few "
               "atoms drawn as bars.",
    "ge_running": "Bottom axis: orange block of height 1 on [0, 1] ('α = uniform on [0, 1]'); top axis: blue "
                  "bars of heights 1/3 at 0 and 2/3 at 1 ('β = ⅓ δ0 + ⅔ δ1').",
    "ge_cost": "'c(x, y) = (x − y)²'.",
    "ge_coupling": "A square of pairs (x across, y up) with a shaded coupling; marginals projected on the two "
                   "axes.",
    "ge_plan": "Back to the two axes: green arrows from [0, 1/3] to 0 and from [1/3, 1] to 1.",
    "ge_plan_cost": "'∫_0^{1/3} x² dx + ∫_{1/3}^1 (1 − x)² dx = 1/81 + 8/81 = 1/9' [re_cost].",
    "ge_prices": "f(x) as an orange curve over the source axis, g as two blue tags at 0 and 1; rule 'f(x) + g(y) "
                 "≤ c(x, y) for all x, y'.",
    "ge_bill": "'bill = ∫ f dα + ∫ g dβ'; under '∫ f dα' the words 'average of f over α'.",
    "ge_weak": "'∫ f dα + ∫ g dβ = ∫ (f(x) + g(y)) dπ ≤ ∫ c dπ'.",
    "ge_theorem": "Theorem box: 'compact spaces, continuous c ⇒ min over couplings = max over admissible (f, g); "
                  "the max is attained' (book, Prop. 5.5); tag 'Kantorovich potentials'.",
    "ge_theorem2": "Note under the box: 'c = |x − y|²: also on the whole line or the plane, if ∫|x|² dα and ∫|y|² dβ "
                   "are finite' (book, Prop. 5.12).",
    "ge_example_g": "Blue tags g(0) = 0, g(1) = 1/3 [re_g].",
    "ge_example_f": "Plot on [0, 1]: x² and (x − 1)² − 1/3 thin grey, their minimum f in orange, crossing at "
                    "x = 1/3 marked.",
    "ge_example_adm": "Two lines: 'f(x) + g(0) ≤ x² = c(x, 0)' and 'f(x) + g(1) ≤ (x − 1)² = c(x, 1)', each next to "
                      "its parabola; tag 'admissible'.",
    "ge_example_bill": "'∫ f = −1/9' [re_int_f] (area under f shaded), '+ ⅓·0 + ⅔·⅓ = 2/9', '= 1/9' [re_bill] "
                       "in yellow next to 'cost 1/9'.",
    # S08
    "sl_def": "'s(x, y) = c(x, y) − f(x) − g(y) ≥ 0'.",
    "sl_rule": "'π puts mass only where s = 0' (Proposition 5.7); tag 'contact set'.",
    "sl_running": "Plot over x in [0, 1]: s(x, 0) (zero on [0, 1/3] in green, then rising 2x − 2/3) and s(x, 1) "
                  "(2/3 − 2x falling to 0 at 1/3, then zero in green) [re_slack_at].",
    "sl_running_plan": "The green zero parts are coloured like the plan arrows of S07 (left third → 0, rest → 1).",
    "sl_bells": "Two bells: orange N(0, 1) and blue N(1, 2²); formulas f(x) = −x² − 2x, g(y) = y² − (y − 1)²/2.",
    "sl_bells_slack": "Heat map of s over x in [−2.5, 2.5], y in [−4, 6] (bells.npz), dark = zero; formula "
                      "s = (y − 1 − 2x)²/2; the valley line y = 1 + 2x drawn green.",
    "sl_bells_map": "Label 'T(x) = 1 + 2x'; 'bill = 2 = 1² + (2 − 1)² = W2²' [bl_bill, bl_W2sq].",
    "sl_forbid": "Bright region labelled 'forbidden (s > 0)' in red; valley floor labelled 'the plan lives here'.",
    "sl_recap": "Recap box, five short lines.",
    # S09
    "ct_title": "Chapter card 'Chapter 4 · c-transforms: the best answer'.",
    "ct_question": "f tags fixed (orange); blue g tags show question marks.",
    "ct_discrete": "Cost table; for each row, '− f_i' written at the left; the table C − f; column minima circled "
                   "yellow; 'g_j = min_i (C_ij − f_i)'.",
    "ct_example": "f = 0 → minima (4, 4, 2) [sh_cheap_g]; then f = (1, 3, 0): C − f = [[3,7,1],[3,4,5],[5,4,3]] "
                  "→ (3, 4, 1) = g [sh_g].",
    "ct_def": "'f^c(y) = inf_x c(x, y) − f(x)' and 'g^c̄(x) = inf_y c(x, y) − g(y)'.",
    "ct_envelope": "Plot: five V curves |x_i − y| − f_i (grey) for the points x_i [envelope.npz xi, fi] "
                   "(orange dots on the axis); their lower envelope in blue.",
    "ct_envelope2": "Same with parabolas (x_i − y)² − f_i; envelope in blue (envelope.npz envP).",
    "ct_running": "Plot on [0, 1]: x² − 0 and (x − 1)² − 1/3 (grey); lower envelope in orange = f of chapter 3.",
    "ct_running2": "'f^c(0) = 0, f^c(1) = 1/3' [re_fc]; two arrows: f → g, g → f.",
    # S10
    "sd2_improve": "'f(x) + f^c(y) ≤ c(x, y)' (by definition) and 'bill(f, f^c) ≥ bill(f, g)'.",
    "sd2_semidual": "'max_f ∫ f dα + ∫ f^c dβ' with tag 'semi-dual'.",
    # S11
    "al_intro": "Tag 'Exercise 3'; the fact 'min_k A_k ≤ A_j for every j'.",
    "al_i": "Rule (i) 'f ≤ f′ ⇒ f^c ≥ f′^c'.",
    "al_ii": "Rule (ii) 'f^{c c̄} ≥ f' with its three-line proof built as spoken.",
    "al_iii": "Rule (iii) 'g^{c̄ c} ≥ g'.",
    "al_iv": "Rule (iv) 'f^{c c̄ c} = f^c' with the two inequalities and the rules they use.",
    "al_example": "Points 0, 1, 2; f = (0, 2, 1) [ct_f]; table c − f [ct_table] = [[0,1,2],[−1,−2,−1],[1,0,−1]]; "
                  "column minima (−1, −2, −1) [ct_fc] circled.",
    "al_example2": "f^{c c̄} = (1, 2, 1) [ct_fcc] next to f; f^{c c̄ c} = (−1, −2, −1) [ct_fccc].",
    "al_meaning": "'f → f^{c c̄}: higher (rule 2), same best answer (rule 4) ⇒ bill grows'.",
    "al_closed": "Definition box 'f = g^c̄ for some g: c-concave'; 'best prices: (f, f^c) with f c-concave'.",
    # S12
    "alt_idea": "Loop diagram 'f → g = f^c → f = g^c̄ → …' and a bill counter.",
    "alt_run": "Tags update: f = (0,0,0), g = (4,4,2), bill 3.6; then f = (0,2,0) [sh_alt_f], bill 4.2 "
               "[sh_alt_bills].",
    "alt_stuck": "g recomputed = (4,4,2) (unchanged, flashes); counter stays at 4.2 below a yellow line 4.4.",
    "alt_why": "The two tight routes (1,1) and (1,3) shown on the table; the joint move '+1 f1, +1 f2, −1 g1, "
               "−1 g3' and '+0.5 + 0.3 − 0.4 − 0.2 = +0.2'.",
    "alt_start": "Two small rows: 'start (0, 0, 1) → 4.0' [sh_alt_from001], 'start (1, 0, 0) → 4.4' "
                 "[sh_alt_from100].",
    "alt_sinkhorn": "Card 'Lecture 7: entropic regularisation, Sinkhorn's algorithm'.",
    # S13
    "lip_def": "A curve with a slope-L cone (double cone) at one point: the graph stays inside; '|h(y) − h(y′)| ≤ "
               "L |y − y′|'.",
    "lip_claim": "Several V curves (grey), envelope in blue; 'envelope of L-Lipschitz curves is L-Lipschitz'.",
    "lip_proof": "Points y and y′ marked; curve i (lowest at y) highlighted; the chain 'env(y′) ≤ h_i(y′) ≤ "
                 "h_i(y) + L|y − y′| = env(y) + L|y − y′|'.",
    "lip_meaning": "'c(x, y) = |x − y| ⇒ f^c is 1-Lipschitz' [lip_env_slope = 1].",
    "lip_theory": "Caption 'all candidates equally regular ⇒ a best one exists (compactness)'.",
    "lip_recap": "Recap box, six short lines.",
    # S14
    "rc1_title": "Title 'Summary of part 1'.",
    "rc1_certify": "Bullet 'matching bill = certificate' with the 4.4 = 4.4 icon.",
    "rc1_duality": "Bullet 'min cost = max bill (Kantorovich)'.",
    "rc1_slack": "Bullet 'mass only where slack = 0' with the valley icon.",
    "rc1_ctrans": "Bullet 'best answer = c-transform (lower envelope)' with the envelope icon.",
    "rc1_next": "Card 'Part 2: Brenier · semi-discrete · W1 · GANs'.",
    # S15
    "i2_hello": "Title 'Duality · Part 2: what duality gives', above 'Optimal Transport for Machine Learning · "
                "Lecture 4'.",
    "i2_recall": "'f(x) + g(y) ≤ c(x, y)', 'bill = ∫ f dα + ∫ g dβ', 'min cost = max bill'.",
    "i2_recall2": "'mass only where s = 0', 'f^c(y) = inf_x c(x, y) − f(x)'.",
    "i2_running": "Two small pictures: the shipping diagram (cost 4.4) and the running example (block → two bars, "
                  "cost 1/9).",
    "i2_plan": "Four numbered lines: 5 Brenier / 6 semi-discrete / 7 W1 / 8 GANs.",
    # S16
    "br_title": "Chapter card 'Chapter 5 · Brenier's theorem'.",
    "br_map": "Left: a source point sending two arrows (split coupling, labelled 'coupling: may split'); right: "
              "arrows one per point ('map: x ↦ T(x)').",
    "br_statement": "Theorem box: 'c = |x − y|², α has a density ⇒ the optimal coupling is a map, unique, "
                    "T = ∇φ with φ convex'; small note 'α, β with finite second moments'.",
    "br_density": "A smooth density (spread) next to a point mass and a line segment of mass (crossed out "
                  "in red).",
    "br_convex": "A convex graph (purple) with a chord above it, then a tangent line below it.",
    "br_gradient": "A 2-D contour plot of a bowl with gradient arrows pointing uphill; then the 1-D derivative "
                   "increasing.",
    "br_line": "The 1-D increasing map: arrows that do not cross.",
    "br_steps": "Four numbered steps revealed as spoken.",
    # S17
    "co_expand": "'|x − y|² = |x|² + |y|² − 2⟨x, y⟩'; '⟨x, y⟩ = x1 y1 + x2 y2'.",
    "co_constant": "'∫|x|² dπ = ∫|x|² dα' and '∫|y|² dπ = ∫|y|² dβ' greyed out as constants.",
    "co_max": "'min cost ⇔ max ∫⟨x, y⟩ dπ'; small 1-D picture: large x paired with large y.",
    "co_prices": "'f = |x|² − 2φ, g = |y|² − 2ψ' then 'f + g ≤ c ⇔ φ(x) + ψ(y) ≥ ⟨x, y⟩'.",
    "co_bill": "'max bill ⇔ min ∫φ dα + ∫ψ dβ'.",
    "co_running": "Plot of φ(x) = max(0, x − 1/3) on [0, 1] in purple; tags ψ(0) = 0, ψ(1) = 1/3 [re_psi].",
    # S18
    "le_question": "'ψ(y) ≥ xy − φ(x) for all x' then 'ψ(y) = sup_x xy − φ(x)'.",
    "le_name": "'φ*(y) = sup_x xy − φ(x)' with tag 'Legendre transform'.",
    "le_picture": "Plot of a convex φ (purple) with the line through the origin of slope y (yellow); the gap "
                  "between them shown as vertical segments, the largest one highlighted.",
    "le_tangent": "The tangent of slope y at the point of largest gap; it crosses the vertical axis at −φ*(y) "
                  "(labelled).",
    "le_example": "φ = x²/2: the gap is largest at x = y; 'φ*(y) = y²/2'.",
    "le_running": "Running φ (purple, kink at 1/3); line of slope y; largest gap at the kink; 'φ*(y) = y/3 on "
                  "[0, 1]' [re_phistar_1]; 'φ*(0) = 0 = ψ(0), φ*(1) = 1/3 = ψ(1)'.",
    "le_convex": "Many lines in y (thin grey) and their upper envelope φ* (purple).",
    "le_fy": "'φ(x) + φ*(y) ≥ xy' with tag 'Fenchel–Young'; 'equality ⇔ y is a slope of φ at x'.",
    "le_subgradient": "At the kink of the running φ, a fan of lines with slopes from 0 to 1 touching at 1/3; "
                      "label '∂φ(1/3) = [0, 1]'.",
    "le_double": "'φ** = φ' (φ convex).",
    # S19
    "bp_convex": "'ψ = φ*, φ = ψ* ⇒ φ convex'; 'f c-concave ⇔ |x|² − f convex'.",
    "bp_contact": "'s = 0 ⇔ φ(x) + φ*(y) = ⟨x, y⟩ ⇔ y ∈ ∂φ(x)'.",
    "bp_smooth": "Where φ is smooth: one tangent, 'y = ∇φ(x)'.",
    "bp_ae": "'kinks: zero volume' and 'α has a density ⇒ no mass on kinks'.",
    "bp_map": "'T = ∇φ, φ convex' boxed yellow.",
    "bp_unique": "'every optimal plan on the same contact set ⇒ same map'.",
    "bp_running": "Plot of φ = max(0, x − 1/3); slope 0 on the left → green arrows to 0; slope 1 on the right → "
                  "arrows to 1; the kink point marked 'no mass'.",
    "bp_counter": "Red: point mass at 0 split into ½ at −1 and ½ at 1; φ = |x| with its kink at 0 under the mass.",
    "bp_ml": "Small network diagram labelled 'input-convex network φ_θ' → '∇φ_θ'.",
    "br_recap": "Recap box, five short lines.",
    # S20
    "sm_title": "Chapter card 'Chapter 6 · Semi-discrete transport'.",
    "sm_example": "The unit square with uniform grey mass and five blue depots y_1..y_5 with shares b_j "
                  "[lc_Y, lc_b].",
    "sm_v": "Blue tags v_1 … v_5 at the depots; 'v_j = g(y_j)'.",
    "sm_f": "'f = v^c̄:  f(x) = min_j c(x, y_j) − v_j' (keep the m target prices, transform them).",
    "sm_E": "'E(v) = ∫ min_j (c(x, y_j) − v_j) dα(x) + Σ_j v_j b_j' with tag 'm numbers'.",
    "sm_cells": "The square partitioned into cells (Laguerre), one colour per depot; one point x with an arrow to "
                "its depot; 'L_j(v)'.",
    "sm_voronoi": "v = 0: Voronoi cells (cells.npz lab0); walls straight.",
    "sm_bonus": "'− v_j': one price raised, its cell grows (animation between two partitions).",
    "sm_running": "The interval [0, 1] with depots 0 and 1; wall at x* = (1 + v1 − v2)/2 (formula); with v = 0 "
                  "the wall at 1/2; masses '1/2 vs wanted 1/3' in red.",
    # S21
    "gr_formula": "'∂E/∂v_j = b_j − α(L_j(v))' with tag 'wanted − attracted' (Proposition 6.9).",
    "gr_why": "One cell highlighted; 'min drops by h on L_j' and 'Σ v_j b_j rises by h b_j'.",
    "gr_concave": "Small upside-down bowl icon; 'E concave'.",
    "gr_optimum": "'gradient = 0 ⇔ α(L_j) = b_j for all j' then 'map x ↦ y_j on L_j is optimal'.",
    "gr_running": "Interval picture; gradient (−1/6, 1/6) [re_grad0]; one step: v = (−1/6, 1/6) [re_v1]; the wall "
                  "slides from 1/2 to 1/3 [re_wall_v1].",
    "gr_running2": "Curve E along v = (−d/2, d/2) (re_E_d, re_E_curve) with the two points E(0) = 1/12 [re_E0] and "
                   "E = 1/9 at the top [re_Ev1].",
    "gr_2d": "The square, five depots with shares 0.1, 0.15, 0.35, 0.2, 0.2 [lc_b] as bars on the right.",
    "gr_2d_start": "Voronoi cells (lab0); bars of attracted mass next to wanted shares: 0.22, 0.22, 0.16, 0.19, "
                   "0.20 [lc_masses_0]; the central bar (0.16 vs 0.35) highlighted.",
    "gr_2d_run": "Cells animate through steps 1, 2, 3, 5, 8, 12, 20, 40 (cells.npz lab*); bars converge; "
                 "step counter.",
    "gr_2d_end": "Final cells; bars match [lc_masses_end]; plot E against step: 0.036 → 0.0511 [lc_E, lc_E_end]; "
                 "'transport cost of the cells: 0.0511' [lc_primal_end].",
    "gr_stoch": "Random points drop on the square one by one; the chosen cell flashes; update rule 'v ← v + τ(b − "
                "e_j)'.",
    "gr_stoch2": "Table: 1,000 draws → 0.0506; 10,000 → 0.0510; optimum 0.0511 [lc_stoch].",
    # S22
    "qu_problem": "'min over y_1..y_m and weights of W2²(α, β)'; small picture: an image and a 16-colour palette "
                  "(drawn as 16 swatches).",
    "qu_free": "Voronoi cells of the chosen points; 'weights = cell masses' (Proposition 6.13).",
    "qu_mean": "One cell with its centre of mass marked; 'best point = mean'.",
    "qu_lloyd": "Loop 'cells → centres → cells'; tag 'Lloyd = k-means'.",
    "qu_example": "Interval [0, 1]; two points moving: (0.1, 0.3) → (0.1, 0.6) → (0.175, 0.675) → … → (1/4, 3/4) "
                  "[ll_hist]; energy counter 0.115 → 0.032 → 0.024 → 0.022 → 1/48 [ll_limit].",
    "qu_trap": "Rectangle 2 × 1 twice: left/right split with points (0.5, 0.5), (1.5, 0.5): 0.167 [rect_good]; "
               "top/bottom split with points (1, 0.25), (1, 0.75): 0.354 [rect_bad] in red.",
    "qu_rate": "'error ~ m^(−1/d)'; 'd = 10: half the error ⇒ 2^10 ≈ 1000 × more points'.",
    "sm_recap": "Recap box, five short lines.",
    # S23
    "kr_title": "Chapter card 'Chapter 7 · The W1 distance'.",
    "kr_recall": "'W_p^p = min over couplings ∫ |x − y|^p dπ'; 'p = 1: W1'.",
    "kr_lip": "'potentials 1-Lipschitz' with a slope-1 cone icon.",
    "kr_trick": "'f^c(y) = inf_x |x − y| − f(x) = −f(y)': term x = y gives −f(y); others ≥ −f(y).",
    "kr_theorem": "'W1(α, β) = max over 1-Lipschitz f of ∫ f dα − ∫ f dβ' boxed; tag 'Kantorovich–Rubinstein'.",
    "kr_meaning": "Caption 'f = a test: score each place, slope ≤ 1'.",
    "kr_running": "Running example on the two axes with green arrows; '∫_0^{1/3} x dx + ∫_{1/3}^1 (1 − x) dx = "
                  "5/18' [re_W1_plan].",
    "kr_witness": "The tent f(x) = −|x − 1/3| in purple over [0, 1]; '∫ f dα = −5/18' [re_W1_int_f_alpha], "
                  "'∫ f dβ = −5/9' [re_W1_int_f_beta]; difference 5/18 [re_W1_witness] in yellow.",
    # S24
    "tv_def": "'‖α − β‖_TV = Σ |a_i − b_i|'.",
    "tv_dual": "'TV = max over |f| ≤ 1', 'W1 = max over slope ≤ 1' side by side; tag 'dual norms'.",
    "tv_ex1": "Tag 'Exercise 1'; 'c(x, y) = 1 if x ≠ y' ⇒ 'cost = ½ TV'.",
    "tv_ex1_num": "Two bar charts: orange (0.5, 0.3, 0.2), blue (0.2, 0.3, 0.5) [ex1_a, ex1_b]; common part "
                  "(0.2, 0.3, 0.2) [ex1_keep] in green stays; 0.3 moves; 'TV = 0.6, ½ TV = 0.3' [ex1_tv, ex1_W].",
    "tv_ex1_price": "Price f = (1, 0, 0), −f on the target; 'bill = 0.3' [ex1_witness].",
    "tv_ex2": "Tag 'Exercise 2'; 'd_min/2 · TV ≤ W1 ≤ d_max/2 · TV'; bar charts on the places 0, 1, 3 (spaced by "
              "distance): orange (0.5, 0.3, 0.2), blue (0.2, 0.4, 0.4) [ex2_a, ex2_b]; TV = 0.6 [ex2_tv]; "
              "'0.3 ≤ 0.7 ≤ 0.9' [ex2_low, ex2_W1, ex2_high].",
    "tv_ex2_meaning": "Caption 'finite set: same notion of close'.",
    "tv_dirac": "Line with a point mass at 0 (blue) and one at 1/n (orange) moving toward 0 as n grows; two "
                "counters: W1 = 1/n → 0, TV = 2 [tv_dirac].",
    "tv_meaning": "Two captions: 'TV: place by place', 'W1: how far'.",
    "w1_recap": "Recap box, four short lines.",
    # S25
    "gm_title": "Chapter card 'Chapter 8 · Generative models and Wasserstein GANs'.",
    "gm_model": "Diagram: noise z (small grey cloud) → box 'generator T_θ (parameters θ)' → orange samples; "
                "'α_θ'.",
    "gm_data": "Blue points 'data y_1 … y_n'; 'β = (1/n) Σ δ_{y_j}'.",
    "gm_goal": "'choose θ: α_θ close to β'; question 'which distance?'.",
    "gm_kl": "'maximum likelihood: needs the density of α_θ'; orange samples on a thin curve in the plane, "
             "label 'no density'.",
    "gm_js": "'JS: compare α and β with (α + β)/2', '≤ log 2'.",
    "gm_saturate": "Two blocks sliding apart on an axis; plot JS(t) [js_t, js_curve] rising to log 2 = 0.69 "
                   "[js_log2] at t = 1, then flat.",
    "gm_flat": "W1 = t added on the same plot (purple line), still decreasing toward 0 as t → 0.",
    "gm_dirac": "Two point masses: 'JS = log 2', 'W1 = |t|'.",
    # S26
    "wg_loss": "'min_θ max_{f 1-Lipschitz} mean f(data) − mean f(T_θ(z))'; note 'f ↦ −f swaps the order'.",
    "wg_critic": "Tag 'critic = Kantorovich potential'; small picture: high on data (blue), low on samples "
                 "(orange).",
    "wg_alt": "Loop: 'critic steps (max)' ↔ 'generator step (min)'.",
    "wg_toy": "The plane: 30 blue data points on an arc, 30 orange points far away [critic.npz data, gens[0]]; "
              "caption 'exact critic: LP values at 60 points, extended by f(x) = min_k f_k + |x − z_k|'.",
    "wg_toy_critic": "The critic as a purple height map with contour lines (extended from the LP values by "
                     "f(x) = min_k f_k + |x − z_k|); arrows from orange points uphill toward their partners.",
    "wg_toy_steps": "Animation of the six steps (critic.npz gens) with the critic redrawn; counter W1: 2.53, 2.08, "
                    "1.63, 1.18, 0.76, 0.40, 0.16 [gan_W1].",
    "wg_clip": "'clip each weight to [−c, c]' with tag 'a proxy (book Remark 7.26)'.",
    "wg_gp": "'+ λ (|∇f| − 1)²', '|∇f| = steepest slope', 'λ: a weight', 'at random points between data and "
             "samples'; tag 'gradient penalty'.",
    "wg_caveat": "Caption 'loss ≈ W1; target: a Kantorovich potential'.",
    # S27
    "sum_title": "Title 'Summary of Lecture 4'.",
    "sum_dual": "Bullet 'min cost = max bill; matching values certify'.",
    "sum_slack": "Bullet 'mass only where slack = 0'.",
    "sum_ctrans": "Bullet 'best answer: c-transform'.",
    "sum_brenier": "Bullet 'quadratic: Legendre, T = ∇φ (Brenier)'.",
    "sum_semi": "Bullet 'semi-discrete: balance Laguerre cells'.",
    "sum_w1": "Bullet 'W1: 1-Lipschitz duals; sees distances'.",
    "sum_next": "'Next: Lecture 5, sliced optimal transport'.",
}


# ---------------------------------------------------------------- round-2 review updates (pictures as built)
LAYOUT.update({
    "S03_WeakDuality": "Formula chain in the centre (built line by line); then the same proof with numbers: two "
                       "3x3 tables side by side (route prices f_i + g_j in yellow, costs C in grey) and two sum "
                       "lines below; then a horizontal number line from 3 to 5.2 with bills (left, yellow) and "
                       "plan costs (right, green).",
    "S04_StrongDuality": "Formulas centred, built term by term; a penalty graph on the right in sd_wall (green "
                         "dot at gap 0, red arrows to +∞ elsewhere); a 2x2 game table with row maxima and column "
                         "minima in sd_game; two small graphs of P·slack against P in sd_inner.",
    "S05_Slackness": "Left: the shipping diagram with the plan's routes in green and price tags. Right: one 3x3 "
                     "table at a time (slack, cost, a plan), with small green amounts written in the cells.",
    "S06_Rates": "First the shipping diagram with price tags; then a small diagram at the top left and a plot of "
                 "the optimal cost against t (t across from −0.5 to 0.3, cost up from 4.0 to 6.0); the plan's two "
                 "changing amounts at the bottom left.",
    "S12_Alternate": "The cost table on the right with the row or column minima of each best answer circled; "
                     "two rows of price tags (f orange, g blue) on the diagram on the left; a bill counter "
                     "climbing 3.6 → 4.2 and stopping below a yellow line at 4.4.",
    "S27_Summary": "Six bullet lines, each with the small icon of its chapter (as in S14), then the "
                   "next-lecture card.",
})
PICTURES.update({
    "tp_rules": "Row sums '= a1, a2, a3' (orange) and column sums 'b1, b2, b3' (blue) appear as each rule is "
                "spoken; 'P_ij ≥ 0'; then 'these plans form the set U(a, b)'.",
    "tp_cost": "All nine routes faint; the cost table appears; each row of the table is framed yellow, with its "
               "three routes highlighted, while that row is read.",
    "pr_greedy": "Greedy tags f = (2, 3, 0), g = (3, 4, 1); 'bill = 4.9'; cell (1,1) red with route W1→S1 and "
                 "'W1 → S1: 2 + 3 = 5 > 4'; then cell (1,3) red with route W1→S3 and 'W1 → S3: 2 + 1 = 3 > 2'; "
                 "tag 'not admissible'.",
    "pr_best_bill": "'bill = 0.5·1 + 0.3·3 + 0.2·0 + 0.4·3 + 0.4·4 + 0.2·1' '= 4.4' '= the cost of our plan?'; the "
                    "green plan arrows come back on the diagram.",
    "wd_example": "Two tables: route prices f_i + g_j for the best prices (yellow) and costs C (grey). The five "
                  "cells used by the 4.6 plan are filled green, with its amounts '×0.4', '×0.1', '×0.3', '×0.1', "
                  "'×0.1' in the corners. Lines 'bill = 0.4·4 + 0.1·2 + 0.3·7 + 0.1·4 + 0.1·1 = 4.4' (yellow) and "
                  "'cost = 0.4·4 + 0.1·2 + 0.3·7 + 0.1·4 + 0.1·3 = 4.6' (green). Cell W3→S3 framed in both tables: "
                  "'route price 1 < cost 3 → gap 0.1 × 2 = 0.2'.",
    "sd_wall": "'f_i (a_i − Σ_j P_ij)' with 'gap of row i'; graph: green dot '0' at gap 0, red arrows up to '+∞' "
               "at every other gap.",
    "sd_lagrangian": "The min-max formula; tag 'the Lagrangian · f, g: Lagrange multipliers'.",
    "sd_swap": "max and min swap places (animated); 'max min ≤ min max'; 'whoever chooses second can answer the "
               "first choice'.",
    "sd_game": "A 2x2 table [[1, 4], [3, 2]] with 'rows: want small' (orange) and 'columns: want large' (blue). "
               "Row maxima 'max 4', 'max 3' appear, 3 boxed: 'rows first: 3'. Column minima 'min 1', 'min 2' "
               "appear, 2 boxed: 'columns first: 2'. Then 'choosing second helps'.",
    "sd_deep": "'= weak duality' next to 'max min ≤ min max'; tag 'for linear programs: equal (the deep part, "
               "proved in the book)'.",
    "sd_inner": "Two small graphs of 'P · slack' against P ≥ 0: left 'slack < 0', a red line diving, '→ −∞'; "
                "right 'slack ≥ 0', a grey rising line with a yellow dot at P = 0: 'best: P = 0, value = bill'.",
    "cs_contact": "Zero-slack cells framed yellow ('zero slack = contact'); the plan's amounts '×0.3', '×0.2', "
                  "'×0.1', '×0.2', '×0.2' written into the slack-table cells: each sits on a 0; the plan arrows "
                  "grow on the diagram.",
    "cs_meaning": "'used route ⇒ price = cost' while the amounts flash; then 'company cheaper ⇒ route empty' "
                  "while the four positive-slack cells are framed grey.",
    "cs_walk": "The cost table; tags filled in walk order; each step highlights its route on the diagram in "
               "yellow, frames its cost cell, and adds a line '4 − 1 = 3' etc. under the table.",
    "cs_walk_check": "The four unused cells of the cost table get 'slack 3 ✓', 'slack 4 ✓', 'slack 2 ✓', "
                     "'slack 2 ✓' (yellow) as each is named; tag 'certified: bill = cost = 4.4'.",
    "cs_colleague": "Tags reset to '?'. The colleague's plan table [[0.4,0,0.1],[0,0.3,0],[0,0.1,0.1]] "
                    "(green, 'colleague's plan: cost 4.6'); its five arrows grow one by one as named.",
    "cs_colleague_walk": "Walk animated like cs_walk: f1 = 0, then g1 = 4, g3 = 2, f3 = 1, g2 = 3, f2 = 4; each "
                         "route flashes yellow, with a line '4 − 0 = 4 (cost − price)' etc. under the table.",
    "cs_cycle": "The colleague's plan table (title 'move ε around a cycle'): '+ε' and '−ε' marks appear cell by "
                "cell as each move is named, joined by a yellow loop; on the diagram the added routes in yellow, "
                "the reduced ones in red; ticks on all row and column sums.",
    "cs_cycle_cost": "'Δcost = (6 − 4 + 2 − 3 + 4 − 7) ε = −2ε'.",
    "cs_cycle_why": "'each f, g: once with +, once with −'; 'slacks: −2, 0, 0, 0, 0, 0 → Δcost = −2'; the new "
                    "route's cell framed red.",
    "cs_cycle_end": "The three '−ε' cells framed (0.4, 0.3, 0.1); 'ε up to 0.1: 4.6 − 0.2 = 4.4'; the table "
                    "becomes our optimal plan and the arrows switch back to it.",
    "ra_gauge": "'+ s' next to each f tag, '− s' next to each g tag; route W1→S2 highlighted with "
                "'(f_i + s) + (g_j − s) = f_i + g_j'; 'bill change = s·1 − s·1 = 0'.",
    "ra_rate_plot": "Axes (t from −0.5 to 0.3, optimal cost from 4.0 to 6.0); green dots of the optimal cost for "
                    "t in [−0.3, 0.1]; the bill line of our prices in yellow: 'bill of our prices: slope f1 − f2 "
                    "= 1 − 3 = −2'.",
    "ra_rate_why": "'P11 = 0.3 + t', 'P21 = 0.1 − t', 'same routes, all zero slack'; 'cost(t) = bill(t) = 4.4 + "
                   "(f1 − f2) t'.",
    "ra_kinks": "The whole cost curve (green) with all dots; a yellow dot moves along it as t sweeps 0 → −0.3 → "
                "0.1, with live values after 'P11 =' and 'P21 ='; each value turns red at 0, exactly at a kink; "
                "dashed lines with 'W1 → S1 empty' and 'W2 → S1 empty'; 'slope −4', 'slope +1'.",
    "ra_convex": "Three bill lines (thin yellow, slopes −4, −2 and +1), whose upper envelope is the cost curve "
                 "(green); a dashed chord above the curve; tag 'convex: the largest of straight lines'.",
    # part 1, chapters 3 to 4
    "ge_coupling": "The square of pairs, axes labelled 'x: source' (across) and 'y: target' (up). The running "
                   "example's coupling: two green segments, [0, 1/3] at height y = 0 and [1/3, 1] at height "
                   "y = 1. A vertical strip over an interval of x lights up: 'carries α's mass there'. Then the "
                   "horizontal line y = 0 lights up: 'carries ⅓ = β's mass at 0'.",
    "ge_prices": "A generic orange curve labelled 'some f(x)' over the source axis, g as two blue tags; rule "
                 "'f(x) + g(y) ≤ c(x, y) for all x, y'.",
    "ge_bill": "'bill = ∫ f dα + ∫ g dβ'. On the running example: f over the orange block with its area shaded, "
               "'density: ∫ f(x)·1 dx'; the blue bars with 'atoms: ⅓·g(0) + ⅔·g(1)'.",
    "ge_theorem": "Short theorem box: 'compact spaces, c continuous ⇒ min cost = max bill, and best prices "
                  "exist'; tag 'Kantorovich potentials' (book, Prop. 5.5).",
    "ge_theorem2": "The box fades to its first line; a separate note: 'c = |x − y|²: also on the line or the "
                   "plane, if the average squared distances to 0 are finite' (book, Prop. 5.12).",
    "ge_example_bill": "'∫ f = 1/81 + 8/81 − 2/9 = −1/9' [re_int_f], with the part of the area above 0 shaded "
                       "light orange and the part below 0 shaded grey; '+ ⅓·0 + ⅔·⅓ = 2/9'; '= 1/9' [re_bill] in "
                       "yellow next to 'cost 1/9'.",
    "sl_def": "'s(x, y) = c(x, y) − f(x) − g(y) ≥ 0'; next to it the landscape of the bells example (heat map "
              "over x across and y up, dark = zero), captioned 'a landscape over the pairs (x, y)'.",
    "sl_rule": "The zero set of the landscape drawn green: tag 'contact set'; 'for optimal f, g: π puts mass "
               "only where s = 0' (Proposition 5.7).",
    "sl_running": "'running example: y is 0 or 1 → two curves'; plot over x in [0, 1]: s(x, 0) (zero on "
                  "[0, 1/3] in green, then rising) and s(x, 1) (falling to 0 at 1/3, then zero in green).",
    "sl_running_plan": "Next to the plot, the plan arrows of S07 appear (left third → 0, rest → 1), matching the "
                       "green zero parts.",
    "sl_bells": "Two bells: orange 'mean 0, sd 1' and blue 'mean 1, sd 2'; formulas f(x) = −x² − 2x, "
                "g(y) = y² − (y − 1)²/2.",
    "sl_bells_slack": "Heat map of s over x in [−2.5, 2.5] (across, 'x: source') and y in [−4, 6] (up, 'y: "
                      "target'), dark = zero; the orange bell along the x axis, the blue bell along the y axis; "
                      "formula s = (y − 1 − 2x)²/2; the valley line y = 1 + 2x drawn green.",
    "sl_bells_map": "The orange bell is stretched by 2 and shifted by 1 onto the blue one (animated); "
                    "'T(x) = 1 + 2x'; 'bill = 2 = 1² + (2 − 1)²'.",
    "sl_forbid": "The bright region labelled 'forbidden (s > 0)' in grey; the valley floor labelled 'the plan "
                 "lives here' in green.",
    "ct_def": "'f^c(y) = min_x c(x, y) − f(x)' ('a function of y') and 'g^c̄(x) = min_y c(x, y) − g(y)' ('the bar: "
              "the way back').",
    "sd2_improve": "The envelope f^c (blue) and an admissible g drawn below it (dashed blue): 'any admissible g ≤ "
                   "f^c'; 'masses ≥ 0 ⇒ bill(f, f^c) ≥ bill(f, g)'.",
    "al_i": "Rule (i) 'f ≤ h ⇒ f^c ≥ h^c'; the V curves move down as f rises, and their envelope with them.",
    "al_iv": "The proof of rule (ii) is cleared first; rule (iv) 'f^{c c̄ c} = f^c' with the two inequalities "
             "and the rules they use.",
    "alt_run": "On the cost table, the column minima of C − f circled (giving g = (4, 4, 2), bill 3.6), then the "
               "row minima of C − g circled (giving f = (0, 2, 0), bill 4.2) [sh_alt_bills]; tags update on the "
               "diagram.",
    "alt_why": "The two tight routes (1,1) and (1,3) framed on the cost table; the joint move '+1 f1, +1 f2, −1 "
               "g1, −1 g3' lands on (1, 3, 0), (3, 4, 1); '+0.5 + 0.3 − 0.4 − 0.2 = +0.2'.",
    "lip_proof": "Points y and y′ marked; curve i (lowest at y) highlighted; the chain 'env(y′) ≤ curve i at y′ "
                 "≤ curve i at y + L|y − y′| = env(y) + L|y − y′|'.",
    "rc1_duality": "Bullet 'min cost = max bill (Kantorovich)' with the number-line icon (3.6 … 4.4 | 4.4 … 4.6).",
    # part 2
    "br_density": "Three panels: a smooth density in the plane (spread, allowed); a point mass (crossed out in "
                  "red); a line segment of mass in the plane (crossed out in red).",
    "br_statement": "Theorem box: 'c = |x − y|², α has a density ⇒ the optimal coupling is a map, unique, T = ∇φ "
                    "with φ convex'; small note 'α, β: finite average squared distance to 0'.",
    "br_gradient": "A 2-D contour plot of a bowl; at one point, the two slopes along x1 and x2 drawn as short "
                   "arrows, then their vector, the gradient, pointing uphill; then the 1-D derivative never "
                   "decreasing.",
    "bp_ae": "A 2-D density with a crease line of a convex function drawn across it: 'kinks: zero area, no "
             "mass'; on the line, a slope that jumps at a few places.",
    "co_running": "'φ = (x² − f)/2' on screen, then 'φ(x) = max(0, x − 1/3)' plotted (purple).",
    "le_convex": "φ (purple) and φ* drawn in blue, the colour of the target price ψ.",
    "le_running": "φ* drawn in blue.",
    "kr_trick": "The slope-1 cone of chapter 4 drawn at y: 'f(x) ≥ f(y) − |x − y|', so '|x − y| − f(x) ≥ −f(y)'; "
                "the minimum is reached at x = y.",
    "kr_witness": "The tent f (purple) over the running example, with f(0) and f(1) marked on the blue bars.",
    "tv_def": "The two bar charts of exercise 2 (places 0, 1, 3), with the differences |α_i − β_i| shaded.",
    "tv_ex2": "Tag 'Exercise 2'; 'd_min/2 · TV ≤ W1 ≤ d_max/2 · TV'.",
    "tv_ex2_num": "Bar charts on the places 0, 1, 3: orange α (0.5, 0.3, 0.2), blue β (0.2, 0.4, 0.4); "
                  "'TV = 0.6'; arrows 0 → 1 (0.1) and 0 → 3 (0.2): 'W1 = 0.1 + 0.6 = 0.7'; bounds 0.3 ≤ 0.7 "
                  "≤ 0.9.",
    "gm_model": "Noise z as small orange-tinted dots → box 'T_θ' → orange samples; tag 'α_θ'.",
    "gm_js": "Two networks: generator → samples → second network 'real or generated?'; tag 'adversarial'.",
    "gm_js_def": "Densities p (orange) and q (blue) and their average m (dashed grey); 'JS = ½ ∫ p log(p/m) + "
                 "½ ∫ q log(q/m)'; 'p ≤ 2m ⇒ each log ≤ log 2 ⇒ JS ≤ log 2'.",
    "gm_saturate": "Two blocks [0, 1] (blue) and [t, 1 + t] (orange); the two non-overlap parts shaded, each "
                   "labelled '½ t log 2'; 'JS = t log 2'.",
    "gm_flat": "Curves against t: JS (grey, flat at log 2 after t = 1) and W1 = t (yellow).",
    "wg_toy": "Blue data arc (30 points), orange generated points y_k (30) far away; the critic's values at the "
              "60 points, then the critic as a purple-shaded height map.",
    "sm_cells": "Cells in light tints of blue (the target colour), one tint per depot, depots as blue dots.",
    "gr_2d": "The unit square with uniform mass in a light orange tint; five blue depots with their target "
             "shares written next to them.",
})


# ---------------------------------------------------------------- round-3 review updates
LAYOUT.update({
    "S03_WeakDuality": "Formula chain in the centre (built line by line); then the shipping diagram on the left "
                       "with the best price tags and the green arrows of a plan that costs 4.6, and on the right "
                       "first its plan table, then a route-by-route table (amount × price ≤ amount × cost); then "
                       "a horizontal number line from 3 to 5.2 with bills (left, yellow) and plan costs (right, "
                       "green).",
    "S08_Slack": "First the square of pairs of the running example (x across, y up) with the slack drawn as a "
                 "height over the lines y = 0 and y = 1; then the plot of the two slack curves; then the two "
                 "bells, and the heat map of the bells' slack over the (x, y) plane with the valley line.",
})
PICTURES.update({
    "wd_example": "The shipping diagram with the five green arrows of the 4.6 plan, growing one by one as each "
                  "amount is named, while its plan table fills in on the right (title 'a plan that costs 4.6'); "
                  "then the best price tags appear.",
    "wd_example2": "The plan table is replaced by a route-by-route table with columns 'route', 'amount × price' "
                   "(yellow), '≤', 'amount × cost' (grey). Each row appears as it is read, its route flashing on "
                   "the diagram: W1→S1 0.4 × 4 ≤ 0.4 × 4; W1→S3 0.1 × 2 ≤ 0.1 × 2; W2→S2 0.3 × 7 ≤ 0.3 × 7; "
                   "W3→S2 0.1 × 4 ≤ 0.1 × 4; W3→S3 0.1 × 1 < 0.1 × 3. Totals 'bill 4.4 ≤ cost 4.6'; the last row "
                   "framed: 'W3 → S3: 1 < 3, gap 0.1 × 2 = 0.2'.",
    "sd_swap": "max and min swap places (animated); 'max min ≤ min max'; 'whoever chooses second can answer the "
               "first choice'.",
    "sd_game": "A 2x2 table [[1, 4], [3, 2]] with 'plans: want small' (green, rows) and 'prices: want large' "
               "(columns). Row maxima 'max 4', 'max 3' appear, 3 boxed: 'plan first: 3'. Column minima 'min 1', "
               "'min 2' appear, 2 boxed: 'prices first: 2'. Then 'choosing second helps'.",
    "sd_inner": "Two small graphs of 'P · slack' against P ≥ 0: left 'slack < 0', a red line diving, '→ −∞'; "
                "right 'slack ≥ 0', a grey rising line with a yellow dot at P = 0: 'best: P = 0, term = 0: the "
                "bill remains'.",
    "cs_contact": "Zero-slack cells framed green ('zero slack = contact'); the plan's amounts '×0.3', '×0.2', "
                  "'×0.1', '×0.2', '×0.2' written into the slack-table cells: each sits on a 0; the plan arrows "
                  "grow on the diagram.",
    "cs_colleague": "Tags reset to '?'. The 4.6 plan's table [[0.4,0,0.1],[0,0.3,0],[0,0.1,0.1]] (green, 'the "
                    "plan that costs 4.6'); its five arrows grow one by one as named.",
    "cs_cycle": "The 4.6 plan's table (title 'move ε around a cycle'): '+ε' (yellow) and '−ε' (grey) marks appear "
                "cell by cell as each move is named, joined by a yellow loop; on the diagram the added routes in "
                "yellow, the reduced ones dashed green; ticks on all row and column sums.",
    "cs_violation": "Slack table for the walk's prices: cell W2→S1 filled red, the dashed red route, 'route W2 → "
                    "S1: 4 + 4 = 8 > 6'; tag 'not admissible: no certificate'.",
    "ra_kinks": "The whole cost curve (green) with all dots; a yellow dot moves along it as t sweeps 0 → −0.3 → "
                "0.1, with live values after 'P11 =' and 'P21 ='; each value turns yellow at 0, exactly at a "
                "kink; dashed lines with 'W1 → S1 empty' and 'W2 → S1 empty'; 'slope −4', 'slope +1'.",
    "pr_bill": "'bill = Σ f_i a_i + Σ g_j b_j' (orange and blue parts), '= ⟨f, a⟩ + ⟨g, b⟩' with 'brackets: add "
               "up the products, as in ⟨C, P⟩'.",
    "ge_plan": "'keeps the mass in order (Lecture 3)'; green arrows from [0, 1/3] to 0 and from [1/3, 1] to 1.",
    "ge_coupling": "The square of pairs on the right, axes 'x: source' (across) and 'y: target' (up), title "
                   "'coupling π'. Each arrow of the plan flies into its point (x, y) of the square; the points "
                   "join into two green segments, [0, 1/3] at height y = 0 and [1/3, 1] at height y = 1. A "
                   "vertical strip over an interval of x lights up: 'carries α's mass there'. Then the "
                   "horizontal line y = 0 lights up: 'carries ⅓ = β's mass at 0'.",
    "ge_example_bill": "On the plot, one area per spoken term: the area under x² on [0, 1/3] shaded orange, "
                       "'1/81'; the dashed parabola (x − 1)² on [1/3, 1] with its area shaded, '8/81'; a grey strip "
                       "2/3 wide and 1/3 high, '− 2/9'. On the left: '∫ f = 1/81 + 8/81 − ⅔·⅓ = −1/9', "
                       "'⅓·0 + ⅔·⅓ = 2/9', 'bill = −1/9 + 2/9 = 1/9' (yellow), '= cost of the plan: certified'.",
    "sl_def": "'s(x, y) = c(x, y) − f(x) − g(y) ≥ 0'; the square of pairs (x across, y up) of the running "
              "example; on the lines y = 0 and y = 1 the slack is drawn as a grey height profile ('height = "
              "slack'); captions 'a landscape over the square of pairs', 'running example: only y = 0 and y = 1 "
              "matter'.",
    "sl_rule": "The flat zero parts of the two profiles turn into the plan's two green segments; 'for optimal f, "
               "g: π puts mass only where s = 0' (Proposition 5.7); tag 'contact set = {s = 0} = the plan's two "
               "segments'.",
    "sl_bells_map": "The orange bell is stretched by 2 and shifted by 1 onto the blue one (animated); "
                    "'T(x) = 1 + 2x'; the valley line stays highlighted.",
    "sl_bells_bill": "'∫ f dα = −1 − 2·0 = −1' (orange), '∫ g dβ = 5 − ½·4 = 3' (blue), 'bill = −1 + 3 = 2' "
                     "(yellow), 'cost: average of (1 + x)² = 1 + 1 = 2' (green), revealed as spoken.",
    "al_example2": "Next to the first table, a second one 'c(x, y) − f^c(y)' with its row minima circled in "
                   "orange, giving f^{c c̄} = (1, 2, 1); lines 'f = (0, 2, 1)', 'f^{c c̄} = (1, 2, 1): higher, rule 2' "
                   "and 'f^{c c̄ c} = (−1, −2, −1) = f^c: rule 4'.",
    "alt_sinkhorn": "The lower envelope of the V curves (blue, with corners: 'hard minimum') and its soft-minimum "
                    "version (yellow, rounded); then the card 'Lecture 7: entropic regularisation · Sinkhorn's "
                    "algorithm · converges to the softened optimum, close to 4.4'.",
    # part 2
    "le_running": "On the running φ (purple), the yellow line through the origin rotates through slopes 0 → 1; "
                  "the largest gap stays at the kink x = 1/3 (marked); on a separate small axis labelled 'slope "
                  "y', φ*(y) = y/3 is traced in blue as the line rotates; '= ψ'.",
    "le_convex": "Thin grey lines y ↦ xy − φ(x) for several x, and their upper envelope φ* in blue: 'the largest "
                 "of straight lines is convex'.",
    "le_name": "'Legendre transform: φ*(y) = max_x xy − φ(x)'; then 'f^c(y) = y² − 2φ*(y)'.",
    "co_running": "'φ = (x² − f)/2' on screen, then 'φ(x) = max(0, x − 1/3)' plotted (purple); 'ψ(0) = 0, ψ(1) = "
                  "1/3' in blue.",
    "bp_counter": "The orange point mass at 0, blue half masses at −1 and 1, green arrows splitting; φ = |x| "
                  "(purple) with its kink at 0; only the label 'no map possible' in red.",
    "kr_witness": "The tent f (purple) over the running example: the area under it over the orange block shaded, "
                  "'∫ f dα = −5/18'; next to the blue bars '⅓·(−⅓) + ⅔·(−⅔) = −5/9'; in yellow '−5/18 − (−5/9) "
                  "= 5/18 = cost'; the green plan arrows, each running down the tent from its peak at 1/3 at "
                  "slope exactly 1.",
    "tv_def": "Exercise 1's two bar charts (orange and blue), with the differences |α_i − β_i| shaded; 'TV = sum "
              "of the differences'.",
    "tv_ex2_num": "Bar charts on the places 0, 1, 3: orange α (0.5, 0.3, 0.2), blue β (0.2, 0.4, 0.4); "
                  "'TV = 0.6'; arrows 0 → 1 (0.1) and 0 → 3 (0.2): 'W1 = 0.1 + 0.6 = 0.7'; the test f(x) = −x "
                  "(purple line): '−0.9 − (−1.6) = 0.7'; bounds 0.3 ≤ 0.7 ≤ 0.9.",
    "sm_example": "The unit square with uniform mass in a light orange tint; five blue depots.",
    "sm_running": "The running example on a line: the wall at 1/2; '1/2 vs wanted 1/3' in yellow.",
    "gr_why": "One cell grows when its price rises by h: the thin strip of width about h along its walls shaded "
              "yellow: 'switches cell: change ≤ h, area ≈ h'.",
    "gr_concave": "The E curve of the running example (re_E_curve), shaped like an upside-down bowl, with "
                  "'minimum of straight lines' and its top marked; 'top: shift all prices, same E'.",
    "qu_trap": "The 2 × 1 rectangle twice: left/right split (0.167, green tick) and top/bottom split (0.354, "
               "grey, 'worse'); both labelled 'fixed point'.",
    "gm_flat": "Curves against t: JS (thin white, flat at log 2 after t = 1) and W1 = t (yellow).",
    "wg_toy": "Blue data arc (30 points), orange generated points (30) far away; the critic's values at the 60 "
              "points; then the critic as a purple-shaded height map, built as the smallest function with slope "
              "≤ 1: at each place, the largest of (value − distance) over the 60 points.",
    "wg_toy_critic": "The critic's height map (purple); for a few generated points, the green segment to the "
                     "partner, and an arrow 'uphill = toward the partner'; 'contact: values differ by the "
                     "distance'.",
    "wg_toy_steps": "Generated points step 0.45 toward their partners, frame by frame; a W1 counter 2.53 → 2.08 "
                    "→ 1.63 → 1.18 → 0.76 → 0.40 → 0.16 (gan_W1); '−0.45 per step while far from the partner'.",
})


# ---------------------------------------------------------------- round-4 review updates
PICTURES.update({
    "tp_total": "Frame the cell W1→S1 in the cost table and in the plan table, label 'one route: 4 × its amount'; "
                "then the formula ⟨C, P⟩ = Σ C_ij P_ij.",
    "wd_line": "Number line 3 to 5.2: 'admissible bills' (yellow) on the left, 'costs of plans' (green) on the right; "
               "a dashed grey mark '4.4 ?'; the yellow tick 3.6 [sh_cheap_bill] and the green tick 4.6 [sh_col_cost].",
    "wd_certificate": "The '4.4 ?' mark becomes the yellow tick 'bill 4.4' and the green 'plan 4.4', meeting; "
                      "yellow zone left of 4.4, green zone right of it; tag 'certificate of optimality'.",
    "sd_regroup": "The regrouped formula; below it, 'the bill: does not depend on P' (yellow) + a 3×3 grey table "
                  "with P_ij · s_ij in each cell ('one term per route'); brace 'slack'.",
    "cs_walk_check": "Slack values on the four unused cells in grey, each with a yellow ✓.",
    "cs_violation": "Slack table (grey) with W2→S1 filled red, the dashed red route; 'route W2 → S1: 4 + 4 = 8 > 6'; "
                    "'not admissible: no certificate'; 'their bill 4.6 > 4.4, the cheapest cost' (yellow).",
    "cs_cycle": "As before; the −ε marks in the table are green, like the dashed green routes on the diagram.",
    "ra_rate": "Small shipping diagram on the left with a yellow arrow t from W2 to W1; a(t) = (0.5 + t, 0.3 − t, 0.2).",
    "ra_kinks": "The yellow dot slides left along the optimal-cost curve; P11 reaches 0.00 at t = −0.3 (dashed mark "
                "'W1 → S1 empty'). On the diagram, the reroute as in cs_cycle: W1→S3 dashed green (−2), W3→S3 yellow "
                "(+3), W3→S2 dashed green (−4), W2→S2 yellow (+7), listed below with 'per unit: −2 + 3 − 4 + 7 = 4'. "
                "The dot continues to t = −0.5 along the solver's points; label 'slope −4'.",
    "ra_kinks_right": "Back to t = 0, then right: P21 reaches 0.00 at t = 0.1 ('W2 → S1 empty'). Reroute W1→S2 "
                      "yellow (+8), W2→S2 dashed green (−7), 'per unit: 8 − 7 = 1'. The dot continues to t = 0.3; "
                      "label 'slope +1'.",
    "ge_plan_cost": "Below the formula, a small plot of the cost of each arrow: x² up to 1/3, then (1 − x)²; the two "
                    "areas shaded green and labelled 1/81 and 8/81.",
    "ge_weak": "The chain ∫f dα + ∫g dβ = ∫(f(x) + g(y)) dπ ≤ ∫c dπ, line by line; note 'each small interval carries "
               "the same mass under π as under α (or β)'.",
    "sl_def": "The square of pairs; the two lines y = 0 and y = 1 drawn as bands shaded in grey by the slack, dark "
              "where it is zero (scale bar 's = 0 … large'); text 'a shade over the square of pairs'.",
    "sl_rule": "'for optimal f, g: every optimal π puts mass only where s = 0'; tag 'contact set = {s = 0}' (no "
               "reveal of the plan yet).",
    "sl_bells": "The two bells with 'mean 0, sd 1' and 'mean 1, sd 2'; a double arrow 'spread: ±1' under the first "
                "bell; f and g formulas.",
    "sl_bells_slack": "Grey heat map of the slack (dark = 0, the same grey scale as sl_def), bells along the axes; "
                      "the green valley y = 1 + 2x.",
    "sl_bells_map": "Six orange parcels on the x axis go straight up to the green valley, then across to the y axis, "
                    "turning blue; their spacing 0.6 becomes 1.2. Text: 'x goes up to the valley, then across to "
                    "y = 1 + 2x', 'spacing 0.6 becomes 1.2: stretched by 2'.",
    "sl_bells_bill": "Five lines: 'average of a square = mean² + sd²'; ∫f dα = −(0 + 1) − 2·0 = −1; "
                     "∫g dβ = (1 + 4) − ½·4 = 3; bill = −1 + 3 = 2; cost: average of (1 + x)² = 1 + 1 = 2.",
    "lip_theory": "Four other c-transforms (faint blue envelopes) appear next to the first one; text 'candidates: "
                  "c-transforms, all with the cost's Lipschitz constant, bounded after a shift ⇒ a compact family: "
                  "a best one exists'; one envelope turns yellow, 'the best one'.",
    "kr_running": "From here on, the orange block and the blue bars on ONE axis, the transport arrows as arcs along it.",
    "kr_witness": "The purple tent above the same axis; the piece under two or three arrows coloured green, each with "
                  "a slope-1 triangle 'drop = distance'; the certificate numbers.",
    "tv_dual": "Two small purple tests: one jumping freely inside the band [−1, 1], one inside slope-1 cones.",
    "tv_dirac": "The jumping test (+1 at 1/n, −1 at 0) scores 2 for every n; the slope-1 test differs by only 1/n.",
    "tv_ex2_num": "Bars at 0, 1, 3 (orange 0.5, 0.3, 0.2; blue 0.2, 0.4, 0.4); TV 0.6; W1 by a plan: arrows 0.1 "
                  "from 0 to 1 and 0.2 from 0 to 3, cost 0.1 + 0.6 = 0.7.",
    "tv_ex2_cert": "TV cleared; the purple test −x over the places; averages −0.9 and −1.6, difference 0.7; "
                   "bounds 0.3 ≤ 0.7 ≤ 0.9.",
    "sm_cells": "A probe point with dashed segments to the five depots, each labelled 'cost − v_j', the smallest "
                "yellow; the probe crosses a wall and its choice switches.",
    "le_fy": "The supporting line of slope y through the point of the graph above x, below the graph.",
    "gr_2d_start": "Bars: blue outline = wanted share, orange fill = attracted mass.",
    "qu_rate": "16 cells in a row (d = 1, width 1/16) next to a 4 × 4 grid (d = 2, width 1/4).",
    "qu_trap": "As before; the tick is yellow.",
    "gm_model": "As before; the noise z is grey.",
    "wg_toy": "As before; the formula reads 'smallest 1-Lipschitz function = max_k (f_k − |x − z_k|)'.",
})

PICTURES.update({
    "wg_recap": "Recap box of chapter 8: generator, maximum likelihood needs a density, Jensen–Shannon flat at log 2, "
                "W1 shrinks with the distance, WGAN critic = 1-Lipschitz Kantorovich potential.",
    "qu_trap": "Two copies of the 2 × 1 rectangle: left/right split (0.167) and top/bottom split (0.354), each point at "
               "its cell's centre, both labelled 'fixed point'; the better split gets a yellow tick.",
    "gm_model": "Grey noise dots from a bell go into a box 'generator T_θ' with knobs θ; orange output points come out "
                "(α_θ); turning a knob moves the orange cloud.",
    "wg_toy": "The blue arc of 30 data points, 30 orange generated points far away; purple critic values at the 60 "
              "points, the height map filling in between: 'smallest function with slope ≤ 1 through these values'.",
    "cs_cycle": "The 4.6 plan table; the six moves appear one at a time as spoken: +ε yellow, −ε green, on the table "
                "and on the diagram (yellow routes, dashed green routes); then yellow ticks: row and column sums "
                "unchanged.",
    "bp_ae": "The slope of a convex function as an increasing staircase in a bounded band; jumps bigger than a size "
             "marked; kinks covered by intervals ε, ε/2, ε/4, … with the total ε + ε/2 + … ≤ 2ε; the 2-D crease "
             "only for the last sentence.",
    "tv_dirac": "An orange mass at 1/n slides towards a blue mass at 0: counters 'W1 = 1/n → 0' and 'TV = 2'; the "
                "bars never overlap.",
    "lip_theory": "A sequence of better and better c-transforms (blue, fainter to stronger) settles onto a yellow "
                  "limit envelope; 'same slope bound, bounded after a shift ⇒ they settle on a limit: the best bill "
                  "is reached'.",
})

def main():
    out = ["# Lecture 4 film: storyboard", "",
           "Generated by `tools/make_storyboard.py` from `narration.py` (narration) and the picture notes in the "
           "script. Numbers in [brackets] are keys of `data/l4.json`; `.npz` files are in `data/`.", ""]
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
