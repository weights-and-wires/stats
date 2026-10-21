"""Chapter 20, advanced undergraduate tier: using the chi-square tests well.

A longer lecture that follows the undergraduate pages and their deep file. It teaches what neither
the undergraduate lecture (why Pearson's statistic is chi-square) nor the postgraduate lecture
(score test, likelihood ratio, conditioning) covers: a goodness-of-fit pass that hides a failure,
power and effect size, how exact small-table p-values behave, paired counts, Simpson's paradox, and
quiet failures of the assumptions (impossible cells, clustered units).

Numbers (checked with numpy and scipy; simulations use kit.rng with the seeds named):

- Foundations. Cafe drinks 38, 52, 61, 49 against 50 each (n = 200): X^2 = 5.40 on 3 df, p = 0.145,
  5% cutoff 7.81, residuals -1.70, 0.28, 1.56, -0.14. Reminder table 90, 30 / 72, 48: attendance
  0.75 and 0.60, X^2 = 6.15 on 1 df, p = 0.0131, odds ratio 2.0, phi = 0.160.
- Breakdowns per day (deep undergrad file), 200 days, counts 58, 62, 42, 22, 10, 6: total 282, mean
  1.41, E = 48.83, 68.85, 48.54, 22.81, 8.04, 2.93; merged 4-or-more cell O = 16, E = 10.97;
  residuals 1.31, -0.83, -0.94, -0.17, 1.52; X^2 = 5.62 on 5 - 1 - 1 = 3 df, p = 0.132. Variance
  1.71. Dispersion index sum (x - xbar)^2 / xbar = 241.4 on 199 df, p = 0.0215. Simulation (seed
  2051, 4000 datasets of 200 days, negative binomial with mean 1.41 and variance 1.71 against
  Poisson 1.41): goodness of fit rejects 26.0% (overdispersed) and 5.7% (Poisson); dispersion index
  rejects 61.1% and 4.9%.
- Effect size. 5000, 5000 / 5200, 4800: X^2 = 8.00, p = 0.0047, V = 0.020. 9, 1 / 5, 5: X^2 = 3.81,
  p = 0.051, V = 0.436. Reminder phi = 0.160; doubling every count gives X^2 = 12.31, V = 0.160.
- Power, spinner p0 = 0.25 x 4, truth 0.35, 0.2167 x 3 (3 df, cutoff 7.81): sum (p - p0)^2 / p0 =
  0.05333 per spin; noncentrality for power 0.80 is 10.90, so n = 204.4, round up to 205 (lambda =
  10.93, power 0.8007). Power 0.467 at n = 100, 0.790 at 200, 0.934 at 300. Simulation (seed 2052,
  100,000 experiments of 205 spins): mean X^2 13.88 against 13.93 predicted; 77.3% exceed 7.81
  against 80.1% predicted; 4.93% under the null. Targeted two-sided test of sector A alone, 0.25
  against 0.35, power 0.80: n = 156.3. Two-by-two plan 0.75 against 0.60: phi^2 = 0.02564, 1-df
  noncentrality for power 0.80 is 7.849, N = 306.1 (153 per group); simulation (seed 2056, 40,000
  studies of 153 + 153): 80.75%; the clinic's 240 patients have power 0.699.
- Small table 8, 2 / 3, 7 (margins 10, 10 and 11, 9): expected 5.5, 4.5; Pearson X^2 = 5.05, p =
  0.0246; Yates 3.23, p = 0.0722; Fisher two-sided 0.0698. Yates: |O - E| = 2.5, (2.5 - 0.5)^2 = 4,
  4(2/5.5 + 2/4.5) = 3.23. Hypergeometric over improvers on plan A, 1 to 10: two-sided p-values
  0.0001, 0.0055, 0.0698, 0.3698, 1, 1, 0.3698, 0.0698, 0.0055, 0.0001; rejection region at 5% has
  probability 0.00548 under the null. Exact sizes at nominal 5%, two groups of 10, common rate 0.1,
  0.2, 0.3, 0.5: Pearson 0.90%, 2.99%, 3.71%, 4.22%; Fisher (equal to Yates) 0.11%, 0.76%, 1.19%,
  1.28%. One-sided: Fisher 0.45%, 1.50%, 1.86%, 2.11%; mid-p 0.51%, 2.37%, 3.99%, 4.39%. One-sided
  for plan A: Fisher 0.0349, mid-p 0.0188.
- Shuffle test, 3 x 3 table 3, 0, 2 / 0, 4, 1 / 2, 1, 2 (n = 15, all expected 1.67 to 2.0):
  X^2 = 8.40, chi2_4 p = 0.0780; 20,000 shuffles of the column labels (seed 2053): p =
  (1 + 3059) / 20,001 = 0.153.
- Paired counts 52, 6 / 22, 40 (n = 120; b = 6, c = 22): McNemar (c - b)^2 / (b + c) = 256/28 =
  9.14, p = 0.0025; exact binomial p = 0.0037; z = 3.02. Unpaired 58 / 120 against 74 / 120: X^2 =
  4.31, p = 0.0379. Rise 0.133: paired SE 0.0424 (CI 0.050 to 0.216), unpaired SE 0.0636 (0.009 to
  0.258). Simulation (seed 2054, 20,000 studies of 120 pairs, cell probabilities 0.45, 0.10, 0.10,
  0.35 for the null and 0.43, 0.05, 0.18, 0.34 for the effect): McNemar 5.46% and 87.9%; unpaired
  0.19% and 52.2%.
- Simpson (deep postgrad file): mild 45, 5 / 340, 60 (rates 0.90, 0.85; OR 1.59, X^2 = 0.90, p =
  0.34); severe 150, 150 / 20, 30 (0.50, 0.40; OR 1.50, X^2 = 1.72, p = 0.19); pooled 195, 155 /
  360, 90: rates 0.557 and 0.800, OR 0.315, X^2 = 54.7. Mantel-Haenszel OR 1.527. Severe share 300 of
  350 treated (0.857) against 50 of 450 control (0.111); recovery 385 of 450 mild (0.856) and 170 of
  350 severe (0.486). CMH 2.61 on 1 df, p = 0.106, treated recoveries 195 against 188.5 expected;
  G^2 for [AC][BC] 2.71 on 2 df, p = 0.258.
- Structural zero: women 30, 45, 25; men 0, 60, 40. Independence expected counts 15 (antenatal), 52.5,
  32.5 per row; X^2 = 35.6 on 2 df, p = 1.9e-8; the impossible cell contributes 15. Without it, 45,
  25 / 60, 40: X^2 = 0.32 on 1 df, p = 0.571.
- Households: 100 households of 4, four brands equally likely, with probability 0.3 a household
  answers in unison. deff = 1 + 3 x 0.3 = 1.9. Simulation (seed 2055, 20,000 surveys): mean X^2
  5.71 (3 x 1.9 = 5.70), variance of a brand's count 1.906 times the multinomial value, 24.8% exceed
  7.81; X^2 / 1.9 exceeds it 4.92% of the time.
"""

from manim import *
from scipy import optimize, stats

import kit
from kit import theme as th

# Foundations -----------------------------------------------------------------

DRINKS = np.array([38, 52, 61, 49])
DRINK_E = np.full(4, 50.0)
DRINK_X2 = float(((DRINKS - DRINK_E) ** 2 / DRINK_E).sum())
DRINK_RES = (DRINKS - DRINK_E) / np.sqrt(DRINK_E)
DRINK_P = float(stats.chi2.sf(DRINK_X2, 3))
CRIT3 = float(stats.chi2.ppf(0.95, 3))
Z_95 = float(stats.norm.ppf(0.975))

REMIND = np.array([[90, 30], [72, 48]])
REM_X2, REM_P, _, REM_E = stats.chi2_contingency(REMIND, correction=False)
REM_PHI = float(np.sqrt(REM_X2 / REMIND.sum()))
REM_OR = float(REMIND[0, 0] * REMIND[1, 1] / (REMIND[0, 1] * REMIND[1, 0]))

# Goodness of fit in practice -------------------------------------------------

DAYS = np.array([58, 62, 42, 22, 10, 6])
N_DAYS = int(DAYS.sum())
LAM = float((np.arange(6) * DAYS).sum() / N_DAYS)
_pm = stats.poisson.pmf(np.arange(5), LAM)
POIS_E = N_DAYS * np.r_[_pm, 1 - _pm.sum()]  # cells 0..4, then 5 or more
CELL_O = np.r_[DAYS[:4], DAYS[4:].sum()]
CELL_E = np.r_[POIS_E[:4], POIS_E[4:].sum()]
CELL_RES = (CELL_O - CELL_E) / np.sqrt(CELL_E)
GOF_X2 = float(((CELL_O - CELL_E) ** 2 / CELL_E).sum())
GOF_P = float(stats.chi2.sf(GOF_X2, 3))
DAY_VAR = float(((np.arange(6) - LAM) ** 2 * DAYS).sum() / (N_DAYS - 1))
DISP = float(((np.arange(6) - LAM) ** 2 * DAYS).sum() / LAM)
DISP_P = float(stats.chi2.sf(DISP, N_DAYS - 1))


def _gof_and_dispersion(sample):
    lam = sample.mean()
    cnt = np.r_[[(sample == k).sum() for k in range(4)], (sample >= 4).sum()]
    q = stats.poisson.pmf(np.arange(4), lam)
    e = len(sample) * np.r_[q, 1 - q.sum()]
    x2 = ((cnt - e) ** 2 / e).sum()
    d = ((sample - lam) ** 2).sum() / lam
    return stats.chi2.sf(x2, 3) < 0.05, stats.chi2.sf(d, len(sample) - 1) < 0.05


def _gof_simulation():
    rng = kit.rng(2051)
    r = LAM**2 / (DAY_VAR - LAM)
    pnb = r / (r + LAM)
    out = np.zeros((2, 2))
    reps = 4000
    for _ in range(reps):
        out[0] += _gof_and_dispersion(rng.negative_binomial(r, pnb, size=N_DAYS))
        out[1] += _gof_and_dispersion(rng.poisson(LAM, size=N_DAYS))
    return out / reps  # rows: overdispersed, Poisson; columns: gof, dispersion


GOF_SIM = _gof_simulation()

# Power and effect size -------------------------------------------------------

BIG_TABLE = np.array([[5000, 5000], [5200, 4800]])
SMALL_TABLE = np.array([[9, 1], [5, 5]])
BIG_X2, BIG_P, _, _ = stats.chi2_contingency(BIG_TABLE, correction=False)
SMALL_X2, SMALL_P, _, _ = stats.chi2_contingency(SMALL_TABLE, correction=False)
BIG_V = float(np.sqrt(BIG_X2 / BIG_TABLE.sum()))
SMALL_V = float(np.sqrt(SMALL_X2 / SMALL_TABLE.sum()))
REM2_X2 = float(stats.chi2_contingency(REMIND * 2, correction=False)[0])

SP0 = np.full(4, 0.25)
SP1 = np.array([0.35, 0.65 / 3, 0.65 / 3, 0.65 / 3])
SP_W = float(((SP1 - SP0) ** 2 / SP0).sum())  # 0.0533 per spin
NC_NEEDED = float(optimize.brentq(lambda l: stats.ncx2.sf(CRIT3, 3, l) - 0.8, 1, 60))  # 10.90
SP_N = int(np.ceil(NC_NEEDED / SP_W))  # 205
SP_LAM = SP_N * SP_W


def sp_power(n):
    return float(stats.ncx2.sf(CRIT3, 3, n * SP_W))


_z = stats.norm.ppf
TARGET_N = float(((_z(0.975) * np.sqrt(0.25 * 0.75) + _z(0.8) * np.sqrt(0.35 * 0.65)) / 0.10) ** 2)  # 156.3


def _spin_simulation():
    rng = kit.rng(2052)
    e = SP_N * SP0
    o1 = rng.multinomial(SP_N, SP1, size=100_000)
    o0 = rng.multinomial(SP_N, SP0, size=100_000)
    x1 = ((o1 - e) ** 2 / e).sum(1)
    x0 = ((o0 - e) ** 2 / e).sum(1)
    return x1, x0


SPIN_X1, SPIN_X0 = _spin_simulation()
SPIN_POWER = float((SPIN_X1 > CRIT3).mean())
SPIN_SIZE = float((SPIN_X0 > CRIT3).mean())

PA, PB = 0.75, 0.60
PBAR = (PA + PB) / 2
REM_PHI2 = (PA - PB) ** 2 / (4 * PBAR * (1 - PBAR))
NC1 = float(optimize.brentq(lambda l: stats.ncx2.sf(stats.chi2.ppf(0.95, 1), 1, l) - 0.8, 1, 60))  # 7.85
REM_N = NC1 / REM_PHI2  # 306
REM_POWER_240 = float(stats.ncx2.sf(stats.chi2.ppf(0.95, 1), 1, 240 * REM_PHI2))


def _reminder_simulation():
    rng = kit.rng(2056)
    x = rng.binomial(153, PA, 40_000)
    y = rng.binomial(153, PB, 40_000)
    pb = (x + y) / 306
    xx = (x / 153 - y / 153) ** 2 / (pb * (1 - pb) * (2 / 153))
    return float((xx > stats.chi2.ppf(0.95, 1)).mean())


REM_SIM_POWER = _reminder_simulation()

# Small tables ----------------------------------------------------------------

PLANS = np.array([[8, 2], [3, 7]])
PL_X2, PL_P, _, PL_E = stats.chi2_contingency(PLANS, correction=False)
PL_YX2, PL_YP, _, _ = stats.chi2_contingency(PLANS, correction=True)
PL_FP = float(stats.fisher_exact(PLANS)[1])
PL_A = np.arange(1, 11)
PL_PMF = stats.hypergeom.pmf(PL_A, 20, 11, 10)  # improved count on plan A, margins 10, 10 | 11, 9
PL_STEP_P = np.array([PL_PMF[PL_PMF <= q * (1 + 1e-9)].sum() for q in PL_PMF])
PL_ONE = float(stats.hypergeom.sf(7, 20, 11, 10))  # P(A >= 8)
PL_MID = PL_ONE - 0.5 * float(PL_PMF[7])
PL_REJECT = float(PL_PMF[PL_STEP_P <= 0.05].sum())


def _exact_sizes(pi, n1=10, n2=10):
    """Exact size of two-sided Pearson and Fisher, and one-sided Fisher and mid-p, at nominal 5%."""
    px = stats.binom.pmf(np.arange(n1 + 1), n1, pi)
    py = stats.binom.pmf(np.arange(n2 + 1), n2, pi)
    out = dict(pearson=0.0, yates=0.0, fisher=0.0, one=0.0, mid=0.0)
    for i in range(n1 + 1):
        for j in range(n2 + 1):
            t = i + j
            if t == 0 or t == n1 + n2:
                continue
            w = px[i] * py[j]
            tab = np.array([[i, n1 - i], [j, n2 - j]], dtype=float)
            e = np.outer(tab.sum(1), tab.sum(0)) / tab.sum()
            x2 = ((tab - e) ** 2 / e).sum()
            a = np.arange(max(0, t - n2), min(n1, t) + 1)
            h = stats.hypergeom.pmf(a, n1 + n2, t, n1)
            ho = stats.hypergeom.pmf(i, n1 + n2, t, n1)
            two = h[h <= ho * (1 + 1e-9)].sum()
            one = stats.hypergeom.sf(i - 1, n1 + n2, t, n1)
            yx2 = ((np.maximum(np.abs(tab - e) - 0.5, 0) ** 2) / e).sum()
            out["pearson"] += w * (stats.chi2.sf(x2, 1) < 0.05)
            out["yates"] += w * (stats.chi2.sf(yx2, 1) < 0.05)
            out["fisher"] += w * (two <= 0.05)
            out["one"] += w * (one <= 0.05)
            out["mid"] += w * (one - 0.5 * ho <= 0.05)
    return out


