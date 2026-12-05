"""
The voice-over script of the Lecture 6 film (dynamic optimal transport and flow matching): one entry per beat,
grouped by scene, in film order. THIS FILE IS THE FILM. Part 1 is S00 to S14, part 2 is S15 to S35
(scenes_part1.txt and scenes_part2.txt).

A beat is one idea: one to three short spoken sentences plus the picture that goes with them. The scenes call
self.say(key); make_voice.py speaks every line; make_srt.py turns the same lines into subtitles.
Each line is written as it should read in the subtitles. tts_text() rewrites it for the speech engine:
TTS_FIX respellings first, then numbers into words.
Every number here is computed in data/compute.py (data/l6.json).
"""

import re

SCENES = [
    # ================================================================== PART 1: dynamic optimal transport
    ("S00_Intro", {
        "intro_hello": "This film explains Lecture 6 of the course Optimal Transport for Machine Learning: "
                       "dynamic optimal transport, and flow matching. Only school mathematics is assumed. "
                       "The few results of the earlier lectures that we need are recalled first, with pictures.",
        "intro_source": "The film follows the course book on optimal transport for machine learning, and the "
                        "exercise sheet on flow matching. The book chapters used are on screen.",
        "intro_static": "Think of a pile of sand that must be moved into another pile. So far, the course was "
                        "mostly about where each grain ends up, not about how it travels there.",
        "intro_motion": "This lecture makes the motion itself the main object, and asks two questions.",
        "intro_q1": "First: what is the cheapest way to move one pile onto the other, seen as motion through "
                    "time? The answer is a beautiful theorem, due to Benamou and Brenier.",
        "intro_q2": "Second: modern generative models, such as flow matching and diffusion models, create new "
                    "images by moving random points, called noise, onto a cloud of example images, each image "
                    "being one point. How do they choose the motion? And is it the cheapest one?",
        "intro_parts": "The film has two parts. Part 1 is about moving mass, and the cheapest motion. "
                       "Part 2 is about flow matching, diffusion models, and when they are optimal.",
        "intro_plan1": "Here is the plan of part 1. A short recap of optimal transport. Then moving mass: "
                       "velocities, and the continuity equation. Then the cheapest motion: the Benamou-Brenier "
                       "theorem. And finally, how to compute it, and its dual problem.",
    }),
    # ------------------------------------------------------------------ chapter 1: recap
    ("S01_Distributions", {
        "dist_title": "Chapter 1: what optimal transport says. A short recap of the earlier lectures, with "
                      "everything this lecture needs. There is no need to have seen them.",
        "dist_mass": "The basic object is a distribution. Picture a pile of sand along a line. "
                     "The height of the pile at each place says how much sand is there.",
        "dist_density": "Scale it so that the total amount of sand is 1. The curve is then called a density, "
                        "written rho. The amount of sand between two places is the area under the curve between "
                        "them.",
        "dist_particles": "Think of the sand as made of tiny particles of mass. In this film, a particle always "
                          "means such a bit of mass.",
        "dist_samples": "We can also draw random points from the distribution. Points fall more often where the "
                        "density is high. A large cloud of such samples looks like the density.",
        "dist_rv": "A randomly drawn point is called a random variable, written with a capital letter, X. "
                   "Its average over many draws is called its mean, or its expectation, written E of X.",
        "dist_gauss": "The most important example is the Gaussian: the bell curve. Its centre is the mean, mu. "
                      "Its width is the standard deviation, sigma. The square of the width is called the "
                      "variance: the average squared distance to the mean. We write the Gaussian N of mu, "
                      "sigma squared.",
        "dist_running": "Our running example has two Gaussians. The start, called alpha zero, is the standard "
                        "Gaussian: mean 0, width 1. The target, alpha one, has mean 4 and width 2. "
                        "We name distributions alpha, and their densities rho.",
        "dist_plane": "Distributions also live in the plane, or in many dimensions: a cloud of points, or a "
                      "density over the plane.",
    }),
    ("S02_Maps", {
        "map_def": "How do we move alpha zero onto alpha one? A transport map T says where each particle goes: "
                   "the particle at x moves to T of x.",
        "map_example": "For example, T of x equals 4 plus 2 x: stretch by 2, then shift by 4. Watch: the bell "
                       "centred at 0 with width 1 becomes the bell centred at 4 with width 2.",
        "map_push": "In words: if a random point X is drawn from alpha zero, then T of X is distributed as alpha "
                    "one. We say that T pushes alpha zero onto alpha one.",
        "map_cost": "Moving mass has a cost. The cost of a map is the average of the squared distance travelled, "
                    "from X to T of X. Here the particle at x travels 4 plus x. The square of 4 plus x is 16, "
                    "plus 8 x, plus x squared. For the standard bell, x averages to 0 and x squared to 1, so the "
                    "cost is 16, plus 0, plus 1: 17.",
        "map_other": "Other maps do the same job. T of x equals 4 minus 2 x flips the bell before stretching it; "
                     "since the bell is symmetric, the result is the same. Now the particle at x travels 4 minus "
                     "3 x. Its square is 16, minus 24 x, plus 9 x squared, and on average this gives 16 plus 9: "
                     "25.",
        "map_ot": "Optimal transport asks for the cheapest way. The least cost is written W two squared: the "
                  "squared Wasserstein distance, where the 2 refers to the squared distances in the cost. "
                  "Here W two squared is 17, and 4 plus 2 x is the optimal map.",
        "map_line": "Why? On a line, the optimal map keeps the order: the leftmost mass goes to the leftmost "
                    "place, and so on. Two arrows that cross can always be uncrossed, by swapping their ends, and"
                    " that lowers the total squared distance. From 0 to 3 and from 1 to 2 costs 9 plus 1, 10; "
                    "swapped, 4 plus 4, 8. And from a density, only one map keeps the order and lands on alpha "
                    "one, so that map is the optimal one. Ours keeps the order; the flipped one reverses it.",
        "map_gauss": "For two Gaussians on a line, keeping the order matches the two bells point by point, and "
                     "the least cost has a formula: the squared difference of the means, plus the squared "
                     "difference of the widths. Here, 4 squared plus 1 squared: 17.",
        "map_coupling": "One more notion. Sometimes a map is not enough. If the mass sits on one point, and must "
                        "be split between two points, no map can do it: a map sends a place to a single place. "
                        "A coupling is more flexible. It is a rule to draw pairs: a start point X zero, drawn "
                        "from alpha zero, and an end point X one, drawn from alpha one.",
        "map_coupling2": "The independent coupling draws the two points separately. A map gives another "
                         "coupling: X one equals T of X zero. The cost of a coupling is the average squared "
                         "distance within a pair.",
        "map_w2": "In general, W two squared is defined as the least cost over all couplings. So every coupling "
                  "costs at least W two squared. When alpha zero has a density, Brenier's theorem says that the "
                  "best coupling comes from a map, the optimal map, and the two definitions agree.",
    }),
    ("S03_McCann", {
        "mc_question": "So far, we know where each particle ends up. What happens in between?",
        "mc_def": "Lecture 3 gave one answer. Let each particle travel in a straight line from x to its optimal "
                  "target, T of x, at constant velocity, during the time from 0 to 1. At time t, it has covered "
                  "the fraction t of the way.",
        "mc_time": "At time 0 the particle is at x. At time 1, at T of x. At time one half, exactly halfway.",
        "mc_gauss": "In the running example, the particle that starts at x has, at time t, done the fraction t of"
                    " its trip, 4 plus x. So it is at 4 t, plus x times the quantity 1 plus t. The bell keeps its"
                    " shape: its mean slides to 4 t, and its width grows to 1 plus t. This motion is called "
                    "McCann's interpolation.",
        "mc_mixture": "Compare it with another way from alpha zero to alpha one: the mixture. The first bell "
                      "fades out while the second fades in. Mass seems to vanish in one place and to appear in "
                      "another. We will see what it costs to produce this with moving particles.",
        "mc_geodesic": "Lecture 3 showed that McCann's interpolation is the shortest path between the two "
                       "distributions, when distances between distributions are measured by W two: its length is "
                       "W two itself. Chapter 3 will say exactly what length means here. The mixture is longer. "
                       "This lecture finds a deeper reason, through motion and energy.",
        "mc_recap": "Chapter 1 in short: a distribution is mass of total 1; a map moves it; W two squared is the "
                    "least average squared distance; and McCann's interpolation moves every particle straight "
                    "to its optimal target.",
    }),
    # ------------------------------------------------------------------ chapter 2: moving mass
    ("S04_Velocity", {
        "vel_title": "Chapter 2: moving mass. To describe motion, we use a velocity field.",
        "vel_field": "A velocity field gives an arrow at every place and every time. The arrow at place x and "
                     "time t, written v t of x, says how fast, and in which direction, the mass there moves at "
                     "that moment.",
        "vel_follow": "A particle simply follows the arrows. At every instant, the rate of change of its position"
                      " equals the arrow at its current place and time. On screen, a dot over a letter marks its "
                      "rate of change in time.",
        "vel_ode": "This is a differential equation. Once the starting point is chosen, it fixes the whole "
                   "trajectory, like a leaf carried by a river. Following the field from every starting point "
                   "is called the flow of the field.",
        "vel_example": "Back to McCann's motion. The particle that starts at x zero is at 4 t, plus x zero times "
                       "the quantity 1 plus t. Its velocity is constant: 4 plus x zero.",
        "vel_field_ex": "To get the field, ask which particle is at place x at time t. Solving for x zero gives: "
                        "x minus 4 t, all divided by 1 plus t. So the arrow at place x and time t is 4, plus "
                        "that same fraction.",
        "vel_check": "Check at time one half and place 3.5. The particle there started at 1, so its velocity is "
                     "5. And the field gives 4, plus 1.5 divided by 1.5: 5 as well.",
        "vel_flowmap": "The map that sends each starting point to its position at time t is the flow map at "
                       "time t. At time 1 we simply call it the flow map: it sends each start to its end. "
                       "The distribution at time t, alpha t, is alpha zero pushed by the flow map at time t.",
        "vel_nocross": "A key fact: two trajectories never cross. If two particles met, they would be at the same"
                       " place at the same time; the equation would then give them the same future and the same "
                       "past, so they would be one particle. This needs a field whose steepness stays bounded: "
                       "neighbouring arrows differ only a little. Part 2 will show an exception, at the very end "
                       "of a motion, where the field becomes infinitely steep.",
        "vel_order": "On a line, this means that the particles keep their order. Remember this: it will matter "
                     "in part 2.",
    }),
    ("S05_Continuity", {
        "cont_eulerian": "There is a second way to watch the same motion. Instead of following the particles, "
                         "stand at a fixed place, and watch the density there go up and down. We write rho t of "
                         "x for the density of alpha t, at place x.",
        "cont_partial": "The rate of change of the density in time, at a fixed place x, is written partial t of "
                        "rho. The curly d means a partial derivative: the place x is held fixed.",
        "cont_flux": "How fast does mass cross a point? Say the density there is 0.2, and the velocity is 3. In "
                     "one unit of time, all the mass within distance 3 before the point crosses it: a slab of "
                     "length 3 and height 0.2, so 0.6 units of mass. Density times velocity is called the flux.",
        "cont_balance": "Now take an interval, from a to b. Mass is never created or destroyed. So the mass inside "
                        "changes only by what crosses the ends: the flux in at a, minus the flux out at b.",
        "cont_numbers": "Check on McCann's motion, at time one half, between 1 and 3. At 1, the density 0.213 "
                        "times the velocity 3.33: 0.71 flows in. At 3, the same density times 4.67: 0.99 flows "
                        "out. So the mass inside shrinks, at the rate 0.28. Computing that mass directly, from "
                        "the bell, gives the same rate.",
        "cont_equation": "Divide this balance by the length of the interval, and shrink the interval to a point. "
                         "It becomes an equation: the rate of change of the density in time, plus the slope in x "
                         "of the flux, rho times v, equals 0. This is the continuity equation.",
        "cont_read": "Read it as: the density at a place goes up exactly when more mass flows in than out.",
        "cont_2d": "In the plane, mass crosses a small square through its four sides. The net flow out, per unit "
                   "of area, is called the divergence of the flux. The equation keeps its form: partial t of "
                   "rho, plus the divergence of rho v, equals 0.",
        "cont_same": "The two descriptions are equivalent, for a velocity field whose steepness stays bounded: "
                     "particles following v, or a density obeying the continuity equation with the same v. The "
                     "course book proves it.",
        "cont_probe": "A third form will be useful, because it needs no density at all. Take any smooth function "
                      "of the place, phi: call it a probe. Follow one particle. By the chain rule, phi at its "
                      "position changes at the rate phi prime there, times the particle's velocity.",
        "cont_probe2": "Now average over all particles. A particle's velocity is the field v at its place. So the"
                       " rate of change of the average of phi equals the average of phi prime times v, both taken"
                       " at the particle's place. Conversely, if this holds for every probe, the distribution "
                       "obeys the continuity equation with v. Only averages appear, so this form also works for "
                       "clouds of points, which have no density curve: the course book uses it as the definition.",
    }),
    ("S06_ManyVelocities", {
        "many_q": "Suppose we only see the density at every time, but cannot follow individual particles. "
                  "Is the velocity field determined?",
        "many_line": "On a line, yes. The mass to the left of a point x can only change by crossing x. So the "
                     "flux at x is fixed by the densities; dividing by the density, so is the velocity, wherever "
                     "there is mass.",
        "many_rot": "In the plane, no. Take a standard Gaussian blob, and turn every particle around the centre, "
                    "all at the same angular speed: the rotation field. Every particle moves, yet the density "
                    "never changes.",
        "many_rot_why": "Why? The arrows run along the circles where the density is constant, and the rotation "
                        "neither squeezes nor stretches the mass. So no mass is carried from dense regions to "
                        "sparse ones.",
        "many_add": "Fields like this move the particles but not the density: call them swirls. In the plane, "
                    "every density has swirls of its own; for the round blob, the rotation is one. Adding to a "
                    "velocity field a swirl of the current density changes how the particles move, but not how "
                    "the density moves.",
        "many_cost": "The swirl is not free, though. The energy of a velocity field is the average squared speed "
                     "of the particles. Standing still has energy 0. Turning at one radian per unit of time, each"
                     " particle's speed is its distance to the centre. For the standard round bell, the average "
                     "squared distance is 1 across plus 1 up, so the energy is 2. The swirl moves the particles, "
                     "but changes nothing we can see.",
        "many_grad_def": "Which velocity is the most economical? First, a word: the gradient of a function f is "
                         "the arrow pointing where f increases fastest, with a length equal to that steepest "
                         "slope. On a line, it is just the derivative.",
        "many_grad_probe": "In the plane, the probe form reads: the rate of change of the average of phi equals "
                           "the average of the dot product of the gradient of phi with the velocity. The dot "
                           "product of two arrows multiplies their parts across, multiplies their parts up, and "
                           "adds.",
        "many_gradient": "Now the answer, from the course book. Among all velocity fields that produce a given "
                         "motion of the density, the one with the least energy is a gradient field: at each time,"
                         " the gradient of some function. And conversely, a gradient field that does the job is "
                         "the cheapest.",
        "many_why": "Why? Take the gradient field, and any other field doing the same job. Their difference moves"
                    " no density: it is a swirl. Put the swirl in the probe form: the average of the gradient of "
                    "phi, dot the swirl, is 0, because a swirl changes no average. Take for phi the function of "
                    "our gradient field: on average, the gradient field and the swirl are perpendicular, and by "
                    "Pythagoras their energies add up. Any other field costs more.",
        "many_trap": "Remember: a motion of the density does not fix the velocity, except on a line. When someone "
                     "says the velocity, ask which one.",
        "many_recap": "Chapter 2 in short: a velocity field moves the particles, and the density then obeys the "
                      "continuity equation: mass is conserved. Many fields move the same densities. Among them, "
                      "the gradient field has the least energy.",
    }),
    # ------------------------------------------------------------------ chapter 3: the cheapest motion
    ("S07_OneParticle", {
        "one_title": "Chapter 3: the cheapest motion. We now fix only the start, alpha zero, and the end, "
                     "alpha one. Which motion between them costs the least?",
        "one_start": "Start with a single particle. It must go from x to y, in the time from 0 to 1.",
        "one_energy": "At each instant, its kinetic energy is its velocity squared. Physicists put a factor one "
                      "half in front; the course book does not, and neither do we.",
        "one_action": "Add up the energy over the whole trip: this total is called the action. It is the "
                      "integral, from time 0 to time 1, of the velocity squared.",
        "one_trips": "Compare two ways to go from place 0 to place 1. At constant velocity 1, the energy is 1 all "
                     "along: the action is 1. At velocity 2 for half the time, then standing still, the energy "
                     "is 4 for half the time: the action is 2. Twice as expensive, for the same trip.",
        "one_jensen": "In general, the square of an average is never larger than the average of the squares. For "
                      "the values 2 and 0: the average is 1, its square is 1; but the average of the squares is "
                      "2. The difference is the average squared distance to the average, which is never "
                      "negative. So equality holds only when all the values are equal.",
        "one_apply": "Apply it to the velocity over time. Over one unit of time, the integral is the time "
                     "average. The average velocity is y minus x, the displacement from x to y. So the action is "
                     "at least the squared distance from x to y.",
        "one_equal": "Equality holds only for a constant velocity: a straight line, at constant speed. That is "
                     "the cheapest trip, and it costs exactly the squared distance.",
    }),
    ("S08_Theorem", {
        "bb_action": "Now a whole distribution. Each particle has its own trip, and its own action. The action "
                     "of the motion is the average of these over all the particles.",
        "bb_formula": "In symbols: at each time t, average the squared velocity over the distribution alpha t; "
                      "then add up over time, from 0 to 1. Averaging over the particles first, or over time "
                      "first, gives the same total.",
        "bb_theorem": "The Benamou-Brenier theorem, from the year 2000, says: among all motions from alpha "
                      "zero to alpha one that obey the continuity equation, the least action is exactly "
                      "W two squared.",
        "bb_minimiser": "And, when alpha zero has a density, the cheapest motion is McCann's interpolation: every"
                        " particle goes straight to its optimal target, T of x, at constant speed.",
        "bb_meaning": "So the static question of the earlier lectures, where should each particle end, and the "
                      "dynamic question, how should it travel, have the same answer: the cheapest motion is "
                      "built from the optimal map.",
    }),
    ("S09_Proof", {
        "pf_two": "Why is it true? It comes from two inequalities.",
        "pf_ge1": "First, no motion does better than W two squared. Take any motion. Each particle starts at "
                  "some point X zero, and ends at some point X one.",
        "pf_ge2": "By the one-particle fact, its action is at least the squared distance from X zero to X one. "
                  "Average over the particles: the action of the motion is at least the average squared "
                  "distance between start and end.",
        "pf_ge3": "And the start and the end form a coupling of alpha zero and alpha one. Every coupling costs "
                  "at least W two squared. So the action is at least W two squared.",
        "pf_le": "Second, McCann's motion reaches it. Each particle moves at the constant velocity T of x minus "
                 "x. So its action is its squared displacement, and the average is the cost of the optimal map: "
                 "W two squared.",
        "pf_detail": "One detail: a motion needs one velocity at each place. The course book shows that McCann's "
                     "straight lines never meet before time 1, so this holds.",
        "pf_read": "Reading the proof: equality needs two things. The starts and ends must form an optimal "
                   "coupling, and each particle must go straight, at constant speed.",
    }),
    ("S10_Paths", {
        "gp_family": "Let's watch the theorem at work on the running example. Consider motions through "
                     "Gaussians only: at each time, a bell whose centre mu and width sigma change with time.",
        "gp_particle": "On a line, particles keep their order, so each one keeps its place in the bell: the "
                       "particle that starts z widths from the centre stays z widths from the centre, at mu plus "
                       "sigma times z. Its velocity is the rate of change of mu, plus z times the rate of change "
                       "of sigma.",
        "gp_energy": "Average the squared velocity over the particles. Since z is drawn from the standard "
                     "Gaussian, its average is 0, and the average of its square is 1. So the energy is the square"
                     " of the rate of change of mu, plus the square of the rate of change of sigma.",
        "gp_plane": "So draw each motion as a curve in a plane: the mean across, the width up. The energy is "
                    "the squared speed of the point moving in this plane. Alpha zero is the point 0, 1, and "
                    "alpha one is the point 4, 2.",
        "gp_straight": "The straight segment, run at constant speed, is McCann's interpolation. Its action is "
                       "the squared length of the segment: 4 squared plus 1 squared, 17. Exactly W two squared.",
        "gp_bent": "A bent curve, which first widens the bell more than needed and then narrows it back, is "
                   "longer. Its action is 18.33.",
        "gp_corner": "Going round the corner at constant speed, first sliding the bell, then widening it: the "
                     "path has length 5, and its action is 25.",
        "gp_clock": "Now the straight segment again, but with a clock that starts slowly and speeds up: at time "
                    "t, the point has covered t squared of the way. Same curve, same length. Yet the action is "
                    "22.67: four thirds of 17, because the speed grows like 2 t, and the average of 4 times t "
                    "squared is four thirds.",
        "gp_clock_why": "The action punishes changes of speed. Covering the same distance at an uneven speed "
                        "always costs more: the square of the average is smaller than the average of the squares.",
        "gp_mixture": "And the mixture, which fades out and in? It is not Gaussian, so it has no point in this "
                      "plane. But on a line, the velocity is fixed by the densities, so its action can be "
                      "computed numerically: 46.07. About 2.7 times W two squared. And its length, 5.76, is "
                      "longer than W two, which is 4.12.",
        "gp_mix_why": "Why so expensive? Early on, mass must appear in the wide tails of alpha one, where alpha "
                      "zero has almost nothing. Bringing it there in time needs huge velocities.",
        "gp_recap": "Chapter 3 in short: W two squared is the least action, reached by straight lines at constant"
                    " speed, along the optimal map. Now define the length of a motion by adding up, over time, "
                    "the square root of its energy. Replay any motion through the same densities at a constant "
                    "pace, so that its energy is the same at every instant: its length does not change, and its "
                    "action becomes exactly its length squared. That action is at least W two squared, so no "
                    "motion is shorter than W two, and McCann's interpolation reaches it: that is why it is the "
                    "shortest path.",
    }),
    # ------------------------------------------------------------------ chapter 4: computing it
    ("S11_Convex", {
        "cvx_title": "Chapter 4: making it computable. The Benamou-Brenier theorem turns transport into an "
                     "optimisation over motions. Can we solve it numerically?",
        "cvx_bowl": "Optimisation is easiest when the problem is convex: a bowl-shaped function, without false "
                    "minima. Precisely: the segment between two points of the graph never goes below the graph.",
        "cvx_fail": "In the unknowns density and velocity, the problem is not convex. The energy averages v "
                    "squared over the distribution: it adds up, over all places, the density times the square of "
                    "v. At one place and time, that is rho times the square of v. At density 2 and velocity 0, it"
                    " is 0. At density 0 and velocity 2, it is 0. But halfway, at 1 and 1, it is 1: above the "
                    "segment.",
        "cvx_fail2": "The constraint is a problem too: the continuity equation multiplies the unknown rho by the "
                     "unknown v, and that is not linear.",
        "cvx_momentum": "The fix, due to Benamou and Brenier: take as the unknown the momentum, m equals rho "
                        "times v. It is the flux we met with the continuity equation. In physics, momentum is "
                        "mass times velocity.",
        "cvx_linear": "The continuity equation becomes: partial t of rho, plus the divergence of m, equals 0. "
                      "This constraint is linear, and linear constraints keep a problem convex.",
        "cvx_energy": "And the energy, rho times the square of v, becomes m squared over rho. This is convex. "
                      "Why? For each number k, the expression 2 k m, minus k squared times rho, is a flat plane "
                      "over the unknowns. At each point, m squared over rho is the largest of these planes: m "
                      "squared over rho, minus the plane, equals the square of m minus k rho, divided by rho, "
                      "which is never negative, and is 0 for the best k. And the upper edge of a family of planes"
                      " is always a bowl.",
        "cvx_check": "A check with numbers. At density 1 and momentum 2, m squared over rho is 4. At density 3 "
                     "and momentum 0, it is 0. Halfway, at 2 and 1, it is one half: below the average of 4 and "
                     "0, which is 2.",
        "cvx_inf": "And where there is no mass, momentum is forbidden: the energy is set to infinity. "
                   "No flux without mass.",
        "cvx_problem": "So: minimise the total of m squared over rho, under a linear constraint. A convex "
                       "problem, with the same minimum, W two squared.",
    }),
    ("S12_Solver", {
        "sol_grid": "To solve it on a computer, cut space and time into a grid. Here, one space dimension with "
                    "a few cells, and a few time steps.",
        "sol_staggered": "Store the density at the centre of each cell, and the momentum on the walls between "
                         "the cells. This is called a staggered grid. Then the mass of a cell changes by exactly "
                         "the flux in, minus the flux out, through its walls.",
        "sol_split": "The solver, called Douglas-Rachford, alternates two simple steps. Step one works at each "
                     "grid point separately: it lowers m squared over rho, while staying close to the current "
                     "values. That amounts to solving a cubic equation.",
        "sol_proj": "Step two is global: it replaces the current grid by the nearest one that conserves mass "
                    "exactly. That amounts to solving one large linear system over space and time.",
        "sol_demo": "Here it is on a test case: two bumps, that must merge into one bump on the right. "
                    "64 cells, and 32 time steps.",
        "sol_conv": "After 50 iterations, the action is 9.39. After 1000, 9.279. The exact W two squared of "
                    "these two densities, computed from their order-keeping map, is 9.278.",
        "sol_dens": "And the computed densities, in green, follow McCann's interpolation, in purple: "
                    "both bumps travel, and merge.",
        "sol_limit": "The limit: a grid needs memory for every cell. In 2 or 3 dimensions, it works well. For "
                     "images, which, as part 2 explains, are points with hundreds of thousands of coordinates, it"
                     " is hopeless. That is why machine learning takes another road, in part 2.",
    }),
    ("S13_Dual", {
        "dual_q": "One last idea: duality. A minimum, such as the least action, can often also be found as a "
                  "maximum: the largest gain that can be made with prices. Lecture 4 did this for static "
                  "transport. Here is the dynamic version.",
        "dual_price": "Let p t of x be a price for mass at place x and time t. Buy all the mass at time 0, at "
                      "the prices of time 0, and sell it at time 1, at the prices of time 1. The gain is the "
                      "average final price under alpha one, minus the average starting price under alpha zero.",
        "dual_rule": "The prices must obey one rule: along any trajectory, the price a particle carries never "
                     "rises faster than the energy it spends moving. Then, adding up the price changes along each"
                     " trajectory, the gain can never exceed the action of any motion.",
        "dual_why1": "Let's turn the rule into a formula. Follow a particle. The price it carries changes at the "
                     "rate: the change of p in time, plus the gradient of p, dot the velocity.",
        "dual_why2": "That dot product is at most the squared velocity, plus one quarter of the squared gradient."
                     " The reason is that a square is never negative: expand the square of the quantity: velocity"
                     " minus half the gradient.",
        "dual_hj": "So the rule holds for every motion as soon as: the change of p in time, plus one quarter of "
                   "its squared gradient, is never positive. This is a Hamilton-Jacobi inequality. Equality in "
                   "the square needs the velocity to be exactly half the gradient of the price.",
        "dual_thm": "The course book proves that the best prices close the gap: the largest gain is exactly "
                    "W two squared. And the optimal velocity is half the gradient of the price. Once more, a "
                    "gradient.",
        "dual_example": "On the running example, an optimal price can be written down exactly: the square of the "
                        "quantity x plus 4, divided by the quantity 1 plus t, then minus 16. Half its gradient is"
                        " the quantity x plus 4, divided by the quantity 1 plus t: that is McCann's velocity from"
                        " chapter 2, written over one denominator. The average final price is 18, the average "
                        "starting price is 1, so the gain is 17: W two squared again.",
        "dual_kanto": "In Lecture 4, W two squared was also a largest gain. Take a price f for the start and a "
                      "price g for the end, with the rule: f of x, plus g of y, is at most the squared distance "
                      "from x to y. Then the average of f under alpha zero, plus the average of g under alpha "
                      "one, is at most W two squared, and the best prices reach it: they are the Kantorovich "
                      "potentials. Take for g the price at time 1, and for f minus the price at time 0, since the"
                      " gain subtracts the starting price. A straight trip from x to y shows that they obey the "
                      "rule; and for the best prices, they are exactly Kantorovich potentials. Static and dynamic"
                      " transport meet once more.",
    }),
    ("S14_Recap1", {
        "rec1_a": "Let's recap part 1. A distribution in motion has two descriptions: particles following a "
                  "velocity field, or a density obeying the continuity equation.",
        "rec1_b": "Many velocity fields can move the same densities; the cheapest one has no swirl: it is a "
                  "gradient.",
        "rec1_c": "The cheapest motion from alpha zero to alpha one has action W two squared: every particle goes "
                  "straight, at constant speed, along the optimal map. That is the Benamou-Brenier theorem.",
        "rec1_d": "With the momentum, the problem is convex, and it can be solved on a grid. Its dual is made of "
                  "prices: the price at the end, and minus the price at the start, are Kantorovich potentials.",
        "rec1_next": "In part 2, we turn to machine learning: how generative models build motions from noise to "
                     "data, and whether their motions are the cheapest.",
    }),
    # ================================================================== PART 2: flow matching and diffusion
    ("S15_Intro2", {
        "intro2_hello": "This is part 2 of the film on Lecture 6 of Optimal Transport for Machine Learning: "
                        "flow matching, and diffusion models.",
        "intro2_recap": "Part 1 showed that a moving distribution is described by a velocity field, and that "
                        "mass is conserved: that is the continuity equation.",
        "intro2_recap2": "And the Benamou-Brenier theorem: the cheapest motion from alpha zero to alpha one moves "
                         "every particle straight to its optimal target, at constant speed. Its action is "
                         "W two squared, the least transport cost.",
        "intro2_plan": "Part 2: generative models, flow matching, diffusion models, and then the question: is "
                       "the map they learn the optimal one? We end with two extensions: Schrödinger bridges, "
                       "and multimarginal transport.",
    }),
    # ------------------------------------------------------------------ chapter 5: generative models
    ("S16_Generative", {
        "gen_goal": "Chapter 5: generative models. Imagine a large collection of images. Each image is a long "
                    "list of numbers, one per pixel: a point in a space with very many dimensions. Together, "
                    "the images form the data distribution.",
        "gen_toy": "We will draw a toy version in the plane: data in three small clusters, in blue.",
        "gen_want": "The goal of a generative model: produce new samples that look like the data.",
        "gen_recipe": "The recipe: draw random noise from a standard Gaussian, which is easy. Then push it "
                      "through a map T that moves the noise distribution onto the data distribution. Each noise "
                      "sample becomes a new data sample.",
        "gen_transport": "So generative modelling is a transport problem: the noise is alpha zero, and the data "
                         "is alpha one. But we only have samples of the data, not its density.",
        "gen_three": "A neural network, a flexible function with many adjustable numbers fitted to examples, can "
                     "represent three different things. One: the map T itself, as in the models called GANs. "
                     "Two: a velocity field, whose flow carries noise to data: that is flow matching. Three: a "
                     "score, which we will meet with diffusion models.",
        "gen_notopt": "Note that generative does not mean optimal. Recall the running example of part 1: from "
                      "the standard Gaussian to the bell with mean 4 and width 2. Both 4 plus 2 z and 4 minus "
                      "2 z turn a standard Gaussian draw z into the target. Both generate correctly. One costs "
                      "17, the other 25.",
        "gen_whynot": "Why not compute the optimal map directly? Between Gaussian noise and a million images, it "
                      "is a huge transport problem, and optimal maps are hard to estimate from samples in high "
                      "dimension. Learning a velocity, as we will see, comes down to fitting by least squares: "
                      "minimising an average squared error.",
    }),
    ("S17_CondExp", {
        "ce_intro": "Before flow matching, we need one tool from probability: the conditional expectation.",
        "ce_def": "Take a random pair: capital X and capital Y. The conditional expectation of Y, given that X "
                  "takes the value x, written E of Y given X equals x, is the average of Y over the cases where X"
                  " takes that value.",
        "ce_example": "A tiny example: four equally likely pairs. When X is 0, Y is 1 or 3: the average is 2. "
                      "When X is 1, Y is 2 or 6: the average is 4.",
        "ce_slice": "With a cloud of pairs, take a thin vertical slice at x, and average the Y values in it. "
                    "As x moves, these averages trace a curve: the regression curve.",
        "ce_p1": "Property one: it is the best guess of Y from X, in average squared error. Guessing 2 when X is "
                 "0, and 4 when X is 1, gives an average squared error of 2.5. Guess 3 instead of 2, when X is 0,"
                 " and the error grows to 3: that is 2.5, plus the average squared distance between the two "
                 "guesses, 0.5.",
        "ce_p1b": "This always holds: the error of any guess is the error of the best guess, plus the squared "
                  "distance to the best guess. So the best guess can be learned by plain least squares: fit a "
                  "function of X to Y, minimising the average squared error. This is the key to flow matching.",
        "ce_p2": "Property two: averaging shrinks the energy, meaning the average square. The average of Y "
                 "squared is 12.5. The average of the squared conditional expectation is 10: smaller. The gap, "
                 "2.5, is the error of the best guess: the spread of Y within each slice.",
        "ce_p3": "Property three: for any function h of X, the average of h of X times Y equals the average of h "
                 "of X times the conditional expectation. Inside a slice, h of X is constant, so we may average "
                 "Y first.",
        "ce_p3num": "With h of 0 equal to 1, and h of 1 equal to 2: both averages equal 5.",
        "ce_recap": "Chapter 5 in short: a generative model moves noise onto the data, and many motions do it. "
                    "Our tool for what follows: the conditional expectation, the average of Y on each slice of X,"
                    " the best guess of Y from X.",
    }),
    # ------------------------------------------------------------------ chapter 6: flow matching
    ("S18_FMIdea", {
        "fm_title": "Chapter 6: flow matching. The idea: choose the motion first, then find a velocity field "
                    "that produces it.",
        "fm_pairs": "Draw a noise point X zero and a data point X one, independently: that is the independent "
                    "coupling. Join them by a straight segment.",
        "fm_interp": "At time t, put a point at the fraction t of the way along the segment. This point, X t, "
                     "moves along the segment at the constant velocity X one minus X zero.",
        "fm_alphat": "Do this for many pairs. At time t, the points form a distribution, alpha t. It starts as "
                     "noise at time 0, and ends as data at time 1. This is the motion we choose.",
        "fm_cross": "But look: the segments cross. At one place and time, several segments pass, with different "
                    "velocities. A velocity field can give only one arrow per place. Which one?",
        "fm_avg": "The natural answer: their average. The flow-matching field at place x and time t is the "
                  "average of the segment velocities, X one minus X zero, over the pairs whose point at time t "
                  "is at x. In symbols: a conditional expectation.",
        "fm_form2": "There is a second form. At time t, what remains of a segment is the fraction 1 minus t of "
                    "it. So the field is: the expected destination, minus x, all divided by the time left, "
                    "1 minus t.",
        "fm_read": "Read it like this: a particle at x heads for its expected destination, at exactly the speed "
                   "needed to arrive at time 1.",
    }),
    ("S19_FMWhy", {
        "why_thm": "The course book proves two facts about this field.",
        "why_1": "One: the field is the best least-squares fit of the segment velocities, from the position at "
                 "time t. That is property one of the conditional expectation.",
        "why_2": "Two: this field moves the distribution alpha t, from noise to data. It obeys the continuity "
                 "equation.",
        "why_proof1": "The proof uses the probe form from part 1, on a line for simplicity. Take a probe phi. "
                      "Along each segment, by the chain rule, phi at the moving point changes at the rate phi "
                      "prime there, times the segment velocity.",
        "why_proof2": "Average over all pairs. The factor phi prime depends only on the position at time t. So, "
                      "by property three, we may replace the segment velocity by its average at that position: "
                      "the field.",
        "why_proof3": "So the average of phi changes at the rate: the average of phi prime, times the field. That "
                      "is exactly the probe form of the continuity equation, for the field. Done.",
        "why_conseq": "The consequence: start from noise, follow the field from time 0 to time 1, and you land "
                      "exactly on the data distribution. Training needs only samples of pairs: no density, and "
                      "no differential equation to solve.",
        "why_nocross": "And unlike the training segments, the trajectories of this field do not cross before time"
                       " 1: with Gaussian noise, its steepness stays bounded until then, as in part 1. Each noise"
                       " point gets its own destination, which in general is not the data point it was paired "
                       "with in training.",
    }),
    ("S20_TwoAtoms", {
        "ta_setup": "A worked example on a line. The noise is the standard Gaussian. The data are two points, "
                    "minus 1 and plus 1, each with probability one half.",
        "ta_given": "If X one is plus 1, then X t is t, plus the noise times the quantity 1 minus t: a bell "
                    "centred at t, with width 1 minus t. If X one is minus 1, the bell is centred at minus t.",
        "ta_bayes": "Seeing the point at x, how likely is plus 1? The two points are equally likely, so Bayes' "
                    "rule says: compare the heights of the two bells at x. The chance of plus 1 is the height of "
                    "its bell, divided by the sum of the two heights.",
        "ta_tanh": "The expected destination is then: the chance of plus 1, minus the chance of minus 1. It is a "
                   "smooth step from minus 1 to plus 1, a function called the hyperbolic tangent, taken here at x"
                   " times t, divided by the square of the quantity 1 minus t. The field follows from the second "
                   "form: the expected destination, minus x, divided by 1 minus t.",
        "ta_early": "At time one half and place 0.2, the field is 0.36: a gentle drift. At time 0.9 and place "
                    "0.5, it is 5: the particle has decided, and rushes to plus 1.",
        "ta_t0": "At time 0, the position is pure noise and says nothing about the destination. The expected "
                 "destination is the data mean, 0, and the field is minus x: every particle first heads for 0. "
                 "Only later does it commit to one side.",
        "ta_traj": "Here are the trajectories. They curve, and they do not cross before time 1. Everything that "
                   "starts below 0 goes to minus 1, everything above 0 to plus 1: the flow map is a jump from "
                   "minus 1 to plus 1. At time 1, particles do meet, on the two points: there, the field becomes "
                   "infinitely steep. This is the exception announced in part 1.",
    }),
    ("S21_Training", {
        "tr_loss": "In practice, a neural network learns the field, for all times at once. Its adjustable "
                   "numbers are called theta, and the network v theta. Training minimises a loss: the average "
                   "squared error between the network's output at the point X t, and the segment velocity, "
                   "X one minus X zero.",
        "tr_algo": "Each training step: draw a batch of noise points, a batch of data points, and times drawn "
                   "uniformly between 0 and 1. Form the points X t. Then adjust the numbers theta a little, to "
                   "reduce the error on this batch.",
        "tr_pyth": "Why does this learn the right field, when we never see the field itself? By property one: the"
                   " loss equals the average squared distance from the network to the field, plus a constant, "
                   "called C, the error of the best guess, which does not depend on the network.",
        "tr_floor": "That constant measures how much the segment velocities through each place disagree. It is "
                    "above 0 as soon as segments cross, so that the position at time t does not tell the "
                    "segment's velocity. So a training loss that stops above 0 is normal: it cannot go lower. "
                    "Call C the loss floor. We will compute it for our examples in a moment.",
        "tr_sample": "To sample: draw noise, then follow the field in small steps. Each Euler step moves the "
                     "point by the step size, times the velocity.",
        "tr_onestep": "A trap: one single step. At time 0, the field is the data mean, minus x. So one full step "
                      "sends every sample to the data mean: a single, blurry, average image.",
        "tr_euler": "With the two points, from four starting positions: one step sends all of them to 0. Two "
                    "steps get closer. Four steps nearly arrive, and ten steps land on plus and minus 1. "
                    "Curved trajectories need many steps.",
        "tr_2d": "In the plane, the flow carries the whole noise cloud onto the three clusters.",
    }),
    ("S22_CostChain", {
        "cc_q": "The flow lands on the data. But is it the cheapest motion? Back to the running example, from "
                "the standard Gaussian to the bell with mean 4 and width 2, with independent pairs.",
        "cc_re": "Then the point at time t is again Gaussian, with mean 4 t. Since noise and data are drawn "
                 "independently, their variances add: the square of the quantity 1 minus t, plus 4 times the "
                 "square of t. And the field turns out to be a straight-line function of x: exercise 4 of the "
                 "sheet computes it.",
        "cc_map": "On a line, the trajectories keep their order, so the flow map keeps the order: it is 4 plus "
                  "2 x. That is the optimal map!",
        "cc_paths": "But the trajectories are not McCann's straight lines. At time one half, the width is 1.12, "
                    "not 1.5: the cloud first shrinks, then expands.",
        "cc_numbers": "Compare. The flow map costs 17, which is W two squared. The independent pairs cost 21: 16 "
                      "for the means, plus the two variances, 1 and 4, which add because the pairs are "
                      "independent. And the action of the motion lies in between: 17.86.",
        "cc_floor": "Where does the gap come from? The pairs move straight, at constant speed, so their action is"
                    " their cost, 21. By property two, it splits into the action of the field, plus the loss "
                    "floor C, with times drawn uniformly between 0 and 1. Computing C exactly, an integral that "
                    "gives a sum of two arctangents, yields pi. So the action of the flow is 21 minus pi: 17.86.",
        "cc_chain": "In general, there is a chain of three inequalities. W two squared, at most the cost of the "
                    "flow map. That cost, at most the action of the flow. And that action, at most the cost of "
                    "the training pairs.",
        "cc_why1": "First link: the flow map moves noise onto data, and every such map costs at least "
                   "W two squared.",
        "cc_why2": "Second: each particle's action is at least its squared displacement: the one-particle fact "
                   "of part 1.",
        "cc_why3": "Third: the field is an average of segment velocities, and averaging shrinks the energy: "
                   "property two. And the pairs move straight, at constant speed, so their action is their cost.",
        "cc_meaning": "So the flow never costs more than the pairs it was trained on, neither its action nor its "
                      "map: averaging untangles the crossings. But its flow map can cost more than W two squared,"
                      " as we will see.",
        "cc_atoms": "For the two points: W two squared is 0.40, and the flow map also costs 0.40. The action, "
                    "computed numerically, is 0.98, and the pairs cost 2. The loss floor is the gap, 2 minus "
                    "0.98: 1.02. Optimal destinations, along curved trajectories.",
        "cc_recap": "Chapter 6 in short: flow matching averages the velocities of straight trips from noise to "
                    "data. The averaged field moves the right densities, its trajectories never cross, and a "
                    "network learns it by least squares. It never costs more than its training pairs, but it can "
                    "cost more than W two squared.",
    }),
    # ------------------------------------------------------------------ chapter 7: diffusion models
    ("S23_Score", {
        "sc_title": "Chapter 7: diffusion models. They were developed separately, in another language: add noise "
                    "to the data little by little, then learn to remove it.",
        "sc_noising": "In our convention, X t is t times the data, plus the noise times the quantity 1 minus t. "
                      "Read backwards from time 1, it is the data, shrunk and blurred more and more, until only "
                      "noise remains at time 0.",
        "sc_def": "The key object of diffusion models is the score: the gradient of the logarithm of the density. "
                  "It equals the gradient of the density, divided by the density: an arrow pointing towards "
                  "higher density.",
        "sc_gauss": "For a Gaussian with mean mu and width sigma, the logarithm of the density is an upside-down "
                    "parabola centred at mu. So the score at x is mu minus x, all divided by sigma squared. It "
                    "points back to the centre, and grows with the distance.",
        "sc_twobumps": "For two well-separated bumps, the score points towards the bump on its side, and changes "
                       "sign in the valley between them.",
    }),
    ("S24_Tweedie", {
        "tw_setup": "Here is the bridge between denoising and the score. Take a clean signal S, and observe a "
                    "noisy version Y: S, plus sigma times standard Gaussian noise, drawn independently of S.",
        "tw_q": "The best guess of the clean signal, given the noisy one, is a conditional expectation: the "
                "denoiser, E of S given Y equals y.",
        "tw_formula": "Tweedie's identity, from the course book, says: the denoiser equals y, plus sigma squared "
                      "times the score of the noisy density at y.",
        "tw_example": "An example: clean values minus 1 and plus 1, equally likely, and noise of width one half, "
                      "so sigma squared is one quarter. At y equal to 0.3, the score of the noisy density is "
                      "2.13. So the best guess is 0.3, plus one quarter of 2.13: 0.83.",
        "tw_check": "And a direct computation with Bayes' rule gives the hyperbolic tangent, the smooth step we "
                    "met with the two points, of y over sigma squared: here 0.3 over one quarter, that is, 1.2. "
                    "Its hyperbolic tangent is 0.83 as well.",
        "tw_why": "Why does it hold? The noisy density is a weighted sum of bells: one bell centred at each "
                  "possible clean value s, weighted by its probability. The slope of the bell centred at s is s "
                  "minus y, all over sigma squared, times the bell.",
        "tw_why2": "Add up the weighted slopes, and divide by the density. Each weighted bell, divided by the "
                   "density, is the chance of its clean value given y: that is Bayes' rule. So we get the "
                   "difference, denoiser minus y, divided by sigma squared. That is the score.",
    }),
    ("S25_ScoreVelocity", {
        "sv_apply": "Now apply Tweedie to flow matching, with standard Gaussian noise drawn independently of the "
                    "data. X t is t times the data, plus noise of width 1 minus t. So the clean signal is t "
                    "times X one, and sigma is 1 minus t.",
        "sv_formula": "Recall the second form of the field: the expected destination, minus x, over the time "
                      "left. Here the expected destination is the denoiser divided by t. A few lines of algebra "
                      "give: the field equals x over t, plus the fraction 1 minus t over t, times the score of "
                      "alpha t.",
        "sv_check": "Check on the two points, at time one half and place 0.2. The fraction is 1, and the score "
                    "there is minus 0.04, so the field is 0.4 minus 0.04: 0.36, as before.",
        "sv_same": "So the denoiser, the score and the velocity are three faces of the same information. "
                   "Learn one, and you have the other two. Diffusion models learn the score, or the denoiser.",
        "sv_gradient": "Notice also that this field is a gradient: x over t is the gradient of x squared over "
                       "twice t, and the score is the gradient of the logarithm of the density. So by the "
                       "least-energy result of part 1, it is the cheapest velocity for its own densities. But "
                       "those densities are not the cheapest path: the action was 17.86, not 17. The argument "
                       "uses round Gaussian noise, drawn independently of the data.",
    }),
    ("S26_Sampling", {
        "smp_ode": "Diffusion models can sample in two ways. We show them on a line, from noise to two points: "
                   "30% at minus 2, and 70% at plus 1. The first way follows the velocity: a differential "
                   "equation with no randomness. Each noise point has one destination: a transport map.",
        "smp_sde": "The second adds random kicks at every step: a stochastic differential equation. On average, "
                   "random kicks spread the mass out, the way heat spreads: as if mass flowed from dense places "
                   "to sparse ones, against the score.",
        "smp_fix": "To compensate, add an extra push along the score, of exactly the right size: if the kicks add"
                   " a variance g squared per unit of time, the push is half of g squared, times the score. The "
                   "spreading and the push cancel, and the distribution at every time is the same alpha t.",
        "smp_compare": "So both samplers produce the same distributions. With kicks, a given noise point no "
                       "longer has a fixed destination: here, six runs from the same start end on different "
                       "points. Without kicks there is a fixed map, and in practice fewer steps are needed.",
        "smp_sched": "One more freedom: the schedule, which says how fast noise is traded for data. Our weights, "
                     "t for the data and 1 minus t for the noise, form the straight schedule. Diffusion models "
                     "often weight the data by the sine, and the noise by the cosine, of an angle that grows from"
                     " 0 to a right angle: the cosine schedule.",
        "smp_sched2": "Back to the two points, 30% at minus 2, and 70% at plus 1. With the straight schedule, and"
                      " with the cosine schedule, the trajectories differ.",
        "smp_sched3": "But they land in the same places. On a line, both flows keep the order, so both send the "
                      "lowest 30% of the noise to minus 2: everything below minus 0.524, the point with 30% of "
                      "the bell to its left. The schedule changes the trajectories, not the final map.",
        "smp_recap": "Chapter 7 in short: the score points uphill on the density. Tweedie's formula turns "
                     "denoising into the score, and the score and the velocity give each other. Sampling can "
                     "follow the flow, or add random kicks and correct for them with the score. The schedule "
                     "changes the paths, not the final map.",
    }),
    # ------------------------------------------------------------------ chapter 8: optimal or not
    ("S27_WhyCare", {
        "opt_title": "Chapter 8: when is the flow map optimal? There are two different questions. Is the motion "
                     "the cheapest one? We saw that in general it is not. Is the final map, from noise to data, "
                     "the optimal map? That is the question now.",
        "opt_care": "Why care? The optimal map moves the noise as little as possible. Training on optimal pairs, "
                    "as we will see, even makes the motion straight, and sampling exact in one step. And knowing "
                    "the answer tells us what the regression really computes.",
        "opt_test": "How do we recognise an optimal map? Brenier's theorem, from Lecture 1: when alpha zero has "
                    "a density, a map that pushes alpha zero onto alpha one is optimal exactly when it is the "
                    "gradient of a convex function, a bowl.",
        "opt_matrix": "The simplest maps of the plane are linear. A linear map is given by four numbers, arranged"
                      " in a two by two matrix, called the matrix A. It sends a point x to the point: the matrix "
                      "A times x. Its first coordinate is the first row of the matrix, dot x, and its second "
                      "coordinate is the second row, dot x. It turns a square grid into a grid of parallelograms.",
        "opt_sym": "The matrix is symmetric when its two off-diagonal numbers are equal. A symmetric matrix "
                   "stretches the plane along two perpendicular axes, by two stretch factors, without any twist. "
                   "A matrix that is not symmetric contains a twist: a hidden rotation.",
        "opt_linear": "Brenier's test for a linear map: it is optimal exactly when its matrix is symmetric, with "
                      "stretch factors that are not negative. Then the map is the gradient of a bowl: half of x, "
                      "dot the matrix A times x, whose gradient is the matrix A times x only when the matrix is "
                      "symmetric.",
        "opt_warn": "Careful: we saw that the velocity of a diffusion model is a gradient at every time. That "
                    "does not make the final map a gradient: following gradients one after another need not give "
                    "a gradient. The test must be done on the final map itself.",
    }),
    ("S28_Line", {
        "line_always": "On a line, the answer is: always, as long as the trajectories of the flow never meet "
                       "before time 1. That is exercise 3 of the sheet.",
        "line_why": "The trajectories of the flow do not cross, so the particles keep their order, and so does "
                    "the flow map. And on a line, a map that keeps the order and pushes alpha zero onto alpha one"
                    " is the optimal map, as we saw at the start of part 1.",
        "line_any": "Independent pairs with Gaussian noise always qualify: on a line, they give the optimal map. "
                    "Examples: 4 plus 2 x for the running example, and the jump from minus 1 to plus 1 for the "
                    "two points.",
        "line_but": "But with independent pairs, the motion is not the cheapest one: its action is 17.86 instead "
                    "of 17, and 0.98 instead of 0.40. Right destinations, curved trajectories.",
    }),
    ("S29_Gaussians", {
        "ga_cov": "In the plane, things change. A Gaussian cloud in the plane has a variance across, a variance "
                  "up, and a third number saying how much the two coordinates vary together. These form a "
                  "symmetric matrix, the covariance, drawn as an ellipse: the shape of the cloud.",
        "ga_round": "If the start is the standard Gaussian, its ellipse is a circle. Then, the course book "
                    "shows, the flow map is optimal for any Gaussian target. So let us start from a cloud that "
                    "is not round.",
        "ga_ex": "Our start is twice as wide as it is tall: variances 4 across and 1 up. Our target, centred at "
                 "the same point, is an ellipse tilted by 45 degrees, with variances 3 and 1 along its axes. In "
                 "the usual coordinates, its numbers are 2 across, 2 up, and 1 together.",
        "ga_field": "With independent pairs, the flow-matching field is linear, and the course book computes its "
                    "flow map exactly.",
        "ga_test": "The verdict: the flow map is optimal exactly when the two ellipses share their axes. "
                   "Mathematicians say that the two covariance matrices commute.",
        "ga_anim": "Here they do not. Watch twelve starting points follow the flow, in green. Now the optimal "
                   "map, in purple, sends the same points to other places on the same ellipse.",
        "ga_rot": "The flow map is not symmetric: its two off-diagonal numbers are 0.49 and 0.12. "
                  "It hides a rotation.",
        "ga_cost": "Its cost is 0.901. The optimal cost, W two squared, is 0.771. "
                   "The flow map is 17% more expensive.",
        "ga_commute": "With ellipses that share their axes, for example from twice as wide as tall to twice as "
                      "tall as wide, both maps agree: shrink by one half across, stretch by 2 upwards. Optimal. "
                      "Although, once again, the trajectories are curved.",
        "ga_sched": "And no choice of schedule can repair the non-commuting case: the course book shows that "
                    "every schedule gives the same final map.",
    }),
    ("S30_Symmetry", {
        "sym_q": "Is the failure with tilted ellipses an accident? The exercise sheet gives a deeper reason, in "
                 "two steps.",
        "sym_ex1": "Exercise 1. Change coordinates on both sides by the same affine map: a linear map followed "
                   "by a shift. Every segment is simply transformed, so is every average of velocities, and so "
                   "is the whole flow. Its final map becomes: undo the change, apply the old map, redo the "
                   "change.",
        "sym_ex2": "Exercise 2: what does the optimal map do? A rotation, a mirror image, a uniform scaling or a "
                   "shift changes all squared distances in the same way, so the optimal map follows it. But a "
                   "general linear map distorts distances, and the transformed optimal map need not stay optimal.",
        "sym_counter": "Take the standard Gaussian to a Gaussian twice as wide across. The optimal map stretches "
                       "across by 2, and flow matching finds it: the start is round. Now apply a shear to both "
                       "sides: it slides each horizontal line sideways, by exactly its height.",
        "sym_res": "Flow matching follows the shear: undo the shear, stretch, redo the shear. The result is not "
                   "symmetric, so it is not optimal. It costs 1.0, while the optimal map between the sheared "
                   "clouds costs 0.754: 33% more.",
        "sym_moral": "The moral: flow matching follows every affine change of coordinates, but optimal transport "
                     "is only guaranteed to follow rigid motions, uniform scalings and shifts. So flow matching "
                     "with independent pairs cannot always find the optimal map.",
    }),
    ("S31_Couplings", {
        "cp_ot": "What if we train on better pairs? Take the optimal coupling: X one equals T of X zero, with T "
                 "the optimal map.",
        "cp_nocross": "Then the segments never cross before time 1. At each place only one segment passes, so "
                      "averaging changes nothing: the field carries each point along its own segment.",
        "cp_mccann": "The motion is McCann's interpolation, the cheapest one. The flow map is the optimal map, the "
                     "loss floor is 0, and one Euler step is exact. In the running example: the pairs, a noise "
                     "point z and 4 plus 2 z, give action 17.",
        "cp_catch": "The catch: we would need the optimal coupling between noise and data, which is what we "
                    "wanted to avoid.",
        "cp_mini": "A cheap approximation is minibatch optimal transport. In each training batch, say 14 noise "
                   "points and 14 data points, pair them so that the total squared distance is smallest: the "
                   "assignment problem of Lecture 2. Then train on the matched pairs.",
        "cp_mini2": "The segments then cross much less. In this batch, the average squared length drops from 8.7 "
                    "to 5.0. Papers report straighter trajectories, and fewer sampling steps. But it only "
                    "approximates the optimal coupling.",
        "cp_reflow": "Another idea, from the rectified-flow papers, is reflow: after training, generate pairs "
                     "with the learned flow, a noise point and its destination, and train again on these pairs.",
        "cp_reflow2": "By the cost chain, the new pairs cost no more than the old ones, and the trajectories tend "
                      "to get straighter. But straight does not mean optimal.",
        "cp_fixed": "Back to the tilted ellipse. One can check that the straight segments, from each start to its "
                    "end by the flow map, never cross before time 1. So reflow has nothing to average, and gives "
                    "back exactly the same map: straight trajectories, still costing 0.901, not 0.771.",
    }),
    ("S32_Atoms", {
        "at_setup": "A last case: round, standard Gaussian noise in the plane, to three data points, each with "
                    "weight one third. This is what a diffusion model faces when the data are a few examples.",
        "at_field": "Exercise 5 of the sheet gives the field: a weighted average of the velocities that would "
                    "reach each point at time 1, with weights given by Bayes' rule.",
        "at_early": "Early on, the weights are almost equal, and every particle heads for the mean of the three "
                    "points. Near the end, the weights become all or nothing, and each particle lands on one point.",
        "at_cells": "So the plane of the noise is cut into three cells: the noise points that land on each data "
                    "point. In green, the borders of the flow's cells.",
        "at_ot": "The optimal map also cuts the plane into three cells, with straight borders: each cell is the "
                 "set of noise points sent to one data point. These are the Laguerre cells of Lecture 4. Here, "
                 "dashed.",
        "at_diff": "They differ. Both give each point one third of the mass. But 5.7% of the noise mass lands on "
                   "a different point, and the flow costs 0.7% more than W two squared.",
        "at_moral": "Here the target is not Gaussian, and a round Gaussian start no longer guarantees optimality:"
                    " this example shows it. Flow matching and diffusion models build good transport maps, but in"
                    " general not the optimal one.",
        "at_recap": "Chapter 8 in short: the flow map is optimal on a line, and for Gaussians whose covariances "
                    "commute. In general it is not: the tilted ellipse and the three points show it. Better "
                    "couplings straighten the paths, but straight does not mean optimal.",
    }),
    # ------------------------------------------------------------------ chapter 9: going further
    ("S33_Schrodinger", {
        "sb_title": "Chapter 9: going further. Two extensions, briefly.",
        "sb_brown": "First, noisy paths. A Brownian motion is a random wiggle: at each instant, a tiny random "
                    "kick. Its variance grows in proportion to time; the rate is called epsilon.",
        "sb_q": "Schrödinger asked, in 1931: if particles wiggle like this, and we see their distribution at the "
                "start and at the end, what is the most likely way they went?",
        "sb_def": "The Schrödinger bridge answers: among all random motions with the right start and end "
                  "distributions, take the one that wiggling particles would most likely follow. Most likely is "
                  "measured by a quantity called relative entropy: how far a random motion is from free wiggling.",
        "sb_split": "The answer splits in two. The endpoints are paired softly: each start is spread over many "
                    "ends, with probabilities. This is entropic optimal transport, solved by Sinkhorn's "
                    "algorithm: the topic of the next lecture.",
        "sb_bridge": "And each pair is joined by a Brownian bridge: a wiggle pinned at both ends. Its variance is"
                     " largest halfway: epsilon, times t, times the quantity 1 minus t.",
        "sb_limit": "As epsilon goes to 0, the pairing becomes optimal, and the bridges become straight segments:"
                    " back to McCann's interpolation.",
        "sb_ml": "In machine learning, Schrödinger bridges can connect two data sets directly, for example two "
                 "kinds of images, with no Gaussian at either end.",
    }),
    ("S34_Multimarginal", {
        "mm_bary": "Second: averaging distributions. Lecture 3 defined the barycenter of several distributions: "
                   "the distribution that minimises the weighted sum of its squared Wasserstein distances to "
                   "all of them.",
        "mm_def": "Multimarginal transport couples all of them at once. Instead of pairs, draw teams: one point "
                  "from each distribution, drawn jointly, each with the right distribution. Each team has a cost.",
        "mm_bar": "For the barycenter, the cost of a team is its weighted spread around its weighted mean. Take "
                  "the cheapest way to draw teams, and record the weighted mean of each team: the course book "
                  "shows that these means are distributed as the barycenter.",
        "mm_two": "With two distributions and weights 1 minus t and t, the team cost is t times the quantity 1 "
                  "minus t, times the squared distance between the two points. So the best teams are the optimal "
                  "pairs, and their weighted means are McCann's points at time t. For the running example at time"
                  " one half: a Gaussian with mean 2 and width 1.5.",
        "mm_link": "So the motion of part 1 is also an average: at time t, a weighted barycenter of the start "
                   "and the end.",
    }),
    ("S35_Summary", {
        "sum_1": "Let's sum up the lecture.",
        "sum_2": "Moving mass: particles follow a velocity field, and the density obeys the continuity equation. "
                 "Many velocity fields move the density the same way; the cheapest has no swirl.",
        "sum_3": "Benamou-Brenier: W two squared is the least action, reached by McCann's straight lines at "
                 "constant speed. The problem is convex in density and momentum, and its dual gives the "
                 "Kantorovich potentials.",
        "sum_4": "Flow matching: interpolate noise-data pairs, average the segment velocities given the "
                 "position, and learn that average by least squares. Diffusion models learn the same field "
                 "through the score, by Tweedie's identity.",
        "sum_5": "The cost chain: W two squared, at most the cost of the flow map, at most the action, at most "
                 "the cost of the pairs.",
        "sum_6": "The flow map is optimal on a line, for Gaussians with commuting covariances, and with the "
                 "optimal coupling. Not in general: straight is not optimal, and round Gaussian noise is not "
                 "enough.",
        "sum_next": "Next lecture: entropic optimal transport, and Sinkhorn's algorithm, which computes the soft "
                    "pairing of the Schrödinger bridge. Thank you for watching.",
    }),
]

