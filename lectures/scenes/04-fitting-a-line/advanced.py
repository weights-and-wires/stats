"""Chapter 4, advanced undergraduate tier: using a fitted line well.

A longer lecture that follows the undergraduate pages and their deep file.
It teaches what neither the undergraduate lecture (the model, the normal
equations, unbiasedness, Var = sigma^2/S_xx, the n - 2 divisor, the sum of
squares split, regression to the mean as z-hat = r z) nor the postgraduate
lecture (projection, the hat matrix, Gauss-Markov, conditional expectation,
R^2 as a cosine, leverage, attenuation) covers: uncertainty along the line,
calibration and inverse prediction, residual checks with simulated failures,
influence and deletion, regression to the mean in data with the symmetric
line, and what Gauss-Markov does not promise.

Numbers (checked with numpy and scipy):

- Sensor calibration, x = 0, 10, ..., 90 degrees C, y = 11.6, 53.9, 93.1,
  136.2, 175.8, 216.4, 256.1, 297.9, 339.8, 381.2 mV: x-bar = 45,
  S_xx = 8250, y-bar = 196.2. Slope 4.0921, intercept 12.0545,
  R^2 = 0.99995. Residuals -1.48 to 1.38. RSS = 7.108, sigma-hat = 0.9426,
  SE(slope) = 0.01038, SE(intercept) = 0.554, SE at x-bar = sigma/sqrt(n)
  = 0.298, corr(intercept, slope) = -0.843. t_{8,0.025} = 2.306, slope
  interval 4.092 +- 0.024 = 4.068 to 4.116; relative SE 0.25%, half-width
  0.58% of the slope.
- Half-widths t x SE: fitted mean 0.69 (x0 = 45), 1.28 (0 and 90), 3.77
  (200); one reading 2.28 (45), 2.52 (0 and 90), 4.35 (200). Fitted value
  at 200 is 830.5 mV. Invented bent curve y-hat - 0.012 (x - 90)^2
  gives 685.3 at 200 (145 mV below the line).
- Pivot simulation (seed 4401): 4000 refits with sigma = 0.9426;
  corr(b0, b1) = -0.833; 95.8% of refits lie within 2 SE at x = 0.
- Inverse prediction of 200 mV: x0-hat = 45.93; prediction SE 0.989 mV,
  / slope = 0.242 degrees, half-width 2.306 x 0.242 = 0.557. Regressing
  temperature on voltage gives 45.93 too (200 is near y-bar).
- Crowded design x_i = 1/i: SD of slope (sigma = 1) 1.20 at n = 10, 0.86 at
  100, 0.79 at 1000, 0.782 at 10^4; floor 1/sqrt(pi^2/6) = 0.780. Evenly
  spread on [0, 1]: 0.99, 0.34, 0.11, 0.035.
- y = x^2 at x = 1..5: fitted line 6x - 7, residuals 2, -1, -2, -1, 2,
  R^2 = 0.963.
- Residual pictures: curve (seed 4402), funnel (seed 4403), AR(1) drift
  (seed 4404), 40 points each.
- Coverage, 30 points on [0, 10], slope 2, 20,000 repetitions:
  independent equal variance (seed 4410) SD 0.102, mean SE 0.101, cover
  95.3%; independent with SD 0.2 to 4.2 (seed 4411) SD 0.166, SE 0.150,
  cover 93.0%; AR(1) phi = 0.8 (seed 4412) SD 0.236, SE 0.077, cover
  49.2%, mean slope 2.00 in each. Error paths for the picture: seed 4413.
  One funnel sample for the scatter: seed 4414.
- Deliveries, km 1, 1.5, ..., 4.5, 12 and minutes 11.6, 11.9, 14.8, 15.1,
  17.9, 17.6, 20.5, 21.2, 26.0: slope 2.890 on the eight town points,
  1.270 on all nine. Leverages 0.20, 0.17, 0.15, 0.13, 0.12, 0.11, 0.11,
  0.12, 0.892 (sum 2). Residuals of the nine-point fit -2.27, -2.61, -0.34,
  -0.68, 1.49, 0.55, 2.82, 2.88, -1.84. Four town residuals exceed 1.84 in size. Eight-point line at 12 km: 43.06;
  deleted residual -17.06 = -1.84 / 0.108. Cook's distance: 26.2 for the
  far point, at most 0.17 otherwise; h / (1 - h)^2 = 76.7. Mean squared
  residual 3.86; leave-one-out 37.09, of which 17.06^2 / 9 = 32.3.
- Retest (seed 4420): 1000 students, score = 60 + 10 (ability + luck) /
  sqrt(2) on each test. r = 0.493. Top tenth: 77.8 then 67.8 (line predicts
  68.2). Bottom tenth: 42.2 then 51.5. SDs 10.1 and 9.8. Slope of test 2
  on test 1: 0.478; test 1 on test 2: 0.507, drawn with slope 1/0.507 =
  1.97. SD of fitted values 4.82 = r x 9.78. Orthogonal slope 0.94; with
  test 2 out of 200 it is 3.21, or 1.60 on the original scale.
- Shrinkage, sigma = 1, S_xx = 10, beta_1 = 0.5: MSE 0.100 at lambda = 0,
  minimum 1/14 = 0.0714 at lambda = sigma^2/beta^2 = 4. Simulation (seed
  4441, 20,000 repetitions): 0.0999 and 0.0705.
- Midrange, n = 20 uniform errors on [-1, 1] (seed 4440, 20,000
  repetitions): mean variance 0.0167 (1/60), midrange 0.0043
  (2/(21 x 22) = 0.00433).
- Weighting, variances 1 and 4: equal weights 1.25; weights 4/5, 1/5 give
  16/25 + 4/25 = 0.80.
"""

from manim import *
from scipy import stats

import kit
from kit import theme as th

# Sensor calibration ------------------------------------------------------------

TEMP = np.arange(0.0, 91.0, 10.0)
VOLT = np.array([11.6, 53.9, 93.1, 136.2, 175.8, 216.4, 256.1, 297.9, 339.8, 381.2])
N_S = len(TEMP)
TB, VB = float(TEMP.mean()), float(VOLT.mean())
SXX = float(((TEMP - TB) ** 2).sum())
SYY = float(((VOLT - VB) ** 2).sum())
SXY = float(((TEMP - TB) * (VOLT - VB)).sum())
B1 = SXY / SXX
B0 = VB - B1 * TB
RESID = VOLT - B0 - B1 * TEMP
RSS = float((RESID**2).sum())
SIG = float(np.sqrt(RSS / (N_S - 2)))
SE_B1 = SIG / np.sqrt(SXX)
SE_B0 = SIG * np.sqrt(1 / N_S + TB**2 / SXX)
SE_MID = SIG / np.sqrt(N_S)
CORR01 = -TB * SIG**2 / SXX / (SE_B0 * SE_B1)
T8 = float(stats.t.ppf(0.975, N_S - 2))
CI_LO, CI_HI = B1 - T8 * SE_B1, B1 + T8 * SE_B1
R2_S = SXY**2 / (SXX * SYY)


def se_mean(x0):
    return SIG * np.sqrt(1 / N_S + (x0 - TB) ** 2 / SXX)


def se_pred(x0):
    return SIG * np.sqrt(1 + 1 / N_S + (x0 - TB) ** 2 / SXX)


READ = 200.0
X0_HAT = (READ - B0) / B1
X0_SE = se_pred(X0_HAT) / B1
X0_HW = T8 * X0_SE
X0_REV = TB + SXY / SYY * (READ - VB)  # temperature regressed on voltage


def bent(v):
    """An illustrative response that bends above 90 degrees."""
    return B0 + B1 * v - 0.012 * max(v - 90, 0) ** 2


def _pivot_sim():
    r = kit.rng(4401)
    Y = B0 + B1 * TEMP + SIG * r.standard_normal((4000, N_S))
    b1 = ((Y - Y.mean(1, keepdims=True)) * (TEMP - TB)).sum(1) / SXX
    b0 = Y.mean(1) - b1 * TB
    return b0, b1


PIV_B0, PIV_B1 = _pivot_sim()
PIV_CORR = float(np.corrcoef(PIV_B0, PIV_B1)[0, 1])


def sd_slope_inverse(n):
    x = 1 / np.arange(1, n + 1)
    return 1 / np.sqrt(((x - x.mean()) ** 2).sum())


def sd_slope_even(n):
    x = np.linspace(0, 1, n)
    return 1 / np.sqrt(((x - x.mean()) ** 2).sum())


FLOOR = 1 / np.sqrt(np.pi**2 / 6)

# Residual checks ---------------------------------------------------------------

SQ_X = np.arange(1.0, 6.0)
SQ_Y = SQ_X**2
SQ_FIT = np.polyfit(SQ_X, SQ_Y, 1)
SQ_RES = SQ_Y - np.polyval(SQ_FIT, SQ_X)
SQ_R2 = float(np.corrcoef(SQ_X, SQ_Y)[0, 1] ** 2)


def _line_resid(x, y):
    c = np.polyfit(x, y, 1)
    return y - np.polyval(c, x)


def _patterns():
    xs = np.linspace(0, 10, 40)
    r = kit.rng(4402)
    curve = _line_resid(xs, 2 + 0.3 * xs**2 + r.normal(0, 1.0, 40))
    r = kit.rng(4403)
    funnel = _line_resid(xs, 2 + xs + r.normal(0, 1, 40) * (0.2 + 0.5 * xs))
    r = kit.rng(4404)
    e = np.zeros(40)
    e[0] = r.standard_normal() / 0.6
    for k in range(1, 40):
        e[k] = 0.8 * e[k - 1] + r.standard_normal()
    drift = _line_resid(xs, 2 + xs + e)
    return xs, curve, funnel, drift


PAT_X, PAT_CURVE, PAT_FUNNEL, PAT_DRIFT = _patterns()


def _coverage(kind, seed, n=30, reps=20000, phi=0.8):
    r = kit.rng(seed)
    x = np.linspace(0, 10, n)
    xc = x - x.mean()
    if kind == "ar":
        e = np.zeros((reps, n))
        e[:, 0] = r.standard_normal(reps) / np.sqrt(1 - phi**2)
        for k in range(1, n):
            e[:, k] = phi * e[:, k - 1] + r.standard_normal(reps)
    elif kind == "het":
        e = r.standard_normal((reps, n)) * np.linspace(0.2, 4.2, n)
    else:
        e = r.standard_normal((reps, n)) / np.sqrt(1 - phi**2)
    y = 1 + 2 * x + e
    b1 = (y * xc).sum(1) / (xc**2).sum()
    b0 = y.mean(1) - b1 * x.mean()
    rss = ((y - b0[:, None] - b1[:, None] * x) ** 2).sum(1)
    se = np.sqrt(rss / (n - 2) / (xc**2).sum())
    cover = np.abs(b1 - 2) < stats.t.ppf(0.975, n - 2) * se
    return {"b1": b1, "sd": float(b1.std()), "se": float(se.mean()), "cover": float(cover.mean()),
            "mean": float(b1.mean())}


COV_IID = _coverage("iid", 4410)
COV_HET = _coverage("het", 4411)
COV_AR = _coverage("ar", 4412)


def _paths():
    r = kit.rng(4413)
    n = 30
    iid = r.standard_normal(n) / 0.6
    ar = np.zeros(n)
    ar[0] = r.standard_normal() / 0.6
    for k in range(1, n):
        ar[k] = 0.8 * ar[k - 1] + r.standard_normal()
    return iid, ar


PATH_IID, PATH_AR = _paths()


def _het_sample():
    r = kit.rng(4414)
    x = np.linspace(0, 10, 30)
    y = 1 + 2 * x + r.standard_normal(30) * np.linspace(0.2, 4.2, 30)
    return x, y


HX, HY = _het_sample()

# Influence: nine deliveries ------------------------------------------------------

DIST = np.array([1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 12.0])
MINS = np.array([11.6, 11.9, 14.8, 15.1, 17.9, 17.6, 20.5, 21.2, 26.0])


def _ols(x, y):
    xb = x.mean()
    b1 = ((x - xb) * (y - y.mean())).sum() / ((x - xb) ** 2).sum()
    return float(y.mean() - b1 * xb), float(b1)


D_B0, D_B1 = _ols(DIST, MINS)
E_B0, E_B1 = _ols(DIST[:-1], MINS[:-1])
N_D = len(DIST)
D_SXX = float(((DIST - DIST.mean()) ** 2).sum())
LEV = 1 / N_D + (DIST - DIST.mean()) ** 2 / D_SXX
D_RES = MINS - D_B0 - D_B1 * DIST
D_S2 = float((D_RES**2).sum() / (N_D - 2))
DEL_RES = D_RES / (1 - LEV)
COOK = D_RES**2 / (2 * D_S2) * LEV / (1 - LEV) ** 2
LOO = float(np.mean(DEL_RES**2))
TRAIN = float(np.mean(D_RES**2))
FAR_SHARE = float(DEL_RES[-1] ** 2 / N_D)
PRED8 = E_B0 + E_B1 * DIST[-1]

# Regression to the mean: a test and a retest -------------------------------------


def _retest():
    r = kit.rng(4420)
    n = 1000
    ability = r.standard_normal(n)
    t1 = 60 + 10 * (ability + r.standard_normal(n)) / np.sqrt(2)
    t2 = 60 + 10 * (ability + r.standard_normal(n)) / np.sqrt(2)
    return t1, t2


RT1, RT2 = _retest()
RT_R = float(np.corrcoef(RT1, RT2)[0, 1])
RT_TOP = RT1 >= np.quantile(RT1, 0.9)
RT_BOT = RT1 <= np.quantile(RT1, 0.1)
RT_B1, RT_B0 = (float(v) for v in np.polyfit(RT1, RT2, 1))
RT_C1, RT_C0 = (float(v) for v in np.polyfit(RT2, RT1, 1))  # test 1 on test 2
RT_FIT_SD = float(np.std(RT_B0 + RT_B1 * RT1, ddof=1))


def b_perp(x, y):
    sxx = ((x - x.mean()) ** 2).sum()
    syy = ((y - y.mean()) ** 2).sum()
    sxy = ((x - x.mean()) * (y - y.mean())).sum()
    return float(((syy - sxx) + np.sqrt((syy - sxx) ** 2 + 4 * sxy**2)) / (2 * sxy))


RT_PERP = b_perp(RT1, RT2)
RT_PERP2 = b_perp(RT1, 2 * RT2)  # test 2 marked out of 200

# What "best" does not promise ------------------------------------------------------

SH_SXX, SH_SIG, SH_BETA = 10.0, 1.0, 0.5


def sh_mse(lam):
    return (SH_SIG**2 * SH_SXX + lam**2 * SH_BETA**2) / (SH_SXX + lam) ** 2


SH_LAM = SH_SIG**2 / SH_BETA**2


def _shrink_sim():
    r = kit.rng(4441)
    xs = np.linspace(-1, 1, 10)
    xs = xs * np.sqrt(SH_SXX / (xs**2).sum())
    Y = SH_BETA * xs + SH_SIG * r.standard_normal((20000, 10))
    sxy = (Y * xs).sum(1)
    return float(((sxy / SH_SXX - SH_BETA) ** 2).mean()), float(((sxy / (SH_SXX + SH_LAM) - SH_BETA) ** 2).mean())


SH_SIM0, SH_SIM4 = _shrink_sim()


def _midrange():
    r = kit.rng(4440)
    Y = r.uniform(-1, 1, (20000, 20))
    return Y.mean(1), (Y.min(1) + Y.max(1)) / 2


MR_MEAN, MR_MID = _midrange()

