"""Chapter 13, advanced undergraduate tier: judging estimators in practice.

A longer lecture that follows the undergraduate pages and their deep file.
It teaches what neither the undergraduate lecture (bias, variance, mean
squared error, the mean against the median under normality, consistency by
Chebyshev, S^2, the method of moments, the divisor n + 1 for normal data) nor
the postgraduate lecture (loss, risk, Bayes and minimax rules, admissibility,
James-Stein, Hodges) covers: where the median's precision comes from, scoring
estimators by simulation, consistency apart from unbiasedness, the best
divisor for a variance under any population, and the uniform endpoint, where
the method of moments wastes the data.

Numbers (checked with numpy and scipy; simulations use the seeds named):

- Foundations: X ~ Bin(10, 0.3). X/n: bias 0, variance = MSE = 0.0210.
  (X + 1)/(n + 2): mean 4/12 = 0.3333, bias 0.0333, variance 2.1/144 =
  0.01458, MSE 0.01569. The two MSE curves cross at p = 0.138 and 0.862;
  at p = 0.05 the MSEs are 0.00475 and 0.00892.
- Median as a count: 11 logistic draws (seed 1303). Asymptotic law
  sqrt(n)(M_n - m) -> N(0, 1/(4 f(m)^2)). Normal: f(0) = 0.399, so
  1/(4 f^2) = pi/2 = 1.571. Laplace with variance 1: f(0) = 1/sqrt(2) =
  0.707, n x median variance 0.5.
- Logistic, scale 1, n = 51, 20,000 samples (seed 1301): f(0) = 1/4,
  predicted SD sqrt(4/51) = 0.280; simulated SD 0.280.
- Table, n Var(mean), n x median variance, ratio Var(mean)/Var(median):
  normal 1, 1.571, 0.637; logistic 3.290, 4, 0.822; uniform(0,1) 0.0833,
  0.25, 0.333; Laplace scale 1: 2, 1, 2; t3: 3, 1.851, 1.621; Cauchy:
  infinite, 2.467.
- t family: ratio nu/(nu - 2) x 4 f_nu(0)^2 = 2.62 at 2.5, 1.62 at 3, 1.125
  at 4, 0.96 at 5, 0.757 at 10; it equals 1 at nu = 4.68 and tends to
  2/pi = 0.637.
- Half uniform(-2,-1), half uniform(1,2), n = 101, 20,000 samples (seed
  1302): 50.0% of medians above 0; quartiles -1.07 and 1.07.
- Simulation, n = 20, 20,000 samples (seed 1310), MSE (Monte Carlo SE):
  normal: mean 0.0501 (0.0005), median 0.0723 (0.0007), 10% trimmed 0.0524
  (0.0005); t3: 0.1483 (0.0028), 0.0905 (0.0009), 0.0851 (0.0009);
  contaminated 0.9 N(0,1) + 0.1 N(0,25): 0.1671 (0.0019), 0.0870 (0.0009),
  0.0742 (0.0008). Theory: 1/20 = 0.05, 3/20 = 0.15, 3.4/20 = 0.17.
  Median/mean in the normal row 1.44 (pi/2 = 1.571 for large n). Relative
  to the best in each row, worst cases: mean 2.25, median 1.44, trimmed
  1.05. Running estimate for the normal median: 0.0528 after 10, 0.0622
  after 100, 0.0681 after 1,000, 0.0723 after 20,000.
- Trim curves (trim 0 to 0.45 by 0.05): normal minimum at 0 (0.0501);
  t3 minimum 0.0790 at 0.25; contaminated minimum 0.0705 at 0.15. Trim 0.45
  at n = 20 is the median.
- Paired comparison, normal row: mean minus trimmed = -0.0023 with paired
  Monte Carlo SE 0.00017; separate SEs about 0.0005 each, unpaired SE
  0.0007.
- Consistency: exponential mean 2, eps = 0.5. P(|X1 - 2| > 0.5) = 0.814
  exactly. Mean (seed 1320, 10,000 samples): 0.58 at n = 5, 0.069 at 50,
  0.000 at 500.
- Uniform maximum: bias -theta/(n+1); P(X_(n) <= theta - eps) =
  (1 - eps/theta)^n; theta = 90, eps = 5: 0.633 at n = 8, 0.026 at n = 64.
- T_n = mean w.p. 1 - 1/n, n w.p. 1/n, N(0,1) data: P(|T_n| > 0.1) =
  0.78, 0.32, 0.0026, 0.0001 at n = 10, 100, 1000, 10000; MSE = n + (n-1)/n^2
  = 10.09, 100.01, 1000.0, 10000.0.
- Kurtosis: normal 3, Laplace 6, uniform 1.8, t5 9. Var(S^2)/sigma^4 =
  2/(n-1) + (kappa-3)/n; at n = 8: 0.286 (normal), 0.661 (Laplace).
  Simulated, 40,000 samples (seed 1330 Laplace, seed 1331 normal): 0.677
  and 0.288.
- Best divisor 1/c* = (n^2 - 2n + 3 + kappa(n-1))/n at n = 8: 7.25 at
  kappa = 1, 7.95 (uniform), 9 (normal), 11.63 (Laplace), 14.25 (t5).
- Exact MSE/sigma^4 at n = 8, divisors 7, 8, 9, best: normal 0.2857,
  0.2344, 0.2222, 0.2222; Laplace 0.6607, 0.5215, 0.4491, 0.3978; uniform
  0.1357, 0.1195, 0.1315, 0.1195; t5 1.0357, 0.8086, 0.6759, 0.5088.
  Relative to S^2 at divisor 9: normal 0.778, Laplace 0.680, uniform 0.969;
  uniform at divisor 8: 0.881; Laplace at its best: 0.602.
- Crossing waits (s): 23, 85, 81, 29, 42, 34, 21, 82; mean 49.625, 2 x mean
  = 99.25, maximum 85, (9/8) x 85 = 95.625, (10/9) x 85 = 94.44.
- Maximum, theta = 90, n = 8: mean 80. Var(2 mean) = theta^2/(3n), Var of
  (n+1)/n X_(n) = theta^2/(n(n+2)), ratio (n+2)/3 = 3.33. SDs 18.4 and
  10.1 at n = 8; 6.50 and 1.38 at n = 64. Simulated (seed 1342, 20,000
  samples): 18.3 and 10.1 at n = 8; (seed 1343) 6.54 and 1.40 at n = 64.
- Impossible estimates: waits 8, 49, 84, 48, 6, 23, 39, 54, 2 x mean =
  77.75 < 84. P(2 mean < X_(n)) (seed 1344, 20,000 samples): 0.26 at
  n = 8, 0.41 at n = 64, 0.47 at n = 512; the limit is 1/2.
- MSE/theta^2 at n = 8: 2 mean 0.0417, X_(n) 0.0222, (n+1)/n X_(n) 0.0125,
  (n+2)/(n+1) X_(n) 0.0123.
- Gamma shape, MoM against MLE asymptotic variance ratio
  [1/(psi'(a) - 1/a)] / [2a(a+1)]: 0.227 at 0.5, 0.57 at 2, 0.880 at 10,
  0.957 at 30.
- Worked example, 12 readings (mg): 0.4, -0.3, 0.1, 0.6, -0.2, 0.3, 0.0,
  0.5, -0.4, 0.2, 0.7, 3.6. Mean 0.458, median 0.25, 10% trimmed mean (one
  value cut from each end) 0.23, mean without 3.6 0.173.
"""

from manim import *
from scipy import optimize, stats
from scipy.special import polygamma

import kit
from kit import theme as th

# Foundations -----------------------------------------------------------------

N_B, P_B = 10, 0.3


def mse_prop(p):
    return p * (1 - p) / N_B


def bias_add(p):
    return (N_B * p + 1) / (N_B + 2) - p


def var_add(p):
    return N_B * p * (1 - p) / (N_B + 2) ** 2


def mse_add(p):
    return var_add(p) + bias_add(p) ** 2


CROSS_LO = optimize.brentq(lambda q: mse_prop(q) - mse_add(q), 0.001, 0.3)
CROSS_HI = optimize.brentq(lambda q: mse_prop(q) - mse_add(q), 0.7, 0.999)

# The median's precision ------------------------------------------------------

LOGIS_11 = np.sort(kit.rng(1303).logistic(size=11))
_r = kit.rng(1301)
LOGIS_MED = np.median(_r.logistic(size=(20000, 51)), axis=1)
LOGIS_SD = float(LOGIS_MED.std())
LOGIS_PRED = float(np.sqrt(4 / 51))


def t_ratio(nu):
    return nu / (nu - 2) * 4 * stats.t.pdf(0, nu) ** 2


T_CROSS = optimize.brentq(lambda v: t_ratio(v) - 1, 3, 10)
T_TOP = optimize.brentq(lambda v: t_ratio(v) - 3, 2.05, 3)

_r = kit.rng(1302)
_sign = np.where(_r.random((20000, 101)) < 0.5, -1.0, 1.0)
BIMODAL_MED = np.median(_sign * (1 + _r.random((20000, 101))), axis=1)
BIMODAL_UP = float((BIMODAL_MED > 0).mean())

# Scoring by simulation -------------------------------------------------------

N_S, REPS = 20, 20000
_r = kit.rng(1310)
POPS = {
    "normal": _r.standard_normal((REPS, N_S)),
    "t3": _r.standard_t(3, (REPS, N_S)),
    "cont": np.where(_r.random((REPS, N_S)) < 0.9, 1.0, 5.0) * _r.standard_normal((REPS, N_S)),
}
EST = {}
for _k, _x in POPS.items():
    EST[_k] = {
        "mean": _x.mean(1),
        "median": np.median(_x, 1),
        "trim": stats.trim_mean(_x, 0.1, axis=1),
    }
MSE = {k: {e: float(np.mean(v**2)) for e, v in d.items()} for k, d in EST.items()}
MCSE = {k: {e: float(np.std(v**2) / np.sqrt(REPS)) for e, v in d.items()} for k, d in EST.items()}
REL = {k: {e: MSE[k][e] / min(MSE[k].values()) for e in MSE[k]} for k in MSE}
WORST = {e: max(REL[k][e] for k in REL) for e in ("mean", "median", "trim")}
TRIMS = np.round(np.arange(0, 0.46, 0.05), 2)
TRIM_CURVE = {k: [float(np.mean(stats.trim_mean(x, a, axis=1) ** 2)) for a in TRIMS] for k, x in POPS.items()}
_sq = EST["normal"]["median"] ** 2
RUNNING = np.cumsum(_sq) / np.arange(1, REPS + 1)
_d = EST["normal"]["mean"] ** 2 - EST["normal"]["trim"] ** 2
PAIR_DIFF = float(_d.mean())
PAIR_SE = float(_d.std() / np.sqrt(REPS))
UNPAIR_SE = float(np.hypot(MCSE["normal"]["mean"], MCSE["normal"]["trim"]))

# Consistency -----------------------------------------------------------------

P_X1 = float(1 - (stats.expon.cdf(2.5, scale=2) - stats.expon.cdf(1.5, scale=2)))
_r = kit.rng(1320)
P_XBAR = {n: float((np.abs(_r.exponential(2, (10000, n)).mean(1) - 2) > 0.5).mean()) for n in (5, 50, 500)}


def tn_miss(n):
    return (1 - 1 / n) * 2 * stats.norm.sf(0.1 * np.sqrt(n)) + 1 / n


def tn_mse(n):
    return n + (n - 1) / n**2


# Variance divisors -----------------------------------------------------------

N_V = 8
KAPPA = {"normal": 3.0, "laplace": 6.0, "uniform": 1.8, "t5": 9.0}


def var_w(n, k):
    return ((n - 1) ** 2 * (k - 1) + 2 * (n - 1)) / n


def mse_c(c, n, k):
    return c * c * var_w(n, k) + (c * (n - 1) - 1) ** 2


def c_star(n, k):
    return n / (n * n - 2 * n + 3 + k * (n - 1))


def var_s2(n, k):
    return 2 / (n - 1) + (k - 3) / n


_x = kit.rng(1330).laplace(0, 1 / np.sqrt(2), (40000, N_V))
S2_LAP = _x.var(1, ddof=1)
_x = kit.rng(1331).standard_normal((40000, N_V))
S2_NORM = _x.var(1, ddof=1)

# The uniform endpoint --------------------------------------------------------

WAITS = np.array([23, 85, 81, 29, 42, 34, 21, 82], dtype=float)
WAITS_BAD = np.array([8, 49, 84, 48, 6, 23, 39, 54], dtype=float)
THETA = 90.0


def _uniform_sim(seed, n, reps=20000):
    x = kit.rng(seed).uniform(0, THETA, (reps, n))
    return 2 * x.mean(1), (n + 1) / n * x.max(1), x.max(1)


MOM8, MAX8, _ = _uniform_sim(1342, 8)
MOM64, MAX64, _ = _uniform_sim(1343, 64)
_r = kit.rng(1344)
P_IMPOSSIBLE = {}
for _n in (8, 64, 512):
    _u = _r.uniform(0, THETA, (20000, _n))
    P_IMPOSSIBLE[_n] = float((2 * _u.mean(1) < _u.max(1)).mean())


def gamma_ratio(a):
    return (1 / (polygamma(1, a) - 1 / a)) / (2 * a * (a + 1))


# Worked example --------------------------------------------------------------

READINGS = np.array([0.4, -0.3, 0.1, 0.6, -0.2, 0.3, 0.0, 0.5, -0.4, 0.2, 0.7, 3.6])
R_MEAN = float(READINGS.mean())
R_MED = float(np.median(READINGS))
R_TRIM = float(stats.trim_mean(READINGS, 0.1))
R_CLEAN = float(READINGS[:-1].mean())


# Helpers ---------------------------------------------------------------------


def f2(v, d=2):
    return f"{v:.{d}f}"


def num_axes(x_range, y_range, width, height, xnums=(), ynums=(), xfmt=None, yfmt=None, x_label=None,
             y_label=None, show_y_axis=True):
    """kit.axes with separately formatted x and y tick numbers."""
    ax = kit.axes(x_range, y_range, width=width, height=height, show_y_axis=show_y_axis)
    labs = VGroup()
    for v in xnums:
        s = xfmt(v) if xfmt else f"{v:g}"
        labs.add(kit.math_label(s, size=th.SIZE_LABEL - 2).next_to(ax.c2p(v, y_range[0]), DOWN, buff=0.16))
    for v in ynums:
        s = yfmt(v) if yfmt else f"{v:g}"
        labs.add(kit.math_label(s, size=th.SIZE_LABEL - 2).next_to(ax.c2p(x_range[0], v), LEFT, buff=0.14))
    ax.add(labs)
    if x_label:
        xl = kit.math_label(x_label, size=th.SIZE_LABEL)
        xl.next_to(ax.c2p(x_range[1], y_range[0]), DOWN, buff=0.55 if xnums else 0.2)
        xl.align_to(ax.c2p(x_range[1], y_range[0]), RIGHT)
        ax.add(xl)
    if y_label:
        yl = kit.math_label(y_label, size=th.SIZE_LABEL)
        yl.next_to(ax.c2p(x_range[0], y_range[1]), UP, buff=0.15)
        ax.add(yl)
    return ax


def polyline(ax, xs, ys, color, stroke=th.STROKE_CURVE):
    m = VMobject(color=color, stroke_width=stroke)
    m.set_points_as_corners([ax.c2p(x, y) for x, y in zip(xs, ys)])
    return m


