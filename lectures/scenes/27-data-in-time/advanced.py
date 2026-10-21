"""Chapter 27, advanced undergraduate tier: working with a time series in practice.

A longer lecture that follows the undergraduate pages and their deep file. It
teaches what neither the undergraduate lecture (variance of a mean, stationarity,
the correlogram, AR(1) and MA(1), differencing, spurious regression, smoothing)
nor the postgraduate lecture (L2 theory, ergodicity, long-run variance, unit
roots, SPRT, CUSUM) covers: reading a correlogram and the PACF, differencing too
little or too much, seasons, honest forecast evaluation and intervals, valid
intervals for a mean under dependence, and control charts on dependent data.

Numbers (all computed at module level with numpy and scipy; each simulation has
its own seed):

- Foundation, a room's temperature, AR(1) phi = 0.8, n = 150 (seed 2760): lag-1
  and lag-5 sample slopes 0.81 and 0.19. Half-life ln 0.5 / ln phi = 3.1 steps
  for phi = 0.8, 0.76 for phi = 0.4.
- White noise, n = 100 (seed 2772): band 1.96 / 10 = 0.196; lag 10 crosses at
  0.21. In 4000 noise series (seed 2799), 51% cross somewhere in 20 lags.
- AR(1) phi = 0.7, n = 200: Bartlett sd of rho-hat at lag 10 is 0.120 (lag 1:
  0.050); naive 1/sqrt(n) = 0.071. 3000 series (seed 2773): sd 0.113 at lag 10
  (0.052 at lag 1); 23% fall outside the naive band 0.139; true rho_10 = 0.028.
- AR(2) 0.5, 0.3, n = 400 (seed 2774), band 0.098: ACF 0.71, 0.63, 0.51; PACF
  0.71, 0.26, then -0.02. Theory rho_1 = 0.714, rho_2 = 0.657, phi_22 = 0.30.
- MA(1) theta = 0.7, n = 400 (seed 2775): ACF 0.50 then 0.05; theory 0.470.
  PACF 0.50, -0.27, 0.24; theory -theta^k (1 - theta^2)/(1 - theta^(2k+2)).
- MA(1) rho_1 = theta/(1 + theta^2) <= 1/2; theta = 0.5 and 2 both give 0.4.
- AR(2) roots (distance from zero): (0.5, 0.3) gives 1.17 and 2.84; (0.6, 0.5)
  gives 0.94 and 2.14. Complex roots at (1, -0.5): period 2 pi / arccos(1 / (2
  sqrt 0.5)) = 8; rho_1 = 0.667, rho_3 to rho_6 = -0.17, -0.25, -0.17, -0.04.
- Ljung-Box, AR(1) phi = 0.7, n = 200 (seed 2777), h = 10: raw Q = 288.5 against
  chi2_10 cut-off 18.3; phi-hat 0.765; AR(1) residuals Q = 4.80 against chi2_9
  16.92, p = 0.85. AR(1) fitted to the AR(2) series: Q = 42.4, p < 0.001.
- Trend: x_t = t, n = 100 gives ACF 0.97, 0.85, 0.70 at lags 1, 5, 10. Line
  0.3 t plus N(0, 9) noise (seed 2778): 0.86 at lag 1, 0.62 at lag 10.
- Over-differencing white noise, n = 500 (seed 2779): lag-1 ACF of the
  difference -0.49; variance ratio 2.07. Mean lag-1 ACF of differences over
  1000 series (seed 2780): random walk with drift 0.00, line plus noise -0.50.
- 30-step intervals, shocks sd 1: random walk 1.96 sqrt(30) = 10.7; line 1.96.
- Monthly series, ten years, level 100 + 1.2 t, season 1 + 0.25 sin(...),
  AR(0.4) log noise (seed 2790): ACF at lags 6, 12, 24, 36 = 0.20, 0.74, 0.52,
  0.32. Peak minus trough 58 (year 1), 124 (year 10) raw; 0.56 and 0.55 in logs.
  Seasonal difference of logs: mean 0.087 (9% a year), sd 0.302 -> 0.067, lag-1
  ACF 0.46. After one more difference: lag 1 -0.30, lag 12 -0.37, lag 13 0.20.
- Benchmarks, last 24 months held out, MAE: mean 69.2, naive 71.8, drift 61.4,
  seasonal naive 20.8. Rolling origin, 37 origins (months 72 to 108), horizon 12:
  naive MAE 16.8, 61.7, 17.1 at h = 1, 6, 12; seasonal naive 16.6, 16.4, 17.1;
  seasonal naive mean 16.9.
- Random folds, AR(1) phi = 0.9, n = 400 (seed 2792): 80 held out (54 with both
  neighbours still in training), neighbour average RMSE 0.75 on those 54; 12-step
  forecast 0.9^12 x_(t-12) RMSE 1.92 on all 80; ratio 2.6.
- Smoothing as ARIMA(0,1,1): alpha = 1 + theta; theta = -0.6 gives 0.4. Error sd
  sqrt(1 + (h - 1) alpha^2): 1.56 at h = 10, 2.69 at h = 40. AR(1) phi = 0.9:
  2.15 and 2.29; limit 1 / sqrt(1 - 0.81) = 2.29.
- Wrong interval, 2000 random walks of 100 (seed 2793): stationary AR(1)
  interval covers 93%, 84%, 61% at h = 1, 5, 20; random-walk interval 94 to 95%.
- Mean of AR(1) phi = 0.7, n = 200: true sd 0.234, naive 0.099. 40 intervals
  (seed 2804): 15 miss. Coverage over 2000 series (seeds 2801 to 2803), naive
  and corrected: n = 50 57% and 88%; n = 200 58% and 92%; n = 800 58% and 95%;
  mean phi-hat 0.62, 0.68, 0.70. Block bootstrap (seed 2805, 800 series, 299
  resamples), n = 200: b = 1 59%, b = 10 87%, b = 20 87%. Mean bootstrap SE
  over 150 series (seed 2806): b = 1, 2, 5, 10, 20, 40 give 0.096, 0.125, 0.167,
  0.194, 0.202, 0.189. rho^k < 0.1 after 7 lags.
- Control charts, AR(1) phi = 0.7, sd 1 (seed 2808 for 100 points, 2809 for
  400000): moving-range sigma-hat 0.548, limits 1.64, 19 of 100 outside.
  Expected sigma-hat sigma sqrt(1 - phi) = 0.548 (mean of 400 samples 0.548).
  False-alarm rate and average run length: independent 0.0027, 370; true sigma
  0.0028, 355; moving-range limits 0.100, 10. Residual chart limits 3 x 0.714 =
  2.14: 0 of 99 outside, rate 0.0027, run length 368 (seed 2809).
- Shift of 2 sigma (seed 2811, 6000 runs): mean points to signal 12.0 (median 8)
  for the data chart, 38.7 (median 12) for the residual chart; 2% and 28% still
  silent after 50 points. Example run (seed 2815): data chart signals on shifted
  point 2, residual chart on point 37. Residuals after the first shifted one are
  shifted by (1 - phi) x 2 = 0.6, which is 0.84 residual sd.
- CUSUM (k = 0.5, h = 5, in each chart's own sd units, one-sided, 3000 runs):
  on raw readings the mean time to a false alarm is 73 points (seed 2820); for a
  shift of 1 sigma (seed 2821) the mean points to signal are 12 (CUSUM on raw
  readings), 52 (CUSUM on residuals), 177 (3-sigma residual chart).
"""

from manim import *
from scipy import signal, stats

import kit
from kit import theme as th

# Spoken forms for this scene's acronyms. The kit's `say=` bypasses its own
# pronunciation rules, so apply them here first and then the kit's.
SAY = [
    ("PACF", "P A C F"),
    ("ACF", "A C F"),
    ("AR(1)", "A R one"),
    ("AR(2)", "A R two"),
    ("MA(1)", "M A one"),
    ("ARIMA", "arima"),
    ("CUSUM", "cusum"),
]


def spoken_form(text):
    from kit.narration import spoken, split_sentences

    out = []
    for sentence in split_sentences(text):
        for a, b in SAY:
            sentence = sentence.replace(a, b)
        voiced = spoken(sentence)
        out.append(voiced[:1].upper() + voiced[1:])
    return " ".join(out)


def ar1(r, n, phi, sd=1.0, burn=200):
    e = r.normal(0, sd, n + burn)
    return signal.lfilter([1.0], [1.0, -phi], e)[burn:]


def acf(x, kmax):
    x = np.asarray(x) - np.mean(x)
    d = np.sum(x * x)
    return np.array([np.sum(x[: len(x) - k] * x[k:]) / d for k in range(kmax + 1)])


def pct(v):
    return f"{100 * v:.0f}"


# Numbers --------------------------------------------------------------------
# Every figure shown or spoken below comes from these computations.


def arma(r, n, ar=(), ma=(), sd=1.0, burn=300):
    """A simulated ARMA series: shocks of standard deviation `sd`, run in for `burn` steps."""
    e = r.normal(0, sd, n + burn)
    return signal.lfilter([1.0, *ma], [1.0, *[-a for a in ar]], e)[burn:]


def pacf(x, kmax):
    """Sample partial autocorrelations from the Yule-Walker equations (Durbin-Levinson)."""
    rho = acf(x, kmax)
    out = [1.0, rho[1]]
    phi = np.zeros((kmax + 1, kmax + 1))
    phi[1, 1] = rho[1]
    for k in range(2, kmax + 1):
        num = rho[k] - sum(phi[k - 1, j] * rho[k - j] for j in range(1, k))
        den = 1 - sum(phi[k - 1, j] * rho[j] for j in range(1, k))
        phi[k, k] = num / den
        for j in range(1, k):
            phi[k, j] = phi[k - 1, j] - phi[k, k] * phi[k - 1, k - j]
        out.append(phi[k, k])
    return np.array(out)


def ljung_box(x, h):
    n = len(x)
    rho = acf(x, h)
    return float(n * (n + 2) * np.sum(rho[1:] ** 2 / (n - np.arange(1, h + 1))))


def bartlett_sd(rho_fn, k, n, jmax=500):
    """Bartlett's large-sample standard deviation of the sample autocorrelation at lag k."""
    j = np.arange(1, jmax)
    v = np.sum((rho_fn(j + k) + rho_fn(np.abs(j - k)) - 2 * rho_fn(j) * rho_fn(k)) ** 2)
    return float(np.sqrt(v / n))


def true_sd_mean(n, phi, sd_eps=1.0):
    g0 = sd_eps**2 / (1 - phi**2)
    k = np.arange(1, n)
    return float(np.sqrt(g0 / n * (1 + 2 * np.sum((1 - k / n) * phi**k))))


def ar1_fit(x):
    xc = x - x.mean()
    return float(np.sum(xc[1:] * xc[:-1]) / np.sum(xc**2))


def block_means(x, b, B, r):
    """Means of B moving-block bootstrap resamples with block length b."""
    n = len(x)
    k = int(np.ceil(n / b))
    starts = r.integers(0, n - b + 1, size=(B, k))
    idx = (starts[:, :, None] + np.arange(b)).reshape(B, -1)[:, :n]
    return x[idx].mean(1)


# Foundations -------------------------------------------------------------------
PHI_T = 0.8  # a room's temperature, one reading a minute
X_T = ar1(kit.rng(2760), 150, PHI_T, sd=0.5)
ACF_T = acf(X_T, 6)
HALF_LIFE = float(np.log(0.5) / np.log(PHI_T))
HALF_LIFE_LOW = float(np.log(0.5) / np.log(0.4))

# Reading a correlogram ---------------------------------------------------------
N_WN = 100
BAND_WN = 1.96 / np.sqrt(N_WN)
WN = kit.rng(2772).normal(size=N_WN)
WN_ACF = acf(WN, 20)
WN_CROSS = [k for k in range(1, 21) if abs(WN_ACF[k]) > BAND_WN]
_r = kit.rng(2799)
WN_ANY = np.mean([np.any(np.abs(acf(_r.normal(size=N_WN), 20)[1:]) > BAND_WN) for _ in range(4000)])

PHI_B, N_B = 0.7, 200
_rho_b = lambda j: PHI_B ** np.abs(j)
BART1, BART10 = bartlett_sd(_rho_b, 1, N_B), bartlett_sd(_rho_b, 10, N_B)
NAIVE_BAND_SD = 1 / np.sqrt(N_B)
_r = kit.rng(2773)
_sim = np.array([acf(ar1(_r, N_B, PHI_B), 10)[[1, 10]] for _ in range(3000)])
SIM1, SIM10 = _sim.std(0)
OUT10 = float(np.mean(np.abs(_sim[:, 1]) > 1.96 * NAIVE_BAND_SD))
SIM10_VALS = _sim[:, 1]

AR2 = (0.5, 0.3)
N_AR2 = 400
X_AR2 = arma(kit.rng(2774), N_AR2, ar=AR2)
ACF_AR2, PACF_AR2 = acf(X_AR2, 10), pacf(X_AR2, 10)
BAND_400 = 1.96 / np.sqrt(N_AR2)
AR2_RHO1 = AR2[0] / (1 - AR2[1])
AR2_RHO2 = AR2[0] * AR2_RHO1 + AR2[1]

THETA = 0.7
X_MA = arma(kit.rng(2775), N_AR2, ma=(THETA,))
ACF_MA, PACF_MA = acf(X_MA, 10), pacf(X_MA, 10)
MA_RHO1 = THETA / (1 + THETA**2)
MA_PACF = [-((-THETA) ** k) * (1 - THETA**2) / (1 - THETA ** (2 * (k + 1))) for k in range(1, 11)]


def rho1_of(theta):
    return theta / (1 + theta**2)


ROOTS_IN = np.sort(np.abs(np.roots([-AR2[1], -AR2[0], 1])))
ROOTS_OUT = np.sort(np.abs(np.roots([-0.5, -0.6, 1])))

P1, P2 = 1.0, -0.5  # complex roots: a pseudo-cycle
CYCLE_PERIOD = 2 * np.pi / np.arccos(P1 / (2 * np.sqrt(-P2)))
X_CYC = arma(kit.rng(2776), 120, ar=(P1, P2))
RHO_CYC = [1.0, P1 / (1 - P2)]
for _k in range(2, 21):
    RHO_CYC.append(P1 * RHO_CYC[-1] + P2 * RHO_CYC[-2])
RHO_CYC = np.array(RHO_CYC)

X_LB = ar1(kit.rng(2777), 200, 0.7)
PHI_LB = ar1_fit(X_LB)
RES_LB = X_LB[1:] - PHI_LB * X_LB[:-1]
Q_RAW, Q_RES = ljung_box(X_LB, 10), ljung_box(RES_LB, 10)
Q_CRIT = stats.chi2.ppf(0.95, 9)
P_RES = stats.chi2.sf(Q_RES, 9)
PHI_MIS = acf(X_AR2, 1)[1]
RES_MIS = X_AR2[1:] - PHI_MIS * X_AR2[:-1]
Q_MIS = ljung_box(RES_MIS, 10)
P_MIS = stats.chi2.sf(Q_MIS, 9)
ACF_RES_LB = acf(RES_LB, 20)
Q_CRIT10 = stats.chi2.ppf(0.95, 10)

# Differencing ------------------------------------------------------------------
T100 = np.arange(1, 101)
TREND_ACF = acf(T100, 10)
X_TN = 0.3 * np.arange(100) + kit.rng(2778).normal(0, 3, 100)
TN_ACF = acf(X_TN, 12)
W500 = kit.rng(2779).normal(size=500)
W_DIFF = np.diff(W500)
WD_RHO1 = acf(W_DIFF, 1)[1]
WD_VAR = W_DIFF.var() / W500.var()
W_ACF, WD_ACF = acf(W500, 10), acf(W_DIFF, 10)
BAND_500 = 1.96 / np.sqrt(500)
_r = kit.rng(2781)
X_RWD = np.cumsum(0.3 + _r.normal(size=300))
X_TRD = 0.3 * np.arange(300) + kit.rng(2782).normal(size=300)
_r = kit.rng(2780)
_rw, _tr = [], []
for _ in range(1000):
    _rw.append(acf(np.diff(np.cumsum(0.3 + _r.normal(size=300))), 1)[1])
    _tr.append(acf(np.diff(0.3 * np.arange(300) + _r.normal(size=300)), 1)[1])
RW_RHO1, TR_RHO1 = float(np.mean(_rw)), float(np.mean(_tr))
H_FAN = np.arange(1, 31)

# Seasonality and forecasting ----------------------------------------------------
NM = 120
_t = np.arange(NM)
Y = (100 + 1.2 * _t) * (1 + 0.25 * np.sin(2 * np.pi * (_t % 12) / 12 - 1.2)) * np.exp(
    ar1(kit.rng(2790), NM, 0.4, sd=0.04)
)
LY = np.log(Y)
Y_ACF = acf(Y, 36)
RANGE_RAW = (Y[:12].max() - Y[:12].min(), Y[-12:].max() - Y[-12:].min())
RANGE_LOG = (LY[:12].max() - LY[:12].min(), LY[-12:].max() - LY[-12:].min())
D12 = LY[12:] - LY[:-12]
DD12 = np.diff(D12)
D12_ACF, DD_ACF = acf(D12, 13), acf(DD12, 13)
SD_LY, SD_D12, SD_DD = LY.std(), D12.std(), DD12.std()
GROWTH = float(np.exp(D12.mean()) - 1)
BAND_120 = 1.96 / np.sqrt(NM)

