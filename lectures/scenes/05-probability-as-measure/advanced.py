"""Chapter 5, advanced undergraduate tier: the axioms at work.

A longer lecture that follows the undergraduate pages and their deep file.
It teaches what neither the undergraduate lecture (the axioms, the basic
consequences, inclusion-exclusion for three events, Boole's inequality,
continuity, counting rules, the birthday problem) nor the postgraduate lecture
(sigma-fields, Vitali, Caratheodory, measurable maps, Borel-Cantelli) covers:
inclusion-exclusion for n events and the Bonferroni bounds, the matching
problem, counting without overcounting, collisions in general, what "at
random" leaves open, and continuity at work in distribution functions.

Numbers (checked with numpy and scipy):

- Foundations: request outcomes fast, slow, timeout, error with probabilities
  0.62, 0.25, 0.09, 0.04; P(not fast) = 0.38. Library: P(N) = 0.45,
  P(C) = 0.30, P(N and C) = 0.12; regions 0.33, 0.12, 0.18, neither 0.37;
  union 0.63. P(C | N) = 0.12/0.45 = 0.267.
- Per-outcome weights after j terms, outcome in m events (m = 1..5):
  m=1: 1,1,1,1; m=2: 2,1,1,1; m=3: 3,0,1,1; m=4: 4,-2,2,1; m=5: 5,-5,5,0.
  Four events give 4 + 6 + 4 + 1 = 15 terms.
- Eight independent checks, false-alarm probability 0.03: exact
  1 - 0.97^8 = 0.21626; S1 = 0.24, S2 = 28 x 0.0009 = 0.0252,
  S3 = 56 x 0.000027 = 0.001512; bounds 0.24, 0.2148, 0.216312 (within
  6e-5 of the truth).
- Boole: three disjoint events of 0.1 have union 0.3 = S1; one event three
  times has union 0.1 against S1 = 0.3.
- Bonferroni correction, 20 tests at 0.05/20 = 0.0025: bound 0.05;
  independent 1 - 0.9975^20 = 0.0488; identical 0.0025.
- Matching, P(no match) = sum (-1)^k/k!: n = 2..10: 0.5, 0.3333, 0.375,
  0.3667, 0.36806, 0.367857, 0.367882, 0.367879, 0.367879; 1/e = 0.367879.
  Agrees with 1/e to four decimals from n = 7. Naive (1 - 1/n)^n: 0.25,
  0.296, 0.316, 0.328, 0.335, 0.340, 0.344, 0.346, 0.349.
- Matching simulation, n = 12, 20,000 parties (seed 541): no match 0.369;
  number of matches 0..5: 0.369, 0.366, 0.185, 0.061, 0.015, 0.003; mean
  0.9997, against the exact mean n x (1/n) = 1 (each person matches with chance
  1/n, and expectations add); Poisson(1) pmf 0.368, 0.368, 0.184, 0.061, 0.015, 0.003.
- Poker: C(52,5) = 2,598,960. Full house 13 x 4 x 12 x 6 = 3744, 0.00144.
  Two pairs naive 13 x 6 x 12 x 6 x 44 = 247,104; correct
  C(13,2) x 36 x 44 = 123,552, 0.0475.
- Committee of 3 from 6 women and 4 men, at least one woman: naive
  6 x C(9,2) = 216; correct C(10,3) - C(4,3) = 120 - 4 = 116; by number of
  women 36, 60, 20, counted 1, 2, 3 times: 36 + 120 + 60 = 216.
- Ace by position, 20,000 shuffles (seed 521): every one of the first eight
  positions within 0.003 of 4/52 = 0.0769.
- Collisions, d = 10,000: exact P(shared) 0.1155 (n = 50), 0.3914 (100),
  0.4999 (118), 0.5058 (119), 0.8651 (200); approximation
  1 - exp(-n(n-1)/2d) 0.1153, 0.3904, 0.4986, 0.5045, 0.8633 (always below).
  sqrt(2 ln 2 d) = 1.177 sqrt(d): 117.7 for d = 10^4 (exact first n 119),
  1177 for d = 10^6 (exact 1178), 77,163 for d = 2^32 = 4.29e9 (exact 77,164,
  from the product summed in logs; checked to 40 digits with mpmath).
- Popular PINs (an invented model, labelled so on screen): one customer in five picks from 20 PINs, rest uniform:
  sum p^2 = 0.002096 = 21.0/d. Groups of 30, 20,000 groups (seed 513):
  shared PIN 0.554; uniform exact 0.0426.
- Bertrand, unit circle, side sqrt 3 = 1.732; 20,000 chords each: random
  endpoints (seed 551) 0.338, random distance (seed 552) 0.500, random
  midpoint (seed 553) 0.253; exact 1/3, 1/2, 1/4.
- Two dice, 3600 rolls (seed 561): total 7 in 0.166 of rolls; 6/36 = 0.167;
  1/11 = 0.091.
- Three tosses: F = 1/8, 1/2, 7/8, 1 at 0, 1, 2, 3; left limit at 1 is 1/8,
  jump 3/8 = P(X = 1).
- Bus: P(W = 0) = 0.2, otherwise uniform on (0, 10): F(w) = 0.2 + 0.08 w,
  F(5) = 0.6.
- Hand missing a suit: S1 = 4 C(39,5)/C(52,5) = 0.8861, S2 = 6 C(26,5)/C(52,5)
  = 0.1519, S3 = 4 C(13,5)/C(52,5) = 0.0020; answer 0.7363. All four suits:
  4 x C(13,2) x 13^3 = 685,464 hands, 0.2637. Simulation, 20,000 deals
  (seed 531): 0.737.
"""

from math import comb, e, exp, factorial, log, sqrt

from manim import *
from scipy import stats

import kit
from kit import theme as th

# Foundations -------------------------------------------------------------------

REQ = [("fast", 0.62), ("slow", 0.25), ("timeout", 0.09), ("error", 0.04)]
P_N, P_C, P_NC = 0.45, 0.30, 0.12
assert abs(sum(p for _, p in REQ) - 1) < 1e-12

# Inclusion-exclusion and Bonferroni ---------------------------------------------

WEIGHTS = [[sum((-1) ** (k + 1) * comb(m, k) for k in range(1, j + 1)) for j in range(1, 5)] for m in range(1, 6)]
CHK_M, CHK_P = 8, 0.03
CHK_EXACT = 1 - (1 - CHK_P) ** CHK_M
CHK_S = [comb(CHK_M, k) * CHK_P**k for k in range(1, 4)]
CHK_B = [CHK_S[0], CHK_S[0] - CHK_S[1], CHK_S[0] - CHK_S[1] + CHK_S[2]]
assert round(CHK_EXACT, 4) == 0.2163 and round(CHK_B[1], 4) == 0.2148 and abs(CHK_B[2] - CHK_EXACT) < 1e-4
ALPHA_EACH = 0.05 / 20
FWER_IND = 1 - (1 - ALPHA_EACH) ** 20
assert round(FWER_IND, 4) == 0.0488

# Matching -----------------------------------------------------------------------


def no_match(n: int) -> float:
    return sum((-1) ** k / factorial(k) for k in range(n + 1))


SANTA_N = list(range(2, 11))
SANTA = [no_match(n) for n in SANTA_N]
SANTA_NAIVE = [(1 - 1 / n) ** n for n in SANTA_N]
assert round(no_match(7), 4) == round(1 / e, 4)


def _santa_sim():
    r = kit.rng(541)
    n, reps = 12, 20000
    perm = np.argsort(r.random((reps, n)), axis=1)
    fixed = (perm == np.arange(n)).sum(axis=1)
    return fixed


SANTA_FIXED = _santa_sim()
SANTA_RUN = np.cumsum(SANTA_FIXED == 0) / np.arange(1, len(SANTA_FIXED) + 1)
SANTA_COUNTS = np.bincount(SANTA_FIXED, minlength=6)[:6] / len(SANTA_FIXED)
assert round(SANTA_RUN[-1], 3) == 0.369

# Counting -----------------------------------------------------------------------

HANDS = comb(52, 5)
FULL_HOUSE = 13 * 4 * 12 * 6
TWO_PAIRS_NAIVE = 13 * 6 * 12 * 6 * 44
TWO_PAIRS = comb(13, 2) * 36 * 44
COMMITTEE = comb(10, 3) - comb(4, 3)
COMMITTEE_NAIVE = 6 * comb(9, 2)
BY_WOMEN = [comb(6, w) * comb(4, 3 - w) for w in (1, 2, 3)]
assert (FULL_HOUSE, TWO_PAIRS, COMMITTEE, COMMITTEE_NAIVE) == (3744, 123552, 116, 216)


def _ace_sim():
    r = kit.rng(521)
    perm = np.argsort(r.random((20000, 52)), axis=1)
    return (perm[:, :8] < 4).mean(axis=0)


ACE_POS = _ace_sim()
assert np.all(np.abs(ACE_POS - 4 / 52) < 0.003)

# Collisions ---------------------------------------------------------------------

D_PIN = 10000


def p_shared(n: int, d: int = D_PIN) -> float:
    return 1 - float(np.prod([(d - i) / d for i in range(n)]))


def p_shared_approx(n: float, d: int = D_PIN) -> float:
    return 1 - exp(-n * (n - 1) / (2 * d))


HALF_N = next(n for n in range(1, 400) if p_shared(n) >= 0.5)
assert HALF_N == 119


def first_half(d: float, n_max: int) -> int:
    """Smallest n with P(shared) >= 1/2, summing the product in logs."""
    logs = np.cumsum(np.log1p(-np.arange(n_max) / d))
    return int(np.argmax(logs <= log(0.5))) + 1


SQRT_RULE = [sqrt(2 * log(2) * d) for d in (1e4, 1e6, 2.0**32)]
HALF_EXACT = [first_half(d, m) for d, m in ((1e4, 400), (1e6, 4000), (2.0**32, 200000))]
assert [round(v) for v in SQRT_RULE] == [118, 1177, 77163] and HALF_EXACT == [119, 1178, 77164]
POP = np.full(D_PIN, 0.8 / D_PIN)
POP[:20] += 0.2 / 20
POP_S2 = float((POP**2).sum())


def _pin_sim():
    r = kit.rng(513)
    picks = r.choice(D_PIN, size=(20000, 30), p=POP)
    s = np.sort(picks, axis=1)
    return float(np.mean((np.diff(s, axis=1) == 0).any(axis=1)))


POP_SHARED = _pin_sim()
UNI_SHARED = p_shared(30)
assert round(POP_SHARED, 2) == 0.55 and round(UNI_SHARED, 3) == 0.043

# Bertrand -----------------------------------------------------------------------

ROOT3 = sqrt(3)


def _bertrand(seed: int, method: int, n: int = 20000):
    """Chords of the unit circle as (midpoint x, y, half-length)."""
    g = kit.rng(seed)
    if method == 1:
        a = g.uniform(0, 2 * np.pi, n)
        b = g.uniform(0, 2 * np.pi, n)
        mx, my = (np.cos(a) + np.cos(b)) / 2, (np.sin(a) + np.sin(b)) / 2
        half = np.abs(np.sin((a - b) / 2))
        ends = (a, b)
    else:
        if method == 2:
            r = g.uniform(0, 1, n)
        else:
            r = np.sqrt(g.uniform(0, 1, n))
        ang = g.uniform(0, 2 * np.pi, n)
        mx, my = r * np.cos(ang), r * np.sin(ang)
        half = np.sqrt(1 - r**2)
        ends = None
    return mx, my, half, ends


B1 = _bertrand(551, 1)
B2 = _bertrand(552, 2)
B3 = _bertrand(553, 3)
B_FRAC = [float(np.mean(2 * b[2] > ROOT3)) for b in (B1, B2, B3)]
assert [round(f, 3) for f in B_FRAC] == [0.338, 0.500, 0.253]


def _dice_sim():
    g = kit.rng(561)
    s = g.integers(1, 7, size=(3600, 2)).sum(axis=1)
    return np.bincount(s, minlength=13)[2:] / 3600


DICE = _dice_sim()
assert round(DICE[5], 3) == 0.166

# Worked example -----------------------------------------------------------------

SU = [4 * comb(39, 5) / HANDS, 6 * comb(26, 5) / HANDS, 4 * comb(13, 5) / HANDS]
SU_ANS = SU[0] - SU[1] + SU[2]
ALL_SUITS = 4 * comb(13, 2) * 13**3
assert ALL_SUITS == 685464 and abs(1 - ALL_SUITS / HANDS - SU_ANS) < 1e-12


def _suit_sim():
    g = kit.rng(531)
    perm = np.argsort(g.random((20000, 52)), axis=1)[:, :5] // 13
    present = np.zeros((20000, 4), dtype=bool)
    for j in range(4):
        present[:, j] = (perm == j).any(axis=1)
    return float(np.mean(~present.all(axis=1)))


SU_SIM = _suit_sim()
assert round(SU_SIM, 3) == 0.737


# Helpers ------------------------------------------------------------------------


def f2(v: float, d: int = 2) -> str:
    return f"{v:.{d}f}"


def polyline(points, color, stroke=th.STROKE_CURVE, opacity=1.0) -> VMobject:
    m = VMobject(color=color, stroke_width=stroke, stroke_opacity=opacity)
    m.set_points_as_corners(points)
    return m


