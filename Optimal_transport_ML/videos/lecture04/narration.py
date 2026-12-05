"""
The voice-over script of the Lecture 4 film (duality): one entry per beat, grouped by scene, in film order.
THIS FILE IS THE FILM. Part 1 is S00 to S14, part 2 is S15 to S27 (scenes_part1.txt and scenes_part2.txt).

A beat is one idea: one to three short spoken sentences plus the picture that goes with them. The scenes call
self.say(key); make_voice.py speaks every line; make_srt.py turns the same lines into subtitles.
Each line is written as it should read in the subtitles. tts_text() rewrites it for the speech engine:
TTS_FIX respellings first, then single letters into their names, then numbers into words.
Every number here is computed in data/compute.py (data/l4.json).
"""

import re

SCENES = [
    # ================================================================== PART 1: prices that certify a plan
    ("S00_Intro", {
        "intro_hello": "This film explains Lecture 4 of the course Optimal Transport for Machine Learning: "
                       "duality. Only school mathematics is assumed, and the few other facts we need are "
                       "recalled when they are used. What we need from the earlier lectures is recalled first, "
                       "with pictures.",
        "intro_source": "It follows the handwritten notes of the lecture, the course book on optimal transport "
                        "for machine learning, and the exercise sheet on Wasserstein distances and duality.",
        "intro_problem": "Optimal transport asks for the cheapest way to move goods from where they are to "
                         "where they are needed. A computer can solve this. It hands us a plan, and its cost.",
        "intro_question": "Here is the question of this lecture. How could anyone check that this plan is "
                          "really the cheapest, without trying every other plan?",
        "intro_answer": "The answer is a second problem, about prices, which looks at the same transport from "
                        "the other side. This is duality. Its best prices are called potentials.",
        "intro_why": "Potentials turn out to be a key to much of the course: Brenier's theorem, which says "
                     "when the best transport sends each point to a single place, fast algorithms, a distance "
                     "between distributions called W one, and the training of some generative networks.",
        "intro_parts": "The film has two parts. Part 1: prices that certify a plan. Part 2: what duality gives.",
        "intro_plan1": "Here is the plan of part 1. Chapter 1 recalls the transport problem. Chapter 2 "
                       "introduces prices, on a small shipping example. Chapter 3 does the same for "
                       "distributions. Chapter 4 is about the best answer to a price list, called the "
                       "c-transform.",
    }),
    # ------------------------------------------------------------------ chapter 1: the transport problem
    ("S01_Transport", {
        "tp_title": "Chapter 1: the transport problem, recalled. It comes from the earlier lectures, but there "
                    "is no need to have seen them.",
        "tp_supply": "Three warehouses hold goods. Warehouse 1 holds 0.5 of the total, warehouse 2 holds 0.3, "
                     "and warehouse 3 holds 0.2. We list these amounts as a vector a. Its entries are written "
                     "a i, where the index i runs over the warehouses: 1, 2 and 3.",
        "tp_demand": "Three shops need goods: 0.4, 0.4 and 0.2. This is the vector b, with entries b j, where "
                     "the index j runs over the shops.",
        "tp_sum": "Both lists add up to 1: everything supplied is needed somewhere. A list of nonnegative "
                  "weights that add up to 1 is called a discrete distribution.",
        "tp_cost": "Moving one unit of goods from warehouse i to shop j costs C i j. These nine numbers form "
                   "the cost matrix: one row per warehouse, one column per shop. From warehouse 1, the costs "
                   "to the three shops are 4, 8 and 2. From warehouse 2, they are 6, 7 and 8. From warehouse "
                   "3, they are 5, 4 and 3.",
        "tp_plan": "A plan says how much goes along each route. It is a table P of the same shape: P i j is "
                   "the amount sent from warehouse i to shop j.",
        "tp_rules": "A plan must obey three rules. Row i adds up to a i: each warehouse ships out all its "
                    "goods. Column j adds up to b j: each shop receives exactly what it needs. And no amount "
                    "is negative. The plans that obey these rules form a set, written U of a, b.",
        "tp_total": "The cost of a plan is the sum, over all nine routes, of the amount times the cost per "
                    "unit. We write it with angle brackets around C and P: multiply entry by entry, then add.",
        "tp_example": "Here is a plan. Warehouse 1 sends 0.3 to shop 1, and 0.2 to shop 3. Warehouse 2 sends "
                      "0.1 to shop 1, and 0.2 to shop 2. Warehouse 3 sends 0.2 to shop 2. Every row and every "
                      "column adds up correctly.",
        "tp_example_cost": "Its cost: 0.3 times 4, plus 0.2 times 2, plus 0.1 times 6, plus 0.2 times 7, plus "
                           "0.2 times 4. That makes 4.4.",
        "tp_lp": "The transport problem asks for the plan of least cost. The cost is a sum of amounts times "
                 "fixed numbers, and the rules are sums too. Such a problem is called a linear program, and "
                 "computers solve it exactly. Here the solver answers 4.4, with this very plan.",
        "tp_check": "But why should we believe it? There are infinitely many plans, and trying a few others "
                    "proves nothing. We want a certificate: a short argument showing that no plan at all costs "
                    "less than 4.4.",
        "tp_recap": "Recap of chapter 1. Supplies and demands are discrete distributions. A plan is a table "
                    "whose rows and columns add up to them. Its cost adds up amount times cost per unit. The "
                    "cheapest plan solves a linear program. The question is how to certify it.",
    }),
    # ------------------------------------------------------------------ chapter 2: prices
    ("S02_Prices", {
        "pr_title": "Chapter 2: prices, or the dual problem, on the shipping example.",
        "pr_company": "Imagine that a shipping company offers to do the transport for you. It does not quote a "
                      "price per route. Instead, it posts two price lists: a loading price f i at each "
                      "warehouse, and an unloading price g j at each shop, per unit of goods.",
        "pr_route": "Moving one unit from warehouse i to shop j then costs you f i plus g j: loading at i, "
                    "unloading at j. We call this the route price.",
        "pr_bill": "The company's bill is simple. Warehouse i loads all its goods, a i units, at price f i. "
                   "Shop j unloads b j units, at price g j. The bill is the sum of f i times a i, plus the sum "
                   "of g j times b j.",
        "pr_noplan": "Notice that the bill does not depend on any plan. It only uses the supplies and the "
                     "demands. The company does not even have to say which routes it will use.",
        "pr_rule": "You do not know the cost of your own best plan, so you cannot simply compare it with the "
                   "bill. Instead, you accept the offer only if, on every route, the company is not more "
                   "expensive than doing it yourself: f i plus g j must be at most C i j. Prices that obey "
                   "this rule are called admissible. We will see why this rule protects you.",
        "pr_cheap": "An example. Set every loading price to 0, and each unloading price to the cheapest cost "
                    "in its column: 4, 4 and 2. Then on every route, g j is at most C i j, since it is the "
                    "minimum of its column. These prices are admissible.",
        "pr_cheap_bill": "Their bill: 0.4 times 4, plus 0.4 times 4, plus 0.2 times 2. That makes 3.6.",
        "pr_greedy": "A greedier company posts loading prices 2, 3 and 0, and unloading prices 3, 4 and 1. Its "
                     "bill would be 4.9. But from warehouse 1 to shop 1, the route price is 2 plus 3, which is "
                     "5, while the cost is 4. And from warehouse 1 to shop 3, it is 2 plus 1, which is 3, "
                     "while the cost is only 2. You would refuse: these prices are not admissible.",
        "pr_dual": "The company wants the largest bill that you will still accept. So it maximises the bill "
                   "over all admissible prices. This is the dual problem. Its unknowns are six prices, which "
                   "may be any numbers, even negative. And it has one rule per route: nine rules.",
        "pr_best": "Here is a better price list: loading prices 1, 3 and 0, and unloading prices 3, 4 and 1. "
                   "Where they come from is shown later in this chapter, with complementary slackness; for "
                   "now, just check them. The table shows every route price next to its cost. Each one is at "
                   "most the cost, so these prices are admissible.",
        "pr_best_bill": "Their bill: 0.5 times 1, plus 0.3 times 3, plus 0.2 times 0, plus 0.4 times 3, plus "
                        "0.4 times 4, plus 0.2 times 1. That makes 4.4: exactly the cost of our plan. Is this "
                        "a coincidence?",
    }),
    ("S03_WeakDuality", {
        "wd_claim": "No. First, a fact that holds for any admissible prices and any plan: the bill is never "
                    "larger than the cost of the plan.",
        "wd_step1": "Take any plan P. In the bill, replace each supply a i by the sum of row i of the plan, "
                    "and each demand b j by the sum of column j. The rules of a plan say that they are equal.",
        "wd_step2": "Now regroup the terms route by route. The bill becomes a sum over all routes: the route "
                    "price, f i plus g j, times the amount P i j.",
        "wd_step3": "On every route, the route price is at most the cost, and the amount is not negative. So "
                    "each term is at most C i j times P i j. Adding up: the bill is at most the cost of the "
                    "plan.",
        "wd_words": "In words: the bill can be paid route by route along any plan, and on every route the "
                    "company charges at most the cost. That is why the rule protects you.",
        "wd_example": "Here is the same proof with numbers. Take another plan, which costs 4.6. It sends 0.4 "
                      "from warehouse 1 to shop 1, and 0.1 to shop 3. It sends 0.3 from warehouse 2 to shop 2. "
                      "And warehouse 3 sends 0.1 to each of shops 2 and 3. Take the best prices.",
        "wd_example2": "Pay the bill route by route: each route carries its amount times its route price. That "
                       "gives 0.4 times 4, 0.1 times 2, 0.3 times 7, 0.1 times 4, and 0.1 times 1. In total "
                       "4.4: the bill. Every route price is at most its cost, but from warehouse 3 to shop 3 "
                       "it is only 1, against a cost of 3. That route alone makes the whole gap of 0.2.",
        "wd_line": "On a number line, every admissible bill sits on the left, and every plan's cost on the "
                   "right. The cheap bill, 3.6, is below 4.4. The plan we just used, which costs 4.6, is above.",
        "wd_certificate": "Now the coincidence becomes a proof. The bill of 4.4 shows that no plan can cost "
                          "less than 4.4. Our plan costs exactly 4.4. So it is optimal, and the prices are its "
                          "certificate. In the same way, no admissible bill can exceed 4.4: these prices are "
                          "the best ones.",
        "wd_check": "Checking this certificate takes seconds: nine inequalities for the prices, the row and "
                    "column sums of the plan, that no amount is negative, and two totals. No other plan needs "
                    "to be tried.",
        "wd_name": "This is called weak duality: the largest admissible bill is at most the smallest cost of a "
                   "plan.",
    }),
    ("S04_StrongDuality", {
        "sd_claim": "Strong duality says more: the two always meet. The cheapest plan costs exactly the "
                    "largest admissible bill. This is the discrete Kantorovich duality, proved in the course "
                    "book.",
        "sd_where": "Where does the dual problem come from? The lecture derives it with a classic trick: "
                    "replace each rule by a price for breaking it.",
        "sd_wall": "Take the rule of warehouse i: a i minus the sum of row i must be 0. Add to the cost f i "
                   "times this gap, and let f i be chosen to make the term as large as possible. If the gap is "
                   "0, the term is 0. If not, a huge f i, with the same sign as the gap, makes the term huge.",
        "sd_wall2": "So this maximum acts as a wall: it adds 0 for a plan that obeys the rule, and infinity "
                    "for a plan that breaks it. Do the same with prices g j for the columns.",
        "sd_lagrangian": "The transport problem becomes: minimise over nonnegative tables P, the maximum over "
                         "prices, of the cost plus these terms. This expression is called the Lagrangian, "
                         "after Lagrange. The prices f and g, which enforce the rules, are called Lagrange "
                         "multipliers.",
        "sd_regroup": "Regroup it. It equals the bill, plus a sum over routes: P i j times the slack, C i j "
                      "minus f i minus g j.",
        "sd_swap": "Now swap the order: maximise over prices outside, and minimise over plans inside. In the "
                   "original order, the prices choose second, knowing the plan. After the swap, the plan "
                   "chooses second, knowing the prices. This can never raise the value: choosing second, "
                   "knowing the other's choice, can only help.",
        "sd_game": "A small table shows why. The rows are plans, which want a small value. The columns are "
                   "prices, which want a large value. The first row holds 1 and 4, the second row holds 3 and "
                   "2. If the plan chooses first, the prices answer with the largest entry of its row, 4 or 3, "
                   "so the plan takes the second row and gets 3. If the prices choose first, the plan answers "
                   "with the smallest entry of their column, 1 or 2, so the prices take the second column and "
                   "get only 2. Choosing second helps.",
        "sd_deep": "So the swapped value is at most the original one. We will see in a moment that the swapped "
                   "problem is exactly the price problem, so this easy direction is weak duality again. For "
                   "linear programs, the swap changes nothing at all. That is the deep part, and the course "
                   "book proves it.",
        "sd_inner": "The inner minimum is easy. Remember that the rules were removed: P only has to be "
                    "nonnegative, so amounts can be as large as we like. If some slack is negative, piling "
                    "goods on that route sends the value down to minus infinity. If no slack is negative, the "
                    "best is to send nothing, and what remains is the bill.",
        "sd_result": "So the company maximises the bill over prices with no negative slack, which means "
                     "admissible prices. The dual problem has appeared, and its value equals the cost of the "
                     "cheapest plan.",
        "sd_names": "The transport problem is called the primal problem, and the price problem is its dual.",
    }),
    ("S05_Slackness", {
        "cs_question": "When exactly do the bill and the cost meet? Look back at the chain of weak duality. "
                       "Its only inequality was, on each route: route price times amount, at most cost times "
                       "amount.",
        "cs_rule": "So they are equal exactly when every route is either unused, or has a route price equal to "
                   "its cost. This is complementary slackness: goods travel only on routes where the prices "
                   "are exact.",
        "cs_slack": "The slack of a route is its cost minus its route price: C i j minus f i minus g j. "
                    "Admissible prices have no negative slack. Here is the slack table for our prices.",
        "cs_contact": "The routes with zero slack are called contacts. Now write the amounts of our plan into "
                      "the slack table. Each of the five amounts sits on a slack of 0: every used route is a "
                      "contact. And every route with a positive slack carries nothing.",
        "cs_meaning": "Read it as a fair market. Where goods travel, the company charges exactly the cost. "
                      "Where the company is strictly cheaper than the cost, the route stays empty.",
        "cs_walk_intro": "This gives a way to compute prices from a plan. On each used route, the prices must "
                         "be exact. One price can be chosen freely: adding a number to every loading price and "
                         "subtracting it from every unloading price changes no route price. We will come back "
                         "to this.",
        "cs_walk": "Choose f 1 equal to 1, and walk along the used routes. The route from warehouse 1 to shop "
                   "1 costs 4, so g 1 is 3. The route to shop 3 costs 2, so g 3 is 1. From shop 1 back to "
                   "warehouse 2: f 2 is 6 minus 3, which is 3. Then g 2 is 7 minus 3, which is 4. Finally, f 3 "
                   "is 4 minus 4, which is 0. The used routes connect everything, so the walk reaches all six "
                   "prices.",
        "cs_walk_check": "Then check the four unused routes. From warehouse 1 to shop 2, the slack is 3. From "
                         "2 to 3, it is 4. From 3 to 1, and from 3 to 3, it is 2. All positive. The prices are "
                         "admissible, the bill matches the cost, and the plan is certified.",
        "cs_colleague": "Now take the plan that costs 4.6, from the proof of weak duality.",
        "cs_colleague_walk": "Walk along its routes, starting this time from f 1 equal to 0. This gives "
                             "unloading prices 4 and 2 for shops 1 and 3, then f 3 equal to 1, then g 2 equal "
                             "to 3, then f 2 equal to 4.",
        "cs_violation": "Check the unused routes. From warehouse 2 to shop 1, the route price is 4 plus 4, "
                        "which is 8, but the cost is only 6. The slack is minus 2. These prices are not "
                        "admissible, so they certify nothing. Their bill is 4.6, more than the 4.4 of our "
                        "plan: that alone shows that they cannot be admissible.",
        "cs_cycle": "The negative slack even shows how to improve. Move a small amount epsilon around a cycle "
                    "of routes: start from the route with negative slack, and close a loop using only used "
                    "routes. Add epsilon from warehouse 2 to shop 1, and remove it from warehouse 1 to shop 1. "
                    "Add it from warehouse 1 to shop 3, and remove it from warehouse 3 to shop 3. Add it from "
                    "warehouse 3 to shop 2, and remove it from warehouse 2 to shop 2. Every row sum and every "
                    "column sum stays the same.",
        "cs_cycle_cost": "The cost changes by 6, minus 4, plus 2, minus 3, plus 4, minus 7: minus 2 per unit "
                         "of epsilon. That is exactly the slack of the new route.",
        "cs_cycle_why": "Why the slack? Around a closed cycle, every price f and g appears once with a plus "
                        "and once with a minus, so the cost change is the sum of the slacks, with their signs. "
                        "The other five routes of the cycle are used by the plan, so their slack is zero. Only "
                        "the new route counts: its slack is minus 2.",
        "cs_cycle_end": "Epsilon can grow until a route runs empty. The cycle removes from routes carrying "
                        "0.4, 0.1 and 0.3, so epsilon can reach 0.1. The cost drops by 0.2, to 4.4: this is "
                        "our optimal plan.",
        "cs_simplex": "Repeating these steps, compute prices, find a negative slack, move goods around a "
                      "cycle, is the idea of the simplex method for transport problems.",
    }),
    ("S06_Rates", {
        "ra_gauge": "Optimal prices are never unique. Add any number s to every loading price, and subtract s "
                    "from every unloading price. Every route price stays the same. The bill changes by s times "
                    "the total supply, minus s times the total demand. Both totals are 1, so nothing changes.",
        "ra_gauge_ex": "The linear-program solver actually returned loading prices 0, 2 and minus 1, and "
                       "unloading prices 4, 5 and 2: ours, with every loading price lowered by 1 and every "
                       "unloading price raised by 1. A negative price is allowed: it is a discount.",
        "ra_rate": "Prices also have a meaning: they are rates. Move an amount t of supply from warehouse 2 to "
                   "warehouse 1, and solve the transport problem again for each t between minus 0.5 and 0.3. A "
                   "negative t moves supply the other way.",
        "ra_rate_plot": "Near t equal to 0, the optimal cost is a straight line, with slope minus 2. That is f "
                        "1 minus f 2: 1 minus 3. It is a difference of prices, so the shift does not matter.",
        "ra_rate_why": "Why? For small t, the plan can absorb the change on its own routes: warehouse 1 sends "
                       "t more to shop 1, and warehouse 2 sends t less to shop 1. This plan still uses only "
                       "zero-slack routes, and the prices stay admissible, since the rule does not involve the "
                       "supplies. So the prices still certify the plan, and the optimal cost equals their "
                       "bill, which changes by f 1 times t, minus f 2 times t.",
        "ra_kinks": "Further away, the slope changes. Going left, warehouse 1 has less to ship. At t equal to "
                    "minus 0.3, its route to shop 1 runs empty, and the plan must reroute. Warehouse 1 sends "
                    "less to shop 3, which saves 2. Warehouse 3 sends more to shop 3, at 3, and less to shop "
                    "2, which saves 4. And warehouse 2 sends more to shop 2, at 7. Per unit: minus 2, plus 3, "
                    "minus 4, plus 7, which is 4. Each unit moved to the left costs 4 more, so the slope there "
                    "is minus 4.",
        "ra_kinks_right": "Going right, warehouse 2 has less to ship. At t equal to 0.1, its route to shop 1 "
                          "runs empty. Beyond that, warehouse 1 takes over part of shop 2 from warehouse 2: it "
                          "pays 8 more and saves 7, so 1 per unit. The slope there is plus 1. Prices confirm "
                          "both slopes: walking along the new routes gives f 1 minus f 2 equal to minus 4 on "
                          "the left and plus 1 on the right, with no negative slack.",
        "ra_convex": "The optimal cost is the largest of the admissible bills. Each bill adds up the supplies "
                     "and demands, each times a fixed price, so it is a straight line in the supplies. The "
                     "largest of straight lines is a convex function: shaped like a bowl, with every chord "
                     "above the graph. So the optimal cost is convex in the supplies and demands.",
        "ra_recap": "Recap of chapter 2. Prices are admissible when every route price is at most its cost. Any "
                    "admissible bill is at most any plan's cost, so a matching bill certifies a plan. The best "
                    "bill equals the cheapest cost. Goods travel only on zero-slack routes. Prices are defined "
                    "up to a shift, and they are rates of change of the optimal cost.",
    }),
    # ------------------------------------------------------------------ chapter 3: distributions
    ("S07_General", {
        "ge_title": "Chapter 3: duality for distributions. Everything carries over, from tables to "
                    "distributions.",
        "ge_dist": "A distribution on the line spreads a total mass of 1 over places. It can be smooth, "
                   "described by a density, a curve whose area between two places is the mass there. Or it can "
                   "be made of atoms: point masses at a few places. We call the source alpha, and the target "
                   "beta.",
        "ge_running": "Our running example. Alpha is uniform on the interval from 0 to 1: a flat block of "
                      "height 1. Beta puts a mass of one third at 0, and two thirds at 1.",
        "ge_cost": "Moving a unit of mass from x to y costs the squared distance: x minus y, squared. We write "
                   "it c of x y. The cheapest cost for this cost function is called W two squared: the square "
                   "of the Wasserstein distance W two, from Lecture 3.",
        "ge_plan": "On the line, for this cost, the optimal plan keeps the mass in order. Lecture 3 showed "
                   "this, and the prices at the end of this chapter will prove it again. So the leftmost third "
                   "of the block goes to 0, and the rest goes to 1.",
        "ge_plan_cost": "Its cost: the integral of x squared from 0 to one third, plus the integral of 1 minus "
                        "x, squared, from one third to 1. That is 1 over 81, plus 8 over 81: 1 ninth.",
        "ge_coupling": "For distributions, a plan is described by a coupling: a distribution over pairs x y, "
                       "saying how much mass goes from near x to near y. Each arrow of our plan becomes a "
                       "point of the square of pairs, and the plan becomes two segments. The marginals of a "
                       "coupling must be alpha and beta. This means: for every interval, the pairs whose x "
                       "lies in it carry the mass that alpha gives to it, and the pairs whose y lies in it "
                       "carry the mass that beta gives to it.",
        "ge_prices": "Prices become functions: a loading price f of x at each source point, and an unloading "
                     "price g of y at each target point. They are admissible when f of x plus g of y is at "
                     "most c of x y, for every source point x and every target point y.",
        "ge_bill": "The bill is the integral of f against alpha, plus the integral of g against beta. The "
                   "integral of f against alpha is the average of f over the mass of alpha. For a density, it "
                   "is the integral of f times the density. For atoms, it is the sum of f at each atom, times "
                   "its mass.",
        "ge_weak": "Weak duality has the same proof. Since the coupling has marginals alpha and beta, "
                   "averaging f of x over the coupling gives the integral of f against alpha: cut the line "
                   "into small intervals, and each one carries the same mass under both. In the same way, "
                   "averaging g of y gives the integral of g against beta. So the bill is the average of f of "
                   "x plus g of y over the coupling. And that is at most the average cost.",
        "ge_theorem": "Kantorovich's duality theorem is proved in the course book. Suppose the places where "
                      "alpha and beta live are compact, meaning closed and bounded, like the interval from 0 "
                      "to 1. Suppose the cost is continuous. Then the cheapest coupling costs exactly the "
                      "largest admissible bill. Best prices exist, and they are called Kantorovich potentials.",
        "ge_theorem2": "For the squared distance, the same holds on the whole line, or in the plane, as long "
                       "as both distributions have a finite average squared distance to the origin.",
        "ge_example_g": "Here are potentials for the running example. The target lives on the two points 0 and "
                        "1, so g has just two values: g of 0 is 0, and g of 1 is one third.",
        "ge_example_f": "On the source side, f of x is the smaller of two parabolas: x squared, and the square "
                        "of the difference x minus 1, lowered by one third. They cross at x equal to one third.",
        "ge_example_adm": "These prices are admissible. f is the smaller of the two parabolas, so it is at "
                          "most each of them. Being at most the first says that f of x plus g of 0 is at most "
                          "x squared, the cost of going to 0. Being at most the second says that f of x plus g "
                          "of 1 is at most the square of x minus 1, the cost of going to 1.",
        "ge_example_bill": "The integral of f over the interval has three parts: 1 eighty-first under x "
                           "squared, up to one third; 8 eighty-firsts under the square of x minus 1, after one "
                           "third; and minus a strip of width two thirds and height one third, which is 2 "
                           "ninths. In total, minus 1 ninth. The target part of the bill is one third times 0, "
                           "plus two thirds times one third: 2 ninths. The bill is 1 ninth, the cost of our "
                           "plan. The plan is certified. Where these prices come from is the subject of "
                           "chapter 4.",
    }),
    ("S08_Slack", {
        "sl_def": "The slack is now a function of two variables: c of x y, minus f of x, minus g of y. It is "
                  "never negative. Picture it as a shade over the square of pairs, dark where it is zero. In "
                  "the running example, only the two lines y equal to 0 and y equal to 1 matter.",
        "sl_rule": "Complementary slackness carries over too, as the book shows. Fix optimal prices f and g. "
                   "Then every optimal coupling puts mass only where their slack is zero, by the argument of "
                   "chapter 2: its cost equals their bill. This zero set is called the contact set.",
        "sl_running": "Plot the slack along each of the two lines. For going to 0, it is zero on the first "
                      "third, then it rises. For going to 1, it falls to zero at one third, and stays at zero "
                      "after that.",
        "sl_running_plan": "So the first third can only go to 0, and the rest only to 1. The contact set is "
                           "exactly our plan.",
        "sl_bells": "A smooth example on the whole line. Move the standard bell curve, with mean 0 and "
                    "standard deviation 1, onto a bell with mean 1 and standard deviation 2. The standard "
                    "deviation measures the spread around the mean. One can check that these are potentials: f "
                    "of x equals minus x squared, minus 2 x. And g of y equals y squared, minus half the "
                    "square of y minus 1.",
        "sl_bells_slack": "Their slack is half the square of the quantity y minus 1 minus 2 x. It is zero "
                          "exactly on the line y equals 1 plus 2 x: a valley in the landscape.",
        "sl_bells_map": "That line is the optimal map, as we check next: it sends each x to 1 plus 2 x, which "
                        "stretches the first bell by 2 and shifts it by 1, exactly onto the second. All the "
                        "mass moves along the valley, where the slack is zero.",
        "sl_bells_bill": "Let us check that the bill meets the cost. The standard deviation squared is the "
                         "average squared distance to the mean, so the average of a square is the mean squared "
                         "plus the standard deviation squared. Under the first bell, x squared averages 0 plus "
                         "1, and x averages 0, so f averages minus 1. Under the second bell, y squared "
                         "averages 1 plus 4, which is 5, and the square of y minus 1 averages 4, so g averages "
                         "3. The bill is minus 1 plus 3: 2. The map moves x by 1 plus x, which has mean 1 and "
                         "standard deviation 1, so its square averages 1 plus 1: also 2.",
        "sl_forbid": "Notice what optimal potentials do. They do not move any mass. They forbid: every pair "
                     "with positive slack is a route that no optimal plan uses. The plan can only live on the "
                     "floor of the valley.",
        "sl_recap": "Recap of chapter 3. For distributions, prices are functions, admissible when f of x plus "
                    "g of y never exceeds the cost. With compact spaces and a continuous cost, the cheapest "
                    "coupling costs the largest bill. The best prices are Kantorovich potentials. The plan "
                    "lives where the slack is zero.",
    }),
    # ------------------------------------------------------------------ chapter 4: c-transforms
    ("S09_CTransform", {
        "ct_title": "Chapter 4: c-transforms, or the best answer to a price list.",
        "ct_question": "Suppose the loading prices f are fixed. What are the best unloading prices? We want "
                       "each g j as large as possible, while every route into shop j stays admissible.",
        "ct_discrete": "The rule says that g j is at most C i j minus f i, for every warehouse i. The largest "
                       "allowed value is the minimum over i. So subtract f i from row i of the cost matrix, "
                       "and take the minimum of each column.",
        "ct_example": "With f equal to 0, the column minima are 4, 4 and 2: the cheap prices of chapter 2. "
                      "With f equal to 1, 3 and 0, the column minima are 3, 4 and 1: exactly our best g.",
        "ct_def": "For distributions it is the same. The c-transform of f, written f with a superscript c, is "
                  "a function of the target point y: the smallest value of c of x y minus f of x, over all "
                  "source points x. In the other direction, the transform that goes back is written with a "
                  "superscript c-bar: the c-bar-transform of g is the smallest value of c of x y minus g of y, "
                  "over all target points y. It gives the best loading prices for the unloading prices g.",
        "ct_envelope": "Here is a picture. Take a source made of five points, x 1 to x 5, with prices f 1 to f "
                       "5. For each point, draw the curve c of x i y minus f i, as a function of y. With the "
                       "distance as cost, each curve is a V. The c-transform is their lower envelope: the "
                       "lowest curve at each y.",
        "ct_envelope2": "With the squared distance as cost, each curve is a parabola, and the lower envelope "
                        "is made of pieces of parabolas.",
        "ct_running": "In the running example, the target points are 0 and 1, with g of 0 equal to 0 and g of "
                      "1 equal to one third. The best loading price at x is the smaller of x squared, minus 0, "
                      "and the square of the difference x minus 1, minus one third. That is exactly the f of "
                      "chapter 3.",
        "ct_running2": "The other way round, the c-transform of this f gives back 0 at y equal to 0, a minimum "
                       "reached on the first third, and one third at y equal to 1, a minimum reached after one "
                       "third. Each price list is the best answer to the other.",
    }),
    ("S10_SemiDual", {
        "sd2_improve": "Replacing g by the c-transform of f never lowers the bill. The c-transform is the "
                       "largest admissible answer, so it is at least g at every point, and the masses are not "
                       "negative. And the pair stays admissible by construction. So nothing is lost by always "
                       "taking g equal to the c-transform of f.",
        "sd2_semidual": "The dual problem then depends on f alone: maximise the integral of f against alpha, "
                        "plus the integral of its c-transform against beta. This is called the semi-dual. Two "
                        "unknown functions have become one.",
    }),
    ("S11_Algebra", {
        "al_intro": "Exercise 3 of the sheet collects four rules of c-transforms. They all follow from one "
                    "fact: a minimum is below each of its terms.",
        "al_i": "Rule 1: if f is below another price list h everywhere, then the c-transform of f is above "
                "that of h. Higher loading prices leave less room for the unloading prices.",
        "al_ii": "Rule 2: transforming f, then transforming back, can only raise it. Here is why. For any x "
                 "and y, the c-transform of f at y is at most c of x y minus f of x, since a minimum is below "
                 "each term. Move the terms around: f of x is at most c of x y minus the c-transform at y, for "
                 "every y. So f of x is below the minimum over y of the right side, which is exactly the "
                 "transform back, at x.",
        "al_iii": "Rule 3 is the same with the two sides exchanged: transforming g with c-bar, then with c, "
                  "can only raise g.",
        "al_iv": "Rule 4: a third transform brings nothing new. Rule 2 says that f is below its double "
                 "transform. Rule 1 then says that the c-transform of f is above the triple transform. And "
                 "rule 3, applied to the c-transform of f, gives the opposite inequality. So the two are equal.",
        "al_example": "A check on three points, 0, 1 and 2, with the distance as cost. Both x and y range over "
                      "these three points: rows are x, columns are y. Take f equal to 0, 2 and 1. The table of "
                      "c minus f has column minima minus 1, minus 2 and minus 1. That is the c-transform of f.",
        "al_example2": "Transform back: we get 1, 2 and 1, which is above f, as rule 2 says. Transform once "
                       "more: minus 1, minus 2 and minus 1. That is the c-transform of f again, as rule 4 says.",
        "al_meaning": "So we can improve f once more: replace it by its double transform. It is higher, by "
                      "rule 2, and its best answer is unchanged, by rule 4, so the bill can only grow.",
        "al_closed": "A price list that is the c-bar-transform of something is called c-concave. So best "
                     "prices can be chosen as a c-concave f, together with its c-transform. The name will make "
                     "sense in chapter 5.",
    }),
    ("S12_Alternate", {
        "alt_idea": "This suggests an algorithm. Start from some f. Take its best answer g, then the best "
                    "answer to g, and so on. Each step can only raise the bill. Does it reach the optimum?",
        "alt_run": "Try it on the shipping example, from f equal to 0. The best answer is g equal to 4, 4 and "
                   "2, with a bill of 3.6. The best answer to that is f equal to 0, 2 and 0, with a bill of "
                   "4.2.",
        "alt_stuck": "The next best answer gives back g equal to 4, 4 and 2. Nothing moves any more. The bill "
                     "is stuck at 4.2, below the optimum of 4.4.",
        "alt_why": "Why? Raising f 1 alone would break two routes that are already tight. The improvement "
                   "needs a joint move: raise f 1 and f 2 by 1, and lower g 1 and g 3 by 1. This lands exactly "
                   "on the best prices, 1, 3 and 0, and 3, 4 and 1, so it is admissible. The bill gains 0.2. "
                   "Changing one side at a time cannot find this move.",
        "alt_start": "The outcome even depends on where it starts. From f equal to 0, 0 and 1, it stalls at "
                     "4.0. From f equal to 1, 0 and 0, it happens to reach 4.4.",
        "alt_sinkhorn": "The cure is to replace the hard minimum by a soft one: instead of keeping only the "
                        "smallest value, take a weighted average, in which the values close to the smallest "
                        "count far more than the others. This is called entropic regularisation. Then "
                        "alternating best answers becomes Sinkhorn's algorithm, and it converges: not exactly "
                        "to 4.4, but to the optimum of the softened problem, which is close to it when the "
                        "softening is small. That is the subject of Lecture 7.",
    }),
    ("S13_Lipschitz", {
        "lip_def": "One more property, which matters for the theory and for chapter 7. A function is called "
                   "L-Lipschitz when its graph is never steeper than slope L: between two points, it changes "
                   "by at most L times their distance.",
        "lip_claim": "The lemma: a lower envelope of L-Lipschitz curves is itself L-Lipschitz, however many "
                     "curves there are.",
        "lip_proof": "Why? Take two points, y and y prime, and let curve i be the lowest one at y. At y prime, "
                     "the envelope is at most curve i, which is at most its value at y plus L times the "
                     "distance. That is the envelope at y, plus L times the distance. Exchange y and y prime: "
                     "the bound holds both ways. With infinitely many curves, take one that is almost lowest: "
                     "the argument is the same.",
        "lip_meaning": "Apply this to the curves c of x y minus f of x. If the cost changes by at most L times "
                       "the distance when y moves, for every x, then every c-transform is L-Lipschitz, "
                       "whatever f is. With the distance as cost, L is 1: when y moves, its distance to x "
                       "changes by at most the length of the move. So every c-transform is 1-Lipschitz.",
        "lip_theory": "This is the key to proving that best prices exist. The candidates can be taken as "
                      "c-transforms, which all share the Lipschitz constant of the cost. On a bounded space, "
                      "after a shift, they are also bounded. A theorem of analysis says that from any sequence "
                      "of such functions, one can extract a sub-sequence that converges. Take prices whose "
                      "bills approach the best value: their limit reaches it.",
        "lip_recap": "Recap of chapter 4. The c-transform of f is the best answer to it: column minima, or a "
                     "lower envelope. One potential is enough: the semi-dual. A third transform brings nothing "
                     "new, and best prices can be chosen c-concave. Alternating best answers can stall. And "
                     "c-transforms are as regular as the cost.",
    }),
    ("S14_Recap1", {
        "rc1_title": "Summary of part 1.",
        "rc1_certify": "A transport plan can be certified by prices. When an admissible bill equals the cost "
                       "of a plan, both are optimal.",
        "rc1_duality": "The cheapest cost equals the largest admissible bill. This is Kantorovich duality: "
                       "always for tables, and under mild conditions for distributions.",
        "rc1_slack": "With optimal prices, goods travel only where the slack is zero. Potentials do not move "
                     "mass: they forbid routes.",
        "rc1_ctrans": "The best answer to a price list is its c-transform, a lower envelope. So one potential "
                      "is enough.",
        "rc1_next": "Part 2 shows what this gives: Brenier's theorem, transport onto finitely many points, the "
                    "W one distance, and Wasserstein GANs, a way to train generative networks.",
    }),
    # ================================================================== PART 2: what duality gives
    ("S15_Intro2", {
        "i2_hello": "This is part 2 of the film on Lecture 4 of the course Optimal Transport for Machine "
                    "Learning: what duality gives.",
        "i2_recall": "A reminder of part 1. Prices f and g are admissible when f of x plus g of y never "
                     "exceeds the cost, c of x y. The bill is the integral of f against the source alpha, plus "
                     "the integral of g against the target beta. The cheapest plan costs exactly the largest "
                     "admissible bill.",
        "i2_recall2": "With optimal prices, goods travel only where the slack, the cost minus f minus g, is "
                      "zero. And the best g for a given f is the c-transform of f: the smallest value of c of "
                      "x y minus f of x, over x.",
        "i2_running": "Two examples will come back. The shipping example: three warehouses, three shops, "
                      "cheapest cost 4.4. And the running example: a uniform block on the interval from 0 to "
                      "1, sent onto one third at 0 and two thirds at 1, with cost 1 ninth for the squared "
                      "distance.",
        "i2_plan": "Here is the plan of part 2. Chapter 5: Brenier's theorem, proved with duality. Chapter 6: "
                   "transport onto finitely many points, and Laguerre cells. Chapter 7: the W one distance and "
                   "its dual. Chapter 8: generative models and Wasserstein GANs.",
    }),
    # ------------------------------------------------------------------ chapter 5: Brenier
    ("S16_Brenier", {
        "br_title": "Chapter 5: Brenier's theorem.",
        "br_map": "A coupling may split mass: one source point sends parts of its mass to several targets. A "
                  "transport map never splits: each source point x goes to a single point, T of x.",
        "br_statement": "Brenier's theorem is about the squared distance, in any dimension, for distributions "
                        "with a finite average squared distance to the origin. If the source has a density, "
                        "then the optimal coupling is a map, it is unique, and it is the gradient of a convex "
                        "function, phi. Gradients are explained next.",
        "br_density": "Having a density means that the mass is spread out: no single point, line, or other set "
                      "of zero volume carries any mass.",
        "br_convex": "A reminder. A function is convex when its graph is shaped like a bowl: every chord lies "
                     "above the graph. Equivalently, the graph lies above each of its tangent lines.",
        "br_gradient": "For a function of several variables, there is one slope per coordinate: how fast phi "
                       "changes when only that coordinate moves. The gradient of phi at x is the vector of "
                       "these slopes. It points in the direction in which phi climbs fastest. On the line, the "
                       "gradient is just the derivative, and for a convex function it never decreases.",
        "br_line": "So on the line, Brenier's map never decreases: it keeps the order of the mass, as we used "
                   "in chapter 3.",
        "br_steps": "The proof uses duality, in four steps. One: simplify the cost. Two: meet the Legendre "
                    "transform. Three: show that the potential is convex. Four: read the map off the contact "
                    "set.",
    }),
    ("S17_Simplify", {
        "co_expand": "Step one. Expand the squared distance: x minus y, squared, equals x squared, plus y "
                     "squared, minus 2 times the dot product of x and y. For vectors, x squared means the "
                     "squared length of x, and the dot product multiplies the coordinates pair by pair, and "
                     "adds. On the line, it is just x times y.",
        "co_constant": "Under any coupling, the average of x squared is the same: it only depends on alpha. "
                       "The same holds for y squared and beta. So only the last term differs from one coupling "
                       "to another.",
        "co_max": "Minimising the cost is the same as maximising the average of the dot product of x and y "
                  "over the coupling. The best coupling pairs points whose dot product is large: on the line, "
                  "large values of x with large values of y, as far as the masses allow.",
        "co_prices": "Translate the prices too. Write f of x as x squared minus 2 phi of x, and g of y as y "
                     "squared minus 2 psi of y. Then the rule, f plus g at most the cost, becomes: phi of x "
                     "plus psi of y at least the dot product of x and y.",
        "co_bill": "The company's problem turns around: maximising the bill becomes minimising the integral of "
                   "phi against alpha, plus the integral of psi against beta.",
        "co_running": "In the running example, phi is x squared minus f, all divided by 2. This gives phi of x "
                      "equal to the larger of 0 and x minus one third: flat, then with slope 1. And psi of 0 "
                      "is 0, psi of 1 is one third.",
    }),
    ("S18_Legendre", {
        "le_question": "Step two. For a given phi, what is the best psi? It must satisfy psi of y at least x "
                       "times y minus phi of x, for every source point x, here every x between 0 and 1. The "
                       "smallest such psi is the largest value of x times y minus phi of x, over x.",
        "le_name": "This is called the Legendre transform of phi, written phi star. It is exactly the "
                   "c-transform, rewritten in the new prices: the c-transform of f at y equals y squared, "
                   "minus 2 phi star of y.",
        "le_picture": "A picture, on the line. Fix a slope y, and draw the line through the origin with slope "
                      "y. Phi star of y is the largest height of this line above the graph of phi, negative if "
                      "the line stays below. Yes, y is now used as a slope: we will see that a point x is sent "
                      "to a slope of phi at x.",
        "le_tangent": "For a convex phi, the gap is largest where the graph runs parallel to the line: where "
                      "the slope of phi equals y. Equivalently, the tangent line with slope y crosses the "
                      "vertical axis at minus phi star of y.",
        "le_example": "An example on the whole line: phi of x equals half of x squared. The gap, x times y "
                      "minus half of x squared, is largest at x equal to y. So phi star of y is half of y "
                      "squared.",
        "le_running": "For the running example's phi, with x between 0 and 1, and a slope y between 0 and 1, "
                      "the gap is largest at the kink, x equal to one third. So phi star of y is y over 3: 0 "
                      "at y equal to 0, and one third at y equal to 1. That is exactly psi.",
        "le_convex": "Phi star is always convex. For each x, x times y minus phi of x is a straight line in y, "
                     "and the largest of straight lines is convex, as in chapter 2.",
        "le_fy": "By construction, phi of x plus phi star of y is at least x times y, for every pair. This is "
                 "the Fenchel-Young inequality. Equality holds exactly when the gap is largest at x. Then the "
                 "line of slope y through the point of the graph above x stays below the graph. We say that y "
                 "is a slope of phi at x.",
        "le_subgradient": "Where phi is smooth, there is only one such slope: its derivative. At a kink, there "
                          "are many: the slopes of all the lines through that point that stay below the graph. "
                          "They form the subdifferential. For our phi at one third, it is every slope from 0 "
                          "to 1.",
        "le_double": "One more classical fact. A convex function whose graph has no breaks is the Legendre "
                     "transform of its own Legendre transform: phi star star equals phi. It is the counterpart "
                     "of the round-trip rules of chapter 4.",
    }),
    ("S19_BrenierProof", {
        "bp_convex": "Step three. Best prices can be chosen with psi equal to phi star, and phi equal to psi "
                     "star, as in chapter 4. So phi is a Legendre transform, and therefore convex. Back in the "
                     "original prices, f is x squared minus twice a convex function: apart from the x squared, "
                     "a concave function. That is where the name c-concave comes from.",
        "bp_contact": "Step four. The optimal coupling lives on the contact set, where the slack is zero. In "
                      "the new prices, that is where phi of x plus phi star of y equals x times y. By "
                      "Fenchel-Young, this means that y is a slope of phi at x.",
        "bp_smooth": "Where phi has no kink, it has only one slope: its gradient. There, the contact set "
                     "allows a single destination: y equals the gradient of phi at x.",
        "bp_ae": "And kinks are rare. A theorem says that the kinks of a convex function fill zero volume. On "
                 "a segment of the line, for example, the slope never decreases and stays in a bounded range. "
                 "So, for each size, only finitely many jumps of the slope exceed it, because all the jumps "
                 "together add up to at most the range of the slope. All the kinks can therefore be listed one "
                 "by one. Cover the first by an interval of length epsilon, the second by one of length "
                 "epsilon over 2, and so on: the total length is at most 2 epsilon, as small as we like. Since "
                 "alpha has a density, the kinks carry no mass.",
        "bp_map": "So all source points, except a set carrying no mass, have a single destination. We say: "
                  "almost every point. The coupling is the map T equal to the gradient of phi, with phi "
                  "convex. That is Brenier's theorem.",
        "bp_unique": "Uniqueness comes for free. Fix one optimal pair of potentials. By complementary "
                     "slackness, every optimal coupling lives on its contact set, so every optimal coupling is "
                     "this same map.",
        "bp_running": "The running example shows each step. Phi is flat on the first third: slope 0, so those "
                      "points go to 0. After one third the slope is 1, so those points go to 1. The kink at "
                      "one third is a single point, which carries no mass.",
        "bp_counter": "Without a density, the theorem fails. Send a single point mass at 0 onto half a mass at "
                      "minus 1 and half at 1. The mass must split: no map can do it. Here phi can be taken as "
                      "the absolute value of x: at its kink, the slopes run from minus 1 to 1, so both targets "
                      "are slopes at 0. All the mass sits exactly on the kink.",
        "bp_ml": "In machine learning, one can model phi by a neural network, a function with many adjustable "
                 "numbers, built to be convex in its input: an input-convex network. Its gradient is then a "
                 "candidate optimal map.",
        "br_recap": "Recap of chapter 5. For the squared distance, only the average dot product matters. The "
                    "c-transform becomes the Legendre transform, so the potential phi is convex. The coupling "
                    "lives where y is a slope of phi at x. A density rules out the kinks, so the optimal "
                    "coupling is the map T equal to the gradient of phi.",
    }),
    # ------------------------------------------------------------------ chapter 6: semi-discrete
    ("S20_SemiDiscrete", {
        "sm_title": "Chapter 6: semi-discrete transport. The source has a density, the target has finitely "
                    "many points.",
        "sm_example": "Think of a population spread over a region, to be served by m depots. Depot j sits at "
                      "the point y j, and must serve a share b j of the population.",
        "sm_v": "The unloading prices are now just m numbers, one per depot. Following the lecture, we write "
                "them v 1 to v m: v j is the price at depot j.",
        "sm_f": "This time we keep the target's prices, and take the loading prices as their best answer, the "
                "c-bar-transform. It is convenient, because the target has only m points. So f of x is the "
                "smallest value, over the depots, of c of x y j minus v j.",
        "sm_E": "The semi-dual becomes a function of m numbers: E of v equals the integral of this minimum "
                "against alpha, plus the sum of v j times b j. We maximise E. An optimisation over functions "
                "has become one over m numbers.",
        "sm_cells": "At each point x, one depot achieves the minimum. The points that choose depot j form its "
                    "Laguerre cell. Each point goes to the depot where the cost of the trip, minus the depot's "
                    "price, is smallest.",
        "sm_voronoi": "If all the prices are equal, each point simply goes to its nearest depot. These cells "
                      "are called Voronoi cells. With the squared distance, the wall between two cells is a "
                      "straight line, because the squared terms of x cancel. So in the plane, Laguerre cells "
                      "are polygons, just like Voronoi cells.",
        "sm_bonus": "Careful with the sign: the price v j is subtracted. So raising v j makes depot j look "
                    "cheaper to every point: its cell grows, and its neighbours shrink.",
        "sm_running": "In the running example, the depots are 0 and 1. With prices v 1 and v 2, the wall "
                      "between the two cells sits at one half, plus half the difference v 1 minus v 2. With "
                      "equal prices, the wall is at one half: the cell of 0 holds half of the mass, but it "
                      "should hold only one third.",
    }),
    ("S21_Gradient", {
        "gr_formula": "The derivative of E with respect to v j is b j minus the mass of the cell of depot j: "
                      "the share the depot should serve, minus the share it attracts. The course book proves "
                      "it.",
        "gr_why": "Why? Raise v j by a small amount h. In the cell of depot j, the minimum drops by h. "
                  "Elsewhere it stays the same, except for points near the walls that switch cells. They fill "
                  "a strip of width about h, where the change is at most h, so they only matter to a much "
                  "smaller order. So the integral drops by h times the mass of the cell, while the sum of v j "
                  "times b j rises by h times b j.",
        "gr_concave": "E is concave, shaped like an upside-down bowl, because it is built from minima of "
                      "straight lines. So climbing along the gradient, with small enough steps, leads to the "
                      "top. The top is not unique: adding the same number to every price changes nothing.",
        "gr_optimum": "At the top, the gradient is zero: every cell holds exactly its share. Then sending each "
                      "point to its depot moves alpha onto beta. And every point travels along a contact, "
                      "because its own depot is where the minimum is reached. By complementary slackness, this "
                      "map is optimal.",
        "gr_running": "In the running example, start from prices 0 and 0. The gradient is one third minus one "
                      "half, and two thirds minus one half: minus 1 sixth, and plus 1 sixth. Take one step of "
                      "size 1: each price moves by its entry of the gradient, to minus 1 sixth and plus 1 "
                      "sixth. The wall moves to one third. These are the prices g of chapter 3, lowered by 1 "
                      "sixth.",
        "gr_running2": "Now the cells hold the right masses. E has risen from 1 twelfth to 1 ninth, the "
                       "optimal cost of the running example. A single step suffices here only because a step "
                       "of size 1 happens to move the wall by exactly the missing sixth. In general, many "
                       "steps are needed.",
        "gr_2d": "In the plane: the unit square, with uniform mass, five depots, placed as on the screen, and "
                 "the squared distance as cost. The four depots near the corners must serve shares of 0.1, "
                 "0.15, 0.2 and 0.2. The depot in the centre must serve 0.35. The numbers that follow come "
                 "from a computer simulation.",
        "gr_2d_start": "With equal prices, the cells are Voronoi cells. The central cell holds only 0.16 of "
                       "the mass, instead of 0.35, while the corner cells hold about 0.2 each.",
        "gr_2d_run": "Each step adds 0.3 times the mismatch to the prices: the share minus the mass that the "
                     "cell attracts. The walls slide, and stay straight. The central cell grows, and the "
                     "others adjust.",
        "gr_2d_end": "After 80 steps, the masses match the shares to within one ten-thousandth. E has climbed "
                     "from 0.036 to 0.0511, which is also the transport cost of the final cells: the bill "
                     "meets the cost.",
        "gr_stoch": "Computing the masses of the cells needs integrals. When alpha is only known through "
                    "samples, use stochastic ascent instead. Draw one random point, and find its cell. Raise "
                    "every price by a small step times its share, and lower the price of the chosen depot by "
                    "the same small step. The steps shrink over time.",
        "gr_stoch2": "On average over the draws, this update follows the true gradient: it is a noisy, but "
                     "unbiased, guess. In this example, after 1,000 draws E reaches 0.0506, and after 10,000 "
                     "draws 0.0510, against 0.0511 at the optimum.",
    }),
    ("S22_Quantization", {
        "qu_problem": "A related question is quantization. Given alpha, choose m points, and their weights, so "
                      "that the distance W two to alpha is as small as possible. For example, to represent an "
                      "image with 16 colours, alpha is the cloud of its pixel colours, each colour a point in "
                      "colour space.",
        "qu_free": "If the weights are free, the best ones are easy. For fixed points, the cheapest way to "
                   "send alpha onto them is to send each bit of mass to its nearest point: any other choice "
                   "moves mass farther. So the weights are the masses of the Voronoi cells. In the language of "
                   "Laguerre cells, all prices are equal.",
        "qu_mean": "And for a fixed cell, the best point is its centre of mass, the average position. Recall "
                   "from the two bells: the average squared distance to a point p is the squared distance from "
                   "the mean to p, plus the standard deviation squared. So it is smallest at the mean.",
        "qu_lloyd": "Lloyd's algorithm alternates the two: compute the Voronoi cells, then move each point to "
                    "the centre of its cell. On a cloud of samples, this is the k-means algorithm.",
        "qu_example": "Take uniform mass on the interval from 0 to 1, and two points starting at 0.1 and 0.3. "
                      "After each round, with the points moved and the cells recomputed, the average squared "
                      "distance, W two squared, goes from 0.115 to 0.032, then 0.024, then 0.022. It "
                      "approaches 1 over 48, with the points at one quarter and three quarters.",
        "qu_trap": "Lloyd's algorithm can stop at a bad configuration. Take a rectangle twice as wide as it is "
                   "tall, 2 by 1, with uniform mass, and two points. Splitting it into a left and a right "
                   "square gives an average squared distance of 0.167. Splitting it into a top and a bottom "
                   "half gives 0.354, which is worse. Yet both are fixed points: each point is already the "
                   "centre of its cell.",
        "qu_rate": "And quantization suffers from the curse of dimensionality. In dimension d, m cells that "
                   "share a unit volume each have a width of about one over the d-th root of m. So the "
                   "distance W two only decreases like one over the d-th root of m. In dimension 10, halving "
                   "the distance takes 2 to the power 10, about a thousand, times more points.",
        "sm_recap": "Recap of chapter 6. With finitely many target points, the dual is a concave function of "
                    "one price per point. Its cells are Laguerre cells, or Voronoi cells when the prices are "
                    "equal. The gradient is the mismatch between wanted and attracted mass. Climbing it "
                    "balances the cells and gives the optimal map. Quantization also chooses the points: "
                    "Lloyd's algorithm.",
    }),
    # ------------------------------------------------------------------ chapter 7: W1
    ("S23_KR", {
        "kr_title": "Chapter 7: the W one distance.",
        "kr_recall": "Recall from Lecture 3: W p is the p-th root of the cheapest cost, for the distance to "
                     "the power p. For p equal to 1, there is no root: W one is the cheapest cost for the "
                     "distance itself.",
        "kr_lip": "From chapter 4: with this cost, every c-transform is 1-Lipschitz, and by symmetry the same "
                  "holds for transforms in x. And f can be replaced by its double transform, which is itself a "
                  "transform. So both potentials can be taken 1-Lipschitz: their graphs are never steeper than "
                  "slope 1.",
        "kr_trick": "And for a 1-Lipschitz f, the c-transform is simply minus f. Here the source and the "
                    "target live in the same space, so we may take x equal to y: this gives minus f of y. Any "
                    "other x gives the distance from x to y, minus f of x, which is at least minus f of y, "
                    "because f cannot rise faster than the distance.",
        "kr_theorem": "So the pair f and minus f does the job, and the dual has a single function. W one of "
                      "alpha and beta is the largest value of the integral of f against alpha, minus the "
                      "integral of f against beta, over all 1-Lipschitz f. This is the Kantorovich-Rubinstein "
                      "formula.",
        "kr_meaning": "Read f as a test, which gives a score to each place, with slope at most 1. The "
                      "difference of the average scores under alpha and beta never exceeds W one, and the best "
                      "test reaches it.",
        "kr_running": "Back to the running example, now with the distance as cost. The same ordered plan costs "
                      "the integral of x up to one third, plus the integral of 1 minus x after it. That is 5 "
                      "over 18. Is it optimal for this cost too? A price will tell.",
        "kr_witness": "Take the tent f of x equal to minus the distance from x to one third, with slopes plus "
                      "1 and minus 1. Its average under alpha is minus 5 over 18. Under beta, it is one third "
                      "times minus one third, plus two thirds times minus two thirds: minus 5 ninths. The "
                      "difference is 5 over 18, the cost of the plan. Both are certified.",
    }),
    ("S24_TV", {
        "tv_def": "Another way to compare distributions is the total variation: add up the absolute "
                  "differences of the masses, place by place. For densities, it is the integral of the "
                  "absolute difference. Some books divide it by 2; here we do not.",
        "tv_dual": "It has a dual form too: the largest difference of averages, over test functions between "
                   "minus 1 and 1. W one uses test functions with slope at most 1 instead. Both are called "
                   "dual norms: a norm measures a size, here the size of the difference between two "
                   "distributions.",
        "tv_ex1": "Exercise 1 of the sheet: when the cost is 1 between any two different places, the transport "
                  "cost is half the total variation. The cost is simply the amount of mass that has to move.",
        "tv_ex1_num": "An example on three places: masses 0.5, 0.3 and 0.2, against 0.2, 0.3 and 0.5. Keep the "
                      "common part in place: 0.2, 0.3 and 0.2. That leaves 0.3 to move, at cost 1. The total "
                      "variation is 0.6, and half of it is 0.3.",
        "tv_ex1_price": "Duality gives the matching lower bound. Take the loading price 1 at the place with "
                        "too much mass, and 0 elsewhere, and unloading prices equal to minus the loading "
                        "prices. A route price is then at most 1, and 0 on a route from a place to itself: "
                        "these prices are admissible. Their bill is 0.3 too, so the plan is optimal.",
        "tv_ex2": "Exercise 2: on a finite set of places, W one is squeezed between the total variation times "
                  "half the smallest distance, and the total variation times half the largest distance. The "
                  "reason: at least half the total variation must move, as in exercise 1, and one plan moves "
                  "exactly that much. Each unit travels at least the smallest distance, and at most the "
                  "largest.",
        "tv_ex2_num": "An example on the places 0, 1 and 3, with masses 0.5, 0.3 and 0.2 against 0.2, 0.4 and "
                      "0.4. The total variation is 0.6. To compute W one, move 0.1 from 0 to 1, and 0.2 from 0 "
                      "to 3: the cost is 0.1 plus 0.6, which is 0.7.",
        "tv_ex2_cert": "The 1-Lipschitz test minus x certifies it: its averages are minus 0.9 and minus 1.6, "
                       "which differ by 0.7. And 0.7 lies between the bounds 0.3 and 0.9.",
        "tv_ex2_meaning": "So on a finite set, the two distances agree on which distributions are close.",
        "tv_dirac": "Not on the line. Compare a point mass at 1 over n with a point mass at 0. W one is 1 over "
                    "n, which goes to 0: the mass barely moves. The total variation stays at 2 for every n, "
                    "because the two masses never overlap.",
        "tv_meaning": "Total variation compares masses place by place, and ignores distances. W one measures "
                      "how far the mass must travel. This difference is what the next chapter is about.",
        "w1_recap": "Recap of chapter 7. With the distance as cost, potentials are 1-Lipschitz, and the "
                    "c-transform of f is minus f. So W one is the largest difference of averages over "
                    "1-Lipschitz test functions. Unlike the total variation, W one sees distances.",
    }),
    # ------------------------------------------------------------------ chapter 8: generative models
    ("S25_Generative", {
        "gm_title": "Chapter 8: generative models and Wasserstein GANs. GAN is short for generative "
                    "adversarial network.",
        "gm_model": "A generative model is a network, called the generator, with adjustable numbers inside it: "
                    "its parameters, theta. It turns random noise z, for example drawn from a bell curve, into "
                    "a sample, written T theta of z. Its outputs form a distribution, alpha theta.",
        "gm_data": "The data are n examples, such as n images, each one a point. Putting mass 1 over n on each "
                   "one gives the data distribution, beta.",
        "gm_goal": "Training means choosing theta so that alpha theta is close to beta. This needs a way to "
                   "measure how far apart two distributions are, which can be computed from samples of both.",
        "gm_kl": "The classic choice in statistics is maximum likelihood: choose theta to make the data as "
                 "probable as possible, by maximising the average logarithm of the model's density at the data "
                 "points. This amounts to minimising a measure of mismatch between the data and the model, "
                 "called the Kullback-Leibler divergence. Either way, it needs the density of the model at "
                 "each data point. But a generator that turns a few random numbers into a large image produces "
                 "outputs on a thin surface, with no density at all.",
        "gm_js": "The original GAN trains the generator against a second network, which tries to tell "
                 "generated samples from real ones. When that second network plays perfectly, this adversarial "
                 "game amounts to minimising another divergence, called Jensen-Shannon.",
        "gm_js_def": "Here is its definition. Let m be the average of the two densities, p and q. Average the "
                     "logarithm of the ratio p divided by m, weighted by p, and do the same for q. "
                     "Jensen-Shannon is half of the sum. Since a density is at most twice the average, each "
                     "logarithm is at most log 2, and so is the divergence.",
        "gm_saturate": "But it saturates. Compare a uniform block from t to 1 plus t with a uniform block from "
                       "0 to 1. Where they overlap, the densities agree and contribute nothing. Each of the "
                       "two parts without overlap has length t, and contributes half of t times log 2. So "
                       "Jensen-Shannon equals t times log 2, until the blocks separate at t equal to 1. After "
                       "that, it stays at log 2 for ever.",
        "gm_flat": "Once the blocks are apart, the loss is flat, and a flat loss gives the generator no "
                   "direction: moving closer does not change it. W one, in contrast, equals t: it keeps "
                   "decreasing, all the way to the data.",
        "gm_dirac": "The same holds for two point masses, with sums in place of integrals. Jensen-Shannon is "
                    "log 2 for any nonzero separation, while W one is the separation itself.",
    }),
    ("S26_WGAN", {
        "wg_loss": "A Wasserstein GAN uses W one as its loss, through the dual formula. It minimises over "
                   "theta the largest value, over 1-Lipschitz f, of the average of f on the data, minus the "
                   "average of f on the generated samples. The data come first here; replacing f by minus f "
                   "shows that the order does not matter.",
        "wg_critic": "This function f is called the critic. It is a Kantorovich potential: it gives high "
                     "scores to the data and low scores to the generated samples, with a slope of at most 1.",
        "wg_alt": "Training alternates. A few steps improve the critic, a second network, to widen the gap. "
                  "Then one step changes the generator's parameters, to shrink the gap: each generated sample "
                  "moves up the slope of the critic.",
        "wg_toy": "A small example in the plane. Thirty data points lie on an arc, in blue. Thirty generated "
                  "points start far away, in orange. Here the critic is computed exactly, instead of by a "
                  "network: a linear program finds its values at the sixty points, with every difference at "
                  "most the distance. Between them, we take the smallest function with slope at most 1 that "
                  "has these values.",
        "wg_toy_critic": "The critic is low around the generated points and high on the data. A generated "
                         "point and its partner in the optimal plan form a contact: their values differ by "
                         "exactly their distance. Since the slope is at most 1, the critic rises at slope "
                         "exactly 1 along the segment between them. So, at the generated point, the uphill "
                         "direction points straight at the partner.",
        "wg_toy_steps": "Each generated point takes a step of 0.45 straight toward its partner. The plan's "
                        "cost falls by 0.45, and so does the bill, since the critic rises by 0.45 at each "
                        "moved point. Bill and cost still match, so W one drops by exactly 0.45: from 2.53 to "
                        "2.08, 1.63 and 1.18. A point closer to its partner than 0.45 simply lands on it, so "
                        "the later drops are smaller: W one goes on to 0.76, 0.40 and 0.16, and keeps falling "
                        "with more steps.",
        "wg_clip": "In a real GAN, the hard part is to keep the critic 1-Lipschitz. The original method clips "
                   "every parameter of the critic network, every weight, to a small interval. The course book "
                   "calls this a proxy: the resulting slope bound depends on the architecture, and it is not 1.",
        "wg_gp": "A later method adds a gradient penalty to the critic's objective. The length of the critic's "
                 "gradient is its steepest slope. The penalty is lambda, a weight chosen by the user, times "
                 "the square of the gap between this steepest slope and 1, at random points between data and "
                 "samples.",
        "wg_caveat": "Either way, the critic is a network trained for a few steps, so the loss only "
                     "approximates W one. What the theory describes is the target: a Kantorovich potential.",
        "wg_recap": "Recap of chapter 8. A generator turns noise into samples. Maximum likelihood needs a "
                    "density, and Jensen-Shannon stays at log 2 for separated distributions, so it gives no "
                    "direction. W one shrinks with the distance. A Wasserstein GAN trains a 1-Lipschitz "
                    "critic, a Kantorovich potential, and moves the generated samples uphill along it.",
    }),
    ("S27_Summary", {
        "sum_title": "Summary of Lecture 4.",
        "sum_dual": "Every transport problem has a dual: prices whose route prices never exceed the cost. The "
                    "best bill equals the cheapest cost, and matching values certify each other.",
        "sum_slack": "Complementary slackness: with optimal potentials, mass travels only where the slack is "
                     "zero. Potentials forbid routes.",
        "sum_ctrans": "The c-transform is the best answer to a price list. One potential is enough, and it is "
                      "as regular as the cost.",
        "sum_brenier": "For the squared distance, the c-transform becomes the Legendre transform after a "
                       "change of prices, and the optimal map is the gradient of a convex function: Brenier's "
                       "theorem.",
        "sum_semi": "With finitely many target points, the dual is a concave function of one price per point, "
                    "maximised by balancing Laguerre cells.",
        "sum_w1": "With the distance as cost, the dual runs over 1-Lipschitz functions. W one sees distances "
                  "where total variation and Jensen-Shannon do not, which makes it a useful loss for "
                  "generative models.",
        "sum_next": "The next lecture, Lecture 5, turns to sliced optimal transport: comparing distributions "
                    "in many dimensions through their projections onto lines. Thank you for watching.",
    }),
]

