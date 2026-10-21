"""Chapter 24, advanced undergraduate tier: resampling and rank methods in practice.

A longer lecture that follows the undergraduate pages and their deep file.
It teaches what neither the undergraduate lecture (the exact permutation
test, the Wilcoxon rank tests, the plug-in bootstrap, the sample maximum,
how many resamples) nor the postgraduate lecture (the functional delta
method, second-order accuracy, conditional exactness, Pitman efficiency,
Behrens-Fisher, kinks and dependence) covers: running a Monte Carlo
permutation test and choosing its statistic, what a rank test really
tests, bootstrapping medians, correlations, regressions and clusters, the
jackknife, and resampling dependent data.

A caution about correlation, which the lecture states: a permutation test
of a correlation is exact for the null that x and y are independent. It is
not a test of correlation zero. If y = x times independent noise, the
correlation is zero, yet the test rejects about 24% of the time at the 5%
level, because it checks independence. The studentised statistic
sum(uv) / sqrt(sum(u^2 v^2), with u, v the centred x and y, repairs this
only asymptotically (DiCiccio and Romano, 2017): its permutation test has
the right level approximately, not exactly, and is valid in the limit for
correlation zero.

Numbers (checked with numpy and scipy; module-level code below computes
every value the slides use):

- Foundation, expense forms: old form 34, 41, 29, 52, 38, 45 (mean 39.83),
  revised form 27, 33, 31, 36, 25, 30 (mean 30.33), gap 9.5. C(12, 6) = 924
  splits; 28 have |gap| >= 9.5, so p = 28/924 = 0.0303.
- Foundation, bootstrap of a median: 9 times 14, 9, 31, 12, 22, 17, 11, 45,
  19, median 17. 5000 resamples (seed 2471): bootstrap SE of the median 4.05.
- Monte Carlo permutation, 12 against 12 ticket hours (seed 2482): means
  6.95 and 4.77, gap 2.175. C(24, 12) = 2,704,156 splits. 9999 random
  splits (seed 2483): 336 at least as extreme, p-hat = 337/10000 = 0.0337.
- The plus one: 40,000 null data sets of 6 + 6 normals, B = 100 splits each
  (seed 2484): without the 1, P(p <= 0.05) = 0.0587 (theory 6/101 = 0.0594);
  with the 1, 0.0482 (theory 5/101 = 0.0495).
- Reruns of p-hat: B = 200, twenty seeds 2490 to 2509: range 0.015 to 0.060,
  SD 0.014; B = 10000, seeds 2520 to 2539: range 0.034 to 0.040, SD 0.0015.
- Statistic and power, n = 15 per group, 1200 data sets, 299 splits (seed
  2540), rejection rates of the mean gap, median gap, rank sum: normal
  shift 0.8: 0.58, 0.46, 0.54; t with 2 df, shift 1.0: 0.32, 0.42, 0.43;
  10% contamination by N(0, 5^2), shift 1.0: 0.42, 0.54, 0.58.
- Correlation, n = 30 (seed 2485): r = 0.331; 5000 shuffles (seed 2486): null
  SD 0.187 (1/sqrt(29) = 0.186), p-hat = 0.077. Independent data, 4000 runs
  (seed 2551): rejects 0.053. y = x times noise, correlation zero, n = 30
  (seed 2552): plain permutation rejects 0.2415; studentised statistic
  sum(uv)/sqrt(sum(u^2 v^2)), 10,000 runs each (seeds 2560, 2561): see
  STUD30 and STUD100 below (reviewer's independent runs: 0.051 at n = 30,
  0.047 at n = 100, 0.050 at n = 300, so near 0.05 but not exact).
- Sign flips: differences 1.8, -0.6, 2.4, 0.9, 3.1, -0.3, 1.5, 2.2, 0.7, 1.2,
  mean 1.29; 2^10 = 1024 flips, 12 with |mean| >= 1.29, p = 12/1024 = 0.0117;
  t test p = 0.0068; signed-rank exact p = 0.0098.
- Pairs: current server 109, 121, 99, 127, 115, 133, 102, 142; upgraded
  124, 141, 108, 176, 133, 158, 146, 189 (ms). 64 pairs, upgraded larger in
  U = 52, so 52/64 = 0.8125; exact rank-sum p = 0.038. Mean gap 28.375;
  Hodges-Lehmann (median of the 64 differences) 25.5. Replacing 189 by 1890:
  mean gap 241.0, Hodges-Lehmann 25.5.
- Hodges-Lehmann interval for 8 against 8: P(U <= 13) = 0.0249 <= 0.025,
  P(U <= 14) = 0.0325, so k = 13; the interval is the 14th smallest and 14th
  largest of the 64 differences, 4.0 to 55.0. Coverage for normal shift 0.7,
  20,000 runs (seed 2571): 0.9504.
- Same mean, different story: Exponential(1) against N(1, 0.1^2), 40 each,
  4000 runs (seed 2572): P(X > Y) = e^(-1 + 0.005) = 0.3697; rank-sum rejects
  0.526, Welch 0.069.
- AUC: positives N(1, 1), negatives N(0, 1); Phi(1/sqrt(2)) = 0.7603; 100
  each (seed 2573): 0.7906.
- Ties: ratings 1 to 5, 20 per group; counts group A 0, 1, 3, 9, 7, group B
  1, 3, 9, 6, 1; W = 518.5, E W = 410, variance 1366.7 without correction,
  1246.2 with it (tied groups of sizes 1, 4, 12, 15, 8); z = 2.935 and 3.074; p = 0.0033 and 0.0021; permutation with midranks,
  99,999 shuffles (seed 2574): 0.0017.
- Spearman: x = 1..15, y = exp(0.3 x + noise, SD 0.35) (seed 2575): Pearson
  0.812, Spearman 0.964.
- Median of 15 lognormal times (seed 2581): median 19; 10,000 resamples (seed
  2582) take 12 distinct values, SE 4.20; smoothing bandwidth
  0.9 min(s, IQR/1.34) n^(-1/5) = 5.86 (seed 2583): SE 4.01, a continuous
  histogram. True SE (seed 2584) 5.90. Across 300 samples (seed 2585), the
  bootstrap SE averages 6.52 with SD 2.46, range 1.4 to 16.7.
- Correlation bootstrap, n = 20 from rho = 0.8 (seed 2586): r = 0.826;
  10,000 pairs resamples (seed 2587): 2.5% and 97.5% points 0.70 and 0.93,
  skewness -0.87, max 0.983. Fisher z interval 0.60 to 0.93.
- Regression slope, spread 0.07 x^2, n = 40 (data seed 2613): slope 0.392;
  classical SE 0.185, pairs bootstrap 0.239, residual bootstrap 0.177. True SE
  over 20,000 data sets (seed 2588) 0.248; averages over 300 data sets (seed
  2591): classical 0.200, pairs 0.236, residual 0.196.
- Clusters, 10 schools of 10 pupils, school SD 1 and pupil SD 1 (seed 2592):
  mean 0.687; pupil bootstrap SE 0.142, school bootstrap 0.278. True SE
  (seed 2594) 0.330 (theory sqrt(1.1/10) = 0.332); averages over 400 data
  sets (seed 2595): pupil 0.135, school 0.300.
- Jackknife, 12, 15, 9, 21, 14, 30, 11, 17: s = 6.73; leave-one-out s from
  4.02 (drop 30) to 7.26; jackknife SE 2.69; bootstrap SE (seed 2611) 1.94.
  Mean: jackknife SE = S/sqrt(n) = 2.38 exactly. Plug-in variance 39.61,
  S^2 = 45.27; jackknife bias -5.66, corrected 45.27 exactly; bootstrap bias
  (seed 2612) -4.89, corrected 44.50 (leading-term version 44.56).
- Median of 25 normals: true SE 0.249; leave-one-out medians take 3 values;
  500 samples (seed 2613): jackknife SE mean 0.239, SD 0.154, range 0.003 to
  0.96; bootstrap mean 0.263, SD 0.075.
- Influence, 14 bivariate normal points with correlation 0.3 plus (3.2, 3.0)
  (seed 2615): r = 0.696; dropping the extra point gives 0.496; other
  leave-one-out values 0.63 to 0.75.
- AR(1) with coefficient 0.7, n = 200: true SE of the mean 0.234 (seed 2621,
  20,000 series; formula 0.236); S/sqrt(n) on one series (seed 2622) 0.089,
  lag-1 correlation 0.650; resampling single points (seed 2626) 0.089. Moving
  block bootstrap, averaged over 200 series (seed 2624), block lengths
  1, 2, 5, 10, 20, 40: 0.097, 0.126, 0.167, 0.191, 0.198, 0.189. Effective
  sample size 200 x 0.3/1.7 = 35.3; S/sqrt(n_eff) = 0.213.
- Worked example, page load times (seed 2642): 14 old, 16 redesigned; the
  fourth redesigned value is set to 4.6. Mean gap 0.525, median gap 0.850.
  9999 splits (seed 2643): p = 0.0887 (means), 0.0135 (medians). Welch p =
  0.089; rank-sum p = 0.017; P(old > new) = 0.757; Hodges-Lehmann 0.60.
  10,000 bootstrap resamples (seed 2644): median gap interval 0.10 to 1.15,
  mean gap interval -0.07 to 1.07, bootstrap SE of the median gap 0.287.
"""

import itertools
from functools import lru_cache
from math import comb

from manim import *
from scipy import stats

import kit
from kit import theme as th
from kit.narration import spoken

# Computed numbers ----------------------------------------------------------
R = kit.rng


def perm_stats(pool, n1, bn, rng, stat):
    """Statistic on `bn` random splits of `pool` into n1 and the rest."""
    idx = np.argsort(rng.random((bn, len(pool))), axis=1)
    p = pool[idx]
    return stat(p[:, :n1], p[:, n1:])


def d_mean(a, b):
    return a.mean(1) - b.mean(1)


def d_median(a, b):
    return np.median(a, 1) - np.median(b, 1)


def mc_p(obs, null):
    return (1 + int((np.abs(null) >= abs(obs) - 1e-12).sum())) / (len(null) + 1)


def corr_rows(x, y):
    xc = x - x.mean(-1, keepdims=True)
    yc = y - y.mean(-1, keepdims=True)
    return (xc * yc).sum(-1) / np.sqrt((xc**2).sum(-1) * (yc**2).sum(-1))


def stud_corr(x, y):
    """sum(uv) / sqrt(sum(u^2 v^2)), with u and v the centred variables."""
    xc = x - x.mean(-1, keepdims=True)
    yc = y - y.mean(-1, keepdims=True)
    return (xc * yc).sum(-1) / np.sqrt((xc**2 * yc**2).sum(-1))


# Foundation: six against six, enumerated ---------------------------------------
OLD_FORM = np.array([34, 41, 29, 52, 38, 45.0])
NEW_FORM = np.array([27, 33, 31, 36, 25, 30.0])
F_POOL = np.r_[OLD_FORM, NEW_FORM]
F_T = OLD_FORM.mean() - NEW_FORM.mean()
_masks = np.zeros((comb(12, 6), 12), bool)
for _i, _pick in enumerate(itertools.combinations(range(12), 6)):
    _masks[_i, list(_pick)] = True
F_NULL = (_masks * F_POOL).sum(1) / 6 - (~_masks * F_POOL).sum(1) / 6
F_K = int((np.abs(F_NULL) >= abs(F_T) - 1e-9).sum())  # 28 of 924

# Foundation: bootstrap of a median -----------------------------------------------
FB_X = np.array([14, 9, 31, 12, 22, 17, 11, 45, 19.0])
_r = R(2471)
FB_MEDS = np.median(FB_X[_r.integers(0, 9, (5000, 9))], 1)
FB_SE = FB_MEDS.std(ddof=1)
FB_ONE = FB_X[R(2472).integers(0, 9, 9)]

# T1: Monte Carlo permutation test on 12 against 12 ----------------------------------
_r = R(2482)
TK_A = np.round(_r.lognormal(np.log(6.5), 0.5, 12), 1)
TK_B = np.round(_r.lognormal(np.log(4.5), 0.5, 12), 1)
TK_POOL = np.r_[TK_A, TK_B]
TK_T = TK_A.mean() - TK_B.mean()
TK_SPLITS = comb(24, 12)
TK_NULL = perm_stats(TK_POOL, 12, 9999, R(2483), d_mean)
TK_K = int((np.abs(TK_NULL) >= abs(TK_T) - 1e-12).sum())
TK_P = (1 + TK_K) / 10000


def tk_p(seed, bn):
    return mc_p(TK_T, perm_stats(TK_POOL, 12, bn, R(seed), d_mean))


TK_P200 = np.array([tk_p(2490 + i, 200) for i in range(20)])
TK_P10K = np.array([tk_p(2520 + i, 10000) for i in range(20)])


def plus_one_check(seed=2484, reps=40000, bn=100):
    r = R(seed)
    x = r.normal(size=(reps, 12))
    obs = np.abs(x[:, :6].mean(1) - x[:, 6:].mean(1))
    cnt = np.zeros(reps)
    for _ in range(bn):
        xp = np.take_along_axis(x, np.argsort(r.random((reps, 12)), axis=1), 1)
        cnt += np.abs(xp[:, :6].mean(1) - xp[:, 6:].mean(1)) >= obs - 1e-12
    return float(((cnt / bn) <= 0.05).mean()), float((((1 + cnt) / (bn + 1)) <= 0.05).mean())


PLUS_NO, PLUS_YES = plus_one_check()


def power_table(seed=2540, sims=1200, bn=299, n=15):
    pops = {
        "normal": (lambda r: r.normal(size=n), 0.8),
        "t2": (lambda r: r.standard_t(2, size=n), 1.0),
        "contam": (lambda r: np.where(r.random(n) < 0.1, r.normal(0, 5, n), r.normal(0, 1, n)), 1.0),
    }
    out = {}
    for key, (draw, shift) in pops.items():
        r = R(seed)
        rej = np.zeros(3)
        for _ in range(sims):
            x = draw(r) + shift
            y = draw(r)
            pool = np.r_[x, y]
            rk = stats.rankdata(pool)
            idx = np.argsort(r.random((bn, 2 * n)), axis=1)
            pp, rr = pool[idx], rk[idx]
            nulls = [d_mean(pp[:, :n], pp[:, n:]), d_median(pp[:, :n], pp[:, n:]),
                     rr[:, :n].sum(1) - rr[:, n:].sum(1)]
            obs = [x.mean() - y.mean(), np.median(x) - np.median(y), rk[:n].sum() - rk[n:].sum()]
            for j in range(3):
                rej[j] += mc_p(obs[j], nulls[j]) <= 0.05
        out[key] = rej / sims
    return out


POWER = power_table()

# T1: permutation test of a correlation ----------------------------------------------
_r = R(2485)
_xy = _r.multivariate_normal([0, 0], [[1, 0.5], [0.5, 1]], 30)
CX, CY = _xy[:, 0], _xy[:, 1]
C_R = float(corr_rows(CX, CY))
_idx = np.argsort(R(2486).random((5000, 30)), axis=1)
C_NULL = corr_rows(np.broadcast_to(CX, (5000, 30)), CY[_idx])
C_P = mc_p(C_R, C_NULL)
C_NULL_SD = float(C_NULL.std())


def corr_reject(kind, n, seed, sims=4000, bn=199):
    """Rejection rate at 5% of a permutation test of the correlation.

    kind: "indep" (x, y independent), "dep" (y = x times noise: dependent,
    correlation zero), "stud" (the same dependent data, studentised statistic).
    """
    r = R(seed)
    f = stud_corr if kind == "stud" else corr_rows
    rej = 0
    for _ in range(sims):
        x = r.normal(size=n)
        y = r.normal(size=n) if kind == "indep" else x * r.normal(size=n)
        idx = np.argsort(r.random((bn, n)), axis=1)
        rej += mc_p(f(x, y), f(np.broadcast_to(x, (bn, n)), y[idx])) <= 0.05
    return rej / sims


IND_REJ = corr_reject("indep", 30, 2551)
DEP_REJ = corr_reject("dep", 30, 2552)
DEP_STUD30 = corr_reject("stud", 30, 2560, sims=10000)
DEP_STUD100 = corr_reject("stud", 100, 2561, sims=10000)
_r = R(2557)
FAN_X = _r.normal(size=60)
FAN_Y = FAN_X * _r.normal(size=60)

# T1: sign flips ------------------------------------------------------------------------
SF_D = np.array([1.8, -0.6, 2.4, 0.9, 3.1, -0.3, 1.5, 2.2, 0.7, 1.2])
_signs = np.array(list(itertools.product([1, -1], repeat=len(SF_D))))
SF_NULL = (_signs * SF_D).mean(1)
SF_K = int((np.abs(SF_NULL) >= abs(SF_D.mean()) - 1e-12).sum())
SF_T_P = stats.ttest_1samp(SF_D, 0).pvalue
SF_W_P = stats.wilcoxon(SF_D).pvalue

# T2: pairs, Hodges-Lehmann --------------------------------------------------------------
SV_NEW = np.array([124, 141, 108, 176, 133, 158, 146, 189.0])
SV_OLD = np.array([109, 121, 99, 127, 115, 133, 102, 142.0])
SV_D = SV_NEW[:, None] - SV_OLD[None, :]
SV_U = int((SV_D > 0).sum())
SV_HL = float(np.median(SV_D))
SV_MEAN_GAP = float(SV_NEW.mean() - SV_OLD.mean())
SV_P = stats.mannwhitneyu(SV_NEW, SV_OLD, method="exact").pvalue
_big = SV_NEW.copy()
_big[-1] = 1890
SV_BIG_MEAN_GAP = float(_big.mean() - SV_OLD.mean())
SV_BIG_HL = float(np.median(_big[:, None] - SV_OLD[None, :]))


@lru_cache(None)
def _udist(m, n):
    if m == 0 or n == 0:
        return {0: 1}
    d = {}
    for u, c in _udist(m - 1, n).items():
        d[u + n] = d.get(u + n, 0) + c
    for u, c in _udist(m, n - 1).items():
        d[u] = d.get(u, 0) + c
    return d


_ud = _udist(8, 8)
_tot = sum(_ud.values())
HL_K = max(k for k in range(65) if sum(_ud.get(u, 0) for u in range(k + 1)) / _tot <= 0.025)
SV_SORTED = np.sort(SV_D.ravel())
HL_LO, HL_HI = float(SV_SORTED[HL_K]), float(SV_SORTED[63 - HL_K])


def hl_cover(seed=2571, sims=20000):
    r = R(seed)
    c = 0
    for _ in range(sims):
        x, y = r.normal(0.7, 1, 8), r.normal(0, 1, 8)
        dd = np.sort((x[:, None] - y[None, :]).ravel())
        c += dd[HL_K] <= 0.7 <= dd[63 - HL_K]
    return c / sims


HL_COVER = hl_cover()


def exp_vs_normal(seed=2572, sims=4000, n=40):
    r = R(seed)
    a = b = 0
    for _ in range(sims):
        x, y = r.exponential(1, n), r.normal(1, 0.1, n)
        a += stats.mannwhitneyu(x, y, method="asymptotic").pvalue < 0.05
        b += stats.ttest_ind(x, y, equal_var=False).pvalue < 0.05
    return a / sims, b / sims


P_XY = float(np.exp(-1 + 0.1**2 / 2))
EXP_RANK, EXP_WELCH = exp_vs_normal()
_r = R(2573)
AUC_POS, AUC_NEG = _r.normal(1, 1, 100), _r.normal(0, 1, 100)
AUC_SAMPLE = float(((AUC_POS[:, None] - AUC_NEG[None, :]) > 0).mean())
AUC_TRUE = float(stats.norm.cdf(1 / np.sqrt(2)))