# The narration quotes these values; stop the render if a change moves them.
_SPOKEN = {
    "B1": (B1, 3, "4.092"), "B0": (B0, 2, "12.05"), "SIG": (SIG, 2, "0.94"), "RSS": (RSS, 2, "7.11"),
    "SE_B1": (SE_B1, 4, "0.0104"), "SE_B0": (SE_B0, 2, "0.55"), "SE_MID": (SE_MID, 2, "0.30"),
    "CORR01": (CORR01, 2, "-0.84"), "PIV_CORR": (PIV_CORR, 2, "-0.83"), "T8": (T8, 3, "2.306"),
    "CI_LO": (CI_LO, 3, "4.068"), "CI_HI": (CI_HI, 3, "4.116"), "X0_HAT": (X0_HAT, 1, "45.9"),
    "X0_HW": (X0_HW, 2, "0.56"), "X0_SE": (X0_SE, 2, "0.24"), "R2_S": (R2_S, 5, "0.99995"),
    "SQ_R2": (SQ_R2, 2, "0.96"), "AR_SD": (COV_AR["sd"], 2, "0.24"), "AR_SE": (COV_AR["se"], 3, "0.077"),
    "HET_SD": (COV_HET["sd"], 3, "0.166"), "HET_SE": (COV_HET["se"], 3, "0.150"),
    "C_IID": (100 * COV_IID["cover"], 1, "95.3"), "C_HET": (100 * COV_HET["cover"], 1, "93.0"),
    "C_AR": (100 * COV_AR["cover"], 1, "49.2"), "E_B1": (E_B1, 2, "2.89"), "D_B1": (D_B1, 2, "1.27"),
    "LEV9": (LEV[-1], 2, "0.89"), "RES9": (D_RES[-1], 2, "-1.84"), "DEL9": (DEL_RES[-1], 1, "-17.1"),
    "PRED8": (PRED8, 1, "43.1"), "COOK9": (COOK[-1], 0, "26"), "LOO": (LOO, 1, "37.1"),
    "TRAIN": (TRAIN, 2, "3.86"), "FAR": (FAR_SHARE, 1, "32.3"), "RT_R": (RT_R, 2, "0.49"),
    "TOP1": (RT1[RT_TOP].mean(), 1, "77.8"), "TOP2": (RT2[RT_TOP].mean(), 1, "67.8"),
    "TOPP": (RT_B0 + RT_B1 * RT1[RT_TOP].mean(), 1, "68.2"), "BOT1": (RT1[RT_BOT].mean(), 1, "42.2"),
    "BOT2": (RT2[RT_BOT].mean(), 1, "51.5"), "SD1": (RT1.std(ddof=1), 1, "10.1"),
    "SD2": (RT2.std(ddof=1), 1, "9.8"), "FITSD": (RT_FIT_SD, 1, "4.8"), "RT_B1": (RT_B1, 2, "0.48"),
    "RT_REV": (1 / RT_C1, 2, "1.97"), "PERP": (RT_PERP, 2, "0.94"), "PERP2": (RT_PERP2 / 2, 2, "1.60"),
    "SH0": (sh_mse(0), 3, "0.100"), "SHMIN": (sh_mse(SH_LAM), 3, "0.071"), "SHS0": (SH_SIM0, 4, "0.0999"),
    "SHS4": (SH_SIM4, 4, "0.0705"), "MRM": (MR_MEAN.var(), 4, "0.0167"), "MRX": (MR_MID.var(), 4, "0.0043"),
    "FLOOR": (FLOOR, 2, "0.78"),
}
for _k, (_v, _d, _s) in _SPOKEN.items():
    assert f"{_v:.{_d}f}" == _s, f"{_k}: {_v:.{_d}f} != {_s}"


# Axes helpers ----------------------------------------------------------------


def _num(v: float, decimals: int) -> str:
    return f"{v:.{decimals}f}" if decimals else f"{int(round(v))}"


def lax(x_range, lo, hi, step, width, height, x_numbers=None, x_label=None, y_ticks=(), decimals=0,
        y_decimals=0, y_label=None):
    """Axes whose y-range may be negative.

    Manim draws the x-axis at y = 0. These axes run from 0 to `hi - lo`, so the
    baseline sits at the bottom; place points with `at`.
    """
    ax = kit.axes(x_range, [0, hi - lo, step], width=width, height=height, x_numbers=x_numbers,
                  x_label=x_label, decimals=decimals)
    ax.y0 = lo
    if x_range[0] < 0 < x_range[1]:
        # Manim puts the y-axis at x = 0; draw it at the left edge instead.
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
    top = ax.y_range[1]
    lo, hi = x_range
    return ax.plot(lambda v: float(np.clip(f(v) - ax.y0, 0, top)), x_range=[lo, hi, (hi - lo) / samples],
                   color=color, stroke_width=stroke)


def zero_line(ax, x_range):
    return DashedLine(at(ax, x_range[0], 0), at(ax, x_range[1], 0), color=th.INK_4, stroke_width=th.STROKE_HAIRLINE)


def stems(ax, xs, ys, color, radius=0.06):
    """Residual stems from zero, with a dot at each end."""
    g = VGroup()
    for x, y in zip(xs, ys):
        g.add(VGroup(Line(at(ax, x, 0), at(ax, x, y), color=color, stroke_width=2.5),
                     Dot(at(ax, x, y), radius=radius, color=color)))
    return g


def path_line(ax, xs, ys, color):
    pts = [at(ax, x, y) for x, y in zip(xs, ys)]
    line = VMobject(color=color, stroke_width=2.5)
    line.set_points_as_corners(pts)
    dots = VGroup(*[Dot(p, radius=0.045, color=color) for p in pts])
    return VGroup(line, dots)