PIS = [0.1, 0.2, 0.3, 0.5]
SIZES = [_exact_sizes(p) for p in PIS]

SHIFTS = np.array([[3, 0, 2], [0, 4, 1], [2, 1, 2]])
SH_X2, SH_P, _, SH_E = stats.chi2_contingency(SHIFTS, correction=False)


def _shuffle_test():
    rng = kit.rng(2053)
    rows, cols = [], []
    for i in range(3):
        for j in range(3):
            rows += [i] * SHIFTS[i, j]
            cols += [j] * SHIFTS[i, j]
    rows, cols = np.array(rows), np.array(cols)
    rs, cs = SHIFTS.sum(1), SHIFTS.sum(0)
    e = np.outer(rs, cs) / SHIFTS.sum()
    vals = np.empty(20_000)
    for b in range(vals.size):
        t = np.bincount(rows * 3 + rng.permutation(cols), minlength=9).reshape(3, 3)
        vals[b] = ((t - e) ** 2 / e).sum()
    p = (1 + (vals >= SH_X2 - 1e-9).sum()) / (1 + vals.size)
    return vals, float(p)


SH_VALS, SH_PERM_P = _shuffle_test()

# Paired counts ---------------------------------------------------------------

PAIRED = np.array([[52, 6], [22, 40]])  # before pass/fail by after pass/fail
PB_B, PB_C = int(PAIRED[0, 1]), int(PAIRED[1, 0])
PB_N = int(PAIRED.sum())
MC_STAT = (PB_B - PB_C) ** 2 / (PB_B + PB_C)
MC_P = float(stats.chi2.sf(MC_STAT, 1))
MC_EXACT = float(stats.binomtest(PB_B, PB_B + PB_C, 0.5).pvalue)
UNPAIRED = np.array([[58, 62], [74, 46]])
UN_X2, UN_P, _, _ = stats.chi2_contingency(UNPAIRED, correction=False)
PB_DIFF = (PB_C - PB_B) / PB_N
PB_SE = float(np.sqrt((PB_B + PB_C) - (PB_B - PB_C) ** 2 / PB_N) / PB_N)
_p1, _p2 = 58 / 120, 74 / 120
UN_SE = float(np.sqrt(_p1 * (1 - _p1) / 120 + _p2 * (1 - _p2) / 120))


def _paired_simulation():
    rng = kit.rng(2054)
    res = []
    for probs in ([0.45, 0.10, 0.10, 0.35], [0.43, 0.05, 0.18, 0.34]):
        o = rng.multinomial(PB_N, probs, size=20_000)
        a, b, c, d = o.T
        m = (b - c) ** 2 / np.maximum(b + c, 1)
        p1, p2 = (a + b) / PB_N, (a + c) / PB_N
        pb = (p1 + p2) / 2
        x = (p1 - p2) ** 2 / (np.where(pb * (1 - pb) > 0, pb * (1 - pb), 1) * (2 / PB_N))
        res.append(((stats.chi2.sf(m, 1) < 0.05).mean(), (stats.chi2.sf(x, 1) < 0.05).mean()))
    return res  # [(mcnemar, unpaired) under the null, then under the alternative]


PAIR_SIM = _paired_simulation()

# Three-way tables ------------------------------------------------------------

MILD = np.array([[45, 5], [340, 60]])
SEVERE = np.array([[150, 150], [20, 30]])
POOLED = MILD + SEVERE


def odds_ratio(t):
    return float(t[0, 0] * t[1, 1] / (t[0, 1] * t[1, 0]))


OR_MILD, OR_SEV, OR_POOL = odds_ratio(MILD), odds_ratio(SEVERE), odds_ratio(POOLED)
OR_MH = float(
    sum(t[0, 0] * t[1, 1] / t.sum() for t in (MILD, SEVERE)) / sum(t[0, 1] * t[1, 0] / t.sum() for t in (MILD, SEVERE))
)
POOL_X2, POOL_P, _, _ = stats.chi2_contingency(POOLED, correction=False)
MILD_X2, MILD_P, _, _ = stats.chi2_contingency(MILD, correction=False)
SEV_X2, SEV_P, _, _ = stats.chi2_contingency(SEVERE, correction=False)
_A = sum(t[0, 0] for t in (MILD, SEVERE))
_EA = sum(t[0].sum() * t[:, 0].sum() / t.sum() for t in (MILD, SEVERE))
_VA = sum(
    t[0].sum() * t[1].sum() * t[:, 0].sum() * t[:, 1].sum() / (t.sum() ** 2 * (t.sum() - 1)) for t in (MILD, SEVERE)
)
CMH = float((_A - _EA) ** 2 / _VA)
CMH_P = float(stats.chi2.sf(CMH, 1))
CMH_EXP = float(_EA)
G2_COND = float(
    sum(2 * (t * np.log(t / (np.outer(t.sum(1), t.sum(0)) / t.sum()))).sum() for t in (MILD, SEVERE))
)
G2_P = float(stats.chi2.sf(G2_COND, 2))

# Quiet failures --------------------------------------------------------------

CLINIC = np.array([[30, 45, 25], [0, 60, 40]])  # women, men by visit type; men cannot attend antenatal
_ce = np.outer(CLINIC.sum(1), CLINIC.sum(0)) / CLINIC.sum()
CL_NAIVE_X2 = float(((CLINIC - _ce) ** 2 / _ce).sum())
CL_NAIVE_P = float(stats.chi2.sf(CL_NAIVE_X2, 2))
CL_E_IMPOSSIBLE = float(_ce[1, 0])
CL_REST = CLINIC[:, 1:]
CL_X2, CL_P, _, _ = stats.chi2_contingency(CL_REST, correction=False)

HH, HM, HRHO, HK = 100, 4, 0.3, 4
DEFF = 1 + (HM - 1) * HRHO


def _household_simulation():
    rng = kit.rng(2055)
    reps = 20_000
    shared = rng.random((reps, HH)) < HRHO
    head = rng.integers(0, HK, size=(reps, HH))
    indep = rng.integers(0, HK, size=(reps, HH, HM))
    cat = np.where(shared[:, :, None], head[:, :, None], indep)
    o = np.stack([(cat == i).sum((1, 2)) for i in range(HK)], 1)
    n = HH * HM
    e = n / HK
    x2 = ((o - e) ** 2 / e).sum(1)
    return x2, float(o[:, 0].var() / (n * 0.25 * 0.75))


HH_X2, HH_VAR_RATIO = _household_simulation()
HH_REJECT = float((HH_X2 > CRIT3).mean())
HH_REJECT_FIXED = float((HH_X2 / DEFF > CRIT3).mean())


# Drawing helpers -------------------------------------------------------------


def columns(series, cats, ymax, ymin=0.0, width=7.0, height=3.4, colors=None, outline=(), fmt="{:.0f}",
            bar_frac=0.8, cat_size=th.SIZE_LABEL):
    """Grouped columns drawn at the origin, bottoms on y = 0 (or the zero line for negative values).

    `series` is a list of lists (one per series, one value per category). Returns a VGroup with
    `.bars[j][i]`, `.tags[j][i]`, `.cats`, and `.base`. Series listed in `outline` are drawn unfilled.
    """
    ns, nc = len(series), len(cats)
    sc = height / (ymax - ymin)
    zero = -ymin * sc
    slot = width / nc
    bw = slot * bar_frac / ns
    colors = colors or [th.ACCENT] * ns
    base = Line([0, zero, 0], [width, zero, 0], color=th.INK_3, stroke_width=th.STROKE_AXIS)
    bars, tags = [], []
    for j, vals in enumerate(series):
        brow, trow = VGroup(), VGroup()
        for i, v in enumerate(vals):
            x = (i + 0.5) * slot + (j - (ns - 1) / 2) * bw
            h = max(abs(v) * sc, 0.03)
            r = Rectangle(
                width=bw * 0.92, height=h, stroke_color=colors[j], stroke_width=3 if j in outline else 1.5,
                fill_color=colors[j], fill_opacity=0.0 if j in outline else 0.8,
            )
            r.move_to([x, zero + (h / 2 if v >= 0 else -h / 2), 0])
            tag = kit.label(fmt.format(v), size=th.SIZE_LABEL, color=th.INK_2 if j not in outline else th.INK_3)
            tag.next_to(r, UP if v >= 0 else DOWN, buff=0.08)
            brow.add(r)
            trow.add(tag)
        bars.append(brow)
        tags.append(trow)
    cat_row = VGroup(*[
        kit.label(c, size=cat_size, color=th.INK_2).move_to([(i + 0.5) * slot, -0.34, 0]) for i, c in enumerate(cats)
    ])
    g = VGroup(base, *bars, *tags, cat_row)
    g.bars, g.tags, g.cats, g.base, g.sc, g.w0 = bars, tags, cat_row, base, sc, width
    g.move_to(ORIGIN)
    return g


def level(g, v):
    """The y coordinate of value `v` on a placed chart whose baseline is zero."""
    return g.base.get_y() + v * g.sc * g.base.get_width() / g.w0


def grow(g, j=None):
    """Animations that grow the bars of series `j` (all series if None) from their bottoms."""
    rows = g.bars if j is None else [g.bars[j]]
    return [GrowFromEdge(b, DOWN) for row in rows for b in row]


def open_chart(g):
    """Animations that draw the baseline and category labels, then grow every bar."""
    return [FadeIn(g.base), FadeIn(g.cats)] + grow(g)


def tags_in(g, j=None):
    rows = g.tags if j is None else [g.tags[j]]
    return [FadeIn(t) for row in rows for t in row]


def cell_grid(rows, size=th.SIZE_BODY, w=2.2, h=1.0, header_cols=None, header_rows=None, fills=None):
    """A grid of boxed cells for a small count table. `rows` holds strings (plain text, no maths)."""
    grid = VGroup()
    cells = []
    for r, row in enumerate(rows):
        cr = []
        for c, text in enumerate(row):
            box = RoundedRectangle(width=w, height=h, corner_radius=0.07, stroke_color=th.RULE_STRONG, stroke_width=2,
                                   fill_color=(fills or {}).get((r, c), th.RAISE), fill_opacity=1)
            lab = kit.label(text, size=size, color=th.INK) if text else VMobject()
            lab.move_to(box)
            cell = VGroup(box, lab)
            cell.move_to([c * (w + 0.12), -r * (h + 0.12), 0])
            cr.append(cell)
            grid.add(cell)
        cells.append(cr)
    grid.cells = cells
    grid.move_to(ORIGIN)
    return grid


def count_table(row_labels, col_labels, vals, size=th.SIZE_BODY, w=2.2, h=0.95, fills=None):
    """A count table with grey row and column labels and boxed counts."""
    rows = [[""] + list(col_labels)] + [[rl] + [str(v) for v in vr] for rl, vr in zip(row_labels, vals)]
    g = cell_grid(rows, size=size, w=w, h=h, fills={(r + 1, c + 1): f for (r, c), f in (fills or {}).items()})
    for c in g.cells[0] + [row[0] for row in g.cells]:
        c[0].set_fill(th.CANVAS).set_stroke(opacity=0)
        c[1].set_color(th.INK_3).scale(0.82)
    return g


def interval(line, lo, hi, y, color, text, point=None):
    b = Line(line.n2p(lo) + UP * y, line.n2p(hi) + UP * y, color=color, stroke_width=9)
    caps = VGroup(*[Line(line.n2p(v) + UP * (y - 0.15), line.n2p(v) + UP * (y + 0.15), color=color, stroke_width=3)
                    for v in (lo, hi)])
    lab = kit.prose(text, size=th.SIZE_SMALL, width=None, color=color)
    lab.next_to(b, UP, buff=0.15)
    return VGroup(b, caps, lab)


