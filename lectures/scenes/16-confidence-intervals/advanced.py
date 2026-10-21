"""Chapter 16, advanced undergraduate tier: confidence intervals in practice.

A longer lecture that follows the undergraduate pages and their deep file. It
teaches what neither the undergraduate lecture (pivots, coverage, the t, Wald,
Wilson, and variance intervals, duality, the assumptions as a list) nor the
postgraduate lecture (inverted tests, optimality, group pivots, credible sets,
confidence distributions) covers: the two other intervals for a proportion,
two samples and pairing, prediction intervals, counts and the choice of
scale, the damage from broken assumptions measured by simulation, and many
intervals at once.

Numbers (checked with numpy and scipy; every one is computed in this module):

- Foundations: battery lives 11.2, 10.4, 12.1, 9.8, 10.9, 11.6, 10.1, 11.3
  hours (n = 8): mean 10.925, s = 0.781, SE = 0.276, t_{7,0.025} = 2.365,
  interval (10.272, 11.578); the z interval would be (10.383, 11.467).
- Wald coverage at p = 0.2, n = 25: counts 3 to 9 cover, total 0.884.
- Four 95% intervals for 4 cracked of 25: Wald (0.016, 0.304), Wilson
  (0.064, 0.347), Agresti-Coull (0.058, 0.353), Clopper-Pearson (0.045, 0.361).
  z^2 = 3.841. Clopper-Pearson endpoints are the 0.025 quantile of
  Beta(4, 22) = 0.0454 and the 0.975 quantile of Beta(5, 21) = 0.3608; the
  tails P(X >= 4 | p = 0.0454) and P(X <= 4 | p = 0.3608) are both 0.025.
- Wilson centre (4/25 + z^2/50)/(1 + z^2/25) = 0.2053 with weight
  z^2/(25 + z^2) = 0.133 on 1/2; (4 + 2)/(25 + 4) = 0.207.
- Exact coverage, n = 25, p = 0.005, 0.010, ..., 0.995: averages Wald 0.868,
  Wilson 0.953, Agresti-Coull 0.961, Clopper-Pearson 0.975; Clopper-Pearson
  minimum 0.955 (at p = 0.21), Wilson minimum 0.882, Wald minimum 0.118.
- Zero of 25: Wald (0, 0); Wilson (0, 0.133); Agresti-Coull (-0.024, 0.158);
  Clopper-Pearson (0, 0.137) = 1 - 0.025^(1/25). One-sided: 1 - 0.05^(1/25) =
  0.113; rule of three 3/25 = 0.12.
- Two groups: A n = 12, mean 71.25, s = 7.94; B n = 8, mean 81.25, s = 15.60;
  difference 10.00. Variance pieces 5.26 and 30.42 (B is 85% of 35.68), SE =
  5.97. Pooled s_p^2 = 133.2, SE 5.27, t_{18,0.025} = 2.101, interval
  (-1.07, 21.07). Welch nu = 9.45, t = 2.246, interval (-3.41, 23.41).
  nu lies between min(n) - 1 = 7 and n1 + n2 - 2 = 18.
- Coverage of nominal 95% intervals for a difference, 100,000 samples each
  (seeds 1621, 1622, 1623): n = 5 with sd 4 against n = 20 with sd 1: pooled
  0.687, Welch 0.946. n = 20 with sd 4 against n = 5 with sd 1: pooled 0.999,
  Welch 0.951. n = 10 each with sd 2 and 1: pooled 0.945, Welch 0.949.
- Paired, 8 subjects, mean change 2.81, SD of changes 0.854, SE 0.302, margin
  0.714, interval (2.10, 3.52). Treated as two independent samples the SE is
  3.83 and the margin 8.23. Correlation of before and after 0.996.
- Sachets, n = 10, 49.89 g, s = 2.156: confidence interval (48.35, 51.43),
  prediction interval (44.77, 55.01), t_{9,0.025} = 2.262, sqrt(1 + 1/10) =
  1.049. Half-width in units of s: n = 5: 1.24 and 3.04; 10: 0.72 and 2.37;
  20: 0.47 and 2.14; 100: 0.20 and 1.99; 1000: 0.06 and 1.96.
- Prediction simulation (seed 1631, 20,000 samples of n = 10 from N(50, 3^2)):
  the next value falls inside the confidence interval 48.7% of the time and
  inside the prediction interval 94.9% of the time.
- Faults: 11 in 4 weeks, rate 2.75 per week. Raw (1.12, 4.38); square root
  (1.36, 4.62); log (1.52, 4.97); exact (1.37, 4.92); likelihood ratio
  (1.43, 4.71), cut-off chi2_{1,0.05} = 3.841. Two faults: raw (-0.19, 1.19),
  exact (0.06, 1.81).
- Exact variance of sqrt(X) for Poisson mean 2, 5, 10, 20, 50: 0.390, 0.286,
  0.261, 0.255, 0.252 (limit 0.25), while Var(X) = mean.
- Exact coverage over mean 2 to 40, step 0.1: averages raw 0.932, log 0.952,
  square root 0.945, exact 0.963; exact minimum 0.951.
- Exponential population, 100,000 samples of the t interval for the mean:
  n = 10 covers 89.9% (9.7% wholly below, 0.4% wholly above); n = 40 covers
  93.2%. Correlation of x-bar and s at n = 10: 0.76 (normal: 0.00).
- Chi-square interval for sigma^2, exponential population: n = 20 covers
  73.0%, n = 100 69.1%, n = 1000 67.7%; normal about 94.9% throughout. Excess
  kurtosis gives mu_4 = 9 sigma^4, SD of S^2 is 2 times the assumed, limit
  2 Phi(0.98) - 1 = 0.673.
- Clustering: 20 classrooms of 5, intra-class correlation 0.2, design effect
  1.8; the independent t interval covers 85.5% (theory 2 Phi(1.96/sqrt(1.8)) -
  1 = 0.856); the t interval on the 20 cluster means covers 95.1%.
- Ten intervals at once: 0.95^10 = 0.599; Bonferroni 0.05/20 tail gives
  z = 2.807 and 0.995^10 = 0.951; simulation 59.8% and 95.1%.
"""

from manim import *
from scipy import optimize, stats

import kit
from kit import theme as th

# Data and checked numbers ------------------------------------------------------

Z = stats.norm.ppf(0.975)
Z2 = Z**2

BAT = np.array([11.2, 10.4, 12.1, 9.8, 10.9, 11.6, 10.1, 11.3])
BAT_N = BAT.size
BAT_M = BAT.mean()
BAT_S = BAT.std(ddof=1)
BAT_SE = BAT_S / np.sqrt(BAT_N)
T7 = stats.t.ppf(0.975, BAT_N - 1)

N_SCR, X_SCR = 25, 4  # phone screens tested, cracked


def wald(x, n):
    x = np.asarray(x, float)
    p = x / n
    h = Z * np.sqrt(p * (1 - p) / n)
    return p - h, p + h


def wilson(x, n):
    x = np.asarray(x, float)
    p = x / n
    c = (p + Z2 / (2 * n)) / (1 + Z2 / n)
    h = Z / (1 + Z2 / n) * np.sqrt(p * (1 - p) / n + Z2 / (4 * n**2))
    return c - h, c + h


def agresti(x, n):
    x = np.asarray(x, float)
    p = (x + Z2 / 2) / (n + Z2)
    h = Z * np.sqrt(p * (1 - p) / (n + Z2))
    return p - h, p + h


def clopper(x, n):
    x = np.asarray(x, float)
    lo = np.where(x == 0, 0.0, stats.beta.ppf(0.025, np.maximum(x, 1e-9), n - x + 1))
    hi = np.where(x == n, 1.0, stats.beta.ppf(0.975, x + 1, np.maximum(n - x, 1e-9)))
    return lo, hi


def coverage(rule, n, p):
    x = np.arange(n + 1)
    lo, hi = rule(x, n)
    return stats.binom.pmf(x, n, p)[(lo <= p) & (p <= hi)].sum()


RULES = {"Wald": wald, "Wilson": wilson, "AC": agresti, "CP": clopper}
FOUR = {k: tuple(float(v) for v in f(X_SCR, N_SCR)) for k, f in RULES.items()}
WALD_COVER_X = [x for x in range(N_SCR + 1) if wald(x, N_SCR)[0] <= 0.2 <= wald(x, N_SCR)[1]]
WALD_COVER_02 = coverage(wald, N_SCR, 0.2)
P_L = float(stats.beta.ppf(0.025, X_SCR, N_SCR - X_SCR + 1))
P_U = float(stats.beta.ppf(0.975, X_SCR + 1, N_SCR - X_SCR))
W_WEIGHT = Z2 / (N_SCR + Z2)
W_CENTRE = (X_SCR / N_SCR + Z2 / (2 * N_SCR)) / (1 + Z2 / N_SCR)
PS = np.arange(0.005, 0.9951, 0.005)
COV25 = {k: np.array([coverage(f, N_SCR, p) for p in PS]) for k, f in RULES.items()}
ZERO = {k: tuple(float(v) for v in f(0, N_SCR)) for k, f in RULES.items()}
ZERO_ONE_SIDED = 1 - 0.05 ** (1 / N_SCR)

# Two samples
GA = np.array([72, 65, 80, 58, 77, 69, 84, 61, 74, 70, 66, 79.0])
GB = np.array([75, 92, 60, 98, 85, 70, 103, 67.0])
NA, NB = GA.size, GB.size
DIFF = GB.mean() - GA.mean()
VA, VB = GA.var(ddof=1) / NA, GB.var(ddof=1) / NB
SE_D = float(np.sqrt(VA + VB))
NU = (VA + VB) ** 2 / (VA**2 / (NA - 1) + VB**2 / (NB - 1))
T_NU = stats.t.ppf(0.975, NU)
SP2 = ((NA - 1) * GA.var(ddof=1) + (NB - 1) * GB.var(ddof=1)) / (NA + NB - 2)
SE_POOL = float(np.sqrt(SP2 * (1 / NA + 1 / NB)))
T18 = stats.t.ppf(0.975, NA + NB - 2)


def two_sample_cover(n1, s1, n2, s2, seed, reps=100_000):
    g = kit.rng(seed)
    x = g.normal(0, s1, (reps, n1))
    y = g.normal(0, s2, (reps, n2))
    m = x.mean(1) - y.mean(1)
    a, b = x.var(1, ddof=1), y.var(1, ddof=1)
    sp = ((n1 - 1) * a + (n2 - 1) * b) / (n1 + n2 - 2)
    pooled = np.abs(m) <= stats.t.ppf(0.975, n1 + n2 - 2) * np.sqrt(sp * (1 / n1 + 1 / n2))
    v1, v2 = a / n1, b / n2
    nu = (v1 + v2) ** 2 / (v1**2 / (n1 - 1) + v2**2 / (n2 - 1))
    welch = np.abs(m) <= stats.t.ppf(0.975, nu) * np.sqrt(v1 + v2)
    return float(pooled.mean()), float(welch.mean())


SCEN = [
    ("small group noisy", (5, 4, 20, 1), two_sample_cover(5, 4, 20, 1, 1621)),
    ("big group noisy", (20, 4, 5, 1), two_sample_cover(20, 4, 5, 1, 1622)),
    ("equal sizes", (10, 2, 10, 1), two_sample_cover(10, 2, 10, 1, 1623)),
]

BEFORE = np.array([62, 75, 58, 81, 69, 72, 66, 78.0])
EFFECT = np.array([3.1, 2.2, 4.0, 1.5, 3.3, 2.0, 2.8, 3.6])
AFTER = BEFORE + EFFECT
CHG = AFTER - BEFORE
PN = BEFORE.size
CHG_SE = CHG.std(ddof=1) / np.sqrt(PN)
CHG_MARGIN = stats.t.ppf(0.975, PN - 1) * CHG_SE
_ua, _ub = BEFORE.var(ddof=1) / PN, AFTER.var(ddof=1) / PN
UNP_SE = float(np.sqrt(_ua + _ub))
UNP_NU = (_ua + _ub) ** 2 / (_ua**2 / (PN - 1) + _ub**2 / (PN - 1))
UNP_MARGIN = stats.t.ppf(0.975, UNP_NU) * UNP_SE
CORR_BA = float(np.corrcoef(BEFORE, AFTER)[0, 1])

# Prediction
SAC = np.array([48.2, 51.6, 47.1, 53.4, 49.8, 50.5, 46.9, 52.3, 50.1, 49.0])
SN = SAC.size
SM, SS = SAC.mean(), SAC.std(ddof=1)
ST = stats.t.ppf(0.975, SN - 1)
CI = (SM - ST * SS / np.sqrt(SN), SM + ST * SS / np.sqrt(SN))
PI = (SM - ST * SS * np.sqrt(1 + 1 / SN), SM + ST * SS * np.sqrt(1 + 1 / SN))


def pred_mult(n):
    t = stats.t.ppf(0.975, n - 1)
    return t / np.sqrt(n), t * np.sqrt(1 + 1 / n)


def _pred_sim(seed, reps=20_000, n=10):
    g = kit.rng(seed)
    x = g.normal(50, 3, (reps, n))
    new = g.normal(50, 3, reps)
    m, s = x.mean(1), x.std(1, ddof=1)
    t = stats.t.ppf(0.975, n - 1)
    return float(np.mean(np.abs(new - m) <= t * s / np.sqrt(n))), float(
        np.mean(np.abs(new - m) <= t * s * np.sqrt(1 + 1 / n))
    )


PRED_CI_COVER, PRED_PI_COVER = _pred_sim(1631)

# Counts
X_F, T_F = 11, 4
LAM = X_F / T_F
RAW = ((X_F - Z * np.sqrt(X_F)) / T_F, (X_F + Z * np.sqrt(X_F)) / T_F)
SQRT = (((np.sqrt(X_F) - Z / 2) ** 2) / T_F, ((np.sqrt(X_F) + Z / 2) ** 2) / T_F)
LOGI = (np.exp(np.log(X_F) - Z / np.sqrt(X_F)) / T_F, np.exp(np.log(X_F) + Z / np.sqrt(X_F)) / T_F)
EXACT = (stats.chi2.ppf(0.025, 2 * X_F) / 2 / T_F, stats.chi2.ppf(0.975, 2 * X_F + 2) / 2 / T_F)
CUT = stats.chi2.ppf(0.95, 1)


def _dev(lam):
    mu = T_F * lam
    return 2 * (X_F * np.log(X_F / mu) - (X_F - mu))


LR = (optimize.brentq(lambda v: _dev(v) - CUT, 0.01, LAM), optimize.brentq(lambda v: _dev(v) - CUT, LAM, 20))
X_SMALL = 2
RAW_SMALL = ((X_SMALL - Z * np.sqrt(X_SMALL)) / T_F, (X_SMALL + Z * np.sqrt(X_SMALL)) / T_F)
EXACT_SMALL = (stats.chi2.ppf(0.025, 2 * X_SMALL) / 2 / T_F, stats.chi2.ppf(0.975, 2 * X_SMALL + 2) / 2 / T_F)


def pois_var_sqrt(mu):
    k = np.arange(0, int(mu + 14 * np.sqrt(mu) + 40))
    pm = stats.poisson.pmf(k, mu)
    e1 = (pm * np.sqrt(k)).sum()
    return float((pm * k).sum() - e1**2)


def pois_rule(x, meth):
    x = np.asarray(x, float)
    with np.errstate(all="ignore"):
        if meth == "raw":
            return x - Z * np.sqrt(x), x + Z * np.sqrt(x)
        if meth == "sqrt":
            return np.where(np.sqrt(x) > Z / 2, (np.sqrt(x) - Z / 2) ** 2, 0.0), (np.sqrt(x) + Z / 2) ** 2
        if meth == "log":
            lo, hi = np.exp(np.log(x) - Z / np.sqrt(x)), np.exp(np.log(x) + Z / np.sqrt(x))
            return np.where(x > 0, lo, 0.0), np.where(x > 0, hi, 0.0)
        lo = np.where(x > 0, stats.chi2.ppf(0.025, 2 * np.maximum(x, 1)) / 2, 0.0)
        return lo, stats.chi2.ppf(0.975, 2 * x + 2) / 2


def pois_cover(meth, mu):
    xs = np.arange(0, int(mu + 12 * np.sqrt(mu) + 30))
    lo, hi = pois_rule(xs, meth)
    return float(stats.poisson.pmf(xs, mu)[(lo <= mu) & (mu <= hi)].sum())


MUS = np.arange(2.0, 40.001, 0.1)
PCOV = {m: np.array([pois_cover(m, u) for u in MUS]) for m in ("raw", "sqrt", "log", "exact")}

# Broken assumptions
T10 = stats.t.ppf(0.975, 9)


def _exp_t(n, seed, reps=100_000):
    g = kit.rng(seed)
    x = g.exponential(1, (reps, n))
    m, s = x.mean(1), x.std(1, ddof=1)
    h = stats.t.ppf(0.975, n - 1) * s / np.sqrt(n)
    return float(np.mean((m - h <= 1) & (1 <= m + h))), float(np.mean(m + h < 1)), float(np.mean(m - h > 1))


EXP_T = {10: _exp_t(10, 1651), 40: _exp_t(40, 1652)}


def _corr(gen, seed, reps=100_000):
    x = gen(kit.rng(seed), (reps, 10))
    return float(np.corrcoef(x.mean(1), x.std(1, ddof=1))[0, 1])