# T2: ties --------------------------------------------------------------------------------
TIE_A = np.array([5, 4, 4, 5, 3, 4, 5, 5, 4, 3, 4, 5, 4, 4, 5, 3, 4, 5, 4, 2])
TIE_B = np.array([4, 3, 3, 4, 2, 3, 4, 3, 5, 2, 3, 4, 3, 3, 4, 2, 3, 4, 3, 1])
_pool = np.r_[TIE_A, TIE_B]
_rk = stats.rankdata(_pool)
TIE_W = float(_rk[:20].sum())
TIE_EW = 20 * 41 / 2
TIE_V0 = 20 * 20 * 41 / 12
_, _cts = np.unique(_pool, return_counts=True)
TIE_V1 = 20 * 20 / 12 * (41 - (_cts**3 - _cts).sum() / (40 * 39))
TIE_Z0 = (TIE_W - TIE_EW) / np.sqrt(TIE_V0)
TIE_Z1 = (TIE_W - TIE_EW) / np.sqrt(TIE_V1)
TIE_P0 = 2 * stats.norm.sf(abs(TIE_Z0))
TIE_P1 = 2 * stats.norm.sf(abs(TIE_Z1))
_idx = np.argsort(R(2574).random((99999, 40)), axis=1)[:, :20]
TIE_PP = mc_p(TIE_W - TIE_EW, _rk[_idx].sum(1) - TIE_EW)
TIE_COUNT_A = np.bincount(TIE_A, minlength=6)[1:]
TIE_COUNT_B = np.bincount(TIE_B, minlength=6)[1:]

# T2: Spearman ----------------------------------------------------------------------------
SP_X = np.arange(1, 16.0)
SP_Y = np.exp(0.3 * SP_X + R(2575).normal(0, 0.35, 15))
SP_PEARSON = float(stats.pearsonr(SP_X, SP_Y)[0])
SP_SPEARMAN = float(stats.spearmanr(SP_X, SP_Y)[0])

# T3: median of 15 ----------------------------------------------------------------------------
MD_X = np.round(R(2581).lognormal(np.log(30), 0.6, 15), 0)
MD_MED = float(np.median(MD_X))
MD_BOOT = np.median(MD_X[R(2582).integers(0, 15, (10000, 15))], 1)
MD_SE = float(MD_BOOT.std(ddof=1))
MD_H = float(0.9 * min(MD_X.std(ddof=1), stats.iqr(MD_X) / 1.34) * 15**-0.2)
_r = R(2583)
MD_SMOOTH = np.median(MD_X[_r.integers(0, 15, (10000, 15))] + MD_H * _r.normal(size=(10000, 15)), 1)
MD_SE_SMOOTH = float(MD_SMOOTH.std(ddof=1))
MD_TRUE = float(np.median(R(2584).lognormal(np.log(30), 0.6, (40000, 15)), 1).std())


def md_many(seed=2585, sims=300):
    r = R(seed)
    plain, smooth = [], []
    for _ in range(sims):
        xx = r.lognormal(np.log(30), 0.6, 15)
        plain.append(np.median(xx[r.integers(0, 15, (400, 15))], 1).std(ddof=1))
        h = 0.9 * min(xx.std(ddof=1), stats.iqr(xx) / 1.34) * 15**-0.2
        smooth.append(np.median(xx[r.integers(0, 15, (400, 15))] + h * r.normal(size=(400, 15)), 1).std(ddof=1))
    return np.array(plain), np.array(smooth)


MD_MANY, MD_MANY_SM = md_many()

# T3: correlation --------------------------------------------------------------------------------
_xy = R(2586).multivariate_normal([0, 0], [[1, 0.8], [0.8, 1]], 20)
BC_X, BC_Y = _xy[:, 0], _xy[:, 1]
BC_R = float(corr_rows(BC_X, BC_Y))
_i = R(2587).integers(0, 20, (10000, 20))
BC_BOOT = corr_rows(BC_X[_i], BC_Y[_i])
BC_LO, BC_HI = (float(v) for v in np.percentile(BC_BOOT, [2.5, 97.5]))
_z, _se = np.arctanh(BC_R), 1 / np.sqrt(17)
BC_F_LO, BC_F_HI = float(np.tanh(_z - 1.96 * _se)), float(np.tanh(_z + 1.96 * _se))
BC_SKEW = float(stats.skew(BC_BOOT))

# T3: regression with spread that grows with x -----------------------------------------------------


def fan_data(r, n=40):
    x = r.uniform(1, 10, n)
    return x, 1 + 0.5 * x + 0.07 * x**2 * r.normal(size=n)


def ols(x, y):
    X = np.c_[np.ones_like(x), x]
    b = np.linalg.lstsq(X, y, rcond=None)[0]
    res = y - X @ b
    s2 = res @ res / (len(x) - 2)
    return b, res, float(np.sqrt(s2 * np.linalg.inv(X.T @ X)[1, 1]))


_r = R(2588)
RG_TRUE = float(np.std([ols(*fan_data(_r))[0][1] for _ in range(20000)]))
RG_X, RG_Y = fan_data(R(2613))
RG_B, RG_RES, RG_CLASSIC = ols(RG_X, RG_Y)
_r = R(2590)
_pairs, _resid = [], []
for _ in range(4000):
    _i = _r.integers(0, 40, 40)
    _pairs.append(ols(RG_X[_i], RG_Y[_i])[0][1])
    _resid.append(ols(RG_X, RG_B[0] + RG_B[1] * RG_X + RG_RES[_r.integers(0, 40, 40)])[0][1])
RG_PAIRS, RG_RESID = float(np.std(_pairs, ddof=1)), float(np.std(_resid, ddof=1))


def rg_many(seed=2591, sims=300):
    r = R(seed)
    cl, pa, rs = [], [], []
    for _ in range(sims):
        x, y = fan_data(r)
        b, res, se = ols(x, y)
        cl.append(se)
        pp, qq = [], []
        for _ in range(300):
            i = r.integers(0, 40, 40)
            pp.append(ols(x[i], y[i])[0][1])
            qq.append(ols(x, b[0] + b[1] * x + res[r.integers(0, 40, 40)])[0][1])
        pa.append(np.std(pp, ddof=1))
        rs.append(np.std(qq, ddof=1))
    return float(np.mean(cl)), float(np.mean(pa)), float(np.mean(rs))


RG_AVG_CLASSIC, RG_AVG_PAIRS, RG_AVG_RESID = rg_many()

# T3: clusters ------------------------------------------------------------------------------------------


def school_data(r):
    return r.normal(0, 1, (10, 1)) + r.normal(0, 1, (10, 10))


CL_D = school_data(R(2592))
_r = R(2593)
CL_NAIVE = float(CL_D.ravel()[_r.integers(0, 100, (10000, 100))].mean(1).std(ddof=1))
CL_CLUSTER = float(CL_D[_r.integers(0, 10, (10000, 10))].mean((1, 2)).std(ddof=1))
_r = R(2594)
CL_TRUE = float(np.std([school_data(_r).mean() for _ in range(40000)]))
_r = R(2595)
_an, _ac = [], []
for _ in range(400):
    _dd = school_data(_r)
    _an.append(_dd.ravel()[_r.integers(0, 100, (300, 100))].mean(1).std(ddof=1))
    _ac.append(_dd[_r.integers(0, 10, (300, 10))].mean((1, 2)).std(ddof=1))
CL_AVG_NAIVE, CL_AVG_CLUSTER = float(np.mean(_an)), float(np.mean(_ac))

# T4: jackknife ---------------------------------------------------------------------------------------------
JK_X = np.array([12, 15, 9, 21, 14, 30, 11, 17.0])
JK_N = 8
JK_S = float(JK_X.std(ddof=1))
JK_LOO = np.array([np.delete(JK_X, i).std(ddof=1) for i in range(JK_N)])
JK_SE = float(np.sqrt((JK_N - 1) / JK_N * ((JK_LOO - JK_LOO.mean()) ** 2).sum()))
JK_BOOT_SE = float(JK_X[R(2611).integers(0, 8, (20000, 8))].std(1, ddof=1).std(ddof=1))
JK_PV = float(JK_X.var())
JK_S2 = float(JK_X.var(ddof=1))
_lv = np.array([np.delete(JK_X, i).var() for i in range(JK_N)])
JK_BIAS = float((JK_N - 1) * (_lv.mean() - JK_PV))
JK_CORR = JK_PV - JK_BIAS
_bv = JK_X[R(2612).integers(0, 8, (40000, 8))].var(1)
BT_BIAS = float(_bv.mean() - JK_PV)
BT_CORR = JK_PV - BT_BIAS
JK_MEAN_SE = float(JK_X.std(ddof=1) / np.sqrt(JK_N))


def jk_median_many(seed=2613, sims=500, nn=25):
    r = R(seed)
    true = float(np.median(r.normal(size=(40000, nn)), 1).std())
    jk, bt = [], []
    for _ in range(sims):
        xx = r.normal(size=nn)
        lo = np.array([np.median(np.delete(xx, i)) for i in range(nn)])
        jk.append(np.sqrt((nn - 1) / nn * ((lo - lo.mean()) ** 2).sum()))
        bt.append(np.median(xx[r.integers(0, nn, (400, nn))], 1).std(ddof=1))
    return true, np.array(jk), np.array(bt)


JM_TRUE, JM_JK, JM_BT = jk_median_many()
JM_ONE = R(2614).normal(size=25)
JM_LOO = np.array([np.median(np.delete(JM_ONE, i)) for i in range(25)])
_r = R(2615)
INF_XY = np.vstack([_r.multivariate_normal([0, 0], [[1, 0.3], [0.3, 1]], 14), [3.2, 3.0]])
INF_R = float(np.corrcoef(INF_XY.T)[0, 1])
INF_LOO = np.array([np.corrcoef(np.delete(INF_XY, i, 0).T)[0, 1] for i in range(15)])

# T5: autocorrelated series ----------------------------------------------------------------------------------
PHI, TS_N = 0.7, 200


def ar1(r, n=TS_N, burn=200):
    e = r.normal(size=n + burn)
    x = np.zeros(n + burn)
    for t in range(1, n + burn):
        x[t] = PHI * x[t - 1] + e[t]
    return x[burn:]


