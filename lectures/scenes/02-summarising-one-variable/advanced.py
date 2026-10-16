"""Chapter 2, advanced undergraduate tier: summaries in practice.

A longer lecture that follows the undergraduate pages and their deep file,
with two short results from the postgraduate deep file. It teaches what
neither the undergraduate lecture (sample moments, n - 1, the empirical
distribution function, z-scores and Chebyshev, breakdown points, skewness and
kurtosis) nor the postgraduate lecture (plug-in functionals, Glivenko-Cantelli,
influence functions, Huber, quantile asymptotics, breakdown defined properly)
covers: centres as minimisers of a loss, Chebyshev proved and sharpened with
Samuelson's bound, the precision of S^2, summaries on a log scale, software
quartile rules, and mean against median by simulation.

Numbers (checked with numpy and scipy):

- Foundations: ten delivery times 17, 19, 21, 22, 24, 26, 27, 29, 41, 74
  minutes. Sum 300, mean 30, median 25, sum of squared deviations 2554,
  S^2 = 283.78, S = 16.85, s_n (divisor n) = 15.98. z of 74 = 44/16.85 = 2.61.
  Type 7 quartiles 21.25 and 28.5, IQR 7.25, upper fence 39.375.
- Losses: sum (x - c)^2 = 2554 + 10 (30 - c)^2; sum |x - c| = 94 on [24, 26],
  108 at 20, 110 at 30, slopes -2, 0, +2 around the flat; max |x - c| is
  smallest, 28.5, at the midrange 45.5. Moving 74 to 150: mean 37.6, median
  25, midrange 83.5.
- Chebyshev at k = 2 and 3: bound 0.25, 0.111; normal 0.0455, 0.0027;
  exponential(1) P(X >= 1 + k) = e^-3 = 0.0498, e^-4 = 0.0183; uniform 0
  (it never gets further than sqrt(3) = 1.73 SDs from its mean).
  Sharp case: P(X = +-2) = 1/8, P(X = 0) = 3/4, variance 1, P(|X| >= 2) = 1/4.
  Dataset version: band 30 +- 2 s_n = -1.96 to 61.96 leaves out 1 point of 10.
- Samuelson: sqrt(9) s_n = 47.94; 74 sits 44 from the mean, 92% of the limit.
  Max |z| with S is (n - 1)/sqrt(n): 2.846 at n = 10, 3.015 at n = 11.
  Without the 74: mean 25.11, S 7.10, z of 74 = 6.89; 3S bands -20.5 to 80.5
  (with) and 3.8 to 46.4 (without).
- Pairs: data 3, 5, 10, half squared differences 2, 24.5, 12.5, mean 13 = S^2.
  Relative SD of S^2 at n = 12: sqrt(2/11) = 0.426 normal, sqrt(2/11 + 6/12)
  = 0.826 for t with 5 df (kappa = 6). Simulation (seed 2201, 20,000 samples):
  0.433 and 0.826. Relative SD 0.2 needs n = 51 (normal) and n = 201 (t5);
  the ratio tends to 2. At n = 10, normal: sqrt(2/9) = 0.471.
- Correlation rho = 0.3, n = 12 (seed 2202): E[S^2] = 0.7 (simulated 0.699);
  Var(x-bar) = (1 + 11 x 0.3)/12 = 0.358 (simulated 0.362) against the naive
  S^2/12 averaging 0.058, about 6 times too small.
- Growth +60% then -40%: arithmetic mean of returns +10%, product 0.96,
  geometric mean sqrt(0.96) = 0.980 (-2.0% a year). ln 0.6 = -0.511, ln 1.6 =
  0.470, their mean -0.0204, ln 1.1 = 0.0953.
- File sizes 0.4, 0.9, 1.3, 2.1, 3.0, 4.6, 8.2, 15, 60 MB: median 3.0, mean
  10.61, geometric mean 3.59; log10 of the median 0.477, mean of log10 0.556,
  log10 of the mean 1.026.
- Lognormal mu = 0, tau = 1: median 1, mean e^0.5 = 1.649, SD 2.161. Sample of
  200 (seed 2203): skewness 2.84 raw and -0.04 in logs; mean 1.60, median
  1.03; exp(mean log) = 0.95.
- Quartile positions at n = 10, p = 0.75: type 7 h = 7.75, Q3 = 28.5; type 6
  h = 8.25, Q3 = 32; type 8 h = 8.083, Q3 = 30. Q1: 21.25, 20.5, 20.833;
  halves 21 and 29. IQR 8, 7.25, 11.5, 9.167; fences 41, 39.375, 49.25,
  43.75. Outliers lie strictly beyond the fence, so the 41 on the halves
  fence (41.0) is not flagged: only type 7 flags 41. Mean gap |type 6 - type 7| for normal Q3
  (seed 2204, 4000 samples each): n x gap stays near 1.55.
- Mean against median, n = 51, 20,000 samples (seed 2205): variances of mean,
  median, 10% trimmed mean: normal 0.0194, 0.0304, 0.0205; Laplace 0.0388,
  0.0239, 0.0296; t3 0.0595, 0.0365, 0.0323; 5% contaminated 0.1161,
  0.0333, 0.0238. Ratios mean/median 0.64, 1.63, 1.63, 3.49; mean/trimmed
  0.95, 1.31, 1.84, 4.87. Large-n ratios 4 f(0)^2 sigma^2: 2/pi = 0.637, 2,
  1.62, 3.45.
- Mean-median lemma: exponential(1) gap 1 - ln 2 = 0.307 against sigma 1;
  lognormal gap 0.649 against 2.16; deliveries, treated as a population of
  ten (mu = 30, m = 25, sigma = s_n), gap 5 against s_n 15.98.
- Contaminated density: centre panel y-range 0.45, tail panel 0.0045, so the
  tail is magnified exactly 100 times.
"""

from manim import *
from scipy import optimize, stats

import kit
from kit import theme as th

# Data -----------------------------------------------------------------------

ORDERS = np.array([17, 19, 21, 22, 24, 26, 27, 29, 41, 74], dtype=float)
N = len(ORDERS)
MEAN = float(ORDERS.mean())
MED = float(np.median(ORDERS))
S = float(ORDERS.std(ddof=1))
SN = float(ORDERS.std())
MID = float((ORDERS.min() + ORDERS.max()) / 2)
Z74 = (74 - MEAN) / S
ZMAX = (N - 1) / np.sqrt(N)
SAM = np.sqrt(N - 1) * SN
REST = ORDERS[:-1]
REST_MEAN = float(REST.mean())
REST_S = float(REST.std(ddof=1))
Z74_REST = (74 - REST_MEAN) / REST_S