CORR_EXP = _corr(lambda g, sh: g.exponential(1, sh), 1653)
CORR_NORM = _corr(lambda g, sh: g.normal(1, 1, sh), 1654)


def _var_cover(n, gen, truth, seed, reps):
    g = kit.rng(seed)
    hit, done = 0, 0
    while done < reps:
        k = min(5000, reps - done)
        s2 = gen(g, (k, n)).var(1, ddof=1)
        lo = (n - 1) * s2 / stats.chi2.ppf(0.975, n - 1)
        hi = (n - 1) * s2 / stats.chi2.ppf(0.025, n - 1)
        hit += int(np.sum((lo <= truth) & (truth <= hi)))
        done += k
    return hit / reps


VAR_N = [(20, 100_000, 1661), (100, 100_000, 1662), (1000, 20_000, 1663)]
VAR_EXP = {n: _var_cover(n, lambda g, sh: g.exponential(1, sh), 1.0, sd, r) for n, r, sd in VAR_N}
VAR_NORM = {n: _var_cover(n, lambda g, sh: g.normal(0, 1, sh), 1.0, sd + 10, r) for n, r, sd in VAR_N}
VAR_LIMIT = 2 * stats.norm.cdf(Z / 2) - 1


def _cluster(seed, reps=50_000, k=20, m=5, rho=0.2, chunk=5_000):
    g = kit.rng(seed)
    n = k * m
    hit_i = hit_c = 0
    for _ in range(reps // chunk):
        cl = g.normal(0, np.sqrt(rho), (chunk, k, 1))
        x = cl + g.normal(0, np.sqrt(1 - rho), (chunk, k, m))
        flat = x.reshape(chunk, n)
        h = stats.t.ppf(0.975, n - 1) * flat.std(1, ddof=1) / np.sqrt(n)
        hit_i += int(np.sum(np.abs(flat.mean(1)) <= h))
        cm = x.mean(2)
        hc = stats.t.ppf(0.975, k - 1) * cm.std(1, ddof=1) / np.sqrt(k)
        hit_c += int(np.sum(np.abs(cm.mean(1)) <= hc))
    done = (reps // chunk) * chunk
    return hit_i / done, hit_c / done


DEFF = 1 + (5 - 1) * 0.2
CL_IND, CL_MEANS = _cluster(1671)
CL_THEORY = 2 * stats.norm.cdf(Z / np.sqrt(DEFF)) - 1


def _ten(seed, reps=100_000):
    """Ten independent sample means of n = 20 from N(0, 1); each mean is N(0, 1/20)."""
    g = kit.rng(seed)
    x = g.normal(0, 1 / np.sqrt(20), (reps, 10))
    z_b = stats.norm.ppf(1 - 0.05 / 20)
    return (float(np.mean(np.all(np.abs(x) <= Z / np.sqrt(20), axis=1))),
            float(np.mean(np.all(np.abs(x) <= z_b / np.sqrt(20), axis=1))), z_b)


TEN_PLAIN, TEN_BONF, Z_BONF = _ten(1681)


# Drawing helpers -------------------------------------------------------------


def interval_bar(ax, lo, hi, y, color, stroke=6, cap=0.12):
    """An interval drawn at height y over an axis, with end caps."""
    a, b = ax.c2p(lo, y), ax.c2p(hi, y)
    return VGroup(Line(a, b, color=color, stroke_width=stroke),
                  Line(a + DOWN * cap, a + UP * cap, color=color, stroke_width=stroke),
                  Line(b + DOWN * cap, b + UP * cap, color=color, stroke_width=stroke))


def polyline(ax, xs, ys, color, stroke=3.0, lo=0.0, top=None):
    """Runs of the points (xs, ys) that fall inside [lo, top], drawn as corners.

    The axes were built with y running from 0 to top - lo, so y is shifted by lo.
    """
    top = ax.y_range[1] + lo if top is None else top
    group = VGroup()
    run = []
    for x, y in zip(xs, ys):
        if lo <= y <= top:
            run.append(ax.c2p(x, y - lo))
        else:
            if len(run) > 1:
                seg = VMobject(color=color, stroke_width=stroke)
                seg.set_points_as_corners(run)
                group.add(seg)
            run = []
    if len(run) > 1:
        seg = VMobject(color=color, stroke_width=stroke)
        seg.set_points_as_corners(run)
        group.add(seg)
    return group


def shifted_axes(x_range, lo, hi, step, width, height, x_numbers=None, y_ticks=(), decimals=0, y_decimals=2,
                 x_label=None):
    """Axes whose vertical range starts at `lo` rather than 0 (y is drawn as y - lo)."""
    ax = kit.axes(x_range, [0, hi - lo, step], width=width, height=height, x_numbers=x_numbers,
                  x_label=x_label, decimals=decimals)
    for v in y_ticks:
        n = kit.math_label(f"{v:.{y_decimals}f}", size=th.SIZE_LABEL - 2, color=th.INK_3)
        n.next_to(ax.c2p(x_range[0], v - lo), LEFT, buff=0.14)
        ax.add(n)
    ax.lo = lo
    return ax


def pmf_bars(ax, xs, heights, colors, frac=0.86, opacity=0.85):
    out = VGroup()
    for x, h, c in zip(xs, heights, colors):
        a, b = ax.c2p(x - frac / 2, 0), ax.c2p(x + frac / 2, h)
        r = Rectangle(width=b[0] - a[0], height=max(b[1] - a[1], 1e-3), fill_color=c, fill_opacity=opacity,
                      stroke_width=0)
        r.move_to([(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 0])
        out.add(r)
    return out


def fmt(v, d=2):
    return f"{v:.{d}f}"


def sfmt(v, d=2):
    """A number for narration: a negative is spoken as minus."""
    return f"minus {abs(v):.{d}f}" if v < 0 else f"{v:.{d}f}"


def pct(v):
    return f"{100 * v:.0f} percent"


def pair(lo, hi, d=2):
    return f"{lo:.{d}f} to {hi:.{d}f}"


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "Confidence intervals, in practice. "
                "How do you report a guess together with how wrong it might be, when the textbook recipe "
                "does not quite fit?"
            )
        )
        self.recap()
        self.rebuild_t()
        self.coverage_sum()
        self.plan()
        # Proportions.
        self.prop_four()
        self.cp_tails()
        self.beta_link()
        self.cp_endpoints()
        self.wilson_centre()
        self.ac_rule()
        self.coverage_four()
        self.cp_slack()
        self.zero_events()
        self.choose_prop()
        # Two samples.
        self.two_data()
        self.diff_variance()
        self.pooled()
        self.welch_nu()
        self.welch_result()
        self.pooled_fails()
        self.paired()
        # Prediction.
        self.pi_question()
        self.pi_derive()
        self.pi_shrink()
        self.pi_sim()
        # Counts and scales.
        self.count_data()
        self.raw_fails()
        self.sqrt_scale()
        self.log_scale()
        self.exact_gamma()
        self.five_bars()
        self.count_coverage()
        self.scale_rule()
        # Broken assumptions.
        self.skew_t()
        self.skew_why()
        self.kurt_variance()
        self.kurt_why()
        self.cluster_draw()
        self.cluster_fix()
        self.many_intervals()
        # Choosing and reporting.
        self.which_interval()
        self.reporting()
        self.closing_slide(
            [
                r"Proportions: Wilson by default, Clopper-Pearson for a guarantee.",
                r"Two samples: Welch; pair when the data are paired.",
                r"The next value needs a prediction interval, not a confidence interval.",
                r"Counts: build the interval on a scale where the variance is steady.",
                r"Check the assumptions; ten intervals need a wider cut-off.",
            ],
            narration=(
                "Here is what to keep. "
                "For a proportion, use Wilson by default, and Clopper-Pearson when you need a guarantee. "
                "For two samples, use Welch's interval, and pair the data when they are paired. "
                "If you want to cover the next observation, build a prediction interval, because a confidence "
                "interval for the mean misses it about half the time, or more. "
                "For counts, build the interval on a scale where the variance does not depend on the rate. "
                "And test your assumptions before you trust the label: skew, heavy tails, and clustering each "
                "lower the real coverage, and ten intervals at once need a wider cut-off. "
                "The next chapter holds the parameter as uncertain instead of the interval, and asks what "
                "changes."
            ),
            stepping_up=(
                r"The postgraduate lecture proves why inverting a test gives a valid set, and asks which valid "
                r"set is the best."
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
            panel = RoundedRectangle(width=4.15, height=4.4, corner_radius=0.12,
                                     fill_color=th.tint(color, 0.10 if filled else 0.05), fill_opacity=1,
                                     stroke_color=color if filled else th.RULE, stroke_width=2.5 if filled else 1.5)
            col.move_to(panel).align_to(panel, UP).shift(DOWN * 0.3)
            col.align_to(panel, LEFT).shift(RIGHT * 0.22)
            return VGroup(panel, col)

        ug = card("Undergraduate lecture", th.tier_color("undergrad"),
                  r"Pivots and the three-step recipe; coverage as a property of the method; the $t$, Wald, "
                  r"Wilson, and variance intervals; an interval as the values a test keeps.")
        pg = card("Postgraduate lecture", th.tier_color("postgrad"),
                  r"Confidence sets as inverted tests; most accurate sets; pivots from group structure; credible "
                  r"sets; confidence distributions; where the conditions bite.")
        me = card("This lecture", self.color,
                  r"Fresh ground: Clopper-Pearson and Agresti-Coull; two samples and pairing; prediction intervals; "
                  r"counts and scale; broken assumptions, measured; many intervals at once.", filled=True)
        tallest = max(c[1].height for c in (ug, pg, me)) + 0.6
        for c in (ug, pg, me):
            c[0].stretch_to_fit_height(tallest)
            c[1].align_to(c[0], UP).shift(DOWN * 0.3)
        row = VGroup(ug, pg, me).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        foot = kit.prose(r"\textit{Unsure of the basics? Watch the undergraduate slides ``Three steps that never change'' "
                         r"and ``Where the Wald interval breaks'' first.}", size=th.SIZE_LABEL, color=th.INK_3,
                         width=12.4)
        col = VGroup(row, foot).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "Here is where this lecture sits. "
            "The undergraduate lecture builds intervals from pivots, shows what coverage means, and covers the t, "
            "Wald, Wilson, and variance intervals, and the link between an interval and a test. "
            "The postgraduate lecture proves that inverting tests gives valid sets, asks which set is best, and "
            "compares confidence with credible sets. "
            "This lecture covers material neither of them does. "
            "It is about the intervals you reach for when the textbook case does not fit: a better interval for a "
            "proportion, two samples and paired data, an interval for the next observation, counts, and what "
            "really happens to coverage when an assumption fails. "
            "If the pivot recipe is unfamiliar, watch the undergraduate slide, Three steps that never change, "
            "first. "
            "And if the Wald interval is unfamiliar, watch the slide on where it breaks."
        ) as t:
            t.wait_until("The undergraduate lecture builds")
            self.play(FadeIn(ug, shift=UP * 0.1), run_time=0.8)
            t.wait_until("The postgraduate lecture proves")
            self.play(FadeIn(pg, shift=UP * 0.1), run_time=0.8)
            t.wait_until("This lecture covers")
            self.play(FadeIn(me, shift=UP * 0.1), run_time=0.8)
            t.wait_until("If the pivot recipe")
            self.play(FadeIn(foot), run_time=0.8)

    def rebuild_t(self):
        self.slide("rebuild-t", "A t interval, rebuilt in one line", book_section="s-pivotal-quantities-the-general-recipe")
        line = kit.axes([9.5, 12.5, 0.5], [0, 1, 1], width=6.4, height=0.6, show_y_axis=False,
                        x_numbers=[10, 11, 12], decimals=0)
        dots = VGroup(*[Dot(line.c2p(v, 0.45), radius=0.09, color=self.colors[1]) for v in BAT])
        lo, hi = BAT_M - T7 * BAT_SE, BAT_M + T7 * BAT_SE
        bar = interval_bar(line, lo, hi, 1.6, self.color)
        mean_dot = Dot(line.c2p(BAT_M, 1.6), radius=0.1, color=self.color)
        tag = kit.prose(r"Battery lives of 8 phones, in hours", size=th.SIZE_LABEL, color=th.INK_3, width=None)
        steps = kit.Derivation(
            [
                rf"\bar x &= {BAT_M:.3f}, \quad s = {BAT_S:.3f}",
                rf"\text{{SE}} &= s/\sqrt{{8}} = {BAT_SE:.3f}",
                rf"t_{{7,0.025}} &= {T7:.3f}",
                rf"&\Rightarrow\ ({lo:.2f},\ {hi:.2f})",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        left = VGroup(tag, VGroup(line, dots, bar, mean_dot)).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(left, steps).arrange(RIGHT, buff=0.8)
        self.place(row)
        with self.narrate(
            "You need one thing from the undergraduate lecture before you start, so here it is on a fresh example. "
            "Eight phones run a battery test, and last between 9.8 and 12.1 hours. "
            f"The mean is {fmt(BAT_M)} hours, and the standard deviation is {fmt(BAT_S)}. "
            f"Divide by root 8 and the standard error is {fmt(BAT_SE)}. "
            f"With 7 degrees of freedom the cut-off is {fmt(T7)}. "
            f"So the 95 percent interval runs from {fmt(lo)} to {fmt(hi)} hours. "
            "Every interval in this lecture is the same move: an estimate, a standard error, and a cut-off. "
            "What changes is where the standard error and the cut-off come from."
        ) as t:
            self.play(Create(line), FadeIn(tag), run_time=0.8)
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in dots], lag_ratio=0.15), run_time=1.2)
            t.wait_until("The mean is")
            self.play(steps.show(0), FadeIn(mean_dot, scale=0.5), run_time=0.9)
            t.wait_until("Divide by root")
            self.play(steps.show(1), run_time=0.8)
            t.wait_until("With 7 degrees")
            self.play(steps.show(2), run_time=0.8)
            t.wait_until("So the 95 percent")
            self.play(steps.show(3), GrowFromCenter(bar), run_time=1.0)

    def coverage_sum(self):
        self.slide("coverage-sum", "Coverage is a sum you can compute", book_section="s-computing-coverage-exactly")
        ks = np.arange(0, 15)
        pm = stats.binom.pmf(ks, N_SCR, 0.2)
        ax = kit.axes([-0.5, 14.5, 1], [0, 0.21, 0.05], width=8.2, height=3.7, show_y_axis=False,
                      x_numbers=[0, 2, 4, 6, 8, 10, 12, 14], x_label="x")
        cols = [th.GOOD if k in WALD_COVER_X else th.INK_4 for k in ks]
        bars = pmf_bars(ax, ks, pm, cols)
        cap = kit.label("count of cracked screens out of 25, true p = 0.2", size=th.SIZE_LABEL, color=th.INK_3)
        plot = VGroup(ax, bars)
        cap.next_to(plot, UP, buff=0.25).align_to(plot, LEFT)
        f = kit.formula(r"C_n(p) = \sum_{x=0}^{n} \binom{n}{x} p^x (1-p)^{n-x}\,\mathbf 1\{p \in (L(x), U(x))\}",
                        size=th.SIZE_MATH_SMALL)
        res = kit.prose(rf"Counts $3$ to $9$ cover $p = 0.2$. Their probabilities add to ${WALD_COVER_02:.3f}$.",
                        size=th.SIZE_SMALL, color=th.INK_2, width=None)
        col = VGroup(VGroup(cap, plot), f, res).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "The second tool is a way to measure coverage exactly, with no simulation. "
            "Suppose 25 phone screens are tested, and the true cracking rate is 0.2. "
            "The count of cracked screens follows a binomial distribution, drawn here as bars. "
            "For each count, build the Wald interval around that count over 25. "
            "The green bars are the counts whose interval contains 0.2, which are 3 to 9. "
            "The grey bars are the counts that miss. "
            "Add up the green probabilities and the coverage of the Wald interval is "
            f"{pct(WALD_COVER_02)}, not 95. "
            "That sum is the formula on the slide, and we will use it for every proportion interval in the "
            "next section."
        ) as t:
            self.play(Create(ax), FadeIn(cap), run_time=0.9)
            t.wait_until("The count of cracked")
            self.play(FadeIn(bars, lag_ratio=0.04), run_time=1.4)
            t.wait_until("For each count")
            self.play(Write(f), run_time=1.4)
            t.wait_until("The green bars")
            self.play(Indicate(VGroup(*[bars[k] for k in WALD_COVER_X]), color=th.GOOD, scale_factor=1.05),
                      run_time=1.2)
            t.wait_until("Add up the green")
            self.play(FadeIn(res), run_time=0.8)

    def plan(self):
        self.slide("plan", "Six questions the textbook skips", book_section="s-what-you-already-know")
        rows = kit.bullets(
            [
                r"What do the other two intervals for a proportion do, and when do you want them?",
                r"How do you build an interval for a difference of two means, and why pair?",
                r"What if you want to cover the next observation, not the mean?",
                r"How should you build an interval for a count?",
                r"How badly does coverage fail when an assumption does?",
                r"What happens when you report ten intervals at once?",
            ],
            size=th.SIZE_BODY,
            width=11.5,
            marker_color=self.color,
        )
        foot = kit.prose(r"\textit{Each answer comes with a simulation or an exact calculation, not an assertion.}",
                         size=th.SIZE_SMALL, color=th.INK_3, width=None)
        col = VGroup(rows, foot).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Six questions organise the rest of the lecture. "
            "First, what do the other two intervals for a proportion do, and when do you want them? "
            "Second, how do you build an interval for the difference of two means, and why pair the data? "
            "Third, what if you want to cover the next observation instead of the mean? "
            "Fourth, how should you build an interval for a count? "
            "Fifth, how badly does coverage fail when an assumption fails? "
            "Sixth, what happens when you report ten intervals at once? "
            "Each answer comes with a simulation or an exact calculation, so you see the property instead of "
            "taking it on trust."
        ) as t:
            for row, frag in zip(rows, ["First, what", "Second, how", "Third, what", "Fourth, how", "Fifth, how",
                                        "Sixth, what"]):
                t.wait_until(frag)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("Each answer comes")
            self.play(FadeIn(foot), run_time=0.6)

    # Proportions -------------------------------------------------------------

    def prop_four(self):
        self.slide("prop-four", "Four intervals, one count", book_section="s-deriving-the-wilson-interval-and-two-relatives")
        ax = kit.axes([0, 0.5, 0.1], [0, 4.6, 1], width=8.4, height=3.5, show_y_axis=False,
                      x_numbers=[0, 0.1, 0.2, 0.3, 0.4, 0.5], decimals=1)
        names = [("Wald", th.BAD), ("Wilson", self.colors[0]), ("AC", self.colors[1]), ("CP", self.colors[2])]
        bars = VGroup()
        labs = VGroup()
        for i, (k, c) in enumerate(names):
            y = 3.9 - i * 1.05
            lo, hi = FOUR[k]
            bars.add(interval_bar(ax, lo, hi, y, c))
            full = {"Wald": "Wald", "Wilson": "Wilson", "AC": "Agresti-Coull", "CP": "Clopper-Pearson"}[k]
            labs.add(kit.label(f"{full}  ({lo:.3f}, {hi:.3f})", size=th.SIZE_LABEL, color=th.INK_2)
                     .next_to(ax.c2p(max(hi, 0.0) + 0.012, y), RIGHT, buff=0.05))
        phat = kit.vline(ax, X_SCR / N_SCR, 4.5, color=th.INK)
        ptag = kit.math_label(r"\hat p = 0.16", color=th.INK).next_to(ax.c2p(X_SCR / N_SCR, 4.5), UP, buff=0.12)
        grp = VGroup(ax, bars, labs, phat, ptag)
        self.place(grp)
        with self.narrate(
            "Take 25 phone screens, of which 4 cracked in a drop test. "
            "The sample proportion is 0.16. "
            "The Wald interval runs from "
            f"{fmt(FOUR['Wald'][0])} to {fmt(FOUR['Wald'][1])}, and it is the only one centred on 0.16. "
            f"Wilson gives {pair(*FOUR['Wilson'])}. "
            f"Agresti and Coull give {pair(*FOUR['AC'])}. "
            f"And Clopper and Pearson give {pair(*FOUR['CP'])}. "
            "The last three all lean to the right of 0.16, and each is wider at the top. "
            "The rest of this section explains where the last two come from, and which to choose."
        ) as t:
            self.play(Create(ax), Create(phat), FadeIn(ptag), run_time=1.0)
            t.wait_until("The Wald interval")
            self.play(GrowFromCenter(bars[0]), FadeIn(labs[0]), run_time=0.9)
            t.wait_until("Wilson gives")
            self.play(GrowFromCenter(bars[1]), FadeIn(labs[1]), run_time=0.9)
            t.wait_until("Agresti and Coull")
            self.play(GrowFromCenter(bars[2]), FadeIn(labs[2]), run_time=0.9)
            t.wait_until("And Clopper")
            self.play(GrowFromCenter(bars[3]), FadeIn(labs[3]), run_time=0.9)

    def cp_tails(self):
        self.slide("cp-tails", "Clopper-Pearson: two exact tails", book_section="s-deriving-the-wilson-interval-and-two-relatives")
        kl = np.arange(0, 13)
        kr = np.arange(0, 21)
        axl = kit.axes([-0.5, 12.5, 1], [0, 0.40, 0.1], width=5.4, height=3.0, show_y_axis=False,
                       x_numbers=[0, 4, 8, 12], x_label="x")
        axr = kit.axes([-0.5, 20.5, 1], [0, 0.20, 0.05], width=5.4, height=3.0, show_y_axis=False,
                       x_numbers=[0, 4, 8, 12, 16, 20], x_label="x")
        pl = stats.binom.pmf(kl, N_SCR, P_L)
        pr = stats.binom.pmf(kr, N_SCR, P_U)
        bl = pmf_bars(axl, kl, pl, [th.BAD if k >= X_SCR else th.INK_4 for k in kl])
        br = pmf_bars(axr, kr, pr, [th.BAD if k <= X_SCR else th.INK_4 for k in kr])
        tl = kit.prose(rf"$p = {P_L:.3f}$: \ $P(X \ge 4) = {stats.binom.sf(3, N_SCR, P_L):.3f}$", size=th.SIZE_SMALL,
                       color=th.INK_2, width=None)
        tr = kit.prose(rf"$p = {P_U:.3f}$: \ $P(X \le 4) = {stats.binom.cdf(4, N_SCR, P_U):.3f}$", size=th.SIZE_SMALL,
                       color=th.INK_2, width=None)
        left = VGroup(VGroup(axl, bl), tl).arrange(DOWN, buff=0.4)
        right = VGroup(VGroup(axr, br), tr).arrange(DOWN, buff=0.4)
        row = VGroup(left, right).arrange(RIGHT, buff=0.7)
        self.place(row)
        with self.narrate(
            "Clopper and Pearson drop the approximation and use the binomial itself. "
            "Ask which values of p would make 4 cracked screens out of 25 a surprise. "
            f"Take a small p, such as {fmt(P_L, 3)}. "
            "At that rate, seeing 4 or more cracked screens has probability 2.5 percent, which is the red area "
            "on the left. "
            "A smaller p would make our data even more surprising, so it is out. "
            f"Next, take a large p, such as {fmt(P_U, 3)}. "
            "At that rate, seeing 4 or fewer has probability 2.5 percent, the red area on the right. "
            "The interval is every p between those two values. "
            "It is built from two exact one-sided tests, so it needs no normal approximation at all."
        ) as t:
            self.play(Create(axl), Create(axr), run_time=0.9)
            t.wait_until("Take a small p")
            self.play(FadeIn(bl, lag_ratio=0.04), run_time=1.0)
            t.wait_until("At that rate, seeing 4 or more")
            self.play(FadeIn(tl), run_time=0.7)
            t.wait_until("Next, take a large")
            self.play(FadeIn(br, lag_ratio=0.03), run_time=1.0)
            t.wait_until("At that rate, seeing 4 or fewer")
            self.play(FadeIn(tr), run_time=0.7)

    def beta_link(self):
        self.slide("beta-link", "Why beta quantiles appear", book_section="s-deriving-the-wilson-interval-and-two-relatives")
        g = kit.rng(1601)
        us = np.sort(g.uniform(0, 1, N_SCR))
        p0 = 0.2
        ax = kit.axes([0, 1, 0.1], [0, 1, 1], width=10.4, height=0.7, show_y_axis=False,
                      x_numbers=[0, 0.2, 0.4, 0.6, 0.8, 1.0], decimals=1)
        dots = VGroup(*[Dot(ax.c2p(u, 0.5), radius=0.075, color=th.INK_3) for u in us])
        hl = Dot(ax.c2p(us[X_SCR - 1], 0.5), radius=0.12, color=self.color)
        pv = kit.vline(ax, p0, 1.0, color=th.BAD)
        ptag = kit.math_label(r"p", color=th.BAD).next_to(ax.c2p(p0, 1.0), UP, buff=0.1).shift(RIGHT * 0.3)
        utag = kit.math_label(r"U_{(4)}", color=self.color).next_to(hl, UP, buff=0.3).shift(LEFT * 0.5)
        n_below = int(np.sum(us <= p0))
        line = VGroup(ax, dots, hl, pv, ptag, utag)
        f = VGroup(
            kit.formula(r"X = \#\{\,U_i \le p\,\} \sim \text{Binomial}(25, p)", size=th.SIZE_MATH_SMALL),
            kit.formula(r"X \ge 4 \iff U_{(4)} \le p", size=th.SIZE_MATH_SMALL),
            kit.formula(r"U_{(4)} \sim \text{Beta}(4,\ 22)", size=th.SIZE_MATH_SMALL),
        ).arrange(DOWN, buff=0.32)
        col = VGroup(line, f).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "Why do beta distributions show up? "
            "Here is a neat way to generate a binomial count. "
            "Draw 25 uniform numbers between 0 and 1, and count how many fall below p. "
            f"For this draw, that count is {n_below}. "
            "That count has exactly the binomial distribution, because each number falls below p with "
            "probability p. "
            "Next, sort the numbers, and look at the fourth smallest. "
            "The count reaches 4 exactly when the fourth smallest number is at most p. "
            "And the fourth smallest of 25 uniform numbers follows a beta distribution with parameters 4 and 22. "
            "So a binomial tail probability is the same thing as a beta probability."
        ) as t:
            self.play(Create(ax), run_time=0.8)
            t.wait_until("Here is a neat way")
            self.play(Write(f[0]), run_time=1.2)
            t.wait_until("Draw 25 uniform")
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in dots], lag_ratio=0.05), Create(pv), FadeIn(ptag),
                      run_time=1.6)
            t.wait_until("Next, sort the numbers")
            self.play(FadeIn(hl, scale=0.5), FadeIn(utag), run_time=0.8)
            t.wait_until("The count reaches 4")
            self.play(Write(f[1]), run_time=1.0)
            t.wait_until("And the fourth smallest")
            self.play(Write(f[2]), run_time=1.0)

    def cp_endpoints(self):
        self.slide("cp-endpoints", "Read the endpoints off two beta curves", book_section="s-deriving-the-wilson-interval-and-two-relatives")
        xs = np.linspace(0, 0.6, 400)
        peak = max(stats.beta.pdf(xs, 4, 22).max(), stats.beta.pdf(xs, 5, 21).max())
        ax = kit.axes([0, 0.6, 0.1], [0, peak * 1.12, 2], width=8.6, height=3.6, show_y_axis=False,
                      x_numbers=[0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6], decimals=1)
        c1 = kit.density(ax, lambda v: stats.beta.pdf(v, 4, 22), x_range=[0.0005, 0.6], color=self.colors[1],
                         fill_opacity=0.0)
        c2 = kit.density(ax, lambda v: stats.beta.pdf(v, 5, 21), x_range=[0.0005, 0.6], color=self.color,
                         fill_opacity=0.0)
        t1 = kit.tail(ax, c1.curve, 0.0005, P_L, color=th.BAD, opacity=0.5)
        t2 = kit.tail(ax, c2.curve, P_U, 0.6, color=th.BAD, opacity=0.5)
        v1 = kit.vline(ax, P_L, stats.beta.pdf(P_L, 4, 22), color=self.colors[1])
        v2 = kit.vline(ax, P_U, stats.beta.pdf(P_U, 5, 21), color=self.color)
        a1 = kit.math_label(rf"p_L = {P_L:.3f}", color=self.colors[1]).next_to(ax.c2p(P_L, peak * 0.62), LEFT, buff=0.15)
        a2 = kit.math_label(rf"p_U = {P_U:.3f}", color=self.color).next_to(ax.c2p(P_U, peak * 0.4), RIGHT, buff=0.15)
        k1 = kit.math_label(r"\text{Beta}(4,22)", color=self.colors[1]).next_to(ax.c2p(0.15, peak * 1.0), UP, buff=0.1)
        k2 = kit.math_label(r"\text{Beta}(5,21)", color=self.color).next_to(ax.c2p(0.28, peak * 0.62), RIGHT, buff=0.12)
        plot = VGroup(ax, c1, c2, t1, t2, v1, v2, a1, a2, k1, k2)
        f = VGroup(
            kit.formula(r"p_L = \text{the } 0.025 \text{ quantile of Beta}(x,\ n-x+1)", size=th.SIZE_MATH_SMALL),
            kit.formula(r"p_U = \text{the } 0.975 \text{ quantile of Beta}(x+1,\ n-x)", size=th.SIZE_MATH_SMALL),
        ).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        col = VGroup(plot, f).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "So the endpoints are quantiles of beta distributions. "
            f"The lower endpoint is the point with 2.5 percent of the Beta 4, 22 curve to its left. "
            f"For our data it is {fmt(P_L, 3)}. "
            "The upper endpoint is the point with 2.5 percent of the Beta 5, 21 curve to its right. "
            f"It is {fmt(P_U, 3)}. "
            "In general, the lower endpoint uses x and n minus x plus 1, and the upper uses x plus 1 and n "
            "minus x. "
            "Any statistics package has a beta quantile function, so the exact interval is one line of code."
        ) as t:
            self.play(Create(ax), Create(c1.curve), FadeIn(k1), run_time=1.2)
            t.wait_until("The lower endpoint")
            self.play(FadeIn(t1), Create(v1), FadeIn(a1), Write(f[0]), run_time=1.4)
            t.wait_until("The upper endpoint")
            self.play(Create(c2.curve), FadeIn(k2), run_time=0.9)
            self.play(FadeIn(t2), Create(v2), FadeIn(a2), Write(f[1]), run_time=1.4)

    def wilson_centre(self):
        self.slide("wilson-centre", "Wilson pulls the centre towards one half", book_section="s-deriving-the-wilson-interval-and-two-relatives")
        ax = kit.axes([0, 0.5, 0.1], [0, 1, 1], width=9.6, height=0.7, show_y_axis=False,
                      x_numbers=[0, 0.1, 0.2, 0.3, 0.4, 0.5], decimals=1)
        ph = Dot(ax.c2p(X_SCR / N_SCR, 0.5), radius=0.1, color=th.INK)
        pc = Dot(ax.c2p(W_CENTRE, 0.5), radius=0.1, color=self.color)
        half = Dot(ax.c2p(0.5, 0.5), radius=0.1, color=th.INK_4)
        arrow = Arrow(ax.c2p(X_SCR / N_SCR, 0.5) + UP * 0.45, ax.c2p(W_CENTRE, 0.5) + UP * 0.45, buff=0,
                      color=self.color, stroke_width=4, max_tip_length_to_length_ratio=0.4)
        tags = VGroup(
            kit.math_label(r"\hat p = 0.16", color=th.INK).next_to(ph, DOWN, buff=1.0).shift(LEFT * 0.4),
            kit.math_label(rf"\tilde p = {W_CENTRE:.3f}", color=self.color).next_to(pc, DOWN, buff=1.0).shift(RIGHT * 0.5),
            kit.math_label(r"\tfrac12", color=th.INK_3).next_to(half, DOWN, buff=1.0),
        )
        line = VGroup(ax, ph, pc, half, arrow, tags)
        f = kit.formula(r"\tilde p = \frac{\hat p + z^2/(2n)}{1 + z^2/n} = (1 - w)\,\hat p + w \cdot \tfrac12,"
                        r"\qquad w = \frac{z^2}{n + z^2}", size=th.SIZE_MATH_SMALL)
        res = kit.prose(rf"Here $w = {W_WEIGHT:.3f}$, so the centre moves from $0.160$ to ${W_CENTRE:.3f}$.",
                        size=th.SIZE_SMALL, color=th.INK_2, width=None)
        col = VGroup(line, f, res).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "The undergraduate lecture stated the Wilson interval. "
            "Here is the part worth seeing: where its centre sits. "
            "It is not the sample proportion. "
            "It is a weighted average of the sample proportion and one half. "
            f"The weight on one half is z squared over n plus z squared, which is {fmt(W_WEIGHT, 2)} here. "
            f"So the centre moves from 0.16 to {fmt(W_CENTRE, 2)}. "
            "With a small sample you have little evidence, so the interval leans a little towards the middle. "
            "The more data you have, the smaller the weight, and the less it leans."
        ) as t:
            self.play(Create(ax), FadeIn(ph, scale=0.5), FadeIn(half, scale=0.5), run_time=0.9)
            t.wait_until("It is not the sample")
            self.play(FadeIn(tags[0]), FadeIn(tags[2]), run_time=0.6)
            t.wait_until("It is a weighted")
            self.play(Write(f), run_time=1.6)
            t.wait_until("The weight on one half")
            self.play(FadeIn(res), run_time=0.7)
            t.wait_until("So the centre moves")
            self.play(GrowArrow(arrow), FadeIn(pc, scale=0.5), FadeIn(tags[1]), run_time=1.0)

    def ac_rule(self):
        self.slide("ac-rule", "Agresti-Coull: add two and two", book_section="s-deriving-the-wilson-interval-and-two-relatives")
        f = VGroup(
            kit.formula(r"\tilde p = \frac{x + z^2/2}{n + z^2} \approx \frac{x + 2}{n + 4}", size=th.SIZE_MATH_SMALL),
            kit.formula(r"\tilde p \pm z\sqrt{\frac{\tilde p\,(1 - \tilde p)}{n + z^2}}", size=th.SIZE_MATH_SMALL),
        ).arrange(DOWN, buff=0.4)
        ax = kit.axes([0, 0.5, 0.1], [0, 2.4, 1], width=6.6, height=1.9, show_y_axis=False,
                      x_numbers=[0, 0.1, 0.2, 0.3, 0.4, 0.5], decimals=1)
        b1 = interval_bar(ax, *FOUR["Wilson"], 1.8, self.colors[0])
        b2 = interval_bar(ax, *FOUR["AC"], 0.8, self.colors[1])
        l1 = kit.label("Wilson", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax.c2p(0.5, 1.8), RIGHT, buff=0.15)
        l2 = kit.label("Agresti-Coull", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax.c2p(0.5, 0.8), RIGHT, buff=0.15)
        plot = VGroup(ax, b1, b2, l1, l2)
        note = kit.prose(rf"For $x = 0$ of $25$, the lower limit is ${ZERO['AC'][0]:.3f}$: below zero again.",
                         size=th.SIZE_SMALL, color=th.INK_3, width=None)
        left = VGroup(f, note).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(left, plot).arrange(RIGHT, buff=0.7)
        self.place(row)
        with self.narrate(
            "Agresti and Coull noticed that Wilson's centre is close to something simpler. "
            "At 95 percent, z squared is about 4. "
            "So the centre is about x plus 2, over n plus 4. "
            "That is the rule: add two successes and two failures, then use the ordinary Wald formula around the "
            "adjusted proportion, with n plus z squared in place of n. "
            f"For our screens the centre is 6 over 29, or {fmt(6 / 29, 3)}. "
            f"The interval is {pair(*FOUR['AC'], 3)}, a touch wider than Wilson's. "
            "It is easy to do by hand, which is its appeal. "
            f"Its weakness is the edge: with no successes at all, its lower limit is {sfmt(ZERO['AC'][0], 3)}, "
            "which is below zero."
        ) as t:
            t.wait_until("At 95 percent")
            self.play(Write(f[0]), run_time=1.4)
            t.wait_until("That is the rule")
            self.play(Write(f[1]), run_time=1.4)
            t.wait_until("For our screens")
            self.play(Create(ax), run_time=0.7)
            self.play(GrowFromCenter(b1), FadeIn(l1), GrowFromCenter(b2), FadeIn(l2), run_time=1.2)
            t.wait_until("Its weakness is the edge")
            self.play(FadeIn(note), run_time=0.7)

    def coverage_four(self):
        self.slide("coverage-four", "Coverage of all four, exactly", book_section="s-computing-coverage-exactly")
        lo = 0.6
        ax = shifted_axes([0, 1, 0.1], lo, 1.0, 0.1, width=8.0, height=4.0, x_numbers=[0, 0.2, 0.4, 0.6, 0.8, 1.0],
                          y_ticks=[0.6, 0.8, 1.0], decimals=1, y_decimals=1, x_label="p")
        cols = {"Wald": th.BAD, "Wilson": self.colors[0], "AC": self.colors[1], "CP": self.colors[2]}
        lines = {k: polyline(ax, PS, COV25[k], cols[k], stroke=2.4, lo=lo, top=1.0) for k in RULES}
        nominal = DashedLine(ax.c2p(0, 0.95 - lo), ax.c2p(1, 0.95 - lo), color=th.INK, stroke_width=2)
        ylab = kit.label("exact coverage, n = 25", size=th.SIZE_LABEL, color=th.INK_3)
        plot = VGroup(ax, nominal, *lines.values())
        ylab.next_to(plot, UP, buff=0.15).align_to(plot, LEFT)
        key = kit.legend([(r"\text{Wald}", th.BAD), (r"\text{Wilson}", self.colors[0]),
                          (r"\text{Agresti-Coull}", self.colors[1]), (r"\text{Clopper-Pearson}", self.colors[2])])
        avg = kit.table(
            [[k, f"{COV25[c].mean():.3f}"] for k, c in [("Wald", "Wald"), ("Wilson", "Wilson"),
                                                         ("Agresti-Coull", "AC"), ("Clopper-Pearson", "CP")]],
            header=["interval", "average"], align=["l", "r"], size=th.SIZE_LABEL, col_gap=0.4, row_gap=0.2)
        side = VGroup(key, avg).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(VGroup(ylab, plot), side).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        self.place(row)
        with self.narrate(
            "Next, measure all four with the sum from earlier. "
            "Each curve is the exact coverage at a true p between 0 and 1, for samples of 25. "
            "The dashed line is the 95 percent target. "
            f"The Wald interval, in red, averages only {pct(COV25['Wald'].mean())}, and it leaves the picture "
            "near 0 and 1. "
            f"Wilson averages {pct(COV25['Wilson'].mean())}, and dips below the line in places. "
            f"Agresti and Coull average {pct(COV25['AC'].mean())}, which is a little above the target. "
            f"Clopper and Pearson average {pct(COV25['CP'].mean())}, and the curve never goes below the dashed "
            "line. "
            "All four are jagged, because the count is a whole number."
        ) as t:
            self.play(Create(ax), Create(nominal), FadeIn(ylab), run_time=1.0)
            t.wait_until("The Wald interval")
            self.play(Create(lines["Wald"]), FadeIn(key), FadeIn(avg.rules), FadeIn(VGroup(*avg.cells[0])),
                      FadeIn(VGroup(*avg.cells[1])), run_time=1.8)
            t.wait_until("Wilson averages")
            self.play(Create(lines["Wilson"]), FadeIn(VGroup(*avg.cells[2])), run_time=1.6)
            t.wait_until("Agresti and Coull average")
            self.play(Create(lines["AC"]), FadeIn(VGroup(*avg.cells[3])), run_time=1.6)
            t.wait_until("Clopper and Pearson average")
            self.play(Create(lines["CP"]), FadeIn(VGroup(*avg.cells[4])), run_time=1.6)

    def cp_slack(self):
        self.slide("cp-slack", "Why exact means conservative", book_section="s-computing-coverage-exactly")
        lo = 0.9
        ax = shifted_axes([0, 1, 0.1], lo, 1.0, 0.05, width=8.2, height=3.8, x_numbers=[0, 0.2, 0.4, 0.6, 0.8, 1.0],
                          y_ticks=[0.9, 0.95, 1.0], decimals=1, y_decimals=2, x_label="p")
        cp = polyline(ax, PS, COV25["CP"], self.colors[2], stroke=2.6, lo=lo, top=1.0)
        wl = polyline(ax, PS, COV25["Wilson"], self.colors[0], stroke=2.2, lo=lo, top=1.0)
        nominal = DashedLine(ax.c2p(0, 0.95 - lo), ax.c2p(1, 0.95 - lo), color=th.INK, stroke_width=2)
        plot = VGroup(ax, nominal, wl, cp)
        stats_t = VGroup(
            kit.prose(rf"Clopper-Pearson: minimum ${COV25['CP'].min():.3f}$, average ${COV25['CP'].mean():.3f}$.",
                      size=th.SIZE_SMALL, color=th.INK_2, width=4.4),
            kit.prose(rf"Wilson: minimum ${COV25['Wilson'].min():.3f}$, average ${COV25['Wilson'].mean():.3f}$.",
                      size=th.SIZE_SMALL, color=th.INK_2, width=4.4),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plot, stats_t).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "Here is the same picture, zoomed in to the top. "
            "The Clopper-Pearson curve, in the darker colour, never drops below 95 percent. "
            f"Its lowest point is {pct(COV25['CP'].min())}. "
            "That is the guarantee you are buying. "
            "But look at the average. "
            f"It is {fmt(100 * COV25['CP'].mean(), 1)} percent, well above the 95 you asked for. "
            "The reason is that the binomial moves in whole steps. "
            "The bound is met exactly only at the endpoints themselves, and everywhere else there is slack. "
            "So an exact interval with discrete data is wider than it needs to be on average. "
            "Wilson stays closer to 95 on average, at the price of dipping below it in places."
        ) as t:
            self.play(Create(ax), Create(nominal), run_time=0.9)
            t.wait_until("The Clopper-Pearson curve")
            self.play(Create(cp), FadeIn(stats_t[0]), run_time=1.8)
            t.wait_until("But look at the average")
            self.play(Indicate(stats_t[0], color=self.colors[2], scale_factor=1.03), run_time=0.8)
            t.wait_until("Wilson stays closer")
            self.play(Create(wl), FadeIn(stats_t[1]), run_time=1.6)

    def zero_events(self):
        self.slide("zero-events", "When nothing happens", book_section="s-computing-coverage-exactly")
        ax = kit.axes([0, 0.25, 0.05], [0, 5.6, 1], width=7.6, height=3.4, show_y_axis=False,
                      x_numbers=[0, 0.05, 0.10, 0.15, 0.20, 0.25], decimals=2)
        names = [("Wald", th.BAD), ("Wilson", self.colors[0]), ("AC", self.colors[1]), ("CP", self.colors[2])]
        full = {"Wald": "Wald", "Wilson": "Wilson", "AC": "Agresti-Coull", "CP": "Clopper-Pearson"}
        bars = VGroup()
        labs = VGroup()
        for i, (k, c) in enumerate(names):
            y = 4.6 - i * 1.2
            lo, hi = ZERO[k]
            if hi - lo > 1e-9:
                bars.add(interval_bar(ax, max(lo, 0.0), hi, y, c))
            else:
                bars.add(Dot(ax.c2p(0, y), radius=0.1, color=c))
            labs.add(kit.label(f"{full[k]}: ({lo:.3f}, {hi:.3f})", size=th.SIZE_LABEL, color=th.INK_2)
                     .next_to(ax.c2p(max(hi, 0.0) + 0.006, y), RIGHT, buff=0.05))
        plot = VGroup(ax, bars, labs)
        f = kit.formula(r"(1 - p)^{n} = 0.05 \;\Rightarrow\; p \approx \frac{3}{n}", size=th.SIZE_MATH_SMALL)
        res = kit.prose(rf"For $n = 25$: ${ZERO_ONE_SIDED:.3f}$ against $3/25 = 0.120$. This is the rule of three.",
                        size=th.SIZE_SMALL, color=th.INK_2, width=None)
        col = VGroup(plot, f, res).arrange(DOWN, buff=0.35)
        self.place(col)
        with self.narrate(
            "What if none of the 25 screens cracks? "
            "The sample proportion is 0, and the Wald interval collapses to a single point at 0. "
            "It claims you know the rate exactly, from 25 observations. "
            f"Wilson gives an upper limit of {fmt(ZERO['Wilson'][1], 2)}. "
            f"Clopper and Pearson give {fmt(ZERO['CP'][1], 2)}. "
            "Both are honest: zero in 25 does not rule out a rate above 10 percent. "
            "There is a shortcut for the one-sided case. "
            "If the true rate were p, the chance of 25 clean screens in a row is 1 minus p, to the power 25. "
            "Set that to 5 percent, and p comes out near 3 over n. "
            f"That is {fmt(ZERO_ONE_SIDED, 2)} exactly, and 0.12 by the rule of three."
        ) as t:
            self.play(Create(ax), run_time=0.8)
            t.wait_until("The sample proportion is 0")
            self.play(FadeIn(bars[0], scale=0.5), FadeIn(labs[0]), run_time=0.8)
            t.wait_until("Wilson gives")
            self.play(GrowFromCenter(bars[1]), FadeIn(labs[1]), run_time=0.8)
            t.wait_until("Clopper and Pearson give")
            self.play(GrowFromCenter(bars[2]), FadeIn(labs[2]), GrowFromCenter(bars[3]), FadeIn(labs[3]),
                      run_time=1.0)
            t.wait_until("There is a shortcut")
            self.play(Write(f), run_time=1.4)
            t.wait_until("That is")
            self.play(FadeIn(res), run_time=0.7)

    def choose_prop(self):
        self.slide("choose-prop", "Which interval for a proportion?", book_section="s-computing-coverage-exactly")
        tab = kit.table(
            [
                [r"\textbf{Wald}", r"Large $n$, $p$ away from 0 and 1. Otherwise avoid."],
                [r"\textbf{Wilson}", r"The default. Average coverage close to 95\%, never leaves $[0,1]$."],
                [r"\textbf{Agresti-Coull}", r"The same job by hand: add two and two."],
                [r"\textbf{Clopper-Pearson}", r"When you must promise at least 95\%. Wider than needed."],
            ],
            header=["interval", "use it when"],
            align=["l", "l"],
            size=th.SIZE_SMALL,
            col_gap=0.5,
        )
        self.place(tab)
        with self.narrate(
            "So which one should you use? "
            "Use Wald only when the sample is large and the proportion is far from 0 and 1. "
            "Use Wilson as your default. "
            "Its average coverage is close to 95 percent, and it never leaves the range from 0 to 1. "
            "Use Agresti and Coull when you want the same result by hand, with nothing but addition. "
            "Use Clopper and Pearson when you have to promise at least 95 percent, for example in a safety "
            "claim, and you accept a wider interval in return. "
            "Whatever you choose, say which one you used, because the four can differ a lot for small counts."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.6)
            for i, frag in enumerate(["Use Wald only", "Use Wilson as", "Use Agresti and Coull", "Use Clopper and Pearson"]):
                t.wait_until(frag)
                self.play(FadeIn(VGroup(*tab.cells[i + 1])), run_time=0.7)

    # Two samples -------------------------------------------------------------

    def two_data(self):
        self.slide("two-data", "Two groups, one difference", book_section="s-two-samples-paired-data-and-the-next-observation")
        ax = kit.axes([50, 110, 10], [0, 3.2, 1], width=9.6, height=3.2, show_y_axis=False,
                      x_numbers=[50, 60, 70, 80, 90, 100, 110], x_label="score")
        da = kit.dots_on_axis(ax, GA, color=self.colors[0], radius=0.09, y=2.2)
        db = kit.dots_on_axis(ax, GB, color=self.colors[1], radius=0.09, y=0.9)
        ma = Line(ax.c2p(GA.mean(), 1.85), ax.c2p(GA.mean(), 2.55), color=self.colors[0], stroke_width=5)
        mb = Line(ax.c2p(GB.mean(), 0.55), ax.c2p(GB.mean(), 1.25), color=self.colors[1], stroke_width=5)
        la = kit.label(f"Method A: n = {NA}, mean {GA.mean():.2f}, s = {GA.std(ddof=1):.2f}", size=th.SIZE_LABEL,
                       color=self.colors[0]).next_to(ax.c2p(50, 3.1), RIGHT, buff=0.05)
        lb = kit.label(f"Method B: n = {NB}, mean {GB.mean():.2f}, s = {GB.std(ddof=1):.2f}", size=th.SIZE_LABEL,
                       color=self.colors[1]).next_to(ax.c2p(50, 3.1), RIGHT, buff=0.05).shift(DOWN * 0.45)
        plot = VGroup(ax, da, db, ma, mb, la, lb)
        q = kit.formula(rf"\bar x_B - \bar x_A = {DIFF:.2f}", size=th.SIZE_MATH_SMALL)
        col = VGroup(plot, q).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "Next, two samples. "
            "A teacher tries two revision methods. "
            f"Twelve students use method A, and eight use method B. "
            f"Method A has a mean of {fmt(GA.mean())} and a standard deviation of {fmt(GA.std(ddof=1))}. "
            f"Method B has a mean of {fmt(GB.mean())}, and a standard deviation of {fmt(GB.std(ddof=1))}. "
            "Notice that method B is almost twice as spread out. "
            f"The difference in means is {fmt(DIFF)} points. "
            "How wrong could that difference be?"
        ) as t:
            self.play(Create(ax), run_time=0.8)
            t.wait_until("A teacher tries")
            self.play(FadeIn(da, lag_ratio=0.1), FadeIn(db, lag_ratio=0.1), run_time=1.5)
            t.wait_until("Method A has a mean")
            self.play(Create(ma), FadeIn(la), run_time=0.8)
            t.wait_until("Method B has a mean")
            self.play(Create(mb), FadeIn(lb), run_time=0.8)
            t.wait_until("The difference in means")
            self.play(Write(q), run_time=1.0)

    def diff_variance(self):
        self.slide("diff-variance", "Variances add, even for a difference", book_section="s-two-samples-paired-data-and-the-next-observation")
        d = kit.Derivation(
            [
                r"\operatorname{Var}(\bar X_B - \bar X_A) &= \frac{\sigma_B^2}{n_B} + \frac{\sigma_A^2}{n_A}",
                rf"&\approx \frac{{s_B^2}}{{n_B}} + \frac{{s_A^2}}{{n_A}} = {VB:.2f} + {VA:.2f}",
                rf"\text{{SE}} &= \sqrt{{{VA + VB:.2f}}} = {SE_D:.2f}",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        total = VA + VB
        w = 8.0
        bA = Rectangle(width=w * VA / total, height=0.7, fill_color=self.colors[0], fill_opacity=0.85, stroke_width=0)
        bB = Rectangle(width=w * VB / total, height=0.7, fill_color=self.colors[1], fill_opacity=0.85, stroke_width=0)
        bB.next_to(bA, RIGHT, buff=0)
        bar = VGroup(bA, bB)
        tA = kit.label(f"A: {VA:.2f}", size=th.SIZE_LABEL, color=th.INK_2).next_to(bA, DOWN, buff=0.15)
        tB = kit.label(f"B: {VB:.2f}  ({100 * VB / total:.0f}% of the total)", size=th.SIZE_LABEL, color=th.INK_2)
        tB.next_to(bB, DOWN, buff=0.15).align_to(bB, RIGHT)
        shares = VGroup(bar, tA, tB)
        col = VGroup(d, shares).arrange(DOWN, buff=0.7)
        self.place(col)
        with self.narrate(
            "The standard error of a difference comes from adding variances. "
            "The two sample means are independent, so the variance of their difference is the sum of their "
            "variances, even though you subtract. "
            "Each one is the sample variance over the sample size. "
            f"Method A contributes {fmt(VA)}, and method B contributes {fmt(VB)}. "
            f"The total is {fmt(VA + VB)}, and its square root, the standard error, is {fmt(SE_D)}. "
            f"Look at the bar below: method B supplies {pct(VB / total)} of the uncertainty, though it has only "
            "eight students. "
            "A small, noisy group dominates the standard error."
        ) as t:
            self.play(d.show(0), run_time=1.2)
            t.wait_until("Each one is the sample")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("The total is")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("Look at the bar")
            self.play(GrowFromEdge(bA, LEFT), FadeIn(tA), run_time=0.8)
            self.play(GrowFromEdge(bB, LEFT), FadeIn(tB), run_time=0.9)

    def pooled(self):
        self.slide("pooled", "Pooling assumes equal variances", book_section="s-two-samples-paired-data-and-the-next-observation")
        d = kit.Derivation(
            [
                r"S_p^2 &= \frac{(n_A - 1)S_A^2 + (n_B - 1)S_B^2}{n_A + n_B - 2}",
                rf"&= {SP2:.1f}",
                rf"\text{{SE}} &= S_p\sqrt{{\tfrac1{{n_A}} + \tfrac1{{n_B}}}} = {SE_POOL:.2f}",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        ax = kit.axes([-10, 25, 5], [0, 1.2, 1], width=7.6, height=1.5, show_y_axis=False,
                      x_numbers=[-10, 0, 10, 20], x_label="difference")
        lo, hi = DIFF - T18 * SE_POOL, DIFF + T18 * SE_POOL
        bar = interval_bar(ax, lo, hi, 0.6, self.color)
        dot = Dot(ax.c2p(DIFF, 0.6), radius=0.1, color=self.color)
        zero = kit.vline(ax, 0, 1.2, color=th.INK_3)
        res = kit.prose(rf"$t_{{18,0.025}} = {T18:.3f}$, so the interval is $({lo:.2f},\ {hi:.2f})$.",
                        size=th.SIZE_SMALL, color=th.INK_2, width=None)
        plot = VGroup(ax, zero, bar, dot)
        col = VGroup(d, plot, res).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "If you believe the two groups share one variance, you can pool them. "
            "The pooled variance is a weighted average of the two sample variances, weighted by their degrees "
            "of freedom. "
            f"Here it is {fmt(SP2, 1)}. "
            f"The standard error is {fmt(SE_POOL)}, a little smaller than before. "
            "The pivot is then exactly a t with n A plus n B minus 2 degrees of freedom. "
            f"With 18 degrees of freedom the cut-off is {fmt(T18, 2)}. "
            f"The interval for the difference is {fmt(lo)} to {fmt(hi)}. "
            "It is exact, but only if the variances really are equal. "
            "Here, one sample standard deviation is nearly double the other, which is a warning sign."
        ) as t:
            self.play(d.show(0), run_time=1.2)
            t.wait_until("Here it is")
            self.play(d.show(1), run_time=0.8)
            t.wait_until("The standard error is")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("With 18 degrees")
            self.play(Create(ax), Create(zero), run_time=0.8)
            self.play(FadeIn(dot, scale=0.5), GrowFromCenter(bar), FadeIn(res), run_time=1.0)

    def welch_nu(self):
        self.slide("welch-nu", "Welch: match the variance to a chi-square", book_section="s-two-samples-paired-data-and-the-next-observation")
        d = kit.Derivation(
            [
                r"V = \frac{S_A^2}{n_A} + \frac{S_B^2}{n_B} &\ \overset{?}{\approx}\ c\,\frac{\chi^2_\nu}{\nu}",
                r"\operatorname{Var}\!\Big(c\,\frac{\chi^2_\nu}{\nu}\Big) &= \frac{2c^2}{\nu}",
                r"\operatorname{Var}(V) &= \frac{2\sigma_A^4}{n_A^2 (n_A - 1)} + \frac{2\sigma_B^4}{n_B^2 (n_B - 1)}",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        f = kit.formula(r"\nu = \frac{\big(S_A^2/n_A + S_B^2/n_B\big)^2}"
                        r"{\dfrac{(S_A^2/n_A)^2}{n_A - 1} + \dfrac{(S_B^2/n_B)^2}{n_B - 1}}", size=th.SIZE_MATH_SMALL)
        col = VGroup(d, f).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "When the variances may differ, there is no exact pivot. "
            "Welch's idea is to keep the standard error, and fix the distribution. "
            "The estimated variance V is a sum of two scaled chi-squares, and the sum is not a chi-square. "
            "So pretend it is one: a constant c times a chi-square over its degrees of freedom. "
            "That has mean c, and variance 2 c squared over the degrees of freedom. "
            "Next, compute the true variance of V, which is the sum on the last line. "
            "Set the two variances equal, replace each unknown variance by its sample value, and solve. "
            "What comes out is the formula for the degrees of freedom, as you see on the slide."
        ) as t:
            self.play(d.show(0), run_time=1.2)
            t.wait_until("So pretend it is one")
            self.play(d.show(1), run_time=1.2)
            t.wait_until("Next, compute the true")
            self.play(d.show(2), run_time=1.2)
            t.wait_until("Set the two variances")
            self.play(Write(f), run_time=1.8)

    def welch_result(self):
        self.slide("welch-result", "Welch's interval is honest about spread", book_section="s-two-samples-paired-data-and-the-next-observation")
        ax = kit.axes([-10, 25, 5], [0, 3.2, 1], width=9.2, height=2.6, show_y_axis=False,
                      x_numbers=[-10, 0, 10, 20], x_label="difference")
        wlo, whi = DIFF - T_NU * SE_D, DIFF + T_NU * SE_D
        plo, phi = DIFF - T18 * SE_POOL, DIFF + T18 * SE_POOL
        bw = interval_bar(ax, wlo, whi, 2.2, self.color)
        bp = interval_bar(ax, plo, phi, 0.9, self.colors[2])
        lw = kit.label(f"Welch ({wlo:.2f}, {whi:.2f})", size=th.SIZE_LABEL, color=self.color).next_to(ax.c2p(whi, 2.2), RIGHT, buff=0.2)
        lp = kit.label(f"pooled ({plo:.2f}, {phi:.2f})", size=th.SIZE_LABEL, color=self.colors[2]).next_to(ax.c2p(phi, 0.9), RIGHT, buff=0.2)
        zero = kit.vline(ax, 0, 3.0, color=th.INK_3)
        plot = VGroup(ax, zero, bw, bp, lw, lp)
        facts = kit.bullets(
            [
                rf"Welch: $\nu = {NU:.2f}$, $t = {T_NU:.3f}$, $\text{{SE}} = {SE_D:.2f}$.",
                rf"$\min(n_A, n_B) - 1 = {min(NA, NB) - 1} \le \nu \le {NA + NB - 2} = n_A + n_B - 2$.",
            ],
            size=th.SIZE_SMALL, width=11.5, marker_color=self.color,
        )
        col = VGroup(plot, facts).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Next, apply Welch to the exam scores. "
            f"The degrees of freedom come out at {fmt(NU)}, which is not a whole number, and that is fine. "
            f"The cut-off is {fmt(T_NU, 2)}, and the standard error is {fmt(SE_D)}. "
            f"The interval runs from {fmt(wlo)} to {fmt(whi)}. "
            "The pooled interval is shorter, so it looks more confident. "
            "But its confidence is borrowed from an assumption the data do not support. "
            "The Welch degrees of freedom always sit between the smaller sample size minus 1, and the pooled "
            "value, whatever the two variances. "
            f"Here that is between {min(NA, NB) - 1} and {NA + NB - 2}. "
            "When the smaller group is the noisier one, the answer sits towards the low end."
        ) as t:
            self.play(Create(ax), Create(zero), run_time=0.8)
            t.wait_until("The cut-off is")
            self.play(GrowFromCenter(bw), FadeIn(lw), run_time=1.0)
            t.wait_until("The pooled interval is shorter")
            self.play(GrowFromCenter(bp), FadeIn(lp), run_time=1.0)
            t.wait_until("The Welch degrees of freedom always")
            self.play(FadeIn(facts, shift=RIGHT * 0.15), run_time=0.8)

    def pooled_fails(self):
        self.slide("pooled-fails", "When pooling goes wrong", book_section="s-two-samples-paired-data-and-the-next-observation")
        ax = kit.axes([-1, 9, 1], [0, 1.0, 0.25], width=10.6, height=3.4, show_y_axis=False, number_size=th.SIZE_LABEL - 2)
        bars = VGroup()
        vals = VGroup()
        groups = VGroup()
        for i, (name, (n1, s1, n2, s2), (cp_, cw_)) in enumerate(SCEN):
            x0 = 1 + i * 3.4 - 0.55
            for j, (v, c) in enumerate([(cp_, self.colors[2]), (cw_, self.color)]):
                x = x0 + j * 1.1
                b = pmf_bars(ax, [x], [v], [c], frac=0.95)
                bars.add(b)
                vals.add(kit.label(f"{v:.3f}", size=th.SIZE_LABEL, color=th.INK_2).next_to(ax.c2p(x, v), UP, buff=0.08))
            g1 = kit.label(name, size=th.SIZE_LABEL, color=th.INK_2)
            g2 = kit.label(f"n = {n1}, {n2}; sd = {s1}, {s2}", size=th.SIZE_LABEL - 2, color=th.INK_3)
            gl = VGroup(g1, g2).arrange(DOWN, buff=0.08)
            gl.next_to(ax.c2p(x0 + 0.55, 0), DOWN, buff=0.2)
            groups.add(gl)
        nominal = DashedLine(ax.c2p(-1, 0.95), ax.c2p(9, 0.95), color=th.INK, stroke_width=2)
        key = kit.legend([(r"\text{pooled}", self.colors[2]), (r"\text{Welch}", self.color)])
        key.next_to(ax, UP, buff=0.2).align_to(ax, RIGHT)
        plot = VGroup(ax, nominal, bars, vals, groups, key)
        self.place(plot)
        with self.narrate(
            "Does pooling really matter? "
            "Simulate it, 100,000 times in each case, and count how often each interval covers the true "
            "difference. "
            "In the first case, the small group is the noisy one: 5 values with spread 4, against 20 values with "
            "spread 1. "
            f"The pooled interval, which claims 95 percent, covers only {pct(SCEN[0][2][0])}. "
            f"Welch covers {pct(SCEN[0][2][1])}. "
            "Swap the roles, so the big group is the noisy one, and pooling errs the other way. "
            f"It covers {fmt(100 * SCEN[1][2][0], 1)} percent, which is far too cautious. "
            f"Welch still covers {pct(SCEN[1][2][1])}. "
            "Only with equal sample sizes do the two agree. "
            "Welch costs almost nothing when the variances are equal, so make it your default."
        ) as t:
            self.play(Create(ax), Create(nominal), FadeIn(groups), FadeIn(key), run_time=1.0)
            t.wait_until("In the first case")
            self.play(FadeIn(bars[0]), FadeIn(bars[1]), run_time=0.9)
            t.wait_until("The pooled interval, which")
            self.play(FadeIn(vals[0]), run_time=0.6)
            t.wait_until("Welch covers")
            self.play(FadeIn(vals[1]), run_time=0.6)
            t.wait_until("Swap the roles")
            self.play(FadeIn(bars[2]), FadeIn(bars[3]), run_time=0.9)
            t.wait_until("It covers")
            self.play(FadeIn(vals[2]), run_time=0.6)
            t.wait_until("Welch still covers")
            self.play(FadeIn(vals[3]), run_time=0.6)
            t.wait_until("Only with equal")
            self.play(FadeIn(bars[4]), FadeIn(bars[5]), FadeIn(vals[4]), FadeIn(vals[5]), run_time=1.0)

    def paired(self):
        self.slide("paired", "Pairing removes the person from the noise", book_section="s-two-samples-paired-data-and-the-next-observation")
        ax = kit.axes([0, 3, 1], [0, 35, 10], width=4.6, height=3.8, show_y_axis=False)
        lines = VGroup(*[Line(ax.c2p(1, b - 55), ax.c2p(2, a - 55), color=th.INK_4, stroke_width=3)
                         for b, a in zip(BEFORE, AFTER)])
        d1 = VGroup(*[Dot(ax.c2p(1, b - 55), radius=0.08, color=self.colors[0]) for b in BEFORE])
        d2 = VGroup(*[Dot(ax.c2p(2, a - 55), radius=0.08, color=self.colors[1]) for a in AFTER])
        h1 = kit.label("before", size=th.SIZE_LABEL, color=self.colors[0]).next_to(ax.c2p(1, 0), DOWN, buff=0.2)
        h2 = kit.label("after", size=th.SIZE_LABEL, color=self.colors[1]).next_to(ax.c2p(2, 0), DOWN, buff=0.2)
        plot = VGroup(ax, lines, d1, d2, h1, h2)
        tab = kit.table(
            [
                [r"paired: $d_i = \text{after}_i - \text{before}_i$", f"{CHG_SE:.3f}", f"{CHG_MARGIN:.2f}"],
                ["treated as two samples", f"{UNP_SE:.3f}", f"{UNP_MARGIN:.2f}"],
            ],
            header=["method", "SE", "margin"], align=["l", "r", "r"], size=th.SIZE_LABEL, col_gap=0.5, row_gap=0.22)
        note = kit.prose(rf"The scores before and after correlate at ${CORR_BA:.3f}$.", size=th.SIZE_SMALL,
                         color=th.INK_3, width=None)
        side = VGroup(tab, note).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.7)
        self.place(row)
        with self.narrate(
            "Sometimes the two samples are really one group, measured twice. "
            "Eight people take a test before a training course and again after it. "
            "Each grey line joins one person's two scores. "
            "People differ enormously from one another, but each person's score barely moves relative to their "
            "own. "
            f"The mean gain is {fmt(CHG.mean())} points. "
            "The right interval takes the eight differences and treats them as one sample. "
            f"The standard error is {fmt(CHG_SE)}, and the margin is {fmt(CHG_MARGIN)} points. "
            f"Treat the same numbers as two independent samples, and the margin balloons to {fmt(UNP_MARGIN)}. "
            "The reason is the correlation. "
            "Pairing cancels the person-to-person variation, which was most of the noise."
        ) as t:
            self.play(Create(ax), FadeIn(h1), FadeIn(h2), FadeIn(d1), FadeIn(d2), run_time=1.0)
            t.wait_until("Each grey line")
            self.play(Create(lines), run_time=1.2)
            t.wait_until("The mean gain")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.7)
            t.wait_until("The right interval takes")
            self.play(FadeIn(VGroup(*tab.cells[1])), run_time=0.8)
            t.wait_until("Treat the same numbers")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.8)
            t.wait_until("The reason is the correlation")
            self.play(FadeIn(note), run_time=0.7)

    # Prediction ----------------------------------------------------------------

    def pi_question(self):
        self.slide("pi-question", "An interval for the next value", book_section="s-two-samples-paired-data-and-the-next-observation")
        ax = kit.axes([42, 58, 2], [0, 3.2, 1], width=9.8, height=2.8, show_y_axis=False,
                      x_numbers=[42, 46, 50, 54, 58], x_label="grams")
        dots = kit.dots_on_axis(ax, SAC, color=self.colors[1], radius=0.09, y=0.4)
        bc = interval_bar(ax, *CI, 1.5, self.color)
        bp = interval_bar(ax, *PI, 2.5, self.colors[2])
        lc = kit.label(f"confidence interval for the mean: ({CI[0]:.2f}, {CI[1]:.2f})", size=th.SIZE_LABEL,
                       color=self.color).next_to(ax.c2p(42, 1.5), UP, buff=0.4).align_to(ax.c2p(42, 0), LEFT)
        lp = kit.label(f"prediction interval for the next sachet: ({PI[0]:.2f}, {PI[1]:.2f})", size=th.SIZE_LABEL,
                       color=self.colors[2]).next_to(ax.c2p(42, 2.5), UP, buff=0.4).align_to(ax.c2p(42, 0), LEFT)
        plot = VGroup(ax, dots, bc, bp, lc, lp)
        self.place(plot)
        with self.narrate(
            "A confidence interval is about a parameter. "
            "Often the question is about the next observation instead. "
            "A factory weighs ten sachets, and gets a mean of "
            f"{fmt(SM)} grams, with a standard deviation of {fmt(SS)}. "
            f"The confidence interval for the mean runs from {fmt(CI[0])} to {fmt(CI[1])} grams. "
            "That is where the long-run average probably sits. "
            "It says very little about where the next sachet will land. "
            f"A prediction interval answers that, and it runs from {fmt(PI[0])} to {fmt(PI[1])} grams. "
            "It is far wider, because a single sachet carries its own variation as well as our uncertainty "
            "about the mean."
        ) as t:
            self.play(Create(ax), FadeIn(dots, lag_ratio=0.1), run_time=1.4)
            t.wait_until("The confidence interval for the mean")
            self.play(GrowFromCenter(bc), FadeIn(lc), run_time=1.0)
            t.wait_until("A prediction interval answers")
            self.play(GrowFromCenter(bp), FadeIn(lp), run_time=1.0)

    def pi_derive(self):
        self.slide("pi-derive", "The variance of the next value adds on", book_section="s-two-samples-paired-data-and-the-next-observation")
        d = kit.Derivation(
            [
                r"\operatorname{Var}(X_{n+1} - \bar X) &= \sigma^2 + \frac{\sigma^2}{n} = \sigma^2\Big(1 + \frac1n\Big)",
                r"T = \frac{X_{n+1} - \bar X}{S\sqrt{1 + 1/n}} &\sim t_{n-1}",
                rf"\bar x \pm t_{{9,0.025}}\, s\sqrt{{1 + 1/10}} &= {SM:.2f} \pm {ST * SS * np.sqrt(1 + 1 / SN):.2f}",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        note = kit.prose(rf"Compare the confidence interval: $\pm\, t\,s/\sqrt{{n}} = \pm\,{ST * SS / np.sqrt(SN):.2f}$.",
                         size=th.SIZE_SMALL, color=th.INK_3, width=None)
        col = VGroup(d, note).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "The derivation takes one line. "
            "The next value X n plus 1 is independent of the sample. "
            "So the variance of the gap between it and the sample mean is sigma squared, plus sigma squared "
            "over n. "
            "That is sigma squared times 1 plus 1 over n. "
            "Divide by the estimated version of that standard deviation, and you again have an exact t pivot, "
            "with n minus 1 degrees of freedom. "
            f"For the sachets, the margin is {fmt(ST * SS * np.sqrt(1 + 1 / SN))} grams. "
            f"The margin for the mean was only {fmt(ST * SS / np.sqrt(SN))}."
        ) as t:
            t.wait_until("So the variance of the gap")
            self.play(d.show(0), run_time=1.4)
            t.wait_until("Divide by the estimated")
            self.play(d.show(1), run_time=1.2)
            t.wait_until("For the sachets")
            self.play(d.show(2), run_time=1.2)
            t.wait_until("The margin for the mean")
            self.play(FadeIn(note), run_time=0.7)

    def pi_shrink(self):
        self.slide("pi-shrink", "More data shrinks one, not the other", book_section="s-two-samples-paired-data-and-the-next-observation")
        ns = np.arange(3, 101)
        ci_m = np.array([pred_mult(n)[0] for n in ns])
        pi_m = np.array([pred_mult(n)[1] for n in ns])
        ax = kit.axes([0, 100, 20], [0, 3.5, 1], width=8.2, height=3.9, x_numbers=[0, 20, 40, 60, 80, 100],
                      y_numbers=[0, 1, 2, 3], x_label="n")
        ci_c = polyline(ax, ns, ci_m, self.color, stroke=3.2, lo=0, top=3.5)
        pi_c = polyline(ax, ns, pi_m, self.colors[2], stroke=3.2, lo=0, top=3.5)
        lim = DashedLine(ax.c2p(0, Z), ax.c2p(100, Z), color=th.INK, stroke_width=2)
        limt = kit.math_label(r"z_{0.025} = 1.96", color=th.INK).next_to(ax.c2p(100, Z), UP, buff=0.12).shift(LEFT * 0.9)
        ylab = kit.label("half-width, in units of s", size=th.SIZE_LABEL, color=th.INK_3)
        plot = VGroup(ax, ci_c, pi_c, lim, limt)
        ylab.next_to(plot, UP, buff=0.15).align_to(plot, LEFT)
        key = kit.legend([(r"\text{confidence interval}", self.color), (r"\text{prediction interval}", self.colors[2])])
        tab = kit.table(
            [[str(n), f"{pred_mult(n)[0]:.2f}", f"{pred_mult(n)[1]:.2f}"] for n in (5, 20, 100, 1000)],
            header=["n", "CI", "PI"], align=["r", "r", "r"], size=th.SIZE_LABEL, col_gap=0.5, row_gap=0.2)
        side = VGroup(key, tab).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(VGroup(ylab, plot), side).arrange(RIGHT, buff=0.5, aligned_edge=UP)
        self.place(row)
        with self.narrate(
            "What happens as the sample grows? "
            "Measure each half-width in units of the sample standard deviation. "
            "The confidence interval's half-width is t over root n. "
            "It shrinks towards zero. "
            "With 100 values it is already only 0.2. "
            "The prediction interval's half-width is t times the square root of 1 plus 1 over n. "
            "It falls, but it levels off at 1.96. "
            "No amount of data removes the variation in a single future observation. "
            "With a thousand values the confidence interval is tiny, and the prediction interval is still about "
            "two standard deviations either side."
        ) as t:
            self.play(Create(ax), FadeIn(ylab), run_time=0.9)
            t.wait_until("The confidence interval's half-width")
            self.play(Create(ci_c), FadeIn(key), run_time=1.6)
            t.wait_until("The prediction interval's half-width")
            self.play(Create(pi_c), run_time=1.6)
            t.wait_until("It falls, but")
            self.play(Create(lim), FadeIn(limt), run_time=0.8)
            t.wait_until("With a thousand")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), *[FadeIn(VGroup(*r)) for r in tab.cells[1:]],
                      run_time=1.2)

    def pi_sim(self):
        self.slide("pi-sim", "Check by simulation: who covers the next value", book_section="s-two-samples-paired-data-and-the-next-observation")
        g = kit.rng(1632)
        base = g.normal(50, 3, 10)
        m, s = base.mean(), base.std(ddof=1)
        hc, hp = ST * s / np.sqrt(10), ST * s * np.sqrt(1 + 1 / 10)
        new = g.normal(50, 3, 40)
        ax = kit.axes([38, 62, 2], [0, 4, 1], width=10.6, height=3.4, show_y_axis=False,
                      x_numbers=[38, 42, 46, 50, 54, 58, 62], x_label="grams")
        bandp = Rectangle(width=ax.c2p(m + hp, 0)[0] - ax.c2p(m - hp, 0)[0], height=3.0,
                          fill_color=th.tint(self.colors[2], 0.18), fill_opacity=1, stroke_width=0)
        bandp.move_to([(ax.c2p(m + hp, 0)[0] + ax.c2p(m - hp, 0)[0]) / 2, ax.c2p(0, 2)[1], 0])
        bandc = Rectangle(width=ax.c2p(m + hc, 0)[0] - ax.c2p(m - hc, 0)[0], height=3.0,
                          fill_color=th.tint(self.color, 0.30), fill_opacity=1, stroke_width=0)
        bandc.move_to([(ax.c2p(m + hc, 0)[0] + ax.c2p(m - hc, 0)[0]) / 2, ax.c2p(0, 2)[1], 0])
        gen = kit.rng(1633)
        ys = gen.uniform(0.3, 3.5, 40)
        dots = VGroup(*[Dot(ax.c2p(v, y), radius=0.07, color=th.INK_2 if abs(v - m) <= hp else th.BAD)
                        for v, y in zip(new, ys)])
        in_c = int(np.sum(np.abs(new - m) <= hc))
        in_p = int(np.sum(np.abs(new - m) <= hp))
        res = kit.prose(rf"Of 40 further sachets, ${in_c}$ fall in the narrow band and ${in_p}$ in the wide one. "
                        rf"Over 20,000 repeats: ${PRED_CI_COVER * 100:.1f}\%$ and ${PRED_PI_COVER * 100:.1f}\%$.",
                        size=th.SIZE_SMALL, color=th.INK_2, width=11.5)
        plot = VGroup(bandp, bandc, ax, dots)
        col = VGroup(plot, res).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "Let us check this by simulation. "
            "Take ten sachets from a population with mean 50 and standard deviation 3, and build both "
            "intervals. "
            "The wide band is the prediction interval, and the narrow band is the confidence interval for the "
            "mean. "
            "Next, draw 40 further sachets from the same population. "
            f"{in_c} of them land in the narrow band. "
            f"{in_p} land in the wide one. "
            "Repeat the whole experiment 20,000 times. "
            f"The next value lands in the confidence interval only {fmt(100 * PRED_CI_COVER, 1)} percent of the "
            f"time, and in the prediction interval {fmt(100 * PRED_PI_COVER, 1)} percent. "
            "So a confidence interval for the mean is not a range for individual values, and reading it as one "
            "is a common mistake."
        ) as t:
            self.play(Create(ax), run_time=0.7)
            t.wait_until("The wide band is")
            self.play(FadeIn(bandp), FadeIn(bandc), run_time=1.0)
            t.wait_until("Next, draw 40")
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in dots], lag_ratio=0.04), run_time=2.0)
            t.wait_until("Repeat the whole")
            self.play(FadeIn(res), run_time=0.8)

    # Counts and scales ----------------------------------------------------------

    def count_data(self):
        self.slide("count-data", "A count and its first interval", book_section="s-large-sample-intervals-from-the-delta-method")
        d = kit.Derivation(
            [
                rf"X &\sim \text{{Poisson}}(4\lambda), \quad x = {X_F}",
                rf"\hat\lambda &= x/4 = {LAM:.2f}",
                r"\operatorname{Var}(X) &= 4\lambda \ \Rightarrow\ \widehat{\text{SE}}(\hat\lambda) = \sqrt{x}/4",
                rf"\hat\lambda \pm 1.96\,\sqrt{{x}}/4 &= ({RAW[0]:.2f},\ {RAW[1]:.2f})",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        note = kit.prose(r"The spread of the count depends on the rate you are estimating.", size=th.SIZE_SMALL,
                         color=th.INK_3, width=None)
        col = VGroup(d, note).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "Next, counts. "
            f"A server logs {X_F} faults in 4 weeks, and we want the rate per week. "
            "Model the count as Poisson, with mean 4 times the rate. "
            f"The estimate is {fmt(LAM)} faults a week. "
            "A Poisson count has variance equal to its mean, so the standard error is the root of the count over "
            "4. "
            f"The usual Wald recipe gives {fmt(RAW[0])} to {fmt(RAW[1])}. "
            "It works, but notice what it did. "
            "The standard error depends on the very rate we are estimating. "
            "That is a hint that this scale is not the best one."
        ) as t:
            self.play(d.show(0), run_time=1.0)
            t.wait_until("The estimate is")
            self.play(d.show(1), run_time=0.8)
            t.wait_until("A Poisson count has")
            self.play(d.show(2), run_time=1.2)
            t.wait_until("The usual Wald recipe")
            self.play(d.show(3), run_time=1.0)
            t.wait_until("It works, but")
            self.play(FadeIn(note), run_time=0.7)

    def raw_fails(self):
        self.slide("raw-fails", "On the raw scale a small count goes negative", book_section="s-large-sample-intervals-from-the-delta-method")
        ax = kit.axes([-0.5, 2.5, 0.5], [0, 3.6, 1], width=8.4, height=2.6, show_y_axis=False,
                      x_numbers=[-0.5, 0, 0.5, 1.0, 1.5, 2.0, 2.5], decimals=1, x_label=r"\lambda")
        br = interval_bar(ax, *RAW_SMALL, 2.7, th.BAD)
        be = interval_bar(ax, *EXACT_SMALL, 1.2, self.color)
        zero = kit.vline(ax, 0, 3.4, color=th.INK)
        lr = kit.label(f"raw ({RAW_SMALL[0]:.2f}, {RAW_SMALL[1]:.2f})", size=th.SIZE_LABEL, color=th.BAD).next_to(ax.c2p(RAW_SMALL[1], 2.7), RIGHT, buff=0.2)
        le = kit.label(f"exact ({EXACT_SMALL[0]:.2f}, {EXACT_SMALL[1]:.2f})", size=th.SIZE_LABEL, color=self.color).next_to(ax.c2p(EXACT_SMALL[1], 1.2), RIGHT, buff=0.2)
        plot = VGroup(ax, zero, br, be, lr, le)
        cap = kit.prose(rf"Two faults in 4 weeks: $\hat\lambda = 0.5$. A rate below zero is impossible.",
                        size=th.SIZE_SMALL, color=th.INK_2, width=None)
        col = VGroup(plot, cap).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "The raw interval can misbehave with small counts. "
            "Suppose the server logged only 2 faults in 4 weeks. "
            "The estimate is 0.5 a week. "
            f"The Wald interval runs from {sfmt(RAW_SMALL[0])} to {fmt(RAW_SMALL[1])}. "
            "A negative rate is impossible, so the lower endpoint is nonsense. "
            "The cure is not to clip it at zero. "
            "The cure is to build the interval on a scale where the estimator behaves better, and transform "
            "back. "
            f"The exact interval, for comparison, is {fmt(EXACT_SMALL[0])} to {fmt(EXACT_SMALL[1])}."
        ) as t:
            self.play(Create(ax), Create(zero), run_time=0.8)
            t.wait_until("The Wald interval runs")
            self.play(GrowFromCenter(br), FadeIn(lr), run_time=1.0)
            t.wait_until("A negative rate")
            self.play(Indicate(br, color=th.BAD), run_time=0.8)
            t.wait_until("The exact interval, for")
            self.play(GrowFromCenter(be), FadeIn(le), run_time=1.0)
            self.play(FadeIn(cap), run_time=0.5)

    def sqrt_scale(self):
        self.slide("sqrt-scale", "The square root steadies the variance", book_section="s-large-sample-intervals-from-the-delta-method")
        mus = np.array([1, 2, 3, 4, 5, 7, 10, 15, 20, 30, 40, 50.0])
        vs = np.array([pois_var_sqrt(u) for u in mus])
        ax = kit.axes([0, 50, 10], [0, 0.6, 0.1], width=6.6, height=3.4, x_numbers=[0, 10, 20, 30, 40, 50],
                      y_numbers=[0, 0.25, 0.5], decimals=0, x_label=r"\mu")
        lim = DashedLine(ax.c2p(0, 0.25), ax.c2p(50, 0.25), color=th.INK, stroke_width=2)
        pts = kit.scatter(ax, mus, vs, color=self.color, radius=0.075)
        ytag = kit.label("exact variance of the square root of X", size=th.SIZE_LABEL, color=th.INK_3)
        plot = VGroup(ax, lim, pts)
        ytag.next_to(plot, UP, buff=0.15).align_to(plot, LEFT)
        d = kit.Derivation(
            [
                r"g(x) = \sqrt{x}, \quad g'(\mu) &= \frac{1}{2\sqrt{\mu}}",
                r"\operatorname{Var}\big(\sqrt{X}\big) &\approx g'(\mu)^2\,\mu = \frac14",
                rf"(\sqrt{{x}} \pm 0.98)^2/4 &= ({SQRT[0]:.2f},\ {SQRT[1]:.2f})",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        row = VGroup(VGroup(ytag, plot), d).arrange(RIGHT, buff=0.7)
        self.place(row)
        with self.narrate(
            "The delta method suggests a better scale. "
            "Take the square root of the count. "
            "The derivative of the square root at the mean is 1 over 2 root mu. "
            "Square it, multiply by the variance mu, and the mu cancels. "
            "The variance of the square root is about one quarter, whatever the rate. "
            "The dots show the exact variance of the square root of a Poisson count. "
            "It starts higher for tiny means, then settles on 0.25. "
            "So build the interval for root x with plus or minus 1.96 times a half, and square the endpoints. "
            f"For our 11 faults that gives {fmt(SQRT[0])} to {fmt(SQRT[1])} faults a week."
        ) as t:
            self.play(Create(ax), FadeIn(ytag), run_time=0.8)
            t.wait_until("The derivative of the square")
            self.play(d.show(0), run_time=1.2)
            t.wait_until("Square it, multiply")
            self.play(d.show(1), run_time=1.2)
            t.wait_until("The dots show")
            self.play(Create(lim), FadeIn(pts, lag_ratio=0.1), run_time=1.6)
            t.wait_until("So build the interval")
            self.play(d.show(2), run_time=1.2)

    def log_scale(self):
        self.slide("log-scale", "The log scale cannot go below zero", book_section="s-large-sample-intervals-from-the-delta-method")
        d = kit.Derivation(
            [
                r"g(x) = \ln x, \quad g'(\mu) &= \frac1\mu",
                r"\operatorname{Var}(\ln X) &\approx \frac{1}{\mu^2}\,\mu = \frac1\mu",
                rf"\exp\!\big(\ln x \pm 1.96/\sqrt{{x}}\big)/4 &= ({LOGI[0]:.2f},\ {LOGI[1]:.2f})",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        bullets = kit.bullets(
            [
                r"Endpoints are positive for every count $x > 0$.",
                r"The interval is asymmetric: longer on the upper side.",
                r"It fails at $x = 0$, where $\ln x$ does not exist.",
            ],
            size=th.SIZE_SMALL, width=10.5, marker_color=self.color,
        )
        col = VGroup(d, bullets).arrange(DOWN, buff=0.6, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "The log is the other popular scale. "
            "The derivative of the log is 1 over mu. "
            "So the variance of the log of a count is about 1 over mu. "
            "That depends on the rate, but its standard error, 1 over root x, is easy to estimate. "
            "Build the interval for the log of the count, and exponentiate. "
            f"For our faults the result is {fmt(LOGI[0])} to {fmt(LOGI[1])}. "
            "Because the exponential is always positive, the endpoints can never be negative. "
            "The interval is also asymmetric, with more room above the estimate than below it, which suits a "
            "right-skewed count. "
            "Its one weakness is a count of zero, where the log does not exist."
        ) as t:
            self.play(d.show(0), run_time=1.0)
            t.wait_until("So the variance of the log")
            self.play(d.show(1), run_time=1.2)
            t.wait_until("Build the interval")
            self.play(d.show(2), run_time=1.2)
            t.wait_until("Because the exponential")
            self.play(FadeIn(bullets[0], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("The interval is also")
            self.play(FadeIn(bullets[1], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("Its one weakness")
            self.play(FadeIn(bullets[2], shift=RIGHT * 0.15), run_time=0.6)

    def exact_gamma(self):
        self.slide("exact-gamma", "The exact interval comes from a gamma", book_section="s-large-sample-intervals-from-the-delta-method")
        d = kit.Derivation(
            [
                r"P\big(\text{Poisson}(\mu) \ge x\big) &= P\big(\text{Gamma}(x, 1) \le \mu\big)",
                r"\mu_L &= \tfrac12\,\chi^2_{2x,\ 0.975}, \qquad \mu_U = \tfrac12\,\chi^2_{2x+2,\ 0.025}",
                rf"\lambda &\in \big({EXACT[0]:.2f},\ {EXACT[1]:.2f}\big)",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        note = kit.prose(r"Same trick as Clopper-Pearson: invert two exact one-sided tests. "
                         r"(Upper-tail notation for $\chi^2$.)", size=th.SIZE_SMALL, color=th.INK_3, width=11)
        col = VGroup(d, note).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "And the exact interval? "
            "It uses the same idea as Clopper and Pearson: invert two exact one-sided tests. "
            "For the Poisson, there is a neat identity. "
            "The chance that a Poisson count is at least x equals the chance that a gamma variable with shape x "
            "is at most the mean. "
            "A gamma with an integer shape is a chi-square in disguise, so the endpoints are chi-square "
            "quantiles, divided by 2. "
            f"With x equal to 11, the interval for the weekly rate is {fmt(EXACT[0])} to {fmt(EXACT[1])}. "
            "No normal approximation is involved, so it is the benchmark for the others."
        ) as t:
            t.wait_until("For the Poisson, there is")
            self.play(d.show(0), run_time=1.4)
            t.wait_until("A gamma with an integer")
            self.play(d.show(1), run_time=1.4)
            t.wait_until("With x equal to 11")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("No normal approximation")
            self.play(FadeIn(note), run_time=0.7)

    def five_bars(self):
        self.slide("five-bars", "Five intervals for the same eleven faults", book_section="s-large-sample-intervals-from-the-delta-method")
        ax = kit.axes([0, 6, 1], [0, 6.6, 1], width=8.4, height=4.2, show_y_axis=False,
                      x_numbers=[0, 1, 2, 3, 4, 5, 6], x_label=r"\text{faults per week}")
        rows = [("raw", RAW, th.BAD), ("square root", SQRT, self.colors[1]), ("log", LOGI, th.INK_3),
                ("exact", EXACT, self.color), ("likelihood ratio", LR, th.TEAL)]
        bars = VGroup()
        labs = VGroup()
        for i, (nm, (lo, hi), c) in enumerate(rows):
            y = 5.8 - i * 1.2
            bars.add(interval_bar(ax, lo, hi, y, c))
            labs.add(kit.label(f"{nm}", size=th.SIZE_LABEL, color=c).next_to(ax.c2p(hi, y), RIGHT, buff=0.15))
        est = kit.vline(ax, LAM, 6.4, color=th.INK)
        tab = VGroup(*[kit.label(f"{lo:.2f} to {hi:.2f}", size=th.SIZE_LABEL - 2, color=th.INK_3).next_to(ax.c2p(lo, 5.8 - i * 1.2), LEFT, buff=0.15)
                       for i, (_, (lo, hi), _) in enumerate(rows)])
        plot = VGroup(ax, est, bars, labs, tab)
        self.place(plot)
        with self.narrate(
            "Here are all the intervals for 11 faults in 4 weeks, on one axis. "
            f"The raw interval sits furthest to the left, from {fmt(RAW[0])} to {fmt(RAW[1])}. "
            f"The square-root interval moves right, to {fmt(SQRT[0])} to {fmt(SQRT[1])}. "
            f"The log interval goes further right, {fmt(LOGI[0])} to {fmt(LOGI[1])}. "
            f"The exact interval, {fmt(EXACT[0])} to {fmt(EXACT[1])}, is the reference. "
            "The last bar is the likelihood-ratio interval from chapter 14: it keeps every rate whose "
            "log-likelihood is within 1.92 of the peak. "
            f"It gives {fmt(LR[0])} to {fmt(LR[1])}. "
            "Scales matter, but notice that the likelihood-ratio interval needs no choice of scale: it is the "
            "same whichever way you write the parameter."
        ) as t:
            self.play(Create(ax), Create(est), run_time=0.8)
            t.wait_until("The raw interval")
            self.play(GrowFromCenter(bars[0]), FadeIn(labs[0]), FadeIn(tab[0]), run_time=0.9)
            t.wait_until("The square-root interval")
            self.play(GrowFromCenter(bars[1]), FadeIn(labs[1]), FadeIn(tab[1]), run_time=0.9)
            t.wait_until("The log interval")
            self.play(GrowFromCenter(bars[2]), FadeIn(labs[2]), FadeIn(tab[2]), run_time=0.9)
            t.wait_until("The exact interval,")
            self.play(GrowFromCenter(bars[3]), FadeIn(labs[3]), FadeIn(tab[3]), run_time=0.9)
            t.wait_until("The last bar")
            self.play(GrowFromCenter(bars[4]), FadeIn(labs[4]), FadeIn(tab[4]), run_time=0.9)

    def count_coverage(self):
        self.slide("count-coverage", "Coverage across all rates", book_section="s-large-sample-intervals-from-the-delta-method")
        lo = 0.8
        ax = shifted_axes([0, 40, 10], lo, 1.0, 0.05, width=8.0, height=3.9, x_numbers=[0, 10, 20, 30, 40],
                          y_ticks=[0.8, 0.9, 1.0], decimals=0, y_decimals=1, x_label=r"\mu")
        cols = {"raw": th.BAD, "sqrt": self.colors[1], "log": self.colors[2], "exact": self.color}
        lines = {k: polyline(ax, MUS, PCOV[k], cols[k], stroke=2.2, lo=lo, top=1.0) for k in cols}
        nominal = DashedLine(ax.c2p(0, 0.95 - lo), ax.c2p(40, 0.95 - lo), color=th.INK, stroke_width=2)
        ylab = kit.label("exact coverage of the interval for the mean", size=th.SIZE_LABEL, color=th.INK_3)
        plot = VGroup(ax, nominal, *lines.values())
        ylab.next_to(plot, UP, buff=0.15).align_to(plot, LEFT)
        key = kit.legend([(r"\text{raw}", th.BAD), (r"\text{square root}", self.colors[1]), (r"\text{log}", self.colors[2]),
                          (r"\text{exact}", self.color)])
        avg = kit.table(
            [[nm, f"{PCOV[k].mean():.3f}"] for nm, k in [("raw", "raw"), ("square root", "sqrt"), ("log", "log"), ("exact", "exact")]],
            header=["scale", "average"], align=["l", "r"], size=th.SIZE_LABEL, col_gap=0.4, row_gap=0.2)
        side = VGroup(key, avg).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(VGroup(ylab, plot), side).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        self.place(row)
        with self.narrate(
            "Which is best on average? "
            "Compute the exact coverage of each interval for every mean from 2 to 40, the way we did for "
            "proportions. "
            f"The raw interval, in red, averages {fmt(100 * PCOV['raw'].mean(), 1)} percent, and is worst when "
            "the mean is small. "
            f"The square-root interval does better, at {fmt(100 * PCOV['sqrt'].mean(), 1)} percent. "
            f"The log interval is better still on average, at {fmt(100 * PCOV['log'].mean(), 1)} percent, but "
            "it dips for the smallest means. "
            f"The exact interval never falls below {pct(PCOV['exact'].min())}, and averages "
            f"{fmt(100 * PCOV['exact'].mean(), 1)}. "
            "Like Clopper and Pearson, it is safe and a little conservative."
        ) as t:
            self.play(Create(ax), Create(nominal), FadeIn(ylab), run_time=1.0)
            t.wait_until("The raw interval")
            self.play(Create(lines["raw"]), FadeIn(key), FadeIn(avg.rules), FadeIn(VGroup(*avg.cells[0])),
                      FadeIn(VGroup(*avg.cells[1])), run_time=1.6)
            t.wait_until("The square-root interval does")
            self.play(Create(lines["sqrt"]), FadeIn(VGroup(*avg.cells[2])), run_time=1.4)
            t.wait_until("The log interval is")
            self.play(Create(lines["log"]), FadeIn(VGroup(*avg.cells[3])), run_time=1.4)
            t.wait_until("The exact interval never")
            self.play(Create(lines["exact"]), FadeIn(VGroup(*avg.cells[4])), run_time=1.4)

    def scale_rule(self):
        self.slide("scale-rule", "A rule for choosing the scale", book_section="s-large-sample-intervals-from-the-delta-method")
        rows = kit.bullets(
            [
                r"Find a function $g$ for which $g(\hat\theta)$ is close to normal, with a variance that does not "
                r"depend on $\theta$.",
                r"Build $g(\hat\theta) \pm z\,\text{SE}$ on that scale.",
                r"Transform both endpoints back.",
                r"Count: $\sqrt{x}$. Proportion: $\arcsin\sqrt{\hat p}$. Correlation: Fisher's $z$.",
            ],
            size=th.SIZE_BODY, width=11.6, marker_color=self.color,
        )
        self.place(rows)
        with self.narrate(
            "So there is a general rule. "
            "Look for a function of the estimate that is close to normal, and whose variance does not depend on "
            "the parameter. "
            "Build the ordinary interval on that scale. "
            "Then transform both endpoints back. "
            "For a count, that function is the square root. "
            "For a proportion, it is the arcsine of the square root, and for a correlation it is Fisher's "
            "z transform. "
            "The delta method tells you which function works, and the transform-back step guarantees that the "
            "interval respects the range of the parameter."
        ) as t:
            for row, frag in zip(rows, ["Look for a function", "Build the ordinary", "Then transform", "For a count"]):
                t.wait_until(frag)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.7)

    # Broken assumptions ---------------------------------------------------------

    def skew_t(self):
        self.slide("skew-t", "A skewed population and the t interval", book_section="s-breaking-the-assumptions-on-purpose")
        ax = kit.axes([-0.5, 3.5, 1], [0, 1.0, 0.25], width=7.6, height=3.5, show_y_axis=False)
        bars = VGroup()
        tags = VGroup()
        for i, n in enumerate((10, 40)):
            cov, below, above = EXP_T[n]
            x = 1.0 + i * 1.8
            y0 = 0.0
            seg = VGroup()
            for v, c in [(cov, th.GOOD), (below, th.BAD), (above, th.WARN)]:
                a, b = ax.c2p(x - 0.6, y0), ax.c2p(x + 0.6, y0 + v)
                r = Rectangle(width=b[0] - a[0], height=max(b[1] - a[1], 1e-3), fill_color=c, fill_opacity=0.85, stroke_width=0)
                r.move_to([(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 0])
                seg.add(r)
                y0 += v
            bars.add(seg)
            tags.add(kit.label(f"n = {n}", size=th.SIZE_LABEL, color=th.INK_2).next_to(ax.c2p(x, 0), DOWN, buff=0.2))
        key = kit.legend([(r"\text{covers}", th.GOOD), (r"\text{interval wholly below the mean}", th.BAD),
                          (r"\text{interval wholly above}", th.WARN)])
        nums = VGroup(*[
            kit.prose(rf"$n = {n}$: covers ${EXP_T[n][0] * 100:.1f}\%$; below ${EXP_T[n][1] * 100:.1f}\%$; above "
                      rf"${EXP_T[n][2] * 100:.1f}\%$", size=th.SIZE_SMALL, color=th.INK_2, width=None) for n in (10, 40)
        ]).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        side = VGroup(key, nums).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(VGroup(ax, bars, tags), side).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "The undergraduate lecture listed the assumptions. "
            "Next, break them, and measure the damage. "
            "The chapter 12 advanced lecture measures skew for a claims population, so here the exponential shows the mechanism. "
            "First, a skewed population. "
            "Draw samples from an exponential distribution, which has a long right tail, and build the nominal "
            "95 percent t interval for the mean. "
            f"With 10 observations, it covers only {fmt(100 * EXP_T[10][0], 1)} percent. "
            f"Of the {fmt(100 * (1 - EXP_T[10][0]), 1)} percent it misses, almost all of it, "
            f"{fmt(100 * EXP_T[10][1], 1)} percent, is intervals that lie wholly below the mean. "
            f"Only {fmt(100 * EXP_T[10][2], 1)} percent lie wholly above. "
            f"With 40 observations, coverage improves to {fmt(100 * EXP_T[40][0], 1)} percent, but it is still "
            "short."
        ) as t:
            self.play(Create(ax), FadeIn(tags), run_time=0.8)
            t.wait_until("Draw samples from")
            self.play(FadeIn(key), run_time=0.6)
            t.wait_until("With 10 observations")
            self.play(FadeIn(bars[0]), FadeIn(nums[0]), run_time=1.0)
            t.wait_until("Of the")
            self.play(Indicate(bars[0][1], color=th.BAD), run_time=1.0)
            t.wait_until("With 40 observations")
            self.play(FadeIn(bars[1]), FadeIn(nums[1]), run_time=1.0)

    def skew_why(self):
        self.slide("skew-why", "Why: a low mean comes with a low s", book_section="s-breaking-the-assumptions-on-purpose")
        panels = []
        for nm, gen, seed, mu, corr in [("exponential, mean 1", lambda g: g.exponential(1, (250, 10)), 1655, 1.0, CORR_EXP),
                                        ("normal, mean 1", lambda g: g.normal(1, 1, (250, 10)), 1656, 1.0, CORR_NORM)]:
            x = gen(kit.rng(seed))
            m, s = x.mean(1), x.std(1, ddof=1)
            h = T10 * s / np.sqrt(10)
            miss = (m - h > mu) | (m + h < mu)
            ax = kit.axes([0, 2.5, 0.5], [0, 2.5, 0.5], width=4.9, height=3.5, x_numbers=[0, 1, 2], y_numbers=[0, 1, 2],
                          x_label=r"\bar x", y_label="s")
            pts = VGroup(*[Dot(ax.c2p(float(np.clip(a, 0, 2.5)), float(np.clip(b, 0, 2.5))), radius=0.045,
                               color=th.BAD if mm else th.INK_4) for a, b, mm in zip(m, s, miss)])
            cap = kit.label(nm, size=th.SIZE_LABEL, color=th.INK_2)
            cc = kit.prose(rf"correlation of $\bar x$ and $s$: ${corr:.2f}$", size=th.SIZE_LABEL, color=th.INK_3, width=None)
            panels.append(VGroup(cap, VGroup(ax, pts), cc).arrange(DOWN, buff=0.25))
        row = VGroup(*panels).arrange(RIGHT, buff=0.8)
        self.place(row)
        with self.narrate(
            "Why does skew hurt? "
            "Each dot is one sample of 10, plotted by its mean and its standard deviation. "
            "Red dots are samples whose interval missed the true mean of 1. "
            "On the right, for a normal population, the mean and the standard deviation are unrelated. "
            f"Their correlation is {fmt(CORR_NORM)}. "
            "On the left, for the exponential, they move together. "
            f"The correlation is {fmt(CORR_EXP)}. "
            "A sample that misses the long tail has a low mean and a low standard deviation, together. "
            "So its interval is both too low and too short, and it misses. "
            "The t pivot needs the mean and the standard deviation to be independent, and that is a property of "
            "the normal distribution."
        ) as t:
            self.play(FadeIn(panels[0]), FadeIn(panels[1]), run_time=1.4)
            t.wait_until("On the right, for a normal")
            self.play(Indicate(panels[1][1], color=th.INK_2, scale_factor=1.03), run_time=1.0)
            t.wait_until("On the left, for the exponential")
            self.play(Indicate(panels[0][1], color=th.BAD, scale_factor=1.03), run_time=1.0)

    def kurt_variance(self):
        self.slide("kurt-variance", "The variance interval does not heal", book_section="s-breaking-the-assumptions-on-purpose")
        ax = kit.axes([-0.5, 8, 1], [0, 1.0, 0.25], width=8.4, height=3.4, show_y_axis=False)
        bars = VGroup()
        vals = VGroup()
        tags = VGroup()
        for i, (n, _, _) in enumerate(VAR_N):
            x = 1.2 + i * 2.5
            for j, (v, c) in enumerate([(VAR_NORM[n], th.INK_4), (VAR_EXP[n], self.color)]):
                xx = x + (j - 0.5) * 0.75
                b = pmf_bars(ax, [xx], [v], [c], frac=0.7)
                bars.add(b)
                vals.add(kit.label(f"{v:.3f}", size=th.SIZE_LABEL - 2, color=th.INK_2).next_to(ax.c2p(xx, v), UP, buff=0.06))
            tags.add(kit.label(f"n = {n}", size=th.SIZE_LABEL, color=th.INK_2).next_to(ax.c2p(x, 0), DOWN, buff=0.2))
        nominal = DashedLine(ax.c2p(-0.5, 0.95), ax.c2p(8, 0.95), color=th.INK, stroke_width=2)
        key = kit.legend([(r"\text{normal population}", th.INK_4), (r"\text{exponential population}", self.color)])
        plot = VGroup(ax, nominal, tags, bars, vals)
        row = VGroup(plot, key).arrange(DOWN, buff=0.35)
        self.place(row)
        with self.narrate(
            "Second, heavy tails and the interval for a variance. "
            "The postgraduate lecture showed this for a Laplace population, so here is a more skewed one. "
            "The central limit theorem rescues the interval for the mean as n grows. "
            "Does it rescue the chi-square interval for the variance? "
            "Simulate it. "
            f"For a normal population, the interval covers about {pct(VAR_NORM[20])} at every sample size. "
            f"For an exponential population, it covers {pct(VAR_EXP[20])} when n is 20. "
            f"At n equal to 100 it covers {pct(VAR_EXP[100])}. "
            f"At n equal to 1000 it covers {pct(VAR_EXP[1000])}. "
            "More data does not fix it. "
            "The coverage is heading to a limit, and that limit is well below 95 percent."
        ) as t:
            self.play(Create(ax), Create(nominal), FadeIn(tags), FadeIn(key), run_time=1.0)
            t.wait_until("For a normal population")
            self.play(FadeIn(bars[0]), FadeIn(bars[2]), FadeIn(bars[4]), FadeIn(vals[0]), FadeIn(vals[2]), FadeIn(vals[4]),
                      run_time=1.2)
            t.wait_until("For an exponential population")
            self.play(FadeIn(bars[1]), FadeIn(vals[1]), run_time=0.8)
            t.wait_until("At n equal to 100 it")
            self.play(FadeIn(bars[3]), FadeIn(vals[3]), run_time=0.8)
            t.wait_until("At n equal to 1000")
            self.play(FadeIn(bars[5]), FadeIn(vals[5]), run_time=0.8)

    def kurt_why(self):
        self.slide("kurt-why", "The limit is 67 percent", book_section="s-breaking-the-assumptions-on-purpose")
        ax = kit.axes([-6, 6, 2], [0, 0.46, 0.1], width=7.4, height=3.3, show_y_axis=False,
                      x_numbers=[-6, -4, -2, 0, 2, 4, 6], x_label="z")
        assumed = kit.density(ax, lambda v: stats.norm.pdf(v, 0, 1), color=th.INK_4, fill_opacity=0.0)
        actual = kit.density(ax, lambda v: stats.norm.pdf(v, 0, 2), color=self.color, fill_opacity=0.10)
        cut = kit.tail(ax, actual.curve, -Z, Z, color=self.color, opacity=0.35)
        l1 = kit.vline(ax, -Z, stats.norm.pdf(-Z, 0, 2), color=th.INK)
        l2 = kit.vline(ax, Z, stats.norm.pdf(Z, 0, 2), color=th.INK)
        k1 = kit.label("assumed: sd 1", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax.c2p(0.9, 0.38), RIGHT, buff=0.1)
        k2 = kit.label("actual: sd 2", size=th.SIZE_LABEL, color=self.color).next_to(ax.c2p(2.2, 0.15), RIGHT, buff=0.1)
        plot = VGroup(ax, assumed, actual, cut, l1, l2, k1, k2)
        d = kit.Derivation(
            [
                r"\operatorname{Var}(S^2) &\approx \frac{\mu_4 - \sigma^4}{n}",
                r"\mu_4 = 9\sigma^4 \ &\Rightarrow\ \text{sd is } \sqrt{8/2} = 2 \times \text{assumed}",
                rf"2\Phi(0.98) - 1 &= {VAR_LIMIT:.3f}",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        row = VGroup(plot, d).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "The reason is the fourth moment. "
            "The postgraduate lecture gave the formula, so here we use it to compute the limit. "
            "The chi-square interval assumes the variance of S squared is 2 sigma to the fourth over n. "
            "That holds for a normal population only. "
            "In general it is mu 4 minus sigma to the fourth, over n, where mu 4 is the fourth central moment. "
            "For the exponential, mu 4 is 9 sigma to the fourth. "
            "So the true standard deviation of S squared is twice what the interval assumes. "
            "The interval still cuts at plus or minus 1.96, but the real spread is twice as wide. "
            f"So it covers the area between those lines under the wider curve, and that is {fmt(VAR_LIMIT, 2)}. "
            "No sample size escapes this, because the problem is in the shape of the population, not in n."
        ) as t:
            self.play(Create(ax), Create(assumed.curve), FadeIn(k1), run_time=1.0)
            t.wait_until("In general it is")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("For the exponential")
            self.play(d.show(1), Create(actual.curve), FadeIn(actual.area), FadeIn(k2), run_time=1.6)
            t.wait_until("The interval still cuts")
            self.play(Create(l1), Create(l2), run_time=0.7)
            t.wait_until("So it covers the area")
            self.play(FadeIn(cut), d.show(2), run_time=1.3)

    def cluster_draw(self):
        self.slide("cluster-draw", "Clustered data are less informative", book_section="s-breaking-the-assumptions-on-purpose")
        g = kit.rng(1672)
        k, m, rho = 8, 5, 0.2
        off = g.normal(0, np.sqrt(rho), k)
        x = off[:, None] + g.normal(0, np.sqrt(1 - rho), (k, m))
        ax = kit.axes([-3, 3, 1], [0, k + 1, 1], width=6.8, height=4.2, show_y_axis=False, x_numbers=[-3, -2, -1, 0, 1, 2, 3])
        pal = [self.colors[0], self.colors[1], self.colors[2], th.TEAL]
        rows_ = []
        means = VGroup()
        for i in range(k):
            c = pal[i % 4]
            y = k - i
            rows_.append(VGroup(*[Dot(ax.c2p(float(v), y), radius=0.075, color=c, fill_opacity=0.85) for v in x[i]]))
            means.add(Line(ax.c2p(float(x[i].mean()), y - 0.3), ax.c2p(float(x[i].mean()), y + 0.3), color=c, stroke_width=5))
        dots = VGroup(*rows_)
        zero = kit.vline(ax, 0, k + 0.7, color=th.INK)
        plot = VGroup(ax, zero, dots, means)
        d = kit.Derivation(
            [
                r"\operatorname{Var}(\bar X) &= \frac{\sigma^2}{n}\,\big(1 + (m - 1)\rho\big)",
                rf"&= \frac{{\sigma^2}}{{n}} \times {DEFF:.1f}",
                rf"2\Phi(1.96/\sqrt{{{DEFF:.1f}}}) - 1 &= {CL_THEORY:.3f}",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        row = VGroup(plot, d).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "Third, clustering. "
            "The undergraduate lecture lists independence as an assumption, and here we measure what it costs. "
            "Imagine pupils in classrooms. "
            "Each row is one classroom of 5 pupils, and the short bars are classroom means. "
            "The classrooms differ from one another more than random noise would predict, so the pupils in one "
            "room resemble each other. "
            "Statisticians measure this with the intra-class correlation, here 0.2. "
            "Forty such pupils do not carry the information of 40 independent ones. "
            "The variance of the mean is inflated by 1 plus m minus 1, times rho, which is a factor of "
            f"{fmt(DEFF, 1)} for classes of 5. "
            "An interval that ignores this uses a standard error that is too small. "
            f"Its coverage is about {pct(CL_THEORY)}, not 95."
        ) as t:
            self.play(Create(ax), Create(zero), run_time=0.8)
            t.wait_until("Each row is")
            self.play(LaggedStart(*[FadeIn(r_, lag_ratio=0.1) for r_ in dots], lag_ratio=0.25), run_time=2.4)
            self.play(FadeIn(means), run_time=0.8)
            t.wait_until("Statisticians measure this")
            self.play(d.show(0), run_time=1.2)
            t.wait_until("The variance of the mean")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("Its coverage is about")
            self.play(d.show(2), run_time=1.0)

    def cluster_fix(self):
        self.slide("cluster-fix", "Treat the clusters as the sample", book_section="s-breaking-the-assumptions-on-purpose")
        ax = kit.axes([-0.5, 5, 1], [0, 1.0, 0.25], width=6.6, height=3.4, show_y_axis=False)
        b1 = pmf_bars(ax, [1.0], [CL_IND], [th.BAD], frac=0.9)
        b2 = pmf_bars(ax, [3.2], [CL_MEANS], [th.GOOD], frac=0.9)
        v1 = kit.label(f"{CL_IND:.3f}", size=th.SIZE_LABEL, color=th.INK_2).next_to(ax.c2p(1.0, CL_IND), UP, buff=0.08)
        v2 = kit.label(f"{CL_MEANS:.3f}", size=th.SIZE_LABEL, color=th.INK_2).next_to(ax.c2p(3.2, CL_MEANS), UP, buff=0.08)
        t1 = kit.label("ignore", size=th.SIZE_LABEL - 2, color=th.INK_2).next_to(ax.c2p(1.0, 0), DOWN, buff=0.2)
        t2 = kit.label("20 means", size=th.SIZE_LABEL - 2, color=th.INK_2).next_to(ax.c2p(3.2, 0), DOWN, buff=0.2)
        nominal = DashedLine(ax.c2p(-0.5, 0.95), ax.c2p(5, 0.95), color=th.INK, stroke_width=2)
        plot = VGroup(ax, nominal, b1, b2, v1, v2, t1, t2)
        bl = kit.bullets(
            [
                r"20 classrooms of 5 pupils, $\rho = 0.2$.",
                r"One interval treating 100 pupils as independent.",
                r"One interval, $t_{19}$, on the 20 classroom means.",
            ],
            size=th.SIZE_SMALL, width=5.4, marker_color=self.color,
        )
        row = VGroup(plot, bl).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "What is the fix? "
            "The simplest one is to treat the clusters, not the pupils, as the observations. "
            "Simulate 20 classrooms of 5 pupils, with intra-class correlation 0.2, 50,000 times. "
            f"The naive interval, which treats 100 pupils as independent, covers {fmt(100 * CL_IND, 1)} percent. "
            "Next, take the 20 classroom means, and build a t interval with 19 degrees of freedom from those. "
            f"It covers {fmt(100 * CL_MEANS, 1)} percent. "
            "You lose some sample size, but the interval is honest. "
            "The same logic applies to repeated measurements on the same person, and to any data where "
            "observations come in groups."
        ) as t:
            self.play(Create(ax), Create(nominal), FadeIn(bl), run_time=1.0)
            t.wait_until("The naive interval")
            self.play(FadeIn(b1), FadeIn(t1), FadeIn(v1), run_time=1.0)
            t.wait_until("Next, take the 20")
            self.play(FadeIn(b2), FadeIn(t2), FadeIn(v2), run_time=1.0)

    def many_intervals(self):
        self.slide("many-intervals", "Ten intervals, one claim", book_section="s-where-intervals-go-next-in-this-book")
        g = kit.rng(1691)
        h1, h2 = Z / np.sqrt(20), Z_BONF / np.sqrt(20)
        pick = None
        for _ in range(400):
            mm = g.normal(0, 1 / np.sqrt(20), 10)
            miss = np.abs(mm) > h1
            if miss.sum() == 1 and np.all(np.abs(mm) <= h2):
                pick = mm
                break
        mm = pick if pick is not None else g.normal(0, 1 / np.sqrt(20), 10)

        def panel(h, title):
            ax = kit.axes([-1, 1, 0.5], [0, 11, 1], width=4.8, height=3.8, show_y_axis=False,
                          x_numbers=[-1, -0.5, 0, 0.5, 1], decimals=1)
            bars = VGroup(*[interval_bar(ax, v - h, v + h, 10 - i, th.BAD if abs(v) > h else self.color, stroke=4, cap=0.1)
                            for i, v in enumerate(mm)])
            z0 = kit.vline(ax, 0, 10.8, color=th.INK)
            cap = kit.label(title, size=th.SIZE_LABEL, color=th.INK_2)
            return VGroup(cap, VGroup(ax, z0, bars)).arrange(DOWN, buff=0.25), bars

        p1, bars1 = panel(h1, "each at 95%")
        p2, bars2 = panel(h2, f"each at 99.5%, z = {Z_BONF:.2f}")
        nums = VGroup(
            kit.prose(rf"$0.95^{{10}} = {0.95 ** 10:.3f}$ \ (simulated ${TEN_PLAIN * 100:.1f}\%$)", size=th.SIZE_SMALL, color=th.INK_2, width=None),
            kit.prose(rf"$0.995^{{10}} = {0.995 ** 10:.3f}$ \ (simulated ${TEN_BONF * 100:.1f}\%$)", size=th.SIZE_SMALL, color=th.INK_2, width=None),
        )
        c1 = VGroup(p1, nums[0]).arrange(DOWN, buff=0.25)
        c2 = VGroup(p2, nums[1]).arrange(DOWN, buff=0.25)
        row = VGroup(c1, c2).arrange(RIGHT, buff=0.8)
        self.place(row)
        with self.narrate(
            "Last theme: reporting many intervals. "
            "A study reports ten 95 percent intervals, one for each of ten independent quantities. "
            "The chance that all ten cover is 0.95 to the power 10, which is about 60 percent. "
            "On the left is one sample of ten intervals. "
            "One of them, in red, has missed. "
            f"Over 100,000 repeats, all ten cover in only {fmt(100 * TEN_PLAIN, 1)} percent of studies. "
            "To restore 95 percent for the whole set, give each interval a miss rate of 0.05 over 10, which is half a percent. "
            f"That is a cut-off of {fmt(Z_BONF)} instead of 1.96, and it is Bonferroni's correction, which also works when the quantities are dependent. "
            "The intervals on the right are wider, and the same sample has no misses. "
            f"All ten cover in {fmt(100 * TEN_BONF, 1)} percent of studies."
        ) as t:
            self.play(FadeIn(p1), run_time=0.9)
            t.wait_until("On the left is")
            self.play(FadeIn(nums[0]), run_time=0.7)
            t.wait_until("To restore 95 percent")
            self.play(FadeIn(p2), run_time=0.9)
            t.wait_until("The intervals on the right")
            self.play(FadeIn(nums[1]), run_time=0.7)

    # Choosing and reporting ---------------------------------------------------

    def which_interval(self):
        self.slide("which-interval", "Which interval for which data", book_section="s-where-intervals-go-next-in-this-book")
        tab = kit.table(
            [
                ["One mean, normal-ish data", r"$t$ interval"],
                ["A proportion", "Wilson, or Clopper-Pearson for a guarantee"],
                ["Two independent means", "Welch"],
                ["Before and after, same subjects", r"$t$ on the differences"],
                ["The next observation", "Prediction interval"],
                ["A count or rate", r"Exact, or on the $\sqrt{x}$ scale"],
                ["A variance", r"Chi-square, if the data are close to normal"],
                ["Grouped data", "Treat the groups as the sample"],
            ],
            header=["you have", "use"], align=["l", "l"], size=th.SIZE_SMALL, col_gap=0.8, row_gap=0.2)
        self.place(tab)
        with self.narrate(
            "Here is a summary of the choices. "
            "For one mean from roughly normal data, use the t interval. "
            "For a proportion, use Wilson, or Clopper and Pearson if you need a guarantee. "
            "For two independent means, use Welch. "
            "For before and after data on the same subjects, take the differences and use a t interval. "
            "For the next observation, use a prediction interval. "
            "For a count, use the exact interval, or build one on the square-root scale. "
            "For a variance, the chi-square interval is fine only when the data are close to normal. "
            "And for grouped data, treat the groups as the sample."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.6)
            for i, frag in enumerate(["For one mean", "For a proportion", "For two independent", "For before and after",
                                      "For the next observation", "For a count", "For a variance", "And for grouped"]):
                t.wait_until(frag)
                self.play(FadeIn(VGroup(*tab.cells[i + 1])), run_time=0.5)

    def reporting(self):
        self.slide("reporting", "What a good report states", book_section="s-where-intervals-go-next-in-this-book")
        rows = kit.bullets(
            [
                r"The estimate, the interval, and the level: $2.75$ faults a week, $95\%$ interval $1.37$ to $4.92$.",
                r"The method: the exact Poisson interval.",
                r"The sample size or count: $11$ faults in $4$ weeks.",
                r"The assumption you are leaning on: faults arrive at a steady rate, independently.",
                r"What the interval is not: not a probability for this rate, and not a range for next week's count.",
            ],
            size=th.SIZE_SMALL, width=12.2, marker_color=self.color,
        )
        self.place(rows)
        with self.narrate(
            "To finish, here is how to write an interval down so that it can be trusted. "
            f"State the estimate, the interval, and the level: {fmt(LAM)} faults a week, with a 95 percent "
            f"interval from {fmt(EXACT[0])} to {fmt(EXACT[1])}. "
            "Name the method, here the exact Poisson interval. "
            "Give the sample size or the count, here 11 faults in 4 weeks. "
            "Say which assumption you are leaning on, here a steady rate and independent arrivals, "
            "because that is what the coverage depends on. "
            "And remember what the interval is not. "
            "It is not a probability that this rate lies in the range, and it is not a range for next week's "
            "count. "
            "That last job belongs to a prediction interval."
        ) as t:
            for row, frag in zip(rows, ["State the estimate", "Name the method", "Give the sample", "Say which assumption",
                                        "And remember what"]):
                t.wait_until(frag)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.7)