TR_Y, TE_Y = Y[:96], Y[96:]
HOLD = {
    "Mean": np.full(24, TR_Y.mean()),
    "Naive": np.full(24, TR_Y[-1]),
    "Drift": TR_Y[-1] + (TR_Y[-1] - TR_Y[0]) / 95 * np.arange(1, 25),
    "Seasonal naive": np.array([TR_Y[-12 + (h % 12)] for h in range(24)]),
}
HOLD_MAE = {k: float(np.abs(TE_Y - v).mean()) for k, v in HOLD.items()}

H_ROLL = 12
_orig = range(72, NM - H_ROLL + 1)
ROLL_N, ROLL_S = [], []
for _o in _orig:
    _tr_, _te_ = Y[:_o], Y[_o : _o + H_ROLL]
    ROLL_N.append(np.abs(_te_ - _tr_[-1]))
    ROLL_S.append(np.abs(_te_ - _tr_[-12:][np.arange(H_ROLL) % 12]))
ROLL_N, ROLL_S = np.mean(ROLL_N, 0), np.mean(ROLL_S, 0)
ROLL_S_MEAN = float(ROLL_S.mean())
N_ORIGINS = len(_orig)

_r = kit.rng(2792)
X_LEAK = ar1(_r, 400, 0.9)
LEAK_IDX = _r.choice(np.arange(12, 388), 80, replace=False)
_held = set(int(i) for i in LEAK_IDX)
# Interpolate only the held-out points whose two neighbours are still in the training set.
LEAK_OK = np.array([i for i in LEAK_IDX if int(i) - 1 not in _held and int(i) + 1 not in _held])
LEAK_INTERP = float(np.sqrt(np.mean((X_LEAK[LEAK_OK] - 0.5 * (X_LEAK[LEAK_OK - 1] + X_LEAK[LEAK_OK + 1])) ** 2)))
LEAK_AHEAD = float(np.sqrt(np.mean((X_LEAK[LEAK_IDX] - 0.9**12 * X_LEAK[LEAK_IDX - 12]) ** 2)))

ALPHA = 0.4
THETA_ES = ALPHA - 1
SD_RW = lambda h: np.sqrt(1 + (h - 1) * ALPHA**2)
SD_AR = lambda h: np.sqrt((1 - 0.9 ** (2 * h)) / (1 - 0.9**2))
SD_AR_LIM = 1 / np.sqrt(1 - 0.9**2)

_r = kit.rng(2793)
_cov = {1: [0, 0], 5: [0, 0], 20: [0, 0]}
_R = 2000
for _ in range(_R):
    _x = np.cumsum(_r.normal(size=100))
    _ph = float(np.clip(ar1_fit(_x), -0.999, 0.999))
    _s2 = np.var(_x[1:] - _ph * _x[:-1], ddof=1)
    _s2rw = np.var(np.diff(_x), ddof=1)
    for _h in _cov:
        _fut = _x[-1] + _r.normal(size=_h).sum()
        _v = _s2 * (1 - _ph ** (2 * _h)) / (1 - _ph**2)
        _cov[_h][0] += abs(_fut - ((_x[-1] - _x.mean()) * _ph**_h + _x.mean())) < 1.96 * np.sqrt(_v)
        _cov[_h][1] += abs(_fut - _x[-1]) < 1.96 * np.sqrt(_h * _s2rw)
COV_RW = {h: (v[0] / _R, v[1] / _R) for h, v in _cov.items()}

# Inference under dependence -----------------------------------------------------
PHI_E = 0.7
SD_EPS_E = 1.0
_r = kit.rng(2804)
X_INT = [ar1(_r, 200, PHI_E) for _ in range(40)]
INT_MISS = [abs(x.mean()) > 1.96 * x.std(ddof=1) / np.sqrt(200) for x in X_INT]
TRUE_SD = true_sd_mean(200, PHI_E)
NAIVE_SD = float(np.sqrt(1 / (1 - PHI_E**2) / 200))


def corrected_half(x):
    ph = ar1_fit(x)
    infl = max((1 + ph) / (1 - ph), 1.0)
    return 1.96 * x.std(ddof=1) / np.sqrt(len(x)) * np.sqrt(infl)


COV_N = {}
PHI_MEANS = {}
for _n, _seed in ((50, 2801), (200, 2802), (800, 2803)):
    _r = kit.rng(_seed)
    _c = np.zeros(2)
    _ph = []
    for _ in range(2000):
        _x = ar1(_r, _n, PHI_E)
        _ph.append(ar1_fit(_x))
        _c += [abs(_x.mean()) < 1.96 * _x.std(ddof=1) / np.sqrt(_n), abs(_x.mean()) < corrected_half(_x)]
    COV_N[_n] = _c / 2000
    PHI_MEANS[_n] = float(np.mean(_ph))

_r = kit.rng(2805)
_cb = {1: 0, 10: 0, 20: 0}
_R = 800
for _ in range(_R):
    _x = ar1(_r, 200, PHI_E)
    for _b in _cb:
        _lo, _hi = np.percentile(block_means(_x, _b, 299, _r), [2.5, 97.5])
        _cb[_b] += _lo < 0 < _hi
COV_BLOCK = {b: v / _R for b, v in _cb.items()}

_r = kit.rng(2806)
BLOCKS = [1, 2, 5, 10, 20, 40]
_se = {b: [] for b in BLOCKS}
for _ in range(150):
    _x = ar1(_r, 200, PHI_E)
    for _b in BLOCKS:
        _se[_b].append(block_means(_x, _b, 200, _r).std())
SE_BLOCK = {b: float(np.mean(v)) for b, v in _se.items()}
X_BLK = ar1(kit.rng(2807), 60, PHI_E)
BLK_STARTS = kit.rng(2812).integers(0, 51, 6)
SE_NAIVE_FORMULA = NAIVE_SD

# Control charts on dependent data -------------------------------------------------
PHI_F = 0.7
SD_EPS_F = float(np.sqrt(1 - PHI_F**2))
X_F1 = ar1(kit.rng(2808), 100, PHI_F, sd=SD_EPS_F)
SIGMA_MR = float(np.mean(np.abs(np.diff(X_F1))) / 1.128)
_N = 400_000
X_LONG = ar1(kit.rng(2809), _N, PHI_F, sd=SD_EPS_F)
_I = kit.rng(2810).normal(size=_N)
RATE_IID = float(np.mean(np.abs(_I) > 3))
ARL_IID = _N / np.sum(np.abs(_I) > 3)
ARL_IID_TH = float(1 / (2 * stats.norm.sf(3)))
RATE_IID_TH = float(2 * stats.norm.sf(3))
N_ALARM_F1 = int(np.sum(np.abs(X_F1) > 3 * SIGMA_MR))
RES_F1 = X_F1[1:] - PHI_F * X_F1[:-1]
N_RES_F1 = int(np.sum(np.abs(RES_F1) > 3 * np.sqrt(1 - PHI_F**2)))
RATE_TRUE = float(np.mean(np.abs(X_LONG) > 3))
ARL_TRUE = _N / np.sum(np.abs(X_LONG) > 3)
_sh = [np.mean(np.abs(np.diff(ar1(kit.rng(9000 + i), 100, PHI_F, sd=SD_EPS_F)))) / 1.128 for i in range(400)]
SIGMA_MR_MEAN = float(np.mean(_sh))
LIM_MR = 3 * np.sqrt(1 - PHI_F)  # 3 x the expected moving-range estimate of sigma
RATE_MR = float(np.mean(np.abs(X_LONG) > LIM_MR))
ARL_MR = _N / np.sum(np.abs(X_LONG) > LIM_MR)
_res = X_LONG[1:] - PHI_F * X_LONG[:-1]
RATE_RES = float(np.mean(np.abs(_res) > 3 * SD_EPS_F))
ARL_RES = len(_res) / np.sum(np.abs(_res) > 3 * SD_EPS_F)

_r = kit.rng(2811)
_reps, _cap, _d = 6000, 400, 2.0
_lat0 = _r.normal(0, 1, _reps)
_e = _r.normal(0, SD_EPS_F, (_reps, _cap))
_lat = np.empty((_reps, _cap))
_prev = _lat0
for _i in range(_cap):
    _prev = PHI_F * _prev + _e[:, _i]
    _lat[:, _i] = _prev
_obs = _lat + _d
_po = np.concatenate([_lat0[:, None], _obs[:, :-1]], axis=1)
_rs = _obs - PHI_F * _po


def _first(mask):
    return np.where(mask.any(1), mask.argmax(1) + 1, _cap + 1)


_raw_rl, _res_rl = _first(np.abs(_obs) > 3), _first(np.abs(_rs) > 3 * SD_EPS_F)
ARL1_RAW, ARL1_RES = float(_raw_rl.mean()), float(_res_rl.mean())
MED1_RAW, MED1_RES = float(np.median(_raw_rl)), float(np.median(_res_rl))
MISS50_RAW, MISS50_RES = float(np.mean(_raw_rl > 50)), float(np.mean(_res_rl > 50))
del _lat, _obs, _po, _rs, _e

# One example of a shift, for the picture on the shift slide.
_r = kit.rng(2815)
_lat = ar1(_r, 100, PHI_F, sd=SD_EPS_F)
X_SHIFT = _lat.copy()
X_SHIFT[50:] += _d
RES_SHIFT = X_SHIFT[1:] - PHI_F * X_SHIFT[:-1]
RAW_FIRST = int(np.flatnonzero(np.abs(X_SHIFT[50:]) > 3)[0]) + 1  # which shifted point first signals
RES_FIRST = int(np.flatnonzero(np.abs(RES_SHIFT[49:]) > 3 * SD_EPS_F)[0]) + 1


# CUSUM (k = 0.5, h = 5, in units of the chart's own sd) on raw readings and on residuals.


def _cusum_runs(d, reps, seed, cap=3000, k=0.5, h=5.0):
    """First signal times of an upper CUSUM on the data, a CUSUM on residuals, and a 3-sigma residual chart."""
    r = kit.rng(seed)
    lat = r.normal(0, 1, reps)
    prev = lat.copy()
    s_raw, s_res = np.zeros(reps), np.zeros(reps)
    out = {n: np.full(reps, cap + 1.0) for n in ("raw", "res", "shew")}
    for i in range(1, cap + 1):
        lat = PHI_F * lat + r.normal(0, SD_EPS_F, reps)
        obs = lat + d
        z = (obs - PHI_F * prev) / SD_EPS_F
        prev = obs
        s_raw = np.maximum(0, s_raw + obs - k)
        s_res = np.maximum(0, s_res + z - k)
        for name, hit in (("raw", s_raw > h), ("res", s_res > h), ("shew", np.abs(z) > 3)):
            new = hit & (out[name] > cap)
            out[name][new] = i
    return {n: float(v.mean()) for n, v in out.items()}


CUSUM_NULL = _cusum_runs(0.0, 3000, 2820)
CUSUM_ONE = _cusum_runs(1.0, 3000, 2821)


# Drawing helpers ------------------------------------------------------------------


def polyline(ax, xs, ys, col, width=2.5):
    pts = [ax.c2p(x, y) for x, y in zip(xs, ys)]
    return VMobject(color=col, stroke_width=width).set_points_as_corners(pts)


