"""Chapter 12, advanced undergraduate tier: large samples in practice.

A longer lecture that follows the undergraduate pages and their deep file.
It teaches what neither the undergraduate lecture (two modes of convergence,
the weak law by Chebyshev, the central limit theorem by moment generating
functions, root n, Slutsky, the delta method, the Cauchy failure, a
call-centre rate) nor the postgraduate lecture (four modes, the strong law,
Lindeberg-Feller, continuous mapping, the second-order delta method,
Berry-Esseen, stable limits) covers: how large n must be, dependent
observations, the delta method with several means and the variance of S^2,
variance-stabilising transformations, and rare events with intervals that
fail uniformly.

Numbers (checked with numpy and scipy; simulations computed in this file):

- Foundations: returns per order, P(0, 1, 2, 3) = 0.6, 0.25, 0.1, 0.05;
  mean 0.6, variance 0.74, sd 0.860. The mean of n orders has the exact
  convolution law drawn; the normal curve is N(0.6, 0.74/n).
- Claims: gamma, shape 1/2, scale 6: mean 3, sd 4.24, skewness 2.83.
  Skewness of the mean gamma/sqrt(n): 0.52 at n = 30; n for skewness 0.2 is
  (gamma/0.2)^2 = 200. Table (gamma, skewness at n = 30, n for 0.2):
  Poisson(2) 0.71, 0.13, 13; claims 2.83, 0.52, 200; Bernoulli(0.05)
  4.13, 0.75, 427; Pareto shape 4 7.07, 1.29, 1250.
- Standardised mean of 30 claims, exact law Gamma(15, scale 0.2): tail
  masses beyond -1.96 and +1.96 computed in CLAIM_TAILS (0.009 and 0.037).
- t-interval coverage for claims, 20,000 samples each (seeds 1251-1255):
  n = 10, 30, 100, 300, 1000 give 0.861, 0.908, 0.935, 0.946, 0.947;
  intervals wholly below the mean 13.7%, 8.7%, 5.7%, 4.1%, 3.5%.
- Scatter of 300 samples of 30 claims (seed 1256): corr(x-bar, s) about
  0.80 (0.81 over 20,000 samples).
- Sensor, AR(1) with rho = 0.7, mean 20, sd 1.5, n = 240: factor
  (1 + rho)/(1 - rho) = 5.67; exact factor at n = 240 is 5.60; effective n
  42. Naive coverage 2 Phi(1.96/sqrt(5.67)) - 1 = 0.590; simulation (seed
  1261, 20,000 series) 0.594. rho = 0.5: factor 3, coverage 0.742;
  rho = -0.5: factor 1/3. Example series (seed 1262): naive SE 0.096, batch
  SE (12 batches of 20) 0.220. Batch means over the simulated series:
  naive half-width 0.19, coverage 0.59; 6 x 40: 0.54, 0.944; 12 x 20: 0.46,
  0.935; 24 x 10: 0.40, 0.912. rho = -0.5 (seed 1264): naive coverage 0.999.
- Fuel: n = 150, mu_X = 40 km, sigma_X = 10, mu_Y = 3.2 L, sigma_Y = 1.1,
  correlation 0.8, sigma_XY = 8.8, R = 0.08 L/km. Gradient (-0.002, 0.025).
  Numerator 1.21 - 1.408 + 0.64 = 0.442; Var 1.84e-6; SE 0.00136 L/km =
  0.136 L per 100 km. Without the covariance: 0.278, 2.05 times larger.
  Simulation of 20,000 surveys (seed 1271): sd 0.136 L per 100 km.
- S^2 at n = 50: normal sd sqrt(2/49) = 0.202 (simulated, seed 1273,
  0.20); t with 6 df rescaled to variance 1, kappa = 3, exact sd
  sqrt(2/49 + 3/50) = 0.318 (simulated, seed 1272, 0.31). SE(S): 0.10
  normal, 0.158 for t6. Chi-square interval for sigma^2 under t6: coverage
  0.85 at n = 50 (seed 1272) and 0.82 at n = 500 (seed 1274, 4,000 samples); limit
  2 Phi(1.96 sqrt(2/5)) - 1 = 0.785.
- Poisson: n Var(x-bar) = lambda; 4 n Var(sqrt x-bar) near 1 for lambda
  0.5 to 12 (seed 1281, n = 30). Admissions: n = 30, x-bar = 7.4 (total
  222): Wald 6.43 to 8.37; square root 6.46 to 8.41; exact 6.46 to 8.44.
- Bulbs: n = 25, x-bar = 1840 h. Wald 1119 to 2561; log 1243 to 2723;
  exact 1288 to 2843. Exact coverage from Gamma(n, 1/n): n = 10 Wald 0.904,
  log 0.941; n = 25 0.930, 0.946; n = 100 0.945, 0.949.
- Correlation, n = 40 normal pairs (seed 1282): sd of r 0.159, 0.148,
  0.106, 0.032 at rho = 0, 0.3, 0.6, 0.9; sd of z 0.163 to 0.166 against
  1/sqrt(37) = 0.164; skewness of r -0.99 at rho = 0.9. Study: r = 0.45,
  z = 0.485, z interval 0.162 to 0.807, rho interval 0.161 to 0.668; Wald on
  r 0.203 to 0.697.
- Rare reactions: n = 2000, p = 0.0015, lambda = 3, sd 1.731. P(X >= 7):
  binomial 0.0334, Poisson 0.0335, normal with continuity correction
  0.0216; normal mass below -0.5 is 0.0216.
- Wald coverage at n = 200, exact: 0.944 at p = 0.5, 0.927 at 0.1, 0.865
  at 0.01, 0.632 at 0.005. Bernoulli skewness 9.85 at p = 0.01, so
  (9.85/0.2)^2 = 2425 trials. P(p-hat = 0) = 0.995^200 = 0.367. Wilson
  coverage minimum on the plotted grid 0.84, a single dip at p = 0.00088
  (n = 200), where it equals P(p-hat = 0) = 0.835; at p = 0.0005 it is 0.90.
  Above p = 0.002 the Wilson minimum is 0.89.
"""

import numpy as np
from scipy import stats

Z95 = float(stats.norm.ppf(0.975))

# Foundations: items returned per order ----------------------------------------

RET_P = np.array([0.6, 0.25, 0.1, 0.05])
RET_MU = float(np.sum(RET_P * np.arange(4)))
RET_VAR = float(np.sum(RET_P * np.arange(4) ** 2) - RET_MU**2)


def mean_pmf(n: int):
    """Exact law of the mean of n orders: values k/n and their probabilities."""
    pmf = np.array([1.0])
    for _ in range(n):
        pmf = np.convolve(pmf, RET_P)
    return np.arange(len(pmf)) / n, pmf


# Theme 1: claim sizes, gamma with shape 1/2 -----------------------------------

CL_K, CL_SCALE = 0.5, 6.0
CL_MU = CL_K * CL_SCALE
CL_SD = float(np.sqrt(CL_K) * CL_SCALE)
CL_GAMMA = float(2 / np.sqrt(CL_K))
CL_SE30 = CL_SD / np.sqrt(30)
_G30 = stats.gamma(15 * 2 * CL_K, scale=CL_SCALE / 30)  # sum of 30 shapes 1/2 = 15
CLAIM_TAILS = (float(_G30.cdf(CL_MU - Z95 * CL_SE30)), float(_G30.sf(CL_MU + Z95 * CL_SE30)))

SKEW_ROWS = [
    # name, gamma
    (r"Symmetric (normal, uniform)", 0.0),
    (r"Poisson, $\lambda = 2$", 1 / np.sqrt(2)),
    (r"Claims: gamma, shape $\tfrac12$", CL_GAMMA),
    (r"Bernoulli, $p = 0.05$", 0.9 / np.sqrt(0.05 * 0.95)),
    (r"Pareto, shape $4$", 2 * 5 / 1 * np.sqrt(2 / 4)),
]

COVER_NS = [10, 30, 100, 300, 1000]
_cover_cache: dict = {}


def claim_coverage():
    """Coverage of the 95% t-interval for the claims mean: n -> (cover, below, above)."""
    if _cover_cache:
        return _cover_cache
    for n, seed in zip(COVER_NS, range(1251, 1256)):
        r = np.random.default_rng(seed)
        reps, lo, hi = 20000, 0, 0
        tq = stats.t.ppf(0.975, n - 1)
        for _ in range(0, reps, 2000):
            x = r.gamma(CL_K, CL_SCALE, size=(2000, n))
            xb = x.mean(1)
            se = x.std(1, ddof=1) / np.sqrt(n)
            lo += int(np.sum(xb + tq * se < CL_MU))
            hi += int(np.sum(xb - tq * se > CL_MU))
        _cover_cache[n] = (1 - (lo + hi) / reps, lo / reps, hi / reps)
    return _cover_cache


def claim_scatter():
    r = np.random.default_rng(1256)
    x = r.gamma(CL_K, CL_SCALE, size=(300, 30))
    return x.mean(1), x.std(1, ddof=1)


# Theme 2: a dependent sensor series --------------------------------------------

RHO = 0.7
N_S = 240
S_MU, S_SD = 20.0, 1.5
FACTOR = (1 + RHO) / (1 - RHO)
_k = np.arange(1, N_S)
FACTOR_N = float(1 + 2 * np.sum((N_S - _k) / N_S * RHO**_k))
N_EFF = N_S / FACTOR


def naive_cover(rho):
    return 2 * stats.norm.cdf(Z95 / np.sqrt((1 + rho) / (1 - rho))) - 1


def ar_series(r, reps, n, rho):
    e = r.normal(size=(reps, n)) * S_SD * np.sqrt(1 - rho**2)
    x = np.empty((reps, n))
    x[:, 0] = r.normal(size=reps) * S_SD
    for t in range(1, n):
        x[:, t] = rho * x[:, t - 1] + e[:, t]
    return x + S_MU


_ar_cache: dict = {}