def pct(v: float) -> str:
    return f"{100 * v:.0f}%"


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "Counts and categories, in practice. How do you test a claim when the data are counts in boxes?"
            )
        )
        self.recap()
        self.cafe()
        self.reminders()
        self.plan()
        # Goodness of fit in practice.
        self.breakdown_data()
        self.merge_cells()
        self.residual_pattern()
        self.dispersion_index()
        self.which_test_notices()
        # Power and effect size.
        self.significant_not_large()
        self.cramers_v()
        self.shifted_statistic()
        self.how_many_spins()
        self.check_by_simulation()
        self.price_of_generality()
        self.two_by_two_plan()
        # Small tables.
        self.small_table()
        self.yates()
        self.p_value_steps()
        self.exact_is_conservative()
        self.mid_p()
        self.shuffle_labels()
        # Paired counts.
        self.paired_table()
        self.who_tells_you()
        self.mcnemar()
        self.wrong_test()
        self.paired_simulation()
        # Three-way tables.
        self.collapsed()
        self.split()
        self.why_reversal()
        self.odds_ratios()
        self.stratum_tests()
        self.conditional_test()
        self.which_table()
        # Quiet failures.
        self.structural_zero()
        self.sampling_zero()
        self.households()
        self.design_effect()
        self.which_tool()
        self.closing_slide(
            [
                r"Test for the failure you fear, as well as the general one.",
                r"Plan with the noncentral curve; report an effect size.",
                r"Small tables: exact, mid-$p$, or shuffled.",
                r"Paired counts: McNemar. Third variable: stratify.",
                r"Check the design: clusters and impossible cells.",
            ],
            narration=(
                "Here is what to keep. "
                "A goodness-of-fit test spreads its power thinly, so when you fear one particular failure, test "
                "for that failure as well. "
                "A p-value is not a size: report an effect size, and plan the sample with the noncentral "
                "chi-square curve. "
                "For small tables, use an exact test, its mid-p version, or a shuffle of the labels. "
                "When the same units are counted twice, use McNemar's test, and when a third variable lurks, "
                "stratify before you pool. "
                "And before any of it, check the design: clusters inflate the statistic, and impossible cells "
                "must leave the table. "
                "The next chapter asks what happens when you run not one of these tests but hundreds."
            ),
            stepping_up=(
                r"The postgraduate lecture proves the score and likelihood-ratio forms of these tests, and "
                r"shows where the chi-square limit fails in sparse tables."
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
            panel = RoundedRectangle(width=4.15, height=4.3, corner_radius=0.12,
                                     fill_color=th.tint(color, 0.10 if filled else 0.05), fill_opacity=1,
                                     stroke_color=color if filled else th.RULE, stroke_width=2.5 if filled else 1.5)
            col.move_to(panel).align_to(panel, UP).shift(DOWN * 0.3)
            col.align_to(panel, LEFT).shift(RIGHT * 0.22)
            return VGroup(panel, col)

        ug = card("Undergraduate lecture", th.tier_color("undergrad"),
                  r"Why Pearson's statistic is chi-square: counts as a multinomial vector, a projection, one "
                  r"degree of freedom lost per estimated parameter, two designs, Fisher's test, residuals.")
        pg = card("Postgraduate lecture", th.tier_color("postgrad"),
                  r"The theory: $X^2$ as a score test, the likelihood-ratio $G^2$, conditioning on margins, "
                  r"log-linear models, sparse tables and estimated parameters.")
        me = card("In this lecture", self.color,
                  r"Using the tests well: what a pass can hide, power and effect size, small tables, paired "
                  r"counts, Simpson's paradox, and clustered or impossible data.",
                  filled=True)
        tallest = max(c[1].height for c in (ug, pg, me)) + 0.6
        for c in (ug, pg, me):
            c[0].stretch_to_fit_height(tallest)
            c[1].align_to(c[0], UP).shift(DOWN * 0.3)
        row = VGroup(ug, pg, me).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        foot = kit.prose(r"\textit{Unsure of the basics? Watch the school lecture, then the undergraduate slides "
                         r"``A table of counts is a random vector'' and ``Two designs, one table'', first.}",
                         size=th.SIZE_LABEL, color=th.INK_3, width=row.width)
        col = VGroup(row, foot).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "Here is where this lecture sits. "
            "The undergraduate lecture explains why Pearson's statistic follows a chi-square distribution: counts "
            "as a multinomial vector, a projection, one degree of freedom lost for each estimated parameter, the "
            "two sampling designs, Fisher's exact test, and residuals. "
            "The postgraduate lecture covers the theory: the score test, the likelihood-ratio statistic, "
            "conditioning on margins, log-linear models, and sparse tables. "
            "This lecture adds material neither of those covers. "
            "It is about using these tests well: what a test that passes can hide, how much data you need, what "
            "to do with small tables, paired counts, a third variable, and data that break the assumptions. "
            "If the basics are unfamiliar, watch the school lecture first, then the undergraduate slides on a "
            "table of counts as a random vector, and on two designs, one table. "
            "The next two slides rebuild only what you need to follow along."
        ) as t:
            t.wait_until("The undergraduate lecture explains")
            self.play(FadeIn(ug, shift=UP * 0.1), run_time=0.8)
            t.wait_until("The postgraduate lecture covers")
            self.play(FadeIn(pg, shift=UP * 0.1), run_time=0.8)
            t.wait_until("This lecture adds")
            self.play(FadeIn(me, shift=UP * 0.1), run_time=0.8)
            t.wait_until("If the basics")
            self.play(FadeIn(foot), run_time=0.8)

    def cafe(self):
        self.slide("cafe", "Observed against expected", book_section="s-why-pearson-s-statistic-is-asymptotically-chi-square")
        ch = columns([list(DRINKS), list(DRINK_E)], ["Espresso", "Latte", "Mocha", "Tea"], ymax=70, width=6.6,
                     height=3.3, colors=[self.color, th.INK_3], outline=(1,))
        leg = kit.legend([(r"\text{observed}", self.color), (r"\text{expected, 50 each}", th.INK_3)])
        side = VGroup(
            kit.formula(r"X^2 = \sum_i \frac{(O_i - E_i)^2}{E_i} = " + f"{DRINK_X2:.1f}", size=th.SIZE_MATH_SMALL),
            kit.prose(rf"Under the plan, $X^2 \approx \chi^2_3$: $p = {DRINK_P:.2f}$.", size=th.SIZE_SMALL, width=4.8),
            kit.prose(rf"The $5\%$ cutoff is ${CRIT3:.2f}$. The sales do not contradict the plan.",
                      size=th.SIZE_SMALL, width=4.8, color=th.INK_3),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        left = VGroup(ch, leg).arrange(DOWN, buff=0.35)
        group = VGroup(left, side).arrange(RIGHT, buff=0.7)
        self.place(group)
        with self.narrate(
            "Start with the smallest working example. "
            "A café plans its stock as if its four hot drinks sell equally. "
            "Over 200 sales, it counts 38 espressos, 52 lattes, 61 mochas, and 49 teas, against 50 expected of "
            "each. "
            "Pearson's statistic squares each gap, divides by the expected count, and adds the results. "
            "Here it comes to 5.4. "
            "If the plan were right, that statistic would follow a chi-square distribution with 3 degrees of "
            "freedom, four categories minus one. "
            "The probability of a value at least this large is 0.14, and the 5 percent cutoff is 7.81. "
            "So these sales do not contradict the plan. "
            "Every later slide asks one question about this machinery: how to use it well."
        ) as t:
            self.play(FadeIn(left[1]), *open_chart(ch), run_time=1.2)
            self.play(*tags_in(ch), run_time=0.5)
            t.wait_until("Pearson's statistic squares")
            self.play(Write(side[0]), run_time=1.2)
            t.wait_until("If the plan were right")
            self.play(FadeIn(side[1]), run_time=0.8)
            t.wait_until("So these sales")
            self.play(FadeIn(side[2]), run_time=0.8)

    def reminders(self):
        self.slide("reminders", "A two-by-two table, read properly", book_section="s-tests-of-independence-and-homogeneity")
        grid = cell_grid([["", "attended", "missed"], ["reminder", "90", "30"], ["none", "72", "48"]],
                         size=th.SIZE_BODY, w=2.4, h=0.95)
        for c in grid.cells[0] + [grid.cells[1][0], grid.cells[2][0]]:
            c[0].set_fill(th.CANVAS).set_stroke(opacity=0)
        for r in (0, 1, 2):
            if r:
                grid.cells[r][0][1].set_color(th.INK_3)
        for c in grid.cells[0]:
            c[1].set_color(th.INK_3)
        side = VGroup(
            kit.prose(rf"Attendance: ${100 * 90 / 120:.0f}\%$ with a reminder, ${100 * 72 / 120:.0f}\%$ without.",
                      size=th.SIZE_SMALL, width=5.4),
            kit.prose(rf"$X^2 = {REM_X2:.2f}$ on $1$ degree of freedom, $p = {REM_P:.3f}$.",
                      size=th.SIZE_SMALL, width=5.4),
            kit.prose(rf"Odds ratio ${REM_OR:.1f}$; $\varphi = {REM_PHI:.2f}$.", size=th.SIZE_SMALL, width=5.4),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(grid, side).arrange(RIGHT, buff=0.9)
        self.place(group)
        hl = kit.mark(VGroup(grid.cells[1][1], grid.cells[2][1]))
        with self.narrate(
            "The second example is a table with two rows. "
            "A clinic texts a reminder to 120 patients and none to another 120. "
            "Of those reminded, 90 attend, which is 75 percent. "
            "Of the others, 72 attend, which is 60 percent. "
            "Pearson's statistic is 6.15 on one degree of freedom, and the p-value is 0.013. "
            "The odds of attending are twice as large with a reminder. "
            "The last number, φ, is 0.16, and it will matter in a few minutes: it measures how strong the "
            "association is, whereas the p-value measures only how hard it is to blame chance."
        ) as t:
            self.play(FadeIn(grid), run_time=1.0)
            t.wait_until("Of those reminded")
            self.play(FadeIn(hl), FadeIn(side[0]), run_time=0.8)
            t.wait_until("Pearson's statistic is")
            self.play(FadeIn(side[1]), run_time=0.8)
            t.wait_until("The odds of attending")
            self.play(FadeIn(side[2]), run_time=0.8)

    def plan(self):
        self.slide("plan", "Six questions about using the tests", book_section="s-what-you-already-know")
        rows = kit.bullets(
            [
                r"A goodness-of-fit test passed. What did it miss?",
                r"$p$ is small, or not. How big is the effect, and how much data did you need?",
                r"The table is small. Which $p$-value can you trust?",
                r"The same people are counted twice. What changes?",
                r"A third variable sits behind the table. Which table is the answer?",
                r"The units are clustered, or a cell is impossible. What breaks?",
            ],
            size=th.SIZE_BODY - 2, width=11.8, marker_color=self.color,
        )
        self.place(rows)
        with self.narrate(
            "Six questions organise the rest of the lecture. "
            "First, a goodness-of-fit test passed. What did it miss? "
            "Second, a p-value is small, or it is not. How big is the effect, and how much data did you need? "
            "Third, the table is small. Which p-value can you trust? "
            "Fourth, the same people are counted twice. What changes? "
            "Fifth, a third variable sits behind the table. Which table is the answer? "
            "Sixth, the units are clustered, or a cell is impossible. What breaks? "
            "Each question gets its own worked example, and the last slide gathers the answers."
        ) as t:
            for row, frag in zip(rows, ["First,", "Second,", "Third,", "Fourth,", "Fifth,", "Sixth,"]):
                t.wait_until(frag)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.6)

    # Goodness of fit in practice ---------------------------------------------

    def breakdown_data(self):
        self.slide("breakdown-data", "Breakdowns per day: does a Poisson fit?",
                   book_section="s-goodness-of-fit-with-an-estimated-rate-in-full")
        ch = columns([list(DAYS), list(POIS_E)], ["0", "1", "2", "3", "4", "5"], ymax=80, width=7.4, height=3.5,
                     colors=[self.color, th.INK_3], outline=(1,), fmt="{:.0f}")
        ch.tags[1].set_opacity(0)  # keep the outlines clean; the next slide lists the expected counts
        leg = kit.legend([(r"\text{days observed}", self.color), (r"\text{expected, Poisson}", th.INK_3)])
        xl = kit.label("breakdowns in a day", size=th.SIZE_LABEL, color=th.INK_3)
        left = VGroup(ch, xl, leg).arrange(DOWN, buff=0.3)
        side = VGroup(
            kit.formula(rf"\hat\lambda = \frac{{282}}{{200}} = {LAM:.2f}", size=th.SIZE_MATH_SMALL),
            kit.prose(r"$E_x = 200\, e^{-\hat\lambda}\hat\lambda^{x}/x!$", size=th.SIZE_SMALL, width=4.6),
        ).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        group = VGroup(left, side).arrange(RIGHT, buff=0.7)
        self.place(group)
        with self.narrate(
            "Here is a second example, taken from a plant that logs machine breakdowns. "
            "Over 200 days, no day had more than 5. "
            "On 58 days nothing broke, on 62 days one machine did, and on 42 days two did. "
            "The total is 282 breakdowns, so the mean is 1.41 per day. "
            "Fit a Poisson distribution with that rate, and multiply each probability by 200 to get the number of "
            "days you would expect for each count. "
            "The outlines show those expectations. "
            "Do the bars and the outlines agree?"
        ) as t:
            self.play(FadeIn(left[1]), FadeIn(leg), *open_chart(ch), run_time=1.2)
            self.play(*tags_in(ch, 0), run_time=0.5)
            t.wait_until("The total is")
            self.play(Write(side[0]), run_time=1.2)
            t.wait_until("Fit a Poisson")
            self.play(FadeIn(side[1]), run_time=0.8)

    def merge_cells(self):
        self.slide("merge-cells", "Merge the thin cells, then test",
                   book_section="s-goodness-of-fit-with-an-estimated-rate-in-full")
        tab = kit.table(
            [[r"$O$", "58", "62", "42", "22", "16"],
             [r"$E$", f"{CELL_E[0]:.2f}", f"{CELL_E[1]:.2f}", f"{CELL_E[2]:.2f}", f"{CELL_E[3]:.2f}",
              f"{CELL_E[4]:.2f}"]],
            header=["breakdowns", "0", "1", "2", "3", "4 or more"], align="r", size=th.SIZE_SMALL)
        note = kit.prose(rf"$E$ for ``5 or more'' alone is ${POIS_E[5]:.2f}$, so merge it with $4$: "
                         rf"${POIS_E[4]:.2f} + {POIS_E[5]:.2f} = {CELL_E[4]:.2f}$.", size=th.SIZE_SMALL, width=None,
                         color=th.INK_3)
        res = kit.formula(rf"X^2 = {GOF_X2:.2f}, \quad df = 5 - 1 - 1 = 3, \quad p = {GOF_P:.2f}",
                          size=th.SIZE_MATH_SMALL)
        verdict = kit.prose(r"The Poisson model is \textbf{not rejected}.", size=th.SIZE_BODY, width=None,
                            color=self.color)
        col = VGroup(tab, note, res, verdict).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "Check the expected counts first. "
            "For five or more breakdowns, the expected count is only 2.93, below the usual floor of 5. "
            "So merge that cell with the four-breakdown cell: 16 days observed, against 10.97 expected. "
            "That leaves five cells. "
            "The rate was estimated from the data, so the degrees of freedom are five, minus one, minus one, "
            "which is 3. "
            "Pearson's statistic is 5.62, and the p-value is 0.13. "
            "The Poisson model is not rejected."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(VGroup(*tab.cells[1])), run_time=0.9)
            t.wait_until("For five or more")
            self.play(FadeIn(note), run_time=0.7)
            t.wait_until("So merge")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.7)
            t.wait_until("The rate was")
            self.play(Write(res), run_time=1.2)
            t.wait_until("The Poisson model is not")
            self.play(FadeIn(verdict), run_time=0.6)

    def residual_pattern(self):
        self.slide("residual-pattern", "A pass can hide a pattern", book_section="s-residuals-from-a-chi-square-test")
        ch = columns([list(CELL_RES)], ["0", "1", "2", "3", "4 or more"], ymax=2.2, ymin=-1.6, width=7.0,
                     height=3.7, colors=[self.color], fmt="{:.2f}")
        for b, v in zip(ch.bars[0], CELL_RES):
            b.set_fill(th.ORANGE if v > 0 else th.TEAL, 0.8).set_stroke(th.ORANGE if v > 0 else th.TEAL)
        yl = kit.label("Pearson residual, by breakdowns per day", size=th.SIZE_LABEL, color=th.INK_3)
        left = VGroup(ch, yl).arrange(DOWN, buff=0.3)
        side = VGroup(
            kit.prose(r"Too many days with none, too many with four or more, too few in between.",
                      size=th.SIZE_SMALL, width=4.8),
            kit.prose(rf"Mean ${LAM:.2f}$, variance ${DAY_VAR:.2f}$. A Poisson has them equal.",
                      size=th.SIZE_SMALL, width=4.8, color=th.INK_3),
        ).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        group = VGroup(left, side).arrange(RIGHT, buff=0.7)
        self.place(group)
        with self.narrate(
            "Now look at the residuals, the gaps before they are squared and added. "
            "The two ends are high: 1.31 for days with none, and 1.52 for days with four or more. "
            "The middle is low. "
            "That shape is the signature of overdispersion. "
            "A model with the same mean but more spread puts extra days at both extremes. "
            "The variance of the daily counts is 1.71 against a mean of 1.41, and a Poisson distribution has the "
            "two equal. "
            "No single cell looked alarming, and the test spread its power across all five."
        ) as t:
            self.play(FadeIn(left[1]), *open_chart(ch), run_time=1.2)
            self.play(*tags_in(ch), run_time=0.5)
            t.wait_until("That shape")
            self.play(FadeIn(side[0]), run_time=0.8)
            t.wait_until("The variance of")
            self.play(FadeIn(side[1]), run_time=0.8)

    def dispersion_index(self):
        self.slide("dispersion-index", "Aim a test at the failure itself",
                   book_section="s-goodness-of-fit-with-an-estimated-rate-in-full")
        ax = kit.axes([140, 260, 20], [0, 0.024, 0.01], width=6.6, height=3.4, show_y_axis=False,
                      x_numbers=[160, 200, 240])
        side = VGroup(
            kit.formula(r"D = \sum_{d=1}^{200} \frac{(x_d - \bar x)^2}{\bar x}", size=th.SIZE_MATH_SMALL),
            kit.prose(rf"$D = {DISP:.1f}$ against $\chi^2_{{199}}$, centred at $199$.", size=th.SIZE_SMALL, width=5.0),
            kit.prose(rf"$p = {DISP_P:.3f}$.", size=th.SIZE_SMALL, width=5.0, color=th.BAD),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.7)
        self.place(group)
        dens = kit.density(ax, lambda v: stats.chi2.pdf(v, N_DAYS - 1), [140, 260], color=self.color)
        tl = kit.tail(ax, dens.curve, DISP, 260)
        mk = kit.vline(ax, DISP, 0.02, color=th.BAD)
        mt = kit.math_label(rf"D = {DISP:.1f}", color=th.BAD).next_to(ax.c2p(DISP, 0.02), UP, buff=0.1)
        with self.narrate(
            "A test aimed at the failure itself is sharper. "
            "A Poisson count has a variance equal to its mean. "
            "So add up the squared distances of the 200 daily counts from their average, and divide by the "
            "average. "
            "If the model is right, this dispersion index follows a chi-square distribution with 199 degrees of "
            "freedom, and sits near 199. "
            "Here it is 241.4, well out in the right tail. "
            "The probability of a value that large is 0.021. "
            "The same data that passed the goodness-of-fit test fail this one."
        ) as t:
            self.play(Create(ax), run_time=0.7)
            self.play(Write(side[0]), run_time=1.2)
            t.wait_until("If the model")
            self.play(FadeIn(dens), FadeIn(side[1]), run_time=1.2)
            t.wait_until("Here it is")
            self.play(Create(mk), FadeIn(mt), FadeIn(tl), run_time=0.9)
            t.wait_until("The probability of")
            self.play(FadeIn(side[2]), run_time=0.7)

    def which_test_notices(self):
        self.slide("which-test-notices", "Which test notices?",
                   book_section="s-goodness-of-fit-with-an-estimated-rate-in-full")
        ch = columns([[100 * GOF_SIM[1, 0], 100 * GOF_SIM[0, 0]], [100 * GOF_SIM[1, 1], 100 * GOF_SIM[0, 1]]],
                     ["Poisson true", "variance 1.71"], ymax=75, width=7.2, height=3.5,
                     colors=[th.INK_3, self.color], fmt="{:.0f}%", bar_frac=0.7)
        leg = kit.legend([(r"\text{goodness of fit}", th.INK_3), (r"\text{dispersion index}", self.color)])
        cap = kit.label("share of 4000 simulated datasets rejected at the 5% level", size=th.SIZE_LABEL,
                        color=th.INK_3)
        col = VGroup(ch, cap, leg).arrange(DOWN, buff=0.35)
        self.place(col)
        with self.narrate(
            "To check that this was not luck, simulate. "
            "Draw 4000 datasets of 200 days, and apply both tests at the 5 percent level. "
            "When the counts really are Poisson, both tests reject about 5 percent of the time, as they should. "
            "Now draw counts with the same mean, 1.41, but a variance of 1.71. "
            "The goodness-of-fit test rejects 26 percent of the time. "
            "The dispersion test rejects 61 percent. "
            "The general test is a good first look. "
            "When you fear one particular failure, test for that failure directly."
        ) as t:
            self.play(FadeIn(cap), FadeIn(leg), FadeIn(ch.base), FadeIn(ch.cats), run_time=0.8)
            t.wait_until("When the counts really")
            self.play(*[GrowFromEdge(ch.bars[j][0], DOWN) for j in (0, 1)], *[FadeIn(ch.tags[j][0]) for j in (0, 1)],
                      run_time=1.0)
            t.wait_until("The goodness-of-fit test rejects")
            self.play(GrowFromEdge(ch.bars[0][1], DOWN), FadeIn(ch.tags[0][1]), run_time=0.8)
            t.wait_until("The dispersion test rejects")
            self.play(GrowFromEdge(ch.bars[1][1], DOWN), FadeIn(ch.tags[1][1]), run_time=0.8)

    # Power and effect size ---------------------------------------------------

    def significant_not_large(self):
        self.slide("significant-not-large", "Significant is not the same as large",
                   book_section="s-the-power-divergence-family-and-local-power")

        def panel(title, tab, line1, line2, color):
            head = kit.label(title, size=th.SIZE_LABEL, color=color, weight=SEMIBOLD)
            g = cell_grid([[f"{tab[0][0]:,}", f"{tab[0][1]:,}"], [f"{tab[1][0]:,}", f"{tab[1][1]:,}"]],
                          size=th.SIZE_SMALL, w=1.9, h=0.85)
            a = kit.prose(line1, size=th.SIZE_SMALL, width=5.4)
            b = kit.prose(line2, size=th.SIZE_SMALL, width=5.4, color=color)
            return VGroup(head, g, a, b).arrange(DOWN, buff=0.3)

        left = panel("10,000 per group", BIG_TABLE.tolist(),
                     rf"$X^2 = {BIG_X2:.1f}$, $p = {BIG_P:.3f}$.", rf"Cramér's $V = {BIG_V:.2f}$", th.BAD)
        right = panel("10 per group", SMALL_TABLE.tolist(),
                      rf"$X^2 = {SMALL_X2:.1f}$, $p = {SMALL_P:.3f}$.", rf"Cramér's $V = {SMALL_V:.2f}$", th.GOOD)
        row = VGroup(left, right).arrange(RIGHT, buff=1.2, aligned_edge=UP)
        self.place(row)
        with self.narrate(
            "A p-value answers one question: could chance alone produce a table like this? "
            "It does not say how big the departure is. "
            "On the left are 10,000 people in each group, with a response rate of 50 percent in one and 52 "
            "percent in the other. "
            "Pearson's statistic is 8.0, and the p-value is 0.005, yet the groups differ by two percentage "
            "points. "
            "On the right are ten people in each group: 9 of 10 against 5 of 10. "
            "The statistic is 3.8, and the p-value is 0.051, yet the gap is 40 points. "
            "Significance and size are different questions."
        ) as t:
            self.play(FadeIn(left[0]), FadeIn(left[1]), run_time=0.8)
            t.wait_until("Pearson's statistic is 8.0")
            self.play(FadeIn(left[2]), run_time=0.7)
            t.wait_until("On the right")
            self.play(FadeIn(right[0]), FadeIn(right[1]), run_time=0.8)
            t.wait_until("The statistic is 3.8")
            self.play(FadeIn(right[2]), run_time=0.7)
            t.wait_until("Significance and size")
            self.play(FadeIn(left[3]), FadeIn(right[3]), run_time=0.8)

    def cramers_v(self):
        self.slide("cramers-v", "An effect size for any table",
                   book_section="s-the-power-divergence-family-and-local-power")
        f = kit.formula(r"V = \sqrt{\frac{X^2}{n\,\min(r-1,\ c-1)}}", size=th.SIZE_MATH)
        line = NumberLine(x_range=[0, 0.5, 0.1], length=10.0, color=th.INK_3, include_numbers=False,
                          stroke_width=th.STROKE_AXIS)
        nums = VGroup(*[kit.math_label(f"{v:.1f}", size=th.SIZE_LABEL - 2).next_to(line.n2p(v), DOWN, buff=0.18)
                        for v in [0, 0.1, 0.2, 0.3, 0.4, 0.5]])

        def pin(v, text, color, up):
            d = Dot(line.n2p(v), radius=0.11, color=color)
            lab = kit.prose(text, size=th.SIZE_LABEL, width=None, color=color)
            lab.next_to(line.n2p(v), UP, buff=0.3 + (0.55 if up else 0))
            st = Line(line.n2p(v) + UP * 0.12, lab.get_bottom() + DOWN * 0.04, color=color, stroke_width=2)
            return VGroup(d, st, lab)

        p1 = pin(BIG_V, rf"huge study, ${BIG_V:.2f}$", th.BAD, False)
        p2 = pin(REM_PHI, rf"reminders, ${REM_PHI:.2f}$", self.color, True)
        p3 = pin(SMALL_V, rf"tiny study, ${SMALL_V:.2f}$", th.GOOD, False)
        note = kit.prose(rf"Double every count in the reminder table: $X^2$ goes from ${REM_X2:.2f}$ to "
                         rf"${REM2_X2:.2f}$, and $V$ stays at ${np.sqrt(REM2_X2 / 480):.2f}$.", size=th.SIZE_SMALL,
                         width=None, color=th.INK_3)
        col = VGroup(f, VGroup(line, nums, p1, p2, p3), note).arrange(DOWN, buff=0.7)
        self.place(col)
        with self.narrate(
            "An effect size answers the missing question. "
            "Cramér's V divides Pearson's statistic by the sample size times the smaller of rows minus one and "
            "columns minus one, and takes the square root. "
            "It runs from 0, for no association, to 1, for a perfect one. "
            "For a two-by-two table it is the correlation between the two yes-or-no variables, called φ. "
            "Place the three tables on the line. "
            "The huge study sits at 0.02, the reminder study at 0.16, and the tiny study at 0.44. "
            "Now double every count in the reminder table. "
            "Pearson's statistic doubles to 12.3, but V stays at 0.16. "
            "The statistic grows with the data. V does not.",
            say=(
            "An effect size answers the missing question. "
            "Cramay's V divides Pearson's statistic by the sample size times the smaller of rows minus one and "
            "columns minus one, and takes the square root. "
            "It runs from 0, for no association, to 1, for a perfect one. "
            "For a two-by-two table it is the correlation between the two yes-or-no variables, called φ. "
            "Place the three tables on the line. "
            "The huge study sits at 0.02, the reminder study at 0.16, and the tiny study at 0.44. "
            "Now double every count in the reminder table. "
            "Pearson's statistic doubles to 12.3, but V stays at 0.16. "
            "The statistic grows with the data. V does not."
            ),
        ) as t:
            self.play(Write(f), run_time=1.4)
            t.wait_until("Place the three")
            self.play(Create(line), FadeIn(nums), run_time=0.8)
            t.wait_until("The huge study")
            self.play(FadeIn(p1), run_time=0.6)
            self.play(FadeIn(p2), run_time=0.6)
            self.play(FadeIn(p3), run_time=0.6)
            t.wait_until("Now double")
            self.play(FadeIn(note), run_time=0.8)

    def shifted_statistic(self):
        self.slide("shifted-statistic", "When the null is false, the statistic shifts right",
                   book_section="s-the-power-divergence-family-and-local-power")
        ax = kit.axes([0, 30, 5], [0, 0.26, 0.1], width=7.0, height=3.5, show_y_axis=False,
                      x_numbers=[0, 5, 10, 15, 20, 25, 30])
        side = VGroup(
            kit.formula(r"\lambda = n \sum_i \frac{(p_i - p_{0i})^2}{p_{0i}}", size=th.SIZE_MATH_SMALL),
            kit.prose(rf"Spinner: $p_0 = 0.25$ for each sector; truth $0.35,\ 0.217,\ 0.217,\ 0.217$. "
                      rf"The sum is ${SP_W:.3f}$ per spin.", size=th.SIZE_SMALL, width=4.9),
            kit.prose(rf"$n = {SP_N}$: $\lambda = {SP_LAM:.1f}$, power $\approx {sp_power(SP_N):.2f}$.",
                      size=th.SIZE_SMALL, width=4.9, color=self.color),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        null = kit.density(ax, lambda v: stats.chi2.pdf(v, 3), [0.05, 30], color=th.INK_3, fill_opacity=0.08)
        alt = kit.density(ax, lambda v: stats.ncx2.pdf(v, 3, SP_LAM), [0.05, 30], color=self.color, fill_opacity=0.12)
        pw = kit.tail(ax, alt.curve, CRIT3, 30, color=th.GOOD, opacity=0.35)
        cut = kit.vline(ax, CRIT3, 0.22, color=th.BAD)
        ct = kit.math_label(rf"{CRIT3:.2f}", color=th.BAD).next_to(ax.c2p(CRIT3, 0.22), UP, buff=0.08)
        nl = kit.math_label(r"\chi^2_3", color=th.INK_3).move_to(ax.c2p(3.7, 0.23))
        al = kit.prose(r"noncentral, $\lambda = 10.9$", size=th.SIZE_LABEL, width=None, color=self.color)
        al.move_to(ax.c2p(20.0, 0.13))
        with self.narrate(
            "Power asks a different question. "
            "If the truth is one particular alternative, how often does the statistic cross the cutoff? "
            "Take a spinner with four sectors. "
            "In theory each comes up a quarter of the time, but in truth sector A comes up 35 percent of the "
            "time, and the others share the remaining 65. "
            "Under that alternative, Pearson's statistic is no longer chi-square. "
            "It is approximately a noncentral chi-square, with the same 3 degrees of freedom, shifted to the "
            "right by lambda. "
            "Lambda is n times the sum of the squared gaps in probability, each divided by the null probability. "
            "For this spinner the sum is 0.053 per spin. "
            "With 205 spins, lambda is 10.9, and the green area beyond the cutoff, 7.81, is the power, about 0.80."
        ) as t:
            self.play(Create(ax), run_time=0.6)
            self.play(FadeIn(null), FadeIn(nl), run_time=0.9)
            t.wait_until("Take a spinner")
            self.play(FadeIn(side[1]), run_time=0.8)
            t.wait_until("Under that alternative")
            self.play(FadeIn(alt), FadeIn(al), run_time=1.2)
            t.wait_until("Lambda is")
            self.play(Write(side[0]), run_time=1.4)
            t.wait_until("With 205 spins")
            self.play(Create(cut), FadeIn(ct), FadeIn(pw), FadeIn(side[2]), run_time=1.0)

    def how_many_spins(self):
        self.slide("how-many-spins", "How many spins do you need?",
                   book_section="s-the-power-divergence-family-and-local-power")
        ax = kit.axes([0, 350, 50], [0, 1.0, 0.25], width=6.6, height=3.6, x_numbers=[0, 100, 200, 300],
                      x_label="n", y_label=r"\text{power}")
        side = VGroup(
            kit.formula(rf"n = \frac{{\lambda^*}}{{0.0533}} = \frac{{{NC_NEEDED:.2f}}}{{0.0533}} = "
                        rf"{NC_NEEDED / SP_W:.1f}", size=th.SIZE_MATH_SMALL),
            kit.prose(rf"$\lambda^*$: the noncentrality giving power $0.80$ on $3$ degrees of freedom. Round up "
                      rf"to $n = {SP_N}$.", size=th.SIZE_SMALL, width=5.0),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        curve = ax.plot(lambda n: float(stats.ncx2.sf(CRIT3, 3, max(n, 1e-6) * SP_W)), x_range=[0, 350, 1],
                        color=self.color, stroke_width=th.STROKE_CURVE)
        hl = DashedLine(ax.c2p(0, 0.8), ax.c2p(SP_N, 0.8), color=th.INK_3, stroke_width=th.STROKE_AXIS)
        vl = kit.vline(ax, SP_N, 0.8, color=th.INK_3)
        dot = Dot(ax.c2p(SP_N, 0.8), radius=0.09, color=th.GOOD)
        yt = kit.label("0.80", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax.c2p(40, 0.8), UP, buff=0.08)
        marks = VGroup(*[
            VGroup(Dot(ax.c2p(n, sp_power(n)), radius=0.07, color=th.INK_2),
                   kit.label(f"{100 * sp_power(n):.0f}%", size=th.SIZE_LABEL, color=th.INK_2).next_to(
                       ax.c2p(n, sp_power(n)), DR if n < 150 else UL, buff=0.1))
            for n in (100, 200, 300)
        ])
        with self.narrate(
            "Now turn the question round. "
            "How many spins do you need for 80 percent power? "
            "Find the noncentrality that gives that power on 3 degrees of freedom at the 5 percent level. "
            "It is 10.9. "
            "Divide by 0.0533 per spin, and you need 204.4, so round up to 205 spins. "
            "The curve shows the whole trade. "
            "At 100 spins the power is 47 percent. "
            "At 200 it is 79 percent. "
            "At 300 it is 93 percent. "
            "Doubling the data buys less and less."
        ) as t:
            self.play(Create(ax), run_time=0.7)
            self.play(Create(curve), run_time=1.6)
            t.wait_until("Find the noncentrality")
            self.play(Write(side[0]), run_time=1.4)
            t.wait_until("Divide by")
            self.play(Create(hl), Create(vl), FadeIn(dot), FadeIn(yt), FadeIn(side[1]), run_time=1.0)
            t.wait_until("At 100 spins")
            self.play(FadeIn(marks[0]), run_time=0.5)
            t.wait_until("At 200")
            self.play(FadeIn(marks[1]), run_time=0.5)
            t.wait_until("At 300")
            self.play(FadeIn(marks[2]), run_time=0.5)

    def check_by_simulation(self):
        self.slide("check-by-simulation", "Check the plan by simulation",
                   book_section="s-the-power-divergence-family-and-local-power")
        ax = kit.axes([0, 36, 6], [0, 0.1, 0.05], width=7.0, height=3.5, show_y_axis=False,
                      x_numbers=[0, 6, 12, 18, 24, 30, 36])
        side = VGroup(
            kit.prose(rf"$100{{,}}000$ experiments of $n = {SP_N}$ spins.", size=th.SIZE_SMALL, width=4.9),
            kit.prose(rf"Mean $X^2$: ${SPIN_X1.mean():.1f}$, against ${3 + SP_LAM:.1f}$ predicted.",
                      size=th.SIZE_SMALL, width=4.9),
            kit.prose(rf"Above ${CRIT3:.2f}$: $\mathbf{{{100 * SPIN_POWER:.0f}\%}}$, against "
                      rf"${100 * sp_power(SP_N):.0f}\%$ predicted.", size=th.SIZE_SMALL, width=4.9, color=th.BAD),
            kit.prose(rf"With the null true: ${100 * SPIN_SIZE:.1f}\%$ above it.", size=th.SIZE_SMALL, width=4.9,
                      color=th.INK_3),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        edges = np.arange(0, 36.1, 1.5)
        dens, _ = np.histogram(SPIN_X1, bins=edges, density=True)
        hist = kit.bars(ax, edges, dens, color=self.color, fill_opacity=0.35)
        curve = ax.plot(lambda v: float(stats.ncx2.pdf(v, 3, SP_LAM)), x_range=[0.05, 36, 0.1], color=th.ORANGE,
                        stroke_width=3)
        cut = kit.vline(ax, CRIT3, 0.095, color=th.BAD)
        with self.narrate(
            "A formula that plans a study deserves a check. "
            "Simulate 100,000 experiments of 205 spins each, with sector A really at 35 percent. "
            "The histogram shows Pearson's statistic in each experiment, with the noncentral curve laid over it. "
            "They agree closely, and the mean is 13.9, as predicted. "
            "But 77 percent of the experiments cross the cutoff, not 80. "
            "The noncentral curve is a large-sample approximation, and an alternative this far from the null "
            "strains it a little. "
            "So plan with the formula, round up, and then check by simulation. "
            "As a sanity check, when the null is true, 4.9 percent cross the cutoff."
        ) as t:
            self.play(Create(ax), FadeIn(side[0]), run_time=0.7)
            self.play(FadeIn(hist), run_time=1.4)
            t.wait_until("They agree closely")
            self.play(Create(curve), FadeIn(side[1]), run_time=1.2)
            t.wait_until("But 77 percent")
            self.play(Create(cut), FadeIn(side[2]), run_time=0.9)
            t.wait_until("As a sanity")
            self.play(FadeIn(side[3]), run_time=0.7)

    def price_of_generality(self):
        self.slide("price-of-generality", "A general test pays for its generality",
                   book_section="s-the-power-divergence-family-and-local-power")
        ch = columns([[SP_N, TARGET_N]], ["omnibus", "sector A alone"], ymax=250,
                     width=7.2, height=3.6, colors=[self.color], fmt="{:.0f}", bar_frac=0.5)
        cap = kit.label("spins needed for 80% power at the 5% level", size=th.SIZE_LABEL, color=th.INK_3)
        note = kit.prose(r"Three degrees of freedom guard against departures nobody feared.", size=th.SIZE_SMALL,
                         width=None, color=th.INK_2)
        col = VGroup(ch, cap, note).arrange(DOWN, buff=0.4)
        self.place(col)
        ch.bars[0][1].set_fill(th.GOOD, 0.8).set_stroke(th.GOOD)
        with self.narrate(
            "Suppose you care about only one thing: whether sector A comes up too often. "
            "A two-sided test for one proportion, 0.25 against 0.35, needs about 156 spins for the same power. "
            "The omnibus test needs 205, a third more. "
            "Its three degrees of freedom guard against departures in directions you were not worried about, and "
            "that guard costs data. "
            "This is the lesson of the dispersion index again: a test aimed at one alternative is sharper than "
            "one aimed at all of them. "
            "The price is that it sees nothing else. "
            "So decide the question before you collect the data."
        ) as t:
            self.play(FadeIn(cap), FadeIn(ch.base), FadeIn(ch.cats), run_time=0.6)
            self.play(GrowFromEdge(ch.bars[0][0], DOWN), FadeIn(ch.tags[0][0]), run_time=1.0)
            t.wait_until("A two-sided test")
            self.play(GrowFromEdge(ch.bars[0][1], DOWN), FadeIn(ch.tags[0][1]), run_time=1.0)
            t.wait_until("Its three degrees")
            self.play(FadeIn(note), run_time=0.8)

    def two_by_two_plan(self):
        self.slide("two-by-two-plan", "The same recipe plans a two-by-two study",
                   book_section="s-the-power-divergence-family-and-local-power")
        f = kit.formula(rf"N = \frac{{\lambda^*}}{{\varphi^2}} = \frac{{{NC1:.2f}}}{{{REM_PHI2:.4f}}} = "
                        rf"{REM_N:.0f}", size=th.SIZE_MATH)
        rows = kit.bullets([
            r"Aim: detect $75\%$ against $60\%$ attendance, power $0.80$, level $5\%$.",
            rf"$\varphi^2 = (0.75 - 0.60)^2 / (4 \times 0.675 \times 0.325) = {REM_PHI2:.4f}$.",
            rf"So $N = {REM_N:.0f}$, which is $153$ per group. Simulated power: ${100 * REM_SIM_POWER:.0f}\%$.",
            rf"The clinic's $240$ patients had power ${100 * REM_POWER_240:.0f}\%$.",
        ], size=th.SIZE_SMALL, width=11.4, marker_color=self.color)
        col = VGroup(f, rows).arrange(DOWN, buff=0.55, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "The same recipe plans the clinic study. "
            "You hope to detect 75 percent attendance with a reminder, against 60 percent without. "
            "That gap corresponds to φ squared equal to 0.0256. "
            "With one degree of freedom, 80 percent power needs a noncentrality of 7.85. "
            "Divide, and you need 306 patients in all, 153 per group. "
            "A simulation of 40,000 studies of that size finds a power of 81 percent. "
            "A study of 240 patients, like the clinic's, would detect a gap of this size about 7 times in 10."
        ) as t:
            self.play(Write(f), run_time=1.4)
            t.wait_until("You hope")
            self.play(FadeIn(rows[0], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("That gap")
            self.play(FadeIn(rows[1], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("Divide, and")
            self.play(FadeIn(rows[2], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("A study of 240")
            self.play(FadeIn(rows[3], shift=RIGHT * 0.15), run_time=0.6)

    # Small tables ------------------------------------------------------------

    def small_table(self):
        self.slide("small-table", "A small table, and two verdicts",
                   book_section="s-fisher-s-exact-test-for-small-tables")
        grid = count_table(["plan A", "plan B"], ["improved", "not"], PLANS.tolist(), size=th.SIZE_BODY, w=2.2, h=0.95)
        tab = kit.table(
            [["Pearson", f"{PL_X2:.2f}", f"{PL_P:.3f}"],
             ["Pearson with Yates", f"{PL_YX2:.2f}", f"{PL_YP:.3f}"],
             ["Fisher's exact", "none", f"{PL_FP:.3f}"]],
            header=["test", "statistic", "$p$-value"], align=["l", "r", "r"], size=th.SIZE_SMALL)
        note = kit.prose(rf"Expected counts: ${PL_E[0, 0]:.1f}$ and ${PL_E[0, 1]:.1f}$, close to the usual floor of $5$.",
                         size=th.SIZE_SMALL, width=None, color=th.INK_3)
        top = VGroup(grid, tab).arrange(RIGHT, buff=0.9)
        col = VGroup(top, note).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "Now a small table. "
            "Twenty patients are split between two physiotherapy plans. "
            "On plan A, 8 of 10 improve. "
            "On plan B, 3 of 10 do. "
            "Every expected count is between 4.5 and 5.5, close to the usual floor of 5. "
            "Pearson's statistic is 5.05, and the p-value is 0.025, which crosses the 5 percent line. "
            "A corrected version, which the next slide explains, gives 0.072. "
            "Fisher's exact test gives 0.070. "
            "Neither of those crosses the line, so something in the plain approximation is generous. "
            "The next slides find out what."
        ) as t:
            self.play(FadeIn(grid), run_time=1.0)
            t.wait_until("Every expected")
            self.play(FadeIn(note), run_time=0.7)
            t.wait_until("Pearson's statistic is")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(VGroup(*tab.cells[1])), run_time=0.9)
            t.wait_until("A corrected version")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.7)
            t.wait_until("Fisher's exact test gives")
            self.play(FadeIn(VGroup(*tab.cells[3])), run_time=0.7)

    def yates(self):
        self.slide("yates", "Yates's correction pulls each gap in by one half",
                   book_section="s-fisher-s-exact-test-for-small-tables")
        d = kit.Derivation([
            r"|O - E| &= 2.5 \quad \text{in every cell}",
            r"\big(|O - E| - 0.5\big)^2 &= 2^2 = 4",
            r"X^2_{\text{Yates}} &= 4\left(\tfrac{1}{5.5} + \tfrac{1}{4.5} + \tfrac{1}{5.5} + \tfrac{1}{4.5}\right)"
            rf" = {PL_YX2:.2f}",
        ])
        out = kit.prose(rf"$p = {PL_YP:.3f}$, close to Fisher's ${PL_FP:.3f}$.", size=th.SIZE_BODY, width=None,
                        color=self.color)
        col = VGroup(d, out).arrange(DOWN, buff=0.6, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Yates's continuity correction is the standard repair. "
            "Counts jump in whole numbers, but the chi-square curve is smooth, so the correction pulls each gap "
            "towards zero by one half before squaring. "
            "In this table every cell is 2.5 away from its expected count. "
            "Take off 0.5 and square, and each gap contributes 4 to the numerator. "
            "Divide by each expected count and add, and the statistic falls from 5.05 to 3.23. "
            "The p-value rises to 0.072, much closer to Fisher's 0.070. "
            "So the correction helps here. "
            "To see how much, look at how exact p-values behave."
        ) as t:
            self.play(d.show(0), run_time=1.0)
            t.wait_until("Take off")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("Divide by each")
            self.play(d.show(2), run_time=1.4)
            t.wait_until("The p-value rises")
            self.play(FadeIn(out), run_time=0.8)

    def p_value_steps(self):
        self.slide("p-value-steps", "Exact p-values come in steps",
                   book_section="s-fisher-s-exact-test-for-small-tables")
        vals = [PL_STEP_P[0], PL_STEP_P[1], PL_STEP_P[2], PL_STEP_P[3], PL_STEP_P[4]]
        ch = columns([vals], ["1 or 10", "2 or 9", "3 or 8", "4 or 7", "5 or 6"], ymax=1.05, width=7.4, height=3.4,
                     colors=[self.color], fmt="{:.2g}")
        ch.bars[0][2].set_fill(th.ORANGE, 0.85).set_stroke(th.ORANGE)
        cap = kit.label("improvers on plan A: two-sided Fisher p-value", size=th.SIZE_LABEL, color=th.INK_3)
        side = VGroup(
            kit.prose(rf"No outcome has $p$ between ${PL_STEP_P[1]:.4f}$ and ${PL_STEP_P[2]:.3f}$.",
                      size=th.SIZE_SMALL, width=4.6),
            kit.prose(rf"The test rejects only when $p \le {PL_STEP_P[1]:.4f}$: probability "
                      rf"${PL_REJECT:.4f}$ under the null.", size=th.SIZE_SMALL, width=4.6, color=th.BAD),
        ).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        left = VGroup(ch, cap).arrange(DOWN, buff=0.3)
        group = VGroup(left, side).arrange(RIGHT, buff=0.9)
        self.place(group)
        y05 = level(ch, 0.05)
        cut = DashedLine([ch.base.get_left()[0], y05, 0], [ch.base.get_right()[0], y05, 0], color=th.BAD,
                         stroke_width=th.STROKE_AXIS)
        cl = kit.label("0.05", size=th.SIZE_LABEL, color=th.BAD).next_to(cut.get_end(), RIGHT, buff=0.1)
        t0 = kit.label("0.0001", size=th.SIZE_LABEL, color=th.INK_2).move_to(ch.tags[0][0])
        ch.tags[0].submobjects[0] = t0
        for i in (0, 1):  # keep the small values' labels clear of the dashed line
            ch.tags[0][i].next_to([ch.bars[0][i].get_x(), y05, 0], UP, buff=0.1)
        with self.narrate(
            "Fisher's p-value can take only a few values. "
            "With these margins, the number of improvers on plan A can be anything from 1 to 10, and the "
            "possible two-sided p-values are 0.0001, 0.0055, 0.070, 0.37, and 1. "
            "Our table has 8 improvers, so its p-value is 0.070. "
            "No outcome gives a p-value between 0.0055 and 0.070. "
            "So the test cannot reject at exactly 5 percent. "
            "It rejects only for outcomes with p-value 0.0055 or less, and under the null those have a total "
            "probability of 0.0055. "
            "The test promised a 5 percent false-alarm rate, and delivers about half of one percent."
        ) as t:
            self.play(FadeIn(cap), *open_chart(ch), run_time=1.2)
            self.play(*tags_in(ch), run_time=0.5)
            t.wait_until("Our table has")
            self.play(Indicate(ch.bars[0][2], color=th.ORANGE, scale_factor=1.05), run_time=0.8)
            t.wait_until("No outcome gives")
            self.play(Create(cut), FadeIn(cl), FadeIn(side[0]), run_time=0.9)
            t.wait_until("It rejects only")
            self.play(FadeIn(side[1]), run_time=0.8)

    def exact_is_conservative(self):
        self.slide("exact-is-conservative", "Exact means safe, not sharp",
                   book_section="s-fisher-s-exact-test-for-small-tables")
        ch = columns([[100 * s["pearson"] for s in SIZES], [100 * s["fisher"] for s in SIZES]],
                     [f"{p:.1f}" for p in PIS], ymax=5.5, width=7.2, height=3.4, colors=[th.INK_3, self.color],
                     fmt="{:.1f}%", bar_frac=0.78)
        leg = kit.legend([(r"\text{Pearson}", th.INK_3), (r"\text{Fisher, and Yates}", self.color)])
        cap = kit.label("true rate, the same in both groups of 10", size=th.SIZE_LABEL, color=th.INK_3)
        left = VGroup(ch, cap, leg).arrange(DOWN, buff=0.3)
        self.place(left)
        y05 = level(ch, 5.0)
        cut = DashedLine([ch.base.get_left()[0], y05, 0], [ch.base.get_right()[0], y05, 0], color=th.BAD,
                         stroke_width=th.STROKE_AXIS)
        cl = kit.label("5%", size=th.SIZE_LABEL, color=th.BAD).next_to(cut, LEFT, buff=0.12)
        for tg in ch.tags[1]:
            tg.scale(0.85).shift(RIGHT * 0.1)
        with self.narrate(
            "Is this particular to our table? "
            "Take two groups of ten and let the true rate be the same in both, so the null is true. "
            "Then compute exactly, by adding the probabilities of every table that rejects, how often each test "
            "raises a false alarm at the nominal 5 percent. "
            "When the common rate is 0.3, Pearson's test rejects 3.7 percent of the time, and Fisher's test "
            "rejects 1.2 percent. "
            "At 0.5, the two are 4.2 and 1.3 percent. "
            "Yates's corrected test gives exactly the same figures as Fisher's here. "
            "Neither exceeds 5 percent, but both often sit far below it. "
            "A test that rarely rejects when the null is true also rejects less often when the null is false. "
            "That lost power is the price of being safe."
        ) as t:
            self.play(FadeIn(cap), FadeIn(leg), FadeIn(ch.base), FadeIn(ch.cats), Create(cut), FadeIn(cl),
                      run_time=1.0)
            t.wait_until("When the common rate")
            self.play(*grow(ch), *tags_in(ch), run_time=1.6)
            t.wait_until("Neither exceeds")
            self.play(Indicate(ch.bars[1], color=self.color, scale_factor=1.03), run_time=0.9)

    def mid_p(self):
        self.slide("mid-p", "The mid-p value counts half the observed table",
                   book_section="s-conditioning-on-margins-why-it-is-optimal-and-what-it-costs")
        f = kit.formula(r"p_{\text{mid}} = P(\text{more extreme}) + \tfrac12\,P(\text{observed})",
                        size=th.SIZE_MATH_SMALL)
        note = kit.prose(rf"One-sided for plan A: Fisher ${PL_ONE:.3f}$, mid-$p$ ${PL_MID:.3f}$.", size=th.SIZE_SMALL,
                         width=None, color=th.INK_2)
        ch = columns([[100 * s["one"] for s in SIZES], [100 * s["mid"] for s in SIZES]],
                     [f"{p:.1f}" for p in PIS], ymax=5.5, width=7.2, height=3.0, colors=[th.INK_3, self.color],
                     fmt="{:.1f}%", bar_frac=0.78)
        leg = kit.legend([(r"\text{one-sided Fisher}", th.INK_3), (r"\text{one-sided mid-}p", self.color)])
        cap = kit.label("false alarms at a nominal 5%, groups of 10, true rate", size=th.SIZE_LABEL, color=th.INK_3)
        col = VGroup(f, note, VGroup(ch, cap, leg).arrange(DOWN, buff=0.25)).arrange(DOWN, buff=0.4)
        self.place(col)
        y05 = level(ch, 5.0)
        cut = DashedLine([ch.base.get_left()[0], y05, 0], [ch.base.get_right()[0], y05, 0], color=th.BAD,
                         stroke_width=th.STROKE_AXIS)
        cl = kit.label("5%", size=th.SIZE_LABEL, color=th.BAD).next_to(cut, LEFT, buff=0.12)
        ch.tags[1][0].shift(UP * 0.4)
        for i, s_ in enumerate(SIZES):  # tall bars: put the tag inside, clear of the 5% line
            if s_['mid'] * 100 > 3.5:
                ch.tags[1][i].set_color(th.CANVAS).scale(0.72).move_to(ch.bars[1][i].get_top() + DOWN * 0.2)
        with self.narrate(
            "One remedy is the mid-p value. "
            "Instead of counting the whole probability of the observed table as extreme, count half of it. "
            "For the one-sided question, whether plan A is better, our table gives a Fisher p-value of 0.035 and "
            "a mid-p value of 0.019. "
            "The false-alarm rate tests the remedy. "
            "With a common rate of 0.3, the one-sided Fisher test rejects 1.9 percent of the time, and the "
            "mid-p test 4.0 percent. "
            "At 0.5, the figures are 2.1 and 4.4 percent. "
            "The mid-p test stays under 5 percent in every case here, and sits much closer to it. "
            "It is not guaranteed to stay under in every table, so it trades a little safety for a lot of "
            "power."
        ) as t:
            self.play(Write(f), run_time=1.4)
            t.wait_until("For the one-sided")
            self.play(FadeIn(note), run_time=0.7)
            t.wait_until("The false-alarm rate")
            self.play(FadeIn(cap), FadeIn(leg), FadeIn(ch.base), FadeIn(ch.cats), Create(cut), FadeIn(cl),
                      run_time=0.9)
            t.wait_until("With a common rate")
            self.play(*grow(ch), *tags_in(ch), run_time=1.6)

    def shuffle_labels(self):
        self.slide("shuffle-labels", "Larger tables: shuffle the labels",
                   book_section="s-fisher-s-exact-test-for-small-tables")
        grid = cell_grid([[str(v) for v in row] for row in SHIFTS.tolist()], size=th.SIZE_SMALL, w=1.1, h=0.85)
        gcap = kit.label("faults by shift (rows) and type (columns)", size=th.SIZE_LABEL, color=th.INK_3)
        gcol = VGroup(grid, gcap).arrange(DOWN, buff=0.3)
        ax = kit.axes([0, 18, 3], [0, 0.26, 0.1], width=6.4, height=3.3, show_y_axis=False,
                      x_numbers=[0, 3, 6, 9, 12, 15, 18])
        res = VGroup(
            kit.prose(rf"$X^2 = {SH_X2:.1f}$; $\chi^2_4$ gives $p = {SH_P:.3f}$.", size=th.SIZE_SMALL, width=None,
                      color=th.INK_3),
            kit.prose(rf"$20{{,}}000$ shuffles give $p = {SH_PERM_P:.3f}$.", size=th.SIZE_SMALL, width=None,
                      color=th.BAD),
        ).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        right = VGroup(ax, res).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(gcol, right).arrange(RIGHT, buff=0.8)
        self.place(group)
        edges = np.arange(0, 18.1, 0.75)
        dens, _ = np.histogram(SH_VALS, bins=edges, density=True)
        hist = kit.bars(ax, edges, np.minimum(dens, 0.25), color=self.color, fill_opacity=0.35)
        curve = ax.plot(lambda v: float(stats.chi2.pdf(v, 4)), x_range=[0.05, 18, 0.05], color=th.ORANGE,
                        stroke_width=3)
        mk = kit.vline(ax, SH_X2, 0.2, color=th.BAD)
        with self.narrate(
            "For larger tables, shuffle. "
            "Here are 15 faults classified by shift and by type, with every expected count below 5. "
            "Pearson's statistic is 8.4, and the chi-square curve with 4 degrees of freedom gives a p-value of "
            "0.078. "
            "To avoid the curve, keep the row labels fixed and shuffle the column labels at random. "
            "That keeps both sets of margins, and breaks any link between rows and columns. "
            "Compute the statistic for each of 20,000 shuffles. "
            "The histogram is the reference distribution, up to simulation error. "
            "It is lumpy, and it puts more mass beyond 8.4 than the chi-square curve does. "
            "The fraction of shuffles at least as large as 8.4 is 0.153, twice the chi-square answer, and the "
            "one to trust here."
        ) as t:
            self.play(FadeIn(gcol), run_time=0.9)
            t.wait_until("Pearson's statistic is")
            self.play(Create(ax), FadeIn(res[0]), run_time=0.8)
            t.wait_until("To avoid the curve")
            self.play(Create(curve), run_time=0.9)
            t.wait_until("Compute the statistic")
            self.play(FadeIn(hist), run_time=1.6)
            t.wait_until("The fraction of shuffles")
            self.play(Create(mk), FadeIn(res[1]), run_time=0.9)

    # Paired counts -----------------------------------------------------------

    def paired_table(self):
        self.slide("paired-table", "The same students, counted twice",
                   book_section="s-two-sampling-designs-one-likelihood")
        grid = count_table(["passed before", "failed before"], ["passed after", "failed after"], PAIRED.tolist(),
                           size=th.SIZE_BODY, w=2.6, h=1.0)
        side = VGroup(
            kit.prose(r"$120$ students, a test before and after a workshop.", size=th.SIZE_SMALL, width=5.0),
            kit.prose(r"Passed before: $58$. Passed after: $74$.", size=th.SIZE_SMALL, width=5.0),
            kit.prose(r"Is the rise real?", size=th.SIZE_SMALL, width=5.0, color=self.color),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(grid, side).arrange(RIGHT, buff=0.8)
        self.place(group)
        with self.narrate(
            "Now count the same people twice. "
            "120 students take a test before and after a workshop. "
            "Of them, 52 pass both times, and 40 fail both times. "
            "Six passed before and failed after. "
            "Twenty-two failed before and passed after. "
            "In all, 58 passed before, and 74 passed after. "
            "Is that rise real?"
        ) as t:
            self.play(FadeIn(grid), run_time=1.0)
            t.wait_until("In all")
            self.play(FadeIn(side[0]), FadeIn(side[1]), run_time=0.9)
            t.wait_until("Is that rise")
            self.play(FadeIn(side[2]), run_time=0.7)

    def who_tells_you(self):
        self.slide("who-tells-you", "Only the students who changed tell you anything",
                   book_section="s-two-sampling-designs-one-likelihood")
        grid = count_table(["passed before", "failed before"], ["passed after", "failed after"], PAIRED.tolist(),
                           size=th.SIZE_BODY, w=2.6, h=1.0)
        side = VGroup(
            kit.prose(r"The $92$ on the diagonal did not change.", size=th.SIZE_SMALL, width=5.0, color=th.INK_3),
            kit.prose(r"Of the $28$ who changed, $22$ moved up.", size=th.SIZE_SMALL, width=5.0),
            kit.prose(r"If the workshop did nothing, each changer is a fair coin.", size=th.SIZE_SMALL, width=5.0),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(grid, side).arrange(RIGHT, buff=0.8)
        self.place(group)
        self.add(grid)
        dia = VGroup(grid.cells[1][1], grid.cells[2][2])
        off = VGroup(grid.cells[1][2], grid.cells[2][1])
        mk = VGroup(kit.mark(grid.cells[1][2]), kit.mark(grid.cells[2][1]))
        with self.narrate(
            "Look at who tells you something. "
            "The 92 students on the diagonal gave the same result twice, so they say nothing about change. "
            "Only the 28 who changed matter. "
            "If the workshop did nothing, each of them is equally likely to have moved up or down, like a fair "
            "coin. "
            "In fact 22 of the 28 moved up, which is 79 percent."
        ) as t:
            self.play(dia.animate.set_opacity(0.25), FadeIn(side[0]), run_time=1.0)
            t.wait_until("Only the 28")
            self.play(FadeIn(mk), FadeIn(side[1]), run_time=0.9)
            t.wait_until("If the workshop")
            self.play(FadeIn(side[2]), run_time=0.8)

    def mcnemar(self):
        self.slide("mcnemar", "McNemar's test is a coin-flip test",
                   book_section="s-two-sampling-designs-one-likelihood")
        d = kit.Derivation([
            rf"C \sim \mathrm{{Bin}}(28, \tfrac12), \quad \mathbb{{E}}\,C = 14, \quad \mathrm{{sd}} = \sqrt{{7}} = 2.65",
            rf"z &= (22 - 14)/2.65 = {(PB_C - 14) / np.sqrt(7):.2f}",
            rf"z^2 &= \frac{{(c - b)^2}}{{b + c}} = \frac{{16^2}}{{28}} = {MC_STAT:.2f}",
            rf"p &= {MC_P:.4f} \ (\chi^2_1), \qquad {MC_EXACT:.4f} \ (\text{{exact binomial}})",
        ])
        self.place(d)
        with self.narrate(
            "Put numbers on it. "
            "The count of upward movers, among 28 changers, is binomial, with 28 trials and probability one half. "
            "Its mean is 14, and its standard deviation is root 7, or 2.65. "
            "We saw 22, which is 3.02 standard deviations above the mean. "
            "Square that z score and you get McNemar's statistic: the difference between the two off-diagonal "
            "counts, squared, over their sum. "
            "It is 9.14 on one degree of freedom, with a p-value of 0.0025. "
            "The exact binomial p-value is 0.0037. "
            "Either way, the rise is real."
        ) as t:
            self.play(d.show(0), run_time=1.4)
            t.wait_until("We saw 22")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("Square that")
            self.play(d.show(2), run_time=1.2)
            t.wait_until("It is 9.14")
            self.play(d.show(3), run_time=1.2)

    def wrong_test(self):
        self.slide("wrong-test", "Ignoring the pairing throws information away",
                   book_section="s-two-sampling-designs-one-likelihood")
        txt = kit.prose(rf"As two independent groups of $120$: $X^2 = {UN_X2:.2f}$, $p = {UN_P:.3f}$.",
                        size=th.SIZE_SMALL, width=None, color=th.INK_2)
        line = NumberLine(x_range=[0, 0.3, 0.05], length=9.6, color=th.INK_3, include_numbers=False,
                          stroke_width=th.STROKE_AXIS)
        nums = VGroup(*[kit.math_label(f"{v:.2f}", size=th.SIZE_LABEL - 2).next_to(line.n2p(v), DOWN, buff=0.18)
                        for v in [0, 0.05, 0.1, 0.15, 0.2, 0.25, 0.3]])
        cap = kit.label("rise in pass rate", size=th.SIZE_LABEL, color=th.INK_3).next_to(line.n2p(0.3), DOWN,
                                                                                         buff=0.55)
        pl, ph = PB_DIFF - Z_95 * PB_SE, PB_DIFF + Z_95 * PB_SE
        ul, uh = PB_DIFF - Z_95 * UN_SE, PB_DIFF + Z_95 * UN_SE
        ib = interval(line, pl, ph, 1.0, self.color, rf"paired: ${pl:.2f}$ to ${ph:.2f}$")
        ub = interval(line, ul, uh, 2.45, th.ORANGE, rf"independent: ${ul:.2f}$ to ${uh:.2f}$")
        pt = VGroup(DashedLine(line.n2p(PB_DIFF), line.n2p(PB_DIFF) + UP * 2.2, color=th.INK, stroke_width=2),
                    Dot(line.n2p(PB_DIFF) + UP * 1.0, radius=0.09, color=th.INK),
                    Dot(line.n2p(PB_DIFF) + UP * 2.45, radius=0.09, color=th.INK))
        plot = VGroup(line, nums, cap, ib, ub, pt)
        col = VGroup(txt, plot).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "What if you ignore the pairing, and compare 58 passes out of 120 with 74 passes out of 120, as two "
            "independent groups? "
            "Pearson's statistic is 4.31, with a p-value of 0.038. "
            "The evidence looks weaker, and the intervals for the rise in pass rate show why. "
            "The rise is 13 percentage points. "
            "Treated as paired, its standard error is 0.042, and the interval runs from 5 to 22 points. "
            "Treated as independent, the standard error is 0.064, and the interval runs from 1 to 26 points. "
            "The independent analysis adds the differences between students to the noise. "
            "Pairing removes them, so the correct test is also the more powerful one."
        ) as t:
            self.play(FadeIn(txt), run_time=0.8)
            t.wait_until("The evidence looks")
            self.play(Create(line), FadeIn(nums), FadeIn(cap), run_time=0.9)
            t.wait_until("Treated as paired")
            self.play(FadeIn(ib), run_time=0.8)
            t.wait_until("Treated as independent")
            self.play(FadeIn(ub), FadeIn(pt), run_time=0.8)

    def paired_simulation(self):
        self.slide("paired-simulation", "Pairing is information",
                   book_section="s-two-sampling-designs-one-likelihood")
        (m0, u0), (m1, u1) = PAIR_SIM
        ch = columns([[100 * m0, 100 * m1], [100 * u0, 100 * u1]],
                     ["no effect", "real effect"], ymax=100, width=7.4,
                     height=3.4, colors=[self.color, th.ORANGE], fmt="{:.1f}%", bar_frac=0.7)
        leg = kit.legend([(r"\text{McNemar, paired}", self.color), (r"\text{two independent groups}", th.ORANGE)])
        cap = kit.label("20,000 simulated studies of 120 students, 5% level", size=th.SIZE_LABEL, color=th.INK_3)
        col = VGroup(ch, cap, leg).arrange(DOWN, buff=0.3)
        self.place(col)
        with self.narrate(
            "A simulation shows the cost. "
            "Draw 20,000 groups of 120 students in which the workshop does nothing, so that a student who changes "
            "is equally likely to move up or down. "
            "McNemar's test rejects 5.5 percent of the time, close to its promise. "
            "The independent analysis rejects 0.2 percent of the time. "
            "That is not caution. It is blindness. "
            "Now give the workshop a real effect, like the one in our data. "
            "McNemar's test detects it 88 percent of the time. "
            "The independent analysis detects it 52 percent of the time. "
            "Pairing is information, and ignoring it throws information away."
        ) as t:
            self.play(FadeIn(cap), FadeIn(leg), FadeIn(ch.base), FadeIn(ch.cats), run_time=0.8)
            t.wait_until("McNemar's test rejects")
            self.play(GrowFromEdge(ch.bars[0][0], DOWN), FadeIn(ch.tags[0][0]), run_time=0.8)
            t.wait_until("The independent analysis rejects")
            self.play(GrowFromEdge(ch.bars[1][0], DOWN), FadeIn(ch.tags[1][0]), run_time=0.8)
            t.wait_until("Now give")
            self.play(GrowFromEdge(ch.bars[0][1], DOWN), FadeIn(ch.tags[0][1]), run_time=0.8)
            t.wait_until("The independent analysis detects")
            self.play(GrowFromEdge(ch.bars[1][1], DOWN), FadeIn(ch.tags[1][1]), run_time=0.8)

    # Three-way tables --------------------------------------------------------

    def collapsed(self):
        self.slide("collapsed", "Pool the patients, and the treatment looks harmful",
                   book_section="s-three-way-tables-collapsibility-and-simpson-s-paradox")
        rates = [POOLED[0, 0] / POOLED[0].sum(), POOLED[1, 0] / POOLED[1].sum()]
        ch = columns([rates], ["treated", "control"], ymax=1.0, width=5.0, height=3.4, colors=[self.color],
                     fmt="{:.2f}", bar_frac=0.55)
        ch.bars[0][0].set_fill(th.BAD, 0.8).set_stroke(th.BAD)
        cap = kit.label("recovery rate", size=th.SIZE_LABEL, color=th.INK_3)
        side = VGroup(
            kit.prose(rf"Treated: ${POOLED[0, 0]}$ of ${POOLED[0].sum()}$ recover.", size=th.SIZE_SMALL, width=5.0),
            kit.prose(rf"Control: ${POOLED[1, 0]}$ of ${POOLED[1].sum()}$ recover.", size=th.SIZE_SMALL, width=5.0),
            kit.prose(rf"$X^2 = {POOL_X2:.1f}$, odds ratio ${OR_POOL:.2f}$.", size=th.SIZE_SMALL, width=5.0,
                      color=th.BAD),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        left = VGroup(ch, cap).arrange(DOWN, buff=0.3)
        group = VGroup(left, side).arrange(RIGHT, buff=0.9)
        self.place(group)
        with self.narrate(
            "A hospital gives a treatment to some of 800 patients and records who recovers. "
            "Pool everyone, and the treatment looks harmful. "
            "Of 350 treated patients, 195 recover, which is 0.56. "
            "Of 450 controls, 360 recover, which is 0.80. "
            "Pearson's statistic is 54.7, an enormous value, and the odds ratio is 0.31. "
            "The treated patients have less than a third of the odds of recovery. "
            "If the table ended here, you would stop using the treatment."
        ) as t:
            self.play(FadeIn(cap), *open_chart(ch), run_time=1.0)
            t.wait_until("Of 350 treated")
            self.play(*tags_in(ch, 0)[:1], FadeIn(side[0]), run_time=0.7)
            t.wait_until("Of 450 controls")
            self.play(*tags_in(ch, 0)[1:], FadeIn(side[1]), run_time=0.7)
            t.wait_until("Pearson's statistic is")
            self.play(FadeIn(side[2]), run_time=0.8)

    def split(self):
        self.slide("split", "Split by severity, and it reverses",
                   book_section="s-three-way-tables-collapsibility-and-simpson-s-paradox")
        rt = [MILD[0, 0] / MILD[0].sum(), SEVERE[0, 0] / SEVERE[0].sum()]
        rc = [MILD[1, 0] / MILD[1].sum(), SEVERE[1, 0] / SEVERE[1].sum()]
        ch = columns([rt, rc], ["mild cases", "severe cases"], ymax=1.0, width=6.4, height=3.4,
                     colors=[self.color, th.INK_3], fmt="{:.2f}", bar_frac=0.7)
        leg = kit.legend([(r"\text{treated}", self.color), (r"\text{control}", th.INK_3)])
        cap = kit.label("recovery rate", size=th.SIZE_LABEL, color=th.INK_3)
        left = VGroup(ch, cap, leg).arrange(DOWN, buff=0.3)
        side = VGroup(
            kit.prose(rf"Mild: ${MILD[0].sum()}$ treated, ${MILD[1].sum()}$ control.", size=th.SIZE_SMALL, width=4.6,
                      color=th.INK_3),
            kit.prose(rf"Severe: ${SEVERE[0].sum()}$ treated, ${SEVERE[1].sum()}$ control.", size=th.SIZE_SMALL,
                      width=4.6, color=th.INK_3),
            kit.prose(r"The treatment wins in both groups.", size=th.SIZE_BODY, width=4.6, color=self.color),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(left, side).arrange(RIGHT, buff=0.7)
        self.place(group)
        with self.narrate(
            "Now split the patients by severity. "
            "Among mild cases, 90 percent of treated patients recover, against 85 percent of controls. "
            "Among severe cases, 50 percent recover with treatment, against 40 percent without. "
            "In both groups, the treatment does better. "
            "Pooled, the treatment loses. Split, it wins in every group. "
            "This reversal is Simpson's paradox. "
            "It is not a trick of arithmetic. "
            "Something in how the patients were assigned made the pooled comparison unfair."
        ) as t:
            self.play(FadeIn(cap), FadeIn(leg), FadeIn(ch.base), FadeIn(ch.cats), run_time=0.7)
            t.wait_until("Among mild cases")
            self.play(*[GrowFromEdge(ch.bars[j][0], DOWN) for j in (0, 1)], *[FadeIn(ch.tags[j][0]) for j in (0, 1)],
                      FadeIn(side[0]), run_time=1.0)
            t.wait_until("Among severe cases")
            self.play(*[GrowFromEdge(ch.bars[j][1], DOWN) for j in (0, 1)], *[FadeIn(ch.tags[j][1]) for j in (0, 1)],
                      FadeIn(side[1]), run_time=1.0)
            t.wait_until("In both groups")
            self.play(FadeIn(side[2]), run_time=0.8)

    def why_reversal(self):
        self.slide("why-reversal", "Severity decided who got the treatment",
                   book_section="s-three-way-tables-collapsibility-and-simpson-s-paradox")
        share = [SEVERE[0].sum() / POOLED[0].sum(), SEVERE[1].sum() / POOLED[1].sum()]
        rec = [MILD[:, 0].sum() / MILD.sum(), SEVERE[:, 0].sum() / SEVERE.sum()]
        c1 = columns([share], ["treated", "control"], ymax=1.0, width=4.6, height=3.0, colors=[th.ORANGE],
                     fmt="{:.2f}", bar_frac=0.55)
        c2 = columns([rec], ["mild", "severe"], ymax=1.0, width=4.6, height=3.0, colors=[th.TEAL], fmt="{:.2f}",
                     bar_frac=0.55)
        t1 = kit.label("share who were severe cases", size=th.SIZE_LABEL, color=th.INK_3)
        t2 = kit.label("recovery rate, either arm", size=th.SIZE_LABEL, color=th.INK_3)
        a = VGroup(c1, t1).arrange(DOWN, buff=0.3)
        b = VGroup(c2, t2).arrange(DOWN, buff=0.3)
        row = VGroup(a, b).arrange(RIGHT, buff=1.2)
        self.place(row)
        with self.narrate(
            "Here is the cause. "
            "Among treated patients, 86 percent were severe cases. "
            "Among controls, only 11 percent were. "
            "Doctors gave the treatment mostly to the sickest patients. "
            "And severe cases recover far less often, whatever they receive: 49 percent, against 86 percent for "
            "mild cases. "
            "So the treated group carries a heavy handicap, which the pooled comparison blames on the treatment. "
            "Severity is tied both to who gets treated and to who recovers. "
            "That is exactly the condition under which pooling misleads."
        ) as t:
            self.play(FadeIn(t1), *open_chart(c1), run_time=1.0)
            self.play(*tags_in(c1), run_time=0.5)
            t.wait_until("And severe cases")
            self.play(FadeIn(t2), *open_chart(c2), run_time=1.0)
            self.play(*tags_in(c2), run_time=0.5)

    def odds_ratios(self):
        self.slide("odds-ratios", "One odds ratio for every stratum",
                   book_section="s-three-way-tables-collapsibility-and-simpson-s-paradox")
        f = kit.formula(r"\widehat{\mathrm{OR}}_{\mathrm{MH}} = "
                        r"\frac{\sum_k a_k d_k / n_k}{\sum_k b_k c_k / n_k}", size=th.SIZE_MATH_SMALL)
        tab = kit.table(
            [["mild", f"{OR_MILD:.2f}"], ["severe", f"{OR_SEV:.2f}"], ["Mantel-Haenszel, common", f"{OR_MH:.2f}"],
             ["pooled over severity", f"{OR_POOL:.2f}"]],
            header=["table", "odds ratio"], align=["l", "r"], size=th.SIZE_SMALL, highlight_rows=[2])
        note = kit.prose(r"The pooled number is not an average of the stratum numbers.", size=th.SIZE_SMALL,
                         width=None, color=th.INK_3)
        col = VGroup(f, tab, note).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "Odds ratios summarise the reversal. "
            "Within mild cases the odds ratio is 1.59. "
            "Within severe cases it is 1.50. "
            "They are close, so it makes sense to combine them. "
            "The Mantel-Haenszel estimate does this by adding up a times d over n across the strata, and dividing "
            "by the sum of b times c over n. "
            "It gives 1.53. "
            "Pooled over severity, the odds ratio is 0.31. "
            "The pooled number is not an average of the stratum numbers. "
            "It answers a different question, about a population in which severe patients are mixed into the two "
            "arms in very different proportions."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(VGroup(*tab.cells[1])), run_time=0.9)
            t.wait_until("Within severe")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.7)
            t.wait_until("The Mantel-Haenszel estimate")
            self.play(Write(f), run_time=1.4)
            t.wait_until("It gives 1.53")
            self.play(FadeIn(tab.bands), FadeIn(VGroup(*tab.cells[3])), run_time=0.8)
            t.wait_until("Pooled over severity")
            self.play(FadeIn(VGroup(*tab.cells[4])), run_time=0.8)
            t.wait_until("The pooled number is not")
            self.play(FadeIn(note), run_time=0.7)

    def stratum_tests(self):
        self.slide("stratum-tests", "Each stratum alone says not sure",
                   book_section="s-three-way-tables-collapsibility-and-simpson-s-paradox")
        tab = kit.table(
            [["mild only", f"{MILD_X2:.2f}", f"{MILD_P:.2f}", f"{OR_MILD:.2f}"],
             ["severe only", f"{SEV_X2:.2f}", f"{SEV_P:.2f}", f"{OR_SEV:.2f}"],
             ["pooled", f"{POOL_X2:.1f}", "below 0.0001", f"{OR_POOL:.2f}"]],
            header=["table", "$X^2$", "$p$-value", "odds ratio"], align=["l", "r", "r", "r"], size=th.SIZE_SMALL)
        note = kit.prose(r"Two small honest tests say \textit{not sure}. One large misleading test says "
                         r"\textit{certain}, in the wrong direction.", size=th.SIZE_SMALL, width=10.5,
                         color=th.INK_2)
        col = VGroup(tab, note).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "Test each stratum on its own, and neither is significant. "
            "Mild cases alone give a statistic of 0.90, with a p-value of 0.34. "
            "Severe cases alone give 1.72, with a p-value of 0.19. "
            "Each stratum has few patients on one arm: only 50 treated mild patients, and only 50 severe "
            "controls. "
            "Pooled, the statistic is 54.7, and it points the wrong way. "
            "Two small, honest tests say not sure, and one large, misleading test says certain. "
            "The question is how to combine the strata correctly."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(VGroup(*tab.cells[1])), run_time=0.9)
            t.wait_until("Severe cases alone")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.7)
            t.wait_until("Pooled, the statistic")
            self.play(FadeIn(VGroup(*tab.cells[3])), run_time=0.7)
            t.wait_until("Two small, honest")
            self.play(FadeIn(note), run_time=0.8)

    def conditional_test(self):
        self.slide("conditional-test", "Test within strata, then combine",
                   book_section="s-three-way-tables-collapsibility-and-simpson-s-paradox")
        rows = kit.bullets([
            rf"Treated recoveries: observed ${_A}$, expected ${CMH_EXP:.1f}$ if severity alone mattered.",
            rf"Cochran-Mantel-Haenszel: ${CMH:.2f}$ on $1$ degree of freedom, $p = {CMH_P:.2f}$.",
            rf"Likelihood ratio, conditional independence: $G^2 = {G2_COND:.2f}$ on $2$ degrees of freedom, "
            rf"$p = {G2_P:.2f}$.",
            r"The estimate, an odds ratio near $1.5$, favours the treatment; the data cannot yet rule out chance.",
        ], size=th.SIZE_SMALL, width=11.6, marker_color=self.color)
        self.place(rows)
        with self.narrate(
            "The Cochran-Mantel-Haenszel test combines the strata correctly. "
            "In each stratum, it asks how many treated patients would recover if treatment made no difference, "
            "given that stratum's margins, and it adds up the differences. "
            "We observed 195 treated recoveries, and expect 188.5. "
            "The statistic is 2.61 on one degree of freedom, with a p-value of 0.11. "
            "The likelihood-ratio test of conditional independence uses two degrees of freedom, and gives 2.71, "
            "with a p-value of 0.26. "
            "Neither is significant. "
            "The estimate, an odds ratio of about 1.5, favours the treatment, but this assignment of 800 patients "
            "cannot yet rule out chance. "
            "The one-degree-of-freedom test, aimed at a common odds ratio, is the sharper of the two."
        ) as t:
            for row, frag in zip(rows, ["We observed", "The statistic is", "The likelihood-ratio test", "The estimate,"]):
                t.wait_until(frag)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.6)

    def which_table(self):
        self.slide("which-table", "Which table answers your question?",
                   book_section="s-three-way-tables-collapsibility-and-simpson-s-paradox")
        a = kit.callout(
            "note",
            r"If severity came first, and shaped both who was treated and who recovered, it is a confounder. "
            r"The split table answers the question.",
            self.tier, title="Condition on it", width=12.4, size=th.SIZE_SMALL,
        )
        b = kit.callout(
            "warning",
            r"If the treatment itself changed the severity, splitting on it hides part of the effect. "
            r"The pooled table would be the right one.",
            self.tier, title="Do not condition on it", width=12.4, size=th.SIZE_SMALL,
        )
        c = kit.callout(
            "note",
            r"The counts cannot say which story is true. The causal story decides, not the chi-square test.",
            self.tier, title="Not a statistical choice", width=12.4, size=th.SIZE_SMALL,
        )
        col = VGroup(a, b, c).arrange(DOWN, buff=0.35)
        self.place(col)
        with self.narrate(
            "So which table is the answer, the pooled one or the split one? "
            "The numbers cannot say. "
            "If severity was there before treatment, and shaped both who was treated and who recovered, it is a "
            "confounder, and the split table answers the question. "
            "If instead the treatment itself changed the severity, then splitting on it would hide part of the "
            "effect, and the pooled table would be the right one. "
            "Deciding between them is a causal question, not a statistical one. "
            "A later chapter takes it up. "
            "For now, remember that the chi-square test is silent on which table to feed it."
        ) as t:
            t.wait_until("If severity was there")
            self.play(FadeIn(a, shift=UP * 0.1), run_time=0.8)
            t.wait_until("If instead")
            self.play(FadeIn(b, shift=UP * 0.1), run_time=0.8)
            t.wait_until("Deciding between")
            self.play(FadeIn(c, shift=UP * 0.1), run_time=0.8)

    # Quiet failures ----------------------------------------------------------

    def structural_zero(self):
        self.slide("structural-zero", "A cell that cannot be filled",
                   book_section="s-sparse-tables-and-other-failures-of-the-limit")
        fills = {(1, 0): th.tint(th.BAD, 0.12)}
        grid = count_table(["women", "men"], ["antenatal", "blood pressure", "dental"],
                           [[str(v) for v in CLINIC[0]], ["0", *[str(v) for v in CLINIC[1, 1:]]]],
                           size=th.SIZE_BODY, w=2.3, h=0.95, fills=fills)
        side = VGroup(
            kit.prose(rf"Usual test, $df = 2$: expected ${CL_E_IMPOSSIBLE:.0f}$ men at antenatal visits, "
                      rf"observed $0$.", size=th.SIZE_SMALL, width=5.4),
            kit.prose(rf"$X^2 = {CL_NAIVE_X2:.1f}$, $p \approx 2 \times 10^{{-8}}$.", size=th.SIZE_SMALL, width=5.4,
                      color=th.BAD),
            kit.prose(rf"Drop the impossible cell: $X^2 = {CL_X2:.2f}$, $df = 1$, $p = {CL_P:.2f}$.",
                      size=th.SIZE_SMALL, width=5.4, color=self.color),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(grid, side).arrange(RIGHT, buff=0.7)
        self.place(group)
        with self.narrate(
            "Now some quiet failures. "
            "A clinic records visits by sex and by type: antenatal, blood pressure, and dental. "
            "No man attends an antenatal visit, so that cell is empty by design. "
            "Run the usual test anyway. "
            "The expected count for men at antenatal visits is 15, and the observed count is 0, which adds 15 to "
            "the statistic. "
            "The total is 35.6, with a p-value of about two in a hundred million. "
            "Yet nothing is wrong with the data. "
            "The test is measuring a cell that could never be anything but empty. "
            "Remove the impossible cell, and test what is left: blood pressure against dental, by sex. "
            "The statistic is 0.32, with a p-value of 0.57. There is no association."
        ) as t:
            self.play(FadeIn(grid), run_time=1.0)
            t.wait_until("Run the usual")
            self.play(FadeIn(side[0]), run_time=0.8)
            t.wait_until("The total is")
            self.play(FadeIn(side[1]), run_time=0.8)
            t.wait_until("Remove the impossible")
            self.play(FadeIn(side[2]), run_time=0.9)

    def sampling_zero(self):
        self.slide("sampling-zero", "A sampling zero stays; a structural zero goes",
                   book_section="s-sparse-tables-and-other-failures-of-the-limit")
        a = kit.callout(
            "definition",
            r"A cell that could have been filled, and happened not to be. It is real information: keep it. If "
            r"expected counts are small, merge categories or use an exact test.",
            self.tier, title="Sampling zero", width=12.4, size=th.SIZE_SMALL,
        )
        b = kit.callout(
            "warning",
            r"A cell that cannot be filled. Remove it from the table, and from the degrees of freedom: the "
            r"clinic test has $1$, not $2$.",
            self.tier, title="Structural zero", width=12.4, size=th.SIZE_SMALL,
        )
        c = kit.prose(r"Which one a zero is is a fact about the world. The counts will not tell you.",
                      size=th.SIZE_SMALL, width=None, color=th.INK_3)
        col = VGroup(a, b, c).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "The distinction is worth its own slide. "
            "A sampling zero is a cell that could have been filled, but happened not to be. "
            "It is real information, and it stays. "
            "If the expected count is small, merge categories or use an exact test. "
            "A structural zero is a cell that cannot be filled. "
            "It leaves the table, and it leaves the degrees of freedom: the clinic test has one degree of "
            "freedom, not two. "
            "Which kind of zero you have is a fact about the world, not about the data. "
            "Nothing in the counts will tell you."
        ) as t:
            t.wait_until("A sampling zero")
            self.play(FadeIn(a, shift=UP * 0.1), run_time=0.8)
            t.wait_until("A structural zero")
            self.play(FadeIn(b, shift=UP * 0.1), run_time=0.8)
            t.wait_until("Which kind")
            self.play(FadeIn(c), run_time=0.7)

    def households(self):
        self.slide("households", "People in a household answer alike",
                   book_section="s-sparse-tables-and-other-failures-of-the-limit")
        rng = kit.rng(2057)
        flags = [False, True, False, False, True, False, False, True]
        pal = [self.colors[0], th.ORANGE, th.TEAL, th.PURPLE]
        cols = VGroup()
        for fl in flags:
            if fl:
                cats = [int(rng.integers(0, 4))] * 4
            else:
                cats = [int(c) for c in rng.integers(0, 4, size=4)]
            col = VGroup(*[Dot(radius=0.2, color=pal[c]) for c in cats]).arrange(DOWN, buff=0.18)
            if fl:
                col.add_to_back(SurroundingRectangle(col, color=th.INK_3, buff=0.12, corner_radius=0.1,
                                                     stroke_width=2))
            cols.add(col)
        cols.arrange(RIGHT, buff=0.35, aligned_edge=UP)
        cap = kit.label("eight households of four; colour is the preferred brand", size=th.SIZE_LABEL,
                        color=th.INK_3)
        f = kit.formula(rf"\mathrm{{deff}} = 1 + (m - 1)\rho = 1 + 3 \times 0.3 = {DEFF:.1f}",
                        size=th.SIZE_MATH_SMALL)
        note = kit.prose(rf"Simulated variance of one brand's count: ${HH_VAR_RATIO:.2f}$ times the multinomial "
                         rf"value.", size=th.SIZE_SMALL, width=None, color=th.INK_3)
        left = VGroup(cols, cap).arrange(DOWN, buff=0.3)
        right = VGroup(f, note).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        col = VGroup(left, right).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "A third quiet failure is counting units that are not independent. "
            "A survey asks 400 people, in 100 households of 4, which of four brands they prefer. "
            "People in the same household often agree. "
            "Suppose that in 30 percent of households everyone gives the same answer, and in the rest everyone "
            "answers independently. "
            "The picture shows eight households, with colour for brand, and the boxed ones are the agreeing "
            "households. "
            "Overall each brand still has a quarter of the answers, but the counts now vary more, because "
            "answers arrive in blocks. "
            "The variance of each count is multiplied by the design effect: 1 plus the household size minus 1, "
            "times the correlation. "
            "Here that is 1.9, and a simulation agrees: the variance comes out 1.91 times the multinomial value."
        ) as t:
            t.wait_until("The picture shows")
            self.play(LaggedStart(*[FadeIn(c, shift=UP * 0.1) for c in cols], lag_ratio=0.15), FadeIn(cap),
                      run_time=2.0)
            t.wait_until("The variance of each count")
            self.play(Write(f), run_time=1.4)
            t.wait_until("Here that is")
            self.play(FadeIn(note), run_time=0.8)

    def design_effect(self):
        self.slide("design-effect", "Clustering inflates Pearson's statistic",
                   book_section="s-sparse-tables-and-other-failures-of-the-limit")
        ax = kit.axes([0, 24, 4], [0, 0.26, 0.1], width=7.0, height=3.5, show_y_axis=False,
                      x_numbers=[0, 4, 8, 12, 16, 20, 24])
        side = VGroup(
            kit.prose(rf"Mean $X^2$: ${HH_X2.mean():.1f}$, not $3$; that is $3 \times {DEFF:.1f}$.",
                      size=th.SIZE_SMALL, width=4.9),
            kit.prose(rf"Above ${CRIT3:.2f}$: ${100 * HH_REJECT:.0f}\%$ of surveys, with the null true.",
                      size=th.SIZE_SMALL, width=4.9, color=th.BAD),
            kit.prose(rf"Divide by ${DEFF:.1f}$: ${100 * HH_REJECT_FIXED:.1f}\%$.", size=th.SIZE_SMALL, width=4.9,
                      color=self.color),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        edges = np.arange(0, 24.1, 1.0)
        dens, _ = np.histogram(HH_X2, bins=edges, density=True)
        hist = kit.bars(ax, edges, dens, color=self.color, fill_opacity=0.35)
        curve = ax.plot(lambda v: float(stats.chi2.pdf(v, 3)), x_range=[0.05, 24, 0.05], color=th.ORANGE,
                        stroke_width=3)
        cut = kit.vline(ax, CRIT3, 0.22, color=th.BAD)
        with self.narrate(
            "What does that do to Pearson's statistic? "
            "Simulate 20,000 surveys of 100 households, with every brand equally likely, so the null is true. "
            "The histogram shows the statistic, and the orange outline is the chi-square curve it was supposed to "
            "follow. "
            "The statistic spreads out to the right: its mean is 5.7 instead of 3, which is 3 times 1.9. "
            "With the usual cutoff, 7.81, 25 percent of surveys reject a true null. "
            "Divide the statistic by the design effect, 1.9, and the false-alarm rate returns to 4.9 percent. "
            "That is the idea behind the Rao-Scott correction. "
            "It needs an estimate of the design effect, and the chi-square test does not supply one."
        ) as t:
            self.play(Create(ax), Create(curve), run_time=1.0)
            t.wait_until("The histogram shows")
            self.play(FadeIn(hist), run_time=1.4)
            t.wait_until("The statistic spreads")
            self.play(FadeIn(side[0]), run_time=0.8)
            t.wait_until("With the usual cutoff")
            self.play(Create(cut), FadeIn(side[1]), run_time=0.9)
            t.wait_until("Divide the statistic")
            self.play(FadeIn(side[2]), run_time=0.8)

    def which_tool(self):
        self.slide("which-tool", "A table has landed on your desk",
                   book_section="s-assumptions-and-when-they-fail")
        tab = kit.table(
            [["A model for the counts passed", "add a test aimed at the failure you fear"],
             ["You are planning the study", "noncentral power; report $V$ with $p$"],
             ["Small expected counts", "Fisher, mid-$p$, or shuffled labels"],
             ["Same units counted twice", "McNemar's test"],
             ["A third variable", "stratify; Mantel-Haenszel and the CMH test"],
             ["Clusters, or impossible cells", "divide by the design effect; remove the cells"]],
            header=["If", "then"], align=["l", "l"], size=th.SIZE_SMALL - 2, row_gap=0.3)
        self.place(tab)
        with self.narrate(
            "Here is the lecture on one slide. "
            "If a model for the counts passed, add a test aimed at the failure you fear. "
            "If you are planning a study, use the noncentral curve, and report an effect size beside the "
            "p-value. "
            "If expected counts are small, use Fisher's test, its mid-p version, or shuffled labels. "
            "If the same units are counted twice, use McNemar's test. "
            "If a third variable sits behind the table, stratify, and combine with Mantel-Haenszel and the "
            "CMH test. "
            "And if the units are clustered, or a cell is impossible, correct the design before you test."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.8)
            for i, frag in enumerate(["If a model", "If you are planning", "If expected counts", "If the same units",
                                      "If a third", "And if the units"], start=1):
                t.wait_until(frag)
                self.play(FadeIn(VGroup(*tab.cells[i])), run_time=0.6)
