"""Chapter 25, advanced undergraduate tier: the machinery under model selection.

A longer lecture that follows the undergraduate pages and their deep file.
It teaches what neither the undergraduate lecture (the bias-variance split,
cross-validation, AIC and BIC penalties, ridge, the lasso's geometry) nor the
postgraduate lecture (what each recipe estimates, consistency against
efficiency, ridge as a Bayes estimate, the lasso oracle bound) covers: why
optimism is a covariance, how every criterion hides a significance test, ridge
and the lasso one coordinate at a time, choosing the penalty in practice,
three validation leaks, and models with more parameters than data.

Numbers (checked with numpy and scipy; the module-level code computes them):

- Foundations: signal sin(2 pi x) at 20 equally spaced x in [0, 1], noise
  sd 0.3, polynomial fits in z = 2x - 1. Over 20,000 samples (seed 2502),
  training and fresh error at the same points: degree 1 0.312 and 0.330,
  degree 3 0.078 and 0.114, degree 9 0.045 and 0.134. One illustrative
  sample uses seed 2501. The row of the cubic's smoother matrix S at
  observation 10 sums to 1 and has diagonal entry 0.114.
- Optimism is a covariance: for a linear fit Err_in - err = 2 sigma^2
  tr(S) / n, with tr(S) = d + 1 for degree d. Predicted and simulated
  optimism (20,000 samples): degree 1 0.018 and 0.018, degree 3 0.036 and
  0.036, degree 5 0.054 and 0.054, degree 9 0.090 and 0.090. Scatter of
  the fitted value at observation 10 against its own response (seed 2503,
  150 samples shown, 20,000 for the slopes): slope 0.050 at degree 1
  (S_ii = 0.050) and 0.321 at degree 9 (S_ii = 0.325). Training plus
  optimism has its minimum at degree 3, 0.114, as does the fresh error.
- Ridge on the degree-9 basis (standardised columns, unpenalised intercept),
  effective degrees of freedom 1 + sum d_j^2 / (d_j^2 + lambda): 10.00 at
  lambda 0, 6.38 at 0.1, 5.04 at 1, 3.52 at 10, 2.02 at 100. Predicted and
  simulated optimism (seed 2504): 0.090 and 0.090, 0.057 and 0.057, 0.045
  and 0.045, 0.032 and 0.031, 0.018 and 0.018.
- Lasso, orthonormal design of 40 rows and 10 columns, three true
  coefficients 3, 2, 1.5, noise sd 1, soft threshold lambda/2 (seed 2505):
  mean nonzero count against the covariance degrees of freedom, 7.13 and
  7.10, 4.75 and 4.72, 3.06 and 3.04, 1.97 and 1.96 at thresholds 0.5, 1,
  1.5, 2.
- Criteria as tests, n = 50, p = 3, so n - p - 2 = 45: thresholds on F of
  1.00 (adjusted R^2), 1.84 (AIC), 3.66 (BIC), 4.06 (5 per cent F test),
  with levels 0.32, 0.18, 0.062, 0.05. AIC's level tends to
  P(chi2_1 > 2) = 0.157. Levels at n = 100: AIC 0.169, BIC 0.037; at
  n = 1000: AIC 0.158, BIC 0.0088; adjusted R^2 stays near 0.32.
- Degree problem: truth 1 - 2x + 3x^3 at 40 equally spaced x in [-1, 1],
  noise sd 0.6. One sample (seed 2521): AIC, BIC, and leave-one-out choose
  degree 3, adjusted R^2 degree 4; the fresh error is least at degree 3
  (0.375). Over 3000 samples (seed 2510): the fraction picking degree 3 is
  0.455 (adjusted R^2), 0.692 (AIC), 0.717 (leave-one-out), 0.903 (BIC);
  the mean fresh error of the chosen model is 0.416, 0.409, 0.407, 0.401
  against the noise floor 0.36.
- Closed forms with orthonormal columns: beta-hat = (3.0, -1.2, 0.4, 0.9),
  lambda 2: ridge (1.00, -0.40, 0.13, 0.30), lasso (2.0, -0.2, 0, 0), best
  subset (3.0, 0, 0, 0). Two standardised predictors, correlation 0.95,
  n = 20: d^2 = 39 and 1; at lambda 1 the shrink factors are 0.975 and
  0.5. Total MSE at sigma^2 = 1: least squares 1.026; beta = (1, 1), lambda
  1: 0.276; beta = (1, -1), lambda 1: 0.774, lambda 5: 1.437.
- Choosing lambda: a distance in km (sum of squares 100) against metres
  (sum of squares 10^8) at lambda 50 keeps 0.667 against 0.9999995 of the
  coefficient. Ridge on n = 50, p = 30 correlated predictors, noise sd 2,
  six real coefficients (seed 2552): leave-one-out score 11.01 at lambda 0.1,
  11.32 at lambda 1000, minimum 7.30 at lambda 12.6 (effective degrees of
  freedom 20.9, counting the intercept; checked against 50 brute-force
  refits); GCV is minimal at the same lambda, 12.6 (7.37). Ten-fold
  scores (fold seed 2560): minimum 7.90 (standard error 1.09) at lambda
  19.95; the one-standard-error choice is lambda 79.4 with score 8.93.
  Fresh error on 200,000 rows (seed 2561): near-OLS 11.51, minimum choice
  6.00, one-standard-error choice 6.20, all-shrunk 9.23.
- Leaks: autoregressive series with coefficient 0.95 (500 series, seed
  2570), prediction by the mean of the 3 nearest training times. Random
  5-fold error 0.814; forward chaining 8.12; the true error forecasting
  the next 20 steps 8.20. Patients: 100 patients, 5 scans each, 5-dimensional
  fingerprint, patient-level response sd 1, scan noise 0.5, nearest
  neighbour (60 data sets, seed 2571): random folds 1.077, patient folds
  2.525 (theory 2 x (1 + 0.25) = 2.5). Screening 10 of 1000 noise predictors
  on 50 rows, 5 folds (200 data sets, seed 2572): screening before the
  split 0.547, inside each training fold 1.369, floor 1.
- Past the interpolation threshold: n = 50, signal in the first feature,
  beta = e_1, sigma = 1, so ||beta|| = 1. Risk sigma^2 p / (n - p - 1) for
  p < n - 1 and ||beta||^2 (1 - n/p) + sigma^2 n / (p - n - 1) for p > n + 1:
  1.04 at p = 25, 4.44 at 40, 1.52 at 100, 1.09 at 200; the second branch
  is always above 1 = ||beta||^2, the risk of predicting zero. Simulation,
  400 designs per p (seed 2580), within a few per cent away from the peak.
"""

from manim import *
from scipy import stats

import kit
from kit import theme as th

# Computed numbers -------------------------------------------------------------

# Shared test bed for the first two themes: a smooth wavy signal -------------
SIG = 0.3
N = 20
XG = np.linspace(0, 1, N)
FSIN = np.sin(2 * np.pi * XG)


def basis(x, d):
    """Polynomial columns 1, z, ..., z^d in z = 2x - 1 (better conditioned than x)."""
    return np.vander(2 * np.asarray(x) - 1, d + 1, increasing=True)


def hat_poly(d):
    X = basis(XG, d)
    return X @ np.linalg.solve(X.T @ X, X.T)


HATS = {d: hat_poly(d) for d in range(1, 10)}
DIAG_I = 9  # observation shown on the "follows its own response" slides

# One illustrative sample (seed 2501) for the foundation picture.
_r = kit.rng(2501)
Y_ONE = FSIN + SIG * _r.normal(size=N)

# Expected training and fresh error at the same points: 20,000 samples (seed 2502).
_r = kit.rng(2502)
_Y = FSIN + SIG * _r.normal(size=(20000, N))
_Ys = FSIN + SIG * _r.normal(size=(20000, N))
TRAIN_ERR, FRESH_ERR = {}, {}
for _d, _H in HATS.items():
    _Yh = _Y @ _H.T
    TRAIN_ERR[_d] = float(np.mean((_Y - _Yh) ** 2))
    FRESH_ERR[_d] = float(np.mean((_Ys - _Yh) ** 2))
OPT_SIM = {d: FRESH_ERR[d] - TRAIN_ERR[d] for d in HATS}
OPT_PRED = {d: 2 * SIG**2 * np.trace(HATS[d]) / N for d in HATS}
CP_CURVE = {d: TRAIN_ERR[d] + OPT_PRED[d] for d in HATS}

# Scatter of one fitted value against its own response (seed 2503).
_r = kit.rng(2503)
_Yc = FSIN + SIG * _r.normal(size=(150, N))
SCAT = {d: ((_Yc[:, DIAG_I]), (_Yc @ HATS[d].T)[:, DIAG_I]) for d in (1, 9)}
_Yb = FSIN + SIG * _r.normal(size=(20000, N))
SLOPE = {}
for _d in (1, 9):
    _yh = (_Yb @ HATS[_d].T)[:, DIAG_I]
    SLOPE[_d] = float(np.cov(_Yb[:, DIAG_I], _yh)[0, 1] / np.var(_Yb[:, DIAG_I], ddof=1))
S_DIAG = {d: float(HATS[d][DIAG_I, DIAG_I]) for d in (1, 3, 9)}

# Ridge on the degree-9 basis, standardised columns, unpenalised intercept.
_X9 = basis(XG, 9)[:, 1:]
_X9 = (_X9 - _X9.mean(0)) / (_X9 - _X9.mean(0)).std(0)
SV2 = np.linalg.svd(_X9, compute_uv=False) ** 2


def ridge_df(lam):
    return float(1 + np.sum(SV2 / (SV2 + lam)))


def ridge_S(lam):
    return np.ones((N, N)) / N + _X9 @ np.linalg.solve(_X9.T @ _X9 + lam * np.eye(9), _X9.T)


RIDGE_LAMS = [0.0, 0.1, 1.0, 10.0, 100.0]
_r = kit.rng(2504)
_Y = FSIN + SIG * _r.normal(size=(20000, N))
_Ys = FSIN + SIG * _r.normal(size=(20000, N))
RIDGE_OPT = {}
for _l in RIDGE_LAMS:
    _Yh = _Y @ ridge_S(_l).T
    RIDGE_OPT[_l] = float(np.mean((_Ys - _Yh) ** 2) - np.mean((_Y - _Yh) ** 2))

# Lasso with an orthonormal design (seed 2505).
_r = kit.rng(2505)
_Q, _ = np.linalg.qr(_r.normal(size=(40, 10)))
_beta = np.array([3, 2, 1.5, 0, 0, 0, 0, 0, 0, 0.0])
_Y = _Q @ _beta + _r.normal(size=(20000, 40))
_bh = _Y @ _Q
LASSO_ROWS = []
for _t in (0.5, 1.0, 1.5, 2.0):
    _b = np.sign(_bh) * np.maximum(np.abs(_bh) - _t, 0)
    _Yh = _b @ _Q.T
    _cov = np.sum((_Yh - _Yh.mean(0)) * (_Y - _Y.mean(0))) / (len(_Y) - 1)
    LASSO_ROWS.append((_t, float((_b != 0).sum(1).mean()), float(_cov)))

# Theme B: criteria as significance tests ------------------------------------
M45 = 45  # n - p - 2 for n = 50, p = 3
THRESH = {
    "adj": 1.0,
    "aic": M45 * (np.exp(2 / 50) - 1),
    "bic": M45 * (50 ** (1 / 50) - 1),
    "f5": float(stats.f.ppf(0.95, 1, M45)),
}
LEVEL = {k: float(stats.f.sf(v, 1, M45)) for k, v in THRESH.items()}


def level_at(n, rule, p=3):
    m = n - p - 2
    thr = {"adj": 1.0, "aic": m * (np.exp(2 / n) - 1), "bic": m * (n ** (1 / n) - 1)}[rule]
    return float(stats.f.sf(thr, 1, m))


# Polynomial-degree problem: cubic truth, n = 40 (single sample seed 2521).
NP, SP = 40, 0.6
XP = np.linspace(-1, 1, NP)


def f_cubic(x):
    return 1 - 2 * np.asarray(x) + 3 * np.asarray(x) ** 3


FP = f_cubic(XP)
HP = {}
for _d in range(1, 7):
    _X = np.vander(XP, _d + 1)
    HP[_d] = _X @ np.linalg.solve(_X.T @ _X, _X.T)
_DIAGP = {d: np.diag(HP[d]) for d in HP}


def criteria(y):
    tss = np.sum((y - y.mean()) ** 2)
    rows = []
    for d in range(1, 7):
        res = y - HP[d] @ y
        rss = float(res @ res)
        k = d + 2
        rows.append(
            dict(
                d=d,
                rss=rss,
                aic=NP * np.log(rss / NP) + 2 * k,
                bic=NP * np.log(rss / NP) + k * np.log(NP),
                adj=1 - (rss / (NP - d - 1)) / (tss / (NP - 1)),
                loo=float(np.mean((res / (1 - _DIAGP[d])) ** 2)),
                fresh=SP**2 + float(np.mean((HP[d] @ y - FP) ** 2)),
            )
        )
    return rows


Y_POLY = FP + SP * kit.rng(2521).normal(size=NP)
POLY_ROWS = criteria(Y_POLY)
# 3000 repeats (seed 2510): which degree does each criterion pick?
_r = kit.rng(2510)
PICK = {k: np.zeros(7, int) for k in ("adj", "aic", "bic", "loo")}
PICK_FRESH = {k: 0.0 for k in PICK}
_R = 3000
for _ in range(_R):
    _rows = criteria(FP + SP * _r.normal(size=NP))
    for _k in PICK:
        _best = (max if _k == "adj" else min)(_rows, key=lambda z: z[_k])
        PICK[_k][_best["d"]] += 1
        PICK_FRESH[_k] += _best["fresh"]
PICK_FRESH = {k: v / _R for k, v in PICK_FRESH.items()}
PICK_FRAC = {k: v[1:] / _R for k, v in PICK.items()}

# Theme C: penalised fits in closed form ---------------------------------------
BHAT = np.array([3.0, -1.2, 0.4, 0.9])
LAM_C = 2.0
RIDGE_B = BHAT / (1 + LAM_C)
LASSO_B = np.sign(BHAT) * np.maximum(np.abs(BHAT) - LAM_C / 2, 0)
SUBSET_B = np.where(BHAT**2 > LAM_C, BHAT, 0.0)
N_C, RHO = 20, 0.95
D2 = np.array([N_C * (1 + RHO), N_C * (1 - RHO)])  # 39, 1


def ridge_mse(lam, alpha):
    return float(np.sum((lam**2 * np.asarray(alpha) ** 2 + D2) / (D2 + lam) ** 2))


A_STRONG = np.array([np.sqrt(2), 0.0])
A_WEAK = np.array([0.0, np.sqrt(2)])

# Theme D: choosing lambda ----------------------------------------------------
KM_SSQ, M_SSQ, LAM_D = 100.0, 1e8, 50.0
_r = kit.rng(2552)
_n, _p = 50, 30
_Z = 0.6 * _r.normal(size=(_n, 1)) + _r.normal(size=(_n, _p))
Z_MEAN, Z_SD = _Z.mean(0), _Z.std(0)
XR = (_Z - Z_MEAN) / Z_SD
BETA_R = np.zeros(_p)
BETA_R[:6] = [1.5, -1, 1, 0.8, -0.8, 0.6]
YR = XR @ BETA_R + 2.0 * _r.normal(size=_n)
YRC = YR - YR.mean()
LAMS = np.logspace(-1, 3, 41)


def _loo_gcv(lam):
    # The smoother includes the unpenalised intercept (the 1/n term), so the leverages are the true ones.
    S = np.ones((_n, _n)) / _n + XR @ np.linalg.solve(XR.T @ XR + lam * np.eye(_p), XR.T)
    res = YR - S @ YR
    return (
        float(np.mean((res / (1 - np.diag(S))) ** 2)),
        float(np.mean(res**2) / (1 - np.trace(S) / _n) ** 2),
        float(np.trace(S)),
    )


_lg = np.array([_loo_gcv(l) for l in LAMS])
LOO_C, GCV_C, DF_C = _lg[:, 0], _lg[:, 1], _lg[:, 2]
I_LOO, I_GCV = int(LOO_C.argmin()), int(GCV_C.argmin())
_folds = np.arange(_n) % 10
kit.rng(2560).shuffle(_folds)


def _cv10(lam):
    errs = []
    for j in range(10):
        tr, te = _folds != j, _folds == j
        mu, xm = YR[tr].mean(), XR[tr].mean(0)
        Xt = XR[tr] - xm
        b = np.linalg.solve(Xt.T @ Xt + lam * np.eye(_p), Xt.T @ (YR[tr] - mu))
        errs.append(np.mean((YR[te] - mu - (XR[te] - xm) @ b) ** 2))
    return float(np.mean(errs)), float(np.std(errs, ddof=1) / np.sqrt(10))


