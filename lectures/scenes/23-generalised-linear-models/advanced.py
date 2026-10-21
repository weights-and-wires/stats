"""Chapter 23, advanced undergraduate tier: reading, fitting, and checking a GLM.

A longer lecture that follows the undergraduate pages and their deep file.
It teaches what neither the undergraduate lecture (the three pieces, the
logistic and Poisson scores, the offset, the canonical link, IRLS, deviance
and quasi-likelihood, separation) nor the postgraduate lecture (the
dispersion family, concavity, Fisher scoring, the three tests, Firth,
estimating equations) covers: where the logit link comes from, fitting any
link by IRLS in code, case-control sampling, a Poisson rate analysis from
data to a corrected test, the Hauck-Donner failure of the Wald test, and
checking the fit of a binary model.

Numbers (checked with numpy and scipy; all printed by the module-level code):

- Seed germination, temperatures 12, 14, ..., 30 C, outcomes 0 0 1 0 0 1 1 1 1 1
  (6 germinate), x centred at 21: beta-hat = (0.893, 0.4339), SE (1.058,
  0.259); odds ratio per degree e^0.4339 = 1.543; sum of fitted p = 6.000
  = sum y; sum of T p-hat = 146 = sum of T y.
- Latent logistic noise: P(Y = 1) = F(1) = 0.731 at eta = 1. Logistic sd
  pi/sqrt(3) = 1.814, density at 0 = 0.25; normal density at 0 = 0.399;
  ratio 1.596. max |expit(e) - Phi(e/1.6)| = 0.0173 over all e. Lower tail at
  eta = -4: 0.0180 (logistic) against 0.0062 (normal scaled by 1.6).
- Eight points x = 1..8, y = 0 0 1 0 1 0 1 1: logit (-2.673, 0.594), SE slope
  0.432; probit (-1.682, 0.374), SE slope 0.244; ratio of slopes 1.589 (and of
  intercepts 1.589).
- Two normal classes, means 0 and 2, sd 1, equal priors: log-odds = -2 + 2x.
  Unequal: N(0, 1) against N(1, 2^2): log-odds = 0.375 x^2 + 0.25 x - 0.818.
  Simulation (seed 2301, n = 2000): linear logistic log-likelihood -1302.6,
  with x^2 -1116.2; likelihood ratio 372.8.
- IRLS on the eight points, from zero: logit settles to four decimals at
  step 4, probit at step 5. Probit Newton against Fisher scoring, error in the
  largest coefficient: Newton 1.68, 0.339, 0.0238, 1.3e-4, 4.1e-9; scoring
  1.68, 0.339, 0.0552, 0.00547, 4.7e-4, 3.9e-5. At the probit MLE the slope SE
  is 0.255 (observed information) against 0.244 (expected).
- Linear model through IRLS (seed 2302, n = 30): one step gives (1.643,
  0.525), the least-squares fit; further steps change nothing.
- Case-control (seed 2303): population 400,000, beta = (-6.0, 0.9); 1,478 cases
  (0.37%). Full-population slope 0.908. A random 1,000 holds 2 cases. A
  500-and-500 case-control sample gives slope 0.939 (SE 0.078) and intercept
  -0.405; the predicted intercept is -6.0 + ln(s1/s0) = -6.0 + 5.60 = -0.40.
  Risk against odds: OR 2 with baseline 0.01 gives RR 1.98; baseline 0.30
  gives RR 1.54. Probit population (0.5 slope), 2,000 and 2,000 sample (seed
  2305): probit slope 0.75.
- Junctions: rates 4.143 (58 accidents in 14.0 million vehicles) and 1.784
  (33 in 18.5); rate ratio 0.4306, beta1 = -0.8426, SE 0.218, z = -3.86, 95%
  interval 0.28 to 0.66. Deviance 14.52 on 8, null 30.20 on 9, difference
  15.69, p = 7.5e-5. Pearson 14.52, dispersion 1.81, 8 of 10 Pearson residuals
  beyond 1 in size. Quasi SE 0.294, z = -2.87, interval 0.24 to 0.77, F = 8.64
  on 1 and 8 df, p = 0.019.
- Hauck-Donner, 50 per group, group 0 at 25: k = 30, 40, 44, 47, 48, 49 give
  z = 1.00, 3.06, 3.84, 4.17, 4.10, 3.71; z^2 = 1.01, 9.37, 14.74, 17.42,
  16.81, 13.76; likelihood ratio 1.01, 10.13, 17.81, 26.58, 30.54, 35.49.
  Wald z^2 peaks at k = 47.
- Grouped binomial (seed 2310; 6 doses of 50): observed 6, 5, 20, 28, 43, 44;
  fitted 3.87, 8.96, 18.13, 29.85, 39.71, 45.48; D = 6.08 on 4 df, p = 0.19.
- Binary deviance, n = 600 (seeds 2307 and 2308): model right D = 682.2,
  model wrong D = 745.0, df 598; D recomputed from fitted p only matches to
  all digits. Adding x^2: likelihood ratio 0.07 (right), 216.5 (wrong).
"""

from manim import *
from scipy import optimize, stats
from scipy.special import expit

import kit
from kit import theme as th

# Model helpers ---------------------------------------------------------------


def irls(X, y, mean, dmean, var, steps=25):
    """Fits a GLM by IRLS for any link; the same function the lecture shows."""
    beta = np.zeros(X.shape[1])
    for _ in range(steps):
        eta = X @ beta
        mu, d = mean(eta), dmean(eta)
        w = d**2 / var(mu)
        z = eta + (y - mu) / d
        A = X.T @ (w[:, None] * X)
        beta = np.linalg.solve(A, X.T @ (w * z))
    return beta, np.sqrt(np.diag(np.linalg.inv(A)))


def irls_path(X, y, mean, dmean, var, steps=12, offset=0.0):
    """The iterates of IRLS, starting at zero."""
    beta = np.zeros(X.shape[1])
    path = [beta.copy()]
    for _ in range(steps):
        eta = X @ beta + offset
        mu, d = mean(eta), dmean(eta)
        w = d**2 / var(mu)
        z = eta - offset + (y - mu) / d
        beta = np.linalg.solve(X.T @ (w[:, None] * X), X.T @ (w * z))
        path.append(beta.copy())
    return np.array(path)


LOGIT = (expit, lambda e: expit(e) * (1 - expit(e)), lambda m: m * (1 - m))
PROBIT = (stats.norm.cdf, stats.norm.pdf, lambda m: m * (1 - m))
IDENT = (lambda e: e, lambda e: np.ones_like(e), lambda m: np.ones_like(m))


def bern_ll(X, y, b):
    e = X @ b
    return float(np.sum(y * e - np.logaddexp(0, e)))


def probit_ll(X, y, b):
    e = X @ b
    return float(np.sum(y * stats.norm.logcdf(e) + (1 - y) * stats.norm.logsf(e)))


# Foundations: seed germination ------------------------------------------------

TEMP = np.arange(12, 31, 2.0)
GERM = np.array([0, 0, 1, 0, 0, 1, 1, 1, 1, 1.0])
XG = np.column_stack([np.ones(10), TEMP - 21])
BG, SEG = irls(XG, GERM, *LOGIT)
PG = expit(XG @ BG)
ODDS_DEG = float(np.exp(BG[1]))
SUM_X_Y = float((TEMP * GERM).sum())
SUM_X_P = float((TEMP * PG).sum())

# Theme 1: where the logit comes from ------------------------------------------

X8 = np.column_stack([np.ones(8), np.arange(1, 9.0)])
Y8 = np.array([0, 0, 1, 0, 1, 0, 1, 1.0])
BL8, SL8 = irls(X8, Y8, *LOGIT)
BP8, SP8 = irls(X8, Y8, *PROBIT)
SLOPE_RATIO = float(BL8[1] / BP8[1])
DENS0_LOGISTIC = float(stats.logistic.pdf(0))
DENS0_NORMAL = float(stats.norm.pdf(0))
SD_LOGISTIC = float(np.pi / np.sqrt(3))
SCALE_16 = DENS0_NORMAL / DENS0_LOGISTIC
GAP_MAX = float(np.max(np.abs(expit(np.linspace(-8, 8, 2001)) - stats.norm.cdf(np.linspace(-8, 8, 2001) / 1.6))))
TAIL_LOGISTIC = float(expit(-4))
TAIL_NORMAL = float(stats.norm.cdf(-4 / 1.6))

# Two classes with unequal spread: N(0, 1) against N(1, 2^2).
UQ2 = -1 / (2 * 2**2) + 1 / (2 * 1**2)
UQ1 = 1 / 2**2
UQ0 = -1 / (2 * 2**2) - np.log(2)


def _unequal_sim():
    r = kit.rng(2301)
    n = 2000
    y = r.integers(0, 2, n)
    x = np.where(y == 1, r.normal(1, 2, n), r.normal(0, 1, n))
    yf = y.astype(float)
    xl = np.column_stack([np.ones(n), x])
    xq = np.column_stack([np.ones(n), x, x**2])
    bl, _ = irls(xl, yf, *LOGIT)
    bq, _ = irls(xq, yf, *LOGIT)
    return bern_ll(xl, yf, bl), bern_ll(xq, yf, bq), bq


LL_LIN, LL_QUAD, B_QUAD = _unequal_sim()
LR_QUAD = 2 * (LL_QUAD - LL_LIN)

# Theme 2: fitting any link ----------------------------------------------------

PATH_LOGIT = irls_path(X8, Y8, *LOGIT, steps=8)
PATH_PROBIT = irls_path(X8, Y8, *PROBIT, steps=8)
LL_LOGIT = [bern_ll(X8, Y8, b) for b in PATH_LOGIT]
LL_PROBIT = [probit_ll(X8, Y8, b) for b in PATH_PROBIT]


def _settle(path):
    final = path[-1].round(4)
    for k, b in enumerate(path):
        if np.all(b.round(4) == final):
            return k
    return len(path) - 1


SETTLE_LOGIT = _settle(PATH_LOGIT)
SETTLE_PROBIT = _settle(PATH_PROBIT)


def _probit_newton(steps=8):
    def grad_hess(b):
        e = X8 @ b
        P, f = stats.norm.cdf(e), stats.norm.pdf(e)
        g = Y8 * f / P - (1 - Y8) * f / (1 - P)
        h = Y8 * (-e * f / P - f**2 / P**2) - (1 - Y8) * (-e * f / (1 - P) + f**2 / (1 - P) ** 2)
        return X8.T @ g, X8.T @ (h[:, None] * X8)

    b = np.zeros(2)
    out = [b.copy()]
    for _ in range(steps):
        u, h = grad_hess(b)
        b = b - np.linalg.solve(h, u)
        out.append(b.copy())
    _, h = grad_hess(b)
    return np.array(out), np.sqrt(np.diag(np.linalg.inv(-h)))


PATH_NEWTON, SE_OBS = _probit_newton()
PATH_FISHER = irls_path(X8, Y8, *PROBIT, steps=30)
FINAL = PATH_NEWTON[-1]
ERR_NEWTON = [float(np.max(np.abs(b - FINAL))) for b in PATH_NEWTON]
ERR_FISHER = [float(np.max(np.abs(b - FINAL))) for b in PATH_FISHER]
SE_EXP = SP8


def _linear_demo():
    r = kit.rng(2302)
    n = 30
    x = r.uniform(0, 10, n)
    y = 2 + 0.5 * x + r.normal(0, 1, n)
    X = np.column_stack([np.ones(n), x])
    return x, y, irls_path(X, y, *IDENT, steps=3)


LIN_X, LIN_Y, LIN_PATH = _linear_demo()

# Theme 3: case-control --------------------------------------------------------


def _case_control():
    r = kit.rng(2303)
    n = 400_000
    b0, b1 = -6.0, 0.9
    x = r.normal(0, 1, n)
    y = (r.random(n) < expit(b0 + b1 * x)).astype(float)

    def fit(xs, ys):
        return irls(np.column_stack([np.ones(len(xs)), xs]), ys, *LOGIT)

    full = fit(x, y)
    idx = r.choice(n, 1000, replace=False)
    cohort = fit(x[idx], y[idx])
    cases, ctrl = np.flatnonzero(y == 1), np.flatnonzero(y == 0)
    sel = np.concatenate([r.choice(cases, 500, replace=False), r.choice(ctrl, 500, replace=False)])
    cc = fit(x[sel], y[sel])
    shift = float(np.log((500 / len(cases)) / (500 / len(ctrl))))
    return dict(full=full, cohort=cohort, cc=cc, n_cases=len(cases), n_ctrl=len(ctrl), cohort_cases=int(y[idx].sum()),
                shift=shift, s1=500 / len(cases), s0=500 / len(ctrl))


CC = _case_control()
N_POP = 400_000
PREV = CC["n_cases"] / N_POP


def _probit_cc():
    r = kit.rng(2305)
    n = 400_000
    x = r.normal(0, 1, n)
    y = (r.random(n) < stats.norm.cdf(-2.6 + 0.5 * x)).astype(float)
    cs, ct = np.flatnonzero(y == 1), np.flatnonzero(y == 0)
    sel = np.concatenate([r.choice(cs, 2000, replace=False), r.choice(ct, 2000, replace=False)])
    return irls(np.column_stack([np.ones(len(sel)), x[sel]]), y[sel], *PROBIT, steps=60)[0]


PROBIT_CC = _probit_cc()


def _risk(p0, odds_ratio):
    o1 = odds_ratio * p0 / (1 - p0)
    p1 = o1 / (1 + o1)
    return p1, p1 / p0


RISK_RARE = _risk(0.01, 2)
RISK_COMMON = _risk(0.30, 2)

# Theme 4: junctions ------------------------------------------------------------

VOL = np.array([2.1, 3.4, 1.8, 4.0, 2.7, 3.0, 4.4, 2.2, 3.8, 5.1])
SIG = np.array([0.0] * 5 + [1.0] * 5)
ACC = np.array([7, 18, 4, 22, 7, 9, 5, 2, 11, 6.0])
XJ = np.column_stack([np.ones(10), SIG])
_EXP = (np.exp, np.exp, lambda m: m)


def _junctions():
    beta = np.zeros(2)
    off = np.log(VOL)
    for _ in range(30):
        eta = XJ @ beta + off
        mu = np.exp(eta)
        z = eta - off + (ACC - mu) / mu
        beta = np.linalg.solve(XJ.T @ (mu[:, None] * XJ), XJ.T @ (mu * z))
    mu = np.exp(XJ @ beta + off)
    se = np.sqrt(np.diag(np.linalg.inv(XJ.T @ (mu[:, None] * XJ))))
    return beta, se, mu


BJ, SEJ, MUJ = _junctions()


def poisson_dev(y, m):
    return float(2 * np.sum(np.where(y > 0, y * np.log(np.where(y > 0, y, 1) / m), 0) - (y - m)))


DEV = poisson_dev(ACC, MUJ)
MU0 = ACC.sum() / VOL.sum() * VOL
DEV0 = poisson_dev(ACC, MU0)
LRJ = DEV0 - DEV
P_LR = float(stats.chi2.sf(LRJ, 1))
PEARSON = float(np.sum((ACC - MUJ) ** 2 / MUJ))
PHI = PEARSON / 8
RES = (ACC - MUJ) / np.sqrt(MUJ)
N_BIG = int(np.sum(np.abs(RES) > 1))
SE_Q = float(SEJ[1] * np.sqrt(PHI))
RR = float(np.exp(BJ[1]))
CI_P = np.exp(BJ[1] + np.array([-1, 1]) * stats.norm.ppf(0.975) * SEJ[1])
CI_Q = np.exp(BJ[1] + np.array([-1, 1]) * stats.norm.ppf(0.975) * SE_Q)
F_STAT = LRJ / PHI
P_F = float(stats.f.sf(F_STAT, 1, 8))
RATE0 = ACC[:5].sum() / VOL[:5].sum()
RATE1 = ACC[5:].sum() / VOL[5:].sum()

# Theme 5: Hauck and Donner -----------------------------------------------------


def hd_beta(k):
    return float(np.log(k / (50 - k)))


def hd_se(k):
    return float(np.sqrt(1 / 25 + 1 / 25 + 1 / k + 1 / (50 - k)))


def hd_z2(k):
    return (hd_beta(k) / hd_se(k)) ** 2


def hd_lr(k):
    def ll(y, n, p):
        return y * np.log(p) + (n - y) * np.log(1 - p)

    pp = (25 + k) / 100
    return float(2 * (ll(25, 50, 0.5) + ll(k, 50, k / 50) - ll(25, 50, pp) - ll(k, 50, pp)))


HD_KS = [30, 40, 44, 47, 48, 49]
HD_PEAK = int(max(range(26, 50), key=hd_z2))


