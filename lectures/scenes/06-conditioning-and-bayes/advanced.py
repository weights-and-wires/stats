"""Chapter 6, advanced undergraduate tier: conditioning as a working method.

A longer lecture that follows the undergraduate pages and their deep file.
It teaches what neither the undergraduate lecture (conditioning as a change
of measure, pairwise against mutual independence, the countable law of total
probability, the odds form, the prosecutor's fallacy, the kidney stone table,
two independent positive tests) nor the postgraduate lecture (conditional
expectation by an integral identity, the tower property, total variance,
regular conditional distributions, Borel-Kolmogorov) covers: the chain rule
and Polya's urn, first-step analysis, how the evidence was produced, Simpson's
paradox as a weighted average, evidence that shares an error, and updating in
sequence, with a best-of-seven series as the worked example.

Numbers (checked with numpy and scipy):

- Foundations: rain on 30% of days; forecast says rain on 80% of rainy days
  and 20% of dry days. Leaves 0.24, 0.06, 0.14, 0.56; P(forecast rain) =
  0.38; P(rain | forecast rain) = 0.24/0.38 = 0.632 = 12/19. Prior odds 3/7
  = 0.429, LR 4, posterior odds 12/7 = 1.71.
- Chain rule: three hearts from the top, 13/52 x 12/51 x 11/50 = 0.01294 =
  C(13,3)/C(52,3) = 286/22100, about 1 in 77.
- Polya's urn, 2 red, 1 black, add 1 of the drawn colour: P(R1) = 2/3,
  P(R2 | R1) = 3/4, P(R2 | B1) = 2/4, P(R2) = 1/2 + 1/6 = 2/3. RRB = RBR =
  BRR = 6/60 = 1/10. Limit share of red is Beta(2, 1), density 2x. 2,000
  urns of 500 draws (seed 601): mean share 0.669, share below 0.5 in 24.9%
  of urns (Beta(2,1): 25%).
- Gambler's ruin, p = 18/37 = 0.486, rho = q/p = 1.0556. From 10 to 20:
  0.368 (fair 0.5). Doubling from N/2 to N: N = 2: 0.486, 10: 0.433, 20:
  0.368, 50: 0.206, 100: 0.063, 200: 0.0045. Six sample paths (seed 602),
  one reaches 20. Simulation, 20,000 games from 10 to 20 (seed 607): 0.366. Fair game length k(N - k): 50 to 100 is 2,500
  bets.
- Monty Hall: P(car behind 2 | host opens 3) = 1/(1 + h); h = 0, 1/2, 1 give
  1, 2/3, 1/2. Ignorant host: 1/2. 200,000 games (seed 603): knowing host
  0.668, ignorant host 0.502 (goat revealed in 66.8% of games).
- Two children: P(two girls | at least one girl) = 1/3; P(two girls | a
  child met at random is a girl) = 1/2.
- Hypothetical hospitals. P: mild 95/100 = 0.95, severe 600/900 = 0.667,
  overall 695/1000 = 0.695, severe share 0.9. Q: mild 720/800 = 0.90,
  severe 120/200 = 0.60, overall 840/1000 = 0.84, severe share 0.2. Pooled
  case mix 45% mild: P 0.794, Q 0.735. Kidney stones at the pooled mix
  (357 small of 700): A 0.833, B 0.779.
- Shared error. Prevalence 0.02, sensitivity 0.95, false-positive rate
  0.04: LR 23.75, prior odds 0.0204, one positive 0.326. Two independent
  positives: LR^2 = 564, odds 11.5, probability 0.920. Shared failure with
  P(T2+ | T1+, healthy) = 0.5 and P(T2+ | T1+, condition) = 0.98: joint
  likelihoods 0.931 and 0.02, LR 46.55, odds 0.95, probability 0.487. Per
  10,000: 200 with the condition, 186 double positive; 9,800 healthy, 196
  double positive (15.7 if independent); 186/202 = 0.92; 186/382 = 0.487.
  Simulation of 2 million people (seed 604), healthy carriers 8% with each
  test positive half the time: double-positive posterior 0.484.
- Naive Bayes: prior spam odds 1/4, two words that always travel together,
  each LR 6: naive odds 9 (0.9), correct odds 1.5 (0.6).
- Coin: biased (heads 0.75) or fair, prior 0.3, LR(H) = 1.5, LR(T) = 0.5.
  HHT in any order: odds 3/7 x 1.5 x 1.5 x 0.5 = 0.482, probability 0.325.
  P(H) = 0.575; posterior 0.391 after H, 0.176 after T; average 0.300.
  4,000 coins drawn from the prior, 40 tosses (seed 605): mean posterior
  0.298, 0.297, 0.292, 0.293 after 1, 10, 20, 40 tosses; given biased 0.906
  at 40 tosses (74% above 0.95); given fair 0.047 (87% below 0.05).
- Best of seven, p = 0.55: series 0.608; after a game-1 win 0.745, after a
  loss 0.442; level at 3-3 is 0.55. P(won game 1 | won series) =
  0.55 x 0.745 / 0.608 = 0.673. 100,000 series (seed 606): 0.608 and 0.674.
"""

from functools import lru_cache

from manim import *

import kit
from kit import theme as th

# Numbers ---------------------------------------------------------------------

RAIN, HIT, FALSE = 0.3, 0.8, 0.2
P_FORECAST = RAIN * HIT + (1 - RAIN) * FALSE  # 0.38
POST_RAIN = RAIN * HIT / P_FORECAST  # 0.632

P_RED = 18 / 37
RHO = (1 - P_RED) / P_RED


def _ruin_sim(games: int = 20_000, k: int = 10, n: int = 20) -> float:
    """Share of simulated roulette evenings from k that reach n before 0."""
    r = kit.rng(607)
    x = np.full(games, k)
    alive = np.ones(games, bool)
    while alive.any():
        x[alive] += np.where(r.random(int(alive.sum())) < P_RED, 1, -1)
        alive = (x > 0) & (x < n)
    return float((x == n).mean())


RUIN_SIM = _ruin_sim()


def ruin(p: float, k: int, n: int) -> float:
    if abs(p - 0.5) < 1e-12:
        return k / n
    rho = (1 - p) / p
    return (1 - rho**k) / (1 - rho**n)


PREV, SENS, FPR = 0.02, 0.95, 0.04
LR1 = SENS / FPR  # 23.75
PRIOR_ODDS = PREV / (1 - PREV)
JOINT_C, JOINT_H = SENS * 0.98, FPR * 0.5
LR_SHARED = JOINT_C / JOINT_H  # 46.55

COIN_PRIOR, H_BIASED, H_FAIR = 0.3, 0.75, 0.5

GAME_P = 0.55


@lru_cache(None)
def series(a: int, b: int) -> float:
    """Probability of winning a best-of-seven from a wins and b losses."""
    if a == 4:
        return 1.0
    if b == 4:
        return 0.0
    return GAME_P * series(a + 1, b) + (1 - GAME_P) * series(a, b + 1)


def _polya_sim():
    r = kit.rng(601)
    m, t = 2000, 500
    red = np.full(m, 2.0)
    total = 3.0
    share = np.empty((m, t))
    for i in range(t):
        draw = r.random(m) < red / total
        red += draw
        total += 1
        share[:, i] = (red - 2) / (i + 1)
    return share


def _coin_sim():
    r = kit.rng(605)
    m, t = 4000, 40
    biased = r.random(m) < COIN_PRIOR
    heads = r.random((m, t)) < np.where(biased, H_BIASED, H_FAIR)[:, None]
    lo = np.log(COIN_PRIOR / (1 - COIN_PRIOR)) + np.cumsum(np.where(heads, np.log(1.5), np.log(0.5)), 1)
    post = 1 / (1 + np.exp(-lo))
    post = np.hstack([np.full((m, 1), COIN_PRIOR), post])
    return biased, post


# Helpers ---------------------------------------------------------------------


def axes_num(x_range, y_range, width, height, x_nums=(), y_nums=(), x_dec=0, y_dec=0, x_label=None,
             y_label=None):
    """kit.axes with separate decimal places on each axis."""
    ax = kit.axes(x_range, y_range, width=width, height=height, x_label=x_label, y_label=y_label)
    for v in x_nums:
        n = kit.math_label(f"{v:.{x_dec}f}", size=th.SIZE_LABEL - 2, color=th.INK_3)
        n.next_to(ax.c2p(v, y_range[0]), DOWN, buff=0.16)
        ax.add(n)
    for v in y_nums:
        n = kit.math_label(f"{v:.{y_dec}f}", size=th.SIZE_LABEL - 2, color=th.INK_3)
        n.next_to(ax.c2p(x_range[0], v), LEFT, buff=0.14)
        ax.add(n)
    if x_label and hasattr(ax, "x_title") and x_nums:
        ax.x_title.next_to(ax.c2p(x_range[1], y_range[0]), DOWN, buff=0.5).align_to(ax.c2p(x_range[1], 0), RIGHT)
    return ax


def polyline(ax, xs, ys, color, stroke=2.0, opacity=1.0):
    pts = [ax.c2p(x, y) for x, y in zip(xs, ys)]
    m = VMobject(stroke_color=color, stroke_width=stroke, stroke_opacity=opacity)
    m.set_points_as_corners(pts)
    return m


def ball(color, r=0.2):
    return Circle(radius=r, fill_color=color, fill_opacity=1, stroke_color=th.INK, stroke_width=1.2)


def urn(n_red, n_black):
    balls = VGroup(*[ball(th.BAD) for _ in range(n_red)], *[ball(th.INK) for _ in range(n_black)])
    balls.arrange_in_grid(rows=2, buff=0.12, flow_order="rd") if len(balls) > 3 else balls.arrange(RIGHT, buff=0.12)
    box = RoundedRectangle(width=max(2.0, balls.width + 0.6), height=1.7, corner_radius=0.2, stroke_color=th.INK_3,
                           stroke_width=2.5, fill_color=th.RAISE, fill_opacity=1)
    balls.move_to(box).align_to(box, DOWN).shift(UP * 0.25)
    g = VGroup(box, balls)
    g.box, g.balls = box, balls
    return g


def door(n, color=th.RAISE):
    rect = RoundedRectangle(width=1.3, height=2.0, corner_radius=0.08, fill_color=color, fill_opacity=1,
                            stroke_color=th.INK_3, stroke_width=2)
    num = kit.label(str(n), size=th.SIZE_HEADING, color=th.INK_2, weight=SEMIBOLD).move_to(rect).shift(UP * 0.5)
    g = VGroup(rect, num)
    g.rect = rect
    return g


def fmt(v: float, d: int = 2) -> str:
    return f"{v:.{d}f}"