CV10 = np.array([_cv10(l) for l in LAMS])
I_CV = int(CV10[:, 0].argmin())
_thr = CV10[I_CV, 0] + CV10[I_CV, 1]
I_1SE = max(k for k in range(len(LAMS)) if CV10[k, 0] <= _thr)
_r = kit.rng(2561)
_base = _r.normal(size=(200000, 1))
_Zt = ((0.6 * _base + _r.normal(size=(200000, _p))) - Z_MEAN) / Z_SD
_yt = _Zt @ BETA_R + 2.0 * _r.normal(size=200000)


def fresh_mse(lam):
    mu, xm = YR.mean(), XR.mean(0)
    Xt = XR - xm
    b = np.linalg.solve(Xt.T @ Xt + lam * np.eye(_p), Xt.T @ (YR - mu))
    return float(np.mean((_yt - mu - (_Zt - xm) @ b) ** 2))


FRESH_D = {
    "ols": fresh_mse(1e-6),
    "cv": fresh_mse(LAMS[I_CV]),
    "se": fresh_mse(LAMS[I_1SE]),
    "null": fresh_mse(1e9),
}

# Theme E: leaks -----------------------------------------------------------------
def _ar1(r, n, rho=0.95):
    e = r.normal(size=n)
    y = np.zeros(n)
    for t in range(1, n):
        y[t] = rho * y[t - 1] + e[t]
    return y


def _knn_time(t_train, y_train, t_test, k=3):
    d = np.abs(t_test[:, None] - t_train[None, :])
    return y_train[np.argsort(d, axis=1)[:, :k]].mean(1)


_r = kit.rng(2570)
TS_N = 120
_t = np.arange(TS_N)
_rand, _fwd, _fut = [], [], []
for _ in range(500):
    _y = _ar1(_r, 2 * TS_N)
    _tr_y, _fu = _y[:TS_N], _y[TS_N:]
    _f = np.arange(TS_N) % 5
    _r.shuffle(_f)
    _rand.append(np.mean([np.mean((_tr_y[_f == j] - _knn_time(_t[_f != j], _tr_y[_f != j], _t[_f == j])) ** 2)
                          for j in range(5)]))
    _fwd.append(np.mean([np.mean((_tr_y[m:m + 20] - _knn_time(_t[:m], _tr_y[:m], _t[m:m + 20])) ** 2)
                         for m in range(20, TS_N, 20)]))
    _fut.append(np.mean((_fu[:20] - _knn_time(_t, _tr_y, np.arange(TS_N, TS_N + 20))) ** 2))
TS_RANDOM, TS_FORWARD, TS_FUTURE = float(np.mean(_rand)), float(np.mean(_fwd)), float(np.mean(_fut))
Y_SERIES = _ar1(kit.rng(2573), TS_N)

_r = kit.rng(2571)
_P, _S, _DIM = 100, 5, 5


def _nn1(Xtr, ytr, Xte):
    return ytr[((Xte[:, None, :] - Xtr[None, :, :]) ** 2).sum(2).argmin(1)]


def _patients(r):
    u = r.normal(size=(_P, _DIM))
    b = r.normal(size=_P)
    X = (u[:, None, :] + 0.3 * r.normal(size=(_P, _S, _DIM))).reshape(-1, _DIM)
    y = (b[:, None] + 0.5 * r.normal(size=(_P, _S))).reshape(-1)
    return X, y, np.repeat(np.arange(_P), _S)


def _cv5(X, y, folds):
    return np.mean([np.mean((y[folds == j] - _nn1(X[folds != j], y[folds != j], X[folds == j])) ** 2)
                    for j in range(5)])


_row, _grp = [], []
for _ in range(60):
    _X, _y, _g = _patients(_r)
    _f = np.arange(len(_y)) % 5
    _r.shuffle(_f)
    _row.append(_cv5(_X, _y, _f))
    _gf = np.arange(_P) % 5
    _r.shuffle(_gf)
    _grp.append(_cv5(_X, _y, _gf[_g]))
UNITS_ROW, UNITS_GROUP = float(np.mean(_row)), float(np.mean(_grp))

_r = kit.rng(2572)
_nL, _pL, _mL, _kL = 50, 1000, 10, 5


def _top(A, b):
    return np.argsort(-abs((A - A.mean(0)).T @ (b - b.mean())))[:_mL]


def _screen_cv(X, y, inside, folds):
    keep = _top(X, y)
    errs = []
    for j in range(_kL):
        tr, te = folds != j, folds == j
        cols = _top(X[tr], y[tr]) if inside else keep
        D = lambda A: np.c_[np.ones(len(A)), A]
        b = np.linalg.lstsq(D(X[tr][:, cols]), y[tr], rcond=None)[0]
        errs.append(np.mean((y[te] - D(X[te][:, cols]) @ b) ** 2))
    return np.mean(errs)


_lk, _ok = [], []
for _ in range(200):
    _X, _y = _r.normal(size=(_nL, _pL)), _r.normal(size=_nL)
    _f = np.arange(_nL) % _kL
    _lk.append(_screen_cv(_X, _y, False, _f))
    _ok.append(_screen_cv(_X, _y, True, _f))
LEAKY, PROPER = float(np.mean(_lk)), float(np.mean(_ok))

# Theme F: past the interpolation threshold ------------------------------------
N_F = 50


def mn_risk(p, n=N_F, sig2=1.0, b2=1.0):
    if p < n - 1:
        return sig2 * p / (n - p - 1)
    if p > n + 1:
        return b2 * (1 - n / p) + sig2 * n / (p - n - 1)
    return float("nan")


_r = kit.rng(2580)
MN_SIM = {}
for _p in (5, 10, 20, 30, 40, 60, 70, 100, 150, 200):
    _e = []
    for _ in range(400):
        _X = _r.normal(size=(N_F, _p))
        _y = _X[:, 0] + _r.normal(size=N_F)
        _bh = np.linalg.pinv(_X) @ _y
        _e.append((_bh[0] - 1) ** 2 + np.sum(_bh[1:] ** 2))
    MN_SIM[_p] = float(np.mean(_e))


# Plot helpers -------------------------------------------------------------------


def trace(ax, xs, ys, color, width=th.STROKE_CURVE, dashed=False):
    """A polyline through (x, y) pairs in axes coordinates."""
    m = VMobject()
    m.set_points_as_corners([ax.c2p(x, y) for x, y in zip(xs, ys)])
    m.set_stroke(color=color, width=width)
    m.set_fill(opacity=0)
    return DashedVMobject(m, num_dashes=40, dashed_ratio=0.55) if dashed else m


def pts(ax, xs, ys, color, radius=0.07, opacity=0.9):
    return VGroup(*[Dot(ax.c2p(x, y), radius=radius, color=color, fill_opacity=opacity, stroke_width=0)
                    for x, y in zip(xs, ys)])


def hline(ax, y, x0, x1, color=th.INK_4, width=th.STROKE_HAIRLINE):
    return DashedLine(ax.c2p(x0, y), ax.c2p(x1, y), color=color, stroke_width=width)


def log_labels(ax, ticks, y0=0.0):
    """Tick numbers under a log10 x-axis: `k` stands for 10^k, or pass (x, text)."""
    for tk in ticks:
        x, text = tk if isinstance(tk, tuple) else (tk, f"{10.0 ** tk:g}")
        n = kit.math_label(text, size=th.SIZE_LABEL - 2, color=th.INK_3)
        n.next_to(ax.c2p(x, y0), DOWN, buff=0.16)
        ax.add(n)
    return ax


def axis_nums(ax, ys=(), yfmt="{:g}", edge=False):
    """Number the y-axis at `ys` (kit.axes gives every axis the same decimals).

    With `edge`, also redraw the y-axis at the left edge, for an x-range that straddles zero.
    """
    x0 = ax.x_range[0]
    if edge:
        ax.y_axis.set_opacity(0)
        ax.add(Line(ax.c2p(x0, ax.y_range[0]), ax.c2p(x0, ax.y_range[1]), color=th.INK_3, stroke_width=th.STROKE_AXIS))
        for v in ys:
            p = ax.c2p(x0, v)
            ax.add(Line(p + LEFT * 0.06, p + RIGHT * 0.06, color=th.INK_3, stroke_width=th.STROKE_AXIS))
    for v in ys:
        n = kit.math_label(yfmt.format(v), size=th.SIZE_LABEL - 2, color=th.INK_3)
        n.next_to(ax.c2p(x0, v), LEFT, buff=0.14)
        ax.add(n)
    return ax


def log_xlabel(ax, tex, y0=0.0):
    lab = kit.math_label(tex, size=th.SIZE_LABEL, color=th.INK_3)
    lab.next_to(ax.c2p(ax.x_range[1], y0), DOWN, buff=0.6).align_to(ax.c2p(ax.x_range[1], 0), RIGHT)
    ax.add(lab)
    return ax


def cap(text, **kw):
    """A one-line serif caption with inline maths."""
    return kit.prose(text, size=kw.pop("size", th.SIZE_SMALL), color=kw.pop("color", th.INK_3), width=kw.pop("width", None))


def num(v, nd=2):
    return f"${v:.{nd}f}$"