def hd_profile(b1, k=49):
    """Profile log-likelihood of the log odds ratio, group 0 at 25 of 50."""
    def neg(b0):
        p0, p1 = expit(b0), expit(b0 + b1)
        return -(25 * np.log(p0) + 25 * np.log(1 - p0) + k * np.log(p1) + (50 - k) * np.log(1 - p1))

    return -optimize.minimize_scalar(neg, bounds=(-12, 12), method="bounded").fun


HD_MAX = hd_profile(hd_beta(49))

# Theme 6: checking the fit -------------------------------------------------------

DOSE = np.arange(1, 7.0)


def _grouped():
    r = kit.rng(2310)
    y = r.binomial(50, expit(-3.2 + 0.9 * DOSE)).astype(float)
    X = np.column_stack([np.ones(6), DOSE])
    b = np.zeros(2)
    for _ in range(30):
        e = X @ b
        p = expit(e)
        w = 50 * p * (1 - p)
        z = e + (y / 50 - p) / (p * (1 - p))
        b = np.linalg.solve(X.T @ (w[:, None] * X), X.T @ (w * z))
    mu = 50 * expit(X @ b)
    d = float(2 * np.sum(y * np.log(y / mu) + (50 - y) * np.log((50 - y) / (50 - mu))))
    return y, mu, d


GY, GMU, GDEV = _grouped()
GP = float(stats.chi2.sf(GDEV, 4))


def _binary_fit(seed, quad):
    n = 600
    r = kit.rng(seed)
    x = r.normal(0, 1, n)
    eta = -0.5 + 1.0 * x + (1.2 * (x**2 - 1) if quad else 0.0)
    y = (r.random(n) < expit(eta)).astype(float)
    X = np.column_stack([np.ones(n), x])
    b, _ = irls(X, y, *LOGIT)
    p = expit(X @ b)
    dev = float(-2 * np.sum(y * np.log(p) + (1 - y) * np.log(1 - p)))
    dev_p = float(-2 * np.sum(p * np.log(p / (1 - p)) + np.log(1 - p)))
    Xq = np.column_stack([np.ones(n), x, x**2])
    bq, _ = irls(Xq, y, *LOGIT)
    lr = 2 * (bern_ll(Xq, y, bq) - bern_ll(X, y, b))
    order = np.argsort(p)
    groups = np.array_split(order, 10)
    cal = [(float(p[g].mean()), float(y[g].mean())) for g in groups]
    return dict(dev=dev, dev_p=dev_p, lr=float(lr), cal=cal)


BIN_OK = _binary_fit(2307, False)
BIN_BAD = _binary_fit(2308, True)

# Plot helpers ---------------------------------------------------------------


def _num(v: float, decimals: int) -> str:
    return f"{v:.{decimals}f}" if decimals else f"{int(round(v))}"


def lax(x_range, lo, hi, step, width, height, x_numbers=None, x_label=None, y_ticks=(), decimals=0,
        y_decimals=0, y_label=None):
    """Axes for curves that can be negative (as in the chapter 14 advanced lecture).

    The y range is shifted to 0 .. hi - lo so the baseline sits at the bottom;
    plot with `lplot` and place with `at`.
    """
    ax = kit.axes(x_range, [0, hi - lo, step], width=width, height=height, x_numbers=x_numbers,
                  x_label=x_label, decimals=decimals)
    ax.y0 = lo
    if x_range[0] < 0 < x_range[1]:
        ax.y_axis.set_opacity(0)
        edge = VGroup(Line(ax.c2p(x_range[0], 0), ax.c2p(x_range[0], hi - lo), color=th.INK_3,
                           stroke_width=th.STROKE_AXIS))
        for v in y_ticks:
            p = ax.c2p(x_range[0], v - lo)
            edge.add(Line(p + LEFT * 0.06, p + RIGHT * 0.06, color=th.INK_3, stroke_width=th.STROKE_AXIS))
        ax.add(edge)
    for v in y_ticks:
        lab = kit.math_label(_num(v, y_decimals), size=th.SIZE_LABEL - 2, color=th.INK_3)
        lab.next_to(ax.c2p(x_range[0], v - lo), LEFT, buff=0.14)
        ax.add(lab)
    if y_label:
        yl = kit.math_label(y_label, size=th.SIZE_LABEL, color=th.INK_3)
        yl.next_to(ax.c2p(x_range[0], hi - lo), UP, buff=0.15)
        ax.add(yl)
    return ax


def at(ax, x: float, y: float):
    return ax.c2p(x, y - ax.y0)


def lplot(ax, f, x_range, color, stroke=th.STROKE_CURVE, samples=400):
    """Plots `f` on `lax` axes, clipped to the vertical range."""
    lo, hi = x_range
    top = ax.y_range[1]

    def g(v):
        return float(np.clip(f(v) - ax.y0, 0, top))

    return ax.plot(g, x_range=[lo, hi, (hi - lo) / samples], color=color, stroke_width=stroke)


def ci_bar(ax, lo, hi, mid, y, color, stroke=6):
    """A horizontal interval with a dot, on axes whose y range is 0 to 1."""
    bar = Line(ax.c2p(lo, y), ax.c2p(hi, y), color=color, stroke_width=stroke)
    caps = VGroup(*[Line(ax.c2p(v, y) + DOWN * 0.12, ax.c2p(v, y) + UP * 0.12, color=color, stroke_width=3)
                    for v in (lo, hi)])
    dot = Dot(ax.c2p(mid, y), radius=0.09, color=color)
    return VGroup(bar, caps, dot)


def code_block(lines, size=th.SIZE_LABEL - 3):
    unit = kit.label("x" * 4, size=size, font=th.MONO).width / 4
    rows = VGroup(*[kit.label(s.strip() if s.strip() else " ", size=size, color=th.INK_2, font=th.MONO) for s in lines])
    rows.arrange(DOWN, buff=0.13, aligned_edge=LEFT)
    for row, s in zip(rows, lines):
        row.shift(RIGHT * unit * (len(s) - len(s.lstrip())))
    panel = RoundedRectangle(width=rows.width + 0.6, height=rows.height + 0.5, corner_radius=0.1,
                             fill_color=th.SUNK, fill_opacity=1, stroke_color=th.RULE, stroke_width=1.5)
    rows.move_to(panel)
    return VGroup(panel, rows)