def stems(ax, values, col, width=0.32, start=0, opacity=0.65):
    """Bars from zero, one per lag, for a correlogram."""
    group = VGroup()
    for k, v in enumerate(values, start=start):
        p0, p1 = ax.c2p(k - width / 2, 0), ax.c2p(k + width / 2, v)
        rect = Rectangle(width=abs(p1[0] - p0[0]), height=max(abs(p1[1] - p0[1]), 1e-3), fill_color=col,
                         fill_opacity=opacity, stroke_width=0)
        rect.move_to([(p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, 0])
        group.add(rect)
    return group


def band_lines(ax, x0, x1, b, color=th.BAD):
    """Dashed horizontal lines at plus and minus `b`."""
    return VGroup(*[DashedLine(ax.c2p(x0, s * b), ax.c2p(x1, s * b), color=color,
                               stroke_width=th.STROKE_HAIRLINE + 0.5) for s in (1, -1)])


def hline(ax, y, x0, x1, color=th.INK_4, dashed=True, width=th.STROKE_HAIRLINE + 0.5):
    cls = DashedLine if dashed else Line
    return cls(ax.c2p(x0, y), ax.c2p(x1, y), color=color, stroke_width=width)


def _num_text(v, dec):
    if abs(v) < 1e-9:
        return "0"
    if abs(v - round(v)) < 1e-9:
        return f"{int(round(v))}"
    return f"{v:.{dec}f}"


def axes2(x_range, y_range, width, height, x_numbers=(), y_numbers=(), xdec=0, ydec=1, x_label=None, y_label=None,
          show_y_axis=True):
    """Like `kit.axes`, but the x and y tick numbers have their own number of decimals.

    Whole numbers print without a decimal point, so a zero reads `0`, not `0.0`.
    """
    ax = kit.axes(x_range, y_range, width=width, height=height, x_numbers=[], y_numbers=[], x_label=x_label,
                  y_label=y_label, show_y_axis=show_y_axis)
    labels = VGroup()
    for v in x_numbers:
        n = kit.math_label(_num_text(v, xdec), size=th.SIZE_LABEL - 2, color=th.INK_3)
        n.next_to(ax.c2p(v, y_range[0]), DOWN, buff=0.16)
        labels.add(n)
    if show_y_axis:
        for v in y_numbers:
            n = kit.math_label(_num_text(v, ydec), size=th.SIZE_LABEL - 2, color=th.INK_3)
            n.next_to(ax.c2p(x_range[0], v), LEFT, buff=0.14)
            labels.add(n)
    ax.add(labels)
    return ax


def corr_axes(kmax, lo, hi, step, width, height, x_numbers=None, y_numbers=None):
    """Axes for a correlogram: lags 1 to `kmax`, the zero line through the middle."""
    if x_numbers is None:
        x_numbers = list(range(0, kmax + 1, max(1, kmax // 5)))[1:]
    return axes2([0, kmax + 1, 1], [lo, hi, step], width, height, x_numbers=x_numbers,
                 y_numbers=y_numbers or [])


def corr_panel(values, kmax, b, color, width, height, lo=-0.4, hi=1.0, step=0.2, title=None, y_numbers=None,
               x_numbers=None, bar_width=0.34, band_color=th.BAD):
    """A correlogram: bars for lags 1..kmax of `values` (index = lag), with a band at plus and minus `b`."""
    ax = corr_axes(kmax, lo, hi, step, width, height, x_numbers=x_numbers, y_numbers=y_numbers)
    bars_ = stems(ax, values[1 : kmax + 1], color, width=bar_width, start=1)
    band = band_lines(ax, 0, kmax + 1, b, color=band_color) if b else VGroup()
    parts = [ax, bars_, band]
    if title:
        ttl = kit.label(title, size=th.SIZE_LABEL, color=th.INK_2, weight=SEMIBOLD)
        ttl.next_to(ax, UP, buff=0.2)
        parts.append(ttl)
    g = VGroup(*parts)
    g.ax, g.bars, g.band = ax, bars_, band
    return g


def ts_axes(n, lo, hi, width, height, step=None):
    return kit.axes([0, n, step or max(1, n // 5)], [lo, hi, (hi - lo) / 4], width=width, height=height,
                    show_y_axis=False)


def small_prose(text, width, color=th.INK_2, size=th.SIZE_SMALL):
    return kit.prose(text, size=size, color=color, width=width)


def legend2(entries, size=th.SIZE_LABEL):
    """A legend with plain-text names: a short coloured rule and a text label per entry."""
    rows = VGroup()
    for name, color in entries:
        swatch = Line(LEFT * 0.22, RIGHT * 0.22, color=color, stroke_width=th.STROKE_CURVE)
        rows.add(VGroup(swatch, kit.label(name, size=size, color=th.INK_2)).arrange(RIGHT, buff=0.18))
    rows.arrange(DOWN, buff=0.16, aligned_edge=LEFT)
    return rows


class Lecture(kit.Lecture):
    def narrate(self, text, say=None, **kwargs):
        if say is None and any(a in text for a, _ in SAY):
            say = spoken_form(text)
        return super().narrate(text, say=say, **kwargs)

    def construct(self):
        self.title_slide(
            narration=(
                "Data in time, going further. What changes when the observations arrive in order, and how do you "
                "work with them in practice?"
            )
        )
        self.recap()
        self.lag_plot()
        self.memory()
        self.plan()
        # Reading a correlogram.
        self.white_noise_band()
        self.band_too_narrow()
        self.pacf_ar2()
        self.pacf_ma1()
        self.ma_limit()
        self.ar2_triangle()
        self.pseudo_cycle()
        self.ljung_box()
        # Differencing too little, too much.
        self.slow_decay()
        self.over_difference()
        self.two_trends()
        self.forecast_fan()
        # Seasonality.
        self.seasonal_acf()
        self.log_first()
        self.seasonal_difference()
        # Honest forecasting.
        self.benchmarks()
        self.random_folds()
        self.rolling_origin()
        self.error_by_horizon()
        self.smoothing_is_arima()
        self.interval_growth()
        self.wrong_interval()
        # Inference for a mean.
        self.intervals_miss()
        self.corrected_interval()
        self.block_idea()
        self.block_length()
        self.coverage_compared()
        # Control charts.
        self.moving_range_limits()
        self.why_too_narrow()
        self.false_alarms()
        self.residual_chart()
        self.shift_tradeoff()
        self.choose_chart()
        # Putting it together.
        self.workflow()
        self.checklist()
        self.closing_slide(
            [
                r"Read the correlogram with its band, and the PACF beside it.",
                r"Difference until the series is stationary, and no further.",
                r"Take logs and a seasonal difference for a growing season.",
                r"Judge forecasts on the future only, against a simple benchmark.",
                r"Correct or bootstrap by blocks before you trust an interval for a mean.",
                r"Estimate a control chart's spread from the whole series.",
            ],
            narration=(
                "Here is what to keep. "
                "Read a correlogram against its band, and put the partial correlogram beside it. "
                "An AR model stops in the partial one, and a moving average stops in the ordinary one. "
                "Difference until the series is stationary, and stop as soon as it is. "
                "A growing seasonal swing wants logs, and a seasonal difference removes the season. "
                "Judge a forecast on the future only, against a simple benchmark, and let the interval widen the "
                "way the model says. "
                "For the mean of dependent data, correct the standard error or bootstrap in blocks. "
                "And on a control chart, estimate the spread from the whole series, not from neighbouring "
                "differences. "
                "The next chapter asks how a statistics office builds the numbers it publishes about a whole "
                "economy, and where these ideas went once machines took over the estimating."
            ),
            stepping_up=(
                "The postgraduate lecture proves why the correlogram, the long-run variance, and the unit-root "
                "tests behave as they do."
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
                  r"Why dependence inflates the variance of a mean; stationarity; the correlogram; AR(1) and MA(1); "
                  r"differencing; spurious regression; exponential smoothing.")
        pg = card("Postgraduate lecture", th.tier_color("postgrad"),
                  r"Stationary processes in $L^2$; the Wold and spectral representations; ergodic theorems; the "
                  r"long-run variance; unit roots; cointegration; the SPRT and CUSUM.")
        me = card("This lecture", self.color,
                  r"Reading a correlogram; differencing too much; seasons; honest forecasts; intervals for a mean; "
                  r"control charts on dependent data. If the basics are unfamiliar, watch the slides on the correlogram "
                  r"and on AR(1) first.",
                  filled=True)
        tallest = max(c[1].height for c in (ug, pg, me)) + 0.6
        for c in (ug, pg, me):
            c[0].stretch_to_fit_height(tallest)
            c[1].align_to(c[0], UP).shift(DOWN * 0.3)
        row = VGroup(ug, pg, me).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        self.place(row)
        with self.narrate(
            "Here is where this lecture sits. "
            "The undergraduate lecture covers why dependence inflates the variance of a mean, stationarity, the "
            "correlogram, the AR(1) and MA(1) models, differencing, spurious regression, and exponential "
            "smoothing. "
            "The postgraduate lecture covers the theory: stationary processes in L two, the Wold and spectral "
            "representations, ergodic theorems, the long-run variance, unit roots, cointegration, and the "
            "sequential tests. "
            "This lecture goes beyond both. "
            "It is about working with a series in practice: reading a correlogram, differencing too much, "
            "seasons, honest forecasts, intervals for a mean, and control charts on dependent data. "
            "If the basics are unfamiliar, watch the undergraduate slides on the correlogram and on AR(1) "
            "first, and then come back. "
            "The next two slides rebuild what you need, with a fresh example."
        ) as t:
            t.wait_until("The undergraduate lecture covers")
            self.play(FadeIn(ug, shift=UP * 0.1), run_time=0.8)
            t.wait_until("The postgraduate lecture covers")
            self.play(FadeIn(pg, shift=UP * 0.1), run_time=0.8)
            t.wait_until("This lecture goes")
            self.play(FadeIn(me, shift=UP * 0.1), run_time=0.8)

    def lag_plot(self):
        self.slide("lag-plot", "An autocorrelation is the tilt of a cloud",
                   book_section="s-the-autocorrelation-function-and-the-correlogram")
        panels = VGroup()
        clouds, lines, tags = [], [], []
        for lag in (1, 5):
            ax = kit.axes([-2.5, 2.5, 1], [-2.5, 2.5, 1], width=4.2, height=4.0, x_numbers=[-2, 0, 2],
                          y_numbers=[-2, 0, 2], x_label=rf"x_{{t-{lag}}}", y_label=r"x_t")
            dots = kit.scatter(ax, X_T[:-lag], X_T[lag:], color=self.colors[lag == 5], radius=0.045, opacity=0.7)
            line = Line(ax.c2p(-2.3, -2.3 * ACF_T[lag]), ax.c2p(2.3, 2.3 * ACF_T[lag]), color=th.INK, stroke_width=3)
            tag = kit.math_label(rf"\text{{slope}}\approx {ACF_T[lag]:.2f}", color=th.INK_2).next_to(ax, UP, buff=0.15)
            panels.add(VGroup(ax, dots, line, tag))
            clouds.append(VGroup(ax, dots))
            lines.append(line)
            tags.append(tag)
        panels.arrange(RIGHT, buff=0.9)
        self.place(panels)
        with self.narrate(
            "A thermostat logs a room's temperature, in degrees from the set point, once a minute. "
            "Plot each reading against the one before it. "
            "The points form a tilted cloud, because a warm minute is usually followed by another warm minute. "
            f"The slope of the line through the cloud is the lag 1 autocorrelation, {ACF_T[1]:.2f} here. "
            "Next, plot each reading against the one five minutes earlier. "
            f"The cloud loosens, and the slope falls to {ACF_T[5]:.2f}. "
            "That is all a correlogram records: the tilt of this cloud, at every lag. "
            "Keep the picture in mind, because every autocorrelation in this lecture is the tilt of a cloud like "
            "these."
        ) as t:
            self.play(Create(clouds[0][0]), run_time=0.8)
            t.wait_until("The points form")
            self.play(FadeIn(clouds[0][1]), run_time=1.2)
            t.wait_until("The slope of the line")
            self.play(Create(lines[0]), FadeIn(tags[0]), run_time=1.0)
            t.wait_until("Next, plot each")
            self.play(Create(clouds[1][0]), FadeIn(clouds[1][1]), run_time=1.2)
            t.wait_until("The cloud loosens")
            self.play(Create(lines[1]), FadeIn(tags[1]), run_time=1.0)

    def memory(self):
        self.slide("memory", "A shock fades at the rate φ",
                   book_section="s-autoregressive-and-moving-average-models")
        f = kit.formula(r"X_t = \phi X_{t-1} + \varepsilon_t", size=th.SIZE_MATH_SMALL)
        panels, bars_ = VGroup(), []
        for phi, col in ((0.8, self.color), (0.4, self.colors[1])):
            ax = axes2([-0.6, 10.8, 1], [0, 1.05, 0.5], 5.4, 2.6, x_numbers=[0, 2, 4, 6, 8, 10],
                       y_numbers=[0, 0.5, 1], x_label="k")
            b = stems(ax, [phi**k for k in range(11)], col, width=0.5)
            half = hline(ax, 0.5, -0.6, 10.8, color=th.INK_4)
            ttl = kit.math_label(rf"\phi = {phi}", color=col).next_to(ax, UP, buff=0.12)
            panels.add(VGroup(ax, b, half, ttl))
            bars_.append((ax, b, half, ttl))
        panels.arrange(RIGHT, buff=0.7)
        note = kit.prose(
            rf"Half the shock is left after {HALF_LIFE:.1f} steps for $\phi = 0.8$, and under one step for "
            rf"$\phi = 0.4$. The correlogram is the same curve: $\rho_k = \phi^k$.",
            size=th.SIZE_SMALL, width=11.0)
        col_ = VGroup(f, panels, note).arrange(DOWN, buff=0.4)
        self.place(col_)
        with self.narrate(
            "The model behind that cloud is the first-order autoregression. "
            "Each reading keeps a share φ of the last one, and adds a fresh shock. "
            "Hit the room with a single unit shock at minute zero. "
            "Minute by minute, what remains is φ to the power k. "
            f"With φ equal to 0.8, half the shock is still there after {HALF_LIFE:.1f} minutes. "
            "With φ equal to 0.4, it is gone in under a minute. "
            "That rate is the memory of the series, and it is also the correlogram, rho k equals φ to the k. "
            "The undergraduate lecture builds this on its slide, AR(1): each value built from the last. "
            "If it is unfamiliar, watch that slide first, and then come back."
        ) as t:
            self.play(Write(f), run_time=1.0)
            t.wait_until("Hit the room")
            self.play(Create(bars_[0][0]), Create(bars_[0][1]), run_time=1.2)
            t.wait_until("Minute by minute")
            self.play(Create(bars_[0][2]), FadeIn(bars_[0][3]), run_time=0.8)
            t.wait_until("With φ equal to 0.8")
            self.play(Create(bars_[1][0]), Create(bars_[1][1]), FadeIn(bars_[1][3]), Create(bars_[1][2]),
                      run_time=1.2)
            t.wait_until("That rate is")
            self.play(FadeIn(note), run_time=0.8)

    def plan(self):
        self.slide("plan", "Six practical questions", book_section="s-what-you-already-know")
        rows = kit.bullets(
            [
                r"How do you read a correlogram, and choose a model from it?",
                r"How do you tell too little differencing from too much?",
                r"What does a season do to a series, and how do you remove it?",
                r"How do you judge a forecast, and its interval, honestly?",
                r"How do you get a valid interval for a mean from dependent data?",
                r"Why do control charts raise false alarms on dependent data?",
            ],
            size=th.SIZE_BODY,
            width=12.0,
            marker_color=self.color,
        )
        foot = kit.prose(r"\textit{A worked workflow at the end ties them together.}", size=th.SIZE_SMALL,
                         color=th.INK_3, width=None)
        col = VGroup(rows, foot).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Six practical questions organise the rest of the lecture. "
            "First, how do you read a correlogram, and choose a model from it? "
            "Second, how do you tell too little differencing from too much? "
            "Third, what does a season do to a series, and how do you remove it? "
            "Fourth, how do you judge a forecast, and its interval, honestly? "
            "Fifth, how do you get a valid interval for a mean from dependent data? "
            "Sixth, why do control charts raise false alarms on dependent data? "
            "A worked workflow at the end ties them together."
        ) as t:
            for row, frag in zip(rows, ["First, how", "Second, how", "Third, what", "Fourth, how", "Fifth, how",
                                        "Sixth, why"]):
                t.wait_until(frag)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("A worked workflow")
            self.play(FadeIn(foot), run_time=0.6)

    # Reading a correlogram ---------------------------------------------------

    def white_noise_band(self):
        self.slide("white-noise-band", "A correlogram of pure noise",
                   book_section="s-the-autocorrelation-function-and-the-correlogram")
        p = corr_panel(WN_ACF, 20, BAND_WN, self.color, 7.6, 3.6, lo=-0.4, hi=0.4, step=0.2,
                       y_numbers=[-0.4, -0.2, 0, 0.2, 0.4], x_numbers=[1, 5, 10, 15, 20])
        f = kit.formula(r"\pm\frac{1.96}{\sqrt{n}} = \pm 0.196", size=th.SIZE_MATH_SMALL)
        n1 = kit.prose(r"$n = 100$ independent values, so every true autocorrelation is zero.",
                       size=th.SIZE_SMALL, width=4.6)
        n2 = kit.prose(rf"In {pct(WN_ANY)}\% of simulated noise series, some lag out of 20 crosses.",
                       size=th.SIZE_SMALL, color=th.BAD, width=4.6)
        right = VGroup(f, n1, n2).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(p, right).arrange(RIGHT, buff=0.6)
        self.place(row)
        cross = p.bars[WN_CROSS[0] - 1]
        with self.narrate(
            "Here is a correlogram of 100 values of pure noise, drawn independently. "
            "Every true autocorrelation is zero. "
            "The dashed lines mark plus or minus 1.96 over root n, here 0.196. "
            "If the values really are independent, each bar has about a 5 percent chance of crossing. "
            f"Lag {WN_CROSS[0]} crosses, at {WN_ACF[WN_CROSS[0]]:.2f}. "
            "That is not a discovery. "
            f"Look at 20 lags at once, and some bar crosses in {pct(WN_ANY)} percent of noise series, as 4000 "
            "simulations show. "
            "So treat one lone crossing at an odd lag with suspicion. "
            "Look for crossings at lags that make sense, or for many bars on the same side."
        ) as t:
            self.play(Create(p.ax), run_time=0.8)
            t.wait_until("Every true")
            self.play(LaggedStart(*[GrowFromEdge(b_, DOWN) for b_ in p.bars], lag_ratio=0.08), FadeIn(n1),
                      run_time=1.6)
            t.wait_until("The dashed lines")
            self.play(Create(p.band), Write(f), run_time=1.2)
            t.wait_until("Lag 10 crosses")
            self.play(cross.animate.set_fill(th.BAD, opacity=0.9), run_time=0.6)
            t.wait_until("Look at 20 lags")
            self.play(FadeIn(n2), run_time=0.8)

    def band_too_narrow(self):
        self.slide("band-too-narrow", "The band assumes independence",
                   book_section="s-the-autocorrelation-function-and-the-correlogram")
        edges = np.linspace(-0.5, 0.5, 26)
        counts, _ = np.histogram(SIM10_VALS, bins=edges, density=True)
        ymax = float(np.ceil(counts.max() + 0.5))
        ax = kit.axes([-0.5, 0.5, 0.25], [0, ymax, 1], width=6.6, height=3.6, show_y_axis=False,
                      x_numbers=[-0.4, -0.2, 0, 0.2, 0.4], decimals=1, x_label=r"\hat\rho_{10}")
        hist = kit.bars(ax, edges, counts, color=self.color)
        nb = 1.96 * NAIVE_BAND_SD
        lines = VGroup(kit.vline(ax, -nb, ymax * 0.92, color=th.BAD), kit.vline(ax, nb, ymax * 0.92, color=th.BAD))
        tag = kit.label("naive band", size=th.SIZE_LABEL, color=th.BAD).next_to(ax.c2p(nb, ymax * 0.92), RIGHT,
                                                                                buff=0.1)
        plot = VGroup(ax, hist, lines, tag)
        side = VGroup(
            kit.prose(rf"Naive spread of $\hat\rho_{{10}}$: $1/\sqrt{{n}} = {NAIVE_BAND_SD:.3f}$.",
                      size=th.SIZE_SMALL, width=5.2),
            kit.prose(rf"Bartlett's formula for this AR(1): ${BART10:.3f}$.", size=th.SIZE_SMALL, width=5.2),
            kit.prose(rf"Simulated, 3000 series: ${SIM10:.3f}$.", size=th.SIZE_SMALL, width=5.2),
            kit.prose(rf"Outside the naive band: {pct(OUT10)}\%.", size=th.SIZE_SMALL, color=th.BAD, width=5.2),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "Where does that band come from? "
            "For independent data, each sample autocorrelation has a standard deviation near one over root n. "
            "Dependent data break this. "
            "Take an AR(1) with φ equal to 0.7 and 200 values. "
            f"At lag 10, Bartlett's formula gives a standard deviation of {BART10:.2f}, not {NAIVE_BAND_SD:.2f}. "
            f"A simulation of 3000 series agrees, with {SIM10:.2f}. "
            "The histogram shows the sample autocorrelation at lag 10 across those series. "
            f"{pct(OUT10)} percent of them fall outside the naive band, though the true autocorrelation there is "
            f"{PHI_B ** 10:.2f}. "
            "So the band tests independence. "
            "It does not tell you which lags of a dependent series carry real information."
        ) as t:
            self.play(Create(ax), run_time=0.8)
            t.wait_until("For independent data")
            self.play(FadeIn(side[0]), run_time=0.7)
            t.wait_until("Take an AR(1)")
            self.play(FadeIn(side[1]), run_time=0.7)
            t.wait_until("A simulation of")
            self.play(FadeIn(side[2]), run_time=0.7)
            t.wait_until("The histogram shows")
            self.play(FadeIn(hist), Create(lines), FadeIn(tag), run_time=1.6)
            t.wait_until("So the band tests")
            self.play(FadeIn(side[3]), run_time=0.8)

    def pacf_ar2(self):
        self.slide("pacf-ar2", "The PACF stops where an AR model stops",
                   book_section="s-identifying-the-order-of-a-model")
        a = corr_panel(ACF_AR2, 10, BAND_400, self.color, 5.6, 3.3, lo=-0.2, hi=1.0, step=0.4,
                       y_numbers=[0, 0.4, 0.8], x_numbers=[1, 2, 4, 6, 8, 10], title="ACF")
        b = corr_panel(PACF_AR2, 10, BAND_400, self.colors[1], 5.6, 3.3, lo=-0.2, hi=1.0, step=0.4,
                       y_numbers=[0, 0.4, 0.8], x_numbers=[1, 2, 4, 6, 8, 10], title="PACF")
        f = kit.formula(r"\phi_{22} = \frac{\rho_2 - \rho_1^2}{1 - \rho_1^2} = 0.30\ \text{(theory)}",
                        size=th.SIZE_MATH_SMALL)
        cap = kit.prose(r"AR(2) with $\phi_1 = 0.5$, $\phi_2 = 0.3$; $n = 400$; band $\pm 0.098$.",
                        size=th.SIZE_LABEL, color=th.INK_3, width=None)
        panels = VGroup(a, b).arrange(RIGHT, buff=0.6)
        col = VGroup(panels, f, cap).arrange(DOWN, buff=0.35)
        self.place(col)
        with self.narrate(
            "Here is a second tool. "
            "The partial autocorrelation at lag k is the correlation between a value and the one k steps "
            "earlier, after removing the effect of the values in between. "
            "Take an AR(2) with φ₁ equal to 0.5 and φ₂ equal to 0.3. "
            "The ordinary correlogram, the ACF, on the left decays slowly and never cuts off. "
            "The partial correlogram, the PACF, on the right has two bars outside the band, at lags 1 and 2, and then "
            "nothing. "
            f"The lag 2 value estimates the last coefficient, φ₂: theory gives 0.30, and the sample gives "
            f"{PACF_AR2[2]:.2f}. "
            "So an AR model of order p leaves a partial autocorrelation that stops after lag p."
        ) as t:
            self.play(FadeIn(a), run_time=1.0)
            t.wait_until("The partial autocorrelation")
            self.play(FadeIn(b), run_time=1.0)
            t.wait_until("The lag 2 value")
            self.play(Write(f), FadeIn(cap), run_time=1.2)

    def pacf_ma1(self):
        self.slide("pacf-ma1", "The mirror image for a moving average",
                   book_section="s-identifying-the-order-of-a-model")
        a = corr_panel(ACF_MA, 10, BAND_400, self.color, 5.6, 3.1, lo=-0.4, hi=0.6, step=0.2,
                       y_numbers=[-0.4, 0, 0.4], x_numbers=[1, 2, 4, 6, 8, 10], title="ACF")
        b = corr_panel(PACF_MA, 10, BAND_400, self.colors[1], 5.6, 3.1, lo=-0.4, hi=0.6, step=0.2,
                       y_numbers=[-0.4, 0, 0.4], x_numbers=[1, 2, 4, 6, 8, 10], title="PACF")
        panels = VGroup(a, b).arrange(RIGHT, buff=0.6)
        rules = kit.bullets(
            [r"AR($p$): the ACF decays, and the PACF stops after lag $p$.",
             r"MA($q$): the ACF stops after lag $q$, and the PACF decays."],
            size=th.SIZE_SMALL, width=11.0, buff=0.22, marker_color=self.color)
        col = VGroup(panels, rules).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "The mirror image holds for a moving average. "
            "This is an MA(1) with θ equal to 0.7. "
            f"Its ordinary correlogram cuts off after lag 1, at {ACF_MA[1]:.2f}, close to the theoretical "
            f"{MA_RHO1:.2f}. "
            "Its partial correlogram does not cut off. "
            f"It decays, alternating in sign, from {PACF_MA[1]:.2f} to −{abs(PACF_MA[2]):.2f} and "
            f"{PACF_MA[3]:.2f}. "
            "So the rule has two halves. "
            "For an AR model of order p, the ordinary correlogram decays and the partial one stops at lag p. "
            "For a moving average of order q, the ordinary one stops at lag q and the partial one decays. "
            "Real data rarely look this clean, but the pattern points you to a first model to try."
        ) as t:
            self.play(FadeIn(a), run_time=1.0)
            t.wait_until("Its partial correlogram")
            self.play(FadeIn(b), run_time=1.0)
            t.wait_until("So the rule")
            self.play(FadeIn(rules[0]), run_time=0.7)
            t.wait_until("For a moving average of")
            self.play(FadeIn(rules[1]), run_time=0.7)

    def ma_limit(self):
        self.slide("ma-limit", "Two models, one autocorrelation", book_section="s-identifying-the-order-of-a-model")
        ax = axes2([0, 3.2, 1], [0, 0.6, 0.2], 6.4, 3.8, x_numbers=[0, 1, 2, 3], y_numbers=[0, 0.2, 0.4],
                   x_label=r"\theta", y_label=r"\rho_1")
        curve = ax.plot(lambda v: rho1_of(v), x_range=[0, 3.2, 0.02], color=self.color, stroke_width=th.STROKE_CURVE)
        top = hline(ax, 0.5, 0, 3.2)
        top_l = kit.math_label(r"\tfrac{1}{2}", color=th.INK_3).next_to(ax.c2p(0, 0.5), LEFT, buff=0.14)
        guide = hline(ax, 0.4, 0, 2.0, color=th.INK_4)
        d1 = Dot(ax.c2p(0.5, 0.4), radius=0.08, color=th.ORANGE)
        d2 = Dot(ax.c2p(2.0, 0.4), radius=0.08, color=th.ORANGE)
        t1 = kit.math_label(r"\theta = 0.5", color=th.ORANGE).next_to(d1, DR, buff=0.12)
        t2 = kit.math_label(r"\theta = 2", color=th.ORANGE).next_to(d2, UR, buff=0.1)
        plot = VGroup(ax, curve, top, top_l, guide, d1, d2, t1, t2)
        side = VGroup(
            kit.formula(r"\rho_1 = \frac{\theta}{1 + \theta^2} \le \frac12", size=th.SIZE_MATH_SMALL),
            kit.prose(r"$(\theta, \sigma^2)$ and $(1/\theta, \theta^2\sigma^2)$ give the same autocovariances.",
                      size=th.SIZE_SMALL, width=5.0),
            kit.prose(r"Take $|\theta| < 1$: the invertible one, from which the shocks can be recovered.",
                      size=th.SIZE_SMALL, color=th.INK_3, width=5.0),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "A moving average has a limit that the correlogram will show you. "
            "For an MA(1), the lag 1 autocorrelation is θ over one plus θ squared. "
            "This curve never rises above one half. "
            "So a sharp cut-off after lag 1, with an estimate of 0.7, is not an MA(1) at all. "
            "The curve also gives one output for two inputs. "
            f"θ equal to 0.5 and θ equal to 2 both give {rho1_of(0.5):.1f}. "
            "Second moments cannot tell those two models apart. "
            "By convention you take the one with θ below 1 in size. "
            "It is called invertible, because only then can you recover the shocks from the data."
        ) as t:
            self.play(Create(ax), run_time=0.8)
            t.wait_until("For an MA(1)")
            self.play(Create(curve), Write(side[0]), run_time=1.4)
            t.wait_until("This curve never")
            self.play(Create(top), FadeIn(top_l), run_time=0.8)
            t.wait_until("The curve also")
            self.play(Create(guide), FadeIn(d1, scale=0.5), FadeIn(d2, scale=0.5), FadeIn(t1), FadeIn(t2),
                      FadeIn(side[1]), run_time=1.4)
            t.wait_until("By convention")
            self.play(FadeIn(side[2]), run_time=0.8)

    def ar2_triangle(self):
        self.slide("ar2-triangle", "When is an AR(2) stationary?", book_section="s-identifying-the-order-of-a-model")
        ax = kit.axes([-2.3, 2.3, 1], [-1.25, 1.25, 1], width=6.2, height=4.0, x_numbers=[-2, -1, 0, 1, 2],
                      y_numbers=[-1, 0, 1], x_label=r"\phi_1", y_label=r"\phi_2")
        tri = Polygon(ax.c2p(-2, -1), ax.c2p(2, -1), ax.c2p(0, 1), color=th.GOOD, stroke_width=3,
                      fill_color=th.GOOD, fill_opacity=0.10)
        para = ax.plot(lambda v: -v * v / 4, x_range=[-2, 2, 0.02], color=th.INK_3, stroke_width=2.5)
        pts = {
            "in": (Dot(ax.c2p(0.5, 0.3), radius=0.09, color=th.GOOD), r"(0.5,\,0.3)"),
            "out": (Dot(ax.c2p(0.6, 0.5), radius=0.09, color=th.BAD), r"(0.6,\,0.5)"),
            "cyc": (Dot(ax.c2p(1.0, -0.5), radius=0.09, color=self.colors[1]), r"(1,\,-0.5)"),
        }
        tags = {
            "in": kit.math_label(pts["in"][1], color=th.GOOD, size=th.SIZE_LABEL - 2).move_to(ax.c2p(-1.45, 0.55)),
            "out": kit.math_label(pts["out"][1], color=th.BAD, size=th.SIZE_LABEL - 2).next_to(pts["out"][0], UR,
                                                                                                buff=0.08),
            "cyc": kit.math_label(pts["cyc"][1], color=self.colors[1], size=th.SIZE_LABEL - 2).next_to(
                pts["cyc"][0], DOWN, buff=0.12),
        }
        tags["in"] = VGroup(tags["in"], Line(tags["in"].get_right() + RIGHT * 0.05, pts["in"][0].get_center(),
                                             color=th.GOOD, stroke_width=1.5))
        ptag = kit.label("complex roots", size=th.SIZE_LABEL - 2, color=th.INK_3).move_to(ax.c2p(-0.85, -0.75))
        plot = VGroup(ax, tri, para, ptag, *[p[0] for p in pts.values()], *tags.values())
        side = VGroup(
            kit.formula(r"\phi_1 + \phi_2 < 1", size=th.SIZE_MATH_SMALL),
            kit.formula(r"\phi_2 - \phi_1 < 1", size=th.SIZE_MATH_SMALL),
            kit.formula(r"|\phi_2| < 1", size=th.SIZE_MATH_SMALL),
            kit.prose(rf"Inside: roots at distance ${ROOTS_IN[0]:.2f}$ and ${ROOTS_IN[1]:.2f}$ from zero.",
                      size=th.SIZE_SMALL, color=th.GOOD, width=5.0),
            kit.prose(rf"Outside: one root at ${ROOTS_OUT[0]:.2f}$, although both coefficients are below 1.",
                      size=th.SIZE_SMALL, color=th.BAD, width=5.0),
        ).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "The AR(2) model has a stationarity region that you can draw. "
            "Each point is a pair, φ₁ and φ₂. "
            "The process is stationary exactly inside this triangle, where three inequalities hold. "
            f"The pair 0.5 and 0.3 sits inside. Its roots are {ROOTS_IN[0]:.2f} and {ROOTS_IN[1]:.2f} from zero, "
            "both outside the unit circle. "
            "The pair 0.6 and 0.5 sits outside, because the coefficients add to 1.1. "
            f"Each coefficient is below 1, yet one root is {ROOTS_OUT[0]:.2f} from zero, inside the unit circle. "
            "So checking the coefficients one at a time is not enough. "
            "Below the curve, the roots turn complex, and that is the next slide."
        ) as t:
            self.play(Create(ax), run_time=0.8)
            t.wait_until("The process is stationary")
            self.play(Create(tri), LaggedStart(*[FadeIn(s) for s in side[:3]], lag_ratio=0.3), run_time=1.6)
            t.wait_until("The pair 0.5")
            self.play(FadeIn(pts["in"][0], scale=0.5), FadeIn(tags["in"]), FadeIn(side[3]), run_time=0.8)
            t.wait_until("The pair 0.6")
            self.play(FadeIn(pts["out"][0], scale=0.5), FadeIn(tags["out"]), run_time=0.8)
            t.wait_until("Each coefficient is below")
            self.play(FadeIn(side[4]), run_time=0.8)
            t.wait_until("Below the curve")
            self.play(Create(para), FadeIn(ptag), FadeIn(pts["cyc"][0], scale=0.5), FadeIn(tags["cyc"]),
                      run_time=1.2)

    def pseudo_cycle(self):
        self.slide("pseudo-cycle", "Complex roots make a pseudo-cycle",
                   book_section="s-identifying-the-order-of-a-model")
        n = len(X_CYC)
        ax_s = ts_axes(n, -5, 5, 11.0, 1.7, step=20)
        ser = polyline(ax_s, np.arange(n), X_CYC, self.color, width=2.2)
        ax = axes2([0, 21, 1], [-0.4, 1.0, 0.4], 6.2, 2.4, x_numbers=[1, 5, 10, 15, 20],
                   y_numbers=[-0.4, 0, 0.4, 0.8])
        bars_ = stems(ax, RHO_CYC[1:], self.colors[1], width=0.5, start=1)
        cap = kit.prose(r"Theoretical $\rho_k$ for $\phi_1 = 1$, $\phi_2 = -0.5$.", size=th.SIZE_LABEL,
                        color=th.INK_3, width=None).next_to(ax, UP, buff=0.1).align_to(ax, LEFT)
        f = kit.formula(r"\text{period} = \frac{2\pi}{\arccos\!\big(\phi_1 / 2\sqrt{-\phi_2}\big)} = "
                        + f"{CYCLE_PERIOD:.0f}", size=th.SIZE_MATH_SMALL)
        low = VGroup(VGroup(ax, bars_, cap), f).arrange(RIGHT, buff=0.5)
        col = VGroup(VGroup(ax_s, ser), low).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "Below that curve, the roots are complex, and the process shows a pseudo-cycle. "
            "Take φ₁ equal to 1 and φ₂ equal to minus 0.5. "
            "The series rises and falls, but not on a schedule. "
            "Its autocorrelation is a damped cosine: positive at lag 1, negative from lag 3 to lag 6, then "
            "fading out. "
            f"The period of the cosine is {CYCLE_PERIOD:.0f} steps. "
            "Do not read that as a fixed cycle. "
            f"Each swing lasts about {CYCLE_PERIOD:.0f} steps, with random timing, and the pattern forgets its "
            "phase within a couple of cycles."
        ) as t:
            self.play(Create(ax_s), Create(ser), run_time=1.6)
            t.wait_until("Its autocorrelation is")
            self.play(Create(ax), LaggedStart(*[GrowFromEdge(b_, DOWN) for b_ in bars_], lag_ratio=0.1),
                      FadeIn(cap), run_time=1.8)
            t.wait_until("The period of the cosine")
            self.play(Write(f), run_time=1.2)

    def ljung_box(self):
        self.slide("ljung-box", "One test for the whole residual correlogram",
                   book_section="s-identifying-the-order-of-a-model")
        p = corr_panel(ACF_RES_LB, 20, 1.96 / np.sqrt(len(RES_LB)), self.color, 5.6, 3.0, lo=-0.4, hi=0.4,
                       step=0.2, y_numbers=[-0.4, 0, 0.4], x_numbers=[1, 5, 10, 15, 20],
                       title="AR(1) residuals")
        f = kit.formula(r"Q = n(n+2)\sum_{k=1}^{h}\frac{\hat\rho_k^2}{n-k}\ \approx\ \chi^2_{h-p-q}",
                        size=th.SIZE_MATH_SMALL)
        tab = kit.table(
            [[r"raw series", f"${Q_RAW:.1f}$", f"${Q_CRIT10:.1f}$", r"$<0.001$"],
             [r"AR(1) residuals", f"${Q_RES:.1f}$", f"${Q_CRIT:.1f}$", f"${P_RES:.2f}$"],
             [r"AR(1) fitted to AR(2) data", f"${Q_MIS:.1f}$", f"${Q_CRIT:.1f}$", r"$<0.001$"]],
            header=["model", "$Q$", "cut-off", "$p$"], align=["l", "r", "r", "r"], size=th.SIZE_LABEL + 2)
        right = VGroup(f, tab).arrange(DOWN, buff=0.45)
        row = VGroup(p, right).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "How do you decide that a fitted model has taken out all the dependence? "
            "Looking at each lag tests twenty hypotheses at once. "
            "The Ljung-Box statistic pools the first h lags into one test. "
            f"For the raw AR(1) series of 200 values, Q is {Q_RAW:.1f}, far above the cut-off of {Q_CRIT10:.1f}. "
            f"Fit an AR(1), and the residuals give Q equal to {Q_RES:.1f}, against a cut-off of {Q_CRIT:.1f}. "
            f"The p-value is {P_RES:.2f}. "
            f"Fit an AR(1) to the AR(2) series instead, and Q is {Q_MIS:.1f}, which is far too big. "
            "That model left dependence behind. "
            "Each fitted coefficient costs one degree of freedom, so the test uses h minus p minus q."
        ) as t:
            self.play(FadeIn(p), run_time=1.0)
            t.wait_until("The Ljung-Box statistic")
            self.play(Write(f), run_time=1.2)
            t.wait_until("For the raw")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(VGroup(*tab.cells[1])), run_time=0.9)
            t.wait_until("Fit an AR(1), and")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.8)
            t.wait_until("Fit an AR(1) to")
            self.play(FadeIn(VGroup(*tab.cells[3])), run_time=0.8)

    # Differencing too little, too much ---------------------------------------

    def slow_decay(self):
        self.slide("slow-decay", "A trend hides in a slow correlogram",
                   book_section="s-identifying-the-order-of-a-model")
        n = len(X_TN)
        ax_s = ts_axes(n, -8, 40, 5.4, 3.0, step=20)
        ser = polyline(ax_s, np.arange(n), X_TN, self.color, width=2.2)
        cap_s = kit.label("straight-line trend plus noise", size=th.SIZE_LABEL, color=th.INK_3).next_to(
            ax_s, UP, buff=0.2)
        p = corr_panel(TN_ACF, 12, BAND_WN, self.colors[1], 5.6, 3.0, lo=-0.2, hi=1.0, step=0.4,
                       y_numbers=[0, 0.4, 0.8], x_numbers=[1, 2, 4, 6, 8, 10, 12], title="ACF of that series")
        top = VGroup(VGroup(cap_s, ax_s, ser), p).arrange(RIGHT, buff=0.6)
        note = kit.prose(
            rf"The pure line $x_t = t$ gives ${TREND_ACF[1]:.2f}$, ${TREND_ACF[5]:.2f}$, and ${TREND_ACF[10]:.2f}$ "
            r"at lags 1, 5, and 10.", size=th.SIZE_SMALL, width=10.5)
        col = VGroup(top, note).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "A trend leaves a signature in the correlogram before you ever difference. "
            "Here is a straight-line trend with noise, 100 values. "
            f"The correlogram decays slowly: {TN_ACF[1]:.2f} at lag 1, and still {TN_ACF[10]:.2f} at lag 10. "
            "A stationary series forgets quickly. "
            "This one does not forget, because the trend keeps the early values below the average and the late "
            "values above it. "
            f"The pure line, with no noise at all, gives {TREND_ACF[1]:.2f}, {TREND_ACF[5]:.2f}, and "
            f"{TREND_ACF[10]:.2f} at lags 1, 5, and 10. "
            "So a slowly decaying correlogram says the series is not stationary yet. "
            "Remove the trend first, and then read the correlogram."
        ) as t:
            self.play(FadeIn(cap_s), Create(ax_s), Create(ser), run_time=1.6)
            t.wait_until("The correlogram decays")
            self.play(FadeIn(p), run_time=1.2)
            t.wait_until("The pure line")
            self.play(FadeIn(note), run_time=0.8)

    def over_difference(self):
        self.slide("over-difference", "Differencing white noise makes a pattern",
                   book_section="s-identifying-the-order-of-a-model")
        a = corr_panel(W_ACF, 10, BAND_500, self.color, 5.6, 3.0, lo=-0.6, hi=0.4, step=0.2,
                       y_numbers=[-0.4, 0, 0.4], x_numbers=[1, 2, 4, 6, 8, 10], title="white noise, n = 500")
        b = corr_panel(WD_ACF, 10, BAND_500, th.BAD, 5.6, 3.0, lo=-0.6, hi=0.4, step=0.2,
                       y_numbers=[-0.4, 0, 0.4], x_numbers=[1, 2, 4, 6, 8, 10], title="after one difference")
        panels = VGroup(a, b).arrange(RIGHT, buff=0.6)
        f = kit.formula(r"X_t - X_{t-1} = \varepsilon_t - \varepsilon_{t-1}", size=th.SIZE_MATH_SMALL)
        note = kit.prose(rf"An MA(1) with $\theta = -1$: $\rho_1 = -\tfrac12$ exactly, and the variance is "
                         rf"${WD_VAR:.2f}$ times larger.", size=th.SIZE_SMALL, width=7.0)
        low = VGroup(f, note).arrange(RIGHT, buff=0.6)
        col = VGroup(panels, low).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "Differencing is not free. "
            "Suppose the series is already stationary, here white noise with 500 values. "
            "Its correlogram is flat. "
            "Difference it once. "
            "The differenced series is each shock minus the previous shock, an MA(1) with θ equal to minus 1. "
            f"Its lag 1 autocorrelation is exactly minus one half, and the sample gives −{abs(WD_ACF[1]):.2f}. "
            f"The variance also grows, by a factor of {WD_VAR:.2f}. "
            "Over-differencing manufactures dependence that was not there. "
            "So after you difference, look at lag 1. "
            "A value near minus 0.5 says you went too far."
        ) as t:
            self.play(FadeIn(a), run_time=1.2)
            t.wait_until("Difference it once")
            self.play(FadeIn(b), run_time=1.2)
            t.wait_until("The differenced series")
            self.play(Write(f), run_time=1.2)
            t.wait_until("Its lag 1")
            self.play(FadeIn(note), run_time=0.8)

    def two_trends(self):
        self.slide("two-trends", "Stochastic or deterministic trend?",
                   book_section="s-differencing-to-remove-a-trend")
        panels = VGroup()
        parts = []
        for name, ys, col, rho in (("random walk with drift", X_RWD, self.color, RW_RHO1),
                                   ("straight line plus noise", X_TRD, self.colors[1], TR_RHO1)):
            n = len(ys)
            ax = ts_axes(n, -10, 100, 5.4, 2.8, step=100)
            line = polyline(ax, np.arange(n), ys, col, width=2.2)
            ttl = kit.label(name, size=th.SIZE_LABEL, color=th.INK_2, weight=SEMIBOLD).next_to(ax, UP, buff=0.2)
            res = kit.prose(rf"Differenced: lag-1 autocorrelation ${abs(rho):.2f}$ on average." if abs(rho) < 0.005 else
                            rf"Differenced: lag-1 autocorrelation $-{abs(rho):.2f}$ on average.",
                            size=th.SIZE_SMALL, color=col, width=5.4)
            panels.add(VGroup(ttl, VGroup(ax, line), res).arrange(DOWN, buff=0.3))
            parts.append((ttl, VGroup(ax, line), res))
        panels.arrange(RIGHT, buff=0.7, aligned_edge=UP)
        self.place(panels)
        with self.narrate(
            "Two series can look alike and need different treatment. "
            "The undergraduate lecture showed, on its differencing slide, that differencing makes both stationary. "
            "Here is how the differenced series tells them apart. "
            "On the left is a random walk with drift, built by adding 0.3 and a fresh shock at every step. "
            "On the right is a straight line with slope 0.3, plus independent noise. "
            "Both climb. "
            "Difference each one. "
            "For the random walk, what remains is a constant plus white noise, so the lag 1 autocorrelation is "
            "about zero, averaged over 1000 series. "
            f"For the line plus noise, differencing creates the over-differenced MA(1) again, and the average is "
            f"−{abs(TR_RHO1):.2f}. "
            "So the differenced series tells you which trend you had. "
            "Near zero points to a random walk. "
            "Near minus one half says you should have fitted the line instead."
        ) as t:
            self.play(FadeIn(parts[0][0]), Create(parts[0][1]), run_time=1.4)
            t.wait_until("On the right is")
            self.play(FadeIn(parts[1][0]), Create(parts[1][1]), run_time=1.4)
            t.wait_until("Difference each one")
            self.pause(0.2)
            t.wait_until("For the random walk")
            self.play(FadeIn(parts[0][2]), run_time=0.8)
            t.wait_until("For the line plus noise")
            self.play(FadeIn(parts[1][2]), run_time=0.8)

    def forecast_fan(self):
        self.slide("forecast-fan", "The two trends forecast differently",
                   book_section="s-differencing-to-remove-a-trend")
        hs = np.linspace(0, 30, 61)
        panels, parts = VGroup(), []
        for name, half, col in (("random walk with drift", lambda h: 1.96 * np.sqrt(h), self.color),
                                ("straight line plus noise", lambda h: 1.96 + 0 * h, self.colors[1])):
            ax = kit.axes([0, 30, 10], [-12, 24, 12], width=5.4, height=3.4, x_numbers=[0, 10, 20, 30],
                          x_label="h")
            centre = 0.3 * hs
            up = [ax.c2p(h, c + half(h)) for h, c in zip(hs, centre)]
            lo = [ax.c2p(h, c - half(h)) for h, c in zip(hs[::-1], centre[::-1])]
            fan = Polygon(*up, *lo, color=col, stroke_width=0, fill_color=col, fill_opacity=0.22)
            mid = polyline(ax, hs, centre, col, width=3)
            ttl = kit.label(name, size=th.SIZE_LABEL, color=th.INK_2, weight=SEMIBOLD).next_to(ax, UP, buff=0.2)
            tag = kit.math_label(rf"\pm {half(30):.1f}\ \text{{at }} h = 30", color=col).next_to(ax, DOWN, buff=0.35)
            panels.add(VGroup(ttl, ax, fan, mid, tag))
            parts.append((ttl, ax, fan, mid, tag))
        panels.arrange(RIGHT, buff=0.7)
        self.place(panels)
        with self.narrate(
            "The two trends forecast differently. "
            "Here are 30-step forecasts for each, with shocks of standard deviation one. "
            "Both centre on the same line, rising 0.3 a step. "
            "For the random walk with drift, every shock moves the whole future path, so the interval widens "
            f"like the square root of h. At 30 steps the half-width is {1.96 * np.sqrt(30):.1f}. "
            "For the straight line, the future noise is the only uncertainty, so the interval stays near plus or "
            "minus 2 at every horizon, leaving out the error in the fitted slope. "
            "Choosing the wrong trend makes the intervals wrong by a factor of five at long horizons."
        ) as t:
            self.play(FadeIn(parts[0][0]), Create(parts[0][1]), Create(parts[1][1]), FadeIn(parts[1][0]),
                      run_time=1.0)
            t.wait_until("Both centre")
            self.play(Create(parts[0][3]), Create(parts[1][3]), run_time=1.0)
            t.wait_until("For the random walk")
            self.play(FadeIn(parts[0][2]), FadeIn(parts[0][4]), run_time=1.4)
            t.wait_until("For the straight line")
            self.play(FadeIn(parts[1][2]), FadeIn(parts[1][4]), run_time=1.4)

    # Seasonality ---------------------------------------------------------------

    def seasonal_acf(self):
        self.slide("seasonal-acf", "A season shows up at lags 12, 24, 36",
                   book_section="s-assumptions-and-when-they-fail")
        ax_s = ts_axes(NM, 0, 320, 11.0, 2.0, step=12)
        ser = polyline(ax_s, np.arange(NM), Y, self.color, width=2.2)
        cap_s = kit.label("monthly sales, ten years", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax_s, UP, buff=0.15)
        p = corr_panel(Y_ACF, 36, BAND_120, self.colors[1], 11.0, 2.4, lo=-0.2, hi=1.0, step=0.4,
                       y_numbers=[0, 0.4, 0.8], x_numbers=[6, 12, 24, 36], bar_width=0.5)
        for k in (12, 24, 36):
            p.bars[k - 1].set_fill(th.ORANGE, opacity=0.9)
        col = VGroup(VGroup(cap_s, ax_s, ser), p).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "Add a season. "
            "This is ten years of monthly sales, with a trend and a yearly pattern. "
            "The correlogram does two things at once. "
            "It decays slowly, because of the trend. "
            f"And it rises again at lags 12, 24, and 36, to {Y_ACF[12]:.2f}, {Y_ACF[24]:.2f}, and "
            f"{Y_ACF[36]:.2f}, because every January resembles the last January. "
            f"The dip at lag 6, to {Y_ACF[6]:.2f}, is the half-year, where a peak meets a trough. "
            "Those repeated bumps at multiples of the period are the signature of a season. "
            "A model that ignores them leaves the pattern in its residuals."
        ) as t:
            self.play(FadeIn(cap_s), Create(ax_s), Create(ser), run_time=1.6)
            t.wait_until("The correlogram does")
            self.play(Create(p.ax), run_time=0.6)
            t.wait_until("It decays slowly")
            self.play(LaggedStart(*[GrowFromEdge(b_, DOWN) for b_ in p.bars], lag_ratio=0.03), Create(p.band),
                      run_time=2.4)
            t.wait_until("The dip at lag 6")
            self.pause(0.2)

    def log_first(self):
        self.slide("log-first", "Take logs when the swing grows",
                   book_section="s-assumptions-and-when-they-fail")
        ax1 = ts_axes(NM, 0, 320, 5.4, 2.6, step=12)
        s1 = polyline(ax1, np.arange(NM), Y, self.color, width=2.2)
        t1 = kit.label("raw", size=th.SIZE_LABEL, color=th.INK_2, weight=SEMIBOLD).next_to(ax1, UP, buff=0.15)
        ax2 = ts_axes(NM, 0, 1.6, 5.4, 2.6, step=12)
        s2 = polyline(ax2, np.arange(NM), LY - LY.min() + 0.2, self.colors[1], width=2.2)
        t2 = kit.label("logarithm", size=th.SIZE_LABEL, color=th.INK_2, weight=SEMIBOLD).next_to(ax2, UP, buff=0.15)
        left, right = VGroup(t1, ax1, s1), VGroup(t2, ax2, s2)
        top = VGroup(left, right).arrange(RIGHT, buff=0.7)
        tab = kit.table(
            [["raw units", f"${RANGE_RAW[0]:.0f}$", f"${RANGE_RAW[1]:.0f}$"],
             ["logarithm", f"${RANGE_LOG[0]:.2f}$", f"${RANGE_LOG[1]:.2f}$"]],
            header=["peak minus trough", "year 1", "year 10"], align=["l", "r", "r"], size=th.SIZE_SMALL)
        col = VGroup(top, tab).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "Look at the seasonal swing in the raw series. "
            f"In the first year, the peak is {RANGE_RAW[0]:.0f} above the trough. "
            f"In the tenth year, it is {RANGE_RAW[1]:.0f}. "
            "The season is a percentage of the level, so it grows as the level grows. "
            "A seasonal difference assumes the pattern repeats at the same size. "
            "So take logs first, which turns a constant percentage into a constant amount. "
            f"On the log scale, the swing is {RANGE_LOG[0]:.2f} in the first year and {RANGE_LOG[1]:.2f} in the "
            "tenth. "
            "Here the season has the same size throughout, and differencing can remove it cleanly."
        ) as t:
            self.play(FadeIn(t1), Create(ax1), Create(s1), run_time=1.4)
            t.wait_until("In the first year")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(VGroup(*tab.cells[1])), run_time=1.0)
            t.wait_until("So take logs")
            self.play(FadeIn(t2), Create(ax2), Create(s2), run_time=1.4)
            t.wait_until("On the log scale")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.8)

    def seasonal_difference(self):
        self.slide("seasonal-difference", "Subtract the same month last year",
                   book_section="s-assumptions-and-when-they-fail")
        n = len(D12)
        ax_s = ts_axes(n, -0.12, 0.3, 11.0, 1.6, step=12)
        ser = polyline(ax_s, np.arange(n), D12, self.color, width=2.2)
        cap_s = kit.prose(r"$\ln y_t - \ln y_{t-12}$: growth over twelve months", size=th.SIZE_LABEL,
                          color=th.INK_3, width=None).next_to(ax_s, UP, buff=0.15)
        a = corr_panel(D12_ACF, 13, 1.96 / np.sqrt(n), self.color, 5.4, 2.2, lo=-0.5, hi=0.6, step=0.5,
                       y_numbers=[-0.5, 0, 0.5], x_numbers=[1, 6, 12], title="after the seasonal difference",
                       bar_width=0.5)
        b = corr_panel(DD_ACF, 13, 1.96 / np.sqrt(n - 1), self.colors[1], 5.4, 2.2, lo=-0.5, hi=0.6, step=0.5,
                       y_numbers=[-0.5, 0, 0.5], x_numbers=[1, 6, 12], title="and one ordinary difference",
                       bar_width=0.5)
        low = VGroup(a, b).arrange(RIGHT, buff=0.6)
        col = VGroup(VGroup(cap_s, ax_s, ser), low).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "Take the seasonal difference of the logs: each month minus the same month a year earlier. "
            "The season is gone, and what remains is the growth over twelve months. "
            f"Its average is {D12.mean():.3f}, about {GROWTH * 100:.0f} percent a year. "
            f"The standard deviation fell from {SD_LY:.2f} to {SD_D12:.3f}. "
            f"But the correlogram of this series still decays, from {D12_ACF[1]:.2f} at lag 1. "
            "A trend is left in the growth, so difference once more. "
            f"After that, lag 1 is −{abs(DD_ACF[1]):.2f}, and lag 12 is −{abs(DD_ACF[12]):.2f}. "
            "Two negative spikes, at lags 1 and 12, are the signature of moving-average terms at those lags. "
            "Fitting them is a job for software."
        ) as t:
            self.play(FadeIn(cap_s), Create(ax_s), Create(ser), run_time=1.6)
            t.wait_until("But the correlogram")
            self.play(FadeIn(a), run_time=1.2)
            t.wait_until("A trend is left")
            self.play(FadeIn(b), run_time=1.2)
            t.wait_until("Two negative spikes")
            self.play(Indicate(b.bars[0], color=th.BAD), Indicate(b.bars[11], color=th.BAD), run_time=1.0)

    # Honest forecasting ---------------------------------------------------------

    def benchmarks(self):
        self.slide("benchmarks", "Beat four simple forecasts first",
                   book_section="s-exponential-smoothing-and-forecasting-with-intervals-that-widen")
        ax = kit.axes([0, 120, 24], [0, 320, 80], width=7.6, height=3.8, x_numbers=[0, 24, 48, 72, 96, 120],
                      y_numbers=[0, 160, 320], x_label="month")
        hist = polyline(ax, np.arange(96), TR_Y, th.INK_4, width=2.0)
        truth = polyline(ax, np.arange(95, 120), np.concatenate([[TR_Y[-1]], TE_Y]), th.INK, width=3)
        cols = {"Mean": th.tier_color("postgrad"), "Naive": th.ORANGE, "Drift": th.ACCENT, "Seasonal naive": self.color}
        lines = {}
        for name, v in HOLD.items():
            lines[name] = polyline(ax, np.arange(96, 120), v, cols[name], width=3.2)
        lines["Mean"] = DashedVMobject(lines["Mean"], num_dashes=16)
        split = kit.vline(ax, 95.5, 320, color=th.INK_4)
        order = sorted(HOLD_MAE, key=HOLD_MAE.get, reverse=True)
        tab = kit.table([[n, f"${HOLD_MAE[n]:.1f}$"] for n in order], header=["forecast", "MAE"], align=["l", "r"],
                        size=th.SIZE_SMALL)
        leg = legend2([(n, cols[n]) for n in order])
        side = VGroup(leg, tab).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(VGroup(ax, hist, split, truth, *lines.values()), side).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "Before you fit any model, run the benchmarks. "
            "Hold back the last 24 months. "
            "The naive forecast repeats the last value. "
            "The mean forecasts the average of the past. "
            "The drift forecast extends the line from the first value to the last. "
            "And the seasonal naive forecast repeats the value from the same month last year. "
            f"The mean absolute errors are {HOLD_MAE['Naive']:.1f}, {HOLD_MAE['Mean']:.1f}, "
            f"{HOLD_MAE['Drift']:.1f}, and {HOLD_MAE['Seasonal naive']:.1f}. "
            "The seasonal naive forecast, which fits nothing, cuts the error to about a third of the best of the "
            "others. "
            "Any model you build must beat it, or it is not earning its complexity."
        ) as t:
            self.play(Create(ax), Create(hist), Create(split), run_time=1.2)
            t.wait_until("Hold back")
            self.play(Create(truth), run_time=0.8)
            t.wait_until("The naive forecast repeats")
            self.play(Create(lines["Naive"]), run_time=0.6)
            t.wait_until("The mean forecasts")
            self.play(Create(lines["Mean"]), run_time=0.6)
            t.wait_until("The drift forecast")
            self.play(Create(lines["Drift"]), run_time=0.6)
            t.wait_until("And the seasonal naive")
            self.play(Create(lines["Seasonal naive"]), run_time=0.8)
            t.wait_until("The mean absolute errors")
            self.play(FadeIn(leg), FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.8)
            self.play(LaggedStart(*[FadeIn(VGroup(*r_)) for r_ in tab.cells[1:]], lag_ratio=0.3), run_time=1.6)

    def random_folds(self):
        self.slide("random-folds", "Random folds peek at the future",
                   book_section="s-connections-across-the-book")
        n = 100
        ax = ts_axes(n, -6, 6, 7.4, 3.0, step=20)
        ser = polyline(ax, np.arange(n), X_LEAK[:n], self.color, width=2.0)
        held = [i for i in sorted(LEAK_IDX) if i < n]
        dots = VGroup(*[Dot(ax.c2p(i, X_LEAK[i]), radius=0.07, color=th.BAD) for i in held])
        cap = kit.label("AR(1), φ = 0.9; red points held out", size=th.SIZE_LABEL, color=th.INK_3).next_to(
            ax, UP, buff=0.15)
        bx = kit.axes([0, 3, 1], [0, 2.4, 0.8], width=4.6, height=3.0, show_y_axis=False)
        b1 = Rectangle(width=0.9, height=3.0 * LEAK_INTERP / 2.4, fill_color=self.colors[1], fill_opacity=0.7,
                       stroke_width=0)
        b2 = Rectangle(width=0.9, height=3.0 * LEAK_AHEAD / 2.4, fill_color=th.BAD, fill_opacity=0.7, stroke_width=0)
        b1.move_to(bx.c2p(0.85, 0), aligned_edge=DOWN)
        b2.move_to(bx.c2p(2.15, 0), aligned_edge=DOWN)
        v1 = kit.math_label(f"{LEAK_INTERP:.2f}", color=th.INK_2).next_to(b1, UP, buff=0.1)
        v2 = kit.math_label(f"{LEAK_AHEAD:.2f}", color=th.INK_2).next_to(b2, UP, buff=0.1)
        l1 = kit.label("neighbours", size=th.SIZE_LABEL - 2, color=th.INK_3).next_to(b1, DOWN, buff=0.2)
        l2 = kit.label("12 ahead", size=th.SIZE_LABEL - 2, color=th.INK_3).next_to(b2, DOWN, buff=0.2)
        ttl = kit.label("RMSE", size=th.SIZE_LABEL, color=th.INK_2, weight=SEMIBOLD).next_to(bx, UP, buff=0.25)
        bars_ = VGroup(bx, b1, b2, v1, v2, l1, l2, ttl)
        row = VGroup(VGroup(cap, ax, ser, dots), bars_).arrange(RIGHT, buff=0.8)
        self.place(row)
        with self.narrate(
            "Random cross-validation breaks for time series. "
            "Take an AR(1) with φ equal to 0.9, and hold out a random fifth of the points, shown in red. "
            "To predict a held-out point, average the neighbours on either side. "
            f"The root mean squared error is {LEAK_INTERP:.2f}. "
            "That looks good, but it is interpolation: the method saw the future on both sides. "
            "In practice you forecast 12 steps ahead, from the past alone. "
            f"The same series gives an error of {LEAK_AHEAD:.2f} for that. "
            f"Random folds measure the wrong task, and report an error {LEAK_AHEAD / LEAK_INTERP:.1f} times too "
            "small. "
            "So split by time, and train only on the past."
        ) as t:
            self.play(FadeIn(cap), Create(ax), Create(ser), run_time=1.4)
            t.wait_until("Take an AR(1)")
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in dots], lag_ratio=0.1), run_time=1.2)
            t.wait_until("The root mean squared")
            self.play(FadeIn(VGroup(bx, ttl)), GrowFromEdge(b1, DOWN), FadeIn(v1), FadeIn(l1), run_time=1.0)
            t.wait_until("The same series")
            self.play(GrowFromEdge(b2, DOWN), FadeIn(v2), FadeIn(l2), run_time=1.0)

    def rolling_origin(self):
        self.slide("rolling-origin", "Roll the forecast origin forward",
                   book_section="s-connections-across-the-book")
        width, rowh = 10.4, 0.44
        scale = width / 120
        origins = [72, 78, 84, 90, 96, 102, 108]
        rows = VGroup()
        pieces = []
        for k, o in enumerate(origins):
            train = Rectangle(width=o * scale, height=0.3, fill_color=self.color, fill_opacity=0.35, stroke_width=0)
            test = Rectangle(width=12 * scale, height=0.3, fill_color=th.ORANGE, fill_opacity=0.75, stroke_width=0)
            train.move_to([0, -k * rowh, 0], aligned_edge=LEFT)
            test.next_to(train, RIGHT, buff=0)
            rows.add(VGroup(train, test))
            pieces.append((train, test))
        ax = Line(rows.get_corner(DL) + DOWN * 0.15, rows.get_corner(DL) + DOWN * 0.15 + RIGHT * 120 * scale,
                  color=th.INK_3, stroke_width=th.STROKE_AXIS)
        ticks = VGroup()
        for m in (0, 24, 48, 72, 96, 120):
            p = ax.get_start() + RIGHT * m * scale
            ticks.add(kit.math_label(str(m), size=th.SIZE_LABEL - 2, color=th.INK_3).next_to(p, DOWN, buff=0.12))
        leg = legend2([("fit on the past", self.color), ("forecast the next 12 months", th.ORANGE)])
        note = kit.prose(rf"Origins at months 72 to 108, one month apart: {N_ORIGINS} in all.",
                         size=th.SIZE_SMALL, width=10.0)
        chart = VGroup(rows, ax, ticks)
        col = VGroup(leg, chart, note).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "The honest alternative is rolling-origin evaluation. "
            "Choose an origin, say month 72. "
            "Fit on everything up to it, forecast the next 12 months, and record the errors. "
            "Then move the origin forward, and repeat. "
            "Each forecast uses only the past, as a real forecast would. "
            f"Here the origins run from month 72 to month 108, {N_ORIGINS} in all, and the picture shows every "
            "sixth. "
            "Averaging over them gives a far steadier estimate than a single holdout. "
            "It also shows how the error grows with the horizon, which is the next slide."
        ) as t:
            self.play(FadeIn(leg), Create(ax), FadeIn(ticks), run_time=0.8)
            t.wait_until("Choose an origin")
            self.play(FadeIn(rows[0]), run_time=0.8)
            t.wait_until("Then move")
            self.play(LaggedStart(*[FadeIn(r_) for r_ in rows[1:]], lag_ratio=0.35), run_time=3.0)
            t.wait_until("Here the origins")
            self.play(FadeIn(note), run_time=0.8)

    def error_by_horizon(self):
        self.slide("error-by-horizon", "The error depends on the horizon",
                   book_section="s-connections-across-the-book")
        hs = np.arange(1, 13)
        ax = kit.axes([0, 13, 1], [0, 70, 20], width=7.4, height=3.8, x_numbers=[1, 3, 6, 9, 12],
                      y_numbers=[0, 20, 40, 60], x_label="horizon, months")
        ln = polyline(ax, hs, ROLL_N, th.ORANGE, width=3.2)
        ls = polyline(ax, hs, ROLL_S, self.color, width=3.2)
        dn = VGroup(*[Dot(ax.c2p(h, v), radius=0.06, color=th.ORANGE) for h, v in zip(hs, ROLL_N)])
        ds = VGroup(*[Dot(ax.c2p(h, v), radius=0.06, color=self.color) for h, v in zip(hs, ROLL_S)])
        leg = legend2([("naive", th.ORANGE), ("seasonal naive", self.color)])
        notes = VGroup(
            kit.prose(rf"Horizon 1: ${ROLL_N[0]:.1f}$ against ${ROLL_S[0]:.1f}$.", size=th.SIZE_SMALL, width=4.6),
            kit.prose(rf"Horizon 6: ${ROLL_N[5]:.1f}$ against ${ROLL_S[5]:.1f}$.", size=th.SIZE_SMALL, width=4.6),
            kit.prose(rf"Horizon 12: ${ROLL_N[11]:.1f}$, the same forecast.", size=th.SIZE_SMALL, width=4.6),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        side = VGroup(leg, notes).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(VGroup(ax, ln, ls, dn, ds), side).arrange(RIGHT, buff=0.7)
        self.place(row)
        with self.narrate(
            f"Here are the average errors by horizon, over the {N_ORIGINS} origins. "
            f"At one month ahead, naive and seasonal naive are about equal, near {ROLL_S[0]:.0f}. "
            "Then they part. "
            f"Six months ahead, the naive forecast is off by {ROLL_N[5]:.1f} on average, while the seasonal naive "
            f"stays at {ROLL_S[5]:.1f}. "
            "At 12 months ahead the two forecasts are the same number, so the lines meet again. "
            "A single average error hides all of this. "
            "Report the error at the horizon you care about."
        ) as t:
            self.play(Create(ax), FadeIn(leg), run_time=0.8)
            t.wait_until("At one month")
            self.play(Create(ln), Create(ls), FadeIn(dn), FadeIn(ds), FadeIn(notes[0]), run_time=1.6)
            t.wait_until("Six months ahead")
            self.play(FadeIn(notes[1]), run_time=0.8)
            t.wait_until("At 12 months")
            self.play(FadeIn(notes[2]), run_time=0.8)

    def smoothing_is_arima(self):
        self.slide("smoothing-is-arima", "Exponential smoothing is a model",
                   book_section="s-exponential-smoothing-as-the-forecast-of-a-model")
        d = kit.Derivation([
            r"X_t - X_{t-1} &= \varepsilon_t + \theta\varepsilon_{t-1}",
            r"\hat X_{t+1} &= X_t + \theta\,\varepsilon_t",
            r"&= (1+\theta)X_t - \theta\hat X_t",
        ])
        res = kit.formula(r"\alpha = 1 + \theta", size=th.SIZE_MATH, color=self.color)
        notes = VGroup(
            kit.prose(r"ARIMA(0,1,1), with $-1 < \theta < 0$.", size=th.SIZE_SMALL, color=th.INK_3, width=6.0),
            kit.prose(rf"$\theta = {THETA_ES}$ gives $\alpha = {ALPHA}$.", size=th.SIZE_SMALL, width=6.0),
        ).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        right = VGroup(res, notes).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(d, right).arrange(RIGHT, buff=0.8)
        self.place(row)
        with self.narrate(
            "The undergraduate lecture introduced exponential smoothing as a sensible weighting scheme. "
            "Here is the model it is the best forecast for. "
            "Suppose the differences follow an MA(1), with θ between minus 1 and 0. "
            "That is the ARIMA(0,1,1) model. "
            "The next shock cannot be predicted, so the best forecast adds θ times the last shock. "
            "That shock is the last forecast error: the value, minus its forecast. "
            "Substitute it, and you get 1 plus θ times the value, minus θ times the last forecast. "
            "This is the smoothing recursion, with α equal to 1 plus θ. "
            f"θ equal to −{abs(THETA_ES)} gives α equal to {ALPHA}. "
            "So fitting α by least squares is estimating θ."
        ) as t:
            self.play(d.show(0), run_time=1.0)
            t.wait_until("The next shock")
            self.play(d.show(1), FadeIn(notes[0]), run_time=1.0)
            t.wait_until("Substitute it")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("This is the smoothing")
            self.play(Write(res), run_time=1.0)
            t.wait_until("θ equal to")
            self.play(FadeIn(notes[1]), run_time=0.8)

    def interval_growth(self):
        self.slide("interval-growth", "Intervals that grow, and intervals that level off",
                   book_section="s-exponential-smoothing-and-forecasting-with-intervals-that-widen")
        hs = np.linspace(1, 40, 79)
        ax = kit.axes([0, 41, 10], [0, 3, 1], width=7.2, height=3.8, x_numbers=[1, 10, 20, 30, 40],
                      y_numbers=[0, 1, 2, 3], x_label="h", y_label=r"\text{error sd}")
        rw = ax.plot(lambda h: float(SD_RW(h)), x_range=[1, 40, 0.5], color=th.ORANGE, stroke_width=th.STROKE_CURVE)
        ar = ax.plot(lambda h: float(SD_AR(h)), x_range=[1, 40, 0.5], color=self.color, stroke_width=th.STROKE_CURVE)
        lim = hline(ax, SD_AR_LIM, 1, 41, color=th.INK_4)
        leg = kit.legend([(r"\text{smoothing, } \alpha = 0.4", th.ORANGE), (r"\text{AR(1), } \phi = 0.9", self.color)])
        f = kit.formula(r"\sigma_\varepsilon\sqrt{1 + (h-1)\alpha^2}", size=th.SIZE_MATH_SMALL, color=th.ORANGE)
        notes = VGroup(
            kit.prose(rf"Ten steps: ${SD_RW(10):.2f}$ against ${SD_AR(10):.2f}$.", size=th.SIZE_SMALL, width=4.8),
            kit.prose(rf"Forty steps: ${SD_RW(40):.2f}$ against ${SD_AR(40):.2f}$, close to the limit "
                      rf"${SD_AR_LIM:.2f}$.", size=th.SIZE_SMALL, width=4.8),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        side = VGroup(leg, f, notes).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(VGroup(ax, rw, ar, lim), side).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "The model also decides how the forecast interval grows. "
            "For the smoothing model with α equal to 0.4, the error's standard deviation at horizon h is the "
            "shock's, times the root of 1 plus h minus 1 times α squared. "
            f"It never stops growing: {SD_RW(10):.2f} at ten steps ahead, and {SD_RW(40):.2f} at forty. "
            "The undergraduate lecture drew this levelling off for φ equal to 0.6. "
            "A stationary AR(1) with φ equal to 0.9 behaves differently. "
            f"It grows to {SD_AR(10):.2f} at ten steps, then flattens towards the series' own standard deviation, "
            f"{SD_AR_LIM:.2f}. "
            "The difference is the unit root. "
            "A stationary series is pulled back to its mean, so the uncertainty saturates. "
            "A series with a unit root has no mean to return to."
        ) as t:
            self.play(Create(ax), FadeIn(leg), run_time=0.8)
            t.wait_until("For the smoothing model")
            self.play(Create(rw), Write(f), run_time=1.6)
            t.wait_until("A stationary AR(1)")
            self.play(Create(ar), Create(lim), FadeIn(notes[0]), run_time=1.6)
            t.wait_until("The difference is")
            self.play(FadeIn(notes[1]), run_time=0.8)

    def wrong_interval(self):
        self.slide("wrong-interval", "The wrong interval undercovers",
                   book_section="s-exponential-smoothing-and-forecasting-with-intervals-that-widen")
        ax = kit.axes([0, 9, 1], [0, 105, 25], width=7.6, height=3.6, show_y_axis=True,
                      y_numbers=[0, 50, 95])
        centres = {1: 1.5, 5: 4.5, 20: 7.5}
        bars_ = VGroup()
        labs = VGroup()
        vals = VGroup()
        for h, c in centres.items():
            for off, v, col in ((-0.55, COV_RW[h][0], th.BAD), (0.55, COV_RW[h][1], self.colors[1])):
                p0, p1 = ax.c2p(c + off - 0.45, 0), ax.c2p(c + off + 0.45, 100 * v)
                r_ = Rectangle(width=p1[0] - p0[0], height=p1[1] - p0[1], fill_color=col, fill_opacity=0.7,
                               stroke_width=0)
                r_.move_to([(p0[0] + p1[0]) / 2, p0[1] + (p1[1] - p0[1]) / 2, 0])
                bars_.add(r_)
                vals.add(kit.math_label(f"{100 * v:.0f}", size=th.SIZE_LABEL - 2, color=th.INK_2).next_to(r_, UP,
                                                                                                      buff=0.08))
            labs.add(kit.math_label(rf"h = {h}", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax.c2p(c, 0), DOWN,
                                                                                            buff=0.2))
        nominal = hline(ax, 95, 0, 9, color=th.INK_3)
        leg = legend2([("stationary AR(1) interval", th.BAD), ("random-walk interval", self.colors[1])])
        note = kit.prose(r"Coverage in \%, nominal 95. 2000 random walks of length 100.", size=th.SIZE_LABEL,
                         color=th.INK_3, width=None)
        chart = VGroup(ax, bars_, vals, labs, nominal)
        col = VGroup(VGroup(chart), VGroup(leg, note).arrange(RIGHT, buff=0.6)).arrange(DOWN, buff=0.35)
        self.place(col)
        with self.narrate(
            "What if you use the wrong interval? "
            "I simulated 2000 random walks of 100 values, and gave each an interval from a fitted stationary "
            "AR(1), which levels off. "
            f"One step ahead, it covers {100 * COV_RW[1][0]:.0f} percent of the time, close to the nominal 95. "
            f"Five steps ahead, it covers {100 * COV_RW[5][0]:.0f} percent. "
            f"Twenty steps ahead, {100 * COV_RW[20][0]:.0f} percent. "
            "The fitted φ lands near 1 but not on it, and that small gap makes the interval level off and the "
            "forecast drift back to the sample mean. "
            "The random-walk interval, growing like root h, covers about 95 percent at every horizon. "
            "Undercoverage far ahead is the price of treating a unit root as stationary."
        ) as t:
            self.play(Create(ax), FadeIn(labs), Create(nominal), FadeIn(leg), run_time=1.0)
            t.wait_until("One step ahead")
            self.play(*[GrowFromEdge(b_, DOWN) for b_ in bars_[:2]], FadeIn(vals[:2]), run_time=1.0)
            t.wait_until("Five steps ahead")
            self.play(*[GrowFromEdge(b_, DOWN) for b_ in bars_[2:4]], FadeIn(vals[2:4]), run_time=1.0)
            t.wait_until("Twenty steps ahead")
            self.play(*[GrowFromEdge(b_, DOWN) for b_ in bars_[4:]], FadeIn(vals[4:]), run_time=1.0)
            t.wait_until("The fitted φ")
            self.play(FadeIn(note), run_time=0.8)

    # Inference for a mean ---------------------------------------------------------

    def intervals_miss(self):
        self.slide("intervals-miss", "Forty intervals, fifteen misses",
                   book_section="s-why-independence-fails-and-what-it-costs")
        ax = kit.axes([-0.7, 0.7, 0.35], [0, 41, 10], width=6.4, height=4.5, show_y_axis=False,
                      x_numbers=[-0.6, -0.3, 0, 0.3, 0.6], decimals=1)
        zero = kit.vline(ax, 0, 41, color=th.INK)
        segs = VGroup()
        for i, x in enumerate(X_INT):
            half = 1.96 * x.std(ddof=1) / np.sqrt(len(x))
            col = th.BAD if INT_MISS[i] else th.INK_4
            seg = Line(ax.c2p(x.mean() - half, i + 1), ax.c2p(x.mean() + half, i + 1), color=col,
                       stroke_width=4 if INT_MISS[i] else 2.5)
            segs.add(seg)
        n_miss = int(sum(INT_MISS))
        side = VGroup(
            kit.prose(rf"{n_miss} of 40 intervals miss the true mean, $0$.", size=th.SIZE_SMALL, color=th.BAD,
                      width=5.0),
            kit.prose(rf"Over 2000 series: {pct(COV_N[200][0])}\% cover, not 95\%.", size=th.SIZE_SMALL, width=5.0),
            kit.prose(rf"True sd of $\bar X$: ${TRUE_SD:.2f}$. Formula for independent data: ${NAIVE_SD:.2f}$.",
                      size=th.SIZE_SMALL, color=th.INK_3, width=5.0),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(VGroup(ax, zero, segs), side).arrange(RIGHT, buff=0.7)
        self.place(row)
        with self.narrate(
            "Next, a practical problem: a confidence interval for the mean of dependent data. "
            "I drew 40 series of 200 values from an AR(1) with φ equal to 0.7, whose true mean is zero. "
            "Each line is the usual 95 percent interval, the mean plus or minus 1.96 standard errors, computed as "
            "if the values were independent. "
            f"{n_miss} of the 40 miss zero. "
            f"Over 2000 series, the intervals cover the mean {pct(COV_N[200][0])} percent of the time, not 95. "
            f"The true standard deviation of the mean is {TRUE_SD:.2f}, and the formula you were taught gives "
            f"{NAIVE_SD:.2f}, less than half. "
            "Every interval from the earlier chapters has this flaw when the data are positively dependent."
        ) as t:
            self.play(Create(ax), Create(zero), run_time=0.8)
            t.wait_until("I drew 40")
            self.play(LaggedStart(*[Create(s_) for s_ in segs], lag_ratio=0.06), run_time=3.0)
            t.wait_until(f"{n_miss} of the 40")
            self.play(FadeIn(side[0]), run_time=0.8)
            t.wait_until("Over 2000 series")
            self.play(FadeIn(side[1]), run_time=0.8)
            t.wait_until("The true standard")
            self.play(FadeIn(side[2]), run_time=0.8)

    def corrected_interval(self):
        self.slide("corrected-interval", "Correct the standard error with the estimated φ",
                   book_section="s-two-computations-to-run")
        f = kit.formula(r"\bar x \pm 1.96\,\frac{s}{\sqrt{n}}\sqrt{\frac{1+\hat\phi}{1-\hat\phi}}",
                        size=th.SIZE_MATH_SMALL)
        rows = [[f"${n}$", f"${pct(COV_N[n][0])}$", f"${pct(COV_N[n][1])}$", f"${PHI_MEANS[n]:.2f}$"]
                for n in (50, 200, 800)]
        tab = kit.table(rows, header=["$n$", "naive %", "corrected %", r"mean $\hat\phi$"],
                        align=["r", "r", "r", "r"], size=th.SIZE_SMALL)
        note = kit.prose(r"Coverage of a nominal 95\% interval; true $\phi = 0.7$; 2000 series for each $n$.",
                         size=th.SIZE_LABEL, color=th.INK_3, width=8.0)
        col = VGroup(f, tab, note).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "The undergraduate lecture gave the inflation factor for the variance of the mean. "
            "In practice you do not know φ, so you plug in an estimate. "
            "Here is how that works over 2000 series at each length. "
            f"At 200 values, the corrected interval covers {pct(COV_N[200][1])} percent, against "
            f"{pct(COV_N[200][0])} for the naive one. "
            f"With only 50 values, it covers {pct(COV_N[50][1])} percent. "
            "The reason is that the estimate of φ runs low in short series. "
            f"Its average is {PHI_MEANS[50]:.2f} at 50 values, {PHI_MEANS[200]:.2f} at 200, and "
            f"{PHI_MEANS[800]:.2f} at 800, where the truth is 0.7. "
            "A smaller φ gives a smaller correction. "
            "So the correction needs a few hundred values to reach its promised level."
        ) as t:
            self.play(Write(f), run_time=1.4)
            t.wait_until("Here is how that works")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.8)
            t.wait_until("At 200 values")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.8)
            t.wait_until("With only 50")
            self.play(FadeIn(VGroup(*tab.cells[1])), run_time=0.8)
            t.wait_until("The reason is")
            self.play(FadeIn(VGroup(*tab.cells[3])), FadeIn(note), run_time=1.0)

    def block_idea(self):
        self.slide("block-idea", "The block bootstrap keeps the dependence inside blocks",
                   book_section="s-connections-across-the-book")
        n, b = len(X_BLK), 10
        palette = [self.colors[0], self.colors[1], self.colors[2], self.colors[3]]
        ax1 = ts_axes(n, -4, 4, 10.4, 1.7, step=10)
        s1 = polyline(ax1, np.arange(n), X_BLK, th.INK_3, width=2.2)
        wins = VGroup(*[
            Rectangle(width=abs(ax1.c2p(b, 0)[0] - ax1.c2p(0, 0)[0]), height=abs(ax1.c2p(0, 4)[1] - ax1.c2p(0, -4)[1]),
                      fill_color=palette[i % 4], fill_opacity=0.22, stroke_width=0).move_to(
                          [ax1.c2p(s + b / 2, 0)[0], ax1.c2p(0, 0)[1], 0])
            for i, s in enumerate(BLK_STARTS)])
        t1 = kit.label("original series, n = 60", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax1, UP, buff=0.12)
        ax2 = ts_axes(n, -4, 4, 10.4, 1.7, step=10)
        segs = VGroup(*[
            polyline(ax2, np.arange(i * b, (i + 1) * b), X_BLK[s : s + b], palette[i % 4], width=3.2)
            for i, s in enumerate(BLK_STARTS)])
        t2 = kit.label("one resample: six blocks of ten, glued", size=th.SIZE_LABEL, color=th.INK_3).next_to(
            ax2, UP, buff=0.12)
        col = VGroup(VGroup(t1, ax1, wins, s1), VGroup(t2, ax2, segs)).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "The block bootstrap tackles the problem without a model. "
            "Ordinary bootstrapping draws single values, which scrambles the order and destroys the dependence. "
            "Instead, take overlapping blocks of b consecutive values. "
            "Here b is 10, from a series of 60. "
            "Draw six blocks at random, with replacement, and glue them end to end. "
            "Inside each block the dependence is intact. "
            "Only the joins are false. "
            "Compute the mean of the glued series, repeat a few hundred times, and the spread of those means is "
            "your standard error."
        ) as t:
            self.play(FadeIn(t1), Create(ax1), Create(s1), run_time=1.4)
            t.wait_until("Instead, take")
            self.play(FadeIn(wins[0]), run_time=0.6)
            t.wait_until("Draw six blocks")
            self.play(FadeIn(t2), Create(ax2), LaggedStart(*[FadeIn(w_) for w_ in wins[1:]], lag_ratio=0.3),
                      run_time=1.6)
            self.play(LaggedStart(*[Create(s_) for s_ in segs], lag_ratio=0.4), run_time=2.4)
            t.wait_until("Inside each block")
            self.pause(0.2)

    def block_length(self):
        self.slide("block-length", "How long should a block be?", book_section="s-connections-across-the-book")
        ax = kit.axes([-0.5, 5.5, 1], [0, 0.28, 0.1], width=7.4, height=3.8, y_numbers=[0, 0.1, 0.2], decimals=1,
                      y_label=r"\text{bootstrap SE}")
        xs = np.arange(len(BLOCKS))
        vals = [SE_BLOCK[b] for b in BLOCKS]
        ln = polyline(ax, xs, vals, self.color, width=3.2)
        dots = VGroup(*[Dot(ax.c2p(x, v), radius=0.07, color=self.color) for x, v in zip(xs, vals)])
        labs = VGroup(*[kit.math_label(str(b), size=th.SIZE_LABEL, color=th.INK_3).next_to(ax.c2p(x, 0), DOWN,
                                                                                         buff=0.15)
                        for x, b in zip(xs, BLOCKS)])
        xl = kit.label("block length b", size=th.SIZE_LABEL, color=th.INK_3).next_to(labs, DOWN, buff=0.15)
        true = hline(ax, TRUE_SD, -0.5, 5.5, color=th.INK)
        true_l = kit.label(f"true sd {TRUE_SD:.3f}", size=th.SIZE_LABEL, color=th.INK).next_to(
            ax.c2p(1.0, TRUE_SD), UR, buff=0.08)
        notes = VGroup(
            kit.prose(rf"$b = 1$: ${SE_BLOCK[1]:.3f}$, the ordinary bootstrap.", size=th.SIZE_SMALL, width=4.8),
            kit.prose(rf"$b = 10$: ${SE_BLOCK[10]:.3f}$. $b = 20$: ${SE_BLOCK[20]:.3f}$.", size=th.SIZE_SMALL,
                      width=4.8),
            kit.prose(r"Still short of the truth: blocks lose some long-range dependence.", size=th.SIZE_SMALL,
                      color=th.INK_3, width=4.8),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        row = VGroup(VGroup(ax, labs, xl, true, true_l, ln, dots), notes).arrange(RIGHT, buff=0.6)
        self.place(row)
        memory = int(np.ceil(np.log(0.1) / np.log(PHI_E)))
        with self.narrate(
            "How long should the blocks be? "
            "Too short, and the dependence between neighbouring values is lost. "
            "Here are the average bootstrap standard errors for the mean, over 150 series. "
            f"Blocks of length 1, the ordinary bootstrap, give {SE_BLOCK[1]:.3f}, no better than the naive "
            "formula. "
            f"Length 5 gives {SE_BLOCK[5]:.2f}, and length 10 gives {SE_BLOCK[10]:.2f}. "
            f"The curve levels near {SE_BLOCK[20]:.2f} for lengths 20 and 40, still short of the true "
            f"{TRUE_SD:.2f}. "
            "A block should be long compared with the memory of the series, and short compared with its length. "
            f"Here the autocorrelation falls below 0.1 by lag {memory}, so blocks of 20 are about three times "
            "the memory."
        ) as t:
            self.play(Create(ax), FadeIn(labs), FadeIn(xl), Create(true), FadeIn(true_l), run_time=1.2)
            t.wait_until("Here are the average")
            self.play(Create(ln), FadeIn(dots), run_time=1.6)
            t.wait_until("Blocks of length 1")
            self.play(FadeIn(notes[0]), run_time=0.7)
            t.wait_until("Length 5 gives")
            self.play(FadeIn(notes[1]), run_time=0.7)
            t.wait_until("The curve levels")
            self.play(FadeIn(notes[2]), run_time=0.7)

    def coverage_compared(self):
        self.slide("coverage-compared", "Four intervals for one mean, compared",
                   book_section="s-connections-across-the-book")
        ax = kit.axes([0, 9, 1], [0, 105, 25], width=8.0, height=3.6, y_numbers=[0, 50, 95])
        items = [("naive", COV_N[200][0], th.BAD), ("iid\nbootstrap", COV_BLOCK[1], th.ORANGE),
                 ("blocks,\nb = 10", COV_BLOCK[10], self.colors[1]), ("corrected", COV_N[200][1], self.color)]
        bars_, vals, labs = VGroup(), VGroup(), VGroup()
        for i, (name, v, col) in enumerate(items):
            c = 1.1 + i * 2.2
            p0, p1 = ax.c2p(c - 0.7, 0), ax.c2p(c + 0.7, 100 * v)
            r_ = Rectangle(width=p1[0] - p0[0], height=p1[1] - p0[1], fill_color=col, fill_opacity=0.7,
                           stroke_width=0)
            r_.move_to([(p0[0] + p1[0]) / 2, p0[1] + (p1[1] - p0[1]) / 2, 0])
            bars_.add(r_)
            vals.add(kit.math_label(f"{100 * v:.0f}", size=th.SIZE_LABEL, color=th.INK_2).next_to(r_, UP, buff=0.08))
            labs.add(kit.label(name, size=th.SIZE_LABEL - 2, color=th.INK_3).next_to(ax.c2p(c, 0), DOWN, buff=0.2))
        nominal = hline(ax, 95, 0, 9, color=th.INK_3)
        note = kit.prose(r"Coverage in \%, nominal 95. AR(1) with $\phi = 0.7$, $n = 200$.", size=th.SIZE_LABEL,
                         color=th.INK_3, width=None)
        col_ = VGroup(VGroup(ax, bars_, vals, labs, nominal), note).arrange(DOWN, buff=0.4)
        self.place(col_)
        with self.narrate(
            "Here are four intervals side by side, for 200 values of the same AR(1). "
            f"The naive interval covers {100 * items[0][1]:.0f} percent. "
            f"The ordinary bootstrap, with blocks of length 1, covers {100 * items[1][1]:.0f} percent. "
            "It is a different way of making the same mistake. "
            f"Blocks of length 10 reach {100 * items[2][1]:.0f} percent. "
            f"The corrected formula, with φ estimated, reaches {100 * items[3][1]:.0f} percent. "
            "None reaches 95 at this length, because strong dependence makes every method need more data. "
            "The block bootstrap earns its place when no model for the dependence is believable. "
            "If an AR(1) fits, the corrected formula is cheaper and a little better."
        ) as t:
            self.play(Create(ax), FadeIn(labs), Create(nominal), run_time=1.0)
            t.wait_until("The naive interval")
            self.play(GrowFromEdge(bars_[0], DOWN), FadeIn(vals[0]), run_time=0.9)
            t.wait_until("The ordinary bootstrap")
            self.play(GrowFromEdge(bars_[1], DOWN), FadeIn(vals[1]), run_time=0.9)
            t.wait_until("Blocks of length 10")
            self.play(GrowFromEdge(bars_[2], DOWN), FadeIn(vals[2]), run_time=0.9)
            t.wait_until("The corrected formula")
            self.play(GrowFromEdge(bars_[3], DOWN), FadeIn(vals[3]), run_time=0.9)
            t.wait_until("None reaches")
            self.play(FadeIn(note), run_time=0.8)

    # Control charts ------------------------------------------------------------------

    def moving_range_limits(self):
        self.slide("moving-range-limits", "Limits from moving ranges",
                   book_section="s-why-independence-fails-and-what-it-costs")
        n = len(X_F1)
        ax = kit.axes([0, n, 20], [-4, 4, 2], width=10.4, height=3.6, show_y_axis=False)
        ser = polyline(ax, np.arange(n), X_F1, th.INK_3, width=2.0)
        lim = 3 * SIGMA_MR
        ucl, lcl = hline(ax, lim, 0, n, color=th.BAD, dashed=False), hline(ax, -lim, 0, n, color=th.BAD,
                                                                          dashed=False)
        centre = hline(ax, 0, 0, n, color=th.INK_4)
        bad = [i for i in range(n) if abs(X_F1[i]) > lim]
        dots = VGroup(*[Dot(ax.c2p(i, X_F1[i]), radius=0.07, color=th.BAD) for i in bad])
        lab = kit.math_label(rf"\pm 3\hat\sigma = \pm {lim:.2f}", color=th.BAD).next_to(ax.c2p(n, lim), UL, buff=0.1)
        f = kit.formula(r"\hat\sigma = \frac{\overline{MR}}{1.128}", rf"= {SIGMA_MR:.2f}", size=th.SIZE_MATH_SMALL)
        note = kit.prose(rf"In control, with $\sigma = 1$: {N_ALARM_F1} of 100 points signal.", size=th.SIZE_SMALL,
                         color=th.BAD, width=None)
        col = VGroup(VGroup(ax, ser, centre, ucl, lcl, lab, dots), VGroup(f, note).arrange(RIGHT, buff=0.8)).arrange(
            DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "Next, control charts. "
            "The school lecture built X-bar limits from subgroup ranges. "
            "For single readings, the usual chart estimates the spread from moving ranges: the average gap "
            "between neighbouring readings, divided by 1.128. "
            "Here are 100 readings from a process that is in control, but dependent: an AR(1) with φ equal to "
            "0.7 and standard deviation 1. "
            f"The moving-range estimate of sigma is {SIGMA_MR:.2f}. "
            f"So the limits sit at plus or minus {lim:.2f}. "
            f"{N_ALARM_F1} of the 100 points fall outside them, though nothing is wrong."
        ) as t:
            self.play(Create(ax), Create(ser), Create(centre), run_time=1.4)
            t.wait_until("For single readings")
            self.play(Write(f[0]), run_time=1.2)
            t.wait_until("The moving-range estimate")
            self.play(Write(f[1]), run_time=0.8)
            t.wait_until("So the limits")
            self.play(Create(ucl), Create(lcl), FadeIn(lab), run_time=1.0)
            t.wait_until(f"{N_ALARM_F1} of the 100")
            self.play(LaggedStart(*[FadeIn(d, scale=0.4) for d in dots], lag_ratio=0.1), FadeIn(note), run_time=1.6)

    def why_too_narrow(self):
        self.slide("why-too-narrow", "Dependence shrinks the moving range",
                   book_section="s-why-independence-fails-and-what-it-costs")
        d = kit.Derivation([
            r"\operatorname{Var}(X_t - X_{t-1}) &= 2\sigma^2(1 - \rho_1)",
            r"&= 2\sigma^2(1 - \phi)",
            r"\overline{MR}/1.128 &\approx \sigma\sqrt{1-\phi}",
        ])
        full = Line(ORIGIN, RIGHT * 3.0, color=th.INK_3, stroke_width=14)
        got = Line(ORIGIN, RIGHT * 3.0 * (LIM_MR / 3), color=th.BAD, stroke_width=14)
        got.align_to(full, LEFT)
        bars_ = VGroup(full, got).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        l1 = kit.math_label(r"\text{wanted: } 3\sigma", color=th.INK_2, size=th.SIZE_LABEL).next_to(full, RIGHT,
                                                                                                    buff=0.25)
        l2 = kit.math_label(rf"\text{{got: }} {LIM_MR:.2f}\sigma", color=th.BAD, size=th.SIZE_LABEL).next_to(
            got, RIGHT, buff=0.25)
        note = kit.prose(rf"$\phi = 0.7$ gives $\sqrt{{0.3}} = {np.sqrt(0.3):.2f}$. Simulated mean of $\hat\sigma$: "
                         rf"${SIGMA_MR_MEAN:.2f}$.", size=th.SIZE_SMALL, color=th.INK_3, width=6.0)
        right = VGroup(VGroup(bars_, l1, l2), note).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(d, right).arrange(RIGHT, buff=0.8)
        self.place(row)
        with self.narrate(
            "Why are the limits too narrow? "
            "The moving range measures the gap between neighbours. "
            "The variance of that gap is twice the variance, times 1 minus the lag 1 autocorrelation. "
            "For an AR(1), that is twice the variance, times 1 minus φ. "
            "With positive dependence, neighbours are close together, so the gap is small. "
            f"With φ equal to 0.7, the moving-range estimate lands near sigma times the root of 0.3, which is "
            f"{np.sqrt(0.3):.2f} sigma. "
            f"Over 400 simulated samples, it averages {SIGMA_MR_MEAN:.2f}. "
            f"Three of those sigmas is {LIM_MR:.2f}, not 3. "
            "The chart judges each point against the wrong yardstick: how far a reading moves from its "
            "neighbour, rather than how far it strays from the centre."
        ) as t:
            self.play(d.show(0), run_time=1.0)
            t.wait_until("For an AR(1)")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("With positive dependence")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("With φ equal to 0.7")
            self.play(FadeIn(note), run_time=0.8)
            t.wait_until("Three of those")
            self.play(Create(full), FadeIn(l1), Create(got), FadeIn(l2), run_time=1.6)

    def false_alarms(self):
        self.slide("false-alarms", "One false alarm in every ten readings",
                   book_section="s-why-independence-fails-and-what-it-costs")
        rows = [
            [r"independent data, $3\sigma$ limits", f"${RATE_IID_TH:.4f}$", f"${ARL_IID_TH:.0f}$"],
            [r"dependent data, limits from the true $\sigma$", f"${RATE_TRUE:.4f}$", f"${round(ARL_TRUE, -1):.0f}$"],
            [r"dependent data, moving-range limits", f"${RATE_MR:.3f}$", f"${ARL_MR:.0f}$"],
        ]
        tab = kit.table(rows, header=["in-control chart", "false-alarm rate", "average run length"],
                        align=["l", "r", "r"], size=th.SIZE_SMALL, highlight_rows=[2])
        note = kit.prose(rf"AR(1), $\phi = 0.7$; {_N // 1000} thousand simulated in-control points.",
                         size=th.SIZE_LABEL, color=th.INK_3, width=None)
        col = VGroup(tab, note).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "Count the false alarms. "
            "With independent data and limits at three sigma, a point falls outside about 0.0027 of the time. "
            f"So the average run length between false alarms is about {ARL_IID_TH:.0f} points. "
            "If the data are dependent but you somehow knew the true sigma, the rate is the same, and the "
            f"average run is about {round(ARL_TRUE, -1):.0f} points. "
            f"With moving-range limits on dependent data, the rate is {RATE_MR:.2f}, and the average run length "
            f"is {ARL_MR:.0f}. "
            "That is one false alarm every ten readings, from a process that never changed. "
            "A crew would spend its day chasing alarms."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.8)
            t.wait_until("With independent data")
            self.play(FadeIn(VGroup(*tab.cells[1])), run_time=0.8)
            t.wait_until("If the data are dependent")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.8)
            t.wait_until("With moving-range limits")
            self.play(FadeIn(VGroup(*tab.cells[3])), *[FadeIn(b_) for b_ in tab.bands], run_time=1.0)
            t.wait_until("That is one false")
            self.play(FadeIn(note), run_time=0.6)

    def residual_chart(self):
        self.slide("residual-chart", "Chart the residuals instead",
                   book_section="s-why-independence-fails-and-what-it-costs")
        n = len(RES_F1)
        lim = 3 * SD_EPS_F
        ax = kit.axes([0, n, 20], [-4, 4, 2], width=10.4, height=3.4, show_y_axis=False)
        ser = polyline(ax, np.arange(n), RES_F1, self.color, width=2.0)
        ucl, lcl = hline(ax, lim, 0, n, color=th.BAD, dashed=False), hline(ax, -lim, 0, n, color=th.BAD,
                                                                          dashed=False)
        centre = hline(ax, 0, 0, n, color=th.INK_4)
        lab = kit.math_label(rf"\pm 3\sigma_\varepsilon = \pm {lim:.2f}", color=th.BAD).next_to(
            ax.c2p(n, lim), UL, buff=0.1)
        f = kit.formula(r"e_t = x_t - \hat\phi\, x_{t-1}", size=th.SIZE_MATH_SMALL)
        note = kit.prose(rf"{N_RES_F1} of 99 points outside. Over {_N // 1000} thousand points: rate "
                         rf"${RATE_RES:.4f}$, run length ${ARL_RES:.0f}$.", size=th.SIZE_SMALL, width=7.4)
        low = VGroup(f, note).arrange(RIGHT, buff=0.7)
        col = VGroup(VGroup(ax, ser, centre, ucl, lcl, lab), low).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "The fix is to chart something independent. "
            "If the process is an AR(1), each residual, the reading minus φ times the one before, is white "
            "noise. "
            "Chart the residuals with ordinary three-sigma limits. "
            f"For the same in-control process, the limits sit at plus or minus {lim:.2f}, and "
            f"{'none' if N_RES_F1 == 0 else N_RES_F1} of the 99 points fall outside. "
            f"Over {_N // 1000} thousand points, the false alarm rate is {RATE_RES:.4f}, and the average run "
            f"length is {ARL_RES:.0f}, as it should be. "
            "In practice you estimate φ from a phase-one sample, and you check the residuals' correlogram "
            "first."
        ) as t:
            self.play(Create(ax), Create(centre), run_time=0.8)
            t.wait_until("If the process")
            self.play(Write(f), run_time=1.0)
            t.wait_until("Chart the residuals")
            self.play(Create(ser), run_time=1.6)
            t.wait_until("For the same")
            self.play(Create(ucl), Create(lcl), FadeIn(lab), run_time=1.0)
            t.wait_until(f"Over {_N // 1000}")
            self.play(FadeIn(note), run_time=0.8)

    def shift_tradeoff(self):
        self.slide("shift-tradeoff", "A residual chart reacts slowly to a steady shift",
                   book_section="s-why-independence-fails-and-what-it-costs")
        n = len(X_SHIFT)
        panels, shown = VGroup(), []
        for name, ys, lim, col, off in (("chart of the data", X_SHIFT, 3.0, self.color, 0),
                                        ("chart of the residuals", RES_SHIFT, 3 * SD_EPS_F, self.colors[1], 1)):
            m = len(ys)
            ax = kit.axes([0, n, 20], [-4, 5, 3], width=6.6, height=2.2, show_y_axis=False)
            ser = polyline(ax, np.arange(m) + off, ys, col, width=2.0)
            lines = VGroup(hline(ax, lim, 0, n, color=th.BAD, dashed=False),
                           hline(ax, -lim, 0, n, color=th.BAD, dashed=False))
            sh = kit.vline(ax, 50, 5, color=th.INK_3)
            bad = [i for i in range(m) if abs(ys[i]) > lim]
            dots = VGroup(*[Dot(ax.c2p(i + off, ys[i]), radius=0.065, color=th.BAD) for i in bad])
            ttl = kit.label(name, size=th.SIZE_LABEL, color=th.INK_2, weight=SEMIBOLD).next_to(ax, UP, buff=0.12)
            panels.add(VGroup(ttl, ax, ser, lines, sh, dots))
            shown.append((ttl, ax, ser, lines, sh, dots))
        panels.arrange(DOWN, buff=0.4)
        tab = kit.table(
            [["mean points to signal", f"${ARL1_RAW:.1f}$", f"${ARL1_RES:.1f}$"],
             ["median", f"${MED1_RAW:.0f}$", f"${MED1_RES:.0f}$"],
             [r"silent after 50 points, \%", f"${pct(MISS50_RAW)}$", f"${pct(MISS50_RES)}$"]],
            header=["", "data", "residuals"], align=["l", "r", "r"], size=th.SIZE_LABEL + 2)
        note = kit.prose(r"Mean shifts by $2\sigma$ at the dashed line; 6000 simulated shifts.", size=th.SIZE_LABEL,
                         color=th.INK_3, width=4.6)
        side = VGroup(tab, note).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(panels, side).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "There is a price. "
            "Suppose the mean shifts by two standard deviations at the dashed line, and stays shifted. "
            f"In this run, the chart of the data signals on shifted point {RAW_FIRST}. "
            f"The residual chart stays silent until shifted point {RES_FIRST}. "
            "The reason is that only the first shifted residual carries the full jump. "
            "After that the model absorbs the shift into its next prediction, and each residual is shifted by "
            "only 30 percent of it. "
            f"Over 6000 simulated shifts, the chart of the data signals after {ARL1_RAW:.1f} points on average. "
            f"The residual chart takes {ARL1_RES:.1f}, and {pct(MISS50_RES)} percent of the time it is still "
            "silent after 50 points."
        ) as t:
            self.play(*[FadeIn(s_[0]) for s_ in shown], *[Create(s_[1]) for s_ in shown],
                      *[Create(s_[2]) for s_ in shown], *[Create(s_[3]) for s_ in shown],
                      *[Create(s_[4]) for s_ in shown], run_time=1.8)
            t.wait_until("In this run")
            self.play(FadeIn(shown[0][5]), run_time=0.8)
            t.wait_until("The residual chart stays")
            self.play(FadeIn(shown[1][5]), run_time=0.8)
            t.wait_until("Over 6000")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(VGroup(*tab.cells[1])),
                      FadeIn(note), run_time=1.0)
            t.wait_until("The residual chart takes")
            self.play(FadeIn(VGroup(*tab.cells[2])), FadeIn(VGroup(*tab.cells[3])), run_time=1.0)

    def choose_chart(self):
        self.slide("choose-chart", "Which chart for which fear", book_section="s-why-independence-fails-and-what-it-costs")
        tab = kit.table(
            [["a one-off spike", "chart the residuals"],
             ["a sustained shift in the level", "chart the data; limits from the overall sd of in-control data"],
             ["a small shift to catch early", "a CUSUM, run on the residuals if the data are dependent"]],
            header=["what you fear", "what to chart"], align=["l", "l"], size=th.SIZE_SMALL)
        sim = kit.prose(rf"Shift of $1\sigma$, mean points to signal: CUSUM on residuals {CUSUM_ONE['res']:.0f}, "
                        rf"residual chart {CUSUM_ONE['shew']:.0f}. A CUSUM on the raw readings gives a false alarm "
                        rf"every {CUSUM_NULL['raw']:.0f} points.", size=th.SIZE_SMALL, color=th.INK_2, width=10.5)
        rule = kit.prose(r"Before any of these, plot the correlogram of in-control data. A lag-1 value far from "
                         r"zero rules out the standard chart.", size=th.SIZE_SMALL, color=th.INK_3, width=10.5)
        col = VGroup(tab, sim, rule).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "So which chart do you use? "
            "It depends on what you fear. "
            "For one-off spikes, chart the residuals, which react at once and keep their false alarm rate. "
            "For a sustained shift in the level, a chart of the data itself reacts sooner. "
            "Set its limits from the overall standard deviation of a long stretch of in-control data, never from "
            "moving ranges. "
            "For small shifts that you must catch early, use a CUSUM, run on the residuals if the data are "
            "dependent, as the postgraduate lecture describes. "
            "A simulation with a shift of one standard deviation shows why. "
            f"The CUSUM on the residuals signals after {CUSUM_ONE['res']:.0f} points on average, against "
            f"{CUSUM_ONE['shew']:.0f} for the residual chart. "
            f"A CUSUM on the raw readings is quicker, but it raises a false alarm every {CUSUM_NULL['raw']:.0f} "
            "points, which makes it useless. "
            "Whichever you pick, start by plotting the correlogram of the in-control data. "
            "If the lag 1 value is far from zero, the standard chart does not apply."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.8)
            t.wait_until("For one-off spikes")
            self.play(FadeIn(VGroup(*tab.cells[1])), run_time=0.8)
            t.wait_until("For a sustained")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.8)
            t.wait_until("For small shifts")
            self.play(FadeIn(VGroup(*tab.cells[3])), run_time=0.8)
            t.wait_until("A simulation with")
            self.play(FadeIn(sim), run_time=0.8)
            t.wait_until("Whichever you pick")
            self.play(FadeIn(rule), run_time=0.8)

    # Putting it together ------------------------------------------------------------------

    def workflow(self):
        self.slide("workflow", "A workflow for a monthly series",
                   book_section="s-assumptions-and-when-they-fail")
        rows = [
            [r"1. Plot; take logs if the swing grows",
             rf"${RANGE_RAW[0]:.0f}\to{RANGE_RAW[1]:.0f}$ raw, ${RANGE_LOG[0]:.2f}\to{RANGE_LOG[1]:.2f}$ in logs"],
            [r"2. Seasonal difference", rf"sd ${SD_LY:.2f}\to{SD_D12:.3f}$"],
            [r"3. Difference again if the ACF still decays", rf"lag 1: ${D12_ACF[1]:.2f}\to-{abs(DD_ACF[1]):.2f}$"],
            [r"4. Read what is left", rf"spikes at lags 1 and 12: $-{abs(DD_ACF[1]):.2f}$, $-{abs(DD_ACF[12]):.2f}$"],
            [r"5. Rolling origin against seasonal naive", rf"benchmark MAE ${ROLL_S_MEAN:.1f}$ over 12 months"],
        ]
        tab = kit.table(rows, header=["step", "this series"], align=["l", "l"], size=th.SIZE_LABEL + 2, row_gap=0.3)
        self.place(tab)
        with self.narrate(
            "Here is the workflow, on the monthly series. "
            "Step one, plot, and take logs when the seasonal swing grows with the level. "
            f"The swing goes from {RANGE_RAW[0]:.0f} to {RANGE_RAW[1]:.0f} raw, and from {RANGE_LOG[0]:.2f} to "
            f"{RANGE_LOG[1]:.2f} in logs. "
            "Step two, take the seasonal difference. "
            f"The standard deviation falls from {SD_LY:.2f} to {SD_D12:.3f}. "
            "Step three, if the correlogram still decays, difference again. "
            f"Lag 1 moves from {D12_ACF[1]:.2f} to −{abs(DD_ACF[1]):.2f}. "
            "Step four, read what is left. "
            "Negative spikes at lags 1 and 12 tell you which moving-average terms to fit. "
            "Step five, judge the fitted model by rolling origin against the seasonal naive forecast. "
            f"Its average error over 12 months is {ROLL_S_MEAN:.1f}. "
            "If the model cannot beat that, keep the benchmark."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.8)
            for i, frag in enumerate(["Step one", "Step two", "Step three", "Step four", "Step five"], start=1):
                t.wait_until(frag)
                self.play(FadeIn(VGroup(*tab.cells[i])), run_time=0.9)

    def checklist(self):
        self.slide("checklist", "Six checks before you trust a series result",
                   book_section="s-assumptions-and-when-they-fail")
        rows = kit.bullets(
            [
                r"Plot the series: look for a trend, a season, and a swing that grows.",
                r"A slow correlogram says difference; a lag-1 value near $-0.5$ says you did too much.",
                r"Read the ACF and PACF together, and test the residuals with Ljung-Box.",
                r"Forecast from the past only, and compare with a seasonal naive benchmark.",
                r"Let the interval widen as the model says: a unit root never levels off.",
                r"For a mean or a control chart, correct for dependence first.",
            ],
            size=th.SIZE_SMALL, width=12.0, marker_color=self.color, buff=0.3)
        self.place(rows)
        with self.narrate(
            "Here is a checklist you can carry away. "
            "Plot the series first, and look for a trend, a season, and a swing that grows. "
            "A slow correlogram says difference. "
            "A lag 1 value near minus one half says you differenced too much. "
            "Read the ACF and the PACF together, and test the residuals with Ljung-Box. "
            "Forecast from the past only, and compare with a seasonal naive benchmark. "
            "Let the interval widen the way the model says, because a unit root never levels off. "
            "And for the mean of a dependent series, or for a control chart, correct for the dependence before "
            "you trust the answer."
        ) as t:
            for row, frag in zip(rows, ["Plot the series first", "A slow correlogram", "Read the ACF", "Forecast from",
                                        "Let the interval", "And for the mean"]):
                t.wait_until(frag)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.6)