NARRATION = {k: v for _, beats in SCENES for k, v in beats.items()}
assert len(NARRATION) == sum(len(b) for _, b in SCENES), "two beats share a key"
SCENE_ORDER = [name for name, _ in SCENES]

# Respellings for the speech engine only (the subtitles keep the original). Longest keys are applied first.
# Add one every time the speech check (tools/asr_check.py) or your own listening finds a wrong reading.
TTS_FIX = {
    "Benamou-Brenier": "Benamoo Brenyay",
    "Benamou and Brenier": "Benamoo and Brenyay",
    "Brenier's": "Brenyay's",
    "Douglas-Rachford": "Douglas Rashford",
    "Schrödinger": "Shrohdinger",
    "Laguerre": "Lagair",
    "barycenter": "barry-center",
    "barycenters": "barry-centers",
    "Wasserstein": "Vasser-stine",
    "Poisson": "Pwasson",
    "Euler": "Oiler",
    "GANs": "gans",
    "Lecture 6": "Lecture six",
    "in 1931": "in nineteen thirty-one",
    "the year 2000": "the year two thousand",
    "W two squared": "double-you two squared",
    "E of": "ee of",
    "from a to b": "from eh to bee",
    "in at a,": "in at eh,",
    "out at b.": "out at bee.",
    "phi": "fye",
    "rho": "row",
    "v t of": "vee tee of",
    "T t": "tee tee",
    "T of": "tee of",
    "X t": "ex tee",
    "x of t": "ex of tee",
    "4 t": "4 tee",
    "16 t": "16 tee",
    "2 t x": "2 tee ex",
    "t x,": "tee ex,",
    "4 plus 2 x": "4 plus 2 ex",
    "4 minus 2 x": "4 minus 2 ex",
    "8 x": "8 ex",
    "A x plus b": "eh ex plus bee",
    "A times x": "eh times ex",
    "A, times": "eh, times",
    "A inverse": "eh inverse",
    "where A is": "where eh is",
    "when A is": "when eh is",
    "when b is": "when bee is",
    "mu": "mew",
    "mu t": "mew tee",
    "m equals": "em equals",
    "of m,": "of em,",
    "m squared": "em squared",
    "v theta": "vee theta",
    "v minus": "vee minus",
    "rho v": "row vee",
    "the same v": "the same vee",
    "following v,": "following vee,",
    "then v moves": "then vee moves",
    "for v t": "for vee tee",
    "v t is": "vee tee is",
    "v t itself": "vee tee itself",
    "v t from": "vee tee from",
    "sigma t": "sigma tee",
    "z widths": "zee widths",
    "times z": "times zee",
    "over z": "over zee",
    "Since z": "Since zee",
    "2 z": "2 zee",
    "equal to 0.3": "equal to zero point three",
    "equals z": "equals zee",
    "denoiser equals z": "denoiser equals zee",
    "at z.": "at zee.",
    "minus z": "minus zee",
    "value w": "value double-you",
    "at w is w": "at double-you is double-you",
    "over w": "over double-you",
    "signal W": "signal double-you",
    "Z equals W": "Zee equals double-you",
    "of W given Z": "of double-you given zee",
    "h of": "aitch of",
    "function h": "function aitch",
}