def sci(v: float) -> str:
    """TeX for a small number such as 3.7e-04."""
    m, e = f"{abs(v):.1e}".split("e")
    sign = "-" if v < 0 else ""
    return rf"${sign}{m}\times 10^{{{int(e)}}}$"


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "Generalised linear models, in practice. "
                "What do you do when the response is a count, or a yes or no?"
            )
        )
        self.recap()
        self.model_in_three()
        self.fit_matches_totals()
        self.plan()
        # Where the logit comes from.
        self.hidden_threshold()
        self.two_noises()
        self.curves_agree()
        self.fit_both()
        self.two_normals()
        self.unequal_spread()
        self.prob_scale()
        # Fitting any link.
        self.general_score()
        self.weights_working()
        self.code_slide()
        self.linear_check()
        self.iterates()
        self.newton_vs_scoring()
        # Case-control.
        self.rare()
        self.sample_on_outcome()
        self.algebra()
        self.cc_simulation()
        self.absolute_risk()
        self.probit_breaks()
        # Junctions.
        self.junction_data()
        self.junction_rates()
        self.by_hand()
        self.wald_rate()
        self.deviance_test()
        self.dispersion()
        self.quasi()
        self.meaning()
        # Wald against likelihood ratio.
        self.table_fit()
        self.hd_setup()
        self.hd_table()
        self.hd_curves()
        self.hd_flat()
        self.hd_ratio()
        self.hd_advice()
        # Checking the fit.
        self.grouped_fit()
        self.binary_deviance()
        self.two_datasets()
        self.calibration()
        self.nested_still_works()
        self.checklist()
        self.closing_slide(
            [
                r"The logit is a hidden-threshold model with logistic noise.",
                r"IRLS fits any link; Newton and scoring differ off the canonical one.",
                r"Case-control data keep slopes, lose the intercept.",
                r"Check dispersion before quoting a Poisson p-value.",
                r"Wald can fall as the effect grows; check fit by calibration.",
            ],
            narration=(
                "Here is what to keep. "
                "The logit link is what you get from a hidden threshold crossed by logistic noise, and the "
                "probit is the same idea with normal noise. "
                "Iteratively reweighted least squares fits any link, and off the canonical link, Fisher scoring "
                "and Newton's method are different algorithms. "
                "Case-control data keep the slopes of a logistic model and lose the absolute risk. "
                "Before you quote a Poisson p-value, check the dispersion. "
                "A Wald statistic can fall as an effect grows, so for a large coefficient prefer the likelihood "
                "ratio. "
                "And for a yes-or-no model, check the fit by calibration, because the deviance cannot do it. "
                "The next chapter asks what happens when observations arrive in groups that share something "
                "unmeasured."
            ),
            stepping_up=(
                r"The postgraduate lecture proves why the score is concave and the three tests agree, and where "
                r"separation, Firth's penalty, and estimating equations take over."
            ),
            book_section="s-stepping-up",
        )

    # Helpers -----------------------------------------------------------------

    def steps(self, t, plan):
        """Plays `(fragment, animations, run_time)` triples in order inside a narration block."""
        for frag, anims, rt in plan:
            if frag:
                t.wait_until(frag)
            if anims:
                self.play(*anims, run_time=rt)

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
                  r"The three pieces of a GLM; the logistic and Poisson scores; the offset; the canonical link; "
                  r"fitting by iteratively reweighted least squares; deviance; separation.")
        pg = card("Postgraduate lecture", th.tier_color("postgrad"),
                  r"The exponential dispersion family; concavity; Fisher scoring; the Wald, score, and "
                  r"likelihood ratio tests; Firth's correction; quasi-likelihood.")
        me = card("Covered here", self.color,
                  r"Where the logit comes from; fitting any link in code; case-control data; a Poisson "
                  r"analysis from data to test; when Wald fails; checking a binary fit. "
                  r"If the basics are unfamiliar, watch the undergraduate slides on the three pieces, the canonical "
                  r"link, and IRLS first.", filled=True)
        tallest = max(c[1].height for c in (ug, pg, me)) + 0.6
        for c in (ug, pg, me):
            c[0].stretch_to_fit_height(tallest)
            c[1].align_to(c[0], UP).shift(DOWN * 0.3)
        row = VGroup(ug, pg, me).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        self.place(row)
        with self.narrate(
            "Here is where this lecture sits. "
            "The undergraduate lecture builds the model from three pieces, derives the logistic and Poisson "
            "scores, adds the offset, explains the canonical link, and fits by iteratively reweighted least "
            "squares. "
            "It ends with deviance, overdispersion, and the way the fit fails under separation. "
            "The postgraduate lecture covers the theory: the exponential dispersion family, concavity, Fisher "
            "scoring, the three tests, Firth's correction, and quasi-likelihood. "
            "This lecture covers what neither of those does. "
            "It goes into the practice around those ideas: where the logit link comes from, how to fit any link "
            "in code, what case-control data allow, a Poisson analysis from raw data to a corrected test, "
            "when the Wald test misleads, and how to check a binary fit. "
            "If the basics are unfamiliar, watch the undergraduate slides on the three pieces, the canonical "
            "link, and iteratively reweighted least squares first, then come back."
        ) as t:
            self.steps(t, [
                ("The undergraduate lecture builds", [FadeIn(ug, shift=UP * 0.1)], 0.8),
                ("The postgraduate lecture covers", [FadeIn(pg, shift=UP * 0.1)], 0.8),
                ("This lecture covers", [FadeIn(me, shift=UP * 0.1)], 0.8),
            ])

    def model_in_three(self):
        self.slide("model-in-three", "A model in three choices",
                   book_section="s-the-three-pieces-of-a-generalised-linear-model")
        ax = kit.axes([11, 31, 5], [0, 1.15, 0.5], width=6.3, height=3.6, x_numbers=[12, 16, 20, 24, 28],
                      y_numbers=[0, 1], x_label=r"\text{temperature } (^\circ\mathrm{C})")
        dots = kit.scatter(ax, TEMP, GERM, color=th.INK, radius=0.09, opacity=0.9)
        xs = np.linspace(11, 31, 200)
        curve = ax.plot(lambda v: float(expit(BG[0] + BG[1] * (v - 21))), x_range=[11, 31, 0.1], color=self.color,
                        stroke_width=th.STROKE_CURVE)
        side = VGroup(
            kit.prose(r"\textbf{Random part:} germinated or not, $Y_i \sim \text{Bernoulli}(p_i)$.",
                      size=th.SIZE_SMALL, width=5.2),
            kit.prose(r"\textbf{Linear predictor:} $\eta_i = \beta_0 + \beta_1(x_i - 21)$.", size=th.SIZE_SMALL,
                      width=5.2),
            kit.prose(r"\textbf{Link:} $\operatorname{logit}(p_i) = \eta_i$.", size=th.SIZE_SMALL, width=5.2),
            kit.prose(rf"Fit: $\hat\beta_1 = {BG[1]:.2f}$ per degree, so the odds grow by $\times {ODDS_DEG:.2f}$.",
                      size=th.SIZE_SMALL, color=th.INK_3, width=5.2),
        ).arrange(DOWN, buff=0.32, aligned_edge=LEFT)
        group = VGroup(VGroup(ax, dots, curve), side).arrange(RIGHT, buff=0.6)
        self.place(group)
        with self.narrate(
            "Here is a fresh example. "
            "A gardener tests ten trays of seeds, one at each even temperature from 12 to 30 degrees, and records "
            "whether each tray germinated. "
            "Six of the ten did. "
            "The model has three choices. "
            "A Bernoulli distribution for each yes or no, a straight line in temperature for the linear "
            "predictor, and the logit link joining them. "
            f"The fitted slope is {BG[1]:.2f} on the log-odds scale for each degree. "
            f"So each extra degree multiplies the odds of germination by {ODDS_DEG:.2f}."
        ) as t:
            self.steps(t, [
                (None, [Create(ax)], 0.8),
                ("A gardener", [LaggedStart(*[FadeIn(d, scale=0.5) for d in dots], lag_ratio=0.15)], 1.6),
                ("The model has", [FadeIn(side[0])], 0.6),
                ("A Bernoulli", [FadeIn(side[1]), FadeIn(side[2])], 0.8),
                ("The fitted slope", [Create(curve), FadeIn(side[3])], 1.6),
            ])

    def fit_matches_totals(self):
        self.slide("fit-matches-totals", "A fitted model matches the totals",
                   book_section="s-logistic-regression-the-likelihood-and-its-score")
        unit = 0.42
        obs = VGroup(*[Rectangle(width=0.9, height=unit, fill_color=self.color, fill_opacity=0.55,
                                 stroke_color=th.CANVAS, stroke_width=2) for _ in range(6)]).arrange(UP, buff=0)
        fit = VGroup()
        for i, p in enumerate(PG):
            fit.add(Rectangle(width=0.9, height=unit * p, fill_color=th.ORANGE if i % 2 else th.TEAL,
                              fill_opacity=0.45, stroke_color=th.CANVAS, stroke_width=1.5))
        fit.arrange(UP, buff=0)
        base = LEFT * 0
        obs.align_to(fit, DOWN)
        stacks = VGroup(obs, fit).arrange(RIGHT, buff=1.0, aligned_edge=DOWN)
        cap_o = kit.label("observed: 6", size=th.SIZE_LABEL, color=th.INK_3).next_to(obs, DOWN, buff=0.2)
        cap_f = kit.label(f"fitted: {PG.sum():.2f}", size=th.SIZE_LABEL, color=th.INK_3).next_to(fit, DOWN, buff=0.2)
        eqs = VGroup(
            kit.formula(r"\sum_i \hat p_i = \sum_i y_i", size=th.SIZE_MATH_SMALL),
            kit.formula(r"\sum_i x_i\,\hat p_i = \sum_i x_i\,y_i", size=th.SIZE_MATH_SMALL),
            kit.prose(rf"Here both sides of the first equal 6, and both sides of the second equal {SUM_X_Y:.0f}.",
                      size=th.SIZE_SMALL, color=th.INK_3, width=5.4),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(VGroup(stacks, cap_o, cap_f), eqs).arrange(RIGHT, buff=0.9)
        self.place(group)
        with self.narrate(
            "The score equation says something you can see. "
            "The six germinated trays are six whole units. "
            "The ten fitted probabilities, stacked together, reach exactly the same height. "
            "This is the score, X transpose times y minus p, set to zero. "
            "The intercept column gives the first equation: fitted totals equal observed totals. "
            f"The temperature column gives the second: the fitted sum of temperature times probability is {SUM_X_P:.0f}, "
            "the same as the observed sum. "
            "Any logistic fit with an intercept matches the total count of successes. "
            "Keep that fact in mind, because it explains two things later."
        ) as t:
            self.steps(t, [
                (None, [FadeIn(obs)], 0.8),
                ("The ten fitted", [FadeIn(fit), FadeIn(cap_o), FadeIn(cap_f)], 1.2),
                ("The intercept column", [FadeIn(eqs[0])], 0.8),
                ("The temperature column", [FadeIn(eqs[1]), FadeIn(eqs[2])], 1.0),
            ])

    def plan(self):
        self.slide("plan", "Six questions about a fitted model", book_section="s-what-you-already-know")
        rows = kit.bullets([
            r"Why the logit, and what is the probit?",
            r"How do you fit any link, in code?",
            r"What survives when cases are over-sampled?",
            r"How do you analyse counts from raw data to a corrected test?",
            r"When does a Wald test mislead?",
            r"How do you check a yes-or-no fit?",
        ], size=th.SIZE_BODY, width=11.5, marker_color=self.color)
        self.place(rows)
        with self.narrate(
            "Six questions organise the rest of the lecture. "
            "First, why the logit, and what is the probit? "
            "Second, how do you fit any link, in code? "
            "Third, what survives when you over-sample the cases? "
            "Fourth, how do you analyse counts from raw data to a corrected test? "
            "Fifth, when does a Wald test mislead? "
            "Sixth, how do you check the fit of a yes-or-no model?"
        ) as t:
            for row, frag in zip(rows, ["First, why", "Second, how", "Third, what", "Fourth, how", "Fifth, when",
                                        "Sixth, how"]):
                t.wait_until(frag)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.6)

    # Where the logit comes from ------------------------------------------------

    def hidden_threshold(self):
        self.slide("hidden-threshold", "The logit as a hidden threshold",
                   book_section="s-three-routes-to-the-logit")
        ax = kit.axes([-6, 6, 1], [0, 0.3, 0.1], width=6.4, height=3.4, show_y_axis=False,
                      x_numbers=[-4, -2, 0, 2, 4], x_label=r"\varepsilon")
        dens = kit.density(ax, lambda v: stats.logistic.pdf(v), color=self.color, fill_opacity=0.08)
        cut = kit.vline(ax, -1, 0.28, color=th.ORANGE)
        tailarea = kit.tail(ax, dens.curve, -1, 6, color=self.color, opacity=0.35)
        tag = kit.math_label(r"-\eta = -1", color=th.ORANGE).next_to(ax.c2p(-1, 0.29), UP, buff=0.05)
        area = kit.math_label(rf"P(Y=1) = F(1) = {expit(1):.2f}", color=self.color).move_to(ax.c2p(4.2, 0.25))
        side = VGroup(
            kit.formula(r"Y^\star = \eta + \varepsilon", size=th.SIZE_MATH_SMALL),
            kit.formula(r"Y = 1 \iff Y^\star > 0", size=th.SIZE_MATH_SMALL),
            kit.formula(r"P(Y=1) = F(\eta)", size=th.SIZE_MATH_SMALL),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(VGroup(ax, dens, cut, tailarea, tag, area), side).arrange(RIGHT, buff=0.7)
        self.place(group)
        with self.narrate(
            "Why the logit? There are three routes, and the first is a hidden threshold. "
            "Suppose each tray has an unseen germination strength, equal to the linear predictor plus random noise. "
            "You see a yes only when that strength crosses zero. "
            "The probability of a yes is the chance that the noise exceeds minus eta. "
            "If the noise is symmetric, with distribution function F, that chance is F of eta. "
            f"Take logistic noise and the picture shows it: with eta equal to 1, the shaded area is {expit(1):.2f}. "
            "And F of eta is exactly the logistic curve, so the logit link falls out."
        ) as t:
            self.steps(t, [
                (None, [Create(ax), FadeIn(dens)], 1.0),
                ("Suppose each tray", [Write(side[0])], 1.0),
                ("You see a yes", [Write(side[1])], 1.0),
                ("The probability of a yes", [Create(cut), FadeIn(tag)], 0.8),
                ("If the noise", [Write(side[2])], 1.0),
                ("Take logistic noise", [FadeIn(tailarea), FadeIn(area)], 1.0),
            ])

    def two_noises(self):
        self.slide("two-noises", "Logistic noise against normal noise",
                   book_section="s-three-routes-to-the-logit")
        ax = kit.axes([-5, 5, 1], [0, 0.45, 0.1], width=7.0, height=3.7, show_y_axis=False,
                      x_numbers=[-4, -2, 0, 2, 4], x_label=r"\varepsilon")
        lg = kit.density(ax, lambda v: stats.logistic.pdf(v), color=self.color, fill_opacity=0.1)
        nm = kit.density(ax, lambda v: stats.norm.pdf(v), color=th.ORANGE, fill_opacity=0.0)
        nm.curve.set_stroke(width=3)
        leg = kit.legend([(r"\text{logistic}", self.color), (r"\text{standard normal}", th.ORANGE)])
        leg.move_to(ax.c2p(3.3, 0.38))
        d_l = VGroup(DashedLine(ax.c2p(-5, DENS0_LOGISTIC), ax.c2p(0, DENS0_LOGISTIC), color=self.color,
                                stroke_width=th.STROKE_HAIRLINE),
                     kit.math_label(f"{DENS0_LOGISTIC:.2f}", color=self.color).next_to(
                         ax.c2p(-5, DENS0_LOGISTIC), LEFT, buff=0.15))
        d_n = VGroup(DashedLine(ax.c2p(-5, DENS0_NORMAL), ax.c2p(0, DENS0_NORMAL), color=th.ORANGE,
                                stroke_width=th.STROKE_HAIRLINE),
                     kit.math_label(f"{DENS0_NORMAL:.2f}", color=th.ORANGE).next_to(
                         ax.c2p(-5, DENS0_NORMAL), LEFT, buff=0.15))
        side = VGroup(
            kit.prose(rf"Standard deviation: logistic ${SD_LOGISTIC:.2f}$, normal $1$.", size=th.SIZE_SMALL,
                      width=4.6),
            kit.prose(rf"Density at zero: ${DENS0_LOGISTIC:.2f}$ against ${DENS0_NORMAL:.2f}$.", size=th.SIZE_SMALL,
                      width=4.6),
            kit.prose(r"Only the sign of $Y^\star$ is seen, so its scale is a convention.", size=th.SIZE_SMALL,
                      color=th.INK_3, width=4.6),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        group = VGroup(VGroup(ax, lg, nm, leg, d_l, d_n), side).arrange(RIGHT, buff=0.6)
        self.place(group)
        with self.narrate(
            "The second route changes the noise. "
            "Give the hidden strength standard normal noise instead, and the same argument gives a different "
            "link: the probability of a yes is the normal distribution function of eta. "
            "That model is called the probit. "
            f"The logistic curve has a standard deviation of {SD_LOGISTIC:.2f}. "
            "The standard normal has a standard deviation of 1. "
            f"At the centre, the logistic density is {DENS0_LOGISTIC:.2f} and the normal density is {DENS0_NORMAL:.2f}. "
            "You never see the noise itself, only the sign of the strength, so you could multiply the strength "
            "by any positive constant and nothing would change. "
            "That is why the scale of the noise has to be fixed by convention."
        ) as t:
            self.steps(t, [
                (None, [Create(ax), FadeIn(lg)], 1.0),
                ("Give the hidden", [Create(nm.curve), FadeIn(leg)], 1.2),
                ("The logistic curve has", [FadeIn(side[0])], 0.7),
                ("At the centre", [FadeIn(d_l), FadeIn(d_n), FadeIn(side[1])], 0.9),
                ("You never see", [FadeIn(side[2])], 0.7),
            ])

    def curves_agree(self):
        self.slide("curves-agree", "Rescale the probit and the curves agree",
                   book_section="s-three-routes-to-the-logit")
        ax = kit.axes([-6, 6, 1], [0, 1.1, 0.5], width=6.6, height=3.7, x_numbers=[-6, -3, 0, 3, 6],
                      x_label=r"\eta", y_numbers=[0, 1])
        lg = ax.plot(lambda v: float(expit(v)), x_range=[-6, 6, 0.05], color=self.color, stroke_width=th.STROKE_CURVE)
        pr = ax.plot(lambda v: float(stats.norm.cdf(v / 1.6)), x_range=[-6, 6, 0.05], color=th.ORANGE,
                     stroke_width=3)
        pr.set_stroke(opacity=0.9)
        leg = kit.legend([(r"\text{logistic } F(\eta)", self.color), (r"\Phi(\eta/1.6)", th.ORANGE)])
        leg.move_to(ax.c2p(-3.4, 0.82))
        side = VGroup(
            kit.prose(rf"Scaling by ${SCALE_16:.1f}$ matches the slopes at the centre.", size=th.SIZE_SMALL, width=5.0),
            kit.prose(rf"Largest gap between the curves: ${GAP_MAX:.3f}$.", size=th.SIZE_SMALL, width=5.0),
            kit.prose(rf"But at $\eta = -4$: logistic ${TAIL_LOGISTIC:.3f}$, normal ${TAIL_NORMAL:.4f}$.",
                      size=th.SIZE_SMALL, color=th.INK_3, width=5.0),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        group = VGroup(VGroup(ax, lg, pr, leg), side).arrange(RIGHT, buff=0.6)
        self.place(group)
        with self.narrate(
            "To compare the two models fairly, match them at the centre. "
            f"The ratio of the two densities at zero is {SCALE_16:.1f}. "
            "So the normal curve, with its argument divided by 1.6, has the same slope as the logistic at the middle. "
            f"With that rescaling the two curves never differ by more than {GAP_MAX:.2f}. "
            "In practice the fitted probabilities from the two models are almost the same. "
            "They separate only in the far tails. "
            f"At eta equal to minus 4, the logistic gives {TAIL_LOGISTIC:.3f}, while the normal gives {TAIL_NORMAL:.4f}. "
            "The logistic approaches zero and one more slowly."
        ) as t:
            self.steps(t, [
                (None, [Create(ax), Create(lg)], 1.2),
                ("So the normal curve", [Create(pr), FadeIn(leg), FadeIn(side[0])], 1.4),
                ("With that rescaling", [FadeIn(side[1])], 0.7),
                ("At eta equal", [FadeIn(side[2])], 0.7),
            ])

    def fit_both(self):
        self.slide("fit-both", "Fit both: the coefficients differ by 1.6",
                   book_section="s-three-routes-to-the-logit")
        ax = kit.axes([0, 9, 1], [0, 1.15, 0.5], width=5.6, height=3.5, x_numbers=[1, 3, 5, 7], y_numbers=[0, 1],
                      x_label="x")
        xs = np.arange(1, 9.0)
        dots = kit.scatter(ax, xs, Y8, color=th.INK, radius=0.09, opacity=0.9)
        cl = ax.plot(lambda v: float(expit(BL8[0] + BL8[1] * v)), x_range=[0.3, 8.7, 0.05], color=self.color,
                     stroke_width=th.STROKE_CURVE)
        cp = ax.plot(lambda v: float(stats.norm.cdf(BP8[0] + BP8[1] * v)), x_range=[0.3, 8.7, 0.05],
                     color=th.ORANGE, stroke_width=3)
        tab = kit.table([
            [r"logit", f"${BL8[0]:.3f}$", f"${BL8[1]:.3f}$", f"${SL8[1]:.3f}$"],
            [r"probit", f"${BP8[0]:.3f}$", f"${BP8[1]:.3f}$", f"${SP8[1]:.3f}$"],
            [r"ratio", f"${BL8[0] / BP8[0]:.2f}$", f"${SLOPE_RATIO:.2f}$", ""],
        ], header=["", r"$\hat\beta_0$", r"$\hat\beta_1$", r"SE$(\hat\beta_1)$"], align=["l", "r", "r", "r"],
            size=th.SIZE_SMALL, col_gap=0.45)
        group = VGroup(VGroup(ax, dots, cl, cp), tab).arrange(RIGHT, buff=0.7)
        self.place(group)
        with self.narrate(
            "Here is the check. "
            "Eight points, with x from 1 to 8 and the outcomes shown. "
            "Fit the logit and the probit by the same algorithm. "
            "The two fitted curves lie almost on top of each other. "
            f"The logit slope is {BL8[1]:.2f}, with a standard error of {SL8[1]:.2f}. "
            f"The probit slope is {BP8[1]:.2f}, with a standard error of {SP8[1]:.2f}. "
            f"The ratio of the slopes is {SLOPE_RATIO:.2f}, and so is the ratio of the intercepts, as the density ratio predicts. "
            "So a logit coefficient is a probit coefficient inflated by about 1.6, and neither is wrong. "
            "Choose the logit when you want odds ratios, and the probit when a normal hidden strength is natural."
        ) as t:
            self.steps(t, [
                (None, [Create(ax)], 0.6),
                ("Eight points", [LaggedStart(*[FadeIn(d, scale=0.5) for d in dots], lag_ratio=0.12)], 1.2),
                ("Fit the logit", [Create(cl), Create(cp)], 1.4),
                ("The logit slope", [FadeIn(VGroup(tab.rules, *tab.cells[0], *tab.cells[1]))], 1.0),
                ("The probit slope", [FadeIn(VGroup(*tab.cells[2]))], 0.8),
                ("The ratio of the slopes", [FadeIn(VGroup(*tab.cells[3]))], 0.8),
            ])

    def two_normals(self):
        self.slide("two-normals", "Two normal groups give a straight log-odds",
                   book_section="s-three-routes-to-the-logit")
        ax = kit.axes([-3, 5, 1], [0, 0.62, 0.1], width=6.3, height=3.6, show_y_axis=False,
                      x_numbers=[-2, 0, 2, 4], x_label="x")
        d0 = kit.density(ax, lambda v: stats.norm.pdf(v, 0, 1), color=th.INK_4, fill_opacity=0.12)
        d1 = kit.density(ax, lambda v: stats.norm.pdf(v, 2, 1), color=self.color, fill_opacity=0.12)
        leg = kit.legend([(r"Y = 0:\ N(0, 1)", th.INK_4), (r"Y = 1:\ N(2, 1)", self.color)])
        leg.move_to(ax.c2p(3.4, 0.55))
        side = VGroup(
            kit.formula(r"\ln\frac{P(Y=1\mid x)}{P(Y=0\mid x)} = \beta_0 + \beta_1 x", size=th.SIZE_MATH_SMALL),
            kit.formula(r"\beta_1 = \frac{\mu_1 - \mu_0}{\sigma^2} = 2", size=th.SIZE_MATH_SMALL),
            kit.formula(r"\beta_0 = \ln\frac{\pi}{1-\pi} - \frac{\mu_1^2 - \mu_0^2}{2\sigma^2} = -2",
                        size=th.SIZE_MATH_SMALL),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(VGroup(ax, d0, d1, leg), side).arrange(RIGHT, buff=0.6)
        self.place(group)
        with self.narrate(
            "The third route turns the problem round. "
            "Let x be the random part: group 0 is normal with mean 0, group 1 is normal with mean 2, and both have standard deviation 1. "
            "The groups are equally likely. "
            "Bayes' rule gives the log posterior odds of group 1 at each x. "
            "The squared terms in x cancel, because the two spreads are equal. "
            "What is left is exactly linear: a slope equal to the difference in means over the variance, which is 2. "
            "The intercept is minus 2. "
            "So the logistic model is not an arbitrary choice here. "
            "It is what two normal groups with a common spread produce."
        ) as t:
            self.steps(t, [
                (None, [Create(ax)], 0.6),
                ("Let x be", [FadeIn(d0), FadeIn(d1), FadeIn(leg)], 1.4),
                ("Bayes' rule", [Write(side[0])], 1.2),
                ("What is left", [Write(side[1])], 1.0),
                ("The intercept", [Write(side[2])], 1.0),
            ])

    def unequal_spread(self):
        self.slide("unequal-spread", "Unequal spreads need an x² term",
                   book_section="s-three-routes-to-the-logit")
        ax = kit.axes([-5, 6, 1], [0, 0.45, 0.1], width=5.6, height=3.0, show_y_axis=False,
                      x_numbers=[-4, 0, 4], x_label="x")
        d0 = kit.density(ax, lambda v: stats.norm.pdf(v, 0, 1), color=th.INK_4, fill_opacity=0.12)
        d1 = kit.density(ax, lambda v: stats.norm.pdf(v, 1, 2), color=self.color, fill_opacity=0.12)
        ax2 = lax([-5, 6, 1], -2, 15, 5, width=5.0, height=3.0, x_numbers=[-4, 0, 4], x_label="x",
                  y_ticks=[0, 5, 10], y_label=r"\text{log-odds}")
        par = lplot(ax2, lambda v: UQ2 * v**2 + UQ1 * v + UQ0, [-5, 6], self.color)
        zero = DashedLine(at(ax2, -5, 0), at(ax2, 6, 0), color=th.INK_4, stroke_width=th.STROKE_HAIRLINE)
        top = VGroup(VGroup(ax, d0, d1), VGroup(ax2, par, zero)).arrange(RIGHT, buff=0.8)
        f = kit.formula(rf"\text{{log-odds}} = {UQ2:.3f}\,x^2 + {UQ1:.2f}\,x - {abs(UQ0):.3f}",
                        size=th.SIZE_MATH_SMALL)
        note = kit.prose(rf"On 2000 simulated points, adding $x^2$ raises the likelihood ratio statistic by "
                         rf"${LR_QUAD:.0f}$.", size=th.SIZE_SMALL, color=th.INK_3, width=11.0)
        col = VGroup(top, f, note).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "The same route tells you when a straight line fails. "
            "Keep group 0 as before, but let group 1 have mean 1 and standard deviation 2. "
            "The squared terms no longer cancel. "
            "The log-odds is a parabola in x. "
            f"Its leading coefficient is {UQ2:.2f}, so it turns upward on both sides. "
            "Far to the left the wide group again becomes the more likely one. "
            "A logistic model with only a linear term misses this entirely. "
            f"On 2000 simulated points, adding the squared term raises the likelihood ratio statistic by {LR_QUAD:.0f}. "
            "So when two groups differ in spread as well as centre, put x squared in the linear predictor."
        ) as t:
            self.steps(t, [
                (None, [Create(ax), FadeIn(d0)], 0.8),
                ("Keep group 0", [FadeIn(d1)], 1.0),
                ("The squared terms", [Create(ax2), Create(zero)], 0.8),
                ("The log-odds is a parabola", [Create(par), FadeIn(f)], 1.4),
                ("A logistic model", [], 0.1),
                ("On 2000", [FadeIn(note)], 0.8),
            ])

    # Fitting any link -----------------------------------------------------------

    def general_score(self):
        self.slide("general-score", "The score for any link",
                   book_section="s-newton-s-method-for-any-link-written-out")
        f = kit.formula(r"U(\boldsymbol\beta) = \sum_{i=1}^n \frac{y_i - \mu_i}{\operatorname{Var}(Y_i)}\; d_i\; \mathbf{x}_i",
                        size=th.SIZE_MATH_SMALL)
        dd = kit.prose(r"Here $d_i = d\mu_i/d\eta_i$ is the slope of the inverse link.", size=th.SIZE_SMALL,
                       color=th.INK_3, width=10.0)
        can = kit.callout("result", r"Canonical link: $d_i = \operatorname{Var}(Y_i)$. The factors cancel, "
                                    r"and $U = X^\top(\mathbf{y} - \boldsymbol\mu)$.", "undergrad", width=10.5,
                          size=th.SIZE_SMALL)
        non = kit.callout("warning", r"Probit link: $d_i = \phi(\eta_i)$ but $\operatorname{Var}(Y_i) = "
                                     r"\Phi(1-\Phi)$. Nothing cancels.", "undergrad", width=10.5,
                          size=th.SIZE_SMALL)
        col = VGroup(f, dd, can, non).arrange(DOWN, buff=0.35)
        self.place(col)
        with self.narrate(
            "Time to fit any link, not only the canonical one. The undergraduate lecture derived the canonical case, so this slide is a short reminder of the general form. "
            "For every family in this chapter, the slope of one observation's log-likelihood with respect to its mean "
            "is y minus mu, over the variance. "
            "Pass that through the link, using the slope d of the inverse link, and the score for the whole sample is "
            "the sum shown. "
            "Each observation contributes its residual, divided by its variance, times d, times its predictor row. "
            "For a canonical link, d equals the variance, so the two cancel and the tidy form returns. "
            "For the probit, the density phi and the variance of a Bernoulli do not match. "
            "Nothing cancels, and the score keeps its extra factor."
        ) as t:
            self.steps(t, [
                (None, [], 0.1),
                ("Pass that through", [Write(f), FadeIn(dd)], 1.6),
                ("For a canonical", [FadeIn(can)], 0.8),
                ("For the probit", [FadeIn(non)], 0.8),
            ])

    def weights_working(self):
        self.slide("weights-working", "Weights and a working response",
                   book_section="s-newton-s-method-for-any-link-written-out")
        f1 = kit.formula(r"w_i = \frac{d_i^2}{\operatorname{Var}(Y_i)}", size=th.SIZE_MATH_SMALL)
        f2 = kit.formula(r"z_i = \eta_i + \frac{y_i - \mu_i}{d_i}", size=th.SIZE_MATH_SMALL)
        f3 = kit.formula(r"X^\top W X\; \boldsymbol\beta^{\text{next}} = X^\top W\mathbf{z}", size=th.SIZE_MATH_SMALL)
        c1 = kit.label("working weight", size=th.SIZE_LABEL, color=th.INK_3)
        c2 = kit.label("working response", size=th.SIZE_LABEL, color=th.INK_3)
        c3 = kit.label("weighted least squares", size=th.SIZE_LABEL, color=th.INK_3)
        rows = VGroup(*[VGroup(f, c).arrange(DOWN, buff=0.12, aligned_edge=LEFT)
                        for f, c in ((f1, c1), (f2, c2), (f3, c3))]).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        note = kit.callout("note", r"For the probit: $w_i = \phi(\eta_i)^2 / (\Phi(\eta_i)(1-\Phi(\eta_i)))$. "
                                   r"For the identity link and a normal response: $w_i = 1$ and $z_i = y_i$.",
                           "undergrad", width=6.4, size=th.SIZE_LABEL)
        group = VGroup(rows, note).arrange(RIGHT, buff=0.7)
        self.place(group)
        with self.narrate(
            "The Fisher scoring step follows from the score, as the undergraduate slide on iteratively reweighted least squares showed. "
            "This is a quick reminder, because the code on the next slide needs it. "
            "The expected information is X transpose W X, where each weight is d squared over the variance. "
            "Multiply the step through by that matrix, and it becomes a weighted least squares problem. "
            "The response in that problem is the working response: the current linear predictor, plus the residual divided by d. "
            "For the probit, the weight is the squared normal density over the Bernoulli variance. "
            "For the identity link and a normal response, d is 1, the weight is constant, and the working response "
            "is the data itself. "
            "Only the three ingredients change from link to link."
        ) as t:
            self.steps(t, [
                (None, [], 0.1),
                ("The expected information", [FadeIn(rows[0], shift=RIGHT * 0.15)], 0.8),
                ("Multiply the step", [FadeIn(rows[2], shift=RIGHT * 0.15)], 0.8),
                ("The response in that", [FadeIn(rows[1], shift=RIGHT * 0.15)], 0.8),
                ("For the probit", [FadeIn(note)], 0.8),
            ])

    def code_slide(self):
        self.slide("code", "IRLS for any link, in ten lines",
                   book_section="s-newton-s-method-for-any-link-written-out")
        lines = [
            "def irls(X, y, mean, dmean, var, steps=25):",
            "    beta = np.zeros(X.shape[1])",
            "    for _ in range(steps):",
            "        eta = X @ beta",
            "        mu, d = mean(eta), dmean(eta)",
            "        w = d**2 / var(mu)",
            "        z = eta + (y - mu) / d",
            "        A = X.T @ (w[:, None] * X)",
            "        beta = np.linalg.solve(A, X.T @ (w * z))",
            "    return beta, np.sqrt(np.diag(np.linalg.inv(A)))",
        ]
        block = code_block(lines)
        side = kit.bullets([
            r"logit: \texttt{expit}, its slope, $m(1-m)$",
            r"probit: \texttt{norm.cdf}, \texttt{norm.pdf}, $m(1-m)$",
            r"Poisson: \texttt{exp}, \texttt{exp}, $m$",
        ], size=th.SIZE_LABEL, width=4.4, marker_color=self.color, buff=0.28)
        group = VGroup(block, side).arrange(RIGHT, buff=0.5, aligned_edge=UP)
        self.place(group)
        rows = block[1]
        chunks = [rows[0:3], rows[3:5], rows[5:7], rows[7:9], rows[9:10]]
        for ch in chunks:
            ch.set_opacity(0)
        with self.narrate(
            "Here is the whole algorithm. "
            "Start the coefficients at zero and repeat. "
            "Compute the linear predictor, then the mean and its slope from the link. "
            "Build the weights and the working response from the formulas on the last slide. "
            "Solve the weighted least squares problem in one line, using the matrix A that you also need for the standard errors. "
            "Return the coefficients and the square roots of the diagonal of A inverse. "
            "To change the model, change only three functions, as the list shows. "
            "That covers every generalised linear model in this chapter, except for the offset, which adds a fixed term to the linear predictor."
        ) as t:
            self.steps(t, [
                ("Start the coefficients", [chunks[0].animate.set_opacity(1)], 0.8),
                ("Compute the linear", [chunks[1].animate.set_opacity(1)], 0.8),
                ("Build the weights", [chunks[2].animate.set_opacity(1)], 0.8),
                ("Solve the weighted", [chunks[3].animate.set_opacity(1)], 0.8),
                ("Return the coefficients", [chunks[4].animate.set_opacity(1)], 0.8),
                ("To change the model", [FadeIn(side)], 1.0),
            ])

    def linear_check(self):
        self.slide("linear-check", "Check: for a normal response, one step is enough",
                   book_section="s-newton-s-method-for-any-link-written-out")
        ymax = 10
        ax = kit.axes([0, 10, 2], [0, ymax, 5], width=5.8, height=3.6, x_numbers=[0, 2, 4, 6, 8, 10],
                      y_numbers=[0, 5, 10], x_label="x")
        dots = kit.scatter(ax, LIN_X, LIN_Y, color=th.INK, radius=0.07, opacity=0.85)
        line = ax.plot(lambda v: float(LIN_PATH[1][0] + LIN_PATH[1][1] * v), x_range=[0, 10, 0.1], color=self.color,
                       stroke_width=th.STROKE_CURVE)
        tab = kit.table([
            ["0", "$0$", "$0$"],
            ["1", f"${LIN_PATH[1][0]:.3f}$", f"${LIN_PATH[1][1]:.3f}$"],
            ["2", f"${LIN_PATH[2][0]:.3f}$", f"${LIN_PATH[2][1]:.3f}$"],
            ["3", f"${LIN_PATH[3][0]:.3f}$", f"${LIN_PATH[3][1]:.3f}$"],
        ], header=["step", r"$\beta_0$", r"$\beta_1$"], align="r", size=th.SIZE_SMALL, col_gap=0.5)
        cap = kit.prose(r"With $w_i = 1$ and $z_i = y_i$, every step is least squares.", size=th.SIZE_SMALL,
                        color=th.INK_3, width=5.0)
        right = VGroup(tab, cap).arrange(DOWN, buff=0.4)
        group = VGroup(VGroup(ax, dots, line), right).arrange(RIGHT, buff=0.7)
        self.place(group)
        with self.narrate(
            "A good test of the code is a case where you know the answer. "
            "Take 30 points from an ordinary linear model, a normal response with the identity link. "
            "Here d is 1 and the variance is constant, so the weights are all equal, and the working response is the data. "
            "Start at zero. "
            f"The first step lands on an intercept of {LIN_PATH[1][0]:.2f} and a slope of {LIN_PATH[1][1]:.2f}. "
            "That is the least squares line. "
            "The second and third steps change nothing. "
            "So least squares is the special case in which the reweighting never has anything to reweight."
        ) as t:
            self.steps(t, [
                (None, [Create(ax)], 0.6),
                ("Take 30", [LaggedStart(*[FadeIn(d, scale=0.5) for d in dots], lag_ratio=0.03)], 1.2),
                ("Start at zero", [FadeIn(VGroup(tab.rules, *tab.cells[0], *tab.cells[1]))], 0.8),
                ("The first step", [FadeIn(VGroup(*tab.cells[2])), Create(line)], 1.2),
                ("The second and third", [FadeIn(VGroup(*tab.cells[3])), FadeIn(VGroup(*tab.cells[4])), FadeIn(cap)],
                 0.9),
            ])

    def iterates(self):
        self.slide("iterates", "Each step climbs the log-likelihood",
                   book_section="s-newton-s-method-for-any-link-written-out")
        ll_lo, ll_hi = -5.8, -4.0
        ax = lax([0, 6, 1], ll_lo, ll_hi, 0.5, width=6.2, height=3.7, x_numbers=[0, 1, 2, 3, 4, 5, 6],
                 x_label="step", y_ticks=[-5.5, -5.0, -4.5], y_decimals=1, y_label=r"\ell")
        pts_l = [at(ax, k, LL_LOGIT[k]) for k in range(7)]
        pts_p = [at(ax, k, LL_PROBIT[k]) for k in range(7)]
        line_l = VMobject(color=self.color, stroke_width=th.STROKE_CURVE).set_points_as_corners(pts_l)
        line_p = VMobject(color=th.ORANGE, stroke_width=3).set_points_as_corners(pts_p)
        dots_l = VGroup(*[Dot(p, radius=0.07, color=self.color) for p in pts_l])
        dots_p = VGroup(*[Dot(p, radius=0.06, color=th.ORANGE) for p in pts_p])
        leg = kit.legend([(r"\text{logit}", self.color), (r"\text{probit}", th.ORANGE)])
        leg.move_to(at(ax, 4.6, -4.7))
        side = VGroup(
            kit.prose(rf"Logit: $\hat\beta$ is fixed to four decimals at step {SETTLE_LOGIT}.", size=th.SIZE_SMALL,
                      width=4.9),
            kit.prose(rf"Probit: at step {SETTLE_PROBIT}.", size=th.SIZE_SMALL, width=4.9),
            kit.prose(rf"The log-likelihood rises at every step, from ${LL_LOGIT[0]:.2f}$, the flat model with "
                      rf"$p = 1/2$.", size=th.SIZE_SMALL, color=th.INK_3, width=4.9),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        group = VGroup(VGroup(ax, line_l, line_p, dots_l, dots_p, leg), side).arrange(RIGHT, buff=0.6)
        self.place(group)
        with self.narrate(
            "Run the eight-point data through the code for both links. "
            f"Both start at the flat model with every probability one half, which has a log-likelihood of {LL_LOGIT[0]:.2f}. "
            "The first step is a big jump. "
            "After that the log-likelihood rises at every step, and the gains shrink quickly. "
            f"The logit settles to four decimals by step {SETTLE_LOGIT}. "
            f"The probit takes until step {SETTLE_PROBIT}. "
            "A step that lowers the log-likelihood is the signal that something is wrong, such as a bad starting value or a link that is wrongly coded."
        ) as t:
            self.steps(t, [
                (None, [Create(ax)], 0.7),
                ("Both start", [FadeIn(dots_l[0]), FadeIn(dots_p[0])], 0.6),
                ("The first step", [Create(line_l), Create(line_p), FadeIn(dots_l), FadeIn(dots_p), FadeIn(leg)], 1.6),
                ("After that", [FadeIn(side[2])], 0.6),
                ("The logit settles", [FadeIn(side[0])], 0.6),
                ("The probit takes", [FadeIn(side[1])], 0.6),
            ])

    def newton_vs_scoring(self):
        self.slide("newton-vs-scoring", "Off the canonical link, Newton is faster",
                   book_section="s-newton-s-method-for-any-link-written-out")
        top = 1.0
        lo = -10.0
        ax = lax([0, 8, 1], lo, top, 2, width=6.2, height=3.8, x_numbers=list(range(0, 9)), x_label="step",
                 y_ticks=[-8, -4, 0], y_label=r"\log_{10}(\text{error})")

        def lg(e):
            return max(np.log10(max(e, 1e-300)), lo + 0.2)

        pn = [at(ax, k, lg(ERR_NEWTON[k])) for k in range(6)]
        pf = [at(ax, k, lg(ERR_FISHER[k])) for k in range(9)]
        ln = VMobject(color=self.color, stroke_width=th.STROKE_CURVE).set_points_as_corners(pn)
        lf = VMobject(color=th.ORANGE, stroke_width=3).set_points_as_corners(pf)
        dn = VGroup(*[Dot(p, radius=0.07, color=self.color) for p in pn])
        df = VGroup(*[Dot(p, radius=0.06, color=th.ORANGE) for p in pf])
        leg = kit.legend([(r"\text{Newton}", self.color), (r"\text{Fisher scoring}", th.ORANGE)])
        leg.move_to(at(ax, 5.8, -1.6))
        side = VGroup(
            kit.prose(rf"Slope SE from observed information: ${SE_OBS[1]:.3f}$.", size=th.SIZE_SMALL, width=4.9),
            kit.prose(rf"From expected information: ${SE_EXP[1]:.3f}$.", size=th.SIZE_SMALL, width=4.9),
            kit.prose(r"For the logit the two coincide.", size=th.SIZE_SMALL, color=th.INK_3, width=4.9),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        group = VGroup(VGroup(ax, ln, lf, dn, df, leg), side).arrange(RIGHT, buff=0.6)
        self.place(group)
        with self.narrate(
            "The code above is Fisher scoring. "
            "The postgraduate lecture explains why it differs from Newton's method off the canonical link; here you see by how much. "
            "For a canonical link that equals Newton's method, but for the probit it does not. "
            "Fit the probit both ways, and plot the error in the coefficients on a log scale. "
            "Fisher scoring gains about one digit of accuracy per step, and is still improving at step 8. "
            "Newton's method roughly doubles its correct digits each time, and has reached machine precision by step 5. "
            "Newton uses the actual curvature of the sample, while scoring uses its average. "
            "That difference also shows in the standard errors. "
            f"The slope's standard error is {SE_OBS[1]:.3f} from the observed information, and {SE_EXP[1]:.3f} from the expected. "
            "For the logit, the observed and expected matrices are the same, so this choice never arises."
        ) as t:
            self.steps(t, [
                (None, [Create(ax)], 0.6),
                ("Fit the probit", [Create(lf), FadeIn(df), FadeIn(leg)], 1.4),
                ("Newton's method roughly", [Create(ln), FadeIn(dn)], 1.4),
                ("That difference", [FadeIn(side[0])], 0.6),
                ("The slope's standard", [FadeIn(side[1])], 0.6),
                ("For the logit", [FadeIn(side[2])], 0.6),
            ])

    # Case-control ---------------------------------------------------------------

    def rare(self):
        self.slide("rare", "A rare outcome hides in a random sample",
                   book_section="s-case-control-sampling-leaves-the-slope-alone")
        cols, rows_n = 40, 25
        grid = VGroup(*[Dot(radius=0.045, color=th.INK_4, fill_opacity=0.7) for _ in range(cols * rows_n)])
        grid.arrange_in_grid(rows=rows_n, cols=cols, buff=0.12)
        hot = [137, 802]
        marks = VGroup(*[Dot(grid[i].get_center(), radius=0.09, color=th.BAD) for i in hot])
        for i in hot:
            grid[i].set_opacity(0)
        side = VGroup(
            kit.prose(rf"Population: ${N_POP:,}$ people.".replace(",", r"\,"), size=th.SIZE_SMALL, width=4.8),
            kit.prose(rf"Cases: ${CC['n_cases']:,}$, or ${100 * PREV:.2f}\%$.".replace(",", r"\,"),
                      size=th.SIZE_SMALL, width=4.8),
            kit.prose(rf"A random sample of 1000 holds {CC['cohort_cases']} cases.", size=th.SIZE_SMALL,
                      color=th.BAD, width=4.8),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        group = VGroup(VGroup(grid, marks), side).arrange(RIGHT, buff=0.7)
        self.place(group)
        with self.narrate(
            "The next topic is a sampling design. "
            f"Imagine a disease that affects {100 * PREV:.2f} percent of a population of {N_POP // 1000} thousand people. "
            "That is 1,478 cases. "
            "Follow a random sample of 1000 people to see who falls ill, and the picture is bleak. "
            f"The sample holds {CC['cohort_cases']} cases. "
            "With so few cases, the slope for any exposure has a huge standard error, and may not exist at all. "
            "Almost all the cost goes on following people who never get ill."
        ) as t:
            self.steps(t, [
                (None, [FadeIn(grid)], 1.2),
                ("Imagine a disease", [FadeIn(side[0]), FadeIn(side[1])], 1.0),
                ("Follow a random", [FadeIn(marks)], 0.8),
                ("The sample holds", [FadeIn(side[2])], 0.8),
            ])

    def sample_on_outcome(self):
        self.slide("sample-on-outcome", "Instead, sample on the outcome",
                   book_section="s-case-control-sampling-leaves-the-slope-alone")
        box_c = VGroup(RoundedRectangle(width=3.6, height=1.7, corner_radius=0.1, fill_color=th.tint(th.BAD, 0.08),
                                        fill_opacity=1, stroke_color=th.BAD, stroke_width=2),
                       VGroup(kit.label("all 1,478 cases", size=th.SIZE_LABEL, color=th.INK_2),
                              kit.label("keep 500", size=th.SIZE_LABEL, color=th.BAD, weight=SEMIBOLD),
                              ).arrange(DOWN, buff=0.15))
        box_n = VGroup(RoundedRectangle(width=3.6, height=1.7, corner_radius=0.1, fill_color=th.tint(self.color, 0.08),
                                        fill_opacity=1, stroke_color=self.color, stroke_width=2),
                       VGroup(kit.label("398,522 controls", size=th.SIZE_LABEL, color=th.INK_2),
                              kit.label("keep 500", size=th.SIZE_LABEL, color=self.color, weight=SEMIBOLD),
                              ).arrange(DOWN, buff=0.15))
        boxes = VGroup(box_c, box_n).arrange(DOWN, buff=0.5)
        s1 = kit.prose(rf"$s_1 = 500/1478 = {CC['s1']:.3f}$", size=th.SIZE_SMALL, width=None)
        s0 = kit.prose(rf"$s_0 = 500/398522 \approx {CC['s0']:.5f}$", size=th.SIZE_SMALL, width=None)
        s1.next_to(box_c, RIGHT, buff=0.4)
        s0.next_to(box_n, RIGHT, buff=0.4)
        f = kit.formula(r"P(Y=1\mid x, S=1) = \frac{s_1\,P(Y=1\mid x)}{s_1\,P(Y=1\mid x) + s_0\,P(Y=0\mid x)}",
                        size=th.SIZE_MATH_SMALL)
        left = VGroup(VGroup(boxes, s1, s0), f).arrange(DOWN, buff=0.5)
        self.place(left)
        with self.narrate(
            "A case-control study does the opposite. "
            "Take every case you can, or a fixed number of them, and match them with a fixed number of controls. "
            "Here that means 500 of each. "
            f"Each case is kept with probability {CC['s1']:.2f}. "
            "Each control is kept with probability about one in 800. "
            "Whether a person is kept depends on the outcome, and only on the outcome, never on the exposure x. "
            "Bayes' rule then gives the chance of a case among the people you kept. "
            "The sampling rates enter as weights on the two terms."
        ) as t:
            self.steps(t, [
                (None, [FadeIn(box_c)], 0.7),
                ("Take every case", [FadeIn(box_n)], 0.7),
                ("Here that means", [], 0.1),
                ("Each case is kept", [FadeIn(s1)], 0.6),
                ("Each control is kept", [FadeIn(s0)], 0.6),
                ("Whether a person", [], 0.1),
                ("Bayes' rule then", [Write(f)], 1.6),
            ])

    def algebra(self):
        self.slide("cc-algebra", "The logit turns sampling into a shift",
                   book_section="s-case-control-sampling-leaves-the-slope-alone")
        d = kit.Derivation([
            r"\frac{P(Y=1\mid x, S=1)}{P(Y=0\mid x, S=1)} &= \frac{s_1}{s_0}\cdot \frac{P(Y=1\mid x)}{P(Y=0\mid x)}",
            r"\operatorname{logit} P(Y=1\mid x, S=1) &= \ln\frac{s_1}{s_0} + \beta_0 + \beta_1 x",
            rf"&= (\beta_0 + {CC['shift']:.2f}) + \beta_1 x",
        ], size=th.SIZE_MATH_SMALL, buff=0.5)
        note = kit.callout("result", r"The slopes are untouched. The intercept moves by $\ln(s_1/s_0)$.",
                           "undergrad", width=9.5, size=th.SIZE_SMALL)
        col = VGroup(d, note).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "Divide the formula by the matching one for a control, and the denominators cancel. "
            "The odds of being a case in your sample equal the odds in the population, times the ratio of the sampling rates. "
            "Take logarithms. "
            "The log-odds in your sample is the population log-odds plus a constant. "
            f"For these rates the constant is {CC['shift']:.2f}. "
            "So the sample follows a logistic model with the same slopes and a shifted intercept. "
            "Fit the usual logistic regression to the case-control data, treating it as an ordinary sample, and you estimate the right slopes."
        ) as t:
            self.steps(t, [
                ("Divide the formula", [d.show(0)], 1.2),
                ("Take logarithms", [d.show(1)], 1.2),
                ("For these rates", [d.show(2)], 1.0),
                ("So the sample follows", [FadeIn(note)], 0.8),
            ])

    def cc_simulation(self):
        self.slide("cc-simulation", "The slopes survive; the intercept does not",
                   book_section="s-case-control-sampling-leaves-the-slope-alone")
        ax = kit.axes([-1.5, 2.5, 0.5], [0, 1, 0.5], width=7.2, height=3.4, show_y_axis=False,
                      x_numbers=[-1, 0, 1, 2], x_label=r"\text{slope estimate}")
        full, coh, cc = CC["full"], CC["cohort"], CC["cc"]
        z = stats.norm.ppf(0.975)
        rows = [
            ("whole population", full[0][1], 0.0, 0.8, th.INK_3),
            ("random 1000", coh[0][1], z * coh[1][1], 0.5, th.BAD),
            ("500 cases, 500 controls", cc[0][1], z * cc[1][1], 0.2, self.color),
        ]
        bars = VGroup()
        labels = VGroup()
        for name, m, hw, y, col in rows:
            bars.add(ci_bar(ax, m - hw if hw else m - 0.001, m + hw if hw else m + 0.001, m, y, col))
            lab = kit.label(name, size=th.SIZE_LABEL, color=col)
            labels.add(lab)
        true_line = kit.vline(ax, 0.9, 0.95, color=th.GOOD)
        true_tag = kit.math_label(r"\text{truth } 0.9", color=th.GOOD).next_to(ax.c2p(0.9, 0.95), UP, buff=0.05)
        plot = VGroup(ax, bars, true_line, true_tag)
        for lab, (name, m, hw, y, col) in zip(labels, rows):
            lab.next_to(ax.c2p(-1.5, y), LEFT, buff=0.3)
        note = kit.prose(
            rf"Case-control intercept ${cc[0][0]:.2f}$; predicted $-6.0 + {CC['shift']:.2f} = {-6.0 + CC['shift']:.2f}$.",
            size=th.SIZE_SMALL, color=th.INK_3, width=None)
        col = VGroup(VGroup(plot, labels), note).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "Here is a simulation. "
            "The truth is a logistic model with a slope of 0.9 and an intercept of minus 6. "
            f"Fitted to the whole population of {N_POP // 1000} thousand, the slope is {full[0][1]:.2f}. "
            f"A random sample of 1000 people, with its {CC['cohort_cases']} cases, gives {coh[0][1]:.2f}, with an interval so wide it is useless. "
            f"A case-control sample of 500 and 500 gives {cc[0][1]:.2f}, with a standard error of {cc[1][1]:.2f}. "
            "The same 1000 people, chosen differently, tell you almost everything about the slope. "
            f"The intercept from the case-control fit is {cc[0][0]:.2f}, which matches the prediction of minus 6 plus {CC['shift']:.1f}."
        ) as t:
            self.steps(t, [
                (None, [Create(ax), Create(true_line), FadeIn(true_tag)], 1.0),
                ("Fitted to the whole", [FadeIn(labels[0]), FadeIn(bars[0])], 0.8),
                ("A random sample", [FadeIn(labels[1]), FadeIn(bars[1])], 0.9),
                ("A case-control sample", [FadeIn(labels[2]), FadeIn(bars[2])], 0.9),
                ("The intercept from", [FadeIn(note)], 0.8),
            ])

    def absolute_risk(self):
        self.slide("absolute-risk", "What you cannot get: absolute risk",
                   book_section="s-case-control-sampling-leaves-the-slope-alone")
        tab = kit.table([
            [r"$0.01$", r"$2$", f"${RISK_RARE[0]:.4f}$", f"${RISK_RARE[1]:.2f}$"],
            [r"$0.30$", r"$2$", f"${RISK_COMMON[0]:.3f}$", f"${RISK_COMMON[1]:.2f}$"],
        ], header=["baseline risk", "odds ratio", "exposed risk", "risk ratio"], align="r", size=th.SIZE_SMALL,
            col_gap=0.5)
        a = kit.callout("warning", r"The intercept absorbs the unknown $s_1/s_0$, so a case-control study cannot "
                                   r"give you a risk.", "undergrad", width=10.0, size=th.SIZE_SMALL)
        b = kit.callout("note", r"An odds ratio of 2 means a risk ratio of 2 only when the outcome is rare.",
                        "undergrad", width=10.0, size=th.SIZE_SMALL)
        col = VGroup(a, tab, b).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "There is a price. "
            "The intercept in a case-control fit has absorbed the ratio of the two sampling rates, and you do not know that ratio. "
            "So the fit gives you no absolute risk for anyone. "
            "It gives odds ratios, and only odds ratios. "
            "Is that a loss? "
            f"For a rare outcome, no: with a baseline risk of 1 percent, an odds ratio of 2 is a risk ratio of {RISK_RARE[1]:.2f}. "
            f"For a common outcome it is: with a baseline of 30 percent, the same odds ratio is a risk ratio of only {RISK_COMMON[1]:.2f}. "
            "Case-control studies are used for rare outcomes, which is exactly where the two agree."
        ) as t:
            self.steps(t, [
                (None, [], 0.1),
                ("The intercept in", [FadeIn(a)], 0.8),
                ("Is that a loss", [FadeIn(VGroup(tab.rules, *tab.cells[0]))], 0.8),
                ("For a rare outcome", [FadeIn(VGroup(*tab.cells[1]))], 0.8),
                ("For a common outcome", [FadeIn(VGroup(*tab.cells[2]))], 0.8),
                ("Case-control studies", [FadeIn(b)], 0.8),
            ])

    def probit_breaks(self):
        self.slide("probit-breaks", "A probit does not survive the design",
                   book_section="s-case-control-sampling-leaves-the-slope-alone")
        base = 0.0
        scale = 4.0
        bars = VGroup()
        labs = VGroup()
        data = [
            ("logit", [("truth", 0.9, th.INK_4), ("case-control", float(CC["cc"][0][1]), self.color)]),
            ("probit", [("truth", 0.5, th.INK_4), ("case-control", float(PROBIT_CC[1]), th.ORANGE)]),
        ]
        x = 0.0
        for gname, items in data:
            for name, v, col in items:
                r = Rectangle(width=1.0, height=v * scale, fill_color=col, fill_opacity=0.6, stroke_color=col,
                              stroke_width=2)
                r.move_to([x, v * scale / 2, 0])
                val = kit.label(f"{v:.2f}", size=th.SIZE_LABEL, color=th.INK_2).next_to(r, UP, buff=0.1)
                nm = kit.label({'truth': 'truth', 'case-control': 'sample'}[name], size=th.SIZE_LABEL - 2, color=th.INK_3).next_to(r, DOWN, buff=0.15)
                bars.add(VGroup(r, val, nm))
                x += 1.25
            x += 0.6
        gl = [kit.label("logit model", size=th.SIZE_LABEL, color=th.INK_2, weight=SEMIBOLD),
              kit.label("probit model", size=th.SIZE_LABEL, color=th.INK_2, weight=SEMIBOLD)]
        gl[0].move_to([(bars[0].get_center()[0] + bars[1].get_center()[0]) / 2, -0.95, 0])
        gl[1].move_to([(bars[2].get_center()[0] + bars[3].get_center()[0]) / 2, -0.95, 0])
        chart = VGroup(bars, *gl)
        side = VGroup(
            kit.prose(r"Slope of $x$ in each model, true value against the estimate from the "
                      r"case-control sample.", size=th.SIZE_SMALL, width=4.8),
            kit.prose(r"Under the probit, the sampling ratio tangles with the slope instead of leaving it alone.",
                      size=th.SIZE_SMALL, color=th.INK_3, width=4.8),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        group = VGroup(chart, side).arrange(RIGHT, buff=0.8)
        self.place(group)
        with self.narrate(
            "This is special to the logit. "
            "Repeat the exercise with a probit model, in which the true slope is 0.5. "
            "Sample 2000 cases and 2000 controls, and fit the probit. "
            f"The slope comes out at {PROBIT_CC[1]:.2f}, a long way above the truth. "
            "The logit survives because it turns a multiplicative sampling ratio into an additive constant. "
            "Under a probit or an identity link, the same ratio mixes into the slope itself. "
            "That is why epidemiology reports odds ratios, and why the odds ratio is its standard currency."
        ) as t:
            self.steps(t, [
                (None, [FadeIn(bars[0]), FadeIn(bars[1]), FadeIn(gl[0]), FadeIn(side[0])], 1.0),
                ("Repeat the exercise", [FadeIn(bars[2])], 0.7),
                ("Sample 2000", [], 0.1),
                ("The slope comes", [FadeIn(bars[3]), FadeIn(gl[1])], 0.9),
                ("The logit survives", [FadeIn(side[1])], 0.8),
            ])

    # Junctions ------------------------------------------------------------------

    def junction_data(self):
        self.slide("junction-data", "Ten junctions, three years",
                   book_section="s-an-extended-example-accidents-at-road-junctions")

        def block(idx, title, color):
            rows = [[f"${VOL[i]:.1f}$", f"${ACC[i]:.0f}$"] for i in idx]
            tab = kit.table(rows, header=["volume", "accidents"], align="r", size=th.SIZE_SMALL, col_gap=0.7)
            head = kit.label(title, size=th.SIZE_LABEL, color=color, weight=SEMIBOLD)
            return VGroup(head, tab).arrange(DOWN, buff=0.3)

        left = block(range(5), "no signal", th.INK_3)
        right = block(range(5, 10), "signal", self.color)
        row = VGroup(left, right).arrange(RIGHT, buff=1.2, aligned_edge=UP)
        cap = kit.prose(r"Volume is in millions of vehicles through the junction; accidents are injury accidents "
                        r"over three years.", size=th.SIZE_SMALL, color=th.INK_3, width=10.0)
        col = VGroup(row, cap).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "A city records injury accidents over three years at ten junctions. "
            "Five have traffic signals and five do not. "
            "It also records the traffic volume through each junction, in millions of vehicles. "
            "The question is whether signals go with fewer accidents. "
            "Notice that the counts mean little alone. "
            "A busy junction has more accidents because more vehicles pass through, so the model has to compare rates."
        ) as t:
            self.steps(t, [
                (None, [FadeIn(left)], 0.9),
                ("Five have", [FadeIn(right)], 0.9),
                ("It also records", [FadeIn(cap)], 0.8),
            ])

    def junction_rates(self):
        self.slide("junction-rates", "Compare rates, not counts",
                   book_section="s-an-extended-example-accidents-at-road-junctions")
        rates = ACC / VOL
        ax = kit.axes([0, 6.5, 1], [0, 1, 0.5], width=7.6, height=2.9, show_y_axis=False,
                      x_numbers=[0, 1, 2, 3, 4, 5, 6], x_label=r"\text{accidents per million vehicles}")
        d0 = VGroup(*[Dot(ax.c2p(r, 0.68), radius=0.1, color=th.INK_3) for r in rates[:5]])
        d1 = VGroup(*[Dot(ax.c2p(r, 0.28), radius=0.1, color=self.color) for r in rates[5:]])
        m0 = Line(ax.c2p(RATE0, 0.5), ax.c2p(RATE0, 0.88), color=th.INK_2, stroke_width=4)
        m1 = Line(ax.c2p(RATE1, 0.1), ax.c2p(RATE1, 0.48), color=th.INK_2, stroke_width=4)
        l0 = kit.label("no signal", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax.c2p(0, 0.68), LEFT, buff=0.35)
        l1 = kit.label("signal", size=th.SIZE_LABEL, color=self.color).next_to(ax.c2p(0, 0.28), LEFT, buff=0.35)
        t0 = kit.math_label(rf"{RATE0:.2f}", color=th.INK_2).next_to(m0, UP, buff=0.05)
        t1 = kit.math_label(rf"{RATE1:.2f}", color=th.INK_2).next_to(m1, UP, buff=0.05)
        f = kit.formula(r"\ln\mu_i = \ln t_i + \beta_0 + \beta_1 x_i", size=th.SIZE_MATH_SMALL)
        plot = VGroup(ax, d0, d1, m0, m1, l0, l1, t0, t1)
        col = VGroup(plot, f).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "Divide each count by its volume, and the picture is clearer. "
            "The five unsignalled junctions are the upper row, with rates between 2 and 6 accidents per million vehicles. "
            "The five signalled junctions are the lower row, all at or below 3. "
            f"Pooling each row gives {RATE0:.2f} accidents per million vehicles without signals, and {RATE1:.2f} with them. "
            "The Poisson model with an offset says the same thing. "
            "The log of the expected count is the log of the volume, plus an intercept, plus a signal effect."
        ) as t:
            self.steps(t, [
                (None, [Create(ax)], 0.7),
                ("The five unsignalled", [FadeIn(l0), LaggedStart(*[FadeIn(d, scale=0.5) for d in d0], lag_ratio=0.2)],
                 1.4),
                ("The five signalled", [FadeIn(l1), LaggedStart(*[FadeIn(d, scale=0.5) for d in d1], lag_ratio=0.2)],
                 1.4),
                ("Pooling each row", [Create(m0), Create(m1), FadeIn(t0), FadeIn(t1)], 1.0),
                ("The Poisson model", [Write(f)], 1.2),
            ])

    def by_hand(self):
        self.slide("by-hand", "Solve the score by hand",
                   book_section="s-an-extended-example-accidents-at-road-junctions")
        sv0, sv1 = VOL[:5].sum(), VOL[5:].sum()
        d = kit.Derivation([
            rf"58 &= {sv0:.1f}\,e^{{\beta_0}} \;\Rightarrow\; e^{{\hat\beta_0}} = {RATE0:.2f}",
            rf"33 &= {sv1:.1f}\,e^{{\beta_0 + \beta_1}} \;\Rightarrow\; e^{{\hat\beta_0 + \hat\beta_1}} = {RATE1:.2f}",
            rf"e^{{\hat\beta_1}} &= {RATE1:.3f} / {RATE0:.3f} = {RR:.3f}",
            rf"\hat\beta_1 &= \ln {RR:.3f} = {BJ[1]:.3f}",
        ], size=th.SIZE_MATH_SMALL, buff=0.4)
        cap = kit.prose(r"Fitted totals equal observed totals within each group.", size=th.SIZE_SMALL,
                        color=th.INK_3, width=10.0)
        col = VGroup(d, cap).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "With one intercept and one indicator, you can solve the score equation without a computer. "
            "The score says the fitted totals equal the observed totals, and with an indicator that holds within each group. "
            f"The unsignalled junctions have 58 accidents in {sv0:.1f} million vehicles, so the rate is {RATE0:.2f}. "
            f"The signalled ones have 33 accidents in {sv1:.1f} million, so the rate is {RATE1:.2f}. "
            f"The ratio of the two rates is {RR:.2f}. "
            f"That makes the coefficient minus {abs(BJ[1]):.2f}. "
            "Signals go with 57 percent fewer accidents per vehicle."
        ) as t:
            self.steps(t, [
                ("With one intercept", [FadeIn(cap)], 0.7),
                ("The unsignalled", [d.show(0)], 1.2),
                ("The signalled ones", [d.show(1)], 1.2),
                ("The ratio of the two", [d.show(2)], 1.0),
                ("That makes the coefficient", [d.show(3)], 1.0),
            ])

    def wald_rate(self):
        self.slide("wald-rate", "A Wald interval for the rate ratio",
                   book_section="s-an-extended-example-accidents-at-road-junctions")
        f1 = kit.formula(r"\operatorname{se}(\hat\beta_1) = \sqrt{\tfrac{1}{58} + \tfrac{1}{33}}"
                         rf" = {SEJ[1]:.3f}", size=th.SIZE_MATH_SMALL)
        f2 = kit.formula(rf"z = {BJ[1] / SEJ[1]:.2f}", size=th.SIZE_MATH_SMALL)
        f3 = kit.formula(rf"\text{{95\% interval}}: \; ({CI_P[0]:.2f},\ {CI_P[1]:.2f})", size=th.SIZE_MATH_SMALL)
        left = VGroup(f1, f2, f3).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        ax = kit.axes([0, 1.2, 0.2], [0, 1, 0.5], width=5.0, height=2.2, show_y_axis=False,
                      x_numbers=[0, 0.5, 1.0], decimals=1, x_label=r"\text{rate ratio}")
        bar = ci_bar(ax, CI_P[0], CI_P[1], RR, 0.5, self.color)
        one = kit.vline(ax, 1, 0.9, color=th.INK_4)
        one_t = kit.label("no effect", size=th.SIZE_LABEL - 2, color=th.INK_3).next_to(ax.c2p(1, 0.9), UP, buff=0.08)
        right = VGroup(ax, bar, one, one_t)
        group = VGroup(left, right).arrange(RIGHT, buff=0.8)
        self.place(group)
        with self.narrate(
            "The inverse information gives the standard error. "
            "For a model with only an indicator, it has a neat form: the square root of one over each group's total count. "
            f"That is {SEJ[1]:.2f}. "
            f"The Wald statistic is minus {abs(BJ[1] / SEJ[1]):.2f}, strong evidence against no effect. "
            f"Exponentiating the interval for the coefficient gives {CI_P[0]:.2f} to {CI_P[1]:.2f} for the rate ratio. "
            "The whole interval sits well below 1, the value that means signals make no difference."
        ) as t:
            self.steps(t, [
                (None, [Create(ax), Create(one), FadeIn(one_t)], 0.9),
                ("For a model with", [Write(f1)], 1.4),
                ("The Wald statistic", [Write(f2)], 0.9),
                ("Exponentiating", [Write(f3), FadeIn(bar)], 1.4),
            ])

    def deviance_test(self):
        self.slide("deviance-test", "The likelihood ratio test",
                   book_section="s-an-extended-example-accidents-at-road-junctions")
        ax = kit.axes([0, 18, 2], [0, 0.6, 0.2], width=5.8, height=3.2, show_y_axis=False,
                      x_numbers=[0, 4, 8, 12, 16], x_label=r"\chi^2_1")
        dens = kit.density(ax, lambda v: stats.chi2.pdf(v, 1), x_range=[0.35, 18], color=self.color, fill_opacity=0.1)
        tailarea = kit.tail(ax, dens.curve, LRJ, 18, color=th.BAD, opacity=0.5)
        mark = kit.vline(ax, LRJ, 0.3, color=th.BAD)
        tag = kit.math_label(f"{LRJ:.2f}", color=th.BAD).next_to(ax.c2p(LRJ, 0.3), UP, buff=0.05)
        side = VGroup(
            kit.prose(rf"Signals in the model: $D = {DEV:.2f}$ on 8 degrees of freedom.", size=th.SIZE_SMALL,
                      width=5.4),
            kit.prose(rf"Offset only: $D_0 = {DEV0:.2f}$ on 9.", size=th.SIZE_SMALL, width=5.4),
            kit.prose(rf"Difference: ${LRJ:.2f}$ on 1, $p = {P_LR:.1e}$.".replace("e-05", r"\times 10^{-5}"),
                      size=th.SIZE_SMALL, width=5.4, color=th.BAD),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        group = VGroup(VGroup(ax, dens, tailarea, mark, tag), side).arrange(RIGHT, buff=0.7)
        self.place(group)
        with self.narrate(
            "Next comes the likelihood ratio test, which the postgraduate lecture links to the deviance. "
            f"The model with signals has a deviance of {DEV:.2f} on 8 degrees of freedom. "
            f"The model with only the offset has a deviance of {DEV0:.2f} on 9. "
            f"The difference, {LRJ:.2f}, is the likelihood ratio statistic for the signal effect. "
            "Compare it with a chi-square on 1 degree of freedom, and it sits far out in the tail. "
            "The p-value is less than 1 in 10,000. "
            "On this evidence alone, the case against no effect looks overwhelming."
        ) as t:
            self.steps(t, [
                (None, [Create(ax), FadeIn(dens)], 0.9),
                ("The model with signals", [FadeIn(side[0])], 0.7),
                ("The model with only", [FadeIn(side[1])], 0.7),
                ("The difference", [FadeIn(side[2]), Create(mark), FadeIn(tag)], 1.0),
                ("Compare it", [FadeIn(tailarea)], 0.8),
            ])

    def dispersion(self):
        self.slide("dispersion", "Check the dispersion before you trust it",
                   book_section="s-an-extended-example-accidents-at-road-junctions")
        ax = lax([0, 11, 1], -2.5, 2.5, 1, width=6.6, height=3.5, x_numbers=list(range(1, 11)), x_label="junction",
                 y_ticks=[-2, -1, 0, 1, 2], y_label=r"\text{Pearson residual}")
        band = VGroup(*[DashedLine(at(ax, 0, v), at(ax, 11, v), color=th.INK_4, stroke_width=th.STROKE_HAIRLINE)
                        for v in (-1, 1)])
        dots = VGroup(*[Dot(at(ax, i + 1, r), radius=0.09, color=th.BAD if abs(r) > 1 else th.INK_3)
                        for i, r in enumerate(RES)])
        side = VGroup(
            kit.formula(rf"X^2 = \sum \frac{{(y_i - \hat\mu_i)^2}}{{\hat\mu_i}} = {PEARSON:.2f}",
                        size=th.SIZE_MATH_SMALL),
            kit.formula(rf"\hat\phi = X^2 / 8 = {PHI:.2f}", size=th.SIZE_MATH_SMALL),
            kit.prose(rf"{N_BIG} of 10 residuals lie beyond $\pm 1$. A Poisson model expects about 3.",
                      size=th.SIZE_SMALL, color=th.INK_3, width=5.0),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(VGroup(ax, band, dots), side).arrange(RIGHT, buff=0.6)
        self.place(group)
        with self.narrate(
            "Before you trust that p-value, check the dispersion. "
            "A Poisson model with the right mean predicts a residual deviance near its degrees of freedom. "
            f"Here the Pearson statistic is {PEARSON:.1f}, on 8 degrees of freedom. "
            f"The ratio, {PHI:.2f}, estimates the dispersion. "
            "It should be close to 1. "
            "With only 8 degrees of freedom, a Pearson statistic this large has a p-value of about 0.07, so this is a warning rather than proof. "
            "The residuals show why it is not. "
            f"{N_BIG} of the 10 lie beyond 1 in size. "
            "A Poisson model expects only about 3. "
            "The junctions may differ in ways that volume and signals do not capture."
        ) as t:
            self.steps(t, [
                (None, [Create(ax), Create(band)], 0.9),
                ("Here the Pearson", [Write(side[0])], 1.2),
                ("The ratio", [Write(side[1])], 0.9),
                ("The residuals show", [LaggedStart(*[FadeIn(d, scale=0.5) for d in dots], lag_ratio=0.1)], 1.2),
                ("A Poisson model expects", [FadeIn(side[2])], 0.8),
            ])

    def quasi(self):
        self.slide("quasi", "Quasi-likelihood widens the interval",
                   book_section="s-deviance-overdispersion-and-quasi-likelihood")
        ax = kit.axes([0, 1.2, 0.2], [0, 1, 0.5], width=6.2, height=2.6, show_y_axis=False,
                      x_numbers=[0, 0.5, 1.0], decimals=1, x_label=r"\text{rate ratio}")
        b1 = ci_bar(ax, CI_P[0], CI_P[1], RR, 0.72, th.INK_3)
        b2 = ci_bar(ax, CI_Q[0], CI_Q[1], RR, 0.3, self.color)
        one = kit.vline(ax, 1, 0.95, color=th.INK_4)
        l1 = kit.label("Poisson", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax.c2p(0, 0.72), LEFT, buff=0.3)
        l2 = kit.label("quasi", size=th.SIZE_LABEL, color=self.color).next_to(ax.c2p(0, 0.3), LEFT, buff=0.3)
        plot = VGroup(ax, one, b1, b2, l1, l2)
        side = VGroup(
            kit.prose(rf"$\operatorname{{se}} = {SEJ[1]:.3f}\times\sqrt{{{PHI:.2f}}} = {SE_Q:.3f}$",
                      size=th.SIZE_SMALL, width=5.4),
            kit.prose(rf"$z = {BJ[1] / SE_Q:.2f}$; interval $({CI_Q[0]:.2f},\ {CI_Q[1]:.2f})$", size=th.SIZE_SMALL,
                      width=5.4),
            kit.prose(rf"$F = {LRJ:.2f}/{PHI:.2f} = {F_STAT:.2f}$ on 1 and 8, $p = {P_F:.3f}$", size=th.SIZE_SMALL,
                      width=5.4),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        group = VGroup(plot, side).arrange(RIGHT, buff=0.7)
        self.place(group)
        with self.narrate(
            "As the undergraduate lecture said, quasi-likelihood keeps the coefficient and inflates the standard error by the square root of the dispersion. "
            f"The standard error goes from {SEJ[1]:.2f} to {SE_Q:.2f}. "
            f"The Wald statistic drops to minus {abs(BJ[1] / SE_Q):.2f}. "
            f"The interval for the rate ratio widens to {CI_Q[0]:.2f} to {CI_Q[1]:.2f}. "
            "The likelihood ratio test becomes an F test, with the statistic divided by the dispersion. "
            f"That gives {F_STAT:.2f} on 1 and 8 degrees of freedom. "
            f"The p-value is {P_F:.3f}."
        ) as t:
            self.steps(t, [
                (None, [Create(ax), Create(one), FadeIn(l1), FadeIn(b1)], 1.0),
                ("As the undergraduate lecture said", [FadeIn(l2), FadeIn(side[0])], 0.8),
                ("The interval for", [FadeIn(b2), FadeIn(side[1])], 1.2),
                ("The likelihood ratio test", [FadeIn(side[2])], 0.8),
            ])

    def meaning(self):
        self.slide("meaning", "What the corrected analysis says",
                   book_section="s-an-extended-example-accidents-at-road-junctions")
        p1 = kit.formula(rf"p = {P_LR * 1e5:.1f} \times 10^{{-5}}", size=th.SIZE_MATH, color=th.INK_3)
        arrow = Arrow(LEFT * 0.7, RIGHT * 0.7, color=th.INK_3, stroke_width=4, buff=0)
        p2 = kit.formula(rf"p = {P_F:.3f}", size=th.SIZE_MATH, color=self.color)
        row = VGroup(p1, arrow, p2).arrange(RIGHT, buff=0.5)
        cap = VGroup(kit.label("Poisson", size=th.SIZE_LABEL, color=th.INK_3).next_to(p1, DOWN, buff=0.15),
                     kit.label("corrected", size=th.SIZE_LABEL, color=self.color).next_to(p2, DOWN, buff=0.15))
        warn = kit.callout("warning", r"Signals were not assigned at random. The rate ratio is an association, "
                                      r"not the effect of installing one.", "undergrad", width=10.0,
                           size=th.SIZE_SMALL)
        col = VGroup(VGroup(row, cap), warn).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "So what does the analysis say? "
            "Signals still go with fewer accidents per vehicle, and the evidence survives the correction. "
            "But the p-value moved from less than 1 in 10,000 to about 0.02. "
            "The first number overstated the evidence by a factor of hundreds. "
            "Always compare the residual deviance or the Pearson statistic with its degrees of freedom before quoting a Poisson p-value. "
            "One more caution. "
            "Planners put signals where they expected danger, so this is an association. "
            "Whether installing a signal prevents accidents is a question for causal methods."
        ) as t:
            self.steps(t, [
                (None, [], 0.1),
                ("Signals still go", [FadeIn(p1), FadeIn(cap[0])], 0.8),
                ("But the p-value", [GrowArrow(arrow), FadeIn(p2), FadeIn(cap[1])], 1.2),
                ("One more caution", [FadeIn(warn)], 0.8),
            ])

    def prob_scale(self):
        self.slide("prob-scale", "A constant odds ratio, a changing probability",
                   book_section="s-logistic-regression-the-likelihood-and-its-score")
        pairs = [(14, 16), (18, 20), (22, 24), (26, 28)]
        pr = lambda x: float(expit(BG[0] + BG[1] * (x - 21)))
        rows = [[f"${a}$ to ${b}$", f"${pr(a):.2f}$", f"${pr(b):.2f}$", f"${pr(b) - pr(a):+.2f}$",
                 f"${(pr(b) / (1 - pr(b))) / (pr(a) / (1 - pr(a))):.2f}$"] for a, b in pairs]
        tab = kit.table(rows, header=[r"$^\circ$C", r"$p$ before", r"$p$ after", "change", "odds ratio"],
                        align="r", size=th.SIZE_SMALL, col_gap=0.5)
        cap = kit.prose(rf"Every two degrees multiplies the odds by $e^{{2\hat\beta_1}} = {ODDS_DEG ** 2:.2f}$.",
                        size=th.SIZE_SMALL, color=th.INK_3, width=10.0)
        col = VGroup(tab, cap).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "Back to the seed trays, to read the fitted model on the probability scale. "
            "Take four steps of two degrees each. "
            f"From 14 to 16 degrees, the probability of germination rises from {pr(14):.2f} to {pr(16):.2f}. "
            f"That is a change of {pr(16) - pr(14):.2f}. "
            f"From 18 to 20, the change is {pr(20) - pr(18):.2f}. "
            f"From 22 to 24, it is {pr(24) - pr(22):.2f}, and from 26 to 28 it is only {pr(28) - pr(26):.2f}. "
            f"Yet every row has the same odds ratio, {ODDS_DEG ** 2:.2f}. "
            "So a logistic coefficient fixes the odds ratio everywhere, but the change in probability depends on where you start. "
            "It is largest near one half, and small in the tails."
        ) as t:
            self.steps(t, [
                ("Take four", [FadeIn(VGroup(tab.rules, *tab.cells[0]))], 0.8),
                ("From 14", [FadeIn(VGroup(*tab.cells[1]))], 0.7),
                ("From 18", [FadeIn(VGroup(*tab.cells[2]))], 0.7),
                ("From 22", [FadeIn(VGroup(*tab.cells[3])), FadeIn(VGroup(*tab.cells[4]))], 0.9),
                ("Yet every", [FadeIn(cap)], 0.8),
            ])

    def table_fit(self):
        self.slide("table-fit", "A two-by-two table is a logistic fit",
                   book_section="s-the-wald-statistic-can-fall-as-the-effect-grows")
        tab = kit.table([
            ["group 1", "$40$", "$10$"],
            ["group 0", "$25$", "$25$"],
        ], header=["", "success", "failure"], align="r", size=th.SIZE_SMALL, col_gap=0.8)
        orr = (40 / 10) / (25 / 25)
        f = VGroup(
            kit.formula(rf"\text{{odds ratio}} = \frac{{40 \times 25}}{{10 \times 25}} = {orr:.0f}", size=th.SIZE_MATH_SMALL),
            kit.formula(rf"\hat\beta_1 = \ln {orr:.0f} = {np.log(orr):.3f}", size=th.SIZE_MATH_SMALL),
            kit.formula(rf"\operatorname{{se}} = \sqrt{{\tfrac{{1}}{{40}} + \tfrac{{1}}{{10}} + \tfrac{{1}}{{25}} + \tfrac{{1}}{{25}}}} = {hd_se(40):.3f}",
                        size=th.SIZE_MATH_SMALL),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(tab, f).arrange(RIGHT, buff=0.8)
        self.place(group)
        with self.narrate(
            "One more tool before the next topic: a two-by-two table is a logistic regression. "
            "Here are two groups of 50, with 25 successes in group 0 and 40 in group 1. "
            "A logistic model with a group indicator fits these four counts exactly. "
            f"The coefficient is the log of the cross-product ratio, which is the log of {orr:.0f}, or {np.log(orr):.2f}. "
            f"The standard error is the square root of the four reciprocal counts, and equals {hd_se(40):.2f}. "
            "No iteration is needed, because the model has as many parameters as groups. "
            "The next slides use this family of tables to push the effect larger and larger."
        ) as t:
            self.steps(t, [
                (None, [FadeIn(tab)], 1.0),
                ("A logistic model", [], 0.1),
                ("The coefficient is", [Write(f[0]), Write(f[1])], 1.6),
                ("The standard error", [Write(f[2])], 1.2),
            ])

    # Wald against likelihood ratio -------------------------------------------

    def hd_setup(self):
        self.slide("hd-setup", "Two groups of 50",
                   book_section="s-the-wald-statistic-can-fall-as-the-effect-grows")
        maxw = 6.0

        def bar(frac, color):
            back = Rectangle(width=maxw, height=0.55, fill_color=th.SUNK, fill_opacity=1, stroke_color=th.RULE,
                             stroke_width=1.5)
            fill = Rectangle(width=maxw * frac, height=0.55, fill_color=color, fill_opacity=0.6, stroke_width=0)
            fill.align_to(back, LEFT)
            return VGroup(back, fill)

        b0 = bar(25 / 50, th.INK_3)
        b1 = bar(30 / 50, self.color)
        l0 = kit.label("group 0: 25 of 50", size=th.SIZE_LABEL, color=th.INK_3)
        l1 = kit.label("group 1: k of 50", size=th.SIZE_LABEL, color=self.color)
        bars = VGroup(VGroup(l0, b0).arrange(DOWN, buff=0.15, aligned_edge=LEFT),
                      VGroup(l1, b1).arrange(DOWN, buff=0.15, aligned_edge=LEFT)).arrange(DOWN, buff=0.5,
                                                                                         aligned_edge=LEFT)
        f = VGroup(
            kit.formula(r"\hat\beta_1 = \ln\frac{k}{50-k}", size=th.SIZE_MATH_SMALL),
            kit.formula(r"\operatorname{se}^2 = \tfrac{1}{25} + \tfrac{1}{25} + \tfrac{1}{k} + \tfrac{1}{50-k}",
                        size=th.SIZE_MATH_SMALL),
            kit.formula(r"z = \hat\beta_1 / \operatorname{se}", size=th.SIZE_MATH_SMALL),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(bars, f).arrange(RIGHT, buff=0.8)
        self.place(group)
        tgt = b1[1].copy().stretch_to_fit_width(b1[0].width * 47 / 50).align_to(b1[0], LEFT)
        with self.narrate(
            "The next topic is a failure of the Wald test. "
            "Take two groups of 50. "
            "Group 0 has 25 successes, and group 1 has k. "
            "A logistic model with a group indicator is saturated, so the coefficient is the log odds ratio. "
            "Its standard error is the square root of the four reciprocal counts. "
            "The Wald statistic is the coefficient over that standard error. "
            "Let the evidence grow: push k up from 30 towards 50. "
            "You would expect the Wald statistic to grow with it."
        ) as t:
            self.steps(t, [
                (None, [FadeIn(bars)], 0.9),
                ("A logistic model", [Write(f[0])], 1.0),
                ("Its standard error", [Write(f[1])], 1.2),
                ("The Wald statistic is", [Write(f[2])], 0.9),
                ("Let the evidence", [Transform(b1[1], tgt)], 2.0),
            ])

    def hd_table(self):
        self.slide("hd-table", "The Wald statistic peaks, then falls",
                   book_section="s-the-wald-statistic-can-fall-as-the-effect-grows")
        rows = [[f"${k}$", f"${hd_beta(k):.2f}$", f"${hd_se(k):.2f}$", f"${hd_beta(k) / hd_se(k):.2f}$",
                 f"${hd_z2(k):.2f}$", f"${hd_lr(k):.2f}$"] for k in HD_KS]
        tab = kit.table(rows, header=[r"$k$", r"$\hat\beta_1$", "SE", r"Wald $z$", r"$z^2$", "LR"], align="r",
                        size=th.SIZE_SMALL, col_gap=0.5, highlight_rows=[3])
        self.place(tab)
        with self.narrate(
            "Here are the numbers. "
            f"At k equal to 30, the Wald statistic is {hd_beta(30) / hd_se(30):.2f}, and the likelihood ratio statistic agrees. "
            f"At 40, the Wald z is {hd_beta(40) / hd_se(40):.2f}, and the likelihood ratio is {hd_lr(40):.1f}. "
            "The coefficient and the standard error both grow. "
            f"At 47 successes, z reaches its peak of {hd_beta(47) / hd_se(47):.2f}. "
            f"At 49 successes, out of 50, z has dropped to {hd_beta(49) / hd_se(49):.2f}. "
            f"The likelihood ratio statistic over the same range climbs to {hd_lr(49):.1f}. "
            "So 49 out of 50 looks less significant than 47 out of 50 by the Wald test, and far more significant by the likelihood ratio."
        ) as t:
            self.steps(t, [
                (None, [FadeIn(VGroup(tab.rules, tab.bands, *tab.cells[0]))], 0.8),
                ("At k equal", [FadeIn(VGroup(*tab.cells[1]))], 0.7),
                ("At 40", [FadeIn(VGroup(*tab.cells[2]))], 0.7),
                ("The coefficient", [], 0.1),
                ("At 47", [FadeIn(VGroup(*tab.cells[3])), FadeIn(VGroup(*tab.cells[4]))], 0.9),
                ("At 49", [FadeIn(VGroup(*tab.cells[5])), FadeIn(VGroup(*tab.cells[6]))], 0.9),
                ("The likelihood ratio statistic over", [], 0.1),
            ])

    def hd_curves(self):
        self.slide("hd-curves", "Two statistics, one hypothesis",
                   book_section="s-the-wald-statistic-can-fall-as-the-effect-grows")
        ax = kit.axes([26, 49.5, 2], [0, 38, 10], width=7.6, height=3.9, x_numbers=[28, 32, 36, 40, 44, 48],
                      y_numbers=[0, 10, 20, 30], x_label="k")
        ks = np.linspace(26.5, 49, 120)
        wald = ax.plot(lambda v: hd_z2(v), x_range=[26.5, 49, 0.2], color=th.ORANGE, stroke_width=th.STROKE_CURVE)
        lrt = ax.plot(lambda v: hd_lr(v), x_range=[26.5, 49, 0.2], color=self.color, stroke_width=th.STROKE_CURVE)
        pk = Dot(ax.c2p(HD_PEAK, hd_z2(HD_PEAK)), radius=0.09, color=th.ORANGE)
        pk_t = kit.math_label(rf"k = {HD_PEAK}", color=th.ORANGE).next_to(pk, UP, buff=0.12)
        leg = kit.legend([(r"\text{Wald } z^2", th.ORANGE), (r"\text{likelihood ratio}", self.color)])
        leg.move_to(ax.c2p(32, 31))
        group = VGroup(ax, wald, lrt, pk, pk_t, leg)
        self.place(group)
        with self.narrate(
            "Plot both statistics against k. "
            "The likelihood ratio statistic rises all the way, steeply at the end. "
            "That is what evidence should do: 49 successes out of 50 is stronger evidence than 47. "
            "The Wald statistic squared rises, peaks at k equal to 47, and then falls. "
            "A test statistic that falls as the data move further from the null is not measuring evidence. "
            "It is measuring something else."
        ) as t:
            self.steps(t, [
                (None, [Create(ax)], 0.7),
                ("The likelihood ratio statistic rises", [Create(lrt), FadeIn(leg)], 1.8),
                ("The Wald statistic squared", [Create(wald)], 1.8),
                ("A test statistic", [FadeIn(pk), FadeIn(pk_t)], 0.8),
            ])

    def hd_flat(self):
        self.slide("hd-flat", "The log-likelihood flattens as the effect grows",
                   book_section="s-the-wald-statistic-can-fall-as-the-effect-grows")
        b_hat = hd_beta(49)
        se = hd_se(49)
        lo, hi = -22.0, 1.5
        ax = lax([-1, 7, 1], lo, hi, 4, width=6.6, height=3.8, x_numbers=[0, 2, 4, 6], x_label=r"\beta_1",
                 y_ticks=[0, -10, -20], y_label=r"\ell_p - \ell_{\max}")
        x_lo = optimize.brentq(lambda v: hd_profile(v) - HD_MAX + 21.0, -1.0, 0.0)
        prof = lplot(ax, lambda v: hd_profile(v) - HD_MAX, [x_lo, 7], self.color)
        par = lplot(ax, lambda v: -((v - b_hat) ** 2) / (2 * se**2), [-1, 7], th.ORANGE, stroke=3)
        zero = kit.vline(ax, 0, hi - lo - 0.3, color=th.INK_4)
        a_act = Dot(at(ax, 0, hd_profile(0) - HD_MAX), radius=0.09, color=self.color)
        a_par = Dot(at(ax, 0, -(b_hat**2) / (2 * se**2)), radius=0.09, color=th.ORANGE)
        side = VGroup(
            kit.prose(rf"At $k = 49$: $\hat\beta_1 = {b_hat:.2f}$.", size=th.SIZE_SMALL, width=4.9),
            kit.prose(rf"Parabola from the curvature: drop of ${b_hat**2 / (2 * se**2):.1f}$ at zero.",
                      size=th.SIZE_SMALL, color=th.ORANGE, width=4.9),
            kit.prose(rf"Actual curve: drop of ${HD_MAX - hd_profile(0):.1f}$.", size=th.SIZE_SMALL, color=self.color,
                      width=4.9),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        group = VGroup(VGroup(ax, prof, par, zero, a_act, a_par), side).arrange(RIGHT, buff=0.6)
        self.place(group)
        with self.narrate(
            "The log-likelihood shows what happens. "
            f"At k equal to 49, the coefficient is {b_hat:.1f}. "
            "The blue curve is the log-likelihood as the odds ratio changes, and the peak is a long way out, where the curve is flat. "
            "The Wald test replaces it with a parabola that has the curvature at the peak. "
            f"That parabola says the drop from the peak to zero is {b_hat**2 / (2 * se**2):.1f}. "
            f"The actual curve drops by {HD_MAX - hd_profile(0):.1f}. "
            "The curvature at the peak is tiny, so the Wald test thinks the likelihood is much flatter than it is on the side facing zero."
        ) as t:
            self.steps(t, [
                (None, [Create(ax), Create(zero)], 0.8),
                ("The blue curve", [Create(prof), FadeIn(side[0])], 1.6),
                ("The Wald test replaces", [Create(par)], 1.2),
                ("That parabola says", [FadeIn(a_par), FadeIn(side[1])], 0.8),
                ("The actual curve", [FadeIn(a_act), FadeIn(side[2])], 0.8),
            ])

    def hd_ratio(self):
        self.slide("hd-ratio", "A logarithm against a power",
                   book_section="s-the-wald-statistic-can-fall-as-the-effect-grows")
        f1 = kit.formula(r"f = 50 - k \to 0", size=th.SIZE_MATH_SMALL)
        f2 = kit.formula(r"\hat\beta_1 \approx \ln\frac{50}{f}", size=th.SIZE_MATH_SMALL)
        f3 = kit.formula(r"\operatorname{se} \approx \frac{1}{\sqrt{f}}", size=th.SIZE_MATH_SMALL)
        f4 = kit.formula(r"z \approx \sqrt{f}\,\ln\frac{50}{f} \to 0", size=th.SIZE_MATH_SMALL)
        c = [kit.label("failures in group 1", size=th.SIZE_LABEL, color=th.INK_3),
             kit.label("grows like a logarithm", size=th.SIZE_LABEL, color=th.INK_3),
             kit.label("grows like a power", size=th.SIZE_LABEL, color=th.INK_3),
             kit.label("the power wins", size=th.SIZE_LABEL, color=th.BAD)]
        rows = VGroup(*[VGroup(f, cc).arrange(RIGHT, buff=0.5, aligned_edge=DOWN)
                        for f, cc in zip((f1, f2, f3, f4), c)]).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        note = kit.prose(r"Heuristic, after Hauck and Donner (1977): as the data approach separation and "
                         r"$\hat\beta_1 \to \infty$, the Wald statistic can shrink towards zero.", size=th.SIZE_SMALL, color=th.INK_3, width=10.5)
        col = VGroup(rows, note).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Here is the reason, as intuition rather than proof. "
            "Let f be the number of failures in group 1, and let it shrink towards zero. "
            "The coefficient is about the log of 50 over f. "
            "It grows like a logarithm, which is slow. "
            "The standard error is dominated by one over the square root of f. "
            "It grows like a power, which is fast. "
            "Their ratio tends to zero. "
            "The general result is due to Hauck and Donner in 1977: as the data approach separation and the estimate runs off to infinity, the Wald statistic can shrink towards zero. "
            "Treat the slide as a heuristic, not a derivation."
        ) as t:
            self.steps(t, [
                ("Let f be", [FadeIn(rows[0])], 0.7),
                ("The coefficient is about", [FadeIn(rows[1])], 0.8),
                ("The standard error is", [FadeIn(rows[2])], 0.8),
                ("Their ratio", [FadeIn(rows[3])], 0.8),
                ("Hauck and Donner", [FadeIn(note)], 0.8),
            ])

    def hd_advice(self):
        self.slide("hd-advice", "What to report for a large coefficient",
                   book_section="s-asymptotic-inference-wald-score-and-likelihood-ratio")
        rows = kit.bullets([
            r"Use the likelihood ratio test, not Wald, when a coefficient is large.",
            r"Use a profile-likelihood interval; it follows the curve.",
            r"A Wald $p$-value on a huge coefficient is a warning, not a result.",
            r"The Wald statistic changes if you reparametrise; the likelihood ratio does not.",
        ], size=th.SIZE_BODY, width=11.5, marker_color=self.color)
        self.place(rows)
        with self.narrate(
            "So what should you report? "
            "For a large coefficient, use the likelihood ratio test instead of Wald. "
            "Build intervals from the profile likelihood, which follows the real curve. "
            "Treat a Wald p-value on a huge coefficient as a warning, not a result. "
            "And remember that the Wald statistic changes when you reparametrise the model, while the likelihood ratio does not."
        ) as t:
            for row, frag in zip(rows, ["For a large", "Build intervals", "Treat a Wald", "And remember"]):
                t.wait_until(frag)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.6)

    # Checking the fit -------------------------------------------------------------

    def grouped_fit(self):
        self.slide("grouped-fit", "With grouped counts, the deviance checks the fit",
                   book_section="s-what-the-deviance-can-and-cannot-check")
        rows = [[f"${int(d)}$", "$50$", f"${int(y)}$", f"${m:.2f}$"] for d, y, m in zip(DOSE, GY, GMU)]
        tab = kit.table(rows, header=["dose", "trials", "observed", "fitted"], align="r", size=th.SIZE_SMALL,
                        col_gap=0.6)
        f = kit.formula(r"D = 2\sum_i\Big[y_i\ln\frac{y_i}{\hat\mu_i} + (m_i - y_i)\ln\frac{m_i - y_i}{m_i - \hat\mu_i}\Big]",
                        size=th.SIZE_MATH_SMALL - 4)
        res = kit.prose(rf"$D = {GDEV:.2f}$ on $6 - 2 = 4$ degrees of freedom; $p = {GP:.2f}$.", size=th.SIZE_SMALL,
                        width=6.0)
        right = VGroup(f, res).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        group = VGroup(tab, right).arrange(RIGHT, buff=0.7)
        self.place(group)
        with self.narrate(
            "The last topic is checking a fit. "
            "Start with the easy case: grouped counts. "
            "Six doses of a drug are each tried on 50 subjects, and you record how many respond. "
            "Fit a logistic model in dose. "
            "The fitted counts follow the observed ones closely. "
            "The deviance adds up the gaps, using the binomial form. "
            f"Here it is {GDEV:.1f} on 4 degrees of freedom, so the p-value is {GP:.2f}. "
            "When every group is large, the deviance follows a chi-square, and works as a test of fit."
        ) as t:
            self.steps(t, [
                ("Six doses", [FadeIn(tab)], 1.2),
                ("The deviance adds", [Write(f)], 1.6),
                ("Here it is", [FadeIn(res)], 0.8),
            ])

    def binary_deviance(self):
        self.slide("binary-deviance", "With yes-or-no data, the deviance forgets the data",
                   book_section="s-what-the-deviance-can-and-cannot-check")
        d = kit.Derivation([
            r"D &= -2\sum\big[y_i\ln\hat p_i + (1-y_i)\ln(1-\hat p_i)\big]",
            r"&= -2\sum\big[y_i\hat\eta_i + \ln(1-\hat p_i)\big]",
            r"&= -2\sum\big[\hat p_i\hat\eta_i + \ln(1-\hat p_i)\big]",
        ], size=th.SIZE_MATH_SMALL, buff=0.45)
        why = kit.prose(r"The score equation gives $\sum y_i\mathbf{x}_i = \sum\hat p_i\mathbf{x}_i$, so "
                        r"$\sum y_i\hat\eta_i = \sum\hat p_i\hat\eta_i$.", size=th.SIZE_SMALL, color=th.INK_3,
                        width=11.0)
        res = kit.callout("result", r"$D$ depends on the data only through the fitted probabilities.", "undergrad",
                          width=9.5, size=th.SIZE_SMALL)
        col = VGroup(d, why, res).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "Take ungrouped yes-or-no data, with one trial for each observation. "
            "The saturated model has a log-likelihood of zero, so the deviance is minus two times the fitted log-likelihood. "
            "Write the log-likelihood in terms of the linear predictor. "
            "Use the fact from the start of the lecture. "
            "The score equation says the fitted probabilities reproduce the observed sums, weighted by each predictor. "
            "So the term with y can be replaced by the same term with the fitted probability. "
            "The deviance then depends on the data only through the fitted probabilities. "
            "Two datasets with the same fitted values have the same deviance, however badly the model fits either."
        ) as t:
            self.steps(t, [
                ("The saturated model", [d.show(0)], 1.2),
                ("Write the log-likelihood", [d.show(1)], 1.2),
                ("Use the fact", [FadeIn(why)], 0.8),
                ("So the term", [d.show(2)], 1.2),
                ("The deviance then", [FadeIn(res)], 0.8),
            ])

    def two_datasets(self):
        self.slide("two-datasets", "A right model and a wrong model, one deviance",
                   book_section="s-what-the-deviance-can-and-cannot-check")

        def card(head, color, info):
            h = kit.label(head, size=th.SIZE_LABEL, color=color, weight=SEMIBOLD)
            big = kit.formula(rf"D = {info['dev']:.1f}", size=th.SIZE_MATH, color=th.INK)
            sub = kit.prose(rf"from the fitted $\hat p$ alone: ${info['dev_p']:.1f}$", size=th.SIZE_SMALL,
                            color=th.INK_3, width=None)
            col = VGroup(h, big, sub).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
            panel = RoundedRectangle(width=col.width + 0.8, height=col.height + 0.7, corner_radius=0.12,
                                     fill_color=th.tint(color, 0.06), fill_opacity=1, stroke_color=color,
                                     stroke_width=2)
            col.move_to(panel)
            return VGroup(panel, col)

        a = card("model right: logit linear in x", self.color, BIN_OK)
        b = card("model wrong: a true x² effect", th.BAD, BIN_BAD)
        row = VGroup(a, b).arrange(RIGHT, buff=0.6)
        cap = kit.prose(r"Each has 600 points and $600 - 2 = 598$ degrees of freedom.", size=th.SIZE_SMALL,
                        color=th.INK_3, width=10.0)
        col = VGroup(row, cap).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "Here is a demonstration. "
            "Simulate 600 yes-or-no outcomes from a correct logistic model, and fit it. "
            f"The deviance is {BIN_OK['dev']:.0f}. "
            "Next, simulate 600 outcomes in which the log-odds has a strong squared term, and fit the same straight-line model, which is wrong. "
            f"The deviance is {BIN_BAD['dev']:.0f}. "
            "Both have 598 degrees of freedom. "
            "The correct model's deviance is well above 598, so a value near the degrees of freedom is not the target. "
            "The wrong model's is higher, but with yes-or-no data the deviance has no chi-square reference, so neither number tells you which model is wrong. "
            f"Recomputing the deviance from the fitted probabilities alone gives {BIN_OK['dev_p']:.0f} and {BIN_BAD['dev_p']:.0f}, the same numbers."
        ) as t:
            self.steps(t, [
                ("Simulate 600 yes-or-no outcomes from a correct", [FadeIn(a)], 1.0),
                ("Next, simulate", [FadeIn(b)], 1.0),
                ("Both have", [FadeIn(cap)], 0.7),
            ])

    def calibration(self):
        self.slide("calibration", "Check calibration instead",
                   book_section="s-what-the-deviance-can-and-cannot-check")

        def panel(info, color, title):
            ax = kit.axes([0, 1, 0.5], [0, 1, 0.5], width=4.3, height=4.0, x_numbers=[0, 1], y_numbers=[0, 1],
                          x_label=r"\text{fitted}")
            diag = DashedLine(ax.c2p(0, 0), ax.c2p(1, 1), color=th.INK_4, stroke_width=th.STROKE_HAIRLINE)
            pts = VGroup(*[Dot(ax.c2p(p, o), radius=0.09, color=color) for p, o in info["cal"]])
            ttl = kit.label(title, size=th.SIZE_LABEL, color=color, weight=SEMIBOLD).next_to(ax, UP, buff=0.25)
            return VGroup(ax, diag, pts, ttl), pts

        pa, pts_a = panel(BIN_OK, self.color, "model right")
        pb, pts_b = panel(BIN_BAD, th.BAD, "model wrong")
        row = VGroup(pa, pb).arrange(RIGHT, buff=1.0)
        cap = kit.prose(r"Ten groups of 60 points, ordered by fitted probability.", size=th.SIZE_SMALL, color=th.INK_3,
                        width=10.0)
        col = VGroup(row, cap).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "The standard advice is to group. "
            "Sort the points by fitted probability, cut them into ten groups, and compare the observed proportion in each group with the average fitted value. "
            "For the correct model, the ten points lie along the diagonal. "
            "For the wrong model, they do not. "
            f"The lowest group has a fitted value of {BIN_BAD['cal'][0][0]:.2f}, but {100 * BIN_BAD['cal'][0][1]:.0f} percent of its points are successes. "
            f"The fourth group has a fitted value of {BIN_BAD['cal'][3][0]:.2f}, and only {100 * BIN_BAD['cal'][3][1]:.0f} percent are. "
            "The check works because it looks at where the model is wrong, which a single deviance cannot do."
        ) as t:
            self.steps(t, [
                (None, [Create(pa[0]), Create(pb[0])], 0.9),
                ("Sort the points", [], 0.1),
                ("For the correct", [FadeIn(pts_a)], 1.0),
                ("For the wrong", [FadeIn(pts_b)], 1.0),
                ("The lowest group", [], 0.1),
                ("The fourth group", [], 0.1),
                ("The check works", [FadeIn(cap)], 0.7),
            ])

    def nested_still_works(self):
        self.slide("nested-works", "Nested comparisons still work",
                   book_section="s-what-the-deviance-can-and-cannot-check")
        pa = stats.chi2.sf(BIN_OK["lr"], 1)
        pb = stats.chi2.sf(BIN_BAD["lr"], 1)
        tab = kit.table([
            ["model right", f"${BIN_OK['lr']:.2f}$", f"${pa:.2f}$"],
            ["model wrong", f"${BIN_BAD['lr']:.1f}$", r"$< 10^{-40}$"],
        ], header=["data", r"LR for adding $x^2$", "p-value"], align=["l", "r", "r"], size=th.SIZE_SMALL, col_gap=0.7)
        note = kit.callout("result", r"A difference of deviances between nested models is a likelihood ratio "
                                     r"statistic. It stays valid for yes-or-no data.", "undergrad", width=10.0,
                           size=th.SIZE_SMALL)
        col = VGroup(tab, note).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "The deviance is still useful for a different job, the nested comparison from the postgraduate lecture. "
            "Add a squared term to the linear predictor, and compare the two deviances. "
            "That difference is a likelihood ratio statistic, and it needs no grouping. "
            f"For the correct model it is {BIN_OK['lr']:.2f}, with a p-value of {pa:.2f}: the extra term earns nothing. "
            f"For the wrong model it is {BIN_BAD['lr']:.0f}, far beyond any chi-square on one degree of freedom. "
            "So use calibration to see that a model is wrong, and nested deviance differences to see how to fix it."
        ) as t:
            self.steps(t, [
                ("Add a squared", [FadeIn(VGroup(tab.rules, *tab.cells[0]))], 0.8),
                ("For the correct", [FadeIn(VGroup(*tab.cells[1]))], 0.8),
                ("For the wrong", [FadeIn(VGroup(*tab.cells[2]))], 0.8),
                ("So use calibration", [FadeIn(note)], 0.8),
            ])

    def checklist(self):
        self.slide("checklist", "A checklist for fitting a GLM",
                   book_section="s-assumptions-and-when-they-fail")
        rows = kit.bullets([
            r"Choose the link for its meaning: logit for odds ratios, log for rates.",
            r"Check that fitted totals match observed totals.",
            r"Use Fisher scoring or Newton, and watch the log-likelihood rise.",
            r"For case-control data, report odds ratios, not risks.",
            r"Compare the Pearson statistic with its degrees of freedom.",
            r"For a large coefficient, use likelihood ratio and profile intervals.",
            r"Check binary fits by calibration in groups.",
        ], size=th.SIZE_SMALL, width=11.6, marker_color=self.color, buff=0.26)
        self.place(rows)
        with self.narrate(
            "Here is the practice in seven lines. "
            "Choose the link for its meaning: the logit for odds ratios, the log for rates. "
            "Check that the fitted totals match the observed totals. "
            "Fit by Fisher scoring or Newton, and watch the log-likelihood rise. "
            "For case-control data, report odds ratios, not risks. "
            "Compare the Pearson statistic with its degrees of freedom before you trust a Poisson p-value. "
            "For a large coefficient, use the likelihood ratio and profile intervals. "
            "And check binary fits by calibration in groups."
        ) as t:
            for row, frag in zip(rows, ["Choose the link", "Check that the fitted", "Fit by Fisher", "For case-control",
                                        "Compare the Pearson", "For a large coefficient", "And check binary"]):
                t.wait_until(frag)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.6)
