"""Chapter 15, advanced undergraduate tier: sufficiency in practice.

A longer lecture that follows the undergraduate pages and their deep file.
It teaches what neither the undergraduate lecture (the definition, the
factorisation theorem, the uniform maximum, minimality, one Rao-Blackwell
example with a coin) nor the postgraduate lecture (sigma-fields, the proof,
completeness, Basu, Cramer-Rao, the likelihood principle) covers: reading a
statistic off a density, computing it on streams, Rao-Blackwell on three more
estimators, checking a model with what the statistic discards, and the traps.

Numbers (checked with numpy and scipy):

- Same total: Poisson calls A = 3, 5, 2, 6, 4 and B = 0, 9, 1, 6, 4 (both
  total 20); l_A - l_B = ln(3! 5! ... ) gap = 5.529 at every lambda, and
  lambda-hat = 4. Balls in boxes: 20 balls into 5 boxes (seed 1501). Given a
  total of 20 from n = 5 Poisson hours, P(first hour = k) is Binomial(20,
  1/5) for lambda = 3 (seed 1502, 24,979 kept of 600,000) and lambda = 5
  (seed 1503, 31,028 kept).
- Gamma, six waiting times: A = 1, 1, 6, 10, 11, 11 and B = 3, 4, 5, 5, 7, 16
  both have sum 40, sum of squares 380, mean 6.67, SD 4.76 (n - 1), so the
  moments estimate x-bar^2 / s^2 = 1.96 for both. Mean logs 1.48 and 1.74;
  likelihood shape estimates 1.35 and 3.28.
- Gamma shape 3, scale 2, n = 30, 5,000 samples (seed 1501): moments
  estimate mean 3.30, SD 1.00; likelihood estimate mean 3.31, SD 0.92.
- Uniform(theta, theta + 1) with theta = 2.3, 8 draws (seed 1511); window
  [max - 1, min] ends at 2.27 to 2.49.
- Streaming: 12 readings 54.8, 52.5, 39.6, 52.8, 45.2, 36.4, 37.6, 44.2,
  55.5, 64.7, 47.6, 56.9: n = 12, sum 587.8, sum of squares 29,620.40, mean
  48.98, SD 8.68. Machines of 4: (4, 199.7, 10,115.29), (4, 163.4, 6,735.40),
  (4, 224.7, 12,769.71).
- Cancellation: 1,000 N(0, 1) readings (seed 1502) plus an offset; true
  variance 1.0496. Totals formula: 1.05 at 0 and 10^4, -2.05 at 10^8, 0.00
  at 10^9. Centred (Welford) update: 1.05 at all four.
- Poisson zero count, n = 10, lambda = 2: target e^-2 = 0.1353; crude
  variance 0.1170; improved (0.9)^T variance 0.004055 = e^-4 (e^0.2 - 1),
  ratio 28.9. Plug-in e^-xbar: mean 0.1491, MSE 0.004602. Unbiased floor
  e^-4 lambda / n = 0.003663. Simulation 20,000 samples (seed 1511).
- Bernoulli variance, n = 6, p = 0.3: phi(T) = T(6 - T)/30 takes 0, 0.167,
  0.267, 0.3, 0.267, 0.167, 0; mean 0.21; variance 0.00854 against crude
  0.1659, ratio 19.4.
- Exponential lifetimes, n = 8, rate 0.5, P(X > 2) = e^-1 = 0.3679: crude
  variance 0.2325; improved (1 - 2/T)^7 has variance 0.01790 (ratio 13.0),
  values 0.008, 0.39, 0.62 at T = 4, 16, 30; plug-in e^(-2/xbar) mean 0.3475,
  MSE 0.01580. Simulation 20,000 samples (seed 1521).
- Clinic counts 0, 7, 1, 9, 2, 0, 8, 1: total 28, mean 3.5, sum of squared
  deviations 102, D = 29.14, chi-square_7 tail 0.000136; 28 balls into 8
  boxes, 400,000 draws (seed 1531): share with D >= 29.14 is 0.0002275, about
  1 in 4,396. Normal residuals: 20,000 samples of 10 for (0, 1) (seed 1532)
  and (50, 7) (seed 1533).
- Posterior after 7 heads in 10 with a uniform prior: Beta(8, 4), mean 0.667,
  95% interval 0.390 to 0.891.
- Interval lengths, sigma = 2, n = 25: 2 x 1.96 x 2 / 5 = 1.568 and
  2 x 1.96 x 2 = 7.840. Coverage in 10,000 trials (seed 1541): 94.74% from
  x-bar, 94.91% from X_1; ten intervals each from seed 1542.
- Logistic regression on ten patients (4 in group 0 with 1 yes, 6 in group 1
  with 5 yes): fitted 0.25 and 0.833; fitted totals 6 and 5 equal observed.
- P(mean > 0 | |mean| = a) = 1 / (1 + e^(-2 n mu a)); n = 4, mu = 0.5, a =
  0.5 gives 0.881.
- 20 readings N(0, 1), 20,000 repeats (seed 1551): SD of first reading 1.00,
  median 0.27, mean 0.22.
- Cauchy n = 200, 1,000 trials (seed 1561): location SD 0.102 from all data,
  0.108 from a 42-count histogram (40 bins on [-20, 20] plus two tails), 0.113
  from the median; large-sample limit sqrt(2/n) = 0.100.
- Pareto, m = 1, sizes 1.4, 2.9, 1.1, 5.6, 1.8, 1.2: sum of logs 3.989,
  alpha-hat = 6 / 3.989 = 1.504.
"""

from math import factorial

from manim import *
from scipy import integrate, optimize, stats
from scipy.special import digamma, gammaln, polygamma

import kit
from kit import theme as th
from kit.narration import split_sentences, spoken

EXTRA_SAY = [
    ("Lehmann-Scheffé", "Layman Sheffay"),
    ("Cramér-Rao", "Crah-mair Rao"),
    ("Basu's", "Bah-soo's"),
]


def voiced(text: str) -> str:
    out = []
    for sentence in split_sentences(text):
        for a, b in EXTRA_SAY:
            sentence = sentence.replace(a, b)
        v = spoken(sentence)
        out.append(v[:1].upper() + v[1:])
    return " ".join(out)


# Data and checked numbers ----------------------------------------------------

CALLS_A = np.array([3, 5, 2, 6, 4])
CALLS_B = np.array([0, 9, 1, 6, 4])


def pois_ll(x: np.ndarray, lam: float) -> float:
    return float(np.sum(x * np.log(lam) - lam - gammaln(x + 1)))


LL_GAP = float(np.sum(gammaln(CALLS_B + 1)) - np.sum(gammaln(CALLS_A + 1)))  # 5.53

# Balls in boxes: 20 calls rebuilt over 5 hours, and a check by rejection.
REBUILT = kit.rng(1501).multinomial(20, [0.2] * 5)


def conditional_first_box(lam: float, seed: int) -> np.ndarray:
    x = kit.rng(seed).poisson(lam, size=(600000, 5))
    keep = x.sum(axis=1) == 20
    return np.bincount(x[keep, 0], minlength=12)[:12] / keep.sum()


COND_3 = conditional_first_box(3, 1502)
COND_5 = conditional_first_box(5, 1503)
BINOM_20 = stats.binom.pmf(np.arange(12), 20, 0.2)

# Gamma, same mean and standard deviation, different shape.
WAIT_A = np.array([1, 1, 6, 10, 11, 11], dtype=float)
WAIT_B = np.array([3, 4, 5, 5, 7, 16], dtype=float)


def gamma_shape_mle(x: np.ndarray) -> float:
    s = np.log(x.mean()) - np.log(x).mean()
    return float(optimize.brentq(lambda a: np.log(a) - digamma(a) - s, 1e-3, 1e6))


def gamma_shape_mle_many(x: np.ndarray) -> np.ndarray:
    s = np.log(x.mean(axis=1)) - np.log(x).mean(axis=1)
    a = (3 - s + np.sqrt((s - 3) ** 2 + 24 * s)) / (12 * s)
    for _ in range(30):
        a = a - (np.log(a) - digamma(a) - s) / (1 / a - polygamma(1, a))
    return a


MLE_A, MLE_B = gamma_shape_mle(WAIT_A), gamma_shape_mle(WAIT_B)
MOM_AB = WAIT_A.mean() ** 2 / WAIT_A.var(ddof=1)

_g = kit.rng(1501).gamma(3, 2, size=(5000, 30))
G_MOM = _g.mean(axis=1) ** 2 / _g.var(axis=1, ddof=1)
G_MLE = gamma_shape_mle_many(_g)

# Uniform(theta, theta + 1): the window for theta.
UNI = np.round(2.3 + kit.rng(1511).uniform(0, 1, 8), 2)

# Streaming readings.
READ = np.array([54.8, 52.5, 39.6, 52.8, 45.2, 36.4, 37.6, 44.2, 55.5, 64.7, 47.6, 56.9])
CHUNKS = [READ[:4], READ[4:8], READ[8:]]


def totals(x: np.ndarray):
    return len(x), float(x.sum()), float((x**2).sum())


def naive_var(d: np.ndarray) -> float:
    n = len(d)
    return float(((d**2).sum() - n * d.mean() ** 2) / (n - 1))


def welford_var(d: np.ndarray) -> float:
    mean = m2 = 0.0
    for i, v in enumerate(d, 1):
        delta = v - mean
        mean += delta / i
        m2 += delta * (v - mean)
    return m2 / (len(d) - 1)


OFFSETS = [0.0, 1e4, 1e8, 1e9]
_z = kit.rng(1502).normal(0, 1, size=1000)
CANCEL = [(off, naive_var(off + _z), welford_var(off + _z)) for off in OFFSETS]
TRUE_VAR = float(np.var(_z, ddof=1))

# Rao-Blackwell, Poisson zero count: n = 10, lambda = 2.
PZ_N, PZ_LAM = 10, 2.0
PZ_TARGET = float(np.exp(-PZ_LAM))
PZ_VAR_CRUDE = PZ_TARGET * (1 - PZ_TARGET)
PZ_VAR_IMPROVED = float(np.exp(-2 * PZ_LAM) * (np.exp(PZ_LAM / PZ_N) - 1))
PZ_CR = float(np.exp(-2 * PZ_LAM) * PZ_LAM / PZ_N)
_tt = np.arange(0, 200)
_pt = stats.poisson.pmf(_tt, PZ_N * PZ_LAM)
PZ_PLUG_MEAN = float((np.exp(-_tt / PZ_N) * _pt).sum())
PZ_PLUG_MSE = float((((np.exp(-_tt / PZ_N)) - PZ_TARGET) ** 2 * _pt).sum())
_x = kit.rng(1511).poisson(PZ_LAM, size=(20000, PZ_N))
PZ_IMPROVED = (1 - 1 / PZ_N) ** _x.sum(axis=1)
PZ_PLUG = np.exp(-_x.mean(axis=1))

# Bernoulli variance: n = 6, p = 0.3.
BV_N, BV_P = 6, 0.3
BV_T = np.arange(BV_N + 1)
BV_PHI = BV_T * (BV_N - BV_T) / (BV_N * (BV_N - 1))
BV_PMF = stats.binom.pmf(BV_T, BV_N, BV_P)
BV_TARGET = BV_P * (1 - BV_P)
BV_VAR_CRUDE = BV_TARGET * (1 - BV_TARGET)
BV_VAR_IMPROVED = float((BV_PHI**2 * BV_PMF).sum() - BV_TARGET**2)

# Exponential lifetimes: n = 8, rate 0.5, P(X > 2).
EX_N, EX_LAM, EX_T0 = 8, 0.5, 2.0
EX_TARGET = float(np.exp(-EX_LAM * EX_T0))
EX_VAR_CRUDE = EX_TARGET * (1 - EX_TARGET)


def ex_phi(total):
    return np.clip(1 - EX_T0 / np.asarray(total, dtype=float), 0, None) ** (EX_N - 1)


def _ex_expect(f):
    dens = stats.gamma(EX_N, scale=1 / EX_LAM).pdf
    return integrate.quad(lambda t: f(t) * dens(t), 0, np.inf, limit=200)[0]


EX_PHI_MEAN = _ex_expect(lambda t: float(ex_phi(t)))
EX_VAR_IMPROVED = _ex_expect(lambda t: float(ex_phi(t)) ** 2) - EX_TARGET**2
EX_PLUG_MEAN = _ex_expect(lambda t: float(np.exp(-EX_LAM * 0 - EX_T0 * EX_N / t)))
EX_PLUG_MSE = _ex_expect(lambda t: float((np.exp(-EX_T0 * EX_N / t) - EX_TARGET) ** 2))
_e = kit.rng(1521).exponential(1 / EX_LAM, size=(20000, EX_N))
EX_IMPROVED = ex_phi(_e.sum(axis=1))
EX_PLUG = np.exp(-EX_T0 * EX_N / _e.sum(axis=1))

# Clinic counts.
CLINIC = np.array([0, 7, 1, 9, 2, 0, 8, 1])
CL_MEAN = CLINIC.mean()
CL_SS = float(((CLINIC - CL_MEAN) ** 2).sum())
CL_D = CL_SS / CL_MEAN
CL_P_CHI = float(stats.chi2.sf(CL_D, 7))
_m = kit.rng(1531).multinomial(28, [1 / 8] * 8, size=400000)
CL_SIM_D = ((_m - CL_MEAN) ** 2).sum(axis=1) / CL_MEAN
CL_P_EXACT = float((CL_SIM_D >= CL_D - 1e-9).mean())

# Normal residuals.
def first_residual(mu: float, sigma: float, seed: int) -> np.ndarray:
    x = kit.rng(seed).normal(mu, sigma, size=(20000, 10))
    return (x[:, 0] - x.mean(axis=1)) / x.std(axis=1, ddof=1)


RES_A = first_residual(0, 1, 1532)
RES_B = first_residual(50, 7, 1533)

# Beta posterior after 7 heads in 10 tosses.
SEQ_1 = "HHTHHTHTHH"
SEQ_2 = "TTHHHHHHHT"
POST = stats.beta(8, 4)
POST_LO, POST_HI = POST.ppf([0.025, 0.975])

# Confidence intervals from X1 and from x-bar.
CI_SIGMA, CI_N, CI_MU = 2.0, 25, 10.0
Z95 = float(stats.norm.ppf(0.975))
_ci = kit.rng(1541).normal(CI_MU, CI_SIGMA, size=(10000, CI_N))
CI_COV_ONE = float((np.abs(_ci[:, 0] - CI_MU) <= Z95 * CI_SIGMA).mean())
CI_COV_MEAN = float((np.abs(_ci.mean(axis=1) - CI_MU) <= Z95 * CI_SIGMA / 5).mean())
_ci10 = kit.rng(1542).normal(CI_MU, CI_SIGMA, size=(10, CI_N))

# Logistic regression with a binary group.
LG_X = np.array([0, 0, 0, 0, 1, 1, 1, 1, 1, 1])
LG_Y = np.array([0, 1, 0, 0, 1, 1, 0, 1, 1, 1])


def _logistic():
    X = np.c_[np.ones(10), LG_X]
    b = np.zeros(2)
    for _ in range(25):
        p = 1 / (1 + np.exp(-X @ b))
        b += np.linalg.solve(X.T @ ((p * (1 - p))[:, None] * X), X.T @ (LG_Y - p))
    return b, 1 / (1 + np.exp(-X @ b))


LG_B, LG_P = _logistic()

# Price of discarding.
_n = kit.rng(1551).normal(0, 1, size=(20000, 20))
PR_ONE, PR_MED, PR_MEAN = _n[:, 0], np.median(_n, axis=1), _n.mean(axis=1)

# Cauchy: exact, binned, and median.
CA_N, CA_R = 200, 1000
_c = kit.rng(1561).standard_cauchy(size=(CA_R, CA_N))
_grid = np.arange(-3, 3.0001, 0.01)
_edges = np.r_[-np.inf, np.linspace(-20, 20, 41), np.inf]
_lp = np.log(np.diff(stats.cauchy.cdf(_edges[:, None] - _grid[None, :]), axis=0))
CA_EXACT = np.array([_grid[(-np.log1p((r[:, None] - _grid[None, :]) ** 2).sum(axis=0)).argmax()] for r in _c])
CA_BIN = np.array([_grid[(np.histogram(r, bins=_edges)[0][:, None] * _lp).sum(axis=0).argmax()] for r in _c])
CA_MED = np.median(_c, axis=1)

