"""
Writes storyboard.md: for every beat, the narration (from narration.py), the picture, and the source of every
number shown or spoken ([key] = data/l6.json, file.npz = data/). Edit PICTURES here, then run
    python tools/make_storyboard.py
Conventions for all 1-D pictures: space runs across, time runs UP (t = 0 at the bottom, t = 1 at the top).
Colours: orange = start / noise, blue = target / data, green = a motion (flow), purple = optimal,
grey = training pairs, pink = score / denoiser, red = wasteful, yellow = highlight.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from narration import SCENES  # noqa: E402

LAYOUT = {
    "S00_Intro": "Title card, then a small 1-D space-time picture (time up) and the 2-D toy flow; plan cards.",
    "S01_Distributions": "One horizontal axis, a sand pile becoming a density; then samples; then the two bells of "
                         "the running example; last beat in the plane.",
    "S02_Maps": "Two horizontal axes: start (orange bell, bottom) and target (blue bell, top); arrows x -> T(x) "
                "between them. Formulas on the right third.",
    "S03_McCann": "Space-time diagram: x across, t up; orange bell at t = 0, blue bell at t = 1. Purple straight "
                  "lines. Small mixture panel at the right.",
    "S04_Velocity": "First a 2-D field with particles (river), then the running example in the space-time "
                    "diagram with green arrows at one time.",
    "S05_Continuity": "Density curve at one time with an interval [a, b]; flux arrows; formulas below. Then a "
                      "2-D square; then the probe curve.",
    "S06_ManyVelocities": "1-D panel (left) and 2-D Gaussian blob (right); later a hill with contour lines.",
    "S07_OneParticle": "A 1-D trip from x to y at the top; below, the graph speed squared against time "
                       "(area = action).",
    "S08_Theorem": "Space-time diagram with many particles; theorem box.",
    "S09_Proof": "Space-time diagram with wiggly green trajectories, then purple straight lines; the chain of "
                 "inequalities on the right.",
    "S10_Paths": "Left: the (mu, sigma) plane. Right: the bell moving along the chosen path. Action numbers in "
                 "a table that grows.",
    "S11_Convex": "Graphs of functions; the (m, rho) plane with level curves; formulas.",
    "S12_Solver": "A space-time grid; then the solver result (heat image of rho over x and t) and the "
                  "convergence curve.",
    "S13_Dual": "Formulas on a price landscape p_t(x) (curves at a few times). Time derivatives are written with a dot; the prime is kept for phi' only.",
    "S14_Recap1": "Four bullet lines, each with a small picture from part 1.",
    "S15_Intro2": "Title card of part 2; two recap pictures; plan bullets.",
    "S16_Generative": "Pixel images; the 2-D toy (orange noise cloud, blue clusters); three cards; a small 1-D "
                      "picture for 4 + 2z against 4 - 2z.",
    "S17_CondExp": "A small table of four pairs and their scatter plot; then a cloud of pairs with a slice.",
    "S18_FMIdea": "Space-time diagram of the running example with grey segments of independent pairs; green "
                  "arrows; formulas at the right.",
    "S19_FMWhy": "Formulas (probe proof) above a small space-time diagram; then green trajectories.",
    "S20_TwoAtoms": "Space-time diagram: orange bell at the bottom, two blue dots at -1 and +1 on the top line.",
    "S21_Training": "Formulas and a loss curve; then the two-atom space-time diagram with Euler polylines; then "
                    "the 2-D toy flow.",
    "S22_CostChain": "Space-time diagram: green flow trajectories against purple McCann lines; a bar chart of "
                     "costs; the chain of inequalities.",
    "S23_Score": "2-D toy snapshots at four times; 1-D densities with pink score arrows.",
    "S24_Tweedie": "1-D noisy density of two clean values with the pink denoiser curve; formulas.",
    "S25_ScoreVelocity": "Formulas; a triangle denoiser - score - velocity.",
    "S26_Sampling": "Space-time diagrams side by side (ODE / SDE; then linear / cosine schedules) for the "
                    "two-atom data 30% at -2, 70% at +1.",
    "S27_WhyCare": "Three icons; a grid deformed by a symmetric matrix against a non-symmetric one.",
    "S28_Line": "Two small space-time diagrams (running example, two atoms) with green trajectories.",
    "S29_Gaussians": "The plane with the orange start ellipse and the blue target ellipse; twelve points with "
                     "green flow paths and purple optimal segments.",
    "S30_Symmetry": "A commutative square of maps; a sheared grid with ellipses; matrices and costs.",
    "S31_Couplings": "Space-time diagram with purple segments; then the 2-D minibatch of 14 + 14 points; reflow "
                     "loop.",
    "S32_Atoms": "The noise plane cut into three cells (three shades of blue), green flow borders, dashed purple "
                 "Laguerre borders, red mismatch.",
    "S33_Schrodinger": "Space-time diagram with wiggly Brownian paths and pinned bridges.",
    "S34_Multimarginal": "Three horizontal axes with bells (three distributions) and teams joined by lines; the "
                         "barycenter bell in yellow.",
    "S35_Summary": "Six bullet lines with small pictures.",
}

PICTURES = {
    # S00
    "intro_hello": "Title: 'Dynamic optimal transport and flow matching', above it 'Optimal Transport for "
                   "Machine Learning, Lecture 6'.",
    "intro_source": "Two cards: the course book (chapters 14, 16, and 12), the exercise sheet.",
    "intro_static": "Orange bell (bottom axis) and blue bell (top axis); arrows jump from start to end at once "
                    "(no in-between). Caption 'static: where'.",
    "intro_motion": "The same arrows become a moving bell climbing the space-time diagram. Caption 'dynamic: how'.",
    "intro_q1": "Tag 'Question 1': 'the cheapest motion?' and the name Benamou-Brenier.",
    "intro_q2": "2-D toy: the orange noise cloud flows onto three blue clusters (toy2d.npz flow). Tag "
                "'Question 2'.",
    "intro_parts": "Two cards: 'Part 1: moving mass, the cheapest motion' / 'Part 2: flow matching, diffusion, "
                   "optimality'.",
    "intro_plan1": "Four bullets: recap / moving mass / the cheapest motion / computing it.",
    # S01
    "dist_title": "Section header '1 What optimal transport says'.",
    "dist_mass": "A pile of orange bars (sand) on an axis; heights vary.",
    "dist_density": "A smooth curve over the bars; label 'density rho'; 'total area = 1'; area between two "
                    "places shaded with its value.",
    "dist_particles": "The pile fills with small dots (particles).",
    "dist_samples": "Random points drop onto the axis; a histogram of 2000 samples grows and matches the curve.",
    "dist_rv": "One drawn point labelled X; the running average of many draws converges; label 'E[X]'.",
    "dist_gauss": "A bell with its centre mu marked and a bracket of width sigma; 'N(mu, sigma^2)'.",
    "dist_running": "Two bells on one axis: orange alpha_0 = N(0, 1), blue alpha_1 = N(4, 2^2).",
    "dist_plane": "An orange cloud of points in the plane, then its density as a soft image.",
    # S02
    "map_def": "Orange bell on the bottom axis, blue bell on the top axis; a point x below, an arrow up to "
               "T(x).",
    "map_example": "'T(x) = 4 + 2x'; neutral grey arrows from 9 quantiles (they turn purple only at map_ot); the bell is stretched and shifted into the blue one.",
    "map_push": "Formula 'X ~ alpha_0  =>  T(X) ~ alpha_1'.",
    "map_cost": "'cost = E|T(X) - X|^2'; 'E(4 + X)^2 = 16 + 8 EX + EX^2'; '= 16 + 0 + 1 = 17' [re_W2sq].",
    "map_other": "Red arrows of 'T(x) = 4 - 2x' crossing each other; 'E(4 - 3X)^2 = 16 + 9 = 25' [re_cost_minus].",
    "map_ot": "'W_2^2 = least cost = 17' [re_W2sq]; the purple arrows of 4 + 2x tagged 'optimal'.",
    "map_line": "Zoom: two crossing red arrows 0 -> 3 and 1 -> 2, '9 + 1 = 10'; their ends swap to 0 -> 2 and 1 -> 3 (purple), '4 + 4 = 8'.",
    "map_gauss": "'W_2^2 = (mu_0 - mu_1)^2 + (sigma_0 - sigma_1)^2 = 4^2 + 1^2 = 17'.",
    "map_coupling": "A start mass that must split in two (one bump below, two bumps above): no single arrow "
                    "works. Then grey lines between the axes: pairs (X_0, X_1).",
    "map_coupling2": "Left: independent pairs (grey lines crossing everywhere). Right: the map's pairs "
                     "(purple). Formula 'cost = E|X_1 - X_0|^2'.",
    "map_w2": "'W_2^2 = min over couplings of E|X_1 - X_0|^2'; 'every coupling costs ≥ W_2^2'; 'best coupling: the optimal map (Brenier)'.",
    # S03
    "mc_question": "Space-time diagram appears: orange bell at t = 0, blue at t = 1; a big '?' between.",
    "mc_def": "Purple straight lines from x to T(x); formula '(1 - t) x + t T(x)'.",
    "mc_time": "A dot runs up one line; marks at t = 0, 1/2, 1.",
    "mc_gauss": "'x + t(4 + x) = 4t + (1 + t)x'; the bell climbs and widens (purple outline at time t); 'N(4t, (1 + t)^2)'.",
    "mc_mixture": "Side panel: red mixture, one bell fading while the other grows, at the same times.",
    "mc_geodesic": "Tag 'Lecture 3: McCann = shortest path for W_2; the mixture is not'.",
    "mc_recap": "Four short lines: distribution / map / W_2^2 / McCann.",
    # S04
    "vel_title": "Section header '2 Moving mass'.",
    "vel_field": "A 2-D field of green arrows (smooth, slowly turning).",
    "vel_follow": "Dots follow the arrows, leaving trails; formula 'x-dot(t) = d/dt x(t) = v_t(x(t))' (the dot notation appears here).",
    "vel_ode": "One leaf-shaped dot from a chosen start; its whole trail drawn.",
    "vel_example": "Space-time diagram of the running example; one purple line from x_0; '4t + (1 + t) x_0'; "
                   "speed '4 + x_0'.",
    "vel_field_ex": "Formula steps: 'x_0 = (x - 4t)/(1 + t)', 'v_t(x) = 4 + (x - 4t)/(1 + t)'; green arrows "
                    "along the line t = 1/2.",
    "vel_check": "The point (x = 3.5, t = 1/2) circled in yellow; 'x_0 = 1, speed 5'; '4 + 1.5/1.5 = 5'.",
    "vel_flowmap": "'T_t(x_0) = position at time t'; the whole bell at time t as the image of alpha_0.",
    "vel_nocross": "Two trajectories approaching; at the meeting point a red cross; text 'same place, same "
                   "time => same particle'.",
    "vel_order": "Five neutral dots numbered 1 to 5 on a line keep their left-to-right order as they move.",
    # S05
    "cont_eulerian": "Space-time diagram with a vertical yellow line at a fixed x; beside it the graph of "
                     "rho_t(x) against t going up and down.",
    "cont_partial": "'partial_t rho' with the curly d highlighted; 'x fixed'.",
    "cont_flux": "A slab of height 0.2 and length 3 sliding across a point in one unit of time: area 0.6.",
    "cont_balance": "Density curve; interval [a, b] shaded; arrows 'flux in' at a and 'flux out' at b.",
    "cont_numbers": "McCann at t = 1/2, a = 1, b = 3: 'in 0.213 x 3.33 = 0.71' [mb_flux_in], 'out 0.213 x 4.67 = 0.99' [mb_flux_out], 'rate -0.28'; then the direct check 'd/dt mass in [1, 3] = -0.28' [mb_dmass].",
    "cont_equation": "'partial_t rho + partial_x (rho v) = 0' in a yellow box.",
    "cont_read": "Tag 'density goes up = more in than out'.",
    "cont_2d": "A small square with four flux arrows; 'div(rho v)'; 'partial_t rho + div(rho v) = 0'.",
    "cont_same": "Two panels: particles with arrows / density with the equation; a double arrow between; "
                 "'Prop. 14.2'.",
    "cont_probe": "A smooth probe curve phi; a particle moving under it; 'd/dt phi(X_t) = phi'(X_t) x "
                  "velocity'.",
    "cont_probe2": "'d/dt E[phi(X_t)] = E[phi'(X_t) v_t(X_t)]' for every phi; a cloud of points instead of a "
                   "density.",
    # S06
    "many_q": "A stack of density snapshots, no particles.",
    "many_line": "1-D: mass to the left of x shaded; arrow at x; 'flux at x fixed by the densities'.",
    "many_rot": "2-D orange blob (density image) with red dots circling; the image never changes.",
    "many_rot_why": "Circles of constant density; red arrows along them.",
    "many_add": "'velocity + swirl' : green arrows plus red circular arrows; the density image unchanged.",
    "many_cost": "Two bars: 'standing still: 0', 'rotation: 2' [rot_energy] (red).",
    "many_grad_def": "A hill drawn with contour lines; green arrows perpendicular to the contours, longer "
                     "where steeper; '∇f'.",
    "many_grad_probe": "'phi' -> '∇phi', product -> dot product, in the probe formula; then 'dot product: a · b = a1 b1 + a2 b2'.",
    "many_gradient": "Box 'least energy  =>  v is a gradient (no swirl)'; 'course book'.",
    "many_why": "'v = gradient + swirl'; a right triangle: the gradient field and the swirl as perpendicular sides, v the hypotenuse; 'energy(v) = energy(gradient) + energy(swirl)'.",
    "many_trap": "Tag 'a curve of densities does not fix v (except on a line)'.",
    "many_recap": "Recap bullets: 'a velocity field moves the particles' / 'density: continuity equation, mass conserved' / 'many fields move the same densities' / 'the gradient field has the least energy'.",
    # S07
    "one_title": "Section header '3 The cheapest motion'; orange bell and blue bell.",
    "one_start": "One dot on a line from x to y; clock from 0 to 1.",
    "one_energy": "'energy = velocity^2' (no factor 1/2, as in the course book).",
    "one_action": "Graph speed^2 against t; the area under it shaded: 'action'.",
    "one_trips": "Two graphs: constant 1 (area 1) [trip_const]; 4 then 0 (area 2) [trip_halfstop].",
    "one_jensen": "'(average)^2 <= average of squares'; values 2 and 0: 1 <= 2.",
    "one_apply": "'∫ velocity^2 dt >= (∫ velocity dt)^2 = |y - x|^2'.",
    "one_equal": "The straight constant-speed trip highlighted in purple; '= |y - x|^2'.",
    # S08
    "bb_action": "Space-time diagram, many particles with green trips; 'action = average over particles'.",
    "bb_formula": "'∫_0^1 E_{X ~ alpha_t} |v_t(X)|^2 dt'; 'average over alpha_t, then add up over time'.",
    "bb_theorem": "Yellow box: 'min action over motions from alpha_0 to alpha_1 = W_2^2' "
                  "(Benamou-Brenier, 2000).",
    "bb_minimiser": "Purple straight lines x -> T(x) at constant speed.",
    "bb_meaning": "'where (static) = how (dynamic)'.",
    # S09
    "pf_two": "Two tags: 'no motion does better' and 'McCann reaches it'.",
    "pf_ge1": "Wiggly green trajectories; their start X_0 and end X_1 marked.",
    "pf_ge2": "'action >= E|X_1 - X_0|^2' appears.",
    "pf_ge3": "'... >= W_2^2' appended (the pairs form a coupling).",
    "pf_le": "Purple straight lines; 'action = E|T(X) - X|^2 = W_2^2'.",
    "pf_detail": "Purple lines do not meet before t = 1.",
    "pf_read": "Box 'optimal motion = optimal pairing + straight lines at constant speed'.",
    # S10
    "gp_family": "Right panel: a green bell N(mu_t, sigma_t^2) moving.",
    "gp_particle": "A dot at mu + sigma z inside the bell; 'velocity = mu-dot + sigma-dot z' with dots over the letters; small note 'dot = rate of change in time'.",
    "gp_energy": "'energy = mu-dot^2 + sigma-dot^2' (dots over the letters).",
    "gp_plane": "Left panel: axes mu (across) and sigma (up); orange point (0, 1), blue point (4, 2).",
    "gp_straight": "Purple segment; table row 'straight: 17' [path_straight_action].",
    "gp_bent": "Green bent curve; row 'bent: 18.33' [path_bent_action] (paths.npz).",
    "gp_corner": "Corner path run at constant speed (paths.npz corner): length 5; row 'corner: 25' [path_corner_action].",
    "gp_clock": "Dot on the segment with uneven spacing (positions at equal times); row 'slow then fast: "
                "22.67' [path_clock_action]; '= 4/3 x 17'.",
    "gp_clock_why": "Tag 'uneven speed costs more'.",
    "gp_mixture": "Row 'mixture: 46.07' [path_mixture_action] in red; bar chart of the five actions; then 'its length 5.76 > W_2 = 4.12' [path_mixture_length, path_straight_length].",
    "gp_mix_why": "Energy of the mixture against time, huge near t = 0 [mix_energy_0.05].",
    "gp_recap": "Box, line by line with the voice: 'W_2^2 = least action'; 'reached by straight lines at constant speed'; 'length = ∫ sqrt(energy) dt'; 'replayed at a constant pace: action = length^2 >= W_2^2'; 'so McCann's interpolation is the shortest path'.",
    # S11
    "cvx_title": "Section header '4 Making it computable'.",
    "cvx_bowl": "A convex curve with a chord above it.",
    "cvx_fail": "Three points: rho v^2 at (2, 0) = 0, (0, 2) = 0, (1, 1) = 1 [ncvx_*]; the value 1 sits above "
                "the chord.",
    "cvx_fail2": "'partial_t rho + partial_x(rho v)' with the product rho v highlighted red.",
    "cvx_momentum": "'m = rho v' (momentum = flux).",
    "cvx_linear": "'partial_t rho + div m = 0' tagged 'linear' (div, as spoken).",
    "cvx_energy": "Several planes 2km - k^2 rho (lines in a slice) and their upper envelope m^2/rho: a bowl. 'm^2/rho = max over k of (2km - k^2 rho)'. Then the identity 'm^2/rho - (2km - k^2 rho) = (m - k rho)^2 / rho >= 0'.",
    "cvx_check": "Points (rho 1, m 2) -> 4, (3, 0) -> 0, midpoint (2, 1) -> 0.5 [J_12, J_30, J_21]; "
                 "'0.5 < 2'.",
    "cvx_inf": "The axis rho = 0: '∞ if m ≠ 0'.",
    "cvx_problem": "Box 'minimise ∫∫ m^2/rho subject to partial_t rho + div m = 0'.",
    # S12
    "sol_grid": "A grid: x across (cells), t up (steps).",
    "sol_staggered": "White dots at cell centres (rho), green ticks on the walls (m); one cell: 'in - out'.",
    "sol_split": "Card 1 'at each grid point: lower m^2/rho (a cubic equation)'; the points light up one by one.",
    "sol_proj": "Card 2 'global: nearest grid that conserves mass (one linear system in t and x)'; the whole grid lights up at once.",
    "sol_demo": "Two orange bumps at the bottom, one blue bump at the top (bb.npz); '64 cells, 32 steps' "
                "[bb_N, bb_T].",
    "sol_conv": "Action against iterations: 9.39 at 50 [bb_action_50], 9.279 at 1000 [bb_action_1000]; dashed "
                "line 9.278 [bb_ref_W2sq].",
    "sol_dens": "Heat image of the computed rho (green) with McCann's densities (purple outlines) at a few "
                "times (bb.npz rho, mccann).",
    "sol_limit": "'2-D, 3-D: fine'; 'images: 100 000s of coordinates: no grid'.",
    # S13
    "dual_q": "'Lecture 4: prices'.",
    "dual_price": "Price curves p_t(x) at t = 0, 1/2, 1; 'gain = E_alpha1[p_1] - E_alpha0[p_0]'.",
    "dual_rule": "A particle carrying its price tag along a trajectory; 'price rises at most as fast as the energy'.",
    "dual_thm": "'max gain = W_2^2 (course book)'; 'optimal v = 1/2 grad p'.",
    "dual_why1": "'d/dt p_t(x_t) = partial_t p + grad p · v'.",
    "dual_why2": "'grad p · v <= 1/4|grad p|^2 + |v|^2' since '|v - 1/2 grad p|^2 >= 0'.",
    "dual_hj": "Box 'partial_t p + 1/4 |grad p|^2 <= 0' (Hamilton-Jacobi); 'equality: v = 1/2 grad p'.",
    "dual_example": "'p_t(x) = (x + 4)^2/(1 + t) - 16'; '(1/2) partial_x p = (x + 4)/(1 + t) = McCann velocity'; '18 - 1 = 17' [dual_E1, dual_E0, dual_value].",
    "dual_kanto": "'Lecture 4: f(x) + g(y) <= |x - y|^2'; 'f = -p_0, g = p_1'.",
    # S14
    "rec1_a": "Bullet (at most 6 words) 'particles and density: continuity' with a mini picture.",
    "rec1_b": "Bullet 'swirls cost energy: use gradients' (red swirl icon).",
    "rec1_c": "Bullet 'least action = W2², McCann' with purple straight lines.",
    "rec1_d": "Bullet 'convex in (ρ, m); dual prices' with a grid icon.",
    "rec1_next": "Teaser: the 2-D toy flow.",
    # S15
    "intro2_hello": "Title 'Part 2: flow matching and diffusion models'.",
    "intro2_recap": "Recap picture: particles and the continuity equation.",
    "intro2_recap2": "Recap picture: McCann's purple lines; 'least action = W_2^2'.",
    "intro2_plan": "Bullets: generative models / flow matching / diffusion / optimal? / two extensions.",
    # S16
    "gen_goal": "Three small pixel images; one turned into a long column of numbers; a point in a huge space.",
    "gen_toy": "Blue clusters in the plane (toy2d.npz data).",
    "gen_want": "New blue points appear near the clusters.",
    "gen_recipe": "Orange noise cloud -> arrow 'T' -> blue cloud; one point followed.",
    "gen_transport": "Labels 'noise = alpha_0', 'data = alpha_1'; 'only samples'.",
    "gen_three": "Three cards: '1 the map T (GANs)', '2 a velocity field (flow matching)', '3 a score "
                 "(diffusion)'.",
    "gen_notopt": "Small 1-D pictures: 4 + 2z (purple, cost 17) and 4 - 2z (red, cost 25) [re_W2sq, "
                  "re_cost_minus].",
    "gen_whynot": "Tag 'learn a velocity instead'.",
    # S17
    "ce_intro": "Title 'conditional expectation'.",
    "ce_def": "'E[Y | X = x] = average of Y when X = x'.",
    "ce_example": "Table of four pairs (0,1), (0,3), (1,2), (1,6); scatter plot; yellow averages 2 and 4 "
                  "[ce_E0, ce_E1].",
    "ce_slice": "A cloud of pairs; a thin vertical slice; its average; the regression curve traced.",
    "ce_p1": "Errors drawn as vertical bars; best guess 2 and 4: error 2.5 [ce_mse_best]; guess 3 at X = 0: error 3 [ce_mse_other] = 2.5 + 0.5 [ce_gap].",
    "ce_p1b": "Error of any guess = error of best guess + squared distance to best guess; 'least squares'.",
    "ce_p2": "'E[Y^2] = 12.5' [ce_EY2] vs 'E[E[Y|X]^2] = 10' [ce_EEY2]; '12.5 = 10 + 2.5'.",
    "ce_p3": "'E[h(X) Y] = E[h(X) E[Y|X]]'.",
    "ce_p3num": "'5 = 5' [ce_tower_lhs, ce_tower_rhs] with h(0) = 1, h(1) = 2.",
    "ce_recap": "Chapter 5 recap box: 'generative model: noise -> data' / 'many motions do it' / 'tool: E[Y | X], the best guess of Y from X'.",
    # S18
    "fm_title": "Section header '6 Flow matching'.",
    "fm_pairs": "Space-time diagram; orange samples at t = 0, blue samples at t = 1, joined by grey segments "
                "at random.",
    "fm_interp": "One segment highlighted; a dot moving along it; 'X_t = (1 - t) X_0 + t X_1', velocity "
                 "'X_1 - X_0'.",
    "fm_alphat": "Many dots move; a green histogram at height t: alpha_t.",
    "fm_cross": "Zoom on one place and time: several grey segments with different slopes; their velocity "
                "arrows.",
    "fm_avg": "The average arrow in green; 'v_t(x) = E[X_1 - X_0 | X_t = x]'.",
    "fm_form2": "'v_t(x) = (E[X_1 | X_t = x] - x) / (1 - t)'.",
    "fm_read": "A particle with a yellow target mark (its expected destination) and its arrow.",
    # S19
    "why_thm": "'Prop. 16.3' with two items.",
    "why_1": "Item 1: 'v_t = best least-squares fit of X_1 - X_0 from X_t'.",
    "why_2": "Item 2: 'v_t moves alpha_t'.",
    "why_proof1": "'d/dt phi(X_t) = phi'(X_t)(X_1 - X_0)'.",
    "why_proof2": "'E[phi'(X_t)(X_1 - X_0)] = E[phi'(X_t) v_t(X_t)]' (property 3).",
    "why_proof3": "Probe form of the continuity equation, ticked.",
    "why_conseq": "Green trajectories of v_t carry the orange bell onto the blue bell (re_fans.npz fm).",
    "why_nocross": "Green trajectories (never crossing) over the grey crossing segments.",
    # S20
    "ta_setup": "Orange bell at t = 0; blue dots at -1 and +1 at t = 1.",
    "ta_given": "Two grey cones: bells centred at +t and -t, width 1 - t.",
    "ta_bayes": "At time t, the two bells; at x their heights compared; formula of the probability.",
    "ta_tanh": "'E[X_1 | X_t = x] = tanh(t x / (1 - t)^2)' and 'v_t(x) = (tanh(t x / (1 - t)^2) - x) / (1 - t)'.",
    "ta_early": "Arrows at (t 0.5, x 0.2): 0.36 [ta_v_05_02] and (t 0.9, x 0.5): 5 [ta_v_09_05].",
    "ta_t0": "Arrows along t = 0 pointing to 0: 'v_0(x) = -x'.",
    "ta_traj": "Green trajectories (two_atoms.npz); 'flow map: -1 below 0, +1 above 0'.",
    # S21
    "tr_loss": "'L(theta) = E|v_theta(X_t, t) - (X_1 - X_0)|^2'.",
    "tr_algo": "Four steps listed; 't uniform in [0, 1]'.",
    "tr_pyth": "'L(theta) = E|v_theta - v_t|^2 + C'.",
    "tr_floor": "A loss curve flattening above 0 at C.",
    "tr_sample": "One Euler step: 'x <- x + h v_t(x)', 'h = step size'.",
    "tr_onestep": "All arrows from t = 0 land on the data mean (one blurry point).",
    "tr_euler": "Two-atom diagram: Euler polylines from 4 starts with 1, 2, 4, 10 steps [ta_euler_*].",
    "tr_2d": "2-D toy: the noise cloud flows onto the clusters (toy2d.npz cloud).",
    # S22
    "cc_q": "Question 'cheapest?' over the running example.",
    "cc_re": "'X_t ~ N(4t, (1 - t)^2 + 4t^2)'; green field lines (re_fans.npz fm).",
    "cc_map": "End points: 'flow map = 4 + 2x' (optimal).",
    "cc_paths": "Green curved trajectories against purple straight lines; width at t = 1/2: 1.12 "
                "[fm_sigma_half] vs 1.5 [mc_sigma_half].",
    "cc_numbers": "Four bars: W_2^2 17 [re_W2sq] purple, flow map 17 green, action 17.86 [fm_action] green, pairs 21 [fm_pairs_cost] grey; '21 = 16 + 1 + 4'.",
    "cc_floor": "'pairs action = flow action + floor C'; 'C = pi (exact)' [fm_floor]; 'action = 21 - pi = 17.86'.",
    "cc_chain": "'W_2^2 <= cost(flow map) <= action <= cost(pairs)'.",
    "cc_why1": "First link highlighted: 'a map from alpha_0 to alpha_1'.",
    "cc_why2": "Second link: 'one particle: action >= squared displacement'.",
    "cc_why3": "Third link: 'averaging shrinks the energy'.",
    "cc_meaning": "Tag 'never worse than its pairs, not always optimal'.",
    "cc_atoms": "Four bars for two points: W_2^2 0.40 [ta_W2sq] purple, flow map 0.40 green, action 0.98 [ta_action] green, pairs 2 [ta_pairs_cost] grey; floor 1.02 [ta_floor].",
    "cc_recap": "Chapter 6 recap box: 'average the straight trips' / 'right densities, no crossings, least squares' / 'never above its pairs; can exceed W_2^2'.",
    # S23
    "sc_title": "Section header '7 Diffusion models'.",
    "sc_noising": "Four snapshots of alpha_t of the 2-D toy at t = 1, 0.7, 0.4, 0 (toy2d.npz).",
    "sc_def": "'score = ∇ log rho = ∇rho / rho'; pink arrows on a 1-D density.",
    "sc_gauss": "Bell with pink arrows; '(mu - x)/sigma^2'.",
    "sc_twobumps": "Two bumps; pink arrows to the nearer bump; sign change in the valley.",
    # S24
    "tw_setup": "'Y = S + sigma × noise'; clean values -1 and +1; the noisy density (two bells added).",
    "tw_q": "'denoiser: E[S | Y = y]' (curve in blue: an estimate of the data; pink stays for the score).",
    "tw_formula": "Box 'E[S | Y = y] = y + sigma^2 ∇log rho_Y(y)' (Tweedie).",
    "tw_example": "y = 0.3 marked; 'score 2.13' [tw_score_03]; '0.3 + 0.25 × 2.13 = 0.83' [tw_denoised_03].",
    "tw_check": "'tanh(1.2) = 0.83' [tw_tanh_03].",
    "tw_why": "The two bells; at y, the slope of each bell: '(s - y)/sigma^2 × bell'.",
    "tw_why2": "Formula steps to 'sigma^2 × score = denoiser - y'.",
    # S25
    "sv_apply": "'clean = t X_1', 'sigma = 1 - t'.",
    "sv_formula": "Reminder 'v = (E[X_1 | X_t = x] - x)/(1 - t)', 'E[X_1 | X_t = x] = denoiser / t'; box 'v_t(x) = x/t + (1 - t)/t ∇log rho_t(x)'.",
    "sv_check": "'0.4 + (-0.04) = 0.36' [sv_score, sv_velocity].",
    "sv_same": "Triangle: denoiser - score - velocity.",
    "sv_gradient": "'v_t = ∇( |x|^2/(2t) + ((1 - t)/t) log rho_t )': a gradient -> least energy for its densities; 'round Gaussian noise, independent of the data'; '17.86 > 17'.",
    # S26
    "smp_ode": "Label 'data: 30% at -2, 70% at +1' first; left diagram: deterministic green trajectories (schedules.npz linear).",
    "smp_sde": "Right diagram: wiggly paths; arrows of spreading against the score.",
    "smp_fix": "'+ ½ g^2 × score' ('kicks: variance g^2 per unit of time'); histograms at t = 1/2 identical in both diagrams.",
    "smp_compare": "Six SDE paths from the same start -0.5 (sde.npz), landing on both points; label 'same distributions; kicks: random destination'.",
    "smp_sched": "Formulas 'straight: t, 1 - t' and 'cosine: sin, cos of an angle 0 -> 90°'; the two schedules' curves.",
    "smp_sched2": "Two diagrams: straight and cosine schedules' trajectories (schedules.npz) for 30% at -2, 70% at +1.",
    "smp_sched3": "Both diagrams: the lowest 30% of the noise bell shaded yellow, boundary -0.524 [sch_boundary] marked, trajectories starting below it in yellow; same landing points.",
    "smp_recap": "Chapter 7 recap box: 'score: uphill on the density' / 'Tweedie: denoising <-> score <-> velocity' / 'flow, or random kicks + score correction' / 'schedule: paths change, final map does not'.",
    # S27
    "opt_title": "Section header '8 When is the flow map optimal?'; two questions: 'cheapest motion? no' / 'optimal map?'.",
    "opt_care": "Three icons: 'least motion of the noise', 'optimal pairs: straight, one step', 'what the regression computes'.",
    "opt_test": "'optimal  <=>  T = ∇(convex function)' (Brenier, Lecture 1).",
    "opt_matrix": "A square grid deformed by a matrix A into parallelograms; 'x -> A x'.",
    "opt_sym": "A symmetric matrix: grid stretched along two perpendicular axes; a non-symmetric one: grid twisted.",
    "opt_linear": "'T(x) = A x optimal ⇔ A symmetric, stretch factors ≥ 0'; 'bowl ½ x·Ax, gradient A x only if A symmetric'.",
    "opt_warn": "'velocity a gradient at every t' -/-> 'final map a gradient' (red cross).",
    # S28
    "line_always": "Tag 'on a line: always, if trajectories never meet before t = 1 (exercise 3)'.",
    "line_why": "Ordered dots; 'keeps the order + right target = optimal'.",
    "line_any": "Two diagrams: running example (map 4 + 2x) and two points (map: jump from -1 to +1); 'independent pairs + Gaussian noise'.",
    "line_but": "'action 17.86 vs 17' [fm_action, re_W2sq]; '0.98 vs 0.40' [ta_action, ta_W2sq].",
    # S29
    "ga_cov": "An ellipse drawn around a Gaussian cloud; 'covariance = symmetric 2 x 2 matrix'.",
    "ga_round": "Circle start: 'standard start => flow map optimal for any Gaussian target'.",
    "ga_ex": "Orange ellipse twice as wide as tall, 'variances 4 across and 1 up' (diag(4, 1)); blue ellipse tilted by 45 degrees, 'variances 3 and 1', with its matrix [[2, 1], [1, 2]] visible.",
    "ga_field": "'Prop. 16.8: flow map computed exactly'.",
    "ga_test": "'optimal ⇔ same axes (covariances commute)'; the axes of both ellipses drawn.",
    "ga_anim": "The 12 starts on the orange ellipse (hidden_rotation.npz p0): green flow paths and purple optimal segments, both ending on the blue ellipse at different points.",
    "ga_rot": "The flow-map matrix with 0.49 and 0.12 highlighted [hr_Tfm].",
    "ga_cost": "Bars 0.901 [hr_cost_fm] vs 0.771 [hr_W2sq]; '+17%' [hr_excess_pct].",
    "ga_commute": "Axis-aligned ellipses diag(4, 1) -> diag(1, 4); a few green curved trajectories; map diag(1/2, 2) [cm_Tfm].",
    "ga_sched": "Tag 'no schedule helps (course book)'.",
    # S30
    "sym_q": "Title 'a deeper reason'.",
    "sym_ex1": "Square: (alpha_0, alpha_1) --affine change g--> (new alpha_0, new alpha_1); flow map M -> g∘M∘g^-1 ('undo, apply, redo').",
    "sym_ex2": "A circle of points rotated: distances kept; a shear: distances changed.",
    "sym_counter": "Round start, wide target, map diag(2, 1); then a shear applied to the grid and both clouds (each horizontal line slides).",
    "sym_res": "'A diag(2,1) A^-1 = [[2, -1], [0, 1]]' [sh_map]; costs 1.0 [sh_cost_map] vs 0.754 [sh_W2sq]; "
               "'+33%' [sh_excess_pct].",
    "sym_moral": "Two lines: 'flow matching: every affine change'; 'optimal transport: rigid motions, uniform scalings, shifts'.",
    # S31
    "cp_ot": "Space-time diagram with purple optimal pairs.",
    "cp_nocross": "No crossing: one segment per place; 'v = T(X_0) - X_0'.",
    "cp_mccann": "'flow map = T', 'floor C = 0', 'one step exact'; action 17 [re_W2sq].",
    "cp_catch": "Tag 'needs the optimal coupling'.",
    "cp_mini": "2-D: 14 orange and 14 blue points (toy2d.npz X0, X1); grey random pairs.",
    "cp_mini2": "Matched pairs drawn as dashed light purple (approximate); '8.7 -> 5.0' [toy_pairs_cost_indep, toy_pairs_cost_ot].",
    "cp_reflow": "Loop: train -> generate pairs -> train again.",
    "cp_reflow2": "'cost never increases'; tag 'straight ≠ optimal'.",
    "cp_fixed": "Tilted-ellipse example: straight green segments x -> flow map(x) (no crossing); reflow returns the same map; 0.901 vs 0.771.",
    # S32
    "at_setup": "Noise plane; three blue points with weights 1/3 (cells.npz centers).",
    "at_field": "'v = Bayes-weighted average of directions' (exercise 5).",
    "at_early": "Trajectories: first towards the mean, then splitting (cells.npz / toy flow).",
    "at_cells": "Three cells in three shades of blue (cells.npz lab_fm), green borders.",
    "at_ot": "Dashed purple Laguerre borders (cells.npz lab_ot).",
    "at_diff": "Mismatch regions in red; '5.7% of the mass' [cells_diff_pct]; '+0.7% cost' "
               "[cells_excess_pct].",
    "at_moral": "Tag 'Gaussian noise is not enough'.",
    "at_recap": "Chapter 8 recap box: 'optimal: on a line; Gaussians with commuting covariances' / 'not in general: tilted ellipse, three points' / 'better couplings: straighter, not optimal'.",
    # S33
    "sb_title": "Section header '9 Going further'.",
    "sb_brown": "Wiggly paths from one point, fanning out (bridges.npz free).",
    "sb_q": "'1931'; start and end histograms.",
    "sb_def": "'closest to Brownian motion (relative entropy)'.",
    "sb_split": "One start fanning out to many ends, line opacity = probability; 'endpoints: entropic OT (Sinkhorn, next lecture)'.",
    "sb_bridge": "Bridges pinned at both ends (bridges.npz); 'variance epsilon t (1 - t)'.",
    "sb_limit": "epsilon decreasing: bridges straighten into purple segments.",
    "sb_ml": "Two image sets joined directly.",
    # S34
    "mm_bary": "Three bells on one axis; their barycenter in yellow.",
    "mm_def": "Three axes; teams = one point per axis joined by a line.",
    "mm_bar": "Team cost = spread around its weighted mean; the means form the yellow bell.",
    "mm_two": "Two bells, weights 1 - t and t; cost 't(1 - t)|x - y|^2'; at t = 1/2: N(2, 1.5^2) [bar_mean, bar_sd].",
    "mm_link": "McCann's lines with the barycenter at height t.",
    # S35
    "sum_1": "Title 'Summary'.",
    "sum_2": "Bullet 'continuity; cheapest = no swirl' (at most 6 words).",
    "sum_3": "Bullet 'least action = W2², McCann'.",
    "sum_4": "Bullet 'flow matching: average segment velocities'.",
    "sum_5": "Bullet 'W2² ≤ map ≤ action ≤ pairs'.",
    "sum_6": "Bullet 'optimal: line, commuting, OT coupling'.",
    "sum_next": "'Next: entropic OT and Sinkhorn'.",
}


def main():
    out = ["# Lecture 6 film: storyboard", "",
           "Generated by `tools/make_storyboard.py` from `narration.py` (narration) and the picture notes in the "
           "script. Numbers in [brackets] are keys of `data/l6.json`; `.npz` files are in `data/`. All 1-D "
           "pictures: space across, time up.", ""]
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