def ar_study():
    """Naive and batch-means intervals over 20,000 simulated series."""
    if _ar_cache:
        return _ar_cache
    x = ar_series(np.random.default_rng(1261), 20000, N_S, RHO)
    xb = x.mean(1)
    se = x.std(1, ddof=1) / np.sqrt(N_S)
    tq = stats.t.ppf(0.975, N_S - 1)
    _ar_cache["naive"] = (float((tq * se).mean()), float(np.mean(np.abs(xb - S_MU) <= tq * se)))
    for b in (6, 12, 24):
        bm = x.reshape(20000, b, N_S // b).mean(2)
        sb = bm.std(1, ddof=1) / np.sqrt(b)
        tb = stats.t.ppf(0.975, b - 1)
        _ar_cache[b] = (float((tb * sb).mean()), float(np.mean(np.abs(xb - S_MU) <= tb * sb)))
    neg = ar_series(np.random.default_rng(1264), 20000, N_S, -0.5)
    nb, nse = neg.mean(1), neg.std(1, ddof=1) / np.sqrt(N_S)
    _ar_cache["neg"] = float(np.mean(np.abs(nb - S_MU) <= tq * nse))
    return _ar_cache


SENSOR = ar_series(np.random.default_rng(1262), 1, N_S, RHO)[0]
SENSOR_IND = np.random.default_rng(1263).normal(S_MU, S_SD, N_S)
SENSOR_SE = float(SENSOR.std(ddof=1) / np.sqrt(N_S))
SENSOR_BATCH = SENSOR.reshape(12, 20).mean(1)
SENSOR_BSE = float(SENSOR_BATCH.std(ddof=1) / np.sqrt(12))

# Theme 3: fuel economy and the variance of S^2 ----------------------------------

F_N, F_MX, F_SX, F_MY, F_SY, F_RHO = 150, 40.0, 10.0, 3.2, 1.1, 0.8
F_SXY = F_RHO * F_SX * F_SY
F_R = F_MY / F_MX
F_TERMS = (F_SY**2, 2 * F_R * F_SXY, F_R**2 * F_SX**2)
F_VAR = (F_TERMS[0] - F_TERMS[1] + F_TERMS[2]) / (F_N * F_MX**2)
F_SE = float(np.sqrt(F_VAR))
F_SE_IND = float(np.sqrt((F_TERMS[0] + F_TERMS[2]) / (F_N * F_MX**2)))
F_COV = np.array([[F_SX**2, F_SXY], [F_SXY, F_SY**2]])


def fuel_sample():
    r = np.random.default_rng(1270)
    return r.multivariate_normal([F_MX, F_MY], F_COV, size=F_N)


_fuel_cache: dict = {}


def fuel_sim():
    if "r" not in _fuel_cache:
        r = np.random.default_rng(1271)
        L = np.linalg.cholesky(F_COV)
        z = r.normal(size=(20000, F_N, 2)) @ L.T + np.array([F_MX, F_MY])
        _fuel_cache["r"] = 100 * z[:, :, 1].mean(1) / z[:, :, 0].mean(1)
    return _fuel_cache["r"]


S2_N, T_DF = 50, 6
KAPPA = 6 / (T_DF - 4)
S2_SD_NORM = float(np.sqrt(2 / (S2_N - 1)))
S2_SD_T = float(np.sqrt(2 / (S2_N - 1) + KAPPA / S2_N))
SE_S_NORM = float(np.sqrt(2) / (2 * np.sqrt(S2_N)))
SE_S_T = float(np.sqrt(KAPPA + 2) / (2 * np.sqrt(S2_N)))
CHI_LIMIT = float(2 * stats.norm.cdf(Z95 * np.sqrt(2 / (2 + KAPPA))) - 1)
_s2_cache: dict = {}


def s2_study():
    if _s2_cache:
        return _s2_cache
    scale = np.sqrt(T_DF / (T_DF - 2))
    t6 = np.random.default_rng(1272).standard_t(T_DF, size=(20000, S2_N)) / scale
    nm = np.random.default_rng(1273).normal(size=(20000, S2_N))
    s2t, s2n = t6.var(1, ddof=1), nm.var(1, ddof=1)
    _s2_cache.update(t=s2t, norm=s2n)

    def cover(s2, n):
        lo = (n - 1) * s2 / stats.chi2.ppf(0.975, n - 1)
        hi = (n - 1) * s2 / stats.chi2.ppf(0.025, n - 1)
        return float(np.mean((lo <= 1) & (hi >= 1)))

    _s2_cache["cover50"] = cover(s2t, S2_N)
    big = np.random.default_rng(1274).standard_t(T_DF, size=(4000, 500)) / scale
    _s2_cache["cover500"] = cover(big.var(1, ddof=1), 500)
    return _s2_cache


# Theme 4: variance-stabilising transformations ----------------------------------

P_N, P_XBAR = 30, 7.4
P_TOT = int(round(P_N * P_XBAR))
P_WALD = (P_XBAR - Z95 * np.sqrt(P_XBAR / P_N), P_XBAR + Z95 * np.sqrt(P_XBAR / P_N))
_h = Z95 / (2 * np.sqrt(P_N))
P_SQRT = ((np.sqrt(P_XBAR) - _h) ** 2, (np.sqrt(P_XBAR) + _h) ** 2)
P_EXACT = (stats.chi2.ppf(0.025, 2 * P_TOT) / (2 * P_N), stats.chi2.ppf(0.975, 2 * P_TOT + 2) / (2 * P_N))
POIS_LAMS = [0.5, 1, 2, 3, 4, 6, 8, 10, 12]
_pois_cache: dict = {}


def pois_flat():
    if not _pois_cache:
        r = np.random.default_rng(1281)
        for lam in POIS_LAMS:
            x = r.poisson(lam, size=(20000, P_N)).mean(1)
            _pois_cache[lam] = (P_N * x.var(), 4 * P_N * np.sqrt(x).var())
    return _pois_cache


B_N, B_XBAR = 25, 1840.0
B_WALD = (B_XBAR * (1 - Z95 / 5), B_XBAR * (1 + Z95 / 5))
B_LOG = (B_XBAR * np.exp(-Z95 / 5), B_XBAR * np.exp(Z95 / 5))
B_EXACT = (2 * B_N * B_XBAR / stats.chi2.ppf(0.975, 2 * B_N), 2 * B_N * B_XBAR / stats.chi2.ppf(0.025, 2 * B_N))


def exp_cover(n):
    """Exact coverage of the Wald and log intervals for an exponential mean."""
    g = stats.gamma(n, scale=1 / n)
    a = Z95 / np.sqrt(n)
    return float(g.cdf(1 / (1 - a)) - g.cdf(1 / (1 + a))), float(g.cdf(np.exp(a)) - g.cdf(np.exp(-a)))


C_N, C_R = 40, 0.45
C_Z = float(np.arctanh(C_R))
C_H = Z95 / np.sqrt(C_N - 3)
C_ZI = (C_Z - C_H, C_Z + C_H)
C_RI = (float(np.tanh(C_ZI[0])), float(np.tanh(C_ZI[1])))
C_WALD = (C_R - Z95 * (1 - C_R**2) / np.sqrt(C_N), C_R + Z95 * (1 - C_R**2) / np.sqrt(C_N))
CORR_RHOS = [0.0, 0.3, 0.6, 0.9]
_corr_cache: dict = {}


def corr_study():
    if not _corr_cache:
        r = np.random.default_rng(1282)
        for rho in CORR_RHOS:
            L = np.linalg.cholesky(np.array([[1, rho], [rho, 1]]))
            x = r.normal(size=(20000, C_N, 2)) @ L.T
            xc = x - x.mean(1, keepdims=True)
            rr = (xc[:, :, 0] * xc[:, :, 1]).sum(1) / np.sqrt((xc[:, :, 0] ** 2).sum(1) * (xc[:, :, 1] ** 2).sum(1))
            _corr_cache[rho] = (float(rr.std()), float(np.arctanh(rr).std()), float(stats.skew(rr)))
    return _corr_cache


# Theme 5: rare events and the Wald interval ---------------------------------------

RX_N, RX_P = 2000, 0.0015
RX_LAM = RX_N * RX_P
RX_SD = float(np.sqrt(RX_N * RX_P * (1 - RX_P)))
RX_BIN7 = float(stats.binom.sf(6, RX_N, RX_P))
RX_POI7 = float(stats.poisson.sf(6, RX_LAM))
RX_NOR7 = float(stats.norm.sf((6.5 - RX_LAM) / RX_SD))
RX_NEG = float(stats.norm.cdf((-0.5 - RX_LAM) / RX_SD))

W_N = 200


def wald_wilson(n, ps):
    """Exact coverage of the Wald and Wilson 95% intervals at each p."""
    k = np.arange(n + 1)
    ph = k / n
    se = np.sqrt(ph * (1 - ph) / n)
    wl, wh = ph - Z95 * se, ph + Z95 * se
    z2 = Z95**2
    cen = (ph + z2 / (2 * n)) / (1 + z2 / n)
    hw = Z95 / (1 + z2 / n) * np.sqrt(ph * (1 - ph) / n + z2 / (4 * n * n))
    sl, sh = cen - hw, cen + hw
    wald, wil = [], []
    for p in ps:
        pm = stats.binom.pmf(k, n, p)
        wald.append(float(np.sum(pm * ((wl <= p) & (p <= wh)))))
        wil.append(float(np.sum(pm * ((sl <= p) & (p <= sh)))))
    return np.array(wald), np.array(wil)


def bern_skew(p):
    return (1 - 2 * p) / np.sqrt(p * (1 - p))


# Scene ------------------------------------------------------------------------------

from manim import *  # noqa: E402

import kit  # noqa: E402
from kit import theme as th  # noqa: E402


def _fmt(v: float, decimals: int) -> str:
    return f"{v:.{decimals}f}" if decimals else f"{int(round(v))}"


def polyline(ax, xs, ys, color, stroke=th.STROKE_CURVE):
    m = VMobject(color=color, stroke_width=stroke)
    m.set_points_as_corners([ax.c2p(x, y) for x, y in zip(xs, ys)])
    return m


def left_edge(ax, ticks, decimals=0, label=None):
    """Replaces manim's y-axis, which sits at x = 0, by one at the left edge."""
    x0, y0, y1 = ax.x_range[0], ax.y_range[0], ax.y_range[1]
    ax.y_axis.set_opacity(0)
    g = VGroup(Line(ax.c2p(x0, y0), ax.c2p(x0, y1), color=th.INK_3, stroke_width=th.STROKE_AXIS))
    for v in ticks:
        p = ax.c2p(x0, v)
        g.add(Line(p + LEFT * 0.06, p + RIGHT * 0.06, color=th.INK_3, stroke_width=th.STROKE_AXIS))
        g.add(kit.math_label(_fmt(v, decimals), size=th.SIZE_LABEL - 2, color=th.INK_3).next_to(p, LEFT, buff=0.14))
    if label:
        g.add(kit.math_label(label, size=th.SIZE_LABEL, color=th.INK_3).next_to(ax.c2p(x0, y1), UP, buff=0.15))
    ax.add(g)
    return ax


def y_ticks(ax, ticks, decimals=0, label=None):
    """Numbered y ticks and a y label at the left edge (kit.axes numbers only on request)."""
    x0, y1 = ax.x_range[0], ax.y_range[1]
    g = VGroup()
    for v in ticks:
        g.add(kit.math_label(_fmt(v, decimals), size=th.SIZE_LABEL - 2, color=th.INK_3)
              .next_to(ax.c2p(x0, v), LEFT, buff=0.14))
    if label:
        g.add(kit.math_label(label, size=th.SIZE_LABEL, color=th.INK_3).next_to(ax.c2p(x0, y1), UP, buff=0.15))
    ax.add(g)
    return ax


def interval_bar(ax, lo, hi, y, color, stroke=6):
    """A horizontal interval at height y with end ticks."""
    a, b = ax.c2p(lo, y), ax.c2p(hi, y)
    return VGroup(
        Line(a, b, color=color, stroke_width=stroke),
        Line(a + UP * 0.12, a + DOWN * 0.12, color=color, stroke_width=3),
        Line(b + UP * 0.12, b + DOWN * 0.12, color=color, stroke_width=3),
    )


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "Large samples, in practice. "
                "Why does nearly everything become normal when the sample is big enough, and when does it not?"
            )
        )
        self.recap()
        self.two_facts()
        self.working_recipe()
        self.plan()
        # Theme 1: how large is large.
        self.claim_sizes()
        self.skew_of_mean()
        self.how_large_table()
        self.claims_at_30()
        self.coverage_by_n()
        self.lopsided_misses()
        self.when_n_is_small()
        # Theme 2: dependence.
        self.sensor_series()
        self.sum_of_covariances()
        self.inflation_factor()
        self.naive_coverage()
        self.batch_means_idea()
        self.batch_means_result()
        self.monte_carlo_error()
        # Theme 3: the delta method with several means.
        self.gradient_rule()
        self.fuel_ratio()
        self.ratio_variance()
        self.ratio_ellipse()
        self.ratio_check()
        self.variance_of_s2()
        self.kurtosis_matters()
        self.sd_and_intervals()
        self.same_three_steps()
        # Theme 4: variance-stabilising transformations.
        self.variance_depends()
        self.stabilising_recipe()
        self.flat_variance()
        self.admissions_interval()
        self.bulbs_log_scale()
        self.fisher_z()
        self.correlation_interval()
        # Theme 5: rare events and uniformity.
        self.rare_limit()
        self.rare_bars()
        self.wald_coverage()
        self.why_small_p()
        self.wilson_fix()
        self.pointwise_vs_uniform()
        self.checklist()
        self.closing_slide(
            [
                r"The skewness of $\bar X$ is $\gamma/\sqrt n$: heavy tails need a large $n$.",
                r"Dependence multiplies $\operatorname{Var}(\bar X)$ by about $(1+\rho)/(1-\rho)$; use batch means.",
                r"Several means: use the gradient and the full covariance. $S^2$ depends on the kurtosis.",
                r"Stabilise the variance first, then build the interval.",
                r"Rare counts are Poisson, and a pointwise limit can fail uniformly.",
            ],
            narration=(
                "Here is what to keep. "
                "The skewness of the mean is gamma over root n, so a heavy-tailed population needs a far larger "
                "sample than the rule of thirty suggests, and its intervals miss on one side. "
                "Dependence multiplies the variance of the mean by about one plus rho, over one minus rho, and batch "
                "means repair the standard error. "
                "With several means, the delta method needs the gradient and the full covariance matrix, and the "
                "variance of S² depends on the kurtosis, however large n is. "
                "When the variance depends on the parameter, stabilise it first, then build the interval. "
                "And rare counts are Poisson, not normal: a limit that holds at each fixed p can still fail "
                "uniformly. "
                "The next chapter uses these tools to ask which statistic to use as a guess at all."
            ),
            stepping_up=(
                r"The postgraduate lecture gives the rate behind the skewness rule, the Berry-Esseen bound, and the "
                r"Lindeberg-Feller theorem for sums of unlike terms."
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
                  r"Convergence in probability and in distribution; the weak law by Chebyshev; the central limit "
                  r"theorem by moment generating functions; why $\sqrt n$; Slutsky's theorem; the delta method; "
                  r"the Cauchy failure.")
        pg = card("Postgraduate lecture", th.tier_color("postgrad"),
                  r"Four modes of convergence; the strong law; the Lindeberg-Feller theorem; continuous mapping; "
                  r"the delta method when $g'(\theta) = 0$; the Berry-Esseen rate; stable limits.")
        me = card("In this lecture", self.color,
                  r"Using the results: how large $n$ must be; dependent data; the delta method with several "
                  r"means; variance-stabilising transformations; rare events and intervals that fail at the edges.",
                  filled=True)
        tallest = max(c[1].height for c in (ug, pg, me)) + 0.6
        for c in (ug, pg, me):
            c[0].stretch_to_fit_height(tallest)
            c[1].align_to(c[0], UP).shift(DOWN * 0.3)
        row = VGroup(ug, pg, me).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        self.place(row)
        with self.narrate(
            "Here is where this lecture sits. "
            "The undergraduate lecture defines the two kinds of convergence, proves the weak law with "
            "Chebyshev's inequality, and proves the central limit theorem with moment generating functions. "
            "It then adds Slutsky's theorem, the delta method, and the Cauchy distribution, where averaging fails. "
            "The postgraduate lecture covers the theory: four modes of convergence, the strong law, the "
            "Lindeberg-Feller theorem, and the Berry-Esseen rate. "
            "This lecture is all fresh material. "
            "It is about using those results on real data, and spotting when they let you down. "
            "If the central limit theorem, Slutsky's theorem, or the delta method are unfamiliar, watch those "
            "slides of the undergraduate lecture first, and come back. "
            "The next two slides rebuild the bare minimum."
        ) as t:
            t.wait_until("The undergraduate lecture defines")
            self.play(FadeIn(ug, shift=UP * 0.1), run_time=0.8)
            t.wait_until("The postgraduate lecture covers")
            self.play(FadeIn(pg, shift=UP * 0.1), run_time=0.8)
            t.wait_until("This lecture is all")
            self.play(FadeIn(me, shift=UP * 0.1), run_time=0.8)

    def two_facts(self):
        self.slide("two-facts", "Averages settle, and turn normal", book_section="s-the-central-limit-theorem")
        panels = []
        for n, head in [(1, "one order"), (4, "mean of 4 orders"), (30, "mean of 30 orders")]:
            xs, ps = mean_pmf(n)
            w = 0.4 if n == 1 else 1 / n
            h = ps / w
            sd = np.sqrt(RET_VAR / n)
            ymax = 1.15 * max(h.max(), 1 / (sd * np.sqrt(2 * np.pi)))
            ax = kit.axes([0, 3, 0.5], [0, ymax, ymax], width=3.7, height=2.6, show_y_axis=False,
                          x_numbers=[0, 1, 2, 3])
            unit = ax.c2p(1, 0)[0] - ax.c2p(0, 0)[0]
            bars = VGroup()
            for x, hh in zip(xs, h):
                if hh < 1e-3 or x > 3:
                    continue
                top = ax.c2p(x, hh)[1] - ax.c2p(x, 0)[1]
                r = Rectangle(width=w * unit * (0.85 if n == 1 else 1.0), height=top, fill_color=self.color,
                              fill_opacity=0.35, stroke_color=self.color, stroke_width=1.2 if n < 30 else 0.6)
                r.move_to([ax.c2p(x, 0)[0], ax.c2p(x, 0)[1] + top / 2, 0])
                bars.add(r)
            curve = VMobject()
            if n > 1:
                lo, hi = max(0.0, RET_MU - 4 * sd), min(3.0, RET_MU + 4 * sd)
                curve = ax.plot(lambda v, sd=sd: stats.norm.pdf(v, RET_MU, sd), x_range=[lo, hi, (hi - lo) / 200],
                                color=th.ORANGE, stroke_width=3)
            mu_l = kit.vline(ax, RET_MU, ymax * 0.97, color=th.INK_3)
            tag = kit.label(head, size=th.SIZE_LABEL, color=th.INK_2).next_to(ax, UP, buff=0.25)
            panels.append(VGroup(ax, bars, curve, mu_l, tag))
        row = VGroup(*panels).arrange(RIGHT, buff=0.55, aligned_edge=DOWN)
        leg = kit.legend([(r"\text{exact distribution}", self.color), (r"\text{normal curve}", th.ORANGE)])
        col = VGroup(row, leg).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "Start with a fresh example. "
            "An online shop counts the items returned from each order. "
            "Six orders in ten return nothing. "
            "A few return several items, so the population is skewed to the right. "
            "Its mean is 0.6 items. "
            "Here is the distribution for a single order. "
            "Average four orders, and the distribution of the mean is narrower and less lopsided. "
            "Average thirty orders, and it gathers tightly around the mean and follows the normal curve. "
            "Those are the chapter's two facts. "
            "The mean settles on μ: that is the law of large numbers. "
            "Its remaining spread takes the normal shape: that is the central limit theorem."
        ) as t:
            for p in panels:
                self.play(Create(p[0]), FadeIn(p[4]), run_time=0.5)
            t.wait_until("Here is the distribution for")
            self.play(FadeIn(panels[0][1]), Create(panels[0][3]), run_time=0.9)
            t.wait_until("Average four orders")
            self.play(FadeIn(panels[1][1]), Create(panels[1][3]), Create(panels[1][2]), FadeIn(leg), run_time=1.0)
            t.wait_until("Average thirty orders")
            self.play(FadeIn(panels[2][1]), Create(panels[2][3]), Create(panels[2][2]), run_time=1.0)

    def working_recipe(self):
        self.slide("working-recipe", "Three results this lecture leans on",
                   book_section="s-slutsky-s-theorem-and-replacing-sigma-by-s")
        items = [
            (r"\frac{\sqrt n\,(\bar X - \mu)}{S} \xrightarrow{d} N(0, 1)",
             "central limit theorem, with S for σ by Slutsky's theorem"),
            (r"\sqrt n\,\big(g(\bar X) - g(\mu)\big) \xrightarrow{d} N\big(0,\ g'(\mu)^2\sigma^2\big)",
             "delta method, for g differentiable with g′(μ) ≠ 0"),
            (r"\text{estimate} \pm 1.96 \times \widehat{\operatorname{SE}}",
             "the large-sample 95% interval"),
        ]
        rows = VGroup()
        for tex, cap in items:
            f = kit.formula(tex, size=th.SIZE_MATH_SMALL)
            c = kit.label(cap, size=th.SIZE_LABEL, color=th.INK_3)
            rows.add(VGroup(f, c).arrange(DOWN, buff=0.18, aligned_edge=LEFT))
        rows.arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        foot = kit.prose(r"\textit{Unfamiliar? The undergraduate lecture builds each one, on its slides about the "
                         r"central limit theorem, Slutsky's theorem, and the delta method.}", size=th.SIZE_SMALL,
                         color=th.INK_3, width=11.0)
        col = VGroup(rows, foot).arrange(DOWN, buff=0.55, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Three results carry the rest of the lecture. "
            "First, the standardised mean, with the sample standard deviation S in place of σ, is approximately "
            "standard normal. "
            "That is the central limit theorem combined with Slutsky's theorem. "
            "Second, a smooth function of the mean is approximately normal too, with its variance multiplied by "
            "the squared slope of the function. "
            "That is the delta method. "
            "Together they give the large-sample interval: an estimate, plus or minus 1.96 standard errors. "
            "If these are unfamiliar, the undergraduate lecture builds each one on its own slide. "
            "Every theme that follows asks the same question. "
            "When can you trust this recipe, and what do you do when you cannot?"
        ) as t:
            self.play(FadeIn(rows[0], shift=RIGHT * 0.15), run_time=0.8)
            t.wait_until("Second, a smooth")
            self.play(FadeIn(rows[1], shift=RIGHT * 0.15), run_time=0.8)
            t.wait_until("Together they give")
            self.play(FadeIn(rows[2], shift=RIGHT * 0.15), run_time=0.8)
            t.wait_until("If these are unfamiliar")
            self.play(FadeIn(foot), run_time=0.7)

    def plan(self):
        self.slide("plan", "Five ways to stress the recipe", book_section="s-what-you-already-know")
        rows = kit.bullets(
            [
                r"How large must $n$ be? The skewness of the population sets the answer.",
                r"What happens when the observations are dependent?",
                r"The delta method with several means, and the large-sample variance of $S^2$.",
                r"Transformations that make the variance stop depending on the parameter.",
                r"Rare events, and intervals that fail at the edge of the parameter space.",
            ],
            size=th.SIZE_BODY, width=11.5, marker_color=self.color,
        )
        self.place(rows)
        with self.narrate(
            "Five themes organise the lecture. "
            "First, how large must n be, and why does the answer depend on the skewness of the population? "
            "Second, what happens when the observations are not independent? "
            "Third, the delta method with several means at once, and what it says about the sample variance. "
            "Fourth, transformations that stop the variance depending on the parameter you are estimating. "
            "Fifth, rare events, where the normal approximation fails and an interval can fail with it."
        ) as t:
            for row, frag in zip(rows, ["First, how", "Second, what", "Third, the", "Fourth, trans", "Fifth, rare"]):
                t.wait_until(frag)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.6)

    # Theme 1: how large is large -------------------------------------------------

    def claim_sizes(self):
        self.slide("claim-sizes", "A skewed population: insurance claims",
                   book_section="s-how-fast-the-normal-approximation-arrives")
        ax = kit.axes([0, 20, 2], [0, 0.5, 0.1], width=7.2, height=3.6, show_y_axis=False,
                      x_numbers=[0, 4, 8, 12, 16, 20], x_label=r"x \text{ (thousand rupees)}")
        sample = np.random.default_rng(1250).gamma(CL_K, CL_SCALE, 30)
        side = VGroup(
            kit.prose(r"Gamma, shape $\tfrac12$, scale $6$.", size=th.SIZE_SMALL, width=4.4),
            kit.prose(rf"Mean $\mu = {CL_MU:.0f}$, sd $\sigma = {CL_SD:.2f}$.", size=th.SIZE_SMALL, width=4.4),
            kit.prose(rf"Skewness $\gamma = \mathbb E[(X-\mu)^3]/\sigma^3 = {CL_GAMMA:.2f}$.", size=th.SIZE_SMALL,
                      width=4.4),
            kit.prose(rf"A sample of $n = 30$: $\bar x = {sample.mean():.2f}$, $s = {sample.std(ddof=1):.2f}$.",
                      size=th.SIZE_SMALL, width=4.4, color=th.INK_3),
        ).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        x0 = 0.2144
        pdf = kit.density(ax, lambda v: stats.gamma.pdf(v, CL_K, scale=CL_SCALE), x_range=[x0, 20], color=self.color)
        dots = kit.dots_on_axis(ax, sample, color=th.INK, radius=0.07)
        mu_l = kit.vline(ax, CL_MU, 0.45, color=th.INK_3)
        mu_t = kit.math_label(r"\mu = 3", color=th.INK_3).next_to(ax.c2p(CL_MU, 0.45), UR, buff=0.06)
        with self.narrate(
            "Here is the first running example. "
            "An insurer's claim amounts, in thousands of rupees, follow a gamma distribution with shape one half. "
            "Most claims are small, and a few are very large. "
            "The mean claim is 3 thousand rupees. "
            "The standard deviation is larger than the mean, about 4.2. "
            "The skewness, gamma, is the standardised third moment, and here it is about 2.8. "
            "An analyst takes a sample of 30 claims, and reports x̄ plus or minus a t multiple of s over root n. "
            "Is thirty claims a large sample?"
        ) as t:
            self.play(Create(ax), run_time=0.8)
            t.wait_until("An insurer's")
            self.play(Create(pdf.curve), FadeIn(pdf.area), FadeIn(side[0]), run_time=1.2)
            t.wait_until("The mean claim")
            self.play(Create(mu_l), FadeIn(mu_t), FadeIn(side[1]), run_time=0.8)
            t.wait_until("The skewness, gamma")
            self.play(FadeIn(side[2]), run_time=0.7)
            t.wait_until("An analyst takes")
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in dots], lag_ratio=0.06), FadeIn(side[3]),
                      run_time=1.6)

    def skew_of_mean(self):
        self.slide("skew-of-mean", "Skewness shrinks like one over root n",
                   book_section="s-how-fast-the-normal-approximation-arrives")
        d = kit.Derivation([
            r"\mathbb E\Big[\Big(\textstyle\sum_{i=1}^n Y_i\Big)^3\Big] &= \textstyle\sum_{i=1}^n \mathbb E[Y_i^3] "
            r"= n\mu_3, \qquad Y_i = X_i - \mu",
            r"\operatorname{skew}(\bar X) &= \frac{n\mu_3}{(\sigma\sqrt n)^3} = \frac{\gamma}{\sqrt n}",
            r"\operatorname{skew}(\bar X) \le s_0 \;&\Longleftrightarrow\; n \ge (\gamma/s_0)^2",
        ])
        note = kit.prose(r"Cross terms such as $\mathbb E[Y_1^2 Y_2]$ vanish: independence and $\mathbb E[Y_i] = 0$.",
                         size=th.SIZE_SMALL, color=th.INK_3, width=None)
        ex = kit.prose(rf"Claims: $\gamma = {CL_GAMMA:.2f}$, so $n = 30$ leaves skewness ${CL_GAMMA / np.sqrt(30):.2f}$, "
                       rf"and $s_0 = 0.2$ needs $n = {(CL_GAMMA / 0.2) ** 2:.0f}$.", size=th.SIZE_SMALL, width=None)
        col = VGroup(d, note, ex).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Skewness tells you how large is large. "
            "Centre each observation, writing Y for X minus μ. "
            "Expand the cube of the sum. "
            "Every cross term contains some Y to the first power, and independence with mean zero sends it to zero. "
            "Only the pure cubes survive, so the third moment of the sum is n times μ₃. "
            "Divide by the cube of the sum's standard deviation. "
            "The skewness of the mean is gamma over root n. "
            "It shrinks, but slowly. "
            "To push it below a target, s nought, you need n at least gamma over s nought, squared. "
            "For the claims, thirty observations still leave a skewness of about 0.52. "
            "To bring it down to 0.2, you need about 200 claims."
        ) as t:
            t.wait_until("Expand the cube")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("Every cross term")
            self.play(FadeIn(note), run_time=0.7)
            t.wait_until("Divide by the cube")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("To push it below")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("For the claims")
            self.play(FadeIn(ex), run_time=0.8)

    def how_large_table(self):
        self.slide("how-large-table", "The rule of thirty hides a scale",
                   book_section="s-how-fast-the-normal-approximation-arrives")
        rows = []
        for name, g in SKEW_ROWS:
            need = "any" if g == 0 else f"${int(np.ceil((g / 0.2) ** 2 - 1e-9))}$"
            rows.append([name, f"${g:.2f}$", f"${g / np.sqrt(30):.2f}$", need])
        tab = kit.table(rows, header=["population", r"$\gamma$", r"skewness of $\bar X$, $n = 30$",
                                      r"$n$ for skewness $0.2$"], align=["l", "r", "r", "r"], size=th.SIZE_SMALL,
                        highlight_rows=[2])
        tab.bands.set_opacity(0)
        foot = kit.prose(r"$n \ge (\gamma/0.2)^2$, rounded up.", size=th.SIZE_LABEL, color=th.INK_3, width=None)
        col = VGroup(tab, foot).arrange(DOWN, buff=0.45, aligned_edge=RIGHT)
        self.place(col)
        with self.narrate(
            "Here is the same calculation for five populations. "
            "A symmetric population has no skewness, and its mean is close to normal almost at once. "
            "A Poisson count with mean 2 is mildly skewed, and 13 observations are enough. "
            "The claims need about 200. "
            "A yes or no outcome with a rare yes is worse. "
            "With a success probability of 0.05, you need over 400 trials. "
            "A Pareto population with shape 4 needs about twelve hundred and fifty. "
            "So the rule of thirty is not a law. "
            "It is roughly right for mild skewness, and far too small for heavy right tails."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(foot), run_time=0.8)
            for r, frag in zip(tab.cells[1:], ["A symmetric", "A Poisson", "The claims need", "With a success",
                                               "A Pareto"]):
                t.wait_until(frag)
                if frag == "The claims need":
                    self.play(FadeIn(VGroup(*r)), tab.bands.animate.set_opacity(1), run_time=0.6)
                else:
                    self.play(FadeIn(VGroup(*r)), run_time=0.6)

    def claims_at_30(self):
        self.slide("claims-at-30", "Thirty claims: lopsided tails",
                   book_section="s-how-fast-the-normal-approximation-arrives")
        xr = [-3.5, 4.5]
        ax = kit.axes([-3.5, 4.5, 1], [0, 0.5, 0.1], width=9.0, height=3.8, show_y_axis=False,
                      x_numbers=[-3, -2, -1, 0, 1, 2, 3, 4], x_label=r"\sqrt n(\bar X - \mu)/\sigma")
        self.place(ax, "top")
        ax.shift(DOWN * 0.3)
        s = CL_SE30

        def f(z):
            return s * _G30.pdf(CL_MU + z * s)

        lo = -3.5
        exact = ax.plot(f, x_range=[lo, 4.5, 0.01], color=self.color, stroke_width=th.STROKE_CURVE)
        normal = ax.plot(lambda z: stats.norm.pdf(z), x_range=[-3.5, 4.5, 0.02], color=th.INK_4, stroke_width=3)
        lt = kit.tail(ax, exact, lo, -Z95, color=th.BAD, opacity=0.5)
        rt = kit.tail(ax, exact, Z95, 4.5, color=th.ORANGE, opacity=0.5)
        cuts = VGroup(kit.vline(ax, -Z95, 0.3), kit.vline(ax, Z95, 0.3))
        lt_t = kit.prose(rf"${100 * CLAIM_TAILS[0]:.1f}\%$", size=th.SIZE_SMALL, color=th.BAD, width=None)
        lt_t.next_to(ax.c2p(-Z95, 0.12), LEFT, buff=0.35)
        rt_t = kit.prose(rf"${100 * CLAIM_TAILS[1]:.1f}\%$", size=th.SIZE_SMALL, color=th.ORANGE, width=None)
        rt_t.next_to(ax.c2p(Z95, 0.12), RIGHT, buff=0.55)
        leg = kit.legend([(r"\text{exact, 30 claims}", self.color), (r"\phi, \text{ normal}", th.INK_4)])
        leg.next_to(ax.c2p(2.2, 0.48), RIGHT, buff=0)
        foot = kit.prose(r"Normal: $2.5\%$ in each tail.", size=th.SIZE_LABEL, color=th.INK_3, width=None)
        foot.next_to(ax, DOWN, buff=0.25).align_to(ax, LEFT)
        with self.narrate(
            "Here is the exact distribution of the standardised mean of thirty claims, against the normal curve. "
            "The peak sits left of zero, and the right tail is long. "
            "Mark the usual cut-offs at plus and minus 1.96. "
            "The left tail beyond the lower cut-off holds only about 1 per cent. "
            "The right tail holds about 3.7 per cent. "
            "So even with σ known, the interval would miss unevenly, and too often on one side. "
            "With σ replaced by s, the imbalance gets worse, for a reason you will see in two slides."
        ) as t:
            self.play(Create(ax), FadeIn(foot), run_time=0.8)
            self.play(Create(normal), Create(exact), FadeIn(leg), run_time=1.4)
            t.wait_until("Mark the usual")
            self.play(Create(cuts), run_time=0.6)
            t.wait_until("The left tail")
            self.play(FadeIn(lt), FadeIn(lt_t), run_time=0.7)
            t.wait_until("The right tail")
            self.play(FadeIn(rt), FadeIn(rt_t), run_time=0.7)

    def coverage_by_n(self):
        self.slide("coverage-by-n", "The t-interval misses low, for a long time",
                   book_section="s-how-fast-the-normal-approximation-arrives")
        cov = claim_coverage()
        ax = kit.axes([0, 5.6, 1], [0, 0.15, 0.05], width=8.2, height=3.9, x_label=r"n")
        y_ticks(ax, [0, 0.05, 0.10, 0.15], decimals=2, label=r"\text{share of intervals missing}")
        labs = VGroup(*[kit.math_label(str(n), size=th.SIZE_LABEL - 2).next_to(ax.c2p(i + 1, 0), DOWN, buff=0.16)
                        for i, n in enumerate(COVER_NS)])
        ax.add(labs)
        unit = ax.c2p(1, 0)[0] - ax.c2p(0, 0)[0]
        below, above, tops = VGroup(), VGroup(), VGroup()
        for i, n in enumerate(COVER_NS):
            c, b, a = cov[n]
            h1 = ax.c2p(0, b)[1] - ax.c2p(0, 0)[1]
            h2 = ax.c2p(0, a)[1] - ax.c2p(0, 0)[1]
            base = ax.c2p(i + 1, 0)
            r1 = Rectangle(width=0.55 * unit, height=max(h1, 1e-3), fill_color=th.BAD, fill_opacity=0.6,
                           stroke_width=0).move_to(base + UP * h1 / 2)
            r2 = Rectangle(width=0.55 * unit, height=max(h2, 1e-3), fill_color=th.ORANGE, fill_opacity=0.7,
                           stroke_width=0).move_to(base + UP * (h1 + h2 / 2))
            below.add(r1)
            above.add(r2)
            tops.add(kit.math_label(f"{c:.3f}", size=th.SIZE_LABEL - 2, color=th.INK_2)
                     .next_to(base + UP * (h1 + h2), UP, buff=0.1))
        nominal = DashedLine(ax.c2p(0, 0.05), ax.c2p(5.6, 0.05), color=th.INK_3, stroke_width=2)
        nom_t = kit.label("nominal 5%", size=th.SIZE_LABEL - 2, color=th.INK_3).next_to(ax.c2p(0, 0.05), UP,
                                                                                        buff=0.08)
        nom_t.align_to(ax.c2p(0, 0), LEFT).shift(RIGHT * 0.2)
        leg = VGroup(
            VGroup(Square(0.22, fill_color=th.BAD, fill_opacity=0.6, stroke_width=0),
                   kit.label("interval wholly below μ", size=th.SIZE_LABEL, color=th.INK_2)).arrange(RIGHT, buff=0.15),
            VGroup(Square(0.22, fill_color=th.ORANGE, fill_opacity=0.7, stroke_width=0),
                   kit.label("interval wholly above μ", size=th.SIZE_LABEL, color=th.INK_2)).arrange(RIGHT, buff=0.15),
            VGroup(DashedLine(ORIGIN, RIGHT * 0.4, color=th.INK_3, stroke_width=2),
                   kit.label("nominal 5%", size=th.SIZE_LABEL, color=th.INK_2)).arrange(RIGHT, buff=0.15),
            kit.label("numbers on top: coverage", size=th.SIZE_LABEL, color=th.INK_3),
        ).arrange(DOWN, buff=0.22, aligned_edge=LEFT)
        group = VGroup(VGroup(ax, below, above, tops, nominal), leg).arrange(RIGHT, buff=0.6)
        self.place(group)
        with self.narrate(
            "Simulate it. "
            "For each sample size, draw twenty thousand samples of claims, and build the usual 95 per cent "
            "t-interval from each one. "
            "Red counts the intervals that lie wholly below the true mean. "
            "Orange counts those wholly above it. "
            "The first bar is for samples of ten. "
            "Their intervals cover the true mean only 86 per cent of the time. "
            "Samples of thirty reach about 91 per cent. "
            "It takes about 300 claims to come within a point of the target. "
            "And nearly every miss is red: the interval lies too low."
        ) as t:
            self.play(Create(ax), FadeIn(leg), Create(nominal), run_time=1.0)
            t.wait_until("Red counts")
            self.play(LaggedStart(*[GrowFromEdge(r, DOWN) for r in below], lag_ratio=0.15), run_time=1.2)
            t.wait_until("Orange counts")
            self.play(LaggedStart(*[GrowFromEdge(r, DOWN) for r in above], lag_ratio=0.15), run_time=1.0)
            t.wait_until("The first bar")
            self.play(FadeIn(tops[0]), run_time=0.5)
            t.wait_until("Samples of thirty")
            self.play(FadeIn(tops[1]), run_time=0.5)
            t.wait_until("It takes about")
            self.play(FadeIn(tops[2:]), run_time=0.7)

    def lopsided_misses(self):
        self.slide("lopsided-misses", "Small means come with small spreads",
                   book_section="s-how-fast-the-normal-approximation-arrives")
        xb, s = claim_scatter()
        tq = stats.t.ppf(0.975, 29)
        miss = xb + tq * s / np.sqrt(30) < CL_MU
        ax = kit.axes([1, 7, 1], [0, 12, 2], width=6.4, height=4.1, x_numbers=[1, 2, 3, 4, 5, 6, 7],
                      y_numbers=[0, 4, 8, 12], x_label=r"\bar x", y_label=r"s")
        side = VGroup(
            kit.prose(r"$300$ samples of $30$ claims.", size=th.SIZE_SMALL, width=4.6),
            kit.prose(rf"Correlation of $\bar x$ and $s$: ${np.corrcoef(xb, s)[0, 1]:.2f}$.", size=th.SIZE_SMALL,
                      width=4.6),
            kit.prose(r"Below the dashed line, $\bar x + t_{29,0.025}\, s/\sqrt{30} < \mu$: the whole interval "
                      r"lies below $\mu$.", size=th.SIZE_SMALL, width=4.6, color=th.INK_3),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.7)
        self.place(group)
        hit = kit.scatter(ax, xb[~miss], s[~miss], color=self.color, radius=0.045, opacity=0.6)
        bad = kit.scatter(ax, xb[miss], s[miss], color=th.BAD, radius=0.06, opacity=0.95)
        mu_l = kit.vline(ax, CL_MU, 12, color=th.INK_3)
        mu_t = kit.math_label(r"\mu", color=th.INK_3).next_to(ax.c2p(CL_MU, 12), UP, buff=0.08)
        # The boundary s = (mu - x-bar) sqrt(30) / t, from x-bar = 1 up to mu.
        s_at1 = (CL_MU - 1) * np.sqrt(30) / tq
        bound = DashedLine(ax.c2p(1, min(s_at1, 12)), ax.c2p(CL_MU, 0), color=th.BAD, stroke_width=2.5)
        with self.narrate(
            "Why do the misses fall on one side? "
            "Each dot is one sample of thirty claims: its mean across, its standard deviation up. "
            "The two move together, with a correlation of about 0.8. "
            "A sample that happens to miss the rare large claims has a low mean, and a low standard deviation as "
            "well. "
            "So its interval is centred too low and is too narrow at the same time. "
            "The dashed line marks where an interval's upper end meets the true mean. "
            "Samples below it, in red, give intervals wholly below μ. "
            "For a right-skewed population, that is where almost every miss comes from."
        ) as t:
            self.play(Create(ax), run_time=0.8)
            t.wait_until("Each dot is")
            self.play(LaggedStart(*[FadeIn(d) for d in [*hit, *bad]], lag_ratio=0.004), FadeIn(side[0]),
                      run_time=1.6)
            t.wait_until("The two move")
            self.play(FadeIn(side[1]), run_time=0.6)
            t.wait_until("The dashed line")
            self.play(Create(mu_l), FadeIn(mu_t), Create(bound), run_time=1.0)
            t.wait_until("Samples below it")
            self.play(Indicate(bad, color=th.BAD, scale_factor=1.3), FadeIn(side[2]), run_time=1.0)

    def when_n_is_small(self):
        self.slide("when-n-is-small", "When n is not large enough",
                   book_section="s-how-fast-the-normal-approximation-arrives")
        rows = kit.bullets([
            r"Estimate the skewness of the data, and check $\hat\gamma/\sqrt n$ before you trust $\pm 1.96$.",
            r"Expect one-sided errors: with right skew, intervals tend to lie too low.",
            r"Work on a scale where the statistic is closer to normal, as in the fourth theme.",
            r"Or resample: \textit{Resampling and rank methods} replaces the normal shape by a bootstrap one.",
        ], size=th.SIZE_BODY, width=11.5, marker_color=self.color)
        self.place(rows)
        with self.narrate(
            "So what do you do with thirty claims? "
            "First, estimate the skewness from the data, and divide by root n, before you trust plus or minus "
            "1.96. "
            "Second, expect the error to be one-sided: with right skew, intervals tend to lie too low, so the "
            "truth is more likely above your interval than below it. "
            "Third, if the question allows it, work on a scale where the statistic is closer to normal, as the "
            "fourth theme shows. "
            "Fourth, resample. "
            "The chapter on resampling and rank methods replaces the normal shape with one built from the data "
            "themselves. "
            "None of these four steps is exotic. "
            "Each one starts from the same habit: ask how far from normal the average still is, before you "
            "quote an interval. "
            "For the claims, the estimate would be near 2.8, and 2.8 over root 30 is about 0.52. "
            "That is far above 0.2, so the check would flag the interval before you quote it. "
            "Treat a small estimate from a small sample with care, because the skewness estimate is itself noisy "
            "when the tails are heavy. "
            "A large sample is a promise about the limit, not a guarantee about the sample in front of you."
        ) as t:
            for row, frag in zip(rows, ["First, estimate", "Second, expect", "Third, if", "Fourth, resample"]):
                t.wait_until(frag)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.6)

    # Theme 2: dependence ----------------------------------------------------------

    def _series_axes(self, width=10.6, height=1.9, numbers=True):
        return kit.axes([0, 240, 24], [15, 25, 5], width=width, height=height,
                        x_numbers=[0, 48, 96, 144, 192, 240] if numbers else None, y_numbers=[15, 20, 25])

    def sensor_series(self):
        self.slide("sensor-series", "Same spread, different memory",
                   book_section="s-three-ways-the-large-sample-story-breaks")
        top = self._series_axes(numbers=False)
        bot = self._series_axes()
        tl = kit.label("independent readings", size=th.SIZE_LABEL, color=th.INK_2)
        bl = kit.label("each reading pulled towards the last: ρ = 0.7", size=th.SIZE_LABEL, color=th.INK_2)
        xl = kit.math_label(r"\text{hour}", color=th.INK_3)
        col = VGroup(tl, top, bl, bot, xl).arrange(DOWN, buff=0.18, aligned_edge=LEFT)
        xl.align_to(bot, RIGHT)
        self.place(col)
        hours = np.arange(N_S) + 0.5
        l1 = polyline(top, hours, SENSOR_IND, th.ORANGE, stroke=2.2)
        l2 = polyline(bot, hours, SENSOR, self.color, stroke=2.2)
        m1 = DashedLine(top.c2p(0, S_MU), top.c2p(240, S_MU), color=th.INK_3, stroke_width=1.5)
        m2 = DashedLine(bot.c2p(0, S_MU), bot.c2p(240, S_MU), color=th.INK_3, stroke_width=1.5)
        with self.narrate(
            "The second theme drops independence. "
            "A greenhouse sensor records the temperature every hour for ten days. "
            "Both series here have mean 20 degrees and the same spread. "
            "The top one is independent from hour to hour. "
            "The bottom one has memory: each reading is pulled towards the one before. "
            "Its lag-one correlation, rho, is 0.7. "
            "This is the autoregressive model from the chapter Data in time. "
            "The law of large numbers still holds for the bottom series. "
            "But it wanders in long swings, and its 240 readings carry far less information than 240 independent "
            "ones would."
        ) as t:
            self.play(Create(top), Create(bot), FadeIn(xl), run_time=0.8)
            t.wait_until("Both series")
            self.play(Create(m1), Create(m2), run_time=0.6)
            t.wait_until("The top one")
            self.play(FadeIn(tl), Create(l1), run_time=1.6)
            t.wait_until("The bottom one")
            self.play(FadeIn(bl), Create(l2), run_time=1.6)

    def sum_of_covariances(self):
        self.slide("sum-of-covariances", "The variance of a sum counts every pair",
                   book_section="s-three-ways-the-large-sample-story-breaks")
        d = kit.Derivation([
            r"\operatorname{Var}\Big(\textstyle\sum_{t=1}^n X_t\Big) &= \textstyle\sum_{s=1}^n\sum_{t=1}^n "
            r"\operatorname{Cov}(X_s, X_t)",
            r"&= \sigma^2\Big[n + 2\textstyle\sum_{k=1}^{n-1}(n-k)\rho^k\Big]",
            r"&\approx n\sigma^2\,\frac{1+\rho}{1-\rho}",
        ])
        notes = kit.bullets([
            r"Readings $k$ hours apart: $\operatorname{Cov}(X_t, X_{t+k}) = \sigma^2\rho^k$.",
            rf"$\rho = 0.7$: the factor is ${FACTOR:.2f}$; at $n = 240$ it is exactly ${FACTOR_N:.2f}$.",
        ], size=th.SIZE_SMALL, width=10.5, marker_color=self.color)
        col = VGroup(d, notes).arrange(DOWN, buff=0.55, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Where does the information go? "
            "The variance of a sum is the sum of every covariance in an n by n table. "
            "With independence only the diagonal survives, which gives n σ². "
            "In the autoregressive series, readings k hours apart have covariance σ² times rho to the power k. "
            "Each lag k appears n minus k times, above and below the diagonal. "
            "For a long series the bracket settles on a simple factor: one plus rho, over one minus rho. "
            "With rho at 0.7, the factor is about 5.7. "
            "So the true variance of x̄ is nearly six times what σ² over n claims."
        ) as t:
            t.wait_until("The variance of a sum")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("In the autoregressive")
            self.play(FadeIn(notes[0], shift=RIGHT * 0.15), run_time=0.7)
            t.wait_until("Each lag k")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("For a long series")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("With rho at")
            self.play(FadeIn(notes[1], shift=RIGHT * 0.15), run_time=0.7)

    def inflation_factor(self):
        self.slide("inflation-factor", "Memory shrinks the effective sample size",
                   book_section="s-three-ways-the-large-sample-story-breaks")
        ax = kit.axes([-0.6, 0.9, 0.3], [0, 20, 5], width=6.6, height=4.0,
                      x_numbers=[-0.6, -0.3, 0, 0.3, 0.6, 0.9], decimals=1, x_label=r"\rho")
        left_edge(ax, [0, 5, 10, 15, 20], label=r"(1+\rho)/(1-\rho)")
        side = VGroup(
            kit.formula(r"n_{\text{eff}} = n\,\frac{1-\rho}{1+\rho}", size=th.SIZE_MATH_SMALL),
            kit.prose(rf"Sensor, $\rho = 0.7$: factor ${FACTOR:.2f}$, so $240$ readings are worth about "
                      rf"${N_EFF:.0f}$ independent ones.", size=th.SIZE_SMALL, width=4.6),
            kit.prose(r"$\rho = -0.5$: factor $\tfrac13$. The mean is more precise than independence suggests.",
                      size=th.SIZE_SMALL, width=4.6, color=th.INK_3),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.7)
        self.place(group)
        curve = ax.plot(lambda r: (1 + r) / (1 - r), x_range=[-0.6, 0.9, 0.005], color=self.color,
                        stroke_width=th.STROKE_CURVE)
        one = DashedLine(ax.c2p(-0.6, 1), ax.c2p(0.9, 1), color=th.INK_4, stroke_width=1.5)
        p1 = Dot(ax.c2p(0.7, FACTOR), radius=0.08, color=th.ORANGE)
        p1t = kit.math_label(r"5.67", color=th.ORANGE).next_to(p1, LEFT, buff=0.15)
        p2 = Dot(ax.c2p(-0.5, 1 / 3), radius=0.08, color=th.TEAL)
        p2t = kit.math_label(r"\tfrac13", color=th.TEAL).next_to(p2, UP, buff=0.15)
        with self.narrate(
            "Here is the factor against rho. "
            "It is one at zero, grows slowly at first, and explodes as rho approaches one. "
            "Dividing n by the factor gives an effective sample size. "
            "For the sensor, the factor is 5.67. "
            "So the 240 hourly readings are worth about 42 independent ones. "
            "Negative correlation works the other way. "
            "At rho equal to minus 0.5, the factor is one third. "
            "Then the mean is more precise than the independent formula suggests."
        ) as t:
            self.play(Create(ax), Create(one), run_time=0.8)
            t.wait_until("It is one at zero")
            self.play(Create(curve), run_time=1.6)
            t.wait_until("Dividing n")
            self.play(FadeIn(side[0]), run_time=0.7)
            t.wait_until("For the sensor")
            self.play(FadeIn(p1, scale=0.5), FadeIn(p1t), run_time=0.6)
            t.wait_until("So the 240")
            self.play(FadeIn(side[1]), run_time=0.7)
            t.wait_until("At rho equal")
            self.play(FadeIn(p2, scale=0.5), FadeIn(p2t), FadeIn(side[2]), run_time=0.8)

    def naive_coverage(self):
        self.slide("naive-coverage", "Ignore the memory and the interval shrinks",
                   book_section="s-three-ways-the-large-sample-story-breaks")
        study = ar_study()
        ax = kit.axes([-0.5, 0.9, 0.1], [0.2, 1.0, 0.2], width=7.2, height=4.0,
                      x_numbers=[-0.4, -0.2, 0, 0.2, 0.4, 0.6, 0.8], decimals=1, x_label=r"\rho")
        left_edge(ax, [0.2, 0.4, 0.6, 0.8, 1.0], decimals=1, label=r"\text{coverage}")
        f = kit.formula(r"2\,\Phi\!\Big(1.96\Big/\sqrt{\tfrac{1+\rho}{1-\rho}}\Big) - 1", size=th.SIZE_MATH_SMALL)
        notes = VGroup(
            kit.prose(r"Interval $\bar x \pm 1.96\, s/\sqrt n$, nominal $95\%$.", size=th.SIZE_SMALL, width=4.2),
            kit.prose(rf"At $\rho = 0.7$: ${naive_cover(RHO):.3f}$ in theory; ${study['naive'][1]:.3f}$ in "
                      rf"$20{{,}}000$ simulated sensor series.", size=th.SIZE_SMALL, width=4.2),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        side = VGroup(f, notes).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        curve = ax.plot(naive_cover, x_range=[-0.5, 0.9, 0.005], color=self.color, stroke_width=th.STROKE_CURVE)
        target = DashedLine(ax.c2p(-0.5, 0.95), ax.c2p(0.9, 0.95), color=th.INK_4, stroke_width=1.5)
        sim = Dot(ax.c2p(RHO, study["naive"][1]), radius=0.1, color=th.ORANGE)
        sim_t = kit.math_label(r"\text{simulated}", color=th.ORANGE).next_to(sim, LEFT, buff=0.2)
        with self.narrate(
            "Suppose you ignore the memory, and report x̄ plus or minus 1.96 s over root n. "
            "The interval is too narrow by the square root of the factor. "
            "Its true coverage is the curve plotted here. "
            "At rho equal to zero, the interval is honest. "
            "At rho equal to 0.7, a nominal 95 per cent interval covers only about 59 per cent of the time. "
            "The orange dot is a simulation of twenty thousand sensor series, and it lands on the curve. "
            "The estimate x̄ is fine. "
            "Its standard error is wrong."
        ) as t:
            self.play(Create(ax), Create(target), FadeIn(notes[0]), run_time=0.8)
            t.wait_until("The interval is too narrow")
            self.play(Write(f), run_time=1.0)
            t.wait_until("Its true coverage")
            self.play(Create(curve), run_time=1.4)
            t.wait_until("The orange dot")
            self.play(FadeIn(sim, scale=0.5), FadeIn(sim_t), FadeIn(notes[1]), run_time=0.8)

    def batch_means_idea(self):
        self.slide("batch-means-idea", "Batch means: let the batches absorb the memory",
                   book_section="s-three-ways-the-large-sample-story-breaks")
        ax = self._series_axes(height=2.9)
        xl = kit.math_label(r"\text{hour}", color=th.INK_3)
        fs = VGroup(
            kit.formula(rf"\text{{naive: }} s/\sqrt{{n}} = {SENSOR_SE:.3f}", size=th.SIZE_MATH_SMALL),
            kit.formula(rf"\text{{batch means: }} s_b/\sqrt{{b}} = {SENSOR_BSE:.3f}", size=th.SIZE_MATH_SMALL),
        ).arrange(RIGHT, buff=1.0)
        col = VGroup(ax, xl, fs).arrange(DOWN, buff=0.3)
        xl.align_to(ax, RIGHT)
        self.place(col)
        bands = VGroup()
        for b in range(12):
            if b % 2 == 0:
                lo, hi = ax.c2p(20 * b, 15), ax.c2p(20 * (b + 1), 25)
                bands.add(Rectangle(width=hi[0] - lo[0], height=hi[1] - lo[1], fill_color=th.SUNK, fill_opacity=1,
                                    stroke_width=0).move_to((lo + hi) / 2))
        bands.set_z_index(-1)
        line = polyline(ax, np.arange(N_S) + 0.5, SENSOR, th.INK_4, stroke=1.8)
        segs = VGroup(*[Line(ax.c2p(20 * b, m), ax.c2p(20 * (b + 1), m), color=self.color, stroke_width=5)
                        for b, m in enumerate(SENSOR_BATCH)])
        with self.narrate(
            "A practical fix is the method of batch means. "
            "Cut the series into consecutive batches. "
            "Here there are 12 batches. "
            "Each one covers 20 hours. "
            "Average each batch. "
            "If a batch is long compared with the series' memory, the batch means are nearly independent of one "
            "another. "
            "Treat them as a small independent sample, and use their standard deviation over root b as the "
            "standard error. "
            "For this series, the naive standard error is about 0.1 degrees. "
            "The batch-means standard error is about 0.22, more than twice as large."
        ) as t:
            self.play(Create(ax), FadeIn(xl), Create(line), run_time=1.2)
            t.wait_until("Here there are")
            self.play(FadeIn(bands), run_time=0.8)
            t.wait_until("Average each batch")
            self.play(LaggedStart(*[Create(sg) for sg in segs], lag_ratio=0.12), run_time=1.4)
            t.wait_until("For this series")
            self.play(Write(fs[0]), run_time=0.8)
            t.wait_until("The batch-means")
            self.play(Write(fs[1]), run_time=0.8)

    def batch_means_result(self):
        self.slide("batch-means-result", "How long should a batch be?",
                   book_section="s-three-ways-the-large-sample-story-breaks")
        st = ar_study()
        rows = [
            [r"naive, $s/\sqrt n$", "--", f"${st['naive'][0]:.2f}$", f"${st['naive'][1]:.3f}$"],
            [r"$6$ batches of $40$", "$5$", f"${st[6][0]:.2f}$", f"${st[6][1]:.3f}$"],
            [r"$12$ batches of $20$", "$11$", f"${st[12][0]:.2f}$", f"${st[12][1]:.3f}$"],
            [r"$24$ batches of $10$", "$23$", f"${st[24][0]:.2f}$", f"${st[24][1]:.3f}$"],
        ]
        tab = kit.table(rows, header=["standard error", "t df", "mean half-width", "coverage"],
                        align=["l", "r", "r", "r"], size=th.SIZE_SMALL)
        note = kit.prose(r"$20{,}000$ series of $240$ hours, $\rho = 0.7$, nominal $95\%$. Batches must be long "
                         r"enough to forget, and numerous enough to estimate a spread.", size=th.SIZE_SMALL,
                         width=10.0, color=th.INK_3)
        col = VGroup(tab, note).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.narrate(
            "Here is how batch means perform over twenty thousand simulated series. "
            "The naive interval covers only 59 per cent of the time. "
            "With twelve batches, coverage rises to about 94 per cent. "
            "Six longer batches do slightly better on coverage. "
            "But with only five degrees of freedom, the t multiplier makes their interval wider. "
            "Twenty-four short batches are still correlated with one another. "
            "Their coverage slips to about 91 per cent. "
            "So choose batches long enough to forget, and numerous enough to estimate a spread."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.6)
            t.wait_until("The naive interval")
            self.play(FadeIn(VGroup(*tab.cells[1])), run_time=0.6)
            t.wait_until("With twelve batches")
            self.play(FadeIn(VGroup(*tab.cells[3])), run_time=0.6)
            t.wait_until("Six longer")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.6)
            t.wait_until("Twenty-four short")
            self.play(FadeIn(VGroup(*tab.cells[4])), run_time=0.6)
            t.wait_until("So choose")
            self.play(FadeIn(note), run_time=0.7)

    def monte_carlo_error(self):
        self.slide("monte-carlo-error", "The same problem inside simulations",
                   book_section="s-three-ways-the-large-sample-story-breaks")
        st = ar_study()
        rows = kit.bullets([
            r"Output from a simulation is often a dependent series: Markov chain Monte Carlo, queue models, "
            r"any run that carries a state forward.",
            r"Its Monte Carlo standard error needs the same repair: batch means, or an effective sample size.",
            rf"Negative correlation helps. At $\rho = -0.5$ the naive interval covers ${100 * st['neg']:.1f}\%$ "
            r"of the time: it is too wide, not too narrow.",
        ], size=th.SIZE_BODY, width=11.5, marker_color=self.color)
        self.place(rows)
        with self.narrate(
            "The same issue appears whenever you average simulated draws. "
            "Many simulations carry a state forward from one step to the next: a queue, a stock of goods, or a "
            "Markov chain Monte Carlo sampler. "
            "Their output is a dependent series, and the standard error of its average needs the same repair, "
            "through batch means or an effective sample size. "
            "Negative correlation works in your favour. "
            "At rho equal to minus 0.5, the naive interval covers almost every time, because it is too wide. "
            "Some simulation designs pair their draws to create negative correlation on purpose. "
            "That trick is called antithetic sampling, and it shrinks the standard error without an extra draw. "
            "Positive correlation costs you far more. "
            "A chain with correlation 0.9 between steps is worth about one independent draw in nineteen."
        ) as t:
            t.wait_until("Many simulations")
            self.play(FadeIn(rows[0], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("Their output")
            self.play(FadeIn(rows[1], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("Negative correlation")
            self.play(FadeIn(rows[2], shift=RIGHT * 0.15), run_time=0.6)

    # Theme 3: the delta method with several means ---------------------------------

    def gradient_rule(self):
        self.slide("gradient-rule", "The delta method for two means",
                   book_section="s-the-delta-method-proved-and-extended")
        f1 = kit.formula(r"\sqrt n\,\big(g(\bar X, \bar Y) - g(\mu_X, \mu_Y)\big) \xrightarrow{d} "
                         r"N\big(0,\ \nabla g^\top \Sigma\, \nabla g\big)", size=th.SIZE_MATH_SMALL)
        f2 = kit.formula(r"\nabla g^\top \Sigma\, \nabla g = g_x^2\,\sigma_X^2 + ", r"2\,g_x g_y\,\sigma_{XY}",
                         r" + g_y^2\,\sigma_Y^2", size=th.SIZE_MATH_SMALL)
        cap = kit.prose(r"$\Sigma$: the covariance matrix of one pair $(X, Y)$. $g_x$ and $g_y$: the partial "
                        r"derivatives of $g$ at $(\mu_X, \mu_Y)$.", size=th.SIZE_SMALL, color=th.INK_3, width=10.5)
        tag = kit.label("the term people forget", size=th.SIZE_LABEL, color=th.BAD)
        col = VGroup(f1, f2, cap).arrange(DOWN, buff=0.6)
        self.place(col)
        tag.next_to(f2[1], DOWN, buff=0.2)
        cap.next_to(tag, DOWN, buff=0.5)
        with self.narrate(
            "The third theme takes the delta method to several means. "
            "Often the target is a function of two averages, such as a ratio. "
            "By the central limit theorem for random vectors, the pair of sample means is approximately "
            "bivariate normal. "
            "Replace g by its tangent plane at the means. "
            "A linear combination of a bivariate normal pair is normal, and its variance comes from the "
            "gradient and the covariance matrix. "
            "Written out, there is a term for each variance, and a cross term for the covariance. "
            "The cross term, in red, is the one people forget. "
            "The Going deeper section proves this version."
        ) as t:
            t.wait_until("Replace g by")
            self.play(Write(f1), run_time=1.4)
            t.wait_until("A linear combination")
            self.play(FadeIn(cap), run_time=0.7)
            t.wait_until("Written out")
            self.play(Write(f2), run_time=1.2)
            t.wait_until("The cross term")
            self.play(f2[1].animate.set_color(th.BAD), FadeIn(tag), run_time=0.7)

    def fuel_ratio(self):
        self.slide("fuel-ratio", "A ratio of two means: fuel economy",
                   book_section="s-the-delta-method-proved-and-extended")
        trips = fuel_sample()
        ax = kit.axes([0, 80, 10], [0, 7, 1], width=6.4, height=4.0, x_numbers=[0, 20, 40, 60, 80],
                      y_numbers=[0, 2, 4, 6], x_label=r"X \text{ (km)}", y_label=r"Y \text{ (litres)}")
        side = VGroup(
            kit.prose(r"$n = 150$ trips by one van.", size=th.SIZE_SMALL, width=4.8),
            kit.prose(r"Distance: $\mu_X = 40$ km, $\sigma_X = 10$.", size=th.SIZE_SMALL, width=4.8),
            kit.prose(r"Fuel: $\mu_Y = 3.2$ litres, $\sigma_Y = 1.1$.", size=th.SIZE_SMALL, width=4.8),
            kit.prose(r"Correlation $0.8$, so $\sigma_{XY} = 8.8$.", size=th.SIZE_SMALL, width=4.8),
            kit.prose(r"Target $R = \mu_Y/\mu_X$, estimate $\hat R = \bar y/\bar x$, reported per $100$ km. "
                      r"Here $R = 8$ litres per $100$ km.", size=th.SIZE_SMALL, width=4.8, color=th.INK_3),
        ).arrange(DOWN, buff=0.28, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.7)
        self.place(group)
        dots = kit.scatter(ax, trips[:, 0], trips[:, 1], color=self.color, radius=0.045, opacity=0.7)
        line = ax.plot(lambda x: F_R * x, x_range=[0, 80, 1], color=th.ORANGE, stroke_width=3)
        lt = kit.math_label(r"y = 0.08\,x", color=th.ORANGE).next_to(ax.c2p(70, F_R * 70), UL, buff=0.1)
        with self.narrate(
            "Here is the example. "
            "A delivery firm logs 150 trips by one van. "
            "For each trip it records the distance X in kilometres, and the fuel used Y in litres. "
            "Trips average 40 kilometres. "
            "Their standard deviation is 10. "
            "Fuel averages 3.2 litres. "
            "Its standard deviation is 1.1. "
            "Longer trips use more fuel, and the correlation is 0.8. "
            "The firm wants its fuel economy: the ratio of mean fuel to mean distance, estimated by ȳ over x̄. "
            "In the population it is 8 litres per hundred kilometres."
        ) as t:
            self.play(Create(ax), FadeIn(side[0]), run_time=0.8)
            t.wait_until("For each trip")
            self.play(LaggedStart(*[FadeIn(d) for d in dots], lag_ratio=0.01), run_time=1.6)
            t.wait_until("Trips average")
            self.play(FadeIn(side[1]), run_time=0.5)
            t.wait_until("Fuel averages")
            self.play(FadeIn(side[2]), run_time=0.5)
            t.wait_until("Longer trips")
            self.play(FadeIn(side[3]), run_time=0.5)
            t.wait_until("The firm wants")
            self.play(Create(line), FadeIn(lt), FadeIn(side[4]), run_time=1.0)

    def ratio_variance(self):
        self.slide("ratio-variance", "The covariance cancels most of the variance",
                   book_section="s-the-delta-method-proved-and-extended")
        f0 = kit.formula(r"g(x, y) = \frac{y}{x}, \qquad \nabla g(\mu_X, \mu_Y) = \Big(-\frac{R}{\mu_X},\ "
                         r"\frac{1}{\mu_X}\Big) = (-0.002,\ 0.025)", size=th.SIZE_MATH_SMALL)
        d = kit.Derivation([
            r"\operatorname{Var}(\hat R) &\approx \frac{\sigma_Y^2 - 2R\,\sigma_{XY} + R^2\sigma_X^2}{n\,\mu_X^2}",
            rf"&= \frac{{{F_TERMS[0]:.2f} - {F_TERMS[1]:.3f} + {F_TERMS[2]:.2f}}}{{150 \times 1600}} "
            rf"= {F_VAR * 1e6:.2f}\times 10^{{-6}}",
            rf"\widehat{{\operatorname{{SE}}}}(\hat R) &= {F_SE:.5f}\ \text{{L/km}} = {100 * F_SE:.3f}\ "
            r"\text{L per 100 km}",
        ])
        note = kit.prose(rf"Dropping the $2R\sigma_{{XY}}$ term gives ${100 * F_SE_IND:.3f}$ L per $100$ km: "
                         rf"${F_SE_IND / F_SE:.1f}$ times too large.", size=th.SIZE_SMALL, color=th.BAD, width=None)
        col = VGroup(f0, d, note).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "The gradient of y over x at the means is minus R over μ X, and one over μ X. "
            "Put it into the formula. "
            "The numerator has three terms: the fuel variance, the covariance term, and the distance variance. "
            "The covariance term is about 1.41. "
            "It cancels most of the other two. "
            "What is left is 0.442. "
            "The standard error is about 0.136 litres per hundred kilometres. "
            "Leave the covariance out, and you would report about 0.28. "
            "That is twice the right value."
        ) as t:
            self.play(Write(f0), run_time=1.2)
            t.wait_until("Put it into")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("The covariance term is")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("The standard error is")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("Leave the covariance")
            self.play(FadeIn(note), run_time=0.7)

    def ratio_ellipse(self):
        self.slide("ratio-ellipse", "The means move along the ratio lines",
                   book_section="s-the-delta-method-proved-and-extended")
        ax = kit.axes([38, 42, 0.5], [3.0, 3.4, 0.05], width=7.4, height=4.2, x_numbers=[38, 39, 40, 41, 42],
                      x_label=r"\bar x \text{ (km)}")
        y_ticks(ax, [3.0, 3.1, 3.2, 3.3, 3.4], decimals=1, label=r"\bar y \text{ (litres)}")
        side = VGroup(
            kit.legend([(r"\text{likely } (\bar x, \bar y)", self.color), (r"\text{same, correlation } 0",
                                                                            th.INK_4),
                        (r"\bar y/\bar x = \hat R \pm 1.96\,\widehat{\operatorname{SE}}", th.ORANGE)]),
            kit.prose(r"Along a ratio line, $\bar y/\bar x$ does not change.", size=th.SIZE_SMALL, width=4.2,
                      color=th.INK_3),
        ).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        cm = F_COV / F_N
        L = np.linalg.cholesky(cm)
        ts = np.linspace(0, 2 * np.pi, 200)
        circ = np.vstack([np.cos(ts), np.sin(ts)]) * Z95
        pts = (L @ circ).T + np.array([F_MX, F_MY])
        ell = polyline(ax, pts[:, 0], pts[:, 1], self.color, stroke=3.5)
        ell.set_fill(self.color, opacity=0.12)
        ind = np.diag(np.sqrt(np.diag(cm)))
        pts2 = (ind @ circ).T + np.array([F_MX, F_MY])
        ell2 = DashedVMobject(polyline(ax, pts2[:, 0], pts2[:, 1], th.INK_4, stroke=2.5), num_dashes=60)
        lines = VGroup()
        for r in (F_R - Z95 * F_SE, F_R, F_R + Z95 * F_SE):
            x0, x1 = max(38, 3.0 / r), min(42, 3.4 / r)
            lines.add(Line(ax.c2p(x0, r * x0), ax.c2p(x1, r * x1), color=th.ORANGE,
                           stroke_width=3 if r == F_R else 2))
        with self.narrate(
            "Here is the picture behind that cancellation. "
            "The solid ellipse holds the likely values of the pair of sample means. "
            "It is tilted, because long trips and heavy fuel use go together. "
            "The orange lines are lines of constant ratio, at the estimate and at plus or minus 1.96 standard "
            "errors. "
            "The tilted ellipse lies along the ratio lines, so the ratio barely changes as the pair of means moves. "
            "The dashed ellipse has the same spreads with the correlation removed. "
            "It pokes far across the ratio lines, and the ratio would vary twice as much."
        ) as t:
            self.play(Create(ax), run_time=0.8)
            t.wait_until("The solid ellipse")
            self.play(Create(ell), FadeIn(side[0][0]), run_time=1.2)
            t.wait_until("The orange lines")
            self.play(Create(lines), FadeIn(side[0][2]), run_time=1.0)
            t.wait_until("The tilted ellipse")
            self.play(FadeIn(side[1]), run_time=0.6)
            t.wait_until("The dashed ellipse")
            self.play(Create(ell2), FadeIn(side[0][1]), run_time=1.0)

    def ratio_check(self):
        self.slide("ratio-check", "Simulation agrees with the delta method",
                   book_section="s-the-delta-method-proved-and-extended")
        r = fuel_sim()
        edges = np.arange(7.4, 8.6001, 0.025)
        counts, _ = np.histogram(np.clip(r, 7.4001, 8.5999), bins=edges)
        heights = counts / (len(r) * 0.025)
        ax = kit.axes([7.4, 8.6, 0.1], [0, 3.3, 0.5], width=8.4, height=3.9, show_y_axis=False,
                      x_numbers=[7.4, 7.6, 7.8, 8.0, 8.2, 8.4, 8.6], decimals=1,
                      x_label=r"\hat R \text{ (litres per 100 km)}")
        side = VGroup(
            kit.prose(r"$20{,}000$ surveys of $150$ trips.", size=th.SIZE_SMALL, width=3.6),
            kit.prose(rf"Simulated sd: ${r.std():.3f}$.", size=th.SIZE_SMALL, width=3.6),
            kit.prose(rf"Delta method: ${100 * F_SE:.3f}$.", size=th.SIZE_SMALL, width=3.6, color=self.color),
            kit.prose(rf"Without the covariance: ${100 * F_SE_IND:.3f}$.", size=th.SIZE_SMALL, width=3.6,
                      color=th.BAD),
        ).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.5)
        self.place(group)
        bars = kit.bars(ax, edges, heights, color=th.INK_4, fill_opacity=0.35)
        good = ax.plot(lambda v: stats.norm.pdf(v, 100 * F_R, 100 * F_SE), x_range=[7.4, 8.6, 0.005],
                       color=self.color, stroke_width=th.STROKE_CURVE)
        bad = ax.plot(lambda v: stats.norm.pdf(v, 100 * F_R, 100 * F_SE_IND), x_range=[7.4, 8.6, 0.005],
                      color=th.BAD, stroke_width=3)
        with self.narrate(
            "Check it by simulation. "
            "Draw twenty thousand sets of 150 trips from a population with these moments, and compute the "
            "ratio each time. "
            "The grey histogram is the result. "
            "Its standard deviation is 0.136, matching the delta method to three decimals. "
            "The blue curve is the delta-method normal, and it fits. "
            "The red curve uses the standard error that ignores the covariance. "
            "It is twice as wide as the truth."
        ) as t:
            self.play(Create(ax), FadeIn(side[0]), run_time=0.8)
            t.wait_until("The grey histogram")
            self.play(FadeIn(bars), run_time=1.0)
            t.wait_until("Its standard deviation")
            self.play(FadeIn(side[1]), run_time=0.6)
            t.wait_until("The blue curve")
            self.play(Create(good), FadeIn(side[2]), run_time=1.0)
            t.wait_until("The red curve")
            self.play(Create(bad), FadeIn(side[3]), run_time=1.0)

    def variance_of_s2(self):
        self.slide("variance-of-s2", "The large-sample variance of S²",
                   book_section="s-the-delta-method-proved-and-extended")
        d = kit.Derivation([
            r"S^2 &= \tfrac{n}{n-1}\big(m_2 - \bar X^2\big), \qquad m_2 = \tfrac1n\textstyle\sum_i X_i^2,"
            r"\quad \mu = 0",
            r"\sqrt n\,(m_2 - \sigma^2) &\xrightarrow{d} N\big(0,\ \mu_4 - \sigma^4\big)",
            r"\sqrt n\,\bar X^2 = (\sqrt n\,\bar X)\,\bar X &\xrightarrow{p} 0",
            r"\sqrt n\,(S^2 - \sigma^2) &\xrightarrow{d} N\big(0,\ \sigma^4(\kappa + 2)\big)",
        ])
        note = kit.prose(r"$\kappa = \mu_4/\sigma^4 - 3$, the excess kurtosis. Normal theory, "
                         r"$(n-1)S^2/\sigma^2 \sim \chi^2_{n-1}$, is the case $\kappa = 0$.", size=th.SIZE_SMALL,
                         color=th.INK_3, width=11.0)
        col = VGroup(d, note).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "The same tools give the large-sample behaviour of the sample variance. "
            "Shift the data so the mean is zero, which does not change S². "
            "Then S² is, up to a factor near one, the mean of the squares minus the square of the mean. "
            "The mean of the squares is an average of independent terms, so the central limit theorem applies, "
            "with variance μ₄ minus σ to the fourth. "
            "The square of the mean is negligible: root n times x̄ stays bounded, and x̄ itself goes to zero. "
            "Slutsky's theorem puts the pieces together. "
            "The limiting variance is σ to the fourth, times kappa plus 2, where kappa is the excess kurtosis. "
            "Normal theory assumes that kappa is zero."
        ) as t:
            t.wait_until("Then S² is")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("The mean of the squares")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("The square of the mean")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("The limiting variance")
            self.play(d.show(3), run_time=1.0)
            t.wait_until("Normal theory")
            self.play(FadeIn(note), run_time=0.7)

    def kurtosis_matters(self):
        self.slide("kurtosis-matters", "Heavy tails widen the spread of S²",
                   book_section="s-the-delta-method-proved-and-extended")
        st = s2_study()
        edges = np.arange(0.2, 2.4001, 0.05)
        hn = np.histogram(np.clip(st["norm"], 0.2001, 2.3999), bins=edges)[0] / (len(st["norm"]) * 0.05)
        ht = np.histogram(np.clip(st["t"], 0.2001, 2.3999), bins=edges)[0] / (len(st["t"]) * 0.05)
        ax = kit.axes([0.2, 2.4, 0.2], [0, 2.3, 0.5], width=8.2, height=3.9, show_y_axis=False,
                      x_numbers=[0.2, 0.6, 1.0, 1.4, 1.8, 2.2], decimals=1, x_label=r"S^2,\ n = 50,\ \sigma^2 = 1")
        side = VGroup(
            kit.prose(rf"Normal: sd ${st['norm'].std():.2f}$.", size=th.SIZE_SMALL, width=4.0, color=th.INK_3),
            kit.prose(rf"$t_6$, rescaled, $\kappa = 3$: sd ${st['t'].std():.2f}$ (theory ${S2_SD_T:.2f}$).",
                      size=th.SIZE_SMALL, width=4.0, color=self.color),
            kit.prose(r"Both are centred on $1$: $S^2$ stays unbiased.", size=th.SIZE_SMALL, width=4.0),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.5)
        self.place(group)
        bn = kit.bars(ax, edges, hn, color=th.INK_4, fill_opacity=0.3)
        bt = kit.bars(ax, edges, ht, color=self.color, fill_opacity=0.3)
        chi = ax.plot(lambda v: (S2_N - 1) * stats.chi2.pdf((S2_N - 1) * v, S2_N - 1), x_range=[0.2, 2.4, 0.01],
                      color=th.ORANGE, stroke_width=3)
        ct = kit.math_label(r"\chi^2_{49}\text{ theory}", color=th.ORANGE).next_to(ax.c2p(1.25, 1.75), RIGHT,
                                                                                    buff=0.1)
        with self.narrate(
            "Here is what kurtosis does, with samples of 50. "
            "The grey histogram is S² from a normal population with variance one. "
            "Its standard deviation is about 0.2, as the chi-square theory says. "
            "The blue histogram is S² from a t distribution with six degrees of freedom, rescaled to variance one. "
            "Its excess kurtosis is 3. "
            "Its spread is about 0.31, more than half as large again. "
            "Both are centred on one, so S² is still unbiased. "
            "What changed is how far it strays."
        ) as t:
            self.play(Create(ax), run_time=0.7)
            t.wait_until("The grey histogram")
            self.play(FadeIn(bn), run_time=0.8)
            t.wait_until("Its standard deviation is about")
            self.play(Create(chi), FadeIn(ct), FadeIn(side[0]), run_time=1.0)
            t.wait_until("The blue histogram")
            self.play(FadeIn(bt), run_time=1.0)
            t.wait_until("Its spread is")
            self.play(FadeIn(side[1]), run_time=0.6)
            t.wait_until("Both are centred")
            self.play(FadeIn(side[2]), run_time=0.6)

    def sd_and_intervals(self):
        self.slide("sd-and-intervals", "The variance does not recover",
                   book_section="s-the-delta-method-proved-and-extended")
        st = s2_study()
        rows = [
            [r"$\operatorname{sd}(S^2)$, $n = 50$", f"${S2_SD_NORM:.2f}$", f"${S2_SD_T:.2f}$"],
            [r"$\operatorname{SE}(S) \approx \sigma\sqrt{\kappa + 2}\,/\,(2\sqrt n)$, $n = 50$", f"${SE_S_NORM:.2f}$",
             f"${SE_S_T:.2f}$"],
            [r"coverage of the $95\%$ $\chi^2$ interval for $\sigma^2$, $n = 50$", "$0.95$",
             f"${st['cover50']:.2f}$"],
            [r"the same, $n = 500$", "$0.95$", f"${st['cover500']:.2f}$"],
            [r"the same, $n \to \infty$", "$0.95$", f"${CHI_LIMIT:.2f}$"],
        ]
        tab = kit.table(rows, header=["", "normal", r"$t_6$, $\kappa = 3$"], align=["l", "r", "r"],
                        size=th.SIZE_SMALL)
        note = kit.prose(r"The mean recovers from non-normality as $n$ grows. The variance does not.",
                         size=th.SIZE_BODY, width=None)
        col = VGroup(tab, note).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.narrate(
            "Apply the delta method once more, with the square root, and you get the standard error of S itself. "
            "For the t population it is about 0.16. "
            "For the normal, it is 0.1. "
            "The consequence for inference is serious. "
            "Take the usual 95 per cent chi-square interval for σ², which assumes kappa is zero. "
            "Under the t population, with samples of 50, its coverage is only 85 per cent. "
            "Ten times as much data makes it worse. "
            "Coverage falls to about 82 per cent. "
            "In the limit it is 78 per cent. "
            "The mean recovers from non-normality as n grows. "
            "The variance does not."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(VGroup(*tab.cells[1])), run_time=0.8)
            t.wait_until("For the t population")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.6)
            t.wait_until("Under the t population")
            self.play(FadeIn(VGroup(*tab.cells[3])), run_time=0.6)
            t.wait_until("Coverage falls")
            self.play(FadeIn(VGroup(*tab.cells[4])), run_time=0.6)
            t.wait_until("In the limit")
            self.play(FadeIn(VGroup(*tab.cells[5])), run_time=0.6)
            t.wait_until("The mean recovers")
            self.play(FadeIn(note), run_time=0.7)

    def same_three_steps(self):
        self.slide("same-three-steps", "The same steps, all through the book",
                   book_section="s-where-these-tools-are-used-next")
        rows = kit.bullets([
            r"\textit{What makes an estimator good}: consistency is a law of large numbers, then continuous mapping.",
            r"\textit{Likelihood}: a central limit theorem for the score, a law of large numbers for the "
            r"information, and Slutsky's theorem.",
            r"\textit{Confidence intervals}: a Wald interval plugs in an estimated standard error, Slutsky again.",
            r"\textit{Counts and categories}: Pearson's chi-square from the multivariate central limit theorem.",
            r"\textit{Resampling and rank methods}: the bootstrap, when $g$ is awkward to differentiate.",
        ], size=th.SIZE_SMALL, width=11.5, marker_color=self.color, buff=0.3)
        self.place(rows)
        with self.narrate(
            "The steps you used for S² run through the rest of the book. "
            "The next chapter defines consistency, and each proof of it is a law of large numbers, often followed "
            "by continuous mapping. "
            "The likelihood chapter proves the maximum likelihood estimate is asymptotically normal, from a "
            "central limit theorem, a law of large numbers, and Slutsky's theorem. "
            "Wald confidence intervals plug in an estimated standard error, which is Slutsky's theorem again. "
            "Pearson's chi-square statistic comes from the multivariate central limit theorem for counts. "
            "And when g is awkward to differentiate, the bootstrap replaces the delta method."
        ) as t:
            for row, frag in zip(rows, ["The next chapter", "The likelihood", "Wald confidence", "Pearson's",
                                        "And when g"]):
                t.wait_until(frag)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.6)

    # Theme 4: variance-stabilising transformations -----------------------------------

    def variance_depends(self):
        self.slide("variance-depends", "When the spread depends on the parameter",
                   book_section="s-variance-stabilising-transformations-three-more")
        lams = [1, 4, 9]
        cols = [self.color, th.ORANGE, th.PURPLE]
        la = kit.axes([0, 12, 1], [0, 2.5, 0.5], width=5.6, height=3.3, show_y_axis=False,
                      x_numbers=[0, 2, 4, 6, 8, 10, 12], x_label=r"\bar x")
        ra = kit.axes([0.5, 3.5, 0.5], [0, 4.9, 1], width=5.6, height=3.3, show_y_axis=False,
                      x_numbers=[1, 2, 3], x_label=r"\sqrt{\bar x}")
        lt = kit.label("mean of 30 Poisson counts", size=th.SIZE_LABEL, color=th.INK_2)
        rt = kit.label("its square root", size=th.SIZE_LABEL, color=th.INK_2)
        left = VGroup(lt, la).arrange(DOWN, buff=0.25)
        right = VGroup(rt, ra).arrange(DOWN, buff=0.25)
        row = VGroup(left, right).arrange(RIGHT, buff=0.8, aligned_edge=DOWN)
        self.place(row)
        lc, rc, tags = VGroup(), VGroup(), VGroup()
        for lam, c in zip(lams, cols):
            sd = np.sqrt(lam / P_N)
            lc.add(ax_curve := la.plot(lambda v, lam=lam, sd=sd: stats.norm.pdf(v, lam, sd),
                                       x_range=[max(0, lam - 4 * sd), min(12, lam + 4 * sd), 0.01], color=c,
                                       stroke_width=3.5))
            tags.add(kit.math_label(rf"\lambda = {lam}", color=c).next_to(la.c2p(lam, stats.norm.pdf(0) / sd), UP,
                                                                          buff=0.08))
            rs = 1 / (2 * np.sqrt(P_N))
            rc.add(ra.plot(lambda v, lam=lam, rs=rs: stats.norm.pdf(v, np.sqrt(lam), rs),
                           x_range=[np.sqrt(lam) - 4 * rs, np.sqrt(lam) + 4 * rs, 0.005], color=c, stroke_width=3.5))
        with self.narrate(
            "The fourth theme starts from a nuisance. "
            "For Poisson counts, the variance equals the mean. "
            "So the standard error of x̄ depends on the very λ you are estimating. "
            "Here are the sampling distributions of the mean of thirty counts, for three values of λ. "
            "The larger λ is, the wider the curve. "
            "On the square-root scale, the same three distributions all have the same width. "
            "A transformation that removes this dependence is called variance-stabilising."
        ) as t:
            self.play(Create(la), FadeIn(lt), run_time=0.8)
            t.wait_until("Here are the sampling")
            self.play(LaggedStart(*[Create(c) for c in lc], lag_ratio=0.3), FadeIn(tags), run_time=1.6)
            t.wait_until("On the square-root")
            self.play(Create(ra), FadeIn(rt), run_time=0.6)
            self.play(LaggedStart(*[Create(c) for c in rc], lag_ratio=0.3), run_time=1.4)

    def stabilising_recipe(self):
        self.slide("stabilising-recipe", "The delta method finds the transformation",
                   book_section="s-variance-stabilising-transformations-three-more")
        d = kit.Derivation([
            r"\operatorname{Var}\big(g(\hat\theta)\big) &\approx g'(\theta)^2\,\frac{v(\theta)}{n}",
            r"g'(\theta) = \frac{1}{\sqrt{v(\theta)}} \;&\Rightarrow\; \operatorname{Var}\big(g(\hat\theta)\big) "
            r"\approx \frac1n",
            r"g(\theta) &= \int \frac{d\theta}{\sqrt{v(\theta)}}",
        ])
        tab = kit.table(
            [
                [r"Poisson mean $\lambda$", r"$\lambda$", r"$2\sqrt\lambda$"],
                [r"exponential mean $\theta$", r"$\theta^2$", r"$\ln\theta$"],
                [r"correlation $\rho$", r"$(1-\rho^2)^2$", r"$\operatorname{artanh}\rho$"],
                [r"proportion $p$", r"$p(1-p)$", r"$2\arcsin\sqrt p$"],
            ],
            header=["parameter", r"$v(\theta)$", r"$g(\theta)$"], align=["l", "l", "l"], size=th.SIZE_SMALL,
        )
        group = VGroup(d, tab).arrange(RIGHT, buff=0.8)
        self.place(group)
        with self.narrate(
            "The delta method finds the transformation. "
            "Suppose the estimate has large-sample variance v of θ over n. "
            "Then g of the estimate has variance g prime squared, times v over n. "
            "Choose g so that g prime squared times v is one. "
            "That means g prime is one over the root of v, and g is its integral. "
            "For the Poisson, v is λ, and the integral is twice the root of λ. "
            "For an exponential mean, v is θ², and g is the logarithm. "
            "For a correlation from normal pairs, g is the inverse hyperbolic tangent, called Fisher's z. "
            "The undergraduate pages treat the last row, a proportion, where g is an arcsine."
        ) as t:
            t.wait_until("Then g of the estimate")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("Choose g so")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("That means g prime")
            self.play(d.show(2), run_time=1.0)
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.5)
            for r, frag in zip(tab.cells[1:], ["For the Poisson", "For an exponential", "For a correlation",
                                               "The undergraduate pages"]):
                t.wait_until(frag)
                self.play(FadeIn(VGroup(*r)), run_time=0.6)

    def flat_variance(self):
        self.slide("flat-variance", "On the square-root scale the variance is flat",
                   book_section="s-variance-stabilising-transformations-three-more")
        pf = pois_flat()
        ax = kit.axes([0, 12.5, 1], [0, 13, 1], width=7.6, height=4.1, x_numbers=[0, 2, 4, 6, 8, 10, 12],
                      y_numbers=[0, 2, 4, 6, 8, 10, 12], x_label=r"\lambda")
        side = VGroup(
            kit.legend([(r"n\operatorname{Var}(\bar X)", th.ORANGE), (r"4n\operatorname{Var}(\sqrt{\bar X})",
                                                                       self.color)]),
            kit.prose(r"$20{,}000$ samples of $n = 30$ counts at each $\lambda$.", size=th.SIZE_SMALL, width=4.0,
                      color=th.INK_3),
            kit.prose(r"$\widehat{\operatorname{SE}}(\sqrt{\bar X}) = 1/(2\sqrt n)$, whatever $\lambda$ is.",
                      size=th.SIZE_SMALL, width=4.0),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        diag = DashedLine(ax.c2p(0, 0), ax.c2p(12.5, 12.5), color=th.INK_4, stroke_width=1.5)
        flat = DashedLine(ax.c2p(0, 1), ax.c2p(12.5, 1), color=th.INK_4, stroke_width=1.5)
        od = VGroup(*[Dot(ax.c2p(l, pf[l][0]), radius=0.08, color=th.ORANGE) for l in POIS_LAMS])
        bd = VGroup(*[Dot(ax.c2p(l, pf[l][1]), radius=0.08, color=self.color) for l in POIS_LAMS])
        with self.narrate(
            "Simulation confirms it. "
            "For each λ, draw twenty thousand samples of thirty counts. "
            "The orange dots show n times the variance of x̄. "
            "They climb in a straight line, because that variance is λ over n. "
            "The blue dots show four n times the variance of root x̄. "
            "They stay at one, from λ as small as one half up to 12. "
            "On the square-root scale, the standard error is one over twice root n, whatever λ is."
        ) as t:
            self.play(Create(ax), FadeIn(side[1]), run_time=0.8)
            t.wait_until("The orange dots")
            self.play(Create(diag), LaggedStart(*[FadeIn(d, scale=0.5) for d in od], lag_ratio=0.1),
                      FadeIn(side[0][0]), run_time=1.2)
            t.wait_until("The blue dots")
            self.play(Create(flat), LaggedStart(*[FadeIn(d, scale=0.5) for d in bd], lag_ratio=0.1),
                      FadeIn(side[0][1]), run_time=1.2)
            t.wait_until("On the square-root")
            self.play(FadeIn(side[2]), run_time=0.6)

    def _interval_rows(self, ax, specs, label_dx):
        """Intervals stacked at heights 3, 2, 1 with names at the left and end values below."""
        group = VGroup()
        for (name, lo, hi, color, dec), y in zip(specs, [3, 2, 1]):
            bar = interval_bar(ax, lo, hi, y, color)
            nm = kit.label(name, size=th.SIZE_LABEL, color=color).next_to(ax.c2p(ax.x_range[0], y), RIGHT,
                                                                           buff=0.1)
            nm.shift(LEFT * label_dx)
            ends = VGroup(
                kit.math_label(f"{lo:.{dec}f}", size=th.SIZE_LABEL - 2, color=color).next_to(ax.c2p(lo, y), DOWN,
                                                                                            buff=0.14),
                kit.math_label(f"{hi:.{dec}f}", size=th.SIZE_LABEL - 2, color=color).next_to(ax.c2p(hi, y), DOWN,
                                                                                            buff=0.14),
            )
            group.add(VGroup(bar, nm, ends))
        return group

    def admissions_interval(self):
        self.slide("admissions-interval", "A count interval on the square-root scale",
                   book_section="s-variance-stabilising-transformations-three-more")
        ax = kit.axes([5.0, 9.0, 0.25], [0, 3.8, 1], width=9.2, height=3.4, show_y_axis=False,
                      x_numbers=[6, 7, 8, 9], x_label=r"\lambda \text{ (admissions a night)}")
        f = kit.formula(r"\Big(\sqrt{\bar x} \pm \frac{1.96}{2\sqrt n}\Big)^2", size=th.SIZE_MATH_SMALL)
        head = VGroup(kit.prose(r"$n = 30$ nights, $\bar x = 7.4$.", size=th.SIZE_SMALL, width=None), f)
        head.arrange(RIGHT, buff=1.0)
        col = VGroup(head, ax).arrange(DOWN, buff=0.4)
        self.place(col)
        rows = self._interval_rows(ax, [
            ("Wald", P_WALD[0], P_WALD[1], th.BAD, 2),
            ("square root", P_SQRT[0], P_SQRT[1], self.color, 2),
            ("exact", P_EXACT[0], P_EXACT[1], th.INK, 2),
        ], label_dx=0.0)
        mid = kit.vline(ax, P_XBAR, 3.6, color=th.INK_4)
        with self.narrate(
            "Here is a use. "
            "A hospital records emergency admissions over thirty nights. "
            "The mean is 7.4 a night. "
            "The plain Wald interval is symmetric about 7.4. "
            "On the square-root scale, the interval is root x̄ plus or minus 1.96 over twice root n. "
            "Squaring its ends gives a lower limit of 6.46. "
            "Its upper limit is 8.41. "
            "The exact interval comes from the link between the Poisson and chi-square distributions. "
            "It has the same lower limit, to two decimals. "
            "Its upper limit is 8.44. "
            "So the transformed interval is lopsided in the right direction, longer above the mean than below."
        ) as t:
            self.play(Create(ax), FadeIn(head[0]), Create(mid), run_time=0.8)
            t.wait_until("The plain Wald")
            self.play(FadeIn(rows[0]), run_time=0.7)
            t.wait_until("On the square-root")
            self.play(Write(f), run_time=1.0)
            t.wait_until("Squaring its ends")
            self.play(FadeIn(rows[1]), run_time=0.7)
            t.wait_until("The exact interval")
            self.play(FadeIn(rows[2]), run_time=0.7)

    def bulbs_log_scale(self):
        self.slide("bulbs-log-scale", "Exponential lifetimes on the log scale",
                   book_section="s-variance-stabilising-transformations-three-more")
        ax = kit.axes([600, 3000, 200], [0, 3.8, 1], width=7.4, height=3.3, show_y_axis=False,
                      x_numbers=[1000, 1500, 2000, 2500, 3000], x_label=r"\theta \text{ (hours)}")
        head = kit.prose(r"$n = 25$ bulbs, $\bar x = 1840$ hours. Log interval: $\bar x\, e^{\pm 1.96/\sqrt n}$.",
                         size=th.SIZE_SMALL, width=None)
        covs = [exp_cover(n) for n in (10, 25, 100)]
        tab = kit.table([[f"${n}$", f"${w:.3f}$", f"${l:.3f}$"] for n, (w, l) in zip((10, 25, 100), covs)],
                        header=["$n$", "Wald", "log"], align="r", size=th.SIZE_SMALL)
        tcap = kit.label("exact coverage, nominal 95%", size=th.SIZE_LABEL, color=th.INK_3)
        tcol = VGroup(tcap, tab).arrange(DOWN, buff=0.3)
        row = VGroup(ax, tcol).arrange(RIGHT, buff=0.6)
        col = VGroup(head, row).arrange(DOWN, buff=0.45)
        self.place(col)
        rows = self._interval_rows(ax, [
            ("Wald", B_WALD[0], B_WALD[1], th.BAD, 0),
            ("log", B_LOG[0], B_LOG[1], self.color, 0),
            ("exact", B_EXACT[0], B_EXACT[1], th.INK, 0),
        ], label_dx=0.0)
        mid = kit.vline(ax, B_XBAR, 3.6, color=th.INK_4)
        with self.narrate(
            "Exponential lifetimes behave the same way. "
            "A test of 25 bulbs gives a mean lifetime of 1840 hours. "
            "The standard deviation of an exponential equals its mean, so the Wald interval is x̄ plus or minus "
            "1.96 x̄ over root n. "
            "On the log scale, the half-width is 1.96 over root n, with no unknown in it. "
            "Back on the original scale, the log interval sits higher, closer to the exact interval from the "
            "chi-square distribution. "
            "The table gives exact coverages, computed from the gamma law of x̄. "
            "For the smallest sample in the table, the Wald interval covers 90 per cent of the time. "
            "The log interval covers 94 per cent."
        ) as t:
            self.play(Create(ax), FadeIn(head), Create(mid), run_time=0.8)
            t.wait_until("The standard deviation of an")
            self.play(FadeIn(rows[0]), run_time=0.7)
            t.wait_until("On the log scale")
            self.play(FadeIn(rows[1]), run_time=0.7)
            t.wait_until("Back on the original")
            self.play(FadeIn(rows[2]), run_time=0.7)
            t.wait_until("The table gives")
            self.play(FadeIn(tcap), FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.6)
            for r in tab.cells[1:]:
                self.play(FadeIn(VGroup(*r)), run_time=0.4)

    def fisher_z(self):
        self.slide("fisher-z", "Fisher's z holds the spread of r steady",
                   book_section="s-variance-stabilising-transformations-three-more")
        cs = corr_study()
        ax = kit.axes([0, 1.0, 0.1], [0, 0.2, 0.05], width=6.8, height=4.0, x_numbers=[0, 0.2, 0.4, 0.6, 0.8, 1.0],
                      decimals=1, x_label=r"\rho")
        y_ticks(ax, [0, 0.05, 0.10, 0.15, 0.20], decimals=2, label=r"\text{sd, } n = 40")
        side = VGroup(
            kit.legend([(r"\text{sd of } r", th.ORANGE), (r"\text{sd of } z = \operatorname{artanh} r",
                                                         self.color)]),
            kit.prose(r"Dashed: $(1-\rho^2)/\sqrt n$ and $1/\sqrt{n-3}$.", size=th.SIZE_SMALL, width=4.4,
                      color=th.INK_3),
            kit.prose(rf"At $\rho = 0.9$ the skewness of $r$ is ${cs[0.9][2]:.2f}$; of $z$, near $0$.",
                      size=th.SIZE_SMALL, width=4.4),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        theory = DashedVMobject(ax.plot(lambda r: (1 - r**2) / np.sqrt(C_N), x_range=[0, 1, 0.01], color=th.ORANGE,
                                        stroke_width=2), num_dashes=40)
        zline = DashedLine(ax.c2p(0, 1 / np.sqrt(C_N - 3)), ax.c2p(1, 1 / np.sqrt(C_N - 3)), color=self.color,
                           stroke_width=2)
        rd = VGroup(*[Dot(ax.c2p(r, cs[r][0]), radius=0.09, color=th.ORANGE) for r in CORR_RHOS])
        zd = VGroup(*[Dot(ax.c2p(r, cs[r][1]), radius=0.09, color=self.color) for r in CORR_RHOS])
        with self.narrate(
            "Correlations have the same problem, in a stronger form. "
            "For normal pairs, the standard deviation of r is about one minus rho squared, over root n. "
            "Here are simulations with 40 pairs, at four values of rho. "
            "The orange dots, for r, fall as rho grows. "
            "At the strongest correlation shown, the standard deviation of r is only 0.03. "
            "The distribution of r is skewed there too, with skewness about minus 1. "
            "The blue dots are Fisher's z, the inverse hyperbolic tangent of r. "
            "They sit on a flat line, at one over root n minus 3, whatever rho is, and z is close to symmetric."
        ) as t:
            self.play(Create(ax), run_time=0.8)
            t.wait_until("For normal pairs")
            self.play(Create(theory), run_time=1.0)
            t.wait_until("The orange dots")
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in rd], lag_ratio=0.2), FadeIn(side[0][0]),
                      run_time=1.0)
            t.wait_until("The distribution of r")
            self.play(FadeIn(side[2]), run_time=0.6)
            t.wait_until("The blue dots")
            self.play(Create(zline), LaggedStart(*[FadeIn(d, scale=0.5) for d in zd], lag_ratio=0.2),
                      FadeIn(side[0][1]), FadeIn(side[1]), run_time=1.2)

    def correlation_interval(self):
        self.slide("correlation-interval", "Build on the z scale, then map back",
                   book_section="s-variance-stabilising-transformations-three-more")
        ax = kit.axes([0, 1.0, 0.1], [0, 0.8, 0.1], width=6.6, height=4.2, x_numbers=[0, 0.2, 0.4, 0.6, 0.8, 1.0],
                      decimals=1, x_label=r"z")
        y_ticks(ax, [0, 0.2, 0.4, 0.6, 0.8], decimals=1, label=r"\rho = \tanh z")
        side = VGroup(
            kit.prose(r"$n = 40$ pairs, $r = 0.45$, $z = 0.485$.", size=th.SIZE_SMALL, width=4.6),
            kit.prose(rf"$z \pm 1.96/\sqrt{{n-3}}$: ${C_ZI[0]:.3f}$ to ${C_ZI[1]:.3f}$.", size=th.SIZE_SMALL,
                      width=4.6),
            kit.prose(rf"Mapped back: ${C_RI[0]:.3f}$ to ${C_RI[1]:.3f}$.", size=th.SIZE_SMALL, width=4.6,
                      color=self.color),
            kit.prose(rf"Wald on $r$: ${C_WALD[0]:.3f}$ to ${C_WALD[1]:.3f}$.", size=th.SIZE_SMALL, width=4.6,
                      color=th.BAD),
        ).arrange(DOWN, buff=0.32, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.7)
        self.place(group)
        curve = ax.plot(np.tanh, x_range=[0, 1.0, 0.01], color=th.INK_3, stroke_width=3)
        zbar = Line(ax.c2p(C_ZI[0], 0.02), ax.c2p(C_ZI[1], 0.02), color=self.color, stroke_width=7)
        zc = Dot(ax.c2p(C_Z, 0.02), radius=0.07, color=th.INK)
        guides = VGroup()
        for z in C_ZI:
            guides.add(DashedLine(ax.c2p(z, 0.02), ax.c2p(z, np.tanh(z)), color=self.color, stroke_width=1.8))
            guides.add(DashedLine(ax.c2p(z, np.tanh(z)), ax.c2p(0.02, np.tanh(z)), color=self.color, stroke_width=1.8))
        rbar = Line(ax.c2p(0.02, C_RI[0]), ax.c2p(0.02, C_RI[1]), color=self.color, stroke_width=7)
        rc = Dot(ax.c2p(0.02, C_R), radius=0.07, color=th.INK)
        wbar = Line(ax.c2p(0.07, C_WALD[0]), ax.c2p(0.07, C_WALD[1]), color=th.BAD, stroke_width=7)
        with self.narrate(
            "A study of 40 pairs finds a correlation of 0.45. "
            "Its Fisher z is 0.485. "
            "The interval is z plus or minus 1.96 over root n minus 3, symmetric on this axis. "
            "The hyperbolic tangent maps it back to the correlation scale. "
            "Its lower limit is 0.16. "
            "Its upper limit is 0.67. "
            "The interval reaches further below r than above it, because a correlation cannot pass 1. "
            "The red bar is the Wald interval on r. "
            "It is symmetric, so it ignores the skewness of r."
        ) as t:
            self.play(Create(ax), Create(curve), FadeIn(side[0]), run_time=1.0)
            t.wait_until("The interval is z")
            self.play(Create(zbar), FadeIn(zc), FadeIn(side[1]), run_time=0.8)
            t.wait_until("The hyperbolic tangent")
            self.play(Create(guides), run_time=1.2)
            t.wait_until("Its lower limit")
            self.play(Create(rbar), FadeIn(rc), FadeIn(side[2]), run_time=0.8)
            t.wait_until("The red bar")
            self.play(Create(wbar), FadeIn(side[3]), run_time=0.8)

    # Theme 5: rare events and uniformity ------------------------------------------------

    def rare_limit(self):
        self.slide("rare-limit", "Rare events: the limit is Poisson, not normal",
                   book_section="s-three-ways-the-large-sample-story-breaks")
        d = kit.Derivation([
            r"\binom nk p^k(1-p)^{n-k} &= \frac{n(n-1)\cdots(n-k+1)}{n^k}\cdot\frac{\lambda^k}{k!}\cdot"
            r"\Big(1 - \frac\lambda n\Big)^{n-k}",
            r"&\to 1 \cdot \frac{\lambda^k}{k!}\cdot e^{-\lambda} \qquad (p = \lambda/n,\ n \to \infty)",
        ])
        notes = kit.bullets([
            r"Fixed $p$, $n \to \infty$: the count is approximately normal.",
            r"$np = \lambda$ fixed: the count is Poisson, and stays skewed for every $n$.",
        ], size=th.SIZE_SMALL, width=10.5, marker_color=self.color)
        col = VGroup(d, notes).arrange(DOWN, buff=0.6, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "The fifth theme is rare events. "
            "The normal limit for a binomial count holds for a fixed p as n grows. "
            "But many real counts have a large n and a tiny p: defects, accidents, rare side effects. "
            "Let p shrink like λ over n, so the expected count λ stays fixed. "
            "Split the binomial probability into three factors. "
            "The first tends to one, and the last tends to e to the minus λ. "
            "The limit is the Poisson probability. "
            "In this regime the count never becomes normal, however large n is."
        ) as t:
            t.wait_until("The normal limit")
            self.play(FadeIn(notes[0], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("Split the binomial")
            self.play(d.show(0), run_time=1.2)
            t.wait_until("The limit is")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("In this regime")
            self.play(FadeIn(notes[1], shift=RIGHT * 0.15), run_time=0.6)

    def rare_bars(self):
        self.slide("rare-bars", "Two thousand prescriptions, three reactions expected",
                   book_section="s-three-ways-the-large-sample-story-breaks")
        ax = kit.axes([-3.5, 10.5, 1], [0, 0.27, 0.05], width=8.6, height=3.9, show_y_axis=False,
                      x_numbers=[-2, 0, 2, 4, 6, 8, 10], x_label=r"\text{reactions}")
        side = VGroup(
            kit.prose(r"$n = 2000$, $p = 0.0015$, $\lambda = 3$.", size=th.SIZE_SMALL, width=4.0),
            kit.prose(r"$P(X \ge 7)$:", size=th.SIZE_SMALL, width=4.0),
            kit.prose(rf"binomial ${RX_BIN7:.4f}$", size=th.SIZE_SMALL, width=4.0, color=self.color),
            kit.prose(rf"Poisson ${RX_POI7:.4f}$", size=th.SIZE_SMALL, width=4.0, color=th.ORANGE),
            kit.prose(rf"normal ${RX_NOR7:.4f}$", size=th.SIZE_SMALL, width=4.0, color=th.BAD),
            kit.prose(rf"Normal mass below $-0.5$: ${RX_NEG:.4f}$.", size=th.SIZE_SMALL, width=4.0, color=th.BAD),
        ).arrange(DOWN, buff=0.22, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.5)
        self.place(group)
        unit = ax.c2p(1, 0)[0] - ax.c2p(0, 0)[0]
        bars = VGroup()
        for k in range(11):
            pk = stats.binom.pmf(k, RX_N, RX_P)
            h = ax.c2p(k, pk)[1] - ax.c2p(k, 0)[1]
            bars.add(Rectangle(width=0.7 * unit, height=max(h, 1e-3), fill_color=self.color, fill_opacity=0.4,
                               stroke_color=self.color, stroke_width=1.5).move_to(ax.c2p(k, 0) + UP * h / 2))
        pdots = VGroup(*[Dot(ax.c2p(k, stats.poisson.pmf(k, RX_LAM)), radius=0.07, color=th.ORANGE)
                         for k in range(11)])
        normal = ax.plot(lambda v: stats.norm.pdf(v, RX_LAM, RX_SD), x_range=[-3.5, 10.5, 0.02], color=th.BAD,
                         stroke_width=3)
        neg = kit.tail(ax, normal, -3.5, -0.5, color=th.BAD, opacity=0.4)
        with self.narrate(
            "Here is a case. "
            "A pharmacy chain dispenses 2000 prescriptions of a drug. "
            "Each carries a small risk of a rare reaction, 0.0015. "
            "The expected count is 3. "
            "The bars are the exact binomial probabilities. "
            "The orange dots are Poisson, and you cannot tell them apart from the bars. "
            "The red curve is the normal approximation with the same mean and variance. "
            "It is symmetric where the counts are skewed, and it puts probability 0.022 on negative counts. "
            "Ask for the chance of at least 7 reactions. "
            "The exact answer is 0.033, and the Poisson agrees. "
            "The normal curve, even with a continuity correction, gives 0.022."
        ) as t:
            self.play(Create(ax), FadeIn(side[0]), run_time=0.8)
            t.wait_until("The bars are")
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.08), run_time=1.2)
            t.wait_until("The orange dots")
            self.play(LaggedStart(*[FadeIn(p, scale=0.5) for p in pdots], lag_ratio=0.08), run_time=1.0)
            t.wait_until("The red curve")
            self.play(Create(normal), run_time=1.0)
            t.wait_until("It is symmetric")
            self.play(FadeIn(neg), FadeIn(side[5]), run_time=0.8)
            t.wait_until("Ask for the chance")
            self.play(FadeIn(side[1]), run_time=0.5)
            t.wait_until("The exact answer")
            self.play(FadeIn(side[2]), FadeIn(side[3]), run_time=0.6)
            t.wait_until("The normal curve, even")
            self.play(FadeIn(side[4]), run_time=0.6)

    def _log_p_axes(self, lo_exp, width=8.4, height=4.0, ticks=None):
        """Axes with p on a log scale: the coordinate is log10(p) - lo_exp."""
        span = np.log10(0.5) - lo_exp
        ax = kit.axes([0, span, 10], [0, 1.0, 0.25], width=width, height=height, x_label=r"p \text{ (log scale)}")
        y_ticks(ax, [0, 0.25, 0.5, 0.75, 1.0], decimals=2, label=r"\text{coverage}")
        ax.x_title.shift(DOWN * 0.45)
        labs = VGroup()
        for p, tex in ticks:
            pt = ax.c2p(np.log10(p) - lo_exp, 0)
            labs.add(Line(pt + UP * 0.06, pt + DOWN * 0.06, color=th.INK_3, stroke_width=th.STROKE_AXIS))
            labs.add(kit.math_label(tex, size=th.SIZE_LABEL - 2, color=th.INK_3).next_to(pt, DOWN, buff=0.16))
        ax.add(labs)
        ax.lo_exp = lo_exp
        return ax

    def _cov_curve(self, ax, ps, cov, color, stroke=2.5):
        return polyline(ax, np.log10(ps) - ax.lo_exp, cov, color, stroke=stroke)

    def _wald_grid(self):
        if not hasattr(self, "_wg"):
            ps = np.logspace(-3.3, np.log10(0.5), 700)
            self._wg = (ps, *wald_wilson(W_N, ps))
        return self._wg

    def wald_coverage(self):
        self.slide("wald-coverage", "The Wald interval for a proportion",
                   book_section="s-uniformity-in-the-parameter")
        ps, wald, _ = self._wald_grid()
        ax = self._log_p_axes(-3.3, ticks=[(0.001, "0.001"), (0.01, "0.01"), (0.1, "0.1"), (0.5, "0.5")])
        f = kit.formula(r"\hat p \pm 1.96\sqrt{\hat p(1-\hat p)/n}", size=th.SIZE_MATH_SMALL)
        cap = kit.prose(r"$n = 200$; exact coverage, summed over every count.", size=th.SIZE_SMALL, width=None,
                        color=th.INK_3)
        head = VGroup(f, cap).arrange(RIGHT, buff=0.8)
        col = VGroup(head, ax).arrange(DOWN, buff=0.35)
        self.place(col)
        target = DashedLine(ax.c2p(0, 0.95), ax.c2p(ax.x_range[1], 0.95), color=th.INK_4, stroke_width=1.5)
        curve = self._cov_curve(ax, ps, wald, th.BAD)
        marks = VGroup()
        for p in (0.5, 0.1, 0.01, 0.005):
            c = wald_wilson(W_N, [p])[0][0]
            dot = Dot(ax.c2p(np.log10(p) + 3.3, c), radius=0.08, color=th.INK)
            marks.add(VGroup(dot, kit.math_label(f"{c:.3f}", size=th.SIZE_LABEL - 2, color=th.INK)
                             .next_to(dot, DOWN if p > 0.05 else RIGHT, buff=0.12)))
        with self.narrate(
            "The same failure hits one of the most common intervals in practice. "
            "For a proportion from 200 trials, the Wald interval is p hat plus or minus 1.96 standard errors. "
            "The red curve is its exact coverage, summed over every possible count, with p on a log scale. "
            "Near one half, it is close to 95 per cent. "
            "As p falls, the curve saws up and down and drifts lower. "
            "Move left to p equal to 0.01. "
            "There, coverage is about 87 per cent. "
            "Halve p again, and coverage falls to 63 per cent."
        ) as t:
            self.play(Create(ax), Write(f), FadeIn(cap), Create(target), run_time=1.0)
            t.wait_until("The red curve")
            self.play(Create(curve), run_time=2.0, rate_func=linear)
            t.wait_until("Near one half")
            self.play(FadeIn(marks[0]), run_time=0.5)
            t.wait_until("As p falls")
            self.play(FadeIn(marks[1]), run_time=0.5)
            t.wait_until("There, coverage")
            self.play(FadeIn(marks[2]), run_time=0.5)
            t.wait_until("Halve p again")
            self.play(FadeIn(marks[3]), run_time=0.5)

    def why_small_p(self):
        self.slide("why-small-p", "Why small p breaks the interval",
                   book_section="s-uniformity-in-the-parameter")
        f = kit.formula(r"\gamma = \frac{1 - 2p}{\sqrt{p(1-p)}}, \qquad P(\hat p = 0) = (1-p)^n",
                        size=th.SIZE_MATH_SMALL)
        rows = []
        for p in (0.1, 0.01, 0.005):
            g = bern_skew(p)
            z0 = (1 - p) ** W_N
            rows.append([f"${p}$", f"${g:.2f}$", f"${int(np.ceil((g / 0.2) ** 2))}$",
                         f"${z0:.3f}$" if z0 > 1e-3 else r"$< 0.001$"])
        tab = kit.table(rows, header=["$p$", r"$\gamma$", r"$n$ for skewness $0.2$", r"$P(\hat p = 0)$, $n = 200$"],
                        align="r", size=th.SIZE_SMALL)
        note = kit.prose(r"If $\hat p = 0$, the estimated standard error is $0$ and the interval is the single "
                         r"point $\{0\}$, which excludes the true $p$.", size=th.SIZE_SMALL, width=10.5,
                         color=th.INK_3)
        col = VGroup(f, tab, note).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "The first theme explains why. "
            "A single yes or no outcome has skewness one minus 2 p, over the root of p times one minus p. "
            "At p equal to 0.01, that is about 9.8. "
            "By the rule from the first theme, bringing the skewness of p hat down to the target needs about "
            "2400 trials. "
            "And something worse happens first. "
            "Take p equal to 0.005. "
            "The chance of seeing no successes at all is about 0.37. "
            "Then p hat is zero, and so is its estimated standard error. "
            "The interval collapses to the single point zero, which excludes the true p."
        ) as t:
            self.play(Write(f), run_time=1.2)
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(VGroup(*tab.cells[1])), run_time=0.7)
            t.wait_until("At p equal to 0.01")
            self.play(FadeIn(VGroup(*tab.cells[2][:3])), run_time=0.6)
            t.wait_until("Take p equal")
            self.play(FadeIn(VGroup(*tab.cells[3][:3])), run_time=0.6)
            t.wait_until("The chance of seeing")
            self.play(FadeIn(tab.cells[2][3]), FadeIn(tab.cells[3][3]), run_time=0.6)
            t.wait_until("The interval collapses")
            self.play(FadeIn(note), run_time=0.7)

    def wilson_fix(self):
        self.slide("wilson-fix", "An interval built another way",
                   book_section="s-uniformity-in-the-parameter")
        ps, wald, wil = self._wald_grid()
        ax = self._log_p_axes(-3.3, ticks=[(0.001, "0.001"), (0.01, "0.01"), (0.1, "0.1"), (0.5, "0.5")])
        leg = kit.legend([(r"\text{Wald}", th.BAD), (r"\text{Wilson}", self.color)])
        col = VGroup(ax, leg).arrange(RIGHT, buff=0.5)
        self.place(col)
        target = DashedLine(ax.c2p(0, 0.95), ax.c2p(ax.x_range[1], 0.95), color=th.INK_4, stroke_width=1.5)
        wc = self._cov_curve(ax, ps, wald, th.BAD, stroke=2)
        wc.set_stroke(opacity=0.5)
        sc = self._cov_curve(ax, ps, wil, self.color, stroke=2.5)
        imin = int(np.argmin(wil))
        dip = Dot(ax.c2p(np.log10(ps[imin]) + 3.3, wil[imin]), radius=0.08, color=self.color)
        lab = kit.label(f"Wilson's lowest: {wil.min():.2f}, at p = {ps[imin]:.4f}", size=th.SIZE_LABEL,
                        color=self.color)
        lab.next_to(ax.c2p(0.95, 0.3), RIGHT, buff=0)
        low = VGroup(dip, lab)
        self.add(ax, target, wc, leg[0])
        with self.narrate(
            "The cure is an interval built a different way. "
            "The Wilson interval inverts the score test, instead of plugging p hat into the standard error. "
            "It never collapses to a point. "
            "Its coverage, in blue, stays near 95 per cent for most of the range. "
            "Its lowest value on this range is about 84 per cent. "
            "That is one narrow dip, at p equal to 0.0009, where 200 trials give an expected count of only 0.18. "
            "Beyond p equal to 0.002, coverage stays above 89 per cent. "
            "The chapter on confidence intervals derives it and compares the alternatives."
        ) as t:
            t.wait_until("Its coverage, in blue")
            self.play(Create(sc), FadeIn(leg[1]), run_time=2.0, rate_func=linear)
            t.wait_until("Its lowest value")
            self.play(FadeIn(low), run_time=0.6)

    def pointwise_vs_uniform(self):
        self.slide("pointwise-vs-uniform", "Pointwise limits, uniform failure",
                   book_section="s-uniformity-in-the-parameter")
        lo_exp = -5.3
        ax = self._log_p_axes(lo_exp, width=8.0, ticks=[(1e-5, r"10^{-5}"), (1e-4, r"10^{-4}"), (1e-3, r"10^{-3}"),
                                                        (1e-2, r"10^{-2}"), (1e-1, r"10^{-1}")])
        ns = [200, 2000, 20000]
        cols = [th.BAD, th.ORANGE, self.color]
        ps = np.logspace(lo_exp, np.log10(0.5), 500)
        leg = kit.legend([(rf"n = {n:,}".replace(",", "{,}"), c) for n, c in zip(ns, cols)])
        note = kit.prose(r"For each fixed $p$, coverage $\to 0.95$. For each $n$, $\inf_p$ coverage $= 0$.",
                         size=th.SIZE_SMALL, width=3.8)
        side = VGroup(leg, note).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        col = VGroup(ax, side).arrange(RIGHT, buff=0.5)
        self.place(col)
        target = DashedLine(ax.c2p(0, 0.95), ax.c2p(ax.x_range[1], 0.95), color=th.INK_4, stroke_width=1.5)
        curves = [polyline(ax, np.log10(ps) - lo_exp, wald_wilson(n, ps)[0], c, stroke=2.2) for n, c in zip(ns, cols)]
        with self.narrate(
            "Here is the general lesson. "
            "For each fixed p, the Wald coverage tends to 95 per cent as n grows, by the central limit theorem and "
            "Slutsky's theorem. "
            "The curves for larger n show it: the region of good coverage spreads to the left. "
            "But every curve still dives towards zero as p approaches zero. "
            "For every n, the worst-case coverage is zero. "
            "The theorem is pointwise: the n it needs depends on p. "
            "A guarantee over a whole family needs uniform control, and a pointwise limit does not give it."
        ) as t:
            self.play(Create(ax), Create(target), run_time=0.8)
            t.wait_until("The curves for larger")
            for c, row in zip(curves, leg):
                self.play(Create(c), FadeIn(row), run_time=1.0, rate_func=linear)
            t.wait_until("For every n")
            self.play(FadeIn(note), run_time=0.7)

    # Close ------------------------------------------------------------------------------

    def checklist(self):
        self.slide("checklist", "Before you write ± 1.96 standard errors",
                   book_section="s-assumptions-and-when-they-fail")
        tab = kit.table(
            [
                [r"How skewed is the population?", r"$\hat\gamma/\sqrt n$; transform, or resample"],
                [r"Are the observations dependent?", r"batch means; an effective sample size"],
                [r"Is the target a function of several means?", r"the gradient and the full covariance"],
                [r"Does the variance depend on the parameter?", r"a variance-stabilising $g$"],
                [r"Is the event rare, or $p$ near $0$ or $1$?", r"Poisson; a Wilson interval"],
            ],
            header=["ask", "then use"], align=["l", "l"], size=th.SIZE_SMALL, row_gap=0.34,
        )
        self.place(tab)
        with self.narrate(
            "Here is the lecture as a checklist. "
            "Before you write plus or minus 1.96 standard errors, ask five questions. "
            "How skewed is the population? "
            "If gamma over root n is not small, transform or resample. "
            "Are the observations dependent? "
            "Then use batch means or an effective sample size. "
            "Is the target a function of several means? "
            "Then use the gradient with the full covariance matrix. "
            "Does the variance depend on the parameter? "
            "Then stabilise it first. "
            "And is the event rare? "
            "Then think Poisson, and use an interval that cannot collapse. "
            "Each question matches one theme of this lecture, in order. "
            "Two of them already broke coverage badly: thirty claims covered about 91 per cent, and the naive "
            "sensor interval covered about 59. "
            "Keep this list beside you the next time a report quotes a large sample as if size alone settled "
            "everything. "
            "Size helps, but only when you know what kind of size you have."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.6)
            for r, frag in zip(tab.cells[1:], ["How skewed", "Are the observations", "Is the target",
                                               "Does the variance", "And is the event"]):
                t.wait_until(frag)
                self.play(FadeIn(VGroup(*r)), run_time=0.6)