# Pareto file sizes.
PARETO_M = 1.0
SIZES = np.array([1.4, 2.9, 1.1, 5.6, 1.8, 1.2])
PARETO_S = float(np.log(SIZES / PARETO_M).sum())
PARETO_A = len(SIZES) / PARETO_S


# Helpers ---------------------------------------------------------------------


def lax(x_range, lo, hi, step, width, height, x_numbers=None, x_label=None, decimals=0):
    """Axes whose baseline is at the bottom; plot with `lplot`, place with `at`."""
    ax = kit.axes(x_range, [0, hi - lo, step], width=width, height=height, x_numbers=x_numbers,
                  x_label=x_label, decimals=decimals)
    ax.y0 = lo
    return ax


def at(ax, x: float, y: float):
    return ax.c2p(x, y - ax.y0)


def lplot(ax, f, x_range, color, stroke=th.STROKE_CURVE):
    top = ax.y_range[1]
    lo, hi = x_range
    return ax.plot(lambda v: float(np.clip(f(v) - ax.y0, 0, top)), x_range=[lo, hi, (hi - lo) / 400],
                   color=color, stroke_width=stroke)


def pmf_bars(ax, values, color, opacity=0.35):
    k = np.arange(len(values))
    return kit.bars(ax, np.arange(len(values) + 1) - 0.5, values, color=color, fill_opacity=opacity)


def hist_bars(ax, data, edges, color, opacity=0.35):
    counts, _ = np.histogram(data, bins=edges)
    return kit.bars(ax, edges, counts / (len(data) * np.diff(edges)), color=color, fill_opacity=opacity)


def card(head, color, body, width=4.15, height=5.0, filled=False):
    h = kit.label(head, size=th.SIZE_LABEL, color=color, weight=SEMIBOLD)
    b = kit.prose(body, size=th.SIZE_LABEL, color=th.INK_2, width=width - 0.65)
    col = VGroup(h, b).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
    panel = RoundedRectangle(width=width, height=height, corner_radius=0.12,
                             fill_color=th.tint(color, 0.10 if filled else 0.05), fill_opacity=1,
                             stroke_color=color if filled else th.RULE, stroke_width=2.5 if filled else 1.5)
    col.move_to(panel).align_to(panel, UP).shift(DOWN * 0.3)
    col.align_to(panel, LEFT).shift(RIGHT * 0.22)
    return VGroup(panel, col)