def halves(x):
    x = np.sort(x)
    n = len(x)
    return float(np.median(x[: n // 2])), float(np.median(x[(n + 1) // 2:]))


RULES = {
    "halves": halves(ORDERS),
    "linear": tuple(float(v) for v in np.percentile(ORDERS, [25, 75], method="linear")),
    "weibull": tuple(float(v) for v in np.percentile(ORDERS, [25, 75], method="weibull")),
    "median_unbiased": tuple(float(v) for v in np.percentile(ORDERS, [25, 75], method="median_unbiased")),
}
FENCE = {k: q3 + 1.5 * (q3 - q1) for k, (q1, q3) in RULES.items()}
Q1_7, Q3_7 = RULES["linear"]


def sq_loss(c):
    return float(((ORDERS - c) ** 2).sum())


def abs_loss(c):
    return float(np.abs(ORDERS - c).sum())


def max_loss(c):
    return float(np.abs(ORDERS - c).max())


# Precision of S^2.
REL_N = np.sqrt(2 / 11)
REL_T = np.sqrt(2 / 11 + 6 / 12)
N_REL_T = optimize.brentq(lambda m: 2 / (m - 1) + 6 / m - 0.04, 20, 1000)


def _s2_sim():
    g = kit.rng(2201)
    z = g.normal(size=(20000, 12))
    t = g.standard_t(5, size=(20000, 12)) / np.sqrt(5 / 3)
    return z.var(axis=1, ddof=1), t.var(axis=1, ddof=1)


S2_NORM, S2_T5 = _s2_sim()

RHO = 0.3


def _dep_sim():
    g = kit.rng(2202)
    z0 = g.normal(size=(20000, 1))
    zi = g.normal(size=(20000, 12))
    x = np.sqrt(RHO) * z0 + np.sqrt(1 - RHO) * zi
    s2 = x.var(axis=1, ddof=1)
    return float(s2.mean()), float(x.mean(axis=1).var()), float((s2 / 12).mean())


DEP_S2, DEP_VARX, DEP_NAIVE = _dep_sim()
DEP_TRUE = (1 + 11 * RHO) / 12

# Scale.
GM_GROWTH = np.sqrt(1.6 * 0.6)
FILES = np.array([0.4, 0.9, 1.3, 2.1, 3.0, 4.6, 8.2, 15, 60])
FILES_MEAN = float(FILES.mean())
FILES_GM = float(np.exp(np.log(FILES).mean()))
LN_SAMPLE = kit.rng(2203).lognormal(0, 1, 200)
LN_SKEW = float(stats.skew(LN_SAMPLE))
LN_LOG_SKEW = float(stats.skew(np.log(LN_SAMPLE)))
LN_MEAN = float(LN_SAMPLE.mean())
LN_MED = float(np.median(LN_SAMPLE))
LN_GM = float(np.exp(np.log(LN_SAMPLE).mean()))
LN_LOGMEAN = float(np.log(LN_SAMPLE).mean())
LN_LOGMED = float(np.median(np.log(LN_SAMPLE)))


def _quartile_gap():
    g = kit.rng(2204)
    out = []
    for m in (10, 20, 40, 80, 160, 320):
        z = g.normal(size=(4000, m))
        a = np.percentile(z, 75, axis=1, method="weibull")
        b = np.percentile(z, 75, axis=1, method="linear")
        out.append((m, float(np.abs(a - b).mean())))
    return out


GAPS = _quartile_gap()
GAP_C = float(np.mean([m * d for m, d in GAPS]))


def _efficiency():
    g = kit.rng(2205)
    n, reps = 51, 20000
    pops = {
        "normal": lambda s: g.normal(size=s),
        "laplace": lambda s: g.laplace(size=s),
        "t3": lambda s: g.standard_t(3, size=s),
        "cont": lambda s: np.where(g.random(s) < 0.05, g.normal(0, 10, s), g.normal(size=s)),
    }
    res, keep = {}, {}
    for name, draw in pops.items():
        x = draw((reps, n))
        means, meds = x.mean(axis=1), np.median(x, axis=1)
        trims = stats.trim_mean(x, 0.1, axis=1)
        res[name] = (float(means.var()), float(meds.var()), float(trims.var()))
        if name == "normal":
            keep = {"means": means, "medians": meds}
    return res, keep


EFF, NORMAL_DRAWS = _efficiency()
F0_T3 = float(stats.t.pdf(0, 3))
F0_C = float(0.95 * stats.norm.pdf(0) + 0.05 * stats.norm.pdf(0, 0, 10))
LARGE_N = {"normal": 2 / np.pi, "laplace": 2.0, "t3": 4 * F0_T3**2 * 3, "cont": 4 * F0_C**2 * 5.95}


# Helpers --------------------------------------------------------------------


def note(tex: str, color=th.INK_3, size=th.SIZE_LABEL):
    return kit.prose(tex, size=size, color=color, width=None)


def numline(lo, hi, step, numbers, width=11.0, height=1.6, x_label=None, decimals=0):
    """A number line: axes with an invisible y-axis running from 0 to 1."""
    return kit.axes([lo, hi, step], [0, 1, 0.5], width=width, height=height, show_y_axis=False,
                    x_numbers=numbers, x_label=x_label, decimals=decimals)


def dots(ax, values, color=th.INK, radius=0.085, y=0.0):
    return VGroup(*[Dot(ax.c2p(v, y) + UP * (radius + 0.03), radius=radius, color=color, stroke_width=0)
                    for v in values])


def f1(v: float) -> str:
    return f"{v:.1f}"


def f2(v: float) -> str:
    return f"{v:.2f}"


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "Summarising one variable, in practice. Which few numbers can stand in for a thousand, and when "
                "can you trust them?"
            )
        )
        self.recap()
        self.orders()
        self.orders_spread()
        self.plan()
        # Centres as minimisers of a loss.
        self.loss_recipe()
        self.squared_loss()
        self.absolute_loss()
        self.flat_bottom()
        self.worst_miss()
        self.drag_outlier()
        self.recipe_elsewhere()
        # Chebyshev, proved and sharpened.
        self.markov()
        self.chebyshev_proof()
        self.sharp_case()
        self.how_loose()
        self.any_dataset()
        self.samuelson()
        self.samuelson_orders()
        self.three_sigma()
        self.masking()
        # How precise is S^2?
        self.pairs()
        self.pairs_unbiased()
        self.var_of_s2()
        self.s2_simulation()
        self.constant_factor()
        self.correlated()
        self.correlated_sim()
        # Scale.
        self.growth()
        self.geometric_mean()
        self.median_commutes()
        self.lognormal()
        self.log_sample()
        self.back_transform()
        # Quartile rules.
        self.quartile_position()
        self.three_rules()
        self.quartile_table()
        self.fence_flip()
        self.gap_shrinks()
        # Mean against median.
        self.normal_race()
        self.four_populations()
        self.contaminated()
        self.ratio_meaning()
        self.trimmed()
        self.mean_median_gap()
        # Wrap-up.
        self.checklist()
        self.orders_report()
        self.closing_slide(
            [
                r"Each centre minimises a loss; the loss decides how much far points count.",
                r"Chebyshev is sharp, holds for any list, and Samuelson caps a small sample's $|z|$.",
                r"$S^2$ is unbiased but imprecise, more so with heavy tails or correlation.",
                r"Summarise multiplicative data on the log scale; medians transform cleanly.",
                r"Name your quartile rule; prefer the median when the tails are heavy.",
            ],
            narration=(
                "Here is what to keep. "
                "Every centre minimises a loss, and the loss decides how much the far points count: squared loss "
                "gives the mean, absolute loss the median, and the worst miss the midrange. "
                "Chebyshev's bound cannot be improved, it holds for any list of numbers, and Samuelson's "
                "inequality caps how large a z-score can be in a small sample. "
                "The sample variance is unbiased, but it is imprecise, and heavy tails or correlated data make it "
                "worse. "
                "For quantities that multiply, summarise on the log scale, and remember that medians move "
                "cleanly between scales while means do not. "
                "Say which quartile rule you used, and when the tails are heavy, prefer the median or a trimmed "
                "mean. "
                "The next chapter puts two variables side by side and asks how they move together."
            ),
            stepping_up=(
                r"The postgraduate lecture turns these facts into theory: summaries as functionals, influence "
                r"functions, and the asymptotic spread of a sample quantile."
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
                  r"Sample moments as estimators; why $S^2$ divides by $n-1$; the empirical distribution "
                  r"function; z-scores and Chebyshev's bound; breakdown points; skewness and kurtosis.")
        pg = card("Postgraduate lecture", th.tier_color("postgrad"),
                  r"Summaries as functionals of the empirical measure; Glivenko--Cantelli; influence "
                  r"functions; M-estimators and Huber's loss; the spread of a sample quantile.")
        me = card("New in this lecture", self.color,
                  r"Centres as minimisers of a loss; Chebyshev proved and sharpened; how precise $S^2$ is; "
                  r"the log scale; why software quartiles disagree; mean against median by simulation.",
                  filled=True)
        tallest = max(c[1].height for c in (ug, pg, me)) + 0.6
        for c in (ug, pg, me):
            c[0].stretch_to_fit_height(tallest)
            c[1].align_to(c[0], UP).shift(DOWN * 0.3)
        row = VGroup(ug, pg, me).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        foot = kit.prose(r"\textit{New to the basics? Watch the undergraduate slides on $n-1$ and on "
                         r"Chebyshev's bound first.}", size=th.SIZE_LABEL, color=th.INK_3, width=None)
        col = VGroup(row, foot).arrange(DOWN, buff=0.35)
        self.place(col)
        with self.narrate(
            "Here is where this lecture sits. "
            "The undergraduate lecture treats summaries as estimators: sample moments, why the sample variance "
            "divides by n − 1, the empirical distribution function, z-scores and Chebyshev's bound, breakdown "
            "points, and skewness and kurtosis. "
            "The postgraduate lecture turns them into theory: functionals of the empirical measure, the "
            "Glivenko–Cantelli theorem, influence functions, Huber's loss, and how precisely a sample quantile "
            "is estimated. "
            "This lecture is new material. "
            "It is about using summaries well: where the mean and the median come from, how far one point can "
            "sit, how much a variance can be trusted, which scale to summarise on, and why two programs give two "
            "different quartiles. "
            "If the basics are new to you, watch the undergraduate slides on why the variance divides by n − 1, "
            "and on z-scores and Chebyshev's bound, then come back."
        ) as t:
            t.wait_until("The undergraduate lecture treats")
            self.play(FadeIn(ug, shift=UP * 0.1), run_time=0.8)
            t.wait_until("The postgraduate lecture turns")
            self.play(FadeIn(pg, shift=UP * 0.1), run_time=0.8)
            t.wait_until("This lecture is new")
            self.play(FadeIn(me, shift=UP * 0.1), run_time=0.8)
            t.wait_until("If the basics")
            self.play(FadeIn(foot), run_time=0.6)

    def _orders_axes(self, width=11.0, height=2.2):
        return numline(10, 80, 5, list(range(10, 81, 10)), width=width, height=height, x_label=r"\text{minutes}")

    def orders(self):
        self.slide("orders", "Ten deliveries, two centres", book_section="s-sample-moments-as-estimators")
        data = kit.formula(r"17,\ 19,\ 21,\ 22,\ 24,\ 26,\ 27,\ 29,\ 41,\ 74", size=th.SIZE_MATH_SMALL)
        ax = self._orders_axes()
        group = VGroup(data, ax).arrange(DOWN, buff=0.7)
        self.place(group)
        pts = dots(ax, ORDERS, color=th.INK)
        mean_l = kit.vline(ax, MEAN, 0.8, color=th.BAD)
        med_l = kit.vline(ax, MED, 0.8, color=th.GOOD)
        mean_t = kit.math_label(r"\bar x = 30", color=th.BAD).next_to(ax.c2p(MEAN, 0.8), UR, buff=0.06)
        med_t = kit.math_label(r"\text{median } 25", color=th.GOOD).next_to(ax.c2p(MED, 0.8), UL, buff=0.06)
        with self.narrate(
            "Here is a fresh example to carry through the lecture. "
            "A restaurant times ten deliveries on a Friday evening, in minutes. "
            "Most take between 17 and 29 minutes. "
            "One takes 41, and one takes 74, perhaps a driver who got lost. "
            "The mean is 30 minutes, pulled to the right by the slow orders. "
            "The median, the average of the two middle values, is 25. "
            "Two honest centres, five minutes apart, and the gap is the first sign of a long right tail."
        ) as t:
            self.play(Write(data), Create(ax), run_time=1.2)
            t.wait_until("Most take")
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in pts[:8]], lag_ratio=0.1), run_time=1.0)
            t.wait_until("One takes 41")
            self.play(FadeIn(pts[8], scale=0.5), FadeIn(pts[9], scale=0.5), run_time=0.6)
            t.wait_until("The mean is 30")
            self.play(Create(mean_l), FadeIn(mean_t), run_time=0.8)
            t.wait_until("The median, the average")
            self.play(Create(med_l), FadeIn(med_t), run_time=0.8)

    def orders_spread(self):
        self.slide("orders-spread", "Spread, quartiles, and a fence",
                   book_section="s-standardisation-z-scores-and-chebyshev-s-inequality")
        ax = self._orders_axes(height=2.0)
        stats_row = VGroup(
            kit.formula(rf"S = {f1(S)}", size=th.SIZE_MATH_SMALL),
            kit.formula(rf"\text{{IQR}} = {Q3_7:g} - {Q1_7:g} = {Q3_7 - Q1_7:g}", size=th.SIZE_MATH_SMALL),
            kit.formula(rf"z_{{74}} = \frac{{74 - 30}}{{{f1(S)}}} = {f2(Z74)}", size=th.SIZE_MATH_SMALL),
        ).arrange(RIGHT, buff=0.9)
        group = VGroup(ax, stats_row).arrange(DOWN, buff=0.8)
        self.place(group)
        pts = dots(ax, ORDERS[:8], color=th.INK)
        far = dots(ax, ORDERS[8:], color=th.BAD)
        y0, y1 = 0.42, 0.72
        box = Polygon(ax.c2p(Q1_7, y0), ax.c2p(Q3_7, y0), ax.c2p(Q3_7, y1), ax.c2p(Q1_7, y1),
                      color=self.color, stroke_width=2.5, fill_color=th.tint(self.color, 0.2), fill_opacity=1)
        mline = Line(ax.c2p(MED, y0), ax.c2p(MED, y1), color=self.color, stroke_width=4)
        fence = DashedLine(ax.c2p(FENCE["linear"], 0.15), ax.c2p(FENCE["linear"], 0.95), color=th.BAD,
                           stroke_width=th.STROKE_AXIS)
        ftag = kit.math_label(rf"\text{{fence }} {FENCE['linear']:.1f}", color=th.BAD)
        ftag.next_to(ax.c2p(FENCE["linear"], 0.95), RIGHT, buff=0.1)
        with self.narrate(
            "Spread comes in two kinds as well. "
            "The sample standard deviation, dividing by n − 1, is about 16.8 minutes. "
            "The quartiles, using the rule most software uses by default, are 21.25 and 28.5, so the "
            "interquartile range is 7.25. "
            "The usual fence sits one and a half interquartile ranges above the upper quartile, at about 39.4. "
            "Both slow orders lie beyond it. "
            "Yet the 74 has a z-score of only 2.61, so a rule that flags values beyond three standard deviations "
            "stays silent. "
            "Later you will see that, with ten observations, it could never fire."
        ) as t:
            self.play(Create(ax), FadeIn(pts), FadeIn(far), run_time=1.0)
            t.wait_until("The sample standard deviation")
            self.play(FadeIn(stats_row[0]), run_time=0.6)
            t.wait_until("The quartiles")
            self.play(DrawBorderThenFill(box), Create(mline), FadeIn(stats_row[1]), run_time=1.0)
            t.wait_until("The usual fence")
            self.play(Create(fence), FadeIn(ftag), run_time=0.8)
            t.wait_until("Both slow orders")
            self.play(Indicate(far, color=th.BAD, scale_factor=1.4), run_time=0.8)
            t.wait_until("Yet the 74")
            self.play(FadeIn(stats_row[2]), run_time=0.6)

    def plan(self):
        self.slide("plan", "Six practical questions", book_section="s-what-you-already-know")
        rows = kit.bullets(
            [
                r"Where do the mean, the median, and the midrange come from?",
                r"Why is Chebyshev's bound so loose, and how far can one point sit?",
                r"How precise is $S^2$, and what do heavy tails and correlation do to it?",
                r"When should you summarise on a log scale?",
                r"Why do two programs report two different quartiles?",
                r"When does the median beat the mean?",
            ],
            size=th.SIZE_BODY, width=11.5, marker_color=self.color,
        )
        foot = kit.prose(r"\textit{A checklist and a report on the deliveries close the lecture.}",
                         size=th.SIZE_SMALL, color=th.INK_3, width=None)
        col = VGroup(rows, foot).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Six practical questions organise the rest of the lecture. "
            "First, where do the mean, the median, and the midrange come from? "
            "Second, why is Chebyshev's bound so loose, and how far from the mean can one point sit? "
            "Third, how precise is the sample variance, and what do heavy tails and correlation do to it? "
            "Fourth, when should you summarise on a log scale? "
            "Fifth, why do two programs report two different quartiles for the same data? "
            "Sixth, when does the median beat the mean? "
            "A checklist and a short report on the deliveries close the lecture."
        ) as t:
            frags = ["First, where", "Second, why", "Third, how", "Fourth, when", "Fifth, why", "Sixth, when"]
            for row, frag in zip(rows, frags):
                t.wait_until(frag)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("A checklist")
            self.play(FadeIn(foot), run_time=0.6)

    # Centres as minimisers -------------------------------------------------------

    def loss_recipe(self):
        self.slide("loss-recipe", "Every centre minimises a loss",
                   book_section="s-centres-as-the-minimisers-of-a-loss")
        ax = numline(10, 80, 5, list(range(10, 81, 10)), width=11.0, height=2.4)
        tab = kit.table(
            [
                [r"$\sum_i (x_i - c)^2$", "total squared miss", r"mean, $\bar x = 30$"],
                [r"$\sum_i |x_i - c|$", "total absolute miss", r"median, $25$"],
                [r"$\max_i |x_i - c|$", "worst single miss", r"midrange, $45.5$"],
            ],
            header=["Penalty", "In words", "Smallest at"],
        )
        group = VGroup(ax, tab).arrange(DOWN, buff=0.55)
        self.place(group)
        pts = dots(ax, ORDERS, color=th.INK, radius=0.07)
        c = ValueTracker(60.0)

        def misses():
            cv = c.get_value()
            segs = VGroup()
            for i, x in enumerate(ORDERS):
                y = 0.2 + 0.075 * i
                segs.add(Line(ax.c2p(x, y), ax.c2p(cv, y), color=th.ORANGE, stroke_width=2.5))
            segs.add(DashedLine(ax.c2p(cv, 0.0), ax.c2p(cv, 0.98), color=self.color, stroke_width=3))
            segs.add(kit.math_label("c", color=self.color).next_to(ax.c2p(cv, 0.98), UP, buff=0.06))
            return segs

        live = always_redraw(misses)
        with self.narrate(
            "Start with a question that sounds too simple. "
            "If one number c must stand in for all ten deliveries, how wrong is it? "
            "Each delivery misses c by some amount, drawn here as an orange bar. "
            "Slide c along, and the misses grow on one side and shrink on the other. "
            "To choose c, you need a rule for adding up the misses, called a loss. "
            "Three rules give three familiar centres. "
            "Add the squared misses and the best c is the mean. "
            "Add the absolute misses and it is the median. "
            "Look only at the worst single miss and it is the midrange, halfway between the smallest and largest "
            "values."
        ) as t:
            self.play(Create(ax), FadeIn(pts), run_time=0.8)
            t.wait_until("Each delivery misses")
            self.play(FadeIn(live), run_time=0.6)
            t.wait_until("Slide c along")
            self.play(c.animate.set_value(20), run_time=t.until("To choose c") * 0.5)
            self.play(c.animate.set_value(30), run_time=t.until("To choose c") * 0.9)
            t.wait_until("Three rules")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.6)
            for frag, r in zip(["Add the squared", "Add the absolute", "Look only"], (1, 2, 3)):
                t.wait_until(frag)
                self.play(FadeIn(VGroup(*tab.cells[r]), shift=RIGHT * 0.1), run_time=0.6)

    def squared_loss(self):
        self.slide("squared-loss", "Squared loss is a parabola, lowest at x̄",
                   book_section="s-centres-as-the-minimisers-of-a-loss")
        ax = kit.axes([10, 60, 5], [0, 12, 2], width=6.4, height=4.0, x_numbers=[10, 20, 30, 40, 50, 60],
                      y_numbers=[0, 4, 8, 12], x_label="c", y_label=r"\sum_i (x_i - c)^2\ \ (\text{thousands})")
        d = kit.Derivation([
            r"\sum_i (x_i - c)^2",
            r"&= \sum_i (x_i - \bar x)^2 + n(\bar x - c)^2",
            r"&= 2554 + 10\,(30 - c)^2",
        ], size=th.SIZE_MATH_SMALL)
        cap = kit.prose(r"The cross term vanishes because the deviations from $\bar x$ sum to zero. "
                        r"The second term is the price of missing $\bar x$.", size=th.SIZE_SMALL, width=5.4)
        side = VGroup(d, cap).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.7)
        self.place(group)
        curve = ax.plot(lambda v: sq_loss(v) / 1000, x_range=[10, 60, 0.25], color=self.color,
                        stroke_width=th.STROKE_CURVE)
        c = ValueTracker(52.0)
        mover = always_redraw(lambda: Dot(ax.c2p(c.get_value(), sq_loss(c.get_value()) / 1000), radius=0.08,
                                          color=th.ORANGE))
        floor = DashedLine(ax.c2p(10, 2.554), ax.c2p(60, 2.554), color=th.INK_4, stroke_width=th.STROKE_HAIRLINE)
        ftag = kit.math_label("2554", color=th.INK_3).next_to(ax.c2p(60, 2.554), UP, buff=0.08).shift(LEFT * 0.3)
        low = kit.vline(ax, 30, 2.554, color=self.color)
        ltag = kit.math_label(r"\bar x = 30", color=self.color).next_to(ax.c2p(30, 0), UP, buff=0.12)
        ltag.shift(RIGHT * 0.55)
        with self.narrate(
            "Take squared loss first. "
            "As a function of c, the total squared miss is a parabola. "
            "Expand each miss around x̄, and the cross term disappears, because the deviations from the mean "
            "add to zero. "
            "What is left is a fixed part, the sum of squares around x̄, plus n times the squared distance from "
            "c to x̄. "
            "For the deliveries that is 2554, plus ten times 30 minus c, squared. "
            "The second term is zero only at c equal to x̄, so the mean is the unique minimiser. "
            "This is the same identity the undergraduate lecture used for the n − 1 result, with c in place of μ."
        ) as t:
            self.play(Create(ax), Create(curve), run_time=1.2)
            t.wait_until("Expand each miss")
            self.play(d.show(0), FadeIn(mover), run_time=0.8)
            self.play(d.show(1), run_time=0.8)
            t.wait_until("What is left")
            self.play(Create(floor), FadeIn(ftag), FadeIn(cap), run_time=0.8)
            t.wait_until("For the deliveries")
            self.play(d.show(2), run_time=0.8)
            t.wait_until("The second term")
            self.play(c.animate.set_value(30), run_time=1.6)
            self.play(Create(low), FadeIn(ltag), run_time=0.6)

    def absolute_loss(self):
        self.slide("absolute-loss", "Absolute loss bends at every data point",
                   book_section="s-centres-as-the-minimisers-of-a-loss")
        ax = kit.axes([10, 80, 10], [0, 500, 100], width=6.8, height=4.0,
                      x_numbers=[10, 20, 30, 40, 50, 60, 70, 80], y_numbers=[0, 100, 200, 300, 400, 500],
                      x_label="c", y_label=r"\sum_i |x_i - c|")
        slope_f = kit.formula(r"\text{slope} = \#\{x_i < c\} - \#\{x_i > c\}", size=th.SIZE_MATH_SMALL)
        cap = kit.prose(r"Moving $c$ right adds distance to every point on its left and removes it from every "
                        r"point on its right. The slope climbs from $-10$ to $+10$, and the lowest point is "
                        r"where it changes sign: the median.", size=th.SIZE_SMALL, width=5.0)
        side = VGroup(slope_f, cap).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        curve = ax.plot(abs_loss, x_range=[10, 80, 0.05], color=self.color, stroke_width=th.STROKE_CURVE)
        marks = VGroup(*[Line(ax.c2p(v, 0), ax.c2p(v, 22), color=th.INK, stroke_width=3) for v in ORDERS])
        c = ValueTracker(12.0)

        def live():
            cv = c.get_value()
            left, right = int((ORDERS < cv).sum()), int((ORDERS > cv).sum())
            dot = Dot(ax.c2p(cv, abs_loss(cv)), radius=0.08, color=th.ORANGE)
            lab = kit.math_label(rf"{left} - {right} = {left - right:+d}", color=th.ORANGE)
            lab.move_to(ax.c2p(30, 460), aligned_edge=LEFT)
            return VGroup(dot, lab)

        mover = always_redraw(live)
        with self.narrate(
            "Next, absolute loss. "
            "The total absolute miss is made of straight pieces, with a bend at every data point. "
            "Its slope has a simple meaning. "
            "Move c a little to the right, and it gets further from every point on its left and closer to every "
            "point on its right. "
            "So the slope is the number of points to the left, minus the number to the right. "
            "Far to the left, all ten points are on the right, and the slope is minus 10. "
            "As c crosses each data point, the slope goes up by 2. "
            "It reaches zero in the middle of the data, and that is where the curve is lowest. "
            "Half the points on each side: that is the median."
        ) as t:
            self.play(Create(ax), FadeIn(marks), run_time=1.0)
            self.play(Create(curve), run_time=1.0)
            t.wait_until("Its slope")
            self.play(FadeIn(slope_f), FadeIn(mover), run_time=0.7)
            t.wait_until("So the slope")
            self.play(FadeIn(cap), run_time=0.6)
            t.wait_until("As c crosses")
            self.play(c.animate.set_value(70), run_time=t.until("It reaches zero") - 0.2, rate_func=linear)
            t.wait_until("It reaches zero")
            self.play(c.animate.set_value(25), run_time=1.6)

    def flat_bottom(self):
        self.slide("flat-bottom", "With ten points, the bottom is flat",
                   book_section="s-centres-as-the-minimisers-of-a-loss")
        ax = kit.axes([20, 30, 1], [90, 112, 5], width=7.0, height=4.0, x_numbers=list(range(20, 31, 2)),
                      y_numbers=[90, 95, 100, 105, 110], x_label="c", y_label=r"\sum_i |x_i - c|")
        cap = kit.bullets(
            [
                r"Left of 24: slope $4 - 6 = -2$.",
                r"Between 24 and 26: slope $5 - 5 = 0$.",
                r"Right of 26: slope $6 - 4 = +2$.",
                r"Every $c$ in $[24, 26]$ minimises; the convention takes the midpoint, $25$.",
            ],
            size=th.SIZE_SMALL, width=5.0, marker_color=self.color,
        )
        group = VGroup(ax, cap).arrange(RIGHT, buff=0.6)
        self.place(group)
        curve = ax.plot(abs_loss, x_range=[20, 30, 0.02], color=self.color, stroke_width=th.STROKE_CURVE)
        flat = Line(ax.c2p(24, 94), ax.c2p(26, 94), color=th.ORANGE, stroke_width=9)
        mid = Dot(ax.c2p(25, 94), radius=0.09, color=th.INK)
        mtag = kit.math_label("25", color=th.INK).next_to(mid, DOWN, buff=0.15)
        with self.narrate(
            "Zoom in on the bottom, and something new appears. "
            "Ten is an even number, so there is no single middle point. "
            "To the left of 24, four points are on the left and six on the right, so the slope is minus 2. "
            "Between 24 and 26, five points sit on each side, and the slope is exactly zero. "
            "To the right of 26, the slope is plus 2. "
            "So every c from 24 to 26 is equally good: absolute loss has a whole interval of minimisers. "
            "Averaging the two middle values, which gives 25, is a convention that picks the midpoint of that "
            "interval. "
            "With an odd number of points, the flat piece shrinks to a single point, and the median is unique."
        ) as t:
            self.play(Create(ax), Create(curve), run_time=1.2)
            for i, frag in enumerate(["To the left of 24", "Between 24 and 26", "To the right of 26"]):
                t.wait_until(frag)
                anims = [FadeIn(cap[i], shift=RIGHT * 0.1)]
                if i == 1:
                    anims.append(Create(flat))
                self.play(*anims, run_time=0.6)
            t.wait_until("Averaging the two")
            self.play(FadeIn(cap[3], shift=RIGHT * 0.1), FadeIn(mid), FadeIn(mtag), run_time=0.7)

    def worst_miss(self):
        self.slide("worst-miss", "The worst-miss loss picks the midrange",
                   book_section="s-centres-as-the-minimisers-of-a-loss")
        ax = kit.axes([10, 80, 10], [0, 70, 10], width=6.8, height=4.0,
                      x_numbers=[10, 20, 30, 40, 50, 60, 70, 80], y_numbers=[0, 20, 40, 60],
                      x_label="c", y_label=r"\max_i |x_i - c|")
        f = kit.formula(r"\max(c - 17,\ 74 - c)", size=th.SIZE_MATH_SMALL)
        g = kit.formula(r"c = \tfrac{17 + 74}{2} = 45.5", size=th.SIZE_MATH_SMALL)
        cap = kit.prose(r"Only the two extremes matter. The midrange ignores the eight values in between, "
                        r"so it is even more fragile than the mean.", size=th.SIZE_SMALL, width=5.0)
        side = VGroup(f, g, cap).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        curve = ax.plot(max_loss, x_range=[10, 80, 0.05], color=self.color, stroke_width=th.STROKE_CURVE)
        marks = VGroup(*[Line(ax.c2p(v, 0), ax.c2p(v, 3), color=th.INK_4, stroke_width=3) for v in ORDERS[1:-1]])
        ends = VGroup(*[Line(ax.c2p(v, 0), ax.c2p(v, 3), color=th.INK, stroke_width=4) for v in (17, 74)])
        low = kit.vline(ax, MID, max_loss(MID), color=th.ORANGE)
        ltag = kit.math_label("28.5", color=th.ORANGE).next_to(ax.c2p(MID, max_loss(MID)), DOWN, buff=0.25)
        ltag.shift(RIGHT * 0.45)
        with self.narrate(
            "The third loss looks only at the worst single miss. "
            "For any c, the worst miss is to one of the two extremes, 17 or 74. "
            "So the loss is the larger of c minus 17 and 74 minus c, a V shape. "
            "Its lowest point is halfway between the extremes, at 45.5 minutes, where the worst miss is 28.5. "
            "That centre is the midrange. "
            "It depends on two values only, and ignores the eight in between. "
            "Line up the three losses and a pattern appears. "
            "Absolute loss, squared loss, and the worst miss give more and more weight to the far points, and "
            "robustness falls in the same order."
        ) as t:
            self.play(Create(ax), FadeIn(marks), FadeIn(ends), run_time=1.0)
            t.wait_until("So the loss")
            self.play(Create(curve), FadeIn(f), run_time=1.0)
            t.wait_until("Its lowest point")
            self.play(Create(low), FadeIn(ltag), FadeIn(g), run_time=0.8)
            t.wait_until("It depends on two")
            self.play(FadeIn(cap), Indicate(ends, color=th.BAD), run_time=0.8)

    def drag_outlier(self):
        self.slide("drag-outlier", "Drag the slow order, watch three centres",
                   book_section="s-centres-as-the-minimisers-of-a-loss")
        ax = numline(10, 160, 10, list(range(20, 161, 20)), width=11.6, height=3.2, x_label=r"\text{minutes}")
        foot = kit.prose(r"The median does not move, the mean moves by a tenth of the shift, and the midrange "
                         r"by half of it.", size=th.SIZE_SMALL, width=None)
        group = VGroup(ax, foot).arrange(DOWN, buff=0.55)
        self.place(group)
        fixed = dots(ax, ORDERS[:-1], color=th.INK)
        v = ValueTracker(74.0)

        def live():
            x = ORDERS.copy()
            x[-1] = v.get_value()
            out = VGroup(Dot(ax.c2p(x[-1], 0) + UP * 0.115, radius=0.085, color=th.BAD, stroke_width=0))
            spec = [(float(np.median(x)), th.GOOD, "median", 0.92), (float(x.mean()), th.BAD, "mean", 0.72),
                    ((x.min() + x.max()) / 2, th.ORANGE, "midrange", 0.52)]
            for val, col, name, h in spec:
                out.add(DashedLine(ax.c2p(val, 0.05), ax.c2p(val, h), color=col, stroke_width=th.STROKE_AXIS))
                out.add(kit.math_label(rf"\text{{{name} }} {val:.1f}", color=col).next_to(ax.c2p(val, h), RIGHT,
                                                                                         buff=0.08))
            return out

        mover = always_redraw(live)
        with self.narrate(
            "Watch the three centres react to one bad value. "
            "Start with the deliveries as they are: median 25, mean 30, midrange 45.5. "
            "Drag the slowest order out from 74 minutes to 150. "
            "The median does not move at all, because the slow order stays above the middle. "
            "The mean moves by a tenth of the shift, to 37.6, because each point carries a weight of one tenth. "
            "The midrange moves by half the shift, to 83.5."
        ) as t:
            self.play(Create(ax), FadeIn(fixed), FadeIn(mover), run_time=1.0)
            t.wait_until("Drag the slowest")
            self.play(v.animate.set_value(150), run_time=3.0)
            t.wait_until("The median does not")
            self.play(FadeIn(foot), run_time=0.6)

    def recipe_elsewhere(self):
        self.slide("recipe-elsewhere", "The same recipe, in other places",
                   book_section="s-centres-as-the-minimisers-of-a-loss")
        ax = kit.axes([-3, 3, 1], [0, 4.5, 1], width=5.6, height=3.8, x_numbers=[-3, -2, -1, 0, 1, 2, 3],
                      x_label="u", y_label="L(u)")
        items = kit.bullets(
            [
                r"\textbf{Fitting a line} (chapter 4): squared loss, with a line in place of $c$.",
                r"\textbf{Huber's loss} (postgraduate lecture): squared near zero, absolute in the tails.",
                r"The loss is a choice: decide how much a far point should count, then minimise.",
            ],
            size=th.SIZE_SMALL, width=6.0, marker_color=self.color,
        )
        leg = kit.legend([(r"u^2/2", th.BAD), (r"|u|", th.GOOD), (r"\text{Huber}", self.color)])
        side = VGroup(leg, items).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        sq = ax.plot(lambda u: u * u / 2, x_range=[-3, 3, 0.02], color=th.BAD, stroke_width=th.STROKE_CURVE)
        ab = ax.plot(lambda u: abs(u), x_range=[-3, 3, 0.02], color=th.GOOD, stroke_width=th.STROKE_CURVE)
        hub = ax.plot(lambda u: u * u / 2 if abs(u) <= 1 else abs(u) - 0.5, x_range=[-3, 3, 0.02],
                      color=self.color, stroke_width=th.STROKE_CURVE + 1)
        with self.narrate(
            "This recipe, choose a loss and then minimise it, runs through the rest of statistics. "
            "In chapter 4, least squares is squared loss with a line in place of the constant c. "
            "In the postgraduate lecture, Huber's loss is squared near zero and absolute in the tails, so it "
            "sits between the mean and the median. "
            "If that is new, its slide on M-estimators shows how the tuning constant trades one for the other. "
            "The point to keep is that a centre is a choice. "
            "You decide how much a far point should count, and the loss does the rest."
        ) as t:
            self.play(Create(ax), Create(sq), Create(ab), run_time=1.2)
            t.wait_until("In chapter 4")
            self.play(FadeIn(items[0], shift=RIGHT * 0.1), run_time=0.6)
            t.wait_until("In the postgraduate lecture")
            self.play(Create(hub), FadeIn(leg), FadeIn(items[1], shift=RIGHT * 0.1), run_time=1.0)
            t.wait_until("The point to keep")
            self.play(FadeIn(items[2], shift=RIGHT * 0.1), run_time=0.6)

    # Chebyshev -------------------------------------------------------------------

    def markov(self):
        self.slide("markov", "Markov's inequality in one picture",
                   book_section="s-chebyshev-s-inequality-proved-and-made-sharp")
        ax = kit.axes([0, 6, 1], [0, 6, 1], width=5.2, height=4.0, x_numbers=[0, 1, 2, 3, 4, 5, 6],
                      y_numbers=[0, 3, 6], x_label="y")
        d = kit.Derivation([
            r"Y &\ge a\,\mathbf{1}\{Y \ge a\}",
            r"\mathbb{E}[Y] &\ge a\,P(Y \ge a)",
            r"P(Y \ge a) &\le \frac{\mathbb{E}[Y]}{a}",
        ], size=th.SIZE_MATH_SMALL)
        cond = note(r"for $Y \ge 0$ and $a > 0$")
        side = VGroup(d, cond).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.9)
        self.place(group)
        diag = ax.plot(lambda y: y, x_range=[0, 6, 0.1], color=self.color, stroke_width=th.STROKE_CURVE)
        step_lo = Line(ax.c2p(0, 0), ax.c2p(3, 0), color=th.ORANGE, stroke_width=6)
        step_hi = Line(ax.c2p(3, 3), ax.c2p(6, 3), color=th.ORANGE, stroke_width=6)
        jump = Dot(ax.c2p(3, 3), radius=0.08, color=th.ORANGE)
        t1 = kit.math_label("y", color=self.color).next_to(ax.c2p(5.4, 5.4), LEFT, buff=0.15)
        t2 = kit.math_label(r"a\,\mathbf{1}\{y \ge a\},\ a = 3", color=th.ORANGE).next_to(ax.c2p(4.5, 3), DOWN,
                                                                                          buff=0.2)
        with self.narrate(
            "Chebyshev's bound rests on a simpler one, Markov's inequality. "
            "Take a quantity Y that is never negative, and a threshold a. "
            "The blue line is y itself. "
            "The orange step is zero below a, and jumps to a at a. "
            "The line is never below the step, anywhere. "
            "Take expectations of both sides: the expected value of Y is at least a times the probability that Y "
            "reaches a. "
            "Divide by a, and you have Markov's inequality."
        ) as t:
            self.play(Create(ax), run_time=0.8)
            t.wait_until("The blue line")
            self.play(Create(diag), FadeIn(t1), run_time=0.8)
            t.wait_until("The orange step")
            self.play(Create(step_lo), Create(step_hi), FadeIn(jump), FadeIn(t2), run_time=0.9)
            t.wait_until("The line is never")
            self.play(d.show(0), FadeIn(cond), run_time=0.7)
            t.wait_until("Take expectations")
            self.play(d.show(1), run_time=0.8)
            t.wait_until("Divide by a")
            self.play(d.show(2), run_time=0.8)

    def chebyshev_proof(self):
        self.slide("chebyshev-proof", "Chebyshev is Markov applied to a square",
                   book_section="s-chebyshev-s-inequality-proved-and-made-sharp")
        d = kit.Derivation([
            r"P(|X - \mu| \ge k\sigma) &= P\big((X - \mu)^2 \ge k^2\sigma^2\big)",
            r"&\le \frac{\mathbb{E}[(X - \mu)^2]}{k^2\sigma^2}",
            r"&= \frac{1}{k^2}",
        ], size=th.SIZE_MATH)
        box = kit.callout("note", r"The only fact used about $X$ is that its variance is finite. That is why the "
                          r"bound covers every distribution, and why it is loose for most of them.",
                          self.tier, width=10.5, size=th.SIZE_SMALL)
        col = VGroup(d, box).arrange(DOWN, buff=0.7)
        self.place(col)
        with self.narrate(
            "With Markov in hand, Chebyshev's inequality takes two lines. "
            "Being at least k standard deviations from the mean is the same event as the squared deviation "
            "reaching k squared σ squared. "
            "The squared deviation is never negative, so Markov applies with a equal to k squared σ squared. "
            "The expected squared deviation is σ squared, so it cancels, and the bound is 1 over k squared. "
            "The proof never asks what shape the distribution has. "
            "It needs only a finite variance, which is its strength, and also the reason it is loose."
        ) as t:
            t.wait_until("Being at least")
            self.play(d.show(0), run_time=0.9)
            t.wait_until("The squared deviation is never")
            self.play(d.show(1), run_time=0.9)
            t.wait_until("The expected squared")
            self.play(d.show(2), run_time=0.8)
            t.wait_until("The proof never")
            self.play(FadeIn(box, shift=UP * 0.1), run_time=0.7)

    def sharp_case(self):
        self.slide("sharp-case", "No better bound covers every distribution",
                   book_section="s-chebyshev-s-inequality-proved-and-made-sharp")
        ax = kit.axes([-3, 3, 1], [0, 0.85, 0.25], width=6.4, height=3.8, x_numbers=[-3, -2, -1, 0, 1, 2, 3],
                      show_y_axis=False, x_label="x")
        rows = VGroup(
            kit.formula(r"P(X = \pm 2) = \tfrac18,\quad P(X = 0) = \tfrac34", size=th.SIZE_MATH_SMALL),
            kit.formula(r"\mu = 0,\quad \sigma^2 = 2 \cdot 4 \cdot \tfrac18 = 1", size=th.SIZE_MATH_SMALL),
            kit.formula(r"P(|X| \ge 2\sigma) = \tfrac14 = \tfrac{1}{k^2}", size=th.SIZE_MATH_SMALL),
        ).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        group = VGroup(ax, rows).arrange(RIGHT, buff=0.7)
        self.place(group)
        bars = VGroup()
        for x, p in ((-2, 0.125), (0, 0.75), (2, 0.125)):
            p0, p1 = ax.c2p(x - 0.2, 0), ax.c2p(x + 0.2, p)
            r = Rectangle(width=p1[0] - p0[0], height=p1[1] - p0[1], color=self.color, fill_opacity=0.5,
                          stroke_width=2).move_to((p0 + p1) / 2)
            bars.add(r)
        btags = VGroup(*[kit.math_label(s, color=self.color).next_to(b, UP, buff=0.1)
                         for s, b in zip((r"\tfrac18", r"\tfrac34", r"\tfrac18"), bars)])
        lines = VGroup(*[DashedLine(ax.c2p(x, 0.25), ax.c2p(x, 0.6), color=th.BAD, stroke_width=th.STROKE_AXIS)
                         for x in (-2, 2)])
        tags = VGroup(*[kit.math_label(s, color=th.BAD).next_to(ax.c2p(x, 0.6), UP, buff=0.08)
                        for x, s in ((-2, r"-2\sigma"), (2, r"+2\sigma"))])
        with self.narrate(
            "Can the bound be tightened without extra assumptions? "
            "No, and one small distribution shows it. "
            "Put probability one eighth at minus 2 and at plus 2, and the remaining three quarters at zero. "
            "Its mean is zero, and its variance is 2 times 4 times one eighth, which is exactly 1. "
            "So two standard deviations is a distance of 2, and the chance of being that far out is one quarter. "
            "That is 1 over k squared with k equal to 2: Chebyshev's bound, achieved exactly. "
            "The same construction works for any k above 1, so the looseness you see with bell-shaped data is "
            "the price of covering this distribution too."
        ) as t:
            self.play(Create(ax), run_time=0.8)
            t.wait_until("Put probability")
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.2), FadeIn(rows[0]), FadeIn(btags),
                      run_time=1.0)
            t.wait_until("Its mean is zero")
            self.play(FadeIn(rows[1]), run_time=0.6)
            t.wait_until("So two standard")
            self.play(Create(lines), FadeIn(tags), run_time=0.7)
            t.wait_until("That is 1 over")
            self.play(FadeIn(rows[2]), Indicate(VGroup(bars[0], bars[2]), color=th.BAD), run_time=0.9)

    def how_loose(self):
        self.slide("how-loose", "How loose the bound is in practice",
                   book_section="s-chebyshev-s-inequality-proved-and-made-sharp")
        rows = []
        for k in (2, 3):
            rows.append([
                rf"$k = {k}$", f"{1 / k**2:.3f}", f"{2 * stats.norm.sf(k):.4f}", f"{np.exp(-(1 + k)):.4f}", "0",
            ])
        tab = kit.table(rows, header=["", "Chebyshev", "Normal", "Exponential", "Uniform"],
                        align=["l", "r", "r", "r", "r"], size=th.SIZE_BODY, col_gap=0.9)
        cap = kit.prose(r"$P(|X - \mu| \ge k\sigma)$ for three shapes. A uniform never gets further than "
                        r"$\sqrt{3}\,\sigma \approx 1.73\sigma$ from its mean.", size=th.SIZE_SMALL, color=th.INK_3, width=None)
        col = VGroup(cap, tab).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "Here is how loose the bound is for some familiar shapes. "
            "At two standard deviations, Chebyshev allows a quarter of the distribution. "
            "A normal puts only about 4.6 per cent there. "
            "An exponential, which is strongly skewed, puts about 5 per cent there. "
            "A uniform puts nothing at all there, because it never gets more than about 1.73 standard deviations "
            "from its centre. "
            "At three standard deviations, Chebyshev allows 11 per cent, and the normal has under 0.3 per cent. "
            "So use Chebyshev when you know nothing about the shape, and expect it to be pessimistic when you do."
        ) as t:
            self.play(FadeIn(cap), FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.8)
            t.wait_until("At two standard")
            self.play(FadeIn(VGroup(*tab.cells[1][:2])), run_time=0.5)
            t.wait_until("A normal puts")
            self.play(FadeIn(tab.cells[1][2]), run_time=0.4)
            t.wait_until("An exponential")
            self.play(FadeIn(tab.cells[1][3]), run_time=0.4)
            t.wait_until("A uniform puts")
            self.play(FadeIn(tab.cells[1][4]), run_time=0.4)
            t.wait_until("At three standard")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.7)

    def any_dataset(self):
        self.slide("any-dataset", "No list of numbers escapes it either",
                   book_section="s-chebyshev-s-inequality-proved-and-made-sharp")
        ax = numline(-10, 80, 5, list(range(-10, 81, 10)), width=11.0, height=1.8, x_label=r"\text{minutes}")
        d = kit.Derivation([
            r"n s_n^2 = \sum_i (x_i - \bar x)^2 &\ge m\,k^2 s_n^2",
            r"\frac{m}{n} &\le \frac{1}{k^2}",
        ], size=th.SIZE_MATH_SMALL)
        cap = note(r"$s_n$ divides by $n$; $m$ counts the points at least $k s_n$ from $\bar x$.")
        side = VGroup(d, cap).arrange(DOWN, buff=0.35)
        group = VGroup(ax, side).arrange(DOWN, buff=0.6)
        self.place(group)
        lo, hi = MEAN - 2 * SN, MEAN + 2 * SN
        band = Polygon(ax.c2p(lo, 0.05), ax.c2p(hi, 0.05), ax.c2p(hi, 0.85), ax.c2p(lo, 0.85), stroke_width=0,
                       fill_color=th.tint(self.color, 0.25), fill_opacity=1)
        band.set_z_index(-1)
        btag = kit.math_label(rf"\bar x \pm 2 s_n:\ {lo:.1f} \text{{ to }} {hi:.1f}", color=self.color)
        btag.next_to(ax.c2p((lo + hi) / 2, 0.85), UP, buff=0.08)
        pts = dots(ax, ORDERS[:-1], color=th.INK)
        out = dots(ax, ORDERS[-1:], color=th.BAD)
        with self.narrate(
            "The same argument works on a plain list of numbers, with no randomness at all. "
            "Use the standard deviation that divides by n, and count the points that sit at least k of them from "
            "the mean. "
            "Each such point contributes at least k squared s n squared to the sum of squares, and the whole sum "
            "is n s n squared. "
            "So the fraction of such points is at most 1 over k squared. "
            "No dataset has more than a quarter of its values two standard deviations from its mean. "
            "For the deliveries, the band runs from about minus 2 to 62 minutes, and only the 74 lies outside: "
            "one point in ten."
        ) as t:
            self.play(Create(ax), FadeIn(pts), FadeIn(out), run_time=0.9)
            t.wait_until("Each such point")
            self.play(d.show(0), FadeIn(cap), run_time=0.8)
            t.wait_until("So the fraction")
            self.play(d.show(1), run_time=0.7)
            t.wait_until("For the deliveries")
            self.play(FadeIn(band), FadeIn(btag), Indicate(out, color=th.BAD, scale_factor=1.5), run_time=1.0)

    def samuelson(self):
        self.slide("samuelson", "Samuelson: how far one point can sit",
                   book_section="s-chebyshev-s-inequality-proved-and-made-sharp")
        d = kit.Derivation([
            r"d_j &= -\textstyle\sum_{i \ne j} d_i",
            r"d_j^2 &\le (n - 1)\textstyle\sum_{i \ne j} d_i^2",
            r"&= (n - 1)\,(n s_n^2 - d_j^2)",
            r"|x_j - \bar x| &\le \sqrt{n - 1}\; s_n",
        ], size=th.SIZE_MATH)
        why = VGroup(
            note(r"deviations $d_i = x_i - \bar x$ sum to zero"),
            note(r"Cauchy--Schwarz on $n - 1$ terms"),
            note(r"the sum of all $d_i^2$ is $n s_n^2$"),
            note(r"rearrange", color=self.color),
        )
        for w, line in zip(why, d.lines):
            w.next_to(line, RIGHT, buff=0.6)
            w.align_to(d.lines[0].get_right() + RIGHT * 4.6, LEFT)
        group = VGroup(d, why)
        self.place(group)
        with self.narrate(
            "Chebyshev limits how many points can be far out. "
            "A neat result called Samuelson's inequality limits how far any single point can be. "
            "Write d for the deviations from the mean. "
            "They sum to zero, so any one deviation is minus the sum of the other n − 1. "
            "The Cauchy–Schwarz inequality says the square of a sum of n − 1 terms is at most n − 1 times the "
            "sum of their squares. "
            "The sum of all the squared deviations is n s n squared, so the other squares add up to that, minus "
            "this one. "
            "Rearrange, and no point can sit more than root n − 1 standard deviations from the mean. "
            "Equality holds when all the other points are equal to each other."
        ) as t:
            for i, frag in enumerate(["They sum to zero", "The Cauchy–Schwarz", "The sum of all", "Rearrange"]):
                t.wait_until(frag)
                self.play(d.show(i), FadeIn(why[i]), run_time=0.8)

    def samuelson_orders(self):
        self.slide("samuelson-orders", "The slow order is near the limit",
                   book_section="s-chebyshev-s-inequality-proved-and-made-sharp")
        ax = numline(10, 90, 5, list(range(10, 91, 10)), width=11.0, height=2.2, x_label=r"\text{minutes}")
        row = VGroup(
            kit.formula(rf"\sqrt{{9}}\times {f2(SN)} = {f1(SAM)}", size=th.SIZE_MATH_SMALL),
            kit.formula(rf"74 - 30 = 44 = {100 * 44 / SAM:.0f}\%\text{{ of the limit}}", size=th.SIZE_MATH_SMALL),
        ).arrange(RIGHT, buff=1.2)
        group = VGroup(ax, row).arrange(DOWN, buff=0.7)
        self.place(group)
        pts = dots(ax, ORDERS[:-1], color=th.INK)
        out = dots(ax, ORDERS[-1:], color=th.BAD)
        y = 0.7
        reach = Line(ax.c2p(MEAN, y), ax.c2p(MEAN + SAM, y), color=self.color, stroke_width=4)
        ends = VGroup(*[Line(ax.c2p(v, y - 0.08), ax.c2p(v, y + 0.08), color=self.color, stroke_width=4)
                        for v in (MEAN, MEAN + SAM)])
        rtag = kit.math_label(rf"\sqrt{{n-1}}\,s_n = {f1(SAM)}", color=self.color).next_to(reach, UP, buff=0.1)
        y2 = 0.4
        gap = Line(ax.c2p(MEAN, y2), ax.c2p(74, y2), color=th.BAD, stroke_width=4)
        gtag = kit.math_label("44", color=th.BAD).next_to(gap, DOWN, buff=0.08)
        with self.narrate(
            "Apply it to the deliveries. "
            "Here n is 10 and the standard deviation dividing by n is about 16, so no order can sit more than "
            "3 times that, about 47.9 minutes, from the mean. "
            "The slow order sits 44 minutes from the mean of 30. "
            "That is 92 per cent of the furthest any one of ten values could possibly be. "
            "In other words, the 74 is about as extreme as a sample of ten allows, even though its z-score looked "
            "modest."
        ) as t:
            self.play(Create(ax), FadeIn(pts), FadeIn(out), run_time=0.9)
            t.wait_until("Here n is 10")
            self.play(Create(reach), FadeIn(ends), FadeIn(rtag), FadeIn(row[0]), run_time=1.0)
            t.wait_until("The slow order sits")
            self.play(Create(gap), FadeIn(gtag), run_time=0.8)
            t.wait_until("That is 92")
            self.play(FadeIn(row[1]), run_time=0.6)

    def three_sigma(self):
        self.slide("three-sigma", "A three-sigma rule cannot fire at n = 10",
                   book_section="s-chebyshev-s-inequality-proved-and-made-sharp")
        ax = kit.axes([2, 30, 2], [0, 5, 1], width=6.6, height=4.0, x_numbers=[2, 6, 10, 14, 18, 22, 26, 30],
                      y_numbers=[0, 1, 2, 3, 4, 5], x_label="n", y_label=r"\text{largest possible } |z|")
        f = kit.formula(r"|z_j| = \frac{|x_j - \bar x|}{S} \le \frac{n - 1}{\sqrt{n}}", size=th.SIZE_MATH_SMALL)
        cap = kit.bullets(
            [
                rf"$n = 10$: at most ${ZMAX:.2f}$.",
                r"$n = 11$: the first time the bound passes 3.",
                r"In a small sample, the outlier inflates the $S$ that should detect it.",
            ],
            size=th.SIZE_SMALL, width=5.0, marker_color=self.color,
        )
        side = VGroup(f, cap).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        curve = ax.plot(lambda m: (m - 1) / np.sqrt(m), x_range=[2, 30, 0.1], color=self.color,
                        stroke_width=th.STROKE_CURVE)
        three = DashedLine(ax.c2p(2, 3), ax.c2p(30, 3), color=th.BAD, stroke_width=th.STROKE_AXIS)
        ttag = kit.math_label(r"|z| = 3", color=th.BAD).next_to(ax.c2p(30, 3), UP, buff=0.08).shift(LEFT * 0.4)
        p10 = Dot(ax.c2p(10, ZMAX), radius=0.08, color=th.INK)
        z74 = Dot(ax.c2p(10, Z74), radius=0.08, color=th.ORANGE)
        ztag = kit.math_label(rf"z_{{74}} = {f2(Z74)}", color=th.ORANGE).next_to(z74, DR, buff=0.08)
        with self.narrate(
            "Samuelson's bound has a practical sting. "
            "Rewrite it with S, the standard deviation that divides by n − 1, and it caps every z-score at n − 1 "
            "over root n. "
            "Plot that cap against the sample size. "
            "At n equal to 10, no z-score can exceed 2.85, however extreme the value. "
            "The cap first passes 3 at n equal to 11. "
            "So a rule that flags values beyond three standard deviations can never fire on ten deliveries. "
            "The slow order's z-score of 2.61 is close to the cap, which is the most it could have been. "
            "In a small sample, the outlier inflates the very standard deviation that is supposed to detect it."
        ) as t:
            self.play(Create(ax), FadeIn(f), run_time=1.0)
            t.wait_until("Plot that cap")
            self.play(Create(curve), Create(three), FadeIn(ttag), run_time=1.2)
            t.wait_until("At n equal to 10")
            self.play(FadeIn(p10, scale=0.5), FadeIn(cap[0]), run_time=0.6)
            t.wait_until("The cap first")
            self.play(FadeIn(cap[1]), run_time=0.5)
            t.wait_until("The slow order's")
            self.play(FadeIn(z74, scale=0.5), FadeIn(ztag), run_time=0.6)
            t.wait_until("In a small sample")
            self.play(FadeIn(cap[2]), run_time=0.5)

    def masking(self):
        self.slide("masking", "The slow order hides itself",
                   book_section="s-chebyshev-s-inequality-proved-and-made-sharp")

        def row(values, centre, sd, label_tex, color):
            ax = numline(-25, 85, 5, list(range(-20, 81, 20)), width=10.0, height=1.3)
            lo, hi = centre - 3 * sd, centre + 3 * sd
            head = kit.prose(label_tex, size=th.SIZE_SMALL, width=None)
            g = VGroup(head, ax).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
            return g, ax, (lo, hi), values, color

        top, ax1, b1, _, _ = row(ORDERS, MEAN, S, rf"All ten: $\bar x = 30$, $S = {f1(S)}$, "
                                 rf"$z_{{74}} = {f2(Z74)}$", self.color)
        bot, ax2, b2, _, _ = row(REST, REST_MEAN, REST_S, rf"The other nine: $\bar x = {f1(REST_MEAN)}$, "
                                 rf"$S = {f1(REST_S)}$, $z_{{74}} = {f2(Z74_REST)}$", th.ORANGE)
        foot = kit.prose(rf"The quartiles hardly notice the 74, so the fence at {FENCE['linear']:.1f} flags it.",
                         size=th.SIZE_SMALL, color=th.INK_3, width=None)
        col = VGroup(top, bot, foot).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        self.place(col)

        def band(ax, lo, hi, color):
            r = Polygon(ax.c2p(lo, 0.05), ax.c2p(hi, 0.05), ax.c2p(hi, 0.8), ax.c2p(lo, 0.8), stroke_width=0,
                        fill_color=th.tint(color, 0.25), fill_opacity=1)
            r.set_z_index(-1)
            return r

        band1, band2 = band(ax1, *b1, self.color), band(ax2, *b2, th.ORANGE)
        p1 = VGroup(dots(ax1, ORDERS[:-1], radius=0.07), dots(ax1, [74], color=th.BAD, radius=0.07))
        p2 = VGroup(dots(ax2, REST, radius=0.07), dots(ax2, [74], color=th.BAD, radius=0.07))
        with self.narrate(
            "Here is the masking effect in a picture. "
            "With all ten values, the mean is 30 and S is about 16.8, so three standard deviations reach past "
            "80 minutes, and the 74 sits comfortably inside. "
            "Measure the 74 against the other nine instead. "
            "Their mean is about 25 and their standard deviation is about 7.1. "
            "Against them, the 74 has a z-score near 6.9, far outside the band. "
            "The slow order was hiding behind the spread it created. "
            "The quartile fence does better, because the quartiles hardly move when one value becomes extreme."
        ) as t:
            self.play(FadeIn(top), FadeIn(p1), run_time=0.8)
            t.wait_until("With all ten")
            self.play(FadeIn(band1), run_time=0.7)
            t.wait_until("Measure the 74")
            self.play(FadeIn(bot), FadeIn(p2), run_time=0.8)
            t.wait_until("Against them")
            self.play(FadeIn(band2), Indicate(p2[1], color=th.BAD, scale_factor=1.6), run_time=0.9)
            t.wait_until("The quartile fence")
            self.play(FadeIn(foot), run_time=0.6)

    # Precision of S^2 ------------------------------------------------------------

    def pairs(self):
        self.slide("pairs", "S² is an average over pairs", book_section="s-how-precise-is-the-sample-variance")
        ax = numline(0, 12, 1, list(range(0, 13, 1)), width=9.0, height=2.6)
        f = kit.formula(r"S^2 = \frac{1}{\binom{n}{2}} \sum_{i<j} \frac{(X_i - X_j)^2}{2}", size=th.SIZE_MATH_SMALL)
        check = kit.formula(r"\frac{2 + 24.5 + 12.5}{3} = 13 = S^2", size=th.SIZE_MATH_SMALL)
        row = VGroup(f, check).arrange(RIGHT, buff=1.0)
        group = VGroup(ax, row).arrange(DOWN, buff=0.6)
        self.place(group)
        pts = dots(ax, [3, 5, 10], color=th.INK, radius=0.1)
        arcs, tags = VGroup(), VGroup()
        for (a, b), val, ang, col in (((3, 5), "2", -1.4, th.ORANGE), ((5, 10), "12.5", -1.0, th.PURPLE),
                                      ((3, 10), "24.5", -2.0, self.color)):
            arc = ArcBetweenPoints(ax.c2p(a, 0.15), ax.c2p(b, 0.15), angle=ang, color=col, stroke_width=3)
            arcs.add(arc)
            tags.add(kit.math_label(val, color=col).next_to(arc.point_from_proportion(0.5), UP, buff=0.08))
        with self.narrate(
            "Theme three asks how precise the sample variance is. "
            "A rewriting makes the question manageable. "
            "Take three numbers, 3, 5, and 10. "
            "For each pair, take half the squared difference: 2 for the first pair, 12.5 for the next, and 24.5 "
            "for the widest. "
            "Their average is 13, which is exactly the sample variance of the three numbers. "
            "This holds for any data: the sample variance is the average, over all pairs, of half the squared "
            "difference. "
            "It needs no mean at all."
        ) as t:
            self.play(Create(ax), FadeIn(pts), run_time=0.8)
            t.wait_until("For each pair")
            self.play(LaggedStart(*[AnimationGroup(Create(a), FadeIn(tg)) for a, tg in zip(arcs, tags)],
                                  lag_ratio=0.5), run_time=2.4)
            t.wait_until("Their average")
            self.play(FadeIn(check), run_time=0.7)
            t.wait_until("This holds for")
            self.play(FadeIn(f), run_time=0.7)

    def pairs_unbiased(self):
        self.slide("pairs-unbiased", "Unbiased in one line", book_section="s-how-precise-is-the-sample-variance")
        d = kit.Derivation([
            r"\mathbb{E}\Big[\tfrac{(X_i - X_j)^2}{2}\Big] &= \tfrac12 \operatorname{Var}(X_i - X_j)",
            r"&= \tfrac12(\sigma^2 + \sigma^2) = \sigma^2",
            r"\mathbb{E}[S^2] &= \text{an average of } \sigma^2\text{'s} = \sigma^2",
        ], size=th.SIZE_MATH)
        box = kit.callout("note", r"Each point is paired with the $n - 1$ others. The $n - 1$ in $S^2$ counts "
                          r"partners, which is another way to see the lost degree of freedom.", self.tier,
                          width=10.5, size=th.SIZE_SMALL)
        col = VGroup(d, box).arrange(DOWN, buff=0.7)
        self.place(col)
        with self.narrate(
            "The pair form makes unbiasedness a one-line fact. "
            "For two different observations, the difference has mean zero, so its expected square is its "
            "variance. "
            "For independent observations, that variance is σ squared plus σ squared. "
            "Halve it, and every pair has expected value σ squared. "
            "The sample variance is an average of such pairs, so its expectation is σ squared too. "
            "And the n − 1 has a new meaning: it is the number of partners each point is paired with."
        ) as t:
            t.wait_until("For two different")
            self.play(d.show(0), run_time=0.8)
            t.wait_until("For independent")
            self.play(d.show(1), run_time=0.8)
            t.wait_until("The sample variance is an")
            self.play(d.show(2), run_time=0.8)
            t.wait_until("And the n − 1")
            self.play(FadeIn(box, shift=UP * 0.1), run_time=0.7)

    def var_of_s2(self):
        self.slide("var-of-s2", "How much S² wobbles", book_section="s-how-precise-is-the-sample-variance")
        f = kit.formula(r"\operatorname{Var}(S^2) = \sigma^4\left(\frac{2}{n - 1} + \frac{\kappa}{n}\right)",
                        size=th.SIZE_MATH)
        kdef = note(r"$\kappa = \mu_4/\sigma^4 - 3$, the excess kurtosis; $\kappa = 0$ for a normal population.",
                    size=th.SIZE_SMALL)
        ax = kit.axes([0, 1, 0.25], [0, 2, 1], width=7.0, height=1.8, show_y_axis=False,
                      x_numbers=[0, 0.25, 0.5, 0.75, 1.0], decimals=2, x_label=r"\text{SD}(S^2)/\sigma^2")
        col = VGroup(f, kdef, ax).arrange(DOWN, buff=0.55)
        self.place(col)

        def bar(v, y, color):
            p0, p1 = ax.c2p(0, y - 0.32), ax.c2p(v, y + 0.32)
            return Rectangle(width=p1[0] - p0[0], height=p1[1] - p0[1], color=color, fill_opacity=0.55,
                             stroke_width=2).move_to((p0 + p1) / 2)

        b1, b2 = bar(REL_N, 1.45, self.color), bar(REL_T, 0.55, th.ORANGE)
        t1 = kit.math_label(rf"\text{{normal: }} {f2(REL_N)}", color=self.color).next_to(b1, RIGHT, buff=0.15)
        t2 = kit.math_label(rf"t_5,\ \kappa = 6\text{{: }} {f2(REL_T)}", color=th.ORANGE).next_to(b2, RIGHT,
                                                                                                buff=0.15)
        head = note(r"$n = 12$").next_to(b1, UP, buff=0.15).align_to(b1, LEFT)
        with self.narrate(
            "Unbiased does not mean precise. "
            "Working through the pairs that share an observation gives the variance of the sample variance. "
            "It is σ to the fourth, times 2 over n − 1, plus kappa over n. "
            "Kappa is the excess kurtosis, which the undergraduate lecture introduced as a measure of tail "
            "weight; it is zero for a normal population. "
            "With twelve normal observations, the standard deviation of the sample variance is about 43 per cent "
            "of σ squared. "
            "For a t distribution with 5 degrees of freedom, kappa is 6, and the figure nearly doubles, to 83 "
            "per cent."
        ) as t:
            t.wait_until("Working through")
            self.play(Write(f), run_time=1.2)
            t.wait_until("Kappa is")
            self.play(FadeIn(kdef), run_time=0.6)
            t.wait_until("With twelve normal")
            self.play(Create(ax), FadeIn(head), GrowFromEdge(b1, LEFT), FadeIn(t1), run_time=1.0)
            t.wait_until("For a t distribution")
            self.play(GrowFromEdge(b2, LEFT), FadeIn(t2), run_time=0.9)

    def s2_simulation(self):
        self.slide("s2-simulation", "Twelve observations, two populations",
                   book_section="s-how-precise-is-the-sample-variance")
        edges = np.arange(0, 3.01, 0.1)
        hn = np.histogram(S2_NORM, bins=edges)[0] / (len(S2_NORM) * 0.1)
        ht = np.histogram(S2_T5, bins=edges)[0] / (len(S2_T5) * 0.1)
        top = float(np.ceil(max(hn.max(), ht.max()) * 5) / 5 + 0.1)
        ax = kit.axes([0, 3, 0.5], [0, top, 0.5], width=7.6, height=4.0, show_y_axis=False,
                      x_numbers=[0, 0.5, 1, 1.5, 2, 2.5, 3], decimals=1, x_label=r"S^2/\sigma^2")
        side = kit.bullets(
            [
                rf"Normal: SD {S2_NORM.std():.2f}.",
                rf"$t_5$, rescaled to $\sigma^2 = 1$: SD {S2_T5.std():.2f}.",
                rf"Both average 1; the $t_5$ runs up to {S2_T5.max():.0f}, off the chart.",
            ],
            size=th.SIZE_SMALL, width=4.6, marker_color=self.color,
        )
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        bn = kit.bars(ax, edges, hn, color=self.color, fill_opacity=0.35)
        bt = kit.bars(ax, edges, ht, color=th.ORANGE, fill_opacity=0.25)
        one = kit.vline(ax, 1, top * 0.95, color=th.INK_3)
        leg = kit.legend([(r"\text{normal}", self.color), (r"t_5", th.ORANGE)])
        leg.next_to(ax.c2p(3, top), DL, buff=0.1)
        with self.narrate(
            "A simulation shows what those percentages look like. "
            "Draw twenty thousand samples of size 12 from a normal population with variance 1, and compute the "
            "sample variance of each. "
            "The blue histogram centres on 1, with a standard deviation of about 0.43. "
            "Do the same with a t distribution with 5 degrees of freedom, rescaled to have variance 1. "
            "The orange histogram also averages 1, but it is lopsided: most samples come in too low, and a few "
            "come in far too high. "
            "Its standard deviation is about 0.83, matching the formula. "
            "Twelve observations tell you very little about spread, and heavy tails make it worse."
        ) as t:
            self.play(Create(ax), FadeIn(one), run_time=0.8)
            t.wait_until("The blue histogram")
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bn], lag_ratio=0.03), FadeIn(side[0]),
                      run_time=1.4)
            t.wait_until("The orange histogram")
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bt], lag_ratio=0.03), FadeIn(leg),
                      run_time=1.4)
            t.wait_until("Its standard deviation")
            self.play(FadeIn(side[1]), FadeIn(side[2]), run_time=0.7)

    def constant_factor(self):
        self.slide("constant-factor", "Heavy tails cost a constant factor",
                   book_section="s-how-precise-is-the-sample-variance")
        ax = kit.axes([0, 300, 50], [0, 90, 20], width=7.2, height=4.0, x_numbers=[0, 50, 100, 150, 200, 250, 300],
                      y_numbers=[0, 20, 40, 60, 80], x_label="n", y_label=r"\text{SD}(S^2)/\sigma^2\ (\%)")
        side = kit.bullets(
            [
                r"For 20\% precision a normal sample needs $n = 51$.",
                rf"A $t_5$ sample needs $n = {int(np.ceil(N_REL_T))}$.",
                r"The kurtosis term shrinks like $1/n$, no faster: the ratio tends to 2.",
            ],
            size=th.SIZE_SMALL, width=4.8, marker_color=self.color,
        )
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        cn = ax.plot(lambda m: 100 * np.sqrt(2 / (m - 1)), x_range=[8, 300, 1], color=self.color,
                     stroke_width=th.STROKE_CURVE)
        ct = ax.plot(lambda m: min(90, 100 * np.sqrt(2 / (m - 1) + 6 / m)), x_range=[10, 300, 1], color=th.ORANGE,
                     stroke_width=th.STROKE_CURVE)
        line = DashedLine(ax.c2p(0, 20), ax.c2p(300, 20), color=th.INK_3, stroke_width=th.STROKE_AXIS)
        d1 = Dot(ax.c2p(51, 20), radius=0.08, color=self.color)
        d2 = Dot(ax.c2p(N_REL_T, 20), radius=0.08, color=th.ORANGE)
        leg = kit.legend([(r"\text{normal}", self.color), (r"t_5", th.ORANGE)])
        leg.next_to(ax.c2p(300, 90), DL, buff=0.1)
        with self.narrate(
            "How many observations do you need for a variance you can trust? "
            "Plot the relative standard deviation of the sample variance against n. "
            "Both curves fall, but the orange one, for the t distribution, stays about twice as high. "
            "To get the relative error down to 20 per cent, a normal sample needs 51 observations. "
            "A t sample with 5 degrees of freedom needs about 200. "
            "The kurtosis term shrinks like 1 over n and no faster, so heavy tails cost the same factor at every "
            "sample size. "
            "That is why, in the chapter on confidence intervals, intervals for a variance built on normal "
            "theory fail on heavy-tailed data even when n is large."
        ) as t:
            self.play(Create(ax), run_time=0.8)
            t.wait_until("Both curves")
            self.play(Create(cn), Create(ct), FadeIn(leg), run_time=1.4)
            t.wait_until("To get the relative")
            self.play(Create(line), FadeIn(d1, scale=0.5), FadeIn(side[0]), run_time=0.8)
            t.wait_until("A t sample")
            self.play(FadeIn(d2, scale=0.5), FadeIn(side[1]), run_time=0.6)
            t.wait_until("The kurtosis term")
            self.play(FadeIn(side[2]), run_time=0.6)

    def correlated(self):
        self.slide("correlated", "Correlated data shrinks S²", book_section="s-how-precise-is-the-sample-variance")
        d = kit.Derivation([
            r"\mathbb{E}[S^2] &= \frac{n}{n - 1}\big(\sigma^2 - \operatorname{Var}(\bar X)\big)",
            r"\operatorname{Var}(\bar X) &= \frac{\sigma^2\,[1 + (n - 1)\rho]}{n}",
            r"\mathbb{E}[S^2] &= \sigma^2 (1 - \rho)",
        ], size=th.SIZE_MATH)
        cap = note(r"every pair of observations has correlation $\rho$", size=th.SIZE_SMALL)
        col = VGroup(d, cap).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "The undergraduate lecture listed uncorrelated observations as an assumption, because dependence "
            "inflates the variance of x̄. "
            "Here is what it does to the sample variance itself. "
            "The same algebra that gave n − 1, done without independence, says the expected sample variance is "
            "n over n − 1, times σ squared minus the variance of the mean. "
            "Suppose every pair of observations has the same correlation, rho. "
            "Then the variance of the mean is σ squared times 1 plus n − 1 times rho, all over n. "
            "Substitute, and almost everything cancels: the expected sample variance is σ squared times 1 minus "
            "rho. "
            "Positive correlation, such as repeated measurements on one person, makes the sample variance too "
            "small."
        ) as t:
            t.wait_until("The same algebra")
            self.play(d.show(0), run_time=0.9)
            t.wait_until("Suppose every pair")
            self.play(FadeIn(cap), run_time=0.5)
            t.wait_until("Then the variance")
            self.play(d.show(1), run_time=0.9)
            t.wait_until("Substitute")
            self.play(d.show(2), run_time=0.9)

    def correlated_sim(self):
        self.slide("correlated-sim", "Both errors point to false confidence",
                   book_section="s-how-precise-is-the-sample-variance")
        ax = kit.axes([0, 1.1, 0.25], [0, 4, 1], width=8.0, height=3.6, show_y_axis=False,
                      x_numbers=[0, 0.25, 0.5, 0.75, 1.0], decimals=2)
        cap = note(rf"$n = 12$, $\rho = {RHO}$, $\sigma^2 = 1$, twenty thousand simulated samples",
                   size=th.SIZE_SMALL)
        col = VGroup(cap, ax).arrange(DOWN, buff=0.5)
        self.place(col, "top")
        col.shift(LEFT * 1.2)

        def bar(v, y, color):
            p0, p1 = ax.c2p(0, y - 0.3), ax.c2p(v, y + 0.3)
            return Rectangle(width=p1[0] - p0[0], height=p1[1] - p0[1], color=color, fill_opacity=0.55,
                             stroke_width=2).move_to((p0 + p1) / 2)

        spec = [
            (1.0, 3.5, th.INK_3, r"\sigma^2 = 1"),
            (DEP_S2, 2.7, th.ORANGE, rf"\text{{average }} S^2 = {f2(DEP_S2)}"),
            (DEP_VARX, 1.3, th.INK_3, rf"\operatorname{{Var}}(\bar X) = {DEP_VARX:.3f}"),
            (DEP_NAIVE, 0.5, th.ORANGE, rf"\text{{average }} S^2/n = {DEP_NAIVE:.3f}"),
        ]
        bars = VGroup(*[bar(v, y, c) for v, y, c, _ in spec])
        tags = VGroup(*[kit.math_label(s, color=c).next_to(b, RIGHT, buff=0.15)
                        for b, (_, _, c, s) in zip(bars, spec)])
        with self.narrate(
            "A simulation shows both errors at once. "
            "Take twelve observations with variance 1 and correlation 0.3 between every pair. "
            "The true variance is 1, but the sample variance averages about 0.7, as the formula predicts. "
            "Next, the mean. "
            "Its true variance is about 0.36. "
            "The usual estimate, the sample variance over n, averages under 0.06, about six times too small. "
            "Both mistakes point the same way, towards more confidence than the data support."
        ) as t:
            self.play(FadeIn(cap), Create(ax), run_time=0.8)
            t.wait_until("The true variance is 1")
            self.play(GrowFromEdge(bars[0], LEFT), FadeIn(tags[0]), run_time=0.6)
            self.play(GrowFromEdge(bars[1], LEFT), FadeIn(tags[1]), run_time=0.6)
            t.wait_until("Its true variance")
            self.play(GrowFromEdge(bars[2], LEFT), FadeIn(tags[2]), run_time=0.6)
            t.wait_until("The usual estimate")
            self.play(GrowFromEdge(bars[3], LEFT), FadeIn(tags[3]), run_time=0.6)

    # Scale -----------------------------------------------------------------------

    def growth(self):
        self.slide("growth", "Up 60 per cent, then down 40", book_section="s-the-right-centre-depends-on-the-scale")
        ax = kit.axes([-0.5, 2.5, 1], [0, 180, 40], width=5.6, height=4.0, show_y_axis=True,
                      y_numbers=[0, 40, 80, 120, 160])
        side = VGroup(
            kit.formula(r"\tfrac12(+60\% - 40\%) = +10\%", size=th.SIZE_MATH_SMALL),
            kit.formula(r"1.6 \times 0.6 = 0.96", size=th.SIZE_MATH_SMALL),
            kit.formula(rf"\sqrt{{0.96}} = {GM_GROWTH:.3f}", size=th.SIZE_MATH_SMALL),
            note(r"a steady loss of about 2\% a year", color=th.BAD, size=th.SIZE_SMALL),
        ).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.9)
        self.place(group)
        vals = [100, 160, 96]
        bars = VGroup()
        for i, v in enumerate(vals):
            p0, p1 = ax.c2p(i - 0.3, 0), ax.c2p(i + 0.3, v)
            bars.add(Rectangle(width=p1[0] - p0[0], height=p1[1] - p0[1], color=self.color, fill_opacity=0.45,
                               stroke_width=2).move_to((p0 + p1) / 2))
        tags = VGroup(*[kit.math_label(str(v), color=th.INK_2).next_to(b, UP, buff=0.08) for v, b in zip(vals, bars)])
        years = VGroup(*[kit.math_label(rf"\text{{year {i}}}", color=th.INK_3).next_to(ax.c2p(i, 0), DOWN, buff=0.15)
                         for i in range(3)])
        with self.narrate(
            "Theme four is about scale. "
            "Every summary so far treats the data as points on a line, where values combine by adding. "
            "Some quantities combine by multiplying. "
            "You invest 100 rupees. "
            "It gains 60 per cent in the first year and loses 40 per cent in the second. "
            "The average of the two returns is plus 10 per cent, which sounds like a good investment. "
            "But 1.6 times 0.6 is 0.96: you end with 96 rupees, a loss. "
            "The steady yearly factor that gives the same result is the square root of 0.96, about 0.98. "
            "That is a loss of about 2 per cent a year, and it is the honest average."
        ) as t:
            self.play(Create(ax), FadeIn(years), run_time=0.8)
            t.wait_until("You invest")
            self.play(GrowFromEdge(bars[0], DOWN), FadeIn(tags[0]), run_time=0.6)
            t.wait_until("It gains 60")
            self.play(GrowFromEdge(bars[1], DOWN), FadeIn(tags[1]), run_time=0.6)
            self.play(GrowFromEdge(bars[2], DOWN), FadeIn(tags[2]), run_time=0.6)
            t.wait_until("The average of the two")
            self.play(FadeIn(side[0]), run_time=0.6)
            t.wait_until("But 1.6 times")
            self.play(FadeIn(side[1]), run_time=0.6)
            t.wait_until("The steady yearly")
            self.play(FadeIn(side[2]), run_time=0.6)
            t.wait_until("That is a loss")
            self.play(FadeIn(side[3]), run_time=0.5)

    def geometric_mean(self):
        self.slide("geometric-mean", "Average where the quantity adds",
                   book_section="s-the-right-centre-depends-on-the-scale")
        ax = kit.axes([0.4, 1.8, 0.2], [-0.7, 0.6, 0.2], width=6.4, height=4.2, show_y_axis=True)
        f = kit.formula(r"\text{GM} = \exp\Big(\frac1n \sum_i \ln x_i\Big)", size=th.SIZE_MATH_SMALL)
        cap = kit.bullets(
            [
                r"Take logs, average where the quantity adds, transform back.",
                r"$\ln$ bends down, so the chord sits below the curve: $\text{GM} \le \text{AM}$.",
                r"Equal only when every value is the same.",
            ],
            size=th.SIZE_SMALL, width=5.0, marker_color=self.color,
        )
        side = VGroup(f, cap).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        curve = ax.plot(np.log, x_range=[0.5, 1.8, 0.01], color=self.color, stroke_width=th.STROKE_CURVE)
        ctag = kit.math_label(r"\ln x", color=self.color).next_to(ax.c2p(1.8, np.log(1.8)), LEFT, buff=0.15)
        ctag.shift(DOWN * 0.3)
        a, b = ax.c2p(0.6, np.log(0.6)), ax.c2p(1.6, np.log(1.6))
        pa, pb = Dot(a, radius=0.08, color=th.INK), Dot(b, radius=0.08, color=th.INK)
        ta = kit.math_label("0.6", color=th.INK_2).next_to(pa, DR, buff=0.08)
        tb = kit.math_label("1.6", color=th.INK_2).next_to(pb, UL, buff=0.08)
        chord = Line(a, b, color=th.ORANGE, stroke_width=3)
        m = (np.log(0.6) + np.log(1.6)) / 2
        midp = Dot(ax.c2p(1.1, m), radius=0.08, color=th.ORANGE)
        am = DashedLine(ax.c2p(1.1, m), ax.c2p(1.1, 0.42), color=th.INK_3, stroke_width=2)
        amt = kit.math_label(r"\text{AM } 1.1", color=th.INK_3).next_to(ax.c2p(1.1, 0.42), UP, buff=0.08)
        gm = Line(ax.c2p(1.1, m), ax.c2p(GM_GROWTH, m), color=th.ORANGE, stroke_width=3)
        gmd = Dot(ax.c2p(GM_GROWTH, m), radius=0.08, color=th.BAD)
        gdrop = DashedLine(ax.c2p(GM_GROWTH, m), ax.c2p(GM_GROWTH, -0.55), color=th.BAD, stroke_width=2)
        gmt = kit.math_label(rf"\text{{GM }} {GM_GROWTH:.2f}", color=th.BAD).next_to(ax.c2p(GM_GROWTH, -0.55), DOWN,
                                                                                    buff=0.08)
        with self.narrate(
            "That honest average is the geometric mean. "
            "Take logarithms, average on the scale where the quantity adds, and transform back. "
            "Here is why it never exceeds the ordinary mean. "
            "Mark the two growth factors, 0.6 and 1.6, on the log curve, and join them with a chord. "
            "The average of the logs is the midpoint of the chord. "
            "The log of the ordinary mean, 1.1, is on the curve above it, because the log curve bends downward. "
            "Run across from the chord's midpoint to the curve, and you land on the geometric mean, 0.98, to the "
            "left of 1.1. "
            "This is Jensen's inequality, and the two means agree only when every value is the same."
        ) as t:
            self.play(Create(ax), Create(curve), FadeIn(ctag), FadeIn(f), run_time=1.2)
            t.wait_until("Here is why")
            self.play(FadeIn(cap[0]), run_time=0.5)
            t.wait_until("Mark the two")
            self.play(FadeIn(pa), FadeIn(pb), FadeIn(ta), FadeIn(tb), Create(chord), run_time=0.9)
            t.wait_until("The average of the logs")
            self.play(FadeIn(midp, scale=0.5), run_time=0.5)
            t.wait_until("The log of the ordinary")
            self.play(Create(am), FadeIn(amt), FadeIn(cap[1]), run_time=0.8)
            t.wait_until("Run across")
            self.play(Create(gm), FadeIn(gmd), Create(gdrop), FadeIn(gmt), run_time=0.9)
            t.wait_until("This is Jensen")
            self.play(FadeIn(cap[2]), run_time=0.5)

    def median_commutes(self):
        self.slide("median-commutes", "Medians survive a change of scale",
                   book_section="s-the-right-centre-depends-on-the-scale")
        top = numline(0, 65, 5, [0, 10, 20, 30, 40, 50, 60], width=10.5, height=1.2, x_label=r"\text{MB}")
        bot = numline(-0.5, 2, 0.25, [-0.5, 0, 0.5, 1, 1.5, 2], width=10.5, height=1.2, x_label=r"\log_{10}\text{MB}",
                      decimals=1)
        col = VGroup(top, bot).arrange(DOWN, buff=1.3)
        foot = kit.prose(rf"Median 3.0 maps to $\log_{{10}} 3 = 0.48$. The mean, {FILES_MEAN:.1f}, maps to "
                         rf"{np.log10(FILES_MEAN):.2f}, but the mean of the logs is {np.log10(FILES).mean():.2f}.",
                         size=th.SIZE_SMALL, width=11.0)
        group = VGroup(col, foot).arrange(DOWN, buff=0.5)
        self.place(group)
        p_top = dots(top, FILES, radius=0.07)
        p_bot = dots(bot, np.log10(FILES), radius=0.07)
        links = VGroup(*[Line(a.get_bottom(), b.get_top(), color=th.RULE_STRONG, stroke_width=1.5)
                         for a, b in zip(p_top, p_bot)])
        med_link = Line(p_top[4].get_bottom(), p_bot[4].get_top(), color=th.GOOD, stroke_width=4)
        mt = kit.math_label(r"\text{median}", color=th.GOOD).next_to(p_top[4], UP, buff=0.12)
        mean_t = Line(top.c2p(FILES_MEAN, 0), top.c2p(FILES_MEAN, 0.7), color=th.BAD, stroke_width=3)
        mean_tt = kit.math_label(r"\text{mean}", color=th.BAD).next_to(mean_t, UP, buff=0.08)
        lm = Line(bot.c2p(np.log10(FILES).mean(), 0), bot.c2p(np.log10(FILES).mean(), 0.7), color=th.BAD,
                  stroke_width=3)
        lmt = kit.math_label(r"\text{mean of logs}", color=th.BAD).next_to(lm, UP, buff=0.08)
        with self.narrate(
            "Logs also expose a difference between the mean and the median. "
            "Here are nine file sizes in megabytes, from 0.4 to 60. "
            "On the ordinary scale they bunch near zero with one far out. "
            "Take logarithms, and each point moves, but the order of the points does not change. "
            "So the middle point stays the middle point: the median of the logs is the log of the median. "
            "With an odd number of values, that holds for any increasing transformation. "
            "The mean has no such property. "
            "The mean size is about 10.6 megabytes, whose log is about 1.03, but the mean of the logs is 0.56. "
            "Transform a mean and you get a different answer from the mean of the transformed values."
        ) as t:
            self.play(Create(top), FadeIn(p_top), run_time=0.9)
            t.wait_until("Take logarithms")
            self.play(Create(bot), FadeIn(links), FadeIn(p_bot), run_time=1.2)
            t.wait_until("So the middle")
            self.play(Create(med_link), FadeIn(mt), run_time=0.8)
            t.wait_until("The mean size")
            self.play(Create(mean_t), FadeIn(mean_tt), Create(lm), FadeIn(lmt), run_time=0.9)
            t.wait_until("Transform a mean")
            self.play(FadeIn(foot), run_time=0.6)

    def lognormal(self):
        self.slide("lognormal", "In a lognormal, the mean sits right of the median",
                   book_section="s-the-right-centre-depends-on-the-scale")
        ax = kit.axes([0, 6, 1], [0, 0.75, 0.25], width=7.0, height=4.0, show_y_axis=False,
                      x_numbers=[0, 1, 2, 3, 4, 5, 6], x_label="y")
        rows = VGroup(
            kit.formula(r"Y = e^X,\ X \sim N(\mu, \tau^2)", size=th.SIZE_MATH_SMALL),
            kit.formula(r"\text{median} = e^{\mu}", size=th.SIZE_MATH_SMALL),
            kit.formula(r"\text{mean} = e^{\mu + \tau^2/2}", size=th.SIZE_MATH_SMALL),
            note(rf"At $\mu = 0$, $\tau = 1$: the mean is $e^{{1/2}} = {np.exp(0.5):.2f}$ times the median.",
                 size=th.SIZE_SMALL),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(ax, rows).arrange(RIGHT, buff=0.6)
        self.place(group)
        dens = kit.density(ax, lambda y: stats.lognorm.pdf(y, 1.0) if y > 0 else 0.0, x_range=[0.01, 6],
                           color=self.color)
        med = kit.vline(ax, 1.0, 0.7, color=th.GOOD)
        mean = kit.vline(ax, np.exp(0.5), 0.7, color=th.BAD)
        mt = kit.math_label("1", color=th.GOOD).next_to(ax.c2p(1, 0.7), UL, buff=0.05)
        at = kit.math_label(f"{np.exp(0.5):.2f}", color=th.BAD).next_to(ax.c2p(np.exp(0.5), 0.7), UR, buff=0.05)
        with self.narrate(
            "A clean example is the lognormal distribution: a variable whose logarithm is normal. "
            "Its median is e to the μ, because the median moves cleanly through the exponential. "
            "Its mean is e to the μ plus τ squared over 2, which is larger. "
            "With μ zero and τ equal to 1, the median is 1, and the mean is about 1.65. "
            "The long right tail pulls the mean well past the middle. "
            "Incomes, reaction times, and file sizes often look like this, which is why analysts summarise them "
            "on the log scale."
        ) as t:
            self.play(Create(ax), Create(dens.curve), FadeIn(dens.area), FadeIn(rows[0]), run_time=1.2)
            t.wait_until("Its median is")
            self.play(Create(med), FadeIn(mt), FadeIn(rows[1]), run_time=0.8)
            t.wait_until("Its mean is")
            self.play(Create(mean), FadeIn(at), FadeIn(rows[2]), run_time=0.8)
            t.wait_until("With μ zero")
            self.play(FadeIn(rows[3]), run_time=0.6)

    def log_sample(self):
        self.slide("log-sample", "On the log scale, mean and median agree",
                   book_section="s-the-right-centre-depends-on-the-scale")
        e1 = np.arange(0, 15.01, 0.5)
        e2 = np.arange(-3, 3.01, 0.3)
        h1 = np.histogram(LN_SAMPLE, bins=e1)[0] / (len(LN_SAMPLE) * 0.5)
        h2 = np.histogram(np.log(LN_SAMPLE), bins=e2)[0] / (len(LN_SAMPLE) * 0.3)
        a1 = kit.axes([0, 15, 1], [0, float(h1.max()) * 1.15, 0.1], width=5.6, height=3.0, show_y_axis=False,
                      x_numbers=[0, 5, 10, 15], x_label="y")
        a2 = kit.axes([-3, 3, 1], [0, float(h2.max()) * 1.15, 0.1], width=5.6, height=3.0, show_y_axis=False,
                      x_numbers=[-3, -2, -1, 0, 1, 2, 3], x_label=r"\ln y")
        c1 = note(rf"skewness ${LN_SKEW:.2f}$; mean ${LN_MEAN:.2f}$, median ${LN_MED:.2f}$", size=th.SIZE_SMALL)
        c2 = note(rf"skewness ${LN_LOG_SKEW:.2f}$; mean ${LN_LOGMEAN:.2f}$, median ${LN_LOGMED:.2f}$",
                  size=th.SIZE_SMALL)
        g1 = VGroup(a1, c1).arrange(DOWN, buff=0.4)
        g2 = VGroup(a2, c2).arrange(DOWN, buff=0.4)
        group = VGroup(g1, g2).arrange(RIGHT, buff=0.8, aligned_edge=UP)
        self.place(group)
        b1 = kit.bars(a1, e1, h1, color=self.color)
        b2 = kit.bars(a2, e2, h2, color=th.ORANGE)
        top1, top2 = float(h1.max()) * 1.1, float(h2.max()) * 1.1
        m1 = VGroup(kit.vline(a1, LN_MEAN, top1, color=th.BAD), kit.vline(a1, LN_MED, top1, color=th.GOOD))
        m2 = VGroup(kit.vline(a2, LN_LOGMEAN, top2, color=th.BAD), kit.vline(a2, LN_LOGMED, top2, color=th.GOOD))
        with self.narrate(
            "Here are two hundred draws from that lognormal. "
            "On the original scale the histogram piles up near zero with a long right tail. "
            "The sample skewness is about 2.8, and the mean, 1.6, sits well to the right of the median, about 1. "
            "Take logs of the same two hundred numbers. "
            "This time the histogram is close to symmetric, the skewness is near zero, and the mean and median almost "
            "coincide. "
            "On the log scale, the choice between them stops mattering."
        ) as t:
            self.play(Create(a1), LaggedStart(*[GrowFromEdge(b, DOWN) for b in b1], lag_ratio=0.02), run_time=1.4)
            t.wait_until("The sample skewness")
            self.play(Create(m1), FadeIn(c1), run_time=0.8)
            t.wait_until("Take logs")
            self.play(Create(a2), LaggedStart(*[GrowFromEdge(b, DOWN) for b in b2], lag_ratio=0.02), run_time=1.4)
            t.wait_until("This time the histogram")
            self.play(Create(m2), FadeIn(c2), run_time=0.8)

    def back_transform(self):
        self.slide("back-transform", "Back-transforming gives a median, not a mean",
                   book_section="s-the-right-centre-depends-on-the-scale")
        tab = kit.table(
            [
                ["Sample mean", f"{LN_MEAN:.2f}", r"the mean, $e^{1/2} = 1.65$"],
                ["Sample median", f"{LN_MED:.2f}", r"the median, $1$"],
                [r"$\exp(\text{mean of } \ln y)$", f"{LN_GM:.2f}", r"the median, $1$"],
            ],
            header=["Summary", "Value", "Estimates"], align=["l", "r", "l"], size=th.SIZE_BODY, col_gap=0.8,
        )
        warn = kit.callout("warning", r"Average on the log scale and transform back, and you have a geometric "
                           r"mean. For lognormal data it estimates the median. Report it as that, not as the "
                           r"mean.", self.tier, width=10.5, size=th.SIZE_SMALL)
        col = VGroup(tab, warn).arrange(DOWN, buff=0.7)
        self.place(col)
        with self.narrate(
            "There is a trap in going back. "
            "Suppose you average on the log scale, where things are tidy, and then exponentiate to report in the "
            "original units. "
            "What you get is the geometric mean, here about 0.95. "
            "For lognormal data, that estimates the median, which is 1, not the mean, which is 1.65. "
            "The sample mean and the sample median estimate what their names say. "
            "So back-transformed averages are perfectly good summaries, as long as you call them what they are."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.6)
            t.wait_until("What you get")
            self.play(FadeIn(VGroup(*tab.cells[3]), shift=RIGHT * 0.1), run_time=0.7)
            t.wait_until("The sample mean and")
            self.play(FadeIn(VGroup(*tab.cells[1])), FadeIn(VGroup(*tab.cells[2])), run_time=0.7)
            t.wait_until("So back-transformed")
            self.play(FadeIn(warn, shift=UP * 0.1), run_time=0.7)

    # Quartile rules ----------------------------------------------------------------

    def _rank_axes(self):
        ax = kit.axes([0, 11, 1], [15, 45, 5], width=6.4, height=4.2, x_numbers=list(range(1, 11)),
                      y_numbers=[15, 20, 25, 30, 35, 40, 45], x_label=r"\text{rank}", y_label=r"x_{(i)}")
        return ax

    def _rank_plot(self, ax):
        pts = VGroup(*[Dot(ax.c2p(i + 1, v), radius=0.07, color=th.INK) for i, v in enumerate(ORDERS[:9])])
        segs = VGroup(*[Line(ax.c2p(i + 1, ORDERS[i]), ax.c2p(i + 2, ORDERS[i + 1]), color=th.INK_4,
                             stroke_width=2) for i in range(8)])
        top = Arrow(ax.c2p(10, 40), ax.c2p(10, 45), buff=0, color=th.INK, stroke_width=3,
                    max_tip_length_to_length_ratio=0.3)
        ttag = kit.math_label("74", color=th.INK).next_to(top, RIGHT, buff=0.08)
        return VGroup(segs, pts, top, ttag)

    def quartile_position(self):
        self.slide("quartile-position", "A quartile is a position in the sorted list",
                   book_section="s-why-software-reports-different-quartiles")
        ax = self._rank_axes()
        f = kit.formula(r"Q = x_{(\lfloor h \rfloor)} + (h - \lfloor h \rfloor)\,\big(x_{(\lfloor h \rfloor + 1)} "
                        r"- x_{(\lfloor h \rfloor)}\big)", size=th.SIZE_MATH_SMALL)
        eg = kit.formula(r"h = 7.75:\ 27 + 0.75 \times (29 - 27) = 28.5", size=th.SIZE_MATH_SMALL)
        side = VGroup(f, eg).arrange(DOWN, buff=0.6, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.5)
        self.place(group)
        plot = self._rank_plot(ax)
        h = 7.75
        q = 27 + 0.75 * 2
        up = DashedLine(ax.c2p(h, 15), ax.c2p(h, q), color=self.color, stroke_width=2.5)
        across = DashedLine(ax.c2p(h, q), ax.c2p(0, q), color=self.color, stroke_width=2.5)
        qd = Dot(ax.c2p(h, q), radius=0.08, color=self.color)
        ht = kit.math_label("h", color=self.color).next_to(ax.c2p(h, 15), UP, buff=0.1).shift(RIGHT * 0.15)
        with self.narrate(
            "Theme five starts from a small embarrassment. "
            "Compute the quartiles of the deliveries in two programs and you can get two different answers. "
            "Most programs treat a quartile as a position in the sorted list. "
            "Plot the sorted values against their rank, and join neighbours with straight lines. "
            "A rule chooses a position h, usually not a whole number. "
            "The quartile is read off the line at h: start from the value at the rank below, and move the "
            "fractional part of the way towards the next one. "
            "With h equal to 7.75, that is 27 plus three quarters of the gap to 29, which gives 28.5. "
            "The rules differ only in the formula for h."
        ) as t:
            self.play(Create(ax), run_time=0.8)
            t.wait_until("Plot the sorted")
            self.play(FadeIn(plot[1]), FadeIn(plot[2]), FadeIn(plot[3]), Create(plot[0]), run_time=1.2)
            t.wait_until("A rule chooses")
            self.play(Create(up), FadeIn(ht), run_time=0.7)
            t.wait_until("The quartile is read")
            self.play(FadeIn(qd), Create(across), FadeIn(f), run_time=0.9)
            t.wait_until("With h equal")
            self.play(FadeIn(eg), run_time=0.6)

    def three_rules(self):
        self.slide("three-rules", "Three rules for the position", book_section="s-why-software-reports-different-quartiles")
        ax = self._rank_axes()
        rows = [
            ["Type 7", r"$(n-1)p + 1$", "7.75", "28.5"],
            ["Type 6", r"$(n+1)p$", "8.25", "32"],
            ["Type 8", r"$(n + \tfrac13)p + \tfrac13$", "8.08", "30"],
        ]
        tab = kit.table(rows, header=["Rule", "Position", r"$h$", r"$Q_3$"], align=["l", "l", "r", "r"],
                        size=th.SIZE_SMALL, col_gap=0.45)
        cap = kit.prose(r"$n = 10$, $p = 0.75$. Type 7: NumPy, R, Excel's QUARTILE.INC. Type 6: Excel's "
                        r"QUARTILE.EXC.", size=th.SIZE_LABEL, color=th.INK_3, width=tab.width)
        side = VGroup(tab, cap).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.5)
        self.place(group)
        plot = self._rank_plot(ax)
        cols = [self.color, th.ORANGE, th.PURPLE]
        marks = VGroup()
        for (h, q), col in zip(((7.75, 28.5), (8.25, 32.0), (8 + 1 / 12, 30.0)), cols):
            marks.add(VGroup(DashedLine(ax.c2p(h, 15), ax.c2p(h, q), color=col, stroke_width=2.5),
                             Dot(ax.c2p(h, q), radius=0.08, color=col)))
        with self.narrate(
            "Here are three of the nine rules that Hyndman and Fan catalogued. "
            "Type 7 puts the upper quartile at n − 1 times p, plus 1. "
            "It is the default in NumPy and R, and behind Excel's inclusive quartile function. "
            "For ten values that is 7.75, and the upper quartile is 28.5. "
            "Type 6 uses n + 1 times p, which is 8.25. "
            "That lands between 29 and 41, where the line is steep, and gives 32. "
            "Type 8, which Hyndman and Fan recommend because it is close to median-unbiased whatever the "
            "distribution, gives 8.08 and an upper quartile of 30. "
            "Three rules, three answers spread over three and a half minutes."
        ) as t:
            self.play(Create(ax), FadeIn(plot), FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=1.0)
            t.wait_until("Type 7 puts")
            self.play(FadeIn(VGroup(*tab.cells[1])), FadeIn(marks[0]), run_time=0.7)
            t.wait_until("It is the default")
            self.play(FadeIn(cap), run_time=0.5)
            t.wait_until("Type 6 uses")
            self.play(FadeIn(VGroup(*tab.cells[2])), FadeIn(marks[1]), run_time=0.7)
            t.wait_until("Type 8, which")
            self.play(FadeIn(VGroup(*tab.cells[3])), FadeIn(marks[2]), run_time=0.7)

    def quartile_table(self):
        self.slide("quartile-table", "Four rules, four fences", book_section="s-why-software-reports-different-quartiles")
        names = [("halves", "Halves of the data"), ("linear", "Type 7"), ("weibull", "Type 6"),
                 ("median_unbiased", "Type 8")]
        rows = []
        for key, name in names:
            q1, q3 = RULES[key]
            rows.append([name, f"{q1:.2f}", f"{q3:.2f}", f"{q3 - q1:.2f}", f"{FENCE[key]:.2f}",
                         "yes" if 41 > FENCE[key] else "no"])
        tab = kit.table(rows, header=[r"Rule", r"$Q_1$", r"$Q_3$", "IQR", "Upper fence", "41 flagged?"],
                        align=["l", "r", "r", "r", "r", "c"], size=th.SIZE_SMALL, col_gap=0.6, highlight_rows=[1])
        cap = kit.prose(r"Upper fence $= Q_3 + 1.5 \times \text{IQR}$; a value is flagged only if it lies "
                         r"strictly above it. The 74 is past every fence.",
                        size=th.SIZE_SMALL, color=th.INK_3, width=None)
        col = VGroup(tab, cap).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "Put the rules side by side on the deliveries, together with the halves method many textbooks teach: "
            "the median of the lower five values and of the upper five. "
            "The lower quartile ranges from 20.5 to 21.25. "
            "The upper quartile ranges from 28.5 to 32. "
            "The interquartile range runs from 7.25 to 11.5, so one rule's spread is more than half as large "
            "again as another's. "
            "The upper fences run from about 39 to 49 minutes. "
            "The 74 is past every one of them. "
            "But the 41 is flagged by type 7 only."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.6)
            t.wait_until("The lower quartile")
            self.play(LaggedStart(*[FadeIn(VGroup(*tab.cells[r][:2])) for r in range(1, 5)], lag_ratio=0.2),
                      run_time=1.0)
            t.wait_until("The upper quartile ranges")
            self.play(LaggedStart(*[FadeIn(tab.cells[r][2]) for r in range(1, 5)], lag_ratio=0.2), run_time=0.8)
            t.wait_until("The interquartile range")
            self.play(LaggedStart(*[FadeIn(tab.cells[r][3]) for r in range(1, 5)], lag_ratio=0.2), run_time=0.8)
            t.wait_until("The upper fences")
            self.play(LaggedStart(*[FadeIn(tab.cells[r][4]) for r in range(1, 5)], lag_ratio=0.2), run_time=0.8)
            t.wait_until("The 74 is past")
            self.play(FadeIn(cap), run_time=0.5)
            t.wait_until("But the 41")
            self.play(FadeIn(tab.bands), LaggedStart(*[FadeIn(tab.cells[r][5]) for r in range(1, 5)],
                                                     lag_ratio=0.2), run_time=0.9)

    def fence_flip(self):
        self.slide("fence-flip", "Whether 41 is an outlier depends on the rule",
                   book_section="s-why-software-reports-different-quartiles")
        ax = kit.axes([15, 55, 5], [0, 4.6, 1], width=10.0, height=4.0, show_y_axis=False,
                      x_numbers=list(range(15, 56, 5)), x_label=r"\text{minutes}")
        self.place(ax)
        names = [("halves", "halves"), ("linear", "type 7"), ("weibull", "type 6"), ("median_unbiased", "type 8")]
        cols = [th.INK_3, self.color, th.ORANGE, th.PURPLE]
        rows = VGroup()
        for i, ((key, name), col) in enumerate(zip(names, cols)):
            y = 3.9 - i * 1.0
            q1, q3 = RULES[key]
            box = Polygon(ax.c2p(q1, y - 0.25), ax.c2p(q3, y - 0.25), ax.c2p(q3, y + 0.25), ax.c2p(q1, y + 0.25),
                          color=col, stroke_width=2.5, fill_color=th.tint(col, 0.2), fill_opacity=1)
            med = Line(ax.c2p(MED, y - 0.25), ax.c2p(MED, y + 0.25), color=col, stroke_width=4)
            fence = DashedLine(ax.c2p(FENCE[key], y - 0.4), ax.c2p(FENCE[key], y + 0.4), color=col, stroke_width=3)
            tag = kit.label(name, size=th.SIZE_LABEL, color=col).next_to(ax.c2p(15, y), RIGHT, buff=0.05)
            rows.add(VGroup(box, med, fence, tag))
        line41 = DashedLine(ax.c2p(41, 0), ax.c2p(41, 4.5), color=th.BAD, stroke_width=1.5, dash_length=0.06)
        line41.set_z_index(-1)
        t41 = kit.math_label("41", color=th.BAD).next_to(ax.c2p(41, 4.5), UP, buff=0.05)
        with self.narrate(
            "Here are the four box plots, with each rule's fence drawn as a dashed tick. "
            "The boxes differ in width, and the fences differ by ten minutes. "
            "Drop a line at 41 minutes. "
            "It falls past the type 7 fence, exactly on the halves fence, and inside the other two. "
            "Sitting on a fence is not lying beyond it, so only type 7 flags it. "
            "So whether the 41-minute order counts as an outlier depends on which program you used. "
            "For continuous data the rules converge as n grows, so the disagreement matters most in small "
            "samples, which is exactly when people compute quartiles by hand and then check them in software. "
            "When a conclusion depends on a fence, say which rule you used."
        ) as t:
            self.play(Create(ax), run_time=0.7)
            t.wait_until("Here are the four")
            self.play(LaggedStart(*[FadeIn(r, shift=RIGHT * 0.1) for r in rows], lag_ratio=0.25), run_time=1.6)
            t.wait_until("Drop a line")
            self.play(Create(line41), FadeIn(t41), run_time=0.7)
            t.wait_until("It falls past")
            self.play(Indicate(rows[1][2], color=th.BAD, scale_factor=1.4), run_time=0.9)

    def gap_shrinks(self):
        self.slide("gap-shrinks", "The disagreement shrinks like 1/n",
                   book_section="s-why-software-reports-different-quartiles")
        ax = kit.axes([0, 340, 40], [0, 18, 4], width=7.4, height=4.0,
                      x_numbers=[0, 80, 160, 240, 320], y_numbers=[0, 4, 8, 12, 16],
                      x_label="n", y_label=r"\text{average }|Q_3^{(6)} - Q_3^{(7)}|\ \ (\sigma/100)")
        side = kit.bullets(
            [
                r"Normal samples, four thousand at each $n$.",
                rf"$n \times \text{{gap}}$ stays near {GAP_C:.2f}$\,\sigma$.",
                r"Double the sample, halve the disagreement.",
            ],
            size=th.SIZE_SMALL, width=4.6, marker_color=self.color,
        )
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        curve = ax.plot(lambda m: 100 * GAP_C / m, x_range=[GAP_C / 0.175, 340, 1], color=th.INK_4,
                        stroke_width=th.STROKE_AXIS)
        pts = VGroup(*[Dot(ax.c2p(m, 100 * d), radius=0.08, color=self.color) for m, d in GAPS])
        with self.narrate(
            "How fast do the rules agree? "
            "Draw normal samples of size 10, 20, 40, and so on up to 320, and record how far apart the type 6 and "
            "type 7 upper quartiles land. "
            "At n equal to 10 they differ by about 0.16 standard deviations on average. "
            "Each doubling of the sample roughly halves the gap. "
            "Multiply the gap by n and you get about 1.5 every time, so the gap shrinks like 1 over n. "
            "With hundreds of observations the choice of rule hardly matters; with ten it can decide what you "
            "call an outlier."
        ) as t:
            self.play(Create(ax), FadeIn(side[0]), run_time=0.9)
            t.wait_until("At n equal to 10")
            self.play(FadeIn(pts[0], scale=0.5), run_time=0.5)
            t.wait_until("Each doubling")
            self.play(LaggedStart(*[FadeIn(p, scale=0.5) for p in pts[1:]], lag_ratio=0.3), run_time=1.5)
            t.wait_until("Multiply the gap")
            self.play(Create(curve), FadeIn(side[1]), run_time=0.9)
            t.wait_until("With hundreds")
            self.play(FadeIn(side[2]), run_time=0.5)

    # Mean against median ----------------------------------------------------------

    def normal_race(self):
        self.slide("normal-race", "Mean or median, for a normal sample?",
                   book_section="s-mean-against-median-by-simulation")
        edges = np.arange(-0.6, 0.601, 0.03)
        means, meds = NORMAL_DRAWS["means"], NORMAL_DRAWS["medians"]
        hm = np.histogram(means, bins=edges)[0] / (len(means) * 0.03)
        hd = np.histogram(meds, bins=edges)[0] / (len(meds) * 0.03)
        top = float(max(hm.max(), hd.max()) * 1.12)
        ax = kit.axes([-0.6, 0.6, 0.2], [0, top, 1], width=7.4, height=4.0, show_y_axis=False,
                      x_numbers=[-0.6, -0.4, -0.2, 0, 0.2, 0.4, 0.6], decimals=1)
        vm, vd, _ = EFF["normal"]
        side = kit.bullets(
            [
                r"$n = 51$ from $N(0, 1)$, twenty thousand samples.",
                rf"$\operatorname{{Var}}(\bar X) = {vm:.4f}$.",
                rf"$\operatorname{{Var}}(\text{{median}}) = {vd:.4f}$.",
                rf"Ratio {vm / vd:.2f}: the mean wins.",
            ],
            size=th.SIZE_SMALL, width=4.6, marker_color=self.color,
        )
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        bm = kit.bars(ax, edges, hm, color=self.color, fill_opacity=0.35)
        bd = kit.bars(ax, edges, hd, color=th.ORANGE, fill_opacity=0.25)
        leg = kit.legend([(r"\bar X", self.color), (r"\text{median}", th.ORANGE)])
        leg.next_to(ax.c2p(0.6, top), DL, buff=0.1)
        with self.narrate(
            "The last theme asks when the median is the better estimate of a centre. "
            "For a symmetric population, the mean and the median estimate the same number, so the question is "
            "which one lands closer. "
            "Draw twenty thousand samples of 51 from a standard normal. "
            "The blue histogram holds the twenty thousand sample means, and its variance is about 0.019. "
            "The orange one holds the medians, which spread wider, with variance about 0.030. "
            "The ratio is about 0.64. "
            "For normal data, the mean is the more precise of the two."
        ) as t:
            self.play(Create(ax), FadeIn(side[0]), run_time=0.8)
            t.wait_until("The blue histogram")
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bm], lag_ratio=0.02), FadeIn(side[1]),
                      run_time=1.4)
            t.wait_until("The orange one")
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bd], lag_ratio=0.02), FadeIn(side[2]),
                      FadeIn(leg), run_time=1.4)
            t.wait_until("The ratio is")
            self.play(FadeIn(side[3]), run_time=0.5)

    def four_populations(self):
        self.slide("four-populations", "Heavier tails flip the verdict",
                   book_section="s-mean-against-median-by-simulation")
        names = [("normal", "Normal"), ("laplace", "Laplace"), ("t3", r"$t$, 3 df"), ("cont", "5\\% contaminated")]
        rows = []
        for key, name in names:
            vm, vd, _ = EFF[key]
            rows.append([name, f"{vm:.4f}", f"{vd:.4f}", f"{vm / vd:.2f}", f"{LARGE_N[key]:.2f}"])
        tab = kit.table(rows, header=["Population", r"Var of $\bar X$", "Var of median", r"Ratio, $n = 51$",
                                      r"Ratio, large $n$"], align=["l", "r", "r", "r", "r"], size=th.SIZE_SMALL,
                        col_gap=0.6)
        cap = kit.prose(r"Ratio $= \operatorname{Var}(\bar X)/\operatorname{Var}(\text{median})$; above 1, the "
                        r"median is more precise.", size=th.SIZE_SMALL, color=th.INK_3, width=None)
        col = VGroup(tab, cap).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "Repeat the race with three heavier-tailed populations, all symmetric. "
            "The Laplace, or double exponential, has a sharp peak and exponential tails. "
            "There the ratio is about 1.6, so the median wins. "
            "The t distribution with 3 degrees of freedom gives about 1.6 as well. "
            "The last row is a normal population where one draw in twenty comes from a spread ten times wider. "
            "There the mean is three and a half times worse than the median. "
            "The final column gives the large-sample value of each ratio. "
            "The simulation at 51 is already close, except for the Laplace, whose sharp peak makes it converge "
            "slowly."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(VGroup(*tab.cells[1][:4])),
                      FadeIn(cap), run_time=0.9)
            t.wait_until("The Laplace")
            self.play(FadeIn(VGroup(*tab.cells[2][:4])), run_time=0.6)
            t.wait_until("The t distribution")
            self.play(FadeIn(VGroup(*tab.cells[3][:4])), run_time=0.6)
            t.wait_until("The last row")
            self.play(FadeIn(VGroup(*tab.cells[4][:4])), run_time=0.6)
            t.wait_until("The final column")
            self.play(LaggedStart(*[FadeIn(tab.cells[r][4]) for r in range(1, 5)], lag_ratio=0.2), run_time=0.9)

    def contaminated(self):
        self.slide("contaminated", "Five per cent contamination looks normal",
                   book_section="s-mean-against-median-by-simulation")

        def mix(x):
            return 0.95 * stats.norm.pdf(x) + 0.05 * stats.norm.pdf(x, 0, 10)

        a1 = kit.axes([-4, 4, 1], [0, 0.45, 0.1], width=5.6, height=3.4, show_y_axis=False,
                      x_numbers=[-4, -2, 0, 2, 4], x_label="x")
        a2 = kit.axes([4, 20, 1], [0, 0.0045, 0.001], width=5.6, height=3.4, show_y_axis=False,
                      x_numbers=[4, 8, 12, 16, 20], x_label="x")
        h1 = note("the centre", size=th.SIZE_SMALL)
        h2 = note(r"the tail, magnified 100 times", size=th.SIZE_SMALL)
        g1 = VGroup(h1, a1).arrange(DOWN, buff=0.3)
        g2 = VGroup(h2, a2).arrange(DOWN, buff=0.3)
        leg = kit.legend([(r"N(0,1)", th.INK_3), (r"0.95\,N(0,1) + 0.05\,N(0, 10^2)", self.color)])
        row = VGroup(g1, g2).arrange(RIGHT, buff=0.8)
        col = VGroup(row, leg).arrange(DOWN, buff=0.45)
        self.place(col)
        n1 = a1.plot(stats.norm.pdf, x_range=[-4, 4, 0.02], color=th.INK_3, stroke_width=th.STROKE_CURVE)
        m1 = a1.plot(mix, x_range=[-4, 4, 0.02], color=self.color, stroke_width=th.STROKE_CURVE)
        n2 = a2.plot(lambda x: min(stats.norm.pdf(x), 0.0045), x_range=[4, 20, 0.02], color=th.INK_3,
                     stroke_width=th.STROKE_CURVE)
        m2 = a2.plot(lambda x: min(mix(x), 0.0045), x_range=[4, 20, 0.02], color=self.color,
                     stroke_width=th.STROKE_CURVE)
        with self.narrate(
            "That contaminated population deserves a closer look, because it is the realistic one. "
            "Most measurements are fine, and a few come from a broken sensor or a typing slip. "
            "In the centre, its density is almost indistinguishable from a normal curve. "
                        "The difference is in the tail. "
            "Magnify it, and the normal curve has died away by 4, while the contaminated one keeps a thin layer "
            "of probability out past 15. "
            "That thin layer is enough to make the mean three and a half times worse."
        ) as t:
            self.play(Create(a1), FadeIn(h1), FadeIn(leg), run_time=0.8)
            t.wait_until("In the centre")
            self.play(Create(n1), Create(m1), run_time=1.2)
            t.wait_until("The difference is")
            self.play(Create(a2), FadeIn(h2), run_time=0.7)
            t.wait_until("Magnify it")
            self.play(Create(n2), Create(m2), run_time=1.4)

    def ratio_meaning(self):
        self.slide("ratio-meaning", "What a ratio of 0.64 means", book_section="s-mean-against-median-by-simulation")
        grid = VGroup(*[Dot(radius=0.11, color=th.RULE_STRONG) for _ in range(100)]).arrange_in_grid(10, 10, buff=0.16)
        f = kit.formula(r"\frac{\operatorname{Var}(\bar X)}{\operatorname{Var}(\text{median})} \approx "
                        r"4 f(\xi)^2 \sigma^2", size=th.SIZE_MATH_SMALL)
        g = kit.formula(r"\text{normal: } 4 \cdot \frac{1}{2\pi} \cdot 1 = \frac{2}{\pi} \approx 0.64",
                        size=th.SIZE_MATH_SMALL)
        cap = kit.prose(r"$f(\xi)$ is the density at the centre. The postgraduate lecture derives the "
                        r"median's spread on its slide about a flat density.", size=th.SIZE_SMALL, width=5.6)
        side = VGroup(f, g, cap).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        group = VGroup(grid, side).arrange(RIGHT, buff=0.8)
        self.place(group)
        with self.narrate(
            "What does a ratio of 0.64 mean in practice? "
            "Picture a hundred observations, and their median. "
            "The mean of only 64 of them is equally precise. "
            "So for normal data, using the median throws away about a third of your sample. "
            "The large-sample ratio is 4 times the squared density at the centre, times the variance. "
            "For the normal that is 2 over π. "
            "The formula comes from how precisely a sample median is pinned down, which depends on the density "
            "at the centre: a tall peak pins it tightly. "
            "If that is new, the postgraduate lecture's slide on why a flat density makes a quantile hard "
            "derives it."
        ) as t:
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in grid], lag_ratio=0.01), run_time=1.2)
            t.wait_until("The mean of only 64")
            self.play(*[grid[i].animate.set_color(self.color) for i in range(64)], run_time=1.0)
            t.wait_until("The large-sample ratio")
            self.play(FadeIn(f), run_time=0.7)
            t.wait_until("For the normal that")
            self.play(FadeIn(g), run_time=0.7)
            t.wait_until("The formula comes")
            self.play(FadeIn(cap), run_time=0.6)

    def trimmed(self):
        self.slide("trimmed", "A trimmed mean splits the difference",
                   book_section="s-mean-against-median-by-simulation")
        keys = ["normal", "laplace", "t3", "cont"]
        names = ["normal", "Laplace", "t, 3 df", "contaminated"]
        ax = kit.axes([0, 4, 1], [0, 5.5, 1], width=8.0, height=4.0, y_numbers=[0, 1, 2, 3, 4, 5],
                      y_label=r"\operatorname{Var}(\bar X) / \operatorname{Var}(\cdot)")
        leg = kit.legend([(r"\text{median}", th.ORANGE), (r"\text{10\% trimmed mean}", self.color)])
        cap = kit.prose(r"Drop the lowest and highest 10\%, then average. Above the line, it beats the mean.",
                        size=th.SIZE_SMALL, width=4.0)
        side = VGroup(leg, cap).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.5)
        self.place(group)
        one = DashedLine(ax.c2p(0, 1), ax.c2p(4, 1), color=th.INK_3, stroke_width=th.STROKE_AXIS)
        names_m = VGroup(*[kit.label(nm, size=th.SIZE_LABEL, color=th.INK_3).next_to(ax.c2p(i + 0.5, 0), DOWN, buff=0.15)
                           for i, nm in enumerate(names)])
        b_med, b_trim, t_med, t_trim = VGroup(), VGroup(), VGroup(), VGroup()
        for i, k in enumerate(keys):
            vm, vd, vt = EFF[k]
            for val, off, col, grp, tg in ((vm / vd, -0.19, th.ORANGE, b_med, t_med),
                                           (vm / vt, 0.19, self.color, b_trim, t_trim)):
                p0, p1 = ax.c2p(i + 0.5 + off - 0.17, 0), ax.c2p(i + 0.5 + off + 0.17, val)
                r = Rectangle(width=p1[0] - p0[0], height=p1[1] - p0[1], color=col, fill_opacity=0.5,
                              stroke_width=2).move_to((p0 + p1) / 2)
                grp.add(r)
                tg.add(kit.math_label(f"{val:.2f}", size=th.SIZE_LABEL - 2, color=col).next_to(r, UP, buff=0.06))
        with self.narrate(
            "Neither the mean nor the median wins everywhere. "
            "A middle road is the trimmed mean: drop the lowest and highest 10 per cent of the sample, and "
            "average the rest. "
            "The orange bars repeat the median's ratios from the table. "
            "The blue bars show the trimmed mean. "
            "For normal data it keeps 95 per cent of the mean's precision, far better than the median's 64. "
            "With heavy tails it beats the mean comfortably, and under contamination it beats even the median. "
            "Trimming has a cost the bars do not show: its breakdown point is only about the fraction trimmed."
        ) as t:
            self.play(Create(ax), FadeIn(names_m), Create(one), run_time=0.9)
            t.wait_until("A middle road")
            self.play(FadeIn(cap), run_time=0.5)
            t.wait_until("The orange bars")
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in b_med], lag_ratio=0.15), FadeIn(t_med),
                      FadeIn(leg[0]), run_time=1.0)
            t.wait_until("The blue bars")
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in b_trim], lag_ratio=0.15), FadeIn(t_trim),
                      FadeIn(leg[1]), run_time=1.0)
            t.wait_until("For normal data it")
            self.play(Indicate(VGroup(b_trim[0], t_trim[0]), color=self.color), run_time=0.8)
            t.wait_until("With heavy tails")
            self.play(Indicate(VGroup(b_trim[3], t_trim[3]), color=self.color), run_time=0.8)

    def mean_median_gap(self):
        self.slide("mean-median-gap", "The mean and median are within one σ",
                   book_section="s-lemmas-for-practice-with-proofs")
        d = kit.Derivation([
            r"|\mu - m| &= |\mathbb{E}[X - m]|",
            r"&\le \mathbb{E}|X - m|",
            r"&\le \mathbb{E}|X - \mu|",
            r"&\le \sqrt{\mathbb{E}[(X - \mu)^2]} = \sigma",
        ], size=th.SIZE_MATH_SMALL)
        why = VGroup(note(r"$m$ is the median"), note(r"Jensen"), note(r"$m$ minimises $\mathbb{E}|X - c|$"),
                     note(r"Cauchy--Schwarz"))
        for w, line in zip(why, d.lines):
            w.next_to(line, RIGHT, buff=0.4)
        left = VGroup(d, *why)
        why_x = max(line.get_right()[0] for line in d.lines) + 0.4
        for w in why:
            w.shift(RIGHT * (why_x - w.get_left()[0]))
        tab = kit.table(
            [
                ["Exponential", f"{1 - np.log(2):.2f}", "1"],
                [r"Lognormal, $\tau = 1$", f"{np.exp(0.5) - 1:.2f}", f"{np.sqrt((np.e - 1) * np.e):.2f}"],
                [r"Deliveries, as a population", "5", rf"$s_n = {SN:.2f}$"],
            ],
            header=["", r"$|\mu - m|$", r"$\sigma$"], align=["l", "r", "r"], size=th.SIZE_SMALL, col_gap=0.5,
        )
        group = VGroup(left, tab).arrange(DOWN, buff=0.6)
        self.place(group)
        with self.narrate(
            "One last result tells you how far apart the mean and median can drift. "
            "The gap is the absolute value of the expected deviation from the median. "
            "Moving the absolute value inside the expectation can only make it larger. "
            "The median minimises the expected absolute distance, so swapping it for the mean can only make it "
            "larger again. "
            "And Cauchy–Schwarz bounds that by the standard deviation. "
            "So the mean and median are never more than one standard deviation apart. "
            "The lemma is about a population, so treat the ten deliveries as one. "
            "Then μ is 30, m is 25, and σ is the standard deviation dividing by n, about 16. "
            "The gap of 5 minutes is well inside it. "
            "A gap that is large compared with the spread is a sign of strong skew."
        ) as t:
            for i, frag in enumerate(["The gap is", "Moving the absolute", "The median minimises",
                                      "And Cauchy–Schwarz"]):
                t.wait_until(frag)
                self.play(d.show(i), FadeIn(why[i]), run_time=0.8)
            t.wait_until("The lemma is about")
            self.play(FadeIn(tab), run_time=0.8)

    # Wrap-up -------------------------------------------------------------------

    def checklist(self):
        self.slide("checklist", "A checklist for one variable", book_section="s-a-worked-example")
        rows = kit.bullets(
            [
                r"\textbf{Plot it first.} Skew, gaps, and clusters decide everything below.",
                r"\textbf{Report two centres} when they differ; compare the gap with the spread.",
                r"\textbf{Name the quartile rule}, and give the IQR beside $S$.",
                r"\textbf{Flag with fences}, not $|z| > 3$, in small samples.",
                r"\textbf{Multiplicative data?} Summarise logs; call the result a median.",
                r"\textbf{Trust $S^2$ less} with heavy tails or correlated observations.",
            ],
            size=th.SIZE_SMALL, width=11.5, marker_color=self.color, buff=0.3,
        )
        self.place(rows)
        with self.narrate(
            "Here is the lecture as a checklist for summarising one variable. "
            "Plot it first, because skew, gaps, and clusters decide which summaries make sense. "
            "Report two centres when they differ, and compare their gap with the spread. "
            "Name the quartile rule you used, and give the interquartile range beside the standard deviation. "
            "In small samples, flag unusual values with quartile fences rather than a three-sigma rule. "
            "For data that multiply, summarise on the log scale, and call the back-transformed value a median. "
            "And trust the sample variance less when the tails are heavy or the observations are correlated."
        ) as t:
            frags = ["Plot it first", "Report two", "Name the quartile", "In small samples", "For data that",
                     "And trust"]
            for row, frag in zip(rows, frags):
                t.wait_until(frag)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.6)

    def orders_report(self):
        self.slide("orders-report", "Ten deliveries, summarised", book_section="s-a-worked-example")
        ax = self._orders_axes(width=11.0, height=1.6)
        report = kit.callout(
            "example",
            rf"Median delivery time 25 minutes (quartiles 21.25 and 28.5, NumPy's default rule). The mean, 30, "
            rf"is pulled up by one 74-minute order, past every fence; its $z$ of {f2(Z74)} is close to the "
            rf"largest possible at $n = 10$. A 41-minute order is borderline: flagged by one rule only. With ten "
            rf"orders, $S^2$ has a relative standard deviation of about 47\% even for normal data, and more with heavy "
            rf"tails, so $S = {f1(S)}$ is rough.",
            self.tier, title="Report", width=11.5, size=th.SIZE_SMALL,
        )
        col = VGroup(ax, report).arrange(DOWN, buff=0.5)
        self.place(col)
        pts = dots(ax, ORDERS[:8], color=th.INK)
        far = dots(ax, ORDERS[8:], color=th.BAD)
        y0, y1 = 0.35, 0.75
        box = Polygon(ax.c2p(Q1_7, y0), ax.c2p(Q3_7, y0), ax.c2p(Q3_7, y1), ax.c2p(Q1_7, y1), color=self.color,
                      stroke_width=2.5, fill_color=th.tint(self.color, 0.2), fill_opacity=1)
        mline = Line(ax.c2p(MED, y0), ax.c2p(MED, y1), color=self.color, stroke_width=4)
        with self.narrate(
            "Finally, back to the ten deliveries, summarised the way this lecture suggests. "
            "The median is 25 minutes, with quartiles of 21.25 and 28.5 under NumPy's default rule. "
            "The mean is 30, pulled up by one 74-minute order that lies past every fence. "
            "Its z-score of 2.61 looks modest, but it is close to the largest possible in a sample of ten. "
            "The 41-minute order is borderline: one rule flags it and three do not. "
            "And with only ten orders, the sample variance has a relative standard deviation of about 47 "
            "per cent even for normal data, and more with heavy tails, so the standard deviation of 16.8 is a rough "
            "figure."
        ) as t:
            self.play(Create(ax), FadeIn(pts), FadeIn(far), DrawBorderThenFill(box), Create(mline), run_time=1.2)
            t.wait_until("The median is 25")
            self.play(FadeIn(report, shift=UP * 0.1), run_time=0.8)