def note(tex, color=th.INK_3, size=th.SIZE_LABEL, width=None):
    return kit.prose(tex, size=size, color=color, width=width)


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "Fitting a line, in practice. Given one measurement, what is your best guess at the other, and "
                "how far should you trust it?"
            )
        )
        self.recap()
        self.calibration_data()
        self.noise_and_slope()
        self.plan()
        # 1. Uncertainty along the line.
        self.intercept_far()
        self.pivot()
        self.mean_band()
        self.prediction_band()
        self.extrapolation()
        self.crowded_design()
        # 2. Calibration: the line read backwards.
        self.slope_interval()
        self.inverse_prediction()
        self.which_way()
        self.calibration_report()
        # 3. Residuals and broken assumptions.
        self.high_r2_curve()
        self.residual_patterns()
        self.dependent_errors()
        self.why_dependence()
        self.unequal_variance()
        self.coverage_three()
        self.remedies()
        # 4. One point that moves the line.
        self.deliveries()
        self.residuals_hide()
        self.leverage_bars()
        self.deleted_residual()
        self.cooks_distance()
        self.loo_shortcut()
        self.influence_response()
        # 5. Regression to the mean in data.
        self.retest()
        self.both_ends()
        self.fitted_spread()
        self.fallacy()
        self.two_lines()
        self.orthogonal()
        self.orthogonal_units()
        # 6. What "best" does not promise.
        self.gm_conditions()
        self.shrinkage()
        self.midrange()
        self.weighting()
        self.best_summary()
        self.checklist()
        self.closing_slide(
            [
                r"Bands widen away from $\bar x$; one reading adds its own noise.",
                r"An interval measures noise, not whether the model holds outside the data.",
                r"Dependence breaks the standard error; unequal variance bends it.",
                r"Leverage and deleted residuals expose what residuals hide.",
                r"Selected extremes regress: compare with an untreated group.",
            ],
            narration=(
                "Here is what to keep. "
                "The uncertainty of a fitted line is smallest at the centre of the data and grows away from it, "
                "and a single fresh reading adds its own noise on top. "
                "Every interval measures noise around the model, and none of them can tell you whether the model "
                "holds where you have no data. "
                "Dependent errors break the usual standard error, while unequal variance only bends it, so plot "
                "the residuals and know the order of your data. "
                "Leverage and deleted residuals expose the points that ordinary residuals hide. "
                "And when you select extremes on one noisy measurement, expect them to regress, and use an "
                "untreated comparison group before you claim an effect. "
                "The next chapter starts on the language this one kept needing: a fitted line is a guess, and "
                "calling a guess good means saying how it would behave on data you have not seen."
            ),
            stepping_up=(
                r"The postgraduate lecture recasts the line as a projection, proves Gauss-Markov, and shows why "
                r"leverage and $R^2$ are geometry."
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
                  r"The model $Y_i = \beta_0 + \beta_1 x_i + \varepsilon_i$; the normal equations; an unbiased "
                  r"slope with variance $\sigma^2/S_{xx}$; dividing by $n-2$; $\mathrm{SST} = \mathrm{SSR} + "
                  r"\mathrm{SSE}$; regression to the mean as $\hat z_y = r z_x$.")
        pg = card("Postgraduate lecture", th.tier_color("postgrad"),
                  r"Least squares as projection; the hat matrix; Pythagoras; Gauss-Markov; conditional "
                  r"expectation; $R^2$ as a squared cosine; leverage; measurement error in $x$.")
        me = card("This lecture", self.color,
                  r"Uncertainty along the line; calibration read backwards; residual checks by simulation; "
                  r"influence; regression to the mean in data; what ``best'' does not promise.",
                  filled=True)
        tallest = max(c[1].height for c in (ug, pg, me)) + 0.6
        for c in (ug, pg, me):
            c[0].stretch_to_fit_height(tallest)
            c[1].align_to(c[0], UP).shift(DOWN * 0.3)
        row = VGroup(ug, pg, me).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        foot = note(r"\textit{Basics unfamiliar? Watch the undergraduate slides on the normal equations, spreading "
                    r"the $x$'s, and $n-2$ first.}", width=12.6)
        col = VGroup(row, foot).arrange(DOWN, buff=0.35)
        self.place(col)
        with self.narrate(
            "Here is where this lecture sits. "
            "The undergraduate lecture covers the model for a line, the normal equations, why the slope "
            "estimate is unbiased, its variance of σ² over S x x, the n − 2 divisor, the split of the total sum "
            "of squares, and regression to the mean as a formula. "
            "The postgraduate lecture covers the geometry: least squares as a projection, the hat matrix, "
            "Pythagoras, the Gauss-Markov theorem, conditional expectation, R squared as a squared cosine, "
            "leverage, and measurement error in x. "
            "This lecture is new material. "
            "It is about using a fitted line well: how sure it is along its length, how to read it backwards, "
            "how to check it, and how it can mislead. "
            "If least squares is unfamiliar, watch three undergraduate slides first: least squares from the "
            "normal equations, precision comes from spreading the x's, and estimating σ². "
            "The next two slides rebuild the minimum with a fresh example."
        ) as t:
            t.wait_until("The undergraduate lecture covers")
            self.play(FadeIn(ug, shift=UP * 0.1), run_time=0.8)
            t.wait_until("The postgraduate lecture covers")
            self.play(FadeIn(pg, shift=UP * 0.1), run_time=0.8)
            t.wait_until("This lecture is new")
            self.play(FadeIn(me, shift=UP * 0.1), run_time=0.8)
            t.wait_until("If least squares")
            self.play(FadeIn(foot), run_time=0.7)

    def calibration_data(self):
        self.slide("calibration-data", "Ten baths, one line",
                   book_section="s-an-extended-example-calibrating-a-sensor")
        ax = kit.axes([0, 95, 10], [0, 400, 50], width=5.8, height=3.9, x_numbers=[0, 30, 60, 90],
                      y_numbers=[0, 100, 200, 300, 400], x_label=r"x\ (^\circ\mathrm{C})",
                      y_label=r"y\ (\mathrm{mV})")
        fit = kit.formula(r"\hat y = 12.05 + 4.092\,x", size=th.SIZE_MATH_SMALL, color=self.color)
        rax = lax([0, 95, 10], -2, 2, 1, width=5.0, height=2.3, x_numbers=[0, 30, 60, 90], y_ticks=[-1, 0, 1],
                  y_label=r"e_i\ (\mathrm{mV})")
        right = VGroup(fit, rax).arrange(DOWN, buff=0.6)
        group = VGroup(ax, right).arrange(RIGHT, buff=0.8)
        self.place(group)
        pts = kit.scatter(ax, TEMP, VOLT, color=th.INK, radius=0.07, opacity=1)
        line = ax.plot(lambda v: B0 + B1 * v, x_range=[0, 92], color=self.color, stroke_width=th.STROKE_CURVE)
        zl = zero_line(rax, [0, 95])
        st = stems(rax, TEMP, RESID, self.color)
        with self.narrate(
            "Start with a fresh example. "
            "A temperature sensor turns heat into a voltage. "
            "To calibrate it, you hold it in ten water baths at known temperatures, from 0 to 90 degrees, and "
            "record its output in millivolts. "
            "You set the temperatures, so they are fixed and known, and the noise sits in the voltage. "
            "Least squares gives an intercept of 12.05 millivolts. "
            "The slope is 4.092 millivolts per degree. "
            "On this scale the points sit on the line. "
            "Magnify the residuals, and they scatter between about minus 1.5 and plus 1.4 millivolts, with no pattern."
        ) as t:
            self.play(Create(ax), run_time=0.8)
            t.wait_until("To calibrate it")
            self.play(LaggedStart(*[FadeIn(p, scale=0.5) for p in pts], lag_ratio=0.15), run_time=1.4)
            t.wait_until("Least squares gives")
            self.play(Create(line), Write(fit), run_time=1.2)
            t.wait_until("Magnify the residuals")
            self.play(Create(rax), Create(zl), run_time=0.7)
            self.play(LaggedStart(*[FadeIn(s) for s in st], lag_ratio=0.1), run_time=1.2)

    def noise_and_slope(self):
        self.slide("noise-and-slope", "The noise sets every standard error", book_section="s-estimating-sigma-2")
        d = kit.Derivation([
            r"\operatorname{RSS} &= \textstyle\sum_i e_i^2 = 7.11",
            r"\hat\sigma &= \sqrt{\operatorname{RSS}/(n-2)} = \sqrt{7.11/8} = 0.94\ \mathrm{mV}",
            r"\widehat{\operatorname{SE}}(\hat\beta_1) &= \hat\sigma/\sqrt{S_{xx}} = 0.94/\sqrt{8250} "
            r"= 0.0104",
        ])
        foot = note(r"Both are derived in the undergraduate lecture: the slides on spreading the $x$'s and on "
                    r"the $n-2$ divisor.", width=11.0)
        col = VGroup(d, foot).arrange(DOWN, buff=0.6, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Two facts from the undergraduate lecture carry everything that follows. "
            "The first is the size of the noise. "
            "Square the ten residuals and add them: the residual sum of squares is 7.11. "
            "Divide by n − 2, which is 8, and take the square root: σ hat is 0.94 millivolts. "
            "The second is the standard error of the slope, σ hat over the root of S x x. "
            "The temperatures are spread widely, so S x x is 8250. "
            "That makes the standard error of the slope 0.0104 millivolts per degree. "
            "If either formula is unfamiliar, the undergraduate slides on spreading the x's and on the n − 2 "
            "divisor derive them."
        ) as t:
            t.wait_until("Square the ten")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("Divide by n")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("The second is")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("If either formula")
            self.play(FadeIn(foot), run_time=0.7)

    def plan(self):
        self.slide("plan", "Six practical questions", book_section="s-what-you-already-know")
        rows = kit.bullets(
            [
                r"How sure is the line at each $x$, and beyond the data?",
                r"How do you read a fitted line backwards, to use an instrument?",
                r"What do residuals reveal, and what breaks when errors are dependent?",
                r"How can one point move the line without a large residual?",
                r"What does regression to the mean look like in real data?",
                r"What does ``best'' in Gauss-Markov not promise?",
            ],
            size=th.SIZE_BODY, width=11.8, marker_color=self.color, buff=0.3,
        )
        self.place(rows)
        with self.narrate(
            "Six practical questions organise the rest of the lecture. "
            "First, how sure is the fitted line at each value of x, and what happens beyond the data? "
            "Second, how do you read a fitted line backwards, which is how every calibrated instrument is used? "
            "Third, what do the residuals reveal, and what breaks when the errors are dependent or unequal? "
            "Fourth, how can one point move the whole line without showing a large residual? "
            "Fifth, what does regression to the mean look like in real data, and is there a line that treats "
            "x and y alike? "
            "Sixth, what does the word best in the Gauss-Markov theorem not promise?"
        ) as t:
            for row, frag in zip(rows, ["First, how", "Second, how", "Third, what", "Fourth, how", "Fifth, what",
                                        "Sixth, what"]):
                t.wait_until(frag)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.6)

    # 1. Uncertainty along the line ---------------------------------------------

    def intercept_far(self):
        self.slide("intercept-far", "The intercept is a long reach",
                   book_section="s-the-rest-of-the-sampling-theory")
        ax = kit.axes([-5, 95, 5], [0, 2.2, 1], width=11.0, height=1.3, show_y_axis=False,
                      x_numbers=[0, 15, 30, 45, 60, 75, 90], x_label=r"x\ (^\circ\mathrm{C})")
        f = kit.formula(r"\operatorname{Var}(\hat\beta_0) = \sigma^2\Big(\frac1n + \frac{\bar x^2}{S_{xx}}\Big)",
                        size=th.SIZE_MATH_SMALL)
        tab = kit.table(
            [
                [r"fitted value at $\bar x = 45$", r"$\hat\sigma/\sqrt{n}$", "$0.30$ mV"],
                [r"intercept, at $x = 0$", r"$\hat\sigma\sqrt{1/n + \bar x^2/S_{xx}}$", "$0.55$ mV"],
            ],
            header=["", "standard error", "value"], align=["l", "l", "r"], size=th.SIZE_SMALL,
        )
        col = VGroup(ax, f, tab).arrange(DOWN, buff=0.55)
        self.place(col)
        dots = kit.dots_on_axis(ax, TEMP, color=th.INK, radius=0.08, y=0.4)
        mid = Dot(ax.c2p(TB, 0.4), radius=0.11, color=self.color)
        mtag = kit.math_label(r"\bar x", color=self.color).next_to(mid, UP, buff=0.15)
        reach = Arrow(ax.c2p(TB, 1.75), ax.c2p(0, 1.75), buff=0, color=th.ORANGE, stroke_width=4,
                      max_tip_length_to_length_ratio=0.06)
        rtag = kit.math_label(r"45^\circ\mathrm{C}", color=th.ORANGE).next_to(reach, UP, buff=0.1)
        with self.narrate(
            "Start with the intercept, the fitted voltage at zero degrees. "
            "The undergraduate lecture gave the variance of the slope, but not of the intercept. "
            "Write the intercept as y bar minus the slope times x̄. "
            "The sample mean and the slope are uncorrelated, so their variances add, giving σ² times one over n "
            "plus x̄ squared over S x x. "
            "At the centre of the data, 45 degrees, a fitted value has standard error 0.30 millivolts. "
            "The intercept sits 45 degrees away, at the edge of the data. "
            "Its standard error almost doubles, to 0.55. "
            "The further a fitted value is from x̄, the less the data pin it down."
        ) as t:
            self.play(Create(ax), LaggedStart(*[FadeIn(d, scale=0.5) for d in dots], lag_ratio=0.1), run_time=1.2)
            t.wait_until("Write the intercept")
            self.play(Write(f), run_time=1.2)
            t.wait_until("At the centre")
            self.play(FadeIn(mid, scale=0.5), FadeIn(mtag), FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])),
                      FadeIn(VGroup(*tab.cells[1])), run_time=0.9)
            t.wait_until("The intercept sits")
            self.play(GrowArrow(reach), FadeIn(rtag), run_time=0.9)
            t.wait_until("Its standard error almost")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.7)

    def _gap_axes(self, width=7.4, height=4.0):
        return lax([-10, 100, 10], -2.4, 2.4, 1, width=width, height=height,
                   x_numbers=[0, 20, 40, 60, 80, 100], x_label=r"x\ (^\circ\mathrm{C})", y_ticks=[-2, -1, 0, 1, 2],
                   y_label=r"\text{refit} - \hat y\ (\mathrm{mV})")

    def _gap_lines(self, ax, k=40, opacity=0.55):
        g = VGroup()
        for b0, b1 in zip(PIV_B0[:k], PIV_B1[:k]):
            g.add(Line(at(ax, -8, (b0 - B0) + (b1 - B1) * -8), at(ax, 98, (b0 - B0) + (b1 - B1) * 98),
                       color=self.color, stroke_width=1.8, stroke_opacity=opacity))
        return g

    def pivot(self):
        self.slide("pivot", "Refitted lines pivot about the centre", book_section="s-the-rest-of-the-sampling-theory")
        ax = self._gap_axes()
        side = VGroup(
            kit.formula(r"\operatorname{Cov}(\hat\beta_0, \hat\beta_1) = -\frac{\bar x\,\sigma^2}{S_{xx}}",
                        size=th.SIZE_MATH_SMALL),
            kit.prose(r"Correlation: $-0.84$ from the formula, $-0.83$ in $4000$ simulated calibrations.",
                      size=th.SIZE_SMALL, width=4.4),
            kit.prose(r"Too steep $\Rightarrow$ too low at $x = 0$.", size=th.SIZE_SMALL, width=4.4,
                      color=th.INK_3),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        zl = zero_line(ax, [-10, 100])
        lines = self._gap_lines(ax)
        waist = Dot(at(ax, TB, 0), radius=0.08, color=th.INK)
        wtag = kit.math_label(r"\bar x = 45", color=th.INK).next_to(at(ax, TB, -2.0), UP, buff=0.05)
        with self.narrate(
            "To see why, repeat the calibration in a simulation. "
            "Keep the same ten temperatures, draw fresh noise with σ equal to 0.94, and refit, four thousand "
            "times. "
            "Each line here is one refit, drawn as its gap from the fitted line. "
            "The lines cross in a narrow waist near 45 degrees, the mean temperature, and fan out towards both "
            "ends. "
            "A line that comes out too steep must come out too low at zero, to still pass near the centre. "
            "So the intercept and the slope are negatively correlated, with covariance minus x̄ σ² over S x x. "
            "For these baths the correlation is minus 0.84. "
            "The simulation gives minus 0.83."
        ) as t:
            self.play(Create(ax), Create(zl), run_time=0.8)
            t.wait_until("Each line here")
            self.play(LaggedStart(*[Create(l) for l in lines], lag_ratio=0.08), run_time=3.0)
            t.wait_until("The lines cross")
            self.play(FadeIn(waist, scale=0.5), FadeIn(wtag), run_time=0.6)
            t.wait_until("A line that comes")
            self.play(FadeIn(side[2]), run_time=0.6)
            t.wait_until("So the intercept")
            self.play(Write(side[0]), run_time=1.0)
            t.wait_until("For these baths")
            self.play(FadeIn(side[1]), run_time=0.7)

    def mean_band(self):
        self.slide("mean-band", "A band for the fitted mean", book_section="s-the-rest-of-the-sampling-theory")
        ax = self._gap_axes()
        side = VGroup(
            kit.formula(r"\operatorname{Var}\big(\hat\mu(x_0)\big) = \sigma^2\Big(\frac1n + "
                        r"\frac{(x_0 - \bar x)^2}{S_{xx}}\Big)", size=th.SIZE_MATH_SMALL),
            kit.prose(r"$\tfrac1n$: the height of the line. $(x_0-\bar x)^2/S_{xx}$: its tilt.",
                      size=th.SIZE_SMALL, width=4.6),
            kit.prose(r"$\pm 2$ standard errors hold about 96 in 100 refits at $x = 0$.", size=th.SIZE_SMALL,
                      width=4.6, color=th.INK_3),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.5)
        self.place(group)
        zl = zero_line(ax, [-10, 100])
        lines = self._gap_lines(ax, opacity=0.25)
        up = lplot(ax, lambda v: 2 * se_mean(v), [-10, 100], th.ORANGE, stroke=3.5)
        dn = lplot(ax, lambda v: -2 * se_mean(v), [-10, 100], th.ORANGE, stroke=3.5)
        tag = kit.math_label(r"\pm 2\,\widehat{\operatorname{SE}}", color=th.ORANGE).next_to(
            at(ax, 100, 2 * se_mean(100)), UP, buff=0.12).shift(LEFT * 0.4)
        self.add(ax, zl, lines)
        with self.narrate(
            "The waist has a formula. "
            "The fitted mean at a temperature x₀ is y bar plus the slope times the distance of x₀ from x̄. "
            "Those two pieces are uncorrelated, so its variance is σ² times one over n, plus the squared "
            "distance from x̄ over S x x. "
            "The first term is the uncertainty in the height of the line. "
            "The second is the uncertainty in its tilt, and it grows with the square of the distance from the "
            "centre. "
            "Draw two standard errors either side, and the band hugs the simulated lines: narrow at 45 degrees, "
            "and widening towards both ends."
        ) as t:
            t.wait_until("The fitted mean")
            self.play(Write(side[0]), run_time=1.4)
            t.wait_until("The first term")
            self.play(FadeIn(side[1]), run_time=0.7)
            t.wait_until("Draw two standard")
            self.play(Create(up), Create(dn), FadeIn(tag), run_time=1.4)
            self.play(FadeIn(side[2]), run_time=0.6)

    def prediction_band(self):
        self.slide("prediction-band", "One reading adds its own noise",
                   book_section="s-the-rest-of-the-sampling-theory")
        ax = kit.axes([-20, 200, 20], [0, 5, 1], width=7.0, height=3.7, x_numbers=[0, 40, 80, 120, 160, 200],
                      y_numbers=[0, 1, 2, 3, 4, 5], x_label=r"x_0\ (^\circ\mathrm{C})",
                      y_label=r"\text{half-width (mV)}")
        f = kit.formula(r"\operatorname{Var}\big(Y_0 - \hat\mu(x_0)\big) = \sigma^2\Big(1 + \frac1n + "
                        r"\frac{(x_0-\bar x)^2}{S_{xx}}\Big)", size=th.SIZE_MATH_SMALL)
        tab = kit.table(
            [["$45$", "$0.69$", "$2.28$"], ["$90$", "$1.28$", "$2.52$"], ["$200$", "$3.77$", "$4.35$"]],
            header=[r"$x_0$", "mean", "one reading"], align="r", size=th.SIZE_SMALL,
        )
        right = VGroup(tab).arrange(DOWN)
        row = VGroup(ax, right).arrange(RIGHT, buff=0.7)
        col = VGroup(f, row).arrange(DOWN, buff=0.45)
        self.place(col)
        # Data range shading.
        shade = Rectangle(width=ax.c2p(90, 0)[0] - ax.c2p(0, 0)[0], height=ax.c2p(0, 5)[1] - ax.c2p(0, 0)[1],
                          fill_color=th.SUNK, fill_opacity=1, stroke_width=0)
        shade.move_to((ax.c2p(0, 0) + ax.c2p(90, 5)) / 2).set_z_index(-2)
        stag = kit.label("baths", size=th.SIZE_LABEL, color=th.INK_3).move_to(ax.c2p(45, 4.6))
        m = ax.plot(lambda v: T8 * se_mean(v), x_range=[-20, 200], color=self.color, stroke_width=th.STROKE_CURVE)
        p = ax.plot(lambda v: T8 * se_pred(v), x_range=[-20, 200], color=th.ORANGE, stroke_width=th.STROKE_CURVE)
        mtag = kit.math_label(r"\text{mean}", color=self.color).next_to(ax.c2p(150, T8 * se_mean(150)), DR,
                                                                      buff=0.08)
        ptag = kit.math_label(r"\text{one reading}", color=th.ORANGE).next_to(ax.c2p(110, T8 * se_pred(110)), UL,
                                                                             buff=0.08)
        with self.narrate(
            "A calibration is used one reading at a time, so the useful question is about a single fresh "
            "reading, not the mean. "
            "A fresh reading carries its own error, independent of the fit, which adds a one inside the bracket. "
            "The plot shows the half-widths of the two 95 percent intervals, using the t multiplier for 8 "
            "degrees of freedom. "
            "At 45 degrees, the band for the mean is plus or minus 0.69 millivolts. "
            "The band for one reading is plus or minus 2.28. "
            "Inside the range of the baths, the reading's own noise dominates. "
            "Both grow away from the centre. "
            "At 200 degrees, the band for the mean reaches 3.77. "
            "For one reading it reaches 4.35."
        ) as t:
            self.play(Create(ax), FadeIn(shade), FadeIn(stag), run_time=0.8)
            t.wait_until("A fresh reading")
            self.play(Write(f), run_time=1.3)
            t.wait_until("The plot shows")
            self.play(Create(m), FadeIn(mtag), Create(p), FadeIn(ptag), run_time=1.4)
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.5)
            t.wait_until("At 45 degrees")
            self.play(FadeIn(VGroup(*tab.cells[1][:2])), run_time=0.5)
            t.wait_until("The band for one")
            self.play(FadeIn(tab.cells[1][2]), run_time=0.5)
            t.wait_until("Both grow")
            self.play(FadeIn(VGroup(*tab.cells[2])), FadeIn(VGroup(*tab.cells[3])), run_time=0.7)

    def extrapolation(self):
        self.slide("extrapolation", "The band measures noise, not the model",
                   book_section="s-the-rest-of-the-sampling-theory")
        ax = kit.axes([0, 210, 30], [0, 900, 100], width=7.4, height=4.0, x_numbers=[0, 30, 60, 90, 120, 150, 180, 210],
                      y_numbers=[0, 300, 600, 900], x_label=r"x\ (^\circ\mathrm{C})", y_label=r"y\ (\mathrm{mV})")
        side = VGroup(
            kit.prose(r"At $200^\circ$C the line says $830 \pm 4.4$ mV.", size=th.SIZE_SMALL, width=4.3),
            kit.prose(r"Every number in that interval came from baths between $0$ and $90^\circ$C.",
                      size=th.SIZE_SMALL, width=4.3),
            kit.prose(r"Orange: an invented bend the data cannot rule out.", size=th.SIZE_SMALL, width=4.3,
                      color=th.ORANGE),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        pts = kit.scatter(ax, TEMP, VOLT, color=th.INK, radius=0.06, opacity=1)
        inside = ax.plot(lambda v: B0 + B1 * v, x_range=[0, 90], color=self.color, stroke_width=th.STROKE_CURVE)
        outside = DashedLine(ax.c2p(90, B0 + B1 * 90), ax.c2p(205, B0 + B1 * 205), color=self.color,
                             stroke_width=th.STROKE_CURVE)
        curve = ax.plot(bent, x_range=[90, 205], color=th.ORANGE, stroke_width=3.5)
        mark = Dot(ax.c2p(200, B0 + B1 * 200), radius=0.08, color=self.color)
        gap = DoubleArrow(ax.c2p(200, B0 + B1 * 200), ax.c2p(200, bent(200)), buff=0.05, color=th.BAD,
                          stroke_width=3, tip_length=0.12)
        with self.narrate(
            "Push the line to 200 degrees, more than twice the hottest bath. "
            "The formula still gives an answer: 830 millivolts, plus or minus 4.4. "
            "That interval is right if the sensor stays linear out there. "
            "But every number inside it came from baths between 0 and 90 degrees. "
            "Suppose the response bends beyond the hottest bath, as this invented orange curve does. "
            "Then the true reading could sit far outside the band, and nothing in the data would warn you. "
            "A prediction interval measures the noise around the model. "
            "It cannot measure whether the model holds where you have no data."
        ) as t:
            self.play(Create(ax), FadeIn(pts), Create(inside), run_time=1.0)
            self.play(Create(outside), run_time=0.8)
            t.wait_until("The formula still")
            self.play(FadeIn(mark, scale=0.5), FadeIn(side[0]), run_time=0.7)
            t.wait_until("But every number")
            self.play(FadeIn(side[1]), run_time=0.7)
            t.wait_until("Suppose the response bends")
            self.play(Create(curve), FadeIn(side[2]), run_time=1.2)
            self.play(GrowFromCenter(gap), run_time=0.6)

    def crowded_design(self):
        self.slide("crowded-design", "More data does not always help", book_section="s-when-is-the-slope-consistent")
        ax = kit.axes([1, 4, 1], [0, 1.4, 0.2], width=6.6, height=3.8,
                      y_numbers=[0, 0.4, 0.8, 1.2], decimals=1, y_label=r"\operatorname{SD}(\hat\beta_1)/\sigma")
        nums = VGroup(*[kit.math_label(s, size=th.SIZE_LABEL - 2).next_to(ax.c2p(v, 0), DOWN, buff=0.16)
                        for v, s in [(1, "10"), (2, "100"), (3, "1000"), (4, "10^4")]])
        nl = kit.math_label("n", color=th.INK_3).next_to(ax.c2p(4, 0), DOWN, buff=0.55).align_to(ax.c2p(4, 0), RIGHT)
        ax.add(nums, nl)
        side = VGroup(
            kit.prose(r"Evenly spread on $[0, 1]$: $S_{xx}$ grows like $n/12$.", size=th.SIZE_SMALL, width=4.6,
                      color=th.ORANGE),
            kit.prose(r"$x_i = 1/i$: $S_{xx} \to \pi^2/6 \approx 1.64$, so the SD stops at $0.78\,\sigma$.",
                      size=th.SIZE_SMALL, width=4.6, color=self.color),
            kit.prose(r"More data helps only if it adds spread in $x$.", size=th.SIZE_SMALL, width=4.6,
                      color=th.INK_3),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        even = ax.plot(lambda u: float(sd_slope_even(int(round(10**u)))), x_range=[1, 4, 0.02], color=th.ORANGE,
                       stroke_width=th.STROKE_CURVE)
        inv = ax.plot(lambda u: float(sd_slope_inverse(int(round(10**u)))), x_range=[1, 4, 0.02],
                      color=self.color, stroke_width=th.STROKE_CURVE)
        floor = DashedLine(ax.c2p(1, FLOOR), ax.c2p(4, FLOOR), color=th.INK_4, stroke_width=2)
        ftag = kit.math_label(r"0.78", color=th.INK_3).next_to(ax.c2p(4, FLOOR), UP, buff=0.08).shift(LEFT * 0.3)
        with self.narrate(
            "The variance of the slope is σ² over S x x, so what matters is whether S x x keeps growing. "
            "Spread n points evenly between 0 and 1, and S x x grows in proportion to n. "
            "The slope's standard deviation then falls like one over root n. "
            "Crowd the design instead: put the i-th point at one over i. "
            "The points pile up near zero, and each adds almost nothing to S x x. "
            "S x x stops growing at pi squared over 6, about 1.64. "
            "The slope's standard deviation levels off at 0.78 σ, and a million observations would not take it "
            "lower. "
            "More data helps only if it adds spread in x."
        ) as t:
            self.play(Create(ax), run_time=0.8)
            t.wait_until("Spread n points")
            self.play(Create(even), FadeIn(side[0]), run_time=1.4)
            t.wait_until("Crowd the design")
            self.play(Create(inv), run_time=1.4)
            t.wait_until("S x x stops")
            self.play(Create(floor), FadeIn(ftag), FadeIn(side[1]), run_time=0.9)
            t.wait_until("More data helps")
            self.play(FadeIn(side[2]), run_time=0.6)

    # 2. Calibration ----------------------------------------------------------------

    def slope_interval(self):
        self.slide("slope-interval", "An interval for the sensitivity",
                   book_section="s-an-extended-example-calibrating-a-sensor")
        d = kit.Derivation([
            r"t_{8,\,0.025} &= 2.306",
            r"\hat\beta_1 \pm t\,\widehat{\operatorname{SE}} &= 4.092 \pm 2.306 \times 0.0104",
            r"&= 4.092 \pm 0.024 = (4.068,\ 4.116)",
        ])
        ax = kit.axes([4.06, 4.12, 0.01], [0, 1, 1], width=8.0, height=0.5, show_y_axis=False,
                      x_numbers=[4.06, 4.08, 4.10, 4.12], decimals=2, x_label=r"\beta_1\ (\mathrm{mV}/^\circ\mathrm{C})")
        foot = note(r"Exact for normal errors; the confidence-interval chapter builds the $t$ multiplier.",
                    width=None)
        col = VGroup(d, ax, foot).arrange(DOWN, buff=0.55)
        self.place(col)
        bar = Line(ax.c2p(CI_LO, 0.5), ax.c2p(CI_HI, 0.5), color=self.color, stroke_width=9)
        dot = Dot(ax.c2p(B1, 0.5), radius=0.1, color=th.INK)
        with self.narrate(
            "The first number a calibration reports is the sensitivity: the slope, in millivolts per degree. "
            "Its 95 percent interval is the slope, plus or minus a t multiplier times its standard error. "
            "With ten baths and two fitted parameters, the t distribution has 8 degrees of freedom, and the "
            "multiplier is 2.306. "
            "The half-width is 0.024. "
            "So the sensitivity lies between 4.068 and 4.116 millivolts per degree. "
            "That half-width is about 0.6 percent of the slope. "
            "The multiplier is exact when the errors are normal, and the chapter on confidence intervals builds "
            "it. "
            "What made the interval this narrow is the design: baths spread across the whole working range."
        ) as t:
            t.wait_until("With ten baths")
            self.play(d.show(0), run_time=0.9)
            t.wait_until("The half-width")
            self.play(d.show(1), run_time=0.9)
            t.wait_until("So the sensitivity")
            self.play(d.show(2), Create(ax), run_time=1.0)
            self.play(Create(bar), FadeIn(dot, scale=0.5), run_time=0.8)
            t.wait_until("The multiplier is exact")
            self.play(FadeIn(foot), run_time=0.6)

    def inverse_prediction(self):
        self.slide("inverse-prediction", "Reading the line backwards",
                   book_section="s-an-extended-example-calibrating-a-sensor")
        ax = kit.axes([42, 50, 1], [185, 215, 5], width=6.0, height=4.0, x_numbers=[42, 44, 46, 48, 50],
                      y_numbers=[185, 195, 205, 215], x_label=r"x\ (^\circ\mathrm{C})", y_label=r"y\ (\mathrm{mV})")
        d = kit.Derivation([
            r"\hat x_0 &= (200 - 12.05)/4.092 = 45.93",
            r"\widehat{\operatorname{SE}} &\approx 0.99\ \mathrm{mV} / 4.092 = 0.24^\circ\mathrm{C}",
            r"\hat x_0 &\pm 2.306 \times 0.24 = 45.9 \pm 0.56",
        ], size=th.SIZE_MATH_SMALL)
        foot = note(r"First-order: safe because the slope's SE is only $0.25\%$ of the slope.", width=5.4)
        side = VGroup(d, foot).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        line = ax.plot(lambda v: B0 + B1 * v, x_range=[42.5, 49.5], color=self.color, stroke_width=th.STROKE_CURVE)
        hw = T8 * se_pred(X0_HAT)
        band = Polygon(ax.c2p(42, READ - hw), ax.c2p(42, READ + hw), ax.c2p(X0_HAT + X0_HW, READ + hw),
                       ax.c2p(X0_HAT - X0_HW, READ - hw), fill_color=th.ORANGE, fill_opacity=0.18, stroke_width=0)
        level = DashedLine(ax.c2p(42, READ), ax.c2p(X0_HAT, READ), color=th.ORANGE, stroke_width=2.5)
        drop = DashedLine(ax.c2p(X0_HAT, READ), ax.c2p(X0_HAT, 185), color=th.ORANGE, stroke_width=2.5)
        shadow = Line(ax.c2p(X0_HAT - X0_HW, 186.2), ax.c2p(X0_HAT + X0_HW, 186.2), color=th.ORANGE,
                      stroke_width=9)
        rtag = kit.math_label(r"200 \pm 2.28", color=th.ORANGE).next_to(ax.c2p(42, READ + hw), UR, buff=0.1)
        with self.narrate(
            "In service, the sensor reads 200 millivolts, and you want the temperature. "
            "Solve the fitted line for x: 200 minus the intercept, divided by the slope, gives 45.9 degrees. "
            "Its uncertainty comes mostly from the fresh reading's own noise. "
            "The prediction standard error at that temperature is 0.99 millivolts. "
            "Divide by the slope to convert it into degrees: 0.24. "
            "Multiply by the t multiplier, and a rough 95 percent band is 45.9 plus or minus 0.56 degrees. "
            "In the picture, a band around the reading meets the line, and its shadow on the temperature axis "
            "is the interval. "
            "The approximation is first order: it ignores the extra error from dividing by an estimated slope. "
            "That is safe here, because the slope's standard error is a quarter of a percent of the slope."
        ) as t:
            self.play(Create(ax), Create(line), run_time=1.0)
            t.wait_until("Solve the fitted")
            self.play(Create(level), Create(drop), d.show(0), run_time=1.2)
            t.wait_until("Divide by the slope")
            self.play(d.show(1), run_time=0.9)
            t.wait_until("Multiply by the t")
            self.play(d.show(2), run_time=0.9)
            t.wait_until("In the picture")
            self.play(FadeIn(band), FadeIn(rtag), run_time=0.8)
            self.play(Create(shadow), run_time=0.7)
            t.wait_until("The approximation is first")
            self.play(FadeIn(foot), run_time=0.6)

    def which_way(self):
        self.slide("which-way", "Fit the direction the noise runs",
                   book_section="s-an-extended-example-calibrating-a-sensor")

        def box(head, body, color):
            h = kit.label(head, size=th.SIZE_SMALL, color=color, weight=SEMIBOLD)
            b = kit.label(body, size=th.SIZE_LABEL, color=th.INK_3)
            col = VGroup(h, b).arrange(DOWN, buff=0.15)
            panel = RoundedRectangle(width=col.width + 0.6, height=col.height + 0.5, corner_radius=0.1,
                                     fill_color=th.tint(color, 0.08), fill_opacity=1, stroke_color=color,
                                     stroke_width=1.5)
            col.move_to(panel)
            return VGroup(panel, col)

        a = box("temperature x", "set by you, known exactly", th.INK_3)
        b = box("voltage y", "measured, carries the noise", self.color)
        arr = Arrow(LEFT, RIGHT, buff=0, color=th.INK_3, stroke_width=4)
        diagram = VGroup(a, arr, b).arrange(RIGHT, buff=0.35)
        rows = kit.bullets([
            r"Fit $y$ on $x$, then invert: the model matches where the noise is.",
            r"Fitting $x$ on $y$ gives a line whose slope differs by a factor of $r^2$.",
            r"Here $r^2 = 0.99995$: both routes give $45.93^\circ$C. Noisier data pull the lines apart.",
        ], size=th.SIZE_SMALL, width=11.6, marker_color=self.color)
        col = VGroup(diagram, rows).arrange(DOWN, buff=0.7)
        self.place(col)
        with self.narrate(
            "Notice what you did not do. "
            "You did not regress temperature on voltage, even though temperature is what you want to know. "
            "The physics runs from temperature to voltage, you set the temperatures exactly, and the noise sits "
            "in the voltage. "
            "The model that matches those facts is voltage on temperature, fitted and then inverted. "
            "Regressing the other way gives a different line, whose slope differs by a factor of r squared. "
            "For this sensor r squared is 0.99995, so both routes give 45.93 degrees for a reading of 200. "
            "With a noisier instrument the two lines part company, and part five shows how far."
        ) as t:
            t.wait_until("The physics runs")
            self.play(FadeIn(a), GrowArrow(arr), FadeIn(b), run_time=1.0)
            t.wait_until("The model that matches")
            self.play(FadeIn(rows[0], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("Regressing the other")
            self.play(FadeIn(rows[1], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("For this sensor")
            self.play(FadeIn(rows[2], shift=RIGHT * 0.15), run_time=0.6)

    def calibration_report(self):
        self.slide("calibration-report", "What the calibration certificate says",
                   book_section="s-an-extended-example-calibrating-a-sensor")
        tab = kit.table(
            [
                ["sensitivity", r"$4.092$ mV per $^\circ$C", r"95\% interval $4.068$ to $4.116$"],
                [r"offset at $0^\circ$C", r"$12.05$ mV", r"standard error $0.55$ mV"],
                ["reading noise", r"$\hat\sigma = 0.94$ mV", r"8 degrees of freedom"],
                ["a reading of 200 mV", r"$45.9^\circ$C", r"$\pm 0.56^\circ$C, roughly 95\%"],
                ["valid range", r"$0$ to $90^\circ$C", r"no information beyond it"],
            ],
            header=["", "value", "uncertainty"], align=["l", "l", "l"], size=th.SIZE_SMALL, row_gap=0.32,
        )
        self.place(tab)
        with self.narrate(
            "Put together, here is what the calibration certificate should say. "
            "The sensitivity is 4.092 millivolts per degree, with a 95 percent interval from 4.068 to 4.116. "
            "The offset is 12.05 millivolts, with a standard error of 0.55. "
            "The reading noise is 0.94 millivolts, estimated with 8 degrees of freedom. "
            "A reading of 200 millivolts means 45.9 degrees, give or take 0.56. "
            "And the line is valid from 0 to 90 degrees, the range of the baths. "
            "That last row matters as much as the others, because no interval on the certificate knows about it."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.6)
            for r, frag in zip(tab.cells[1:], ["The sensitivity is", "The offset is", "The reading noise",
                                               "A reading of 200", "And the line"]):
                t.wait_until(frag)
                self.play(FadeIn(VGroup(*r)), run_time=0.6)
            t.wait_until("That last row")
            self.play(FadeIn(kit.mark(VGroup(*tab.cells[5]))), run_time=0.6)

    # 3. Residuals ------------------------------------------------------------------

    def high_r2_curve(self):
        self.slide("high-r2-curve", "A high R² does not certify a line",
                   book_section="s-assumptions-broken-one-at-a-time")
        ax = lax([0, 6, 1], -3, 27, 5, width=5.2, height=3.8, x_numbers=[1, 2, 3, 4, 5], x_label="x",
                 y_ticks=[0, 10, 20], y_label="y")
        rax = lax([0, 6, 1], -3, 3, 1, width=5.2, height=2.6, x_numbers=[1, 2, 3, 4, 5], x_label="x",
                  y_ticks=[-2, 0, 2], y_label="e_i")
        cap = note(r"$R^2 = 0.96$. Residuals $2, -1, -2, -1, 2$.", size=th.SIZE_SMALL)
        right = VGroup(rax, cap).arrange(DOWN, buff=0.5)
        group = VGroup(ax, right).arrange(RIGHT, buff=0.9)
        self.place(group)
        pts = VGroup(*[Dot(at(ax, x, y), radius=0.08, color=th.INK) for x, y in zip(SQ_X, SQ_Y)])
        line = lplot(ax, lambda v: np.polyval(SQ_FIT, v), [0.6, 5.4], self.color)
        zl = zero_line(rax, [0, 6])
        st = stems(rax, SQ_X, SQ_RES, self.color, radius=0.07)
        par = lplot(rax, lambda v: (v - 3) ** 2 - 2, [0.7, 5.3], th.ORANGE, stroke=2.5)
        par.set_stroke(opacity=0.8)
        with self.narrate(
            "Part three is about checking a fit, and it starts with a warning. "
            "Fit a straight line to five points that lie exactly on y equals x squared. "
            "R squared is 0.96, which looks excellent. "
            "Plot the residuals against x: 2, −1, −2, −1, and 2. "
            "They satisfy both normal equations, so they add to zero and are uncorrelated with x. "
            "And yet they trace a perfect parabola. "
            "R squared measures how much of the spread a line captures. "
            "It says nothing about whether a line is the right shape, and the residual plot does."
        ) as t:
            self.play(Create(ax), run_time=0.6)
            t.wait_until("Fit a straight")
            self.play(LaggedStart(*[FadeIn(p, scale=0.5) for p in pts], lag_ratio=0.15), run_time=0.9)
            self.play(Create(line), run_time=0.8)
            t.wait_until("R squared is 0.96")
            self.play(FadeIn(cap), run_time=0.6)
            t.wait_until("Plot the residuals")
            self.play(Create(rax), Create(zl), run_time=0.6)
            self.play(LaggedStart(*[FadeIn(s) for s in st], lag_ratio=0.15), run_time=1.0)
            t.wait_until("And yet they trace")
            self.play(Create(par), run_time=1.0)

    def residual_patterns(self):
        self.slide("residual-patterns", "Three residual pictures worth knowing",
                   book_section="s-assumptions-broken-one-at-a-time")
        specs = [
            (PAT_CURVE, 6.5, "curve: wrong shape", "x"),
            (PAT_FUNNEL, 9.0, "funnel: unequal variance", "x"),
            (PAT_DRIFT, 3.5, "runs in time: dependence", r"\text{time order}"),
        ]
        panels = VGroup()
        for vals, lim, _, xl in specs:
            panels.add(lax([0, 10, 1], -lim, lim, lim, width=3.6, height=2.6, x_label=xl))
        caps = VGroup(*[kit.label(s[2], size=th.SIZE_LABEL, color=th.INK_2) for s in specs])
        cols = VGroup(*[VGroup(p, c).arrange(DOWN, buff=0.35) for p, c in zip(panels, caps)])
        cols.arrange(RIGHT, buff=0.6, aligned_edge=UP)
        self.place(cols)
        drawn = []
        for (vals, lim, _, _), ax in zip(specs, panels):
            zl = zero_line(ax, [0, 10])
            dots = VGroup(*[Dot(at(ax, x, y), radius=0.045, color=self.color) for x, y in zip(PAT_X, vals)])
            drawn.append((zl, dots))
        drift_line = path_line(panels[2], PAT_X, PAT_DRIFT, self.color)[0].set_stroke(opacity=0.5, width=1.8)
        with self.narrate(
            "In practice, plot the residuals against x, or against the fitted values, and against the order in "
            "which the data were collected. "
            "Three patterns are worth learning to see. "
            "A curve means the mean is not a straight line. "
            "A funnel, with residuals spreading as x grows, means the variance is not constant. "
            "And long runs above and below zero, in time order, mean that neighbouring errors are related. "
            "Each picture comes from a simulation with one assumption broken. "
            "The next slides measure what each one costs you."
        ) as t:
            self.play(*[Create(p) for p in panels], run_time=0.9)
            for i, frag in enumerate(["A curve means", "A funnel, with", "And long runs"]):
                t.wait_until(frag)
                zl, dots = drawn[i]
                anims = [Create(zl), LaggedStart(*[FadeIn(d, scale=0.5) for d in dots], lag_ratio=0.03),
                         FadeIn(caps[i])]
                if i == 2:
                    anims.append(Create(drift_line))
                self.play(*anims, run_time=1.2)

    def dependent_errors(self):
        self.slide("dependent-errors", "Dependent errors: the standard error is wrong",
                   book_section="s-assumptions-broken-one-at-a-time")
        b1 = COV_AR["b1"]
        edges = np.arange(1.0, 3.0001, 0.05)
        counts, _ = np.histogram(np.clip(b1, 1.0, 2.9999), bins=edges)
        dens = counts / (len(b1) * 0.05)
        ax = kit.axes([1.0, 3.0, 0.25], [0, 2.4, 0.5], width=7.0, height=3.6, show_y_axis=False,
                      x_numbers=[1.0, 1.5, 2.0, 2.5, 3.0], decimals=1, x_label=r"\hat\beta_1")
        side = VGroup(
            kit.prose(r"$30$ points in time order, $\varepsilon_t = 0.8\,\varepsilon_{t-1} + \eta_t$, true slope "
                      r"$2$; $20{,}000$ repetitions.", size=th.SIZE_SMALL, width=4.4),
            kit.prose(r"Mean of $\hat\beta_1$: $2.00$, so still unbiased.", size=th.SIZE_SMALL, width=4.4),
            kit.prose(r"Actual SD $0.24$; reported SE $0.077$ on average.", size=th.SIZE_SMALL, width=4.4,
                      color=th.BAD),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        hist = kit.bars(ax, edges, dens, color=self.color, fill_opacity=0.35)
        centre = kit.vline(ax, 2.0, 1.8, color=th.INK)
        y1, y2 = 2.25, 1.95
        sd_bar = Line(ax.c2p(2 - COV_AR["sd"], y1), ax.c2p(2 + COV_AR["sd"], y1), color=self.color, stroke_width=7)
        se_bar = Line(ax.c2p(2 - COV_AR["se"], y2), ax.c2p(2 + COV_AR["se"], y2), color=th.BAD, stroke_width=7)
        sd_t = kit.math_label(r"\pm\text{actual SD}", color=self.color).next_to(sd_bar, RIGHT, buff=0.15)
        se_t = kit.math_label(r"\pm\text{reported SE}", color=th.BAD).next_to(se_bar, RIGHT, buff=0.15)
        with self.narrate(
            "Take the third picture first. "
            "Thirty points are collected in time order with true slope 2, and each error carries over 80 percent "
            "of the previous one, plus fresh noise. "
            "Repeat the experiment twenty thousand times, and fit each one. "
            "The slope estimates centre on 2, so the slope is still unbiased. "
            "But they spread with a standard deviation of 0.24. "
            "The standard error that the usual formula reports averages only 0.077, about a third of the truth. "
            "The formula assumed independent errors, and here it is wrong by a factor of three."
        ) as t:
            self.play(Create(ax), FadeIn(side[0]), run_time=0.8)
            t.wait_until("Repeat the experiment")
            self.play(FadeIn(hist, lag_ratio=0.02), run_time=1.4)
            t.wait_until("The slope estimates centre")
            self.play(Create(centre), FadeIn(side[1]), run_time=0.7)
            t.wait_until("But they spread")
            self.play(Create(sd_bar), FadeIn(sd_t), run_time=0.7)
            t.wait_until("The standard error that")
            self.play(Create(se_bar), FadeIn(se_t), FadeIn(side[2]), run_time=0.8)

    def why_dependence(self):
        self.slide("why-dependence", "Why dependence hides as slope", book_section="s-assumptions-broken-one-at-a-time")
        ts = np.arange(1, 31)
        axes = VGroup(*[lax([0, 31, 5], -3.8, 3.8, 1, width=5.4, height=2.9, x_numbers=[0, 10, 20, 30],
                            x_label="t") for _ in range(2)])
        caps = VGroup(kit.label("independent errors", size=th.SIZE_LABEL, color=th.INK_2),
                      kit.label("errors that carry over (0.8)", size=th.SIZE_LABEL, color=th.INK_2))
        cols = VGroup(*[VGroup(c, a).arrange(DOWN, buff=0.3) for c, a in zip(caps, axes)]).arrange(RIGHT, buff=0.8)
        foot = note(r"Neighbouring errors nearly repeat each other: thirty readings carry the information of far "
                    r"fewer.", size=th.SIZE_SMALL, width=11.5)
        col = VGroup(cols, foot).arrange(DOWN, buff=0.5)
        self.place(col)
        zls = [zero_line(a, [0, 31]) for a in axes]
        p1 = path_line(axes[0], ts, PATH_IID, th.INK_3)
        p2 = path_line(axes[1], ts, PATH_AR, self.color)
        trend = Line(at(axes[1], 1, np.polyval(np.polyfit(ts, PATH_AR, 1), 1)),
                     at(axes[1], 30, np.polyval(np.polyfit(ts, PATH_AR, 1), 30)), color=th.ORANGE, stroke_width=3)
        with self.narrate(
            "Here is the reason. "
            "On the left are thirty independent errors: each is a fresh draw, and they cancel quickly in any "
            "average. "
            "On the right are errors that carry over from one reading to the next. "
            "They wander in long swings. "
            "A swing that happens to rise across the series looks exactly like extra slope, and the fit cannot "
            "tell the two apart. "
            "Neighbouring readings nearly repeat each other, so thirty of them carry the information of far "
            "fewer. "
            "The formula counts thirty independent pieces of evidence, and so it is overconfident."
        ) as t:
            self.play(*[Create(a) for a in axes], *[Create(z) for z in zls], FadeIn(caps), run_time=0.8)
            t.wait_until("On the left")
            self.play(Create(p1[0]), FadeIn(p1[1]), run_time=1.4)
            t.wait_until("On the right")
            self.play(Create(p2[0]), FadeIn(p2[1]), run_time=1.4)
            t.wait_until("A swing that")
            self.play(Create(trend), run_time=0.8)
            t.wait_until("Neighbouring readings")
            self.play(FadeIn(foot), run_time=0.6)

    def unequal_variance(self):
        self.slide("unequal-variance", "Unequal variance: a milder failure",
                   book_section="s-assumptions-broken-one-at-a-time")
        ax = kit.axes([0, 10, 1], [0, 25, 5], width=5.8, height=3.8, x_numbers=[0, 2, 4, 6, 8, 10],
                      y_numbers=[0, 10, 20], x_label="x", y_label="y")
        tab = kit.table(
            [
                [r"mean of $\hat\beta_1$", "$2.00$"],
                [r"actual SD of $\hat\beta_1$", "$0.166$"],
                ["reported SE, on average", "$0.150$"],
            ],
            align=["l", "r"], size=th.SIZE_SMALL,
        )
        cap = note(r"Error SD rises from $0.2$ to $4.2$ across $x$; $20{,}000$ repetitions.", size=th.SIZE_SMALL,
                   width=5.0)
        right = VGroup(cap, tab).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        group = VGroup(ax, right).arrange(RIGHT, buff=0.7)
        self.place(group)
        pts = kit.scatter(ax, HX, HY, color=th.INK, radius=0.06, opacity=0.9)
        c = np.polyfit(HX, HY, 1)
        line = ax.plot(lambda v: np.polyval(c, v), x_range=[0, 10], color=self.color, stroke_width=th.STROKE_CURVE)
        with self.narrate(
            "Next, the funnel. "
            "Keep the errors independent, but let their standard deviation grow from 0.2 at the left to 4.2 at "
            "the right. "
            "Again the slope is unbiased, centring on 2. "
            "Its actual standard deviation is 0.166. "
            "The formula reports 0.150 on average. "
            "The formula pools all the noise into one σ, so it understates the uncertainty a little. "
            "The damage is real but modest. "
            "Weighted least squares, which gives the noisy points less say, would also make the slope more "
            "precise."
        ) as t:
            self.play(Create(ax), run_time=0.6)
            t.wait_until("Keep the errors")
            self.play(LaggedStart(*[FadeIn(p, scale=0.5) for p in pts], lag_ratio=0.04), FadeIn(cap), run_time=1.3)
            self.play(Create(line), run_time=0.7)
            t.wait_until("Again the slope")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.6)
            t.wait_until("Its actual standard")
            self.play(FadeIn(VGroup(*tab.cells[1])), run_time=0.5)
            t.wait_until("The formula reports")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.5)

    def coverage_three(self):
        self.slide("coverage-three", "How often does a 95% interval cover?",
                   book_section="s-assumptions-broken-one-at-a-time")
        ax = kit.axes([0, 3, 1], [0, 110, 25], width=9.0, height=3.6, y_numbers=[0, 25, 50, 75, 100],
                      y_label=r"\text{coverage (\%)}")
        names = [("independent,", "equal variance"), ("independent,", "unequal variance"), ("dependent", "in time")]
        vals = [100 * COV_IID["cover"], 100 * COV_HET["cover"], 100 * COV_AR["cover"]]
        cols = [self.color, th.ORANGE, th.BAD]
        names_m = VGroup()
        for i, nm in enumerate(names):
            nm2 = VGroup(*[kit.label(w, size=th.SIZE_LABEL, color=th.INK_2) for w in nm]).arrange(DOWN, buff=0.1)
            names_m.add(nm2.next_to(ax.c2p(i + 0.5, 0), DOWN, buff=0.2))
        self.place(VGroup(ax, names_m))
        bars = VGroup()
        tags = VGroup()
        for i, (nm, v, c) in enumerate(zip(names, vals, cols)):
            p0, p1 = ax.c2p(i + 0.2, 0), ax.c2p(i + 0.8, v)
            r = Rectangle(width=p1[0] - p0[0], height=p1[1] - p0[1], fill_color=c, fill_opacity=0.55,
                          stroke_color=c, stroke_width=2)
            r.move_to((p0 + p1) / 2)
            bars.add(r)
            tags.add(kit.math_label(f"{v:.1f}", color=c, size=th.SIZE_SMALL).next_to(r, UP, buff=0.1))
        target = DashedLine(ax.c2p(0, 95), ax.c2p(3, 95), color=th.INK_3, stroke_width=2)
        ttag = kit.math_label("95", color=th.INK_3).next_to(ax.c2p(3, 95), RIGHT, buff=0.1)
        with self.narrate(
            "Put the three cases side by side, and ask the question that matters: how often does the nominal "
            "95 percent interval for the slope contain the true slope? "
            "With independent errors of equal variance, it covers 95.3 percent of the time, as promised. "
            "With unequal variance, 93.0 percent, a little short. "
            "With errors that carry over in time, only 49.2 percent. "
            "Unequal variance bends the promise. "
            "Dependence breaks it. "
            "That is why you should always know the order in which your data were collected."
        ) as t:
            self.play(Create(ax), Create(target), FadeIn(ttag), FadeIn(names_m), run_time=0.9)
            for i, frag in enumerate(["With independent errors", "With unequal", "With errors that carry"]):
                t.wait_until(frag)
                self.play(GrowFromEdge(bars[i], DOWN), FadeIn(tags[i]), run_time=0.8)

    def remedies(self):
        self.slide("remedies", "What to do about each pattern", book_section="s-assumptions-and-when-they-fail")
        tab = kit.table(
            [
                ["curve", "wrong shape", "transform, or add a curved term"],
                ["funnel", "unequal variance", "weighted least squares, or sandwich SEs"],
                ["runs in time", "dependent errors", r"model the dependence (\textit{Data in time})"],
                [r"noise in $x$", "attenuated slope", "measurement-error models"],
            ],
            header=["pattern", "what it means", "what to do"], align="l", size=th.SIZE_SMALL, row_gap=0.32,
        )
        foot = note(r"Noise in $x$ leaves no trace in the residuals: the postgraduate lecture shows the slope "
                    r"shrinks towards zero.", size=th.SIZE_SMALL, width=11.5)
        col = VGroup(tab, foot).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "Each pattern has a standard response. "
            "A curve calls for a transformation or a curved term, which the chapter on the linear model fits "
            "with the same least squares machinery. "
            "A funnel calls for weighted least squares, or for standard errors that do not assume equal "
            "variance, called robust or sandwich standard errors. "
            "Runs in time call for methods that model the dependence, in the chapter on data in time. "
            "And if x itself is measured with error, the postgraduate lecture shows that the slope shrinks "
            "towards zero, which no residual plot can reveal. "
            "Plotting the residuals takes a minute, and it is one of the cheapest checks you can make."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.6)
            for r, frag in zip(tab.cells[1:], ["A curve calls", "A funnel calls", "Runs in time", "And if x"]):
                t.wait_until(frag)
                self.play(FadeIn(VGroup(*r)), run_time=0.6)
            self.play(FadeIn(foot), run_time=0.6)

    # 4. Influence ------------------------------------------------------------------

    def _delivery_axes(self, width=6.6, height=4.0):
        return kit.axes([0, 13, 1], [0, 45, 5], width=width, height=height, x_numbers=[0, 2, 4, 6, 8, 10, 12],
                        y_numbers=[0, 10, 20, 30, 40], x_label=r"\text{distance (km)}", y_label=r"\text{minutes}")

    def deliveries(self):
        self.slide("deliveries", "Nine deliveries, one far away", book_section="s-leverage-deletion-and-influence")
        ax = self._delivery_axes()
        side = VGroup(
            kit.prose(r"Eight town deliveries: slope $2.89$ minutes per km.", size=th.SIZE_SMALL, width=4.4,
                      color=th.INK_3),
            kit.prose(r"All nine: slope $1.27$.", size=th.SIZE_SMALL, width=4.4, color=self.color),
            kit.prose(r"One point in nine more than halves the slope.", size=th.SIZE_SMALL, width=4.4),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        town = kit.scatter(ax, DIST[:-1], MINS[:-1], color=th.INK, radius=0.07, opacity=1)
        far = Dot(ax.c2p(DIST[-1], MINS[-1]), radius=0.1, color=th.ORANGE)
        far_t = kit.label("ring road", size=th.SIZE_LABEL, color=th.ORANGE).next_to(far, UP, buff=0.15)
        l8 = ax.plot(lambda v: E_B0 + E_B1 * v, x_range=[0.5, 12.5], color=th.INK_4, stroke_width=3)
        l9 = ax.plot(lambda v: D_B0 + D_B1 * v, x_range=[0.5, 12.5], color=self.color, stroke_width=th.STROKE_CURVE)
        with self.narrate(
            "Part four is about a single point. "
            "A kitchen logs nine deliveries: the distance in kilometres, and the time in minutes. "
            "Eight are in town, between 1 and 4.5 kilometres, and take about 12 to 21 minutes. "
            "The ninth goes 12 kilometres out along a fast ring road, and takes 26 minutes. "
            "Fit the eight town deliveries, and the slope is 2.89 minutes per kilometre. "
            "Add the ninth, and the slope falls to 1.27. "
            "One delivery out of nine more than halved the slope."
        ) as t:
            self.play(Create(ax), run_time=0.7)
            t.wait_until("Eight are in town")
            self.play(LaggedStart(*[FadeIn(p, scale=0.5) for p in town], lag_ratio=0.1), run_time=1.0)
            t.wait_until("The ninth goes")
            self.play(FadeIn(far, scale=0.5), FadeIn(far_t), run_time=0.6)
            t.wait_until("Fit the eight")
            self.play(Create(l8), FadeIn(side[0]), run_time=0.9)
            t.wait_until("Add the ninth")
            self.play(Create(l9), FadeIn(side[1]), run_time=0.9)
            t.wait_until("One delivery")
            self.play(FadeIn(side[2]), run_time=0.6)

    def _index_axes(self, lo, hi, ticks, y_label, decimals=0, width=7.6, height=3.6):
        ax = lax([0, 10, 1], lo, hi, 1, width=width, height=height, y_ticks=ticks, y_decimals=decimals,
                 y_label=y_label)
        nums = VGroup(*[kit.math_label(str(i), size=th.SIZE_LABEL - 2).next_to(ax.c2p(i, 0), DOWN, buff=0.16)
                        for i in range(1, 10)])
        ax.add(nums)
        return ax

    def residuals_hide(self):
        self.slide("residuals-hide", "Its residual looks ordinary", book_section="s-leverage-deletion-and-influence")
        ax = self._index_axes(-3.5, 3.5, [-3, -2, -1, 0, 1, 2, 3], r"e_i\ (\text{min})", width=7.4)
        cap = note(r"Residuals of the nine-point fit, deliveries in order of distance.", size=th.SIZE_SMALL,
                   width=4.0)
        side = VGroup(
            cap,
            kit.prose(r"Far delivery: $-1.84$.", size=th.SIZE_SMALL, width=4.0, color=th.ORANGE),
            kit.prose(r"Four town deliveries are larger, up to $2.88$.", size=th.SIZE_SMALL, width=4.0),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        zl = zero_line(ax, [0, 10])
        st = VGroup(*[stems(ax, [i + 1], [v], th.ORANGE if i == 8 else self.color, radius=0.08)[0]
                      for i, v in enumerate(D_RES)])
        with self.narrate(
            "Look for trouble in the residuals of the nine-point fit, and you will not find it. "
            "The far delivery's residual is minus 1.84 minutes. "
            "Four town deliveries have larger residuals, up to 2.88. "
            "The point is invisible in a list of residuals, because it has dragged the line towards itself. "
            "Residuals measure how far a point sits from the line. "
            "A point that controls the line can always sit close to it."
        ) as t:
            self.play(Create(ax), Create(zl), FadeIn(cap), run_time=0.8)
            self.play(LaggedStart(*[FadeIn(s) for s in st[:-1]], lag_ratio=0.1), run_time=1.0)
            t.wait_until("The far delivery's")
            self.play(FadeIn(st[-1]), FadeIn(side[1]), run_time=0.6)
            t.wait_until("Four town")
            self.play(FadeIn(side[2]), run_time=0.6)

    def leverage_bars(self):
        self.slide("leverage-bars", "Leverage measures the pull", book_section="s-leverage-deletion-and-influence")
        ax = self._index_axes(0, 1.0, [0, 0.5, 1], r"h_i", decimals=1, width=6.6)
        f = kit.formula(r"h_i = \frac1n + \frac{(x_i - \bar x)^2}{S_{xx}}", size=th.SIZE_MATH_SMALL)
        side = VGroup(
            f,
            kit.prose(r"Far delivery: $h = 0.89$. Town: at most $0.20$.", size=th.SIZE_SMALL, width=4.6),
            kit.prose(r"$\sum_i h_i = 2$, the number of fitted parameters.", size=th.SIZE_SMALL, width=4.6,
                      color=th.INK_3),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        bars = VGroup()
        for i, h in enumerate(LEV):
            p0, p1 = at(ax, i + 0.7, 0), at(ax, i + 1.3, h)
            c = th.ORANGE if i == 8 else self.color
            r = Rectangle(width=p1[0] - p0[0], height=p1[1] - p0[1], fill_color=c, fill_opacity=0.55,
                          stroke_color=c, stroke_width=1.5)
            r.move_to((p0 + p1) / 2)
            bars.add(r)
        with self.narrate(
            "The quantity that exposes it is the leverage, which the postgraduate lecture introduces on its slide "
            "about how hard a point pulls. "
            "Leverage is one over n, plus the squared distance of x from x̄ over S x x. "
            "It depends only on the x values. "
            "The far delivery has leverage 0.89. "
            "No town delivery exceeds 0.20. "
            "The leverages always add up to 2, the number of fitted parameters, so this one point holds almost "
            "half of the total. "
            "A point with leverage near 1 decides the fitted value at its own x almost single-handed."
        ) as t:
            self.play(Create(ax), run_time=0.6)
            t.wait_until("Leverage is one")
            self.play(Write(f), run_time=1.0)
            t.wait_until("The far delivery")
            self.play(GrowFromEdge(bars[-1], DOWN), FadeIn(side[1]), run_time=0.8)
            t.wait_until("No town")
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars[:-1]], lag_ratio=0.1), run_time=1.0)
            t.wait_until("The leverages always")
            self.play(FadeIn(side[2]), run_time=0.6)

    def deleted_residual(self):
        self.slide("deleted-residual", "Leave it out, then ask", book_section="s-leverage-deletion-and-influence")
        ax = self._delivery_axes(width=6.2, height=4.0)
        d = kit.Derivation([
            r"y_i - \hat y_{(i)} &= \frac{e_i}{1 - h_i}",
            r"&= \frac{-1.84}{1 - 0.892} = -17.1",
        ])
        cap = note(r"$\hat y_{(i)}$: the prediction from the fit without point $i$.", size=th.SIZE_SMALL,
                   width=5.0)
        side = VGroup(d, cap).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        town = kit.scatter(ax, DIST[:-1], MINS[:-1], color=th.INK, radius=0.07, opacity=1)
        far = Dot(ax.c2p(DIST[-1], MINS[-1]), radius=0.1, color=th.ORANGE)
        l8 = ax.plot(lambda v: E_B0 + E_B1 * v, x_range=[0.5, 12.5], color=th.INK_4, stroke_width=3)
        pred = Dot(ax.c2p(DIST[-1], PRED8), radius=0.08, color=th.INK_4)
        gap = DoubleArrow(ax.c2p(DIST[-1], PRED8), ax.c2p(DIST[-1], MINS[-1]), buff=0.08, color=th.BAD,
                          stroke_width=3, tip_length=0.14)
        gtag = kit.math_label(r"-17.1", color=th.BAD).next_to(gap, LEFT, buff=0.12)
        ptag = kit.math_label(r"43.1", color=th.INK_3).next_to(pred, LEFT, buff=0.15)
        self.add(ax, town, far)
        with self.narrate(
            "A better question is how well the line predicts each point when that point is left out. "
            "Fit the eight town deliveries, and their line predicts 43.1 minutes at 12 kilometres. "
            "The real delivery took 26. "
            "The deleted residual is minus 17.1 minutes, nine times the ordinary residual. "
            "You do not need to refit to find it. "
            "The deleted residual always equals the ordinary residual divided by one minus the leverage. "
            "Here that is minus 1.84 divided by 0.108. "
            "That gives minus 17.1 again. "
            "A leverage near 1 makes the divisor tiny, and that is how a modest residual hides a large surprise."
        ) as t:
            t.wait_until("Fit the eight")
            self.play(Create(l8), FadeIn(pred, scale=0.5), FadeIn(ptag), run_time=1.0)
            t.wait_until("The deleted residual is")
            self.play(GrowFromCenter(gap), FadeIn(gtag), run_time=0.7)
            t.wait_until("The deleted residual always")
            self.play(d.show(0), FadeIn(cap), run_time=1.0)
            t.wait_until("Here that is")
            self.play(d.show(1), run_time=0.9)

    def cooks_distance(self):
        self.slide("cooks-distance", "Cook's distance: leverage times surprise",
                   book_section="s-leverage-deletion-and-influence")
        ax = self._index_axes(0, 1.0, [0, 0.5, 1], r"D_i", decimals=1, width=6.6)
        f = kit.formula(r"D_i = \frac{e_i^2}{p\,\hat\sigma^2}\cdot\frac{h_i}{(1 - h_i)^2}", size=th.SIZE_MATH_SMALL)
        side = VGroup(
            f,
            kit.prose(r"Town deliveries: at most $0.17$.", size=th.SIZE_SMALL, width=4.6),
            kit.prose(r"Far delivery: $26$, with $h/(1-h)^2 \approx 77$.", size=th.SIZE_SMALL, width=4.6,
                      color=th.ORANGE),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        bars = VGroup()
        for i, dv in enumerate(COOK):
            h = min(dv, 0.86)
            p0, p1 = at(ax, i + 0.7, 0), at(ax, i + 1.3, h)
            c = th.ORANGE if i == 8 else self.color
            r = Rectangle(width=p1[0] - p0[0], height=max(p1[1] - p0[1], 0.02), fill_color=c, fill_opacity=0.55,
                          stroke_color=c, stroke_width=1.5)
            r.move_to(p0 + (p1 - p0) * [0.5, 0, 0] + UP * max(p1[1] - p0[1], 0.02) / 2)
            bars.add(r)
        # The far bar is clipped: a break across it, then an arrow off the top of the scale.
        bw = bars[-1].width + 0.16
        brk = VGroup(*[Line(at(ax, 9, y0) + LEFT * bw / 2 + DOWN * 0.06, at(ax, 9, y0) + RIGHT * bw / 2 + UP * 0.06,
                            color=th.CANVAS, stroke_width=7) for y0 in (0.66, 0.71)])
        brk.add(*[Line(at(ax, 9, y0) + LEFT * bw / 2 + DOWN * 0.06, at(ax, 9, y0) + RIGHT * bw / 2 + UP * 0.06,
                       color=th.ORANGE, stroke_width=1.5) for y0 in (0.635, 0.735)])
        off = Arrow(at(ax, 9, 0.88), at(ax, 9, 1.06), buff=0, color=th.ORANGE, stroke_width=4,
                    max_tip_length_to_length_ratio=0.5)
        otag = kit.math_label(r"D_9 = 26.2\ \text{(off scale)}", color=th.ORANGE).next_to(
            at(ax, 9, 0.97), LEFT, buff=0.35)
        with self.narrate(
            "Cook's distance combines the two ingredients into one number. "
            "It is the squared residual, scaled by the noise, times a factor h over one minus h, squared, which "
            "explodes as the leverage approaches 1. "
            "Here p is 2, the number of fitted parameters. "
            "It measures how far all the fitted values move when the point is deleted. "
            "For the town deliveries, it never exceeds 0.17. "
            "For the far delivery, it is 26, far off the top of this scale. "
            "The leverage factor alone is about 77, and that is what turns an ordinary residual into the "
            "dominant influence."
        ) as t:
            self.play(Create(ax), run_time=0.6)
            t.wait_until("It is the squared")
            self.play(Write(f), run_time=1.2)
            t.wait_until("For the town")
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars[:-1]], lag_ratio=0.1), FadeIn(side[1]),
                      run_time=1.0)
            t.wait_until("For the far delivery")
            self.play(GrowFromEdge(bars[-1], DOWN), run_time=0.6)
            self.play(FadeIn(brk), GrowArrow(off), FadeIn(otag), run_time=0.5)
            t.wait_until("The leverage factor")
            self.play(FadeIn(side[2]), run_time=0.6)

    def loo_shortcut(self):
        self.slide("loo-shortcut", "Leave-one-out error, without refitting",
                   book_section="s-leverage-deletion-and-influence")
        f = kit.formula(r"\mathrm{CV} = \frac1n\sum_{i=1}^n \Big(\frac{e_i}{1 - h_i}\Big)^2")
        tab = kit.table(
            [
                [r"mean squared residual, training data", "$3.86$"],
                ["leave-one-out average", "$37.1$"],
                [r"of which the far delivery: $17.1^2/9$", "$32.3$"],
            ],
            align=["l", "r"], size=th.SIZE_SMALL, row_gap=0.32,
        )
        foot = note(r"\textit{Model selection and regularisation} builds on this idea.", width=None)
        col = VGroup(f, tab, foot).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.narrate(
            "The same identity gives a cheap check of how well the line predicts data it has not seen. "
            "Leave each point out in turn, predict it from the rest, and average the squared errors. "
            "For least squares you never refit: you average the squared deleted residuals. "
            "Here the average squared residual on the training data is 3.86. "
            "The leave-one-out average is 37.1, nearly ten times as large. "
            "Most of that, 32.3, comes from the far delivery alone. "
            "When the two numbers differ this much, the fit leans on a few points. "
            "The chapter on model selection builds on this idea."
        ) as t:
            t.wait_until("For least squares")
            self.play(Write(f), run_time=1.2)
            t.wait_until("Here the average")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.6)
            t.wait_until("The leave-one-out average")
            self.play(FadeIn(VGroup(*tab.cells[1])), run_time=0.5)
            t.wait_until("Most of that")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.5)
            t.wait_until("The chapter on model")
            self.play(FadeIn(foot), run_time=0.5)

    def influence_response(self):
        self.slide("influence-response", "An influential point is a question",
                   book_section="s-leverage-deletion-and-influence")
        rows = kit.bullets([
            r"\textbf{Check it.} A recording error, or a different process? Here, the ring road.",
            r"\textbf{Report both fits}, with and without it, and say which you trust.",
            r"\textbf{Never delete quietly} because a point spoils the fit.",
            r"\textbf{Collect data where you need predictions}, so no single point carries the slope.",
        ], size=th.SIZE_BODY, width=11.8, marker_color=self.color, buff=0.4)
        self.place(rows)
        with self.narrate(
            "An influential point is a question, not a verdict. "
            "First, check it: is it a recording error, or does it come from a different process? "
            "Here the ring road is a different process, so one line for town and ring road may be the wrong "
            "model. "
            "Second, report the fit with and without it, and say which answer you trust and why. "
            "Third, never delete a point quietly because it spoils the fit. "
            "And if your question needs predictions far out, collect more data out there, so that no single "
            "point carries the slope."
        ) as t:
            for row, frag in zip(rows, ["First, check", "Second, report", "Third, never", "And if your"]):
                t.wait_until(frag)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.6)

    # 5. Regression to the mean -------------------------------------------------------

    def _retest_axes(self, width=5.0, height=4.4):
        return kit.axes([20, 100, 10], [20, 100, 10], width=width, height=height, x_numbers=[20, 40, 60, 80, 100],
                        y_numbers=[20, 40, 60, 80, 100], x_label=r"\text{test 1}", y_label=r"\text{test 2}")

    def _cloud(self, ax, highlight=None, color=None, faint=0.35):
        dots = VGroup()
        hi = VGroup()
        for i, (a, b) in enumerate(zip(RT1, RT2)):
            if highlight is not None and highlight[i]:
                hi.add(Dot(ax.c2p(a, b), radius=0.035, color=color, fill_opacity=0.95))
            else:
                dots.add(Dot(ax.c2p(a, b), radius=0.03, color=th.INK_4, fill_opacity=faint))
        return dots, hi

    def retest(self):
        self.slide("retest", "Top scorers fall back", book_section="s-the-regression-fallacy-and-the-symmetric-line")
        ax = self._retest_axes()
        tab = kit.table(
            [["test 1", "$77.8$"], ["test 2", "$67.8$"], ["line's prediction", "$68.2$"]],
            header=["top tenth on test 1", "mean"], align=["l", "r"], size=th.SIZE_SMALL,
        )
        cap = note(r"$1000$ students, two equally hard tests, no teaching between; $r = 0.49$.",
                   size=th.SIZE_SMALL, width=5.4)
        side = VGroup(cap, tab).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.7)
        self.place(group)
        dots, top = self._cloud(ax, RT_TOP, th.ORANGE)
        cut = DashedLine(ax.c2p(np.quantile(RT1, 0.9), 20), ax.c2p(np.quantile(RT1, 0.9), 100), color=th.ORANGE,
                         stroke_width=2)
        m1 = RT1[RT_TOP].mean()
        m2 = RT2[RT_TOP].mean()
        mk = Dot(ax.c2p(m1, m2), radius=0.1, color=th.BAD)
        diag = DashedLine(ax.c2p(20, 20), ax.c2p(100, 100), color=th.INK_4, stroke_width=1.8)
        line = ax.plot(lambda v: RT_B0 + RT_B1 * v, x_range=[22, 98], color=self.color, stroke_width=3.5)
        with self.narrate(
            "Part five returns to regression to the mean, this time in data. "
            "A thousand students sit two equally hard tests a week apart, with no teaching in between. "
            "Each score is the student's ability plus luck on the day, and the two scores correlate at about "
            "0.49. "
            "Pick out the top tenth on the first test. "
            "They averaged 77.8. "
            "On the retest the same students average 67.8, ten marks lower. "
            "Nobody was taught anything, and nobody got worse. "
            "This group was selected partly for good luck on the first day, and luck does not repeat. "
            "The fitted line predicted 68.2 from the first scores alone."
        ) as t:
            self.play(Create(ax), FadeIn(cap), run_time=0.7)
            t.wait_until("A thousand")
            self.play(FadeIn(dots, lag_ratio=0.001), FadeIn(diag), run_time=1.4)
            t.wait_until("Pick out")
            self.play(Create(cut), FadeIn(top), run_time=0.9)
            t.wait_until("They averaged")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(VGroup(*tab.cells[1])), run_time=0.6)
            t.wait_until("On the retest")
            self.play(FadeIn(VGroup(*tab.cells[2])), FadeIn(mk, scale=0.5), run_time=0.6)
            t.wait_until("The fitted line")
            self.play(Create(line), FadeIn(VGroup(*tab.cells[3])), run_time=0.9)

    def both_ends(self):
        self.slide("both-ends", "The bottom rises, and the spread stays",
                   book_section="s-the-regression-fallacy-and-the-symmetric-line")
        ax = self._retest_axes()
        tab = kit.table(
            [["bottom tenth, mean", "$42.2$", "$51.5$"], ["whole class, SD", "$10.1$", "$9.8$"]],
            header=["", "test 1", "test 2"], align=["l", "r", "r"], size=th.SIZE_SMALL,
        )
        foot = note(r"A statement about groups selected on one noisy score, not a force pulling the class "
                    r"together.", size=th.SIZE_SMALL, width=5.6)
        side = VGroup(tab, foot).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.7)
        self.place(group)
        dots, bot = self._cloud(ax, RT_BOT, self.color)
        cut = DashedLine(ax.c2p(np.quantile(RT1, 0.1), 20), ax.c2p(np.quantile(RT1, 0.1), 100), color=self.color,
                         stroke_width=2)
        mk = Dot(ax.c2p(RT1[RT_BOT].mean(), RT2[RT_BOT].mean()), radius=0.1, color=th.BAD)
        self.add(ax, dots)
        with self.narrate(
            "The same happens at the other end. "
            "The bottom tenth averaged 42.2 on the first test. "
            "On the retest they averaged 51.5, nine marks higher, again with no teaching. "
            "Does that mean everyone is converging on the average? "
            "No. "
            "The spread of the whole class is the same on both tests. "
            "The standard deviation is 10.1 the first time. "
            "The second time it is 9.8. "
            "Individual students moved in both directions. "
            "Regression to the mean is a statement about groups selected on one noisy measurement, not a force "
            "pulling the class together."
        ) as t:
            self.play(Create(cut), FadeIn(bot), run_time=0.8)
            t.wait_until("The bottom tenth")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(VGroup(*tab.cells[1])),
                      FadeIn(mk, scale=0.5), run_time=0.8)
            t.wait_until("The spread of the whole")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.6)
            t.wait_until("Regression to the mean is")
            self.play(FadeIn(foot), run_time=0.6)

    def fitted_spread(self):
        self.slide("fitted-spread", "Predictions are less spread than data",
                   book_section="s-the-regression-fallacy-and-the-symmetric-line")
        edges = np.arange(20, 100.01, 2.5)
        axes = VGroup(*[kit.axes([20, 100, 10], [0, 0.09, 0.03], width=6.6, height=1.7, show_y_axis=False,
                                 x_numbers=[20, 40, 60, 80, 100] if i == 1 else None) for i in range(2)])
        axes.arrange(DOWN, buff=0.5)
        labs = VGroup(kit.label("test 2 scores: SD 9.8", size=th.SIZE_LABEL, color=th.INK_2),
                      kit.label("fitted values: SD 4.8", size=th.SIZE_LABEL, color=self.color))
        for l, a in zip(labs, axes):
            l.next_to(a, UP, buff=0.05).align_to(a, LEFT)
        plot = VGroup(axes, labs)
        side = VGroup(
            kit.formula(r"\operatorname{SD}(\hat y) = |r|\, s_y", size=th.SIZE_MATH_SMALL, color=self.color),
            kit.prose(r"$0.49 \times 9.8 \approx 4.8$ marks.", size=th.SIZE_SMALL, width=4.2),
            kit.prose(r"The missing $(1 - r^2)\,s_y^2$ is the residual variance.", size=th.SIZE_SMALL, width=4.2,
                      color=th.INK_3),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(plot, side).arrange(RIGHT, buff=0.7)
        self.place(group)
        fitted = RT_B0 + RT_B1 * RT1

        def hist(ax, vals, c):
            counts, _ = np.histogram(vals, bins=edges)
            return kit.bars(ax, edges, counts / (len(vals) * 2.5), color=c, fill_opacity=0.4)

        h1 = hist(axes[0], RT2, th.INK_3)
        h2 = hist(axes[1], fitted, self.color)
        with self.narrate(
            "Here is the same fact as a variance identity. "
            "The fitted values from the line are r times s y over s x, times the distance of x from x̄, plus "
            "a constant. "
            "So their standard deviation is r times the standard deviation of y. "
            "For the retest that is 0.49 times 9.8, about 4.8 marks. "
            "That is half the spread of the real retest scores. "
            "The missing variance is the residual variance. "
            "A fitted line always predicts a narrower world than the one it describes, and only the spread of "
            "the predictions shrinks, never the spread of the population."
        ) as t:
            self.play(Create(axes[0]), FadeIn(labs[0]), FadeIn(h1), run_time=1.0)
            t.wait_until("So their standard")
            self.play(Create(axes[1]), FadeIn(labs[1]), FadeIn(h2), Write(side[0]), run_time=1.2)
            t.wait_until("For the retest")
            self.play(FadeIn(side[1]), run_time=0.6)
            t.wait_until("The missing variance")
            self.play(FadeIn(side[2]), run_time=0.6)

    def fallacy(self):
        self.slide("fallacy", "The regression fallacy", book_section="s-the-regression-fallacy-and-the-symmetric-line")
        box = kit.callout(
            "warning",
            r"Flight instructors saw that praise after an excellent landing was followed by a worse one, and "
            r"criticism after a poor landing by a better one. They concluded that praise hurts.",
            self.tier, title="Mistaking regression for an effect", width=12.0, size=th.SIZE_SMALL,
        )
        rows = kit.bullets([
            r"Regression to the mean predicts both changes, with no effect at all.",
            r"Remedial classes for the weakest, treatment for the sickest: the same trap.",
            r"The defence: a comparison group selected the same way and left untreated.",
        ], size=th.SIZE_SMALL, width=11.6, marker_color=self.color, buff=0.32)
        col = VGroup(box, rows).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Mistaking this for a causal effect is called the regression fallacy. "
            "Daniel Kahneman tells of flight instructors who noticed that praise after an excellent landing was "
            "followed by a worse one, and criticism after a poor landing by a better one. "
            "They concluded that praise hurts and criticism helps. "
            "Regression to the mean predicts exactly that pattern, with no effect at all. "
            "The same trap catches remedial classes given to the weakest students, and treatments given to the "
            "sickest patients. "
            "The defence is a comparison group, selected the same way and left untreated. "
            "Only the difference between the two groups measures the effect."
        ) as t:
            t.wait_until("Daniel Kahneman")
            self.play(FadeIn(box, shift=UP * 0.1), run_time=0.9)
            t.wait_until("Regression to the mean predicts")
            self.play(FadeIn(rows[0], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("The same trap")
            self.play(FadeIn(rows[1], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("The defence is")
            self.play(FadeIn(rows[2], shift=RIGHT * 0.15), run_time=0.6)

    def two_lines(self):
        self.slide("two-lines", "Two regression lines, both regressing",
                   book_section="s-the-regression-fallacy-and-the-symmetric-line")
        ax = self._retest_axes()
        leg = kit.legend([(r"\text{test 2 on test 1: slope } 0.48", self.color),
                          (r"\text{test 1 on test 2: slope } 1.97", th.ORANGE),
                          (r"\text{diagonal}", th.INK_4)])
        foot = note(r"Each line regresses towards the mean of the variable it predicts.", size=th.SIZE_SMALL,
                    width=5.2)
        side = VGroup(leg, foot).arrange(DOWN, buff=0.6, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.7)
        self.place(group)
        dots, _ = self._cloud(ax, faint=0.25)
        diag = DashedLine(ax.c2p(20, 20), ax.c2p(100, 100), color=th.INK_4, stroke_width=1.8)
        yx = ax.plot(lambda v: RT_B0 + RT_B1 * v, x_range=[20, 100], color=self.color, stroke_width=th.STROKE_CURVE)
        xy = Line(ax.c2p(RT_C0 + RT_C1 * 20, 20), ax.c2p(RT_C0 + RT_C1 * 100, 100), color=th.ORANGE,
                  stroke_width=th.STROKE_CURVE)
        self.add(ax, dots, diag)
        with self.narrate(
            "Which way you regress matters. "
            "The line predicting the retest from the first test has slope 0.48, and it pulls predictions towards "
            "the mean of the retest. "
            "The line predicting the first test from the retest pulls the other way, towards the mean of the "
            "first test. "
            "Drawn on the same axes, it has slope 1.97, steeper than the diagonal. "
            "Neither line is wrong. "
            "Each answers a different question, and each regresses towards the mean of the variable it predicts. "
            "With two equally noisy tests, the question decides which line you want. "
            "In the calibration, the noise decided instead: it sat in the voltage, so you fitted voltage on "
            "temperature and inverted."
        ) as t:
            t.wait_until("The line predicting the retest")
            self.play(Create(yx), FadeIn(leg[0]), FadeIn(leg[2]), run_time=1.0)
            t.wait_until("The line predicting the first")
            self.play(Create(xy), FadeIn(leg[1]), run_time=1.0)
            t.wait_until("Each answers")
            self.play(FadeIn(foot), run_time=0.6)

    def orthogonal(self):
        self.slide("orthogonal", "A line that treats x and y alike",
                   book_section="s-the-regression-fallacy-and-the-symmetric-line")
        f = kit.formula(r"b_\perp = \frac{(S_{yy} - S_{xx}) + \sqrt{(S_{yy} - S_{xx})^2 + 4S_{xy}^2}}{2S_{xy}}",
                        size=th.SIZE_MATH_SMALL)
        ax = kit.axes([0, 6, 1], [0, 6, 1], width=4.2, height=4.2)
        r = kit.rng(4421)
        px = np.linspace(0.8, 5.2, 9)
        py = px + r.normal(0, 0.55, 9)
        bp = b_perp(px, py)
        cx, cy = px.mean(), py.mean()
        side = VGroup(
            f,
            kit.prose(r"Minimise perpendicular distances: the first principal component of the centred data.",
                      size=th.SIZE_SMALL, width=6.4),
            kit.prose(r"For the two tests: $b_\perp = 0.94$, between $0.48$ and $1.97$.", size=th.SIZE_SMALL,
                      width=6.4, color=self.color),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.7)
        self.place(group)
        u = np.array([1, bp]) / np.sqrt(1 + bp**2)
        line = Line(ax.c2p(cx - 3.2 * u[0], cy - 3.2 * u[1]), ax.c2p(cx + 3.2 * u[0], cy + 3.2 * u[1]),
                    color=self.color, stroke_width=th.STROKE_CURVE)
        dots = VGroup(*[Dot(ax.c2p(a, b), radius=0.07, color=th.INK) for a, b in zip(px, py)])
        perps = VGroup()
        for a, b in zip(px, py):
            v = np.array([a - cx, b - cy])
            foot_pt = np.array([cx, cy]) + (v @ u) * u
            perps.add(Line(ax.c2p(a, b), ax.c2p(*foot_pt), color=th.ORANGE, stroke_width=2.5))
        with self.narrate(
            "Sometimes neither variable is the one being predicted, and you want the trend itself. "
            "Then you can minimise the perpendicular distances from the points to the line, instead of the "
            "vertical or the horizontal ones. "
            "This is orthogonal regression, and its direction is the first principal component of the centred "
            "data. "
            "Here S y y and S x y are the sum of squares of y and the sum of cross-products, built like S x x. "
            "Setting the derivative to zero gives a quadratic in the slope, and this is its root. "
            "For the two tests the orthogonal slope is 0.94, between the two regression slopes. "
            "The two tests have almost the same spread, so it lies close to the diagonal and shows no "
            "regression at all."
        ) as t:
            self.play(Create(ax), FadeIn(dots), run_time=0.8)
            t.wait_until("Then you can")
            self.play(Create(line), run_time=0.8)
            self.play(LaggedStart(*[Create(p) for p in perps], lag_ratio=0.1), run_time=1.2)
            t.wait_until("This is orthogonal")
            self.play(FadeIn(side[1]), run_time=0.6)
            t.wait_until("Setting the derivative")
            self.play(Write(f), run_time=1.2)
            t.wait_until("For the two tests")
            self.play(FadeIn(side[2]), run_time=0.6)

    def orthogonal_units(self):
        self.slide("orthogonal-units", "The symmetric line depends on units",
                   book_section="s-the-regression-fallacy-and-the-symmetric-line")
        tab = kit.table(
            [
                ["test 2 out of 100", "$0.48$", "$0.94$"],
                [r"test 2 out of 200, converted back", "$0.48$", "$1.60$"],
            ],
            header=["units", "regression slope", "orthogonal slope"], align=["l", "r", "r"], size=th.SIZE_SMALL,
        )
        rows = kit.bullets([
            r"Changing units changes the orthogonal line itself, not only its scale.",
            r"Right only for comparable scales with equal error variances.",
            r"With a known ratio of error variances: Deming regression.",
        ], size=th.SIZE_SMALL, width=11.0, marker_color=self.color)
        col = VGroup(tab, rows).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "The symmetric line has a price. "
            "Mark the retest out of 200 instead of 100, which doubles every retest score. "
            "The regression slope doubles too, and converted back to the original scale it is unchanged, at 0.48. "
            "The orthogonal slope does not behave so well. "
            "Converted back, it becomes 1.60 instead of 0.94. "
            "Changing units changes the fitted line itself, not only its scale. "
            "Orthogonal regression is the right tool only when the two variables are on comparable scales with "
            "equal error variances. "
            "With a known ratio of error variances, its generalisation is called Deming regression."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(VGroup(*tab.cells[1])), run_time=0.8)
            t.wait_until("Mark the retest")
            self.play(FadeIn(tab.cells[2][0]), run_time=0.5)
            t.wait_until("The regression slope doubles")
            self.play(FadeIn(tab.cells[2][1]), run_time=0.5)
            t.wait_until("Converted back, it")
            self.play(FadeIn(tab.cells[2][2]), FadeIn(kit.mark(tab.cells[2][2])), run_time=0.6)
            t.wait_until("Changing units")
            self.play(FadeIn(rows[0], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("Orthogonal regression is")
            self.play(FadeIn(rows[1], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("With a known ratio")
            self.play(FadeIn(rows[2], shift=RIGHT * 0.15), run_time=0.6)

    # 6. What "best" does not promise ---------------------------------------------------

    def gm_conditions(self):
        self.slide("gm-conditions", "Best, within a class",
                   book_section="s-gauss-markov-proved-and-three-ways-to-beat-it")
        box = kit.callout(
            "theorem",
            r"If $\mathbb{E}[\varepsilon] = 0$ and $\operatorname{Cov}(\varepsilon) = \sigma^2 I$, least squares "
            r"has the smallest variance among estimators that are \textbf{linear} in $y$ and \textbf{unbiased}.",
            self.tier, title="Gauss-Markov (proved in the postgraduate lecture)", width=12.0, size=th.SIZE_SMALL,
        )
        pills = VGroup(*[kit.pill(s, c) for s, c in [("linear", th.ORANGE), ("unbiased", self.color),
                                                      ("spherical errors", th.PURPLE)]]).arrange(RIGHT, buff=0.5)
        foot = note(r"Drop any one condition, and something beats least squares.", size=th.SIZE_SMALL, width=None)
        col = VGroup(box, pills, foot).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "Part six asks what the word best means. "
            "The postgraduate lecture proves the Gauss-Markov theorem: under mean-zero errors with equal "
            "variance and no correlation, least squares has the smallest variance among estimators that are "
            "linear in y and unbiased. "
            "If that slide is unfamiliar, watch it first. "
            "The theorem has three conditions: linear, unbiased, and spherical errors. "
            "Each one is essential. "
            "Drop any of them, and something beats least squares. "
            "The next three slides drop them one at a time."
        ) as t:
            t.wait_until("The postgraduate lecture proves")
            self.play(FadeIn(box, shift=UP * 0.1), run_time=0.9)
            t.wait_until("The theorem has three")
            self.play(LaggedStart(*[FadeIn(p, scale=0.8) for p in pills], lag_ratio=0.3), run_time=1.0)
            t.wait_until("Drop any of them")
            self.play(FadeIn(foot), run_time=0.6)

    def shrinkage(self):
        self.slide("shrinkage", "Drop unbiased: a shrunk slope wins",
                   book_section="s-gauss-markov-proved-and-three-ways-to-beat-it")
        ax = kit.axes([0, 20, 2], [0, 0.13, 0.02], width=6.4, height=3.8, x_numbers=[0, 4, 8, 12, 16, 20],
                      x_label=r"\lambda", y_label=r"\text{MSE}")
        ax.add(VGroup(*[kit.math_label(f"{v:.2f}", size=th.SIZE_LABEL - 2).next_to(ax.c2p(0, v), LEFT, buff=0.14)
                        for v in (0.04, 0.08, 0.12)]))
        side = VGroup(
            kit.formula(r"\hat\beta_{1,\lambda} = \frac{S_{xy}}{S_{xx} + \lambda}", size=th.SIZE_MATH_SMALL),
            kit.prose(r"$\sigma = 1$, $S_{xx} = 10$, $\beta_1 = 0.5$.", size=th.SIZE_SMALL, width=4.6),
            kit.prose(r"MSE $0.100$ at $\lambda = 0$; minimum $0.071$ at $\lambda = \sigma^2/\beta_1^2 = 4$.",
                      size=th.SIZE_SMALL, width=4.6),
            kit.prose(r"Simulation: $0.0999$ and $0.0705$.", size=th.SIZE_SMALL, width=4.6, color=th.INK_3),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        curve = ax.plot(sh_mse, x_range=[0, 20, 0.05], color=self.color, stroke_width=th.STROKE_CURVE)
        p0 = Dot(ax.c2p(0, sh_mse(0)), radius=0.08, color=th.INK)
        p4 = Dot(ax.c2p(SH_LAM, sh_mse(SH_LAM)), radius=0.09, color=th.ORANGE)
        t0 = kit.math_label(r"\text{least squares}", color=th.INK_3).next_to(p0, UR, buff=0.08)
        t4 = kit.math_label(r"\lambda = 4", color=th.ORANGE).next_to(p4, DOWN, buff=0.15)
        with self.narrate(
            "First, give up unbiasedness. "
            "Shrink the slope towards zero by adding a constant, lambda, to the denominator. "
            "The estimate is biased, but its variance falls. "
            "Here σ is 1, S x x is 10, and the true slope is 0.5. "
            "At lambda equal to zero, which is least squares, the mean squared error is 0.100. "
            "It falls as lambda grows, to a minimum of 0.071. "
            "The minimum sits at lambda equal to 4, and beyond it the error rises again. "
            "A simulation agrees with both values to within a thousandth. "
            "The best lambda depends on the unknown slope, so this shows only that a better estimator exists. "
            "Turning it into a method is the business of the chapter on model selection and regularisation."
        ) as t:
            self.play(Create(ax), run_time=0.6)
            t.wait_until("Shrink the slope")
            self.play(Write(side[0]), run_time=1.0)
            t.wait_until("Here σ is 1")
            self.play(FadeIn(side[1]), run_time=0.6)
            t.wait_until("At lambda equal to zero")
            self.play(FadeIn(p0, scale=0.5), FadeIn(t0), run_time=0.6)
            t.wait_until("It falls as")
            self.play(Create(curve), run_time=1.4)
            self.play(FadeIn(p4, scale=0.5), FadeIn(t4), FadeIn(side[2]), run_time=0.7)
            t.wait_until("A simulation agrees")
            self.play(FadeIn(side[3]), run_time=0.6)

    def midrange(self):
        self.slide("midrange", "Drop linear: the midrange wins",
                   book_section="s-gauss-markov-proved-and-three-ways-to-beat-it")
        edges = np.arange(-0.5, 0.5001, 0.02)
        ax = kit.axes([-0.5, 0.5, 0.1], [0, 7, 1], width=6.8, height=3.8, show_y_axis=False,
                      x_numbers=[-0.4, -0.2, 0, 0.2, 0.4], decimals=1, x_label=r"\text{estimate} - \beta_0")
        tab = kit.table(
            [[r"sample mean $\bar Y$ (least squares)", "$0.0167$"],
             [r"midrange $(Y_{(1)} + Y_{(n)})/2$", "$0.0043$"]],
            header=["estimator", "variance"], align=["l", "r"], size=th.SIZE_SMALL,
        )
        cap = note(r"$n = 20$, errors uniform on $[-1, 1]$, $20{,}000$ repetitions.", size=th.SIZE_SMALL, width=5.0)
        side = VGroup(cap, tab).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)

        def hist(vals, c):
            counts, _ = np.histogram(np.clip(vals, -0.4999, 0.4999), bins=edges)
            return kit.bars(ax, edges, counts / (len(vals) * 0.02), color=c, fill_opacity=0.35)

        hm = hist(MR_MEAN, th.INK_3)
        hx = hist(MR_MID, self.color)
        with self.narrate(
            "Second, give up linearity. "
            "Take the simplest model, a constant plus error, with errors uniform between minus 1 and plus 1, and twenty "
            "observations. "
            "Least squares gives the sample mean, with variance 0.0167. "
            "The midrange sits halfway between the smallest and the largest observation. "
            "It is unbiased by symmetry, but it is not linear in the data. "
            "Its variance is 0.0043, about a quarter. "
            "With uniform errors, the extremes carry most of the information about the centre. "
            "With normal errors this cannot happen: then least squares is best among all unbiased estimators, "
            "linear or not."
        ) as t:
            self.play(Create(ax), FadeIn(cap), run_time=0.7)
            t.wait_until("Least squares gives")
            self.play(FadeIn(hm, lag_ratio=0.02), FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])),
                      FadeIn(VGroup(*tab.cells[1])), run_time=1.2)
            t.wait_until("Its variance is")
            self.play(FadeIn(hx, lag_ratio=0.02), FadeIn(VGroup(*tab.cells[2])), run_time=1.2)

    def weighting(self):
        self.slide("weighting", "Drop equal variances: weights win",
                   book_section="s-gauss-markov-proved-and-three-ways-to-beat-it")
        d = kit.Derivation([
            r"\tfrac12 Y_1 + \tfrac12 Y_2 &:\quad \tfrac14 (1 + 4) = 1.25",
            r"\tfrac45 Y_1 + \tfrac15 Y_2 &:\quad \tfrac{16}{25} + \tfrac{4}{25} = 0.80",
        ], size=th.SIZE_MATH)
        rows = kit.bullets([
            r"Weights proportional to $1/\operatorname{Var}$: weighted, or generalised, least squares.",
            r"Variances unknown? Keep least squares and repair its standard errors with the sandwich estimator.",
        ], size=th.SIZE_SMALL, width=11.2, marker_color=self.color)
        cap = note(r"Two instruments measure one quantity, with variances $1$ and $4$.", size=th.SIZE_SMALL,
                   width=None)
        col = VGroup(cap, d, rows).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.narrate(
            "Third, give up equal variances. "
            "Two instruments measure the same quantity, one with variance 1 and one with variance 4. "
            "Least squares averages them equally, and the average has variance 1.25. "
            "Weight them four to one instead, in proportion to one over each variance, and the variance falls to "
            "0.80. "
            "That is weighted, or generalised, least squares. "
            "When the variances are unknown, a common alternative keeps ordinary least squares and repairs its "
            "standard errors with the sandwich estimator. "
            "It gives up some precision, but it keeps the inference honest."
        ) as t:
            self.play(FadeIn(cap), run_time=0.6)
            t.wait_until("Least squares averages")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("Weight them")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("That is weighted")
            self.play(FadeIn(rows[0], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("When the variances")
            self.play(FadeIn(rows[1], shift=RIGHT * 0.15), run_time=0.6)

    def best_summary(self):
        self.slide("best-summary", "Which condition a rival drops",
                   book_section="s-gauss-markov-proved-and-three-ways-to-beat-it")
        tab = kit.table(
            [
                ["unbiased", "shrinkage", r"MSE $0.100 \to 0.071$"],
                ["linear", "midrange, uniform errors", r"variance $0.0167 \to 0.0043$"],
                ["equal variance", "weighted least squares", r"variance $1.25 \to 0.80$"],
            ],
            header=["condition dropped", "winner", "in the example"], align="l", size=th.SIZE_SMALL, row_gap=0.32,
        )
        foot = note(r"Least squares stays a sound default; a rival that beats it tells you which assumption to "
                    r"question.", size=th.SIZE_SMALL, width=11.0)
        col = VGroup(tab, foot).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "So best has a precise and limited meaning. "
            "Least squares is best among linear unbiased estimators when the errors are spherical. "
            "Drop unbiasedness, and shrinkage cuts the error by about 30 percent in the example. "
            "Drop linearity, and the midrange cuts the variance by three quarters under uniform errors. "
            "Drop equal variances, and weights cut it by more than a third. "
            "None of this makes least squares a poor choice. "
            "When a rival beats it, the rival tells you which assumption to question."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.6)
            for r, frag in zip(tab.cells[1:], ["Drop unbiasedness", "Drop linearity", "Drop equal"]):
                t.wait_until(frag)
                self.play(FadeIn(VGroup(*r)), run_time=0.6)
            t.wait_until("None of this")
            self.play(FadeIn(foot), run_time=0.6)

    def checklist(self):
        self.slide("checklist", "A checklist for fitting a line", book_section="s-assumptions-and-when-they-fail")
        rows = kit.bullets([
            r"Plot the residuals against $x$ and in the order the data were collected.",
            r"Say whether an interval is for the mean or for one reading, and name the range of $x$ it covers.",
            r"Fit in the direction the noise runs; invert the fit to read an instrument.",
            r"Check leverage and Cook's distance, not only residuals.",
            r"Before reading a change in selected extremes as an effect, ask what regression to the mean predicts.",
            r"When a rival beats least squares, find the condition it drops.",
        ], size=th.SIZE_SMALL, width=11.8, marker_color=self.color, buff=0.3)
        self.place(rows)
        with self.narrate(
            "Here is the practice in six lines. "
            "Plot the residuals against x, and in the order the data were collected. "
            "Say whether an interval is for the mean or for one reading, and name the range of x it covers. "
            "Fit in the direction the noise runs, and invert the fit to read an instrument. "
            "Check leverage and Cook's distance, not only the residuals. "
            "Before reading a change in selected extremes as an effect, ask what regression to the mean "
            "predicts. "
            "And when a rival beats least squares, find the condition it drops."
        ) as t:
            for row, frag in zip(rows, ["Plot the residuals", "Say whether", "Fit in the direction",
                                        "Check leverage", "Before reading", "And when a rival"]):
                t.wait_until(frag)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.6)