NARRATION = {k: v for _, beats in SCENES for k, v in beats.items()}
assert len(NARRATION) == sum(len(b) for _, b in SCENES), "two beats share a key"
SCENE_ORDER = [name for name, _ in SCENES]

# Respellings for the speech engine only (the subtitles keep the original). Longest keys are applied first.
# Add one every time the speech check (tools/asr_check.py) or your own listening finds a wrong reading.
TTS_FIX = {
    "Kullback-Leibler": "Kull-back Lie-bler",
    "Kantorovich-Rubinstein": "Kantorovitch Rubin-stine",
    "Kantorovich's": "Kantorovitch's",
    "Kantorovich": "Kantorovitch",
    "Brenier's": "Brenyay's",
    "Brenier": "Brenyay",
    "Legendre": "Le-zhondruh",
    "Fenchel-Young": "Fenshel Young",
    "Lagrangian": "La-granjian",
    "Laguerre": "Lagair",
    "Voronoi": "Voronoy",
    "L-Lipschitz": "el Lip-shits",
    "1-Lipschitz": "one Lip-shits",
    "Lipschitz": "Lip-shits",
    "Wasserstein": "Vasser-stine",
    "Jensen-Shannon": "Jensen Shannon",
    "GANs": "gans",
    "GAN": "gan",
    "k-means": "kay means",
    "c-transforms": "see transforms",
    "c-transform": "see transform",
    "c-bar-transform": "see bar transform",
    "c-bar": "see bar",
    "c-concave": "see concave",
    "phi": "fye",
    "Phi": "Fye",
    "psi": "sigh",
    "Psi": "Sigh",
    "vector a": "vector eh",
    "a i": "eh eye",
    "W one": "double-you one",
    "W p": "double-you pee",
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
    # any letter standing alone is a symbol: say its name ("a", "A" and "I" are words; TTS_FIX handles vector a)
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
