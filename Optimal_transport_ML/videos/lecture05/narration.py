"""
The voice-over script of the Lecture 5 film (sliced optimal transport): one entry per beat, grouped by scene,
in film order. THIS FILE IS THE FILM. Part 1 is S00 to S14, part 2 is S15 to S27 (scenes_part1.txt and
scenes_part2.txt).

A beat is one idea: one to three short spoken sentences plus the picture that goes with them. The scenes call
self.say(key); make_voice.py speaks every line; make_srt.py turns the same lines into subtitles.
Each line is written as it should read in the subtitles. tts_text() rewrites it for the speech engine:
TTS_FIX respellings first, then single letters into their names, then numbers into words.
Every number here is computed in data/compute.py (data/l5.json).
"""

import re

SCENES = [
    # ================================================================== PART 1: the idea and the distance
    ("S00_Intro", {
        "intro_hello": "This film explains Lecture 5 of the course Optimal Transport for Machine Learning: sliced "
                       "optimal transport. Only school mathematics is assumed. What we need from the earlier "
                       "lectures is recalled, with pictures, where it is first needed.",
        "intro_source": "It follows the lecture notes, the slides and the exercise sheet of the lecturer, Kimia "
                        "Nadjahi. For a few results that the notes only cite, it uses the course book on optimal "
                        "transport for machine learning.",
        "intro_problem": "Optimal transport measures how far apart two clouds of points are: it is the least cost of "
                         "moving one cloud onto the other. Machine learning would like to use this distance "
                         "everywhere, for example to train networks that generate images.",
        "intro_obstacle": "But computing it exactly is slow when the clouds have many points. And when the points "
                          "have many coordinates, estimating it from samples, that is from random draws of the data, "
                          "needs enormous amounts of data.",
        "intro_idea": "On a line, it is easy: sort both lists and match them in order. The idea of this lecture is "
                      "to look at the clouds along many lines, solve each easy problem by sorting, and average. This "
                      "gives the sliced Wasserstein distance, Wasserstein being the usual name of the transport "
                      "distance.",
        "intro_question": "The questions of the lecture: is this average a genuine distance? How does it compare "
                          "with the exact one? How do we compute it, and why does it need so few samples?",
        "intro_parts": "The film has two parts. Part 1: the idea and the distance. Part 2: how it compares with the "
                       "exact distance, how to compute it, why it needs so few samples, and what it is used for.",
        "intro_plan1": "Here is the plan of part 1. Chapter 1: why exact transport is too costly. Chapter 2: on "
                       "the line, transport is a sort. Chapter 3: slicing a distribution. Chapter 4: the sliced "
                       "Wasserstein distance. Chapter 5: why it is a distance.",
    }),
    # ------------------------------------------------------------------ chapter 1: why slice
    ("S01_Loss", {
        "why_title": "Chapter 1: why slice? The price of exact transport.",
        "why_cloud": "First, what do we compare? Here is a cloud of 4 points in the plane, each carrying the same "
                     "weight, one quarter. Such a cloud is a distribution: a way of spreading a total mass of 1. "
                     "We call it mu, in orange. A second cloud, nu, is in blue.",
        "why_plan": "To move mu onto nu, a plan says where each piece of mass goes. When all the weights are equal, "
                    "a classical fact of the earlier lectures says that a best plan simply pairs each orange point "
                    "with one blue point: a matching. Its cost is the average of the squared lengths of the arrows.",
        "why_w2": "The smallest cost over all plans is written W 2 squared: here, 10.44. Its square root, W 2, is "
                  "the Wasserstein distance. The 2 after W is a label; squared is the power. With the p-th power of "
                  "the length instead of the square, for a number p at least 1, the smallest cost is W p to the "
                  "power p, and its p-th root, W p, is a distance too. These are the distances of the earlier "
                  "lectures. We call them the exact distances.",
        "why_dims": "Here the points live in the plane: each has 2 coordinates. In machine learning a point can "
                    "have thousands. An image of 32 by 32 pixels, with 3 colours each, is a list of 3072 numbers. "
                    "We write d for the number of coordinates, the dimension.",
        "why_gen": "Why would machine learning need this distance? Take a generative model. A neural network, a "
                   "function with many adjustable numbers called parameters, turns random noise into new samples, "
                   "for example images.",
        "why_loss": "Training means making the cloud of generated samples look like the cloud of real data. So we "
                    "need a number that says how far apart the two clouds are, and we lower it by changing the "
                    "parameters. This number is called the loss. Transport gives such a number. The slides cite two "
                    "famous models built this way, whose details we will not need: Wasserstein GANs, short for "
                    "generative adversarial networks, and Wasserstein auto-encoders.",
        "why_step": "At every training step, we generate a batch of, say, 256 samples, take 256 real ones, and "
                    "compute the distance between the two clouds. Then we adjust the parameters, and start again, "
                    "tens of thousands of times.",
    }),
    ("S02_Cost", {
        "cost_all": "How expensive is one evaluation? Trying every matching is hopeless: there are 24 of them for 4 "
                    "points, and for 256 points, a number with 507 digits.",
        "cost_lp": "For clouds of n points, a plan may in general split the mass of a point, which is needed when "
                   "the weights differ. The plan is a table with n rows and n columns: the entry in row i and column "
                   "j is the mass sent from orange point i to blue point j. Each row adds up to the weight of its "
                   "orange point, and each column to the weight of its blue point. The cost adds up each mass times "
                   "the squared length of its route. Finding the cheapest table is a linear program, a kind of "
                   "problem that computers solve exactly, here with n squared unknowns. With equal weights, the "
                   "cheapest table is still a matching.",
        "cost_n3": "But its computing time grows like n cubed. For a batch of 256 points, that is of the order of 17 "
                   "million operations, at every single step. The slides conclude that standard transport is too "
                   "costly for machine learning.",
        "cost_mem": "Memory is a problem too: the cost between every point of one cloud and every point of the other "
                    "must be stored, a table of n squared numbers. For a whole dataset of 100 thousand points, that "
                    "is 10 billion numbers: about 40 gigabytes, at 4 bytes per number.",
        "cost_samples": "There is a second problem. Think of mass as probability: the data come from an unknown "
                        "distribution, the true one, and our cloud is n random draws from it, called samples. So we "
                        "compute the distance between two finite clouds of samples, and hope that it is close to the "
                        "distance between the true distributions.",
        "cost_curse": "The slides quote a classical result of Dudley, from 1969. For distributions in a bounded "
                      "region of dimension d, the error of this estimate shrinks like 1 over the d-th root of n. "
                      "Strictly, Dudley proved it for W 1 when d is at least 3; later work extends it to W p when d "
                      "is larger than 2 p.",
        "cost_meaning": "The plot shows 1 over the d-th root of n against n, on logarithmic scales, where each step "
                        "along an axis multiplies by 10. On such scales, 1 over the d-th root of n is a straight "
                        "line of slope minus 1 over d: the higher the dimension, the flatter the line. To halve the "
                        "error, you must multiply the number of samples by 2 to the power d. That is 1024 in "
                        "dimension 10, and about a million billion in dimension 50. This is the curse of "
                        "dimensionality.",
        "cost_why": "The reason: n points cannot fill a region of many dimensions. Spread 16 points evenly. On a "
                    "segment of length 1, neighbours are one sixteenth apart. In a square, one quarter apart. In a "
                    "cube, about 0.4 apart. In general, the spacing is 1 over the d-th root of n. Now take two "
                    "samples of n points from the same distribution. The true distance is 0, but the two samples sit "
                    "about one spacing apart, so the computed distance is off by about that much.",
    }),
    ("S03_Idea", {
        "idea_two": "So exact transport is slow, and it needs huge samples. The slides list two ways out. One is to "
                    "smooth the problem, called entropic regularisation: it is the subject of lecture 7. The other "
                    "is slicing, the subject of this lecture.",
        "idea_line": "Slicing starts from the one case where transport is easy: points on a line. There, as "
                     "chapter 2 shows, the best plan is found by sorting.",
        "idea_step1": "Step 1: choose a direction, and replace every point by its coordinate along that direction. "
                      "Both clouds become lists of numbers on a line.",
        "idea_step2": "Step 2: solve transport between the two lists, by sorting them.",
        "idea_step3": "Step 3: repeat for many directions, and average the costs. One direction sees only a shadow "
                      "of the clouds. All directions together, as we will prove, see everything.",
        "idea_promise": "The result is cheap: per direction, about d times n operations to project, and n log n to "
                        "sort, instead of n cubed in total. And, as part 2 shows, its error from samples shrinks at "
                        "the same speed in every dimension.",
        "why_recap": "Recap of chapter 1. Transport compares a model with data. Done exactly, it costs about n cubed "
                     "operations per evaluation, and from samples its error shrinks like 1 over the d-th root of n. "
                     "Slicing replaces it by many problems on a line, each solved by sorting.",
    }),
    # ------------------------------------------------------------------ chapter 2: the line
    ("S04_Line", {
        "line_title": "Chapter 2: on the line, transport is a sort.",
        "line_setup": "Take 4 orange points on a line, at 0, 3, 5 and 6, and 4 blue points, at 1, 2, 4 and 9. "
                      "Each point carries a weight of one quarter.",
        "line_rule": "The rule: sort both lists, then match the smallest with the smallest, the second with the "
                     "second, and so on. Here, 0 goes to 1, 3 goes to 2, 5 goes to 4, and 6 goes to 9.",
        "line_cost": "The squared lengths of the arrows are 1, 1, 1 and 9. Their average is 3. So W 2 squared is "
                     "3.",
        "line_check": "Is that really the best? There are 24 ways to pair 4 points with 4 points. The bars show all "
                      "their costs, sorted from the cheapest to the most expensive. The sorted matching is the "
                      "cheapest, at 3. The worst, the reversed matching, costs 29.",
        "line_note": "Notice that 3 goes to 2, to its left. Sorting does not mean that every point moves to the "
                     "right.",
        "line_why": "Why does sorting win? Look at two arrows that cross: the smaller orange point goes to the "
                    "larger blue point, and the larger orange point to the smaller blue point. For example, 0 goes "
                    "to 4, and 3 goes to 1. In total, not on average, that costs 16 plus 4, which is 20.",
        "line_uncross": "Uncross them: 0 goes to 1, and 3 goes to 4. In total, that costs 1 plus 1, which is 2. In "
                        "general, expanding the squares shows that the crossed pair costs more by exactly 2 times "
                        "the gap between the orange points, times the gap between the blue points: here 2 times 3 "
                        "times 3, which is 18.",
        "line_conclude": "So a matching with a crossing can always be improved. The best matching has no crossing, "
                         "and the only matching without crossings is the sorted one. A similar argument, from the "
                         "earlier lectures of the course, works for any power p larger than 1. For p equal to 1, the "
                         "sorted matching is still a best one, though possibly not the only one.",
        "line_cdf": "The same rule works for a distribution spread continuously along the line, like a bell curve, "
                    "as the earlier lectures showed. The rank of a position s becomes the fraction of the mass to "
                    "its left, written F of s: the cumulative distribution function. Matching by rank sends the "
                    "point where F reaches one quarter to the point where G, the same function for the other "
                    "distribution, reaches one quarter, and so on, for every fraction.",
        "line_fast": "Sorting n numbers takes about n times log n steps, a classical fact of computer science, with "
                     "the logarithm in base 2. For 256 numbers, that is about 2 thousand comparisons, against 17 "
                     "million operations for a general transport problem.",
        "line_2d": "Can we sort in the plane? Take two orange points, at (0, 0) and (1, 3), and two blue points, at "
                   "(1, 0) and (0, 3). Sorting both clouds by their first coordinate matches (0, 0) with (0, 3), and "
                   "(1, 3) with (1, 0), at an average cost of 9. But the straight matching costs only 1.",
        "line_2d_lesson": "Sorting by the second coordinate happens to work here. But turn the picture a quarter "
                          "turn, and sorting by the second coordinate fails in the same way. In the plane, the best "
                          "matching cannot be read from sorting along an axis: it is a genuine transport problem. We "
                          "will meet this pair again in exercise 2 of the sheet.",
        "line_recap": "Recap of chapter 2. On a line, sort both lists and match by rank: this is the best plan, "
                      "found in about n log n steps. For a continuous distribution, the rank is the fraction of mass "
                      "to the left. In two or more dimensions, there is no such shortcut.",
    }),
    # ------------------------------------------------------------------ chapter 3: slicing
    ("S05_Project", {
        "sl_title": "Chapter 3: slicing a distribution.",
        "sl_dir": "A direction is an arrow of length 1, written theta. In the plane, it is given by an angle phi: "
                  "theta has coordinates cos phi and sin phi. All the directions together form the circle of "
                  "radius 1.",
        "sl_dot": "To project a point x onto the line of theta, take the dot product: multiply the coordinates "
                  "pairwise, and add. The result, written theta comma x between angle brackets, is the coordinate "
                  "of x along the line: where its shadow falls.",
        "sl_dot_ex": "Example: theta is the arrow with coordinates three fifths and four fifths, which has length 1. "
                     "The point (2, 1) has coordinate three fifths times 2, plus four fifths times 1, which is 2. "
                     "The point (1, 3) has coordinate 3, and the origin has coordinate 0.",
        "sl_dot_geo": "Geometrically, drop a perpendicular from x to the line: the dot product is the position of "
                      "its foot, measured from the origin. The notes call this map the slicing operator, written p "
                      "sub theta, where this p stands for projection, not for the power.",
        "sl_dims": "In d dimensions it is the same: d products, added up. A direction is then a point of the "
                   "sphere of radius 1, in d dimensions.",
    }),
    ("S06_Slice", {
        "sl_cloud": "Now slice a whole cloud, which we call mu. Take three points with weight one third each: (0, "
                    "0), (2, 1) and (1, 3). Along the same theta, with coordinates three fifths and four fifths, "
                    "they land at 0, 2 and 3. The slice of the cloud is the distribution on the line with weight one "
                    "third at 0, at 2, and at 3.",
        "sl_weights": "So each point carries its weight to its coordinate. If two points land at the same place, "
                      "their weights add up. Take the direction pointing down and to the right, with coordinates 1 "
                      "over root 5 and minus 2 over root 5, perpendicular to the segment from the first point to the "
                      "second: both land at 0, and the third lands at minus root 5, about minus 2.24. That slice has "
                      "weight two thirds at 0, and one third at minus 2.24.",
        "sl_push": "The notes write this slice as the push-forward of mu by p sub theta: push every piece of mass of "
                   "mu through the map p sub theta. Following the slides, we abbreviate it as mu theta. It is a "
                   "distribution on the line.",
        "sl_random": "There is a second way to say it. If a random point, written capital X, is drawn from mu, then "
                     "its coordinate along theta is a random number, and the slice is the distribution of that "
                     "number.",
        "sl_change": "This gives a useful rule, formula 1 of the notes. Averaging a function over a distribution "
                     "means weighting each value by the mass at the place where it is taken. To average a function g "
                     "over the slice, average g of the coordinate over the original distribution. With g of s equal "
                     "to s, and because the coordinate of an average is the average of the coordinates, it says: the "
                     "mean of the slice is the coordinate of the mean.",
        "sl_mean_ex": "Check on our three points. Their mean is the point with coordinates 1 and four thirds. Its "
                      "coordinate along theta is three fifths, plus four fifths times four thirds, which is five "
                      "thirds. And the mean of 0, 2 and 3 is indeed five thirds.",
    }),
    ("S07_Radon", {
        "sl_gauss": "Slices of a Gaussian. Recall two measures of spread. The variance of a distribution on the line "
                    "is the average squared distance to its mean, and the standard deviation is the square root of "
                    "the variance. When mass is spread continuously, its density says how much mass lies near each "
                    "point, per unit of length, or of area in the plane. On the line, the density of a Gaussian is "
                    "the bell curve, given by its mean and its standard deviation. In the plane, a Gaussian cloud is "
                    "a blob whose density has elliptic contour lines: its spread can differ from one direction to "
                    "another.",
        "sl_gauss_slice": "Every slice of a Gaussian is a Gaussian on the line, a fact we take from the notes, "
                          "centred at the coordinate of the mean. Take a blob with standard deviation 2 along the "
                          "first axis and 1 along the second, the two coordinates varying independently. The "
                          "coordinate along the direction at angle phi is cos phi times the first, plus sin phi "
                          "times the second. Multiplying a number by cos phi multiplies its variance by cos squared "
                          "phi, and a rule of probability that we take as given says that for parts that vary "
                          "independently, variances add. So the slice has variance 4 cos squared phi plus sin "
                          "squared phi: standard deviation 2 along the first axis, 1 along the second, and about "
                          "1.58 at 45 degrees.",
        "sl_density": "Slices of a density. When the mass is spread continuously, the slice has a density too: at "
                      "the point with coordinate s, it collects the mass near the line perpendicular to theta "
                      "through that point. For a disk of radius R with its mass spread evenly, the density of the "
                      "slice is proportional to the length of the chord at s: by Pythagoras, twice the square root "
                      "of the difference, R squared minus s squared. So the slice density is a half ellipse, the "
                      "same in every direction.",
        "sl_radon": "The family of all the slices, one per direction, is called the Radon transform. It is the "
                    "mathematics of the CT scanner, shown on slide 8: X-rays measure the total density along many "
                    "lines through the body, and the scanner rebuilds the body from these slices.",
        "sl_radon_claim": "This suggests a fact that we will prove in chapter 5: the slices in all directions, "
                          "together, determine the distribution.",
        "sl_shift": "Two more rules. Translate a cloud by a vector z: every slice is translated by the number "
                    "theta comma z, the coordinate of z.",
        "sl_stretch": "And the length of the direction matters: using 2 times theta instead of theta stretches the "
                      "slice by a factor 2. So, to measure all slices on a common scale, directions have length 1. "
                      "Chapter 4 comes back to this.",
        "sl_recap": "Recap of chapter 3. A direction theta is an arrow of length 1. The coordinate along it is a "
                    "dot product. The slice mu theta carries each piece of mass to its coordinate. The mean of the "
                    "slice is the coordinate of the mean. Slices of Gaussians are Gaussians, and all the slices "
                    "together form the Radon transform.",
    }),
    # ------------------------------------------------------------------ chapter 4: the definition
    ("S08_Define", {
        "sw_title": "Chapter 4: the sliced Wasserstein distance.",
        "sw_idea": "Now compare two distributions, mu and nu. Pick a direction theta, slice both, and compute the "
                   "transport cost between the two slices, on the line, by matching ranks: for clouds of points, by "
                   "sorting. This cost depends on the direction.",
        "sw_avg": "Then average this cost over all directions. With the p-th power of the length of each move as the "
                  "cost, the slice cost is W p to the power p between the two slices. Its average over directions is "
                  "SW p to the power p, and its p-th root, SW p, is the sliced Wasserstein distance.",
        "sw_formula": "In symbols: SW p of mu and nu, to the power p, is the average, over a random direction theta, "
                      "of W p to the power p between the two slices: the power is taken first, then the average. "
                      "This is definition 2 of the notes, due to Rabin and co-authors.",
        "sw_uniform": "Random how? Uniformly on the sphere. In the plane, this means: draw the angle phi uniformly "
                      "between 0 and 360 degrees. The average over directions is then the average over the angle. "
                      "For a quantity that depends on the angle, that average is the area under its graph divided by "
                      "the width of the range: the value that the average over many equally spaced angles "
                      "approaches.",
        "sw_sphere3": "In three dimensions, uniform means that every patch of the sphere gets a probability "
                      "proportional to its area. It treats all directions alike: rotating the sphere does not "
                      "change it.",
        "sw_clouds": "For two clouds of n points, each slice cost is a sort: sort both lists of coordinates, and "
                     "average the p-th powers of the gaps between points of the same rank. Then average over "
                     "directions.",
    }),
    ("S09_Cross", {
        "cr_setup": "Let us compute it on a small example, which will follow us through the film: the cross. Mu "
                    "puts weight one half at (minus 1, 0) and at (1, 0). Nu puts weight one half at (0, minus 1) "
                    "and at (0, 1).",
        "cr_w2": "First, the exact distance. Every orange point is at distance root 2 from every blue point, so "
                 "every plan costs 2. W 2 squared is 2, and W 2 is about 1.41.",
        "cr_slice": "Now take the direction at angle phi. The orange points land at minus cos phi and plus cos "
                    "phi. The blue points land at minus sin phi and plus sin phi.",
        "cr_sort": "Sort and match: the lower orange point goes with the lower blue one, the upper with the upper. "
                   "Each pair is apart by the gap between the absolute value of cos phi and the absolute value of "
                   "sin phi.",
        "cr_cost": "So the slice costs that gap, squared. Expand the square: cos squared plus sin squared is 1, and "
                   "twice the product of the absolute values of cos phi and sin phi is the absolute value of sin 2 "
                   "phi. So the slice cost is 1 minus the absolute value of sin 2 phi.",
        "cr_angle": "At 25 degrees, for example, it is 0.23. Along the axes, it is 1: one slice keeps its two "
                    "points apart, while the other collapses to the middle. At 45 degrees, it is 0: the two slices "
                    "are the same.",
        "cr_profile": "Here is this slice cost for every direction, plotted upwards against the angle, from 0 to 360 "
                      "degrees. This profile reaches 1 on the axes, and touches zero at 45, 135, 225 and 315 "
                      "degrees.",
        "cr_average": "To average it, look at the absolute value of sin 2 phi. Over a full turn it repeats the same "
                      "hump 4 times, each spanning 90 degrees, and each hump is the hump of the sine from 0 to 180 "
                      "degrees, squeezed sideways, which does not change its average. In radians, that hump has "
                      "width pi and area 2, a fact from calculus that we take as given. So its average is 2 over pi, "
                      "about 0.64. So SW 2 squared is 1 minus 0.64, about 0.36, and SW 2 is about 0.60. Compare with "
                      "W 2 squared, which is 2.",
        "cr_own": "Notice that each direction has its own matching. At 10 degrees, the orange point at minus 1 has "
                  "the lower coordinate, so it is matched with (0, minus 1). At 100 degrees, it has the higher "
                  "coordinate, and it is matched with (0, 1). So SW is an average of the costs of different "
                  "matchings, not the cost of one plan.",
    }),
    ("S10_Sphere", {
        "sp_why": "Why average over directions of length 1 only, and not over all vectors? A vector r times theta, "
                  "with r larger than 0, defines the same line as theta. Projecting onto it stretches the slice by "
                  "r, and multiplies the cost by r to the power p.",
        "sp_diverge": "So all the vectors along one line carry the same information, only rescaled. Averaging over "
                      "vectors of every length would count each direction many times over, with ever larger costs. "
                      "And the whole space has infinite volume, so there is no uniform way to pick a vector in it. "
                      "Keeping one vector of length 1 per direction removes this redundancy. This is remark 2 of the "
                      "notes.",
        "sp_dim1": "Now four simple cases: dimension 1, single points, translations, and high dimension. In "
                   "dimension 1, there are only two directions, plus 1 and minus 1, and the slice along minus 1 is a "
                   "mirror image, which costs the same. So on the line, SW equals W.",
        "sp_dirac": "Two distributions, each putting all its mass at a single point: x for the first, y for the "
                    "second. Call z the arrow x minus y. Their slices are single points too, apart by the coordinate "
                    "of z along theta. So SW 2 squared is the average, over directions, of the square of that "
                    "coordinate.",
        "sp_avg": "What is this average? In the plane, take z of length 1 along the first axis: the coordinate is "
                  "cos phi, and the average of cos squared over a full turn is one half. In d dimensions, take z "
                  "along the first axis: its coordinate along theta is the first coordinate of theta. The d "
                  "coordinates of a random direction play symmetric roles, and their squares add up to 1. So each "
                  "squared coordinate has average 1 over d.",
        "sp_avg_rot": "By rotating, the same holds along any fixed arrow of length 1. And scaling the arrow by a "
                      "factor scales the squares by the square of that factor: for every vector z, the average of "
                      "the squared coordinate of z along theta is the squared length of z divided by d. Remember "
                      "this fact: it comes back again and again.",
        "sp_result": "So SW 2 between two single points is their distance divided by root d, while W 2 is their "
                     "distance.",
        "sp_shift": "The same holds when a whole cloud is translated by a vector z. Each slice is translated by the "
                    "coordinate of z. On the line, a shift keeps the order, so the sorted matching moves every point "
                    "by the same amount. So SW 2 is the length of z divided by root d.",
        "sp_numbers": "In dimension 100, a translation of length 1 has W 2 equal to 1, as part 2 will show. But SW 2 "
                      "is only 0.1. The reason: most random directions are nearly perpendicular to the shift. In "
                      "dimension 2, only 13 percent of directions give the shift a coordinate between minus 0.2 and "
                      "0.2. In dimension 100, 95 percent do.",
        "sw_recap": "Recap of chapter 4. SW p averages the slice costs, W p to the power p, over uniform directions, "
                    "then takes the p-th root. Directions have length 1, because longer vectors only rescale. On the "
                    "cross, SW 2 squared is 1 minus the fraction 2 over pi, about 0.36, against 2 for W 2 squared. "
                    "For a translation by z, SW 2 is the length of z over root d.",
    }),
    # ------------------------------------------------------------------ chapter 5: a distance
    ("S11_Metric", {
        "me_title": "Chapter 5: SW is a distance.",
        "me_why": "Why does it matter? A distance lets us say that two things are close. If SW could be zero "
                  "between two different distributions, a generative model could reach zero loss without "
                  "reproducing the data.",
        "me_axioms": "A distance must obey four rules. It is never negative. It is symmetric: from mu to nu as from "
                     "nu to mu. It obeys the triangle inequality: a detour through a third distribution, xi, is "
                     "never shorter. And it is zero between equal distributions, and only between them. Theorem 1 of "
                     "the notes states that SW p obeys all four.",
        "me_easy": "The first two are immediate: an average of costs that are never negative is never negative, and "
                   "each slice cost is symmetric. And a distribution compared with itself has equal slices, so SW p "
                   "from mu to mu is zero.",
        "me_tri": "The triangle inequality takes two steps. Step 1, in each direction: the slices of mu, xi and nu "
                  "are distributions on the line, and W p, the p-th root of the cost, obeys the triangle inequality, "
                  "from the earlier lectures. Call W p between two slices the slice distance. So along theta, the "
                  "slice distance from mu to nu is at most the slice distance from mu to xi, plus the one from xi to "
                  "nu.",
        "me_mink": "Step 2, over directions. SW p is the p-th root of the average of the p-th power of the slice "
                   "distance: a kind of average size of the slice distance, over directions. For p equal to 2, it is "
                   "the root mean square: the square root of the average of the squares. Seen as a function of the "
                   "direction, a larger function has a larger average size, so SW p from mu to nu is at most the "
                   "average size of the sum of the two other slice distances. And Minkowski's inequality says that "
                   "the average size of a sum is at most the sum of the average sizes. Together: SW p from mu to nu "
                   "is at most SW p from mu to xi, plus SW p from xi to nu.",
        "me_why2": "Why, for p equal to 2? List the values of a function at many directions: they are the "
                   "coordinates of one long arrow, and the root mean square is its length, up to a fixed factor. The "
                   "values of a sum of two functions form the sum of the two arrows. And the length of a sum of "
                   "arrows is at most the sum of their lengths: the ordinary triangle inequality.",
        "me_tri_ex": "A check with three single points in the plane: at (1, 0), at (0, 1), and at (minus 1, 0). "
                     "Recall from chapter 4: between two single points, SW 2 is their distance divided by root d, "
                     "here root 2. From (1, 0) to (minus 1, 0), the distance is 2, so SW 2 is root 2, about 1.41. "
                     "Through (0, 1), each leg has distance root 2, so SW 2 is 1, and the detour is 2. Indeed, 1.41 "
                     "is at most 2.",
        "me_note": "A note for readers of the notes: in the written proof, the second line has an equals sign. It "
                   "should be an inequality, because step 1 only gives an upper bound. The conclusion is unchanged.",
    }),
    ("S12_Separation", {
        "se_goal": "The fourth rule is the deep one. If SW p of mu and nu is zero, must mu equal nu?",
        "se_ae": "If the average of the slice costs is zero, then the slice cost is zero for almost every direction: "
                 "a cost that is never negative and averages to zero can only be positive on a set of directions of "
                 "total probability zero. And the slice cost changes continuously with the direction, a fact we take "
                 "from the notes. If it were positive for one direction, it would stay positive for all nearby "
                 "directions, a set of positive probability. So it is zero for every direction.",
        "se_equal": "And W p on the line is a distance, so a zero slice cost means equal slices: every slice of mu "
                    "equals the corresponding slice of nu. Does that force mu to equal nu? We need a tool: the "
                    "Fourier transform.",
        "se_fourier": "Start on the line. For a frequency omega, average the waves cos of 2 pi omega s, and sin of 2 "
                      "pi omega s, over the distribution. These two numbers, for every frequency, form its Fourier "
                      "transform. In the plane, a flat wave runs along a frequency vector: its value at x is cos of "
                      "2 pi times the dot product of the frequency vector with x, and its stripes are perpendicular "
                      "to the frequency vector. Averaging this wave, and the matching sine wave, over the "
                      "distribution gives its Fourier transform at that frequency vector.",
        "se_inject": "A classical theorem: the Fourier transform determines the distribution. Two distributions "
                     "with the same Fourier transform at every frequency are equal. It works like a fingerprint.",
        "se_slice_id": "Now the key identity. The wave of the slice at frequency omega is cos of 2 pi omega s. Read "
                       "at the coordinate s equal to theta comma x, it is the cosine of 2 pi times omega times that "
                       "coordinate. And omega times the coordinate is the dot product of the vector omega times "
                       "theta with x. So it is the flat wave with frequency vector omega times theta, and the same "
                       "holds for the sine. By formula 1 of chapter 3, averaging over the slice is averaging over "
                       "mu. So the Fourier transform of the slice at omega equals the Fourier transform of mu at the "
                       "frequency vector omega times theta.",
        "se_fill": "So the slice along theta reveals the fingerprint of mu on one line through the origin of the "
                   "space of frequency vectors. Every frequency vector lies on such a line: the line of its own "
                   "direction. So all the slices together reveal the whole fingerprint.",
        "se_conclude": "Therefore, if all the slices of mu and nu agree, their fingerprints agree everywhere, and "
                       "mu equals nu. SW p is a distance. This is also known as the Cramér-Wold theorem: a "
                       "distribution is determined by all its projections on lines.",
    }),
    ("S13_CramerWold", {
        "cw_trap": "But all directions are needed: a few fixed directions are not enough. Here are two "
                   "distributions on the corners of a square. Mu puts weight one half at (0, 0) and at (1, 1): one "
                   "diagonal. Nu puts weight one half at (1, 0) and at (0, 1): the other diagonal.",
        "cw_axes": "Along the first axis, both slices put one half at 0 and one half at 1. Along the second axis, "
                   "the same. Both axes see exactly the same thing.",
        "cw_diag": "Along the direction of mu's diagonal, from (0, 0) to (1, 1), the slices differ: mu gives two "
                   "points, at 0 and at 1.41, while both points of nu land at 0.71.",
        "cw_profile": "This pair is the cross, turned by 45 degrees, shrunk by root 2 and shifted, so every squared "
                      "length is halved. Along the angle phi, the orange points land at 0 and at cos phi plus sin "
                      "phi, the blue points at cos phi and at sin phi. Sorting and matching, both gaps equal the "
                      "smaller of the absolute values of cos phi and sin phi, so the slice cost is the smaller of "
                      "cos squared and sin squared: it vanishes only on the axes, where the two diagonals cast the "
                      "same shadow. SW 2 squared is half of 0.36, about 0.18, which is one half minus the fraction 1 "
                      "over pi, while W 2 squared is half of 2, which is 1.",
        "cw_lesson": "So a computation that used only the two axes would declare mu equal to nu. And for any fixed, "
                     "finite set of directions, a similar pair can be built, a fact we take from the notes. With "
                     "such a set, we only get a pseudo-distance: it can vanish between different distributions.",
        "cw_random": "Part 2 will compute SW with random directions: finitely many too, but drawn after the two "
                     "distributions are fixed, independently of them, and drawn again each time SW is computed. For "
                     "two different distributions in a bounded region, a classical result, beyond this course, shows "
                     "that the blind directions, where the slices agree, have probability zero. So random directions "
                     "see the difference, with probability 1. What fails is fixing the directions first: a pair can "
                     "then be built to fool them.",
        "cw_recap": "Recap of chapter 5. SW p is a distance. Symmetry is immediate. The triangle inequality holds "
                    "slice by slice, then over directions by Minkowski's inequality. Separation holds because the "
                    "slices reveal the Fourier transform on every line through the origin. But a fixed, finite set "
                    "of directions is not enough.",
    }),
    ("S14_Recap1", {
        "r1_intro": "This ends part 1. Here is the story so far.",
        "r1_why": "Exact transport is a linear program: about n cubed operations per evaluation. And from samples, "
                  "its error shrinks like 1 over the d-th root of n.",
        "r1_line": "On a line, transport is a sort.",
        "r1_slice": "Slicing projects a distribution onto a direction. Slices of Gaussians are Gaussians, and all "
                    "the slices together form the Radon transform.",
        "r1_def": "The sliced distance averages the slice costs over uniform directions. On the cross, SW 2 squared "
                  "is about 0.36, against 2 for W 2 squared.",
        "r1_metric": "And it is a genuine distance, thanks to the Fourier transform.",
        "r1_next": "Part 2 asks how SW compares with W, how to compute it with random directions, why it needs so "
                   "few samples, and what it is used for.",
    }),
    # ================================================================== PART 2: what slicing costs and gives
    ("S15_Intro2", {
        "i2_hello": "This is part 2 of the film on Lecture 5: sliced optimal transport. Part 1 built the sliced "
                    "Wasserstein distance. Here is what we need from it.",
        "i2_slice": "A direction theta is an arrow of length 1. The slice of a distribution mu along theta, "
                    "written mu theta, carries each piece of mass to its coordinate along theta: the dot product, "
                    "theta comma x.",
        "i2_def": "SW p to the power p is the average, over uniform random directions, of the transport cost "
                  "between the two slices, W p to the power p, which is computed on the line by sorting. SW p is "
                  "its p-th root, and it is a distance.",
        "i2_cross": "Our running example is the cross: mu has two points on the horizontal axis, at minus 1 and 1, "
                    "and nu two points on the vertical axis, at minus 1 and 1. The slice cost is 1 minus the "
                    "absolute value of sin 2 phi. SW 2 squared is about 0.36, while W 2 squared is 2.",
        "i2_plan": "Here is the plan of part 2. Chapter 6 compares SW with W, and solves the exercise sheet. "
                   "Chapter 7 computes SW in practice, with random directions. Chapter 8 shows why it needs so "
                   "few samples. Chapter 9 shows what slicing is used for.",
    }),
    # ------------------------------------------------------------------ chapter 6: comparing
    ("S16_Projected", {
        "cp_title": "Chapter 6: comparing SW with W.",
        "cp_q": "On the cross, SW 2 squared is 0.36 and W 2 squared is 2. Is SW always the smaller one? "
                "Proposition 1 of the notes says yes, with a precise factor. The proof projects a plan.",
        "cp_plan": "Take a best plan between mu and nu. Think of it as arrows: each arrow carries some mass from a "
                   "point x of mu to a point y of nu. Here are the two 4-point clouds of chapter 1, with their best "
                   "matching, of cost 10.44.",
        "cp_project": "Now project both ends of every arrow onto the line of theta. Each arrow becomes an arrow on "
                      "the line, from theta comma x to theta comma y, carrying the same mass.",
        "cp_isplan": "These projected arrows form a plan between the two slices: the mass leaving the orange "
                     "coordinates is exactly the slice of mu, and the mass arriving is exactly the slice of nu. This "
                     "is part a of exercise 2 of the sheet.",
        "cp_bound": "Any plan gives an upper bound on the best cost. So, in every direction, the slice cost is at "
                    "most the average, over the arrows, weighted by their mass, of the p-th power of the length of "
                    "the projected arrow. Here, with p equal to 2 and at 30 degrees, the sorted matching of the "
                    "slices costs 8.24, and the projected arrows cost 8.27.",
    }),
    ("S17_Bound", {
        "bd_avg": "Now average over directions, and exchange the two averages: for each arrow, first average the "
                  "p-th power of its projected length over the directions, then average over the arrows.",
        "bd_arrow": "For one arrow z, the average of the p-th power of its projected length is a fixed fraction of "
                    "the length of z to the power p. Scaling z by a factor multiplies both of them by that factor to "
                    "the power p, so their ratio does not depend on the length of z. The fraction does not depend on "
                    "where z points either, because all directions are treated alike. It only depends on d and p. "
                    "The notes call it c(d, p).",
        "bd_c2": "For p equal to 2, we computed it in chapter 4: the average of the squared coordinate of z along "
                 "theta is the squared length of z divided by d. So c(d, 2) is 1 over d.",
        "bd_result": "Putting it together: SW p to the power p is at most c(d, p) times W p to the power p. For p "
                     "equal to 2, SW 2 is at most W 2 divided by root d.",
        "bd_c_values": "Other values: in the plane, the fraction is 2 over pi for p equal to 1, the average of the "
                       "absolute cosine, which is made of the same sine humps as in chapter 4; and one half for p "
                       "equal to 2. In dimension 10, for p equal to 2, it is 0.1. It is always at most 1, because a "
                       "projected arrow is never longer than the arrow. So SW p is never larger than W p.",
        "bd_check": "Check on the cross, in the plane: SW 2 squared is 0.36, at most one half of 2, which is 1. "
                    "True, with room to spare.",
        "bd_equal": "When is the bound an equality? Take a translation by z. The bound gives W 2 at least root d "
                    "times SW 2, and root d times SW 2 is exactly the length of z. And moving every point by z costs "
                    "exactly the squared length of z. So moving every point by z is a best plan, W 2 equals the "
                    "length of z, and the bound is an equality: SW 2 is W 2 divided by root d.",
    }),
    ("S18_Strict", {
        "st_q": "Is the projected plan always the best one between the slices? This is part b of exercise 2. The "
                "answer is no: earlier in this chapter, at 30 degrees, the projected arrows were already slightly "
                "worse, 8.27 against 8.24. Here is a clearer case.",
        "st_pair": "Take the pair from chapter 2: orange points at (0, 0) and (1, 3), blue points at (1, 0) and "
                   "(0, 3). The best plan moves (0, 0) to (1, 0), and (1, 3) to (0, 3): two horizontal arrows of "
                   "length 1, at a cost of 1.",
        "st_e1": "Project onto the first axis. The orange points land at 0 and 1, the blue points at 1 and 0. The "
                 "projected arrows go from 0 to 1, and from 1 to 0: they cross, and cost 1.",
        "st_zero": "But the two slices are equal: both put one half at 0 and one half at 1. The best plan between "
                   "them leaves everything in place, at cost 0. So along this axis, the projected plan is not the "
                   "best.",
        "st_frac": "For about 80 percent of the directions, those between 18 and 162 degrees, and the opposite ones, "
                   "between 198 and 342, the projected arrows keep their order, so the projected plan is the best. "
                   "For the others, they cross.",
        "st_values": "As a result, SW 2 squared for this pair is about 0.36, close to the value for the cross by "
                     "coincidence. It is strictly below the bound, one half of W 2 squared, which is 0.5.",
        "st_reverse": "What about the other way round: does a small SW force a small W? Remark 4 of the notes: only "
                      "in a bounded region, and only weakly. For distributions in a ball of radius R, that is, "
                      "within distance R of the origin, W p to the power p is at most a constant, depending on d, p "
                      "and R, times SW p raised to a small exponent: one divided by the sum d plus 1.",
        "st_reverse_meaning": "In dimension 10, that power is one eleventh. Then a sliced distance of one millionth "
                              "only guarantees that W p to the power p is at most about 0.28, times the constant. So "
                              "the guarantee is much weaker: W may go to zero much more slowly than SW. From the two "
                              "bounds, the course book draws a consequence for sequences of distributions in a "
                              "bounded region. Such a sequence approaches a limit in SW exactly when it approaches "
                              "it in W. But the values are not proportional, and SW can be much smaller than W.",
        "st_lesson": "So SW is not a cheap approximation of the value of W. It is a different distance, smaller by "
                     "at least a factor root d for p equal to 2, which agrees with W about which sequences converge.",
    }),
    ("S19_Gaussians", {
        "ga_ex1": "Exercise 1 of the sheet: two round Gaussians centred at the origin, in dimension d, with "
                  "standard deviations sigma and tau in every direction.",
        "ga_slices": "Every slice of the first is a Gaussian on the line, with mean 0 and standard deviation sigma. "
                     "Every slice of the second has standard deviation tau. On the line, all Gaussians are the same "
                     "bell curve, shifted and stretched. So the point t standard deviations above the mean of one "
                     "has the same fraction of mass to its left as the point t standard deviations above the mean of "
                     "the other, and matching by rank pairs them. Their gap is the difference of the means, plus t "
                     "times the difference of the standard deviations. Square it, and average over the points of the "
                     "first Gaussian: t averages 0, so the cross term vanishes, and t squared averages 1. So W 2 "
                     "squared, on the line, is the squared difference of the means, plus the squared difference of "
                     "the standard deviations.",
        "ga_sw": "So every slice costs the square of sigma minus tau, whatever the direction, and SW 2 is the "
                 "absolute value of sigma minus tau, in every dimension.",
        "ga_w": "The exact distance: scaling every point by tau over sigma turns the first Gaussian into the second. "
                "A coordinate x goes to tau over sigma times x, so it moves by x times the quantity tau over sigma "
                "minus 1. On average, x squared is sigma squared, so the squared move averages the square of tau "
                "minus sigma, and this plan costs d times that. And no plan costs less, because proposition 1 says "
                "that W 2 is at least root d times SW 2. So W 2 is root d times the absolute value of sigma minus "
                "tau.",
        "ga_num": "With sigma equal to 0.5 and tau equal to 1.5, SW 2 is 1 in every dimension, while W 2 is 1.73 in "
                  "dimension 3, and 10 in dimension 100. So the bound of proposition 1, SW 2 at most W 2 over root "
                  "d, is an equality here: for example, 10 over root 100 is 1.",
        "ga_general": "For general Gaussians, with means u and v, the course book gives SW 2 squared: the squared "
                      "distance between u and v divided by d, plus the average, over directions, of the squared "
                      "difference between the standard deviations of the two slices.",
        "ga_ex3": "Exercise 3 extends the mean part to any distributions. Again, let u and v be the means of mu and "
                  "nu. We write mu nought and nu nought for the centred versions: the two distributions shifted so "
                  "that their means sit at the origin.",
        "ga_ex3_ab": "Part a: the mean of a slice is the coordinate of the mean, by formula 1. Part b: the slice of "
                     "the centred version is the centred slice, because shifting and then projecting gives the same "
                     "as projecting and then shifting.",
        "ga_ex3_line": "Part c starts on the line. Shifting a distribution does not change the sorted order. So each "
                       "gap between points of the same rank is the difference of the means, plus the gap between the "
                       "centred versions. When we square and average, the cross term vanishes: both centred versions "
                       "have mean 0, so the centred gaps average to 0 minus 0.",
        "ga_ex3_c": "So on the line, W 2 squared is the squared difference of the means, plus W 2 squared between "
                    "the centred versions. Averaging over directions, the means contribute the average of the "
                    "squared coordinate, along theta, of the arrow from v to u. By the fact of chapter 4, that is "
                    "the squared distance between u and v, divided by d.",
        "ga_ex3_num": "So SW 2 squared is the squared distance between u and v, divided by d, plus SW 2 squared "
                      "between the centred versions. A check with two clouds of three points in the plane, whose "
                      "means are 4 apart: the mean term is 4 squared over 2, which is 8, the centred part is 0.20, "
                      "and the total is 8.20.",
        "ga_ex3_lesson": "For the exact distance, the same split holds. For any plan, the cost is the mean term plus "
                         "the cost of the same plan between the centred versions, because the cross term averages to "
                         "zero. So the cheapest plans correspond. But the mean term is not divided by d: here W 2 "
                         "squared is 16.67, which is 16 plus 0.67. Slicing divides the effect of a shift by d.",
        "cp_recap": "Recap of chapter 6. Projecting a best plan gives a plan for every slice. So SW p to the power p "
                    "is at most c(d, p) times W p to the power p, and SW 2 is at most W 2 over root d. Equality "
                    "holds for translations and round Gaussians. The projected plan need not be the best. The two "
                    "distances agree about which sequences converge, but their values are not proportional.",
    }),
    # ------------------------------------------------------------------ chapter 7: in practice
    ("S20_MonteCarlo", {
        "mc_title": "Chapter 7: computing SW in practice.",
        "mc_problem": "The definition averages over all directions: infinitely many. A computer can only use "
                      "finitely many. So we draw K random directions, and average over them. This is called a "
                      "Monte Carlo estimate.",
        "mc_steps": "Section 2 of the notes lists three steps. Sample: draw K directions, independently and "
                    "uniformly. Project: compute the slices of both clouds along each direction. Sort and average: "
                    "compute each slice cost by sorting, and average the K costs.",
        "mc_formula": "The estimate, written SW p with a hat, to the power p, is 1 over K times the sum, over the K "
                      "directions, of W p to the power p between the two slices.",
        "mc_cross": "On the cross, suppose that the three directions drawn are at 0, 30 and 60 degrees. The slice "
                    "costs are 1, 0.13 and 0.13. Their average is 0.42, against the exact value, 0.36. A handful of "
                    "directions gives a rough estimate. The end of this chapter measures how rough.",
        "mc_code": "In code, it takes a few lines: draw a table of Gaussian random numbers, with mean 0 and standard "
                   "deviation 1, in K rows of d numbers; divide each row by its length; take the dot product of "
                   "every point with every row; sort; and average. The next section explains the division.",
    }),
    ("S21_Directions", {
        "di_q": "How do we draw a direction uniformly on the sphere, in many dimensions? Proposition 2 of the notes: "
                "draw d independent Gaussian numbers, with mean 0 and standard deviation 1, and divide the vector "
                "they form by its length.",
        "di_why": "Why does this work? On the line, the standard Gaussian density is proportional to e to the power: "
                  "minus one half times x squared. For d independent ones, the densities multiply and the exponents "
                  "add: we get e to the power: minus one half times the squared length. So the density depends only "
                  "on the distance to the origin: its contour lines are circles, or spheres in higher dimension, and "
                  "it favours no direction. After dividing by the length, the direction is uniform.",
        "di_proof": "The notes prove it with polar coordinates, writing each point as a radius times a direction: "
                    "the Gaussian average splits into a radius part and a direction part. We only need the idea "
                    "above.",
        "di_cube": "A tempting mistake: draw a point uniformly in the square, or the cube, from minus 1 to 1 in "
                   "every coordinate, and divide it by its length. This is not uniform. The corners stick out, so "
                   "diagonal directions come up too often.",
        "di_cube_num": "Among the directions between 0 and 90 degrees, the fraction within 5 degrees of the diagonal "
                       "is 0.16 with the square, against 0.11 for uniform directions. The histogram shows the excess "
                       "near 45 degrees.",
        "di_angles": "Another mistake: in three dimensions, drawing latitude and longitude uniformly piles "
                     "directions up near the poles: the circles of latitude shrink near the poles, but each one gets "
                     "the same share of the draws. Only in the plane is a uniform angle enough.",
    }),
    ("S22_Error", {
        "er_cost": "How long does the estimate take to compute? Projecting: K directions, n points, d "
                   "multiplications each, so K times d times n. Sorting: K sorts of n numbers, so K times n log n. "
                   "Remark 5 of the notes compares this with n cubed for exact transport.",
        "er_cost_ex": "For 10 thousand points in 3 dimensions, with 100 directions: about 16 million operations, "
                      "against a million million for the exact plan. That is about 60 thousand times fewer, and no "
                      "table of n squared costs in memory.",
        "er_cond": "The notes add a condition: n much larger than d, and a moderate K. Then K d n plus K n log n "
                   "stays far below n cubed. With few points in a very high dimension, n cubed is no longer large, "
                   "and the advantage shrinks.",
        "er_unbiased": "How accurate is the estimate? Each random direction gives one slice cost. Their average "
                       "over all directions is exactly SW p to the power p. So the estimate is right on average: "
                       "it is unbiased.",
        "er_var": "Its error comes from the spread of the slice costs, measured by their variance and standard "
                  "deviation, as defined in chapter 3. A classical fact of probability: the average of K independent "
                  "copies has the variance divided by K. So the typical error is the standard deviation divided by "
                  "root K.",
        "er_cross": "On the cross, the slice costs have variance 0.095, so a standard deviation of 0.31. With 100 "
                    "directions, the typical error is 0.031.",
        "er_plot": "Here is the measured error against K, on logarithmic scales: the root mean square of the error, "
                   "the square root of its average square, over 4 thousand runs. It follows the predicted line, of "
                   "slope minus one half: dividing the error by 10 costs 100 times more directions. The rule "
                   "involves no dimension: only the spread of the slice costs.",
        "er_slide": "A note for readers of the slides: slide 12 bounds the error by the variance over K, but the "
                    "typical error is the standard deviation over root K. The variance over K is the average squared "
                    "error. On the cross, the measured errors lie well above it: with 1024 directions, about one "
                    "hundredth, against about one ten-thousandth.",
        "er_root": "One more practical point: average the p-th powers over the directions, and take the root only at "
                   "the end. Taking the root of each slice cost first, and then averaging, gives a smaller quantity. "
                   "The rule of averages that chapter 8 explains, applied to these roots, says that the square of "
                   "their average is at most the average of their squares, that is, of the slice costs. On the "
                   "cross, it tends to 0.53, however many directions we use, instead of the true 0.60.",
        "mc_recap": "Recap of chapter 7. Draw K directions as normalised Gaussian vectors, project, sort and "
                    "average. The computing time is about K d n plus K n log n operations. The estimate is unbiased, "
                    "and its typical error is the standard deviation of the slice costs divided by root K.",
    }),
    # ------------------------------------------------------------------ chapter 8: statistics
    ("S23_Rates", {
        "ra_title": "Chapter 8: a rate that does not depend on the dimension.",
        "ra_setup": "Back to the second problem of chapter 1: we only see samples. Slide 11 shows an experiment, "
                    "which we recomputed. Draw two independent samples of n points from the same round Gaussian in "
                    "dimension d, a blob with standard deviation 1 in every direction. The true distance is 0, so "
                    "whatever we compute is pure estimation error.",
        "ra_axes": "On this plot, the horizontal axis is the number of points n, from 10 to 1000, and the vertical "
                   "axis is the computed distance. Both axes are logarithmic. Lower is better.",
        "ra_w": "In grey, the exact distance, W 2. In dimension 2, it falls to 0.20 at a thousand points. In "
                "dimension 10, it is still 2.06, and in dimension 50, 7.59, barely moving. This is the curse of "
                "dimensionality.",
        "ra_sw": "In teal, the sliced distance, SW 2, with 500 random directions. The three curves lie on top of "
                 "each other, and fall to about 0.08 at a thousand points, in every dimension.",
        "ra_slopes": "Their slopes are about minus one half: in this experiment, SW 2 converges like 1 over root n. "
                     "In dimension 50, the slope of W 2 is only minus 0.03, roughly the slope of the rule of chapter "
                     "1, minus 1 over 50, that is minus 0.02, although that rule was stated for bounded regions.",
        "ra_why1": "Why does the dimension not appear? First: the slice of a sample is a sample of the slice. "
                   "Projecting n random points of mu gives n random points of the slice. Here, every slice of the "
                   "round Gaussian is the standard Gaussian on the line, with mean 0 and standard deviation 1, "
                   "whatever the dimension.",
        "ra_why2": "Second: on the line, samples are accurate. We prove it for p equal to 1, the simplest case, "
                   "where the cost is the gap itself. Recall the cumulative distribution function F of chapter 2: "
                   "for each position s, the fraction of the mass to the left of s. Draw it with the position across "
                   "and the fraction up. Matching by rank pairs the two positions where the two functions reach the "
                   "same fraction: a horizontal segment between the curves. W 1 averages the lengths of these "
                   "segments over the fractions from 0 to 1. That range has width 1, so the average is the area "
                   "between the two curves. The same area can also be cut into thin vertical strips: at each "
                   "position s, a strip as tall as the vertical gap between the two curves.",
        "ra_why3": "For a sample of n points, the fraction to the left of s is the number of sample points left of "
                   "s, divided by n: like n coin tosses, each counting 1 if the point lands left of s, with "
                   "probability F, and 0 otherwise. One toss has mean F. Its squared distance to that mean is the "
                   "square of 1 minus F with probability F, and F squared otherwise. On average, that is F times the "
                   "quantity 1 minus F: the variance of one toss. By the rule of chapter 7, the average of n tosses "
                   "has that variance divided by n. So the typical vertical error is the square root of F times the "
                   "quantity 1 minus F, divided by root n. Since F times the quantity 1 minus F is at most one "
                   "quarter, reached when F is one half, that is never more than 1 divided by twice root n. For 100 "
                   "points, at most 0.05.",
        "ra_why4": "Now compare one sample with its own true distribution, slice by slice. Their W 1 is the area "
                   "between the true curve F and the sample's curve, written F n. Imagine drawing the sample again "
                   "and again: the averages that follow are over these draws. At each s, the sample's fraction is "
                   "right on average: the gap, with its sign, averages zero. But the area counts the size of the "
                   "gap, always positive. The typical error we just found is the root mean square of that size: at "
                   "most 1 over twice root n. The plain average of the size is smaller still. Expanding the square "
                   "in the definition of a variance shows that a variance is the average of the square minus the "
                   "square of the average. A variance is never negative, so the square of the average is at most the "
                   "average of the square. So at every s, the size of the gap is on average at most 1 over twice "
                   "root n.",
        "ra_why5": "For distributions in a ball of radius R centred at the origin, every slice lives in an interval "
                   "of length 2 R. Outside that interval, both curves are 0, or both are 1: the gap is 0. Inside, "
                   "the area between the curves is, on average, at most the width, 2 R, times the largest average "
                   "height, 1 over twice root n: that is R over root n. The same bound holds for every direction, so "
                   "it holds for the average over directions: SW 1 between a sample and its true distribution is on "
                   "average at most R over root n. Finally, a detour: SW 1 between the two samples is at most the "
                   "way from sample 1 to mu, then mu to nu, then nu to sample 2. And SW 1 from mu to nu is at most "
                   "the way from mu to sample 1, then to sample 2, then to nu. So the two values differ by at most 2 "
                   "R over root n, on average. The dimension never appears. This is a theorem of the course book.",
        "ra_slide": "For SW p in general, slide 11 guarantees that the error shrinks like 1 over the 2p-th root of "
                    "n. For p equal to 1, that is 1 over root n, the rate just proved. For p equal to 2, it is the "
                    "fourth root: a worst case, over all distributions in a bounded region. For the Gaussians of our "
                    "experiment, the slope of minus one half is observed, not proved here. In every case, the "
                    "dimension does not appear.",
    }),
    ("S24_Signal", {
        "sg_caveat": "There is a catch. The error does not grow with the dimension, but the distance itself can "
                     "shrink. A shift of length 1 has SW 2 equal to 1 over root d.",
        "sg_exp": "Experiment: 500 points of the round Gaussian, against 500 points of the same Gaussian shifted by "
                  "1 along one axis. The true SW 2 is 1 over root d: 0.71, 0.32 and 0.14 in dimensions 2, 10 and 50. "
                  "We measured 0.72, 0.33 and 0.18.",
        "sg_noise": "Why 0.18? Two samples of 500 points from the same distribution already give about 0.11: the "
                    "noise. Roughly, as for independent errors, the squares add: 0.14 squared plus 0.11 squared is "
                    "about 0.18 squared. In dimension 50, the signal is barely above the noise. A difference that "
                    "lives in a few directions is diluted by slicing.",
        "sg_budget": "The random directions add their own error. The course book combines both: for distributions in "
                     "the ball of radius 1, the error of SW 1 is on average at most 1 over root K, plus 1 over root "
                     "n for each sample. The two errors balance when K is about n: more directions than points buy "
                     "little. Fewer directions give a rougher estimate, which is often good enough, as in our "
                     "examples.",
        "ra_recap": "Recap of chapter 8. From samples, the error of SW does not depend on the dimension: 1 over root "
                    "n for SW 1, at worst 1 over the 2p-th root of n for SW p, because the slice of a sample is a "
                    "sample of the slice, and on the line samples are accurate. W suffers from the curse of "
                    "dimensionality. But differences that live in few directions are diluted by a factor root d.",
    }),
    # ------------------------------------------------------------------ chapter 9: uses
    ("S25_Colour", {
        "uw_title": "Chapter 9: slicing at work.",
        "uw_history": "Slicing started in image processing. From 2005 to 2007, Pitié and co-authors transferred the "
                      "colours of one photograph to another, by matching projections on lines. The sliced distance "
                      "was introduced around 2011 by Rabin and co-authors, and studied by Bonnotte in his thesis, in "
                      "2013.",
        "uw_pixels": "An image is a cloud of colours. Each pixel has a red, a green and a blue value: a point of "
                     "the colour cube, in 3 dimensions. Our day picture has about 10 thousand pixels: a cloud of "
                     "10 thousand points.",
        "uw_goal": "To give the day picture the colours of the dusk picture, move its cloud of colours onto the "
                   "dusk cloud. For photographs with a million pixels, exact transport would cost about a billion "
                   "billion operations.",
        "uw_idt": "Iterative distribution transfer: pick three random directions at right angles, like the edges of "
                  "a turned cube, so that changing the colour along one does not disturb the other two. Along each "
                  "one, sort the pixels of both pictures, and give each day pixel the coordinate of the dusk pixel "
                  "of the same rank. Then pick new directions, and repeat. Here both pictures have the same number "
                  "of pixels; otherwise, ranks are compared as fractions.",
        "uw_result": "After one round, the palette has changed. After 30 rounds, the colours of the day picture "
                     "follow those of the dusk picture: SW 2 between the two clouds of colours fell from 0.29 to "
                     "below 0.001.",
        "uw_prop": "Notice the purple specks at the top of the sky. Transport keeps proportions: every colour of "
                   "the dusk picture is used as often as it appears there. And, as the pictures show, dark colours "
                   "went to dark colours. The dusk picture is 43 percent dark purple, but the darkest pixels of the day picture, "
                   "the green hills, make only 37 percent. So the extra purple goes to the next darkest pixels: the "
                   "deep blue at the top of the sky.",
        "uw_flow": "The same idea moves any cloud. At each step, draw a few random directions. Along each one, sort "
                   "both clouds, and move each point a little towards its partner of the same rank, along the "
                   "direction. In the course book, this is the sliced flow: each step moves the points the way that "
                   "lowers SW 2 squared the fastest, the gradient, which the next section explains.",
        "uw_flow_demo": "Here, 60 orange points start in a blob, and flow onto 60 blue points on a ring, with 16 "
                        "directions per step. The paths bend, because the sorted matchings change from step to "
                        "step.",
        "uw_flow_end": "After 300 steps, every orange point sits on a ring point. The matching it found costs only "
                       "0.06 percent more than the best one, yet 38 of the 60 points have a different partner. "
                       "The flow reaches the target, but it does not compute the best plan.",
    }),
    ("S26_Generative", {
        "gm_loss": "Back to generative models. The Monte Carlo estimate is a loss that a network can lower: "
                   "generate a batch, draw K directions, project the batch and the data, sort, and compare by "
                   "rank.",
        "gm_grad": "Its gradient tells how to move the parameters to lower the loss the fastest, and it is simple. "
                   "With the matching fixed, the loss is an average of squared gaps. Shrinking a gap by a small "
                   "amount h lowers its square by about twice the gap times h, because h squared is tiny. So, to "
                   "lower the loss, each generated point is pulled, along each direction, towards the data point of "
                   "the same rank, in proportion to the gap. A small move does not change the sorted order, so this "
                   "pull is the true gradient. The computer then passes the pull on to the parameters, through the "
                   "way each generated point depends on them: a standard step of neural network training, called "
                   "back-propagation.",
        "gm_toy": "A toy: a generator that takes a random point of the plane, then stretches, turns and shifts it, "
                  "with 6 adjustable numbers. The data are 256 points of a tilted Gaussian blob. With 32 directions "
                  "per step, the sliced loss falls from 4.9 to about 0.02 in 200 steps, and the generated cloud "
                  "settles onto the data.",
        "gm_real": "At scale, slide 10 shows faces and bedrooms generated by networks trained with a sliced loss. Wu "
                   "and co-authors, in 2019, report Fréchet inception distances, a score that compares generated "
                   "images with real ones, of 5.5 for faces and 8.0 for bedrooms, against 7.5 and 8.4 for the "
                   "Wasserstein GAN they compare with. Lower is better.",
        "gm_max": "A variant: in high dimension, most random directions miss the few directions where model and data "
                  "differ. The max-sliced distance keeps the direction with the largest slice cost, instead of the "
                  "average. It lies between SW and W: at least the average, and at most W, because a projected plan "
                  "is a plan for every slice, as in chapter 6. On the cross, its square is 1, between 0.36 and 2. "
                  "For a translation, it equals W.",
        "gm_more": "Other uses mentioned in the course: comparing large datasets; domain adaptation, where a model "
                   "trained on one dataset is adapted to another; three-dimensional point clouds; and textures, the "
                   "repeating patterns of images. Each relies on the same three facts: sorting is cheap, the error "
                   "does not grow with the dimension, and the gradient is easy.",
        "uw_recap": "Recap of chapter 9. Iterated sort-and-match transfers colours and moves clouds: the sliced flow "
                    "reaches the target, though not along the best plan. The Monte Carlo estimate is a cheap loss "
                    "for generative models, with an easy gradient. And the max-sliced distance keeps the direction "
                    "with the largest slice cost.",
    }),
    ("S27_Summary", {
        "su_intro": "To finish, here is the whole lecture in a few sentences.",
        "su_why": "Exact transport costs about n cubed per evaluation, and its error from samples shrinks like 1 "
                  "over the d-th root of n.",
        "su_line": "On the line, transport is a sort.",
        "su_def": "SW p averages the slice costs, W p to the power p, over uniform directions, and takes the p-th "
                  "root. It is a distance: slice by slice, then Minkowski, then the Fourier transform.",
        "su_compare": "SW p to the power p is at most c(d, p) times W p to the power p, and SW 2 is at most W 2 over "
                      "root d, with equality for translations. The two distances agree about which sequences "
                      "converge, not about their values.",
        "su_compute": "In practice: K directions from normalised Gaussian vectors; project, sort and average. The "
                      "computing time is about K d n plus K n log n, and the typical error is the standard deviation "
                      "of the slice costs divided by root K.",
        "su_stats": "From samples, the error of SW does not depend on the dimension, but shifts are diluted by root "
                    "d.",
        "su_reflex": "Reflexes for the exam. Facing a sliced quantity, compute slice by slice, then average over "
                     "directions. For p equal to 2, use the fact that the average of the squared coordinate of z "
                     "along theta is the squared length of z over d. And test every claim in dimension 1, on single "
                     "points, on translations, and on the cross.",
        "su_next": "Next lecture: dynamic optimal transport, where mass moves along paths in time, and flow "
                   "matching. The sliced flow was a first glimpse of transport as a motion. Thank you for "
                   "watching.",
    }),
]