def cat_bars(ax, xs, heights, color, width=0.6, fill_opacity=0.35, stroke=1.5) -> VGroup:
    """Bars centred on the x values, for categories."""
    g = VGroup()
    for x, h in zip(xs, heights):
        p0, p1 = ax.c2p(x - width / 2, ax.y_range[0]), ax.c2p(x + width / 2, h)
        r = Rectangle(width=p1[0] - p0[0], height=max(p1[1] - p0[1], 1e-3), fill_color=color,
                      fill_opacity=fill_opacity, stroke_color=color, stroke_width=stroke)
        r.move_to([(p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, 0])
        g.add(r)
    return g


def x_ticks(ax, values, texts, size=th.SIZE_LABEL - 2):
    g = VGroup()
    for v, s in zip(values, texts):
        g.add(kit.math_label(s, size=size, color=th.INK_3).next_to(ax.c2p(v, ax.y_range[0]), DOWN, buff=0.16))
    return g


def y_ticks(ax, values, texts, size=th.SIZE_LABEL - 2):
    g = VGroup()
    for v, s in zip(values, texts):
        g.add(kit.math_label(s, size=size, color=th.INK_3).next_to(ax.c2p(ax.x_range[0], v), LEFT, buff=0.14))
    return g


def left_axis(ax, values=(), texts=()):
    """Hides Manim's y-axis (drawn at x = 0) and draws one at the left edge."""
    ax.y_axis.set_opacity(0)
    x0, (y0, y1) = ax.x_range[0], ax.y_range[:2]
    edge = VGroup(Line(ax.c2p(x0, y0), ax.c2p(x0, y1), color=th.INK_3, stroke_width=th.STROKE_AXIS))
    for v in values:
        p = ax.c2p(x0, v)
        edge.add(Line(p + LEFT * 0.06, p + RIGHT * 0.06, color=th.INK_3, stroke_width=th.STROKE_AXIS))
    ax.add(edge, y_ticks(ax, values, texts))
    return ax


def dashed_h(ax, y, x0=None, x1=None, color=th.INK_4, stroke=2.0):
    x0 = ax.x_range[0] if x0 is None else x0
    x1 = ax.x_range[1] if x1 is None else x1
    return DashedLine(ax.c2p(x0, y), ax.c2p(x1, y), color=color, stroke_width=stroke)


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "Probability as a measure, with the axioms put to work. "
                "What does a number between zero and one attached to an event mean?"
            )
        )
        self.recap()
        self.axioms_fresh()
        self.disjoint_pieces()
        self.plan()
        # Inclusion-exclusion and the Bonferroni bounds.
        self.ie_general()
        self.ie_weights()
        self.bonferroni_bounds()
        self.bonferroni_pinch()
        self.boole_overlap()
        self.bonferroni_correction()
        # The matching problem.
        self.secret_santa()
        self.santa_terms()
        self.santa_limit()
        self.santa_simulation()
        self.santa_count()
        # Counting without overcounting.
        self.overcount_test()
        self.full_house()
        self.two_pairs()
        self.committee()
        self.second_card()
        # Collisions.
        self.collisions()
        self.collision_approx()
        self.pin_curve()
        self.square_root_rule()
        self.popular_pins()
        self.uniform_is_best()
        # What "at random" leaves open.
        self.bertrand_question()
        self.bertrand_endpoints()
        self.bertrand_distance()
        self.bertrand_midpoint()
        self.bertrand_lengths()
        self.dice_sums()
        # Continuity at work.
        self.cdf_steps()
        self.right_continuous()
        self.cdf_ends()
        self.bus_wait()
        self.conditioning_inherits()
        # Worked example.
        self.suits_question()
        self.suits_terms()
        self.suits_check()
        self.mistakes()
        self.closing_slide(
            [
                r"Inclusion-exclusion counts each outcome once; stopping early gives the Bonferroni bounds.",
                r"With $n$ random matches, $P(\text{no match}) \to e^{-1} \approx 0.368$.",
                r"Test a count on one outcome: it must be built exactly once.",
                r"Collisions arrive near $1.18\sqrt d$, and sooner when choices are uneven.",
                r"``At random'' is not a model until you say what is uniform.",
            ],
            narration=(
                "Here is what to keep. "
                "Inclusion-exclusion counts every outcome of a union exactly once, and stopping it early gives "
                "the Bonferroni bounds, which hold whatever the dependence. "
                "In a random matching, the chance of no match tends to one over e, about 0.368, for any large n. "
                "To check a count, take one outcome and make sure your procedure builds it exactly once. "
                "Collisions among random choices arrive near 1.18 times the square root of the number of "
                "boxes, and sooner when the choices are uneven. "
                "And the phrase at random is not a model until you say what is uniform: the axioms check "
                "coherence, and the model has to supply the rest. "
                "The next chapter, Counting, takes these counting methods much further."
            ),
            stepping_up=(
                r"The postgraduate lecture rebuilds probability on $\sigma$-fields, shows why not every subset of "
                r"$[0,1]$ can be measured, and proves Borel--Cantelli and the zero-one law."
            ),
            book_section="s-stepping-up",
        )

    # Opening -------------------------------------------------------------------

    def recap(self):
        self.slide("recap", "Where this lecture sits", book_section="s-what-you-already-know")

        def card(head, color, body, filled=False):
            h = kit.label(head, size=th.SIZE_LABEL, color=color, weight=SEMIBOLD)
            b = kit.prose(body, size=th.SIZE_LABEL, color=th.INK_2, width=3.5)
            col = VGroup(h, b).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
            panel = RoundedRectangle(width=4.15, height=5.0, corner_radius=0.12,
                                     fill_color=th.tint(color, 0.10 if filled else 0.05), fill_opacity=1,
                                     stroke_color=color if filled else th.RULE, stroke_width=2.5 if filled else 1.5)
            col.move_to(panel).align_to(panel, UP).shift(DOWN * 0.3)
            col.align_to(panel, LEFT).shift(RIGHT * 0.22)
            return VGroup(panel, col)

        ug = card("Undergraduate lecture", th.tier_color("undergrad"),
                  r"The three axioms; the complement rule, monotonicity, the addition rule, inclusion-exclusion "
                  r"for three events, and Boole's inequality; continuity along nested events; permutations, "
                  r"combinations, and the birthday problem.")
        pg = card("Postgraduate lecture", th.tier_color("postgrad"),
                  r"The measure-theoretic structure: $\sigma$-fields, why not every subset of $[0,1]$ can be "
                  r"measured, Carath\'eodory's extension, random variables as measurable maps, and "
                  r"Borel--Cantelli.")
        me = card("New in this lecture", self.color,
                  r"Inclusion-exclusion for many events and the Bonferroni bounds; the matching problem; counting "
                  r"without overcounting; collisions; what ``at random'' leaves open; continuity in "
                  r"distribution functions.",
                  filled=True)
        tallest = max(c[1].height for c in (ug, pg, me)) + 0.6
        for c in (ug, pg, me):
            c[0].stretch_to_fit_height(tallest)
            c[1].align_to(c[0], UP).shift(DOWN * 0.3)
        row = VGroup(ug, pg, me).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        self.place(row)
        with self.narrate(
            "Here is where this lecture sits. "
            "The undergraduate lecture states the three axioms, and derives the complement rule, monotonicity, "
            "the addition rule, inclusion-exclusion for three events, and Boole's inequality. "
            "It also proves continuity along nested events, counts with permutations and combinations, and "
            "solves the birthday problem. "
            "The postgraduate lecture builds the measure-theoretic structure: sigma-fields, why not every subset "
            "of an interval can be measured, Carathéodory's extension, and Borel-Cantelli. "
            "This lecture is new material. "
            "It puts the axioms to work on harder problems, and shows where the modelling, not the mathematics, "
            "goes wrong. "
            "If the axioms are new to you, watch the undergraduate slides called three axioms replace counting, "
            "and the addition rule, from disjoint pieces, then come back. "
            "The next two slides rebuild the bare minimum with a fresh example."
        ) as t:
            t.wait_until("The undergraduate lecture states")
            self.play(FadeIn(ug, shift=UP * 0.1), run_time=0.8)
            t.wait_until("The postgraduate lecture builds")
            self.play(FadeIn(pg, shift=UP * 0.1), run_time=0.8)
            t.wait_until("This lecture is new")
            self.play(FadeIn(me, shift=UP * 0.1), run_time=0.8)

    def axioms_fresh(self):
        self.slide("request-outcomes", "Any weights that obey three rules", book_section="s-the-axioms-of-probability")
        ax = kit.axes([0.5, 4.5, 1], [0, 0.7, 0.1], width=5.6, height=3.6, y_numbers=[0, 0.2, 0.4, 0.6],
                      decimals=1)
        ticks = VGroup(*[kit.label(name, size=th.SIZE_LABEL, color=th.INK_3).next_to(ax.c2p(i + 1, 0), DOWN,
                                                                                       buff=0.18)
                         for i, (name, _) in enumerate(REQ)])
        for tk in ticks[1:]:
            tk.align_to(ticks[0], DOWN)
        plot = VGroup(ax, ticks)
        rules = kit.bullets([
            r"$P(A) \ge 0$ for every event $A$.",
            r"$P(S) = 1$.",
            r"Disjoint events add, even countably many.",
        ], size=th.SIZE_SMALL, width=5.4, marker_color=self.color)
        calc = kit.formula(r"P(\text{not fast}) = 0.25 + 0.09 + 0.04 = 0.38", size=th.SIZE_MATH_SMALL)
        side = VGroup(rules, calc).arrange(DOWN, buff=0.6, aligned_edge=LEFT)
        group = VGroup(plot, side).arrange(RIGHT, buff=0.7)
        self.place(group)
        bars = cat_bars(ax, [1, 2, 3, 4], [p for _, p in REQ], self.color)
        vals = VGroup(*[kit.math_label(f2(p), color=th.INK_2).next_to(b, UP, buff=0.08)
                        for b, (_, p) in zip(bars, REQ)])
        with self.narrate(
            "Start with a fresh example. "
            "A web request ends in one of four ways: fast, slow, timed out, or failed with an error. "
            "The sample space is those four outcomes, and an event is any set of them. "
            "Logs suggest probabilities of 0.62, 0.25, 0.09, and 0.04. "
            "They are not equal, and they do not need to be. "
            "An assignment is a probability if it obeys three rules. "
            "No probability is negative. "
            "The whole sample space has probability 1. "
            "And the probabilities of disjoint events add, even for infinitely many of them. "
            "So the event not fast, made of three disjoint outcomes, has probability 0.38, the same as 1 minus 0.62."
        ) as t:
            self.play(Create(ax), FadeIn(ticks), run_time=0.8)
            t.wait_until("Logs suggest")
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.2), FadeIn(vals), run_time=1.4)
            t.wait_until("No probability")
            self.play(FadeIn(rules[0], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("The whole sample")
            self.play(FadeIn(rules[1], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("And the probabilities")
            self.play(FadeIn(rules[2], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("So the event")
            self.play(*[b.animate.set_fill(th.ORANGE, opacity=0.55).set_stroke(th.ORANGE) for b in bars[1:]],
                      Write(calc), run_time=1.2)

    def _venn(self, labels=True):
        box = Rectangle(width=6.4, height=3.9, stroke_color=th.INK_4, stroke_width=1.5)
        a = Circle(radius=1.45, color=self.color, stroke_width=3, fill_color=self.color, fill_opacity=0.10)
        b = Circle(radius=1.15, color=th.ORANGE, stroke_width=3, fill_color=th.ORANGE, fill_opacity=0.10)
        a.move_to(box.get_center() + LEFT * 0.85)
        b.move_to(box.get_center() + RIGHT * 0.8)
        na = kit.math_label(r"N", size=th.SIZE_LABEL + 2, color=self.color).next_to(a, UP, buff=0.05).shift(LEFT * 0.9)
        nb = kit.math_label(r"C", size=th.SIZE_LABEL + 2, color=th.ORANGE).next_to(b, UP, buff=0.05).shift(RIGHT * 0.8)
        g = VGroup(box, a, b, na, nb)
        g.a, g.b, g.box = a, b, box
        return g

    def disjoint_pieces(self):
        self.slide("disjoint-pieces", "Cut an event into disjoint pieces",
                   book_section="s-basic-consequences-of-the-axioms")
        v = self._venn()
        side = VGroup(
            kit.prose(r"$P(N) = 0.45$, $P(C) = 0.30$, $P(N \cap C) = 0.12$.", size=th.SIZE_SMALL, width=5.0),
            kit.formula(r"P(N \cup C) = 0.45 + 0.30 - 0.12 = 0.63", size=th.SIZE_MATH_SMALL),
            kit.prose(r"The undergraduate lecture proves this rule, extends it to three events, and derives "
                      r"Boole's inequality.", size=th.SIZE_LABEL, width=5.0, color=th.INK_3),
        ).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        group = VGroup(v, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        a, b, box = v.a, v.b, v.box
        # Region labels, placed after the group is positioned.
        ca, cb = a.get_center(), b.get_center()
        r_a = kit.math_label("0.33", size=th.SIZE_LABEL, color=th.INK).move_to(ca + LEFT * 0.6)
        mid_x = (ca[0] + 1.45 + cb[0] - 1.15) / 2
        r_ab = kit.math_label("0.12", size=th.SIZE_LABEL, color=th.INK).move_to([mid_x, ca[1], 0])
        r_b = kit.math_label("0.18", size=th.SIZE_LABEL, color=th.INK).move_to(cb + RIGHT * 0.5)
        r_n = kit.math_label(r"\text{neither } 0.37", size=th.SIZE_LABEL, color=th.INK_3)
        r_n.move_to(box.get_corner(DR) + UL * 0.3).align_to(box, RIGHT).shift(LEFT * 0.15)
        r_n.align_to(box, DOWN).shift(UP * 0.12)
        with self.narrate(
            "Nearly every argument in this lecture uses one move: cut an event into disjoint pieces, then add. "
            "In a library, 45 percent of members borrow novels, 30 percent borrow comics, and 12 percent borrow both. "
            "Cut the picture into its four disjoint regions. "
            "Novels only is 0.33, both is 0.12, and comics only is 0.18. "
            "The rest, 0.37, borrow neither. "
            "Adding the two events counts the overlap twice, so the union is 0.45 plus 0.30, minus 0.12. "
            "That gives 0.63, and it is the addition rule. "
            "The undergraduate lecture proves it, extends it to three events, and derives Boole's inequality. "
            "This lecture takes it to any number of events."
        ) as t:
            self.play(Create(box), Create(a), Create(b), FadeIn(v[3]), FadeIn(v[4]), run_time=1.0)
            t.wait_until("In a library")
            self.play(FadeIn(side[0]), run_time=0.7)
            t.wait_until("Novels only")
            self.play(LaggedStart(FadeIn(r_a), FadeIn(r_ab), FadeIn(r_b), lag_ratio=0.4), run_time=1.2)
            t.wait_until("The rest")
            self.play(FadeIn(r_n), run_time=0.5)
            t.wait_until("Adding the two")
            self.play(Write(side[1]), run_time=1.2)
            t.wait_until("The undergraduate lecture proves")
            self.play(FadeIn(side[2]), run_time=0.6)

    def plan(self):
        self.slide("plan", "Six questions for this lecture", book_section="s-what-you-already-know")
        rows = kit.bullets(
            [
                r"What does inclusion-exclusion say for many events, and what do you get by stopping early?",
                r"Why does a random matching leave nobody matched about $37\%$ of the time, at any size?",
                r"How do you count without counting some outcomes twice?",
                r"How soon do random choices collide?",
                r"What does ``at random'' leave unsaid?",
                r"What does continuity do for distribution functions?",
            ],
            size=th.SIZE_BODY,
            width=11.8,
            marker_color=self.color,
        )
        foot = kit.prose(r"\textit{A worked example at the end uses most of them at once.}", size=th.SIZE_SMALL,
                         color=th.INK_3, width=None)
        col = VGroup(rows, foot).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        self.place(col)
        frags = ["First, what", "Second, why", "Third, how", "Fourth, how", "Fifth, what", "Sixth, what"]
        with self.narrate(
            "Six questions organise the rest of the lecture. "
            "First, what does inclusion-exclusion say for many events, and what do you get if you stop it early? "
            "Second, why does a random matching leave nobody matched about 37 percent of the time, whatever its size? "
            "Third, how do you count without counting some outcomes twice? "
            "Fourth, how soon do random choices collide? "
            "Fifth, what does the phrase at random leave unsaid? "
            "Sixth, what does continuity do for distribution functions? "
            "A worked example at the end uses most of them at once."
        ) as t:
            for row, frag in zip(rows, frags):
                t.wait_until(frag)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("A worked example")
            self.play(FadeIn(foot), run_time=0.6)

    # Inclusion-exclusion -----------------------------------------------------

    def ie_general(self):
        self.slide("ie-general", "Inclusion-exclusion for any number of events",
                   book_section="s-inclusion-exclusion-for-any-number-of-events")
        f = kit.formula(r"P\Big(\bigcup_{i=1}^{n} A_i\Big) = S_1 - S_2 + S_3 - \cdots + (-1)^{n+1} S_n",
                        size=th.SIZE_MATH)
        g = kit.formula(r"S_k = \sum_{i_1 < \cdots < i_k} P(A_{i_1} \cap \cdots \cap A_{i_k})",
                        size=th.SIZE_MATH_SMALL)
        tab = kit.table(
            [["number of terms", "$4$", "$6$", "$4$", "$1$"]],
            header=["four events", "$S_1$", "$S_2$", "$S_3$", "$S_4$"],
            align=["l", "c", "c", "c", "c"], size=th.SIZE_SMALL,
        )
        col = VGroup(f, g, tab).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "With n events, the pattern from two and three events continues. "
            "Write S₁ for the sum of the single probabilities. "
            "Write S₂ for the sum, over all pairs of events, of the probability that both happen. "
            "S₃ sums over triples, and so on up to all n events at once. "
            "The probability of the union is S₁ minus S₂ plus S₃, with the signs alternating to the end. "
            "With four events there are 4 singles, 6 pairs, 4 triples, and 1 quadruple: fifteen terms in all. "
            "The chapter's Going deeper section proves the formula by induction from the two-event rule. "
            "There is a quicker way to see why it is right."
        ) as t:
            t.wait_until("Write S₁")
            self.play(Write(g), run_time=1.2)
            t.wait_until("The probability of the union")
            self.play(Write(f), run_time=1.4)
            t.wait_until("With four events")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.6)
            self.play(LaggedStart(*[FadeIn(c) for c in tab.cells[1]], lag_ratio=0.3), run_time=1.2)

    def ie_weights(self):
        self.slide("ie-weights", "Every outcome is counted exactly once",
                   book_section="s-inclusion-exclusion-for-any-number-of-events")
        lead = kit.prose(r"An outcome in exactly $m$ of the events appears $\binom{m}{k}$ times in $S_k$.",
                         size=th.SIZE_BODY, width=None)
        d = kit.Derivation([
            r"m = 3: \quad & 3 - 3 + 1 = 1",
            r"m = 4: \quad & 4 - 6 + 4 - 1 = 1",
            r"\text{any } m: \quad & \textstyle\sum_{k=1}^{m} (-1)^{k+1}\binom{m}{k} = 1 - (1-1)^m = 1",
        ])
        note = kit.prose(r"An outcome in none of the events is counted zero times. This per-outcome check works "
                         r"on a finite or countable sample space.", size=th.SIZE_SMALL, width=10.5, color=th.INK_3)
        col = VGroup(lead, d, note).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.narrate(
            "Take one outcome, and ask how often the right-hand side counts it. "
            "Suppose it lies in exactly m of the events. "
            "It appears in S₁ m times, once for each event it is in. "
            "It appears in S₂ once for each pair of those events, which is m choose 2 times, and in S k, m choose k times. "
            "For an outcome in three events, the count is 3, minus 3, plus 1, which is 1. "
            "For an outcome in four events, it is 4 minus 6 plus 4 minus 1, which is again 1. "
            "In general the alternating sum equals 1 minus, 1 minus 1 to the power m, by the binomial theorem. "
            "That is exactly 1. "
            "An outcome in none of the events is never counted. "
            "So the formula counts every outcome of the union exactly once, which is what its probability needs."
        ) as t:
            t.wait_until("Suppose it lies")
            self.play(FadeIn(lead), run_time=0.8)
            t.wait_until("For an outcome in three")
            self.play(d.show(0), run_time=0.9)
            t.wait_until("For an outcome in four")
            self.play(d.show(1), run_time=0.9)
            t.wait_until("In general")
            self.play(d.show(2), run_time=1.1)
            t.wait_until("An outcome in none")
            self.play(FadeIn(note), run_time=0.7)

    def bonferroni_bounds(self):
        self.slide("bonferroni-bounds", "Stop early, and you get a bound",
                   book_section="s-inclusion-exclusion-for-any-number-of-events")
        rows = [[f"${m}$"] + [f"${w}$" for w in WEIGHTS[m - 1]] for m in range(1, 6)]
        tab = kit.table(rows, header=["$m$", "$S_1$", r"$-S_2$", r"$+S_3$", r"$-S_4$"], align="r",
                        size=th.SIZE_SMALL, col_gap=0.7)
        side = VGroup(
            kit.formula(r"P\big(\textstyle\bigcup A_i\big) \le S_1", size=th.SIZE_MATH_SMALL),
            kit.formula(r"P\big(\textstyle\bigcup A_i\big) \ge S_1 - S_2", size=th.SIZE_MATH_SMALL),
            kit.formula(r"P\big(\textstyle\bigcup A_i\big) \le S_1 - S_2 + S_3", size=th.SIZE_MATH_SMALL),
            kit.prose(r"$m - \binom{m}{2} \le 1 \iff (m-1)(m-2) \ge 0$", size=th.SIZE_SMALL, width=None,
                      color=th.INK_3),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        cap = kit.label("weight after each term", size=th.SIZE_LABEL, color=th.INK_3)
        left = VGroup(cap, tab).arrange(DOWN, buff=0.3)
        group = VGroup(left, side).arrange(RIGHT, buff=0.9)
        self.place(group)
        col = lambda j: VGroup(*[tab.cells[r][j] for r in range(1, 6)])  # noqa: E731
        with self.narrate(
            "Next, stop the sum early. "
            "The table shows the weight an outcome in m events has received after one, two, three, and four terms. "
            "After one term the weight is m, which is at least 1, so S₁ is an upper bound. "
            "That is Boole's inequality. "
            "After two terms the weight is m minus m choose 2, and that is never more than 1. "
            "It is at most 1 exactly when m minus 1, times m minus 2, is at least zero, which holds for every whole number. "
            "So S₁ minus S₂ is a lower bound. "
            "The pattern continues down the table. "
            "Stopping after an odd number of terms gives an upper bound, and after an even number, a lower bound. "
            "These are the Bonferroni inequalities."
        ) as t:
            self.play(FadeIn(cap), FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(col(0)), run_time=0.8)
            t.wait_until("After one term")
            self.play(FadeIn(col(1)), FadeIn(side[0]), run_time=0.8)
            t.wait_until("After two terms")
            self.play(FadeIn(col(2)), run_time=0.8)
            t.wait_until("It is at most 1")
            self.play(FadeIn(side[3]), run_time=0.7)
            t.wait_until("So S₁ minus")
            self.play(FadeIn(side[1]), run_time=0.7)
            t.wait_until("The pattern continues")
            self.play(FadeIn(col(3)), FadeIn(col(4)), run_time=0.9)
            t.wait_until("Stopping after")
            self.play(FadeIn(side[2]), run_time=0.7)

    def bonferroni_pinch(self):
        self.slide("bonferroni-pinch", "The bounds pinch the truth",
                   book_section="s-inclusion-exclusion-for-any-number-of-events")
        lo, hi = 0.205, 0.245
        line = NumberLine(x_range=[lo, hi, 0.005], length=7.0, color=th.INK_3, stroke_width=th.STROKE_AXIS,
                          include_tip=False, tick_size=0.06)
        nums = VGroup(*[kit.math_label(f"{v:.2f}", size=th.SIZE_LABEL - 2, color=th.INK_3).next_to(
            line.n2p(v), DOWN, buff=0.18) for v in (0.21, 0.22, 0.23, 0.24)])
        head = kit.prose(r"Eight independent checks, each a false alarm with probability $0.03$.",
                         size=th.SIZE_SMALL, width=None, color=th.INK_2)
        tab = kit.table(
            [
                [r"Boole, $S_1$", r"$\le 0.2400$"],
                [r"$S_1 - S_2$", r"$\ge 0.2148$"],
                [r"$S_1 - S_2 + S_3$", r"$\le 0.2163$"],
                [r"exact, $1 - 0.97^8$", r"$= 0.2163$"],
            ],
            align=["l", "r"], size=th.SIZE_SMALL,
        )
        # Room above the line for three stacked intervals.
        room = Rectangle(width=7.0, height=1.9, stroke_opacity=0, fill_opacity=0)
        axis = VGroup(room, line, nums).arrange(DOWN, buff=0.0)
        nums.next_to(line, DOWN, buff=0.18)
        for n_, v in zip(nums, (0.21, 0.22, 0.23, 0.24)):
            n_.set_x(line.n2p(v)[0])
        row = VGroup(tab, axis).arrange(RIGHT, buff=0.8)
        col = VGroup(head, row).arrange(DOWN, buff=0.6)
        self.place(col)
        cols = [th.ORANGE, th.PURPLE, self.color]

        def seg(a, b, k):
            y = UP * (1.55 - 0.5 * k)
            a_c, b_c = max(a, lo), min(b, hi)
            bar = Line(line.n2p(a_c) + y, line.n2p(b_c) + y, color=cols[k], stroke_width=8)
            g = VGroup(bar)
            if a < lo:
                g.add(Triangle(color=cols[k], fill_color=cols[k], fill_opacity=1, stroke_width=0).scale(0.09)
                      .rotate(PI / 2).move_to(line.n2p(lo) + y + LEFT * 0.08))
            return g

        s1 = seg(0.0, CHK_B[0], 0)
        s2 = seg(CHK_B[1], CHK_B[0], 1)
        s3 = seg(CHK_B[1], CHK_B[2], 2)
        truth = DashedLine(line.n2p(CHK_EXACT), line.n2p(CHK_EXACT) + UP * 1.8, color=th.INK, stroke_width=2)
        for k, r in enumerate(tab.cells[0:3]):
            r[0].set_color(cols[k])
        with self.narrate(
            "Here is how tight the bounds can be. "
            "A production line runs eight independent checks, and each raises a false alarm with probability 0.03. "
            "The exact chance of at least one false alarm is 1 minus 0.97 to the eighth, about 0.2163. "
            "Boole's inequality gives S₁, eight times 0.03, which is 0.24. "
            "The pairs give S₂, 28 times 0.03 squared, so the lower bound is 0.2148. "
            "One more term, for the triples, brings the upper bound down to 0.2163, within a ten-thousandth of "
            "the truth. "
            "Independence was used only to compute the sums. "
            "The bounds themselves hold for any dependence between the checks."
        ) as t:
            self.play(FadeIn(head), Create(line), FadeIn(nums), run_time=1.0)
            self.play(FadeIn(tab.rules), run_time=0.4)
            t.wait_until("The exact chance")
            self.play(FadeIn(VGroup(*tab.cells[3])), Create(truth), run_time=0.8)
            t.wait_until("Boole's inequality gives")
            self.play(FadeIn(VGroup(*tab.cells[0])), Create(s1), run_time=0.9)
            t.wait_until("The pairs give")
            self.play(FadeIn(VGroup(*tab.cells[1])), Create(s2), run_time=1.0)
            t.wait_until("One more term")
            self.play(FadeIn(VGroup(*tab.cells[2])), Create(s3), run_time=1.0)

    def boole_overlap(self):
        self.slide("boole-overlap", "Boole is exact for disjoint events, loose for copies",
                   book_section="s-basic-consequences-of-the-axioms")

        def panel(offsets, title, verdict):
            box = Rectangle(width=4.6, height=3.0, stroke_color=th.INK_4, stroke_width=1.5)
            circles = VGroup(*[
                Circle(radius=0.6, color=c, stroke_width=3, fill_color=c, fill_opacity=0.12).move_to(
                    box.get_center() + off)
                for off, c in zip(offsets, [self.color, th.ORANGE, th.TEAL])
            ])
            head = kit.label(title, size=th.SIZE_LABEL, color=th.INK_2, weight=SEMIBOLD)
            head.next_to(box, UP, buff=0.2)
            v = kit.prose(verdict, size=th.SIZE_SMALL, width=None)
            v.next_to(box, DOWN, buff=0.25)
            return VGroup(head, box, circles, v)

        left = panel([LEFT * 1.4, ORIGIN, RIGHT * 1.4], "Three disjoint events",
                     r"union $0.3$, \ $S_1 = 0.3$: exact")
        right = panel([LEFT * 0.05 + UP * 0.03, RIGHT * 0.05, DOWN * 0.04], "One event, three times",
                      r"union $0.1$, \ $S_1 = 0.3$: three times too big")
        note = kit.prose(r"Each event has probability $0.1$. Real events sit between the two extremes.",
                         size=th.SIZE_SMALL, width=None, color=th.INK_3)
        row = VGroup(left, right).arrange(RIGHT, buff=1.0)
        col = VGroup(row, note).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "How good is Boole's inequality on its own? "
            "It depends on how much the events overlap. "
            "If they are disjoint, nothing is counted twice, and the bound is exact. "
            "Three disjoint events of probability 0.1 have a union of probability 0.3. "
            "Next, take the same event three times over. "
            "The union still has probability 0.1, but the bound says 0.3, three times too much. "
            "Real events sit between these extremes. "
            "The bound is safe in every case, and it is tight when overlaps are rare."
        ) as t:
            t.wait_until("If they are disjoint")
            self.play(FadeIn(left[0]), Create(left[1]), LaggedStart(*[Create(c) for c in left[2]], lag_ratio=0.3),
                      run_time=1.2)
            t.wait_until("Three disjoint")
            self.play(FadeIn(left[3]), run_time=0.6)
            t.wait_until("Next, take the same")
            self.play(FadeIn(right[0]), Create(right[1]), LaggedStart(*[Create(c) for c in right[2]], lag_ratio=0.3),
                      run_time=1.2)
            t.wait_until("The union still")
            self.play(FadeIn(right[3]), run_time=0.6)
            t.wait_until("Real events")
            self.play(FadeIn(note), run_time=0.6)

    def bonferroni_correction(self):
        self.slide("bonferroni-correction", "Bonferroni's correction is Boole's inequality",
                   book_section="s-what-continuity-buys-later-in-the-book")
        f = kit.formula(r"P(\text{any false alarm}) \le \sum_{i=1}^{m} \frac{\alpha}{m} = \alpha",
                        size=th.SIZE_MATH)
        tab = kit.table(
            [
                [r"Boole's bound", "$0.0500$"],
                [r"tests independent", "$0.0488$"],
                [r"tests identical", "$0.0025$"],
            ],
            header=[r"$m = 20$, each at $0.05/20 = 0.0025$", r"$P(\text{any false alarm})$"],
            align=["l", "r"], size=th.SIZE_SMALL,
        )
        note = kit.prose(r"Safe under any dependence; cautious when the tests overlap. "
                         r"\textit{Many tests at once} develops this.", size=th.SIZE_SMALL, width=11.5,
                         color=th.INK_3)
        col = VGroup(f, tab, note).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.narrate(
            "This bound sits behind a tool from the chapter on many tests at once. "
            "Suppose you run 20 hypothesis tests, and you want the chance of any false alarm to be at most 0.05. "
            "Run each test at level 0.05 divided by 20, which is 0.0025. "
            "Boole's inequality bounds the chance of at least one false alarm by 20 times 0.0025, which is 0.05. "
            "That holds whatever the dependence between the tests. "
            "If the tests are independent, the true chance is about 0.0488, close to the bound. "
            "If they all test the same thing, it is only 0.0025, and the correction is very cautious. "
            "That caution is the price of assuming nothing about dependence."
        ) as t:
            t.wait_until("Run each test")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.7)
            t.wait_until("Boole's inequality bounds")
            self.play(Write(f), FadeIn(VGroup(*tab.cells[1])), run_time=1.2)
            t.wait_until("If the tests are independent")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.6)
            t.wait_until("If they all test")
            self.play(FadeIn(VGroup(*tab.cells[3])), run_time=0.6)
            t.wait_until("That caution")
            self.play(FadeIn(note), run_time=0.6)

    # Matching ----------------------------------------------------------------

    def secret_santa(self):
        self.slide("secret-santa", "Nobody should draw their own name", book_section="s-the-matching-problem")
        drawn = [2, 3, 1, 4, 6, 5]
        tab = kit.table(
            [["slip drawn"] + [f"${v}$" for v in drawn]],
            header=["person"] + [f"${i}$" for i in range(1, 7)],
            align=["l"] + ["c"] * 6, size=th.SIZE_BODY, col_gap=0.8,
        )
        q = kit.formula(r"P(\text{nobody draws their own name}) = \;?", size=th.SIZE_MATH)
        note = kit.prose(r"All $n!$ orders of the slips equally likely.", size=th.SIZE_SMALL, width=None,
                         color=th.INK_3)
        col = VGroup(q, note, tab).arrange(DOWN, buff=0.6)
        self.place(col)
        bad = SurroundingRectangle(VGroup(tab.cells[0][4], tab.cells[1][4]), color=th.BAD, buff=0.12,
                                   stroke_width=3)
        with self.narrate(
            "Here is a problem that looks hopeless by direct counting. "
            "At an office party, n people put their names in a hat for Secret Santa. "
            "Each draws one slip at random, and every order of the slips is equally likely. "
            "Anyone who draws their own name spoils the game. "
            "What is the chance that nobody draws their own name? "
            "Here is one draw for six people. "
            "Person 4 drew their own slip, so this draw fails. "
            "Counting the good orders directly is messy. "
            "Inclusion-exclusion makes it short."
        ) as t:
            t.wait_until("Each draws")
            self.play(FadeIn(note), run_time=0.6)
            t.wait_until("What is the chance")
            self.play(Write(q), run_time=1.0)
            t.wait_until("Here is one draw")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(tab.cells[1][0]), run_time=0.6)
            self.play(LaggedStart(*[FadeIn(c, shift=DOWN * 0.1) for c in tab.cells[1][1:]], lag_ratio=0.2),
                      run_time=1.4)
            t.wait_until("Person 4")
            self.play(Create(bad), tab.cells[1][4].animate.set_color(th.BAD), run_time=0.7)

    def santa_terms(self):
        self.slide("santa-terms", "Each term is one over k factorial", book_section="s-the-matching-problem")
        top = kit.prose(r"$A_i$: person $i$ draws their own name.", size=th.SIZE_BODY, width=None)
        d = kit.Derivation([
            r"P(A_{i_1} \cap \cdots \cap A_{i_k}) &= \frac{(n-k)!}{n!}",
            r"S_k &= \binom{n}{k}\frac{(n-k)!}{n!} = \frac{1}{k!}",
            r"P(\text{no match}) &= 1 - S_1 + S_2 - \cdots = \sum_{k=0}^{n} \frac{(-1)^k}{k!}",
        ])
        col = VGroup(top, d).arrange(DOWN, buff=0.6, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Let A i be the event that person i draws their own name. "
            "Fix any k particular people, and suppose all of them draw their own names. "
            "The other n minus k slips can go in any order, so that event holds in n minus k factorial of the "
            "n factorial orders. "
            "There are n choose k ways to pick the k people, and the factorials cancel. "
            "So S k is one over k factorial. "
            "Subtract the union from 1, and the chance that nobody matches is 1 minus 1, plus a half, minus a sixth, "
            "and so on, alternating to n. "
            "The size of the party has almost vanished from the formula."
        ) as t:
            self.play(FadeIn(top), run_time=0.7)
            t.wait_until("The other n minus k")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("There are n choose k")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("Subtract the union")
            self.play(d.show(2), run_time=1.2)

    def santa_limit(self):
        self.slide("santa-limit", "The answer hardly depends on n", book_section="s-the-matching-problem")
        ax = kit.axes([1, 10.5, 1], [0.2, 0.55, 0.05], width=7.4, height=4.0, x_numbers=list(range(2, 11)),
                      x_label="n")
        yl = y_ticks(ax, [0.25, 0.35, 0.45, 0.55], ["0.25", "0.35", "0.45", "0.55"])
        ax.add(yl)
        leg = kit.legend([(r"\text{exact}", self.color), (r"(1 - 1/n)^n", th.ORANGE)])
        side = VGroup(
            leg,
            kit.table([["$2$", "$0.5$"], ["$3$", "$0.333$"], ["$4$", "$0.375$"]], header=["$n$", "exact"],
                      align="r", size=th.SIZE_SMALL),
            kit.prose(r"From $n = 7$: $0.3679 = 1/e$ to four places.", size=th.SIZE_SMALL, width=4.0),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        lim = dashed_h(ax, 1 / e, color=th.INK_3)
        lim_t = kit.math_label(r"1/e", color=th.INK_3).next_to(ax.c2p(10.5, 1 / e), UP, buff=0.08)
        pts = VGroup(*[Dot(ax.c2p(n, v), radius=0.08, color=self.color) for n, v in zip(SANTA_N, SANTA)])
        joins = polyline([ax.c2p(n, v) for n, v in zip(SANTA_N, SANTA)], self.color, stroke=2.5)
        naive = VGroup(*[Dot(ax.c2p(n, v), radius=0.07, color=th.ORANGE) for n, v in zip(SANTA_N, SANTA_NAIVE)])
        with self.narrate(
            "Here are the answers for parties of 2 to 10 people. "
            "With 2 people, the chance is one half. "
            "With 3, it is one third, and with 4 it is 0.375. "
            "After that the values settle almost at once on 0.3679, which is one over e, the limit of the series. "
            "From 7 people on, the answer agrees with one over e to four decimal places. "
            "A party of 10 and a stadium of ten thousand both leave nobody holding their own name about 37 percent "
            "of the time. "
            "The orange points are a tempting shortcut: treat each person as matching independently, with chance "
            "one over n. "
            "It has the same limit, but it is too low for small parties, because matches are not independent."
        ) as t:
            self.play(Create(ax), run_time=0.8)
            t.wait_until("With 2 people")
            self.play(FadeIn(pts[0], scale=0.5), run_time=0.5)
            t.wait_until("With 3")
            self.play(FadeIn(pts[1], scale=0.5), FadeIn(pts[2], scale=0.5), FadeIn(side[1]), run_time=0.8)
            t.wait_until("After that")
            self.play(LaggedStart(*[FadeIn(p, scale=0.5) for p in pts[3:]], lag_ratio=0.15), Create(joins),
                      Create(lim), FadeIn(lim_t), run_time=1.6)
            t.wait_until("From 7 people")
            self.play(FadeIn(side[2]), run_time=0.6)
            t.wait_until("The orange points")
            self.play(LaggedStart(*[FadeIn(p, scale=0.5) for p in naive], lag_ratio=0.1), FadeIn(leg), run_time=1.2)

    def santa_simulation(self):
        self.slide("santa-simulation", "Twenty thousand parties of twelve", book_section="s-the-matching-problem")
        ax = kit.axes([0, 20000, 2500], [0.25, 0.5, 0.05], width=8.4, height=3.8,
                      x_numbers=[0, 5000, 10000, 15000, 20000], x_label=r"\text{parties}")
        ax.add(y_ticks(ax, [0.3, 0.4, 0.5], ["0.3", "0.4", "0.5"]))
        side = kit.prose(r"Fraction with no match after $20{,}000$ parties: $0.369$.", size=th.SIZE_SMALL, width=3.4)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.5)
        self.place(group)
        lim = dashed_h(ax, 1 / e, color=th.INK_3)
        lim_t = kit.math_label(r"1/e", color=th.INK_3).next_to(ax.c2p(20000, 1 / e), UP, buff=0.08)
        idx = np.unique(np.concatenate([np.arange(20, 400, 4), np.linspace(400, 19999, 300).astype(int)]))
        pts = [ax.c2p(i + 1, float(np.clip(SANTA_RUN[i], 0.25, 0.5))) for i in idx]
        run = polyline(pts, self.color, stroke=3)
        with self.narrate(
            "Check it by simulation. "
            "Shuffle the slips for a party of 12, twenty thousand times. "
            "After each party, record the fraction of parties so far in which nobody drew their own name. "
            "Early on the fraction jumps about. "
            "As parties accumulate, it settles near the line at one over e. "
            "After twenty thousand parties it is 0.369. "
            "Simulation is a good habit whenever a counting argument feels slippery, because it checks the model and "
            "the algebra at once."
        ) as t:
            self.play(Create(ax), Create(lim), FadeIn(lim_t), run_time=0.9)
            t.wait_until("After each party")
            self.play(Create(run), run_time=max(1.5, t.until("After twenty thousand") - 0.2), rate_func=linear)
            self.play(FadeIn(side), run_time=0.6)

    def santa_count(self):
        self.slide("santa-count", "How many people draw themselves?", book_section="s-the-matching-problem")
        ax = kit.axes([-0.5, 5.5, 1], [0, 0.42, 0.1], width=7.0, height=3.8, x_numbers=[0, 1, 2, 3, 4, 5],
                      x_label=r"\text{matches}")
        left_axis(ax, [0, 0.1, 0.2, 0.3, 0.4], ["0", "0.1", "0.2", "0.3", "0.4"])
        leg = kit.legend([(r"\text{simulation, } n = 12", self.color), (r"\text{Poisson, mean } 1", th.INK)])
        side = VGroup(
            leg,
            kit.prose(r"$0$ or $1$ match: about $37\%$ each. $2$ matches: about $18\%$.", size=th.SIZE_SMALL,
                      width=4.0),
            kit.prose(r"\textit{The standard families} meets the Poisson; \textit{Counting} derives this limit.",
                      size=th.SIZE_LABEL, width=4.0, color=th.INK_3),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        bars = cat_bars(ax, range(6), SANTA_COUNTS, self.color, width=0.6)
        pois = VGroup(*[Dot(ax.c2p(k, stats.poisson.pmf(k, 1)), radius=0.08, color=th.INK) for k in range(6)])
        with self.narrate(
            "The same simulation answers a second question: how many people draw their own name? "
            "The bars are the simulated fractions for zero matches, one match, two, and more. "
            "No match and exactly one match each happen about 37 percent of the time. "
            "Two matches happen about 18 percent of the time, and three or more are rare. "
            "The dots are a Poisson distribution with mean 1, and they sit on the bars. "
            "On average, exactly one person draws their own name, whatever the size of the party. "
            "Each of the n people draws their own name with chance one over n, and expected values add, even for "
            "dependent events, so the mean is n times one over n, which is 1. "
            "The chapter on the standard families meets the Poisson properly, and the Counting chapter derives "
            "this limit."
        ) as t:
            self.play(Create(ax), run_time=0.7)
            t.wait_until("The bars are")
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.15), FadeIn(leg[0]),
                      run_time=1.4)
            t.wait_until("No match and")
            self.play(FadeIn(side[1]), run_time=0.6)
            t.wait_until("The dots are")
            self.play(LaggedStart(*[FadeIn(p, scale=0.5) for p in pois], lag_ratio=0.15), FadeIn(leg[1]),
                      run_time=1.0)
            t.wait_until("The chapter on the standard")
            self.play(FadeIn(side[2]), run_time=0.6)

    # Counting ------------------------------------------------------------------

    def overcount_test(self):
        self.slide("overcount-test", "Count each outcome exactly once", book_section="s-counting-without-overcounting")
        box = kit.callout(
            "note",
            r"Take one particular outcome, and ask how many times your procedure builds it. "
            r"The answer must be \textit{once}, for every outcome.",
            self.tier, title="The overcount test", width=10.0,
        )
        hands = kit.formula(r"\binom{52}{5} = 2{,}598{,}960 \text{ equally likely five-card hands}",
                            size=th.SIZE_MATH_SMALL)
        col = VGroup(box, hands).arrange(DOWN, buff=0.7)
        self.place(col)
        with self.narrate(
            "Most mistakes in counting are overcounts. "
            "A description of how to build an outcome hides a choice of order, and the same outcome gets built twice. "
            "The defence is a simple test. "
            "Take one particular outcome, and ask how many times your procedure builds it. "
            "If the answer is once for every outcome, the count is right. "
            "If it is twice for some, you have overcounted. "
            "Poker hands make a good laboratory. "
            "Deal five cards from a pack of 52, and there are 52 choose 5 equally likely hands, about 2.6 million."
        ) as t:
            t.wait_until("Take one particular")
            self.play(FadeIn(box, shift=UP * 0.1), run_time=0.9)
            t.wait_until("Deal five cards")
            self.play(Write(hands), run_time=1.2)

    def _hand(self, cards, colors=None):
        g = VGroup()
        for i, c in enumerate(cards):
            red = c[-1] in "♥♦"
            col = th.BAD if red else th.INK
            if colors is not None:
                col = colors[i]
            card = RoundedRectangle(width=0.85, height=1.15, corner_radius=0.08, stroke_color=th.INK_4,
                                    stroke_width=1.5, fill_color=th.RAISE, fill_opacity=1)
            txt = kit.label(c, size=th.SIZE_SMALL, color=col, weight=SEMIBOLD).move_to(card)
            g.add(VGroup(card, txt))
        g.arrange(RIGHT, buff=0.15)
        return g

    def full_house(self):
        self.slide("full-house", "A full house: different roles, one build",
                   book_section="s-counting-without-overcounting")
        hand = self._hand(["K♠", "K♥", "K♦", "5♣", "5♠"])
        steps = kit.table(
            [
                ["rank of the triple", "$13$"],
                ["its three suits", r"$\binom43 = 4$"],
                ["rank of the pair", "$12$"],
                ["its two suits", r"$\binom42 = 6$"],
            ],
            align=["l", "r"], size=th.SIZE_SMALL,
        )
        res = kit.formula(r"13 \times 4 \times 12 \times 6 = 3744, \qquad P = \frac{3744}{2{,}598{,}960} "
                          r"\approx 0.0014", size=th.SIZE_MATH_SMALL)
        top = VGroup(hand, steps).arrange(RIGHT, buff=1.0)
        col = VGroup(top, res).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "A full house is three cards of one rank and two of another, such as three kings and two fives. "
            "Choose the rank of the triple: 13 ways. "
            "Choose its three suits: 4 ways. "
            "Choose the rank of the pair, from the 12 ranks left. "
            "Then choose its two suits: 6 ways. "
            "Multiplying gives 3744 hands. "
            "Apply the test to three kings and two fives. "
            "The procedure builds it once, because the kings must be the triple and the fives must be the pair. "
            "The roles differ, so the order of the choices does no harm. "
            "The probability is about 0.0014."
        ) as t:
            self.play(LaggedStart(*[FadeIn(c, shift=UP * 0.1) for c in hand], lag_ratio=0.15),
                      FadeIn(steps.rules), run_time=1.2)
            for r, frag in zip(steps.cells, ["Choose the rank of the triple", "Choose its three", "Choose the rank of the pair",
                                             "Then choose its two"]):
                t.wait_until(frag)
                self.play(FadeIn(VGroup(*r)), run_time=0.5)
            t.wait_until("Multiplying gives")
            self.play(Write(res), run_time=1.2)
            t.wait_until("The procedure builds it once")
            self.play(FadeIn(kit.underline(VGroup(*hand[:3]), self.color)),
                      FadeIn(kit.underline(VGroup(*hand[3:]), th.ORANGE)), run_time=0.7)

    def two_pairs(self):
        self.slide("two-pairs", "Two pairs: the same role, built twice", book_section="s-counting-without-overcounting")
        hand = self._hand(["K♠", "K♥", "5♦", "5♣", "9♠"])
        b1 = kit.prose(r"kings first, then fives", size=th.SIZE_SMALL, width=None, color=self.color)
        b2 = kit.prose(r"fives first, then kings", size=th.SIZE_SMALL, width=None, color=th.ORANGE)
        builds = VGroup(b1, b2).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        top = VGroup(hand, builds).arrange(RIGHT, buff=0.8)
        d = kit.Derivation([
            r"\text{naive: } 13 \times 6 \times 12 \times 6 \times 44 &= 247{,}104",
            r"\text{right: } \binom{13}{2} \times 6^2 \times 44 &= 123{,}552",
        ])
        p = kit.prose(r"$P(\text{two pairs}) = 123{,}552 / 2{,}598{,}960 \approx 0.048$", size=th.SIZE_SMALL,
                      width=None)
        col = VGroup(top, d, p).arrange(DOWN, buff=0.55)
        self.place(col)
        cross = Line(d.lines[0].get_left(), d.lines[0].get_right(), color=th.BAD, stroke_width=4)
        with self.narrate(
            "Two pairs looks similar: two kings, two fives, and a fifth card of another rank, such as a nine. "
            "The tempting count copies the full house. "
            "Choose a rank for the first pair and its suits, a rank for the second pair and its suits, and a fifth "
            "card from the 44 of other ranks. "
            "That gives 247,104. "
            "Apply the test. "
            "Kings first, then fives, builds this hand, and so does fives first, then kings. "
            "Every hand is built twice. "
            "The two pairs play the same role, so choose their ranks together, as an unordered set: 13 choose 2. "
            "The right count is 123,552, and the probability is about 0.048."
        ) as t:
            self.play(LaggedStart(*[FadeIn(c, shift=UP * 0.1) for c in hand], lag_ratio=0.15), run_time=1.0)
            t.wait_until("That gives")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("Kings first")
            self.play(FadeIn(b1), run_time=0.6)
            self.play(FadeIn(b2), run_time=0.6)
            t.wait_until("Every hand")
            self.play(Create(cross), run_time=0.6)
            t.wait_until("The right count")
            self.play(d.show(1), FadeIn(p), run_time=1.2)

    def committee(self):
        self.slide("committee", "At least one: the classic overcount", book_section="s-counting-without-overcounting")
        q = kit.prose(r"A committee of $3$ from $6$ women and $4$ men, with at least one woman.", size=th.SIZE_BODY,
                      width=None)
        naive = kit.formula(r"\text{naive: } 6 \times \binom{9}{2} = 216", size=th.SIZE_MATH_SMALL)
        tab = kit.table(
            [
                ["$1$", "$36$", "$1$", "$36$"],
                ["$2$", "$60$", "$2$", "$120$"],
                ["$3$", "$20$", "$3$", "$60$"],
                ["total", "$116$", "", "$216$"],
            ],
            header=["women", "committees", "built", "counted"],
            align="r", size=th.SIZE_SMALL,
        )
        right = kit.formula(r"\text{complement: } \binom{10}{3} - \binom{4}{3} = 120 - 4 = 116",
                            size=th.SIZE_MATH_SMALL)
        mid = VGroup(naive, tab).arrange(RIGHT, buff=1.0)
        col = VGroup(q, mid, right).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.narrate(
            "The same trap hides in almost any question about at least one. "
            "Choose a committee of 3 from 6 women and 4 men, with at least one woman. "
            "A tempting count picks a woman first, in 6 ways, then any 2 of the other 9 people, in 36 ways. "
            "That gives 216. "
            "Apply the test. "
            "A committee with two women is built twice, once for each woman who could be picked first. "
            "A committee with three women is built three times. "
            "The table shows the damage. "
            "The clean route is the complement: all 120 committees, minus the 4 with no women at all. "
            "That leaves 116. "
            "Choosing the route that avoids overcounting is most of the skill."
        ) as t:
            self.play(FadeIn(q), run_time=0.7)
            t.wait_until("That gives")
            self.play(Write(naive), run_time=0.9)
            t.wait_until("Apply the test")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(VGroup(*tab.cells[1])), run_time=0.7)
            t.wait_until("A committee with two")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.6)
            t.wait_until("A committee with three")
            self.play(FadeIn(VGroup(*tab.cells[3])), run_time=0.6)
            t.wait_until("The table shows")
            self.play(FadeIn(VGroup(*tab.cells[4])), run_time=0.6)
            t.wait_until("The clean route")
            self.play(Write(right), run_time=1.2)

    def second_card(self):
        self.slide("second-card", "Every position holds an ace with chance 4 in 52",
                   book_section="s-where-the-axioms-and-the-modelling-break")
        ax = kit.axes([0.5, 8.5, 1], [0, 0.1, 0.02], width=7.4, height=3.6, x_numbers=list(range(1, 9)),
                      x_label=r"\text{position in the deck}")
        ax.add(y_ticks(ax, [0, 0.04, 0.08], ["0", "0.04", "0.08"]))
        side = VGroup(
            kit.prose(r"$20{,}000$ shuffles: fraction of decks with an ace in each position.", size=th.SIZE_SMALL,
                      width=4.0),
            kit.prose(r"Every position: $4/52 \approx 0.077$, by symmetry.", size=th.SIZE_SMALL, width=4.0),
            kit.prose(r"Knowing the first card changes the second: that is conditioning.", size=th.SIZE_SMALL,
                      width=4.0, color=th.INK_3),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        bars = cat_bars(ax, range(1, 9), ACE_POS, self.color, width=0.6)
        ref = dashed_h(ax, 4 / 52, color=th.ORANGE, stroke=2.5)
        with self.narrate(
            "One more trap, about drawing without replacement. "
            "Deal two cards from a shuffled pack. "
            "The second draw depends on the first, so many people conclude that the second card cannot be an ace "
            "with chance 4 out of 52. "
            "It is 4 out of 52. "
            "Every ordering of the pack is equally likely, so by symmetry any position is as likely as any other "
            "to hold a given card. "
            "The bars show twenty thousand shuffles: the fraction with an ace in each of the first eight positions. "
            "Every bar sits near 0.077. "
            "Dependence changes the chance for the second card once you have seen the first. "
            "That is a conditional probability, the subject of the chapter on conditioning and Bayes."
        ) as t:
            self.play(Create(ax), run_time=0.7)
            t.wait_until("Every ordering")
            self.play(Create(ref), FadeIn(side[1]), run_time=0.8)
            t.wait_until("The bars show")
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.12), FadeIn(side[0]),
                      run_time=1.4)
            t.wait_until("Dependence changes")
            self.play(FadeIn(side[2]), run_time=0.6)

    # Collisions ----------------------------------------------------------------

    def collisions(self):
        self.slide("collisions", "When do random choices collide?",
                   book_section="s-computing-the-birthday-problem-three-ways")
        q = kit.prose(r"$n$ customers each choose a four-digit PIN at random from $d = 10{,}000$.",
                      size=th.SIZE_BODY, width=None)
        d = kit.Derivation([
            r"P(\text{all different}) &= \frac{d\,(d-1)\cdots(d-n+1)}{d^{\,n}}",
            r"&= \prod_{i=0}^{n-1}\Big(1 - \frac{i}{d}\Big)",
        ])
        note = kit.prose(r"Exact, but it hides how the answer grows with $n$.", size=th.SIZE_SMALL, width=None,
                         color=th.INK_3)
        col = VGroup(q, d, note).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "The undergraduate lecture solved the birthday problem exactly, for 365 days. "
            "The same question appears everywhere, with a different number of boxes. "
            "Here, n customers each choose a four-digit PIN at random, from ten thousand possibilities. "
            "What is the chance that two of them choose the same PIN? "
            "Count as before. "
            "The first customer has d choices, the second d minus 1 that avoid the first, and so on. "
            "Divide by d to the power n, the number of ways to choose with no restriction. "
            "Rearranged, the chance that all n PINs differ is the product of 1 minus i over d, for i from zero to "
            "n minus 1. "
            "That product is exact, but it hides how the answer grows."
        ) as t:
            t.wait_until("Here, n customers")
            self.play(FadeIn(q), run_time=0.8)
            t.wait_until("The first customer")
            self.play(d.show(0), run_time=1.2)
            t.wait_until("Rearranged")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("That product")
            self.play(FadeIn(note), run_time=0.6)

    def collision_approx(self):
        self.slide("collision-approx", "Pairs drive the answer", book_section="s-computing-the-birthday-problem-three-ways")
        d = kit.Derivation([
            r"\ln P(\text{all different}) &= \sum_{i=0}^{n-1} \ln\Big(1 - \frac{i}{d}\Big)",
            r"&\approx -\sum_{i=0}^{n-1} \frac{i}{d} = -\frac{n(n-1)}{2d}",
            r"P(\text{collision}) &\approx 1 - \exp\Big\{-\binom{n}{2}\Big/ d\Big\}",
        ])
        note = kit.prose(r"$\binom{n}{2}$ pairs, each matching with chance $1/d$: the answer grows like $n^2$, not $n$.",
                         size=th.SIZE_SMALL, width=None, color=th.INK_3)
        col = VGroup(d, note).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "Take logarithms, and the product becomes a sum. "
            "For small x, the log of 1 minus x is close to minus x. "
            "So the log of the no-collision probability is about minus the sum of i over d. "
            "That sum is n times n minus 1, over 2 d. "
            "The numerator, divided by 2, is the number of pairs, n choose 2. "
            "So the chance of a collision is about 1 minus e to the minus, pairs over d. "
            "Read it as: n choose 2 pairs, each matching with chance one over d. "
            "The answer grows with the number of pairs, roughly n squared, not with n."
        ) as t:
            self.play(d.show(0), run_time=1.1)
            t.wait_until("For small x")
            self.play(d.show(1), run_time=1.1)
            t.wait_until("So the chance of a collision")
            self.play(d.show(2), run_time=1.1)
            t.wait_until("Read it as")
            self.play(FadeIn(note), run_time=0.7)

    def pin_curve(self):
        self.slide("pin-curve", f"Even odds at {HALF_N} customers",
                   book_section="s-computing-the-birthday-problem-three-ways")
        ax = kit.axes([0, 250, 25], [0, 1, 0.25], width=8.0, height=4.0, x_numbers=[0, 50, 100, 150, 200, 250],
                      y_numbers=[0, 0.5, 1], x_label=r"n", y_label=r"P(\text{shared PIN})", decimals=0)
        ax.remove(ax.number_labels)
        ax.add(x_ticks(ax, [0, 50, 100, 150, 200, 250], ["0", "50", "100", "150", "200", "250"]))
        ax.add(y_ticks(ax, [0, 0.5, 1], ["0", "0.5", "1"]))
        leg = kit.legend([(r"\text{exact}", self.color), (r"1 - e^{-n(n-1)/2d}", th.ORANGE)])
        side = VGroup(
            leg,
            kit.prose(r"$n = 50$: $0.12$. $\ n = 200$: $0.87$.", size=th.SIZE_SMALL, width=3.6),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        ns = np.arange(1, 251)
        exact = polyline([ax.c2p(n, p_shared(int(n))) for n in ns], self.color, stroke=4)
        approx = DashedVMobject(polyline([ax.c2p(n, p_shared_approx(n)) for n in ns], th.ORANGE, stroke=3),
                                num_dashes=60)
        half = dashed_h(ax, 0.5, x1=HALF_N, color=th.INK_3)
        vl = kit.vline(ax, HALF_N, 0.5, color=th.INK_3)
        tag = kit.math_label(rf"n = {HALF_N}", color=th.INK).next_to(ax.c2p(HALF_N, 0.5), UL, buff=0.1)
        with self.narrate(
            "Here is the exact curve for ten thousand PINs, with the approximation drawn over it. "
            "They are almost indistinguishable. "
            "With 50 customers, the chance of a shared PIN is about 0.12. "
            f"It passes one half at {HALF_N} customers, far fewer than ten thousand. "
            "With 200 customers it is about 0.87. "
            "The approximation always sits slightly below the exact value, because the log of 1 minus x is a "
            "little less than minus x."
        ) as t:
            self.play(Create(ax), run_time=0.8)
            self.play(Create(exact), run_time=1.4)
            t.wait_until("They are almost")
            self.play(Create(approx), FadeIn(leg), run_time=1.0)
            t.wait_until("With 50 customers")
            self.play(FadeIn(side[1]), run_time=0.6)
            t.wait_until("It passes one half")
            self.play(Create(half), Create(vl), FadeIn(tag), run_time=0.9)

    def square_root_rule(self):
        self.slide("square-root-rule", "Collisions arrive near the square root of d",
                   book_section="s-computing-the-birthday-problem-three-ways")
        d = kit.Derivation([
            r"1 - e^{-n^2/2d} &= \tfrac12",
            r"n &\approx \sqrt{2\ln 2\; d} \approx 1.18\sqrt{d}",
        ])
        tab = kit.table(
            [
                [r"four-digit PINs", r"$10^4$", f"${SQRT_RULE[0]:.0f}$", f"${HALF_EXACT[0]}$"],
                [r"six-digit codes", r"$10^6$", f"${SQRT_RULE[1]:.0f}$", f"${HALF_EXACT[1]}$"],
                [r"32-bit checksums", r"$4.3 \times 10^9$", f"${SQRT_RULE[2]:,.0f}$".replace(",", "{,}"),
                 f"${HALF_EXACT[2]:,}$".replace(",", "{,}")],
            ],
            header=["", "$d$", r"$\sqrt{2\ln 2\, d}$", "exact"],
            align=["l", "r", "r", "r"], size=th.SIZE_SMALL,
        )
        col = VGroup(d, tab).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "Set the approximation equal to one half and solve. "
            "Ignoring the minus 1, n squared over 2 d equals the log of 2. "
            "So n is about 1.18 times the square root of d. "
            "For ten thousand PINs that gives 118, and the exact answer is 119. "
            "For six-digit codes, with a million values, it gives 1177, and the exact answer is 1178. "
            "For a 32-bit checksum, with about 4.3 billion values, it gives about 77 thousand. "
            "The exact product, summed in logs by computer, needs only one customer more. "
            "So a space of d values keeps random choices apart only up to about the square root of d of them. "
            "That is why systems that must avoid collisions use far more bits than the number of items suggests."
        ) as t:
            self.play(d.show(0), run_time=1.0)
            t.wait_until("So n is about")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("For ten thousand")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(VGroup(*tab.cells[1])), run_time=0.7)
            t.wait_until("For six-digit")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.6)
            t.wait_until("For a 32-bit")
            self.play(FadeIn(VGroup(*tab.cells[3])), run_time=0.6)

    def popular_pins(self):
        self.slide("popular-pins", "Real PINs are not uniform", book_section="s-computing-the-birthday-problem-three-ways")
        ax = kit.axes([0.5, 2.5, 1], [0, 0.7, 0.1], width=5.0, height=3.8, y_numbers=[0, 0.2, 0.4, 0.6], decimals=1,
                      y_label=r"P(\text{shared PIN})")
        ticks = VGroup(
            kit.label("uniform", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax.c2p(1, 0), DOWN, buff=0.18),
            kit.label("popular PINs", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax.c2p(2, 0), DOWN, buff=0.18),
        )
        side = VGroup(
            kit.prose(r"Groups of $30$ customers.", size=th.SIZE_SMALL, width=5.2),
            kit.prose(r"An invented model: one customer in five picks from $20$ favourite PINs; the rest "
                      r"choose uniformly.", size=th.SIZE_SMALL, width=5.2),
            kit.prose(r"Simulated over $20{,}000$ groups.", size=th.SIZE_SMALL, width=5.2, color=th.INK_3),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(VGroup(ax, ticks), side).arrange(RIGHT, buff=0.8)
        self.place(group)
        b_uni = cat_bars(ax, [1], [UNI_SHARED], self.color, width=0.6)
        b_pop = cat_bars(ax, [2], [POP_SHARED], th.ORANGE, width=0.6)
        t_uni = kit.math_label(f2(UNI_SHARED, 3), color=th.INK).next_to(b_uni, UP, buff=0.08)
        t_pop = kit.math_label(f2(POP_SHARED, 2), color=th.INK).next_to(b_pop, UP, buff=0.08)
        with self.narrate(
            "The formula assumes every PIN is equally likely, and real PINs are not. "
            "Take an invented model, to see the effect. "
            "Suppose one customer in five picks from a short list of 20 favourite PINs, and the rest choose uniformly. "
            "Look at groups of 30 customers. "
            "Under the uniform model, a shared PIN happens about 4 percent of the time. "
            "Simulate twenty thousand groups under the popular model. "
            "A shared PIN happens 55 percent of the time. "
            "A modest taste for favourites makes a collision more than ten times as likely."
        ) as t:
            self.play(Create(ax), FadeIn(ticks), run_time=0.8)
            t.wait_until("Suppose one customer")
            self.play(FadeIn(side[1]), run_time=0.6)
            t.wait_until("Look at groups")
            self.play(FadeIn(side[0]), run_time=0.5)
            t.wait_until("Under the uniform")
            self.play(GrowFromEdge(b_uni[0], DOWN), FadeIn(t_uni), run_time=0.8)
            t.wait_until("Simulate twenty")
            self.play(FadeIn(side[2]), run_time=0.5)
            t.wait_until("A shared PIN happens 55")
            self.play(GrowFromEdge(b_pop[0], DOWN), FadeIn(t_pop), run_time=1.0)

    def uniform_is_best(self):
        self.slide("uniform-is-best", "Uniform choices collide least",
                   book_section="s-computing-the-birthday-problem-three-ways")
        top = kit.prose(r"Two customers choosing independently match with chance $\sum_j p_j^2$.", size=th.SIZE_BODY,
                        width=None)
        d = kit.Derivation([
            r"\sum_j \Big(p_j - \frac1d\Big)^2 &= \sum_j p_j^2 - \frac2d\sum_j p_j + \frac{d}{d^2}",
            r"&= \sum_j p_j^2 - \frac1d \;\ge\; 0",
        ])
        res = kit.prose(r"So $\sum_j p_j^2 \ge 1/d$, with equality only for uniform choices. Popular model: "
                        rf"$\sum_j p_j^2 = {POP_S2:.4f} \approx 21/d$.", size=th.SIZE_SMALL, width=10.5)
        col = VGroup(top, d, res).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.narrate(
            "Here is why uneven choices always make collisions more likely. "
            "Two customers choosing independently both pick PIN j with chance p j squared. "
            "So a given pair matches with chance the sum of the p j squared. "
            "Expand the sum of squared gaps between each p j and one over d. "
            "Because the p j add to 1, that sum equals the sum of p j squared, minus one over d. "
            "A sum of squares is never negative. "
            "So the match chance for a pair is at least one over d, with equality only when every PIN is equally "
            "likely. "
            "For the popular model, the pair chance is 0.0021, about 21 times one over d. "
            "The chapter's Going deeper section makes the same point about real birthdays, which are not spread "
            "evenly over the year."
        ) as t:
            self.play(FadeIn(top), run_time=0.8)
            t.wait_until("Expand the sum")
            self.play(d.show(0), run_time=1.2)
            t.wait_until("Because the p j")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("So the match chance")
            self.play(FadeIn(res), run_time=0.8)

    # Bertrand ------------------------------------------------------------------

    def _circle(self, radius=1.7):
        c = Circle(radius=radius, color=th.INK_3, stroke_width=2.5)
        tri = Polygon(*[c.get_center() + radius * np.array([np.cos(a), np.sin(a), 0])
                        for a in (np.pi / 2, np.pi / 2 + 2 * np.pi / 3, np.pi / 2 + 4 * np.pi / 3)],
                      color=th.INK_4, stroke_width=2)
        return VGroup(c, tri)

    def _chords(self, circ, data, k=32):
        mx, my, half, ends = data
        R = circ[0].width / 2
        c = circ[0].get_center()
        g = VGroup()
        if ends is not None:
            # Rotate each chord so that its first endpoint sits at the top.
            a, b = ends
            b_rot = b[:k] - a[:k] + np.pi / 2
            mx = (np.cos(np.pi / 2) + np.cos(b_rot)) / 2
            my = (np.sin(np.pi / 2) + np.sin(b_rot)) / 2
        for i in range(k):
            m = np.array([mx[i], my[i], 0])
            norm = np.linalg.norm(m)
            if norm < 1e-9:
                u = np.array([1.0, 0, 0])
            else:
                u = np.array([-m[1], m[0], 0]) / norm
            p1 = c + R * (m + half[i] * u)
            p2 = c + R * (m - half[i] * u)
            long = 2 * half[i] > ROOT3
            g.add(Line(p1, p2, color=self.color if long else th.INK_4, stroke_width=2.5 if long else 1.5,
                       stroke_opacity=1.0 if long else 0.6))
        return g

    def bertrand_question(self):
        self.slide("bertrand-question", "Pick a chord at random",
                   book_section="s-where-the-axioms-and-the-modelling-break")
        circ = self._circle()
        side = VGroup(
            kit.prose(r"Circle of radius $1$; the inscribed triangle has side $\sqrt3 \approx 1.73$.",
                      size=th.SIZE_SMALL, width=5.4),
            kit.formula(r"P(\text{chord} > \sqrt3) = \;?", size=th.SIZE_MATH_SMALL),
            kit.prose(r"Bertrand, 1889. ``At random'' does not yet say what is uniform.", size=th.SIZE_SMALL,
                      width=5.4, color=th.INK_3),
        ).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        group = VGroup(circ, side).arrange(RIGHT, buff=1.0)
        self.place(group)
        R = circ[0].width / 2
        c = circ[0].get_center()
        a1, a2 = 0.3, 2.6
        chord = Line(c + R * np.array([np.cos(a1), np.sin(a1), 0]), c + R * np.array([np.cos(a2), np.sin(a2), 0]),
                     color=th.ORANGE, stroke_width=4)
        with self.narrate(
            "So far, equally likely has always had an obvious meaning. "
            "Here is a case where it does not. "
            "Draw a circle of radius 1, and inscribe an equilateral triangle. "
            "Its sides have length root 3, about 1.73. "
            "Then draw a chord of the circle at random. "
            "What is the chance that it is longer than the side of the triangle? "
            "Joseph Bertrand posed this in 1889. "
            "The trouble is the phrase at random. "
            "There is more than one natural way to pick a chord, and each is a different probability function."
        ) as t:
            t.wait_until("Draw a circle")
            self.play(Create(circ[0]), Create(circ[1]), run_time=1.2)
            t.wait_until("Its sides")
            self.play(FadeIn(side[0]), run_time=0.6)
            t.wait_until("Then draw a chord")
            self.play(Create(chord), run_time=0.7)
            t.wait_until("What is the chance")
            self.play(Write(side[1]), run_time=0.9)
            t.wait_until("Joseph Bertrand")
            self.play(FadeIn(side[2]), run_time=0.6)

    def _bertrand_slide(self, sid, title, data, frac, exact_tex, lines, narration, extra=None, frags=()):
        self.slide(sid, title, book_section="s-where-the-axioms-and-the-modelling-break")
        circ = self._circle()
        side = VGroup(
            *[kit.prose(s, size=th.SIZE_SMALL, width=5.4) for s in lines],
            kit.prose(rf"Exact ${exact_tex}$. Simulated, $20{{,}}000$ chords: ${frac:.3f}$.", size=th.SIZE_SMALL,
                      width=5.4, color=th.INK_3),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(circ, side).arrange(RIGHT, buff=1.0)
        self.place(group)
        chords = self._chords(circ, data)
        ex = extra(circ) if extra else VGroup()
        ex.set_z_index(2)
        with self.narrate(narration) as t:
            self.add(circ)
            t.wait_until(frags[0])
            self.play(FadeIn(side[0]), FadeIn(ex), run_time=0.8)
            t.wait_until(frags[1])
            self.play(LaggedStart(*[Create(ch) for ch in chords], lag_ratio=0.04), run_time=2.0)
            for row, frag in zip(side[1:], frags[2:]):
                t.wait_until(frag)
                self.play(FadeIn(row), run_time=0.6)

    def bertrand_endpoints(self):
        def arc(circ):
            R = circ[0].width / 2
            c = circ[0].get_center()
            return Arc(radius=R, start_angle=np.pi / 2 + 2 * np.pi / 3, angle=2 * np.pi / 3, arc_center=c,
                       color=th.ORANGE, stroke_width=8)

        self._bertrand_slide(
            "bertrand-endpoints", "Random endpoints: one third", B1, B_FRAC[0], r"1/3",
            [r"Pick both endpoints uniformly on the circle.",
             r"Long exactly when the second endpoint lands on the far third of the circle."],
            "Method one: pick the two endpoints independently and uniformly around the circle. "
            "Turn the circle so that the first endpoint is at the top corner of the triangle. "
            "The long chords are drawn in colour. "
            "A chord is longer than the side exactly when its second endpoint lands on the arc opposite, between "
            "the triangle's other two corners. "
            "That arc is one third of the circle, so the probability is one third. "
            "Among twenty thousand simulated chords, the fraction of long ones is 0.338.",
            extra=arc,
            frags=["Method one", "The long chords", "A chord is longer", "Among twenty"],
        )

    def bertrand_distance(self):
        def mark(circ):
            R = circ[0].width / 2
            return DashedVMobject(Circle(radius=R / 2, color=th.ORANGE, stroke_width=3).move_to(circ[0].get_center()),
                                  num_dashes=30)

        self._bertrand_slide(
            "bertrand-distance", "Random distance from the centre: one half", B2, B_FRAC[1], r"1/2",
            [r"Pick a direction, then the chord's distance $r$ from the centre uniformly on $[0, 1]$.",
             r"Length $2\sqrt{1 - r^2} > \sqrt3$ exactly when $r < \tfrac12$: the chord crosses the dashed circle."],
            "Method two: pick a direction, then pick the chord's distance from the centre uniformly between 0 and 1. "
            "Here are the first few dozen chords. "
            "A chord at distance r has length 2 times the root of 1 minus r squared. "
            "That beats root 3 exactly when r is less than one half. "
            "Half of the distances qualify, so the probability is one half. "
            "In simulation, the fraction is 0.500.",
            extra=mark,
            frags=["Method two", "Here are the first", "A chord at distance", "Half of the distances"],
        )

    def bertrand_midpoint(self):
        def inner(circ):
            R = circ[0].width / 2
            return Circle(radius=R / 2, color=th.ORANGE, stroke_width=2.5, fill_color=th.ORANGE,
                          fill_opacity=0.12).move_to(circ[0].get_center())

        self._bertrand_slide(
            "bertrand-midpoint", "Random midpoint: one quarter", B3, B_FRAC[2], r"1/4",
            [r"Pick the chord's midpoint uniformly over the disc.",
             r"Long exactly when the midpoint lies in the inner disc of radius $\tfrac12$: a quarter of the area."],
            "Method three: pick the chord's midpoint uniformly over the whole disc. "
            "Draw the chord through it, at right angles to the radius. "
            "The chord is long exactly when its midpoint lies within one half of the centre. "
            "That inner disc has a quarter of the area, so the probability is one quarter. "
            "The simulation gives 0.253. "
            "Three reasonable methods give three different answers.",
            extra=inner,
            frags=["Method three", "Draw the chord", "The chord is long", "The simulation"],
        )

    def bertrand_lengths(self):
        self.slide("bertrand-lengths", "Three probability functions on the same chords",
                   book_section="s-where-the-axioms-and-the-modelling-break")
        ax = kit.axes([0, 2, 0.25], [0, 3.5, 0.5], width=7.6, height=4.0, x_numbers=[0, 1, 2],
                      y_numbers=[0, 1, 2, 3], x_label=r"\text{chord length}")
        ax.remove(ax.number_labels)
        ax.add(x_ticks(ax, [0, 0.5, 1, 1.5, 2], ["0", "0.5", "1", "1.5", "2"]))
        ax.add(y_ticks(ax, [0, 1, 2, 3], ["0", "1", "2", "3"]))
        cols = [self.color, th.ORANGE, th.PURPLE]
        leg = kit.legend([(r"\text{endpoints: } 0.338", cols[0]), (r"\text{distance: } 0.500", cols[1]),
                          (r"\text{midpoint: } 0.253", cols[2])])
        note = kit.prose(r"Each satisfies the three axioms. The axioms check coherence; the model picks the "
                         r"assignment.", size=th.SIZE_SMALL, width=4.0, color=th.INK_3)
        cap = kit.prose(r"Fraction beyond $\sqrt3$:", size=th.SIZE_SMALL, width=None)
        side = VGroup(cap, leg, note).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        edges = np.linspace(0, 2, 21)
        outlines = VGroup()
        for data, col in zip((B1, B2, B3), cols):
            L = 2 * data[2]
            h, _ = np.histogram(L, bins=edges, density=True)
            pts = [ax.c2p(0, 0)]
            for lo, hi_, v in zip(edges[:-1], edges[1:], h):
                pts += [ax.c2p(lo, min(v, 3.5)), ax.c2p(hi_, min(v, 3.5))]
            pts.append(ax.c2p(2, 0))
            outlines.add(polyline(pts, col, stroke=3))
        cut = kit.vline(ax, ROOT3, 3.4, color=th.INK)
        cut_t = kit.math_label(r"\sqrt3", color=th.INK).next_to(ax.c2p(ROOT3, 3.4), UP, buff=0.08)
        with self.narrate(
            "Put the three methods side by side, as distributions of chord length. "
            "Random endpoints, random distance, and random midpoint give three different shapes. "
            "The dashed line is at root 3. "
            "The fractions beyond it are about one third, one half, and one quarter. "
            "Each method satisfies all three axioms. "
            "The axioms say whether an assignment of probabilities is coherent. "
            "They cannot say which assignment describes your experiment. "
            "That is a modelling decision, and the phrase at random does not make it for you."
        ) as t:
            self.play(Create(ax), run_time=0.7)
            t.wait_until("Random endpoints")
            self.play(LaggedStart(*[Create(o) for o in outlines], lag_ratio=0.4), run_time=2.0)
            t.wait_until("The dashed line")
            self.play(Create(cut), FadeIn(cut_t), run_time=0.6)
            t.wait_until("The fractions beyond")
            self.play(FadeIn(cap), FadeIn(leg), run_time=0.7)
            t.wait_until("The axioms say")
            self.play(FadeIn(note), run_time=0.6)

    def dice_sums(self):
        self.slide("dice-sums", "Equally likely descriptions are not equally likely outcomes",
                   book_section="s-where-the-axioms-and-the-modelling-break")
        ax = kit.axes([1.5, 12.5, 1], [0, 0.2, 0.05], width=7.6, height=3.8, x_numbers=list(range(2, 13)),
                      x_label=r"\text{total of two dice}")
        ax.add(y_ticks(ax, [0, 0.05, 0.1, 0.15, 0.2], ["0", "0.05", "0.10", "0.15", "0.20"]))
        leg = kit.legend([(r"3600\text{ rolls}", self.color), (r"\tfrac{1}{11} \text{ each}", th.ORANGE),
                          (r"\text{exact, } 36 \text{ pairs}", th.INK)])
        side = VGroup(
            leg,
            kit.prose(r"Total $7$: $0.166$ of rolls, against $6/36 = 0.167$ and $1/11 = 0.091$.",
                      size=th.SIZE_SMALL, width=4.0),
            kit.prose(r"The equally likely outcomes are the $36$ ordered pairs, not the $11$ totals.",
                      size=th.SIZE_SMALL, width=4.0, color=th.INK_3),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        xs = list(range(2, 13))
        bars = cat_bars(ax, xs, DICE, self.color, width=0.65)
        flat = dashed_h(ax, 1 / 11, x0=1.5, x1=12.5, color=th.ORANGE, stroke=3)
        tri = VGroup(*[Dot(ax.c2p(s, (6 - abs(s - 7)) / 36), radius=0.07, color=th.INK) for s in xs])
        with self.narrate(
            "A milder version of the same trap. "
            "Roll two dice and record the total. "
            "There are eleven possible totals, from 2 to 12. "
            "Giving each of them probability one eleventh is a perfectly valid probability function: no negatives, "
            "and a total of 1. "
            "It is the wrong model for two fair dice. "
            "The bars show 3600 simulated rolls. "
            "A total of 7 came up about 17 percent of the time, close to 6 out of 36, not one eleventh. "
            "The equally likely outcomes are the 36 ordered pairs of faces, not the 11 totals. "
            "The Going deeper section of the school pages tells the same story about d'Alembert and two coins."
        ) as t:
            self.play(Create(ax), run_time=0.7)
            t.wait_until("Giving each")
            self.play(Create(flat), FadeIn(leg[1]), run_time=0.8)
            t.wait_until("The bars show")
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.08), FadeIn(leg[0]),
                      run_time=1.4)
            t.wait_until("A total of 7")
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in tri], lag_ratio=0.06), FadeIn(leg[2]),
                      FadeIn(side[1]), run_time=1.0)
            t.wait_until("The equally likely outcomes")
            self.play(FadeIn(side[2]), run_time=0.6)

    # Continuity ----------------------------------------------------------------

    def _stairs(self, ax, xs, Fs, x_lo, x_hi, color):
        """A right-continuous staircase: filled dots on the upper step."""
        g = VGroup()
        levels = [0.0] + list(Fs)
        knots = [x_lo] + list(xs) + [x_hi]
        for i in range(len(levels)):
            g.add(Line(ax.c2p(knots[i], levels[i]), ax.c2p(knots[i + 1], levels[i]), color=color, stroke_width=4))
        dots = VGroup()
        for x, lo, hi in zip(xs, levels[:-1], levels[1:]):
            dots.add(Circle(radius=0.07, color=color, stroke_width=2.5, fill_color=th.CANVAS,
                            fill_opacity=1).move_to(ax.c2p(x, lo)))
            dots.add(Dot(ax.c2p(x, hi), radius=0.08, color=color))
        return g, dots

    def cdf_steps(self):
        self.slide("cdf-steps", "A distribution function from three tosses",
                   book_section="s-what-continuity-buys-later-in-the-book")
        ax = kit.axes([-1, 4, 1], [0, 1.1, 0.25], width=7.2, height=3.9, x_numbers=[-1, 0, 1, 2, 3, 4],
                      x_label="x", y_label=r"F(x) = P(X \le x)")
        left_axis(ax, [0.125, 0.5, 0.875, 1], [r"\tfrac18", r"\tfrac12", r"\tfrac78", "1"])
        side = VGroup(
            kit.prose(r"$X$: number of heads in three fair tosses.", size=th.SIZE_SMALL, width=4.2),
            kit.prose(r"$P(X = 0, 1, 2, 3) = \tfrac18, \tfrac38, \tfrac38, \tfrac18$.", size=th.SIZE_SMALL, width=4.2),
            kit.prose(r"At each jump the filled dot sits on the upper step.", size=th.SIZE_SMALL, width=4.2,
                      color=th.INK_3),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        steps, dots = self._stairs(ax, [0, 1, 2, 3], [1 / 8, 1 / 2, 7 / 8, 1], -1, 4, self.color)
        with self.narrate(
            "Continuity of probability can look like a technicality. "
            "Here is a place where it does real work. "
            "Toss a fair coin three times, and let X be the number of heads. "
            "The distribution function, F of x, is the probability that X is at most x. "
            "For this X it is a staircase. "
            "It is zero below 0, then jumps to one eighth, to one half, to seven eighths, and finally to 1 at 3. "
            "At every jump the filled dot sits on the upper step. "
            "Why the upper step, and not the lower one? "
            "The undergraduate lecture's slide on continuity of probability has the tool."
        ) as t:
            self.play(Create(ax), run_time=0.8)
            t.wait_until("Toss a fair")
            self.play(FadeIn(side[0]), FadeIn(side[1]), run_time=0.8)
            t.wait_until("It is zero below")
            self.play(LaggedStart(*[Create(s) for s in steps], lag_ratio=0.5), run_time=max(1.0, t.until("At every jump")))
            self.play(FadeIn(dots), FadeIn(side[2]), run_time=0.8)

    def right_continuous(self):
        self.slide("right-continuous", "From the right, F is continuous",
                   book_section="s-what-continuity-buys-later-in-the-book")
        ax = kit.axes([0, 2, 0.25], [0, 0.6, 0.125], width=6.6, height=3.9, x_numbers=[0, 1, 2], x_label="x")
        ax.add(y_ticks(ax, [0.125, 0.5], [r"\tfrac18", r"\tfrac12"]))
        steps, dots = self._stairs(ax, [1], [1 / 2], 0, 2, self.color)
        # The lower step already sits at 1/8 on this window.
        steps[0].put_start_and_end_on(ax.c2p(0, 1 / 8), ax.c2p(1, 1 / 8))
        dots[0].move_to(ax.c2p(1, 1 / 8))
        side = VGroup(
            kit.formula(r"\{X \le 1 + \tfrac1n\} \downarrow \{X \le 1\}", size=th.SIZE_MATH_SMALL),
            kit.prose(r"so $F(1 + \tfrac1n) \to F(1) = \tfrac12$.", size=th.SIZE_SMALL, width=5.4),
            kit.formula(r"\{X \le 1 - \tfrac1n\} \uparrow \{X < 1\}", size=th.SIZE_MATH_SMALL),
            kit.prose(r"so $F(1 - \tfrac1n) \to P(X < 1) = \tfrac18$.", size=th.SIZE_SMALL, width=5.4),
            kit.prose(r"The gap, $\tfrac38$, is $P(X = 1)$.", size=th.SIZE_SMALL, width=5.4, color=th.INK_3),
        ).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        group = VGroup(VGroup(ax, steps, dots), side).arrange(RIGHT, buff=0.7)
        self.place(group)
        n = ValueTracker(1.0)
        right = always_redraw(lambda: Dot(ax.c2p(1 + 1 / n.get_value(), 0.5), radius=0.09, color=th.ORANGE))
        brace = BraceBetweenPoints(ax.c2p(1, 1 / 8), ax.c2p(1, 0.5), direction=RIGHT, color=th.INK_3).shift(RIGHT * 0.05)
        btag = kit.math_label(r"\tfrac38", color=th.INK_3).next_to(brace, RIGHT, buff=0.1)
        with self.narrate(
            "Zoom in on the jump at 1. "
            "Take the events X at most 1 plus one over n. "
            "As n grows they shrink, and the only outcomes left in all of them are those with X at most 1. "
            "Continuity from above says their probabilities converge to F of 1, which is one half. "
            "So, approaching from the right, F is continuous. "
            "Next, approach from the left. "
            "The events X at most 1 minus one over n grow towards X strictly less than 1. "
            "Their probabilities tend to one eighth. "
            "The gap between the two limits is three eighths, exactly the probability that X equals 1. "
            "A distribution function jumps exactly where the variable has a value of positive probability."
        ) as t:
            self.play(Create(ax), FadeIn(steps), FadeIn(dots), run_time=0.9)
            t.wait_until("Take the events")
            self.add(right)
            self.play(FadeIn(side[0]), run_time=0.6)
            self.play(n.animate.set_value(5), run_time=max(1.0, t.until("Continuity from above")), rate_func=smooth)
            self.play(FadeIn(side[1]), run_time=0.6)
            t.wait_until("Next, approach")
            n2 = ValueTracker(1.0)
            left = always_redraw(lambda: Dot(ax.c2p(1 - 1 / n2.get_value(), 1 / 8), radius=0.09, color=th.TEAL))
            self.add(left)
            self.play(FadeIn(side[2]), n2.animate.set_value(5), run_time=max(1.0, t.until("Their probabilities")))
            self.play(FadeIn(side[3]), run_time=0.6)
            t.wait_until("The gap")
            self.play(FadeIn(brace), FadeIn(btag), FadeIn(side[4]), run_time=0.8)

    def cdf_ends(self):
        self.slide("cdf-ends", "Three properties, all from the axioms",
                   book_section="s-what-continuity-buys-later-in-the-book")
        tab = kit.table(
            [
                [r"non-decreasing", r"$\{X \le a\} \subseteq \{X \le b\}$ for $a \le b$", "monotonicity"],
                [r"right-continuous", r"$\{X \le x + \tfrac1n\} \downarrow \{X \le x\}$", "continuity from above"],
                [r"$F(x) \to 1$ as $x \to \infty$", r"$\{X \le n\} \uparrow S$", "continuity from below"],
                [r"$F(x) \to 0$ as $x \to -\infty$", r"$\{X \le -n\} \downarrow \varnothing$", "continuity from above"],
            ],
            header=["property", "events", "tool"],
            align=["l", "l", "l"], size=th.SIZE_SMALL,
        )
        note = kit.prose(r"\textit{Random variables} shows these are also enough: any such function is a distribution "
                         r"function.", size=th.SIZE_SMALL, width=None, color=th.INK_3)
        col = VGroup(tab, note).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.narrate(
            "Continuity also fixes the two ends. "
            "The events X at most n grow towards the whole sample space as n grows, so F of n tends to 1. "
            "The events X at most minus n shrink towards the empty set, so F of minus n tends to 0. "
            "Monotonicity makes F non-decreasing, and you have already seen right-continuity. "
            "So every distribution function never decreases, is continuous from the right, and runs from 0 to 1. "
            "Each property is a consequence of the three axioms, and nothing else. "
            "The chapter on random variables shows that the three properties are also enough: any function with "
            "them is the distribution function of some random variable."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.6)
            t.wait_until("The events X at most n")
            self.play(FadeIn(VGroup(*tab.cells[3])), run_time=0.7)
            t.wait_until("The events X at most minus")
            self.play(FadeIn(VGroup(*tab.cells[4])), run_time=0.7)
            t.wait_until("Monotonicity makes")
            self.play(FadeIn(VGroup(*tab.cells[1])), FadeIn(VGroup(*tab.cells[2])), run_time=0.8)
            t.wait_until("The chapter on random")
            self.play(FadeIn(note), run_time=0.6)

    def bus_wait(self):
        self.slide("bus-wait", "A jump and a slope in one distribution",
                   book_section="s-what-continuity-buys-later-in-the-book")
        ax = kit.axes([-2, 12, 1], [0, 1.1, 0.2], width=7.4, height=3.9, x_numbers=[0, 2, 4, 6, 8, 10],
                      x_label=r"w \text{ (minutes)}", y_label=r"F(w)")
        left_axis(ax, [0.2, 0.6, 1.0], ["0.2", "0.6", "1"])
        side = VGroup(
            kit.prose(r"With probability $0.2$ the bus is already there: $W = 0$.", size=th.SIZE_SMALL, width=4.4),
            kit.prose(r"Otherwise $W$ is spread evenly over $0$ to $10$ minutes.", size=th.SIZE_SMALL, width=4.4),
            kit.formula(r"F(w) = 0.2 + 0.08\,w, \quad 0 \le w \le 10", size=th.SIZE_MATH_SMALL),
            kit.prose(r"$F(5) = 0.6$", size=th.SIZE_SMALL, width=4.4),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        c = self.color
        flat0 = Line(ax.c2p(-2, 0), ax.c2p(0, 0), color=c, stroke_width=4)
        rise = Line(ax.c2p(0, 0.2), ax.c2p(10, 1.0), color=c, stroke_width=4)
        flat1 = Line(ax.c2p(10, 1.0), ax.c2p(12, 1.0), color=c, stroke_width=4)
        hole = Circle(radius=0.07, color=c, stroke_width=2.5, fill_color=th.CANVAS, fill_opacity=1).move_to(ax.c2p(0, 0))
        dot = Dot(ax.c2p(0, 0.2), radius=0.08, color=c)
        g5 = VGroup(kit.vline(ax, 5, 0.6, color=th.ORANGE), dashed_h(ax, 0.6, x0=-2, x1=5, color=th.ORANGE))
        with self.narrate(
            "Distribution functions need not be staircases. "
            "You arrive at a bus stop. "
            "With probability 0.2 the bus is already there, and you wait zero minutes. "
            "Otherwise your wait is spread evenly between 0 and 10 minutes. "
            "The distribution function jumps by 0.2 at zero, because the wait equals zero with positive probability. "
            "After that it rises in a straight line, with no jumps, and reaches 1 at ten minutes. "
            "The chance that you wait at most five minutes is 0.2, plus 0.8 times a half. "
            "That is 0.6. "
            "One function handles both the point mass and the spread, and right-continuity says where the filled "
            "dot goes."
        ) as t:
            self.play(Create(ax), run_time=0.8)
            t.wait_until("With probability 0.2")
            self.play(FadeIn(side[0]), run_time=0.6)
            t.wait_until("Otherwise your wait")
            self.play(FadeIn(side[1]), run_time=0.6)
            t.wait_until("The distribution function jumps")
            self.play(Create(flat0), FadeIn(hole), FadeIn(dot), run_time=0.9)
            t.wait_until("After that")
            self.play(Create(rise), Create(flat1), FadeIn(side[2]), run_time=1.4)
            t.wait_until("The chance that you wait")
            self.play(Create(g5), FadeIn(side[3]), run_time=0.8)

    def conditioning_inherits(self):
        self.slide("conditioning-inherits", "Conditioning gives another probability function",
                   book_section="s-what-continuity-buys-later-in-the-book")
        f = kit.formula(r"P(A \mid B) = \frac{P(A \cap B)}{P(B)}, \qquad P(B) > 0", size=th.SIZE_MATH)
        checks = kit.bullets([
            r"$P(A \mid B) \ge 0$.",
            r"$P(S \mid B) = P(B)/P(B) = 1$.",
            r"Disjoint $A_i$ give disjoint $A_i \cap B$, so conditional probabilities add.",
        ], size=th.SIZE_SMALL, width=10.0, marker_color=self.color)
        res = kit.prose(r"So inclusion-exclusion, the Bonferroni bounds, and continuity all hold given $B$. "
                        r"Library: $P(C \mid N) = 0.12/0.45 \approx 0.27$.", size=th.SIZE_SMALL, width=10.5,
                        color=th.INK_3)
        col = VGroup(f, checks, res).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "The last connection points forward, to the chapter on conditioning and Bayes. "
            "That chapter fixes an event B with positive probability. "
            "It defines the probability of A given B as P of A and B, divided by P of B. "
            "Check the three axioms. "
            "It is never negative. "
            "Given B, the whole sample space has probability P of B over P of B, which is 1. "
            "And disjoint events stay disjoint after you intersect them with B, so their conditional probabilities add. "
            "That is all it takes. "
            "Every result in this lecture, from inclusion-exclusion to the Bonferroni bounds to continuity, holds "
            "for conditional probabilities with no new proof. "
            "In the library, the chance that a novel borrower also borrows comics is 0.12 over 0.45, about 0.27."
        ) as t:
            t.wait_until("It defines")
            self.play(Write(f), run_time=1.2)
            t.wait_until("It is never")
            self.play(FadeIn(checks[0], shift=RIGHT * 0.15), run_time=0.5)
            t.wait_until("Given B")
            self.play(FadeIn(checks[1], shift=RIGHT * 0.15), run_time=0.5)
            t.wait_until("And disjoint")
            self.play(FadeIn(checks[2], shift=RIGHT * 0.15), run_time=0.5)
            t.wait_until("Every result")
            self.play(FadeIn(res), run_time=0.7)

    # Worked example ------------------------------------------------------------

    def suits_question(self):
        self.slide("suits-question", "Worked example: a hand missing a suit", book_section="s-a-worked-example")
        q = kit.formula(r"P(\text{some suit is missing from a five-card hand}) = \;?", size=th.SIZE_MATH_SMALL)
        tab = kit.table(
            [
                [r"one named suit missing", r"$\binom{39}{5}$", "$4$"],
                [r"two named suits missing", r"$\binom{26}{5}$", "$6$"],
                [r"three named suits missing", r"$\binom{13}{5}$", "$4$"],
                [r"all four missing", "$0$", "$1$"],
            ],
            header=["event", "hands", "how many"],
            align=["l", "r", "r"], size=th.SIZE_SMALL,
        )
        note = kit.prose(r"$A_j$: suit $j$ is missing. The events overlap heavily, so Boole alone is loose.",
                         size=th.SIZE_SMALL, width=None, color=th.INK_3)
        col = VGroup(q, note, tab).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "Here is a worked example that uses most of the lecture. "
            "Deal five cards from a shuffled pack. "
            "What is the chance that at least one of the four suits is missing from the hand? "
            "Name the events: A j is the event that suit j is missing, and the question asks for their union. "
            "These events overlap heavily, so Boole's inequality alone will be loose. "
            "Each intersection is easy to count, though. "
            "Missing one named suit means all five cards come from the other 39. "
            "Missing two named suits means all five come from 26 cards. "
            "Missing three means all five come from the 13 cards of one suit. "
            "Missing all four is impossible."
        ) as t:
            t.wait_until("What is the chance")
            self.play(Write(q), run_time=1.0)
            t.wait_until("Name the events")
            self.play(FadeIn(note), run_time=0.6)
            t.wait_until("Each intersection")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.6)
            for r, frag in zip(tab.cells[1:], ["Missing one", "Missing two", "Missing three", "Missing all"]):
                t.wait_until(frag)
                self.play(FadeIn(VGroup(*r)), run_time=0.5)

    def suits_terms(self):
        self.slide("suits-terms", "Three terms of inclusion-exclusion", book_section="s-a-worked-example")
        d = kit.Derivation([
            rf"S_1 &= 4\binom{{39}}{{5}}\Big/\binom{{52}}{{5}} = {SU[0]:.4f}",
            rf"S_2 &= 6\binom{{26}}{{5}}\Big/\binom{{52}}{{5}} = {SU[1]:.4f}",
            rf"S_3 &= 4\binom{{13}}{{5}}\Big/\binom{{52}}{{5}} = {SU[2]:.4f}",
            rf"P\Big(\textstyle\bigcup_j A_j\Big) &= S_1 - S_2 + S_3 = {SU_ANS:.4f}",
        ])
        self.place(d)
        with self.narrate(
            "There are 4 single suits, so S₁ is 4 times 39 choose 5, divided by 52 choose 5. "
            "That is 0.886. "
            "There are 6 pairs of suits, so S₂ is 6 times 26 choose 5, divided by 52 choose 5. "
            "That is 0.152. "
            "There are 4 triples, and S₃ is about 0.002. "
            "Inclusion-exclusion stops there, because the fourth term is zero. "
            "So the chance that a suit is missing is 0.886, minus 0.152, plus 0.002. "
            "That is 0.736. "
            "Nearly three hands in four miss a suit."
        ) as t:
            self.play(d.show(0), run_time=1.0)
            t.wait_until("There are 6 pairs")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("There are 4 triples")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("So the chance")
            self.play(d.show(3), run_time=1.0)

    def suits_check(self):
        self.slide("suits-check", "Three checks on one answer", book_section="s-a-worked-example")
        tab = kit.table(
            [
                [r"Boole: $S_1$", rf"$\le {SU[0]:.3f}$"],
                [r"Bonferroni: $S_1 - S_2$", rf"$\ge {SU[0] - SU[1]:.3f}$"],
                [r"complement: $1 - 4\binom{13}{2}13^3/\binom{52}{5}$", rf"$= {1 - ALL_SUITS / HANDS:.3f}$"],
                [r"simulation, $20{,}000$ deals", rf"${SU_SIM:.3f}$"],
            ],
            header=["check", rf"answer ${SU_ANS:.3f}$"],
            align=["l", "r"], size=th.SIZE_SMALL,
        )
        note = kit.prose(r"All four suits present: two cards of one suit and one of each other, $685{,}464$ hands.",
                         size=th.SIZE_SMALL, width=11.5, color=th.INK_3)
        col = VGroup(tab, note).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.narrate(
            "Check the answer three ways. "
            "First, the Bonferroni bounds bracket it. "
            "Boole gives at most 0.886, and two terms give at least 0.734. "
            "Second, count the complement directly. "
            "A hand showing all four suits must have two cards of one suit and one card of each other suit. "
            "Choose the doubled suit, its two cards, and one card from each remaining suit: about 685 thousand hands. "
            "One minus their share is 0.736 again. "
            "Third, simulate twenty thousand deals. "
            "The fraction missing a suit is 0.737. "
            "Two counting routes and a simulation agree, which is the standard to aim for."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.6)
            t.wait_until("Boole gives")
            self.play(FadeIn(VGroup(*tab.cells[1])), FadeIn(VGroup(*tab.cells[2])), run_time=0.8)
            t.wait_until("A hand showing")
            self.play(FadeIn(note), run_time=0.6)
            t.wait_until("One minus")
            self.play(FadeIn(VGroup(*tab.cells[3])), run_time=0.6)
            t.wait_until("The fraction missing")
            self.play(FadeIn(VGroup(*tab.cells[4])), run_time=0.6)

    def mistakes(self):
        self.slide("mistakes", "Four mistakes to avoid", book_section="s-assumptions-and-when-they-fail")
        rows = kit.bullets(
            [
                r"Building one outcome twice. Test the count on a single outcome.",
                r"Treating equally likely \textit{descriptions} as equally likely \textit{outcomes}.",
                r"Saying ``at random'' without saying what is uniform.",
                r"Thinking that drawing without replacement changes each position's unconditional probability.",
            ],
            size=th.SIZE_BODY, width=11.8, marker_color=self.color,
        )
        self.place(rows)
        with self.narrate(
            "Four mistakes are worth naming before you go. "
            "First, building one outcome twice, as in the naive two-pairs count. "
            "The cure is to test the count on a single outcome. "
            "Second, treating equally likely descriptions as equally likely outcomes, as with the eleven dice totals. "
            "Third, saying at random without saying what is uniform, as in Bertrand's chords. "
            "Fourth, thinking that drawing without replacement changes the unconditional chance at each position. "
            "It changes only the chance given what you have already seen."
        ) as t:
            for row, frag in zip(rows, ["First, building", "Second, treating", "Third, saying", "Fourth, thinking"]):
                t.wait_until(frag)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.6)
