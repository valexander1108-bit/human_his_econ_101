"""Shared Tier 3 copy and worked examples for the course syllabus."""


TIER3_TITLE = 'Tier 3: Quantitative Extension (MIT 14.01 Level)'

TIER3_TEMPLATE = """Tier 3 adds the math economists use in a first college course: algebra with letters instead of numbers, and simple derivatives for "marginal" ideas. Choose what interests you and explore.

**Math toolkit**
- **Power rule:** if f(x) = a·xⁿ, then f′(x) = a·n·xⁿ⁻¹
- **Marginal = derivative:** the change in one thing from one more unit of another
- **Two equations, two unknowns:** solve one equation for a variable and substitute it into the other

**By the end of Tier 3, students can choose to:**
- **Generalize the model.** Rewrite the module's equations with letters (prices, income, costs) and predict what happens when one changes.
- **Measure "marginal" with a derivative.** Use a derivative to find a slope at a point, such as an opportunity cost, a marginal benefit or a marginal cost, and compare it with the table version.
- **Optimize under a constraint.** Find the best choice where marginal benefit equals marginal cost, or where MU/P is equal across goods.
- **Compare linear and nonlinear models.** Explain what a straight line assumes compared with a curve, and why it matters.
- **Run a sensitivity check.** In a spreadsheet, Desmos or Python, change one number by 10 percent and report what changes and what stays the same.
- **Critique the map.** Write one assumption as a math restriction, relax it, and explain what the original model left out.

*Expectation: complete any two options, at least one using the math toolkit. For each, write two or three sentences on what the math shows that the graph doesn't.*

**Start here:** {example}

**Free resources**
- [MIT 14.01 Principles of Microeconomics (Gruber), OpenCourseWare](https://ocw.mit.edu/courses/14-01sc-principles-of-microeconomics-fall-2011/): free lecture videos and a free online textbook
- [MITx Online 14.100x Microeconomics](https://mitxonline.mit.edu/): a free, simpler online version of the same course, with problem sets (search "14.100x")
- [Penn, Calculus: Single Variable (Ghrist), Coursera](https://www.coursera.org/learn/single-variable-calculus): for more calculus practice
- [Harvard, Using Big Data to Solve Economic and Social Problems (Chetty and Bruich)](https://opportunityinsights.org/course/): applies the same reasoning to inequality and opportunity"""


TIER3_EXAMPLES = {
    1: (
        'If a PPM is Y = 100 − X²/4, then dY/dX = −X/2. What is the opportunity cost of X at X = 4 compared with '
        'X = 12, and why does it rise?'
    ),
    2: (
        'With U = B·W, MU<sub>B</sub> = W and MU<sub>W</sub> = B. With prices 0.10 and 0.50 and income 30, set '
        'MU<sub>B</sub>/P<sub>B</sub> = MU<sub>W</sub>/P<sub>W</sub> and use the budget to find the best bundle '
        '(B = 150, W = 30). What share of income goes to each good?'
    ),
    3: (
        'Q<sub>d</sub> = 100 − 2P and Q<sub>s</sub> = 10 + P give P = 30, Q = 40. If demand rises by 15 at every '
        'price, what are the new P and Q (35, 45)?'
    ),
    4: (
        'For Q<sub>d</sub> = 100 − 2P at P = 30, point elasticity = (dQ/dP)·(P/Q) = −2·(30/40) = −1.5. Is demand '
        'elastic here? What is consumer surplus (400)?'
    ),
    5: (
        'If Q = 10√L, then MPL = 5/√L. With output price 10 and wage 5, hire until P·MPL = w. How many workers (L '
        '= 100)?'
    ),
    6: (
        'A Lorenz curve L(x) = x² means the bottom half of households earns L(0.5) = 25% of income. What share '
        'does the bottom 80% earn (64%)?'
    ),
    7: (
        'Two families start with equal wealth, growing at 3% and 6% a year. After 30 years, wealth multiplies by '
        '1.03³⁰ ≈ 2.4 and 1.06³⁰ ≈ 5.7. Why does a small rate gap become a large wealth gap?'
    ),
    8: (
        'In a spreadsheet, raise the higher growth rate from 6% to 6.6% (a 10% change). How much does the 30-year '
        'wealth gap change? Is the result sensitive?'
    ),
    9: (
        'If TC = 100 + 2Q + 0.5Q², then MC = 2 + Q. Find where MC = ATC (Q = √200 ≈ 14.1). Why is that the '
        'minimum of ATC?'
    ),
    10: (
        'A competitive firm with MC = 2 + Q faces P = 20. Set P = MC to find Q (18). With TC from Module 9, what '
        'is profit (62)?'
    ),
    11: (
        'A monopolist faces P = 100 − Q, so MR = 100 − 2Q. With MC = 20, find Q and P (40, 60). Compare with the '
        'competitive output (80) and find the deadweight loss (800).'
    ),
    12: (
        'With PMB = 100 − 5Q, PMC = 16 + 2Q and SMB = PMB + E, the optimum is Q* = 14 when E = 14. Re-solve with '
        'E = 7 and E = 21 (Q* = 13, 15). How sensitive is the subsidy budget (E × Q*)?'
    ),
}