NARRATION = {k: v for _, beats in SCENES for k, v in beats.items()}
assert len(NARRATION) == sum(len(b) for _, b in SCENES), "two beats share a key"
SCENE_ORDER = [name for name, _ in SCENES]

# Respellings for the speech engine only (the subtitles keep the original). Longest keys are applied first.
# Add one every time the speech check (tools/asr_check.py) or your own listening finds a wrong reading.
TTS_FIX = {
    "Wasserstein": "Vasser-stine",
    "Nadjahi": "Nad-ja-hee",
    "Kimia": "Kee-mee-ah",
    "Cramér-Wold": "Cramer Vold",
    "Minkowski's": "Min-koff-skee's",
    "Pitié": "Pit-yay",
    "Bonnotte": "Bonn-ot",
    "Fréchet": "Fray-shay",
    "Radon": "Ra-don",
    "GANs": "gans",
    "GAN": "gan",
    "SW": "ess double-you",
    "CT": "see tee",
    "X-rays": "ex rays",
    "mu": "mew",
    "Mu": "Mew",
    "Nu": "New",
    "nu": "new",
    "phi": "fye",
    "xi": "ksai",
    "tau": "taw",
    "sin": "sine",
    "cos": "coz",
    "1969": "nineteen sixty-nine",
    "2006": "two thousand six",
    "2007": "two thousand seven",
    "2011": "twenty eleven",
    "2013": "twenty thirteen",
    "2019": "twenty nineteen",
    "p-th": "pee-th",
    "d-th": "dee-th",
    "2p-th": "two-pee-th",
    "c(d, p)": "c of d and p",
    "c(d, 2)": "c of d and 2",
}

LETTER = {c: n for c, n in zip("bcdefghijklmnopqrstuvwxyz", "bee see dee ee eff gee aitch eye jay kay el em en oh "
                                                              "pee queue ar ess tee you vee double-you ex why zee"
                                                              .split())}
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
    # any letter standing alone is a symbol: say its name ("a", "A" and "I" are words)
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