def mbb_se(x, l, r, b=1000):
    n = len(x)
    nb = -(-n // l)
    idx = (r.integers(0, n - l + 1, (b, nb))[:, :, None] + np.arange(l)).reshape(b, -1)[:, :n]
    return float(x[idx].mean(1).std(ddof=1))


_r = R(2621)
TS_TRUE = float(np.std([ar1(_r).mean() for _ in range(20000)]))
TS_X = ar1(R(2622))
TS_NAIVE = float(TS_X.std(ddof=1) / np.sqrt(TS_N))
TS_LAG1 = float(np.corrcoef(TS_X[:-1], TS_X[1:])[0, 1])
TS_IID_BOOT = float(TS_X[R(2626).integers(0, TS_N, (4000, TS_N))].mean(1).std(ddof=1))
TS_LENS = [1, 2, 5, 10, 20, 40]
_r = R(2624)
_acc = {l: [] for l in TS_LENS}
for _ in range(200):
    _xx = ar1(_r)
    for _l in TS_LENS:
        _acc[_l].append(mbb_se(_xx, _l, _r, 500))
TS_BLOCK = {l: float(np.mean(v)) for l, v in _acc.items()}
TS_NEFF = TS_N * (1 - PHI) / (1 + PHI)
TS_NEFF_SE = float(TS_X.std(ddof=1) / np.sqrt(TS_NEFF))
TS_FORMULA_SE = float(np.sqrt(1 / (1 - PHI**2) * (1 + PHI) / (1 - PHI) / TS_N))
_r = R(2623)
while True:  # three windows of 20 that do not overlap, so the picture is unambiguous
    TS_BLOCK_STARTS = np.sort(_r.integers(0, TS_N - 20 + 1, 3))
    if (np.diff(TS_BLOCK_STARTS) >= 24).all():
        break

# T6: worked example -----------------------------------------------------------------------------------------


def _page_data():
    r = R(2642)
    old = np.round(r.lognormal(np.log(2.1), 0.30, 14), 1)
    new = np.round(r.lognormal(np.log(1.7), 0.30, 16), 1)
    new[3] = 4.6
    return old, new


PG_OLD, PG_NEW = _page_data()
_pool = np.r_[PG_OLD, PG_NEW]
PG_MED = float(np.median(PG_OLD) - np.median(PG_NEW))
PG_MEAN = float(PG_OLD.mean() - PG_NEW.mean())
PG_NULL_MEAN = perm_stats(_pool, 14, 9999, R(2643), d_mean)
PG_NULL_MED = perm_stats(_pool, 14, 9999, R(2643), d_median)
PG_P_MEAN, PG_P_MED = mc_p(PG_MEAN, PG_NULL_MEAN), mc_p(PG_MED, PG_NULL_MED)
PG_MW = stats.mannwhitneyu(PG_OLD, PG_NEW, method="asymptotic")
_Dp = PG_OLD[:, None] - PG_NEW[None, :]
PG_PXY = float((_Dp > 0).mean() + 0.5 * (_Dp == 0).mean())
PG_HL = float(np.median(_Dp))
PG_WELCH = stats.ttest_ind(PG_OLD, PG_NEW, equal_var=False).pvalue
_r = R(2644)
_bo = PG_OLD[_r.integers(0, 14, (10000, 14))]
_bn = PG_NEW[_r.integers(0, 16, (10000, 16))]
PG_BOOT = np.median(_bo, 1) - np.median(_bn, 1)
PG_BOOT_MEAN = _bo.mean(1) - _bn.mean(1)
PG_CI = tuple(float(v) for v in np.percentile(PG_BOOT, [2.5, 97.5]))
PG_CI_MEAN = tuple(float(v) for v in np.percentile(PG_BOOT_MEAN, [2.5, 97.5]))
PG_BOOT_SE = float(PG_BOOT.std(ddof=1))


def sp(text: str, **replace: str) -> str:
    """The spoken form of `text`, with words such as ROC spelt out letter by letter."""
    for old, new in replace.items():
        text = text.replace(old, new)
    return spoken(text)


# Drawing helpers --------------------------------------------------------------

NULL = th.INK_3  # the colour of a null or reference distribution


def pf(p: float, digits: int = 3) -> str:
    return f"{p:.{digits}f}"


def hist(ax, values, edges, color, top, fill_opacity=0.35):
    """Histogram bars scaled so the tallest bar reaches `top` (axis units)."""
    counts, _ = np.histogram(values, bins=edges)
    return kit.bars(ax, edges, counts / counts.max() * top, color=color, fill_opacity=fill_opacity)


def tail_bars(ax, values, edges, top, scale_to, cut, color=th.BAD):
    """Overlay of the bars at or beyond |x| = cut, on the scale of `hist`."""
    counts, _ = np.histogram(values, bins=edges)
    mid = (edges[:-1] + edges[1:]) / 2
    h = np.where(np.abs(mid) >= cut - 1e-9, counts / scale_to * top, 0.0)
    return kit.bars(ax, edges, h, color=color, fill_opacity=0.6)


def stack_exact(ax, values, color, radius=0.09, y=0.0):
    """Dots at their exact x positions; equal values stack upwards."""
    group = VGroup()
    seen: dict[float, int] = {}
    for v in values:
        k = seen.get(float(v), 0)
        seen[float(v)] = k + 1
        base = ax.c2p(v, y)
        group.add(Dot(base + UP * (radius + k * 2 * radius * 1.05), radius=radius, color=color, stroke_width=0))
    return group


def hbars(rows, width=7.0, top=None, size=th.SIZE_LABEL, highlight=None, decimals=3):
    """Horizontal bars: rows of (name, value, colour); returns (group, bars, values)."""
    top = top or max(v for _, v, _ in rows) * 1.08
    names, bars, vals = VGroup(), VGroup(), VGroup()
    for name, v, c in rows:
        names.add(kit.label(name, size=size, color=th.INK_2))
        bars.add(Rectangle(width=max(width * v / top, 0.02), height=0.5, fill_color=c, fill_opacity=0.55,
                           stroke_color=c, stroke_width=1.5))
        vals.add(kit.label(f"{v:.{decimals}f}", size=size, color=th.INK_2, weight=SEMIBOLD))
    names.arrange(DOWN, buff=0.38, aligned_edge=RIGHT)
    x0 = names.get_right()[0] + 0.3
    for n_, b_, v_ in zip(names, bars, vals):
        b_.move_to([x0 + b_.width / 2, n_.get_y(), 0])
        v_.next_to(b_, RIGHT, buff=0.2)
    group = VGroup(names, bars, vals)
    return group, bars, vals


def two_col(left, right, buff=0.7):
    return VGroup(left, right).arrange(RIGHT, buff=buff)


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "Resampling and rank methods, in practice. "
                "What can you still conclude if you refuse to assume a distribution, and how do you do it well?"
            )
        )
        self.recap()
        self.found_shuffle()
        self.found_resample()
        self.plan()
        # Permutation tests on a computer.
        self.mc_count()
        self.plus_one()
        self.mc_noise()
        self.pick_statistic()
        self.perm_corr()
        self.indep_not_zero()
        self.sign_flip()
        # What a rank test tests.
        self.pairs_grid()
        self.same_mean()
        self.auc()
        self.hl_shift()
        self.hl_interval()
        self.ties()
        self.spearman()
        # Bootstrapping awkward statistics.
        self.median_lumpy()
        self.median_noisy()
        self.corr_boot()
        self.fan_scatter()
        self.fan_se()
        self.schools()
        self.schools_se()
        # The jackknife.
        self.jk_recipe()
        self.jk_mean()
        self.jk_bias()
        self.jk_median_values()
        self.jk_median_spread()
        self.influence()
        # Dependent data.
        self.ar_series()
        self.ar_shuffled()
        self.block_recipe()
        self.block_length()
        self.eff_n()
        # One dataset, four answers.
        self.page_question()
        self.page_perm()
        self.page_rank()
        self.page_boot()
        self.page_report()
        self.choose_tool()
        self.closing_slide(
            [
                r"Permutation p-values: add one, draw enough shuffles, and name the null.",
                r"A rank test targets $P(X>Y)$, not the mean.",
                r"Bootstrap the right unit; the median needs smoothing and care.",
                r"The jackknife is cheap, and fails for the median.",
                r"Dependent data: resample blocks.",
            ],
            narration=(
                "Here is what to keep. "
                "A permutation p-value needs the observed split counted among the shuffles, enough shuffles to "
                "settle, and a null hypothesis you can name, which for a correlation is independence. "
                "A rank test is about the chance that one group beats the other, and the Hodges-Lehmann estimate "
                "is its natural partner. "
                "When you bootstrap, resample the unit that was sampled, whether that is a row, a school, or a "
                "block of time. "
                "The jackknife is a cheap leave-one-out check that works for smooth statistics and fails for the "
                "median. "
                "The next chapter turns the same resampling idea on a different question: how to choose a "
                "model without fooling yourself."
            ),
            stepping_up=(
                "The postgraduate lecture proves when the bootstrap is consistent, why studentised intervals are "
                "more accurate, and what a rank test can cost in efficiency."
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
            panel = RoundedRectangle(width=4.15, height=4.2, corner_radius=0.12,
                                     fill_color=th.tint(color, 0.10 if filled else 0.05), fill_opacity=1,
                                     stroke_color=color if filled else th.RULE, stroke_width=2.5 if filled else 1.5)
            col.move_to(panel).align_to(panel, UP).shift(DOWN * 0.3)
            col.align_to(panel, LEFT).shift(RIGHT * 0.22)
            return VGroup(panel, col)

        ug = card("Undergraduate lecture", th.tier_color("undergrad"),
                  r"The permutation test and why its level is exact; Wilcoxon rank tests; the plug-in bootstrap "
                  r"with percentile and basic intervals; the sample maximum, where it fails.")
        pg = card("Postgraduate lecture", th.tier_color("postgrad"),
                  r"Why the bootstrap works, as a delta method; second-order accuracy; randomisation tests as "
                  r"exact conditional tests; rank-test efficiency; kinks and dependence.")
        me = card("In this lecture", self.color,
                  r"Running permutation tests on a computer; what a rank test really tests; bootstrapping "
                  r"medians, correlations, regressions, and clusters; the jackknife; resampling a time series.",
                  filled=True)
        tallest = max(c[1].height for c in (ug, pg, me)) + 0.6
        for c in (ug, pg, me):
            c[0].stretch_to_fit_height(tallest)
            c[1].align_to(c[0], UP).shift(DOWN * 0.3)
        row = VGroup(ug, pg, me).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        watch = kit.prose(
            r"\textit{Unfamiliar with these? Watch the undergraduate slides ``Every relabelling is equally likely'', "
            r"``Replace each value by its rank'', and ``The plug-in principle'' first.}",
            size=th.SIZE_LABEL, color=th.INK_3, width=12.4)
        col = VGroup(row, watch).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "Here is where this lecture sits. "
            "The undergraduate lecture covers the permutation test and why its level is exact, the Wilcoxon rank "
            "tests, the plug-in bootstrap with its percentile and basic intervals, and the sample maximum, where "
            "the bootstrap fails. "
            "The postgraduate lecture covers why the bootstrap works, second-order accuracy, randomisation tests as "
            "exact conditional tests, the efficiency of rank tests, and kinks and dependence. "
            "This lecture covers material from neither of them. "
            "It is about doing these things well: running a permutation test on a computer, knowing what a rank "
            "test really tests, bootstrapping awkward statistics, the jackknife, and resampling a time series. "
            "If the basics are unfamiliar, watch the undergraduate slides on relabelling, ranks, and the plug-in "
            "principle first. "
            "The next two slides rebuild the minimum you need."
        ) as t:
            t.wait_until("The undergraduate lecture covers")
            self.play(FadeIn(ug, shift=UP * 0.1), run_time=0.8)
            t.wait_until("The postgraduate lecture covers")
            self.play(FadeIn(pg, shift=UP * 0.1), run_time=0.8)
            t.wait_until("This lecture covers")
            self.play(FadeIn(me, shift=UP * 0.1), run_time=0.8)
            t.wait_until("If the basics")
            self.play(FadeIn(watch), run_time=0.8)

    def found_shuffle(self):
        self.slide("shuffle-fresh", "Shuffle the labels", book_section="s-the-permutation-test-stated-in-general")
        ax1 = kit.axes([20, 56, 10], [0, 1, 1], width=8.0, height=1.5, show_y_axis=False,
                       x_numbers=[20, 30, 40, 50], x_label=r"\text{minutes}")
        old = kit.dots_on_axis(ax1, OLD_FORM, color=self.colors[0], radius=0.1, y=0.72)
        new = kit.dots_on_axis(ax1, NEW_FORM, color=self.colors[1], radius=0.1, y=0.28)
        m_old = kit.vline(ax1, OLD_FORM.mean(), 1.0, color=self.colors[0])
        m_new = kit.vline(ax1, NEW_FORM.mean(), 1.0, color=self.colors[1])
        l_old = kit.label("old form", size=th.SIZE_LABEL, color=self.colors[0]).next_to(ax1.c2p(20, 0.72), LEFT, buff=0.3)
        l_new = kit.label("revised form", size=th.SIZE_LABEL, color=self.colors[1]).next_to(ax1.c2p(20, 0.28), LEFT, buff=0.3)
        top = VGroup(ax1, old, new, m_old, m_new, l_old, l_new)
        edges = np.arange(-13.5, 13.51, 1.0)
        ax2 = kit.axes([-13.5, 13.5, 5], [0, 1, 1], width=8.0, height=1.9, show_y_axis=False,
                       x_numbers=[-10, -5, 0, 5, 10], x_label=r"\text{gap, old minus revised}")
        h = hist(ax2, F_NULL, edges, NULL, 1.0)
        counts, _ = np.histogram(F_NULL, bins=edges)
        tails = tail_bars(ax2, F_NULL, edges, 1.0, counts.max(), abs(F_T))
        obs = kit.vline(ax2, F_T, 1.0, color=th.BAD)
        obs2 = kit.vline(ax2, -F_T, 1.0, color=th.BAD)
        side = VGroup(
            kit.formula(rf"\frac{{{F_K}}}{{{len(F_NULL)}}} = {F_K / len(F_NULL):.3f}", size=th.SIZE_MATH_SMALL),
            kit.label("shuffles at least as extreme", size=th.SIZE_LABEL, color=th.INK_3),
        ).arrange(DOWN, buff=0.2)
        bottom = two_col(VGroup(ax2, h, tails, obs, obs2), side, buff=0.5)
        group = VGroup(top, bottom).arrange(DOWN, buff=0.6)
        self.place(group)
        with self.narrate(
            "Start with a fresh example, so the ideas stand on their own. "
            "Twelve people each timed an expense claim, six on the old form and six on a revised one. "
            f"The old form averaged {OLD_FORM.mean():.1f} minutes and the revised form {NEW_FORM.mean():.1f}, "
            f"a gap of {F_T:.1f}. "
            "If the form made no difference, each time would have been the same whichever form the person saw. "
            "So shuffle the labels: pick any six of the twelve times, call them old, and record the gap. "
            f"There are {len(F_NULL)} ways to choose, and only {F_K} give a gap as large as {F_T:.1f} in either "
            "direction. "
            f"That makes the p-value {F_K} over {len(F_NULL)}, which is {F_K / len(F_NULL):.2f}."
        ) as t:
            self.play(Create(ax1), FadeIn(old), FadeIn(new), FadeIn(l_old), FadeIn(l_new), run_time=1.2)
            t.wait_until("The old form averaged")
            self.play(Create(m_old), Create(m_new), run_time=0.8)
            t.wait_until("So shuffle the labels")
            self.play(Create(ax2), FadeIn(h), run_time=1.5)
            t.wait_until("There are")
            self.play(FadeIn(tails), Create(obs), Create(obs2), run_time=1.0)
            t.wait_until("That makes the p-value")
            self.play(FadeIn(side), run_time=0.8)

    def found_resample(self):
        self.slide("resample-fresh", "Resample with replacement", book_section="s-the-nonparametric-bootstrap")
        ax1 = kit.axes([0, 50, 10], [0, 1, 1], width=7.2, height=1.0, show_y_axis=False,
                       x_numbers=[0, 10, 20, 30, 40, 50], x_label=r"\text{minutes}")
        orig = stack_exact(ax1, FB_X, self.colors[0])
        cap1 = kit.label("nine handling times", size=th.SIZE_LABEL, color=self.colors[0]).next_to(ax1, UP, buff=0.4, aligned_edge=LEFT)
        left = VGroup(ax1, orig, cap1)
        ax_r = kit.axes([0, 50, 10], [0, 1, 1], width=7.2, height=1.0, show_y_axis=False,
                        x_numbers=[0, 10, 20, 30, 40, 50], x_label=r"\text{minutes}")
        res = stack_exact(ax_r, FB_ONE, self.colors[1])
        cap2 = kit.label("one resample: some repeated, some missing", size=th.SIZE_LABEL,
                         color=self.colors[1]).next_to(ax_r, UP, buff=0.55, aligned_edge=LEFT)
        mid = VGroup(ax_r, res, cap2)
        stack = VGroup(left, mid).arrange(DOWN, buff=0.5)
        edges = np.arange(7.5, 46.6, 1.0)
        ax_h = kit.axes([8, 46, 10], [0, 1, 1], width=5.2, height=2.2, show_y_axis=False,
                        x_numbers=[10, 20, 30, 40], x_label=r"\text{median of a resample}")
        hbar = hist(ax_h, FB_MEDS, edges, NULL, 1.0)
        sd_tag = kit.formula(rf"\widehat{{\operatorname{{SE}}}} = {FB_SE:.1f}", size=th.SIZE_MATH_SMALL)
        right = VGroup(VGroup(ax_h, hbar), sd_tag).arrange(DOWN, buff=0.5)
        group = two_col(stack, right, buff=0.8)
        self.place(group)
        with self.narrate(
            "The bootstrap needs even less machinery. "
            f"Nine handling times, in minutes, have a median of {np.median(FB_X):.0f}. "
            "A resample draws nine times from those nine values, with replacement, so some values repeat and "
            "others go missing. "
            "Compute the median of the resample, and then do it again, five thousand times. "
            f"The medians spread out with a standard deviation of {FB_SE:.1f} minutes. "
            "That spread is the bootstrap standard error: the data standing in for the population."
        ) as t:
            self.play(Create(ax1), FadeIn(orig), FadeIn(cap1), run_time=1.0)
            t.wait_until("A resample draws")
            self.play(Create(ax_r), FadeIn(res), FadeIn(cap2), run_time=1.2)
            t.wait_until("Compute the median")
            self.play(Create(ax_h), FadeIn(hbar), run_time=1.5)
            t.wait_until("The medians spread")
            self.play(FadeIn(sd_tag), run_time=0.8)

    def plan(self):
        self.slide("plan", "Six questions for this lecture", book_section="s-what-you-already-know")
        rows = kit.bullets(
            [
                r"How do you run a permutation test on a computer, and what does it really test?",
                r"What does a rank test estimate, and how far can you trust it?",
                r"How do you bootstrap a median, a correlation, a regression, a cluster?",
                r"What does leaving one observation out tell you?",
                r"What breaks when the data are a time series?",
                r"Which tool answers which question?",
            ],
            size=th.SIZE_BODY, width=11.8, marker_color=self.color,
        )
        self.place(rows)
        with self.narrate(
            "Six questions organise the lecture. "
            "First, how do you run a permutation test on a computer, and what does it really test? "
            "Second, what does a rank test estimate, and how far can you trust it? "
            "Third, how do you bootstrap a median, a correlation, a regression, or clustered data? "
            "Fourth, what does leaving one observation out tell you? "
            "Fifth, what breaks when the data form a time series? "
            "Sixth, which tool answers which question? "
            "A worked example at the end uses one dataset four ways."
        ) as t:
            for row, frag in zip(rows, ["First, how", "Second, what", "Third, how", "Fourth, what",
                                        "Fifth, what", "Sixth, which"]):
                t.wait_until(frag)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.6)

    # Permutation tests on a computer -------------------------------------------

    def mc_count(self):
        self.slide("mc-count", "Too many splits to list: draw some",
                   book_section="s-why-the-permutation-p-value-is-exact-including-the-monte-carlo-version")
        unit = TK_T / 10
        edges = np.arange(-17, 18) * unit
        ax = kit.axes([edges[0], edges[-1], 1], [0, 1, 1], width=8.4, height=3.3, show_y_axis=False,
                      x_numbers=[-3, -2, -1, 0, 1, 2, 3], x_label=r"\text{gap in means (hours)}", decimals=0)
        h = hist(ax, TK_NULL, edges, NULL, 1.0)
        counts, _ = np.histogram(TK_NULL, bins=edges)
        tails = tail_bars(ax, TK_NULL, edges, 1.0, counts.max(), TK_T)
        o1, o2 = kit.vline(ax, TK_T, 1.0, color=th.BAD), kit.vline(ax, -TK_T, 1.0, color=th.BAD)
        side = VGroup(
            kit.label(f"{TK_SPLITS:,} possible splits", size=th.SIZE_LABEL, color=th.INK_3),
            kit.formula(r"\hat p = \frac{1 + k}{B + 1}", size=th.SIZE_MATH_SMALL),
            kit.formula(rf"= \frac{{1 + {TK_K}}}{{9999 + 1}} = {TK_P:.4f}", size=th.SIZE_MATH_SMALL),
            kit.label(f"k = {TK_K} of 9999 shuffles as extreme", size=th.SIZE_LABEL, color=th.INK_3),
        ).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        group = two_col(VGroup(ax, h, tails, o1, o2), side, buff=0.6)
        self.place(group)
        with self.narrate(
            "Real datasets are bigger. "
            "Twelve against twelve ticket-resolution times, in hours, can be split in about 2.7 million ways, "
            "far too many to list. "
            "So draw ten thousand shuffles at random instead. "
            f"The observed gap between the two group means is {TK_T:.1f} hours. "
            f"In {TK_K} of 9999 random shuffles, the gap was at least that large, in either direction. "
            f"Count the observed split among the shuffles too, and the p-value estimate is {TK_K + 1} over ten "
            f"thousand, which is {TK_P:.3f}. "
            "This is a Monte Carlo estimate of the exact p-value, and the next slide says why the one is added."
        ) as t:
            self.play(Create(ax), run_time=0.8)
            t.wait_until("So draw ten thousand")
            self.play(FadeIn(h), run_time=1.8)
            t.wait_until("The observed gap")
            self.play(Create(o1), Create(o2), run_time=0.8)
            t.wait_until(f"In {TK_K} of")
            self.play(FadeIn(tails), FadeIn(side[0]), FadeIn(side[3]), run_time=1.0)
            t.wait_until("Count the observed")
            self.play(FadeIn(side[1]), FadeIn(side[2]), run_time=1.0)

    def plus_one(self):
        self.slide("plus-one", "Count the observed split as a draw",
                   book_section="s-why-the-permutation-p-value-is-exact-including-the-monte-carlo-version")
        forms = VGroup(
            kit.formula(r"\tilde p = \frac{k}{B}", size=th.SIZE_MATH_SMALL),
            kit.formula(r"\hat p = \frac{1 + k}{B + 1}", size=th.SIZE_MATH_SMALL),
        ).arrange(DOWN, buff=0.6, aligned_edge=LEFT)
        chart, bars, vals = hbars(
            [("without the 1", PLUS_NO, th.BAD), ("with the 1", PLUS_YES, th.GOOD)],
            width=6.0, top=0.07, decimals=3)
        x5 = bars.get_left()[0] + 6.0 * 0.05 / 0.07
        ref = DashedLine([x5, bars.get_bottom()[1] - 0.2, 0], [x5, bars.get_top()[1] + 0.35, 0],
                         color=th.INK_3, stroke_width=th.STROKE_AXIS)
        ref_l = kit.label("level 0.05", size=th.SIZE_LABEL, color=th.INK_3).next_to(ref, UP, buff=0.1)
        cap = kit.label("share of null data sets with p at most 0.05, B = 100", size=th.SIZE_LABEL, color=th.INK_3)
        right = VGroup(VGroup(chart, ref, ref_l), cap).arrange(DOWN, buff=0.5)
        group = two_col(forms, right, buff=1.0)
        self.place(group)
        with self.narrate(
            "Why add one? "
            "Take the raw fraction, k over B. "
            "Under the null, the observed split is one more draw from the same shuffles, so k can be any whole "
            "number from zero to B with equal chance. "
            "The raw fraction is therefore too eager. "
            f"With a hundred shuffles, it falls at or below 0.05 about {PLUS_NO * 100:.1f} percent of the time "
            "when the null is true. "
            f"Count the observed split as a draw, and the rate drops to {PLUS_YES * 100:.1f} percent. "
            "It also stops a p-value from ever being zero: the smallest possible is one over B plus one."
        ) as t:
            self.play(FadeIn(forms[0]), run_time=0.8)
            t.wait_until("The raw fraction")
            self.play(FadeIn(chart[0][0]), FadeIn(chart[1][0]), FadeIn(chart[2][0]), Create(ref), FadeIn(ref_l),
                      FadeIn(cap), run_time=1.2)
            t.wait_until("Count the observed split")
            self.play(FadeIn(forms[1]), FadeIn(chart[0][1]), FadeIn(chart[1][1]), FadeIn(chart[2][1]), run_time=1.2)

    def mc_noise(self):
        self.slide("mc-noise", "Rerun the test and the p-value moves",
                   book_section="s-why-the-permutation-p-value-is-exact-including-the-monte-carlo-version")
        kw = dict(width=10.0, height=1.5, show_y_axis=False, decimals=2)
        ax_a = kit.axes([0, 0.08, 0.02], [0, 1, 1], x_numbers=[0, 0.02, 0.04, 0.06, 0.08], **kw)
        ax_b = kit.axes([0, 0.08, 0.02], [0, 1, 1], x_numbers=[0, 0.02, 0.04, 0.06, 0.08],
                        x_label=r"\hat p", **kw)
        da = kit.stacked_dots(ax_a, TK_P200, 0.0015, color=self.colors[0], radius=0.07)
        db = kit.stacked_dots(ax_b, TK_P10K, 0.0015, color=self.colors[1], radius=0.07)
        la = kit.label("B = 200", size=th.SIZE_LABEL, color=self.colors[0]).next_to(ax_a.c2p(0, 0.3), LEFT, buff=0.3)
        lb = kit.label("B = 10000", size=th.SIZE_LABEL, color=self.colors[1]).next_to(ax_b.c2p(0, 0.3), LEFT, buff=0.3)
        cut_a = kit.vline(ax_a, 0.05, 1.3, color=th.BAD)
        cut_b = kit.vline(ax_b, 0.05, 1.3, color=th.BAD)
        cut_l = kit.label("0.05", size=th.SIZE_LABEL, color=th.BAD).next_to(ax_a.c2p(0.05, 1.3), UP, buff=0.05)
        p0 = TK_P10K.mean()
        se_a, se_b = np.sqrt(p0 * (1 - p0) / 200), np.sqrt(p0 * (1 - p0) / 10000)
        form = kit.formula(
            rf"\operatorname{{SE}}(\hat p) \approx \sqrt{{\frac{{p(1-p)}}{{B}}}} = {se_a:.3f} \text{{ and }} {se_b:.3f}",
            size=th.SIZE_MATH_SMALL)
        group = VGroup(VGroup(ax_a, da, la, cut_a, cut_l), VGroup(ax_b, db, lb, cut_b), form).arrange(DOWN, buff=0.55)
        self.place(group)
        with self.narrate(
            "The estimate is itself random, so how many shuffles do you need? "
            "The undergraduate lecture reran a bootstrap interval this way, and here the same check meets a "
            "p-value. "
            "Rerun the same test twenty times, with two hundred shuffles each. "
            f"The p-values wander from {TK_P200.min():.3f} to {TK_P200.max():.3f}. "
            "Some reruns are significant at five percent, and some are not. "
            f"With ten thousand shuffles, the twenty reruns sit between {TK_P10K.min():.3f} and "
            f"{TK_P10K.max():.3f}. "
            f"The standard error is the root of p times one minus p, over B, which is {se_a:.3f} at two "
            f"hundred and {se_b:.3f} at ten thousand. "
            "So report the p-value itself, and use more shuffles when it sits near your cut-off."
        ) as t:
            self.play(Create(ax_a), FadeIn(la), run_time=0.6)
            t.wait_until("Rerun the same test")
            self.play(Create(cut_a), FadeIn(cut_l), FadeIn(da), run_time=1.5)
            t.wait_until("With ten thousand")
            self.play(Create(ax_b), FadeIn(lb), Create(cut_b), FadeIn(db), run_time=1.5)
            t.wait_until("The standard error")
            self.play(FadeIn(form), run_time=0.9)

    def pick_statistic(self):
        self.slide("pick-statistic", "The statistic is yours to choose",
                   book_section="s-the-permutation-test-stated-in-general")

        def cell(vals, j):
            s = f"{vals[j]:.2f}"
            return rf"\textbf{{{s}}}" if vals[j] == vals.max() else s

        rows = [
            ["Normal, shift 0.8"] + [cell(POWER["normal"], j) for j in range(3)],
            [r"Heavy tails, $t$ with 2 df, shift 1"] + [cell(POWER["t2"], j) for j in range(3)],
            [r"10\% of values from $N(0, 5^2)$, shift 1"] + [cell(POWER["contam"], j) for j in range(3)],
        ]
        tab = kit.table(rows, header=["Population", "Mean gap", "Median gap", "Rank sum"], align=["l", "c", "c", "c"],
                        size=th.SIZE_SMALL)
        foot = kit.prose(r"\textit{Share of 1200 data sets rejected at the 5\% level; 15 per group, 299 shuffles each.}",
                         size=th.SIZE_LABEL, color=th.INK_3, width=None)
        group = VGroup(tab, foot).arrange(DOWN, buff=0.5)
        self.place(group)
        with self.narrate(
            "A permutation test is a recipe, and the statistic is yours to choose. "
            "Whichever you pick, the test keeps its five percent level, because the shuffles are exact. "
            "What changes is power: the chance of detecting a real difference. "
            "Here are three statistics, with fifteen observations per group. "
            f"With normal data, the difference in means wins, at {POWER['normal'][0]:.2f} against "
            f"{POWER['normal'][1]:.2f} for medians. "
            f"With heavy tails, the median and the rank sum overtake it, at {POWER['t2'][1]:.2f} and "
            f"{POWER['t2'][2]:.2f} against {POWER['t2'][0]:.2f}. "
            f"With ten percent contamination, the rank sum reaches {POWER['contam'][2]:.2f} against "
            f"{POWER['contam'][0]:.2f}. "
            "Choose the statistic before you see the data, to suit the outliers you fear."
        ) as t:
            self.play(FadeIn(VGroup(*tab.cells[0])), FadeIn(tab.rules), run_time=0.9)
            t.wait_until("With normal data")
            self.play(FadeIn(VGroup(*tab.cells[1])), run_time=0.8)
            t.wait_until("With heavy tails")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.8)
            t.wait_until("With ten percent")
            self.play(FadeIn(VGroup(*tab.cells[3])), run_time=0.8)
            t.wait_until("Choose the statistic")
            self.play(FadeIn(foot), run_time=0.8)

    def perm_corr(self):
        self.slide("perm-corr", "Shuffle one variable to test a correlation",
                   book_section="s-the-permutation-test-stated-in-general")
        shuf = CY[kit.rng(2487).permutation(30)]
        kw = dict(width=3.3, height=2.8)
        a1 = kit.axes([-3, 3, 1], [-3, 3, 1], **kw)
        a2 = kit.axes([-3, 3, 1], [-3, 3, 1], **kw)
        s1 = kit.scatter(a1, CX, CY, color=self.colors[0], radius=0.06)
        s2 = kit.scatter(a2, CX, shuf, color=self.colors[1], radius=0.06)
        c1 = kit.label(f"data: r = {C_R:.2f}", size=th.SIZE_LABEL, color=self.colors[0]).next_to(a1, UP, buff=0.3)
        r2 = float(corr_rows(CX, shuf))
        c2 = kit.label(f"y shuffled: r = {r2:.2f}", size=th.SIZE_LABEL, color=self.colors[1]).next_to(a2, UP, buff=0.3)
        unit = C_R / 6
        edges = np.arange(-14, 15) * unit
        ax = kit.axes([edges[0], edges[-1], 0.2], [0, 1, 1], width=5.2, height=2.8, show_y_axis=False,
                      x_numbers=[-0.6, -0.3, 0, 0.3, 0.6], x_label=r"r", decimals=1)
        h = hist(ax, C_NULL, edges, NULL, 1.0)
        counts, _ = np.histogram(C_NULL, bins=edges)
        tails = tail_bars(ax, C_NULL, edges, 1.0, counts.max(), C_R)
        o1, o2 = kit.vline(ax, C_R, 1.0, color=th.BAD), kit.vline(ax, -C_R, 1.0, color=th.BAD)
        cap = kit.label(f"5000 shuffles: p = {C_P:.3f}", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax, UP, buff=0.3)
        group = VGroup(VGroup(a1, s1, c1), VGroup(a2, s2, c2), VGroup(ax, h, tails, o1, o2, cap)).arrange(RIGHT, buff=0.55)
        self.place(group)
        with self.narrate(
            "The same idea tests a correlation. "
            f"Thirty pairs of measurements have a correlation of {C_R:.2f}. "
            "To break any link between x and y, shuffle the y values and leave the x values alone. "
            "The shuffled cloud has no pattern, and its correlation is one draw from the null distribution. "
            f"Five thousand shuffles spread with a standard deviation of {C_NULL_SD:.2f}, close to one over the "
            "root of 29. "
            f"Only about {C_P * 100:.1f} percent of shuffles give a correlation as large as the observed one, in "
            f"either direction, so the p-value is {C_P:.3f}. "
            "The evidence of association is modest."
        ) as t:
            self.play(Create(a1), FadeIn(s1), FadeIn(c1), run_time=1.0)
            t.wait_until("To break any link")
            self.play(Create(a2), FadeIn(s2), FadeIn(c2), run_time=1.2)
            t.wait_until("Five thousand shuffles")
            self.play(Create(ax), FadeIn(h), FadeIn(cap), run_time=1.5)
            t.wait_until("Only about")
            self.play(Create(o1), Create(o2), FadeIn(tails), run_time=1.0)

    def indep_not_zero(self):
        self.slide("indep-not-zero", "Independence is not correlation zero",
                   book_section="s-the-permutation-test-stated-in-general")
        ax = kit.axes([-3, 3, 1], [-4, 4, 2], width=4.4, height=4.0)
        pts = kit.scatter(ax, np.clip(FAN_X, -3, 3), np.clip(FAN_Y, -4, 4), color=self.colors[0], radius=0.06)
        cap = kit.label("y = x times noise: correlation 0", size=th.SIZE_LABEL, color=self.colors[0]).next_to(ax, UP, buff=0.3)
        chart, bars, vals = hbars(
            [("independent data", IND_REJ, th.GOOD),
             ("dependent, plain test", DEP_REJ, th.BAD),
             ("dependent, studentised", DEP_STUD30, th.GOOD)],
            width=5.0, top=0.3, decimals=3)
        x5 = bars.get_left()[0] + 5.0 * 0.05 / 0.3
        ref = DashedLine([x5, bars.get_bottom()[1] - 0.2, 0], [x5, bars.get_top()[1] + 0.35, 0], color=th.INK_3,
                         stroke_width=th.STROKE_AXIS)
        ref_l = kit.label("0.05", size=th.SIZE_LABEL, color=th.INK_3).next_to(ref, UP, buff=0.1)
        cap2 = kit.label("share of runs rejecting at the 5% level, n = 30; studentised is approximate",
                         size=th.SIZE_LABEL, color=th.INK_3)
        right = VGroup(VGroup(chart, ref, ref_l), cap2).arrange(DOWN, buff=0.5)
        group = two_col(VGroup(ax, pts, cap), right, buff=0.8)
        self.place(group)
        with self.narrate(
            "Ask of any permutation test: what exactly is the null hypothesis? "
            "Shuffling y breaks every link between x and y. "
            "So the null this test checks is independence, which is not the same as correlation zero. "
            "Let y equal x times independent noise. "
            "The correlation is exactly zero, yet the spread of y grows with the size of x, so the two are "
            "dependent. "
            f"The plain permutation test rejects {DEP_REJ * 100:.0f} percent of the time at the five percent "
            "level. "
            "It is not malfunctioning: the variables really are dependent, and it has found that. "
            f"For independent data it rejects {IND_REJ * 100:.1f} percent, as it should. "
            "To test correlation zero when dependence is possible, permute a studentised statistic instead. "
            "Add up the products of the centred x and y values, and divide by the square root of the sum of the "
            "squared products. "
            "That is a correlation divided by an estimate of its own standard error. "
            f"The rate falls to {DEP_STUD30 * 100:.1f} percent at thirty pairs. "
            f"At a hundred pairs it is {DEP_STUD100 * 100:.1f} percent. "
            "That is close to five percent, but not exact: the test is only asymptotically valid for correlation "
            "zero, a result of DiCiccio and Romano from 2017."
        ) as t:
            self.play(Create(ax), FadeIn(pts), FadeIn(cap), run_time=1.4)
            t.wait_until("The plain permutation test")
            self.play(Create(ref), FadeIn(ref_l), FadeIn(cap2), FadeIn(chart[0][1]), FadeIn(chart[1][1]),
                      FadeIn(chart[2][1]), run_time=1.2)
            t.wait_until("For independent data")
            self.play(FadeIn(chart[0][0]), FadeIn(chart[1][0]), FadeIn(chart[2][0]), run_time=0.8)
            t.wait_until("To test correlation zero")
            self.play(FadeIn(chart[0][2]), FadeIn(chart[1][2]), FadeIn(chart[2][2]), run_time=1.2)

    def sign_flip(self):
        self.slide("sign-flip", "Paired data: flip signs instead of shuffling",
                   book_section="s-rank-tests")
        axd = kit.axes([-1, 4, 1], [0, 1, 1], width=6.4, height=1.2, show_y_axis=False, x_numbers=[-1, 0, 1, 2, 3, 4],
                       x_label=r"\text{difference}")
        dd = kit.dots_on_axis(axd, SF_D, color=self.colors[0], radius=0.1, y=0.5)
        mean_l = kit.vline(axd, SF_D.mean(), 1.0, color=self.colors[0])
        mean_t = kit.math_label(rf"\bar d = {SF_D.mean():.2f}", color=self.colors[0]).next_to(axd.c2p(SF_D.mean(), 1.0), UP, buff=0.05)
        top = VGroup(axd, dd, mean_l, mean_t)
        unit = SF_D.mean() / 8
        edges = np.arange(-10, 11) * unit
        axh = kit.axes([edges[0], edges[-1], 0.5], [0, 1, 1], width=6.4, height=2.0, show_y_axis=False,
                       x_numbers=[-1, 0, 1], x_label=r"\text{mean after random sign flips}", decimals=0)
        h = hist(axh, SF_NULL, edges, NULL, 1.0)
        counts, _ = np.histogram(SF_NULL, bins=edges)
        tails = tail_bars(axh, SF_NULL, edges, 1.0, counts.max(), SF_D.mean())
        o1, o2 = kit.vline(axh, SF_D.mean(), 1.0, color=th.BAD), kit.vline(axh, -SF_D.mean(), 1.0, color=th.BAD)
        bottom = VGroup(axh, h, tails, o1, o2)
        left = VGroup(top, bottom).arrange(DOWN, buff=0.6)
        side = VGroup(
            kit.formula(rf"\frac{{{SF_K}}}{{{len(SF_NULL)}}} = {SF_K / len(SF_NULL):.3f}", size=th.SIZE_MATH_SMALL),
            kit.label("sign-flip p-value", size=th.SIZE_LABEL, color=th.INK_3),
            kit.label(f"paired t test: {SF_T_P:.3f}", size=th.SIZE_LABEL, color=th.INK_2),
            kit.label(f"signed-rank test: {SF_W_P:.3f}", size=th.SIZE_LABEL, color=th.INK_2),
        ).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        group = two_col(left, side, buff=0.8)
        self.place(group)
        with self.narrate(
            "Paired data have no groups to shuffle, so flip signs instead. "
            "The undergraduate signed-rank slide ranked the differences first, and here they stay as they are. "
            f"Ten before-and-after differences have a mean of {SF_D.mean():.2f}. "
            "Under the null, each difference is as likely to be positive as negative, with the same size. "
            "So flip each sign with a fair coin and recompute the mean. "
            f"There are 2 to the 10, or {len(SF_NULL)}, ways to do it, and {SF_K} of them give a mean as far "
            f"from zero as {SF_D.mean():.2f}. "
            f"The p-value is {SF_K} over {len(SF_NULL)}, which is {SF_K / len(SF_NULL):.3f}. "
            f"The paired t test gives {SF_T_P:.3f}, and the signed-rank test {SF_W_P:.3f}. "
            "The test is exact when the differences are symmetric about zero under the null, and it keeps "
            "the original units, which ranks throw away."
        ) as t:
            self.play(Create(axd), FadeIn(dd), Create(mean_l), FadeIn(mean_t), run_time=1.2)
            t.wait_until("So flip each sign")
            self.play(Create(axh), FadeIn(h), run_time=1.5)
            t.wait_until("There are 2 to the 10")
            self.play(FadeIn(tails), Create(o1), Create(o2), run_time=1.0)
            t.wait_until("The p-value is")
            self.play(FadeIn(side[0]), FadeIn(side[1]), run_time=0.8)
            t.wait_until("The paired t test")
            self.play(FadeIn(side[2]), FadeIn(side[3]), run_time=0.8)

    # What a rank test tests ----------------------------------------------------

    def pairs_grid(self):
        self.slide("pairs-grid", "A rank-sum test is a grid of small contests", book_section="s-rank-tests")
        a = np.sort(SV_NEW)
        b = np.sort(SV_OLD)
        cw, ch = 0.62, 0.5
        cells = VGroup()
        shaded = VGroup()
        for i, av in enumerate(a):
            for j, bv in enumerate(b):
                sq = Rectangle(width=cw, height=ch, stroke_color=th.RULE_STRONG, stroke_width=1.5,
                               fill_color=th.CANVAS, fill_opacity=1)
                sq.move_to([j * cw, -i * ch, 0])
                cells.add(sq)
                if av > bv:
                    shaded.add(sq)
        cols = VGroup(*[kit.label(f"{v:.0f}", size=th.SIZE_LABEL - 4, color=self.colors[1]).move_to([j * cw, 0.45, 0])
                        for j, v in enumerate(b)])
        rows = VGroup(*[kit.label(f"{v:.0f}", size=th.SIZE_LABEL - 4, color=self.colors[0]).move_to([-0.62, -i * ch, 0])
                        for i, v in enumerate(a)])
        ctitle = kit.label("current server", size=th.SIZE_LABEL, color=self.colors[1]).move_to([3.5 * cw, 0.95, 0])
        rtitle = kit.label("upgraded", size=th.SIZE_LABEL, color=self.colors[0]).rotate(PI / 2).move_to([-1.3, -3.5 * ch, 0])
        grid = VGroup(cells, cols, rows, ctitle, rtitle)
        side = VGroup(
            kit.formula(rf"U = {SV_U}", size=th.SIZE_MATH_SMALL),
            kit.formula(rf"\frac{{{SV_U}}}{{64}} = {SV_U / 64:.2f}", size=th.SIZE_MATH_SMALL),
            kit.prose(r"estimates $P(X > Y)$, the chance an upgraded value beats a current one",
                      size=th.SIZE_SMALL, width=5.2),
            kit.label(f"exact rank-sum p = {SV_P:.3f}", size=th.SIZE_LABEL, color=th.INK_3),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = two_col(grid, side, buff=0.9)
        self.place(group)
        with self.narrate(
            "The rank-sum test has a plain meaning, and a picture shows it. "
            "Take eight throughput readings, in requests per second, from the current server, and eight from "
            "an upgraded one. "
            "Line them up as a grid, so each cell is a small contest between one upgraded reading and one "
            "current reading. "
            "Shade the cell when the upgraded reading is larger. "
            f"{SV_U} of the 64 cells are shaded. "
            f"That count is the Mann-Whitney statistic, and {SV_U} over 64, or {SV_U / 64:.2f}, estimates the "
            "chance that a random upgraded reading beats a random current one. "
            "The test asks whether that chance is one half. "
            f"The exact p-value is {SV_P:.3f}."
        ) as t:
            self.play(FadeIn(cells), FadeIn(cols), FadeIn(rows), FadeIn(ctitle), FadeIn(rtitle), run_time=1.5)
            t.wait_until("Shade the cell")
            self.play(LaggedStart(*[sq.animate.set_fill(self.color, opacity=0.55) for sq in shaded], lag_ratio=0.03),
                      run_time=2.5)
            t.wait_until("That count is")
            self.play(FadeIn(side[0]), FadeIn(side[1]), FadeIn(side[2]), run_time=1.0)
            t.wait_until("The exact p-value")
            self.play(FadeIn(side[3]), run_time=0.8)

    def same_mean(self):
        self.slide("same-mean", "Same mean, different story",
                   book_section="s-what-a-rank-test-detects-and-where-it-parts-from-the-t-test")
        ax = kit.axes([0, 3, 1], [0, 4.2, 1], width=6.2, height=3.2, show_y_axis=False, x_numbers=[0, 1, 2, 3],
                      x_label="x")
        exp_d = kit.density(ax, lambda v: stats.expon.pdf(v), x_range=[0, 3], color=self.colors[0])
        nor_d = kit.density(ax, lambda v: stats.norm.pdf(v, 1, 0.1), x_range=[0.5, 1.5], color=self.colors[1])
        mean_l = kit.vline(ax, 1.0, 4.2, color=th.INK_3)
        mean_t = kit.label("both means are 1", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax.c2p(1.0, 4.2), RIGHT, buff=0.15)
        leg = kit.legend([(r"\text{exponential, mean 1}", self.colors[0]), (r"\text{normal, mean 1, SD 0.1}", self.colors[1])])
        leg.next_to(ax.c2p(1.8, 3.0), RIGHT, buff=0)
        chart, bars, vals = hbars([("rank-sum", EXP_RANK, th.BAD), ("Welch", EXP_WELCH, th.GOOD)],
                                  width=4.4, top=0.6, decimals=3)
        x5 = bars.get_left()[0] + 4.4 * 0.05 / 0.6
        ref = DashedLine([x5, bars.get_bottom()[1] - 0.2, 0], [x5, bars.get_top()[1] + 0.35, 0], color=th.INK_3,
                         stroke_width=th.STROKE_AXIS)
        ref_l = kit.label("0.05", size=th.SIZE_LABEL, color=th.INK_3).next_to(ref, UP, buff=0.1)
        cap = kit.label("share of 4000 runs rejecting, 40 per group", size=th.SIZE_LABEL, color=th.INK_3)
        pxy = kit.prose(rf"$P(X > Y) = {P_XY:.2f}$", size=th.SIZE_BODY, width=None)
        right = VGroup(pxy, VGroup(chart, ref, ref_l), cap).arrange(DOWN, buff=0.45)
        group = two_col(VGroup(ax, exp_d, nor_d, mean_l, mean_t, leg), right, buff=0.7)
        self.place(group)
        with self.narrate(
            "Here is what a rank test is not: a test of equal means. "
            "Take two populations that share a mean of 1. "
            "One is exponential, with a long right tail and most of its values below the mean. "
            "The other is a narrow normal curve centred on 1. "
            f"A random exponential value is larger than a random normal one with probability {P_XY:.2f}, not "
            "one half. "
            f"With forty observations per group, the rank-sum test rejects {EXP_RANK * 100:.0f} percent of the "
            "time. "
            f"Welch's test for equal means rejects {EXP_WELCH * 100:.0f} percent, near its level. "
            "Both tests are behaving correctly, and they answer different questions. "
            "A significant rank-sum result says one group tends to be larger, not that the means differ."
        ) as t:
            self.play(Create(ax), FadeIn(exp_d), run_time=1.2)
            t.wait_until("The other is a narrow")
            self.play(FadeIn(nor_d), Create(mean_l), FadeIn(mean_t), FadeIn(leg), run_time=1.2)
            t.wait_until("A random exponential value")
            self.play(FadeIn(pxy), run_time=0.8)
            t.wait_until("With forty observations")
            self.play(Create(ref), FadeIn(ref_l), FadeIn(cap), FadeIn(chart[0][0]), FadeIn(chart[1][0]),
                      FadeIn(chart[2][0]), run_time=1.0)
            t.wait_until("Welch's test")
            self.play(FadeIn(chart[0][1]), FadeIn(chart[1][1]), FadeIn(chart[2][1]), run_time=0.8)

    def auc(self):
        self.slide("auc", "The same number is the area under the ROC curve", book_section="s-rank-tests")
        ax1 = kit.axes([-3.5, 4.5, 1], [0, 0.5, 1], width=5.0, height=2.6, show_y_axis=False,
                       x_numbers=[-2, 0, 2, 4], x_label=r"\text{score}")
        neg = kit.density(ax1, lambda v: stats.norm.pdf(v, 0, 1), x_range=[-3.5, 4.5], color=self.colors[1])
        pos = kit.density(ax1, lambda v: stats.norm.pdf(v, 1, 1), x_range=[-3.5, 4.5], color=self.colors[0])
        c1 = kit.legend([(r"\text{positives}", self.colors[0]), (r"\text{negatives}", self.colors[1])])
        c1.move_to(ax1.c2p(3.2, 0.40))
        ax2 = kit.axes([0, 1, 0.5], [0, 1, 0.5], width=3.4, height=3.4, x_numbers=[0, 0.5, 1], y_numbers=[0, 0.5, 1],
                       decimals=1, x_label=r"\text{false positive rate}", y_label=r"\text{true positive rate}")
        roc = ax2.plot(lambda x: float(stats.norm.cdf(1 + stats.norm.ppf(np.clip(x, 1e-9, 1 - 1e-9)))),
                       x_range=[0.0005, 0.9995, 0.001], color=self.colors[0], stroke_width=th.STROKE_CURVE)
        area = ax2.get_area(roc, x_range=[0.0005, 0.9995], color=self.colors[0], opacity=0.18)
        area.set_stroke(width=0)
        diag = DashedLine(ax2.c2p(0, 0), ax2.c2p(1, 1), color=th.INK_4, stroke_width=th.STROKE_HAIRLINE)
        auc_t = kit.label(f"area = {AUC_TRUE:.2f}", size=th.SIZE_LABEL, color=self.colors[0]).move_to(ax2.c2p(0.62, 0.3))
        left = VGroup(ax1, neg, pos, c1)
        right = VGroup(ax2, area, roc, diag, auc_t)
        form = kit.formula(r"\mathrm{AUC} = \frac{U}{n_1 n_2}", size=th.SIZE_MATH_SMALL)
        samp = kit.label(f"100 cases each: {AUC_SAMPLE:.2f}", size=th.SIZE_LABEL, color=th.INK_3)
        col = VGroup(right, form, samp).arrange(DOWN, buff=0.35)
        group = two_col(left, col, buff=0.9)
        self.place(group)
        text = (
            "The same number has a second name. "
            "A classifier gives each case a score, and the positives tend to score higher than the negatives. "
            "Pick one positive and one negative at random. "
            "The chance that the positive scores higher is the area under the ROC curve, the AUC. "
            "It is the Mann-Whitney count divided by the number of pairs. "
            f"For normal scores one standard deviation apart, the true area is {AUC_TRUE:.2f}. "
            f"A hundred cases of each kind gave a sample value of {AUC_SAMPLE:.2f}. "
            "So an AUC is a rank statistic, and its tests and its standard error come from this chapter."
        )
        with self.narrate(text, say=sp(text, ROC="R O C", AUC="A U C")) as t:
            self.play(Create(ax1), FadeIn(neg), FadeIn(pos), FadeIn(c1), run_time=1.5)
            t.wait_until("Pick one positive")
            self.play(Create(ax2), run_time=0.8)
            t.wait_until("The chance that the positive")
            self.play(Create(roc), FadeIn(area), Create(diag), run_time=1.5)
            t.wait_until("It is the Mann-Whitney")
            self.play(FadeIn(form), run_time=0.8)
            t.wait_until("For normal scores")
            self.play(FadeIn(auc_t), run_time=0.6)
            t.wait_until("A hundred cases")
            self.play(FadeIn(samp), run_time=0.6)

    def hl_shift(self):
        self.slide("hl-shift", "The estimate that goes with the test",
                   book_section="s-what-a-rank-test-detects-and-where-it-parts-from-the-t-test")
        ax1 = kit.axes([90, 200, 20], [0, 1, 1], width=8.4, height=1.3, show_y_axis=False,
                       x_numbers=[100, 120, 140, 160, 180], x_label=r"\text{requests per second}")
        dn = kit.dots_on_axis(ax1, SV_NEW, color=self.colors[0], radius=0.1, y=0.7)
        do = kit.dots_on_axis(ax1, SV_OLD, color=self.colors[1], radius=0.1, y=0.3)
        ln = kit.label("upgraded", size=th.SIZE_LABEL, color=self.colors[0]).next_to(ax1.c2p(90, 0.7), LEFT, buff=0.3)
        lo = kit.label("current", size=th.SIZE_LABEL, color=self.colors[1]).next_to(ax1.c2p(90, 0.3), LEFT, buff=0.3)
        top = VGroup(ax1, dn, do, ln, lo)
        ax2 = kit.axes([-40, 100, 20], [0, 1, 1], width=8.4, height=1.6, show_y_axis=False,
                       x_numbers=[-40, -20, 0, 20, 40, 60, 80, 100], x_label=r"\text{all 64 differences}")
        diffs = kit.stacked_dots(ax2, SV_D.ravel(), 5, color=NULL, radius=0.06)
        hl = kit.vline(ax2, SV_HL, 1.6, color=th.GOOD, stroke=3)
        hl_t = kit.math_label(rf"\text{{median }} {SV_HL:.1f}", color=th.GOOD).next_to(ax2.c2p(SV_HL, 1.6), UP, buff=0.05)
        mean_l = kit.vline(ax2, SV_MEAN_GAP, 1.3, color=th.INK_4)
        mean_t = kit.math_label(rf"\text{{mean }} {SV_MEAN_GAP:.1f}", color=th.INK_3).next_to(ax2.c2p(SV_MEAN_GAP, 1.3), RIGHT, buff=0.1)
        bottom = VGroup(ax2, diffs, hl, hl_t, mean_l, mean_t)
        left = VGroup(top, bottom).arrange(DOWN, buff=0.7)
        tab = kit.table([["Mean gap", f"{SV_MEAN_GAP:.1f}", f"{SV_BIG_MEAN_GAP:.1f}"],
                         ["Hodges-Lehmann", f"{SV_HL:.1f}", f"{SV_BIG_HL:.1f}"]],
                        header=["", "as measured", "189 read as 1890"], align=["l", "c", "c"], size=th.SIZE_LABEL + 2)
        group = VGroup(left, tab).arrange(DOWN, buff=0.6)
        self.place(group)
        with self.narrate(
            "The rank-sum test comes with its own estimate of the shift. "
            "Take all 64 differences between an upgraded reading and a current reading. "
            f"Their median, {SV_HL:.1f} requests per second, is the Hodges-Lehmann estimate. "
            f"The difference of means is similar here, at {SV_MEAN_GAP:.1f}. "
            "Suppose a miscounted reading turns 189 into 1890. "
            f"The difference of means leaps to {SV_BIG_MEAN_GAP:.1f}, but the Hodges-Lehmann estimate stays at "
            f"{SV_BIG_HL:.1f}. "
            "Like the rank test it comes from, it barely notices one wild value, which is the undergraduate "
            "outlier slide again, applied to an estimate."
        ) as t:
            self.play(Create(ax1), FadeIn(dn), FadeIn(do), FadeIn(ln), FadeIn(lo), run_time=1.2)
            t.wait_until("Take all 64")
            self.play(Create(ax2), FadeIn(diffs), run_time=1.5)
            t.wait_until("Their median")
            self.play(Create(hl), FadeIn(hl_t), run_time=0.8)
            t.wait_until("The difference of means is similar")
            self.play(Create(mean_l), FadeIn(mean_t), run_time=0.8)
            t.wait_until("Suppose a miscounted")
            self.play(FadeIn(tab), run_time=1.5)

    def hl_interval(self):
        self.slide("hl-interval", "An interval from the same differences",
                   book_section="s-what-a-rank-test-detects-and-where-it-parts-from-the-t-test")
        ax = kit.axes([-40, 100, 20], [0, 1, 1], width=10.5, height=2.6, show_y_axis=False,
                      x_numbers=[-40, -20, 0, 20, 40, 60, 80, 100], x_label=r"\text{difference, requests per second}")
        dots = kit.stacked_dots(ax, SV_SORTED, 5, color=NULL, radius=0.08)
        trimmed = VGroup(*[dots[i] for i in list(range(HL_K)) + list(range(63 - HL_K + 1, 64))])
        kept = VGroup(*[dots[i] for i in range(HL_K, 64 - HL_K)])
        lo_l = kit.vline(ax, HL_LO, 1.2, color=th.GOOD, stroke=3)
        hi_l = kit.vline(ax, HL_HI, 1.2, color=th.GOOD, stroke=3)
        span = Line(ax.c2p(HL_LO, 1.2), ax.c2p(HL_HI, 1.2), color=th.GOOD, stroke_width=4)
        span_t = kit.label(f"95% interval: {HL_LO:.1f} to {HL_HI:.1f}", size=th.SIZE_LABEL, color=th.GOOD).next_to(span, UP, buff=0.12)
        note = kit.prose(rf"Trim the {HL_K} smallest and the {HL_K} largest of the 64 differences.",
                         size=th.SIZE_SMALL, color=th.INK_2, width=None)
        group = VGroup(VGroup(ax, dots, lo_l, hi_l, span, span_t), note).arrange(DOWN, buff=0.7)
        self.place(group)
        with self.narrate(
            "The same differences give an interval. "
            "Sort the 64 of them. "
            "The exact null distribution of the rank-sum count says how many to trim from each end: for eight "
            f"against eight, it is {HL_K}. "
            f"Drop the {HL_K} smallest and the {HL_K} largest. "
            f"The interval runs from the 14th smallest, {HL_LO:.1f}, to the 14th largest, {HL_HI:.1f}. "
            f"In 20000 simulated experiments with a true shift of 0.7 standard deviations, such an interval "
            f"covered the truth {HL_COVER * 100:.0f} percent of the time. "
            "It needs no normality, and it stays in the original units."
        ) as t:
            self.play(Create(ax), FadeIn(kept), FadeIn(trimmed), run_time=1.5)
            t.wait_until("Drop the")
            self.play(trimmed.animate.set_color(th.BAD), FadeIn(note), run_time=1.0)
            t.wait_until("The interval runs")
            self.play(Create(lo_l), Create(hi_l), Create(span), FadeIn(span_t), run_time=1.2)

    def ties(self):
        self.slide("ties", "Ties share the rank",
                   book_section="s-the-null-distributions-of-the-rank-statistics-derived")
        ax = kit.axes([0.5, 5.5, 1], [0, 10, 5], width=5.2, height=3.0, show_y_axis=False, x_numbers=[1, 2, 3, 4, 5],
                      x_label=r"\text{rating}")
        bars_a, bars_b = VGroup(), VGroup()
        for r in range(5):
            for grp, cnt, off, col in ((bars_a, TIE_COUNT_A, -0.4, self.colors[0]), (bars_b, TIE_COUNT_B, 0.0, self.colors[1])):
                h = cnt[r]
                if h:
                    p0, p1 = ax.c2p(r + 1 + off, 0), ax.c2p(r + 1 + off + 0.4, h)
                    rect = Rectangle(width=p1[0] - p0[0], height=p1[1] - p0[1], fill_color=col, fill_opacity=0.5,
                                     stroke_color=col, stroke_width=1.5)
                    rect.move_to([(p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, 0])
                    grp.add(rect)
        leg = kit.legend([(r"\text{design A}", self.colors[0]), (r"\text{design B}", self.colors[1])])
        leg.next_to(ax.c2p(0.5, 10), DOWN, buff=0.2, aligned_edge=LEFT)
        left = VGroup(ax, bars_a, bars_b, leg)
        tab = kit.table(
            [["No tie correction", f"{TIE_V0:.0f}", f"{TIE_Z0:.2f}", f"{TIE_P0:.4f}"],
             ["Tie-corrected", f"{TIE_V1:.0f}", f"{TIE_Z1:.2f}", f"{TIE_P1:.4f}"],
             ["Permutation, midranks", "", "", f"{TIE_PP:.4f}"]],
            header=["", "Variance", "z", "p"], align=["l", "c", "c", "c"], size=th.SIZE_LABEL + 2, col_gap=0.45)
        group = two_col(left, tab, buff=0.7)
        self.place(group)
        with self.narrate(
            "Ratings on a one-to-five scale produce many ties. "
            "Twenty customers rated each of two designs. "
            "Tied values share the average of the ranks they span. "
            f"The first design's rank sum is {TIE_W:.1f}, against an expected {TIE_EW:.0f}. "
            "The usual variance formula assumes no ties. "
            "Ties make the ranks less spread out, so the correct variance is smaller, "
            f"{TIE_V1:.0f} instead of {TIE_V0:.0f}. "
            f"That lifts z from {TIE_Z0:.2f} to {TIE_Z1:.2f}, and moves the p-value from {TIE_P0:.4f} to "
            f"{TIE_P1:.4f}. "
            f"A permutation test on the midranks gives {TIE_PP:.4f}. "
            "Ignoring ties is safe but wastes power, so use a package that applies the correction."
        ) as t:
            self.play(Create(ax), FadeIn(bars_a), FadeIn(bars_b), FadeIn(leg), run_time=1.5)
            t.wait_until("The first design's")
            self.play(FadeIn(VGroup(*tab.cells[0])), FadeIn(tab.rules), run_time=0.8)
            t.wait_until("The usual variance")
            self.play(FadeIn(VGroup(*tab.cells[1])), run_time=0.8)
            t.wait_until("That lifts z")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.8)
            t.wait_until("A permutation test on")
            self.play(FadeIn(VGroup(*tab.cells[3])), run_time=0.8)

    def spearman(self):
        self.slide("spearman", "Spearman: Pearson's r on the ranks", book_section="s-rank-tests")
        a1 = kit.axes([0, 16, 5], [0, 110, 50], width=4.8, height=3.4, x_label="x", y_label="y")
        pts = kit.scatter(a1, SP_X, SP_Y, color=self.colors[0], radius=0.07)
        c1 = kit.label(f"raw values: r = {SP_PEARSON:.2f}", size=th.SIZE_LABEL, color=self.colors[0]).next_to(a1, DOWN, buff=0.55)
        a2 = kit.axes([0, 16, 5], [0, 16, 5], width=4.8, height=3.4, x_label=r"\text{rank of } x", y_label=r"\text{rank of } y")
        ry = stats.rankdata(SP_Y)
        rpts = kit.scatter(a2, stats.rankdata(SP_X), ry, color=self.colors[1], radius=0.07)
        c2 = kit.label(f"ranks: {SP_SPEARMAN:.2f}", size=th.SIZE_LABEL, color=self.colors[1]).next_to(a2, DOWN, buff=0.55)
        arrow = Arrow(LEFT * 0.5, RIGHT * 0.5, color=th.INK_3, buff=0, stroke_width=4)
        group = VGroup(VGroup(a1, pts, c1), arrow, VGroup(a2, rpts, c2)).arrange(RIGHT, buff=0.5)
        self.place(group)
        with self.narrate(
            "Ranks also give a correlation. "
            "Fifteen values of x rise steadily, and y grows roughly exponentially, with noise. "
            f"Pearson's correlation measures straight-line fit, and reads {SP_PEARSON:.2f}. "
            "Replace each variable by its ranks, and the cloud straightens. "
            f"Pearson's correlation of the ranks is Spearman's, and it reads {SP_SPEARMAN:.2f}. "
            "It measures how well one variable is a rising function of the other, whatever the curve. "
            "Its permutation test is the correlation test from before, applied to ranks, and it is exact for "
            "independence."
        ) as t:
            self.play(Create(a1), FadeIn(pts), FadeIn(c1), run_time=1.5)
            t.wait_until("Replace each variable")
            self.play(Create(a2), FadeIn(arrow), run_time=0.8)
            self.play(ReplacementTransform(pts.copy(), rpts), run_time=1.5)
            t.wait_until("Pearson's correlation of the ranks")
            self.play(FadeIn(c2), run_time=0.8)

    # Bootstrapping awkward statistics ------------------------------------------

    def median_lumpy(self):
        self.slide("median-lumpy", "A bootstrap median is a comb",
                   book_section="s-the-bootstrap-where-you-can-check-it-by-hand")
        e1 = np.arange(5.5, 76.5, 1.0)
        a1 = kit.axes([5.5, 75.5, 10], [0, 1, 1], width=5.8, height=2.6, show_y_axis=False,
                      x_numbers=[10, 20, 30, 40, 50, 60, 70], x_label=r"\text{seconds}")
        h1 = hist(a1, MD_BOOT, e1, self.colors[0], 1.0)
        dots = kit.dots_on_axis(a1, MD_X, color=th.INK, radius=0.05, y=-0.0)
        c1 = kit.label(f"plain: {len(np.unique(MD_BOOT))} distinct values, SE {MD_SE:.1f}", size=th.SIZE_LABEL,
                       color=self.colors[0]).next_to(a1, UP, buff=0.3)
        e2 = np.arange(0.0, 76.0, 2.0)
        a2 = kit.axes([0, 76, 10], [0, 1, 1], width=5.8, height=2.6, show_y_axis=False,
                      x_numbers=[10, 20, 30, 40, 50, 60, 70], x_label=r"\text{seconds}")
        h2 = hist(a2, MD_SMOOTH, e2, self.colors[1], 1.0)
        c2 = kit.label(f"smoothed: SE {MD_SE_SMOOTH:.1f}", size=th.SIZE_LABEL, color=self.colors[1]).next_to(a2, UP, buff=0.3)
        group = VGroup(VGroup(a1, h1, dots, c1), VGroup(a2, h2, c2)).arrange(RIGHT, buff=0.7)
        self.place(group)
        text = (
            "Next, awkward statistics. "
            f"Fifteen processing times, in seconds, have a median of {MD_MED:.0f}. "
            "Resample them ten thousand times and take the median each time. "
            "A sample of odd size has a median that is always one of its own values, so the bootstrap medians take "
            f"only {len(np.unique(MD_BOOT))} distinct values, and the histogram is a comb. "
            f"The standard error from this comb is {MD_SE:.1f} seconds. "
            f"The smoothed bootstrap adds a little normal noise, with standard deviation {MD_H:.1f}, to each "
            "resampled value. "
            f"The histogram becomes a continuous curve, and the standard error is {MD_SE_SMOOTH:.1f}. "
            "Smoothing repairs the shape of the distribution. Whether it repairs the accuracy is the next question."
        )
        with self.narrate(text) as t:
            self.play(Create(a1), FadeIn(dots), run_time=1.0)
            t.wait_until("Resample them")
            self.play(FadeIn(h1), run_time=1.5)
            t.wait_until("The standard error from this comb")
            self.play(FadeIn(c1), run_time=0.8)
            t.wait_until("The smoothed bootstrap")
            self.play(Create(a2), run_time=0.8)
            t.wait_until("The histogram becomes")
            self.play(FadeIn(h2), FadeIn(c2), run_time=1.5)

    def median_noisy(self):
        self.slide("median-noisy", "A bootstrap standard error has its own error",
                   book_section="s-how-many-resamples")
        edges = np.arange(0.0, 18.0, 1.0)
        kw = dict(width=9.0, height=1.7, show_y_axis=False)
        a1 = kit.axes([0, 17, 5], [0, 1, 1], x_numbers=[0, 5, 10, 15], **kw)
        a2 = kit.axes([0, 17, 5], [0, 1, 1], x_numbers=[0, 5, 10, 15], x_label=r"\text{bootstrap SE of the median}", **kw)
        h1 = hist(a1, MD_MANY, edges, self.colors[0], 1.0)
        h2 = hist(a2, MD_MANY_SM, edges, self.colors[1], 1.0)
        t1 = kit.vline(a1, MD_TRUE, 1.25, color=th.BAD, stroke=3)
        t2 = kit.vline(a2, MD_TRUE, 1.25, color=th.BAD, stroke=3)
        tl = kit.label(f"true SE {MD_TRUE:.1f}", size=th.SIZE_LABEL, color=th.BAD).next_to(a1.c2p(MD_TRUE, 1.25), RIGHT, buff=0.1)
        l1 = kit.label("plain", size=th.SIZE_LABEL, color=self.colors[0]).next_to(a1.c2p(17, 0.5), LEFT, buff=0.3)
        l2 = kit.label("smoothed", size=th.SIZE_LABEL, color=self.colors[1]).next_to(a2.c2p(17, 0.5), LEFT, buff=0.3)
        foot = kit.prose(
            rf"\textit{{300 samples of 15 from one skewed population: plain mean {MD_MANY.mean():.1f}, "
            rf"SD {MD_MANY.std():.1f}; smoothed mean {MD_MANY_SM.mean():.1f}, SD {MD_MANY_SM.std():.1f}.}}",
            size=th.SIZE_LABEL, color=th.INK_3, width=None)
        group = VGroup(VGroup(a1, h1, t1, tl, l1), VGroup(a2, h2, t2, l2), foot).arrange(DOWN, buff=0.55)
        self.place(group)
        cv = MD_MANY.std() / MD_TRUE * 100
        with self.narrate(
            "The bootstrap standard error of a median is itself uncertain. "
            "Here are 300 samples of 15 from one skewed population, with the bootstrap standard error of the "
            "median computed for each. "
            f"The true standard error is {MD_TRUE:.1f}. "
            f"The plain bootstrap values average {MD_MANY.mean():.1f}, but they range from {MD_MANY.min():.1f} to "
            f"{MD_MANY.max():.1f}. "
            f"Their standard deviation is {MD_MANY.std():.1f}, about {cv:.0f} percent of the true value. "
            f"Smoothing changes the picture little: the average is {MD_MANY_SM.mean():.1f} and the spread "
            f"{MD_MANY_SM.std():.1f}. "
            "With 15 observations, the data cannot pin a median's standard error down. "
            "Treat a bootstrap standard error as an estimate with its own error bar, and do not quote a third "
            "digit."
        ) as t:
            self.play(Create(a1), FadeIn(l1), run_time=0.8)
            t.wait_until("The true standard error")
            self.play(Create(t1), FadeIn(tl), run_time=0.8)
            t.wait_until("The plain bootstrap values")
            self.play(FadeIn(h1), run_time=1.5)
            t.wait_until("Smoothing changes")
            self.play(Create(a2), FadeIn(l2), Create(t2), FadeIn(h2), run_time=1.5)
            t.wait_until("With 15 observations")
            self.play(FadeIn(foot), run_time=0.8)

    def corr_boot(self):
        self.slide("corr-boot", "Bootstrap a correlation by resampling pairs",
                   book_section="s-the-nonparametric-bootstrap")
        edges = np.arange(0.40, 1.0001, 0.02)
        ax = kit.axes([0.4, 1.0, 0.1], [0, 1, 1], width=8.0, height=3.2, show_y_axis=False,
                      x_numbers=[0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0], x_label=r"r^*", decimals=1)
        h = hist(ax, BC_BOOT, edges, NULL, 1.0)
        lo = kit.vline(ax, BC_LO, 1.0, color=th.GOOD, stroke=3)
        hi = kit.vline(ax, BC_HI, 1.0, color=th.GOOD, stroke=3)
        obs = kit.vline(ax, BC_R, 1.0, color=self.colors[0], stroke=3)
        side = VGroup(
            kit.label(f"observed r = {BC_R:.2f}", size=th.SIZE_LABEL, color=self.colors[0]),
            kit.label(f"percentile interval {BC_LO:.2f} to {BC_HI:.2f}", size=th.SIZE_LABEL, color=th.GOOD),
            kit.label(f"Fisher z interval {BC_F_LO:.2f} to {BC_F_HI:.2f}", size=th.SIZE_LABEL, color=th.INK_3),
            kit.label(f"skewness of r*: {BC_SKEW:.2f}", size=th.SIZE_LABEL, color=th.INK_3),
        ).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        group = two_col(VGroup(ax, h, lo, hi, obs), side, buff=0.7)
        self.place(group)
        with self.narrate(
            "A correlation has no simple formula for its standard error, but the bootstrap handles it. "
            f"Twenty pairs have a correlation of {BC_R:.2f}. "
            "Resample whole pairs, keeping each x with its own y, and recompute r ten thousand times. "
            "The distribution is lopsided: it piles up against the ceiling of one, with a long tail to the left, "
            f"and its skewness is minus {abs(BC_SKEW):.2f}. "
            f"The percentile interval is {BC_LO:.2f} to {BC_HI:.2f}, and it respects that shape. "
            f"For comparison, Fisher's z interval, which assumes a bivariate normal, runs from {BC_F_LO:.2f} to "
            f"{BC_F_HI:.2f}. "
            "At twenty pairs the bootstrap lower limit is a little optimistic, which is the usual small-sample "
            "cost: percentile intervals tend to be too narrow."
        ) as t:
            self.play(Create(ax), Create(obs), FadeIn(side[0]), run_time=1.2)
            t.wait_until("Resample whole pairs")
            self.play(FadeIn(h), run_time=1.8)
            t.wait_until("The distribution is lopsided")
            self.play(FadeIn(side[3]), run_time=0.8)
            t.wait_until("The percentile interval")
            self.play(Create(lo), Create(hi), FadeIn(side[1]), run_time=1.0)
            t.wait_until("For comparison")
            self.play(FadeIn(side[2]), run_time=0.8)

    def fan_scatter(self):
        self.slide("fan-scatter", "Two ways to bootstrap a regression",
                   book_section="s-the-nonparametric-bootstrap")
        ax = kit.axes([0, 10, 2], [-6, 12, 6], width=6.0, height=4.2, x_label="x", y_label="y")
        pts = kit.scatter(ax, RG_X, RG_Y, color=self.colors[0], radius=0.06)
        line = ax.plot(lambda v: RG_B[0] + RG_B[1] * v, x_range=[0.5, 9.8], color=th.ORANGE, stroke_width=3)
        slope = kit.label(f"fitted slope {RG_B[1]:.2f}", size=th.SIZE_LABEL, color=th.ORANGE).next_to(ax.c2p(10, 7), UP, buff=0.2).shift(LEFT * 0.8)
        left = VGroup(ax, pts, line, slope)
        c1 = kit.callout("definition", r"Resample whole points: each $x$ keeps its own $y$.", self.tier,
                         title="Pairs bootstrap", width=5.6, size=th.SIZE_SMALL)
        c2 = kit.callout("note", r"Keep every $x$. Build $y^* = \hat y + e^*$, with $e^*$ drawn from all the residuals.",
                         self.tier, title="Residual bootstrap", width=5.6, size=th.SIZE_SMALL)
        right = VGroup(c1, c2).arrange(DOWN, buff=0.5)
        group = two_col(left, right, buff=0.7)
        self.place(group)
        with self.narrate(
            "Regression is the next case. "
            "These forty points have a spread that grows with x, like a fan. "
            f"The fitted slope is {RG_B[1]:.2f}. "
            "There are two ways to bootstrap it. "
            "The pairs bootstrap resamples whole points, each x with its own y. "
            "The residual bootstrap keeps every x where it is, and builds fresh y values from the fitted line "
            "plus residuals drawn at random from all forty. "
            "The residual method hands every x the same error distribution, which the fan says is wrong. "
            "The pairs method makes no such assumption."
        ) as t:
            self.play(Create(ax), FadeIn(pts), run_time=1.5)
            t.wait_until("The fitted slope")
            self.play(Create(line), FadeIn(slope), run_time=1.0)
            t.wait_until("The pairs bootstrap resamples")
            self.play(FadeIn(c1), run_time=0.8)
            t.wait_until("The residual bootstrap keeps")
            self.play(FadeIn(c2), run_time=0.8)

    def fan_se(self):
        self.slide("fan-se", "Equal-spread methods understate the slope's error",
                   book_section="s-assumptions-and-when-they-fail")
        tab = kit.table(
            [["Classical formula", f"{RG_CLASSIC:.3f}", f"{RG_AVG_CLASSIC:.3f}"],
             ["Residual bootstrap", f"{RG_RESID:.3f}", f"{RG_AVG_RESID:.3f}"],
             ["Pairs bootstrap", f"{RG_PAIRS:.3f}", f"{RG_AVG_PAIRS:.3f}"],
             ["True standard error", "", f"{RG_TRUE:.3f}"]],
            header=["Standard error of the slope", "this dataset", "average of 300"],
            align=["l", "c", "c"], size=th.SIZE_SMALL, col_gap=0.8, highlight_rows=[2])
        foot = kit.prose(r"\textit{The true value comes from 20000 further datasets.}", size=th.SIZE_LABEL,
                         color=th.INK_3, width=None)
        group = VGroup(tab, foot).arrange(DOWN, buff=0.5)
        self.place(group)
        with self.narrate(
            "Here are the standard errors of the slope. "
            f"For this dataset, the classical formula says {RG_CLASSIC:.3f}, the residual bootstrap "
            f"{RG_RESID:.3f}, and the pairs bootstrap {RG_PAIRS:.3f}. "
            "To see which to believe, repeat the whole experiment on 300 fresh datasets. "
            f"The true standard error is {RG_TRUE:.3f}. "
            f"The classical formula averages {RG_AVG_CLASSIC:.3f}, and the residual bootstrap "
            f"{RG_AVG_RESID:.3f}. "
            "Both assume equal spread, so both come out too small. "
            f"The pairs bootstrap averages {RG_AVG_PAIRS:.3f}, much closer. "
            "If you doubt the equal-spread assumption, resample the points, not the residuals."
        ) as t:
            self.play(FadeIn(VGroup(*tab.cells[0])), FadeIn(tab.rules), run_time=0.9)
            t.wait_until("For this dataset")
            self.play(FadeIn(VGroup(*tab.cells[1])), FadeIn(VGroup(*tab.cells[2])), FadeIn(VGroup(*tab.cells[3])), run_time=1.2)
            t.wait_until("The true standard error")
            self.play(FadeIn(VGroup(*tab.cells[4])), FadeIn(foot), run_time=0.8)
            t.wait_until("Both assume equal spread")
            self.play(FadeIn(tab.bands), run_time=0.8)

    def schools(self):
        self.slide("schools", "Resample at the level that was sampled",
                   book_section="s-assumptions-and-when-they-fail")
        ax = kit.axes([0.4, 10.6, 1], [-4, 5, 2], width=8.4, height=4.2, show_y_axis=False)
        xs = np.repeat(np.arange(1, 11), 10) + np.tile(np.linspace(-0.25, 0.25, 10), 10)
        dots = kit.scatter(ax, xs, CL_D.ravel(), color=self.colors[0], radius=0.06)
        means = VGroup(*[Line(ax.c2p(i + 1 - 0.4, CL_D[i].mean()), ax.c2p(i + 1 + 0.4, CL_D[i].mean()),
                              color=th.ORANGE, stroke_width=5) for i in range(10)])
        xl = kit.label("ten schools, ten pupils each", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax, DOWN, buff=0.35)
        side = VGroup(
            kit.label(f"overall mean {CL_D.mean():.2f}", size=th.SIZE_LABEL, color=th.INK_2),
            kit.label("school means in orange", size=th.SIZE_LABEL, color=th.ORANGE),
            kit.label("10 independent units, not 100", size=th.SIZE_LABEL, color=th.BAD),
        ).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        group = two_col(VGroup(ax, dots, means, xl), side, buff=0.7)
        self.place(group)
        with self.narrate(
            "Resample at the level that was sampled. "
            f"Ten schools with ten pupils each give 100 scores, with an overall mean of {CL_D.mean():.2f}. "
            "Pupils in one school resemble one another, as the orange school means show: they differ more than "
            "ten pupils' worth of chance would allow. "
            "So the hundred scores are not a hundred independent draws. "
            "There are really ten independent units, the schools. "
            "Resampling pupils ignores that. "
            "The honest resample draws ten schools with replacement, and takes every pupil from each school "
            "it picks."
        ) as t:
            self.play(Create(ax), FadeIn(dots), FadeIn(xl), run_time=1.5)
            t.wait_until("Pupils in one school")
            self.play(FadeIn(means), FadeIn(side[0]), FadeIn(side[1]), run_time=1.2)
            t.wait_until("There are really")
            self.play(FadeIn(side[2]), run_time=0.8)

    def schools_se(self):
        self.slide("schools-se", "The wrong unit makes the interval too narrow",
                   book_section="s-assumptions-and-when-they-fail")
        chart, bars, vals = hbars(
            [("resample pupils", CL_NAIVE, th.BAD), ("resample schools", CL_CLUSTER, th.GOOD),
             ("true standard error", CL_TRUE, th.INK_3)],
            width=6.0, top=0.38, decimals=3)
        foot = kit.prose(
            rf"\textit{{Averages over 400 datasets: pupils {CL_AVG_NAIVE:.3f}, schools {CL_AVG_CLUSTER:.3f}.}}",
            size=th.SIZE_LABEL, color=th.INK_3, width=None)
        group = VGroup(chart, foot).arrange(DOWN, buff=0.6)
        self.place(group)
        with self.narrate(
            "The numbers show the cost of resampling the wrong unit. "
            f"For this dataset, resampling pupils gives a standard error of {CL_NAIVE:.2f}, and resampling "
            f"schools gives {CL_CLUSTER:.2f}. "
            f"The true value, from 40000 simulated datasets, is {CL_TRUE:.2f}. "
            f"Averaged over 400 datasets, the pupil bootstrap gives {CL_AVG_NAIVE:.2f}, less than half the "
            f"truth, and the school bootstrap gives {CL_AVG_CLUSTER:.2f}. "
            f"A pupil-level interval would be about {CL_TRUE / CL_AVG_NAIVE:.1f} times too narrow, and would "
            "claim precision the data do not have. "
            "The school bootstrap is slightly low, because ten schools are few. "
            "It points the right way, and it is the one to use."
        ) as t:
            self.play(FadeIn(chart[0][0]), FadeIn(chart[1][0]), FadeIn(chart[2][0]), run_time=1.0)
            t.wait_until("The true value")
            self.play(FadeIn(chart[0][1]), FadeIn(chart[1][1]), FadeIn(chart[2][1]),
                      FadeIn(chart[0][2]), FadeIn(chart[1][2]), FadeIn(chart[2][2]), run_time=1.0)
            t.wait_until("Averaged over 400")
            self.play(FadeIn(foot), run_time=0.8)

    # The jackknife -------------------------------------------------------------

    def jk_recipe(self):
        self.slide("jk-recipe", "The jackknife: leave one out, n times",
                   book_section="s-the-bootstrap-where-you-can-check-it-by-hand")
        a1 = kit.axes([0, 35, 5], [0, 1, 1], width=7.4, height=1.2, show_y_axis=False,
                      x_numbers=[0, 10, 20, 30], x_label=r"x")
        d1 = kit.dots_on_axis(a1, JK_X, color=self.colors[0], radius=0.1, y=0.5)
        far = Dot(a1.c2p(30, 0.5), radius=0.1, color=th.BAD)
        c1 = kit.label(f"eight values, s = {JK_S:.2f}", size=th.SIZE_LABEL, color=self.colors[0]).next_to(a1, UP, buff=0.25, aligned_edge=LEFT)
        a2 = kit.axes([3, 8, 1], [0, 1, 1], width=7.4, height=1.2, show_y_axis=False,
                      x_numbers=[3, 4, 5, 6, 7, 8], x_label=r"s \text{ with one value left out}")
        d2 = kit.dots_on_axis(a2, JK_LOO, color=self.colors[1], radius=0.1, y=0.5)
        d2[5].set_color(th.BAD)
        full = kit.vline(a2, JK_S, 1.0, color=th.INK_3)
        c2 = kit.label("leave-one-out values", size=th.SIZE_LABEL, color=self.colors[1]).next_to(a2, UP, buff=0.25, aligned_edge=LEFT)
        left = VGroup(VGroup(a1, d1, far, c1), VGroup(a2, d2, full, c2)).arrange(DOWN, buff=0.75)
        side = VGroup(
            kit.label(f"jackknife SE {JK_SE:.2f}", size=th.SIZE_LABEL, color=th.INK_2),
            kit.label(f"bootstrap SE {JK_BOOT_SE:.2f}", size=th.SIZE_LABEL, color=th.INK_2),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        formula = kit.formula(
            r"\widehat{\operatorname{SE}}_{\text{jack}} = \sqrt{\frac{n-1}{n}\sum_{i=1}^{n}\left(\hat\theta_{(i)} - \hat\theta_{(\cdot)}\right)^2}",
            size=th.SIZE_MATH_SMALL)
        group = VGroup(two_col(left, side, buff=0.9), formula).arrange(DOWN, buff=0.5)
        self.place(group)
        others = JK_LOO[np.arange(8) != 5]
        with self.narrate(
            "The jackknife is the bootstrap's older, cheaper cousin. "
            f"Take eight measurements with a standard deviation of {JK_S:.2f}. "
            "Leave one out, recompute the statistic, and put the observation back. "
            "Do this for each of the eight. "
            f"Seven of the leave-one-out values lie between {others.min():.1f} and {others.max():.1f}, but "
            f"dropping the 30 sends the standard deviation down to {JK_LOO[5]:.2f}. "
            "The jackknife standard error measures how much these eight values vary, scaled by n minus 1 over n. "
            f"Here it is {JK_SE:.2f}, against {JK_BOOT_SE:.2f} from the bootstrap. "
            "With eight points and one dominant value, the two need not agree, and the jackknife leans harder "
            "on that one value."
        ) as t:
            self.play(Create(a1), FadeIn(d1), FadeIn(c1), run_time=1.2)
            t.wait_until("Leave one out")
            self.play(Create(a2), FadeIn(c2), run_time=0.8)
            t.wait_until("Do this for each")
            self.play(FadeIn(d2), Create(full), run_time=1.8)
            t.wait_until("Seven of the leave")
            self.play(FadeIn(far), run_time=0.6)
            t.wait_until("The jackknife standard error")
            self.play(FadeIn(formula), run_time=1.0)
            t.wait_until("Here it is")
            self.play(FadeIn(side), run_time=0.8)

    def jk_mean(self):
        self.slide("jk-mean", "Check it on the mean: the textbook formula appears",
                   book_section="s-the-bootstrap-where-you-can-check-it-by-hand")
        d = kit.Derivation([
            r"\hat\theta_{(i)} &= \frac{n\bar x - x_i}{n-1}, \qquad \hat\theta_{(\cdot)} = \bar x",
            r"\hat\theta_{(i)} - \hat\theta_{(\cdot)} &= \frac{\bar x - x_i}{n-1}",
            r"\widehat{\operatorname{SE}}^2_{\text{jack}} &= \frac{n-1}{n}\sum_i \frac{(x_i-\bar x)^2}{(n-1)^2} = \frac{S^2}{n}",
        ])
        note = kit.prose(rf"For the eight values: {JK_MEAN_SE:.2f}, exactly $S/\sqrt{{n}}$.", size=th.SIZE_SMALL,
                         color=th.INK_2, width=None)
        col = VGroup(d, note).arrange(DOWN, buff=0.7, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Check the jackknife on the one statistic where the answer is known: the mean. "
            "Leaving one observation out leaves a mean of n times x̄ minus that observation, over n minus 1. "
            "The average of these leave-one-out means is x̄ itself. "
            "So each one differs from that average by x̄ minus the observation, over n minus 1. "
            "Square, add up, and multiply by n minus 1 over n. "
            "The factors collapse to S squared over n. "
            f"For the eight values, that is {JK_MEAN_SE:.2f}, exactly the textbook standard error, with no "
            "approximation. "
            "The jackknife is built to reproduce the textbook formula for the mean, and to extend it to "
            "statistics that have none."
        ) as t:
            self.play(d.show(0), run_time=1.2)
            t.wait_until("So each one differs")
            self.play(d.show(1), run_time=1.2)
            t.wait_until("Square, add up")
            self.play(d.show(2), run_time=1.4)
            t.wait_until("For the eight values")
            self.play(FadeIn(note), run_time=0.8)

    def jk_bias(self):
        self.slide("jk-bias", "The jackknife also removes bias",
                   book_section="s-the-bootstrap-where-you-can-check-it-by-hand")
        forms = VGroup(
            kit.formula(r"\hat b_{\text{jack}} = (n-1)\left(\hat\theta_{(\cdot)} - \hat\theta\right)", size=th.SIZE_MATH_SMALL),
            kit.formula(r"\hat\theta - \hat b_{\text{jack}} = n\hat\theta - (n-1)\hat\theta_{(\cdot)}", size=th.SIZE_MATH_SMALL),
        ).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        tab = kit.table(
            [["Jackknife", f"{JK_BIAS:.2f}", rf"\textbf{{{JK_CORR:.2f}}}"],
             ["Bootstrap", f"{BT_BIAS:.2f}", f"{BT_CORR:.2f}"]],
            header=["Method", "bias estimate", "corrected"], align=["l", "c", "c"], size=th.SIZE_SMALL)
        notes = VGroup(
            kit.label(f"plug-in variance (divide by n): {JK_PV:.2f}", size=th.SIZE_LABEL, color=th.INK_2),
            kit.label(f"unbiased S² (divide by n − 1): {JK_S2:.2f}", size=th.SIZE_LABEL, color=th.INK_2),
        ).arrange(DOWN, buff=0.2, aligned_edge=LEFT)
        group = VGroup(forms, notes, tab).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(group)
        with self.narrate(
            "The jackknife is better known for removing bias. "
            f"The plug-in variance, which divides by n, is biased low, and for these eight values it is {JK_PV:.2f}. "
            "The jackknife bias estimate is n minus 1 times the gap between the average leave-one-out value and "
            "the estimate. "
            f"Here that is minus {abs(JK_BIAS):.2f}, and subtracting it gives {JK_CORR:.2f}. "
            f"That is exactly S squared, the unbiased variance, at {JK_S2:.2f}. "
            "The jackknife has rediscovered the n minus 1 divisor without being told. "
            f"The bootstrap bias estimate is minus {abs(BT_BIAS):.2f}, and it corrects only the leading term, so "
            f"it reaches {BT_CORR:.2f}, a little short."
        ) as t:
            self.play(FadeIn(notes[0]), run_time=0.9)
            t.wait_until("The jackknife bias estimate")
            self.play(FadeIn(forms[0]), run_time=1.0)
            t.wait_until("Here that is")
            self.play(FadeIn(forms[1]), FadeIn(VGroup(*tab.cells[0])), FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[1])),
                      run_time=1.2)
            t.wait_until("That is exactly")
            self.play(FadeIn(notes[1]), run_time=0.8)
            t.wait_until("The bootstrap bias estimate")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.8)

    def jk_median_values(self):
        self.slide("jk-median-values", "Where the jackknife fails: the median",
                   book_section="s-where-the-bootstrap-fails")
        a1 = kit.axes([-3, 3, 1], [0, 1, 1], width=8.4, height=1.2, show_y_axis=False,
                      x_numbers=[-2, 0, 2], x_label=r"x")
        d1 = kit.dots_on_axis(a1, JM_ONE, color=self.colors[0], radius=0.08, y=0.5)
        med = kit.vline(a1, float(np.median(JM_ONE)), 1.0, color=th.INK_3)
        c1 = kit.label("25 observations", size=th.SIZE_LABEL, color=self.colors[0]).next_to(a1, UP, buff=0.25, aligned_edge=LEFT)
        a2 = kit.axes([-0.1, 0.1, 0.05], [0, 1, 1], width=8.4, height=1.2, show_y_axis=False,
                      x_numbers=[-0.1, -0.05, 0, 0.05, 0.1], x_label=r"\text{median with one value left out}", decimals=2)
        d2 = kit.stacked_dots(a2, JM_LOO, 0.004, color=self.colors[1], radius=0.07)
        c2 = kit.label(f"{len(np.unique(JM_LOO))} distinct values", size=th.SIZE_LABEL, color=self.colors[1]).next_to(a2, UP, buff=1.0, aligned_edge=LEFT)
        group = VGroup(VGroup(a1, d1, med, c1), VGroup(a2, d2, c2)).arrange(DOWN, buff=0.8)
        self.place(group)
        with self.narrate(
            "Where does the jackknife fail? The median. "
            "Take 25 observations from a normal distribution. "
            "Leave each out in turn and recompute the median. "
            "Remove any value below the median, and the median of the rest is the same number every time. "
            "Remove any value above it, and you get a second number. "
            "Remove the median itself, and you get a third. "
            f"So 25 leave-one-out medians take only {len(np.unique(JM_LOO))} distinct values. "
            "The jackknife is measuring how the median moves when one point leaves, and it moves in lumps. "
            "That is a poor guide to how it moves when the whole sample is redrawn."
        ) as t:
            self.play(Create(a1), FadeIn(d1), Create(med), FadeIn(c1), run_time=1.2)
            t.wait_until("Leave each out")
            self.play(Create(a2), run_time=0.8)
            t.wait_until("Remove any value below")
            self.play(FadeIn(d2), run_time=2.0)
            t.wait_until("So 25 leave-one-out")
            self.play(FadeIn(c2), run_time=0.8)

    def jk_median_spread(self):
        self.slide("jk-median-spread", "A jackknife standard error for a median wanders",
                   book_section="s-where-the-bootstrap-fails")
        edges = np.arange(0.0, 1.0001, 0.04)
        kw = dict(width=9.0, height=1.7, show_y_axis=False)
        a1 = kit.axes([0, 1, 0.2], [0, 1, 1], x_numbers=[0, 0.2, 0.4, 0.6, 0.8, 1.0], decimals=1, **kw)
        a2 = kit.axes([0, 1, 0.2], [0, 1, 1], x_numbers=[0, 0.2, 0.4, 0.6, 0.8, 1.0], decimals=1,
                      x_label=r"\text{standard error of the median}", **kw)
        h1 = hist(a1, JM_JK, edges, self.colors[0], 1.0)
        h2 = hist(a2, JM_BT, edges, self.colors[1], 1.0)
        t1 = kit.vline(a1, JM_TRUE, 1.25, color=th.BAD, stroke=3)
        t2 = kit.vline(a2, JM_TRUE, 1.25, color=th.BAD, stroke=3)
        tl = kit.label(f"true {JM_TRUE:.2f}", size=th.SIZE_LABEL, color=th.BAD).next_to(a1.c2p(JM_TRUE, 1.25), RIGHT, buff=0.1)
        l1 = kit.label("jackknife", size=th.SIZE_LABEL, color=self.colors[0]).next_to(a1.c2p(1, 0.5), LEFT, buff=0.3)
        l2 = kit.label("bootstrap", size=th.SIZE_LABEL, color=self.colors[1]).next_to(a2.c2p(1, 0.5), LEFT, buff=0.3)
        group = VGroup(VGroup(a1, h1, t1, tl, l1), VGroup(a2, h2, t2, l2)).arrange(DOWN, buff=0.6)
        self.place(group)
        with self.narrate(
            "The consequence shows over many samples. "
            f"The true standard error of the median of 25 normal values is {JM_TRUE:.2f}. "
            f"Across 500 samples, the jackknife standard error averages {JM_JK.mean():.2f}, which looks fine. "
            f"But it ranges from {JM_JK.min():.3f} to {JM_JK.max():.2f}, with a standard deviation of "
            f"{JM_JK.std():.2f}. "
            f"The bootstrap values average {JM_BT.mean():.2f}, with a standard deviation of {JM_BT.std():.2f}, "
            "half as much. "
            "The jackknife is right only on average. "
            "A single jackknife answer for a median can be wildly wrong, and it does not improve as the sample "
            "grows. "
            "Use it for smooth statistics, such as means, variances, and correlations, and use the bootstrap for "
            "medians and other quantiles."
        ) as t:
            self.play(Create(a1), FadeIn(l1), Create(t1), FadeIn(tl), run_time=1.0)
            t.wait_until("Across 500 samples")
            self.play(FadeIn(h1), run_time=1.5)
            t.wait_until("The bootstrap values")
            self.play(Create(a2), FadeIn(l2), Create(t2), FadeIn(h2), run_time=1.5)

    def influence(self):
        self.slide("influence", "Leave-one-out finds the points that matter",
                   book_section="s-the-bootstrap-where-you-can-check-it-by-hand")
        ax = kit.axes([-3, 4, 1], [-4, 4, 2], width=4.6, height=3.8)
        pts = kit.scatter(ax, INF_XY[:14, 0], INF_XY[:14, 1], color=self.colors[0], radius=0.07)
        far = Dot(ax.c2p(*INF_XY[14]), radius=0.1, color=th.BAD)
        c1 = kit.label(f"r = {INF_R:.2f}", size=th.SIZE_LABEL, color=self.colors[0]).next_to(ax, UP, buff=0.25)
        a2 = kit.axes([0.4, 0.8, 0.1], [0, 1, 1], width=6.4, height=1.2, show_y_axis=False,
                      x_numbers=[0.4, 0.5, 0.6, 0.7, 0.8], x_label=r"r \text{ with one point left out}", decimals=1)
        d2 = kit.stacked_dots(a2, INF_LOO, 0.02, color=self.colors[1], radius=0.08)
        full = kit.vline(a2, INF_R, 1.1, color=th.INK_3)
        low = kit.label(f"without it: {INF_LOO[14]:.2f}", size=th.SIZE_LABEL, color=th.BAD).next_to(a2.c2p(INF_LOO[14], 0.0), UP, buff=0.9)
        right = VGroup(a2, d2, full, low)
        group = two_col(VGroup(ax, pts, far, c1), right, buff=0.8)
        self.place(group)
        others = INF_LOO[:14]
        with self.narrate(
            "Leave-one-out is also a diagnostic. "
            f"Fifteen points show a correlation of {INF_R:.2f}. "
            "One of them, at the top right, sits far from the rest. "
            "Drop each point in turn and recompute. "
            f"Fourteen of the fifteen leave-one-out correlations lie between {others.min():.2f} and "
            f"{others.max():.2f}. "
            f"Dropping the far point gives {INF_LOO[14]:.2f}. "
            f"So that one observation is worth {INF_R - INF_LOO[14]:.1f} of correlation. "
            "The jackknife does not tell you to delete it. "
            "It tells you where to look, and to report the result both ways if the point is questionable."
        ) as t:
            self.play(Create(ax), FadeIn(pts), FadeIn(c1), run_time=1.2)
            t.wait_until("One of them")
            self.play(FadeIn(far), run_time=0.8)
            t.wait_until("Drop each point")
            self.play(Create(a2), Create(full), FadeIn(d2), run_time=2.0)
            t.wait_until("Dropping the far point")
            self.play(FadeIn(low), run_time=0.8)

    # Dependent data ------------------------------------------------------------

    def _series(self, ax, values, color, width=2.5):
        pts = [ax.c2p(i, v) for i, v in enumerate(values)]
        line = VMobject(color=color, stroke_width=width)
        line.set_points_as_corners(pts)
        return line

    def ar_series(self):
        self.slide("ar-series", "Readings in order lean on their neighbours",
                   book_section="s-where-the-conditions-bite")
        ax = kit.axes([0, 200, 50], [-5, 4, 2], width=8.4, height=3.4, x_numbers=[0, 50, 100, 150, 200],
                      x_label=r"\text{time}")
        line = self._series(ax, TS_X, self.colors[0])
        mean_l = DashedLine(ax.c2p(0, TS_X.mean()), ax.c2p(200, TS_X.mean()), color=th.INK_3, stroke_width=th.STROKE_HAIRLINE)
        side = VGroup(
            kit.label(f"lag-1 correlation {TS_LAG1:.2f}", size=th.SIZE_LABEL, color=th.INK_2),
            kit.label(f"usual SE, S/√n: {TS_NAIVE:.3f}", size=th.SIZE_LABEL, color=th.BAD),
            kit.label(f"true SE of the mean: {TS_TRUE:.3f}", size=th.SIZE_LABEL, color=th.GOOD),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        group = two_col(VGroup(ax, line, mean_l), side, buff=0.7)
        self.place(group)
        with self.narrate(
            "A different failure comes with data in time. "
            "The postgraduate lecture warns about this, and here we measure it. "
            "This series has 200 readings, and each is pulled towards the one before it. "
            f"Neighbouring readings are correlated, at {TS_LAG1:.2f}. "
            f"The usual standard error, S over root n, treats them as 200 independent draws and gives {TS_NAIVE:.3f}. "
            f"The true standard error of the mean, from 20000 simulated series, is {TS_TRUE:.3f}, about "
            f"{TS_TRUE / TS_NAIVE:.1f} times larger. "
            "Positive dependence means each later reading carries less fresh information, so the mean wobbles more "
            "than independence allows."
        ) as t:
            self.play(Create(ax), Create(line), Create(mean_l), run_time=2.5)
            t.wait_until("Neighbouring readings")
            self.play(FadeIn(side[0]), run_time=0.8)
            t.wait_until("The usual standard error")
            self.play(FadeIn(side[1]), run_time=0.8)
            t.wait_until("The true standard error")
            self.play(FadeIn(side[2]), run_time=0.8)

    def ar_shuffled(self):
        self.slide("ar-shuffled", "Resampling single points scrambles the order",
                   book_section="s-where-the-conditions-bite")
        shuffled = TS_X[kit.rng(2627).integers(0, TS_N, TS_N)]
        kw = dict(width=9.6, height=2.0, x_numbers=[0, 50, 100, 150, 200])
        a1 = kit.axes([0, 200, 50], [-5, 4, 4], **kw)
        a2 = kit.axes([0, 200, 50], [-5, 4, 4], x_label=r"\text{position}", **kw)
        l1 = self._series(a1, TS_X, self.colors[0], 2.0)
        l2 = self._series(a2, shuffled, self.colors[1], 2.0)
        c1 = kit.label("the series: long runs", size=th.SIZE_LABEL, color=self.colors[0]).next_to(a1, UP, buff=0.15, aligned_edge=LEFT)
        c2 = kit.label("one resample of single points: runs gone", size=th.SIZE_LABEL,
                       color=self.colors[1]).next_to(a2, UP, buff=0.15, aligned_edge=LEFT)
        foot = kit.label(f"bootstrap SE of the mean: {TS_IID_BOOT:.3f}   (true {TS_TRUE:.3f})", size=th.SIZE_LABEL, color=th.BAD)
        group = VGroup(VGroup(a1, l1, c1), VGroup(a2, l2, c2), foot).arrange(DOWN, buff=0.7)
        self.place(group)
        with self.narrate(
            "Resampling single points is the plain bootstrap, and it fails here. "
            "The top series wanders in long runs. "
            "A resample of single points scrambles the order, and the runs vanish. "
            "Every resample looks like independent noise. "
            f"So the bootstrap distribution of the mean has the spread of independent data, {TS_IID_BOOT:.3f}, the "
            "same as the textbook formula. "
            "It repeats the same mistake, and gives no warning. "
            "The fix has to keep neighbours together."
        ) as t:
            self.play(Create(a1), Create(l1), FadeIn(c1), run_time=1.5)
            t.wait_until("A resample of single points")
            self.play(Create(a2), Create(l2), FadeIn(c2), run_time=1.8)
            t.wait_until("So the bootstrap")
            self.play(FadeIn(foot), run_time=0.8)

    def block_recipe(self):
        self.slide("block-recipe", "Resample blocks, not points",
                   book_section="s-where-the-conditions-bite")
        blk = 20
        starts = [int(s) for s in TS_BLOCK_STARTS]
        cols = [self.colors[0], self.colors[1], self.colors[2]]
        a1 = kit.axes([0, 200, 50], [-5, 4, 4], width=9.6, height=1.9, x_numbers=[0, 50, 100, 150, 200])
        l1 = self._series(a1, TS_X, th.INK_4, 2.0)
        wins = VGroup()
        pieces_top = VGroup()
        for s, c in zip(starts, cols):
            p0, p1 = a1.c2p(s, -5), a1.c2p(s + blk, 4)
            wins.add(Rectangle(width=p1[0] - p0[0], height=p1[1] - p0[1], fill_color=c, fill_opacity=0.2,
                               stroke_color=c, stroke_width=1.5).move_to([(p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, 0]))
            seg = VMobject(color=c, stroke_width=3.5)
            seg.set_points_as_corners([a1.c2p(i, TS_X[i]) for i in range(s, s + blk)])
            pieces_top.add(seg)
        a2 = kit.axes([0, 60, 20], [-5, 4, 4], width=9.6 * 60 / 200, height=1.9, x_numbers=[0, 20, 40, 60])
        glued = VGroup()
        for k, (s, c) in enumerate(zip(starts, cols)):
            seg = VMobject(color=c, stroke_width=3.5)
            seg.set_points_as_corners([a2.c2p(k * blk + i, TS_X[s + i]) for i in range(blk)])
            glued.add(seg)
        c1 = kit.label("the series, with three random windows of 20", size=th.SIZE_LABEL, color=th.INK_3).next_to(a1, UP, buff=0.15, aligned_edge=LEFT)
        c2 = kit.label("glued end to end: the start of one resample", size=th.SIZE_LABEL, color=th.INK_3).next_to(a2, UP, buff=0.15, aligned_edge=LEFT)
        group = VGroup(VGroup(a1, l1, wins, pieces_top, c1), VGroup(a2, glued, c2)).arrange(DOWN, buff=0.75, aligned_edge=LEFT)
        self.place(group)
        with self.narrate(
            "The moving block bootstrap resamples blocks. "
            "Consider every window of 20 consecutive readings. "
            "Draw windows at random, with replacement, and glue them end to end until you have 200 readings "
            "again. "
            "Inside a block, neighbours stay together, so the short-range dependence survives. "
            "The joins between blocks are the only places where the pattern breaks. "
            "Compute the mean of the glued series, and repeat."
        ) as t:
            self.play(Create(a1), Create(l1), FadeIn(c1), run_time=1.5)
            t.wait_until("Draw windows")
            self.play(FadeIn(wins), Create(pieces_top), run_time=1.5)
            t.wait_until("Inside a block")
            self.play(Create(a2), FadeIn(c2), run_time=0.8)
            self.play(*[Create(g) for g in glued], run_time=1.5)

    def block_length(self):
        self.slide("block-length", "Block length is a trade-off",
                   book_section="s-where-the-conditions-bite")
        ax = kit.axes([-0.5, 5.5, 1], [0, 0.26, 0.1], width=8.6, height=3.6, y_numbers=[0, 0.1, 0.2], decimals=1)
        pts = [ax.c2p(i, TS_BLOCK[l]) for i, l in enumerate(TS_LENS)]
        line = VMobject(color=self.colors[0], stroke_width=th.STROKE_CURVE)
        line.set_points_as_corners(pts)
        dots = VGroup(*[Dot(p, radius=0.09, color=self.colors[0]) for p in pts])
        xl = VGroup(*[kit.label(str(l), size=th.SIZE_LABEL - 2, color=th.INK_3).next_to(ax.c2p(i, 0), DOWN, buff=0.16)
                      for i, l in enumerate(TS_LENS)])
        true_l = DashedLine(ax.c2p(-0.5, TS_TRUE), ax.c2p(5.5, TS_TRUE), color=th.BAD, stroke_width=3)
        true_t = kit.label(f"true SE {TS_TRUE:.3f}", size=th.SIZE_LABEL, color=th.BAD).next_to(ax.c2p(5.5, TS_TRUE), UP, buff=0.12).shift(LEFT * 1.0)
        vals = VGroup(*[kit.label(f"{TS_BLOCK[l]:.3f}", size=th.SIZE_LABEL - 2, color=th.INK_2).next_to(p, UP, buff=0.15)
                        for p, l in zip(pts, TS_LENS)])
        chart = VGroup(ax, xl, line, dots, true_l, true_t, vals)
        cap = kit.label("block length; average over 200 series of 200 readings", size=th.SIZE_LABEL, color=th.INK_3)
        group = VGroup(chart, cap).arrange(DOWN, buff=0.45)
        self.place(group)
        with self.narrate(
            "Block length is a trade-off. "
            f"With blocks of length one, you get the plain bootstrap, and a standard error of {TS_BLOCK[1]:.3f}, "
            "far too small. "
            f"Longer blocks keep more of the dependence, and the estimate climbs: {TS_BLOCK[5]:.2f} at length "
            f"five, and {TS_BLOCK[10]:.2f} at ten. "
            "Beyond about twenty it stops improving, because long blocks leave fewer blocks to choose from, "
            "and put more joins in the wrong places. "
            f"The best average, {TS_BLOCK[20]:.3f}, is still a little under the true {TS_TRUE:.3f}. "
            "There is theory for choosing the length, and the practical advice is to try several and check "
            "that the answer is stable."
        ) as t:
            self.play(Create(ax), FadeIn(xl), Create(true_l), FadeIn(true_t), run_time=1.2)
            t.wait_until("With blocks of length one")
            self.play(FadeIn(dots[0]), FadeIn(vals[0]), run_time=0.8)
            t.wait_until("Longer blocks keep")
            self.play(Create(line), FadeIn(dots), FadeIn(vals), run_time=1.8)
            t.wait_until("Beyond about twenty")
            self.play(Indicate(dots[4], color=th.GOOD), run_time=1.0)

    def eff_n(self):
        self.slide("eff-n", "Effective sample size",
                   book_section="s-where-the-conditions-bite")
        form = kit.formula(r"n_{\text{eff}} = n\,\frac{1-\rho}{1+\rho} = 200 \times \frac{0.3}{1.7} \approx 35",
                           size=th.SIZE_MATH_SMALL)
        chart, bars, vals = hbars([("readings", float(TS_N), th.INK_3), ("effective", TS_NEFF, self.colors[0])],
                                  width=7.0, top=TS_N, decimals=0)
        tab = kit.table(
            [[r"$S/\sqrt{n}$, as if independent", f"{TS_NAIVE:.3f}"],
             [r"$S/\sqrt{n_{\mathrm{eff}}}$", f"{TS_NEFF_SE:.3f}"],
             ["true standard error", f"{TS_TRUE:.3f}"]],
            header=["Standard error of the mean", ""], align=["l", "c"], size=th.SIZE_LABEL + 2)
        group = VGroup(form, chart, tab).arrange(DOWN, buff=0.6)
        self.place(group)
        with self.narrate(
            "Here is a rule of thumb that explains these numbers. "
            "For a first-order autoregression with lag-one correlation rho, n readings carry about n times 1 "
            "minus rho, over 1 plus rho, readings' worth of independent information. "
            f"For rho of 0.7 and 200 readings, that is {TS_NEFF:.0f}. "
            f"Use {TS_NEFF:.0f} in place of 200, and the standard error becomes {TS_NEFF_SE:.3f}, much closer to "
            f"the true {TS_TRUE:.3f} than {TS_NAIVE:.3f} was. "
            "This is the effective sample size. "
            "Quote it whenever readings arrive in order, because it tells the reader how much data you really have."
        ) as t:
            self.play(FadeIn(form), run_time=1.2)
            t.wait_until("For rho of 0.7")
            self.play(FadeIn(chart[0][0]), FadeIn(chart[1][0]), FadeIn(chart[2][0]), run_time=0.8)
            self.play(FadeIn(chart[0][1]), FadeIn(chart[1][1]), FadeIn(chart[2][1]), run_time=1.0)
            t.wait_until("Use 35")
            self.play(FadeIn(VGroup(*tab.cells[0])), FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[1])), run_time=1.0)
            t.wait_until("This is the effective")
            self.play(FadeIn(VGroup(*tab.cells[2])), FadeIn(VGroup(*tab.cells[3])), run_time=1.0)

    # One dataset, four answers -------------------------------------------------

    def page_question(self):
        self.slide("page-question", "One dataset, four answers",
                   book_section="s-a-worked-example")
        kw = dict(width=9.6, height=1.5, show_y_axis=False)
        a1 = kit.axes([0.5, 5, 1], [0, 1, 1], x_numbers=[1, 2, 3, 4, 5], **kw)
        a2 = kit.axes([0.5, 5, 1], [0, 1, 1], x_numbers=[1, 2, 3, 4, 5], x_label=r"\text{seconds}", **kw)
        d1 = kit.stacked_dots(a1, PG_OLD, 0.2, color=self.colors[0], radius=0.08)
        d2 = kit.stacked_dots(a2, PG_NEW, 0.2, color=self.colors[1], radius=0.08)
        m1 = kit.vline(a1, np.median(PG_OLD), 1.2, color=self.colors[0], stroke=3)
        m2 = kit.vline(a2, np.median(PG_NEW), 1.2, color=self.colors[1], stroke=3)
        l1 = kit.label(f"old design, n = 14, median {np.median(PG_OLD):.2f}", size=th.SIZE_LABEL, color=self.colors[0]).next_to(a1, UP, buff=0.2, aligned_edge=LEFT)
        l2 = kit.label(f"redesign, n = 16, median {np.median(PG_NEW):.2f}", size=th.SIZE_LABEL, color=self.colors[1]).next_to(a2, UP, buff=0.2, aligned_edge=LEFT)
        slow = kit.label("4.6", size=th.SIZE_LABEL, color=th.BAD).next_to(a2.c2p(4.6, 0.0), UP, buff=0.4)
        group = VGroup(VGroup(a1, d1, m1, l1), VGroup(a2, d2, m2, l2, slow)).arrange(DOWN, buff=0.75)
        self.place(group)
        with self.narrate(
            "Here is one dataset, treated four ways. "
            "A site tested a redesign of a page. "
            "Fourteen visitors saw the old design, and sixteen saw the redesign. "
            "Load times are in seconds, and they are skewed. "
            "One redesign visit took 4.6 seconds. "
            f"The old design's median is {np.median(PG_OLD):.2f} and the redesign's is {np.median(PG_NEW):.2f}, "
            f"a gap of {PG_MED:.2f}. "
            f"The gap in means is smaller, {PG_MEAN:.2f}, because that slow visit pulls the redesign's mean up. "
            "Is the redesign faster?"
        ) as t:
            self.play(Create(a1), FadeIn(d1), FadeIn(l1), run_time=1.2)
            t.wait_until("Load times are in seconds")
            self.play(Create(a2), FadeIn(d2), FadeIn(l2), run_time=1.2)
            t.wait_until("One redesign visit")
            self.play(FadeIn(slow), run_time=0.8)
            t.wait_until("The old design's median")
            self.play(Create(m1), Create(m2), run_time=1.0)

    def page_perm(self):
        self.slide("page-perm", "First: a permutation test, two statistics",
                   book_section="s-a-worked-example")
        panels = []
        for name, null, obs, color, p in (("difference in means", PG_NULL_MEAN, PG_MEAN, self.colors[0], PG_P_MEAN),
                                          ("difference in medians", PG_NULL_MED, PG_MED, self.colors[1], PG_P_MED)):
            unit = obs / 6
            edges = np.arange(-12, 13) * unit
            ax = kit.axes([edges[0], edges[-1], 0.5], [0, 1, 1], width=5.8, height=2.8, show_y_axis=False,
                          x_numbers=[-1, -0.5, 0, 0.5, 1], x_label=r"\text{gap (seconds)}", decimals=1)
            h = hist(ax, null, edges, color, 1.0)
            counts, _ = np.histogram(null, bins=edges)
            tails = tail_bars(ax, null, edges, 1.0, counts.max(), obs)
            o1, o2 = kit.vline(ax, obs, 1.0, color=th.BAD), kit.vline(ax, -obs, 1.0, color=th.BAD)
            cap = kit.label(f"{name}: p = {p:.3f}", size=th.SIZE_LABEL, color=color).next_to(ax, UP, buff=0.3)
            panels.append((VGroup(ax, h, cap), VGroup(tails, o1, o2)))
        group = VGroup(*[VGroup(p[0], p[1]) for p in panels]).arrange(RIGHT, buff=0.6)
        self.place(group)
        with self.narrate(
            "First, a permutation test, with 9999 shuffles. "
            f"Using the difference in means, the p-value is {PG_P_MEAN:.3f}. "
            f"Using the difference in medians, it is {PG_P_MED:.3f}. "
            "Both tests have the right level. "
            "They differ because the slow 4.6-second visit inflates the spread of the mean, so a test built on "
            "means has little power here. "
            "The median ignores how slow that visit was. "
            "Choosing the statistic after seeing which one wins would be cheating, so decide in advance. "
            "Here the median is the sensible plan, because load times are skewed and outliers are routine."
        ) as t:
            self.play(Create(panels[0][0][0]), FadeIn(panels[0][0][1]), FadeIn(panels[0][0][2]), run_time=1.5)
            t.wait_until("Using the difference in means")
            self.play(FadeIn(panels[0][1]), run_time=0.8)
            t.wait_until("Using the difference in medians")
            self.play(Create(panels[1][0][0]), FadeIn(panels[1][0][1]), FadeIn(panels[1][0][2]), run_time=1.5)
            self.play(FadeIn(panels[1][1]), run_time=0.8)

    def page_rank(self):
        self.slide("page-rank", "Second: a rank-sum test and its estimate",
                   book_section="s-a-worked-example")
        tab = kit.table(
            [["Rank-sum p-value", f"{PG_MW.pvalue:.3f}"],
             [r"Share of the 224 pairs where old is slower", f"{PG_PXY:.2f}"],
             ["Hodges-Lehmann shift, seconds", f"{PG_HL:.2f}"],
             ["For comparison: Welch's t test, p", f"{PG_WELCH:.3f}"]],
            header=["Quantity", "Value"], align=["l", "c"], size=th.SIZE_SMALL)
        group = VGroup(tab)
        self.place(group)
        with self.narrate(
            "Second, the rank-sum test. "
            f"Its p-value is {PG_MW.pvalue:.3f}. "
            f"In {PG_PXY * 100:.0f} percent of the 224 pairs, the old design was slower than the redesign. "
            f"The Hodges-Lehmann estimate of the typical gap is {PG_HL:.2f} seconds. "
            f"For comparison, Welch's t test, which works with means, gives {PG_WELCH:.3f}, in line with the "
            "mean-based permutation test. "
            "Look at the pattern: the tests that use sizes are swayed by the 4.6, and the tests that use order "
            "are not."
        ) as t:
            self.play(FadeIn(VGroup(*tab.cells[0])), FadeIn(tab.rules), run_time=0.8)
            t.wait_until("Its p-value")
            self.play(FadeIn(VGroup(*tab.cells[1])), run_time=0.8)
            t.wait_until(f"In {PG_PXY * 100:.0f} percent")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.8)
            t.wait_until("The Hodges-Lehmann estimate")
            self.play(FadeIn(VGroup(*tab.cells[3])), run_time=0.8)
            t.wait_until("For comparison")
            self.play(FadeIn(VGroup(*tab.cells[4])), run_time=0.8)

    def page_boot(self):
        self.slide("page-boot", "Third: a bootstrap interval for the gap",
                   book_section="s-a-worked-example")
        edges = np.arange(-1.0, 1.65, 0.05)
        panels = []
        for name, vals, ci, color in (("gap in medians", PG_BOOT, PG_CI, self.colors[1]),
                                      ("gap in means", PG_BOOT_MEAN, PG_CI_MEAN, self.colors[0])):
            ax = kit.axes([-1, 1.6, 0.5], [0, 1, 1], width=5.8, height=2.6, show_y_axis=False,
                          x_numbers=[-1, -0.5, 0, 0.5, 1, 1.5], x_label=r"\text{gap (seconds)}", decimals=1)
            h = hist(ax, vals, edges, color, 1.0)
            lo, hi = kit.vline(ax, ci[0], 1.0, color=th.GOOD, stroke=3), kit.vline(ax, ci[1], 1.0, color=th.GOOD, stroke=3)
            zero = kit.vline(ax, 0.0, 1.0, color=th.BAD, stroke=3)
            cap = kit.label(f"{name}: {ci[0]:.2f} to {ci[1]:.2f}", size=th.SIZE_LABEL, color=color).next_to(ax, UP, buff=0.3)
            panels.append(VGroup(VGroup(ax, h, cap), VGroup(lo, hi, zero)))
        group = VGroup(*panels).arrange(RIGHT, buff=0.6)
        self.place(group)
        with self.narrate(
            "Third, the bootstrap, for an interval rather than a p-value. "
            "Resample each design's visits separately, recompute the gap in medians, and repeat ten thousand times. "
            f"The 95 percent percentile interval for the gap in medians runs from {PG_CI[0]:.2f} to "
            f"{PG_CI[1]:.2f} seconds. "
            f"The same procedure for the gap in means gives minus {abs(PG_CI_MEAN[0]):.2f} to {PG_CI_MEAN[1]:.2f}, which "
            "includes zero. "
            f"The bootstrap standard error of the median gap is {PG_BOOT_SE:.2f}, which is wide: with 14 and 16 "
            "visits, the data are modest. "
            "Remember the earlier slides: this interval is an estimate with its own error, and percentile "
            "intervals run a little narrow in small samples."
        ) as t:
            self.play(Create(panels[0][0][0]), FadeIn(panels[0][0][1]), FadeIn(panels[0][0][2]), run_time=1.5)
            t.wait_until("The 95 percent percentile")
            self.play(FadeIn(panels[0][1]), run_time=0.9)
            t.wait_until("The same procedure")
            self.play(Create(panels[1][0][0]), FadeIn(panels[1][0][1]), FadeIn(panels[1][0][2]), run_time=1.5)
            self.play(FadeIn(panels[1][1]), run_time=0.9)

    def page_report(self):
        self.slide("page-report", "Four answers, one honest report",
                   book_section="s-a-worked-example")
        tab = kit.table(
            [["Permutation, mean gap", f"p = {PG_P_MEAN:.3f}"],
             ["Permutation, median gap", f"p = {PG_P_MED:.3f}"],
             ["Rank-sum with Hodges-Lehmann", f"p = {PG_MW.pvalue:.3f}; shift {PG_HL:.2f} s"],
             ["Bootstrap, median gap", f"{PG_CI[0]:.2f} to {PG_CI[1]:.2f} s"]],
            header=["Method", "Result"], align=["l", "l"], size=th.SIZE_SMALL, col_gap=0.9)
        report = kit.callout(
            "result",
            rf"Median load time fell by {PG_MED:.2f} s (95\% bootstrap interval {PG_CI[0]:.2f} to {PG_CI[1]:.2f} s; "
            rf"permutation p = {PG_P_MED:.3f}). Tests on means were not significant, because one 4.6 s visit "
            rf"dominates them.",
            self.tier, title="A report that says what was done", width=11.0, size=th.SIZE_SMALL)
        group = VGroup(tab, report).arrange(DOWN, buff=0.55)
        self.place(group)
        with self.narrate(
            "Put the four answers together. "
            f"The permutation test on medians gives p of {PG_P_MED:.3f}, the rank-sum test {PG_MW.pvalue:.3f}, "
            "and the bootstrap interval for the median gap excludes zero. "
            "The tests based on means are not significant, and they answer a question dominated by one slow visit. "
            "A fair report says what was done, and why. "
            f"It reads: median load time fell by {PG_MED:.2f} seconds, with a 95 percent bootstrap interval of "
            f"{PG_CI[0]:.2f} to {PG_CI[1]:.2f}, and a permutation p-value of {PG_P_MED:.3f}. "
            "It also mentions that the mean-based tests were not significant, and why. "
            "Reporting only the statistic that happened to cross 0.05 is the mistake to avoid."
        ) as t:
            self.play(FadeIn(VGroup(*tab.cells[0])), FadeIn(tab.rules), run_time=0.8)
            t.wait_until("The permutation test on medians")
            self.play(FadeIn(VGroup(*tab.cells[1])), FadeIn(VGroup(*tab.cells[2])), FadeIn(VGroup(*tab.cells[3])), FadeIn(VGroup(*tab.cells[4])),
                      run_time=1.5)
            t.wait_until("A fair report")
            self.play(FadeIn(report), run_time=1.2)

    def choose_tool(self):
        self.slide("choose-tool", "Which tool for which question", book_section="s-assumptions-and-when-they-fail")
        tab = kit.table(
            [["Do two groups differ at all?", "Permutation test", "pick the statistic first; name the null"],
             ["Which tends to be larger, and by how much?", "Rank-sum, Hodges-Lehmann", "it is about $P(X>Y)$; ties"],
             ["How uncertain is this statistic?", "Bootstrap", "resample the sampled unit; small $n$ runs narrow"],
             ["How much does one point matter?", "Jackknife", "smooth statistics only"],
             ["Are the data in time order?", "Block bootstrap", "block length; effective sample size"]],
            header=["Question", "Tool", "Watch for"], align=["l", "l", "l"], size=th.SIZE_LABEL, col_gap=0.5, row_gap=0.3)
        self.place(tab)
        with self.narrate(
            "Last, which tool for which question. "
            "To ask whether two groups differ at all, run a permutation test, choose the statistic first, and "
            "name the null hypothesis. "
            "To ask which group tends to be larger, and by how much, use the rank-sum test with the "
            "Hodges-Lehmann estimate, and remember it is about the chance of one group beating the other. "
            "To ask how uncertain a statistic is, bootstrap it, resampling the unit that was sampled, and "
            "remember that small samples run narrow. "
            "To ask how much one observation matters, leave it out, which works for smooth statistics only. "
            "And when the data come in time order, resample blocks, and quote the effective sample size."
        ) as t:
            self.play(FadeIn(VGroup(*tab.cells[0])), FadeIn(tab.rules), run_time=0.8)
            for i, frag in enumerate(["To ask whether two groups", "To ask which group", "To ask how uncertain",
                                      "To ask how much one", "And when the data"]):
                t.wait_until(frag)
                self.play(FadeIn(VGroup(*tab.cells[i + 1])), run_time=0.8)