class Lecture(kit.Lecture):
    def narrate(self, text, say=None, **kwargs):
        if say is None and any(a in text for a, _ in EXTRA_SAY):
            say = voiced(text)
        return super().narrate(text, say=say, **kwargs)

    def construct(self):
        self.title_slide(
            narration=(
                "Sufficiency and data reduction, in depth. "
                "How much of your data can you throw away and lose nothing?"
            )
        )
        self.recap()
        self.same_total()
        self.balls_in_boxes()
        self.sorting()
        self.plan()
        # Reading the statistic off the density.
        self.sort_the_terms()
        self.family_table()
        self.pareto()
        self.memory_table()
        self.same_mean_sd()
        self.moments_vs_mle()
        self.uniform_window()
        self.cauchy_dimension()
        # Computing the statistic.
        self.running_totals()
        self.merge()
        self.cancellation()
        self.centred_sums()
        # Rao-Blackwell with numbers.
        self.rb_recipe()
        self.zero_count()
        self.zero_count_sim()
        self.plug_in()
        self.bern_derive()
        self.bern_numbers()
        self.not_sufficient()
        self.exp_stick()
        self.exp_formula()
        self.exp_results()
        # Checking the model.
        self.clinic_counts()
        self.dispersion()
        self.exact_conditional()
        self.normal_residuals()
        self.fisher_rule()
        # Where sufficiency pays off.
        self.posterior_only_t()
        self.ci_cost()
        self.glm_margins()
        self.map_table()
        # Traps and limits.
        self.function_trap()
        self.sufficient_for_what()
        self.mistakes()
        self.price_of_discarding()
        self.approx_sufficient()
        self.checklist()
        self.closing_slide(
            [
                r"Sort the log-density: the terms that multiply $x$ name the statistic.",
                r"Store sums that merge, in a numerically stable form.",
                r"Condition a crude estimator on the statistic to improve it.",
                r"What the statistic discards is where model failures show.",
                r"Only a one-to-one function of a sufficient statistic is sufficient.",
            ],
            narration=(
                "Here is what to keep. "
                "To find a sufficient statistic, sort the terms of the log-density; the terms that multiply "
                "functions of x name the statistic. "
                "In practice, store sums that merge across machines, and keep them in a form that is stable "
                "in floating point. "
                "To improve a crude unbiased estimator, average it over the distribution of the data given the "
                "statistic. "
                "Remember that the part of the data the statistic discards is where a wrong model shows itself. "
                "And a function of a sufficient statistic is sufficient only when it loses nothing, which means "
                "it is one-to-one. "
                "The next chapter asks how to say how sure you are, and builds intervals from exactly these "
                "summaries."
            ),
            stepping_up=(
                r"The postgraduate lecture adds completeness, Basu's theorem, and the Cramér-Rao bound; "
                r"the research page asks which models allow exact compression at all."
            ),
            book_section="s-stepping-up",
        )

    # Opening -----------------------------------------------------------------

    def recap(self):
        self.slide("recap", "Where this lecture sits", book_section="s-what-you-already-know")
        ug = card("Undergraduate lecture", th.tier_color("undergrad"),
                  r"The definition by conditional distribution; the factorisation theorem on four models; "
                  r"the uniform maximum; minimal sufficiency; and Rao-Blackwell with a coin and its proof.")
        pg = card("Postgraduate lecture", th.tier_color("postgrad"),
                  r"Sufficiency without densities; the proof of factorisation; completeness, Lehmann-Scheffé "
                  r"and Basu; the Cramér-Rao bound; and the likelihood principle.")
        me = card("In this lecture", self.color,
                  r"Reading the statistic off a density; computing it on streams; Rao-Blackwell on three more "
                  r"estimators; checking a model with what is discarded; traps. "
                  r"If the basics are unfamiliar, watch the undergraduate slides ``Sufficiency, precisely'' and "
                  r"``The factorisation theorem'' first.", filled=True)
        tallest = max(c[1].height for c in (ug, pg, me)) + 0.6
        for c in (ug, pg, me):
            c[0].stretch_to_fit_height(tallest)
            c[1].align_to(c[0], UP).shift(DOWN * 0.3)
        row = VGroup(ug, pg, me).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        self.place(row)
        with self.narrate(
            "Here is where this lecture sits. "
            "The undergraduate lecture defines sufficiency through a conditional distribution, proves the "
            "factorisation theorem on four models, shows why the maximum is sufficient for a uniform, "
            "and uses a coin to show how Rao-Blackwell improves an estimator. "
            "The postgraduate lecture removes the densities, proves factorisation, and adds completeness, "
            "Basu's theorem, the Cramér-Rao bound, and the likelihood principle. "
            "This lecture covers material that neither of those two does. "
            "It shows how to read a sufficient statistic off a density, how to compute one on a stream of data, "
            "how Rao-Blackwell works on three more estimators, how to check a model with what the statistic "
            "throws away, and where the idea can mislead you. "
            "If the basics are unfamiliar, watch the undergraduate slides called Sufficiency, precisely, and "
            "The factorisation theorem, and then come back. "
            "The next three slides rebuild only what you need, with a fresh example.",
        ) as t:
            t.wait_until("The undergraduate lecture defines")
            self.play(FadeIn(ug, shift=UP * 0.1), run_time=0.8)
            t.wait_until("The postgraduate lecture removes")
            self.play(FadeIn(pg, shift=UP * 0.1), run_time=0.8)
            t.wait_until("This lecture covers")
            self.play(FadeIn(me, shift=UP * 0.1), run_time=0.8)

    # Foundations -------------------------------------------------------------

    def same_total(self):
        self.slide("same-total", "Same total, same evidence", book_section="s-sufficiency-precisely")
        lo, hi = pois_ll(CALLS_B, 1.0) - 0.5, pois_ll(CALLS_A, 4.0) + 1.0
        ax = lax([1.0, 9.0, 1], lo, hi, 4, width=6.6, height=3.9, x_numbers=[1, 3, 5, 7, 9], x_label=r"\lambda")
        ca = lplot(ax, lambda v: pois_ll(CALLS_A, v), [1.0, 9.0], self.color)
        cb = lplot(ax, lambda v: pois_ll(CALLS_B, v), [1.0, 9.0], th.ORANGE)
        peak = kit.vline(ax, 4.0, pois_ll(CALLS_A, 4.0) - lo, color=th.INK_3)
        peak_t = kit.math_label(r"\hat\lambda = 4", color=th.INK_3).next_to(at(ax, 4.0, lo), DOWN, buff=0.55)
        ax_group = VGroup(ax, ca, cb, peak, peak_t)
        da = VGroup(kit.label("Supervisor A", size=th.SIZE_LABEL, color=self.color, weight=SEMIBOLD),
                    kit.math_label(r"3,\ 5,\ 2,\ 6,\ 4", size=th.SIZE_SMALL, color=th.INK_2)
                    ).arrange(DOWN, aligned_edge=LEFT, buff=0.15)
        db = VGroup(kit.label("Supervisor B", size=th.SIZE_LABEL, color=th.ORANGE, weight=SEMIBOLD),
                    kit.math_label(r"0,\ 9,\ 1,\ 6,\ 4", size=th.SIZE_SMALL, color=th.INK_2)
                    ).arrange(DOWN, aligned_edge=LEFT, buff=0.15)
        gap = kit.formula(r"\ell_A(\lambda) - \ell_B(\lambda) = %.2f" % LL_GAP, size=th.SIZE_MATH_SMALL)
        gap_note = kit.label("for every λ", size=th.SIZE_LABEL, color=th.INK_3)
        side = VGroup(da, db, VGroup(gap, gap_note).arrange(DOWN, aligned_edge=LEFT, buff=0.12)
                      ).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        group = VGroup(ax_group, side).arrange(RIGHT, buff=0.8)
        self.place(group)
        with self.narrate(
            "Two supervisors record calls per hour for five hours. "
            "A saw 3, 5, 2, 6, and 4. "
            "B saw 0, 9, 1, 6, and 4. "
            "Both totals are 20. "
            "Plot each log-likelihood for a Poisson rate λ, and you get two curves, one sitting above the other. "
            "The gap is 5.53 at every value of λ. "
            "So the two curves have the same shape and the same peak, at 4 calls an hour. "
            "The order and the split carry only a constant, and a constant never helps you choose between "
            "values of λ."
        ) as t:
            self.play(Create(ax), run_time=0.8)
            t.wait_until("A saw")
            self.play(FadeIn(da), run_time=0.5)
            t.wait_until("B saw")
            self.play(FadeIn(db), run_time=0.5)
            t.wait_until("Plot each")
            self.play(Create(ca), run_time=1.0)
            self.play(Create(cb), run_time=1.0)
            t.wait_until("The gap is")
            self.play(FadeIn(side[2]), run_time=0.8)
            t.wait_until("So the two curves")
            self.play(Create(peak), FadeIn(peak_t), run_time=0.8)

    def balls_in_boxes(self):
        self.slide("balls-in-boxes", "Rebuild the data from the total", book_section="s-sufficiency-precisely")
        # Left: five boxes holding the rebuilt record.
        boxes = VGroup()
        for i, c in enumerate(REBUILT):
            frame = Rectangle(width=0.95, height=1.6, stroke_color=th.INK_3, stroke_width=2.5,
                              fill_color=th.CHROME, fill_opacity=1)
            num = kit.math_label(str(int(c)), size=th.SIZE_BODY, color=self.color).move_to(frame)
            boxes.add(VGroup(frame, num))
        boxes.arrange(RIGHT, buff=0.14)
        box_cap = kit.label("one rebuilt record, 20 calls in 5 hours", size=th.SIZE_LABEL, color=th.INK_3)
        left = VGroup(boxes, box_cap).arrange(DOWN, buff=0.35)
        # Right: first box count given total 20.
        ax = kit.axes([-0.5, 11.5, 1], [0, 0.26, 0.05], width=6.0, height=3.2, x_numbers=list(range(0, 12, 2)),
                      x_label=r"\text{first hour's count}")
        bars = pmf_bars(ax, BINOM_20, th.INK_4, opacity=0.25)
        d3 = kit.scatter(ax, np.arange(12), COND_3, color=self.color, radius=0.075, opacity=0.95)
        d5 = kit.scatter(ax, np.arange(12), COND_5, color=th.ORANGE, radius=0.075, opacity=0.95)
        leg = kit.legend([(r"\text{Binomial}(20, 1/5)", th.INK_4), (r"\text{real data, } \lambda = 3", self.color),
                          (r"\text{real data, } \lambda = 5", th.ORANGE)], size=th.SIZE_LABEL - 2)
        leg.move_to(ax.c2p(8.0, 0.2))
        right = VGroup(ax, bars, d3, d5, leg)
        group = VGroup(left, right).arrange(RIGHT, buff=0.7)
        self.place(group)
        with self.narrate(
            "Next, go the other way. "
            "Suppose you keep only the total, 20 calls. "
            "You can rebuild a fake five-hour record without knowing λ. "
            "Drop 20 balls at random into five boxes, each ball equally likely to land in any box. "
            "Here is one rebuilt record. "
            "To check the recipe, I simulated real data at rate 3, and again at rate 5, and kept only the "
            "records that totalled 20. "
            "The first hour's count follows the same Binomial distribution both times, matching the bars. "
            "That is sufficiency at work: given the total, the rate has nothing left to say."
        ) as t:
            t.wait_until("Drop 20 balls")
            self.play(FadeIn(boxes[0]), run_time=0.3)
            for b in boxes[1:]:
                self.play(FadeIn(b), run_time=0.3)
            t.wait_until("Here is one")
            self.play(FadeIn(box_cap), run_time=0.5)
            t.wait_until("To check the recipe")
            self.play(Create(ax), FadeIn(bars), run_time=1.0)
            self.play(FadeIn(d3), run_time=0.8)
            self.play(FadeIn(d5), FadeIn(leg), run_time=0.8)

    def sorting(self):
        self.slide("sorting", "The cheapest reduction: sort", book_section="s-the-conditional-distribution-computed-three-times")
        values = [3, 5, 2, 6]
        cols = [self.color, th.ORANGE, th.TEAL, th.PURPLE]

        def disc(v, c):
            d = Circle(radius=0.5, fill_color=c, fill_opacity=0.16, stroke_color=c, stroke_width=3)
            return VGroup(d, kit.math_label(str(v), size=th.SIZE_BODY, color=c).move_to(d))

        discs = VGroup(*[disc(v, c) for v, c in zip(values, cols)]).arrange(RIGHT, buff=0.5)
        slots = [d.get_center().copy() for d in discs]
        formula = kit.formula(r"4! = 24", size=th.SIZE_MATH)
        note = kit.prose(r"Given the sorted values, each of the $n!$ orderings is equally likely, "
                         r"whatever the parameter.", size=th.SIZE_SMALL, color=th.INK_3, width=9.0)
        col = VGroup(discs, formula, note).arrange(DOWN, buff=0.6)
        self.place(col)
        slots = [d.get_center().copy() for d in discs]
        perms = [(2, 0, 3, 1), (1, 3, 0, 2), (3, 2, 1, 0), (0, 3, 2, 1), (0, 1, 2, 3)]
        with self.narrate(
            "The first reduction needs no model at all. "
            "Take any independent sample from one distribution, and sort it. "
            "The sorted values are sufficient, because given them, every one of the n factorial orderings is "
            "equally likely, whatever the parameter. "
            "With four values that is 24 orderings. "
            "Watch them shuffle: none is more informative than another. "
            "So the order tells you nothing about the parameter. "
            "Real reductions go further than sorting, and that is what the rest of this lecture is about."
        ) as t:
            self.play(FadeIn(discs), run_time=0.6)
            t.wait_until("With four values")
            self.play(FadeIn(formula), run_time=0.6)
            t.wait_until("Watch them shuffle")
            for p in perms[:-1]:
                self.play(*[discs[i].animate.move_to(slots[j]) for j, i in enumerate(p)], run_time=0.55)
            self.play(*[discs[i].animate.move_to(slots[j]) for j, i in enumerate(perms[-1])], run_time=0.55)
            t.wait_until("So the order")
            self.play(FadeIn(note), run_time=0.6)

    def plan(self):
        self.slide("plan", "Five themes", book_section="s-what-you-already-know")
        rows = kit.bullets(
            [
                r"Reading the sufficient statistic off the density, and when no short one exists.",
                r"Computing it: streams, merging, and floating-point care.",
                r"Rao-Blackwell on three more estimators, with every variance computed.",
                r"Checking a model with the part of the data the statistic discards.",
                r"Where sufficiency pays off later in the book, and its traps and limits.",
            ],
            size=th.SIZE_BODY,
            width=11.8,
            marker_color=self.color,
        )
        self.place(rows)
        with self.narrate(
            "Five themes organise the rest of the lecture. "
            "First, how to read the sufficient statistic off a density, and what happens when no short one "
            "exists. "
            "Second, how to compute it on streams of data, and merge it across machines, without losing "
            "accuracy. "
            "Third, Rao-Blackwell on three more estimators, with every variance computed. "
            "Fourth, how to check a model with the part of the data the statistic throws away. "
            "Fifth, where sufficiency pays off later in the book, and the traps and limits to watch for."
        ) as t:
            for row, frag in zip(rows, ["First, how", "Second, how", "Third, Rao", "Fourth, how", "Fifth, where"]):
                t.wait_until(frag)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.6)

    # Reading the statistic off the density -----------------------------------

    def sort_the_terms(self):
        self.slide("sort-the-terms", "Sort the terms of the log-density",
                   book_section="s-exponential-families-reading-the-statistic-off-the-density")
        line1 = kit.formula(
            r"\log f(x;\mu,\sigma^2) =",
            r"-\tfrac12\log(2\pi\sigma^2) - \tfrac{\mu^2}{2\sigma^2}",
            r"+\ \tfrac{\mu}{\sigma^2}\,x",
            r"-\ \tfrac{1}{2\sigma^2}\,x^2",
            size=th.SIZE_MATH_SMALL,
        )
        line1[1].set_color(th.INK_4)
        line1[2].set_color(self.color)
        line1[3].set_color(th.ORANGE)
        cap1 = kit.label("θ only", size=th.SIZE_LABEL, color=th.INK_4).next_to(line1[1], DOWN, buff=0.3)
        cap2 = kit.label("θ × x", size=th.SIZE_LABEL, color=self.color).next_to(line1[2], DOWN, buff=0.3)
        cap3 = kit.label("θ × x²", size=th.SIZE_LABEL, color=th.ORANGE).next_to(line1[3], DOWN, buff=0.3)
        cap2.align_to(cap3, DOWN)
        cap1.align_to(cap3, DOWN)
        line2 = kit.formula(
            r"\sum_{i=1}^n \log f(x_i) = \cdots + \tfrac{\mu}{\sigma^2}",
            r"\sum_i x_i",
            r"- \tfrac{1}{2\sigma^2}",
            r"\sum_i x_i^2",
            size=th.SIZE_MATH_SMALL,
        )
        line2[1].set_color(self.color)
        line2[3].set_color(th.ORANGE)
        stat = kit.formula(r"T = \Big(\sum_i X_i,\ \sum_i X_i^2\Big)", size=th.SIZE_MATH_SMALL)
        col = VGroup(VGroup(line1, cap1, cap2, cap3), line2, stat).arrange(DOWN, buff=0.75)
        self.place(col)
        with self.narrate(
            "Here is a recipe that finds a sufficient statistic without any cleverness. "
            "Take the logarithm of the density, and sort the terms by what they involve. "
            "For a normal with both parameters unknown, one group involves only μ and σ. "
            "The next is a function of the parameters times x. "
            "The last is a function of the parameters times x squared. "
            "Add over the sample, and the data enter only through two sums: the sum of the x's, and the sum "
            "of the x squared. "
            "Those two sums are the sufficient statistic. "
            "A term that mixes x and the parameters in any other way breaks the recipe."
        ) as t:
            self.play(FadeIn(line1[0]), run_time=0.6)
            t.wait_until("Take the logarithm")
            self.play(FadeIn(line1[1]), FadeIn(cap1), run_time=0.6)
            t.wait_until("The next is")
            self.play(FadeIn(line1[2]), FadeIn(cap2), run_time=0.6)
            t.wait_until("The last is")
            self.play(FadeIn(line1[3]), FadeIn(cap3), run_time=0.6)
            t.wait_until("Add over the sample")
            self.play(FadeIn(line2), run_time=0.9)
            t.wait_until("Those two sums")
            self.play(FadeIn(stat), run_time=0.7)

    def family_table(self):
        self.slide("family-table", "The count is the parameters, not the sample",
                   book_section="s-exponential-families-reading-the-statistic-off-the-density")
        tab = kit.table(
            [
                [r"Poisson$(\lambda)$", r"$x$", r"$\sum x_i$", "1"],
                [r"Exponential, rate $\lambda$", r"$x$", r"$\sum x_i$", "1"],
                [r"Gamma$(\alpha, \beta)$", r"$\log x,\ x$", r"$\sum \log x_i,\ \sum x_i$", "2"],
                [r"Beta$(a, b)$", r"$\log x,\ \log(1-x)$", r"$\sum \log x_i,\ \sum \log(1-x_i)$", "2"],
                [r"Normal$(\mu, \sigma^2)$", r"$x,\ x^2$", r"$\sum x_i,\ \sum x_i^2$", "2"],
            ],
            header=["Family", "Terms that multiply parameters", "Sufficient statistic", "Numbers kept"],
            align=["l", "l", "l", "c"],
            highlight_rows=[2],
        )
        self.place(tab)
        with self.narrate(
            "The same recipe works for most families you meet. "
            "Poisson and exponential data need one number, the total. "
            "Gamma, beta, and normal data need two. "
            "The count of numbers is the number of parameters, not the sample size. "
            "A million gamma readings reduce to two numbers. "
            "Look at the gamma row. "
            "One of its sums is the sum of the logarithms, which is the geometric mean in disguise. "
            "Keep that in mind, because the next slides show why it matters."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.6)
            t.wait_until("Poisson and exponential")
            self.play(FadeIn(VGroup(*tab.cells[1])), FadeIn(VGroup(*tab.cells[2])), run_time=0.8)
            t.wait_until("Gamma, beta")
            self.play(FadeIn(VGroup(*tab.cells[3])), FadeIn(VGroup(*tab.cells[4])), FadeIn(VGroup(*tab.cells[5])),
                      run_time=1.0)
            t.wait_until("Look at the gamma row")
            self.play(FadeIn(tab.bands), run_time=0.6)

    def pareto(self):
        self.slide("pareto", "The recipe on another family: file sizes",
                   book_section="s-the-factorisation-theorem")
        steps = kit.Derivation(
            [
                r"f(x;\alpha) &= \alpha\, m^{\alpha}\, x^{-(\alpha+1)}, \quad x > m",
                r"\log f &= \log\alpha + \alpha\log m - (\alpha+1)\log x",
                r"\hat\alpha &= \frac{n}{\sum_i \log(x_i/m)}",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        data = kit.prose(
            r"Six files, in MB, with $m = 1$: 1.4, 2.9, 1.1, 5.6, 1.8, 1.2. "
            rf"Then $\sum_i \log x_i = {PARETO_S:.2f}$ and $\hat\alpha = 6/{PARETO_S:.2f} = {PARETO_A:.2f}$.",
            size=th.SIZE_SMALL, width=10.5)
        col = VGroup(steps, data).arrange(DOWN, buff=0.7, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Try the recipe on a family that is not in the table. "
            "File sizes often follow a Pareto distribution: no file is smaller than a known minimum m, and large "
            "files are rare, with a tail controlled by α. "
            "Take the logarithm of the density. "
            "The only term that multiplies the parameter and involves x is minus α times log x. "
            "So the sum of the logarithms is sufficient, and one number is enough. "
            "Setting the slope of the log-likelihood to zero gives α hat equal to n over that sum. "
            "For six files of 1.4, 2.9, 1.1, 5.6, 1.8, and 1.2 megabytes, with m equal to 1, the sum of the "
            f"logarithms is {PARETO_S:.2f}, and α hat is {PARETO_A:.2f}."
        ) as t:
            self.play(steps.show(0), run_time=0.8)
            t.wait_until("Take the logarithm")
            self.play(steps.show(1), run_time=0.8)
            t.wait_until("Setting the slope")
            self.play(steps.show(2), run_time=0.8)
            t.wait_until("For six files")
            self.play(FadeIn(data), run_time=0.8)

    def same_mean_sd(self):
        self.slide("same-mean-sd", "Same mean, same spread, different shape",
                   book_section="s-exponential-families-reading-the-statistic-off-the-density")
        ax_a = kit.axes([0, 17, 1], [0, 1, 1], width=6.4, height=0.7, show_y_axis=False)
        ax_b = kit.axes([0, 17, 1], [0, 1, 1], width=6.4, height=0.7, show_y_axis=False, x_numbers=[0, 5, 10, 15],
                        x_label=r"\text{minutes}")
        dots_a = kit.dots_on_axis(ax_a, WAIT_A, color=self.color, radius=0.1, y=0.0)
        dots_b = kit.dots_on_axis(ax_b, WAIT_B, color=th.ORANGE, radius=0.1, y=0.0)
        tag_a = kit.label("Set A", size=th.SIZE_LABEL, color=self.color, weight=SEMIBOLD)
        tag_b = kit.label("Set B", size=th.SIZE_LABEL, color=th.ORANGE, weight=SEMIBOLD)
        row_a = VGroup(ax_a, dots_a)
        row_b = VGroup(ax_b, dots_b)
        plots = VGroup(VGroup(tag_a, row_a).arrange(DOWN, buff=0.25, aligned_edge=LEFT),
                       VGroup(tag_b, row_b).arrange(DOWN, buff=0.25, aligned_edge=LEFT)).arrange(DOWN, buff=0.9, aligned_edge=LEFT)
        mean_log = lambda x: float(np.log(x).mean())
        tab = kit.table(
            [
                ["Total", f"{WAIT_A.sum():.0f}", f"{WAIT_B.sum():.0f}"],
                ["Standard deviation", f"{WAIT_A.std(ddof=1):.2f}", f"{WAIT_B.std(ddof=1):.2f}"],
                [r"Moments $\hat\alpha$", f"{MOM_AB:.2f}", f"{MOM_AB:.2f}"],
                ["Mean of logs", f"{mean_log(WAIT_A):.2f}", f"{mean_log(WAIT_B):.2f}"],
                [r"Likelihood $\hat\alpha$", f"{MLE_A:.2f}", f"{MLE_B:.2f}"],
            ],
            header=["Quantity", "A", "B"],
            align=["l", "c", "c"],
            size=th.SIZE_LABEL + 2,
            highlight_rows=[4],
        )
        group = VGroup(plots, tab).arrange(RIGHT, buff=0.8)
        self.place(group)
        with self.narrate(
            "Here are two sets of six waiting times, in minutes, that we model as gamma. "
            "Both add up to 40. "
            f"Both have a standard deviation of {WAIT_A.std(ddof=1):.2f}. "
            "A report that gives only the mean and standard deviation cannot tell them apart. "
            f"The method of moments gives the shape estimate {MOM_AB:.2f} for both. "
            f"But the mean of the logarithms differs: {mean_log(WAIT_A):.2f} for A, and {mean_log(WAIT_B):.2f} for B. "
            f"Solve the likelihood equation, and the shape estimates are {MLE_A:.2f} and {MLE_B:.2f}. "
            "Same summary, very different conclusions. "
            "The mean and standard deviation threw away what the shape needed."
        ) as t:
            self.play(FadeIn(ax_a), FadeIn(ax_b), FadeIn(tag_a), FadeIn(tag_b), run_time=0.6)
            self.play(FadeIn(dots_a), FadeIn(dots_b), run_time=0.8)
            t.wait_until("Both add up")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(VGroup(*tab.cells[1])), run_time=0.6)
            t.wait_until("Both have a standard")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.5)
            t.wait_until("The method of moments")
            self.play(FadeIn(VGroup(*tab.cells[3])), run_time=0.5)
            t.wait_until("But the mean of the logarithms")
            self.play(FadeIn(VGroup(*tab.cells[4])), run_time=0.5)
            t.wait_until("Solve the likelihood")
            self.play(FadeIn(VGroup(*tab.cells[5])), FadeIn(tab.bands), run_time=0.8)

    def moments_vs_mle(self):
        self.slide("moments-vs-mle", "Does the discarded part matter on average?",
                   book_section="s-a-simulation-you-can-run")
        edges = np.arange(0.5, 8.01, 0.25)
        hm = np.histogram(np.clip(G_MOM, 0.5, 7.99), bins=edges)[0] / (len(G_MOM) * 0.25)
        hl = np.histogram(np.clip(G_MLE, 0.5, 7.99), bins=edges)[0] / (len(G_MLE) * 0.25)
        top = float(np.ceil(max(hm.max(), hl.max()) * 10) / 10) + 0.1
        ax = kit.axes([0.5, 8.0, 1], [0, top, 0.1], width=7.4, height=3.8, show_y_axis=False,
                      x_numbers=[1, 2, 3, 4, 5, 6, 7, 8], x_label=r"\hat\alpha")
        bm = kit.bars(ax, edges, hm, color=th.INK_4, fill_opacity=0.35)
        bl = kit.bars(ax, edges, hl, color=self.color, fill_opacity=0.35)
        truth = kit.vline(ax, 3.0, top * 0.95, color=th.INK_3)
        truth_t = kit.math_label(r"\alpha = 3", color=th.INK_3).next_to(ax.c2p(3.0, top * 0.95), UP, buff=0.08)
        panel = VGroup(ax, bm, bl, truth, truth_t)
        rows = VGroup(
            kit.prose(rf"\textbf{{Moments}} (mean, SD): SD of $\hat\alpha$ is {G_MOM.std():.2f}", size=th.SIZE_SMALL,
                      color=th.INK_3, width=4.6),
            kit.prose(rf"\textbf{{Likelihood}} (sufficient pair): SD of $\hat\alpha$ is {G_MLE.std():.2f}",
                      size=th.SIZE_SMALL, color=self.color, width=4.6),
            kit.prose(r"5\,000 samples of 30 gamma readings, shape 3, scale 2.", size=th.SIZE_LABEL, color=th.INK_3,
                      width=4.6),
        ).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        group = VGroup(panel, rows).arrange(RIGHT, buff=0.6)
        self.place(group)
        with self.narrate(
            "Does it matter on average? "
            "Draw 5,000 samples of 30 gamma readings, with shape 3. "
            "Estimate the shape two ways. "
            "The method of moments uses only the mean and standard deviation. "
            "The maximum likelihood estimate uses the sufficient pair. "
            f"Both are centred a little above 3, near {G_MOM.mean():.1f}. "
            f"The spread differs. The moments estimate has a standard deviation of {G_MOM.std():.2f}. "
            f"The maximum likelihood estimate has {G_MLE.std():.2f}. "
            "Using the sufficient statistic is about 8 percent tighter, from exactly the same data. "
            "That is a modest gain, bought with nothing more than a better formula."
        ) as t:
            self.play(Create(ax), Create(truth), FadeIn(truth_t), run_time=0.8)
            t.wait_until("Estimate the shape")
            self.play(FadeIn(bm), run_time=1.0)
            t.wait_until("The maximum likelihood estimate uses")
            self.play(FadeIn(bl), run_time=1.0)
            t.wait_until("The spread differs")
            self.play(FadeIn(rows[0]), run_time=0.5)
            t.wait_until("The maximum likelihood estimate has")
            self.play(FadeIn(rows[1]), FadeIn(rows[2]), run_time=0.5)

    def uniform_window(self):
        self.slide("uniform-window", "Two numbers for one parameter",
                   book_section="s-exponential-families-reading-the-statistic-off-the-density")
        ax = kit.axes([1.4, 3.6, 0.5], [0, 1, 1], width=9.4, height=1.0, show_y_axis=False,
                      x_numbers=[1.5, 2.0, 2.5, 3.0, 3.5], decimals=1, x_label=r"\theta")
        theta_line = kit.vline(ax, 2.3, 0.9, color=th.INK_4)
        theta_t = kit.math_label(r"\text{true } \theta", color=th.INK_4).next_to(ax.c2p(2.3, 0.9), UP, buff=0.1)
        lo0, hi0 = UNI[0] - 1, UNI[0]
        bar = Line(ax.c2p(lo0, 0.5), ax.c2p(hi0, 0.5), color=self.color, stroke_width=10)
        bar_t = kit.label("θ lies in this window", size=th.SIZE_LABEL, color=self.color)
        bar_t.next_to(bar, UP, buff=0.15)
        rule = kit.formula(r"\max_i x_i - 1 \;\le\; \theta \;\le\; \min_i x_i", size=th.SIZE_MATH_SMALL)
        col = VGroup(VGroup(ax, theta_line, theta_t, bar, bar_t), rule).arrange(DOWN, buff=0.8)
        self.place(col)
        # Dots belong to the axes' position after placing.
        dots = [Dot(ax.c2p(v, 0.0), radius=0.09, color=self.colors[1], stroke_width=0) for v in UNI]

        def window(k):
            sel = UNI[:k]
            return ax.c2p(sel.max() - 1, 0.5), ax.c2p(sel.min(), 0.5)

        bar.put_start_and_end_on(*window(1))
        bar_t.next_to(bar, UP, buff=0.15)
        with self.narrate(
            "Not every family compresses to its parameter count. "
            "Take data uniform on the interval from θ to θ plus one. "
            "Each observation says that θ is below it, and above it minus one. "
            "So θ must lie between the largest observation minus one, and the smallest observation. "
            "Watch the window shrink as points arrive. "
            "Only two numbers matter, the smallest and the largest, and nothing else in the sample moves "
            "the window. "
            "That is one parameter and two statistics, however large n gets. "
            "This is not an exponential family, because the support moves with θ."
        ) as t:
            self.play(Create(ax), run_time=0.6)
            self.play(FadeIn(theta_line), FadeIn(theta_t), run_time=0.5)
            t.wait_until("Each observation says")
            self.play(FadeIn(dots[0]), Create(bar), FadeIn(bar_t), run_time=0.8)
            t.wait_until("So θ must lie")
            self.play(FadeIn(rule), run_time=0.7)
            t.wait_until("Watch the window")
            for k in range(2, len(UNI) + 1):
                a, b = window(k)
                self.play(FadeIn(dots[k - 1]), bar.animate.put_start_and_end_on(a, b), run_time=0.45)
                self.play(bar_t.animate.next_to(bar, UP, buff=0.15), run_time=0.3)

    def cauchy_dimension(self):
        self.slide("cauchy-dimension", "When nothing compresses: the Cauchy",
                   book_section="s-exponential-families-reading-the-statistic-off-the-density")
        ax = kit.axes([0, 10, 1], [0, 10, 2], width=7.4, height=4.0, x_numbers=[1, 3, 5, 7, 9],
                      y_numbers=[2, 4, 6, 8, 10], x_label="n", y_label=r"\text{numbers kept}")
        normal = ax.plot(lambda n: 2.0, x_range=[2, 10, 0.1], color=self.color, stroke_width=th.STROKE_CURVE)
        unif = DashedLine(ax.c2p(2, 2.0), ax.c2p(10, 2.0), color=th.ORANGE, stroke_width=th.STROKE_CURVE)
        unif.shift(UP * 0.12)
        cauchy = ax.plot(lambda n: float(n), x_range=[2, 10, 0.1], color=th.BAD, stroke_width=th.STROKE_CURVE)
        leg = kit.legend([(r"\text{normal}", self.color), (r"\text{uniform}(\theta, \theta+1)", th.ORANGE),
                          (r"\text{Cauchy}", th.BAD)], size=th.SIZE_LABEL)
        note = kit.prose(r"Minimal sufficient statistic: its dimension against the sample size $n$.",
                         size=th.SIZE_LABEL, color=th.INK_3, width=4.2)
        side = VGroup(leg, note).arrange(DOWN, buff=0.6, aligned_edge=LEFT)
        group = VGroup(VGroup(ax, normal, unif, cauchy), side).arrange(RIGHT, buff=0.7)
        self.place(group)
        with self.narrate(
            "At the other extreme sits the Cauchy distribution. "
            "The likelihood ratio of two Cauchy samples is constant in θ only when one sample is a "
            "rearrangement of the other. "
            "So the minimal sufficient statistic is the whole sorted sample. "
            "Here is the dimension of the minimal sufficient statistic as the sample grows. "
            "A normal stays at two. "
            "The shifting uniform stays at two. "
            "The Cauchy grows one for one with n. "
            "Under regularity conditions, among families whose support is fixed, only the exponential families compress "
            "to a fixed number of values. "
            "That result has a name, and the research page proves a version of it."
        ) as t:
            self.play(Create(ax), run_time=0.8)
            t.wait_until("Here is the dimension")
            self.play(FadeIn(side), run_time=0.6)
            t.wait_until("A normal stays")
            self.play(Create(normal), run_time=0.8)
            t.wait_until("The shifting uniform")
            self.play(Create(unif), run_time=0.8)
            t.wait_until("The Cauchy grows")
            self.play(Create(cauchy), run_time=1.2)

    # Computing the statistic -------------------------------------------------

    def running_totals(self):
        self.slide("running-totals", "Three numbers, however long the stream",
                   book_section="s-minimal-sufficiency")
        nums = VGroup(*[kit.math_label(f"{v:.1f}", size=th.SIZE_SMALL, color=th.INK_4) for v in READ])
        nums.arrange_in_grid(rows=3, cols=4, buff=(0.45, 0.35))
        head = kit.label("readings, one at a time", size=th.SIZE_LABEL, color=th.INK_3)
        left = VGroup(head, nums).arrange(DOWN, buff=0.35)

        def state(k):
            x = READ[:k]
            n, s, ss = totals(x) if k else (0, 0.0, 0.0)
            rows = VGroup(
                kit.math_label(rf"n = {n}", size=th.SIZE_SMALL, color=th.INK),
                kit.math_label(rf"\textstyle\sum x_i = {s:,.1f}".replace(",", "\\,"), size=th.SIZE_SMALL, color=th.INK),
                kit.math_label(rf"\textstyle\sum x_i^2 = {ss:,.1f}".replace(",", "\\,"), size=th.SIZE_SMALL,
                               color=th.INK),
            ).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
            return rows

        box_rows = state(0)
        panel = RoundedRectangle(width=5.6, height=2.9, corner_radius=0.12, fill_color=th.SUNK, fill_opacity=1,
                                 stroke_width=0)
        box_head = kit.label("what you store", size=th.SIZE_LABEL, color=self.color, weight=SEMIBOLD)
        inner = VGroup(box_head, box_rows).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        inner.move_to(panel)
        box = VGroup(panel, inner)
        results = kit.formula(
            rf"\bar x = {READ.mean():.2f}, \qquad s = {READ.std(ddof=1):.2f}", size=th.SIZE_MATH_SMALL)
        right = VGroup(box, results).arrange(DOWN, buff=0.5)
        group = VGroup(left, right).arrange(RIGHT, buff=0.9)
        self.place(group)
        # The group was scaled by place(); build each new state at the same scale.
        scale = panel.width / 5.6
        current = box_rows
        anchor = current.get_corner(UL)

        def put(rows):
            rows.scale(scale)
            rows.shift(anchor - rows.get_corner(UL))
            return rows

        with self.narrate(
            "Sufficiency is not only theory. "
            "It is how you run statistics on data you cannot keep. "
            "A sensor sends one reading at a time. "
            "You store three numbers: the count, the running total, and the running total of squares. "
            "Each reading that arrives updates all three in an instant, and then the reading itself can be forgotten. "
            "After 12 readings the box holds 12, 587.8, and 29,620.4. "
            "From those you recover the mean, 48.98, and the standard deviation, 8.68. "
            "The memory used is the same for 12 readings as for 12 billion."
        ) as t:
            self.play(FadeIn(left), FadeIn(panel), FadeIn(box_head), FadeIn(current), run_time=0.8)
            t.wait_until("A sensor sends")
            t.wait_until("You store three")
            t.wait_until("Each reading that")
            step_time = max(0.3, t.until("After 12 readings") / len(READ) - 0.05)
            for k in range(1, len(READ) + 1):
                new = put(state(k))
                self.play(nums[k - 1].animate.set_color(self.color), Transform(current, new), run_time=step_time)
            t.wait_until("From those you recover")
            self.play(FadeIn(results), run_time=0.8)

    def merge(self):
        self.slide("merge", "Totals from separate machines add up", book_section="s-minimal-sufficiency")
        rows = []
        for i, c in enumerate(CHUNKS, 1):
            n, s, ss = totals(c)
            rows.append([f"Machine {i}", f"{n}", f"{s:,.1f}", f"{ss:,.2f}"])
        n, s, ss = totals(READ)
        rows.append([r"\textbf{Add the rows}", rf"\textbf{{{n}}}", rf"\textbf{{{s:,.1f}}}", rf"\textbf{{{ss:,.2f}}}"])
        tab = kit.table(rows, header=["Source", "n", "Sum of x", "Sum of x²"], align=["l", "r", "r", "r"],
                        highlight_rows=[3], size=th.SIZE_SMALL)
        full = kit.prose(rf"A single pass over all 12 readings gives {n}, {s:,.1f}, and {ss:,.2f}.", size=th.SIZE_SMALL,
                         color=th.INK_3, width=10)
        col = VGroup(tab, full).arrange(DOWN, buff=0.7)
        self.place(col)
        with self.narrate(
            "Because the statistic is made of sums, partial results combine. "
            "Split the 12 readings across three machines, four each. "
            "Each machine reports its own count, total, and total of squares. "
            "Add the three rows, and you get exactly the numbers from a single pass over all the data: "
            "12, 587.8, and 29,620.4. "
            "This is why statistics for exponential families scale to clusters. "
            "Workers send three numbers, never the data. "
            "Notice what does not combine: the median of three medians is not the median of the whole sample."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.5)
            t.wait_until("Each machine reports")
            for r in (1, 2, 3):
                self.play(FadeIn(VGroup(*tab.cells[r])), run_time=0.5)
            t.wait_until("Add the three rows")
            self.play(FadeIn(VGroup(*tab.cells[4])), FadeIn(tab.bands), run_time=0.8)
            t.wait_until("This is why")
            self.play(FadeIn(full), run_time=0.7)

    def cancellation(self):
        self.slide("cancellation", "When the formula fails on a computer", book_section="s-minimal-sufficiency")
        labels = [r"$0$", r"$10^{4}$", r"$10^{8}$", r"$10^{9}$"]
        tab = kit.table(
            [[lab, f"{naive:.2f}", f"{TRUE_VAR:.2f}"] for lab, (_, naive, _w) in zip(labels, CANCEL)],
            header=["Offset added to every reading", "From the totals", "True variance"],
            align=["l", "r", "r"],
            highlight_rows=[2, 3],
            highlight_color=th.tint(th.BAD, 0.15),
        )
        formula = kit.formula(r"s^2 = \frac{\sum x_i^2 - n\bar x^{\,2}}{n-1}", size=th.SIZE_MATH_SMALL)
        col = VGroup(formula, tab).arrange(DOWN, buff=0.7)
        self.place(col)
        with self.narrate(
            "A warning. "
            "The three totals are sufficient in theory, but in floating-point arithmetic the textbook formula "
            "for the variance can fail. "
            f"Take 1,000 readings with a true variance of {TRUE_VAR:.2f}, all sitting near a large offset. "
            "At an offset of zero, or ten thousand, the formula is fine. "
            f"At a hundred million it returns minus {abs(CANCEL[2][1]):.2f}, a negative variance. "
            "At a billion it returns zero. "
            "The squares are so large that the small differences between them are lost in rounding. "
            "The information was in the totals, but the arithmetic could not extract it."
        ) as t:
            self.play(FadeIn(formula), run_time=0.6)
            t.wait_until("Take 1,000 readings")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.5)
            t.wait_until("At an offset of zero")
            self.play(FadeIn(VGroup(*tab.cells[1])), FadeIn(VGroup(*tab.cells[2])), run_time=0.7)
            t.wait_until("At a hundred million")
            self.play(FadeIn(VGroup(*tab.cells[3])), run_time=0.6)
            t.wait_until("At a billion")
            self.play(FadeIn(VGroup(*tab.cells[4])), FadeIn(tab.bands), run_time=0.8)

    def centred_sums(self):
        self.slide("centred-sums", "Same information, a safer basis", book_section="s-minimal-sufficiency")
        steps = kit.Derivation(
            [
                r"\delta &= x_k - m_{k-1}",
                r"m_k &= m_{k-1} + \delta / k",
                r"M_k &= M_{k-1} + \delta\,(x_k - m_k)",
                r"s^2 &= M_n / (n-1)",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.28,
        )
        tab = kit.table(
            [[lab, f"{naive:.2f}", f"{w:.2f}"] for lab, (_, naive, w) in zip([r"$0$", r"$10^{4}$", r"$10^{8}$", r"$10^{9}$"], CANCEL)],
            header=["Offset", "Totals", "Centred"],
            align=["l", "r", "r"],
            size=th.SIZE_LABEL + 2,
            highlight_rows=[2, 3],
            highlight_color=th.tint(th.GOOD, 0.14),
        )
        group = VGroup(steps, tab).arrange(RIGHT, buff=1.0)
        self.place(group)
        with self.narrate(
            "The fix is to store a different set of numbers that carries the same information. "
            "Keep the count, the running mean, and the running sum of squared deviations from that mean. "
            "After each reading, compute its deviation from the old mean. "
            "Move the mean by that deviation divided by the count so far. "
            "Then add the product of the deviations from the old and the updated mean to the sum of squares. "
            "This triple is a one-to-one rewriting of the count, the total, and the total of squares, so it is "
            "still sufficient. "
            f"At every offset it returns {CANCEL[0][2]:.2f}, even at a billion. "
            "Any one-to-one function of a sufficient statistic is sufficient, so choose the one your computer "
            "handles best."
        ) as t:
            self.play(steps.show(0), run_time=0.6)
            t.wait_until("Move the mean")
            self.play(steps.show(1), run_time=0.6)
            t.wait_until("Then add the product")
            self.play(steps.show(2), run_time=0.6)
            t.wait_until("This triple")
            self.play(steps.show(3), run_time=0.6)
            t.wait_until("At every offset")
            self.play(FadeIn(tab), run_time=1.0)

    # Rao-Blackwell with numbers ----------------------------------------------

    def rb_recipe(self):
        self.slide("rb-recipe", "Rao-Blackwell as a three-step recipe",
                   book_section="s-rao-blackwell-three-times-with-the-numbers")
        steps = []
        for i, (head, body) in enumerate([
            ("Start crude", r"Write down any unbiased estimator $W$, however silly."),
            ("Condition", r"Find the law of the whole sample given the sufficient statistic $T$."),
            ("Average", r"Average $W$ over that law. The result depends on $T$ alone."),
        ], 1):
            c = [self.color, th.ORANGE, th.TEAL][i - 1]
            tag = kit.pill(str(i), c, size=th.SIZE_LABEL)
            h = kit.label(head, size=th.SIZE_BODY - 2, color=th.INK, weight=SEMIBOLD)
            b = kit.prose(body, size=th.SIZE_SMALL, color=th.INK_2, width=3.5)
            col = VGroup(VGroup(tag, h).arrange(RIGHT, buff=0.25), b).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
            panel = RoundedRectangle(width=4.0, height=3.2, corner_radius=0.12, fill_color=th.tint(c, 0.06),
                                     fill_opacity=1, stroke_color=c, stroke_width=2)
            col.move_to(panel).align_to(panel, UP).shift(DOWN * 0.3)
            col.align_to(panel, LEFT).shift(RIGHT * 0.25)
            steps.append(VGroup(panel, col))
        row = VGroup(*steps).arrange(RIGHT, buff=0.35)
        result = kit.formula(r"\varphi(T) = \mathbb{E}[W \mid T]", r"\quad \operatorname{Var}\varphi(T) \le \operatorname{Var} W",
                             size=th.SIZE_MATH_SMALL)
        col = VGroup(row, result).arrange(DOWN, buff=0.7)
        self.place(col)
        with self.narrate(
            "The undergraduate lecture proves that conditioning on a sufficient statistic cannot raise a "
            "variance. "
            "Here is how to use that as a recipe. "
            "Step one: write down any unbiased estimator, however silly. "
            "Step two: work out the distribution of the whole sample given the sufficient statistic. "
            "Step three: average your silly estimator over that distribution. "
            "The result is a function of the statistic alone, still unbiased, and never worse. "
            "The next slides run the recipe on three more problems, with every variance computed."
        ) as t:
            t.wait_until("Step one")
            self.play(FadeIn(steps[0], shift=UP * 0.1), run_time=0.7)
            t.wait_until("Step two")
            self.play(FadeIn(steps[1], shift=UP * 0.1), run_time=0.7)
            t.wait_until("Step three")
            self.play(FadeIn(steps[2], shift=UP * 0.1), run_time=0.7)
            t.wait_until("The result is")
            self.play(FadeIn(result), run_time=0.8)

    def zero_count(self):
        self.slide("zero-count", "Problem one: the chance of a silent hour",
                   book_section="s-rao-blackwell-three-times-with-the-numbers")
        steps = kit.Derivation(
            [
                r"W &= \mathbf{1}\{X_1 = 0\}, \qquad \mathbb{E}W = e^{-\lambda}",
                r"X_1 \mid T = t &\ \sim\ \text{Binomial}(t,\, 1/n)",
                r"\varphi(T) &= \mathbb{P}(X_1 = 0 \mid T) = (1 - 1/n)^{T}",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        note = kit.prose(rf"With $n = {PZ_N}$ hours and $\lambda = {PZ_LAM:.0f}$, the target is "
                         rf"$e^{{-2}} = {PZ_TARGET:.3f}$.", size=th.SIZE_SMALL, color=th.INK_3, width=10)
        col = VGroup(steps, note).arrange(DOWN, buff=0.7, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Problem one. "
            "Calls arrive as Poisson with rate λ per hour, and you want the chance of an hour with no calls, "
            "e to the minus λ. "
            "You have 10 hours of data. "
            "The crude unbiased estimate looks only at hour one: it is 1 if that hour was silent, and 0 "
            "otherwise. "
            "Step two comes from the balls in boxes. "
            "Given the total T, hour one's count is Binomial, with T trials and probability one tenth. "
            "Step three: the chance that it is zero is nine tenths, to the power T. "
            "That is the improved estimator, and it uses all 10 hours, through the total."
        ) as t:
            self.play(steps.show(0), run_time=0.8)
            t.wait_until("Step two comes")
            self.play(steps.show(1), run_time=0.8)
            t.wait_until("Step three")
            self.play(steps.show(2), run_time=0.8)
            t.wait_until("That is the improved")
            self.play(FadeIn(note), run_time=0.6)

    def zero_count_sim(self):
        self.slide("zero-count-sim", "Same mean, a twenty-ninth of the variance",
                   book_section="s-rao-blackwell-three-times-with-the-numbers")
        edges = np.arange(0.0, 0.5001, 0.02)
        hh = np.histogram(PZ_IMPROVED, bins=edges)[0] / (len(PZ_IMPROVED) * 0.02)
        top = float(np.ceil(hh.max()))
        ax = kit.axes([0, 0.5, 0.1], [0, top, 1], width=6.6, height=3.6, show_y_axis=False,
                      x_numbers=[0, 0.1, 0.2, 0.3, 0.4, 0.5], decimals=1, x_label=r"\varphi(T)")
        bars = hist_bars(ax, PZ_IMPROVED, edges, self.color)
        line = kit.vline(ax, PZ_TARGET, top * 0.95, color=th.INK_3)
        line_t = kit.math_label(rf"e^{{-2}} = {PZ_TARGET:.3f}", color=th.INK_3).next_to(ax.c2p(PZ_TARGET, top * 0.95), UP,
                                                                                    buff=0.08)
        panel = VGroup(ax, bars, line, line_t)
        tab = kit.table(
            [
                ["Crude", f"{PZ_TARGET:.3f}", f"{PZ_VAR_CRUDE:.3f}"],
                ["Improved", f"{PZ_TARGET:.3f}", f"{PZ_VAR_IMPROVED:.4f}"],
            ],
            header=["Estimator", "Mean", "Variance"],
            align=["l", "r", "r"],
            highlight_rows=[1],
            size=th.SIZE_SMALL,
        )
        ratio = kit.prose(rf"Ratio: {PZ_VAR_CRUDE / PZ_VAR_IMPROVED:.0f} to 1.", size=th.SIZE_SMALL, color=self.color,
                          width=None)
        side = VGroup(tab, ratio).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        group = VGroup(panel, side).arrange(RIGHT, buff=0.7)
        self.place(group)
        with self.narrate(
            "Check it by simulation. "
            "Draw 20,000 sets of 10 hourly counts, with λ equal to 2. "
            "The improved estimates, nine tenths to the power of the total, cluster tightly around the target, "
            f"{PZ_TARGET:.3f}. "
            f"The crude estimator is either 0 or 1, and its variance is {PZ_VAR_CRUDE:.3f}. "
            f"The improved estimator has a variance of {PZ_VAR_IMPROVED:.4f}. "
            "Both are unbiased, and the improved one is 29 times less variable. "
            "To match it by averaging silent-hour indicators, you would need about 29 hours of data instead of 10."
        ) as t:
            self.play(Create(ax), run_time=0.6)
            self.play(FadeIn(bars), Create(line), FadeIn(line_t), run_time=1.2)
            t.wait_until("The crude estimator")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(VGroup(*tab.cells[1])), run_time=0.6)
            t.wait_until("The improved estimator has")
            self.play(FadeIn(VGroup(*tab.cells[2])), FadeIn(tab.bands), run_time=0.6)
            t.wait_until("Both are unbiased")
            self.play(FadeIn(ratio), run_time=0.5)

    def plug_in(self):
        self.slide("plug-in", "Against the maximum likelihood plug-in",
                   book_section="s-rao-blackwell-three-times-with-the-numbers")
        edges = np.arange(0.0, 0.5001, 0.02)
        hp = np.histogram(PZ_PLUG, bins=edges)[0] / (len(PZ_PLUG) * 0.02)
        hi = np.histogram(PZ_IMPROVED, bins=edges)[0] / (len(PZ_IMPROVED) * 0.02)
        top = float(np.ceil(max(hp.max(), hi.max())))
        ax = kit.axes([0, 0.5, 0.1], [0, top, 1], width=6.6, height=3.6, show_y_axis=False,
                      x_numbers=[0, 0.1, 0.2, 0.3, 0.4, 0.5], decimals=1, x_label=r"\text{estimate}")
        b_plug = kit.bars(ax, edges, hp, color=th.ORANGE, fill_opacity=0.3)
        b_imp = kit.bars(ax, edges, hi, color=self.color, fill_opacity=0.3)
        line = kit.vline(ax, PZ_TARGET, top * 0.95, color=th.INK_3)
        leg = kit.legend([(r"\text{improved}", self.color), (r"\text{plug-in } e^{-\bar x}", th.ORANGE)],
                         size=th.SIZE_LABEL)
        leg.move_to(ax.c2p(0.38, top * 0.8))
        panel = VGroup(ax, b_imp, b_plug, line, leg)
        tab = kit.table(
            [
                ["Improved", f"{PZ_TARGET:.4f}", f"{PZ_VAR_IMPROVED:.5f}"],
                [r"Plug-in $e^{-\bar x}$", f"{PZ_PLUG_MEAN:.4f}", f"{PZ_PLUG_MSE:.5f}"],
            ],
            header=["Estimator", "Mean", "Mean squared error"],
            align=["l", "r", "r"],
            size=th.SIZE_LABEL + 2,
        )
        floor = kit.prose(rf"Floor for unbiased estimators: {PZ_CR:.5f}.", size=th.SIZE_LABEL, color=th.INK_3, width=None)
        side = VGroup(tab, floor).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(panel, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        with self.narrate(
            "The usual alternative is the maximum likelihood plug-in: e to the minus x bar. "
            "Compare their sampling distributions. "
            f"The plug-in is shifted to the right. Its average is {PZ_PLUG_MEAN:.3f}, a bias of {PZ_PLUG_MEAN - PZ_TARGET:.3f} "
            "above the target. "
            f"The improved estimator is centred on {PZ_TARGET:.3f}. "
            f"The mean squared errors are close: {PZ_PLUG_MSE:.4f} for the plug-in, against {PZ_VAR_IMPROVED:.4f} for "
            "the improved estimator. "
            "So the improved estimator wins, even though the plug-in is the maximum likelihood estimate. "
            f"Unbiased estimators have a floor of {PZ_CR:.4f}, and this one sits a little above it."
        ) as t:
            self.play(Create(ax), Create(line), run_time=0.6)
            self.play(FadeIn(b_imp), FadeIn(leg), run_time=0.8)
            t.wait_until("The usual alternative")
            self.play(FadeIn(b_plug), run_time=0.8)
            t.wait_until("The plug-in is shifted")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(VGroup(*tab.cells[1])), run_time=0.6)
            t.wait_until("The mean squared errors")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.6)
            t.wait_until("Unbiased estimators have")
            self.play(FadeIn(floor), run_time=0.5)

    def bern_derive(self):
        self.slide("bern-derive", "Problem two: the variance of one toss",
                   book_section="s-rao-blackwell-three-times-with-the-numbers")
        steps = kit.Derivation(
            [
                r"W &= X_1\,(1 - X_2), \qquad \mathbb{E}W = p(1-p)",
                r"\mathbb{P}(X_1 = 1,\ X_2 = 0 \mid T = t) &= \frac{t}{n}\cdot\frac{n - t}{n - 1}",
                r"\varphi(T) &= \frac{T(n - T)}{n(n-1)} = \frac{n}{n-1}\,\bar X(1 - \bar X)",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        self.place(steps)
        with self.narrate(
            "Problem two. "
            "Toss a coin six times and estimate the variance of one toss, p times 1 minus p. "
            "The crude estimate is 1 if toss one is heads and toss two is tails. "
            "Its average is p times 1 minus p, because the tosses are independent. "
            "Given T heads in total, those heads occupy a uniformly random set of T positions. "
            "The chance that position one is filled and position two is empty is T over n, "
            "times n minus T, over n minus 1. "
            "That is the improved estimator. "
            "With a little algebra it equals n over n minus 1, times x bar, times 1 minus x bar. "
            "It is the sample variance of the zeros and ones, with its n minus 1 divisor."
        ) as t:
            self.play(steps.show(0), run_time=0.8)
            t.wait_until("Given T heads")
            self.play(steps.show(1), run_time=0.8)
            t.wait_until("That is the improved")
            self.play(steps.show(2), run_time=0.8)

    def bern_numbers(self):
        self.slide("bern-numbers", "Nineteen times less variable",
                   book_section="s-rao-blackwell-three-times-with-the-numbers")
        ax = kit.axes([-0.5, 6.5, 1], [0, 0.35, 0.1], width=6.6, height=3.6, x_numbers=list(range(7)),
                      y_numbers=[0.1, 0.2, 0.3], decimals=1, x_label=r"T", y_label=r"\varphi(T)")
        bars = kit.bars(ax, np.arange(8) - 0.5, BV_PHI, color=self.color, fill_opacity=0.35)
        wts = VGroup(*[kit.math_label(f"{w:.2f}", size=th.SIZE_LABEL - 2, color=th.INK_3).move_to(ax.c2p(k, BV_PHI[k] + 0.03))
                       for k, w in enumerate(BV_PMF)])
        panel = VGroup(ax, bars, wts)
        tab = kit.table(
            [
                ["Crude", f"{BV_TARGET:.2f}", f"{BV_VAR_CRUDE:.4f}"],
                ["Improved", f"{BV_TARGET:.2f}", f"{BV_VAR_IMPROVED:.5f}"],
            ],
            header=["Estimator", "Mean", "Variance"],
            align=["l", "r", "r"],
            highlight_rows=[1],
            size=th.SIZE_SMALL,
        )
        note = kit.prose(rf"$n = {BV_N}$, $p = {BV_P}$. Small numbers above bars: $\mathbb{{P}}(T = t)$.",
                         size=th.SIZE_LABEL, color=th.INK_3, width=4.6)
        side = VGroup(tab, note).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        group = VGroup(panel, side).arrange(RIGHT, buff=0.7)
        self.place(group)
        with self.narrate(
            "Put in numbers: n is 6, and p is 0.3. "
            "The improved estimator takes seven possible values, from zero up to 0.3, with the weights of a "
            "binomial. "
            f"Its average is {BV_TARGET:.2f}, the target, so it is unbiased. "
            f"Its variance is {BV_VAR_IMPROVED:.4f}. "
            f"The crude estimator has variance {BV_VAR_CRUDE:.4f}, which is {BV_VAR_CRUDE / BV_VAR_IMPROVED:.0f} times larger. "
            "Notice what Rao-Blackwell found without being asked: the n minus 1 divisor, from the chapter on "
            "what makes an estimator good."
        ) as t:
            self.play(Create(ax), run_time=0.6)
            self.play(FadeIn(bars), FadeIn(wts), run_time=1.0)
            t.wait_until("Its average is")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(VGroup(*tab.cells[1])),
                      FadeIn(VGroup(*tab.cells[2])), FadeIn(tab.bands), FadeIn(note), run_time=0.8)

    def not_sufficient(self):
        self.slide("not-sufficient", "The statistic must be sufficient", book_section="s-assumptions-and-when-they-fail")
        r = kit.rng(1571)
        x2 = r.normal(2.0, 1.0, 220)
        x1 = r.normal(2.0, 1.0, 220)
        ax = kit.axes([-1, 5, 1], [-1, 5, 1], width=4.8, height=4.2, x_numbers=[0, 2, 4], y_numbers=[0, 2, 4],
                      x_label=r"x_2", y_label=r"x_1")
        pts = kit.scatter(ax, x2, x1, color=self.color, radius=0.045, opacity=0.5)
        line = Line(ax.c2p(-1, 2.0), ax.c2p(5, 2.0), color=th.BAD, stroke_width=th.STROKE_CURVE)
        line_t = kit.math_label(r"\mathbb{E}[X_1 \mid X_2] = \mu", color=th.BAD).next_to(ax.c2p(5, 2.0), UP, buff=0.12)
        line_t.shift(LEFT * 1.0)
        panel = VGroup(ax, pts, line, line_t)
        text = kit.bullets(
            [
                r"$X_1, X_2$ independent $N(\mu, 1)$.",
                r"$X_2$ is not sufficient for $\mu$.",
                r"The conditional mean is $\mu$: perfect, and uncomputable.",
            ],
            size=th.SIZE_SMALL, width=5.4, marker_color=self.color,
        )
        group = VGroup(panel, text).arrange(RIGHT, buff=0.7)
        self.place(group)
        with self.narrate(
            "A warning on the recipe: the statistic must be sufficient. "
            "Take two independent normal readings with mean μ and variance 1. "
            "Condition the first on the second, which is not sufficient for μ. "
            "Because the readings are independent, the answer is μ itself, the horizontal line. "
            "That is a perfect estimator of μ, with zero variance, and you cannot compute it, because it "
            "contains the unknown. "
            "Sufficiency is exactly what guarantees that the conditional average has no unknown left in it."
        ) as t:
            self.play(Create(ax), run_time=0.6)
            t.wait_until("Take two independent")
            self.play(FadeIn(pts), FadeIn(text[0]), run_time=1.0)
            t.wait_until("Condition the first")
            self.play(FadeIn(text[1]), run_time=0.5)
            t.wait_until("Because the readings")
            self.play(Create(line), FadeIn(line_t), run_time=0.8)
            t.wait_until("That is a perfect")
            self.play(FadeIn(text[2]), run_time=0.6)

    def exp_stick(self):
        self.slide("exp-stick", "Problem three: break a stick",
                   book_section="s-rao-blackwell-three-times-with-the-numbers")
        shares = kit.rng(1581).dirichlet(np.ones(EX_N))
        width = 10.4
        edges = np.r_[0, np.cumsum(shares)] * width
        palette = [self.color, th.ORANGE, th.TEAL, th.PURPLE]
        pieces = VGroup()
        for i in range(EX_N):
            w = edges[i + 1] - edges[i]
            rect = Rectangle(width=w, height=0.7, fill_color=palette[i % 4], fill_opacity=0.35 if i else 0.6,
                             stroke_color=th.CANVAS, stroke_width=3)
            rect.move_to([edges[i] + w / 2, 0, 0])
            pieces.add(rect)
        pieces.move_to(ORIGIN)
        brace = Brace(pieces, UP, color=th.INK_3, buff=0.12)
        brace_t = kit.math_label(r"T = X_1 + \cdots + X_8", color=th.INK_3).next_to(brace, UP, buff=0.12)
        first_t = kit.math_label(r"X_1", color=self.color).next_to(pieces[0], DOWN, buff=0.25)
        beta = kit.formula(r"\frac{X_1}{T} \sim \operatorname{Beta}(1,\ 7)", r"\quad \mathbb{P}\!\left(\frac{X_1}{T} > s\right) = (1-s)^{7}",
                           size=th.SIZE_MATH_SMALL)
        note = kit.prose(r"The law of the shares does not involve $\lambda$.", size=th.SIZE_SMALL, color=th.INK_3, width=None)
        col = VGroup(VGroup(brace_t, brace, pieces, first_t).arrange(DOWN, buff=0.2), beta, note).arrange(DOWN, buff=0.7)
        self.place(col)
        with self.narrate(
            "Problem three has continuous data. "
            "Eight batteries have independent lifetimes, exponential with rate 0.5 per hour. "
            f"You want the probability that a battery lasts more than 2 hours, e to the minus 1, which is {EX_TARGET:.3f}. "
            "Given the total lifetime T, there is a lovely picture. "
            "The eight lifetimes are what you get by taking a stick of length T, and cutting it at seven random "
            "points. "
            "The first battery's share of the stick follows a Beta distribution, with parameters 1 and 7. "
            "The rate has disappeared again, which is sufficiency at work."
        ) as t:
            t.wait_until("Given the total lifetime")
            self.play(FadeIn(brace), FadeIn(brace_t), run_time=0.6)
            t.wait_until("The eight lifetimes")
            self.play(LaggedStart(*[FadeIn(p) for p in pieces], lag_ratio=0.15), run_time=2.0)
            t.wait_until("The first battery's")
            self.play(FadeIn(first_t), FadeIn(beta), run_time=0.8)
            t.wait_until("The rate has")
            self.play(FadeIn(note), run_time=0.6)

    def exp_formula(self):
        self.slide("exp-formula", "The improved survival estimate", book_section="s-rao-blackwell-three-times-with-the-numbers")
        steps = kit.Derivation(
            [
                r"W &= \mathbf{1}\{X_1 > 2\}",
                r"\mathbb{P}(W = 1 \mid T) &= \mathbb{P}\!\left(\tfrac{X_1}{T} > \tfrac{2}{T}\right)",
                r"\varphi(T) &= \left(1 - \tfrac{2}{T}\right)^{7}, \quad T > 2",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.3,
        )
        ax = kit.axes([0, 40, 5], [0, 1, 0.25], width=5.6, height=3.3, x_numbers=[0, 10, 20, 30, 40],
                      y_numbers=[0.5, 1.0], decimals=1, x_label=r"T")
        curve = ax.plot(lambda T: float(ex_phi(T)), x_range=[2.0, 40, 0.1], color=self.color, stroke_width=th.STROKE_CURVE)
        marks = VGroup()
        for T in (4, 16, 30):
            marks.add(Dot(ax.c2p(T, float(ex_phi(T))), radius=0.08, color=th.ORANGE))
            lab = kit.math_label(f"{float(ex_phi(T)):.2f}", size=th.SIZE_LABEL - 2, color=th.ORANGE)
            lab.next_to(ax.c2p(T, float(ex_phi(T))), DOWN if T < 20 else RIGHT, buff=0.12)
            if T < 20:
                lab.shift(RIGHT * 0.3)
            marks.add(lab)
        plot = VGroup(ax, curve, marks)
        group = VGroup(steps, plot).arrange(RIGHT, buff=0.7)
        self.place(group)
        with self.narrate(
            "The crude estimator is 1 if battery one outlasts 2 hours. "
            "Given T, that happens when its share of the stick exceeds 2 over T. "
            "The chance is 1 minus 2 over T, to the power 7, when T is above 2, and zero otherwise. "
            "That is the improved estimator. "
            f"Look at its shape. With a total of 4 hours it is {float(ex_phi(4)):.3f}. "
            f"With a typical total of 16 hours, it is {float(ex_phi(16)):.2f}. "
            f"With 30 hours it is {float(ex_phi(30)):.2f}, and it climbs towards 1 as the total grows."
        ) as t:
            self.play(steps.show(0), run_time=0.6)
            t.wait_until("Given T")
            self.play(steps.show(1), run_time=0.6)
            t.wait_until("The chance is")
            self.play(steps.show(2), run_time=0.6)
            t.wait_until("That is the improved")
            self.play(Create(ax), run_time=0.6)
            t.wait_until("Look at its shape")
            self.play(Create(curve), run_time=1.0)
            self.play(FadeIn(marks[0]), FadeIn(marks[1]), run_time=0.5)
            t.wait_until("With a typical total")
            self.play(FadeIn(marks[2]), FadeIn(marks[3]), run_time=0.5)
            t.wait_until("With 30 hours")
            self.play(FadeIn(marks[4]), FadeIn(marks[5]), run_time=0.5)

    def exp_results(self):
        self.slide("exp-results", "Thirteen times less variable than the crude start",
                   book_section="s-rao-blackwell-three-times-with-the-numbers")
        edges = np.arange(0.0, 1.0001, 0.04)
        hi = np.histogram(EX_IMPROVED, bins=edges)[0] / (len(EX_IMPROVED) * 0.04)
        hp = np.histogram(EX_PLUG, bins=edges)[0] / (len(EX_PLUG) * 0.04)
        top = float(np.ceil(max(hi.max(), hp.max())))
        ax = kit.axes([0, 1, 0.2], [0, top, 1], width=5.8, height=3.5, show_y_axis=False,
                      x_numbers=[0, 0.2, 0.4, 0.6, 0.8, 1.0], decimals=1, x_label=r"\text{estimate}")
        b_imp = kit.bars(ax, edges, hi, color=self.color, fill_opacity=0.3)
        b_plug = kit.bars(ax, edges, hp, color=th.ORANGE, fill_opacity=0.3)
        line = kit.vline(ax, EX_TARGET, top * 0.95, color=th.INK_3)
        leg = kit.legend([(r"\text{improved}", self.color), (r"\text{plug-in } e^{-2/\bar x}", th.ORANGE)],
                         size=th.SIZE_LABEL - 2)
        leg.move_to(ax.c2p(0.78, top * 0.75))
        panel = VGroup(ax, b_imp, b_plug, line, leg)
        tab = kit.table(
            [
                ["Crude", f"{EX_TARGET:.3f}", f"{EX_VAR_CRUDE:.4f}", f"{EX_VAR_CRUDE:.4f}"],
                ["Improved", f"{EX_PHI_MEAN:.3f}", f"{EX_VAR_IMPROVED:.4f}", f"{EX_VAR_IMPROVED:.4f}"],
                [r"Plug-in", f"{EX_PLUG_MEAN:.3f}", "---", f"{EX_PLUG_MSE:.4f}"],
            ],
            header=["Estimator", "Mean", "Variance", "MSE"],
            align=["l", "r", "r", "r"],
            size=th.SIZE_LABEL + 2,
            col_gap=0.45,
        )
        group = VGroup(panel, tab).arrange(RIGHT, buff=0.5)
        self.place(group)
        with self.narrate(
            "Simulate 20,000 sets of eight lifetimes. "
            f"The crude estimator has variance {EX_VAR_CRUDE:.4f}. "
            f"The improved estimator has variance {EX_VAR_IMPROVED:.4f}, which is {EX_VAR_CRUDE / EX_VAR_IMPROVED:.0f} times smaller, "
            "with the same mean. "
            f"The plug-in estimate, e to the minus 2 over x bar, is biased low: it averages {EX_PLUG_MEAN:.3f}, against {EX_TARGET:.3f}. "
            f"Its mean squared error, {EX_PLUG_MSE:.4f}, is slightly smaller than the improved estimator's variance. "
            "That does not contradict Rao-Blackwell. "
            "The theorem promises that the improved estimator beats the crude one it started from, and it does. "
            "It does not promise to beat every other estimator, and the plug-in is not unbiased. "
            "The plug-in trades a small bias for a smaller spread, and the trade pays off at this sample size. "
            "Whether to accept some bias for lower error is a separate decision, and later chapters return to it."
        ) as t:
            self.play(Create(ax), Create(line), run_time=0.6)
            self.play(FadeIn(b_imp), FadeIn(leg), run_time=0.8)
            t.wait_until("The crude estimator has")
            self.play(FadeIn(b_plug), FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(VGroup(*tab.cells[1])),
                      run_time=0.8)
            t.wait_until("The improved estimator has")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.6)
            t.wait_until("The plug-in estimate")
            self.play(FadeIn(VGroup(*tab.cells[3])), run_time=0.6)

    # Checking the model ------------------------------------------------------

    def clinic_counts(self):
        self.slide("clinic-counts", "The statistic fits the rate, not the model",
                   book_section="s-when-the-model-is-wrong-the-discarded-part-is-the-evidence")
        obs = np.bincount(CLINIC, minlength=11) / len(CLINIC)
        pm = stats.poisson.pmf(np.arange(11), CL_MEAN)
        ax = kit.axes([-0.5, 10.5, 1], [0, 0.4, 0.1], width=7.2, height=3.6, x_numbers=list(range(0, 11, 2)),
                      x_label=r"\text{patients in an hour}")
        bars = pmf_bars(ax, obs, self.color, opacity=0.4)
        dots = kit.scatter(ax, np.arange(11), pm, color=th.ORANGE, radius=0.08, opacity=0.95)
        leg = kit.legend([(r"\text{observed share of slots}", self.color), (r"\text{Poisson}(3.5)", th.ORANGE)],
                         size=th.SIZE_LABEL - 2)
        leg.move_to(ax.c2p(8.2, 0.34))
        panel = VGroup(ax, bars, dots, leg)
        data = kit.prose(
            rf"Eight slots: 0, 7, 1, 9, 2, 0, 8, 1. Total {CLINIC.sum()}, so $\hat\lambda = {CL_MEAN:.1f}$.",
            size=th.SIZE_SMALL, color=th.INK_2, width=4.4)
        group = VGroup(panel, data).arrange(RIGHT, buff=0.7)
        self.place(group)
        with self.narrate(
            "A clinic counts walk-in patients in eight one-hour slots: 0, 7, 1, 9, 2, 0, 8, and 1. "
            "A Poisson model uses only the total, 28, which gives λ hat equal to 3.5. "
            "Compare the data with what a Poisson at that rate predicts. "
            "The bars are the observed shares, and the dots are the Poisson probabilities. "
            "The model expects most hours to hold two to five patients. "
            "The data have only one slot in that range. "
            "The sufficient statistic has told you the rate. "
            "It cannot tell you whether the model fits."
        ) as t:
            self.play(FadeIn(data), run_time=0.6)
            t.wait_until("Compare the data")
            self.play(Create(ax), run_time=0.6)
            t.wait_until("The bars are")
            self.play(FadeIn(bars), run_time=0.8)
            self.play(FadeIn(dots), FadeIn(leg), run_time=0.8)

    def dispersion(self):
        self.slide("dispersion", "A Poisson count has variance equal to its mean",
                   book_section="s-when-the-model-is-wrong-the-discarded-part-is-the-evidence")
        ax = kit.axes([0, 40, 5], [0, 0.17, 0.05], width=7.0, height=3.4, x_numbers=[0, 10, 20, 30, 40],
                      x_label="D")
        chi = kit.density(ax, lambda v: stats.chi2.pdf(v, 7), x_range=[0.05, 40], color=self.color)
        mark = kit.vline(ax, CL_D, 0.09, color=th.BAD)
        mark_t = kit.math_label(rf"D = {CL_D:.1f}", color=th.BAD).next_to(ax.c2p(CL_D, 0.09), UP, buff=0.1)
        mean_l = kit.vline(ax, 7, 0.14, color=th.INK_4)
        mean_t = kit.math_label(r"\text{mean } 7", color=th.INK_4).next_to(ax.c2p(7, 0.14), UP, buff=0.08)
        panel = VGroup(ax, chi, mark, mark_t, mean_l, mean_t)
        form = kit.formula(rf"D = \frac{{\sum_i (x_i - \bar x)^2}}{{\bar x}} = \frac{{{CL_SS:.0f}}}{{{CL_MEAN:.1f}}} = {CL_D:.1f}",
                           size=th.SIZE_MATH_SMALL)
        pval = kit.prose(rf"If Poisson, $D \approx \chi^2_7$, and $\mathbb{{P}}(D \ge {CL_D:.1f}) = {CL_P_CHI:.5f}$.",
                         size=th.SIZE_SMALL, color=th.INK_2, width=6.0)
        side = VGroup(form, pval).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        group = VGroup(panel, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        with self.narrate(
            "A Poisson count has a variance equal to its mean, so measure the ratio. "
            f"The dispersion statistic is the sum of squared deviations, {CL_SS:.0f}, divided by the mean, {CL_MEAN:.1f}. "
            f"That is {CL_D:.1f}. "
            "If the model were right, this would follow a chi-square distribution on 7 degrees of freedom, "
            "whose mean is 7. "
            f"The curve is here, and {CL_D:.1f} is far out in its tail. "
            f"The probability of a value that large is {CL_P_CHI:.5f}. "
            "This check used what the total discarded: how the counts are spread across the slots."
        ) as t:
            self.play(FadeIn(form), run_time=0.8)
            t.wait_until("If the model were right")
            self.play(Create(ax), FadeIn(chi), FadeIn(mean_l), FadeIn(mean_t), run_time=1.0)
            t.wait_until("The curve is here")
            self.play(Create(mark), FadeIn(mark_t), run_time=0.7)
            t.wait_until("The probability of a value")
            self.play(FadeIn(pval), run_time=0.6)

    def exact_conditional(self):
        self.slide("exact-conditional", "An exact test, with no unknown rate",
                   book_section="s-when-the-model-is-wrong-the-discarded-part-is-the-evidence")
        edges = np.arange(0, 41.0, 1.0)
        top = 0.17
        ax = kit.axes([0, 40, 5], [0, top, 0.05], width=7.0, height=3.4, x_numbers=[0, 10, 20, 30, 40], x_label="D")
        bars = hist_bars(ax, CL_SIM_D, edges, self.color, opacity=0.35)
        chi = ax.plot(lambda v: float(stats.chi2.pdf(v, 7)), x_range=[0.3, 40, 0.1], color=th.INK_3, stroke_width=2.5)
        mark = kit.vline(ax, CL_D, 0.09, color=th.BAD)
        mark_t = kit.math_label(rf"D = {CL_D:.1f}", color=th.BAD).next_to(ax.c2p(CL_D, 0.09), UP, buff=0.1)
        panel = VGroup(ax, bars, chi, mark, mark_t)
        side = VGroup(
            kit.prose(r"28 balls into 8 equal boxes, 400\,000 times.", size=th.SIZE_SMALL, color=th.INK_2, width=4.6),
            kit.prose(rf"Share with $D \ge {CL_D:.1f}$: {CL_P_EXACT:.4f}, about 1 in {1 / CL_P_EXACT:,.0f}.".replace(",", "\\,"),
                      size=th.SIZE_SMALL, color=th.BAD, width=4.6),
            kit.prose(r"Grey curve: $\chi^2_7$.", size=th.SIZE_LABEL, color=th.INK_3, width=4.6),
        ).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        group = VGroup(panel, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        with self.narrate(
            "The chi-square answer is approximate. "
            "Sufficiency lets you do better. "
            "Given the total of 28, the counts are exactly 28 balls dropped into 8 equal boxes, whatever λ is. "
            "So simulate that: 400,000 fresh records with the same total, and compute D for each. "
            "The histogram is the exact distribution of D under the model, with no unknown left in it. "
            f"Only {100 * CL_P_EXACT:.3f} percent of records give a D as large as {CL_D:.1f}, about 1 in {1 / CL_P_EXACT:,.0f}. "
            f"That is a p-value of {CL_P_EXACT:.4f}, in line with the chi-square answer. "
            "Either way, the Poisson model is untenable."
        ) as t:
            self.play(Create(ax), run_time=0.6)
            t.wait_until("So simulate that")
            self.play(FadeIn(bars), FadeIn(side[0]), run_time=1.4)
            t.wait_until("The histogram is")
            self.play(Create(chi), FadeIn(side[2]), run_time=0.8)
            t.wait_until("Only ")
            self.play(Create(mark), FadeIn(mark_t), FadeIn(side[1]), run_time=0.8)

    def normal_residuals(self):
        self.slide("normal-residuals", "For the normal, the residuals are pure noise",
                   book_section="s-when-the-model-is-wrong-the-discarded-part-is-the-evidence")
        edges = np.arange(-3.0, 3.0001, 0.2)
        ha = np.histogram(RES_A, bins=edges)[0] / (len(RES_A) * 0.2)
        hb = np.histogram(RES_B, bins=edges)[0] / (len(RES_B) * 0.2)
        top = float(np.ceil(max(ha.max(), hb.max()) * 10) / 10) + 0.1
        ax = kit.axes([-3, 3, 1], [0, top, 0.1], width=6.8, height=3.6, show_y_axis=False,
                      x_numbers=[-3, -2, -1, 0, 1, 2, 3], x_label=r"(x_1 - \bar x)/s")
        b_a = kit.bars(ax, edges, ha, color=self.color, fill_opacity=0.3)
        b_b = kit.bars(ax, edges, hb, color=th.ORANGE, fill_opacity=0.3)
        leg = kit.legend([(r"\mu = 0,\ \sigma = 1", self.color), (r"\mu = 50,\ \sigma = 7", th.ORANGE)],
                         size=th.SIZE_LABEL)
        leg.move_to(ax.c2p(2.0, top * 0.85))
        panel = VGroup(ax, b_a, b_b, leg)
        note = kit.bullets(
            [r"$(\bar X, S^2)$ is sufficient.", r"Standardised residuals have a fixed law.",
             r"Any pattern in them is evidence against the model."],
            size=th.SIZE_SMALL, width=4.7, marker_color=self.color)
        group = VGroup(panel, note).arrange(RIGHT, buff=0.6)
        self.place(group)
        with self.narrate(
            "The same idea works for the normal model. "
            "Under normality, x bar and S squared together are sufficient. "
            "The standardised residuals, each deviation from the mean divided by S, have a distribution that "
            "does not depend on μ or σ. "
            "To see it, I drew 20,000 samples of 10 from a normal with mean 0 and σ equal to 1, and another "
            "20,000 from mean 50 and σ equal to 7. "
            "The histograms of the first residual lie on top of each other. "
            "So the residuals carry no information about the parameters. "
            "Under the model they are noise of a known shape, and any pattern in them, a curve, a funnel, or "
            "one wild value, is evidence against the model."
        ) as t:
            self.play(Create(ax), FadeIn(note[0]), run_time=0.8)
            t.wait_until("The standardised residuals")
            self.play(FadeIn(note[1]), run_time=0.5)
            t.wait_until("To see it")
            self.play(FadeIn(b_a), FadeIn(leg), run_time=1.0)
            self.play(FadeIn(b_b), run_time=1.0)
            t.wait_until("Under the model")
            self.play(FadeIn(note[2]), run_time=0.6)

    def fisher_rule(self):
        self.slide("fisher-rule", "Estimate with T, check with the rest",
                   book_section="s-when-the-model-is-wrong-the-discarded-part-is-the-evidence")

        def panel(head, color, formula_tex, body):
            h = kit.label(head, size=th.SIZE_BODY - 4, color=color, weight=SEMIBOLD)
            f = kit.formula(formula_tex, size=th.SIZE_MATH_SMALL)
            b = kit.prose(body, size=th.SIZE_SMALL, color=th.INK_2, width=4.6)
            col = VGroup(h, f, b).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
            box = RoundedRectangle(width=5.6, height=col.height + 0.7, corner_radius=0.12,
                                   fill_color=th.tint(color, 0.06), fill_opacity=1, stroke_color=color, stroke_width=2)
            col.move_to(box)
            return VGroup(box, col)

        left = panel("Estimate", self.color, r"\hat\theta = g(T)", r"The statistic holds everything the data say about $\theta$.")
        right = panel("Check", th.ORANGE, r"X \mid T \ \text{has no } \theta", r"The conditional law is fully known, so a test of the model is exact.")
        row = VGroup(left, right).arrange(RIGHT, buff=0.5, aligned_edge=UP)
        note = kit.prose(r"Fisher's exact test in a $2 \times 2$ table: the margins play the part of $T$.",
                         size=th.SIZE_SMALL, color=th.INK_3, width=10.5)
        col = VGroup(row, note).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "Here is the rule Fisher gave. "
            "Use the sufficient statistic to estimate the parameter. "
            "Use the distribution of the data given that statistic to check the model. "
            "The second distribution has no unknown parameter, so the check is exact. "
            "You will meet it again in the chapter on counts and categories. "
            "In Fisher's exact test for a two-by-two table, the row and column totals play the part of T, and "
            "the table is rebuilt at random given those totals, much as we rebuilt the calls with balls."
        ) as t:
            t.wait_until("Use the sufficient")
            self.play(FadeIn(left, shift=UP * 0.1), run_time=0.7)
            t.wait_until("Use the distribution")
            self.play(FadeIn(right, shift=UP * 0.1), run_time=0.7)
            t.wait_until("You will meet")
            self.play(FadeIn(note), run_time=0.7)

    # Where sufficiency pays off ----------------------------------------------

    def posterior_only_t(self):
        self.slide("posterior-only-t", "The posterior sees only the total",
                   book_section="s-where-sufficiency-reappears-in-this-book")
        ax = kit.axes([0, 1, 0.2], [0, 3.5, 1], width=6.6, height=3.0, show_y_axis=False,
                      x_numbers=[0, 0.2, 0.4, 0.6, 0.8, 1.0], decimals=1, x_label="p")
        a1, b1, a2, b2 = (ValueTracker(1.0) for _ in range(4))

        def curve(a, b, color):
            return always_redraw(lambda: ax.plot(lambda x: float(stats.beta.pdf(x, a.get_value(), b.get_value())),
                                                 x_range=[0.002, 0.998, 0.004], color=color, stroke_width=th.STROKE_CURVE))

        c1, c2 = curve(a1, b1, self.color), curve(a2, b2, th.ORANGE)

        def coin(face, color):
            d = Circle(radius=0.2, fill_color=color, fill_opacity=0.15, stroke_color=color, stroke_width=2.5)
            return VGroup(d, kit.label(face, size=th.SIZE_LABEL - 4, color=color, weight=SEMIBOLD).move_to(d))

        row1 = VGroup(*[coin(c, self.color) for c in SEQ_1]).arrange(RIGHT, buff=0.12)
        row2 = VGroup(*[coin(c, th.ORANGE) for c in SEQ_2]).arrange(RIGHT, buff=0.12)
        rows = VGroup(row1, row2).arrange(DOWN, buff=0.3)
        note = kit.prose(rf"After 7 heads in 10: Beta(8, 4), mean {POST.mean():.2f}, 95\% interval "
                         rf"{POST_LO:.2f} to {POST_HI:.2f}.", size=th.SIZE_SMALL, color=th.INK_2, width=4.6)
        right = VGroup(rows, note).arrange(DOWN, buff=0.6, aligned_edge=LEFT)
        group = VGroup(VGroup(ax, c1, c2), right).arrange(RIGHT, buff=0.6)
        self.place(group)
        with self.narrate(
            "On to neighbouring chapters. "
            "In a Bayesian analysis, the posterior is the prior times the likelihood. "
            "If the likelihood depends on the data only through T, so does the posterior. "
            "Take a uniform prior for a coin's p. "
            "Two experimenters each toss 10 times and see 7 heads, in different orders. "
            "Watch each posterior update, toss by toss. "
            "The curves wander differently on the way, but they finish in the same place, a Beta distribution "
            "with parameters 8 and 4. "
            f"Its mean is {POST.mean():.2f}, and a 95 percent interval runs from {POST_LO:.2f} to {POST_HI:.2f}. "
            "The order of the tosses never mattered."
        ) as t:
            self.play(Create(ax), run_time=0.6)
            t.wait_until("Take a uniform prior")
            self.add(c1, c2)
            t.wait_until("Watch each posterior")
            step = max(0.3, t.until("The curves wander") / 10 - 0.02)
            for i in range(10):
                heads1, heads2 = SEQ_1[i] == "H", SEQ_2[i] == "H"
                self.play(
                    FadeIn(row1[i]), FadeIn(row2[i]),
                    a1.animate.increment_value(1.0 if heads1 else 0.0), b1.animate.increment_value(0.0 if heads1 else 1.0),
                    a2.animate.increment_value(1.0 if heads2 else 0.0), b2.animate.increment_value(0.0 if heads2 else 1.0),
                    run_time=step,
                )
            t.wait_until("Its mean is")
            self.play(FadeIn(note), run_time=0.6)

    def ci_cost(self):
        self.slide("ci-cost", "One reading alone gives an interval five times longer",
                   book_section="s-where-sufficiency-reappears-in-this-book")
        ax = kit.axes([0, 20, 2], [0, 27, 1], width=7.6, height=4.2, show_y_axis=False,
                      x_numbers=[0, 4, 8, 12, 16, 20], x_label=r"\text{interval}")
        truth = VGroup(*[DashedLine(ax.c2p(CI_MU, a), ax.c2p(CI_MU, b), color=th.INK_3, stroke_width=th.STROKE_AXIS)
                         for a, b in ((0, 11.0), (14.0, 24.0))])
        means = _ci10.mean(axis=1)
        firsts = _ci10[:, 0]
        w_mean, w_one = Z95 * CI_SIGMA / 5, Z95 * CI_SIGMA
        mean_rows, one_rows = VGroup(), VGroup()
        for i in range(10):
            for centre, w, y, grp in ((means[i], w_mean, 15 + i, mean_rows), (firsts[i], w_one, 1 + i, one_rows)):
                miss = abs(centre - CI_MU) > w
                grp.add(Line(ax.c2p(centre - w, y), ax.c2p(centre + w, y), color=th.BAD if miss else (self.color if grp is mean_rows else th.ORANGE),
                             stroke_width=5))
        tag_m = kit.label("from the mean: length 1.57", size=th.SIZE_LABEL, color=self.color, weight=SEMIBOLD)
        tag_m.move_to(ax.c2p(0.2, 26.0)).align_to(ax.c2p(0.1, 0), LEFT)
        tag_o = kit.label("from the first reading: length 7.84", size=th.SIZE_LABEL, color=th.ORANGE, weight=SEMIBOLD)
        tag_o.move_to(ax.c2p(0.2, 12.5)).align_to(ax.c2p(0.1, 0), LEFT)
        note = kit.prose(
            rf"Coverage in 10\,000 trials: {100 * CI_COV_MEAN:.1f}\% from $\bar x$, {100 * CI_COV_ONE:.1f}\% from $X_1$.",
            size=th.SIZE_LABEL, color=th.INK_3, width=4.0)
        group = VGroup(VGroup(ax, truth, mean_rows, one_rows, tag_m, tag_o), note).arrange(RIGHT, buff=0.6)
        self.place(group)
        with self.narrate(
            "In the chapter on confidence intervals, the pivots are built from sufficient statistics. "
            "See what you lose otherwise. "
            "Take a normal mean with σ equal to 2, and 25 observations. "
            "An interval built from the sample mean has length 1.57. "
            "An interval built from the first observation alone has length 7.84, five times longer. "
            "Here are ten of each. "
            f"Both cover the true mean about 95 percent of the time: in 10,000 trials, {100 * CI_COV_MEAN:.1f} and {100 * CI_COV_ONE:.1f} percent. "
            "Same promise, very different usefulness. "
            "Discarding sufficient information costs you width, not validity."
        ) as t:
            self.play(Create(ax), Create(truth), run_time=0.6)
            t.wait_until("An interval built from the sample mean")
            self.play(FadeIn(tag_m), LaggedStart(*[Create(l) for l in mean_rows], lag_ratio=0.1), run_time=1.5)
            t.wait_until("An interval built from the first")
            self.play(FadeIn(tag_o), LaggedStart(*[Create(l) for l in one_rows], lag_ratio=0.1), run_time=1.5)
            t.wait_until("Both cover")
            self.play(FadeIn(note), run_time=0.6)

    def glm_margins(self):
        self.slide("glm-margins", "Fitted totals match observed totals",
                   book_section="s-where-sufficiency-reappears-in-this-book")
        data = kit.table(
            [
                ["0", "4", "1", f"{LG_P[0]:.2f}"],
                ["1", "6", "5", f"{LG_P[-1]:.2f}"],
            ],
            header=["Group x", "Patients", "Yes", "Fitted p̂"],
            align=["c", "c", "c", "c"],
            size=th.SIZE_SMALL,
        )
        match = kit.table(
            [
                [r"Total of $y$", f"{LG_Y.sum()}", f"{LG_P.sum():.2f}"],
                [r"Total of $x\,y$", f"{(LG_X * LG_Y).sum()}", f"{(LG_X * LG_P).sum():.2f}"],
            ],
            header=["Sufficient statistic", "Observed", "Fitted"],
            align=["l", "c", "c"],
            highlight_rows=[0, 1],
            size=th.SIZE_SMALL,
        )
        eq = kit.formula(r"X^{\top} y = X^{\top}\hat p", size=th.SIZE_MATH_SMALL)
        col = VGroup(data, match, eq).arrange(DOWN, buff=0.65)
        self.place(col)
        with self.narrate(
            "The same idea explains a property of generalised linear models. "
            "Here are ten patients, a yes or no outcome, and a binary group x. "
            f"Fit a logistic regression with an intercept and a slope. The fitted probabilities are {LG_P[0]:.2f} and {LG_P[-1]:.2f}. "
            "With the canonical link, the sufficient statistic is a pair: the total of the outcomes, and the "
            "total of x times the outcomes. "
            f"The fitted model matches both. The observed total is {LG_Y.sum()}, and the fitted probabilities add up to {LG_P.sum():.0f}. "
            f"The observed total in group one is {(LG_X * LG_Y).sum()}, and the fitted probabilities in group one add up to "
            f"{(LG_X * LG_P).sum():.0f}. "
            "The likelihood equations are exactly this matching of the sufficient statistics to their fitted values."
        ) as t:
            self.play(FadeIn(data), run_time=0.8)
            t.wait_until("With the canonical link")
            self.play(FadeIn(match.rules), FadeIn(VGroup(*match.cells[0])), run_time=0.6)
            t.wait_until("The fitted model matches")
            self.play(FadeIn(VGroup(*match.cells[1])), run_time=0.6)
            t.wait_until("The observed total in group")
            self.play(FadeIn(VGroup(*match.cells[2])), FadeIn(match.bands), run_time=0.6)
            t.wait_until("The likelihood equations")
            self.play(FadeIn(eq), run_time=0.7)

    def map_table(self):
        self.slide("map-table", "Where sufficiency does the work",
                   book_section="s-where-sufficiency-reappears-in-this-book")
        tab = kit.table(
            [
                ["Confidence intervals", "Pivots are built from sufficient statistics."],
                ["The Bayesian account", "The posterior depends on the data only through $T$."],
                ["Optimal tests", "The likelihood ratio is a function of $T$."],
                ["Counts and categories", "Exact tests condition on the margins."],
                ["The linear model", r"$(X^{\top} y,\ y^{\top} y)$ is sufficient."],
                ["Resampling", "Permutation tests condition on the order statistics."],
            ],
            header=["Chapter", "Role of the statistic"],
            align=["l", "l"],
            size=th.SIZE_LABEL + 2,
        )
        self.place(tab)
        with self.narrate(
            "Sufficiency is a quiet organising idea for much of the rest of the book. "
            "Confidence intervals use pivots built from sufficient statistics. "
            "The posterior depends on the data only through T. "
            "The most powerful test depends on the data only through the sufficient statistic. "
            "Exact tests for counts condition on the margins. "
            "In the linear model, least squares uses nothing beyond two sufficient summaries. "
            "And permutation tests condition on the sorted values, which we met at the start of this lecture."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.5)
            for r, frag in zip(range(1, 7), ["Confidence intervals use", "The posterior depends", "The most powerful",
                                              "Exact tests for", "In the linear model", "And permutation"]):
                t.wait_until(frag)
                self.play(FadeIn(VGroup(*tab.cells[r])), run_time=0.5)

    # Traps and limits --------------------------------------------------------

    def function_trap(self):
        self.slide("function-trap", "A function of T need not be sufficient",
                   book_section="s-assumptions-and-when-they-fail")
        n = 4
        ax = kit.axes([0, 2, 0.5], [0, 1.05, 0.25], width=6.4, height=3.6, x_numbers=[0, 0.5, 1.0, 1.5, 2.0],
                      y_numbers=[0.5, 1.0], decimals=1, x_label=r"a = |\bar x|", y_label=r"\mathbb{P}(\bar x > 0 \mid |\bar x| = a)")
        curves = VGroup()
        cols = [th.INK_4, self.color, th.ORANGE]
        for mu, c in zip((0.0, 0.5, 1.0), cols):
            curves.add(ax.plot(lambda a, mu=mu: 1 / (1 + np.exp(-2 * n * mu * a)), x_range=[0, 2, 0.02], color=c,
                               stroke_width=th.STROKE_CURVE))
        leg = kit.legend([(r"\mu = 0", cols[0]), (r"\mu = 0.5", cols[1]), (r"\mu = 1", cols[2])], size=th.SIZE_LABEL)
        leg.move_to(ax.c2p(1.6, 0.3))
        panel = VGroup(ax, curves, leg)
        note = kit.bullets(
            [r"$N(\mu, 1)$, $n = 4$.", r"$\bar X$ is sufficient.", r"$|\bar X|$ is not: the sign still depends on $\mu$."],
            size=th.SIZE_SMALL, width=4.7, marker_color=self.color)
        group = VGroup(panel, note).arrange(RIGHT, buff=0.6)
        self.place(group)
        with self.narrate(
            "Here is a trap. "
            "Any one-to-one function of a sufficient statistic is sufficient, but a many-to-one function "
            "usually is not. "
            "Take normal data with σ equal to 1 and four observations. "
            "The sample mean is sufficient. "
            "Its absolute value is not. "
            "Given that the absolute mean equals a, the sign of the mean is still unknown, and the chance that "
            "it is positive depends on μ. "
            "The curves show it. At μ equal to 0 it is one half. "
            "At μ equal to 0.5, with a equal to 0.5, it is 0.88. "
            "So throwing away the sign throws away evidence about μ."
        ) as t:
            self.play(FadeIn(note[0]), FadeIn(note[1]), run_time=0.8)
            t.wait_until("Its absolute value")
            self.play(FadeIn(note[2]), run_time=0.6)
            t.wait_until("Given that the absolute")
            self.play(Create(ax), FadeIn(leg), run_time=0.8)
            t.wait_until("The curves show it")
            for c in curves:
                self.play(Create(c), run_time=0.8)

    def memory_table(self):
        self.slide("memory-table", "What you keep, and what you drop",
                   book_section="s-exponential-families-reading-the-statistic-off-the-density")
        tab = kit.table(
            [
                ["Poisson", "1", "1"],
                ["Gamma", "2", "2"],
                ["Normal", "2", "2"],
                ["Uniform$(0,\\theta)$", "1 (the maximum)", "1"],
                ["Cauchy", "$n$ (all of them)", "1 million"],
            ],
            header=["Model", "Numbers kept from n readings", "Kept from a million readings"],
            align=["l", "c", "r"],
            highlight_rows=[4],
            highlight_color=th.tint(th.BAD, 0.15),
        )
        self.place(tab)
        with self.narrate(
            "Here is the practical payoff, in one table. "
            "For a Poisson model, a million readings reduce to one number. "
            "For gamma and normal models, they reduce to two. "
            "For a uniform on zero to θ, one number again: the maximum. "
            "None of these grows as the data grows. "
            "The Cauchy is the exception, and the red row says it: you keep all n readings. "
            "So before you design a data pipeline, find out which row your model is in. "
            "It decides whether you can throw the raw data away."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.5)
            t.wait_until("For a Poisson")
            self.play(FadeIn(VGroup(*tab.cells[1])), run_time=0.5)
            t.wait_until("For gamma")
            self.play(FadeIn(VGroup(*tab.cells[2])), FadeIn(VGroup(*tab.cells[3])), run_time=0.7)
            t.wait_until("For a uniform")
            self.play(FadeIn(VGroup(*tab.cells[4])), run_time=0.5)
            t.wait_until("The Cauchy is")
            self.play(FadeIn(VGroup(*tab.cells[5])), FadeIn(tab.bands), run_time=0.7)

    def sufficient_for_what(self):
        self.slide("sufficient-for-what", "Sufficient for which parameter?",
                   book_section="s-minimal-sufficiency")
        tab = kit.table(
            [
                [r"$\mu$ unknown, $\sigma^2$ known", r"$\sum x_i$"],
                [r"$\mu$ known, $\sigma^2$ unknown", r"$\sum (x_i - \mu)^2$"],
                [r"both unknown", r"$\sum x_i,\ \sum x_i^2$"],
            ],
            header=["Normal model", "Sufficient statistic"],
            align=["l", "l"],
        )
        note = kit.prose(r"Change what is unknown, and the statistic changes.", size=th.SIZE_SMALL, color=th.INK_3, width=10)
        col = VGroup(tab, note).arrange(DOWN, buff=0.7)
        self.place(col)
        with self.narrate(
            "Sufficiency is always relative to a parameter and a model. "
            "If the normal variance is known, the total of the readings is enough for μ. "
            "If μ is known and the variance is not, the sum of squared distances from μ is enough for σ squared, "
            "and the total tells you nothing extra. "
            "If both are unknown, you need both sums. "
            "So when someone says a statistic is sufficient, ask: for what, in which model? "
            "The same summary can be complete for one question and useless for another."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.5)
            t.wait_until("If the normal variance")
            self.play(FadeIn(VGroup(*tab.cells[1])), run_time=0.5)
            t.wait_until("If μ is known")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.5)
            t.wait_until("If both are")
            self.play(FadeIn(VGroup(*tab.cells[3])), run_time=0.5)
            t.wait_until("So when someone")
            self.play(FadeIn(note), run_time=0.5)

    def mistakes(self):
        self.slide("mistakes", "Three common mistakes", book_section="s-assumptions-and-when-they-fail")
        rows = kit.bullets(
            [
                r"\textbf{Sufficient does not mean best.} A sufficient estimator can still be biased or have a large variance.",
                r"\textbf{Sufficient inside a model only.} If the model is wrong, the discarded part is where you would see it.",
                r"\textbf{Any function of $T$ is sufficient.} Only a one-to-one function is guaranteed to be.",
            ],
            size=th.SIZE_SMALL, width=11.8, marker_color=self.color)
        self.place(rows)
        with self.narrate(
            "Three mistakes are common enough to name. "
            "First, sufficient does not mean best. "
            "The whole sample is sufficient, and so is a badly biased function of it. "
            "Rao-Blackwell improves the estimator you start from, and only when you condition on a sufficient statistic. "
            "Second, sufficiency holds inside a model. "
            "If the model is wrong, the part the statistic discards is exactly where the evidence of that is. "
            "Third, a function of a sufficient statistic is not automatically sufficient. "
            "Only a one-to-one function is guaranteed to be, as the absolute mean showed."
        ) as t:
            t.wait_until("First, sufficient")
            self.play(FadeIn(rows[0], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("Second, sufficiency")
            self.play(FadeIn(rows[1], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("Third, a function")
            self.play(FadeIn(rows[2], shift=RIGHT * 0.15), run_time=0.6)

    def price_of_discarding(self):
        self.slide("price-of-discarding", "What each summary costs",
                   book_section="s-sufficiency-precisely")
        ax = kit.axes([-2.5, 2.5, 1], [0, 2.0, 0.5], width=7.2, height=3.6, show_y_axis=False,
                      x_numbers=[-2, -1, 0, 1, 2], x_label=r"\hat\mu - \mu")
        specs = [
            (PR_ONE, th.INK_4, "first reading"),
            (PR_MED, th.ORANGE, "median"),
            (PR_MEAN, self.color, "sample mean (sufficient)"),
        ]
        dens = VGroup()
        for data, c, _ in specs:
            kde = stats.gaussian_kde(data)
            dens.add(kit.density(ax, lambda v, kde=kde: float(kde(v)[0]), x_range=[-2.5, 2.5], color=c, fill_opacity=0.10))
        rows = VGroup(*[
            kit.prose(rf"{name}: SD {data.std():.2f}", size=th.SIZE_SMALL, color=c, width=4.6)
            for data, c, name in specs
        ]).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        note = kit.prose(r"20 readings, $N(\mu, 1)$, 20\,000 repeats.", size=th.SIZE_LABEL, color=th.INK_3, width=4.6)
        side = VGroup(rows, note).arrange(DOWN, buff=0.6, aligned_edge=LEFT)
        group = VGroup(VGroup(ax, dens), side).arrange(RIGHT, buff=0.6)
        self.place(group)
        with self.narrate(
            "How much does discarding cost? "
            "Take 20 normal readings with σ equal to 1 and an unknown mean. "
            "Estimate μ from the first reading alone, from the median, or from the mean. "
            "I repeated this 20,000 times. "
            f"The spread of the first reading is {PR_ONE.std():.2f}, as you would expect. "
            f"The median is better: {PR_MED.std():.2f}. "
            f"The sample mean, which is sufficient, is best of the three: {PR_MEAN.std():.2f}. "
            f"The median's variance is {(PR_MED.std() / PR_MEAN.std()) ** 2:.1f} times the mean's, so with 20 readings it is worth about {20 * (PR_MEAN.std() / PR_MED.std()) ** 2:.0f}. "
            "For normal data, that is the price of a summary that is not sufficient. "
            "The median can win in other models, so the lesson belongs to this one."
        ) as t:
            self.play(Create(ax), run_time=0.6)
            t.wait_until("Estimate μ from")
            self.play(FadeIn(dens[0]), run_time=0.8)
            t.wait_until("The spread of the first")
            self.play(FadeIn(rows[0]), run_time=0.4)
            t.wait_until("The median is better")
            self.play(FadeIn(dens[1]), FadeIn(rows[1]), run_time=0.8)
            t.wait_until("The sample mean, which")
            self.play(FadeIn(dens[2]), FadeIn(rows[2]), run_time=0.8)
            t.wait_until("The median's variance")
            self.play(FadeIn(note), run_time=0.5)

    def approx_sufficient(self):
        self.slide("approx-sufficient", "When nothing compresses exactly, compress approximately",
                   book_section="s-where-the-conditions-bite")
        entries = [
            ("All 200 readings", float(CA_EXACT.std()), self.color),
            ("42 histogram counts", float(CA_BIN.std()), th.TEAL),
            ("The median alone", float(CA_MED.std()), th.ORANGE),
        ]
        scale = 5.4 / 0.12
        rows = [kit.label(name, size=th.SIZE_LABEL + 2, color=th.INK_2) for name, _, _ in entries]
        out = VGroup()
        for i, ((name, sd, c), lab) in enumerate(zip(entries, rows)):
            y = -i * 0.9
            lab.move_to([0, y, 0])
            lab.shift(RIGHT * (0.0 - lab.get_right()[0]))
            bar = Rectangle(width=sd * scale, height=0.5, fill_color=c, fill_opacity=0.4, stroke_color=c, stroke_width=2.5)
            bar.move_to([0.3 + bar.width / 2, y, 0])
            val = kit.math_label(f"{sd:.3f}", size=th.SIZE_LABEL + 2, color=c).next_to(bar, RIGHT, buff=0.25)
            out.add(VGroup(lab, bar, val))
        intro = kit.prose(rf"Cauchy samples of $n = {CA_N}$, summarised by a 42-bin histogram.", size=th.SIZE_SMALL,
                          color=th.INK_2, width=10.5)
        foot = kit.prose(rf"Standard deviation of the location estimate, {CA_R:,} trials, Cauchy samples of $n = {CA_N}$.".replace(",", "\\,"),
                         size=th.SIZE_LABEL, color=th.INK_3, width=10.5)
        limit = kit.prose(r"Large-sample limit for the full data: $\sqrt{2/n} = 0.100$.", size=th.SIZE_LABEL,
                          color=th.INK_3, width=10.5)
        col = VGroup(intro, out, foot, limit).arrange(DOWN, buff=0.6, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "When no exact compression exists, you can compress approximately. "
            "Take the Cauchy again, which needs the whole sample. "
            "Draw 200 readings, and keep only a histogram: 40 bins between minus 20 and 20, plus two catch-all "
            "tails, so 42 counts. "
            "Then maximise the likelihood of the counts. "
            f"Over 1,000 trials, the full-data estimate has a standard deviation of {entries[0][1]:.3f}. "
            f"The histogram estimate has {entries[1][1]:.3f}. "
            f"The median, a single number, has {entries[2][1]:.3f}. "
            "Forty-two numbers recover nearly everything that 200 held. "
            "Sketches in large-scale computing rely on this idea: when you cannot keep a sufficient statistic, "
            "keep one that is almost sufficient."
        ) as t:
            t.wait_until("Take the Cauchy again")
            self.play(FadeIn(intro), run_time=0.6)
            t.wait_until("Over 1,000 trials")
            self.play(FadeIn(out[0]), run_time=0.6)
            t.wait_until("The histogram estimate")
            self.play(FadeIn(out[1]), run_time=0.6)
            t.wait_until("The median, a single")
            self.play(FadeIn(out[2]), run_time=0.6)
            t.wait_until("Forty-two numbers")
            self.play(FadeIn(foot), FadeIn(limit), run_time=0.6)

    def checklist(self):
        self.slide("checklist", "Before you compress your data", book_section="s-a-worked-example")
        rows = kit.bullets(
            [
                r"Which family are you assuming? Sort its log-density to name the statistic.",
                r"Can the statistic be updated one reading at a time, and merged across machines?",
                r"Is the form you store stable in floating point?",
                r"Did you keep something to check the model, or only the estimate?",
            ],
            size=th.SIZE_BODY, width=11.8, marker_color=self.color)
        self.place(rows)
        with self.narrate(
            "Before you compress your data, ask four questions. "
            "First, which family are you assuming? Sort its log-density to name the statistic. "
            "Second, can the statistic be updated one reading at a time, and merged across machines? "
            "Third, is the form you store stable in floating point? "
            "Fourth, did you keep something to check the model, or only the estimate? "
            "If the answer to the last question is only the estimate, you have trusted the model completely, "
            "and the data had no way to disagree."
        ) as t:
            for row, frag in zip(rows, ["First, which", "Second, can", "Third, is", "Fourth, did"]):
                t.wait_until(frag)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.6)