def hline(ax, y, x0, x1, color=th.INK_4, stroke=2.0):
    return DashedLine(ax.c2p(x0, y), ax.c2p(x1, y), color=color, stroke_width=stroke)


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "What makes an estimator good, going further. "
                "You have several recipes for guessing a parameter. Which do you use?"
            )
        )
        self.recap()
        self.two_guesses()
        self.crossing_mse()
        self.plan()
        # Where the median's precision comes from.
        self.median_as_count()
        self.taylor_count()
        self.median_limit()
        self.median_check()
        self.tails_decide()
        self.t_family()
        self.flat_centre()
        # Scoring estimators by simulation.
        self.mse_by_simulation()
        self.three_populations()
        self.risk_table()
        self.check_theory()
        self.insurance()
        self.trim_curve()
        self.paired()
        # Consistency apart from unbiasedness.
        self.two_properties()
        self.first_observation()
        self.biased_max()
        self.rare_disaster()
        self.moments_consistent()
        # The best divisor for a variance.
        self.kurtosis()
        self.var_w()
        self.var_check()
        self.best_divisor()
        self.always_shrink()
        self.divisor_table()
        self.tuned_loses()
        # The uniform endpoint.
        self.crossing_waits()
        self.max_law()
        self.unbiased_max()
        self.two_rates()
        self.impossible()
        self.min_mse_max()
        self.gamma_waste()
        # Worked example.
        self.worked_data()
        self.worked_estimates()
        self.worked_choice()
        self.checklist()
        self.closing_slide(
            [
                r"The median's precision is set by $f(m)$, the mean's by $\sigma^2$: tails decide.",
                r"When algebra runs out, estimate mean squared error by simulation, on shared samples.",
                r"Unbiased and consistent are separate; $\operatorname{MSE} \to 0$ is sufficient, not necessary.",
                r"Shrinking $S^2$ always lowers its error; how much depends on the kurtosis.",
                r"Moment estimators can waste data: the uniform maximum converges at rate $1/n$.",
            ],
            narration=(
                "Here is what to keep. "
                "The median's precision is set by the density at the centre, and the mean's by the variance, "
                "so the tails decide between them. "
                "When the algebra runs out, estimate mean squared error by simulation, and compare estimators "
                "on the same samples. "
                "Unbiased and consistent are separate properties, and a mean squared error that goes to zero is "
                "enough for consistency but not needed. "
                "Shrinking the sample variance always lowers its error when the fourth moment is finite, and the "
                "right amount depends on the kurtosis. "
                "And the method of moments can waste data: for a uniform endpoint, the maximum converges far "
                "faster than twice the mean. "
                "The next chapter meets a single principle that produces an estimator for almost any model."
            ),
            stepping_up=(
                r"The postgraduate lecture replaces squared error with a general loss, and asks what "
                r"\textit{best} can mean when risk functions cross."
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
                  r"Bias, variance, and mean squared error; the mean against the median for normal data; "
                  r"consistency by Chebyshev; why $S^2$ divides by $n-1$; the method of moments; dividing by "
                  r"$n+1$ for a normal variance.")
        pg = card("Postgraduate lecture", th.tier_color("postgrad"),
                  r"Loss and risk functions, and why they cross; Bayes and minimax rules; admissibility and "
                  r"James--Stein; Hodges' estimator and what efficiency must mean.")
        me = card("This lecture", self.color,
                  r"Further material: where the median's precision comes from; scoring estimators by simulation; "
                  r"consistency apart from unbiasedness; the best divisor for any population; when the method "
                  r"of moments wastes data.",
                  filled=True)
        tallest = max(c[1].height for c in (ug, pg, me)) + 0.6
        for c in (ug, pg, me):
            c[0].stretch_to_fit_height(tallest)
            c[1].align_to(c[0], UP).shift(DOWN * 0.3)
        row = VGroup(ug, pg, me).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        foot = kit.prose(r"\textit{Basics unfamiliar? First watch the undergraduate slides ``Mean squared error: "
                         r"one number'' and ``A biased estimator that wins''.}", size=th.SIZE_LABEL,
                         color=th.INK_3, width=12.5)
        col = VGroup(row, foot).arrange(DOWN, buff=0.35)
        self.place(col)
        with self.narrate(
            "Here is where this lecture sits. "
            "The undergraduate lecture covers bias, variance, and mean squared error, compares the mean with the "
            "median for normal data, proves consistency through Chebyshev's inequality, and explains why S² "
            "divides by n minus 1. "
            "It also fits a gamma by the method of moments, and shows that for normal data a biased divisor beats "
            "the unbiased one. "
            "The postgraduate lecture covers the theory of choosing: loss and risk functions that cross, Bayes "
            "and minimax rules, admissibility, Stein's paradox, and Hodges' estimator. "
            "This lecture goes further. "
            "It asks what makes an estimator good when the data are not normal, and when the algebra runs out. "
            "If mean squared error is unfamiliar, watch the undergraduate slides called mean squared error, one "
            "number, and a biased estimator that wins, then come back. "
            "The next two slides rebuild the minimum you need."
        ) as t:
            t.wait_until("The undergraduate lecture covers")
            self.play(FadeIn(ug, shift=UP * 0.1), run_time=0.8)
            t.wait_until("The postgraduate lecture covers")
            self.play(FadeIn(pg, shift=UP * 0.1), run_time=0.8)
            t.wait_until("This lecture goes")
            self.play(FadeIn(me, shift=UP * 0.1), run_time=0.8)
            t.wait_until("If mean squared error")
            self.play(FadeIn(foot), run_time=0.7)

    def two_guesses(self):
        self.slide("two-guesses", "Two rules for one proportion",
                   book_section="s-bias-variance-and-mean-squared-error")
        ks = np.arange(N_B + 1)
        pmf = stats.binom.pmf(ks, N_B, P_B)

        def panel(values, color, tex):
            ax = kit.axes([0, 1, 0.1], [0, 0.3, 0.1], width=6.4, height=1.6, show_y_axis=False,
                          x_numbers=[0, 0.2, 0.4, 0.6, 0.8, 1.0], decimals=1)
            bars = VGroup()
            for v, h in zip(values, pmf):
                lo, hi = ax.c2p(v - 0.018, 0), ax.c2p(v + 0.018, h)
                bars.add(Rectangle(width=hi[0] - lo[0], height=max(hi[1] - lo[1], 1e-3), fill_color=color,
                                   fill_opacity=0.45, stroke_color=color, stroke_width=1.5)
                         .move_to([(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, 0]))
            mean = float(np.sum(values * pmf))
            truth = kit.vline(ax, P_B, 0.3, color=th.INK)
            mline = Line(ax.c2p(mean, 0), ax.c2p(mean, 0.3), color=color, stroke_width=3)
            name = kit.math_label(tex, color=color, size=th.SIZE_LABEL).next_to(ax.c2p(1.0, 0.28), LEFT, buff=0)
            g = VGroup(ax, bars, truth, mline, name)
            g.parts = (ax, bars, truth, mline, name)
            return g

        top = panel(ks / N_B, th.INK_3, r"X/n")
        bot = panel((ks + 1) / (N_B + 2), self.color, r"(X+1)/(n+2)")
        plots = VGroup(top, bot).arrange(DOWN, buff=0.55)
        ptag = kit.math_label(r"p = 0.3", color=th.INK).next_to(top.parts[2], UP, buff=0.08)
        plots.add(ptag)
        tab = kit.table(
            [
                [r"$X/n$", "$0$", f"${mse_prop(P_B):.4f}$", f"${mse_prop(P_B):.4f}$"],
                [r"$(X+1)/(n+2)$", f"${bias_add(P_B):.4f}$", f"${var_add(P_B):.4f}$", f"${mse_add(P_B):.4f}$"],
            ],
            header=["rule", "bias", "variance", "MSE"], align=["l", "r", "r", "r"], size=th.SIZE_SMALL,
        )
        f = kit.formula(r"\operatorname{MSE} = \operatorname{Var} + \operatorname{Bias}^2", size=th.SIZE_MATH_SMALL)
        side = VGroup(f, tab).arrange(DOWN, buff=0.5)
        group = VGroup(plots, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        with self.narrate(
            "Start with a fresh example. "
            "A clinic treats 10 patients, and X of them respond. "
            "You want the response probability, p. "
            "The obvious rule is X over n, the observed proportion. "
            "A second rule adds one success and one failure before dividing: X plus one, over n plus two. "
            "Suppose the true p is 0.3, and look at each rule's sampling distribution. "
            "The plain proportion is centred on the truth, so it is unbiased. "
            "The second rule is pulled towards one half, so it has a bias of about 0.033. "
            "But it scatters less, because it divides by a bigger number. "
            "Mean squared error is variance plus squared bias, and it settles the contest. "
            "The second rule scores 0.016. "
            "The plain proportion scores 0.021, so the biased rule wins at this p."
        ) as t:
            self.play(Create(top.parts[0]), Create(bot.parts[0]), run_time=0.8)
            t.wait_until("The obvious rule")
            self.play(FadeIn(top.parts[1]), FadeIn(top.parts[4]), run_time=0.8)
            t.wait_until("A second rule")
            self.play(FadeIn(bot.parts[1]), FadeIn(bot.parts[4]), run_time=0.8)
            t.wait_until("Suppose the true p")
            self.play(Create(top.parts[2]), Create(bot.parts[2]), FadeIn(ptag), run_time=0.8)
            t.wait_until("The plain proportion is centred")
            self.play(Create(top.parts[3]), FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])),
                      FadeIn(VGroup(*tab.cells[1][:2])), run_time=0.8)
            t.wait_until("The second rule is pulled")
            self.play(Create(bot.parts[3]), FadeIn(VGroup(*tab.cells[2][:2])), run_time=0.8)
            t.wait_until("But it scatters")
            self.play(FadeIn(tab.cells[1][2]), FadeIn(tab.cells[2][2]), run_time=0.7)
            t.wait_until("Mean squared error is variance")
            self.play(Write(f), run_time=0.9)
            t.wait_until("The second rule scores")
            self.play(FadeIn(tab.cells[2][3]), run_time=0.6)
            t.wait_until("The plain proportion scores")
            self.play(FadeIn(tab.cells[1][3]), run_time=0.6)

    def crossing_mse(self):
        self.slide("crossing-mse", "Which rule wins depends on p",
                   book_section="s-relative-efficiency-and-the-mean-versus-the-median")
        ax = num_axes([0, 1, 0.1], [0, 0.03, 0.005], 7.0, 4.0, xnums=[0, 0.2, 0.4, 0.6, 0.8, 1.0],
                      ynums=[0, 0.01, 0.02, 0.03], xfmt=lambda v: f"{v:.1f}", yfmt=lambda v: f"{v:.2f}",
                      x_label="p", y_label=r"\operatorname{MSE}")
        side = VGroup(
            kit.formula(r"\operatorname{eff}(\hat\theta_1, \hat\theta_2) = "
                        r"\frac{\operatorname{MSE}(\hat\theta_2)}{\operatorname{MSE}(\hat\theta_1)}",
                        size=th.SIZE_MATH_SMALL),
            kit.prose(r"Above 1: $\hat\theta_1$ is better. Here the ratio depends on $p$.", size=th.SIZE_SMALL,
                      width=4.6),
            kit.prose(r"Crossings at $p \approx 0.14$ and $0.86$.", size=th.SIZE_SMALL, width=4.6,
                      color=th.INK_3),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        c1 = ax.plot(mse_prop, x_range=[0, 1, 0.005], color=th.INK_3, stroke_width=th.STROKE_CURVE)
        c2 = ax.plot(mse_add, x_range=[0, 1, 0.005], color=self.color, stroke_width=th.STROKE_CURVE)
        l1 = kit.math_label(r"X/n", color=th.INK_3).next_to(ax.c2p(0.5, mse_prop(0.5)), UP, buff=0.12)
        l2 = kit.math_label(r"(X+1)/(n+2)", color=self.color).next_to(ax.c2p(0.5, mse_add(0.5)), DOWN, buff=0.15)
        marks = VGroup(*[kit.vline(ax, v, mse_prop(v), color=th.BAD) for v in (CROSS_LO, CROSS_HI)])
        dot = Dot(ax.c2p(P_B, mse_add(P_B)), radius=0.07, color=self.color)
        with self.narrate(
            "Let p vary across its whole range. "
            "The grey curve is the plain proportion. "
            "The blue curve is the shrunken rule. "
            "In the middle, the shrunken rule wins, and the clinic's p of 0.3 sits in that region. "
            "Near zero or one, its pull towards one half costs more than it saves. "
            "The curves cross at about 0.14. "
            "By symmetry they cross again at about 0.86. "
            "The ratio of two mean squared errors is called the relative efficiency, and here it changes with p. "
            "Much of this lecture is about rankings like this one: when they hold, and when they flip."
        ) as t:
            self.play(Create(ax), run_time=0.8)
            t.wait_until("The grey curve")
            self.play(Create(c1), FadeIn(l1), run_time=1.0)
            t.wait_until("The blue curve")
            self.play(Create(c2), FadeIn(l2), run_time=1.0)
            t.wait_until("In the middle")
            self.play(FadeIn(dot, scale=0.5), run_time=0.5)
            t.wait_until("The curves cross")
            self.play(Create(marks[0]), FadeIn(side[2]), run_time=0.7)
            t.wait_until("By symmetry")
            self.play(Create(marks[1]), run_time=0.6)
            t.wait_until("The ratio of two")
            self.play(Write(side[0]), FadeIn(side[1]), run_time=1.0)

    def plan(self):
        self.slide("plan", "Five questions about judging estimators", book_section="s-what-you-already-know")
        rows = kit.bullets(
            [
                r"Where does the median's precision come from, and when does it beat the mean?",
                r"How do you score estimators when the algebra runs out?",
                r"Are unbiased and consistent the same thing?",
                r"What is the best divisor for a variance when the data are not normal?",
                r"When does the method of moments waste the data?",
            ],
            size=th.SIZE_BODY,
            width=11.5,
            marker_color=self.color,
        )
        foot = kit.prose(r"\textit{A worked example at the end puts the first two to use.}", size=th.SIZE_SMALL,
                         color=th.INK_3, width=None)
        col = VGroup(rows, foot).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Five questions organise the rest of the lecture. "
            "First, where does the median's precision come from, and when does it beat the mean? "
            "Second, how do you score estimators when there is no formula for their error? "
            "Third, are unbiased and consistent the same thing? "
            "Fourth, what is the best divisor for a sample variance when the data are not normal? "
            "Fifth, when does the method of moments throw information away? "
            "A worked example at the end puts the first two to use."
        ) as t:
            for row, frag in zip(rows, ["First, where", "Second, how", "Third, are", "Fourth, what", "Fifth, when"]):
                t.wait_until(frag)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("A worked example")
            self.play(FadeIn(foot), run_time=0.6)

    # The median's precision --------------------------------------------------

    def median_as_count(self):
        self.slide("median-as-count", "The median is decided by a count",
                   book_section="s-the-median-s-variance-derived-from-a-binomial-count")
        ax = kit.axes([-4, 4, 1], [0, 0.3, 0.1], width=8.0, height=3.2, show_y_axis=False,
                      x_numbers=[-4, -2, 0, 2, 4], x_label="x")
        dens = kit.density(ax, stats.logistic.pdf, color=th.INK_4, fill_opacity=0.08)
        dots = kit.dots_on_axis(ax, LOGIS_11, color=th.INK, radius=0.09, y=0.012)
        med = Dot(ax.c2p(LOGIS_11[5], 0.012), radius=0.12, color=self.color)
        f1 = kit.formula(r"M_n \le a \iff N(a) \ge \tfrac{n+1}{2}", size=th.SIZE_MATH_SMALL)
        f2_ = kit.formula(r"N(a) = \#\{i : X_i \le a\} \sim \operatorname{Bin}\big(n, F(a)\big)",
                          size=th.SIZE_MATH_SMALL)
        side = VGroup(f1, f2_).arrange(RIGHT, buff=0.8)
        col = VGroup(ax, side).arrange(DOWN, buff=0.6)
        group = VGroup(col, dens, dots, med)
        self.place(group)
        a = ValueTracker(-2.5)

        def thresh():
            x = a.get_value()
            k = int(np.sum(LOGIS_11 <= x))
            col_ = self.color if k >= 6 else th.ORANGE
            ln = Line(ax.c2p(x, 0), ax.c2p(x, 0.29), color=col_, stroke_width=3)
            tag = kit.math_label(rf"a,\ N(a) = {k}", color=col_).next_to(ln.get_top(), UP, buff=0.08)
            return VGroup(ln, tag)

        mover = always_redraw(thresh)
        with self.narrate(
            "The first question starts with a trick that turns the median into a count. "
            "Here are 11 readings from a smooth, symmetric population. "
            "Their median is the sixth smallest, marked in blue. "
            "Pick any cut-off, a, and count how many readings fall at or below it. "
            "Slide the cut-off to the right, and the count climbs. "
            "The median sits at or below a exactly when the count reaches six, a majority. "
            "And the count is binomial: n readings, each below a with probability F of a. "
            "So a question about the median becomes a question about a binomial count."
        ) as t:
            self.play(Create(ax), FadeIn(dens), run_time=0.8)
            t.wait_until("Here are 11")
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in dots], lag_ratio=0.12), run_time=1.2)
            t.wait_until("Their median")
            self.play(FadeIn(med, scale=0.5), run_time=0.6)
            t.wait_until("Pick any cut-off")
            self.add(mover)
            t.wait_until("Slide the cut-off")
            self.play(a.animate.set_value(0.6), run_time=max(2.0, t.until("The median sits") - 0.2), rate_func=linear)
            self.play(FadeIn(f1), run_time=0.8)
            t.wait_until("And the count")
            self.play(FadeIn(f2_), run_time=0.8)

    def taylor_count(self):
        self.slide("taylor-count", "A binomial count, nudged off one half",
                   book_section="s-the-median-s-variance-derived-from-a-binomial-count")
        d = kit.Derivation([
            r"P\Big(M_n \le m + \tfrac{t}{\sqrt n}\Big) &= P\Big(N_n \ge \tfrac{n+1}{2}\Big)",
            r"p_n = F\Big(m + \tfrac{t}{\sqrt n}\Big) &\approx \tfrac12 + \frac{f(m)\,t}{\sqrt n}",
            r"\frac{\tfrac{n+1}{2} - np_n}{\sqrt{np_n(1-p_n)}} &\approx \frac{-\sqrt n\, f(m)\, t}{\sqrt n/2} "
            r"= -2f(m)\,t",
            r"P\Big(M_n \le m + \tfrac{t}{\sqrt n}\Big) &\to 1 - \Phi\big(-2f(m)t\big) = \Phi\big(2f(m)\,t\big)",
        ])
        cond = kit.prose(r"Needs $f(m) > 0$ and $f$ continuous at the median $m$; $n$ odd for simplicity.",
                         size=th.SIZE_SMALL, width=None, color=th.INK_3)
        col = VGroup(d, cond).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Apply the trick at a cut-off a little above the population median m: m plus t over root n. "
            "The median is below that point when the binomial count reaches half the sample. "
            "Each reading falls below the cut-off with probability F there. "
            "A first-order Taylor step gives one half, plus the density at the median times t over root n. "
            "Standardise the count. "
            "The required count sits about root n times f of m times t below its mean, and the count's standard "
            "deviation is about root n over two. "
            "So the standardised threshold tends to minus two f of m times t. "
            "By the central limit theorem the probability tends to Φ of two f of m times t. "
            "This needs a positive density at the median, continuous there."
        ) as t:
            self.play(d.show(0), run_time=1.0)
            t.wait_until("Each reading")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("Standardise")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("By the central")
            self.play(d.show(3), run_time=1.0)
            t.wait_until("This needs")
            self.play(FadeIn(cond), run_time=0.7)

    def median_limit(self):
        self.slide("median-limit", "A tall centre means a precise median",
                   book_section="s-the-median-s-variance-derived-from-a-binomial-count")
        f = kit.formula(r"\sqrt n\,(M_n - m) \xrightarrow{d} N\!\Big(0,\ \frac{1}{4f(m)^2}\Big)",
                        size=th.SIZE_MATH_SMALL)
        chk = kit.prose(r"Normal: $f(\mu) = 1/(\sigma\sqrt{2\pi})$, so $1/(4f^2) = \pi\sigma^2/2 \approx "
                        r"1.571\,\sigma^2$.", size=th.SIZE_SMALL, width=5.4)
        side = VGroup(f, chk).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        ax = kit.axes([-3.5, 3.5, 1], [0, 0.75, 0.25], width=6.0, height=3.6, show_y_axis=False,
                      x_numbers=[-3, -2, -1, 0, 1, 2, 3], x_label="x")
        nrm = kit.density(ax, stats.norm.pdf, color=th.INK_3, fill_opacity=0.06)
        lap = kit.density(ax, lambda v: stats.laplace.pdf(v, scale=1 / np.sqrt(2)), color=self.color,
                          fill_opacity=0.12)
        leg = kit.legend([(r"\text{normal}", th.INK_3), (r"\text{Laplace}", self.color)])
        leg.next_to(ax.c2p(1.6, 0.5), RIGHT, buff=0)
        h1 = kit.math_label(r"f(0) = 0.40", color=th.INK_3).next_to(ax.c2p(0, stats.norm.pdf(0)), LEFT, buff=0.55)
        h2 = kit.math_label(r"f(0) = 0.71", color=self.color).next_to(ax.c2p(0, 1 / np.sqrt(2)), RIGHT, buff=0.2)
        group = VGroup(VGroup(ax, nrm, lap, leg, h1, h2), side).arrange(RIGHT, buff=0.6)
        note = kit.prose(r"Both have variance 1, so $\bar X$ is equally precise for both. The median is not: "
                         r"$n \times$ its variance is $1.57$ for the normal and $0.5$ for the Laplace.",
                         size=th.SIZE_SMALL, width=5.4, color=th.INK_3)
        note.next_to(side, DOWN, buff=0.45, aligned_edge=LEFT)
        self.place(VGroup(group, note))
        with self.narrate(
            "So the median, centred and scaled by root n, is approximately normal. "
            "Its variance is one over four times the squared density at the median. "
            "For a normal population that density is one over sigma root two pi, which gives π over two times σ². "
            "That is the undergraduate lecture's number, derived rather than quoted. "
            "The formula says the median's precision depends on one thing: how much probability is packed at "
            "the centre. "
            "Compare a normal and a Laplace population, both with variance one. "
            "The sample mean is equally precise for both. "
            "But the Laplace has a taller centre, so its median is more precise. "
            "Scaled by n, the median's variance is 1.57 for the normal. "
            "For the Laplace it is 0.5."
        ) as t:
            self.play(Write(f), run_time=1.2)
            t.wait_until("For a normal population")
            self.play(FadeIn(chk), run_time=0.8)
            t.wait_until("Compare a normal")
            self.play(Create(ax), FadeIn(nrm), FadeIn(lap), FadeIn(leg), run_time=1.2)
            t.wait_until("But the Laplace")
            self.play(FadeIn(h1), FadeIn(h2), run_time=0.7)
            t.wait_until("Scaled by n")
            self.play(FadeIn(note), run_time=0.7)

    def median_check(self):
        self.slide("median-check", "A simulation agrees with the formula",
                   book_section="s-the-median-s-variance-derived-from-a-binomial-count")
        edges = np.arange(-1.2, 1.2001, 0.08)
        ax = kit.axes([-1.2, 1.2, 0.2], [0, 1.6, 0.4], width=7.4, height=3.8, show_y_axis=False,
                      x_numbers=[-1.2, -0.6, 0, 0.6, 1.2], decimals=1, x_label=r"M_{51}")
        side = VGroup(
            kit.prose(r"Logistic, scale 1: $f(0) = 1/4$.", size=th.SIZE_SMALL, width=4.4),
            kit.prose(r"$20{,}000$ samples of $n = 51$.", size=th.SIZE_SMALL, width=4.4),
            kit.prose(rf"Predicted SD $\sqrt{{4/51}} = {LOGIS_PRED:.3f}$.", size=th.SIZE_SMALL, width=4.4),
            kit.prose(rf"Simulated SD ${LOGIS_SD:.3f}$.", size=th.SIZE_SMALL, width=4.4, color=self.color),
        ).arrange(DOWN, buff=0.32, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        hist = kit.RunningHistogram(ax, edges, color=self.color, fill_opacity=0.35)
        self.add(hist.bars)
        curve = ax.plot(lambda v: stats.norm.pdf(v, 0, LOGIS_PRED), x_range=[-1.2, 1.2, 0.01], color=th.INK,
                        stroke_width=3)
        with self.narrate(
            "Check the formula against a simulation. "
            "Take a logistic population with scale one. "
            "Its density at the centre is one quarter, so the formula predicts a median variance of four over n. "
            "Draw twenty thousand samples of 51, and take each sample's median. "
            "The black curve is the normal law the formula predicts, with standard deviation 0.280. "
            "The simulated medians have standard deviation 0.280 as well. "
            "At this sample size the large-sample formula is already accurate."
        ) as t:
            self.play(Create(ax), FadeIn(side[0]), run_time=0.8)
            t.wait_until("Draw twenty")
            self.play(FadeIn(side[1]), run_time=0.4)
            for c in np.array_split(LOGIS_MED, 6):
                hist.add(c)
                self.play(hist.update(), run_time=0.4)
            t.wait_until("The black curve")
            self.play(Create(curve), FadeIn(side[2]), run_time=1.0)
            t.wait_until("The simulated medians")
            self.play(FadeIn(side[3]), run_time=0.6)

    def tails_decide(self):
        self.slide("tails-decide", "Tails decide between the mean and the median",
                   book_section="s-the-median-s-variance-derived-from-a-binomial-count")
        rows = [
            ["normal", "$1$", "$1.571$", "$0.637$"],
            ["logistic, scale 1", "$3.290$", "$4$", "$0.822$"],
            [r"uniform on $(0,1)$", "$0.0833$", "$0.25$", "$0.333$"],
            ["Laplace, scale 1", "$2$", "$1$", "$2$"],
            [r"Student $t$, 3 d.f.", "$3$", "$1.851$", "$1.621$"],
            ["Cauchy, scale 1", r"$\infty$", "$2.467$", "---"],
        ]
        tab = kit.table(rows, header=["population", r"$n\operatorname{Var}(\bar X)$",
                                      r"$n \times$ median variance", r"ratio $\operatorname{Var}(\bar X)/"
                                      r"\operatorname{Var}(M_n)$"],
                        align=["l", "r", "r", "r"], size=th.SIZE_SMALL)
        note = kit.prose(r"Symmetric populations, large $n$. A ratio above 1 favours the median.",
                         size=th.SIZE_SMALL, width=None, color=th.INK_3)
        col = VGroup(tab, note).arrange(DOWN, buff=0.45)
        self.place(col)
        light = VGroup(*tab.cells[1], *tab.cells[2], *tab.cells[3])
        heavy = VGroup(*tab.cells[4], *tab.cells[5], *tab.cells[6])
        with self.narrate(
            "Put the two formulas side by side for six symmetric populations, where the mean and the median "
            "estimate the same centre. "
            "The last column divides the mean's variance by the median's, so a value above one favours the "
            "median. "
            "Light tails favour the mean. "
            "For the normal the ratio is 0.637. "
            "The uniform, with no tails at all, favours the mean by a factor of 3. "
            "Heavier tails favour the median. "
            "For the Laplace the median wins by a factor of 2. "
            "For the Cauchy the mean has no finite variance at all, while the median converges at the usual rate."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(note), run_time=0.8)
            t.wait_until("Light tails")
            self.play(FadeIn(light), run_time=0.9)
            t.wait_until("Heavier tails")
            self.play(FadeIn(heavy), run_time=0.9)
            t.wait_until("For the Laplace")
            self.play(FadeIn(kit.mark(VGroup(*tab.cells[4][3]))), FadeIn(kit.mark(VGroup(*tab.cells[5][3]))),
                      run_time=0.6)

    def t_family(self):
        self.slide("t-family", "Within one family, the ranking flips",
                   book_section="s-the-median-s-variance-derived-from-a-binomial-count")
        ax = num_axes([2, 30, 2], [0, 3, 0.5], 7.6, 3.9, xnums=[2, 5, 10, 15, 20, 25, 30], ynums=[0, 1, 2, 3],
                      x_label=r"\nu \text{ (degrees of freedom)}",
                      y_label=r"\operatorname{Var}(\bar X)/\operatorname{Var}(M_n)")
        side = VGroup(
            kit.formula(r"\frac{\nu}{\nu-2}\cdot 4 f_\nu(0)^2", size=th.SIZE_MATH_SMALL),
            kit.prose(rf"Equals 1 at $\nu \approx {T_CROSS:.2f}$.", size=th.SIZE_SMALL, width=3.8),
            kit.prose(r"Tends to $2/\pi \approx 0.637$, the normal value.", size=th.SIZE_SMALL, width=3.8,
                      color=th.INK_3),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        curve = ax.plot(t_ratio, x_range=[T_TOP, 30, 0.02], color=self.color, stroke_width=th.STROKE_CURVE)
        one = hline(ax, 1, 2, 30, color=th.INK_3)
        asym = hline(ax, 2 / np.pi, 2, 30, color=th.INK_4)
        cross = Dot(ax.c2p(T_CROSS, 1), radius=0.08, color=th.BAD)
        lab_m = kit.label("median better", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax.c2p(17, 1), UP, buff=0.12)
        lab_x = kit.label("mean better", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax.c2p(17, 2 / np.pi), DOWN,
                                                                                   buff=0.12)
        with self.narrate(
            "The Student t family shows the flip happening inside one model. "
            "The number of degrees of freedom controls the tails: few degrees of freedom means heavy tails. "
            "Here is the ratio of the mean's variance to the median's, as the degrees of freedom grow. "
            "With heavy tails the median wins comfortably. "
            "The curve crosses the dashed line at about 4.7 degrees of freedom. "
            "Beyond that the mean wins, and the ratio settles towards 0.637, the normal value. "
            "So if you are unsure whether your data have tails like a t with 3 degrees of freedom or like a "
            "normal, you are unsure which estimator is better."
        ) as t:
            self.play(Create(ax), Create(one), FadeIn(lab_m), FadeIn(lab_x), run_time=1.0)
            t.wait_until("Here is the ratio")
            self.play(Create(curve), Write(side[0]), run_time=1.6)
            t.wait_until("The curve crosses")
            self.play(FadeIn(cross, scale=0.5), FadeIn(side[1]), run_time=0.7)
            t.wait_until("Beyond that")
            self.play(Create(asym), FadeIn(side[2]), run_time=0.8)

    def flat_centre(self):
        self.slide("flat-centre", "An empty centre: the median never settles",
                   book_section="s-the-median-s-variance-derived-from-a-binomial-count")
        top = kit.axes([-2.5, 2.5, 0.5], [0, 0.6, 0.2], width=7.0, height=1.5, show_y_axis=False,
                       x_numbers=[-2, -1, 0, 1, 2])
        edges = np.arange(-1.5, 1.5001, 0.05)
        bot = kit.axes([-1.5, 1.5, 0.5], [0, 6, 2], width=7.0, height=1.9, show_y_axis=False,
                       x_numbers=[-1.5, -1, -0.5, 0, 0.5, 1, 1.5], decimals=1, x_label=r"M_{101}")
        side = VGroup(
            kit.prose(r"$f = 0$ on $(-1, 1)$: every point there is a population median.", size=th.SIZE_SMALL,
                      width=4.4),
            kit.prose(rf"$20{{,}}000$ samples of $n = 101$: ${100 * BIMODAL_UP:.0f}\%$ of medians land "
                      r"near $+1$, the rest near $-1$.", size=th.SIZE_SMALL, width=4.4),
            kit.prose(r"Not consistent for anything; the formula's $f(m)^2$ is zero.", size=th.SIZE_SMALL,
                      width=4.4, color=th.BAD),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        plots = VGroup(top, bot).arrange(DOWN, buff=0.6)
        group = VGroup(plots, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        blocks_ = VGroup(*[
            Rectangle(width=top.c2p(b, 0)[0] - top.c2p(a, 0)[0], height=top.c2p(0, 0.5)[1] - top.c2p(0, 0)[1],
                      fill_color=th.INK_3, fill_opacity=0.25, stroke_color=th.INK_3, stroke_width=2)
            .move_to(top.c2p((a + b) / 2, 0.25)) for a, b in ((-2, -1), (1, 2))
        ])
        hist = kit.RunningHistogram(bot, edges, color=self.color, fill_opacity=0.4)
        self.add(hist.bars)
        with self.narrate(
            "The formula also says when the median fails. "
            "Take a population that is half uniform from minus two to minus one, and half uniform from one to "
            "two. "
            "The density is zero in the middle, so every point between minus one and one is a population median. "
            "Draw samples of 101 and take medians. "
            "Whether the sample median lands near minus one or near plus one depends on whether more than half "
            "the sample is negative, which is a fair coin. "
            "Half the medians land near plus one. "
            "That never improves with n, so the sample median is not consistent for anything. "
            "The formula refuses too: the squared density at the median is zero, and it sits in the denominator."
        ) as t:
            self.play(Create(top), FadeIn(blocks_), run_time=0.9)
            t.wait_until("The density is zero")
            self.play(FadeIn(side[0]), run_time=0.7)
            t.wait_until("Draw samples")
            self.play(Create(bot), run_time=0.6)
            for c in np.array_split(BIMODAL_MED, 5):
                hist.add(np.clip(c, -1.499, 1.499))
                self.play(hist.update(), run_time=0.4)
            t.wait_until("Half the medians")
            self.play(FadeIn(side[1]), run_time=0.7)
            t.wait_until("The formula refuses")
            self.play(FadeIn(side[2]), run_time=0.7)

    # Scoring by simulation ---------------------------------------------------

    def mse_by_simulation(self):
        self.slide("mse-by-simulation", "Mean squared error by brute force",
                   book_section="s-scoring-the-mean-median-and-trimmed-mean-by-simulation")
        ax = num_axes([1, np.log10(REPS), 1], [0.03, 0.09, 0.01], 7.2, 3.8, xnums=[1, 2, 3, 4],
                      ynums=[0.04, 0.06, 0.08], xfmt=lambda v: f"10^{{{int(v)}}}", yfmt=lambda v: f"{v:.2f}",
                      x_label=r"R \text{ (samples)}", y_label=r"\widehat{\operatorname{MSE}}")
        side = VGroup(
            kit.formula(r"\widehat{\operatorname{MSE}} = \frac1R\sum_{r=1}^R (\hat\theta_r - \theta)^2",
                        size=th.SIZE_MATH_SMALL),
            kit.formula(r"\text{MC error} \approx \frac{\operatorname{sd}\{(\hat\theta_r - \theta)^2\}}{\sqrt R}",
                        size=th.SIZE_MATH_SMALL),
            kit.prose(rf"Median, normal data, $n = 20$: ${MSE['normal']['median']:.4f}$, Monte Carlo error "
                      rf"${MCSE['normal']['median']:.4f}$.", size=th.SIZE_SMALL, width=4.6, color=th.INK_3),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        idx = np.unique(np.geomspace(10, REPS, 300).astype(int)) - 1
        xs, ys = np.log10(idx + 1), np.clip(RUNNING[idx], 0.03, 0.09)
        tr = ValueTracker(1.0)

        def path():
            k = max(2, int(np.searchsorted(xs, tr.get_value())))
            return polyline(ax, xs[:k], ys[:k], self.color, stroke=3)

        line = always_redraw(path)
        final = hline(ax, MSE["normal"]["median"], 1, np.log10(REPS), color=th.INK_3)
        with self.narrate(
            "The second question: what if there is no formula for an estimator's error? "
            "Mean squared error is an expectation, and you can estimate any expectation by averaging. "
            "Simulate many samples from a known population, apply the estimator to each, and average the "
            "squared errors. "
            "Here is the running average for the median of 20 normal readings. "
            "After ten samples it is noticeably off. "
            "After twenty thousand it settles at 0.072. "
            "The average is itself an estimate, and its Monte Carlo error is the standard deviation of the "
            "squared errors over the root of the number of samples. "
            "Here that error is about 0.0007, small enough for the comparisons that follow."
        ) as t:
            self.play(Create(ax), FadeIn(side[0]), run_time=1.0)
            t.wait_until("Here is the running")
            self.add(line)
            self.play(tr.animate.set_value(np.log10(REPS) + 0.01), run_time=max(2.5, t.until_end("After twenty") - 0.4),
                      rate_func=linear)
            self.play(Create(final), run_time=0.5)
            t.wait_until("The average is itself")
            self.play(FadeIn(side[1]), run_time=0.8)
            t.wait_until("Here that error")
            self.play(FadeIn(side[2]), run_time=0.6)

    def three_populations(self):
        self.slide("three-populations", "Three populations, one centre",
                   book_section="s-scoring-the-mean-median-and-trimmed-mean-by-simulation")
        ax = kit.axes([-5, 5, 1], [0, 0.42, 0.1], width=7.0, height=3.6, show_y_axis=False,
                      x_numbers=[-4, -2, 0, 2, 4], x_label="x")
        cols = [th.INK_3, self.color, th.ORANGE]
        fs = [stats.norm.pdf, lambda v: stats.t.pdf(v, 3),
              lambda v: 0.9 * stats.norm.pdf(v) + 0.1 * stats.norm.pdf(v, 0, 5)]
        curves = [kit.density(ax, f, color=c, fill_opacity=0.05) for f, c in zip(fs, cols)]
        leg = kit.legend([(r"N(0,1)", cols[0]), (r"t_3", cols[1]), (r"0.9\,N(0,1) + 0.1\,N(0,25)", cols[2])])
        leg.next_to(ax, UP, buff=0.2).align_to(ax, LEFT)
        est = kit.bullets([
            r"the mean $\bar X$",
            r"the median $M_n$",
            r"the $10\%$ trimmed mean: drop the lowest and highest $10\%$, average the rest",
        ], size=th.SIZE_SMALL, width=4.6, marker_color=self.color)
        head = kit.label("Three estimators of the centre", size=th.SIZE_LABEL, color=th.INK_3, weight=SEMIBOLD)
        side = VGroup(head, est).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        group = VGroup(VGroup(leg, ax, *curves), side).arrange(RIGHT, buff=0.6)
        self.place(group)
        with self.narrate(
            "Here is a contest the algebra cannot settle at a finite sample size. "
            "Three populations, all centred at zero. "
            "A standard normal. "
            "A Student t with 3 degrees of freedom, whose tails are much heavier. "
            "And a contaminated normal: most readings are standard normal, but one in ten comes from a normal "
            "with five times the spread, like an instrument that sometimes slips. "
            "Three estimators compete: the mean, the median, and the trimmed mean, which drops the lowest and "
            "highest tenth of the sample before averaging. "
            "The trimmed mean sits between the other two."
        ) as t:
            self.play(Create(ax), run_time=0.7)
            t.wait_until("A standard normal")
            self.play(Create(curves[0].curve), FadeIn(curves[0].area), FadeIn(leg[0]), run_time=0.7)
            t.wait_until("A Student t")
            self.play(Create(curves[1].curve), FadeIn(curves[1].area), FadeIn(leg[1]), run_time=0.7)
            t.wait_until("And a contaminated")
            self.play(Create(curves[2].curve), FadeIn(curves[2].area), FadeIn(leg[2]), run_time=0.7)
            t.wait_until("Three estimators")
            self.play(FadeIn(head), LaggedStart(*[FadeIn(r, shift=RIGHT * 0.15) for r in est], lag_ratio=0.4),
                      run_time=1.6)

    def risk_table(self):
        self.slide("risk-table", "No estimator wins every row",
                   book_section="s-scoring-the-mean-median-and-trimmed-mean-by-simulation")
        names = [("normal", "normal"), ("t3", r"$t_3$"), ("cont", "contaminated")]
        rows = [[lab] + [f"${MSE[k][e]:.4f}$" for e in ("mean", "median", "trim")] for k, lab in names]
        tab = kit.table(rows, header=["population", "mean", "median", r"$10\%$ trimmed"], align=["l", "r", "r", "r"],
                        size=th.SIZE_SMALL)
        note = kit.prose(r"Estimated mean squared error, $n = 20$, $20{,}000$ samples per population.",
                         size=th.SIZE_SMALL, width=None, color=th.INK_3)
        col = VGroup(tab, note).arrange(DOWN, buff=0.5)
        self.place(col)
        best = [min(range(3), key=lambda j: MSE[k][("mean", "median", "trim")[j]]) for k, _ in names]
        marks = [kit.mark(tab.cells[i + 1][best[i] + 1]) for i in range(3)]
        with self.narrate(
            "Twenty thousand samples of 20 from each population give this table of estimated mean squared errors. "
            "Read it row by row. "
            "For normal data the mean is best, at 0.050. "
            "For the t distribution the trimmed mean is best, and the mean is worst by a long way. "
            "For the contaminated normal the trimmed mean is best again. "
            "No estimator wins every row. "
            "Each row is one point of a risk function, and choosing an estimator means weighing whole rows, not "
            "single entries."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(note), run_time=0.8)
            for i, frag in enumerate(["For normal data", "For the t distribution", "For the contaminated"]):
                t.wait_until(frag)
                self.play(FadeIn(VGroup(*tab.cells[i + 1])), FadeIn(marks[i]), run_time=0.8)

    def check_theory(self):
        self.slide("check-theory", "Check a simulation where theory exists",
                   book_section="s-scoring-the-mean-median-and-trimmed-mean-by-simulation")
        rows = [
            [r"mean, normal", f"${MSE['normal']['mean']:.4f}$", r"$1/20 = 0.0500$"],
            [r"mean, $t_3$", f"${MSE['t3']['mean']:.4f}$", r"$3/20 = 0.1500$"],
            [r"mean, contaminated", f"${MSE['cont']['mean']:.4f}$", r"$3.4/20 = 0.1700$"],
            [r"median $\div$ mean, normal", f"${MSE['normal']['median'] / MSE['normal']['mean']:.2f}$",
             r"$\pi/2 = 1.57$ (large $n$)"],
        ]
        tab = kit.table(rows, header=["quantity", "simulation", "theory"], align=["l", "r", "l"], size=th.SIZE_SMALL)
        note = kit.prose(r"Monte Carlo errors: $0.0005$ to $0.003$. The mean's error is $\sigma^2/n$ whatever "
                         r"the shape; contamination gives $\sigma^2 = 0.9 + 0.1 \times 25 = 3.4$.",
                         size=th.SIZE_SMALL, width=11.0, color=th.INK_3)
        col = VGroup(tab, note).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "Before trusting a simulation, check it where theory gives the answer. "
            "The mean's mean squared error is σ² over n for any population with finite variance. "
            "For normal data that is one twentieth. "
            "The simulation gives 0.0501. "
            "The t distribution has variance 3. "
            "So theory gives 0.15 for it. "
            "The contaminated normal has variance 3.4. "
            "Theory gives 0.17 for that one. "
            "All three agree within a few Monte Carlo errors. "
            "One entry differs from the large-sample value. "
            "For normal data at this small sample size, the median's error is 1.44 times the mean's. "
            "The large-sample ratio is π over two, about 1.57, so at small n the median does a little better "
            "than the formula suggests."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.6)
            t.wait_until("For normal data that is")
            self.play(FadeIn(VGroup(*tab.cells[1])), run_time=0.6)
            t.wait_until("The t distribution has")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.6)
            t.wait_until("The contaminated normal has")
            self.play(FadeIn(VGroup(*tab.cells[3])), run_time=0.6)
            t.wait_until("All three agree")
            self.play(FadeIn(note), run_time=0.6)
            t.wait_until("For normal data at this")
            self.play(FadeIn(VGroup(*tab.cells[4])), run_time=0.6)

    def insurance(self):
        self.slide("insurance", "The trimmed mean as insurance",
                   book_section="s-scoring-the-mean-median-and-trimmed-mean-by-simulation")
        ax = num_axes([0, 3, 1], [0, 2.5, 0.5], 7.6, 3.8, ynums=[0, 1, 2], y_label=r"\operatorname{MSE} / "
                      r"\text{best in row}")
        pops = ["normal", "t3", "cont"]
        cols = [th.INK_3, self.color, th.ORANGE]
        groups = VGroup()
        for j, e in enumerate(("mean", "median", "trim")):
            g = VGroup()
            for i, k in enumerate(pops):
                x0 = j + 0.2 + i * 0.2
                lo, hi = ax.c2p(x0, 0), ax.c2p(x0 + 0.18, REL[k][e])
                g.add(Rectangle(width=hi[0] - lo[0], height=hi[1] - lo[1], fill_color=cols[i], fill_opacity=0.5,
                                stroke_color=cols[i], stroke_width=1.5)
                      .move_to([(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, 0]))
            groups.add(g)
        names = VGroup(*[kit.label(s, size=th.SIZE_LABEL, color=th.INK_2).next_to(ax.c2p(j + 0.5, 0), DOWN, buff=0.18)
                         for j, s in enumerate(["mean", "median", "trimmed"])])
        worst = VGroup(*[kit.math_label(f"{WORST[e]:.2f}", color=th.INK).next_to(
            ax.c2p(j + 0.5, max(REL[k][e] for k in pops)), UP, buff=0.1) for j, e in enumerate(("mean", "median",
                                                                                                  "trim"))])
        one = hline(ax, 1, 0, 3, color=th.INK_3)
        leg = kit.legend([(r"\text{normal}", cols[0]), (r"t_3", cols[1]), (r"\text{contaminated}", cols[2])])
        side = VGroup(
            leg,
            kit.prose(r"Worst case over the three populations, labelled above each group.", size=th.SIZE_SMALL,
                      width=4.0, color=th.INK_3),
        ).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        group = VGroup(VGroup(ax, groups, names, worst, one), side).arrange(RIGHT, buff=0.6)
        self.place(group)
        with self.narrate(
            "Divide each entry by the best in its row, so a bar of height one means the winner. "
            "The mean wins for normal data, but it pays heavily otherwise. "
            "Its worst case is 2.25 times the best. "
            "The median is never terrible, but it gives up a lot for normal data. "
            "Its worst case is 1.44. "
            "The trimmed mean is never far from the winner. "
            "Its worst case is 1.05. "
            "It gives up about five percent when the data are normal, and saves a great deal when they are not. "
            "That insurance, cheap when you do not need it and valuable when you do, is why robust estimators "
            "exist."
        ) as t:
            self.play(Create(ax), Create(one), FadeIn(names), FadeIn(leg), run_time=0.8)
            t.wait_until("The mean wins")
            self.play(FadeIn(groups[0]), run_time=0.7)
            t.wait_until("Its worst case is 2.25")
            self.play(FadeIn(worst[0]), run_time=0.5)
            t.wait_until("The median is never")
            self.play(FadeIn(groups[1]), run_time=0.7)
            t.wait_until("Its worst case is 1.44")
            self.play(FadeIn(worst[1]), run_time=0.5)
            t.wait_until("The trimmed mean is never")
            self.play(FadeIn(groups[2]), run_time=0.7)
            t.wait_until("Its worst case is 1.05")
            self.play(FadeIn(worst[2]), FadeIn(side[1]), run_time=0.6)

    def trim_curve(self):
        self.slide("trim-curve", "How much to trim depends on the tails",
                   book_section="s-scoring-the-mean-median-and-trimmed-mean-by-simulation")
        ax = num_axes([0, 0.45, 0.05], [0, 0.18, 0.02], 7.4, 3.9, xnums=[0, 0.1, 0.2, 0.3, 0.4],
                      ynums=[0, 0.05, 0.1, 0.15], xfmt=lambda v: f"{v:.1f}", yfmt=lambda v: f"{v:.2f}",
                      x_label=r"\text{fraction trimmed from each end}", y_label=r"\widehat{\operatorname{MSE}}")
        cols = {"normal": th.INK_3, "t3": self.color, "cont": th.ORANGE}
        curves, dots, mins = VGroup(), VGroup(), VGroup()
        for k in ("normal", "t3", "cont"):
            ys = TRIM_CURVE[k]
            curves.add(polyline(ax, TRIMS, ys, cols[k], stroke=3))
            dots.add(VGroup(*[Dot(ax.c2p(a, y), radius=0.05, color=cols[k]) for a, y in zip(TRIMS, ys)]))
            j = int(np.argmin(ys))
            mins.add(Circle(radius=0.13, color=cols[k], stroke_width=3).move_to(ax.c2p(TRIMS[j], ys[j])))
        ends = VGroup(
            kit.label("← mean", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax.c2p(0, 0.012), RIGHT, buff=0.1),
            kit.label("median →", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax.c2p(0.45, 0.012), LEFT, buff=0.1),
        )
        leg = kit.legend([(r"\text{normal}", cols["normal"]), (r"t_3", cols["t3"]),
                          (r"\text{contaminated}", cols["cont"])])
        side = VGroup(
            leg,
            kit.prose(r"Best: no trimming for the normal, about $15\%$ for the contaminated normal, about $25\%$ "
                      r"for $t_3$.", size=th.SIZE_SMALL, width=4.0, color=th.INK_3),
        ).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        group = VGroup(VGroup(ax, curves, dots, mins, ends), side).arrange(RIGHT, buff=0.6)
        self.place(group)
        with self.narrate(
            "Trimming is a dial, not a switch. "
            "Trim nothing and you have the mean. "
            "Trim almost half from each end and you have the median. "
            "Here is the estimated error at every setting in between, on the same simulated samples. "
            "For normal data the error rises steadily, so any trimming costs a little. "
            "For the contaminated normal it falls fast and bottoms out near 15 percent from each end. "
            "For the heavy-tailed t, the best setting is near 25 percent. "
            "Every curve is flat near its minimum, which is why a moderate amount of trimming does well across "
            "all three."
        ) as t:
            self.play(Create(ax), FadeIn(leg), run_time=0.8)
            t.wait_until("Trim nothing")
            self.play(FadeIn(ends[0]), run_time=0.5)
            t.wait_until("Trim almost half")
            self.play(FadeIn(ends[1]), run_time=0.5)
            t.wait_until("For normal data the error")
            self.play(Create(curves[0]), FadeIn(dots[0]), FadeIn(mins[0]), run_time=1.0)
            t.wait_until("For the contaminated normal it")
            self.play(Create(curves[2]), FadeIn(dots[2]), FadeIn(mins[2]), run_time=1.0)
            t.wait_until("For the heavy-tailed t")
            self.play(Create(curves[1]), FadeIn(dots[1]), FadeIn(mins[1]), FadeIn(side[1]), run_time=1.0)

    def paired(self):
        self.slide("paired-comparison", "Compare estimators on the same samples",
                   book_section="s-scoring-the-mean-median-and-trimmed-mean-by-simulation")
        d = kit.Derivation([
            r"D_r &= A_r - B_r, \quad A_r = (\bar X_r - \theta)^2, \ B_r = (T_r - \theta)^2",
            r"\operatorname{Var}(\bar D) &= \frac{\operatorname{Var}(A) + \operatorname{Var}(B) - "
            r"2\operatorname{Cov}(A, B)}{R}",
        ])
        tab = kit.table(
            [
                [r"each MSE alone", rf"${MCSE['normal']['mean']:.4f}$"],
                [r"difference, separate samples", rf"${UNPAIR_SE:.4f}$"],
                [r"difference, same samples", rf"${PAIR_SE:.5f}$"],
            ],
            header=["normal data: mean against trimmed mean", "Monte Carlo error"], align=["l", "r"],
            size=th.SIZE_SMALL,
        )
        note = kit.prose(rf"$T_r$ is the trimmed mean. Estimated difference ${PAIR_DIFF:.4f}$: the mean is "
                         r"better here, and the paired error makes that unmistakable.", size=th.SIZE_SMALL, width=11.0, color=th.INK_3)
        col = VGroup(d, tab, note).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "One practical habit makes these comparisons much sharper. "
            "Run every estimator on the same simulated samples, and study the difference in squared errors "
            "sample by sample. "
            "The variance of an average difference subtracts twice the covariance of the two errors. "
            "Estimators applied to the same data make similar errors, so that covariance is large and positive. "
            "For normal data, each estimated error has a Monte Carlo error of about 0.0005. "
            "On separate samples, the difference would carry about 0.0007. "
            "On the same samples it carries about 0.0002. "
            "The difference itself is about minus 0.0023, so the mean is better for normal data, beyond doubt."
        ) as t:
            t.wait_until("Run every")
            self.play(d.show(0), run_time=0.9)
            t.wait_until("The variance of an average")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("For normal data, each")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(VGroup(*tab.cells[1])), run_time=0.7)
            t.wait_until("On separate")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.6)
            t.wait_until("On the same samples")
            self.play(FadeIn(VGroup(*tab.cells[3])), FadeIn(kit.mark(tab.cells[3][1])), run_time=0.6)
            t.wait_until("The difference itself")
            self.play(FadeIn(note), run_time=0.6)

    # Consistency apart from unbiasedness ------------------------------------

    def two_properties(self):
        self.slide("two-properties", "Two properties, four combinations",
                   book_section="s-consistency-and-unbiasedness-are-separate-properties")
        w, h = 4.6, 1.55

        def cell(tex, sub):
            box = RoundedRectangle(width=w, height=h, corner_radius=0.1, fill_color=th.tint(self.color, 0.05),
                                   fill_opacity=1, stroke_color=th.RULE, stroke_width=1.5)
            a = kit.prose(tex, size=th.SIZE_BODY, width=None)
            b = kit.prose(sub, size=th.SIZE_LABEL, width=w - 0.4, color=th.INK_3)
            VGroup(a, b).arrange(DOWN, buff=0.15).move_to(box)
            return VGroup(box, a, b)

        cells = [
            cell(r"$\bar X$", r"finite variance"),
            cell(r"$X_{(n)}$, uniform endpoint", r"biased low by $\theta/(n+1)$"),
            cell(r"$X_1$, the first reading", r"never improves with $n$"),
            cell(r"the constant $5$", r"right only if $\theta = 5$"),
        ]
        grid = VGroup(VGroup(cells[0], cells[1]).arrange(RIGHT, buff=0.25),
                      VGroup(cells[2], cells[3]).arrange(RIGHT, buff=0.25)).arrange(DOWN, buff=0.25)
        top = VGroup(*[kit.label(s, size=th.SIZE_LABEL, color=th.INK_3, weight=SEMIBOLD).next_to(c, UP, buff=0.15)
                       for s, c in zip(["unbiased", "biased"], cells[:2])])
        left = VGroup(*[kit.label(s, size=th.SIZE_LABEL, color=th.INK_3, weight=SEMIBOLD)
                        .rotate(PI / 2).next_to(c, LEFT, buff=0.2) for s, c in zip(["consistent", "not consistent"],
                                                                                    [cells[0], cells[2]])])
        group = VGroup(grid, top, left)
        self.place(group)
        with self.narrate(
            "The third question. "
            "Unbiasedness is a statement about one sample size: the estimator is centred on the truth. "
            "Consistency is a statement about the limit: as n grows, the estimator's distribution collapses onto "
            "the truth. "
            "The two properties are separate, and every combination occurs. "
            "The sample mean, with finite variance, is both. "
            "The maximum of a uniform sample is biased at every n, yet consistent. "
            "The first reading alone is unbiased, but never improves. "
            "And a constant guess is neither, unless the truth happens to equal it. "
            "The next slides look at three of these closely."
        ) as t:
            self.play(FadeIn(top), FadeIn(left), run_time=0.7)
            for c, frag in zip(cells, ["The sample mean", "The maximum", "The first reading", "And a constant"]):
                t.wait_until(frag)
                self.play(FadeIn(c, shift=UP * 0.08), run_time=0.6)

    def first_observation(self):
        self.slide("first-observation", "Unbiased, but never improving",
                   book_section="s-consistency-and-unbiasedness-are-separate-properties")
        ax = num_axes([0.5, 2.9, 2.4], [0, 1, 0.5], 6.8, 3.8, xnums=[np.log10(5), np.log10(50), np.log10(500)],
                      ynums=[0, 0.5, 1], xfmt=lambda v: f"{10 ** v:.0f}", yfmt=lambda v: f"{v:g}",
                      x_label="n", y_label=r"P(|\hat\mu - \mu| > 0.5)")
        side = VGroup(
            kit.prose(r"Exponential population, mean $\mu = 2$.", size=th.SIZE_SMALL, width=4.4),
            kit.prose(rf"$X_1$: ${P_X1:.2f}$ at every $n$.", size=th.SIZE_SMALL, width=4.4),
            kit.prose(rf"$\bar X$: ${P_XBAR[5]:.2f}$, ${P_XBAR[50]:.3f}$, ${P_XBAR[500]:.3f}$ at $n = 5, 50, 500$ "
                      r"($10{,}000$ samples each).", size=th.SIZE_SMALL, width=4.4, color=self.color),
            kit.prose(r"Unbiasedness fixes the centre, not the width.", size=th.SIZE_SMALL, width=4.4,
                      color=th.INK_3),
        ).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        xs = [np.log10(n) for n in (5, 50, 500)]
        x1 = polyline(ax, [0.5, 2.9], [P_X1, P_X1], th.INK_3, stroke=3)
        x1d = VGroup(*[Dot(ax.c2p(x, P_X1), radius=0.07, color=th.INK_3) for x in xs])
        xb = polyline(ax, xs, [P_XBAR[n] for n in (5, 50, 500)], self.color, stroke=3)
        xbd = VGroup(*[Dot(ax.c2p(x, P_XBAR[n]), radius=0.08, color=self.color) for x, n in zip(xs, (5, 50, 500))])
        l1 = kit.math_label(r"X_1", color=th.INK_3).next_to(ax.c2p(2.9, P_X1), UP, buff=0.12).shift(LEFT * 0.2)
        l2 = kit.math_label(r"\bar X", color=self.color).next_to(ax.c2p(xs[1], P_XBAR[50]), UR, buff=0.1)
        with self.narrate(
            "Take an exponential population with mean 2, and estimate the mean from the first reading alone. "
            "That reading has expectation 2, so the estimator is unbiased at every sample size. "
            "But it ignores every other reading. "
            "The chance that it misses by more than one half is 0.81, whatever n is. "
            "The sample mean is also unbiased, and its chance of missing by that much falls fast. "
            "It is 0.58 with five readings. "
            "With fifty readings it is 0.07. "
            "With five hundred it is essentially zero. "
            "Unbiasedness says where the sampling distribution is centred. "
            "It says nothing about how wide it is."
        ) as t:
            self.play(Create(ax), FadeIn(side[0]), run_time=0.8)
            t.wait_until("The chance that it misses")
            self.play(Create(x1), FadeIn(x1d), FadeIn(l1), FadeIn(side[1]), run_time=1.0)
            t.wait_until("The sample mean is also")
            self.play(Create(xb), FadeIn(xbd), FadeIn(l2), run_time=1.0)
            t.wait_until("It is 0.58")
            self.play(FadeIn(side[2]), run_time=0.6)
            t.wait_until("Unbiasedness says")
            self.play(FadeIn(side[3]), run_time=0.6)

    def biased_max(self):
        self.slide("biased-max", "Biased at every n, consistent all the same",
                   book_section="s-consistency-and-unbiasedness-are-separate-properties")
        d = kit.Derivation([
            r"\mathbb{E}[X_{(n)}] &= \frac{n\theta}{n+1}, \qquad \operatorname{Bias} = -\frac{\theta}{n+1}",
            r"P\big(X_{(n)} \le \theta - \varepsilon\big) &= \Big(1 - \frac{\varepsilon}{\theta}\Big)^{n} \to 0",
            rf"\theta = 90,\ \varepsilon = 5: \quad &{(1 - 5 / 90) ** 8:.3f} \ (n = 8), \quad "
            rf"{(1 - 5 / 90) ** 64:.3f} \ (n = 64)",
        ])
        note = kit.prose(r"$X_{(n)}$ can never exceed $\theta$, so this one tail is the whole story.",
                         size=th.SIZE_SMALL, width=None, color=th.INK_3)
        col = VGroup(d, note).arrange(DOWN, buff=0.55, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "The opposite case comes next. "
            "Readings are uniform from zero to an unknown θ, and you estimate θ by the largest reading. "
            "The largest reading can never exceed θ, so it falls short on average, by θ over n plus one. "
            "It is biased at every sample size. "
            "But the chance that it falls more than epsilon short is one minus epsilon over θ, to the power n, "
            "and that goes to zero. "
            "Take θ equal to 90. "
            "Ask how often it falls more than 5 seconds short. "
            "With eight readings, that chance is 0.63. "
            "With sixty-four readings it is 0.026. "
            "The bias shrinks, the spread shrinks, and the estimator is consistent."
        ) as t:
            t.wait_until("The largest reading can")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("But the chance")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("Take θ")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("The bias shrinks")
            self.play(FadeIn(note), run_time=0.6)

    def rare_disaster(self):
        self.slide("rare-disaster", "Consistent, with an error that explodes",
                   book_section="s-consistency-and-unbiasedness-are-separate-properties")
        f = kit.formula(r"T_n = \begin{cases} \bar X_n & \text{probability } 1 - 1/n \\ n & \text{probability } 1/n "
                        r"\end{cases}", size=th.SIZE_MATH_SMALL)
        ns = [10, 100, 1000, 10000]
        rows = [[f"${n:,}$".replace(",", "{,}"), f"${tn_miss(n):.4f}$" if tn_miss(n) < 0.01 else f"${tn_miss(n):.2f}$",
                 f"${tn_mse(n):,.1f}$".replace(",", "{,}")] for n in ns]
        tab = kit.table(rows, header=["$n$", r"$P(|T_n - \mu| > 0.1)$", r"$\operatorname{MSE}(T_n)$"], align="r",
                        size=th.SIZE_SMALL)
        note = kit.prose(r"$N(0,1)$ data, $\mu = 0$. $\operatorname{MSE} \to 0$ implies consistency; the converse "
                         r"fails.", size=th.SIZE_SMALL, width=4.8, color=th.INK_3)
        side = VGroup(f, note).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        group = VGroup(side, tab).arrange(RIGHT, buff=0.8)
        self.place(group)
        with self.narrate(
            "The undergraduate lecture showed that a mean squared error tending to zero gives consistency. "
            "The converse fails, and here is an estimator that shows it. "
            "Usually it reports the sample mean. "
            "But with probability one over n, decided by a separate coin, it reports the number n itself. "
            "Take standard normal data. "
            "The chance of missing by more than 0.1 goes to zero, because the rare event becomes rarer. "
            "So the estimator is consistent. "
            "Its mean squared error is about n, because a disaster of size n, squared, times one over n, is n. "
            "With ten thousand readings, the error is about as large as the sample size. "
            "A rare event can carry an enormous error and still vanish in probability."
        ) as t:
            t.wait_until("Usually it reports")
            self.play(Write(f), run_time=1.2)
            t.wait_until("Take standard normal")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.6)
            t.wait_until("The chance of missing")
            self.play(*[FadeIn(VGroup(*r[:2])) for r in tab.cells[1:]], run_time=1.0)
            t.wait_until("Its mean squared error is about n")
            self.play(*[FadeIn(r[2]) for r in tab.cells[1:]], run_time=1.0)
            t.wait_until("A rare event")
            self.play(FadeIn(note), run_time=0.6)

    def moments_consistent(self):
        self.slide("moments-consistent", "The method of moments is consistent almost for free",
                   book_section="s-consistency-and-unbiasedness-are-separate-properties")
        d = kit.Derivation([
            r"\mathbb{E}|X|^k < \infty \;&\Rightarrow\; m_j = \tfrac1n \textstyle\sum_i X_i^j \xrightarrow{p} "
            r"\mu_j(\theta), \quad j \le k",
            r"h \text{ continuous at } \mu(\theta) \;&\Rightarrow\; \hat\theta = h(m_1, \dots, m_k) \xrightarrow{p} "
            r"h\big(\mu(\theta)\big) = \theta",
        ])
        ex = kit.bullets([
            r"Uniform endpoint: $\hat\theta = 2\bar X \xrightarrow{p} \theta$.",
            r"Gamma shape: $\hat\alpha = m_1^2/(m_2 - m_1^2)$ is continuous wherever $m_2 > m_1^2$.",
            r"No variance calculation needed. The laws of large numbers come from \textit{Large samples}.",
        ], size=th.SIZE_SMALL, width=11.0, marker_color=self.color)
        col = VGroup(d, ex).arrange(DOWN, buff=0.6, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Consistency is often easier to prove without the mean squared error at all. "
            "The method of moments is the standard example. "
            "If the population has k finite moments, the weak law of large numbers makes each sample moment "
            "converge to its population value. "
            "The method of moments estimate is a function h of those sample moments. "
            "If h is continuous at the true moments, the continuous mapping theorem carries the convergence "
            "through. "
            "So twice the sample mean is consistent for a uniform endpoint. "
            "And the gamma shape estimate is consistent wherever the variance is positive. "
            "The chapter on large samples proves the law of large numbers this rests on."
        ) as t:
            t.wait_until("If the population has")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("If h is continuous")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("So twice")
            self.play(FadeIn(ex[0], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("And the gamma")
            self.play(FadeIn(ex[1], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("The chapter on large")
            self.play(FadeIn(ex[2], shift=RIGHT * 0.15), run_time=0.6)

    # The best divisor --------------------------------------------------------

    def kurtosis(self):
        self.slide("kurtosis", "Same variance, different tails",
                   book_section="s-the-best-multiple-of-the-sum-of-squares-for-any-population")
        ax = kit.axes([-3.5, 3.5, 1], [0, 0.75, 0.25], width=6.6, height=3.6, show_y_axis=False,
                      x_numbers=[-3, -2, -1, 0, 1, 2, 3], x_label="x")
        r3 = np.sqrt(3)
        fs = [lambda v: stats.uniform.pdf(v, -r3, 2 * r3), stats.norm.pdf,
              lambda v: stats.laplace.pdf(v, scale=1 / np.sqrt(2))]
        cols = [th.ORANGE, th.INK_3, self.color]
        curves = VGroup(*[ax.plot(f, x_range=[-3.5, 3.5, 0.005], color=c, stroke_width=3.5, use_smoothing=False)
                          for f, c in zip(fs, cols)])
        leg = kit.legend([(r"\text{uniform}, \kappa = 1.8", cols[0]), (r"\text{normal}, \kappa = 3", cols[1]),
                          (r"\text{Laplace}, \kappa = 6", cols[2])])
        leg.next_to(ax.c2p(1.3, 0.74), RIGHT, buff=0)
        side = VGroup(
            kit.formula(r"\kappa = \frac{\mathbb{E}[(X-\mu)^4]}{\sigma^4}", size=th.SIZE_MATH_SMALL),
            kit.prose(r"Family $cW$, $W = \sum_i (X_i - \bar X)^2$. For normal data the best $c$ is $1/(n+1)$: "
                      r"the undergraduate slide \textit{A biased estimator that wins}.", size=th.SIZE_SMALL,
                      width=4.6, color=th.INK_3),
        ).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        group = VGroup(VGroup(ax, curves, leg), side).arrange(RIGHT, buff=0.6)
        self.place(group)
        with self.narrate(
            "The fourth question returns to estimating a variance. "
            "Estimate σ² by c times W, where W is the sum of squared deviations from the sample mean. "
            "The undergraduate lecture showed that for normal data the best c is one over n plus one, which "
            "beats the unbiased S². "
            "That answer used a fact special to the normal. "
            "These three populations all have variance one, but their tails differ. "
            "The kurtosis, kappa, measures the tails: the fourth central moment divided by σ to the fourth. "
            "It is 1.8 for the uniform. "
            "It is 3 for the normal. "
            "It is 6 for the Laplace."
        ) as t:
            self.play(FadeIn(side[1]), run_time=0.8)
            t.wait_until("These three")
            self.play(Create(ax), run_time=0.6)
            self.play(LaggedStart(*[Create(c) for c in curves], lag_ratio=0.3), run_time=1.4)
            t.wait_until("The kurtosis")
            self.play(Write(side[0]), run_time=1.0)
            t.wait_until("It is 1.8")
            self.play(FadeIn(leg[0]), run_time=0.4)
            t.wait_until("It is 3 for")
            self.play(FadeIn(leg[1]), run_time=0.4)
            t.wait_until("It is 6 for")
            self.play(FadeIn(leg[2]), run_time=0.4)

    def var_w(self):
        self.slide("var-w", "The variance of W needs the fourth moment",
                   book_section="s-the-best-multiple-of-the-sum-of-squares-for-any-population")
        d = kit.Derivation([
            r"W &= \Big(1 - \frac1n\Big)\sum_i Y_i^2 - \frac2n \sum_{i<j} Y_iY_j, \qquad Y_i = X_i - \mu",
            r"\operatorname{Var}(W) &= \frac{(n-1)^2}{n^2}\, n(\kappa - 1)\sigma^4 + \frac{4}{n^2}\binom n2 \sigma^4",
            r"&= \frac{(n-1)^2(\kappa-1) + 2(n-1)}{n}\,\sigma^4",
            r"\operatorname{Var}(S^2) &= \sigma^4\Big(\frac{2}{n-1} + \frac{\kappa - 3}{n}\Big)",
        ])
        note = kit.prose(r"The two parts of $W$ are uncorrelated; $\operatorname{Var}(Y^2) = (\kappa - 1)\sigma^4$; "
                         r"each $Y_iY_j$ has variance $\sigma^4$.", size=th.SIZE_SMALL, width=None, color=th.INK_3)
        col = VGroup(d, note).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Everything turns on the variance of W, and that takes four lines. "
            "Write each deviation from the true mean as Y. "
            "W splits into a sum of squares and a sum of cross products. "
            "The two parts are uncorrelated, because every cross term has a factor with mean zero. "
            "Each squared Y has variance kappa minus one, times σ to the fourth. "
            "Each cross product has variance σ to the fourth. "
            "Collect the terms. "
            "Divide by n minus one squared, and the variance of S² is σ to the fourth, times two over n minus "
            "one, plus kappa minus three over n. "
            "For normal data the second term vanishes. "
            "For heavy tails it dominates."
        ) as t:
            t.wait_until("W splits")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("Each squared Y")
            self.play(d.show(1), FadeIn(note), run_time=1.0)
            t.wait_until("Collect the terms")
            self.play(d.show(2), run_time=0.9)
            t.wait_until("Divide by n minus")
            self.play(d.show(3), run_time=1.0)

    def var_check(self):
        self.slide("var-check", "Heavy tails make S² noisy",
                   book_section="s-the-best-multiple-of-the-sum-of-squares-for-any-population")
        edges = np.arange(0, 4.001, 0.1)
        ax = kit.axes([0, 4, 0.5], [0, 1.0, 0.25], width=7.0, height=3.6, show_y_axis=False,
                      x_numbers=[0, 1, 2, 3, 4], x_label=r"S^2")
        tab = kit.table(
            [
                ["normal", f"${var_s2(N_V, 3):.3f}$", f"${S2_NORM.var():.3f}$"],
                ["Laplace", f"${var_s2(N_V, 6):.3f}$", f"${S2_LAP.var():.3f}$"],
            ],
            header=["", r"formula", "simulated"], align=["l", "r", "r"], size=th.SIZE_SMALL,
        )
        cap = kit.prose(r"$\operatorname{Var}(S^2)$, $n = 8$, $\sigma^2 = 1$, $40{,}000$ samples each.",
                        size=th.SIZE_SMALL, width=4.4, color=th.INK_3)
        leg = kit.legend([(r"\text{normal}", th.INK_3), (r"\text{Laplace}", self.color)])
        side = VGroup(leg, tab, cap).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        hn = kit.RunningHistogram(ax, edges, color=th.INK_3, fill_opacity=0.25)
        hl = kit.RunningHistogram(ax, edges, color=self.color, fill_opacity=0.3)
        self.add(hn.bars, hl.bars)
        truth = kit.vline(ax, 1, 0.95, color=th.INK)
        with self.narrate(
            "Check the formula by simulation, with samples of eight and a true variance of one. "
            "For normal data the formula gives 0.286. "
            "The simulation gives 0.288. "
            "For Laplace data the formula gives 0.661. "
            "Simulated, it is 0.677, close, given how heavy those tails are. "
            "The Laplace histogram is the more spread, with a long right tail. "
            "Both are centred on one, because S² is unbiased for any population with finite variance. "
            "But the heavier tails more than double its variance."
        ) as t:
            self.play(Create(ax), Create(truth), FadeIn(leg), run_time=0.8)
            t.wait_until("For normal data the formula")
            for c in np.array_split(S2_NORM, 4):
                hn.add(np.clip(c, 0, 3.999))
                self.play(hn.update(), run_time=0.35)
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(VGroup(*tab.cells[1])), run_time=0.6)
            t.wait_until("For Laplace data")
            for c in np.array_split(S2_LAP, 4):
                hl.add(np.clip(c, 0, 3.999))
                self.play(hl.update(), run_time=0.35)
            self.play(FadeIn(VGroup(*tab.cells[2])), FadeIn(cap), run_time=0.6)

    def best_divisor(self):
        self.slide("best-divisor", "The best divisor grows with the kurtosis",
                   book_section="s-the-best-multiple-of-the-sum-of-squares-for-any-population")
        ax = num_axes([1, 10, 1], [6, 15, 1], 6.6, 3.9, xnums=[1, 2, 4, 6, 8, 10], ynums=[7, 9, 11, 13, 15],
                      x_label=r"\kappa", y_label=r"\text{best divisor } 1/c^*")
        f = kit.formula(r"c^* = \frac{n}{n^2 - 2n + 3 + \kappa(n-1)}", size=th.SIZE_MATH_SMALL)
        side = VGroup(
            f,
            kit.prose(r"At $\kappa = 3$ the denominator is $n^2 + n$, so $c^* = 1/(n+1)$.", size=th.SIZE_SMALL,
                      width=4.6),
            kit.prose(r"Plotted for $n = 8$. The dashed line is $n - 1 = 7$.", size=th.SIZE_SMALL, width=4.6,
                      color=th.INK_3),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        line = ax.plot(lambda k: 1 / c_star(N_V, k), x_range=[1, 10, 0.05], color=self.color, stroke_width=4)
        base = hline(ax, 7, 1, 10, color=th.INK_3)
        pts = VGroup()
        for name, k, d in (("uniform", 1.8, DR), ("normal", 3, DR), ("Laplace", 6, DR), ("t_5", 9, LEFT)):
            dot = Dot(ax.c2p(k, 1 / c_star(N_V, k)), radius=0.07, color=th.INK)
            tex = (r"t_5" if name == "t_5" else rf"\text{{{name}}}") + rf"\ {1 / c_star(N_V, k):.2f}"
            lab = kit.math_label(tex, color=th.INK_2).next_to(dot, d, buff=0.1)
            if name == "uniform":
                lab.shift(DOWN * 0.3)
            pts.add(VGroup(dot, lab))
        with self.narrate(
            "Minimise the mean squared error of c times W, as the undergraduate lecture did, but keep kappa "
            "general. "
            "The best c has n on top, and underneath, a quadratic in n plus kappa times n minus one. "
            "At kappa equal to three the denominator collapses to n squared plus n, and you recover one over n "
            "plus one. "
            "Here is the best divisor, one over c, for samples of eight. "
            "It grows in a straight line with the kurtosis. "
            "For the uniform it is about 7.95, a little above n minus one. "
            "For the normal it is 9. "
            "For the Laplace it is about 11.6. "
            "Heavier tails call for more shrinkage."
        ) as t:
            self.play(Write(f), run_time=1.2)
            t.wait_until("At kappa equal")
            self.play(FadeIn(side[1]), run_time=0.7)
            t.wait_until("Here is the best")
            self.play(Create(ax), Create(base), FadeIn(side[2]), run_time=0.8)
            t.wait_until("It grows")
            self.play(Create(line), run_time=1.0)
            for i, frag in enumerate(["For the uniform it", "For the normal it", "For the Laplace it"]):
                t.wait_until(frag)
                self.play(FadeIn(pts[i]), run_time=0.5)
            t.wait_until("Heavier tails")
            self.play(FadeIn(pts[3]), run_time=0.5)

    def always_shrink(self):
        self.slide("always-shrink", "Shrinking S² always helps",
                   book_section="s-the-best-multiple-of-the-sum-of-squares-for-any-population")
        d = kit.Derivation([
            r"\kappa\sigma^4 - \sigma^4 &= \operatorname{Var}\big((X-\mu)^2\big) \ge 0 \;\Rightarrow\; \kappa \ge 1",
            r"n^2 - 2n + 3 + \kappa(n-1) &\ge n^2 - n + 2 > n(n-1)",
            r"c^* &< \frac{1}{n-1}",
        ])
        notes = kit.bullets([
            r"For every population with $\mathbb{E}[X^4] < \infty$, some divisor above $n - 1$ beats $S^2$.",
            r"The best amount of shrinkage depends on $\kappa$, which you do not know.",
        ], size=th.SIZE_SMALL, width=11.0, marker_color=self.color)
        col = VGroup(d, notes).arrange(DOWN, buff=0.6, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "The picture suggests the best divisor always sits above n minus one. "
            "Here is why. "
            "The kurtosis minus one, times σ to the fourth, is the variance of a squared deviation, so it cannot be "
            "negative. "
            "So kappa is at least one for every population. "
            "Put that into the denominator, and it is at least n squared minus n plus two, which exceeds n times "
            "n minus one. "
            "So the best c is always smaller than one over n minus one. "
            "Whenever the fourth moment is finite, shrinking the unbiased S² lowers its mean squared error. "
            "The catch is that the right amount depends on kappa."
        ) as t:
            t.wait_until("The kurtosis minus")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("Put that into")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("So the best c")
            self.play(d.show(2), run_time=0.9)
            t.wait_until("Whenever the fourth")
            self.play(FadeIn(notes[0], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("The catch")
            self.play(FadeIn(notes[1], shift=RIGHT * 0.15), run_time=0.6)

    def divisor_table(self):
        self.slide("divisor-table", "Exact errors for samples of eight",
                   book_section="s-the-best-multiple-of-the-sum-of-squares-for-any-population")
        names = [("normal", r"normal ($3$)"), ("laplace", r"Laplace ($6$)"), ("uniform", r"uniform ($1.8$)"),
                 ("t5", r"$t_5$ ($9$)")]
        rows = []
        for k, lab in names:
            kap = KAPPA[k]
            vals = [mse_c(1 / dv, N_V, kap) for dv in (7, 8, 9)]
            cs = c_star(N_V, kap)
            rows.append([lab] + [f"${v:.4f}$" for v in vals] + [rf"${1 / cs:.2f}$: ${mse_c(cs, N_V, kap):.4f}$"])
        tab = kit.table(rows, header=[r"population ($\kappa$)", r"$\div\,7$", r"$\div\,8$", r"$\div\,9$",
                                      "best divisor: MSE"], align=["l", "r", "r", "r", "r"], size=th.SIZE_SMALL)
        note = kit.prose(r"$\operatorname{MSE}/\sigma^4$ of $W/d$, exact, $n = 8$.", size=th.SIZE_SMALL, width=None,
                         color=th.INK_3)
        col = VGroup(tab, note).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "Here are exact mean squared errors for samples of eight, in units of σ to the fourth. "
            "The columns divide W by seven, which gives S², by eight, and by nine. "
            "For normal data, dividing by nine is best. "
            "For the Laplace, nine helps, and the best divisor, about 11.6, helps more. "
            "For the uniform, dividing by nine barely beats S², while dividing by eight is essentially optimal. "
            "For the heaviest tails in the table, a t distribution, the best divisor is above 14. "
            "In every row the unbiased S² is the worst of the four choices."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(note), run_time=0.7)
            for i, frag in enumerate(["For normal data, dividing", "For the Laplace, nine", "For the uniform, dividing",
                                      "For the heaviest tails"]):
                t.wait_until(frag)
                self.play(FadeIn(VGroup(*tab.cells[i + 1])), run_time=0.6)
            t.wait_until("In every row")
            self.play(*[FadeIn(kit.mark(tab.cells[i][1])) for i in range(1, 5)], run_time=0.6)

    def tuned_loses(self):
        self.slide("tuned-loses", "A divisor tuned to one model",
                   book_section="s-the-best-multiple-of-the-sum-of-squares-for-any-population")
        ax = num_axes([6, 16, 1], [0.5, 1.3, 0.1], 7.2, 3.9, xnums=[6, 7, 8, 9, 10, 12, 14, 16],
                      ynums=[0.6, 0.8, 1.0, 1.2], yfmt=lambda v: f"{v:.1f}", x_label=r"\text{divisor } d",
                      y_label=r"\operatorname{MSE}(W/d) / \operatorname{MSE}(S^2)")
        cols = {"normal": th.INK_3, "laplace": self.color, "uniform": th.ORANGE}

        def rel(k):
            return lambda dv: min(1.3, mse_c(1 / dv, N_V, KAPPA[k]) / mse_c(1 / 7, N_V, KAPPA[k]))

        dgrid = np.arange(6, 16.0001, 0.02)
        curves = VGroup()
        for k, c in cols.items():
            ys = np.array([rel(k)(v) for v in dgrid])
            keep = ys < 1.3
            curves.add(polyline(ax, dgrid[keep], ys[keep], c, stroke=3.5))
        nine = DashedLine(ax.c2p(9, 0.5), ax.c2p(9, 1.3), color=th.INK_4, stroke_width=2)
        one = hline(ax, 1, 6, 16, color=th.INK_4)
        leg = kit.legend([(r"\text{normal}", cols["normal"]), (r"\text{Laplace}", cols["laplace"]),
                          (r"\text{uniform}", cols["uniform"])])
        side = VGroup(
            leg,
            kit.prose(rf"At $d = 9$: normal ${rel('normal')(9):.2f}$, Laplace ${rel('laplace')(9):.2f}$, uniform "
                      rf"${rel('uniform')(9):.2f}$.", size=th.SIZE_SMALL, width=3.9),
            kit.prose(r"A choice tuned to one model can lose most of its advantage on another.",
                      size=th.SIZE_SMALL, width=3.9, color=th.INK_3),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(VGroup(ax, curves, nine, one), side).arrange(RIGHT, buff=0.6)
        self.place(group)
        with self.narrate(
            "Plot each population's error against the divisor, relative to S². "
            "Below one means better than S². "
            "Suppose you adopt the normal-theory divisor, nine, for every data set. "
            "For normal data it saves 22 percent. "
            "For Laplace data it saves 32 percent. "
            "The best divisor would save 40 percent. "
            "For uniform data it saves only 3 percent. "
            "Dividing by n instead would have saved 12 percent. "
            "The lesson that some bias beats none is robust. "
            "The specific winner is not, and an estimator tuned to one model can lose much of its advantage on "
            "another."
        ) as t:
            self.play(Create(ax), Create(one), FadeIn(leg), run_time=0.8)
            self.play(LaggedStart(*[Create(c) for c in curves], lag_ratio=0.3), run_time=1.6)
            t.wait_until("Suppose you adopt")
            self.play(Create(nine), run_time=0.6)
            t.wait_until("For normal data it saves")
            self.play(FadeIn(side[1]), run_time=0.6)
            t.wait_until("The lesson")
            self.play(FadeIn(side[2]), run_time=0.6)

    # The uniform endpoint ----------------------------------------------------

    def _waits_line(self, data, marks):
        line = NumberLine(x_range=[0, 110, 10], length=11.0, color=th.INK_3, include_numbers=False,
                          stroke_width=th.STROKE_AXIS)
        nums = VGroup(*[kit.math_label(f"{v}", size=th.SIZE_LABEL - 2).next_to(line.n2p(v), DOWN, buff=0.18)
                        for v in range(0, 111, 10)])
        cap = kit.math_label(r"\text{wait (s)}", color=th.INK_3).next_to(line.n2p(110), DOWN, buff=0.6)
        cap.align_to(line.n2p(110), RIGHT)
        dots = VGroup(*[Dot(line.n2p(v) + UP * 0.15, radius=0.1, color=th.INK) for v in data])
        out = VGroup()
        for i, (v, tex, col, d) in enumerate(marks):
            h = 0.9 + 0.75 * i
            stem = DashedLine(line.n2p(v), line.n2p(v) + UP * h, color=col, stroke_width=2.5)
            lab = kit.math_label(tex, color=col).next_to(stem.get_top(), d, buff=0.1)
            out.add(VGroup(stem, lab))
        return line, nums, cap, dots, out

    def crossing_waits(self):
        self.slide("crossing-waits", "Eight waits at a pedestrian crossing",
                   book_section="s-when-the-method-of-moments-wastes-the-data-the-uniform-endpoint")
        mx = WAITS.max()
        line, nums, cap, dots, marks = self._waits_line(WAITS, [
            (mx, rf"X_{{(n)}} = {mx:.0f}", th.INK, UP),
            (9 / 8 * mx, rf"\tfrac98 X_{{(n)}} = {9 / 8 * mx:.1f}", self.color, LEFT),
            (2 * WAITS.mean(), rf"2\bar x = {2 * WAITS.mean():.2f}", th.ORANGE, RIGHT),
        ])
        model = kit.prose(r"Model: each wait is uniform on $[0, \theta]$, where $\theta$ is the light's cycle.",
                          size=th.SIZE_SMALL, width=None, color=th.INK_3)
        body = VGroup(line, nums, cap, dots, marks)
        col = VGroup(model, body).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "The fifth question needs a model where the method of moments does badly. "
            "A pedestrian crossing turns green once every θ seconds, and you arrive at random. "
            "Your wait is uniform from zero to θ. "
            "Here are eight waits, in seconds. "
            "The population mean is θ over two, so the method of moments says: twice the sample mean. "
            "That is 99.25 seconds. "
            "Another natural estimate starts from the longest wait, 85 seconds. "
            "Scaled up to remove its bias, it gives about 95.6. "
            "Which deserves your trust?"
        ) as t:
            self.play(FadeIn(model), Create(line), FadeIn(nums), FadeIn(cap), run_time=0.9)
            t.wait_until("Here are eight")
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in dots], lag_ratio=0.15), run_time=1.2)
            t.wait_until("That is 99.25")
            self.play(FadeIn(marks[2]), run_time=0.6)
            t.wait_until("Another natural")
            self.play(FadeIn(marks[0]), run_time=0.6)
            t.wait_until("Scaled up")
            self.play(FadeIn(marks[1]), run_time=0.6)

    def max_law(self):
        self.slide("max-law", "The law of the longest wait",
                   book_section="s-when-the-method-of-moments-wastes-the-data-the-uniform-endpoint")
        n = 8
        ax = kit.axes([0, 100, 10], [0, 0.1, 0.02], width=6.4, height=3.6, show_y_axis=False,
                      x_numbers=[0, 20, 40, 60, 80, 100], x_label=r"X_{(8)}")
        dens = kit.density(ax, lambda v: n * v ** (n - 1) / THETA**n if v <= THETA else 0.0, x_range=[0, THETA],
                           color=self.color)
        edge = kit.vline(ax, THETA, 0.095, color=th.INK)
        etag = kit.math_label(r"\theta = 90", color=th.INK).next_to(ax.c2p(THETA, 0.095), UP, buff=0.08)
        mline = kit.vline(ax, n * THETA / (n + 1), 0.06, color=th.ORANGE)
        mtag = kit.math_label(r"\text{mean } 80", color=th.ORANGE).next_to(ax.c2p(80, 0.06), LEFT, buff=0.1)
        d = kit.Derivation([
            r"P(X_{(n)} \le x) &= (x/\theta)^n",
            r"f_{X_{(n)}}(x) &= n x^{n-1}/\theta^n",
            r"\mathbb{E}[X_{(n)}] &= \frac{n\theta}{n+1}",
            r"\operatorname{Var}(X_{(n)}) &= \frac{n\theta^2}{(n+1)^2(n+2)}",
        ])
        group = VGroup(VGroup(ax, dens, edge, etag, mline, mtag), d).arrange(RIGHT, buff=0.7)
        self.place(group)
        with self.narrate(
            "First, the longest wait's own distribution. "
            "It is at most x exactly when all n waits are, so its distribution function is x over θ, to the power "
            "n. "
            "Differentiate for the density. "
            "Here it is for eight waits with θ equal to 90: piled up against the edge. "
            "Integrating gives its mean, n θ over n plus one. "
            "For these values the mean is 80, short of θ, as the previous section said. "
            "Its variance is n θ squared over n plus one squared times n plus two. "
            "That shrinks like one over n squared, not one over n."
        ) as t:
            t.wait_until("It is at most")
            self.play(d.show(0), run_time=0.9)
            t.wait_until("Differentiate")
            self.play(d.show(1), run_time=0.9)
            t.wait_until("Here it is")
            self.play(Create(ax), Create(dens.curve), FadeIn(dens.area), Create(edge), FadeIn(etag), run_time=1.2)
            t.wait_until("Integrating")
            self.play(d.show(2), run_time=0.9)
            t.wait_until("For these values")
            self.play(Create(mline), FadeIn(mtag), run_time=0.6)
            t.wait_until("Its variance")
            self.play(d.show(3), run_time=0.9)

    def unbiased_max(self):
        self.slide("unbiased-max", "Two unbiased estimators, unequal precision",
                   book_section="s-when-the-method-of-moments-wastes-the-data-the-uniform-endpoint")
        edges = np.arange(30, 150.01, 4)
        ax = kit.axes([30, 150, 10], [0, 0.045, 0.01], width=6.6, height=3.6, show_y_axis=False,
                      x_numbers=[30, 60, 90, 120, 150], x_label=r"\hat\theta")
        truth = kit.vline(ax, THETA, 0.043, color=th.INK)
        d = kit.Derivation([
            r"\hat\theta_1 = 2\bar X: \quad &\operatorname{Var} = \frac{\theta^2}{3n}",
            r"\hat\theta_2 = \tfrac{n+1}{n}X_{(n)}: \quad &\operatorname{Var} = \frac{\theta^2}{n(n+2)}",
            r"\frac{\operatorname{Var}(\hat\theta_1)}{\operatorname{Var}(\hat\theta_2)} &= \frac{n+2}{3} = 3.33"
            r"\quad (n = 8)",
        ])
        leg = kit.legend([(r"2\bar X", th.ORANGE), (r"\tfrac98 X_{(8)}", self.color)])
        cap = kit.prose(r"$20{,}000$ samples of $n = 8$, $\theta = 90$.", size=th.SIZE_SMALL, width=None,
                        color=th.INK_3)
        side = VGroup(d, VGroup(leg, cap).arrange(RIGHT, buff=0.6)).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        group = VGroup(VGroup(ax, truth), side).arrange(RIGHT, buff=0.6)
        self.place(group)
        h1 = kit.RunningHistogram(ax, edges, color=th.ORANGE, fill_opacity=0.25)
        h2 = kit.RunningHistogram(ax, edges, color=self.color, fill_opacity=0.35)
        self.add(h1.bars, h2.bars)
        with self.narrate(
            "Scaling the maximum by n plus one over n removes its bias. "
            "So both estimators are unbiased, and you compare them by variance. "
            "Twice the mean has variance θ squared over 3 n. "
            "The scaled maximum has variance θ squared over n times n plus two. "
            "The ratio is n plus two, over three. "
            "With eight waits, the method of moments has 3.33 times the variance. "
            "The simulation shows it: the orange histogram of twice the mean is wide and symmetric. "
            "The blue histogram of the scaled maximum is narrow, and it never goes beyond nine eighths of θ."
        ) as t:
            self.play(Create(ax), Create(truth), run_time=0.7)
            t.wait_until("Twice the mean has")
            self.play(d.show(0), run_time=0.9)
            t.wait_until("The scaled maximum has")
            self.play(d.show(1), run_time=0.9)
            t.wait_until("The ratio is")
            self.play(d.show(2), run_time=0.9)
            t.wait_until("The simulation shows")
            self.play(FadeIn(leg), FadeIn(cap), run_time=0.4)
            for c in np.array_split(np.clip(MOM8, 30, 149.9), 4):
                h1.add(c)
                self.play(h1.update(), run_time=0.3)
            t.wait_until("The blue histogram")
            for c in np.array_split(np.clip(MAX8, 30, 149.9), 4):
                h2.add(c)
                self.play(h2.update(), run_time=0.3)

    def two_rates(self):
        self.slide("two-rates", "Different rates, not different constants",
                   book_section="s-when-the-method-of-moments-wastes-the-data-the-uniform-endpoint")
        ax = num_axes([2, 7, 1], [-0.4, 1.6, 2.0], 5.8, 3.9, xnums=[2, 3, 4, 5, 6, 7],
                      ynums=[np.log10(v) for v in (1, 3, 10, 30)], xfmt=lambda v: f"{2 ** int(v)}",
                      yfmt=lambda v: f"{10 ** v:.0f}", x_label=r"n \text{ (log scale)}",
                      y_label=r"\operatorname{SD}(\hat\theta) \text{ (log scale)}")
        ns = np.linspace(4, 128, 200)
        c1 = polyline(ax, np.log2(ns), np.log10(THETA / np.sqrt(3 * ns)), th.ORANGE, stroke=3.5)
        c2 = polyline(ax, np.log2(ns), np.log10(THETA / np.sqrt(ns * (ns + 2))), self.color, stroke=3.5)
        sims = VGroup(
            Dot(ax.c2p(3, np.log10(MOM8.std())), radius=0.08, color=th.ORANGE),
            Dot(ax.c2p(6, np.log10(MOM64.std())), radius=0.08, color=th.ORANGE),
            Dot(ax.c2p(3, np.log10(MAX8.std())), radius=0.08, color=self.color),
            Dot(ax.c2p(6, np.log10(MAX64.std())), radius=0.08, color=self.color),
        )
        l1 = kit.math_label(r"2\bar X:\ \propto 1/\sqrt n", color=th.ORANGE).next_to(
            ax.c2p(4.2, np.log10(THETA / np.sqrt(3 * 2 ** 4.2))), UP, buff=0.25)
        l2 = kit.math_label(r"\tfrac{n+1}{n}X_{(n)}:\ \propto 1/n", color=self.color)
        l2.move_to(ax.c2p(2.15, -0.2), aligned_edge=LEFT)
        side = VGroup(
            kit.prose(rf"$n = 8$: ${np.sqrt(THETA**2 / 24):.1f}$ against ${np.sqrt(THETA**2 / 80):.1f}$ s.",
                      size=th.SIZE_SMALL, width=3.9),
            kit.prose(rf"$n = 64$: ${np.sqrt(THETA**2 / 192):.1f}$ against ${np.sqrt(THETA**2 / (64 * 66)):.2f}$ s.",
                      size=th.SIZE_SMALL, width=3.9),
            kit.prose(r"Dots: simulated, $20{,}000$ samples each. The relative efficiency grows without bound.",
                      size=th.SIZE_SMALL, width=3.9, color=th.INK_3),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        group = VGroup(VGroup(ax, c1, c2, l1, l2, sims), side).arrange(RIGHT, buff=0.6)
        self.place(group)
        with self.narrate(
            "The ratio n plus two over three keeps growing, so the gap is not a fixed constant. "
            "On log scales, standard deviation against sample size shows why. "
            "Twice the mean shrinks like one over root n, the usual rate. "
            "The scaled maximum shrinks like one over n, a steeper line. "
            "With eight waits, twice the mean has a standard deviation of about 18 seconds. "
            "The scaled maximum's is about 10. "
            "With sixty-four waits, the method of moments is down to about 6.5 seconds. "
            "For the scaled maximum it is 1.4 seconds. "
            "The simulated dots sit on the lines. "
            "The average throws away the one statistic, the maximum, that knows where the support ends."
        ) as t:
            self.play(Create(ax), run_time=0.8)
            t.wait_until("Twice the mean shrinks")
            self.play(Create(c1), FadeIn(l1), run_time=1.0)
            t.wait_until("The scaled maximum shrinks")
            self.play(Create(c2), FadeIn(l2), run_time=1.0)
            t.wait_until("With eight waits")
            self.play(FadeIn(side[0]), run_time=0.6)
            t.wait_until("With sixty-four")
            self.play(FadeIn(side[1]), run_time=0.6)
            t.wait_until("The simulated dots")
            self.play(FadeIn(sims), FadeIn(side[2]), run_time=0.8)

    def impossible(self):
        self.slide("impossible", "An estimate the data rule out",
                   book_section="s-when-the-method-of-moments-wastes-the-data-the-uniform-endpoint")
        mx = WAITS_BAD.max()
        line, nums, cap, dots, marks = self._waits_line(WAITS_BAD, [
            (2 * WAITS_BAD.mean(), rf"2\bar x = {2 * WAITS_BAD.mean():.2f}", th.BAD, LEFT),
            (mx, rf"X_{{(n)}} = {mx:.0f}", th.INK, RIGHT),
        ])
        gap = Line(line.n2p(2 * WAITS_BAD.mean()) + UP * 0.45, line.n2p(mx) + UP * 0.45, color=th.BAD, stroke_width=7)
        tab = kit.table(
            [[f"${n}$", f"${P_IMPOSSIBLE[n]:.2f}$"] for n in (8, 64, 512)],
            header=["$n$", r"$P(2\bar X < X_{(n)})$"], align="r", size=th.SIZE_SMALL,
        )
        note = kit.prose(r"Tends to $\tfrac12$: $X_{(n)} \to \theta$ fast, and $2\bar X$ falls below $\theta$ half "
                         r"the time.", size=th.SIZE_SMALL, width=4.4, color=th.INK_3)
        side = VGroup(tab, note).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        body = VGroup(line, nums, cap, dots, marks, gap)
        group = VGroup(body, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        with self.narrate(
            "The method of moments has a second defect here. "
            "Here are another eight waits. "
            "Twice their mean is 77.75 seconds. "
            "But one wait lasted 84 seconds. "
            "A cycle shorter than a wait you sat through is impossible, yet that is the estimate. "
            "How often does this happen? "
            "With eight waits, about a quarter of the time. "
            "With more data it gets more common, not less: about 41 percent at sixty-four waits. "
            "The chance tends to one half, because the maximum hugs θ while twice the mean falls below θ about "
            "half the time."
        ) as t:
            self.play(Create(line), FadeIn(nums), FadeIn(cap), run_time=0.8)
            t.wait_until("Here are another")
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in dots], lag_ratio=0.15), run_time=1.1)
            t.wait_until("Twice their mean")
            self.play(FadeIn(marks[0]), run_time=0.6)
            t.wait_until("But one wait")
            self.play(FadeIn(marks[1]), run_time=0.6)
            t.wait_until("A cycle shorter")
            self.play(Create(gap), run_time=0.6)
            t.wait_until("With eight waits")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(VGroup(*tab.cells[1])), run_time=0.6)
            t.wait_until("With more data")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.5)
            t.wait_until("The chance tends")
            self.play(FadeIn(VGroup(*tab.cells[3])), FadeIn(note), run_time=0.6)

    def min_mse_max(self):
        self.slide("min-mse-max", "Trading bias for variance, once more",
                   book_section="s-when-the-method-of-moments-wastes-the-data-the-uniform-endpoint")
        n = 8
        rows = [
            [r"$2\bar X$", r"$\theta^2/(3n)$", f"${1 / (3 * n):.4f}$"],
            [r"$X_{(n)}$", r"$2\theta^2/\big((n+1)(n+2)\big)$", f"${2 / ((n + 1) * (n + 2)):.4f}$"],
            [r"$\tfrac{n+1}{n}X_{(n)}$", r"$\theta^2/\big(n(n+2)\big)$", f"${1 / (n * (n + 2)):.4f}$"],
            [r"$\tfrac{n+2}{n+1}X_{(n)}$", r"$\theta^2/(n+1)^2$", f"${1 / (n + 1) ** 2:.4f}$"],
        ]
        tab = kit.table(rows, header=["estimator", "MSE", r"$n = 8$, units of $\theta^2$"],
                        align=["l", "l", "r"], size=th.SIZE_SMALL, highlight_rows=[3])
        note = kit.prose(rf"On the crossing data: $\tfrac{{10}}{{9}} \times 85 = {10 / 9 * WAITS.max():.1f}$ s.",
                         size=th.SIZE_SMALL, width=None, color=th.INK_3)
        col = VGroup(tab, note).arrange(DOWN, buff=0.5)
        self.place(col)
        tab.bands.set_opacity(0)
        with self.narrate(
            "As with the variance, unbiased is not the end of the story. "
            "Minimise the mean squared error of c times the maximum over c. "
            "The best c is n plus two over n plus one, a slightly bigger scale-up. "
            "Here are the four candidates for samples of eight, in units of θ squared. "
            "Twice the mean is worst, at 0.042. "
            "The raw maximum is biased but still nearly twice as good. "
            "The unbiased scaled maximum scores 0.0125. "
            "The best multiple scores a shade less. "
            "On the crossing data it gives about 94.4 seconds."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.6)
            for i, frag in enumerate(["Twice the mean is worst", "The raw maximum", "The unbiased scaled",
                                      "The best multiple"]):
                t.wait_until(frag)
                self.play(FadeIn(VGroup(*tab.cells[i + 1])), run_time=0.6)
            self.play(tab.bands.animate.set_opacity(1), run_time=0.5)
            t.wait_until("On the crossing")
            self.play(FadeIn(note), run_time=0.6)

    def gamma_waste(self):
        self.slide("gamma-waste", "How much the moments waste depends on the shape",
                   book_section="s-when-the-method-of-moments-wastes-the-data-the-uniform-endpoint")
        # x is log10(alpha) + 2, so the axis range stays positive and the y axis sits at the left edge.
        ax = num_axes([1, np.log10(50) + 2, 2.7], [0, 1, 0.5], 7.0, 3.8,
                      xnums=[np.log10(v) + 2 for v in (0.1, 0.5, 2, 10, 50)], ynums=[0, 0.5, 1],
                      xfmt=lambda v: f"{10 ** (v - 2):g}", x_label=r"\alpha \text{ (log scale)}",
                      y_label=r"\text{efficiency of moments}")
        xs = np.linspace(-1, np.log10(50), 300)
        curve = polyline(ax, xs + 2, [gamma_ratio(10**v) for v in xs], self.color, stroke=4)
        pts = VGroup()
        for a in (0.5, 2, 10):
            dot = Dot(ax.c2p(np.log10(a) + 2, gamma_ratio(a)), radius=0.07, color=th.INK)
            lab = kit.math_label(f"{gamma_ratio(a):.2f}", color=th.INK_2).next_to(dot, DR, buff=0.08)
            pts.add(VGroup(dot, lab))
        one = hline(ax, 1, 1, np.log10(50) + 2, color=th.INK_4)
        side = VGroup(
            kit.formula(r"\frac{1/\big(n(\psi'(\alpha) - 1/\alpha)\big)}{2\alpha(\alpha+1)/n}", size=th.SIZE_MATH_SMALL),
            kit.prose(r"Maximum likelihood variance over method-of-moments variance, for the gamma shape, large $n$.",
                      size=th.SIZE_SMALL, width=4.4, color=th.INK_3),
            kit.prose(r"Maximum likelihood is the next chapter.", size=th.SIZE_SMALL, width=4.4, color=th.INK_3),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(VGroup(ax, curve, pts, one), side).arrange(RIGHT, buff=0.6)
        self.place(group)
        with self.narrate(
            "Waste is not limited to the uniform. "
            "For the gamma shape, the delta method gives the method of moments an asymptotic variance of two α "
            "times α plus one, over n. "
            "The next chapter's maximum likelihood estimate achieves a smaller one, involving the trigamma "
            "function, psi prime. "
            "Their ratio is the efficiency of the moments, here plotted against the shape. "
            "For a bell-shaped gamma it is close to one: 0.88 at shape ten. "
            "At shape two it is 0.57. "
            "At shape one half, a sharply skewed gamma, it is 0.23. "
            "The moments then use less than a quarter of the information. "
            "The method of moments is easy and consistent, but its efficiency depends on the model."
        ) as t:
            self.play(Create(ax), Create(one), run_time=0.8)
            t.wait_until("For the gamma shape")
            self.play(Write(side[0]), run_time=1.2)
            t.wait_until("Their ratio")
            self.play(Create(curve), FadeIn(side[1]), run_time=1.2)
            t.wait_until("For a bell-shaped")
            self.play(FadeIn(pts[2]), run_time=0.5)
            t.wait_until("At shape two")
            self.play(FadeIn(pts[1]), run_time=0.5)
            t.wait_until("At shape one half")
            self.play(FadeIn(pts[0]), run_time=0.5)
            t.wait_until("The method of moments is")
            self.play(FadeIn(side[2]), run_time=0.5)

    # Worked example ----------------------------------------------------------

    def worked_data(self):
        self.slide("worked-data", "Worked example: twelve weighings", book_section="s-a-worked-example")
        ax = kit.axes([-1, 4, 0.5], [0, 1, 1], width=10.0, height=1.2, show_y_axis=False,
                      x_numbers=[-1, 0, 1, 2, 3, 4], x_label=r"\text{reading (mg)}")
        dots = kit.dots_on_axis(ax, READINGS, color=th.INK, radius=0.1, y=0.15)
        dots[-1].set_color(th.BAD)
        q = kit.callout(
            "example",
            r"A laboratory weighs a reference mass $12$ times. Each reading is its error in milligrams: "
            r"$0.4,\ -0.3,\ 0.1,\ 0.6,\ -0.2,\ 0.3,\ 0.0,\ 0.5,\ -0.4,\ 0.2,\ 0.7,\ 3.6$. "
            r"It wants one number for the balance's offset.",
            self.tier, width=11.5, size=th.SIZE_SMALL,
        )
        col = VGroup(q, ax).arrange(DOWN, buff=0.7)
        group = VGroup(col, dots)
        self.place(group)
        with self.narrate(
            "Here is a worked example that uses the first two themes. "
            "A laboratory weighs a reference mass twelve times on one balance. "
            "Each reading is the balance's error, in milligrams. "
            "Eleven readings sit close together, within a milligram of zero. "
            "One reads 3.6, far from the rest. "
            "Perhaps a draught, perhaps a slip in recording, perhaps a genuinely heavy tail. "
            "The lab wants a single number for the balance's offset, the centre of the error distribution."
        ) as t:
            self.play(FadeIn(q, shift=UP * 0.1), run_time=1.0)
            t.wait_until("Eleven readings")
            self.play(Create(ax), LaggedStart(*[FadeIn(d, scale=0.5) for d in dots[:-1]], lag_ratio=0.1),
                      run_time=1.2)
            t.wait_until("One reads")
            self.play(FadeIn(dots[-1], scale=0.5), run_time=0.6)

    def worked_estimates(self):
        self.slide("worked-estimates", "Three honest answers", book_section="s-a-worked-example")
        ax = kit.axes([-0.2, 0.7, 0.1], [0, 1, 1], width=10.0, height=1.0, show_y_axis=False,
                      x_numbers=[-0.2, 0, 0.2, 0.4, 0.6], decimals=1, x_label=r"\text{offset (mg)}")
        items = [(R_MEAN, rf"\bar x = {R_MEAN:.2f}", th.ORANGE, 0.7, RIGHT),
                 (R_MED, rf"\text{{median}} = {R_MED:.2f}", th.INK_3, 1.5, UP),
                 (R_TRIM, rf"10\%\ \text{{trimmed}} = {R_TRIM:.2f}", self.color, 0.7, LEFT)]
        marks = VGroup()
        for v, tex, c, h, d in items:
            stem = Line(ax.c2p(v, 0), ax.c2p(v, 0) + UP * h, color=c, stroke_width=3)
            lab = kit.math_label(tex, color=c).next_to(stem.get_top(), d, buff=0.1)
            marks.add(VGroup(stem, Dot(ax.c2p(v, 0), radius=0.08, color=c), lab))
        notes = kit.bullets([
            r"The trimmed mean drops one reading from each end ($10\%$ of $12$, rounded down): $-0.4$ and $3.6$.",
            rf"Without $3.6$ the mean would be ${R_CLEAN:.2f}$: one reading moves it by ${R_MEAN - R_CLEAN:.2f}$ mg.",
        ], size=th.SIZE_SMALL, width=11.0, marker_color=self.color)
        col = VGroup(VGroup(ax, marks), notes).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "Compute the three estimators from the simulation study. "
            "The mean is 0.46 milligrams. "
            "The median is 0.25. "
            "The ten percent trimmed mean drops the lowest and the highest reading, and averages the other ten. "
            "It gives 0.23. "
            "The mean is the odd one out, and the reason is the single wild reading. "
            "Without it, the mean of the other eleven would be 0.17."
        ) as t:
            self.play(Create(ax), run_time=0.6)
            t.wait_until("The mean is 0.46")
            self.play(FadeIn(marks[0]), run_time=0.6)
            t.wait_until("The median is")
            self.play(FadeIn(marks[1]), run_time=0.6)
            t.wait_until("The ten percent")
            self.play(FadeIn(notes[0], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("It gives 0.23")
            self.play(FadeIn(marks[2]), run_time=0.6)
            t.wait_until("Without it")
            self.play(FadeIn(notes[1], shift=RIGHT * 0.15), run_time=0.6)

    def worked_choice(self):
        self.slide("worked-choice", "Choosing which to report", book_section="s-a-worked-example")
        box = kit.callout(
            "result",
            rf"Report the trimmed mean, ${R_TRIM:.2f}$ mg, and investigate the reading of $3.6$. If the "
            r"errors are normal, trimming costs about $5\%$ in mean squared error; if they have heavy tails or "
            r"occasional slips, the mean can cost twice as much or more.",
            self.tier, title="Report", width=11.5, size=th.SIZE_SMALL,
        )
        notes = kit.bullets([
            r"Twelve readings cannot tell you which population produced them. Choose by the whole risk row.",
            r"The cost figures come from the $n = 20$ simulations; at $n = 12$ they are similar in kind, not exact.",
            r"Never delete the wild reading silently: it may be the most informative one.",
        ], size=th.SIZE_SMALL, width=11.0, marker_color=self.color)
        col = VGroup(box, notes).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Which should the lab report? "
            "Twelve readings cannot tell you which population produced them, so choose by the whole risk row, not "
            "a single entry. "
            "In the simulations, the trimmed mean's worst case was about five percent above the best. "
            "The mean's worst case was more than double the best. "
            "Those figures are for samples of 20. "
            "For twelve readings, treat them as a guide, not exact values. "
            "Report the trimmed mean, 0.23 milligrams. "
            "And find out what happened on the wild reading, rather than deleting it quietly."
        ) as t:
            t.wait_until("Twelve readings")
            self.play(FadeIn(notes[0], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("Those figures")
            self.play(FadeIn(notes[1], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("Report the trimmed")
            self.play(FadeIn(box, shift=UP * 0.1), run_time=0.9)
            t.wait_until("And find out")
            self.play(FadeIn(notes[2], shift=RIGHT * 0.15), run_time=0.6)

    def checklist(self):
        self.slide("checklist", "A checklist for judging an estimator",
                   book_section="s-assumptions-and-when-they-fail")
        rows = kit.bullets([
            r"Ask what the tails look like: the mean needs light tails, the median needs a positive density at "
            r"the centre.",
            r"No formula? Simulate the mean squared error, check against theory, and compare on shared samples.",
            r"Look at the whole risk row; prefer an estimator whose worst case is mild.",
            r"Unbiased and consistent are separate: check each, and remember consistency says nothing about your $n$.",
            r"Some shrinkage of $S^2$ helps for any finite-kurtosis population; the right amount is model-specific.",
            r"If a statistic such as $X_{(n)}$ carries the support, do not average it away.",
        ], size=th.SIZE_SMALL, width=11.6, marker_color=self.color, buff=0.28)
        self.place(rows)
        with self.narrate(
            "Here is the practice in six lines. "
            "Ask what the tails look like: the mean needs light tails, and the median needs a positive density at "
            "the centre. "
            "When there is no formula, simulate the mean squared error, check the simulation where theory exists, "
            "and compare estimators on the same samples. "
            "Look at the whole row of risks, and prefer an estimator whose worst case is mild. "
            "Check unbiasedness and consistency separately, and remember that consistency says nothing about "
            "your sample size. "
            "For a variance, some shrinkage of S² helps for any population with finite kurtosis, but the right "
            "amount depends on the model. "
            "And when one statistic, such as the maximum, carries the information about the support, do not "
            "average it away."
        ) as t:
            for row, frag in zip(rows, ["Ask what the tails", "When there is no formula", "Look at the whole",
                                        "Check unbiasedness", "For a variance", "And when one"]):
                t.wait_until(frag)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.6)