def bold(v, nd=2, on=False):
    s = f"{v:.{nd}f}"
    return rf"$\mathbf{{{s}}}$" if on else f"${s}$"


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "Model selection and regularisation, the long version. "
                "How do you choose among models without fooling yourself?"
            )
        )
        self.recap()
        self.foundation_fit()
        self.foundation_smoother()
        self.plan()
        # Optimism is a covariance.
        self.optimism_covariance()
        self.follows_response()
        self.trace_rule()
        self.cp_curve()
        self.ridge_df_slide()
        self.ridge_optimism()
        self.lasso_df()
        # Every criterion is a test.
        self.one_more_predictor()
        self.thresholds()
        self.level_by_n()
        self.degree_data()
        self.criteria_table()
        self.who_picks()
        self.pick_vs_predict()
        # Ridge, lasso, and best subset one coordinate at a time.
        self.orthonormal()
        self.ridge_rule()
        self.lasso_rule()
        self.subset_rule()
        self.three_rules()
        self.ridge_directions()
        self.ridge_mse_slide()
        # Choosing the penalty.
        self.units()
        self.standardise()
        self.loo_curve()
        self.gcv_slide()
        self.one_se()
        self.fresh_check()
        # Three leaks.
        self.time_leak()
        self.forward_chaining()
        self.patient_leak()
        self.screening_leak()
        self.inside_the_fold()
        # More parameters than data.
        self.risk_below_n()
        self.interpolation()
        self.min_norm()
        self.exact_risk()
        self.double_descent()
        self.floor()
        self.closing_slide(
            [
                r"Optimism is $2\sigma^2\operatorname{tr}(S)/n$: count effective parameters.",
                r"Each criterion is an $F$ test with its own level.",
                r"Ridge shrinks, best subset selects, the lasso does both.",
                r"Standardise, then choose $\lambda$ by a curve.",
                r"Everything that sees $y$ goes inside the fold.",
            ],
            narration=(
                "Here is what to keep. "
                "The optimism of a fit is two sigma squared over n times the trace of its smoother matrix, so "
                "count effective parameters, not coefficients. "
                "Every selection criterion is an F test in disguise, and each one runs at its own level. "
                "Ridge shrinks every coefficient, best subset keeps or drops each one, and the lasso does a "
                "little of both. "
                "Standardise your predictors, then choose the penalty from a cross-validation curve, "
                "perhaps with the one standard error rule. "
                "Keep time order, repeated units, and every step that looks at the response inside the "
                "training fold. "
                "And when a model has more parameters than data, the risk peaks at the interpolation threshold "
                "and then falls, though in this setting it does not fall below predicting zero. "
                "The next chapter asks how far to trust any one prediction, and what happens when you reach "
                "in and change something."
            ),
            stepping_up=(
                r"The postgraduate lecture shows what AIC, BIC, ridge, and the lasso each estimate. "
                r"The research tier asks when interpolation is benign."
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
                  r"Noise, bias, and variance; training against test error; $k$-fold and leave-one-out "
                  r"cross-validation; AIC and BIC; ridge; and why the lasso hits zero.")
        pg = card("Postgraduate lecture", th.tier_color("postgrad"),
                  r"What each recipe estimates: a predictive risk for AIC, a marginal likelihood for BIC, a "
                  r"Bayes estimate for ridge, an oracle bound for the lasso; and where those claims fail.")
        me = card("This lecture", self.color,
                  r"Fresh ground: optimism as a covariance; criteria as hidden $F$ tests; ridge and the lasso "
                  r"coordinate by coordinate; choosing $\lambda$; three validation leaks; more parameters "
                  r"than data. Basics unfamiliar? Watch the undergraduate slides on optimism, leave-one-out, "
                  r"AIC and BIC, ridge, and the lasso first.",
                  filled=True)
        tallest = max(c[1].height for c in (ug, pg, me)) + 0.6
        for c in (ug, pg, me):
            c[0].stretch_to_fit_height(tallest)
            c[1].align_to(c[0], UP).shift(DOWN * 0.3)
        row = VGroup(ug, pg, me).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        self.place(row)
        with self.narrate(
            "Here is where this lecture sits. "
            "The undergraduate lecture splits prediction error into noise, bias, and variance, estimates test "
            "error by cross-validation, compares models with AIC and BIC, and explains ridge and the lasso. "
            "The postgraduate lecture asks what each of those recipes is estimating: a predictive risk for AIC, "
            "a marginal likelihood for BIC, a Bayes estimate for ridge, and an oracle bound for the lasso. "
            "This lecture covers fresh ground. "
            "It goes into the machinery underneath: why optimism is a covariance, how every criterion hides a "
            "significance test, what ridge and the lasso do to each coefficient, how to choose the penalty, "
            "where validation leaks, and what happens with more parameters than data. "
            "If the basics are unfamiliar, first watch the undergraduate slides on why training error is "
            "optimistic, on leave-one-out from a single fit, on AIC and BIC, and on ridge and the lasso. "
            "Then come back."
        ) as t:
            t.wait_until("The undergraduate lecture splits")
            self.play(FadeIn(ug, shift=UP * 0.1), run_time=0.8)
            t.wait_until("The postgraduate lecture asks")
            self.play(FadeIn(pg, shift=UP * 0.1), run_time=0.8)
            t.wait_until("This lecture covers")
            self.play(FadeIn(me, shift=UP * 0.1), run_time=0.8)

    def foundation_fit(self):
        self.slide("fit-and-fresh", "A fit is judged on fresh data", book_section="s-why-training-error-is-optimistic")
        lo = 2.0  # shift: plotted height = value + lo
        ax = kit.axes([0, 1, 0.5], [0, 4, 1], width=6.2, height=3.7, show_y_axis=False,
                      x_numbers=[0, 0.5, 1], decimals=1, x_label="x")
        xx = np.linspace(0, 1, 200)
        truth = trace(ax, xx, np.sin(2 * np.pi * xx) + lo, th.INK_4, width=2.5, dashed=True)
        dots = pts(ax, XG, Y_ONE + lo, th.INK_2, radius=0.07)
        fits = {}
        for d, col in ((3, self.color), (9, self.colors[1])):
            c = np.linalg.lstsq(basis(XG, d), Y_ONE, rcond=None)[0]
            fits[d] = trace(ax, xx, basis(xx, d) @ c + lo, col, width=3.5)
        plot = VGroup(ax, truth, dots, *fits.values())
        rows = [[f"${d}$", num(TRAIN_ERR[d]), num(FRESH_ERR[d])] for d in (1, 3, 9)]
        tab = kit.table(rows, header=["degree", "training", "fresh"], align="r", size=th.SIZE_SMALL)
        note = cap(r"Mean squared error, averaged over 20,000 samples.", size=th.SIZE_LABEL)
        side = VGroup(tab, note).arrange(DOWN, buff=0.4)
        group = VGroup(plot, side).arrange(RIGHT, buff=0.8)
        self.place(group)
        with self.narrate(
            "Start from scratch, with a fresh example. "
            "Twenty readings of a smooth, wavy signal, each with noise of 0.3. "
            "Fit a polynomial of degree 3, or of degree 9. "
            "Every fit is scored twice: on the data it saw, and on fresh readings taken at the same twenty points. "
            f"Averaged over 20,000 samples, a straight line scores {TRAIN_ERR[1]:.2f} on its own data and "
            f"{FRESH_ERR[1]:.2f} on fresh data. "
            f"Degree 3 scores {TRAIN_ERR[3]:.2f} and {FRESH_ERR[3]:.2f}. "
            f"Degree 9 has the best training score, {TRAIN_ERR[9]:.2f}, and a fresh score of {FRESH_ERR[9]:.2f}, "
            "worse than degree 3. "
            "The training score keeps improving. The fresh score does not."
        ) as t:
            self.play(Create(ax), FadeIn(dots), Create(truth), run_time=1.4)
            t.wait_until("Fit a polynomial")
            self.play(Create(fits[3]), Create(fits[9]), run_time=1.4)
            t.wait_until("Every fit is scored")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.6)
            t.wait_until("Averaged over")
            self.play(FadeIn(VGroup(*tab.cells[1])), FadeIn(note), run_time=0.6)
            t.wait_until("Degree 3 scores")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.6)
            t.wait_until("Degree 9 has")
            self.play(FadeIn(VGroup(*tab.cells[3])), run_time=0.6)

    def foundation_smoother(self):
        self.slide("smoother-matrix", "A fit is a matrix acting on y",
                   book_section="s-the-leave-one-out-shortcut-proved")
        row = HATS[3][DIAG_I]
        base = 0.2
        ax = kit.axes([0, 21, 5], [0, 0.45, 0.1], width=6.4, height=3.3, show_y_axis=False,
                      x_numbers=[1, 5, 10, 15, 20], x_label="j")
        zero = hline(ax, base, 0.3, 20.7, color=th.INK_3, width=th.STROKE_AXIS)
        stems = VGroup()
        for j, w in enumerate(row, start=1):
            col = self.colors[1] if j == DIAG_I + 1 else self.color
            stems.add(Line(ax.c2p(j, base), ax.c2p(j, base + w), color=col, stroke_width=5))
            stems.add(Dot(ax.c2p(j, base + w), radius=0.07, color=col))
        plot = VGroup(ax, zero, stems)
        eq = kit.formula(r"\hat{\mathbf y} = S\,\mathbf y", size=th.SIZE_MATH)
        entry = kit.formula(r"S_{ii} = " + f"{S_DIAG[3]:.2f}", size=th.SIZE_MATH_SMALL, color=self.colors[1])
        what = cap(r"how much $\hat y_i$ follows $y_i$", size=th.SIZE_LABEL)
        side = VGroup(eq, VGroup(entry, what).arrange(DOWN, buff=0.15)).arrange(DOWN, buff=0.7)
        group = VGroup(plot, side).arrange(RIGHT, buff=0.8)
        self.place(group)
        with self.narrate(
            "Every fit in this lecture has one more feature in common. "
            "Its fitted values are a fixed matrix times the responses: y hat equals S times y. "
            "Row i of S says how much each observation contributes to the fit at point i. "
            "Here is that row for the cubic, at observation 10, near the middle of the range. "
            "The weights spread across the whole range, positive near the point and slightly negative at the "
            "far ends. "
            f"The entry on the diagonal, {S_DIAG[3]:.2f}, says how strongly the fitted value follows its own "
            "observation. "
            "For least squares, S is the hat matrix, whose diagonal you met as leverage in the undergraduate "
            "lecture. "
            "Ridge has a different S. "
            "Keep that diagonal in mind, because the next section turns it into a price."
        ) as t:
            self.play(Write(eq), run_time=1.0)
            t.wait_until("Row i of S")
            self.play(Create(ax), Create(zero), run_time=0.8)
            t.wait_until("Here is that row")
            self.play(LaggedStart(*[FadeIn(s) for s in stems], lag_ratio=0.03), run_time=1.6)
            t.wait_until("The entry on the diagonal")
            self.play(FadeIn(entry), FadeIn(what), run_time=0.8)

    def plan(self):
        self.slide("plan", "Six questions", book_section="s-what-you-already-know")
        rows = kit.bullets(
            [
                r"Why does training error flatter by exactly the amount it does?",
                r"Which hidden $F$ test does each selection criterion run?",
                r"What do ridge and the lasso do to each coefficient?",
                r"How do you choose the penalty in practice?",
                r"Where does validation leak?",
                r"What changes when there are more parameters than observations?",
            ],
            size=th.SIZE_BODY,
            width=11.5,
            marker_color=self.color,
        )
        self.place(rows)
        with self.narrate(
            "Six questions organise the rest of the lecture. "
            "First, why does training error flatter a fit by exactly the amount it does? "
            "Second, which hidden significance test does each selection criterion run? "
            "Third, what do ridge and the lasso do to each coefficient, one at a time? "
            "Fourth, how do you choose the penalty in practice? "
            "Fifth, where does validation leak? "
            "Sixth, what changes when a model has more parameters than observations?"
        ) as t:
            for row, frag in zip(rows, ["First, why", "Second, which", "Third, what", "Fourth, how", "Fifth, where",
                                        "Sixth, what"]):
                t.wait_until(frag)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.6)

    # Optimism is a covariance ---------------------------------------------------

    def optimism_covariance(self):
        self.slide("optimism-covariance", "Optimism is a covariance",
                   book_section="s-the-optimism-of-training-error-derived-exactly")
        d = kit.Derivation([
            r"\mathbb{E}[(y_i-\hat y_i)^2] &= \sigma^2 + \mathbb{E}[(\hat y_i-f_i)^2] - 2\operatorname{Cov}(y_i,\hat y_i)",
            r"\mathbb{E}[(y_i^{*}-\hat y_i)^2] &= \sigma^2 + \mathbb{E}[(\hat y_i-f_i)^2]",
        ], size=th.SIZE_MATH_SMALL)
        key = kit.callout(
            "result",
            kit.formula(r"\mathrm{Err}_{\mathrm{in}} - \overline{\mathrm{err}} = \frac{2}{n}\sum_{i=1}^{n}"
                        r"\operatorname{Cov}(y_i,\hat y_i)", size=th.SIZE_MATH_SMALL),
            "advanced", title="The optimism of the training error", width=10.5)
        note = cap(r"$f_i = f(x_i)$; $y_i^{*}$ is a fresh response at the same $x_i$.", size=th.SIZE_LABEL)
        col = VGroup(d, note, key).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "Here is the exact size of the optimism, with no approximation. "
            "Take one observation. "
            "Its expected training error is the noise, plus the squared distance of the fit from the truth, "
            "minus twice the covariance between the observation and its own fitted value. "
            "A fresh response at the same point has no such covariance, so its error is the first two terms only. "
            "Subtract, and average over the points. "
            "The optimism is two over n times the sum of those covariances. "
            "It needs only independent errors with a common variance. "
            "So optimism measures one thing: how closely each fitted value follows the observation it is "
            "trying to predict."
        ) as t:
            self.play(d.show(0), run_time=1.2)
            t.wait_until("A fresh response")
            self.play(d.show(1), FadeIn(note), run_time=1.0)
            t.wait_until("Subtract, and average")
            self.play(FadeIn(key, shift=UP * 0.1), run_time=1.0)

    def follows_response(self):
        self.slide("follows-response", "How closely the fit follows its own response",
                   book_section="s-the-optimism-of-training-error-derived-exactly")
        panels = VGroup()
        extras, yls = [], []
        for d_, col in ((1, self.color), (9, self.colors[1])):
            xs, ys = SCAT[d_]
            ax = kit.axes([-0.8, 1.0, 0.4], [0, 1.0, 0.5], width=4.9, height=3.4, show_y_axis=False,
                          x_numbers=[-0.4, 0.0, 0.4, 0.8], decimals=1, x_label=r"y_i")
            diag = DashedLine(ax.c2p(-0.4, 0.0), ax.c2p(0.6, 1.0), color=th.INK_4, stroke_width=th.STROKE_HAIRLINE)
            dots = pts(ax, xs, ys + 0.4, col, radius=0.045, opacity=0.7)
            xm, ym = xs.mean(), ys.mean()
            sl = SLOPE[d_]
            fit_line = Line(ax.c2p(-0.6, ym + 0.4 + sl * (-0.6 - xm)), ax.c2p(0.8, ym + 0.4 + sl * (0.8 - xm)),
                            color=th.INK, stroke_width=3.5)
            tag = kit.prose(rf"degree {d_}: slope $S_{{ii}} = {SLOPE[d_]:.2f}$", size=th.SIZE_LABEL, color=th.INK_2,
                            width=None)
            yl = cap(r"$\hat y_i$", size=th.SIZE_LABEL)
            yl.next_to(ax.c2p(-0.8, 1.0), UP, buff=0.12)
            panel = VGroup(VGroup(ax, diag, dots, fit_line, yl), tag).arrange(DOWN, buff=0.3)
            panels.add(panel)
            extras.append((ax, diag, dots, fit_line, tag))
            yls.append(yl)
        panels.arrange(RIGHT, buff=0.7)
        self.place(panels)
        (ax1, dg1, d1, f1, t1), (ax2, dg2, d2, f2, t2) = extras
        yl1, yl2 = yls
        with self.narrate(
            "To see that covariance, fix one point and draw 150 fresh samples. "
            "Each dot has the response at that point on the horizontal axis, and the fitted value there on the "
            "vertical axis. "
            "The dashed line is a memoriser, whose fit equals the response. "
            f"For a straight line the cloud is almost flat, with slope {SLOPE[1]:.2f}: the fit hardly listens to "
            "a single reading. "
            f"For degree 9 the cloud tilts, with slope {SLOPE[9]:.2f}: the fit follows the observation much "
            "more closely. "
            "That slope is the diagonal entry of S, and the covariance is σ² times it."
        ) as t:
            self.play(Create(ax1), Create(ax2), Create(dg1), Create(dg2), run_time=1.0)
            t.wait_until("Each dot has")
            self.play(FadeIn(d1), FadeIn(d2), FadeIn(yl1), FadeIn(yl2), run_time=1.4)
            t.wait_until("For a straight line")
            self.play(Create(f1), FadeIn(t1), run_time=1.0)
            t.wait_until("For degree 9")
            self.play(Create(f2), FadeIn(t2), run_time=1.0)

    def trace_rule(self):
        self.slide("trace-rule", "For a linear fit, optimism is 2σ² tr(S) / n",
                   book_section="s-the-optimism-of-training-error-derived-exactly")
        f = kit.formula(r"\mathrm{Err}_{\mathrm{in}} - \overline{\mathrm{err}} = \frac{2\sigma^2}{n}\operatorname{tr}(S)"
                        r"\qquad \operatorname{tr}(H) = p", size=th.SIZE_MATH_SMALL)
        degs = (1, 3, 5, 9)
        rows = [[f"${d}$", f"${d + 1}$", num(OPT_PRED[d], 3), num(OPT_SIM[d], 3)] for d in degs]
        tab = kit.table(rows, header=["degree", r"$\operatorname{tr}(S)$", "predicted", "simulated"], align="r",
                        size=th.SIZE_SMALL)
        col = VGroup(f, tab).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "For a linear fit the covariances are σ² times the diagonal of S, so the optimism is two σ² over n "
            "times the trace of S. "
            "The trace is the effective number of parameters. "
            "For least squares with p columns, it equals p exactly. "
            f"Check by simulation, with σ equal to 0.3 and 20 points. A straight line has trace 2, and "
            f"predicted optimism {OPT_PRED[1]:.3f}. The simulated gap is {OPT_SIM[1]:.3f}. "
            f"Degree 3 predicts {OPT_PRED[3]:.3f} and measures {OPT_SIM[3]:.3f}. "
            f"Degree 9 predicts {OPT_PRED[9]:.3f} and measures {OPT_SIM[9]:.3f}. "
            "The formula is not a rule of thumb. It is exact on average."
        ) as t:
            self.play(Write(f), run_time=1.4)
            t.wait_until("The trace is")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.6)
            t.wait_until("Check by simulation")
            self.play(FadeIn(VGroup(*tab.cells[1])), run_time=0.6)
            t.wait_until("Degree 3 predicts")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.6)
            t.wait_until("Degree 9 predicts")
            self.play(FadeIn(VGroup(*tab.cells[3], *tab.cells[4])), run_time=0.6)

    def cp_curve(self):
        self.slide("cp-curve", "Training error plus optimism",
                   book_section="s-the-optimism-of-training-error-derived-exactly")
        ds = list(range(1, 10))
        ax = kit.axes([1, 9, 1], [0, 0.4, 0.1], width=7.2, height=3.9, x_numbers=ds, x_label="degree")
        axis_nums(ax, ys=[0, 0.1, 0.2, 0.3, 0.4], yfmt="{:.1f}")
        train = trace(ax, ds, [TRAIN_ERR[d] for d in ds], th.INK_3, width=3.5)
        fresh = trace(ax, ds, [FRESH_ERR[d] for d in ds], self.colors[1], width=7)
        corr = trace(ax, ds, [CP_CURVE[d] for d in ds], self.color, width=3.5)
        best = kit.vline(ax, 3, FRESH_ERR[3], color=th.INK_4)
        leg = kit.legend([(r"\text{training error}", th.INK_3), (r"\text{training + optimism}", self.color),
                          (r"\text{fresh error}", self.colors[1])])
        group = VGroup(VGroup(ax, train, fresh, corr, best), leg).arrange(RIGHT, buff=0.6)
        self.place(group)
        with self.narrate(
            "Add the optimism back to the training error and you have Mallows' C p. "
            "Here are three curves for degrees 1 to 9. "
            "Training error only falls. "
            f"The fresh error falls to a minimum at degree 3, {FRESH_ERR[3]:.2f}, and then rises. "
            "The corrected training error sits almost exactly on top of it, and it is smallest at degree 3 too. "
            "You cannot see the fresh curve in practice. "
            "You can see the corrected one, provided you know the noise variance or can estimate it from a large "
            "model."
        ) as t:
            self.play(Create(ax), run_time=0.8)
            t.wait_until("Training error only")
            self.play(Create(train), FadeIn(leg[0]), run_time=1.2)
            t.wait_until("The fresh error")
            self.play(Create(fresh), FadeIn(leg[2]), Create(best), run_time=1.4)
            t.wait_until("The corrected training")
            self.play(Create(corr), FadeIn(leg[1]), run_time=1.4)

    def ridge_df_slide(self):
        self.slide("ridge-df", "Ridge has fractional degrees of freedom",
                   book_section="s-the-optimism-of-training-error-derived-exactly")
        f = kit.formula(r"\operatorname{tr}(S_\lambda) = 1 + \sum_{j=1}^{9}\frac{d_j^2}{d_j^2+\lambda}",
                        size=th.SIZE_MATH_SMALL)
        ax = kit.axes([-3, 2, 1], [0, 10, 2], width=7.0, height=3.2)
        log_labels(ax, [-3, -2, -1, 0, 1, 2])
        axis_nums(ax, ys=[0, 2, 4, 6, 8, 10], edge=True)
        log_xlabel(ax, r"\lambda")
        ls = np.linspace(-3, 2, 120)
        curve = trace(ax, ls, [ridge_df(10.0 ** v) for v in ls], self.color)
        marks = VGroup()
        for lam in (0.1, 1.0, 100.0):
            x, y = np.log10(lam), ridge_df(lam)
            tag = kit.math_label(f"{y:.2f}", size=th.SIZE_LABEL, color=self.colors[1])
            tag.next_to(ax.c2p(x, y), UP, buff=0.2)
            marks.add(VGroup(Dot(ax.c2p(x, y), radius=0.08, color=self.colors[1]), tag))
        left = cap(r"10 at $\lambda=0$", size=th.SIZE_LABEL, color=self.colors[1])
        left.next_to(ax.c2p(-3, 10), RIGHT, buff=0.2)
        plot = VGroup(ax, curve, marks, left)
        col = VGroup(f, plot).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "Ridge is also a linear smoother, so the same accounting applies. "
            "Write d j for the singular values of the standardised design. "
            "The trace of S is one for the intercept, plus the sum of d j squared over d j squared plus λ. "
            "Each direction contributes a number between 0 and 1: near 1 when the data pin it down, near 0 "
            "when the penalty overwhelms it. "
            f"On the degree 9 basis, the effective number of parameters is 10 at λ equal to zero, "
            f"{ridge_df(1.0):.1f} at λ equal to 1, and {ridge_df(100.0):.1f} at λ equal to 100. "
            "Turning λ up slides you smoothly along the complexity axis, which least squares can only move "
            "in whole steps."
        ) as t:
            self.play(Write(f), run_time=1.2)
            t.wait_until("Each direction contributes")
            self.play(Create(ax), run_time=0.8)
            self.play(Create(curve), FadeIn(left), run_time=1.6)
            t.wait_until("On the degree 9")
            self.play(LaggedStart(*[FadeIn(m) for m in marks], lag_ratio=0.5), run_time=1.6)

    def ridge_optimism(self):
        self.slide("ridge-optimism", "The accounting survives the penalty",
                   book_section="s-the-optimism-of-training-error-derived-exactly")
        rows = [[num(l, 1) if l else "$0$", num(ridge_df(l)), num(2 * SIG**2 * ridge_df(l) / N, 3),
                 num(RIDGE_OPT[l], 3)] for l in RIDGE_LAMS]
        tab = kit.table(rows, header=[r"$\lambda$", r"$\operatorname{tr}(S_\lambda)$", "predicted", "simulated"],
                        align="r", size=th.SIZE_SMALL)
        warn = kit.callout("warning", r"Counting all 10 coefficients would overcharge every ridge fit.", "advanced",
                           width=9.0, size=th.SIZE_SMALL)
        col = VGroup(tab, warn).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "Check it with the penalty switched on. "
            "Simulate 20,000 samples and fit ridge at five values of λ. "
            f"At λ equal to 0.1, the trace is {ridge_df(0.1):.2f}, the predicted optimism is "
            f"{2 * SIG**2 * ridge_df(0.1) / N:.3f}, and the simulated gap is {RIDGE_OPT[0.1]:.3f}. "
            f"At λ equal to 1, they are {2 * SIG**2 * ridge_df(1.0) / N:.3f} and {RIDGE_OPT[1.0]:.3f}. "
            f"At λ equal to 100, they are {2 * SIG**2 * ridge_df(100.0) / N:.3f} and {RIDGE_OPT[100.0]:.3f}. "
            "So Mallows' C p, and AIC, work for ridge, provided you count effective degrees of freedom. "
            "Counting all 10 coefficients would overcharge every ridge fit."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.6)
            t.wait_until("At λ equal to 0.1")
            self.play(FadeIn(VGroup(*tab.cells[1], *tab.cells[2])), run_time=0.8)
            t.wait_until("At λ equal to 1,")
            self.play(FadeIn(VGroup(*tab.cells[3])), run_time=0.6)
            t.wait_until("At λ equal to 100")
            self.play(FadeIn(VGroup(*tab.cells[4], *tab.cells[5])), run_time=0.8)
            t.wait_until("So Mallows")
            self.play(FadeIn(warn, shift=UP * 0.1), run_time=0.8)

    def lasso_df(self):
        self.slide("lasso-df", "The lasso pays for its nonzero coefficients",
                   book_section="s-the-optimism-of-training-error-derived-exactly")
        rows = [[num(t_, 1), num(nz), num(cv)] for t_, nz, cv in LASSO_ROWS]
        tab = kit.table(rows, header=["threshold", "nonzero count", r"$\sum\operatorname{Cov}/\sigma^2$"],
                        align="r", size=th.SIZE_SMALL)
        note = cap(r"40 observations, 10 orthonormal predictors, 3 real. Averages over 20,000 samples.",
                   size=th.SIZE_LABEL)
        col = VGroup(tab, note).arrange(DOWN, buff=0.5)
        self.place(col)
        r1 = LASSO_ROWS[1]
        r3 = LASSO_ROWS[3]
        with self.narrate(
            "The lasso is not linear in y, so there is no matrix S. "
            "The covariance can still be measured. "
            "Take an orthonormal design with 40 observations and 10 predictors, three of them real. "
            "The lasso shrinks each least-squares coefficient towards zero and cuts the small ones to zero. "
            "Measure the covariance between the fit and the data over 20,000 samples, divided by σ², and "
            "compare it with the average number of nonzero coefficients. "
            f"At a threshold of 1, those are {r1[2]:.2f} and {r1[1]:.2f}. "
            f"At a threshold of 2, they are {r3[2]:.2f} and {r3[1]:.2f}. "
            "The count of nonzero coefficients is an unbiased estimate of the lasso's degrees of freedom. "
            "That is why a penalty of 2 per selected variable works for it. "
            "The count includes the false positives the lasso lets in."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(note), run_time=0.8)
            t.wait_until("Measure the covariance")
            self.play(FadeIn(VGroup(*tab.cells[1], *tab.cells[2], *tab.cells[3], *tab.cells[4])), run_time=1.4)
            t.wait_until("At a threshold of 1")
            self.play(FadeIn(kit.mark(VGroup(*tab.cells[2]))), run_time=0.6)
            t.wait_until("At a threshold of 2")
            self.play(FadeIn(kit.mark(VGroup(*tab.cells[4]))), run_time=0.6)

    # Every criterion is a test -----------------------------------------------------

    def one_more_predictor(self):
        self.slide("one-more-predictor", "One more predictor, one F statistic",
                   book_section="s-what-each-criterion-charges-for-one-more-predictor")
        d = kit.Derivation([
            r"\frac{\mathrm{RSS}_0}{\mathrm{RSS}_1} &= 1 + \frac{F}{m}, \qquad m = n - p - 2",
            r"\text{AIC keeps it} &\iff n\ln\!\Bigl(1 + \frac{F}{m}\Bigr) > 2",
            r"&\iff F > m\,\bigl(e^{2/n} - 1\bigr)",
        ], size=th.SIZE_MATH_SMALL)
        rows = kit.bullets([
            r"Adjusted $R^2$ keeps the predictor when $F > 1$.",
            r"BIC swaps the 2 for $\ln n$: it keeps it when $F > m\,(n^{1/n} - 1)$.",
        ], size=th.SIZE_SMALL, width=10.5, marker_color=self.color)
        col = VGroup(d, rows).arrange(DOWN, buff=0.6, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Compare two nested models: the smaller has p predictors, and the larger adds one. "
            "Let m be n minus p minus 2. "
            "The usual F statistic for the extra predictor satisfies RSS zero over RSS one equals 1 plus F over m. "
            "Under normal errors, AIC keeps the extra predictor when n times the log of that ratio exceeds 2. "
            "Rearranged, that is F greater than m times e to the power 2 over n, minus 1. "
            "Adjusted R squared keeps the predictor when F exceeds 1. "
            "BIC swaps the 2 for the log of n. "
            "So every criterion has the same form: keep the predictor when F passes a threshold. "
            "Only the threshold differs."
        ) as t:
            self.play(d.show(0), run_time=1.2)
            t.wait_until("Under normal errors")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("Rearranged")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("Adjusted R squared")
            self.play(FadeIn(rows[0], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("BIC swaps")
            self.play(FadeIn(rows[1], shift=RIGHT * 0.15), run_time=0.6)

    def thresholds(self):
        self.slide("thresholds", "Each criterion is a test at some level",
                   book_section="s-what-each-criterion-charges-for-one-more-predictor")
        ax = kit.axes([0, 8, 1], [0, 1.0, 0.5], width=6.6, height=3.5, show_y_axis=False,
                      x_numbers=[0, 2, 4, 6, 8], x_label="F")
        dens = kit.density(ax, lambda v: min(stats.f.pdf(v, 1, M45), 1.0), x_range=[0.1, 8], color=th.INK_3,
                           fill_opacity=0.0)
        order = ["adj", "aic", "bic", "f5"]
        cols = {"adj": self.colors[3], "aic": self.colors[1], "bic": self.color, "f5": self.colors[2]}
        names = {"adj": r"adjusted $R^2$", "aic": "AIC", "bic": "BIC", "f5": r"$F$ test, 5\%"}
        tails, lines = {}, {}
        for k in order:
            tails[k] = kit.tail(ax, dens.curve, THRESH[k], 8, color=cols[k], opacity=0.22)
            lines[k] = kit.vline(ax, THRESH[k], 0.45, color=cols[k], stroke=3)
        rows = [[names[k], num(THRESH[k]), num(LEVEL[k], 3 if LEVEL[k] < 0.1 else 2)] for k in order]
        tab = kit.table(rows, header=["rule", "keep if $F >$", "level"], align=["l", "r", "r"], size=th.SIZE_SMALL)
        for k, r in zip(order, tab.cells[1:]):
            r[0].set_color(cols[k])
        group = VGroup(VGroup(ax, dens, *tails.values(), *lines.values()), tab).arrange(RIGHT, buff=0.7)
        self.place(group)
        with self.narrate(
            "Take 50 observations and 3 predictors, so m is 45. "
            "Here is the F distribution when the extra predictor is useless. "
            f"Adjusted R squared keeps a predictor when F exceeds 1. That happens about one time in three: a "
            f"level of {LEVEL['adj']:.2f}. "
            f"AIC's threshold is {THRESH['aic']:.2f}, a level of {LEVEL['aic']:.2f}. "
            f"BIC's is {THRESH['bic']:.2f}, a level of {LEVEL['bic']:.3f}. "
            f"The textbook F test at 5 percent uses {THRESH['f5']:.2f}. "
            "So AIC and adjusted R squared are not wrong. They are lenient tests, and at this sample size BIC "
            "is close to the conventional one."
        ) as t:
            self.play(Create(ax), Create(dens.curve), FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=1.4)
            t.wait_until("Adjusted R squared keeps")
            self.play(Create(lines["adj"]), FadeIn(tails["adj"]), FadeIn(VGroup(*tab.cells[1])), run_time=1.0)
            t.wait_until("AIC's threshold")
            self.play(Create(lines["aic"]), FadeIn(tails["aic"]), FadeIn(VGroup(*tab.cells[2])), run_time=1.0)
            t.wait_until("BIC's is")
            self.play(Create(lines["bic"]), FadeIn(tails["bic"]), FadeIn(VGroup(*tab.cells[3])), run_time=1.0)
            t.wait_until("The textbook F test")
            self.play(Create(lines["f5"]), FadeIn(tails["f5"]), FadeIn(VGroup(*tab.cells[4])), run_time=1.0)

    def level_by_n(self):
        self.slide("level-by-n", "Only BIC's level shrinks as n grows",
                   book_section="s-what-each-criterion-charges-for-one-more-predictor")
        lo, hi = 1.0, 4.0
        ax = kit.axes([lo, hi, 1], [0, 0.4, 0.1], width=7.0, height=3.8)
        log_labels(ax, [(1, "10"), (2, "100"), (3, "1000"), (4, "10000")])
        axis_nums(ax, ys=[0, 0.1, 0.2, 0.3, 0.4], yfmt="{:.1f}")
        log_xlabel(ax, "n")
        ns = np.unique(np.round(np.logspace(lo, hi, 70)).astype(int))
        cols = {"adj": self.colors[3], "aic": self.colors[1], "bic": self.color}
        curves = {k: trace(ax, np.log10(ns), [level_at(int(n_), k) for n_ in ns], cols[k]) for k in cols}
        leg = kit.legend([(r"\text{adjusted } R^2", cols["adj"]), (r"\text{AIC}", cols["aic"]),
                          (r"\text{BIC}", cols["bic"])])
        limit = hline(ax, stats.chi2.sf(2, 1), lo, hi, color=th.INK_4)
        group = VGroup(VGroup(ax, limit, *curves.values()), leg).arrange(RIGHT, buff=0.6)
        self.place(group)
        with self.narrate(
            "Watch what happens as the sample grows. "
            f"Adjusted R squared stays near {level_at(1000, 'adj'):.2f}. "
            f"AIC settles at {stats.chi2.sf(2, 1):.3f}, the chance that a chi-square variable with one degree "
            "of freedom exceeds 2. "
            "BIC's threshold is about the log of n, which grows without bound, so its level falls. "
            f"It is {level_at(100, 'bic'):.3f} at n equal to 100, and {level_at(1000, 'bic'):.4f} at n equal to "
            "1000. "
            "This is the whole story of consistency in one picture. "
            "The postgraduate lecture draws the same contrast with chi-square levels, which are a little smaller at "
            "small n. "
            "A fixed threshold lets a useless predictor in for ever. A growing threshold eventually stops it."
        ) as t:
            self.play(Create(ax), run_time=0.8)
            t.wait_until("Adjusted R squared stays")
            self.play(Create(curves["adj"]), FadeIn(leg[0]), run_time=1.2)
            t.wait_until("AIC settles")
            self.play(Create(curves["aic"]), Create(limit), FadeIn(leg[1]), run_time=1.4)
            t.wait_until("BIC's threshold")
            self.play(Create(curves["bic"]), FadeIn(leg[2]), run_time=1.6)

    def degree_data(self):
        self.slide("degree-data", "A cubic truth and a noisy sample",
                   book_section="s-a-worked-example-choosing-a-polynomial-degree")
        lo = 0.6
        ax = kit.axes([-1, 1, 1], [0, 3.4, 1], width=6.8, height=3.9, show_y_axis=False,
                      x_numbers=[-1, 0, 1], x_label="x")
        xx = np.linspace(-1, 1, 200)
        truth = trace(ax, xx, f_cubic(xx) + lo, th.INK_4, width=2.5, dashed=True)
        dots = pts(ax, XP, Y_POLY + lo, th.INK_2, radius=0.06)
        fits = {}
        cols = {1: self.colors[2], 3: self.color, 6: self.colors[1]}
        for d_, col in cols.items():
            c = np.polyfit(XP, Y_POLY, d_)
            fits[d_] = trace(ax, xx, np.polyval(c, xx) + lo, col, width=3.5)
        leg = kit.legend([(r"\text{degree 1}", cols[1]), (r"\text{degree 3}", cols[3]), (r"\text{degree 6}", cols[6]),
                          (r"\text{true curve}", th.INK_4)])
        group = VGroup(VGroup(ax, truth, dots, *fits.values()), leg).arrange(RIGHT, buff=0.6)
        self.place(group)
        with self.narrate(
            "Here is a model choice with a known answer. "
            "The truth is a cubic, and you see 40 points with noise of 0.6. "
            "The candidates are polynomials of degree 1 to 6. "
            "A straight line misses the bend. "
            "Degree 3 follows the truth. "
            "Degree 6 adds three useless terms, and bends a little near the ends. "
            "Because the true curve is known, there is a referee: the error on fresh responses at the same 40 "
            "points, which we can compute exactly. "
            "Which degree would each criterion choose?"
        ) as t:
            self.play(Create(ax), FadeIn(dots), Create(truth), run_time=1.4)
            t.wait_until("A straight line")
            self.play(Create(fits[1]), FadeIn(leg[0]), run_time=1.0)
            t.wait_until("Degree 3 follows")
            self.play(Create(fits[3]), FadeIn(leg[1]), FadeIn(leg[3]), run_time=1.0)
            t.wait_until("Degree 6 adds")
            self.play(Create(fits[6]), FadeIn(leg[2]), run_time=1.0)

    def criteria_table(self):
        self.slide("criteria-table", "Every criterion on the same six fits",
                   book_section="s-a-worked-example-choosing-a-polynomial-degree")
        best = {
            "aic": min(POLY_ROWS, key=lambda r: r["aic"])["d"],
            "bic": min(POLY_ROWS, key=lambda r: r["bic"])["d"],
            "adj": max(POLY_ROWS, key=lambda r: r["adj"])["d"],
            "loo": min(POLY_ROWS, key=lambda r: r["loo"])["d"],
            "fresh": min(POLY_ROWS, key=lambda r: r["fresh"])["d"],
        }
        rows = []
        for r in POLY_ROWS:
            rows.append([
                f"${r['d']}$", num(r["rss"], 2),
                bold(r["aic"], 1, best["aic"] == r["d"]), bold(r["bic"], 1, best["bic"] == r["d"]),
                bold(r["adj"], 3, best["adj"] == r["d"]), bold(r["loo"], 3, best["loo"] == r["d"]),
                bold(r["fresh"], 3, best["fresh"] == r["d"]),
            ])
        tab = kit.table(rows, header=["degree", "RSS", "AIC", "BIC", r"adj. $R^2$", "LOO", "fresh"], align="r",
                        size=th.SIZE_SMALL, col_gap=0.5)
        self.place(tab)
        idx = {r["d"]: i + 1 for i, r in enumerate(POLY_ROWS)}
        col_of = {"aic": 2, "bic": 3, "adj": 4, "loo": 5, "fresh": 6}
        marks = {k: kit.mark(tab.cells[idx[best[k]]][col_of[k]]) for k in col_of}
        gap_aic = POLY_ROWS[3]["aic"] - POLY_ROWS[2]["aic"]
        gap_bic = POLY_ROWS[3]["bic"] - POLY_ROWS[2]["bic"]
        with self.narrate(
            "Here are all the criteria on the same six fits. "
            f"The residual sum of squares falls as the degree rises, from {POLY_ROWS[0]['rss']:.1f} to {POLY_ROWS[5]['rss']:.1f}, as it must. "
            f"AIC, BIC, and leave-one-out all choose degree {best['aic']}. "
            f"So does the fresh error, {POLY_ROWS[2]['fresh']:.2f}. "
            f"Adjusted R squared chooses degree {best['adj']}, because its threshold of 1 lets a small gain "
            "through. "
            f"Look at the step from degree 3 to 4: AIC rises by only {gap_aic:.1f}, a near tie, while BIC rises by "
            f"{gap_bic:.1f}. "
            "On another sample, AIC could easily have picked degree 4. "
            "One sample is one sample, so the next slide repeats the experiment."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.6)
            self.play(LaggedStart(*[FadeIn(VGroup(*r)) for r in tab.cells[1:]], lag_ratio=0.25), run_time=2.0)
            t.wait_until("AIC, BIC, and")
            self.play(FadeIn(marks["aic"]), FadeIn(marks["bic"]), FadeIn(marks["loo"]), run_time=0.8)
            t.wait_until("So does the fresh")
            self.play(FadeIn(marks["fresh"]), run_time=0.6)
            t.wait_until("Adjusted R squared chooses")
            self.play(FadeIn(marks["adj"]), run_time=0.6)

    def who_picks(self):
        self.slide("who-picks", "Who picks what over 3000 samples",
                   book_section="s-a-worked-example-choosing-a-polynomial-degree")
        names = {"adj": r"adjusted $R^2$", "aic": "AIC", "bic": "BIC", "loo": "leave-one-out"}
        panels, bar_groups = VGroup(), {}
        for k in ("adj", "aic", "bic", "loo"):
            ax = kit.axes([0.5, 6.5, 1], [0, 1.0, 0.5], width=3.0, height=2.8, show_y_axis=False,
                          x_numbers=[1, 2, 3, 4, 5, 6])
            bs = VGroup(*[kit.bars(ax, [d - 0.4, d + 0.4], [PICK_FRAC[k][d - 1]],
                                   color=self.color if d == 3 else th.INK_4, fill_opacity=0.55) for d in range(1, 7)])
            share = kit.prose(rf"{100 * PICK_FRAC[k][2]:.0f}\% pick degree 3", size=th.SIZE_LABEL, color=self.color,
                              width=None)
            title = kit.prose(names[k], size=th.SIZE_SMALL, color=th.INK_2, width=None)
            panels.add(VGroup(title, VGroup(ax, bs), share).arrange(DOWN, buff=0.3))
            bar_groups[k] = (ax, bs, share, title)
        panels.arrange(RIGHT, buff=0.35)
        self.place(panels)
        with self.narrate(
            "One sample can mislead, so repeat the experiment 3000 times with fresh noise. "
            f"Adjusted R squared picks the right degree {100 * PICK_FRAC['adj'][2]:.0f} percent of the time, and "
            "an overfit degree almost every other time. "
            f"AIC picks degree 3 in {100 * PICK_FRAC['aic'][2]:.0f} percent of samples, leave-one-out in "
            f"{100 * PICK_FRAC['loo'][2]:.0f}, and BIC in {100 * PICK_FRAC['bic'][2]:.0f}. "
            "Almost every mistake is on the generous side, because the cubic term is strong enough to be "
            "found. "
            "BIC has the highest threshold and is right most often. Adjusted R squared has the lowest and is "
            "right least often."
        ) as t:
            self.play(*[Create(bar_groups[k][0]) for k in bar_groups], *[FadeIn(bar_groups[k][3]) for k in bar_groups], run_time=0.8)
            t.wait_until("Adjusted R squared picks")
            self.play(FadeIn(bar_groups["adj"][1]), FadeIn(bar_groups["adj"][2]), run_time=1.0)
            t.wait_until("AIC picks")
            self.play(FadeIn(bar_groups["aic"][1]), FadeIn(bar_groups["aic"][2]), FadeIn(bar_groups["loo"][1]),
                      FadeIn(bar_groups["loo"][2]), run_time=1.0)
            self.play(FadeIn(bar_groups["bic"][1]), FadeIn(bar_groups["bic"][2]), run_time=1.0)

    def pick_vs_predict(self):
        self.slide("pick-vs-predict", "Finding the truth is not the same as predicting well",
                   book_section="s-a-worked-example-choosing-a-polynomial-degree")
        oracle = SP**2 + SP**2 * 4 / NP
        names = {"adj": r"adjusted $R^2$", "aic": "AIC", "loo": "leave-one-out", "bic": "BIC"}
        rows = [[names[k], rf"${100 * PICK_FRAC[k][2]:.0f}\%$", num(PICK_FRESH[k], 3)] for k in ("adj", "aic", "loo", "bic")]
        rows.append(["always degree 3", r"$100\%$", num(oracle, 3)])
        tab = kit.table(rows, header=["rule", "picks degree 3", "mean fresh error"], align=["l", "r", "r"],
                        size=th.SIZE_SMALL, highlight_rows=[4])
        note = cap(rf"Noise floor $\sigma^2 = {SP**2:.2f}$. A useless term costs about $\sigma^2/n = {SP**2 / NP:.3f}$.",
                   size=th.SIZE_LABEL)
        col = VGroup(tab, note).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "Finding the true degree and predicting well are different goals. "
            "For each rule, average the fresh error of the model it chose, over the same 3000 samples. "
            f"An oracle that always used degree 3 would average {oracle:.3f}. "
            f"BIC averages {PICK_FRESH['bic']:.3f}, leave-one-out {PICK_FRESH['loo']:.3f}, AIC "
            f"{PICK_FRESH['aic']:.3f}, and adjusted R squared {PICK_FRESH['adj']:.3f}. "
            f"The gaps are small, because each useless term costs only about σ² over n, here {SP**2 / NP:.3f}. "
            "Choosing too big is a cheap mistake. "
            "Choosing too small, which almost never happened here, would have been expensive."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.6)
            t.wait_until("For each rule")
            self.play(FadeIn(VGroup(*tab.cells[1], *tab.cells[2], *tab.cells[3], *tab.cells[4])), run_time=1.2)
            t.wait_until("An oracle")
            self.play(FadeIn(tab.bands), FadeIn(VGroup(*tab.cells[5])), FadeIn(note), run_time=0.8)

    # One coordinate at a time ---------------------------------------------------------

    def orthonormal(self):
        self.slide("orthonormal", "Orthonormal columns split the problem",
                   book_section="s-ridge-lasso-and-best-subset-in-closed-form")
        d = kit.Derivation([
            r"\hat\beta &= X^\top y \qquad (X^\top X = I)",
            r"\lVert y - X\beta\rVert^2 &= \lVert y - X\hat\beta\rVert^2 + \lVert\hat\beta - \beta\rVert^2",
            r"\text{for each } j: \quad &\min_{b}\ (\hat b - b)^2 + \mathrm{pen}(b), \qquad \hat b = \hat\beta_j",
        ], size=th.SIZE_MATH_SMALL)
        self.place(d)
        with self.narrate(
            "Penalised regression is hard to see when the predictors tangle together. "
            "Make them orthonormal, so that X transpose X is the identity. "
            "Then least squares is X transpose y. "
            "Because the residual is orthogonal to every column, the squared error splits in two: a term that "
            "does not involve β at all, plus the squared distance between β hat and β. "
            "Every penalised problem therefore falls apart into one small problem per coordinate. "
            "Pick b to minimise b hat minus b, squared, plus a penalty on b. "
            "The three rules differ only in the penalty."
        ) as t:
            self.play(d.show(0), run_time=1.0)
            t.wait_until("Because the residual")
            self.play(d.show(1), run_time=1.4)
            t.wait_until("Every penalised problem")
            self.play(d.show(2), run_time=1.4)

    def _map_axes(self, size=4.3):
        ax = kit.axes([-4, 4, 2], [-4, 4, 2], width=size, height=size, x_label=r"\hat b", y_label=r"b")
        diag = DashedLine(ax.c2p(-4, -4), ax.c2p(4, 4), color=th.INK_4, stroke_width=th.STROKE_HAIRLINE)
        return ax, diag

    def ridge_rule(self):
        self.slide("ridge-rule", "Ridge divides by 1 + λ", book_section="s-ridge-lasso-and-best-subset-in-closed-form")
        d = kit.Derivation([
            r"\frac{d}{db}\Bigl[(\hat b - b)^2 + \lambda b^2\Bigr] &= -2(\hat b - b) + 2\lambda b = 0",
            r"b &= \frac{\hat b}{1 + \lambda}",
        ], size=th.SIZE_MATH_SMALL)
        ax, diag = self._map_axes()
        line = trace(ax, [-4, 4], [-4 / (1 + LAM_C), 4 / (1 + LAM_C)], self.color)
        tag = kit.prose(rf"slope $\tfrac{{1}}{{1+\lambda}} = \tfrac13$ at $\lambda = {LAM_C:g}$", size=th.SIZE_LABEL,
                        color=self.color, width=None)
        plot = VGroup(VGroup(ax, diag, line), tag).arrange(DOWN, buff=0.3)
        group = VGroup(d, plot).arrange(RIGHT, buff=0.8)
        self.place(group)
        with self.narrate(
            "Start with the squared penalty. "
            "Set the derivative to zero: minus 2 times b hat minus b, plus 2 λ b. "
            "The solution is b hat divided by 1 plus λ. "
            "Every coefficient is shrunk by the same factor, and none reaches zero. "
            "Plot the fitted coefficient against the least-squares value, and you get a straight line through "
            "the origin, flatter than the diagonal."
        ) as t:
            self.play(d.show(0), run_time=1.4)
            t.wait_until("The solution is")
            self.play(d.show(1), Create(ax), Create(diag), run_time=1.4)
            t.wait_until("Plot the fitted")
            self.play(Create(line), FadeIn(tag), run_time=1.2)

    def lasso_rule(self):
        self.slide("lasso-rule", "The lasso subtracts, then clips at zero",
                   book_section="s-ridge-lasso-and-best-subset-in-closed-form")
        d = kit.Derivation([
            r"b > 0: \quad b &= \hat b - \lambda/2 \quad\text{if } \hat b > \lambda/2",
            r"b < 0: \quad b &= \hat b + \lambda/2 \quad\text{if } \hat b < -\lambda/2",
            r"\text{otherwise:} \quad b &= 0",
        ], size=th.SIZE_MATH_SMALL - 2)
        soft = kit.formula(r"\hat\beta_j^{\mathrm{lasso}} = \operatorname{sign}(\hat b)\bigl(\lvert\hat b\rvert - "
                           r"\lambda/2\bigr)_+", size=th.SIZE_MATH_SMALL - 2)
        left = VGroup(d, soft).arrange(DOWN, buff=0.6, aligned_edge=LEFT)
        ax, diag = self._map_axes()
        h = LAM_C / 2
        line = trace(ax, [-4, -h, h, 4], [-4 + h, 0, 0, 4 - h], self.color)
        tag = kit.prose(r"soft thresholding", size=th.SIZE_LABEL, color=self.color, width=None)
        plot = VGroup(VGroup(ax, diag, line), tag).arrange(DOWN, buff=0.3)
        group = VGroup(left, plot).arrange(RIGHT, buff=0.7)
        self.place(group)
        with self.narrate(
            "The absolute value has a corner at zero, so treat the two sides separately. "
            "For b above zero, the derivative vanishes at b hat minus λ over 2, but that is a valid answer only "
            "if b hat exceeds λ over 2. "
            "For b below zero, it vanishes at b hat plus λ over 2, valid only if b hat is below minus λ over 2. "
            "Otherwise neither side has a stationary point, and the minimum sits at the corner, at exactly zero. "
            "Together this is called soft thresholding. "
            "Move every coefficient towards zero by λ over 2, and set it to zero if it would cross. "
            "A whole interval of least-squares values maps to zero: this is the algebra behind the diamond."
        ) as t:
            self.play(d.show(0), Create(ax), Create(diag), run_time=1.4)
            t.wait_until("For b below zero")
            self.play(d.show(1), run_time=1.2)
            t.wait_until("Otherwise neither")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("Together this is")
            self.play(FadeIn(soft), Create(line), FadeIn(tag), run_time=1.6)

    def subset_rule(self):
        self.slide("subset-rule", "Best subset keeps or drops",
                   book_section="s-ridge-lasso-and-best-subset-in-closed-form")
        d = kit.Derivation([
            r"\text{keep } b = \hat b: \quad &\text{cost } \lambda",
            r"\text{drop, } b = 0: \quad &\text{cost } \hat b^2",
            r"\text{keep when} \quad &\hat b^2 > \lambda \iff \lvert\hat b\rvert > \sqrt{\lambda}",
        ], size=th.SIZE_MATH_SMALL - 2)
        ax, diag = self._map_axes()
        r_ = np.sqrt(LAM_C)
        line = VGroup(
            trace(ax, [-4, -r_], [-4, -r_], self.color),
            trace(ax, [-r_, r_], [0, 0], self.color),
            trace(ax, [r_, 4], [r_, 4], self.color),
        )
        tag = kit.prose(r"hard thresholding", size=th.SIZE_LABEL, color=self.color, width=None)
        plot = VGroup(VGroup(ax, diag, line), tag).arrange(DOWN, buff=0.3)
        group = VGroup(d, plot).arrange(RIGHT, buff=0.7)
        self.place(group)
        with self.narrate(
            "Best subset charges a fixed price λ for every coefficient that is not zero. "
            "Keeping b at its least-squares value costs λ. "
            "Dropping it to zero costs b hat squared, the fit you lose. "
            "So the coefficient survives, untouched, when b hat squared exceeds λ. "
            "That is hard thresholding at root λ. "
            "Large coefficients are kept exactly, with no shrinkage at all, and small ones are removed."
        ) as t:
            self.play(d.show(0), Create(ax), Create(diag), run_time=1.4)
            t.wait_until("Dropping it")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("So the coefficient")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("That is hard")
            self.play(Create(line), FadeIn(tag), run_time=1.6)

    def three_rules(self):
        self.slide("three-rules", "Three rules, one picture",
                   book_section="s-ridge-lasso-and-best-subset-in-closed-form")
        ax, diag = self._map_axes(size=4.2)
        h, r_ = LAM_C / 2, np.sqrt(LAM_C)
        ridge = trace(ax, [-4, 4], [-4 / (1 + LAM_C), 4 / (1 + LAM_C)], self.colors[1])
        lasso = trace(ax, [-4, -h, h, 4], [-4 + h, 0, 0, 4 - h], self.color)
        sub = VGroup(trace(ax, [-4, -r_], [-4, -r_], self.colors[3]), trace(ax, [-r_, r_], [0, 0], self.colors[3]),
                     trace(ax, [r_, 4], [r_, 4], self.colors[3]))
        leg = kit.legend([(r"\text{ridge}", self.colors[1]), (r"\text{lasso}", self.color),
                          (r"\text{best subset}", self.colors[3])], size=th.SIZE_LABEL)
        left = VGroup(VGroup(ax, diag, ridge, lasso, sub), leg).arrange(DOWN, buff=0.3)

        def cell(v, nd=2):
            return "$0$" if abs(v) < 1e-12 else f"${v:.{nd}f}$"

        rows = [
            ["least squares"] + [cell(v, 1) for v in BHAT],
            ["ridge"] + [cell(v) for v in RIDGE_B],
            ["lasso"] + [cell(v, 1) for v in LASSO_B],
            ["best subset"] + [cell(v, 1) for v in SUBSET_B],
        ]
        tab = kit.table(rows, header=["", r"$\hat\beta_1$", r"$\hat\beta_2$", r"$\hat\beta_3$", r"$\hat\beta_4$"],
                        align=["l", "r", "r", "r", "r"], size=th.SIZE_SMALL)
        for c, r in zip((self.colors[1], self.color, self.colors[3]), tab.cells[2:]):
            for m in r:
                m.set_color(c)
        note = cap(r"$\lambda = 2$", size=th.SIZE_LABEL)
        right = VGroup(tab, note).arrange(DOWN, buff=0.4)
        group = VGroup(left, right).arrange(RIGHT, buff=0.7)
        self.place(group)
        with self.narrate(
            "Put the three maps on one axis, with λ equal to 2. "
            "Ridge is a gentle line. "
            "The lasso is the diagonal, pulled in by 1, with a flat stretch in the middle. "
            "Best subset follows the diagonal exactly, outside a flat stretch of half-width root 2. "
            "Apply them to four least-squares coefficients: 3.0, minus 1.2, 0.4, and 0.9. "
            "Ridge gives 1.00, minus 0.40, 0.13, and 0.30. It shrinks everyone and selects no one. "
            "The lasso gives 2.0, minus 0.2, and two zeros. "
            "Best subset gives 3.0 and three zeros: it selects without shrinking. "
            "The lasso does some of each, which is why it is the popular compromise."
        ) as t:
            self.play(Create(ax), Create(diag), FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])),
                      FadeIn(VGroup(*tab.cells[1])), FadeIn(note), run_time=1.2)
            t.wait_until("Ridge is a gentle")
            self.play(Create(ridge), FadeIn(leg[0]), run_time=1.0)
            t.wait_until("The lasso is the diagonal")
            self.play(Create(lasso), FadeIn(leg[1]), run_time=1.0)
            t.wait_until("Best subset follows")
            self.play(Create(sub), FadeIn(leg[2]), run_time=1.0)
            t.wait_until("Ridge gives")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.6)
            t.wait_until("The lasso gives")
            self.play(FadeIn(VGroup(*tab.cells[3])), run_time=0.6)
            t.wait_until("Best subset gives")
            self.play(FadeIn(VGroup(*tab.cells[4])), run_time=0.6)

    def ridge_directions(self):
        self.slide("ridge-directions", "Ridge shrinks the weak directions hardest",
                   book_section="s-ridge-lasso-and-best-subset-in-closed-form")
        ax = kit.axes([0, 2, 1], [0, 1.0, 0.5], width=5.2, height=3.6, show_y_axis=False)
        lam = ValueTracker(0.0)

        def bar(i):
            def make():
                h_ = D2[i] / (D2[i] + lam.get_value())
                return kit.bars(ax, [0.25 + i, 0.85 + i], [h_], color=self.color if i == 0 else self.colors[1],
                                fill_opacity=0.5)
            return always_redraw(make)

        b0, b1 = bar(0), bar(1)
        base = VGroup(ax)
        names = VGroup(
            kit.prose(r"sum of the predictors, $d^2 = 39$", size=th.SIZE_LABEL, color=th.INK_2, width=2.6, align="center"),
            kit.prose(r"difference, $d^2 = 1$", size=th.SIZE_LABEL, color=th.INK_2, width=2.6, align="center"),
        )
        names[0].next_to(ax.c2p(0.55, 0), DOWN, buff=0.3)
        names[1].next_to(ax.c2p(1.55, 0), DOWN, buff=0.3)
        v0 = kit.math_label(f"{D2[0] / (D2[0] + 1):.3f}", size=th.SIZE_LABEL, color=self.color)
        v1 = kit.math_label(f"{D2[1] / (D2[1] + 1):.3f}", size=th.SIZE_LABEL, color=self.colors[1])
        v0.next_to(ax.c2p(0.55, D2[0] / (D2[0] + 1)), UP, buff=0.12)
        v1.next_to(ax.c2p(1.55, D2[1] / (D2[1] + 1)), UP, buff=0.12)
        f = kit.formula(r"\text{kept in direction } j = \frac{d_j^2}{d_j^2 + \lambda}", size=th.SIZE_MATH_SMALL)
        lam_tag = kit.prose(r"$\lambda = 1$", size=th.SIZE_SMALL, color=th.INK_3, width=None)
        left = VGroup(ax, b0, b1, names, v0, v1)
        side = VGroup(f, lam_tag).arrange(DOWN, buff=0.5)
        group = VGroup(left, side).arrange(RIGHT, buff=0.8)
        self.place(group)
        with self.narrate(
            "Without orthonormal columns, ridge still acts one direction at a time, along the singular vectors of "
            "the design. "
            "In each direction, the fraction of the coefficient that is kept is d squared over d squared plus λ. "
            "Take two standardised predictors with correlation 0.95, and 20 observations. "
            "Along the sum of the predictors, d squared is 39. "
            "Along their difference, d squared is 1. "
            "Raise λ from zero to 1. "
            f"Ridge keeps {D2[0] / (D2[0] + 1):.3f} of the first direction, and only half of the second. "
            "That is exactly where least squares is least sure, because the data barely tell the two "
            "predictors apart."
        ) as t:
            self.play(Create(ax), FadeIn(f), run_time=1.0)
            t.wait_until("Take two standardised")
            self.add(b0, b1)
            self.play(FadeIn(names), run_time=0.8)
            t.wait_until("Raise λ")
            self.play(lam.animate.set_value(1.0), FadeIn(lam_tag), run_time=t.until("Ridge keeps") - 0.2)
            self.play(FadeIn(v0), FadeIn(v1), run_time=0.8)

    def ridge_mse_slide(self):
        self.slide("ridge-mse", "Shrinkage pays only if β points the right way",
                   book_section="s-ridge-lasso-and-best-subset-in-closed-form")
        ax = kit.axes([0, 10, 2], [0, 2.0, 0.5], width=7.0, height=3.7, x_numbers=[0, 2, 4, 6, 8, 10],
                      x_label=r"\lambda", y_label=r"\text{total MSE}")
        axis_nums(ax, ys=[0, 0.5, 1.0, 1.5, 2.0], yfmt="{:g}")
        ls = np.linspace(0, 10, 100)
        strong = trace(ax, ls, [ridge_mse(l, A_STRONG) for l in ls], self.color)
        weak = trace(ax, ls, [ridge_mse(l, A_WEAK) for l in ls], self.colors[1])
        ols = hline(ax, ridge_mse(0, A_STRONG), 0, 10, color=th.INK_3, width=2)
        dots = VGroup(
            Dot(ax.c2p(1, ridge_mse(1, A_STRONG)), radius=0.08, color=self.color),
            Dot(ax.c2p(1, ridge_mse(1, A_WEAK)), radius=0.08, color=self.colors[1]),
            Dot(ax.c2p(5, ridge_mse(5, A_WEAK)), radius=0.08, color=self.colors[1]),
        )
        leg = kit.legend([(r"\beta = (1, 1)", self.color), (r"\beta = (1, -1)", self.colors[1])])
        ols_tag = kit.prose(rf"least squares, {ridge_mse(0, A_STRONG):.3f}", size=th.SIZE_LABEL, color=th.INK_3,
                            width=None)
        ols_tag.next_to(ax.c2p(10, ridge_mse(0, A_STRONG)), UP, buff=0.1).align_to(ax.c2p(10, 0), RIGHT)
        side = VGroup(leg, kit.prose(r"$\sigma^2 = 1$, $n = 20$, $\rho = 0.95$", size=th.SIZE_LABEL, color=th.INK_3,
                                     width=None)).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(VGroup(ax, ols, ols_tag, strong, weak, dots), side).arrange(RIGHT, buff=0.6)
        self.place(group)
        with self.narrate(
            "Total mean squared error has an exact form. "
            "In each direction it is λ squared times the squared signal, plus σ² times d squared, all over "
            "d squared plus λ, squared. "
            f"With σ² equal to 1, least squares has total error {ridge_mse(0, A_STRONG):.3f}, almost all of it "
            "from the weak direction. "
            "Suppose β is (1, 1). The signal then lies along the strong direction. "
            f"Ridge with λ equal to 1 cuts the error to {ridge_mse(1, A_STRONG):.2f}. "
            "Suppose instead that β is (1, minus 1). The signal lies along the weak direction. "
            f"The same λ gives {ridge_mse(1, A_WEAK):.2f}, still better than least squares. "
            f"Raise λ to 5 and it is {ridge_mse(5, A_WEAK):.2f}, worse than doing nothing. "
            "The best λ depends on where β points, which you do not know. "
            "So you must choose λ from the data."
        ) as t:
            self.play(Create(ax), Create(ols), FadeIn(ols_tag), run_time=1.2)
            t.wait_until("Suppose β is (1, 1)")
            self.play(Create(strong), FadeIn(leg[0]), FadeIn(dots[0]), run_time=1.4)
            t.wait_until("Suppose instead")
            self.play(Create(weak), FadeIn(leg[1]), FadeIn(dots[1]), run_time=1.4)
            t.wait_until("Raise λ to 5")
            self.play(FadeIn(dots[2]), run_time=0.6)

    # Choosing the penalty ----------------------------------------------------------------

    def units(self):
        self.slide("units", "Units decide who gets shrunk", book_section="s-ridge-regression")
        f1, f2 = KM_SSQ / (KM_SSQ + LAM_D), M_SSQ / (M_SSQ + LAM_D)
        ax = kit.axes([0, 2, 1], [0, 1.0, 0.5], width=5.2, height=3.4, show_y_axis=False)
        b0 = kit.bars(ax, [0.25, 0.85], [f1], color=self.color, fill_opacity=0.5)
        b1 = kit.bars(ax, [1.25, 1.85], [f2], color=self.colors[1], fill_opacity=0.5)
        names = VGroup(
            kit.prose(r"in kilometres, $d^2 = 100$", size=th.SIZE_LABEL, color=th.INK_2, width=2.4, align="center"),
            kit.prose(r"in metres, $d^2 = 10^8$", size=th.SIZE_LABEL, color=th.INK_2, width=2.4, align="center"),
        )
        names[0].next_to(ax.c2p(0.55, 0), DOWN, buff=0.3)
        names[1].next_to(ax.c2p(1.55, 0), DOWN, buff=0.3)
        v0 = kit.math_label(f"{f1:.3f}", size=th.SIZE_LABEL, color=self.color).next_to(ax.c2p(0.55, f1), UP, buff=0.12)
        v1 = kit.math_label("1.000", size=th.SIZE_LABEL, color=self.colors[1]).next_to(ax.c2p(1.55, f2), UP, buff=0.12)
        f = kit.formula(r"\text{kept} = \frac{d^2}{d^2 + \lambda}, \qquad \lambda = 50", size=th.SIZE_MATH_SMALL)
        cap_ = cap(r"The same predictor, 100 observations, spread 1 km.", size=th.SIZE_LABEL)
        side = VGroup(f, cap_).arrange(DOWN, buff=0.5)
        group = VGroup(VGroup(ax, b0, b1, names, v0, v1), side).arrange(RIGHT, buff=0.8)
        self.place(group)
        with self.narrate(
            "Ridge and the lasso penalise coefficients in whatever units the predictors arrive in. "
            "Take a predictor that is a distance, with 100 observations. "
            f"Measured in kilometres, with a spread of 1, its direction has d squared equal to 100, and ridge at "
            f"λ equal to 50 keeps {f1:.2f} of its coefficient. "
            "Measure the same distance in metres, with a spread of 1000, and d squared is 100 million. "
            "Ridge keeps essentially all of it. "
            "Same data, same λ, and the penalty has vanished. "
            "Which predictors get shrunk would depend on your choice of units. "
            "The undergraduate slide on assumptions tells you to standardise. This is the reason. "
            "Units should not decide that."
        ) as t:
            self.play(Create(ax), FadeIn(f), run_time=1.0)
            t.wait_until("Take a predictor")
            self.play(FadeIn(cap_), run_time=0.6)
            t.wait_until("Measured in kilometres")
            self.play(FadeIn(b0), FadeIn(names[0]), FadeIn(v0), run_time=1.0)
            t.wait_until("Measure the same distance")
            self.play(FadeIn(b1), FadeIn(names[1]), FadeIn(v1), run_time=1.0)

    def standardise(self):
        self.slide("standardise", "Standardise, then fit", book_section="s-ridge-regression")
        f = kit.formula(r"z_{ij} = \frac{x_{ij} - \bar x_j}{s_j}", size=th.SIZE_MATH)
        rows = kit.bullets([
            r"Every column then has the same sum of squares, so one $\lambda$ treats all predictors alike.",
            r"Centre $y$, and leave the intercept out of the penalty.",
            r"Compute each $\bar x_j$ and $s_j$ inside the training fold, then apply them to the held-out rows.",
        ], size=th.SIZE_SMALL, width=10.8, marker_color=self.color)
        col = VGroup(f, rows).arrange(DOWN, buff=0.7, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "The fix is to standardise every predictor first. "
            "Subtract its mean, and divide by its standard deviation. "
            "Every column then has the same sum of squares, so one λ treats all predictors alike, and the "
            "kilometre and the metre version of a distance get the same shrinkage. "
            "Centre the response too, and leave the intercept out of the penalty, because the average level of y "
            "is not something to shrink. "
            "When you cross-validate, compute the means and spreads inside each training fold. "
            "A mean computed from all the rows has already seen the held-out ones."
        ) as t:
            self.play(Write(f), run_time=1.2)
            t.wait_until("Every column then")
            self.play(FadeIn(rows[0], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("Centre the response")
            self.play(FadeIn(rows[1], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("When you cross-validate")
            self.play(FadeIn(rows[2], shift=RIGHT * 0.15), run_time=0.6)

    def _lambda_axes(self, lo_y, hi_y, step, width=7.2, height=3.9, y_label=None):
        ax = kit.axes([-1, 3, 1], [lo_y, hi_y, step], width=width, height=height)
        log_labels(ax, [-1, 0, 1, 2, 3], y0=lo_y)
        axis_nums(ax, ys=list(np.arange(lo_y, hi_y + 1e-9, step)), yfmt="{:g}", edge=True)
        log_xlabel(ax, r"\lambda", y0=lo_y)
        return ax

    def loo_curve(self):
        self.slide("loo-curve", "Choosing λ from a curve", book_section="s-ridge-regression")
        ax = self._lambda_axes(4, 12, 2)
        lx = np.log10(LAMS)
        curve = trace(ax, lx, LOO_C, self.color)
        mn = Dot(ax.c2p(lx[I_LOO], LOO_C[I_LOO]), radius=0.09, color=self.colors[1])
        mtag = kit.prose(rf"$\lambda = {LAMS[I_LOO]:.1f}$, score ${LOO_C[I_LOO]:.2f}$", size=th.SIZE_LABEL,
                         color=self.colors[1], width=None)
        mtag.next_to(mn, DOWN, buff=0.25)
        left = Dot(ax.c2p(lx[0], LOO_C[0]), radius=0.08, color=th.INK_3)
        right = Dot(ax.c2p(lx[-1], LOO_C[-1]), radius=0.08, color=th.INK_3)
        ltag = kit.math_label(f"{LOO_C[0]:.2f}", size=th.SIZE_LABEL, color=th.INK_3).next_to(left, UP, buff=0.15).shift(RIGHT * 0.45)
        rtag = kit.math_label(f"{LOO_C[-1]:.2f}", size=th.SIZE_LABEL, color=th.INK_3).next_to(right, UP, buff=0.15)
        ylab = cap("leave-one-out score", size=th.SIZE_LABEL)
        ylab.next_to(ax.c2p(-1, 12), UP, buff=0.15).align_to(ax.c2p(-1, 12), LEFT)
        group = VGroup(ax, curve, mn, mtag, left, right, ltag, rtag, ylab)
        self.place(group)
        with self.narrate(
            "Fit ridge over a grid of λ, from 0.1 to 1000. "
            "Score each fit by leave-one-out, using the single-fit shortcut, which ridge shares. "
            "Then plot the score against the log of λ. "
            "The curve is a valley. "
            f"At the left, the fit is nearly least squares, and with 30 predictors and 50 observations it scores "
            f"{LOO_C[0]:.1f}. "
            f"At the right, everything is shrunk to the mean, and it scores {LOO_C[-1]:.1f}. "
            f"The minimum is at λ equal to {LAMS[I_LOO]:.1f}, with a score of {LOO_C[I_LOO]:.1f}. "
            f"There the fit has about {DF_C[I_LOO]:.0f} effective parameters, counting the intercept, out of 31."
        ) as t:
            self.play(Create(ax), FadeIn(ylab), run_time=1.0)
            t.wait_until("Then plot the score")
            self.play(Create(curve), run_time=1.8)
            t.wait_until("At the left")
            self.play(FadeIn(left), FadeIn(ltag), run_time=0.6)
            t.wait_until("At the right")
            self.play(FadeIn(right), FadeIn(rtag), run_time=0.6)
            t.wait_until("The minimum is")
            self.play(FadeIn(mn), FadeIn(mtag), run_time=0.8)

    def gcv_slide(self):
        self.slide("gcv", "GCV needs only the trace", book_section="s-the-leave-one-out-shortcut-proved")
        f = kit.formula(r"\mathrm{GCV}(\lambda) = \frac{1}{n}\sum_{i=1}^{n}\frac{e_i^2}{\bigl(1 - "
                        r"\operatorname{tr}(S_\lambda)/n\bigr)^2}", size=th.SIZE_MATH_SMALL)
        ax = self._lambda_axes(4, 12, 2, width=6.8, height=3.2)
        lx = np.log10(LAMS)
        loo = trace(ax, lx, LOO_C, self.color, width=6)
        gcv = trace(ax, lx, GCV_C, self.colors[1], width=3)
        mg = Dot(ax.c2p(lx[I_GCV], GCV_C[I_GCV]), radius=0.09, color=self.colors[1])
        leg = kit.legend([(r"\text{leave-one-out}", self.color), (r"\text{GCV}", self.colors[1])])
        plot = VGroup(VGroup(ax, loo, gcv, mg), leg).arrange(RIGHT, buff=0.5)
        col = VGroup(f, plot).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "Leave-one-out needs every leverage. "
            "Generalised cross-validation replaces each leverage by their average, the trace of S over n. "
            "For ridge that means one trace for each λ. "
            "On this data the two curves lie almost on top of each other. "
            f"Both choose λ equal to {LAMS[I_LOO]:.1f}. "
            "When the leverages are similar, GCV is the cheaper way to the same answer."
        ) as t:
            self.play(Write(f), run_time=1.4)
            t.wait_until("For ridge that")
            self.play(Create(ax), run_time=0.8)
            t.wait_until("On this data")
            self.play(Create(loo), FadeIn(leg[0]), run_time=1.2)
            self.play(Create(gcv), FadeIn(leg[1]), run_time=1.2)
            t.wait_until("Both choose")
            self.play(FadeIn(mg), run_time=0.6)

    def one_se(self):
        self.slide("one-se", "Ten folds, and a rule for ties", book_section="s-ridge-regression")
        top = float(2 * np.ceil((CV10[:, 0] + CV10[:, 1]).max() / 2))
        ax = self._lambda_axes(4, top, 2)
        lx = np.log10(LAMS)
        curve = trace(ax, lx, CV10[:, 0], self.color)
        bars_ = VGroup(*[Line(ax.c2p(lx[k], CV10[k, 0] - CV10[k, 1]), ax.c2p(lx[k], CV10[k, 0] + CV10[k, 1]),
                              color=th.INK_4, stroke_width=2.5) for k in range(0, len(LAMS), 2)])
        thr = CV10[I_CV, 0] + CV10[I_CV, 1]
        band = hline(ax, thr, -1, 3, color=self.colors[1])
        mn = Dot(ax.c2p(lx[I_CV], CV10[I_CV, 0]), radius=0.09, color=self.color)
        se = Dot(ax.c2p(lx[I_1SE], CV10[I_1SE, 0]), radius=0.09, color=self.colors[1])
        mtag = kit.prose(rf"minimum: $\lambda = {LAMS[I_CV]:.0f}$", size=th.SIZE_LABEL, color=self.color, width=None)
        stag = kit.prose(rf"one SE rule: $\lambda = {LAMS[I_1SE]:.0f}$", size=th.SIZE_LABEL, color=self.colors[1],
                         width=None)
        keys = VGroup(VGroup(Dot(radius=0.08, color=self.color), mtag).arrange(RIGHT, buff=0.2),
                      VGroup(Dot(radius=0.08, color=self.colors[1]), stag).arrange(RIGHT, buff=0.2)
                      ).arrange(DOWN, buff=0.2, aligned_edge=LEFT).move_to(ax.c2p(1.9, top - 1.2))
        ylab = cap("10-fold score, bars show one SE", size=th.SIZE_LABEL)
        ylab.next_to(ax.c2p(-1, top), UP, buff=0.15).align_to(ax.c2p(-1, top), LEFT)
        group = VGroup(ax, curve, bars_, band, mn, se, keys, ylab)
        self.place(group)
        with self.narrate(
            "A cross-validation score is an average over folds, so it has a standard error. "
            "Here are ten-fold scores on the same data, with a bar of one standard error at each λ. "
            f"The minimum is {CV10[I_CV, 0]:.1f} at λ equal to {LAMS[I_CV]:.0f}, with a standard error of "
            f"{CV10[I_CV, 1]:.1f}. "
            f"Look to the right: λ equal to {LAMS[I_1SE]:.0f} scores {CV10[I_1SE, 0]:.1f}, still within one "
            "standard error of the best. "
            "The one standard error rule picks the most heavily penalised model whose score is within that "
            "band. "
            "It is a convention from the cross-validation literature, not a theorem, and this chapter does not "
            "derive it. "
            "It chooses the simpler fit when the data cannot tell the difference."
        ) as t:
            self.play(Create(ax), FadeIn(ylab), run_time=0.8)
            t.wait_until("Here are ten-fold")
            self.play(Create(curve), FadeIn(bars_), run_time=1.8)
            t.wait_until("The minimum is")
            self.play(FadeIn(mn), FadeIn(keys[0]), Create(band), run_time=1.0)
            t.wait_until("Look to the right")
            self.play(FadeIn(se), run_time=0.6)
            t.wait_until("The one standard error")
            self.play(FadeIn(keys[1]), run_time=0.6)

    def fresh_check(self):
        self.slide("fresh-check", "Checking the choices on fresh data", book_section="s-ridge-regression")
        rows = [
            ["almost no penalty", r"$\approx 0$", num(FRESH_D["ols"])],
            ["minimum of the curve", f"${LAMS[I_CV]:.0f}$", num(FRESH_D["cv"])],
            ["one standard error rule", f"${LAMS[I_1SE]:.0f}$", num(FRESH_D["se"])],
            ["everything shrunk", r"$\infty$", num(FRESH_D["null"])],
        ]
        tab = kit.table(rows, header=["choice", r"$\lambda$", "fresh error"], align=["l", "r", "r"], size=th.SIZE_SMALL,
                        highlight_rows=[1])
        note = cap("200,000 fresh rows from the same process. The noise variance is 4.", size=th.SIZE_LABEL)
        col = VGroup(tab, note).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "Check the choices on 200,000 fresh rows. "
            f"With almost no penalty, the fit scores {FRESH_D['ols']:.1f}: with 30 predictors and 50 observations, "
            "least squares overfits badly. "
            f"Shrinking everything to the mean scores {FRESH_D['null']:.1f}. "
            f"The minimising λ scores {FRESH_D['cv']:.1f}. "
            f"The one standard error choice scores {FRESH_D['se']:.1f}, a little worse here, in exchange for a "
            "simpler fit that depends less on which folds you drew. "
            f"The folds reported {CV10[I_CV, 0]:.1f} for the minimum, against {FRESH_D['cv']:.1f} on fresh rows. "
            f"Part of the gap is noise, since the standard error was {CV10[I_CV, 1]:.1f}. "
            "Part is that each fold trains on 45 rows, not 50, and so fits a little worse. "
            "A cross-validation score is an estimate with its own error, so trust its shape more than its level."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(note), run_time=0.6)
            t.wait_until("With almost no penalty")
            self.play(FadeIn(VGroup(*tab.cells[1])), run_time=0.6)
            t.wait_until("Shrinking everything")
            self.play(FadeIn(VGroup(*tab.cells[4])), run_time=0.6)
            t.wait_until("The minimising")
            self.play(FadeIn(tab.bands), FadeIn(VGroup(*tab.cells[2])), run_time=0.6)
            t.wait_until("The one standard error choice")
            self.play(FadeIn(VGroup(*tab.cells[3])), run_time=0.6)

    # Three leaks ---------------------------------------------------------------------------------

    def time_leak(self):
        self.slide("time-leak", "Random folds see the future", book_section="s-three-ways-a-validation-leaks")
        lo = 6.0
        ax = kit.axes([0, TS_N, 40], [0, 11, 5], width=6.6, height=3.5, show_y_axis=False,
                      x_numbers=[0, 40, 80, 120], x_label="time")
        series = trace(ax, np.arange(TS_N), Y_SERIES + lo, th.INK_4, width=2.5)
        folds = np.arange(TS_N) % 5
        kit.rng(2574).shuffle(folds)
        held = pts(ax, np.arange(TS_N)[folds == 0], Y_SERIES[folds == 0] + lo, self.colors[1], radius=0.07)
        rest = pts(ax, np.arange(TS_N)[folds != 0], Y_SERIES[folds != 0] + lo, self.color, radius=0.045, opacity=0.8)
        plot = VGroup(ax, series, rest, held)
        bax = kit.axes([0, 3, 1], [0, 10, 5], width=5.4, height=3.5, show_y_axis=False)
        vals = [TS_RANDOM, TS_FORWARD, TS_FUTURE]
        cols = [self.colors[1], self.color, th.INK_3]
        bs = VGroup(*[kit.bars(bax, [i + 0.15, i + 0.85], [v], color=c, fill_opacity=0.55) for i, (v, c) in
                      enumerate(zip(vals, cols))])
        tags = VGroup(*[kit.math_label(f"{v:.2f}", size=th.SIZE_LABEL, color=c).next_to(bax.c2p(i + 0.5, v), UP,
                                                                                         buff=0.1)
                        for i, (v, c) in enumerate(zip(vals, cols))])
        names = VGroup(*[kit.prose(s, size=th.SIZE_LABEL, color=th.INK_2, width=1.7, align="center")
                         for s in ("random folds", "forward chaining", "real forecast")])
        for i, nm in enumerate(names):
            nm.next_to(bax.c2p(i + 0.5, 0), DOWN, buff=0.2)
        right = VGroup(bax, bs, tags, names)
        group = VGroup(plot, right).arrange(RIGHT, buff=0.6)
        self.place(group)
        with self.narrate(
            "Take a smooth, drifting series: each value is 95 percent of the last, plus noise. "
            "The predictor is the average of the three nearest training times. "
            "Hold out one random fifth of the points, the orange ones. "
            "Every held-out point has training points on both sides, so the predictor only has to interpolate. "
            f"Random five-fold cross-validation scores {TS_RANDOM:.2f}. "
            "But a forecast has to extrapolate. "
            f"Train on 120 points and predict the next 20, and the real error is {TS_FUTURE:.1f}, ten times larger. "
            f"Forward chaining, which always tests on the block after its training data, estimates {TS_FORWARD:.1f}."
        ) as t:
            self.play(Create(ax), Create(series), run_time=1.2)
            t.wait_until("Hold out one")
            self.play(FadeIn(rest), FadeIn(held), run_time=1.2)
            t.wait_until("Random five-fold")
            self.play(Create(bax), FadeIn(bs[0]), FadeIn(tags[0]), FadeIn(names[0]), run_time=1.0)
            t.wait_until("Train on 120")
            self.play(FadeIn(bs[2]), FadeIn(tags[2]), FadeIn(names[2]), run_time=1.0)
            t.wait_until("Forward chaining")
            self.play(FadeIn(bs[1]), FadeIn(tags[1]), FadeIn(names[1]), run_time=1.0)

    def forward_chaining(self):
        self.slide("forward-chaining", "Forward chaining respects time", book_section="s-three-ways-a-validation-leaks")
        unit = 8.4 / TS_N
        rows = VGroup()
        pieces = []
        for k, m in enumerate(range(20, TS_N, 20)):
            tr = Rectangle(width=m * unit, height=0.42, fill_color=self.color, fill_opacity=0.55, stroke_width=0)
            te = Rectangle(width=20 * unit, height=0.42, fill_color=self.colors[1], fill_opacity=0.7, stroke_width=0)
            rest = Rectangle(width=(TS_N - m - 20) * unit, height=0.42, fill_color=th.RULE, fill_opacity=0.5,
                             stroke_width=0)
            row = VGroup(tr, te, rest).arrange(RIGHT, buff=0)
            lab = kit.label(f"split {k + 1}", size=th.SIZE_LABEL, color=th.INK_3)
            line = VGroup(lab, row).arrange(RIGHT, buff=0.35)
            rows.add(line)
            pieces.append((tr, te))
        rows.arrange(DOWN, buff=0.25, aligned_edge=RIGHT)
        arrow = Arrow(LEFT * 4.2, RIGHT * 4.2, color=th.INK_3, stroke_width=2.5, buff=0)
        arrow.next_to(rows, DOWN, buff=0.3).align_to(rows, RIGHT)
        time_lab = kit.label("time", size=th.SIZE_LABEL, color=th.INK_3).next_to(arrow, DOWN, buff=0.12)
        leg = kit.legend([(r"\text{train: the past}", self.color), (r"\text{test: the next block}", self.colors[1])])
        group = VGroup(VGroup(rows, arrow, time_lab), leg).arrange(RIGHT, buff=0.7)
        self.place(group)
        with self.narrate(
            "Forward chaining trains on the past and tests on the block that follows. "
            "Train on the first 20 points, test on the next 20. "
            "Then train on the first 40, test on the next block, and move the cut forward each time. "
            "The training set always ends before the test block begins, so nothing from the future reaches the "
            "model. "
            "Average the five test errors. "
            "The undergraduate slide on assumptions mentions this split. Here you have seen it match the real "
            "forecast."
        ) as t:
            self.play(FadeIn(leg), Create(arrow), FadeIn(time_lab), run_time=0.8)
            t.wait_until("Train on the first 20")
            self.play(FadeIn(rows[0]), run_time=0.8)
            t.wait_until("Then train on the first 40")
            self.play(LaggedStart(*[FadeIn(r) for r in rows[1:]], lag_ratio=0.5), run_time=2.0)

    def patient_leak(self):
        self.slide("patient-leak", "Five scans of the same patient", book_section="s-three-ways-a-validation-leaks")
        grid = VGroup()
        dots = [[None] * 5 for _ in range(5)]
        for i in range(5):
            row = VGroup()
            for j in range(5):
                d = Dot(radius=0.13, color=self.color)
                dots[i][j] = d
                row.add(d)
            row.arrange(RIGHT, buff=0.35)
            lab = kit.label(f"patient {i + 1}", size=th.SIZE_LABEL, color=th.INK_3)
            grid.add(VGroup(lab, row).arrange(RIGHT, buff=0.4))
        grid.arrange(DOWN, buff=0.28, aligned_edge=RIGHT)
        random_test = {(0, 1), (0, 3), (1, 0), (2, 4), (3, 2), (4, 1), (1, 3)}
        for i in range(5):
            for j in range(5):
                if (i, j) in random_test:
                    dots[i][j].set_color(self.colors[1])
        bax = kit.axes([0, 2, 1], [0, 3, 1], width=3.8, height=3.3, show_y_axis=False)
        vals = [UNITS_ROW, UNITS_GROUP]
        cols = [self.colors[1], self.color]
        bs = VGroup(*[kit.bars(bax, [i + 0.15, i + 0.85], [v], color=c, fill_opacity=0.55) for i, (v, c) in
                      enumerate(zip(vals, cols))])
        tags = VGroup(*[kit.math_label(f"{v:.2f}", size=th.SIZE_LABEL, color=c).next_to(bax.c2p(i + 0.5, v), UP, buff=0.1)
                        for i, (v, c) in enumerate(zip(vals, cols))])
        names = VGroup(*[kit.prose(s, size=th.SIZE_LABEL, color=th.INK_2, width=1.6, align="center")
                         for s in ("random folds", "patient folds")])
        for i, nm in enumerate(names):
            nm.next_to(bax.c2p(i + 0.5, 0), DOWN, buff=0.2)
        right = VGroup(bax, bs, tags, names)
        group = VGroup(grid, right).arrange(RIGHT, buff=0.9)
        self.place(group)
        group_test = {(2, j) for j in range(5)}
        with self.narrate(
            "A hundred patients with five scans each make 500 rows, but only 100 independent units. "
            "Each scan carries a fingerprint of its patient, and the response is a trait of the patient, "
            "unrelated to that fingerprint. "
            "The model, nearest neighbour, learns to recognise patients, not to predict anything. "
            "Random folds put scans of the same patient on both sides of the split, the orange dots among "
            "the teal. "
            f"Cross-validation scores {UNITS_ROW:.2f}. "
            "Next, hold out whole patients instead. "
            f"The score is {UNITS_GROUP:.2f}, which is the honest figure, because an unseen patient is a stranger "
            "to the model. "
            "Form the folds from patients, not from rows."
        ) as t:
            self.play(FadeIn(grid), run_time=1.2)
            t.wait_until("Random folds put")
            self.play(Create(bax), FadeIn(bs[0]), FadeIn(tags[0]), FadeIn(names[0]), run_time=1.0)
            t.wait_until("Next, hold out")
            self.play(*[dots[i][j].animate.set_color(self.colors[1] if (i, j) in group_test else self.color)
                        for i in range(5) for j in range(5)], run_time=1.0)
            t.wait_until("The score is")
            self.play(FadeIn(bs[1]), FadeIn(tags[1]), FadeIn(names[1]), run_time=1.0)

    def screening_leak(self):
        self.slide("screening-leak", "Screening before splitting", book_section="s-three-ways-a-validation-leaks")
        bax = kit.axes([0, 2, 1], [0, 1.6, 0.5], width=5.2, height=3.6, show_y_axis=False)
        vals = [LEAKY, PROPER]
        cols = [self.colors[1], self.color]
        bs = VGroup(*[kit.bars(bax, [i + 0.2, i + 0.8], [v], color=c, fill_opacity=0.55) for i, (v, c) in
                      enumerate(zip(vals, cols))])
        tags = VGroup(*[kit.math_label(f"{v:.2f}", size=th.SIZE_LABEL, color=c).next_to(bax.c2p(i + 0.5, v), UP, buff=0.1)
                        for i, (v, c) in enumerate(zip(vals, cols))])
        names = VGroup(*[kit.prose(s, size=th.SIZE_LABEL, color=th.INK_2, width=2.2, align="center")
                         for s in ("screen first, then split", "screen inside each fold")])
        for i, nm in enumerate(names):
            nm.next_to(bax.c2p(i + 0.5, 0), DOWN, buff=0.2)
        floor = hline(bax, 1.0, 0, 2, color=th.INK_3, width=2)
        ftag = kit.prose(r"best possible: 1.00", size=th.SIZE_LABEL, color=th.INK_3, width=None)
        ftag.next_to(bax.c2p(0, 1.0), UP, buff=0.1).align_to(bax.c2p(0, 0), LEFT)
        side = kit.bullets([
            r"1000 predictors, all pure noise; 50 rows.",
            r"Keep the 10 predictors most correlated with $y$.",
            r"Then run 5-fold cross-validation.",
        ], size=th.SIZE_SMALL, width=5.4, marker_color=self.color)
        group = VGroup(VGroup(bax, floor, ftag, bs, tags, names), side).arrange(RIGHT, buff=0.8)
        self.place(group)
        with self.narrate(
            "Here is the leak that catches careful people. "
            "Suppose you have 1000 predictors and 50 rows, and the response is pure noise. "
            "Keep the 10 predictors most correlated with y, and then run five-fold cross-validation on those 10. "
            f"The score averages {LEAKY:.2f}, over 200 data sets. "
            "But the response is noise, so no rule can beat an error of 1. "
            "The screening step saw the held-out rows, and picked the predictors that happened to match them. "
            f"Repeat the screening inside each training fold, and the score is {PROPER:.2f}, which is honest. "
            "Any step that looks at the response belongs inside the fold."
        ) as t:
            self.play(FadeIn(side[0]), Create(bax), Create(floor), FadeIn(ftag), run_time=1.0)
            t.wait_until("Keep the 10")
            self.play(FadeIn(side[1]), FadeIn(side[2]), run_time=0.8)
            t.wait_until("The score averages")
            self.play(FadeIn(bs[0]), FadeIn(tags[0]), FadeIn(names[0]), run_time=1.0)
            t.wait_until("Repeat the screening")
            self.play(FadeIn(bs[1]), FadeIn(tags[1]), FadeIn(names[1]), run_time=1.0)

    def inside_the_fold(self):
        self.slide("inside-the-fold", "What belongs inside the fold", book_section="s-three-ways-a-validation-leaks")
        rows = kit.bullets([
            r"Centring and scaling: use training-fold means and spreads.",
            r"Imputing missing values.",
            r"Screening or selecting predictors by their link to $y$.",
            r"Choosing $\lambda$, the degree, or any other tuning constant.",
            r"Forming folds from patients, sites, or any repeated unit.",
            r"Ordering folds by time when the data have an order.",
        ], size=th.SIZE_SMALL, width=11.2, marker_color=self.color, buff=0.3)
        self.place(rows)
        with self.narrate(
            "Here is the rule in six lines. "
            "Centring and scaling use training-fold means and spreads. "
            "Imputing missing values happens inside the fold. "
            "So does any screening or selecting of predictors by their link to the response. "
            "So does choosing λ, the degree, or any other tuning constant, which is why you need nested "
            "cross-validation to report the error of the whole procedure. "
            "The postgraduate slide on reusing folds shows that gap. "
            "Form the folds from patients, sites, or whatever the repeated unit is. "
            "And when the data have an order, respect it."
        ) as t:
            for row, frag in zip(rows, ["Centring and scaling", "Imputing missing", "So does any screening",
                                        "So does choosing", "Form the folds", "And when the data"]):
                t.wait_until(frag)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.6)

    # More parameters than data --------------------------------------------------------------

    def risk_below_n(self):
        self.slide("risk-below-n", "Useless features cost σ² p / (n − p − 1)",
                   book_section="s-the-exact-risk-of-the-minimum-norm-interpolator")
        f = kit.formula(r"\mathbb{E}\lVert\hat\beta - \beta\rVert^2 = \frac{\sigma^2 p}{n - p - 1}, \qquad p < n - 1",
                        size=th.SIZE_MATH_SMALL)
        ax = kit.axes([0, 50, 10], [0, 10, 2], width=6.4, height=3.3, x_numbers=[0, 10, 20, 30, 40, 50], x_label="p")
        axis_nums(ax, ys=[0, 2, 4, 6, 8, 10])
        ps = list(range(1, 45))
        curve = trace(ax, ps, [mn_risk(p) for p in ps], self.color)
        dots = VGroup(*[VGroup(Dot(ax.c2p(p, mn_risk(p)), radius=0.08, color=self.colors[1]),
                               kit.math_label(f"{mn_risk(p):.2f}", size=th.SIZE_LABEL, color=self.colors[1])
                               .next_to(ax.c2p(p, mn_risk(p)), UP if p == 25 else LEFT, buff=0.15))
                        for p in (25, 40)])
        setup = cap(r"$n = 50$, $\beta = (1, 0, \dots, 0)$, $\sigma = 1$, features independent $N(0,1)$", size=th.SIZE_LABEL)
        plot = VGroup(ax, curve, dots)
        col = VGroup(f, setup, plot).arrange(DOWN, buff=0.35)
        self.place(col)
        with self.narrate(
            "Change the question. "
            "Keep 50 observations, and let the number of features p grow. "
            "Only the first feature matters, so β is 1 followed by zeros, with noise σ equal to 1. "
            "Every feature is an independent standard normal. "
            "Least squares then has an exact risk, the expected squared error of the coefficients: σ² p over n "
            "minus p minus 1. "
            f"At p equal to 25 that is {mn_risk(25):.2f}. "
            f"At p equal to 40 it is {mn_risk(40):.2f}. "
            "Each useless feature adds variance, and the cost accelerates as p approaches n, because the design "
            "matrix is close to singular."
        ) as t:
            self.play(FadeIn(setup), Write(f), run_time=1.6)
            t.wait_until("Least squares then")
            self.play(Create(ax), Create(curve), run_time=2.0)
            t.wait_until("At p equal to 25")
            self.play(FadeIn(dots[0]), run_time=0.6)
            t.wait_until("At p equal to 40")
            self.play(FadeIn(dots[1]), run_time=0.6)

    def interpolation(self):
        self.slide("interpolation", "At p = n the fit passes through every point",
                   book_section="s-the-exact-risk-of-the-minimum-norm-interpolator")
        r = kit.rng(2581)
        x8 = np.linspace(-1, 1, 8)
        y8 = 1 + 0.8 * x8 + 0.3 * r.normal(size=8)
        lo = 1.8
        ax = kit.axes([-1, 1, 1], [0, 4.4, 1], width=7.0, height=3.9, show_y_axis=False,
                      x_numbers=[-1, 0, 1], x_label="x")
        xx = np.linspace(-1, 1, 300)
        line = trace(ax, xx, np.polyval(np.polyfit(x8, y8, 1), xx) + lo, self.color, width=3.5)
        wild = trace(ax, xx, np.polyval(np.polyfit(x8, y8, 7), xx) + lo, self.colors[1], width=3.5)
        dots = pts(ax, x8, y8 + lo, th.INK_2, radius=0.09)
        leg = kit.legend([(r"\text{degree 1}", self.color), (r"\text{degree 7: 8 parameters}", self.colors[1])])
        group = VGroup(VGroup(ax, line, wild, dots), leg).arrange(RIGHT, buff=0.6)
        self.place(group)
        with self.narrate(
            "As p climbs towards n, the fit gets steadily more variable. "
            "Here are eight points. "
            "A straight line passes between them. "
            "A polynomial of degree 7 has eight coefficients, so its design matrix is square, and it passes "
            "through every point exactly. "
            "The training error is zero. "
            "Between the points, and near the ends, the curve swings far from anything the data suggest, and "
            "that swing is where the peak in the risk comes from. "
            "The classical story would stop here, because beyond this there are more parameters than data, and "
            "least squares is not even unique."
        ) as t:
            self.play(Create(ax), FadeIn(dots), run_time=1.0)
            t.wait_until("A straight line")
            self.play(Create(line), FadeIn(leg[0]), run_time=1.0)
            t.wait_until("A polynomial of degree 7")
            self.play(Create(wild), FadeIn(leg[1]), run_time=1.8)

    def min_norm(self):
        self.slide("min-norm", "Past n, pick the shortest interpolator",
                   book_section="s-the-exact-risk-of-the-minimum-norm-interpolator")
        f = kit.formula(r"\hat\beta = X^{+}y = X^\top\bigl(XX^\top\bigr)^{-1}y", size=th.SIZE_MATH_SMALL)
        pts_ = kit.bullets([
            r"With $p > n$, infinitely many $\beta$ satisfy $X\beta = y$.",
            r"Take the one with the smallest $\lVert\beta\rVert$.",
        ], size=th.SIZE_SMALL, width=5.6, marker_color=self.color)
        # Geometry: the solution set is a line; the shortest solution is the foot of the perpendicular.
        origin = np.array([-1.6, -1.2, 0.0])
        direction = np.array([np.cos(np.radians(35)), np.sin(np.radians(35)), 0.0])
        normal = np.array([-direction[1], direction[0], 0.0])
        foot = origin + normal * 1.9
        sol = Line(foot - direction * 2.4, foot + direction * 2.4, color=self.colors[1], stroke_width=4)
        orig = Dot(origin, radius=0.08, color=th.INK)
        short = Line(origin, foot, color=self.color, stroke_width=4)
        fdot = Dot(foot, radius=0.09, color=self.color)
        other = Dot(foot + direction * 1.5, radius=0.07, color=th.INK_3)
        longer = Line(origin, foot + direction * 1.5, color=th.INK_4, stroke_width=2.5)
        sq = Square(0.22, color=th.INK_3, stroke_width=2).move_to(foot - normal * 0.11 - direction * 0.11)
        sq.rotate(np.radians(35))
        lab = kit.math_label(r"\hat\beta", size=th.SIZE_LABEL, color=self.color).next_to(fdot, UP + LEFT, buff=0.1)
        lsol = kit.math_label(r"X\beta = y", size=th.SIZE_LABEL, color=self.colors[1]).next_to(sol, RIGHT, buff=0.1)
        picture = VGroup(sol, longer, short, orig, fdot, other, sq, lab, lsol)
        left = VGroup(f, pts_).arrange(DOWN, buff=0.6, aligned_edge=LEFT)
        group = VGroup(left, picture).arrange(RIGHT, buff=0.9)
        self.place(group)
        with self.narrate(
            "When p exceeds n, the equations X β equals y have infinitely many solutions. "
            "In coefficient space they form a flat set, drawn here as a line. "
            "Every point on it fits the data exactly. "
            "Choose the one closest to the origin, the shortest. "
            "It is the foot of the perpendicular, and it has a formula: X transpose, times X X transpose "
            "inverse, times y. "
            "When p is below n this same recipe is ordinary least squares, so one formula covers both sides of "
            "the threshold."
        ) as t:
            self.play(FadeIn(pts_[0], shift=RIGHT * 0.15), Create(sol), FadeIn(lsol), run_time=1.4)
            t.wait_until("Every point on it")
            self.play(FadeIn(other), Create(longer), run_time=0.8)
            t.wait_until("Choose the one closest")
            self.play(FadeIn(pts_[1], shift=RIGHT * 0.15), FadeIn(orig), Create(short), FadeIn(fdot), FadeIn(sq),
                      FadeIn(lab), run_time=1.4)
            t.wait_until("It is the foot")
            self.play(Write(f), run_time=1.2)

    def exact_risk(self):
        self.slide("exact-risk", "An exact formula for the risk",
                   book_section="s-the-exact-risk-of-the-minimum-norm-interpolator")
        f = kit.formula(
            r"\mathbb{E}\lVert\hat\beta - \beta\rVert^2 = \begin{cases} "
            r"\dfrac{\sigma^2 p}{n - p - 1}, & p < n - 1 \\[1.5ex] "
            r"\lVert\beta\rVert^2\Bigl(1 - \dfrac{n}{p}\Bigr) + \dfrac{\sigma^2 n}{p - n - 1}, & p > n + 1 "
            r"\end{cases}", size=th.SIZE_MATH_SMALL)
        ps = (25, 40, 100, 200)
        rows = [[f"${p}$", num(mn_risk(p))] for p in ps]
        tab = kit.table(rows, header=[r"$p$", "risk"], align="r", size=th.SIZE_SMALL)
        note = cap(r"$n = 50$, $\lVert\beta\rVert = \sigma = 1$", size=th.SIZE_LABEL)
        right = VGroup(tab, note).arrange(DOWN, buff=0.4)
        group = VGroup(f, right).arrange(RIGHT, buff=0.8)
        self.place(group)
        with self.narrate(
            "When the rows of X are independent standard normals, the risk has a closed form on each side of the "
            "threshold. "
            "Below it, we have seen the formula already. "
            "Above it, there is a bias term, the squared length of β times 1 minus n over p, and a variance "
            "term, σ² n over p minus n minus 1. "
            "Both pieces use one fact: the average of the inverse of a random Wishart matrix. "
            "Both blow up as p approaches n. "
            f"With n equal to 50, the risk is {mn_risk(25):.2f} at p equal to 25, {mn_risk(40):.2f} at 40, "
            f"{mn_risk(100):.2f} at 100, and {mn_risk(200):.2f} at 200."
        ) as t:
            self.play(Write(f), run_time=2.0)
            t.wait_until("Both blow up")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(note), run_time=0.6)
            t.wait_until("With n equal to 50")
            self.play(FadeIn(VGroup(*tab.cells[1], *tab.cells[2], *tab.cells[3], *tab.cells[4])), run_time=1.2)

    def double_descent(self):
        self.slide("double-descent", "The risk falls again past the peak",
                   book_section="s-the-exact-risk-of-the-minimum-norm-interpolator")
        ax = kit.axes([0, 200, 50], [0, 10, 2], width=8.0, height=4.0, x_numbers=[0, 50, 100, 150, 200], x_label="p")
        axis_nums(ax, ys=[0, 2, 4, 6, 8, 10])
        segs, cur = [], []
        for p in range(1, 201):
            v = mn_risk(p)
            if np.isnan(v) or v > 10:
                if cur:
                    segs.append(cur)
                cur = []
            else:
                cur.append(p)
        if cur:
            segs.append(cur)
        curves = VGroup(*[trace(ax, s, [mn_risk(p) for p in s], self.color) for s in segs])
        sim_ps = [p for p in MN_SIM if MN_SIM[p] <= 10]
        sim = pts(ax, sim_ps, [MN_SIM[p] for p in sim_ps], self.colors[1], radius=0.08)
        vl = kit.vline(ax, N_F, 10, color=th.INK_4)
        vtag = kit.math_label(r"p = n", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax.c2p(N_F, 10), RIGHT, buff=0.15)
        leg = kit.legend([(r"\text{formula}", self.color), (r"\text{simulation}", self.colors[1])])
        group = VGroup(VGroup(ax, vl, vtag, curves, sim), leg).arrange(RIGHT, buff=0.6)
        self.place(group)
        with self.narrate(
            "Here is the formula, and a simulation with 400 random designs at each p. "
            "The risk rises, as classical theory says. "
            "It explodes at p equal to n, where the fit barely manages to interpolate. "
            "And then it comes back down. "
            "The simulation agrees with the formula to within a few per cent away from the peak. "
            "This is double descent: a second fall in the risk, in the region where the model has more "
            "parameters than data."
        ) as t:
            self.play(Create(ax), Create(vl), FadeIn(vtag), run_time=0.8)
            t.wait_until("The risk rises")
            self.play(Create(curves[0]), FadeIn(leg[0]), run_time=1.6)
            t.wait_until("It explodes")
            self.play(Create(curves[1]), run_time=1.6)
            t.wait_until("The simulation agrees")
            self.play(FadeIn(sim), FadeIn(leg[1]), run_time=1.2)

    def floor(self):
        self.slide("floor", "The second descent has a floor",
                   book_section="s-the-exact-risk-of-the-minimum-norm-interpolator")
        ax = kit.axes([70, 400, 100], [0, 3, 1], width=6.6, height=3.6, x_numbers=[100, 200, 300, 400], x_label="p")
        axis_nums(ax, ys=[0, 1, 2, 3])
        ps = list(range(70, 401, 3))
        curve = trace(ax, ps, [mn_risk(p) for p in ps], self.color)
        zero = hline(ax, 1.0, 70, 400, color=th.INK_3, width=2)
        ztag = kit.prose(r"predicting zero: 1", size=th.SIZE_LABEL, color=th.INK_3, width=None)
        ztag.next_to(ax.c2p(400, 1.0), DOWN, buff=0.12).align_to(ax.c2p(400, 0), RIGHT)
        dots = VGroup(*[VGroup(Dot(ax.c2p(p, mn_risk(p)), radius=0.08, color=self.colors[1]),
                               kit.math_label(f"{mn_risk(p):.2f}", size=th.SIZE_LABEL, color=self.colors[1])
                               .next_to(ax.c2p(p, mn_risk(p)), UP + RIGHT, buff=0.1)) for p in (100, 200)])
        box = kit.callout("note", r"Benign overfitting needs features with uneven spread. That is the research tier.",
                          "advanced", width=4.6, size=th.SIZE_SMALL)
        group = VGroup(VGroup(ax, zero, ztag, curve, dots), box).arrange(RIGHT, buff=0.6)
        self.place(group)
        with self.narrate(
            "Zoom in past the peak. "
            "The variance term falls, because the shortest interpolator spreads the noise over more directions. "
            "The bias term rises, because it captures a shrinking fraction of β. "
            f"At p equal to 100 the risk is {mn_risk(100):.2f}, and at 200 it is {mn_risk(200):.2f}. "
            "But look at the dashed line. "
            "Predicting zero for every coefficient has risk 1, and the interpolator stays above it for ever. "
            "In this isotropic setting, with every feature equally spread, the second descent helps only "
            "compared with the peak. "
            "Explicit penalties such as ridge are still the safer tool, and the research tier shows when "
            "interpolation is benign."
        ) as t:
            self.play(Create(ax), Create(curve), run_time=1.6)
            t.wait_until("At p equal to 100")
            self.play(FadeIn(dots), run_time=0.8)
            t.wait_until("But look at")
            self.play(Create(zero), FadeIn(ztag), run_time=0.8)
            t.wait_until("Explicit penalties")
            self.play(FadeIn(box, shift=UP * 0.1), run_time=0.8)