class Lecture(kit.Lecture):
    def nar(self, text: str):
        """Narrates `text`, reading Pólya and rho the way a person would."""
        say = text.replace("Pólya", "Polya")
        return self.narrate(text, say=say if say != text else None)

    def construct(self):
        self.title_slide(
            narration=(
                "Conditioning and Bayes, as a working method. How should evidence change what you believe?"
            )
        )
        self.recap()
        self.found_tree()
        self.found_odds()
        self.plan()
        # Chains of conditions.
        self.chain_rule()
        self.polya_urn()
        self.polya_second()
        self.polya_order()
        self.polya_limit()
        # First-step analysis.
        self.ruin_setup()
        self.ruin_first_step()
        self.ruin_solve()
        self.ruin_curve()
        self.ruin_longer()
        self.ruin_duration()
        # How the evidence was produced.
        self.monty_rule()
        self.monty_bayes()
        self.monty_ignorant()
        self.monty_sim()
        self.two_children()
        # Simpson as a weighted average.
        self.simpson_hospitals()
        self.simpson_weights()
        self.simpson_picture()
        self.simpson_no_reversal()
        self.simpson_standardise()
        self.simpson_which()
        # Evidence that shares an error.
        self.shared_test()
        self.shared_two()
        self.shared_error()
        self.shared_counts()
        self.naive_bayes()
        self.double_count()
        # Updating in sequence.
        self.sequential()
        self.coin_order()
        self.expected_posterior()
        self.martingale_paths()
        self.truth_wins()
        self.no_free_evidence()
        # Worked example.
        self.worked_question()
        self.worked_grid()
        self.worked_answer()
        self.worked_bayes()
        self.checklist()
        self.closing_slide(
            [
                r"Chain rule for sequences; first-step analysis when a process restarts.",
                r"A likelihood needs a model of how the evidence was produced.",
                r"Compare rates at a common case mix; multiply likelihood ratios only for conditionally "
                r"independent evidence.",
                r"Update in any order; the expected posterior equals the prior.",
            ],
            narration=(
                "Here is what to keep. "
                "The chain rule computes sequences, and first-step analysis solves processes that start afresh. "
                "A likelihood needs a model of how the evidence came to be seen. "
                "Compare rates at a common case mix, and multiply likelihood ratios only for evidence that is "
                "conditionally independent given the hypothesis. "
                "And you can update in any order, with an expected posterior equal to the prior. "
                "The next chapter attaches numbers to outcomes, and turns events into random variables."
            ),
            stepping_up=(
                r"The postgraduate lecture rebuilds conditioning without the ratio, so that you can condition "
                r"on an event of probability zero."
            ),
            book_section="s-stepping-up",
        )

    # Opening -----------------------------------------------------------------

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
                  r"Conditioning as a change of probability measure; pairwise against mutual independence; "
                  r"Bayes' rule in odds form; the prosecutor's fallacy; Simpson's paradox in the kidney stone "
                  r"data; two independent positive tests.")
        pg = card("Postgraduate lecture", th.tier_color("postgrad"),
                  r"Conditional expectation defined by an integral identity; the tower property and the law of "
                  r"total variance; regular conditional distributions; the Borel-Kolmogorov paradox.")
        me = card("This lecture", self.color,
                  r"Material neither covers: the chain rule and Pólya's urn; first-step analysis; how the "
                  r"evidence was produced; Simpson's paradox as a weighted average; evidence that shares an "
                  r"error; updating in sequence.",
                  filled=True)
        tallest = max(c[1].height for c in (ug, pg, me)) + 0.6
        for c in (ug, pg, me):
            c[0].stretch_to_fit_height(tallest)
            c[1].align_to(c[0], UP).shift(DOWN * 0.3)
        row = VGroup(ug, pg, me).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        self.place(row)
        with self.nar(
            "Here is where this lecture sits. "
            "The undergraduate lecture covers conditioning as a change of probability measure, pairwise and "
            "mutual independence, Bayes' rule in odds form, the prosecutor's fallacy, Simpson's paradox in the "
            "kidney stone data, and two independent positive tests. "
            "The postgraduate lecture covers the theory: conditional expectation defined by an integral "
            "identity, the tower property, the law of total variance, and the Borel-Kolmogorov paradox. "
            "Everything in this lecture goes beyond both. "
            "It treats conditioning as a working method: for long chains of events, for processes that restart, "
            "for evidence with a history, and for evidence that arrives in pieces. "
            "If odds and likelihood ratios are unfamiliar, watch the undergraduate slide called Bayes in odds "
            "form, and its slide on Simpson's paradox, first. "
            "The next two slides rebuild the minimum you need."
        ) as t:
            t.wait_until("The undergraduate lecture covers")
            self.play(FadeIn(ug, shift=UP * 0.1), run_time=0.8)
            t.wait_until("The postgraduate lecture covers")
            self.play(FadeIn(pg, shift=UP * 0.1), run_time=0.8)
            t.wait_until("Everything in this lecture")
            self.play(FadeIn(me, shift=UP * 0.1), run_time=0.8)

    def found_tree(self):
        self.slide("tree", "Conditioning in one tree", book_section="s-the-law-of-total-probability-for-a-countable-partition")
        root = np.array([0.0, 0.0, 0])
        lv1 = {"R": np.array([2.8, 1.45, 0]), "D": np.array([2.8, -1.45, 0])}
        lv2 = {"RF": np.array([5.6, 2.15, 0]), "RN": np.array([5.6, 0.75, 0]),
               "DF": np.array([5.6, -0.75, 0]), "DN": np.array([5.6, -2.15, 0])}
        tree = VGroup()
        e1 = {k: Line(root, v, color=th.INK_3, stroke_width=2.5) for k, v in lv1.items()}
        e2 = {k: Line(lv1[k[0]] + RIGHT * 0.75, v, color=th.INK_3, stroke_width=2.5) for k, v in lv2.items()}
        n1 = {"R": kit.label("rain", size=th.SIZE_LABEL, color=th.INK), "D": kit.label("dry", size=th.SIZE_LABEL,
                                                                                        color=th.INK)}
        for k, m in n1.items():
            m.move_to(lv1[k] + RIGHT * 0.38)
        n2 = {}
        for k in lv2:
            n2[k] = kit.label("says rain" if k[1] == "F" else "says dry", size=th.SIZE_LABEL, color=th.INK)
            n2[k].next_to(lv2[k], RIGHT, buff=0.15)
        p1 = {"R": kit.math_label("0.3"), "D": kit.math_label("0.7")}
        p1["R"].move_to((root + lv1["R"]) / 2 + UL * 0.28)
        p1["D"].move_to((root + lv1["D"]) / 2 + DL * 0.28)
        p2 = {"RF": "0.8", "RN": "0.2", "DF": "0.2", "DN": "0.8"}
        p2m = {}
        for k, v in p2.items():
            a, b = lv1[k[0]] + RIGHT * 0.75, lv2[k]
            off = UP * 0.25 if b[1] > a[1] else DOWN * 0.25
            p2m[k] = kit.math_label(v).move_to((a + b) / 2 + off)
        prods = {"RF": 0.24, "RN": 0.06, "DF": 0.14, "DN": 0.56}
        leaf = {}
        for k, v in prods.items():
            col = self.color if k[1] == "F" else th.INK_4
            leaf[k] = kit.math_label(fmt(v), color=col, size=th.SIZE_SMALL).next_to(n2[k], RIGHT, buff=0.35)
        tree.add(*e1.values(), *e2.values(), *n1.values(), *n2.values(), *p1.values(), *p2m.values(), *leaf.values())
        side = VGroup(
            kit.formula(r"P(F) = 0.24 + 0.14 = 0.38", size=th.SIZE_MATH_SMALL),
            kit.formula(r"P(R \mid F) = \frac{0.24}{0.38} = 0.63", size=th.SIZE_MATH_SMALL),
            kit.prose(r"Multiply along a path; add the paths you can't tell apart; divide.", size=th.SIZE_SMALL,
                      width=4.2, color=th.INK_3),
        ).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        group = VGroup(tree, side).arrange(RIGHT, buff=0.8)
        self.place(group)
        with self.nar(
            "Start with a fresh example. "
            "In a town it rains on 30 percent of days. "
            "The forecast says rain on 80 percent of rainy days, and on 20 percent of dry days. "
            "Multiply along each path of the tree: rain and a rain forecast has probability 0.24, and dry with "
            "a rain forecast has probability 0.14. "
            "Tomorrow's forecast says rain. "
            "You can't tell which of those two paths you are on, so add them: a rain forecast has probability "
            "0.38. "
            "That is the law of total probability. "
            "The chance of rain given the forecast is the rain path's share: 0.24 over 0.38, about 0.63. "
            "That is Bayes' rule."
        ) as t:
            self.play(*[Create(e) for e in e1.values()], FadeIn(VGroup(*n1.values())), FadeIn(VGroup(*p1.values())),
                      run_time=1.0)
            t.wait_until("The forecast says")
            self.play(*[Create(e) for e in e2.values()], FadeIn(VGroup(*n2.values())),
                      FadeIn(VGroup(*p2m.values())), run_time=1.2)
            t.wait_until("Multiply along")
            self.play(FadeIn(VGroup(*leaf.values())), run_time=0.9)
            t.wait_until("You can't tell")
            self.play(e1["D"].animate.set_color(self.color), e2["DF"].animate.set_color(self.color),
                      e1["R"].animate.set_color(self.color), e2["RF"].animate.set_color(self.color),
                      FadeIn(side[0]), run_time=1.0)
            t.wait_until("The chance of rain")
            self.play(FadeIn(side[1]), run_time=0.8)
            t.wait_until("That is Bayes")
            self.play(FadeIn(side[2]), run_time=0.6)

    def found_odds(self):
        self.slide("odds-bars", "Odds turn Bayes into multiplication",
                   book_section="s-bayes-rule-odds-and-the-likelihood-ratio")
        length = 7.0

        def bar(a, b, y):
            ra = Rectangle(width=length * a, height=0.6, fill_color=self.color, fill_opacity=0.55, stroke_width=0)
            rb = Rectangle(width=length * b, height=0.6, fill_color=th.INK_4, fill_opacity=0.45, stroke_width=0)
            g = VGroup(ra, rb).arrange(RIGHT, buff=0)
            g.move_to([0, y, 0])
            g.align_to([-length / 2, 0, 0], LEFT)
            return g

        b0 = bar(0.3, 0.7, 1.3)
        b1 = bar(0.24, 0.14, -0.2)
        b2 = bar(POST_RAIN, 1 - POST_RAIN, -1.7)
        tags = VGroup(
            kit.label("before: 3 to 7", size=th.SIZE_LABEL, color=th.INK_3).next_to(b0, LEFT, buff=0.3),
            kit.label("keep 0.8 and 0.2", size=th.SIZE_LABEL, color=th.INK_3).next_to(b1, LEFT, buff=0.3),
            kit.label("after: 12 to 7", size=th.SIZE_LABEL, color=th.INK_3).next_to(b2, LEFT, buff=0.3),
        )
        for tg in tags:
            tg.align_to(tags[0], RIGHT)
        inner = VGroup(
            kit.label("rain", size=th.SIZE_LABEL, color=th.INK).move_to(b0[0]),
            kit.label("dry", size=th.SIZE_LABEL, color=th.INK).move_to(b0[1]),
            kit.label("0.63", size=th.SIZE_LABEL, color=th.INK).move_to(b2[0]),
        )
        pic = VGroup(b0, b1, b2, tags, inner)
        f = kit.formula(r"O(R \mid F) = \underbrace{\tfrac{0.8}{0.2}}_{\mathrm{LR}\,=\,4} \times "
                        r"\underbrace{\tfrac{0.3}{0.7}}_{O(R)} = \tfrac{12}{7}", size=th.SIZE_MATH_SMALL)
        col = VGroup(f, pic).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.nar(
            "The same calculation is shorter in odds. "
            "Before the forecast, rain and dry stand at 3 to 7. "
            "The evidence keeps 80 percent of the rain bar and 20 percent of the dry bar. "
            "Their ratio, 4, is the likelihood ratio of a rain forecast. "
            "What is left stands at 12 to 7, and rescaled to a whole bar that is 0.63 again. "
            "Posterior odds are the likelihood ratio times the prior odds. "
            "When several pieces of evidence are conditionally independent given the hypothesis, you multiply "
            "in one likelihood ratio per piece. "
            "Much of this lecture is about when that multiplication is safe."
        ) as t:
            self.play(FadeIn(b0), FadeIn(tags[0]), FadeIn(inner[:2]), run_time=0.9)
            t.wait_until("The evidence keeps")
            self.play(TransformFromCopy(b0, b1), FadeIn(tags[1]), run_time=1.4)
            t.wait_until("Their ratio")
            self.play(Write(f), run_time=1.2)
            t.wait_until("What is left")
            self.play(TransformFromCopy(b1, b2), FadeIn(tags[2]), run_time=1.4)
            self.play(FadeIn(inner[2]), run_time=0.5)

    def plan(self):
        self.slide("plan", "Six working questions", book_section="s-what-you-already-know")
        rows = kit.bullets(
            [
                r"How do you compute the chance of a long sequence of events?",
                r"How do you solve a problem by conditioning on its first step?",
                r"Why does the way evidence was produced change what it tells you?",
                r"How can a treatment win in every group and lose overall?",
                r"What goes wrong when two pieces of evidence share an error?",
                r"What does updating one piece at a time guarantee?",
            ],
            size=th.SIZE_BODY, width=11.5, marker_color=self.color,
        )
        foot = kit.prose(r"\textit{A worked example, a best-of-seven series, puts several together.}",
                         size=th.SIZE_SMALL, color=th.INK_3, width=None)
        col = VGroup(rows, foot).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col)
        with self.nar(
            "Six questions organise the rest of the lecture. "
            "First, how do you compute the chance of a long sequence of events, when each depends on the ones "
            "before? "
            "Second, how do you solve a problem by conditioning on its first step? "
            "Third, why does the way the evidence was produced change what it tells you? "
            "Fourth, how can a treatment win in every group and still lose overall? "
            "Fifth, what goes wrong when two pieces of evidence share an error? "
            "Sixth, what does updating one piece at a time guarantee? "
            "A worked example at the end, a best-of-seven series, puts several of these together."
        ) as t:
            for row, frag in zip(rows, ["First, how", "Second, how", "Third, why", "Fourth, how", "Fifth, what",
                                        "Sixth, what"]):
                t.wait_until(frag)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("A worked example")
            self.play(FadeIn(foot), run_time=0.6)

    # Chains of conditions ------------------------------------------------------

    def chain_rule(self):
        self.slide("chain-rule", "The chain rule multiplies conditionals",
                   book_section="s-the-chain-rule-and-a-surprise-from-p-lya-s-urn")
        f = kit.formula(r"P(A_1 \cap A_2 \cap A_3) = P(A_1)\,P(A_2 \mid A_1)\,P(A_3 \mid A_1 \cap A_2)",
                        size=th.SIZE_MATH_SMALL)
        d = kit.Derivation([
            r"P(\heartsuit\heartsuit\heartsuit) &= \tfrac{13}{52} \times \tfrac{12}{51} \times \tfrac{11}{50}",
            r"&= 0.0129 \approx \tfrac{1}{77}",
            r"&= \binom{13}{3} \Big/ \binom{52}{3} \quad\text{(counting agrees)}",
        ])
        note = kit.prose(r"Proof: apply $P(B \cap C) = P(B)\,P(C \mid B)$ with $B = A_1 \cap A_2$, and repeat. "
                         r"Each conditioning event needs positive probability.", size=th.SIZE_SMALL, width=11.0,
                         color=th.INK_3)
        col = VGroup(f, d, note).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.nar(
            "The multiplication rule extends to any number of events. "
            "The chance that three events all happen is the chance of the first, times the chance of the second "
            "given the first, times the chance of the third given both. "
            "Each factor is a fresh conditional probability, computed in a world where the earlier events have "
            "happened. "
            "Deal three cards from a shuffled pack. "
            "The chance they are all hearts is 13 over 52, then 12 over 51, then 11 over 50. "
            "The product is about 0.0129, roughly one deal in 77. "
            "Counting hands gives the same number, as it must. "
            "The proof applies the two-event rule to the first two events as a block, and repeats."
        ) as t:
            t.wait_until("The chance that three")
            self.play(Write(f), run_time=1.4)
            t.wait_until("The chance they are")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("The product is")
            self.play(d.show(1), run_time=0.8)
            t.wait_until("Counting hands")
            self.play(d.show(2), run_time=0.8)
            t.wait_until("The proof applies")
            self.play(FadeIn(note), run_time=0.7)

    def polya_urn(self):
        self.slide("polya-urn", "Pólya's urn: each draw changes the next",
                   book_section="s-the-chain-rule-and-a-surprise-from-p-lya-s-urn")
        u0 = urn(2, 1)
        u1 = urn(3, 1)
        u2 = urn(2, 2)
        arrow_r = Arrow(LEFT * 0.6, RIGHT * 0.6, buff=0, color=th.INK_3, stroke_width=3)
        arrow_b = Arrow(LEFT * 0.6, RIGHT * 0.6, buff=0, color=th.INK_3, stroke_width=3)
        top = VGroup(u0.copy(), arrow_r, u1).arrange(RIGHT, buff=0.4)
        bot = VGroup(u0.copy(), arrow_b, u2).arrange(RIGHT, buff=0.4)
        lr = kit.math_label(r"\text{red: } \tfrac23", color=th.BAD).next_to(arrow_r, UP, buff=0.12)
        lb = kit.math_label(r"\text{black: } \tfrac13", color=th.INK).next_to(arrow_b, UP, buff=0.12)
        rule = kit.prose(r"Draw a ball, note its colour, put it back with one more of the same colour.",
                         size=th.SIZE_SMALL, width=None, color=th.INK_2)
        nxt = VGroup(
            kit.formula(r"P(R_2 \mid R_1) = \tfrac34", size=th.SIZE_MATH_SMALL),
            kit.formula(r"P(R_2 \mid B_1) = \tfrac24", size=th.SIZE_MATH_SMALL),
        )
        pics = VGroup(VGroup(top, lr), VGroup(bot, lb)).arrange(DOWN, buff=0.6, aligned_edge=LEFT)
        nxt[0].next_to(top, RIGHT, buff=0.6)
        nxt[1].next_to(bot, RIGHT, buff=0.6)
        nxt[1].align_to(nxt[0], LEFT)
        col = VGroup(rule, VGroup(pics, nxt)).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.nar(
            "The first running example is Pólya's urn. "
            "An urn holds two red balls and one black. "
            "Draw a ball, note its colour, and put it back together with one more ball of the same colour. "
            "If the first draw is red, which happens two thirds of the time, the urn holds three red and one "
            "black. "
            "If it is black, the urn holds two of each. "
            "So the draws are dependent: after a red, the next draw is red with probability three quarters; "
            "after a black, only one half. "
            "Success breeds success. "
            "What is the chance that the second draw is red?"
        ) as t:
            self.play(FadeIn(rule), FadeIn(top[0]), FadeIn(bot[0]), run_time=1.0)
            t.wait_until("If the first draw is red")
            self.play(GrowArrow(arrow_r), FadeIn(lr), FadeIn(u1, shift=RIGHT * 0.2), run_time=1.0)
            t.wait_until("If it is black")
            self.play(GrowArrow(arrow_b), FadeIn(lb), FadeIn(u2, shift=RIGHT * 0.2), run_time=1.0)
            t.wait_until("So the draws")
            self.play(FadeIn(nxt[0]), run_time=0.6)
            self.play(FadeIn(nxt[1]), run_time=0.6)

    def polya_second(self):
        self.slide("polya-second", "The second draw is red as often as the first",
                   book_section="s-the-chain-rule-and-a-surprise-from-p-lya-s-urn")
        d = kit.Derivation([
            r"P(R_2) &= P(R_2 \mid R_1)\,P(R_1) + P(R_2 \mid B_1)\,P(B_1)",
            r"&= \tfrac34 \cdot \tfrac23 + \tfrac24 \cdot \tfrac13",
            r"&= \tfrac12 + \tfrac16 = \tfrac23 = P(R_1)",
        ])
        gen = kit.formula(r"\frac{r}{r+b}\cdot\frac{r+c}{r+b+c} + \frac{b}{r+b}\cdot\frac{r}{r+b+c} = "
                          r"\frac{r}{r+b}", size=th.SIZE_MATH_SMALL)
        gl = kit.prose(r"In general, with $r$ red, $b$ black, and $c$ added each time:", size=th.SIZE_SMALL,
                       width=None, color=th.INK_3)
        col = VGroup(d, VGroup(gl, gen).arrange(DOWN, buff=0.3, aligned_edge=LEFT)).arrange(DOWN, buff=0.7,
                                                                                            aligned_edge=LEFT)
        self.place(col)
        with self.nar(
            "Condition on the first draw, with the law of total probability. "
            "Red then red contributes three quarters times two thirds. "
            "Black then red contributes one half times one third. "
            "That is one half plus one sixth: two thirds. "
            "The second draw is red exactly as often as the first, even though each draw pushes the next one "
            "around. "
            "This is no accident of these numbers. "
            "With r red, b black, and c balls added each time, the same calculation always returns r over r "
            "plus b."
        ) as t:
            self.play(d.show(0), run_time=1.0)
            t.wait_until("Red then red")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("That is one half")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("With r red")
            self.play(FadeIn(gl), Write(gen), run_time=1.4)

    def polya_order(self):
        self.slide("polya-order", "Only the counts matter, not the order",
                   book_section="s-the-chain-rule-and-a-surprise-from-p-lya-s-urn")
        tab = kit.table(
            [
                ["red, red, black", r"$\tfrac23 \cdot \tfrac34 \cdot \tfrac15$", r"$\tfrac{6}{60}$"],
                ["red, black, red", r"$\tfrac23 \cdot \tfrac14 \cdot \tfrac35$", r"$\tfrac{6}{60}$"],
                ["black, red, red", r"$\tfrac13 \cdot \tfrac24 \cdot \tfrac35$", r"$\tfrac{6}{60}$"],
            ],
            header=["sequence", "chain rule", "probability"], align=["l", "l", "r"], size=th.SIZE_SMALL,
        )
        notes = kit.bullets([
            r"\textbf{Exchangeable}: any reordering of the draws has the same probability.",
            r"Not independent: $P(R_2 \mid R_1) = \tfrac34 \ne \tfrac23 = P(R_2)$.",
        ], size=th.SIZE_SMALL, width=10.5, marker_color=self.color)
        col = VGroup(tab, notes).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.nar(
            "Use the chain rule on three draws with two reds and one black. "
            "Red, red, black has probability two thirds, times three quarters, times one fifth. "
            "Red, black, red multiplies different factors, two thirds, one quarter, three fifths. "
            "Black, red, red uses a third set. "
            "Every product is 6 over 60, one tenth. "
            "The numerators are the same numbers in a different order, and so are the denominators. "
            "A sequence like this, where only the counts of each colour matter, is called exchangeable. "
            "The draws are exchangeable but not independent, because a red first draw still raises the chance "
            "of a red second draw."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.6)
            for r, frag in zip(tab.cells[1:], ["Red, red, black", "Red, black, red", "Black, red, red"]):
                t.wait_until(frag)
                self.play(FadeIn(VGroup(*r[:2])), run_time=0.6)
            t.wait_until("Every product")
            self.play(*[FadeIn(r[2]) for r in tab.cells[1:]], run_time=0.8)
            t.wait_until("A sequence like this")
            self.play(FadeIn(notes[0], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("The draws are exchangeable")
            self.play(FadeIn(notes[1], shift=RIGHT * 0.15), run_time=0.6)

    def polya_limit(self):
        self.slide("polya-limit", "The share of red settles, at a random level",
                   book_section="s-the-chain-rule-and-a-surprise-from-p-lya-s-urn")
        share = _polya_sim()
        lax_ = axes_num([0, 500, 100], [0, 1, 0.25], 5.6, 3.6, x_nums=[0, 100, 200, 300, 400, 500],
                        y_nums=[0, 0.5, 1], y_dec=1, x_label=r"\text{draws}", y_label=r"\text{share red}")
        rax = axes_num([0, 1, 0.25], [0, 2.2, 0.5], 4.4, 3.6, x_nums=[0, 0.5, 1], x_dec=1, y_nums=[0, 1, 2],
                       x_label=r"\text{share after 500}")
        panels = VGroup(lax_, rax).arrange(RIGHT, buff=1.0)
        cap = kit.prose(r"$2{,}000$ urns. The limits spread like the density $2x$, a Beta$(2,1)$.",
                        size=th.SIZE_SMALL, width=None, color=th.INK_3)
        col = VGroup(panels, cap).arrange(DOWN, buff=0.4)
        self.place(col)
        ts = np.arange(1, 501)
        idx = np.unique(np.round(np.geomspace(1, 500, 120)).astype(int)) - 1
        paths = VGroup(*[polyline(lax_, ts[idx], share[i, idx], self.color, stroke=1.6, opacity=0.55)
                         for i in range(25)])
        hist = kit.RunningHistogram(rax, np.linspace(0, 1, 21), color=self.color, fill_opacity=0.35)
        self.add(hist.bars)
        dens = rax.plot(lambda x: 2 * x, x_range=[0, 1, 0.01], color=th.ORANGE, stroke_width=3)
        dl = kit.math_label("2x", color=th.ORANGE).move_to(rax.c2p(0.3, 1.5))
        with self.nar(
            "Keep drawing, and watch the share of red among the draws. "
            "Here are 25 urns, each run for 500 draws. "
            "In every urn the share wanders at first and then settles. "
            "But each urn settles at its own level. "
            "Early luck is never washed out, because the urn remembers it. "
            "Run two thousand urns and collect the final shares. "
            "They spread across the whole interval, piling up towards 1 with density 2 x, a Beta distribution "
            "with parameters 2 and 1. "
            "This is exactly how coin tosses behave when the coin's bias is unknown and has that distribution, "
            "a link the chapter on the Bayesian account makes precise."
        ) as t:
            self.play(Create(lax_), Create(rax), run_time=0.8)
            t.wait_until("Here are 25")
            self.play(LaggedStart(*[Create(p) for p in paths], lag_ratio=0.08), run_time=t.until("Early luck") + 0.2)
            t.wait_until("Run two thousand")
            for c in np.array_split(share[:, -1], 5):
                hist.add(c)
                self.play(hist.update(), run_time=0.4)
            t.wait_until("They spread")
            self.play(Create(dens), FadeIn(dl), FadeIn(cap), run_time=1.0)

    # First-step analysis --------------------------------------------------------

    def ruin_setup(self):
        self.slide("ruin-setup", "A gambler's walk between two walls",
                   book_section="s-first-step-analysis-the-gambler-s-ruin")
        r = kit.rng(602)
        paths = []
        while len(paths) < 6:
            x, path = 10, [10]
            while 0 < x < 20:
                x += 1 if r.random() < P_RED else -1
                path.append(x)
            if len(path) <= 300:
                paths.append(path)
        ax = axes_num([0, 300, 50], [0, 20, 5], 7.6, 3.8, x_nums=[0, 100, 200, 300], y_nums=[0, 10, 20],
                      x_label=r"\text{bets}", y_label=r"\text{rupees}")
        side = VGroup(
            kit.prose(r"Start with $k = 10$ rupees; stop at $N = 20$ or at $0$.", size=th.SIZE_SMALL, width=4.2),
            kit.prose(r"Each bet wins $1$ with $p = 18/37 \approx 0.486$, red on a roulette wheel.",
                      size=th.SIZE_SMALL, width=4.2),
            kit.prose(r"What is $p_k$, the chance of reaching $N$ first?", size=th.SIZE_SMALL, width=4.2,
                      color=self.color),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        top = DashedLine(ax.c2p(0, 20), ax.c2p(300, 20), color=th.GOOD, stroke_width=2.5)
        bot = Line(ax.c2p(0, 0), ax.c2p(300, 0), color=th.BAD, stroke_width=3)
        cols = [th.ACCENT, th.ORANGE, th.PURPLE, th.TEAL, self.color, th.WARN]
        lines = VGroup(*[polyline(ax, np.arange(len(p)), p, c, stroke=2.2) for p, c in zip(paths, cols)])
        wins = sum(p[-1] == 20 for p in paths)
        with self.nar(
            "The second theme is conditioning on the first step. "
            "A gambler holds 10 rupees and bets 1 rupee at a time on red at roulette. "
            "Each bet wins with probability 18 over 37, a little under one half. "
            "The gambler stops on reaching 20 rupees, or on going broke. "
            "Here are six simulated evenings. "
            f"In {['none', 'one', 'two', 'three'][wins]} of them the gambler reaches 20; in the rest the money runs out. "
            "What is the exact chance of reaching 20 first?"
        ) as t:
            self.play(Create(ax), Create(bot), Create(top), run_time=0.9)
            t.wait_until("A gambler holds")
            self.play(FadeIn(side[0]), run_time=0.6)
            t.wait_until("Each bet wins")
            self.play(FadeIn(side[1]), run_time=0.6)
            t.wait_until("Here are six")
            self.play(LaggedStart(*[Create(l) for l in lines], lag_ratio=0.3), run_time=t.until("What is the") + 0.1)
            self.play(FadeIn(side[2]), run_time=0.6)

    def ruin_first_step(self):
        self.slide("ruin-first-step", "Condition on the first bet",
                   book_section="s-first-step-analysis-the-gambler-s-ruin")
        k = Dot(radius=0.1, color=th.INK)
        up = Dot(radius=0.1, color=th.GOOD).move_to(k.get_center() + RIGHT * 2.6 + UP * 1.1)
        dn = Dot(radius=0.1, color=th.BAD).move_to(k.get_center() + RIGHT * 2.6 + DOWN * 1.1)
        lu = Line(k.get_center(), up.get_center(), color=th.INK_3, stroke_width=2.5)
        ld = Line(k.get_center(), dn.get_center(), color=th.INK_3, stroke_width=2.5)
        tk = kit.math_label("k", color=th.INK, size=th.SIZE_SMALL).next_to(k, LEFT, buff=0.15)
        tu = kit.math_label(r"k+1:\ p_{k+1}", color=th.GOOD, size=th.SIZE_SMALL).next_to(up, RIGHT, buff=0.15)
        td = kit.math_label(r"k-1:\ p_{k-1}", color=th.BAD, size=th.SIZE_SMALL).next_to(dn, RIGHT, buff=0.15)
        pu = kit.math_label("p").move_to(lu.get_center() + UL * 0.25)
        pd = kit.math_label("q = 1-p").move_to(ld.get_center() + DL * 0.3 + LEFT * 0.3)
        tree = VGroup(lu, ld, k, up, dn, tk, tu, td, pu, pd)
        f = kit.formula(r"p_k = p\,p_{k+1} + q\,p_{k-1}, \qquad p_0 = 0,\ \ p_N = 1", size=th.SIZE_MATH_SMALL)
        box = kit.callout("assumption", r"After the first bet, the game is the same game from a different "
                          r"starting point: bets independent, $p$ constant.", self.tier, width=5.4,
                          size=th.SIZE_SMALL, title="Fresh start")
        right = VGroup(f, box).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        group = VGroup(tree, right).arrange(RIGHT, buff=0.8)
        self.place(group)
        with self.nar(
            "The trick is to condition on what happens first. "
            "From k rupees, the first bet is won with probability p, and the gambler then holds k plus 1. "
            "It is lost with probability q, and the gambler holds k minus 1. "
            "Because later bets are independent of the first, the game then starts afresh from the amount it reached. "
            "So the chance of success from k is p times the chance from k plus 1, plus q times the chance from "
            "k minus 1. "
            "The walls give two boundary values: no chance from zero, certainty from N. "
            "The whole problem is one equation, repeated at every starting point."
        ) as t:
            self.play(FadeIn(k), FadeIn(tk), run_time=0.5)
            t.wait_until("From k rupees")
            self.play(Create(lu), FadeIn(up), FadeIn(tu), FadeIn(pu), run_time=0.8)
            t.wait_until("It is lost")
            self.play(Create(ld), FadeIn(dn), FadeIn(td), FadeIn(pd), run_time=0.8)
            t.wait_until("Because later bets")
            self.play(FadeIn(box, shift=UP * 0.1), run_time=0.8)
            t.wait_until("So the chance")
            self.play(Write(f), run_time=1.4)

    def ruin_solve(self):
        self.slide("ruin-solve", "The differences grow geometrically",
                   book_section="s-first-step-analysis-the-gambler-s-ruin")
        d = kit.Derivation([
            r"p\,(p_{k+1} - p_k) &= q\,(p_k - p_{k-1})",
            r"d_k &= \rho\, d_{k-1} = \rho^k d_0, \qquad d_k = p_{k+1} - p_k,\ \ \rho = q/p",
            r"p_k &= d_0\,(1 + \rho + \cdots + \rho^{k-1}) = d_0\,\frac{1 - \rho^k}{1 - \rho}",
            r"p_k &= \frac{1 - \rho^k}{1 - \rho^N} \quad (\rho \ne 1), \qquad p_k = \frac{k}{N} \quad (\rho = 1)",
        ])
        self.place(d)
        with self.nar(
            "Solve it in four lines. "
            "Since p plus q is 1, write p sub k as p times p sub k plus q times p sub k, and rearrange: p times "
            "the next step up equals q times the step before. "
            "So each difference is rho times the one before, where rho is q over p. "
            "The differences form a geometric sequence. "
            "Add them up from zero, and p sub k is the first difference times a geometric sum. "
            "The condition at the top wall fixes that first difference. "
            "The answer is one minus rho to the k, over one minus rho to the N. "
            "In a fair game rho is 1, every difference is the same, and the chance is k over N."
        ) as t:
            self.play(d.show(0), run_time=1.0)
            t.wait_until("So each difference")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("Add them up")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("The condition at the top")
            self.play(d.show(3), run_time=1.2)

    def ruin_curve(self):
        self.slide("ruin-curve", "A small edge, a visible effect",
                   book_section="s-first-step-analysis-the-gambler-s-ruin")
        ax = axes_num([0, 20, 2], [0, 1, 0.25], 7.4, 4.0, x_nums=[0, 5, 10, 15, 20], y_nums=[0, 0.5, 1],
                      y_dec=1, x_label=r"k", y_label=r"p_k")
        side = VGroup(
            kit.prose(r"Fair game: $p_{10} = 0.5$.", size=th.SIZE_SMALL, width=4.2, color=th.INK_3),
            kit.prose(r"Roulette, $\rho = 1.056$: $p_{10} = 0.368$.", size=th.SIZE_SMALL, width=4.2,
                      color=self.color),
            kit.prose(r"A house edge under $3\%$ per bet costs $13$ points over the evening.", size=th.SIZE_SMALL,
                      width=4.2),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        ks = np.arange(0, 21)
        fair = ax.plot(lambda v: v / 20, x_range=[0, 20, 0.1], color=th.INK_4, stroke_width=3)
        dots = VGroup(*[Dot(ax.c2p(k, ruin(P_RED, k, 20)), radius=0.06, color=self.color) for k in ks])
        curve = polyline(ax, ks, [ruin(P_RED, k, 20) for k in ks], self.color, stroke=3)
        mk = kit.vline(ax, 10, ruin(P_RED, 10, 20), color=self.color)
        with self.nar(
            "Plot the answer against the starting amount, with the target at 20. "
            "In a fair game the chance rises in a straight line, and from 10 it is one half. "
            "At roulette, rho is about 1.056, and the curve sags below the line. "
            "From 10 rupees the chance of reaching 20 is about 0.368. "
            "Each bet gives the house an edge of under 3 percent. "
            "Over a whole evening that edge costs the gambler 13 points of probability."
        ) as t:
            self.play(Create(ax), run_time=0.8)
            t.wait_until("In a fair game")
            self.play(Create(fair), FadeIn(side[0]), run_time=1.0)
            t.wait_until("At roulette")
            self.play(Create(curve), LaggedStart(*[FadeIn(dd) for dd in dots], lag_ratio=0.05), run_time=1.4)
            t.wait_until("From 10 rupees")
            self.play(Create(mk), FadeIn(side[1]), run_time=0.8)
            t.wait_until("Over a whole")
            self.play(FadeIn(side[2]), run_time=0.7)

    def ruin_longer(self):
        self.slide("ruin-longer", "Longer games compound the edge",
                   book_section="s-first-step-analysis-the-gambler-s-ruin")
        ax = axes_num([0, 200, 25], [0, 0.55, 0.1], 7.4, 3.9, x_nums=[0, 50, 100, 150, 200], y_nums=[0, 0.2, 0.4],
                      y_dec=1, x_label=r"\text{target } N \text{ (start at } N/2)", y_label=r"P(\text{double})")
        tab = kit.table(
            [["$20$", "$0.368$"], ["$100$", "$0.063$"], ["$200$", "$0.004$"]],
            header=["target", "chance"], align="r", size=th.SIZE_SMALL,
        )
        sim = kit.prose(rf"Check: $20{{,}}000$ simulated games from $10$ to $20$ give ${RUIN_SIM:.3f}$.", size=th.SIZE_SMALL,
                        width=4.0, color=th.INK_3)
        side = VGroup(tab, sim).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        ns = np.arange(2, 201, 2)
        curve = polyline(ax, ns, [ruin(P_RED, n // 2, n) for n in ns], self.color, stroke=3.5)
        fair = DashedLine(ax.c2p(0, 0.5), ax.c2p(200, 0.5), color=th.INK_4, stroke_width=2)
        ft = kit.math_label(r"\text{fair: } 0.5", color=th.INK_3).next_to(ax.c2p(200, 0.5), DOWN, buff=0.1).shift(
            LEFT * 0.6)
        with self.nar(
            "Next, ask a gambler to try to double the money, starting from half the target. "
            "In a fair game the answer is always one half, whatever the stakes. "
            "At roulette, it falls as the game gets longer. "
            "Doubling 10 rupees succeeds about 37 percent of the time. "
            "Doubling 50 succeeds about 6 percent of the time, and doubling 100 less than half a percent. "
            "The ratio rho, raised to the power N, grows exponentially with the target. "
            f"A simulation of twenty thousand evenings from 10 to 20 lands on {RUIN_SIM:.3f}, close to the formula's 0.368."
        ) as t:
            self.play(Create(ax), Create(fair), FadeIn(ft), run_time=0.9)
            t.wait_until("At roulette, it falls")
            self.play(Create(curve), FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=1.6)
            t.wait_until("Doubling 10")
            self.play(FadeIn(VGroup(*tab.cells[1])), run_time=0.6)
            t.wait_until("Doubling 50")
            self.play(FadeIn(VGroup(*tab.cells[2])), FadeIn(VGroup(*tab.cells[3])), run_time=0.8)
            t.wait_until("A simulation")
            self.play(FadeIn(sim), run_time=0.7)

    def ruin_duration(self):
        self.slide("ruin-duration", "The same trick gives the length of the game",
                   book_section="s-first-step-analysis-the-gambler-s-ruin")
        d = kit.Derivation([
            r"E_k &= 1 + \tfrac12 E_{k+1} + \tfrac12 E_{k-1}, \qquad E_0 = E_N = 0",
            r"E_k &= k\,(N - k)",
            r"E_{50} &= 50 \times 50 = 2{,}500 \text{ bets, from } 50 \text{ aiming at } 100",
        ])
        warn = kit.callout("warning", r"A gambler who changes the stake after a loss, or a game whose odds drift, "
                           r"breaks the fresh start. The recurrence then describes a different game.", self.tier,
                           width=11.0, size=th.SIZE_SMALL, title="Where the method needs its assumption")
        col = VGroup(d, warn).arrange(DOWN, buff=0.6, aligned_edge=LEFT)
        self.place(col)
        with self.nar(
            "The same idea answers a second question: how long does a fair game last? "
            "Let E sub k be the expected number of bets from k. "
            "One bet is always played, and then the game restarts from k plus 1 or k minus 1, each with "
            "probability one half. "
            "The solution with zero at both walls is k times N minus k. "
            "You can check it by substituting: the one and the averaged terms cancel exactly. "
            "Starting at 50 and aiming at 100, a fair game lasts two thousand five hundred bets on average. "
            "Every step of this used one fact: after the first bet, the future is the same game. "
            "Change the stake after a loss, and that fact fails."
        ) as t:
            t.wait_until("Let E sub k")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("The solution with zero")
            self.play(d.show(1), run_time=0.8)
            t.wait_until("Starting at 50")
            self.play(d.show(2), run_time=0.8)
            t.wait_until("Every step of this")
            self.play(FadeIn(warn, shift=UP * 0.1), run_time=0.8)

    # How the evidence was produced ---------------------------------------------

    def monty_rule(self):
        self.slide("monty-rule", "Monty Hall, with the host's rule written down",
                   book_section="s-monty-hall-and-the-assumption-that-decides-it")
        doors = VGroup(door(1, th.tint(self.color, 0.25)), door(2), door(3)).arrange(RIGHT, buff=0.4)
        pick = kit.label("your pick", size=th.SIZE_LABEL, color=self.color).next_to(doors[0], DOWN, buff=0.2)
        goat = kit.label("goat", size=th.SIZE_LABEL, color=th.INK_3)
        tab = kit.table(
            [
                [r"$C_1$: car behind 1", r"$h$", "free choice"],
                [r"$C_2$: car behind 2", r"$1$", "must avoid the car"],
                [r"$C_3$: car behind 3", r"$0$", "would show the car"],
            ],
            header=["", r"$P(O_3 \mid C_i)$", ""], align=["l", "c", "l"], size=th.SIZE_SMALL,
        )
        left = VGroup(doors, pick)
        group = VGroup(left, tab).arrange(RIGHT, buff=0.8)
        self.place(group)
        goat.move_to(doors[2]).shift(DOWN * 0.35)
        with self.nar(
            "The third theme is that evidence has a history. "
            "You pick door 1 of three; one hides a car and two hide goats. "
            "The host, who knows where the car is, opens door 3 and shows a goat. "
            "To use Bayes' rule you need the likelihood of that event under each hypothesis, and that depends "
            "on the host's rule. "
            "If the car is behind door 2, he must open door 3. "
            "If it is behind door 3, he never would. "
            "If it is behind your door, he has a free choice, and opens door 3 with some probability h. "
            "The usual story quietly sets h to one half."
        ) as t:
            self.play(FadeIn(doors), FadeIn(pick), run_time=0.9)
            t.wait_until("The host, who knows")
            self.play(doors[2].rect.animate.set_fill(th.SUNK), FadeIn(goat), run_time=0.8)
            t.wait_until("To use Bayes")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.6)
            t.wait_until("If the car is behind door 2")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.6)
            t.wait_until("If it is behind door 3")
            self.play(FadeIn(VGroup(*tab.cells[3])), run_time=0.6)
            t.wait_until("If it is behind your door")
            self.play(FadeIn(VGroup(*tab.cells[1])), run_time=0.6)

    def monty_bayes(self):
        self.slide("monty-bayes", "Switching wins with probability 1/(1 + h)",
                   book_section="s-monty-hall-and-the-assumption-that-decides-it")
        f = kit.formula(r"P(C_2 \mid O_3) = \frac{\tfrac13 \cdot 1}{\tfrac13 h + \tfrac13 \cdot 1 + "
                        r"\tfrac13 \cdot 0} = \frac{1}{1+h}", size=th.SIZE_MATH_SMALL)
        ax = axes_num([0, 1, 0.25], [0.4, 1.05, 0.1], 6.0, 3.2, x_nums=[0, 0.5, 1], x_dec=1,
                      y_nums=[0.5, 0.75, 1], y_dec=2, x_label=r"h", y_label=r"P(\text{switch wins})")
        side = VGroup(
            kit.prose(r"$h = 1$: door 3 favours neither 1 nor 2; $\tfrac12$.", size=th.SIZE_SMALL, width=5.8),
            kit.prose(r"$h = \tfrac12$: the usual answer, $\tfrac23$.", size=th.SIZE_SMALL, width=5.8),
            kit.prose(r"$h = 0$: door 3 proves the car is behind 2.", size=th.SIZE_SMALL, width=5.8),
            kit.prose(r"Never below $\tfrac12$: switching never hurts.", size=th.SIZE_SMALL, width=5.8,
                      color=self.color),
        ).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        row = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        col = VGroup(f, row).arrange(DOWN, buff=0.5)
        self.place(col)
        curve = ax.plot(lambda h: 1 / (1 + h), x_range=[0, 1, 0.01], color=self.color, stroke_width=4)
        pts = [Dot(ax.c2p(h, 1 / (1 + h)), radius=0.08, color=th.INK) for h in (1, 0.5, 0)]
        with self.nar(
            "Bayes' rule, with prior one third on each door, gives the chance that the car is behind door 2. "
            "It is one over one plus h. "
            "If the host always opens door 3 when he can, h is 1, and door 3 opening favours neither of the "
            "two closed doors: switching wins half the time. "
            "With the usual random choice, h is one half, and switching wins two thirds of the time. "
            "If he never opens door 3 unless forced, h is zero, and the open door proves the car is behind "
            "door 2. "
            "Whatever h is, the answer is at least one half, so switching never hurts. "
            "How much it helps depends on a fact about the host that the story often leaves out."
        ) as t:
            self.play(Write(f), run_time=1.4)
            t.wait_until("It is one over")
            self.play(Create(ax), Create(curve), run_time=1.2)
            for p, s, frag in zip(pts, side[:3], ["If the host always", "With the usual", "If he never"]):
                t.wait_until(frag)
                self.play(FadeIn(p, scale=0.5), FadeIn(s), run_time=0.6)
            t.wait_until("Whatever h is")
            self.play(FadeIn(side[3]), run_time=0.6)

    def monty_ignorant(self):
        self.slide("monty-ignorant", "An ignorant host: same goat, different likelihood",
                   book_section="s-monty-hall-and-the-assumption-that-decides-it")
        tab = kit.table(
            [
                [r"$C_1$", r"$\tfrac12$", r"$\tfrac12$"],
                [r"$C_2$", r"$1$", r"$\tfrac12$"],
                [r"$C_3$", r"$0$", r"$0$"],
                [r"$P(C_2 \mid \text{evidence})$", r"$\tfrac23$", r"$\tfrac12$"],
            ],
            header=["", "host knows", "host guesses"], align=["l", "c", "c"], size=th.SIZE_SMALL,
            highlight_rows=[3],
        )
        lab = kit.prose(r"Likelihood of ``door 3 opens and shows a goat'' under each hypothesis.",
                        size=th.SIZE_SMALL, width=None, color=th.INK_3)
        moral = kit.prose(r"\textit{Evidence is what you saw and how it came to be seen.}", size=th.SIZE_BODY,
                          width=None, color=self.color)
        col = VGroup(lab, tab, moral).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.nar(
            "Change the story once more. "
            "This host does not know where the car is. "
            "He opens door 2 or door 3 at random, and this time door 3 happens to show a goat. "
            "Under each hypothesis, the event you observed has a different likelihood from before. "
            "If the car is behind your door, the chance is one half, as before. "
            "If it is behind door 2, the chance is also one half, because he might have opened door 2 and "
            "revealed the car. "
            "The two remaining hypotheses are equally likely, and switching wins exactly half the time. "
            "You saw the same goat behind the same door. "
            "The process that produced the sight was different, and so the evidence was different."
        ) as t:
            self.play(FadeIn(lab), FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])),
                      *[FadeIn(VGroup(r[0], r[1])) for r in tab.cells[1:4]], run_time=1.0)
            t.wait_until("If the car is behind your door")
            self.play(FadeIn(tab.cells[1][2]), run_time=0.5)
            t.wait_until("If it is behind door 2")
            self.play(FadeIn(tab.cells[2][2]), FadeIn(tab.cells[3][2]), run_time=0.6)
            t.wait_until("The two remaining")
            self.play(FadeIn(tab.bands), FadeIn(VGroup(*tab.cells[4])), run_time=0.8)
            t.wait_until("The process that")
            self.play(FadeIn(moral), run_time=0.7)

    def monty_sim(self):
        self.slide("monty-sim", "Simulation agrees with both hosts",
                   book_section="s-monty-hall-and-the-assumption-that-decides-it")
        r = kit.rng(603)
        n = 200_000
        car = r.integers(0, 3, n)
        opened = np.where(car == 0, r.integers(1, 3, n), 3 - car)
        knows = float((car == 3 - opened).mean())
        opened2 = r.integers(1, 3, n)
        goat = opened2 != car
        guesses = float((car[goat] == 3 - opened2[goat]).mean())
        ax = axes_num([0, 4, 1], [0, 1, 0.25], 6.0, 3.8, y_nums=[0, 0.5, 1], y_dec=1,
                      y_label=r"\text{switch wins}")
        side = VGroup(
            kit.prose(r"$200{,}000$ games. You always pick door 1.", size=th.SIZE_SMALL, width=4.6),
            kit.prose(rf"Guessing host: only the ${100 * goat.mean():.0f}\%$ of games where a goat appeared are "
                      r"kept.", size=th.SIZE_SMALL, width=4.6, color=th.INK_3),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.7)
        self.place(group)

        def bar(x, v, col):
            p0, p1 = ax.c2p(x - 0.45, 0), ax.c2p(x + 0.45, v)
            rect = Rectangle(width=p1[0] - p0[0], height=p1[1] - p0[1], fill_color=col, fill_opacity=0.5,
                             stroke_color=col, stroke_width=2)
            rect.move_to([(p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, 0])
            return rect

        b1, b2 = bar(1, knows, self.color), bar(3, guesses, th.ORANGE)
        t1 = kit.math_label(fmt(knows, 3), color=self.color).next_to(b1, UP, buff=0.1)
        t2 = kit.math_label(fmt(guesses, 3), color=th.ORANGE).next_to(b2, UP, buff=0.1)
        n1 = kit.label("host knows", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax.c2p(1, 0), DOWN, buff=0.2)
        n2 = kit.label("host guesses", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax.c2p(3, 0), DOWN, buff=0.2)
        with self.nar(
            "Simulation settles any doubt. "
            "Play two hundred thousand games, always picking door 1. "
            f"With a host who knows, switching wins {fmt(knows, 3)} of the time. "
            f"With a host who guesses, keep only the games where a goat appeared, about two thirds of them, "
            f"and switching wins {fmt(guesses, 3)} of the time. "
            "Throwing away the games where the car was revealed is conditioning on the evidence, done by brute "
            "force."
        ) as t:
            self.play(Create(ax), FadeIn(n1), FadeIn(n2), FadeIn(side[0]), run_time=0.9)
            t.wait_until("With a host who knows")
            self.play(GrowFromEdge(b1, DOWN), FadeIn(t1), run_time=0.9)
            t.wait_until("With a host who guesses")
            self.play(GrowFromEdge(b2, DOWN), FadeIn(t2), FadeIn(side[1]), run_time=0.9)

    def two_children(self):
        self.slide("two-children", "The same sentence, two processes",
                   book_section="s-monty-hall-and-the-assumption-that-decides-it")

        def grid(marks):
            cells = VGroup()
            for name, keep in zip(["BB", "BG", "GB", "GG"], marks):
                sq = RoundedRectangle(width=1.3, height=0.9, corner_radius=0.08, fill_color=th.RAISE, fill_opacity=1,
                                      stroke_color=th.RULE_STRONG, stroke_width=2)
                lab = kit.label(name, size=th.SIZE_SMALL, color=th.INK)
                c = VGroup(sq, lab)
                c.keep = keep
                cells.add(c)
            cells.arrange(RIGHT, buff=0.2)
            return cells

        g1 = grid([0, 1, 1, 1])
        g2 = grid([0, 0.5, 0.5, 1])
        h1 = kit.prose(r"You ask: ``Is at least one a girl?'' Yes.", size=th.SIZE_SMALL, width=None)
        h2 = kit.prose(r"You meet one child, chosen at random. A girl.", size=th.SIZE_SMALL, width=None)
        a1 = kit.math_label(r"P(GG) = \tfrac{1}{3}", color=self.color, size=th.SIZE_SMALL)
        a2 = kit.math_label(r"P(GG) = \tfrac{1}{1 + \frac12 + \frac12} = \tfrac12", color=self.color,
                            size=th.SIZE_SMALL)
        w2 = VGroup(*[kit.math_label(v, size=th.SIZE_LABEL) for v in ["0", r"\tfrac12", r"\tfrac12", "1"]])
        r1 = VGroup(h1, VGroup(g1, a1).arrange(RIGHT, buff=0.5)).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        r2 = VGroup(h2, VGroup(g2, a2).arrange(RIGHT, buff=0.5)).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        col = VGroup(r1, r2).arrange(DOWN, buff=0.7, aligned_edge=LEFT)
        self.place(col)
        for c, w in zip(g2, w2):
            w.next_to(c, DOWN, buff=0.12)
        with self.nar(
            "One more example of the same lesson. "
            "A family has two children, each equally likely to be a boy or a girl. "
            "In the first version you ask whether at least one is a girl, and the answer is yes. "
            "That rules out boy-boy and leaves three equally likely families, so the chance of two girls is one "
            "third. "
            "In the second version you meet one of the children, chosen at random, and she is a girl. "
            "This time the likelihoods differ: a girl-girl family shows you a girl for certain, a mixed family only "
            "half the time. "
            "Bayes' rule gives one half. "
            "Both versions can be summed up as at least one child is a girl, yet the answers differ, because "
            "the processes that produced the information differ."
        ) as t:
            self.play(FadeIn(h1), FadeIn(g1), run_time=0.8)
            t.wait_until("That rules out")
            self.play(g1[0][0].animate.set_fill(th.SUNK), g1[0][1].animate.set_opacity(0.3),
                      *[c[0].animate.set_fill(th.tint(self.color, 0.25)) for c in g1[1:]], FadeIn(a1), run_time=1.0)
            t.wait_until("In the second version")
            self.play(FadeIn(h2), FadeIn(g2), run_time=0.8)
            t.wait_until("This time the likelihoods")
            self.play(g2[0][0].animate.set_fill(th.SUNK), g2[0][1].animate.set_opacity(0.3),
                      g2[1][0].animate.set_fill(th.tint(self.color, 0.12)),
                      g2[2][0].animate.set_fill(th.tint(self.color, 0.12)),
                      g2[3][0].animate.set_fill(th.tint(self.color, 0.3)), FadeIn(w2), run_time=1.0)
            t.wait_until("Bayes' rule gives")
            self.play(FadeIn(a2), run_time=0.7)

    # Simpson as a weighted average -----------------------------------------------

    def simpson_hospitals(self):
        self.slide("simpson-hospitals", "Better in every group, worse overall",
                   book_section="s-simpson-s-paradox-as-a-weighted-average")
        tab = kit.table(
            [
                ["mild cases", r"$95/100$ ($95\%$)", r"$720/800$ ($90\%$)"],
                ["severe cases", r"$600/900$ ($67\%$)", r"$120/200$ ($60\%$)"],
                ["all patients", r"$695/1000$ ($70\%$)", r"$840/1000$ ($84\%$)"],
            ],
            header=["recovered", "hospital P", "hospital Q"], align=["l", "c", "c"],
        )
        note = kit.prose(r"Hypothetical numbers. P is a specialist centre that receives most severe cases.",
                         size=th.SIZE_SMALL, width=None, color=th.INK_3)
        col = VGroup(tab, note).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.nar(
            "The fourth theme is Simpson's paradox, seen as arithmetic rather than as a surprise. "
            "Take two hospitals, with hypothetical numbers. "
            "Among mild cases, hospital P's recovery rate is 95 percent, against 90 percent at Q. "
            "Among severe cases, P manages 67 percent, against 60 percent at Q. "
            "P is better for both kinds of patient. "
            "Yet overall P's rate is 70 percent and Q's is 84 percent. "
            "P is a specialist centre, and nine in ten of its patients arrive in a severe state. "
            "The undergraduate lecture showed the same reversal in kidney stone data; here is the mechanism."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.6)
            t.wait_until("Among mild cases")
            self.play(FadeIn(VGroup(*tab.cells[1])), run_time=0.6)
            t.wait_until("Among severe cases")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.6)
            t.wait_until("Yet overall")
            self.play(FadeIn(VGroup(*tab.cells[3])), run_time=0.6)
            t.wait_until("P is a specialist")
            self.play(FadeIn(note), run_time=0.6)

    def simpson_weights(self):
        self.slide("simpson-weights", "Each overall rate is a weighted average",
                   book_section="s-simpson-s-paradox-as-a-weighted-average")
        f = kit.formula(r"P(\text{rec} \mid P) = P(\text{rec} \mid P, \text{mild})\,P(\text{mild} \mid P) + "
                        r"P(\text{rec} \mid P, \text{sev})\,P(\text{sev} \mid P)", size=th.SIZE_MATH_SMALL)
        d = kit.Derivation([
            r"\text{P:}\quad 0.95 \times 0.1 + 0.667 \times 0.9 &= 0.695",
            r"\text{Q:}\quad 0.90 \times 0.8 + 0.600 \times 0.2 &= 0.840",
        ])
        note = kit.prose(r"The weights are each hospital's own case mix. That is where the paradox enters.",
                         size=th.SIZE_SMALL, width=None, color=th.INK_3)
        col = VGroup(f, d, note).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.nar(
            "Apply the law of total probability inside each hospital. "
            "P's overall recovery rate is its mild-case rate times its share of mild cases, plus its severe-case "
            "rate times its share of severe cases. "
            "For P that is 0.95 times 0.1, plus 0.667 times 0.9, which is 0.695. "
            "For Q it is 0.9 times 0.8, plus 0.6 times 0.2, which is 0.84. "
            "Each overall rate is a weighted average of two group rates. "
            "But the weights belong to the hospital: P puts nine tenths of its weight on the hard group, and Q "
            "puts four fifths on the easy one."
        ) as t:
            t.wait_until("P's overall")
            self.play(Write(f), run_time=1.6)
            t.wait_until("For P that is")
            self.play(d.show(0), run_time=0.9)
            t.wait_until("For Q it is")
            self.play(d.show(1), run_time=0.9)
            t.wait_until("But the weights")
            self.play(FadeIn(note), run_time=0.7)

    def simpson_picture(self):
        self.slide("simpson-picture", "The picture behind the paradox",
                   book_section="s-simpson-s-paradox-as-a-weighted-average")
        ax = axes_num([0, 1, 0.1], [0.5, 1.0, 0.1], 8.2, 4.2, x_nums=[0, 0.2, 0.4, 0.6, 0.8, 1.0], x_dec=1,
                      y_nums=[0.5, 0.6, 0.7, 0.8, 0.9, 1.0], y_dec=1, x_label=r"\text{share of severe cases}",
                      y_label=r"\text{recovery}")
        self.place(ax)
        pa, pb = (0.95, 600 / 900), (0.90, 0.60)
        lp = Line(ax.c2p(0, pa[0]), ax.c2p(1, pa[1]), color=self.color, stroke_width=4)
        lq = Line(ax.c2p(0, pb[0]), ax.c2p(1, pb[1]), color=th.ORANGE, stroke_width=4)
        tp = kit.label("hospital P", size=th.SIZE_LABEL, color=self.color).move_to(ax.c2p(0.25, 0.95))
        tq = kit.label("hospital Q", size=th.SIZE_LABEL, color=th.ORANGE).move_to(ax.c2p(0.75, 0.6))
        wp, wq = ValueTracker(0.0), ValueTracker(0.0)

        def on(line_ab, w):
            return line_ab[0] + (line_ab[1] - line_ab[0]) * w

        dp = always_redraw(lambda: Dot(ax.c2p(wp.get_value(), on(pa, wp.get_value())), radius=0.1, color=self.color))
        dq = always_redraw(lambda: Dot(ax.c2p(wq.get_value(), on(pb, wq.get_value())), radius=0.1, color=th.ORANGE))
        vp = kit.math_label("0.695", color=self.color).next_to(ax.c2p(0.9, on(pa, 0.9)), DOWN, buff=0.2)
        vq = kit.math_label("0.84", color=th.ORANGE).next_to(ax.c2p(0.2, on(pb, 0.2)), DOWN, buff=0.2)
        common = DashedLine(ax.c2p(0.55, 0.5), ax.c2p(0.55, 1.0), color=th.INK_4, stroke_width=2)
        ct = kit.label("common mix", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax.c2p(0.55, 1.0), RIGHT, buff=0.1)
        cp = Dot(ax.c2p(0.55, on(pa, 0.55)), radius=0.08, color=self.color)
        cq = Dot(ax.c2p(0.55, on(pb, 0.55)), radius=0.08, color=th.ORANGE)
        cpt = kit.math_label("0.794", color=self.color).next_to(cp, UR, buff=0.08)
        cqt = kit.math_label("0.735", color=th.ORANGE).next_to(cq, DL, buff=0.08)
        with self.nar(
            "Here is the whole paradox in one picture. "
            "The horizontal axis is the share of severe cases a hospital treats. "
            "For each hospital, draw the line from its mild-case rate on the left to its severe-case rate on "
            "the right. "
            "Every possible overall rate for that hospital lies on its line, at its own case mix. "
            "P's line lies above Q's everywhere: better for every patient. "
            "But P sits far to the right, at nine tenths severe, and slides down to 0.695. "
            "Q sits at one fifth severe, near the top of its line, at 0.84. "
            "Compare them at the same case mix, along any vertical line, and P wins every time."
        ) as t:
            self.play(Create(ax), run_time=0.8)
            t.wait_until("For each hospital")
            self.play(Create(lp), Create(lq), FadeIn(tp), FadeIn(tq), run_time=1.2)
            self.add(dp, dq)
            t.wait_until("But P sits")
            self.play(wp.animate.set_value(0.9), run_time=1.4)
            self.play(FadeIn(vp), run_time=0.4)
            t.wait_until("Q sits at")
            self.play(wq.animate.set_value(0.2), run_time=1.0)
            self.play(FadeIn(vq), run_time=0.4)
            t.wait_until("Compare them")
            self.play(Create(common), FadeIn(ct), FadeIn(cp), FadeIn(cq), FadeIn(cpt), FadeIn(cqt), run_time=1.0)

    def simpson_no_reversal(self):
        self.slide("simpson-no-reversal", "With the same case mix, no reversal",
                   book_section="s-simpson-s-paradox-as-a-weighted-average")
        d = kit.Derivation([
            r"\text{rate}(w) &= (1 - w)\,a + w\,b, \qquad 0 \le w \le 1",
            r"a_P > a_Q,\ \ b_P > b_Q \;&\Rightarrow\; (1-w)\,a_P + w\,b_P > (1-w)\,a_Q + w\,b_Q",
        ])
        rows = kit.bullets([
            r"A weighted average with fixed non-negative weights increases in every term.",
            r"Randomised assignment makes the case mix equal in expectation, for every variable, measured or "
            r"not.",
        ], size=th.SIZE_SMALL, width=11.0, marker_color=self.color)
        col = VGroup(d, rows).arrange(DOWN, buff=0.6, aligned_edge=LEFT)
        self.place(col)
        with self.nar(
            "The picture contains a one-line proof of when reversal cannot happen. "
            "With a share w of severe cases, a hospital's overall rate is one minus w times its mild rate, plus "
            "w times its severe rate. "
            "If P beats Q in both groups, then at any common w, P's weighted average beats Q's. "
            "A weighted average with fixed non-negative weights goes up when any of its terms goes up. "
            "So reversal needs different case mixes. "
            "This is why randomised trials are protected: random assignment makes the case mix equal in "
            "expectation, for every variable, measured or not."
        ) as t:
            t.wait_until("With a share w")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("If P beats Q")
            self.play(d.show(1), run_time=1.2)
            t.wait_until("A weighted average with")
            self.play(FadeIn(rows[0], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("This is why")
            self.play(FadeIn(rows[1], shift=RIGHT * 0.15), run_time=0.6)

    def simpson_standardise(self):
        self.slide("simpson-standardise", "Standardise to a common case mix",
                   book_section="s-simpson-s-paradox-as-a-weighted-average")
        tab = kit.table(
            [
                ["hospitals (pooled: $45\\%$ mild)", r"P: $0.794$", r"Q: $0.735$"],
                ["kidney stones (pooled: $357$ of $700$ small)", r"A: $0.833$", r"B: $0.779$"],
            ],
            header=["standardised recovery rate", "", ""], align=["l", "r", "r"], size=th.SIZE_SMALL,
        )
        f = kit.formula(r"\text{rate}_{\text{std}} = P(\text{rec} \mid \cdot, \text{mild})\,w_{\text{mild}} + "
                        r"P(\text{rec} \mid \cdot, \text{sev})\,w_{\text{sev}}", size=th.SIZE_MATH_SMALL)
        note = kit.prose(r"Same weights for both: the comparison answers ``which is better for the same "
                         r"patients?''", size=th.SIZE_SMALL, width=None, color=th.INK_3)
        col = VGroup(f, tab, note).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.nar(
            "The practical fix is called standardisation. "
            "Pick one case mix, often the two hospitals pooled, and recompute both overall rates with those "
            "same weights. "
            "Pooled, 45 percent of the patients are mild. "
            "At that mix, P recovers 0.794 of its patients and Q 0.735: P is better, as every group said. "
            "The same calculation repairs the kidney stone table from the undergraduate lecture. "
            "At the pooled mix of 357 small stones out of 700, treatment A succeeds 0.833 of the time and B "
            "0.779, and the reversal disappears."
        ) as t:
            t.wait_until("Pick one case mix")
            self.play(Write(f), run_time=1.4)
            t.wait_until("At that mix")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(VGroup(*tab.cells[1])), run_time=0.8)
            t.wait_until("At the pooled mix")
            self.play(FadeIn(VGroup(*tab.cells[2])), FadeIn(note), run_time=0.8)

    def simpson_which(self):
        self.slide("simpson-which", "Stratify on causes, not on consequences",
                   book_section="s-simpson-s-paradox-as-a-weighted-average")

        def node(text, color=th.INK):
            lab = kit.label(text, size=th.SIZE_LABEL, color=color)
            box = RoundedRectangle(width=lab.width + 0.4, height=0.65, corner_radius=0.1, stroke_color=color,
                                   stroke_width=2, fill_color=th.RAISE, fill_opacity=1)
            return VGroup(box, lab.move_to(box))

        def arrow(start, end):
            return Arrow(start, end, buff=0.08, color=th.INK_3, stroke_width=3, max_tip_length_to_length_ratio=0.2)

        s1, h1, r1 = node("severity", self.color), node("hospital"), node("recovery")
        s1.move_to(UP * 1.1)
        h1.move_to(LEFT * 1.8 + DOWN * 0.6)
        r1.move_to(RIGHT * 1.8 + DOWN * 0.6)
        d1 = VGroup(s1, h1, r1, arrow(s1.get_bottom(), h1.get_top()), arrow(s1.get_bottom(), r1.get_top()),
                    arrow(h1.get_right(), r1.get_left()))
        c1 = kit.prose(r"A confounder: stratify on it.", size=th.SIZE_SMALL, width=None, color=self.color)
        p1 = VGroup(d1, c1).arrange(DOWN, buff=0.35)
        t2, m2, r2 = node("treatment"), node("blood pressure", th.BAD), node("recovery")
        m2.move_to(ORIGIN)
        t2.next_to(m2, LEFT, buff=0.9)
        r2.next_to(m2, RIGHT, buff=0.9)
        d2 = VGroup(t2, m2, r2, arrow(t2.get_right(), m2.get_left()), arrow(m2.get_right(), r2.get_left()))
        c2 = kit.prose(r"Caused by the treatment: stratifying hides part of its effect.", size=th.SIZE_SMALL,
                       width=5.6, color=th.BAD)
        p2 = VGroup(d2, c2).arrange(DOWN, buff=0.35)
        row = VGroup(p1, p2).arrange(RIGHT, buff=1.0)
        foot = kit.prose(r"Probability alone cannot choose. The chapter on causal questions makes this precise.",
                         size=th.SIZE_SMALL, width=None, color=th.INK_3)
        col = VGroup(row, foot).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.nar(
            "Should you always stratify, then? "
            "No, and probability alone cannot tell you when. "
            "In the hospitals, severity affects both which hospital treats a patient and whether the patient "
            "recovers. "
            "It is a confounder, and the group-by-group comparison is the fair one. "
            "Suppose instead a drug lowers blood pressure, and lower blood pressure is how it helps. "
            "Stratifying on blood pressure measured after treatment compares patients the drug has already "
            "changed, and hides part of the drug's effect. "
            "The arithmetic is identical in both cases. "
            "Which comparison answers your question depends on what causes what, the subject of the chapter on "
            "causal questions."
        ) as t:
            t.wait_until("In the hospitals")
            self.play(FadeIn(d1), run_time=1.0)
            t.wait_until("It is a confounder")
            self.play(FadeIn(c1), run_time=0.6)
            t.wait_until("Suppose instead a drug")
            self.play(FadeIn(d2), run_time=1.0)
            t.wait_until("Stratifying on blood")
            self.play(FadeIn(c2), run_time=0.6)
            t.wait_until("Which comparison")
            self.play(FadeIn(foot), run_time=0.6)

    # Evidence that shares an error ------------------------------------------------

    def shared_test(self):
        self.slide("shared-test", "A test, and one positive result",
                   book_section="s-when-pieces-of-evidence-share-an-error")
        d = kit.Derivation([
            r"\mathrm{LR} &= \frac{P(+ \mid D)}{P(+ \mid D^c)} = \frac{0.95}{0.04} = 23.75",
            r"O(D) &= \frac{0.02}{0.98} = 0.0204",
            r"O(D \mid +) &= 23.75 \times 0.0204 = 0.485 \;\Rightarrow\; P(D \mid +) = 0.33",
        ])
        facts = kit.prose(r"Prevalence $2\%$, sensitivity $0.95$, false-positive rate $0.04$.", size=th.SIZE_SMALL,
                          width=None, color=th.INK_3)
        col = VGroup(facts, d).arrange(DOWN, buff=0.55, aligned_edge=LEFT)
        self.place(col)
        with self.nar(
            "The fifth theme is evidence that shares an error. "
            "Take a test for a condition D that 2 percent of people have. "
            "It is positive for 95 percent of people with the condition, and for 4 percent of people without it. "
            "The likelihood ratio of a positive result is 0.95 over 0.04, which is 23.75. "
            "The prior odds are 2 to 98, about 0.02. "
            "After one positive the odds are about 0.485, and the probability of the condition is about 0.33. "
            "One positive result leaves the patient more likely healthy than not."
        ) as t:
            t.wait_until("Take a test")
            self.play(FadeIn(facts), run_time=0.6)
            t.wait_until("The likelihood ratio")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("The prior odds")
            self.play(d.show(1), run_time=0.8)
            t.wait_until("After one positive")
            self.play(d.show(2), run_time=1.0)

    def shared_two(self):
        self.slide("shared-two", "Two positives, if the errors are independent",
                   book_section="s-when-pieces-of-evidence-share-an-error")
        d = kit.Derivation([
            r"P(+,+ \mid D) &= 0.95^2, \qquad P(+,+ \mid D^c) = 0.04^2",
            r"\mathrm{LR} &= 23.75^2 = 564",
            r"O(D \mid +,+) &= 564 \times 0.0204 = 11.5 \;\Rightarrow\; P = 0.92",
        ])
        warn = kit.callout("assumption", r"The second test's errors are independent of the first's, given "
                           r"whether the person has the condition.", self.tier, width=10.5, size=th.SIZE_SMALL,
                           title="Conditional independence")
        col = VGroup(d, warn).arrange(DOWN, buff=0.6, aligned_edge=LEFT)
        self.place(col)
        with self.nar(
            "The patient is retested and is positive again. "
            "If the two results are conditionally independent given the patient's true state, the likelihood "
            "ratios multiply. "
            "The combined ratio is 23.75 squared, about 564. "
            "The odds become about 11.5, and the probability of the condition about 0.92. "
            "The undergraduate lecture's slide on two independent positives made the same move with its 99 percent "
            "test. "
            "That multiplication rests on one assumption: given whether the person has the condition, the "
            "second test's error has nothing to do with the first's."
        ) as t:
            t.wait_until("If the two results")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("The combined ratio")
            self.play(d.show(1), run_time=0.8)
            t.wait_until("The odds become")
            self.play(d.show(2), run_time=0.9)
            t.wait_until("That multiplication")
            self.play(FadeIn(warn, shift=UP * 0.1), run_time=0.8)

    def shared_error(self):
        self.slide("shared-error", "When the two tests share a failure",
                   book_section="s-when-pieces-of-evidence-share-an-error")
        d = kit.Derivation([
            r"P(+,+ \mid D^c) &= 0.04 \times P(+_2 \mid +_1, D^c) = 0.04 \times 0.5 = 0.02",
            r"P(+,+ \mid D) &= 0.95 \times 0.98 = 0.931",
            r"\mathrm{LR} &= 0.931 / 0.02 = 46.6 \quad\text{not } 564",
            r"O(D \mid +,+) &= 46.6 \times 0.0204 = 0.95 \;\Rightarrow\; P = 0.49",
        ])
        note = kit.prose(r"A substance in some healthy people's blood fools both tests.", size=th.SIZE_SMALL,
                         width=None, color=th.INK_3)
        col = VGroup(note, d).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col)
        with self.nar(
            "Suppose instead that a substance in some healthy people's blood fools both tests. "
            "A healthy person who gets one false positive then gets a second one half the time. "
            "The chance of two positives in a healthy person is 0.04 times 0.5, which is 0.02, not 0.04 "
            "squared. "
            "Suppose a person with the condition who tests positive once tests positive again 98 percent of the "
            "time, so two positives have probability 0.931. "
            "The combined likelihood ratio is about 46.6, not 564. "
            "The posterior odds are about 0.95, and the probability is about 0.49. "
            "The naive calculation said 0.92. "
            "That is the difference between almost certainly ill and a coin toss."
        ) as t:
            self.play(FadeIn(note), run_time=0.6)
            t.wait_until("The chance of two positives")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("Suppose a person")
            self.play(d.show(1), run_time=0.9)
            t.wait_until("The combined likelihood")
            self.play(d.show(2), run_time=0.9)
            t.wait_until("The posterior odds")
            self.play(d.show(3), run_time=0.9)

    def shared_counts(self):
        self.slide("shared-counts", "Count it out in ten thousand people",
                   book_section="s-when-pieces-of-evidence-share-an-error")
        r = kit.rng(604)
        n = 2_000_000
        cond = r.random(n) < PREV
        carrier = r.random(n) < 0.08
        t1h = carrier & (r.random(n) < 0.5)
        t2h = carrier & (r.random(n) < 0.5)
        u = r.random(n)
        both_c = u < 0.931
        t1 = np.where(cond, both_c | ((u >= 0.931) & (u < 0.95)), t1h)
        t2 = np.where(cond, both_c | ((u >= 0.95) & (u < 0.969)), t2h)
        sim_post = float(cond[t1 & t2].mean())
        sick = 10000 * PREV * JOINT_C
        healthy = 10000 * (1 - PREV) * JOINT_H
        healthy_ind = 10000 * (1 - PREV) * FPR**2
        ax = axes_num([0, 3, 1], [0, 220, 50], 5.8, 3.8, y_nums=[0, 100, 200], y_label=r"\text{double positives}")

        def bar(x, v, col, w=0.36):
            p0, p1 = ax.c2p(x - w, 0), ax.c2p(x + w, v)
            rect = Rectangle(width=p1[0] - p0[0], height=p1[1] - p0[1], fill_color=col, fill_opacity=0.5,
                             stroke_color=col, stroke_width=2)
            rect.move_to([(p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, 0])
            return rect

        side = VGroup(
            kit.prose(r"Independent errors: $186/(186 + 16) = 0.92$.", size=th.SIZE_SMALL, width=5.0,
                      color=th.INK_3),
            kit.prose(r"Shared error: $186/(186 + 196) = 0.487$.", size=th.SIZE_SMALL, width=5.0, color=self.color),
            kit.prose(rf"Simulating $2$ million people with the shared failure: ${sim_post:.3f}$.",
                      size=th.SIZE_SMALL, width=5.0, color=th.INK_3),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.7)
        self.place(group)
        bs = bar(0.7, sick, self.color)
        bi = bar(1.7, healthy_ind, th.INK_4, w=0.22)
        bh = bar(2.3, healthy, th.ORANGE, w=0.22)
        ls = kit.math_label("186", color=self.color).next_to(bs, UP, buff=0.08)
        li = kit.math_label("16", color=th.INK_3).next_to(bi, UP, buff=0.08)
        lh = kit.math_label("196", color=th.ORANGE).next_to(bh, UP, buff=0.08)
        ns = kit.label("200 with D", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax.c2p(0.7, 0), DOWN, buff=0.2)
        nh = kit.label("9,800 without", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax.c2p(2.0, 0), DOWN, buff=0.2)
        with self.nar(
            "Counting people makes the difference visible. "
            "In ten thousand people, 200 have the condition, and 186 of them test positive twice. "
            "Of the nine thousand eight hundred healthy people, about 16 would test positive twice if the errors were independent. "
            "With the shared failure, 196 do. "
            "Among everyone who tests positive twice, the share with the condition is 186 out of about 202 in "
            "the first case, and 186 out of 382 in the second. "
            f"A simulation of two million people, where 8 percent of healthy people carry the substance, gives "
            f"{sim_post:.3f}, against an exact 0.487."
        ) as t:
            self.play(Create(ax), FadeIn(ns), FadeIn(nh), run_time=0.8)
            t.wait_until("In ten thousand")
            self.play(GrowFromEdge(bs, DOWN), FadeIn(ls), run_time=0.8)
            t.wait_until("Of the nine thousand")
            self.play(GrowFromEdge(bi, DOWN), FadeIn(li), FadeIn(side[0]), run_time=0.8)
            t.wait_until("With the shared")
            self.play(GrowFromEdge(bh, DOWN), FadeIn(lh), FadeIn(side[1]), run_time=0.8)
            t.wait_until("A simulation")
            self.play(FadeIn(side[2]), run_time=0.6)

    def naive_bayes(self):
        self.slide("naive-bayes", "Naive Bayes: the odds form, once per word",
                   book_section="s-when-pieces-of-evidence-share-an-error")
        f = kit.formula(r"\ln O(\text{spam} \mid w_1, \dots, w_m) = \ln O(\text{spam}) + \sum_{j=1}^{m} "
                        r"\ln \frac{P(w_j \mid \text{spam})}{P(w_j \mid \text{genuine})}", size=th.SIZE_MATH_SMALL)
        rows = kit.bullets([
            r"Each word adds its log likelihood ratio to a running score.",
            r"Valid when the words are conditionally independent given the class.",
            r"They are not: ``free'' and ``offer'' travel together in spam.",
        ], size=th.SIZE_SMALL, width=11.0, marker_color=self.color)
        col = VGroup(f, rows).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.nar(
            "The same assumption sits inside one of the oldest spam filters, the naive Bayes classifier. "
            "Take logs of the odds form, and each word in a message adds its own log likelihood ratio to a "
            "running score. "
            "Words common in spam push the score up; words common in genuine mail push it down. "
            "This is valid when the words are conditionally independent given the class. "
            "They are not. "
            "Words like free and offer travel together in spam, so they carry overlapping evidence."
        ) as t:
            t.wait_until("Take logs")
            self.play(Write(f), run_time=1.6)
            self.play(FadeIn(rows[0], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("This is valid")
            self.play(FadeIn(rows[1], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("Words like free")
            self.play(FadeIn(rows[2], shift=RIGHT * 0.15), run_time=0.6)

    def double_count(self):
        self.slide("double-count", "Shared evidence, counted twice",
                   book_section="s-when-pieces-of-evidence-share-an-error")
        tab = kit.table(
            [
                ["naive: multiply both", r"$\tfrac14 \times 6 \times 6 = 9$", "$0.90$"],
                ["correct: one piece of evidence", r"$\tfrac14 \times 6 = 1.5$", "$0.60$"],
            ],
            header=["", "posterior odds", "P(spam)"], align=["l", "c", "r"], size=th.SIZE_SMALL,
        )
        lead = kit.prose(r"Prior: $20\%$ of mail is spam, odds $\tfrac14$. ``Free'' and ``offer'' each have "
                         r"likelihood ratio $6$, and always appear together.", size=th.SIZE_SMALL, width=11.0)
        notes = kit.bullets([
            r"Correlated evidence pushes naive probabilities to the extremes.",
            r"Rankings of messages often survive, which is why the filter still works.",
            r"A reported $0.999$ is not a $0.1\%$ error rate.",
        ], size=th.SIZE_SMALL, width=11.0, marker_color=self.color)
        col = VGroup(lead, tab, notes).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col)
        with self.nar(
            "Here is the damage in its simplest form. "
            "Suppose one message in five is spam, so the prior odds are one quarter. "
            "Suppose free and offer each have a likelihood ratio of 6, and they always appear together. "
            "The naive filter multiplies both ratios: odds of 9, a spam probability of 0.9. "
            "But the two words are one piece of evidence, so the correct odds are 1.5, a probability of 0.6. "
            "Correlated evidence pushes the stated probabilities towards zero and one. "
            "The ranking of messages often survives, which is why the filter still sorts mail well. "
            "Its stated probabilities do not: a reported 0.999 is not a one in a thousand error rate."
        ) as t:
            self.play(FadeIn(lead), run_time=0.8)
            t.wait_until("The naive filter")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(VGroup(*tab.cells[1])), run_time=0.8)
            t.wait_until("But the two words")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.7)
            t.wait_until("Correlated evidence")
            self.play(FadeIn(notes[0], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("The ranking")
            self.play(FadeIn(notes[1], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("Its stated")
            self.play(FadeIn(notes[2], shift=RIGHT * 0.15), run_time=0.6)

    # Updating in sequence ----------------------------------------------------------

    def sequential(self):
        self.slide("sequential", "Yesterday's posterior is today's prior",
                   book_section="s-yesterday-s-posterior-is-today-s-prior")
        f = kit.formula(r"P(H \mid E_1 \cap E_2) = \frac{P(E_2 \mid H \cap E_1)\;P(H \mid E_1)}{P(E_2 \mid E_1)}",
                        size=th.SIZE_MATH)
        rows = kit.bullets([
            r"Proof: Bayes' rule under the measure $Q = P(\cdot \mid E_1)$.",
            r"The prior is $P(H \mid E_1)$, the result of the first update.",
            r"The likelihood is $P(E_2 \mid H \cap E_1)$. It equals $P(E_2 \mid H)$ only under conditional "
            r"independence.",
        ], size=th.SIZE_SMALL, width=11.0, marker_color=self.color)
        col = VGroup(f, rows).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.nar(
            "The sixth theme is updating one piece at a time. "
            "The posterior given two pieces of evidence can be computed in two steps. "
            "First update on E one. "
            "Then treat that posterior as the prior, and update on E two. "
            "The proof is Bayes' rule applied to the probability measure P given E one, which the undergraduate "
            "lecture showed is a probability measure in its own right. "
            "Look carefully at the likelihood in the second step. "
            "It is the chance of E two given both H and E one. "
            "It equals the chance of E two given H alone only when the evidence is conditionally independent, "
            "which is exactly what failed for the two tests."
        ) as t:
            t.wait_until("The posterior given two")
            self.play(Write(f), run_time=1.6)
            t.wait_until("The proof is")
            self.play(FadeIn(rows[0], shift=RIGHT * 0.15), run_time=0.6)
            self.play(FadeIn(rows[1], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("Look carefully")
            self.play(FadeIn(rows[2], shift=RIGHT * 0.15), run_time=0.6)

    def coin_order(self):
        self.slide("coin-order", "The order of the evidence does not matter",
                   book_section="s-yesterday-s-posterior-is-today-s-prior")
        ax = axes_num([0, 3, 1], [0, 0.5, 0.1], 6.2, 3.8, x_nums=[0, 1, 2, 3], y_nums=[0.1, 0.2, 0.3, 0.4, 0.5],
                      y_dec=1, x_label=r"\text{tosses}", y_label=r"P(\text{biased})")
        side = VGroup(
            kit.prose(r"Biased: heads $0.75$. Fair: heads $0.5$. Prior $P(\text{biased}) = 0.3$.",
                      size=th.SIZE_SMALL, width=4.8),
            kit.prose(r"Heads: $\mathrm{LR} = 1.5$. Tails: $\mathrm{LR} = 0.5$.", size=th.SIZE_SMALL, width=4.8),
            kit.formula(r"\text{odds: } \tfrac37 \times 1.5 \times 1.5 \times 0.5 = 0.482", size=th.SIZE_MATH_SMALL),
            kit.prose(r"Every order ends at $P = 0.325$.", size=th.SIZE_SMALL, width=4.8, color=self.color),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)

        def path(seq):
            o = COIN_PRIOR / (1 - COIN_PRIOR)
            ps = [COIN_PRIOR]
            for s in seq:
                o *= 1.5 if s == "H" else 0.5
                ps.append(o / (1 + o))
            return ps

        cols = [self.color, th.ORANGE, th.PURPLE]
        seqs = ["HHT", "HTH", "THH"]
        lines = VGroup(*[polyline(ax, [0, 1, 2, 3], path(s), c, stroke=3.5) for s, c in zip(seqs, cols)])
        dots = VGroup(*[VGroup(*[Dot(ax.c2p(i, v), radius=0.06, color=c) for i, v in enumerate(path(s))])
                        for s, c in zip(seqs, cols)])
        names = VGroup(*[kit.label(s, size=th.SIZE_LABEL, color=c) for s, c in zip(seqs, cols)])
        names.arrange(DOWN, buff=0.12, aligned_edge=LEFT).next_to(ax.c2p(3, 0.04), UL, buff=0.1)
        with self.nar(
            "Here is a small example to see both facts at work. "
            "A coin is either biased, landing heads three quarters of the time, or fair. "
            "Your prior probability that it is biased is 0.3. "
            "A head has likelihood ratio 1.5 in favour of biased, and a tail has likelihood ratio one half. "
            "Toss it three times and see two heads and a tail. "
            "Whatever the order, the prior odds of 3 to 7 are multiplied by the same three factors. "
            "The paths differ along the way, but all three end at the same posterior, 0.325."
        ) as t:
            self.play(Create(ax), FadeIn(side[0]), run_time=0.9)
            t.wait_until("A head has")
            self.play(FadeIn(side[1]), run_time=0.6)
            t.wait_until("Toss it three")
            for ln, dd, nm in zip(lines, dots, names):
                self.play(Create(ln), FadeIn(dd), FadeIn(nm), run_time=0.8)
            t.wait_until("Whatever the order")
            self.play(FadeIn(side[2]), run_time=0.8)
            t.wait_until("The paths differ")
            self.play(FadeIn(side[3]), run_time=0.6)

    def expected_posterior(self):
        self.slide("expected-posterior", "You cannot expect to change your mind",
                   book_section="s-yesterday-s-posterior-is-today-s-prior")
        p_h = COIN_PRIOR * H_BIASED + (1 - COIN_PRIOR) * H_FAIR
        post_h = COIN_PRIOR * H_BIASED / p_h
        post_t = COIN_PRIOR * (1 - H_BIASED) / (1 - p_h)
        line = NumberLine(x_range=[0, 0.5, 0.1], length=10.0, color=th.INK_3, include_numbers=False,
                          stroke_width=th.STROKE_AXIS)
        nums = VGroup(*[kit.math_label(f"{v:.1f}", size=th.SIZE_LABEL - 2).next_to(line.n2p(v), DOWN, buff=0.18)
                        for v in [0, 0.1, 0.2, 0.3, 0.4, 0.5]])
        dh = Circle(radius=0.38 * np.sqrt(p_h / 0.5), fill_color=self.color, fill_opacity=0.6,
                    stroke_width=0).move_to(line.n2p(post_h) + UP * 0.6)
        dt = Circle(radius=0.38 * np.sqrt((1 - p_h) / 0.5), fill_color=th.ORANGE, fill_opacity=0.6,
                    stroke_width=0).move_to(line.n2p(post_t) + UP * 0.6)
        beam = Line(line.n2p(post_t) + UP * 0.6, line.n2p(post_h) + UP * 0.6, color=th.INK_3, stroke_width=3)
        fulcrum = Triangle(color=th.INK, fill_color=th.INK, fill_opacity=1).scale(0.22)
        fulcrum.move_to(line.n2p(COIN_PRIOR) + UP * 0.32)
        th_ = kit.math_label(rf"\text{{heads }} ({p_h:.3f}):\ {post_h:.3f}", color=self.color).next_to(dh, UP, buff=0.15)
        tt_ = kit.math_label(rf"\text{{tails }} ({1 - p_h:.3f}):\ {post_t:.3f}", color=th.ORANGE).next_to(dt, UP,
                                                                                                    buff=0.15)
        prior = kit.math_label(r"\text{prior } 0.3", color=th.INK).next_to(line.n2p(COIN_PRIOR), DOWN, buff=0.6)
        f = kit.formula(r"P(H \mid E)\,P(E) + P(H \mid E^c)\,P(E^c) = P(H)", size=th.SIZE_MATH_SMALL)
        pic = VGroup(line, nums, beam, dh, dt, fulcrum, th_, tt_, prior)
        col = VGroup(f, pic).arrange(DOWN, buff=0.7)
        self.place(col)
        with self.nar(
            "Before the first toss, ask what your posterior will be. "
            "Heads comes up with probability 0.575, and then your belief rises to 0.391. "
            "Tails comes up with probability 0.425, and then it falls to 0.176. "
            "Average the two possible posteriors, weighted by how likely each is. "
            "The answer is exactly 0.3, your prior. "
            "This is the law of total probability read backwards, and it holds for any evidence. "
            "You can expect your belief to move, but you cannot expect it to move in a known direction."
        ) as t:
            self.play(Create(line), FadeIn(nums), FadeIn(prior), run_time=0.8)
            t.wait_until("Heads comes up")
            self.play(FadeIn(dh, scale=0.5), FadeIn(th_), run_time=0.7)
            t.wait_until("Tails comes up")
            self.play(FadeIn(dt, scale=0.5), FadeIn(tt_), run_time=0.7)
            t.wait_until("Average the two")
            self.play(Create(beam), FadeIn(fulcrum, shift=UP * 0.2), run_time=1.0)
            t.wait_until("This is the law")
            self.play(Write(f), run_time=1.2)

    def martingale_paths(self):
        self.slide("martingale-paths", "Many paths, one flat average",
                   book_section="s-yesterday-s-posterior-is-today-s-prior")
        biased, post = _coin_sim()
        ax = axes_num([0, 40, 5], [0, 1, 0.25], 8.4, 4.0, x_nums=[0, 10, 20, 30, 40], y_nums=[0, 0.3, 0.5, 1],
                      y_dec=1, x_label=r"\text{tosses}", y_label=r"P(\text{biased} \mid \text{tosses})")
        side = kit.prose(r"$4{,}000$ coins, each biased with probability $0.3$, tossed $40$ times.",
                         size=th.SIZE_SMALL, width=3.4, color=th.INK_3)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.5)
        self.place(group)
        ts = np.arange(41)
        paths = VGroup(*[polyline(ax, ts, post[i], self.color, stroke=1.4, opacity=0.4) for i in range(30)])
        mean = polyline(ax, ts, post.mean(0), th.INK, stroke=4.5)
        mt = kit.math_label(r"\text{average}", color=th.INK).next_to(ax.c2p(40, post.mean(0)[-1]), UP, buff=0.12)
        mt.shift(LEFT * 0.7)
        with self.nar(
            "Simulate to see what that means over many tosses. "
            "Draw four thousand coins, each biased with probability 0.3, and toss each one forty times, "
            "updating after every toss. "
            "Here are thirty of the belief paths. "
            "They fan out: most head towards zero or one as the evidence piles up. "
            "Then average all four thousand paths at each toss. "
            f"The average stays flat at about 0.3, from the first toss to the fortieth. "
            "A sequence of beliefs with this property is called a martingale."
        ) as t:
            self.play(Create(ax), FadeIn(side), run_time=0.8)
            t.wait_until("Here are thirty")
            self.play(LaggedStart(*[Create(p) for p in paths], lag_ratio=0.06), run_time=t.until("Then average") + 0.1)
            self.play(Create(mean), FadeIn(mt), run_time=1.2)

    def truth_wins(self):
        self.slide("truth-wins", "Given the truth, the posterior heads towards it",
                   book_section="s-yesterday-s-posterior-is-today-s-prior")
        biased, post = _coin_sim()
        mb, mf, ma = post[biased].mean(0), post[~biased].mean(0), post.mean(0)
        ax = axes_num([0, 40, 5], [0, 1, 0.25], 7.4, 4.0, x_nums=[0, 10, 20, 30, 40], y_nums=[0, 0.3, 0.5, 1],
                      y_dec=1, x_label=r"\text{tosses}", y_label=r"\text{average posterior}")
        side = VGroup(
            kit.prose(rf"Biased coins: ${mb[-1]:.2f}$ after $40$ tosses; ${100 * (post[biased, -1] > 0.95).mean():.0f}"
                      r"\%$ above $0.95$.", size=th.SIZE_SMALL, width=4.4, color=self.color),
            kit.prose(rf"Fair coins: ${mf[-1]:.2f}$; ${100 * (post[~biased, -1] < 0.05).mean():.0f}\%$ below $0.05$.",
                      size=th.SIZE_SMALL, width=4.4, color=th.ORANGE),
            kit.prose(r"$0.3 \times 0.91 + 0.7 \times 0.05 \approx 0.3$.", size=th.SIZE_SMALL, width=4.4,
                      color=th.INK_3),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        ts = np.arange(41)
        lb = polyline(ax, ts, mb, self.color, stroke=4)
        lf = polyline(ax, ts, mf, th.ORANGE, stroke=4)
        la = polyline(ax, ts, ma, th.INK, stroke=3)
        lat = kit.math_label(r"\text{all coins}", color=th.INK).next_to(ax.c2p(40, ma[-1]), UP, buff=0.1).shift(LEFT * 0.8)
        with self.nar(
            "The flat average hides two movements. "
            "Split the coins by what they really are. "
            f"For the biased coins, the average belief climbs from 0.3 to about {mb[-1]:.2f} after forty tosses. "
            f"For the fair coins it falls to about {mf[-1]:.2f}. "
            "Weighted by how common each kind is, three tenths and seven tenths, the two movements cancel. "
            "So updating is honest in two senses. "
            "It cannot be expected to drift before you look, and it does drift towards the truth once the "
            "evidence arrives."
        ) as t:
            self.play(Create(ax), Create(la), FadeIn(lat), run_time=1.0)
            t.wait_until("For the biased coins")
            self.play(Create(lb), FadeIn(side[0]), run_time=1.2)
            t.wait_until("For the fair coins")
            self.play(Create(lf), FadeIn(side[1]), run_time=1.2)
            t.wait_until("Weighted by")
            self.play(FadeIn(side[2]), run_time=0.7)

    def no_free_evidence(self):
        self.slide("no-free-evidence", "A test that can only confirm tells you nothing",
                   book_section="s-yesterday-s-posterior-is-today-s-prior")
        box = kit.callout(
            "result",
            r"If every possible outcome of an experiment would raise $P(H)$, the average of the posteriors "
            r"would exceed the prior, which the law of total probability forbids. So some outcome must lower "
            r"it, or the experiment carries no information about $H$.",
            self.tier, title="Conservation of expected belief", width=11.5, size=th.SIZE_SMALL,
        )
        rows = kit.bullets([
            r"Planning to look only until the evidence agrees with you does not change the expected posterior.",
            r"A stated posterior that drifts one way on average signals a model that is not updating by Bayes' "
            r"rule.",
        ], size=th.SIZE_SMALL, width=11.0, marker_color=self.color)
        col = VGroup(box, rows).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col)
        with self.nar(
            "This balance has a sharp consequence. "
            "If every possible outcome of an experiment would raise your probability of H, then the average "
            "posterior would be above the prior, which the law of total probability forbids. "
            "So an experiment that could only confirm H tells you nothing about H. "
            "Planning to keep looking until the evidence agrees with you does not change what you should expect "
            "to believe. "
            "The same check works in reverse: a stream of stated probabilities that drifts one way on average "
            "is not coming from Bayes' rule, an idea the research pages use to test whether a language model "
            "predicts like a Bayesian."
        ) as t:
            self.play(FadeIn(box, shift=UP * 0.1), run_time=1.0)
            t.wait_until("Planning to keep")
            self.play(FadeIn(rows[0], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("The same check")
            self.play(FadeIn(rows[1], shift=RIGHT * 0.15), run_time=0.6)

    # Worked example -------------------------------------------------------------

    def worked_question(self):
        self.slide("worked-question", "Worked example: a best-of-seven series", book_section="s-a-worked-example")
        q = kit.callout(
            "example",
            r"A team wins each game with probability $0.55$, independently. The series ends when one side has "
            r"won four games. (a) What is the chance the team wins the series? (b) Given that it won the "
            r"series, what is the chance it won the first game?",
            self.tier, width=11.5, size=th.SIZE_SMALL,
        )
        steps = kit.bullets([
            r"Condition on the next game: a recurrence over the score.",
            r"Fill it in backwards from the end of the series.",
            r"Turn the question around with Bayes' rule.",
        ], size=th.SIZE_SMALL, width=11.0, marker_color=self.color)
        col = VGroup(q, steps).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col)
        with self.nar(
            "Here is a worked example that uses several threads. "
            "A team wins each game against a rival with probability 0.55, independently of the other games. "
            "They play a best-of-seven series: the first side to win four games takes it. "
            "What is the chance the team wins the series? "
            "And given that it did win, how likely is it that it won the first game? "
            "The plan is to condition on the next game, fill in a table of chances backwards from the end, "
            "and then turn the question around with Bayes' rule."
        ) as t:
            self.play(FadeIn(q, shift=UP * 0.1), run_time=1.0)
            t.wait_until("The plan is")
            self.play(LaggedStart(*[FadeIn(r, shift=RIGHT * 0.15) for r in steps], lag_ratio=0.4), run_time=2.0)

    def worked_grid(self):
        self.slide("worked-grid", "Step 1: fill the table from the end", book_section="s-a-worked-example")
        size = 0.9
        cells = {}
        grid = VGroup()
        for a in range(5):
            for b in range(5):
                v = series(a, b)
                done = a == 4 or b == 4
                if a == 4 and b == 4:
                    continue
                sq = Square(side_length=size, stroke_color=th.RULE_STRONG, stroke_width=1.5,
                            fill_color=th.SUNK if done else th.RAISE, fill_opacity=1)
                sq.move_to([b * size, -a * size, 0])
                txt = kit.math_label(fmt(v) if not done else ("1" if a == 4 else "0"), size=th.SIZE_LABEL,
                                     color=th.INK_3 if done else th.INK)
                txt.move_to(sq)
                cells[(a, b)] = (sq, txt)
                grid.add(sq)
        rlab = VGroup(*[kit.math_label(str(a), size=th.SIZE_LABEL).next_to(cells[(a, 0)][0], LEFT, buff=0.15)
                        for a in range(5)])
        clab = VGroup(*[kit.math_label(str(b), size=th.SIZE_LABEL).next_to(cells[(0, b)][0], UP, buff=0.15)
                        for b in range(5)])
        rt = kit.label("wins", size=th.SIZE_LABEL, color=th.INK_3).next_to(rlab, LEFT, buff=0.2)
        ct = kit.label("losses", size=th.SIZE_LABEL, color=th.INK_3).next_to(clab, UP, buff=0.15)
        board = VGroup(grid, rlab, clab, rt, ct, VGroup(*[c[1] for c in cells.values()]))
        f = kit.formula(r"f(a,b) = 0.55\,f(a{+}1,b) + 0.45\,f(a,b{+}1)", size=th.SIZE_MATH_SMALL)
        bc = kit.prose(r"$f(4, b) = 1$ and $f(a, 4) = 0$: the series is over.", size=th.SIZE_SMALL, width=4.6,
                       color=th.INK_3)
        tie = kit.prose(r"At $3$--$3$ the series is one game: $f(3,3) = 0.55$.", size=th.SIZE_SMALL, width=4.6)
        side = VGroup(f, bc, tie).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(board, side).arrange(RIGHT, buff=0.8)
        self.place(group)
        edge = [k for k in cells if k[0] == 4 or k[1] == 4]
        inner = sorted([k for k in cells if k not in edge], key=lambda k: -(k[0] + k[1]))
        diags = {}
        for k in inner:
            diags.setdefault(k[0] + k[1], []).append(k)
        with self.nar(
            "Step one. "
            "Let f of a, b be the chance of winning the series from a wins and b losses. "
            "Condition on the next game: with probability 0.55 the score moves to a plus 1 wins, and otherwise "
            "to b plus 1 losses. "
            "The series is over once either count reaches four, so the bottom row is all ones and the right "
            "column all zeros. "
            "Fill the table in backwards. "
            "At three games each, the series is one game, so the chance is 0.55. "
            "Each cell is 0.55 times the cell below plus 0.45 times the cell to the right, and the table fills "
            "diagonal by diagonal until it reaches the start."
        ) as t:
            self.play(FadeIn(grid), FadeIn(rlab), FadeIn(clab), FadeIn(rt), FadeIn(ct), run_time=0.8)
            t.wait_until("Condition on the next")
            self.play(Write(f), run_time=1.2)
            t.wait_until("The series is over")
            self.play(*[FadeIn(cells[k][1]) for k in edge], FadeIn(bc), run_time=0.8)
            t.wait_until("At three games")
            self.play(FadeIn(cells[(3, 3)][1]), cells[(3, 3)][0].animate.set_fill(th.tint(self.color, 0.2)),
                      FadeIn(tie), run_time=0.7)
            t.wait_until("Each cell is")
            rest = [d for d in sorted(diags, reverse=True) if d != 6]
            per = max(0.35, (t.remaining - 0.5) / len(rest))
            for dsum in rest:
                ks = diags[dsum]
                self.play(*[FadeIn(cells[k][1]) for k in ks],
                          *[cells[k][0].animate.set_fill(th.tint(self.color, 0.2)) for k in ks], run_time=per)

    def worked_answer(self):
        self.slide("worked-answer", "Step 2: a small edge per game, a larger one per series",
                   book_section="s-a-worked-example")
        d = kit.Derivation([
            r"f(0,0) &= 0.55\,f(1,0) + 0.45\,f(0,1)",
            rf"&= 0.55 \times {series(1, 0):.3f} + 0.45 \times {series(0, 1):.3f}",
            rf"&= {series(0, 0):.3f}",
        ])
        rows = kit.bullets([
            rf"Win game 1: the chance rises to ${series(1, 0):.2f}$. Lose it: ${series(0, 1):.2f}$.",
            rf"A $0.55$ chance per game becomes ${series(0, 0):.2f}$ for the series: longer contests favour the "
            r"stronger side.",
        ], size=th.SIZE_SMALL, width=11.0, marker_color=self.color)
        col = VGroup(d, rows).arrange(DOWN, buff=0.6, aligned_edge=LEFT)
        self.place(col)
        with self.nar(
            "Step two: read off the start of the table. "
            "The chance of winning the series is 0.55 times the chance after a first-game win, plus 0.45 "
            "times the chance after a first-game loss. "
            f"That is 0.55 times {series(1, 0):.3f}, plus 0.45 times {series(0, 1):.3f}, which is "
            f"{series(0, 0):.3f}. "
            f"Winning the first game raises the team's chance to about {series(1, 0):.2f}; losing it drops the "
            f"chance to about {series(0, 1):.2f}. "
            f"A 55 percent chance in each game becomes a {100 * series(0, 0):.0f} percent chance in the series. "
            "This is the gambler's ruin in another form: the longer the contest, the more a small edge "
            "compounds."
        ) as t:
            self.play(d.show(0), run_time=1.0)
            t.wait_until("That is 0.55 times")
            self.play(d.show(1), run_time=1.0)
            self.play(d.show(2), run_time=0.8)
            t.wait_until("Winning the first")
            self.play(FadeIn(rows[0], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("A 55 percent")
            self.play(FadeIn(rows[1], shift=RIGHT * 0.15), run_time=0.6)

    def worked_bayes(self):
        self.slide("worked-bayes", "Step 3: turn the question around", book_section="s-a-worked-example")
        p_g1 = GAME_P * series(1, 0) / series(0, 0)
        r = kit.rng(606)
        n = 100_000
        g = r.random((n, 7)) < GAME_P
        cw, cl = np.cumsum(g, 1), np.cumsum(~g, 1)
        first_w = np.where(cw[:, -1] >= 4, np.argmax(cw >= 4, 1), 99)
        first_l = np.where(cl[:, -1] >= 4, np.argmax(cl >= 4, 1), 99)
        won = first_w < first_l
        sim_s, sim_g1 = float(won.mean()), float(g[won, 0].mean())
        d = kit.Derivation([
            r"P(G_1 \mid S) &= \frac{P(S \mid G_1)\,P(G_1)}{P(S)}",
            rf"&= \frac{{{series(1, 0):.3f} \times 0.55}}{{{series(0, 0):.3f}}} = {p_g1:.3f}",
        ])
        tab = kit.table(
            [[r"$P(S)$", f"${series(0, 0):.3f}$", f"${sim_s:.3f}$"],
             [r"$P(G_1 \mid S)$", f"${p_g1:.3f}$", f"${sim_g1:.3f}$"]],
            header=["", "exact", r"$100{,}000$ series"], align=["l", "r", "r"], size=th.SIZE_SMALL,
        )
        note = kit.prose(r"Winning the series is evidence about game 1: the likelihood ratio is "
                         rf"${series(1, 0):.3f}/{series(0, 1):.3f} = {series(1, 0) / series(0, 1):.2f}$.",
                         size=th.SIZE_SMALL, width=None, color=th.INK_3)
        col = VGroup(d, tab, note).arrange(DOWN, buff=0.5)
        self.place(col)
        lr = series(1, 0) / series(0, 1)
        with self.nar(
            "Step three turns the question around. "
            "You hear only that the team won the series. "
            "How likely is it that it won the first game? "
            "Bayes' rule says: the chance of winning the series after a first-game win, times 0.55, divided by "
            "the chance of winning the series. "
            f"That is {series(1, 0):.3f} times 0.55, over {series(0, 0):.3f}, which is about {p_g1:.2f}. "
            f"In odds, the series result has a likelihood ratio of about {lr:.2f} for a first-game win. "
            f"A simulation of a hundred thousand series agrees: the team wins {sim_s:.3f} of them, and won "
            f"the first game in {sim_g1:.3f} of those."
        ) as t:
            t.wait_until("Bayes' rule says")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("That is")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("In odds")
            self.play(FadeIn(note), run_time=0.7)
            t.wait_until("A simulation")
            self.play(FadeIn(tab), run_time=0.9)

    def checklist(self):
        self.slide("checklist", "Six habits for conditioning", book_section="s-assumptions-and-when-they-fail")
        rows = kit.bullets([
            r"Write a long sequence as a chain of conditionals, each in the world the earlier events leave.",
            r"When a process restarts, condition on its first step and solve the recurrence.",
            r"Before computing a likelihood, ask how the evidence came to be seen.",
            r"Compare rates at a common case mix, after asking which variable causes which.",
            r"Multiply likelihood ratios only when the errors are independent given the hypothesis.",
            r"Update in any order, and distrust beliefs that drift one way on average.",
        ], size=th.SIZE_SMALL, width=11.6, marker_color=self.color, buff=0.3)
        self.place(rows)
        with self.nar(
            "Here is the practice in six lines. "
            "Write a long sequence as a chain of conditional probabilities, each computed in the world the "
            "earlier events leave behind. "
            "When a process starts afresh, condition on its first step and solve the recurrence. "
            "Before you compute a likelihood, ask how the evidence came to be seen. "
            "Compare rates at a common case mix, after asking which variable causes which. "
            "Multiply likelihood ratios only when the errors are independent given the hypothesis. "
            "And update in any order you like, but distrust a stream of beliefs that drifts one way on average."
        ) as t:
            for row, frag in zip(rows, ["Write a long", "When a process", "Before you compute", "Compare rates",
                                        "Multiply likelihood", "And update"]):
                t.wait_until(frag)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.6)