LETTER = {c: n for c, n in zip("bcdefghjklmnopqrstuvwxyz", "bee see dee ee eff gee aitch jay kay el em en oh pee "
                                                             "queue ar ess tee you vee double-you ex why zee".split())}
LETTER.update({c.upper(): n for c, n in LETTER.items()})

_ONES = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven",
         "twelve", "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen"]
_TENS = ["", "", "twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"]


def int_words(n: int) -> str:
    if n < 20:
        return _ONES[n]
    if n < 100:
        return _TENS[n // 10] + ("" if n % 10 == 0 else "-" + _ONES[n % 10])
    if n < 1000:
        rest = n % 100
        return _ONES[n // 100] + " hundred" + ("" if rest == 0 else " " + int_words(rest))
    if n < 1_000_000:
        rest = n % 1000
        return int_words(n // 1000) + " thousand" + ("" if rest == 0 else " " + int_words(rest))
    rest = n % 1_000_000
    return int_words(n // 1_000_000) + " million" + ("" if rest == 0 else " " + int_words(rest))


def number_words(tok: str) -> str:
    tok = tok.replace(",", "")
    if "." in tok:
        whole, frac = tok.split(".")
        return int_words(int(whole or 0)) + " point " + " ".join(_ONES[int(c)] for c in frac)
    return int_words(int(tok))


def tts_text(text: str) -> str:
    for k in sorted(TTS_FIX, key=len, reverse=True):
        text = re.sub(r"(?<![A-Za-z])" + re.escape(k) + r"(?![A-Za-z])", TTS_FIX[k], text)
    # any letter standing alone is a symbol: say its name ("a", "A" and "I" are words; TTS_FIX handles matrix A)
    text = re.sub(r"(?<![A-Za-z'])([B-HJ-Zb-z])(?![A-Za-z'])", lambda m: LETTER[m.group(1)], text)
    text = text.replace("%", " percent")
    text = re.sub(r"\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+\.\d+|\d+", lambda m: number_words(m.group(0)), text)
    return text


if __name__ == "__main__":
    import sys
    words = sum(len(v.split()) for v in NARRATION.values())
    print(f"{len(SCENES)} scenes, {len(NARRATION)} beats, {words} words (~{words / 150:.0f} min at 150 words/min)")
    for name, beats in SCENES:
        w = sum(len(v.split()) for v in beats.values())
        if len(sys.argv) == 1:
            print(f"  {name:22s} {len(beats):3d} beats {w:5d} words  ~{w / 150:4.1f} min")
    for k, v in NARRATION.items():
        if len(sys.argv) > 1 and sys.argv[1] in k:
            print(k, "->", tts_text(v))
