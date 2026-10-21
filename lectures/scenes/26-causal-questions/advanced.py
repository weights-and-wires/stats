"""Chapter 26, advanced undergraduate tier: causal methods in practice.

A longer lecture that follows the undergraduate pages and their deep file. It
teaches what neither the undergraduate lecture (potential outcomes,
randomisation, the bias split, ignorability, stratification, colliders) nor the
postgraduate lecture (graphs, backdoor and frontdoor, instruments, differences
in differences, discontinuities) covers: analysing a randomised experiment two
ways, inverse probability weighting, why the propensity score is enough, what a
regression coefficient on treatment averages, each assumption broken with
numbers, and sensitivity to an unmeasured confounder.

Numbers (checked with numpy and scipy; every one is computed in this module):

- Delivery pass, five customers: Y(1) = 9, 6, 7, 12, 5 and Y(0) = 7, 6, 4, 11, 3,
  effects 2, 0, 3, 1, 2, average 8/5 = 1.6. Pass bought by customers 2, 3, 5:
  treated mean of Y(1) = 6, control mean of Y(0) = 9, naive difference -3.
- Sorting simulation (seed 2601, 4000 customers): baseline orders N(10, 3),
  P(pass) = logistic((B - 10) / 1.5), constant effect 2. Baseline mean 11.87 for
  pass-holders and 8.31 for the rest; naive difference 5.53.
- Fertiliser, 8 plots: treated 7, 9, 8, 10 (mean 8.50), control 5, 6, 8, 4
  (mean 5.75), difference 2.75. 70 labellings; 3 reach 2.75 (p = 3/70 = 0.0429);
  6 reach |2.75| (two-sided 6/70 = 0.0857); differences run -3.25 to 3.25.
  s1^2 = 1.667, s0^2 = 2.917, SE = sqrt(1.667/4 + 2.917/4) = 1.070.
- Neyman check (40 units, 20 treated, 20,000 assignments, seeds 2602 and 2603):
  constant effect: variance of the estimate 0.370 (theory 0.370), formula mean
  0.370, coverage 94.2 per cent. Effects +3 and -3 (S_tau^2 = 9.23): variance
  0.652 (theory 0.655), formula mean 0.885, coverage 97.3 per cent.
- Fisher test power (seed 2604, 2000 experiments of 8 plots, effects +2 and -2
  alternating, Y(0) ~ N(10, 1)): the difference-in-means randomisation test at
  5 per cent rejects in 1.65 per cent.
- Exam course, three strata (n 200, 100, 100; treated 20, 50, 80): e = 0.1,
  0.5, 0.8; treated means 41, 52, 66; control means 36, 47, 58. Naive 58.00 -
  39.96 = 18.04; stratum effects 5, 5, 8; stratified 5.75 = IPW 5.75. Weights
  10, 2, 1.25 (treated) and 1.11, 2, 5 (control); weighted counts 200, 100, 100
  in each arm.
- IPW sweep (seed 2631, 3000 studies of n = 1000, X binary, e = 0.5 in X = 0 and
  e1 in X = 1, effect 2 and 10, ATE 6): standard deviation of the plain
  weighted estimator against the normalised one at e1 = 0.5, 0.8, 0.9, 0.95,
  0.98: 3.81, 4.44, 5.33, 6.99, 10.83 against 0.69, 0.73, 0.86, 1.07, 1.60.
- Trimming at e1 = 0.98 (seed 2632): normalised estimator mean 6.2, SD 1.5;
  trimmed at 0.05 (drops the X = 1 stratum) mean 1.99, SD 0.44.
- Balance (seed 2633, 5000 units, three covariates, logit e = 0.9 x1 - 0.6 x2
  + 0.3 x3): standardised mean differences 0.76, -0.46, 0.21 raw; 0.00, 0.01,
  0.00 after weighting (-0.002 rounds to 0.00).
- Regression weights: strata of 100, treated 50 and 90, effects 2 and 10. ATE 6;
  ATT (50 x 2 + 90 x 10)/140 = 7.14; weights 25 and 9 give 4.12 (4.1176), shares
  0.735 and 0.265; treated shares 0.357 and 0.643. The regression coefficient
  for n = 200 to 100,000 (seed 2634): 4.12, 4.03, 4.23, 4.22, 4.12.
- Collider: the population coefficients are (-0.5, 0.5). Simulation (seed 2635)
  of the coefficient on T for n = 100, 1000, 10,000, 100,000 and 1,000,000: about
  -0.52, -0.52, -0.50, -0.50, -0.50, against 0.02, -0.02, -0.01, 0.00, 0.00
  unadjusted.
- Omitted variable (seed 2636, n = 200,000): tau = 1, gamma = 3, bias gamma/2 =
  1.5, coefficient 2.50; with U in the model 1.00 and 3.00.
- Invented, illustrative interference model (not data): risk = 0.5 (1 - 0.7 v)(1 - 0.6 c). At c = 0.5: 0.35
  against 0.105, a difference of 0.245. Everyone vaccinated against nobody:
  0.06 against 0.50, a difference of 0.44.
- Hidden versions (invented, illustrative): effects 4, 2, 0, chosen in proportion 0.6, 0.3, 0.1: mean 3.0.
- Rosenbaum, 70 of 100 discordant pairs: worst-case p at gamma = 1, 1.5, 2 is
  0.00004, 0.025, 0.28 (1.6027 gives 0.05); probabilities 1/(1 + gamma) and
  gamma/(1 + gamma): 0.5; 0.4 to 0.6; 0.333 to 0.667.
- E-value E = RR + sqrt(RR (RR - 1)): 1.69, 2.37, 3.41, 5.45, 7.46 for RR = 1.2,
  1.5, 2, 3, 4. Bias factor E^2/(2E - 1) = 1.33, 1.80, 2.00 at E = 2, 3, 3.41.
- Scoreboard (seed 8, n = 100,000, X binary, e = 0.5 and 0.9, effects 2 and 10,
  ATE 6): naive 14.27 (population value 14.29), stratified 6.03, plain IPW 6.49,
  normalised 6.01, regression 4.13. Two hundred repetitions (seed 2640): SD of
  the plain estimator 0.58, of the normalised one 0.08 (long-run 0.55 and 0.09).
"""

import itertools

from manim import *
from scipy import optimize, stats

import kit
from kit import theme as th

# Spoken forms for names the voice would misread. Word-for-word replacements, so
# the sentence count never changes.
SAY = {"Neyman": "Nay-man", "Hájek": "Hah-yek", "VanderWeele": "Vander-Weel"}


def spoken_form(text: str) -> str:
    for a, b in SAY.items():
        text = text.replace(a, b)
    return text


# Foundations ------------------------------------------------------------------

Y1U = np.array([9, 6, 7, 12, 5])
Y0U = np.array([7, 6, 4, 11, 3])
TU = np.array([0, 1, 1, 0, 1])
EFFU = Y1U - Y0U
ATE_U = float(EFFU.mean())
NAIVE_U = float(Y1U[TU == 1].mean() - Y0U[TU == 0].mean())


def _sorting():
    r = kit.rng(2601)
    n = 4000
    b = r.normal(10, 3, n)
    e = 1 / (1 + np.exp(-(b - 10) / 1.5))
    t = r.random(n) < e
    y0 = b + r.normal(0, 1, n)
    y1 = y0 + 2
    y = np.where(t, y1, y0)
    return b, t, float(y[t].mean() - y[~t].mean())


SORT_B, SORT_T, SORT_NAIVE = _sorting()
B_TREATED = float(SORT_B[SORT_T].mean())
B_CONTROL = float(SORT_B[~SORT_T].mean())

# Fisher and Neyman ------------------------------------------------------------

FERT_T = np.array([7, 9, 8, 10])
FERT_C = np.array([5, 6, 8, 4])
FERT_Y = np.r_[FERT_T, FERT_C]
FERT_OBS = float(FERT_T.mean() - FERT_C.mean())
LABELS = [np.array(c) for c in itertools.combinations(range(8), 4)]
MASKS = np.array([[i in c for i in range(8)] for c in LABELS])
DIFFS = (MASKS * FERT_Y).sum(1) / 4 - ((~MASKS) * FERT_Y).sum(1) / 4
P_ONE = int((DIFFS >= FERT_OBS - 1e-9).sum())
P_TWO = int((np.abs(DIFFS) >= FERT_OBS - 1e-9).sum())
S1SQ, S0SQ = float(FERT_T.var(ddof=1)), float(FERT_C.var(ddof=1))
FERT_SE = float(np.sqrt(S1SQ / 4 + S0SQ / 4))


def _shuffles():
    r = kit.rng(2611)
    picks = r.choice(len(LABELS), 4, replace=False)
    return [LABELS[i] for i in picks]


SHUFFLES = _shuffles()


def neyman_check(seed: int, half_effect: float, reps: int = 20000, n: int = 40):
    r = kit.rng(seed)
    y0 = r.normal(10, 2, n)
    tau = np.where(np.arange(n) % 2 == 0, half_effect, -half_effect).astype(float)
    y1 = y0 + tau
    order = r.random((reps, n)).argsort(1)
    tr, co = order[:, : n // 2], order[:, n // 2:]
    m1, m0 = y1[tr].mean(1), y0[co].mean(1)
    est = m1 - m0
    v = y1[tr].var(1, ddof=1) / (n // 2) + y0[co].var(1, ddof=1) / (n // 2)
    cover = np.abs(est - tau.mean()) <= 1.96 * np.sqrt(v)
    return float(est.var()), float(v.mean()), float(cover.mean())


NEY_CONST = neyman_check(2602, 0.0)
NEY_HET = neyman_check(2603, 3.0)


def fisher_power(seed: int = 2604, reps: int = 2000):
    r = kit.rng(seed)
    rejected = 0
    for _ in range(reps):
        y0 = r.normal(10, 1, 8)
        tau = np.array([2, -2] * 4)
        y1 = y0 + tau
        p = r.permutation(8)
        t, c = p[:4], p[4:]
        full = np.zeros(8)
        full[t], full[c] = y1[t], y0[c]
        obs = y1[t].mean() - y0[c].mean()
        dd = (MASKS * full).sum(1) / 4 - ((~MASKS) * full).sum(1) / 4
        rejected += (np.abs(dd) >= abs(obs) - 1e-9).mean() <= 0.05
    return rejected / reps


FISHER_REJECT = fisher_power()

# Weighting --------------------------------------------------------------------

STR_N = np.array([200, 100, 100])
STR_NT = np.array([20, 50, 80])
STR_NC = STR_N - STR_NT
STR_E = STR_NT / STR_N
STR_MT = np.array([41.0, 52.0, 66.0])
STR_MC = np.array([36.0, 47.0, 58.0])
STR_EFF = STR_MT - STR_MC
MEAN_T = float((STR_NT * STR_MT).sum() / STR_NT.sum())
MEAN_C = float((STR_NC * STR_MC).sum() / STR_NC.sum())
NAIVE_STR = MEAN_T - MEAN_C
STRATIFIED = float((STR_N * STR_EFF).sum() / STR_N.sum())
IPW_STR = float(((STR_NT * STR_MT / STR_E).sum() - (STR_NC * STR_MC / (1 - STR_E)).sum()) / STR_N.sum())
W_T = 1 / STR_E
W_C = 1 / (1 - STR_E)


def ipw_study(r, e1: float, reps: int, n: int = 1000, trim: float | None = None, chunk: int = 500):
    """Plain and normalised IPW estimates over `reps` simulated studies."""
    ht, hj = [], []
    for _ in range(reps // chunk):
        x = r.binomial(1, 0.5, (chunk, n))
        e = np.where(x == 1, e1, 0.5)
        t = r.binomial(1, e)
        y = 50 + 15 * x + np.where(x == 1, 10.0, 2.0) * t + r.normal(0, 5, (chunk, n))
        keep = np.ones_like(e, bool) if trim is None else (e >= trim) & (e <= 1 - trim)
        w1, w0 = t / e * keep, (1 - t) / (1 - e) * keep
        ht.append((w1 * y).sum(1) / n - (w0 * y).sum(1) / n)
        hj.append((w1 * y).sum(1) / w1.sum(1) - (w0 * y).sum(1) / w0.sum(1))
    return np.concatenate(ht), np.concatenate(hj)


SWEEP_E = [0.5, 0.8, 0.9, 0.95, 0.98]


def _sweep():
    r = kit.rng(2631)
    out = {}
    for e1 in SWEEP_E:
        out[e1] = ipw_study(r, e1, 3000)
    return out


SWEEP = _sweep()
SWEEP_HT = [float(SWEEP[e][0].std()) for e in SWEEP_E]
SWEEP_HJ = [float(SWEEP[e][1].std()) for e in SWEEP_E]
HT90, HJ90 = SWEEP[0.9]
_trim_r = kit.rng(2632)
_, TRIM_FULL = ipw_study(_trim_r, 0.98, 3000)
_, TRIM_CUT = ipw_study(_trim_r, 0.98, 3000, trim=0.05)

# Balance ----------------------------------------------------------------------


def _balance():
    r = kit.rng(2633)
    n = 5000
    x = r.normal(size=(n, 3))
    e = 1 / (1 + np.exp(-(0.9 * x[:, 0] - 0.6 * x[:, 1] + 0.3 * x[:, 2])))
    t = r.random(n) < e
    w = np.where(t, 1 / e, 1 / (1 - e))
    raw, wtd = [], []
    for j in range(3):
        sd = np.sqrt((x[t, j].var() + x[~t, j].var()) / 2)
        raw.append((x[t, j].mean() - x[~t, j].mean()) / sd)
        m1 = np.average(x[t, j], weights=w[t])
        m0 = np.average(x[~t, j], weights=w[~t])
        wtd.append((m1 - m0) / sd)
    return raw, wtd


SMD_RAW, SMD_WTD = _balance()

# Regression weights -----------------------------------------------------------

RW_A, RW_B = 100 * 0.5 * 0.5, 100 * 0.9 * 0.1
BETA_REG = (RW_A * 2 + RW_B * 10) / (RW_A + RW_B)
ATT_REG = (50 * 2 + 90 * 10) / 140
SHARE_ATE = (0.5, 0.5)
SHARE_ATT = (50 / 140, 90 / 140)
SHARE_REG = (RW_A / (RW_A + RW_B), RW_B / (RW_A + RW_B))


def _reg_growth():
    r = kit.rng(2634)
    out = []
    for n in [200, 1000, 5000, 25000, 100000]:
        x = r.binomial(1, 0.5, n)
        e = np.where(x == 1, 0.9, 0.5)
        t = r.binomial(1, e)
        y = 50 + 15 * x + np.where(x == 1, 10.0, 2.0) * t + r.normal(0, 5, n)
        d = np.c_[np.ones(n), t, x]
        beta = np.linalg.lstsq(d, y, rcond=None)[0]
        res = y - d @ beta
        se = np.sqrt(res @ res / (n - 3) * np.linalg.inv(d.T @ d)[1, 1])
        out.append((n, float(beta[1]), float(se)))
    return out


REG_GROWTH = _reg_growth()

# Broken assumptions -----------------------------------------------------------


def _collider():
    r = kit.rng(2635)
    out = []
    for n in [100, 1000, 10000, 100000, 1000000]:
        t, y = r.normal(size=n), r.normal(size=n)
        c = t + y + r.normal(size=n)
        d = np.c_[np.ones(n), t, c]
        beta = np.linalg.lstsq(d, y, rcond=None)[0]
        res = y - d @ beta
        se = np.sqrt(res @ res / (n - 3) * np.linalg.inv(d.T @ d)[1, 1])
        out.append((n, float(beta[1]), float(se), float(np.polyfit(t, y, 1)[0])))
    return out


COLLIDER = _collider()
COLL_POP = np.linalg.solve(np.array([[1.0, 1.0], [1.0, 3.0]]), np.array([0.0, 1.0]))


def _ovb():
    r = kit.rng(2636)
    n = 200000
    u, v = r.normal(size=n), r.normal(size=n)
    t = u + v
    y = 1.0 * t + 3.0 * u + r.normal(size=n)
    naive = float(np.polyfit(t, y, 1)[0])
    both = np.linalg.lstsq(np.c_[np.ones(n), t, u], y, rcond=None)[0]
    return naive, float(both[1]), float(both[2])


OVB_NAIVE, OVB_ADJ, OVB_U = _ovb()


def risk(v: float, c: float) -> float:
    return 0.5 * (1 - 0.7 * v) * (1 - 0.6 * c)


VERS = np.array([4.0, 2.0, 0.0])
MIX = np.array([0.6, 0.3, 0.1])
VERS_MEAN = float(VERS @ MIX)

# Sensitivity ------------------------------------------------------------------


def worst_p(gamma: float, wins: int = 70, pairs: int = 100) -> float:
    return float(stats.binom.sf(wins - 1, pairs, gamma / (1 + gamma)))


GAMMA_CRIT = float(optimize.brentq(lambda g: worst_p(g) - 0.05, 1.0, 3.0))


def evalue(rr: float) -> float:
    return rr + float(np.sqrt(rr * (rr - 1)))


def bias_factor(e: float) -> float:
    return e * e / (2 * e - 1)


# Scoreboard -------------------------------------------------------------------


def _scoreboard():
    r = kit.rng(8)
    n = 100_000
    x = r.binomial(1, 0.5, n)
    e = np.where(x == 1, 0.9, 0.5)
    t = r.binomial(1, e)
    y = 50 + 15 * x + np.where(x == 1, 10.0, 2.0) * t + r.normal(0, 5, n)
    naive = y[t == 1].mean() - y[t == 0].mean()
    strat = sum(np.mean(x == k) * (y[(t == 1) & (x == k)].mean() - y[(t == 0) & (x == k)].mean()) for k in (0, 1))
    w1, w0 = t / e, (1 - t) / (1 - e)
    ht = np.mean(w1 * y) - np.mean(w0 * y)
    hj = (w1 @ y) / w1.sum() - (w0 @ y) / w0.sum()
    ols = np.linalg.lstsq(np.c_[np.ones(n), t, x], y, rcond=None)[0][1]
    return [float(v) for v in (naive, strat, ht, hj, ols)]


SCORE = _scoreboard()


def _score_spread():
    r = kit.rng(2640)
    ht, hj = [], []
    for _ in range(200):
        n = 100_000
        x = r.binomial(1, 0.5, n)
        e = np.where(x == 1, 0.9, 0.5)
        t = r.binomial(1, e)
        y = 50 + 15 * x + np.where(x == 1, 10.0, 2.0) * t + r.normal(0, 5, n)
        w1, w0 = t / e, (1 - t) / (1 - e)
        ht.append(np.mean(w1 * y) - np.mean(w0 * y))
        hj.append((w1 @ y) / w1.sum() - (w0 @ y) / w0.sum())
    return float(np.std(ht)), float(np.std(hj))


SD_HT40, SD_HJ40 = _score_spread()


# Drawing helpers --------------------------------------------------------------


def f1(v: float) -> str:
    return f"{v:.1f}"


def f2(v: float) -> str:
    return f"{v:.2f}"


def minus(v: float, d: int = 2) -> str:
    """TeX for a signed number with a true minus sign."""
    s = f"{abs(v):.{d}f}"
    return f"-{s}" if v < 0 else s


def columns(vals, names, colors, ymax, width=6.0, height=3.4, gap=0.3, fmt="{:.2f}", name_size=th.SIZE_LABEL,
            value_size=th.SIZE_LABEL):
    """A bar chart built from rectangles; `.bars`, `.values`, `.names` hold the parts."""
    n = len(vals)
    bw = (width - gap * (n - 1)) / n
    base = Line(LEFT * width / 2, RIGHT * width / 2, color=th.INK_3, stroke_width=th.STROKE_AXIS)
    bars, values, nms = VGroup(), VGroup(), VGroup()
    for i, (v, nm, c) in enumerate(zip(vals, names, colors)):
        x = -width / 2 + bw / 2 + i * (bw + gap)
        h = max(v / ymax * height, 0.03)
        bar = Rectangle(width=bw, height=h, fill_color=c, fill_opacity=0.85, stroke_width=0)
        bar.move_to([x, h / 2, 0])
        lab = kit.label(fmt.format(v), size=value_size, color=th.INK_2, weight=MEDIUM)
        lab.next_to(bar, UP, buff=0.1)
        name = kit.label(nm, size=name_size, color=th.INK_3)
        name.next_to(base, DOWN, buff=0.15).set_x(x)
        bars.add(bar)
        values.add(lab)
        nms.add(name)
    group = VGroup(base, bars, values, nms)
    group.bars, group.values, group.names = bars, values, nms
    return group


def tile(text, color, size=th.SIZE_BODY, side=1.05):
    sq = Square(side_length=side, fill_color=th.tint(color, 0.16), fill_opacity=1, stroke_color=color,
                stroke_width=2.5)
    lab = kit.label(str(text), size=size, color=th.INK, weight=MEDIUM)
    lab.move_to(sq)
    return VGroup(sq, lab)


def lax(x_range, lo, hi, step, width, height, x_numbers=None, x_label=None, y_ticks=(), decimals=0,
        y_decimals=0, y_label=None):
    """Axes for curves that can be negative; the baseline sits at the bottom.

    The axes run from 0 to `hi - lo`; place values with `at`.
    """
    ax = kit.axes(x_range, [0, hi - lo, step], width=width, height=height, x_numbers=x_numbers,
                  x_label=x_label, decimals=decimals)
    ax.y0 = lo
    edge = VGroup(Line(ax.c2p(x_range[0], 0), ax.c2p(x_range[0], hi - lo), color=th.INK_3,
                       stroke_width=th.STROKE_AXIS))
    for v in y_ticks:
        p = ax.c2p(x_range[0], v - lo)
        edge.add(Line(p + LEFT * 0.06, p + RIGHT * 0.06, color=th.INK_3, stroke_width=th.STROKE_AXIS))
        lab = kit.math_label(f"{v:.{y_decimals}f}", size=th.SIZE_LABEL - 2, color=th.INK_3)
        lab.next_to(p, LEFT, buff=0.14)
        edge.add(lab)
    if y_label:
        yl = kit.math_label(y_label, size=th.SIZE_LABEL, color=th.INK_3)
        yl.next_to(ax.c2p(x_range[0], hi - lo), UP, buff=0.15)
        edge.add(yl)
    ax.add(edge)
    return ax


def at(ax, x: float, y: float):
    return ax.c2p(x, y - ax.y0)


def hline(ax, y, x0, x1, color, dashed=True, stroke=2.5):
    cls = DashedLine if dashed else Line
    return cls(at(ax, x0, y), at(ax, x1, y), color=color, stroke_width=stroke)


class Lecture(kit.Lecture):
    def speak(self, text: str):
        return self.narrate(text, say=spoken_form(text))

    def construct(self):
        self.title_slide(
            narration=(
                "Causal questions, in practice. When does a fitted relationship tell you what would happen if "
                "you intervened? This lecture is about doing the analysis, and about knowing how far to trust it."
            )
        )
        self.recap()
        self.f_two_outcomes()
        self.f_sorting()
        self.plan()
        # Analysing a randomised experiment.
        self.fert_data()
        self.sharp_null()
        self.fisher_p()
        self.neyman_pieces()
        self.neyman_variance()
        self.unestimable()
        self.conservative_sim()
        self.fisher_vs_neyman()
        # Weighting.
        self.weights_idea()
        self.ipw_derivation()
        self.ipw_strata()
        self.pseudo_population()
        self.variance_blowup()
        self.hajek()
        self.trimming()
        # The propensity score.
        self.balance_step()
        self.ignorability_step()
        self.love_plot()
        # What regression averages.
        self.fwl()
        self.weights_formula()
        self.two_strata()
        self.weights_bars()
        self.more_data()
        self.what_to_do()
        # Assumptions broken.
        self.collider_number()
        self.collider_more_data()
        self.ovb()
        self.interference()
        self.versions()
        # Sensitivity.
        self.how_strong()
        self.rosenbaum_pairs()
        self.rosenbaum_table()
        self.evalue_bound()
        self.evalue_solve()
        self.evalue_curve()
        self.evalue_reading()
        # Scoreboard and workflow.
        self.scoreboard_setup()
        self.scoreboard()
        self.workflow()
        self.closing_slide(
            [
                r"Randomised: a permutation test, and Neyman's conservative standard error.",
                r"Weighting rebuilds a balanced population; normalise the weights and watch the overlap.",
                r"A regression coefficient averages stratum effects with its own weights.",
                r"Name which assumption fails, and by how much.",
                r"Report how strong a hidden confounder would have to be.",
            ],
            narration=(
                "Here is what to keep. "
                "If you randomised, analyse by the randomisation: a permutation test for any effect, and "
                "Neyman's conservative standard error for the average. "
                "If you did not, weighting rebuilds a balanced population, but it gets noisy when the overlap is "
                "thin, so normalise the weights and look at them. "
                "A regression coefficient on treatment is an average of stratum effects with weights of its own, "
                "and more data does not move it to the average you wanted. "
                "Each assumption fails in a way you can put a number on. "
                "And because ignorability cannot be tested, report how strong a hidden confounder would have to "
                "be to overturn the result. "
                "The next chapter drops a different assumption: that your observations are interchangeable."
            ),
            stepping_up=(
                "The postgraduate lecture draws the causal structure as a graph and adds instruments, differences "
                "in differences, and discontinuities. The research tier fits the weights and the outcome model with "
                "flexible machine learning."
            ),
            book_section="s-stepping-up",
        )

    # Opening -----------------------------------------------------------------

    def recap(self):
        self.slide("recap", "Where this lecture sits", book_section="s-what-you-already-know")

        def card(head, color, body, filled=False):
            h = kit.label(head, size=th.SIZE_LABEL, color=color, weight=SEMIBOLD)
            b = kit.prose(body, size=th.SIZE_LABEL, color=th.INK_2, width=5.5)
            col = VGroup(h, b).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
            panel = RoundedRectangle(width=6.1, height=col.height + 0.7, corner_radius=0.12,
                                     fill_color=th.tint(color, 0.10 if filled else 0.05), fill_opacity=1,
                                     stroke_color=color if filled else th.RULE, stroke_width=2.5 if filled else 1.5)
            col.move_to(panel).align_to(panel, LEFT).shift(RIGHT * 0.3)
            return VGroup(panel, col)

        ug = card("Undergraduate lecture", th.tier_color("undergrad"),
                  r"Potential outcomes; the difference in means under randomisation; selection bias; ignorability "
                  r"and the propensity score; stratification, regression, and colliders; blocking.")
        pg = card("Postgraduate lecture", th.tier_color("postgrad"),
                  r"Causal graphs and the do-operator; d-separation; backdoor and frontdoor adjustment; instruments "
                  r"and the local average treatment effect; differences in differences; discontinuities.")
        tall = max(ug.height, pg.height)
        for c in (ug, pg):
            c[0].stretch_to_fit_height(tall)
            c[1].align_to(c[0], UP).shift(DOWN * 0.3)
        row = VGroup(ug, pg).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        line1 = kit.prose(r"\textbf{This lecture adds:} analysing experiments, weighting, what regression averages, how "
                          r"assumptions fail, and sensitivity.", size=th.SIZE_SMALL, color=th.INK, width=12.4)
        line2 = kit.prose(r"\textbf{Watch first if the basics are unfamiliar:} undergraduate slides \textit{Two potential "
                          r"outcomes per unit}, \textit{What randomisation buys you}, and \textit{Ignorability given "
                          r"X, and the propensity score}.", size=th.SIZE_LABEL, color=th.INK_3, width=12.4)
        col = VGroup(row, line1, line2).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        self.place(col)
        with self.speak(
            "Here is where this lecture sits. "
            "The undergraduate lecture defines potential outcomes, shows that randomisation makes the difference "
            "in means equal to the average treatment effect, splits a confounded comparison into an effect and a "
            "selection bias, and adjusts by stratifying or regressing. "
            "The postgraduate lecture draws the causal structure as a graph, decides what to adjust for with the "
            "backdoor and frontdoor criteria, and reaches for instruments, differences in differences, and "
            "discontinuities. "
            "This lecture adds material that neither video covers. "
            "It covers the working methods behind those ideas: how to analyse an experiment, how to weight, what a "
            "regression coefficient really averages, how each assumption fails, and how to measure your doubt. "
            "If potential outcomes or ignorability are unfamiliar to you, watch the undergraduate slides called Two "
            "potential outcomes per unit, What randomisation buys you, and Ignorability given X, and the propensity "
            "score. "
            "Then come back. "
            "The next two slides rebuild the bare minimum with a fresh example."
        ) as t:
            t.wait_until("The undergraduate lecture defines")
            self.play(FadeIn(ug, shift=UP * 0.1), run_time=0.8)
            t.wait_until("The postgraduate lecture draws")
            self.play(FadeIn(pg, shift=UP * 0.1), run_time=0.8)
            t.wait_until("This lecture adds")
            self.play(FadeIn(line1, shift=UP * 0.1), run_time=0.8)
            t.wait_until("If potential outcomes")
            self.play(FadeIn(line2, shift=UP * 0.1), run_time=0.8)

    def f_two_outcomes(self):
        self.slide("two-outcomes-again", "A fresh example: a delivery pass",
                   book_section="s-potential-outcomes-and-the-fundamental-problem")
        rows = [[f"${i + 1}$", f"${TU[i]}$", f"${Y1U[i]}$", f"${Y0U[i]}$", f"${EFFU[i]}$"] for i in range(5)]
        tab = kit.table(rows, header=["Customer", "Pass $T$", "$Y(1)$", "$Y(0)$", "$Y(1) - Y(0)$"],
                        align="c", size=th.SIZE_SMALL, row_gap=0.2, col_gap=0.55)
        side = VGroup(
            kit.prose(rf"Average effect: $+{f1(ATE_U)}$ orders.", size=th.SIZE_SMALL, width=4.6, color=self.color),
            kit.prose(rf"Naive comparison: ${int(Y1U[TU == 1].mean())} - {int(Y0U[TU == 0].mean())} = "
                      rf"{int(NAIVE_U)}$.", size=th.SIZE_SMALL, width=4.6, color=th.BAD),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(tab, side).arrange(RIGHT, buff=0.7)
        self.place(group)
        fade = []
        for i in range(5):
            fade.append(tab.cells[i + 1][3 if TU[i] == 1 else 2])
        fade_eff = [tab.cells[i + 1][4] for i in range(5)]
        with self.speak(
            "Start with a fresh example. "
            "A food-delivery app sells a monthly delivery pass, and you count each customer's orders next month. "
            "Every customer has two potential outcomes: the orders with the pass, and the orders without it. "
            "The gap between them is that customer's effect, and the five gaps average to "
            f"{f1(ATE_U)} orders. "
            "But you never see both. "
            "A customer who bought the pass shows only the first number, and one who did not shows only the "
            "second. "
            "Compare the group averages instead. "
            f"The pass-holders ordered {int(Y1U[TU == 1].mean())} times on average and the others "
            f"{int(Y0U[TU == 0].mean())}, so the naive comparison says minus {int(abs(NAIVE_U))}. "
            f"The truth is plus {f1(ATE_U)}. "
            "The comparison has the wrong sign, because of who chose to buy the pass."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.7)
            t.wait_until("Every customer has")
            self.play(*[FadeIn(VGroup(*r)) for r in tab.cells[1:]], run_time=1.4)
            t.wait_until("The gap between")
            self.play(FadeIn(side[0]), run_time=0.6)
            t.wait_until("But you never see both")
            self.play(*[m.animate.set_opacity(0.15) for m in fade + fade_eff], run_time=1.2)
            t.wait_until("Compare the group")
            self.play(FadeIn(side[1]), run_time=0.7)

    def f_sorting(self):
        self.slide("sorting-again", "Who takes the pass decides the comparison",
                   book_section="s-confounding-ignorability-and-the-propensity-score")
        ax = kit.axes([0, 20, 5], [0, 0.21, 0.05], width=7.4, height=3.7, show_y_axis=False,
                      x_numbers=[0, 5, 10, 15, 20], x_label=r"\text{usual monthly orders}")
        side = VGroup(
            kit.prose(r"$4{,}000$ customers; the pass adds $2$ orders for everyone.", size=th.SIZE_SMALL,
                      width=4.6),
            kit.prose(rf"Naive difference: ${f2(SORT_NAIVE)}$.", size=th.SIZE_SMALL, width=4.6, color=th.BAD),
            kit.prose(r"True effect: $2.00$.", size=th.SIZE_SMALL, width=4.6, color=self.color),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        kt = stats.gaussian_kde(SORT_B[SORT_T])
        kc = stats.gaussian_kde(SORT_B[~SORT_T])
        ct = kit.density(ax, lambda v: float(kt(v)[0]), x_range=[0, 20], color=th.ORANGE, fill_opacity=0.12)
        cc = kit.density(ax, lambda v: float(kc(v)[0]), x_range=[0, 20], color=self.color, fill_opacity=0.12)
        mt = kit.vline(ax, B_TREATED, 0.185, color=th.ORANGE)
        mc = kit.vline(ax, B_CONTROL, 0.185, color=self.color)
        lt = kit.math_label(rf"{f1(B_TREATED)}", color=th.ORANGE).next_to(ax.c2p(B_TREATED, 0.185), UP, buff=0.06)
        lc = kit.math_label(rf"{f1(B_CONTROL)}", color=self.color).next_to(ax.c2p(B_CONTROL, 0.185), UP, buff=0.06)
        leg = VGroup(kit.pill("bought the pass", th.ORANGE, size=th.SIZE_LABEL),
                     kit.pill("did not", self.color, size=th.SIZE_LABEL)).arrange(RIGHT, buff=0.25)
        leg.next_to(ax, UP, buff=0.2).align_to(ax, LEFT)
        with self.speak(
            "Here is the same trap at scale. "
            "Simulate four thousand customers with different usual orders, and give everyone the same true effect "
            "of 2 orders. "
            "Let heavy users be more likely to buy the pass. "
            "The pass-holders then start from a higher baseline: "
            f"{f1(B_TREATED)} orders against {f1(B_CONTROL)} for the rest. "
            f"A difference in group averages mixes the pass with that head start, and reports {f1(SORT_NAIVE)} "
            "where the truth is 2. "
            "This sorting is confounding. "
            "Randomisation would have made the two curves overlap. "
            "Everything in this lecture is a way of getting back to overlapping curves, or of admitting honestly "
            "that you cannot."
        ) as t:
            self.play(Create(ax), FadeIn(leg), run_time=0.8)
            t.wait_until("Let heavy")
            self.play(Create(cc.curve), FadeIn(cc.area), Create(ct.curve), FadeIn(ct.area), run_time=1.6)
            t.wait_until("The pass-holders then")
            self.play(Create(mt), Create(mc), FadeIn(lt), FadeIn(lc), run_time=1.0)
            t.wait_until("A difference in group")
            self.play(FadeIn(side[0]), FadeIn(side[1]), run_time=0.8)
            t.wait_until("This sorting is")
            self.play(FadeIn(side[2]), run_time=0.7)

    def plan(self):
        self.slide("plan", "Six practical themes", book_section="s-what-you-already-know")
        rows = kit.bullets(
            [
                r"How do you analyse a randomised experiment? Fisher and Neyman.",
                r"How does inverse probability weighting work, and when is it noisy?",
                r"Why is the propensity score enough, and how do you check balance?",
                r"What does a regression coefficient on treatment really average?",
                r"How does each assumption fail, with numbers?",
                r"How strong would a hidden confounder have to be?",
            ],
            size=th.SIZE_BODY, width=11.8, marker_color=self.color,
        )
        foot = kit.prose(r"\textit{A scoreboard and a workflow close the lecture.}", size=th.SIZE_SMALL,
                         color=th.INK_3, width=None)
        col = VGroup(rows, foot).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col)
        with self.speak(
            "Six themes organise the rest of the lecture. "
            "First, how to analyse a randomised experiment, with Fisher's answer and Neyman's. "
            "Second, inverse probability weighting, and why it can be noisy. "
            "Third, the propensity score: why it is enough, and how to check balance. "
            "Fourth, what a regression coefficient on treatment really averages. "
            "Fifth, how each assumption fails, with numbers. "
            "Sixth, how to measure your doubt about a hidden confounder. "
            "A scoreboard and a workflow close the lecture."
        ) as t:
            for row, frag in zip(rows, ["First, how", "Second, inverse", "Third, the", "Fourth, what", "Fifth, how",
                                        "Sixth, how"]):
                t.wait_until(frag)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("A scoreboard")
            self.play(FadeIn(foot), run_time=0.6)

    # Theme one: a randomised experiment --------------------------------------

    def fert_data(self):
        self.slide("fertiliser", "Eight plots, four fertilised",
                   book_section="s-two-ways-to-analyse-a-randomised-experiment")
        ax = kit.axes([3, 11, 1], [0, 1, 1], width=9.6, height=0.4, show_y_axis=False,
                      x_numbers=[3, 4, 5, 6, 7, 8, 9, 10, 11], x_label=r"\text{yield}")
        ax.y_axis.set_opacity(0)
        ry, rc = 1.5, 0.7
        dt = VGroup(*[Dot(ax.c2p(v, 0) + UP * ry, radius=0.12, color=th.ORANGE) for v in FERT_T])
        dc = VGroup(*[Dot(ax.c2p(v, 0) + UP * rc, radius=0.12, color=self.color) for v in FERT_C])
        # The two eights share a column: nudge the control dot up so both show.
        mt = Line(ax.c2p(FERT_T.mean(), 0) + UP * (ry - 0.35), ax.c2p(FERT_T.mean(), 0) + UP * (ry + 0.35),
                  color=th.ORANGE, stroke_width=6)
        mc = Line(ax.c2p(FERT_C.mean(), 0) + UP * (rc - 0.35), ax.c2p(FERT_C.mean(), 0) + UP * (rc + 0.35),
                  color=self.color, stroke_width=6)
        lt = kit.prose(rf"fertilised, mean ${FERT_T.mean():.2f}$", size=th.SIZE_LABEL, color=th.ORANGE, width=None)
        lc = kit.prose(rf"control, mean ${FERT_C.mean():.2f}$", size=th.SIZE_LABEL, color=self.color, width=None)
        lt.next_to(ax.c2p(6.6, 0) + UP * ry, LEFT, buff=0.1)
        lc.next_to(ax.c2p(8.5, 0) + UP * rc, RIGHT, buff=0.1)
        diff = kit.prose(rf"Difference in means: ${FERT_OBS:.2f}$", size=th.SIZE_BODY, color=th.INK, width=None)
        diff.next_to(ax, UP, buff=1.7)
        grp = VGroup(ax, dt, dc, mt, mc, lt, lc, diff)
        self.place(grp)
        with self.speak(
            "Theme one: analysing a randomised experiment. "
            "Take eight plots of land, with four chosen at random to receive a fertiliser. "
            "The fertilised yields are 7, 9, 8, and 10. "
            "The control yields are 5, 6, 8, and 4. "
            f"The fertilised mean is {FERT_T.mean():.2f}, the control mean is {FERT_C.mean():.2f}, and the "
            f"difference is {FERT_OBS:.2f}. "
            "Is that a real effect, or could the coin flips alone produce it? "
            "Two traditions answer this in different ways. "
            "Both start from the one thing you controlled: the assignment."
        ) as t:
            self.play(Create(ax), run_time=0.7)
            t.wait_until("The fertilised yields")
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in dt], lag_ratio=0.25), FadeIn(lt), run_time=1.4)
            t.wait_until("The control yields")
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in dc], lag_ratio=0.25), FadeIn(lc), run_time=1.4)
            t.wait_until("The fertilised mean")
            self.play(Create(mt), Create(mc), FadeIn(diff), run_time=1.0)

    def sharp_null(self):
        self.slide("sharp-null", "Fisher: shuffle the labels",
                   book_section="s-two-ways-to-analyse-a-randomised-experiment")
        tiles = VGroup(*[tile(int(v), self.color) for v in FERT_Y]).arrange(RIGHT, buff=0.18)
        caption = kit.prose(r"Sharp null: $Y_i(1) = Y_i(0)$ for every plot, so the eight yields are fixed.",
                            size=th.SIZE_SMALL, color=th.INK_2, width=11.0)
        diff = kit.prose(rf"difference in means: ${FERT_OBS:.2f}$", size=th.SIZE_BODY, color=th.INK, width=None)
        count = kit.prose(r"$\binom{8}{4} = 70$ equally likely labellings", size=th.SIZE_BODY, color=th.INK_3,
                          width=None)
        col = VGroup(caption, tiles, diff, count).arrange(DOWN, buff=0.55)
        self.place(col)
        real = np.arange(4)

        def colour_for(mask):
            return [th.ORANGE if m else self.color for m in mask]

        def paint(lab):
            m = np.zeros(8, bool)
            m[lab] = True
            return m, [tile(int(v), c)[0] for v, c in zip(FERT_Y, colour_for(m))]

        def diff_text(mask):
            d = FERT_Y[mask].mean() - FERT_Y[~mask].mean()
            return kit.prose(rf"difference in means: ${d:.2f}$", size=th.SIZE_BODY, color=th.INK, width=None
                             ).move_to(diff, aligned_edge=LEFT).align_to(diff, LEFT)

        for tl in tiles:
            tl[0].set_fill(th.tint(self.color, 0.16)).set_stroke(self.color)
        with self.speak(
            "Fisher's idea is to assume the fertiliser did nothing to any plot. "
            "This is the sharp null. "
            "Then each plot's yield would have been the same whichever group it landed in, so the eight yields "
            "are fixed numbers. "
            "The only thing that was random is which four plots got the treated label. "
            "There are 70 ways to choose four plots from eight, and each was equally likely. "
            "Shuffle the labels, and every shuffle gives another difference in means. "
            "Here are four of them. "
            f"Then comes the labelling you actually drew, which gave {FERT_OBS:.2f}. "
            "Where does it sit among all 70?"
        ) as t:
            self.play(FadeIn(caption), FadeIn(tiles), run_time=1.0)
            t.wait_until("There are 70")
            self.play(FadeIn(count), FadeIn(diff), run_time=0.8)
            t.wait_until("Shuffle the labels")
            self.play(FadeIn(kit.mark(diff)), run_time=0.2)
            t.wait_until("Here are four")
            for lab in SHUFFLES:
                m, new = paint(lab)
                self.play(*[tl[0].animate.set_fill(th.tint(c, 0.28)).set_stroke(c)
                            for tl, c in zip(tiles, colour_for(m))],
                          Transform(diff, diff_text(m)), run_time=0.7)
                self.wait(0.55)
            t.wait_until("Then comes")
            m, new = paint(real)
            self.play(*[tl[0].animate.set_fill(th.tint(c, 0.28)).set_stroke(c)
                        for tl, c in zip(tiles, colour_for(m))],
                      Transform(diff, diff_text(m)), run_time=0.8)

    def fisher_p(self):
        self.slide("fisher-p", "Count the labellings at least as extreme",
                   book_section="s-two-ways-to-analyse-a-randomised-experiment")
        vals = np.arange(-3.25, 3.26, 0.5)
        counts = [int(np.isclose(DIFFS, v).sum()) for v in vals]
        edges = np.arange(-3.5, 3.51, 0.5)
        ax = kit.axes([-3.5, 3.5, 1], [0, 10, 2], width=7.2, height=3.6, x_numbers=[-3, -2, -1, 0, 1, 2, 3],
                      show_y_axis=False, x_label=r"\text{difference in means}")
        side = VGroup(
            kit.prose(rf"Difference $\ge {FERT_OBS:.2f}$: ${P_ONE}$ of $70$.", size=th.SIZE_SMALL, width=5.0,
                      color=th.BAD),
            kit.prose(rf"One-sided $p = {P_ONE}/70 = {P_ONE / 70:.3f}$.", size=th.SIZE_SMALL, width=5.0),
            kit.prose(rf"Two-sided: ${P_TWO}/70 = {P_TWO / 70:.3f}$.", size=th.SIZE_SMALL, width=5.0),
            kit.prose(r"No normal curve assumed.", size=th.SIZE_SMALL, width=5.0, color=th.INK_3),
        ).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        bars = kit.bars(ax, edges, counts, color=self.color, fill_opacity=0.35)
        hot = [i for i, v in enumerate(vals) if v >= FERT_OBS - 1e-9]
        for i in hot:
            bars[i].set_fill(th.BAD, opacity=0.6).set_stroke(th.BAD)
        obs = kit.vline(ax, FERT_OBS, 10, color=th.INK)
        with self.speak(
            "Do this for all 70 labellings and plot the differences. "
            "The histogram is symmetric, centred on zero, and runs from minus 3.25 to 3.25. "
            f"How many labellings give {FERT_OBS:.2f} or more? "
            f"Only {['zero', 'one', 'two', 'three'][P_ONE]}. "
            f"So the exact one-sided p-value is {P_ONE} out of 70, which is {P_ONE / 70:.3f}. "
            f"Counting both tails gives {P_TWO} out of 70, which is {P_TWO / 70:.3f}. "
            "You assumed no normal curve. "
            "The randomisation itself is the model, the same permutation logic you may have met in the chapter on "
            "resampling."
        ) as t:
            self.play(Create(ax), run_time=0.7)
            self.play(LaggedStart(*[FadeIn(b, shift=UP * 0.1) for b in bars], lag_ratio=0.08), run_time=1.6)
            t.wait_until("How many")
            self.play(Create(obs), *[bars[i].animate.set_fill(th.BAD, opacity=0.8) for i in hot], run_time=0.8)
            t.wait_until("Only")
            self.play(FadeIn(side[0]), run_time=0.6)
            t.wait_until("So the exact")
            self.play(FadeIn(side[1]), run_time=0.6)
            t.wait_until("Counting both")
            self.play(FadeIn(side[2]), run_time=0.6)
            t.wait_until("You assumed")
            self.play(FadeIn(side[3]), run_time=0.6)

    def neyman_pieces(self):
        self.slide("neyman-pieces", "Neyman: a sample without replacement",
                   book_section="s-two-ways-to-analyse-a-randomised-experiment")
        head = kit.prose(r"Hold all $2n$ potential outcomes fixed. Only the assignment is random.",
                         size=th.SIZE_SMALL, width=11.5)
        f1_ = kit.formula(r"\operatorname{Var}(\bar Y_1) = \frac{S_1^2}{n_1} - \frac{S_1^2}{n}",
                          size=th.SIZE_MATH_SMALL)
        f2_ = kit.formula(r"\operatorname{Var}(\bar Y_0) = \frac{S_0^2}{n_0} - \frac{S_0^2}{n}",
                          size=th.SIZE_MATH_SMALL)
        f3_ = kit.formula(r"\operatorname{Cov}(\bar Y_1, \bar Y_0) = -\frac{S_{10}}{n}", size=th.SIZE_MATH_SMALL)
        foot = kit.prose(r"$S_1^2$, $S_0^2$, $S_{10}$: variances and covariance of the fixed $Y_i(1)$, $Y_i(0)$, "
                         r"dividing by $n-1$.", size=th.SIZE_LABEL, color=th.INK_3, width=11.5)
        col = VGroup(head, f1_, f2_, f3_, foot).arrange(DOWN, buff=0.42, aligned_edge=LEFT)
        self.place(col)
        with self.speak(
            "Neyman asks a different question: how precisely does the difference in means estimate the average "
            "effect over these eight plots? "
            "Hold every plot's two potential outcomes fixed. "
            "Only the assignment is random. "
            "The treated mean is then a sample of four, drawn without replacement, from the eight values of Y one. "
            "The sampling formula gives three results. "
            "The variance of the treated mean is S one squared over n one, minus S one squared over n. "
            "The control mean has the matching form. "
            "And the two means move against each other, with covariance minus S one-zero over n."
        ) as t:
            self.play(FadeIn(head), run_time=0.8)
            t.wait_until("The sampling formula")
            self.play(FadeIn(foot), run_time=0.6)
            t.wait_until("The variance of the treated")
            self.play(Write(f1_), run_time=1.2)
            t.wait_until("The control mean")
            self.play(Write(f2_), run_time=1.0)
            t.wait_until("And the two means")
            self.play(Write(f3_), run_time=1.0)

    def neyman_variance(self):
        self.slide("neyman-variance", "Putting the pieces together",
                   book_section="s-two-ways-to-analyse-a-randomised-experiment")
        d = kit.Derivation([
            r"\operatorname{Var}(\hat\tau) &= \operatorname{Var}(\bar Y_1) + \operatorname{Var}(\bar Y_0) "
            r"- 2\operatorname{Cov}(\bar Y_1, \bar Y_0)",
            r"&= \frac{S_1^2}{n_1} - \frac{S_1^2}{n} + \frac{S_0^2}{n_0} - \frac{S_0^2}{n} + \frac{2S_{10}}{n}",
            r"&= \frac{S_1^2}{n_1} + \frac{S_0^2}{n_0} - \frac{S_1^2 + S_0^2 - 2S_{10}}{n}",
            r"&= \frac{S_1^2}{n_1} + \frac{S_0^2}{n_0} - \frac{S_\tau^2}{n}",
        ], size=th.SIZE_MATH_SMALL - 3, buff=0.28)
        note = kit.prose(r"$S_\tau^2$ is the variance of the individual effects $Y_i(1) - Y_i(0)$.",
                         size=th.SIZE_SMALL, color=th.INK_3, width=11.5)
        col = VGroup(d, note).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col)
        with self.speak(
            "Combine them. "
            "The variance of the difference is the two variances, minus twice the covariance. "
            "Substitute, and the covariance turns into a plus term. "
            "Gather the terms over n into one bracket. "
            "That bracket is the variance of the individual effects, S tau squared. "
            "So the variance of your estimate is S one squared over n one, plus S zero squared over n zero, minus "
            "S tau squared over n. "
            "The last term can only make the variance smaller. "
            "But look at what it needs."
        ) as t:
            self.play(d.show(0), run_time=1.2)
            t.wait_until("Substitute")
            self.play(d.show(1), run_time=1.2)
            t.wait_until("Gather the terms")
            self.play(d.show(2), run_time=1.2)
            t.wait_until("That bracket")
            self.play(d.show(3), FadeIn(note), run_time=1.2)

    def unestimable(self):
        self.slide("unestimable", "The term you can never estimate",
                   book_section="s-two-ways-to-analyse-a-randomised-experiment")
        f = kit.formula(r"\operatorname{Var}(\hat\tau) = \frac{S_1^2}{n_1} + \frac{S_0^2}{n_0}", r"- \frac{S_\tau^2}{n}",
                        size=th.SIZE_MATH)
        f[1].set_color(th.BAD)
        brace = Brace(f[1], DOWN, color=th.BAD, buff=0.1)
        bl = kit.label("needs both outcomes of every plot", size=th.SIZE_LABEL, color=th.BAD)
        bl.next_to(brace, DOWN, buff=0.12)
        calc = kit.formula(rf"\widehat{{\operatorname{{SE}}}} = \sqrt{{\frac{{{S1SQ:.2f}}}{{4}} + "
                           rf"\frac{{{S0SQ:.2f}}}{{4}}}} = {FERT_SE:.2f}", size=th.SIZE_MATH_SMALL)
        note = kit.prose(r"Conservative: too large, unless every plot has the same effect.", size=th.SIZE_SMALL,
                         color=th.INK_2, width=11.0)
        col = VGroup(VGroup(f, brace, bl), calc, note).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.speak(
            "The last term needs both potential outcomes for every plot, and no experiment ever shows you both. "
            "So it cannot be estimated, and the usual standard error drops it. "
            f"For the fertiliser, the two sample variances are {S1SQ:.2f} and {S0SQ:.2f}. "
            f"The estimated standard error is the root of {S1SQ:.2f} over 4 plus {S0SQ:.2f} over 4, which is "
            f"{FERT_SE:.2f}. "
            "This standard error is conservative: it is too large, unless the effect is the same on every plot. "
            "That is the safe direction to be wrong in."
        ) as t:
            self.play(Write(f), run_time=1.4)
            t.wait_until("The last term needs")
            self.play(GrowFromCenter(brace), FadeIn(bl), run_time=0.8)
            t.wait_until("For the fertiliser")
            self.play(Write(calc), run_time=1.4)
            t.wait_until("This standard error")
            self.play(FadeIn(note), run_time=0.7)

    def conservative_sim(self):
        self.slide("conservative", "Conservative, and exact when effects are constant",
                   book_section="s-two-ways-to-analyse-a-randomised-experiment")
        v1, e1, c1 = NEY_CONST
        v2, e2, c2 = NEY_HET
        names = ["true", "formula"]
        ymax = 1.0
        p1 = columns([v1, e1], names, [self.color, th.ORANGE], ymax, width=4.6, height=3.0, fmt="{:.3f}")
        p2 = columns([v2, e2], names, [self.color, th.ORANGE], ymax, width=4.6, height=3.0, fmt="{:.3f}")
        t1 = kit.prose(rf"same effect for all: coverage ${100 * c1:.1f}\%$", size=th.SIZE_LABEL, color=th.INK_3,
                       width=None)
        t2 = kit.prose(rf"effects $+3$ and $-3$: coverage ${100 * c2:.1f}\%$", size=th.SIZE_LABEL, color=th.INK_3,
                       width=None)
        left = VGroup(p1, t1).arrange(DOWN, buff=0.5)
        right = VGroup(p2, t2).arrange(DOWN, buff=0.5)
        head = kit.prose(r"$40$ units, $20$ treated, $20{,}000$ random assignments", size=th.SIZE_SMALL,
                         color=th.INK_2, width=None)
        col = VGroup(head, VGroup(left, right).arrange(RIGHT, buff=0.9, aligned_edge=DOWN)).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.speak(
            "Check it by simulation. "
            "Take 40 units and assign 20 at random, twenty thousand times. "
            f"When every unit has the same effect, the true variance of the estimate is {v1:.3f}, and the "
            f"formula's average is {e1:.3f}. "
            f"They match, and a 95 percent interval covers {100 * c1:.1f} percent of the time. "
            "Next, let the effect be plus 3 for half the units and minus 3 for the other half. "
            f"The true variance falls to {v2:.3f}, because the last term has switched on. "
            f"The formula still reports {e2:.3f} on average, and coverage rises to {100 * c2:.1f} percent. "
            "Conservative, as promised."
        ) as t:
            self.play(FadeIn(head), run_time=0.6)
            t.wait_until("When every unit")
            self.play(Create(p1[0]), FadeIn(p1.names), FadeIn(t1), run_time=0.7)
            self.play(GrowFromEdge(p1.bars[0], DOWN), FadeIn(p1.values[0]), run_time=0.8)
            self.play(GrowFromEdge(p1.bars[1], DOWN), FadeIn(p1.values[1]), run_time=0.8)
            t.wait_until("Next, let the effect")
            self.play(Create(p2[0]), FadeIn(p2.names), FadeIn(t2), run_time=0.7)
            t.wait_until("The true variance falls")
            self.play(GrowFromEdge(p2.bars[0], DOWN), FadeIn(p2.values[0]), run_time=0.8)
            t.wait_until("The formula still")
            self.play(GrowFromEdge(p2.bars[1], DOWN), FadeIn(p2.values[1]), run_time=0.8)

    def fisher_vs_neyman(self):
        self.slide("fisher-neyman", "Two questions, two answers",
                   book_section="s-two-ways-to-analyse-a-randomised-experiment")

        def card(head, color, lines):
            h = kit.label(head, size=th.SIZE_LABEL, color=color, weight=SEMIBOLD)
            b = kit.bullets(lines, size=th.SIZE_LABEL, width=5.4, marker_color=color, buff=0.22)
            col = VGroup(h, b).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
            panel = RoundedRectangle(width=6.1, height=col.height + 0.7, corner_radius=0.12,
                                     fill_color=th.tint(color, 0.05), fill_opacity=1, stroke_color=th.RULE,
                                     stroke_width=1.5)
            col.move_to(panel).align_to(panel, LEFT).shift(RIGHT * 0.3)
            return VGroup(panel, col)

        fc = card("Fisher", th.ORANGE, [r"Did any unit respond?", r"Sharp null: $Y_i(1) = Y_i(0)$ for all $i$.",
                                        r"Exact p-value from the shuffles."])
        nc = card("Neyman", self.color, [r"What is the average effect?", r"Estimate, standard error, interval.",
                                         r"Conservative if effects differ."])
        row = VGroup(fc, nc).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        for c in (fc, nc):
            c[0].stretch_to_fit_height(max(fc.height, nc.height))
            c[1].align_to(c[0], UP).shift(DOWN * 0.3)
        row = VGroup(fc, nc).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        ex = kit.prose(rf"Half the plots $+2$, half $-2$: average effect $0$. The mean-based test rejects in "
                       rf"${100 * FISHER_REJECT:.1f}\%$ of experiments.", size=th.SIZE_SMALL, color=th.INK_2,
                       width=12.0)
        col = VGroup(row, ex).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.speak(
            "Keep the two apart. "
            "Fisher asks whether any plot responded. "
            "Neyman asks what the average response is. "
            "Suppose a fertiliser helps half the plots by 2 and harms the other half by 2. "
            "The average effect is zero. "
            "Fisher's sharp null is false, because plots did respond. "
            f"Yet in a simulation of eight plots with this pattern, a test built on the difference in means "
            f"rejected in only {100 * FISHER_REJECT:.1f} percent of experiments. "
            "A statistic that averages cannot see effects that cancel. "
            "Fisher's method lets you choose a different statistic, so choose one that matches the effect you "
            "fear."
        ) as t:
            t.wait_until("Fisher asks")
            self.play(FadeIn(fc, shift=UP * 0.1), run_time=0.8)
            t.wait_until("Neyman asks")
            self.play(FadeIn(nc, shift=UP * 0.1), run_time=0.8)
            t.wait_until("Suppose a fertiliser")
            self.play(FadeIn(ex), run_time=0.9)

    # Theme two: weighting -----------------------------------------------------

    def weights_idea(self):
        self.slide("weights-idea", "Each treated unit stands in for 1/e units",
                   book_section="s-weighting-by-the-inverse-propensity")
        n_dots = 10
        row1 = VGroup(*[Dot(radius=0.2, color=th.ORANGE if i < 2 else th.INK_4) for i in range(n_dots)]
                      ).arrange(RIGHT, buff=0.38)
        row2 = VGroup(*[Dot(radius=0.2, color=th.ORANGE) for _ in range(n_dots)]).arrange(RIGHT, buff=0.38)
        l1 = kit.prose(r"One group of ten: two treated, $e = 0.2$.", size=th.SIZE_SMALL, color=th.INK_2,
                       width=None)
        l2 = kit.prose(r"Weight $1/e = 5$: the treated stand for all ten.", size=th.SIZE_SMALL,
                       color=th.ORANGE, width=None)
        top = VGroup(l1, row1).arrange(DOWN, buff=0.3)
        bot = VGroup(l2, row2).arrange(DOWN, buff=0.3)
        foot = kit.prose(r"Untreated units get weight $1/(1-e)$, which is $1.25$ here.", size=th.SIZE_SMALL,
                         color=th.INK_3, width=None)
        col = VGroup(top, bot, foot).arrange(DOWN, buff=0.7)
        self.place(col)
        # The clones come from the two treated dots.
        clones = [row2[i * 5 + j] for i in range(2) for j in range(5)]
        for d in clones:
            d.save_state()
        with self.speak(
            "Theme two: weighting. "
            "Stratifying needs enough units in every cell of the covariates. "
            "Weighting copes with many covariates, because it needs only the propensity score. "
            "Picture one group of ten customers where 20 percent were treated. "
            "Two got the treatment, and eight did not. "
            "Those two are all you know about what treatment does to people like this. "
            "So let each stand in for five: give each treated customer a weight of one over e, which is 5. "
            "Five copies of each rebuild a treated group the size of the whole group. "
            "Untreated customers get the matching weight, one over one minus e."
        ) as t:
            self.play(FadeIn(l1), FadeIn(row1), run_time=0.9)
            t.wait_until("Those two are all")
            self.play(*[Indicate(row1[i], color=th.ORANGE, scale_factor=1.4) for i in range(2)], run_time=1.0)
            t.wait_until("So let each")
            self.play(FadeIn(l2), run_time=0.6)
            for d, k in zip(clones, [0, 0, 0, 0, 0, 1, 1, 1, 1, 1]):
                d.move_to(row1[k].get_center())
                d.set_opacity(0)
            self.play(*[d.animate.restore() for d in clones], run_time=1.6)
            t.wait_until("Untreated customers")
            self.play(FadeIn(foot), run_time=0.7)

    def ipw_derivation(self):
        self.slide("ipw-derivation", "Why the weighted average is unbiased",
                   book_section="s-weighting-by-the-inverse-propensity")
        d = kit.Derivation([
            r"\mathbb{E}\!\left[\frac{TY}{e(X)}\right] &= \mathbb{E}\!\left[\frac{\mathbb{E}[T\,Y(1) \mid X]}{e(X)}"
            r"\right]",
            r"&= \mathbb{E}\!\left[\frac{\mathbb{E}[T \mid X]\;\mathbb{E}[Y(1) \mid X]}{e(X)}\right]",
            r"&= \mathbb{E}[Y(1)]",
        ])
        notes = kit.bullets([
            r"Consistency, $TY = TY(1)$, and the tower property.",
            r"Ignorability splits the product, given $X$.",
            r"$\mathbb{E}[T \mid X] = e(X)$ cancels the denominator, which needs $e(X) > 0$.",
        ], size=th.SIZE_SMALL, width=11.5, marker_color=self.color, buff=0.22)
        col = VGroup(d, notes).arrange(DOWN, buff=0.55, aligned_edge=LEFT)
        self.place(col)
        with self.speak(
            "Why does that work? "
            "Take the weighted outcome T times Y over e of X, and average it. "
            "First, a treated unit's observed outcome is Y of one, so T times Y equals T times Y of one. "
            "Averaging over units that share the same X, the numerator becomes the expectation of T times Y of one "
            "given X. "
            "Second, ignorability lets you split that product into the expectation of T given X, times the "
            "expectation of Y of one given X. "
            "Third, the expectation of T given X is e of X, which cancels the denominator. "
            "That is why e of X must be above zero. "
            "What remains is the average of Y of one."
        ) as t:
            self.play(d.show(0), run_time=1.2)
            t.wait_until("First, a treated")
            self.play(FadeIn(notes[0], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("Second, ignorability")
            self.play(d.show(1), FadeIn(notes[1], shift=RIGHT * 0.15), run_time=1.2)
            t.wait_until("Third, the expectation")
            self.play(d.show(2), FadeIn(notes[2], shift=RIGHT * 0.15), run_time=1.2)

    def ipw_strata(self):
        self.slide("ipw-strata", "An exam-prep course, three strata",
                   book_section="s-weighting-by-the-inverse-propensity")
        rows = []
        for k, name in enumerate(["low prior score", "middle", "high prior score"]):
            rows.append([name, f"${STR_N[k]}$", f"${STR_NT[k]}$", f"${STR_E[k]:.1f}$", f"${STR_MT[k]:.0f}$",
                         f"${STR_MC[k]:.0f}$", f"${W_T[k]:.2f}$", f"${W_C[k]:.2f}$"])
        tab = kit.table(rows, header=["stratum", "$n$", "enrolled", "$e$", "mean (enrolled)", "mean (not)",
                                      "weight, enrolled", "weight, not"], align=["l"] + ["r"] * 7,
                        size=th.SIZE_LABEL, col_gap=0.4, row_gap=0.2)
        res = VGroup(
            kit.prose(rf"Naive: ${MEAN_T:.2f} - {MEAN_C:.2f} = {NAIVE_STR:.2f}$.", size=th.SIZE_SMALL, width=None,
                      color=th.BAD),
            kit.prose(rf"Stratum effects ${STR_EFF[0]:.0f},\ {STR_EFF[1]:.0f},\ {STR_EFF[2]:.0f}$; stratified "
                      rf"${STRATIFIED:.2f}$.", size=th.SIZE_SMALL, width=None),
            kit.prose(rf"Weighted: $\hat\tau_{{\mathrm{{IPW}}}} = {IPW_STR:.2f}$, the same.", size=th.SIZE_SMALL,
                      width=None, color=self.color),
        ).arrange(DOWN, buff=0.28, aligned_edge=LEFT)
        col = VGroup(tab, res).arrange(DOWN, buff=0.55, aligned_edge=LEFT)
        self.place(col)
        with self.speak(
            "Here is a small example. "
            "Students choose whether to take an exam-prep course, and three groups differ by prior score. "
            "Low scorers rarely enrol: 20 of 200. "
            "High scorers usually do: 80 of 100. "
            "Within each group, enrolled students score higher. "
            f"Pool everyone, and the naive gap is {NAIVE_STR:.1f} points, mostly because enrolled students were "
            "stronger to begin with. "
            f"Within strata the effects are 5, 5, and 8, so the stratified answer is {STRATIFIED:.2f}. "
            "Next, weight. "
            f"Each enrolled low scorer counts {W_T[0]:.0f} times, because only a tenth enrolled. "
            "Each unenrolled high scorer counts 5 times. "
            f"The weighted estimate is {IPW_STR:.2f}, exactly the stratified answer."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.6)
            t.wait_until("Low scorers rarely")
            self.play(*[FadeIn(VGroup(*r[:6])) for r in tab.cells[1:]], run_time=1.4)
            t.wait_until("Pool everyone")
            self.play(FadeIn(res[0]), run_time=0.7)
            t.wait_until("Within strata")
            self.play(FadeIn(res[1]), run_time=0.7)
            t.wait_until("Next, weight")
            self.play(*[FadeIn(VGroup(*r[6:])) for r in tab.cells[1:]], run_time=1.0)
            t.wait_until("The weighted estimate")
            self.play(FadeIn(res[2]), run_time=0.7)

    def pseudo_population(self):
        self.slide("pseudo-population", "Weighting rebuilds a balanced population",
                   book_section="s-weighting-by-the-inverse-propensity")
        ymax = 220.0
        raw_t = list(STR_NT)
        raw_c = list(STR_NC)
        wt_t = [float(a * b) for a, b in zip(STR_NT, W_T)]
        wt_c = [float(a * b) for a, b in zip(STR_NC, W_C)]
        width, height = 8.4, 3.6
        base = Line(LEFT * width / 2, RIGHT * width / 2, color=th.INK_3, stroke_width=th.STROKE_AXIS)
        bw = 0.8
        cx = [-2.7, 0.0, 2.7]

        def bars(ts, cs):
            g = VGroup()
            for x, a, b in zip(cx, ts, cs):
                for off, v, col in ((-0.45, a, th.ORANGE), (0.45, b, self.color)):
                    h = max(v / ymax * height, 0.03)
                    r = Rectangle(width=bw, height=h, fill_color=col, fill_opacity=0.85, stroke_width=0)
                    r.move_to([x + off, h / 2, 0])
                    g.add(r)
            return g

        raw = bars(raw_t, raw_c)
        wtd = bars(wt_t, wt_c)

        def counts(vals_t, vals_c, bar_group):
            out = VGroup()
            for i, v in enumerate([x for pair in zip(vals_t, vals_c) for x in pair]):
                out.add(kit.label(f"{int(round(v))}", size=th.SIZE_LABEL, color=th.INK_2, weight=MEDIUM).next_to(
                    bar_group[i], UP, buff=0.08))
            return out

        raw_lab = counts(raw_t, raw_c, raw)
        wtd_lab = counts(wt_t, wt_c, wtd)
        names = VGroup(*[kit.label(n, size=th.SIZE_LABEL, color=th.INK_3).move_to([x, -0.4, 0])
                         for x, n in zip(cx, ["low", "middle", "high"])])
        leg = VGroup(kit.pill("enrolled", th.ORANGE, size=th.SIZE_LABEL),
                     kit.pill("not enrolled", self.color, size=th.SIZE_LABEL)).arrange(RIGHT, buff=0.25)
        leg.move_to([0, height + 0.5, 0])
        cap = kit.label("raw counts", size=th.SIZE_LABEL, color=th.INK_3).move_to([width / 2 - 0.4, height + 0.5, 0])
        chart = VGroup(base, names, raw, leg)
        self.place(VGroup(chart, cap, wtd, raw_lab, wtd_lab))
        cap2 = kit.label("weighted counts", size=th.SIZE_LABEL, color=th.INK_3).move_to(cap)
        with self.speak(
            "Weighting rebuilds a population. "
            "Here are the raw counts. "
            "Enrolled students are rare among low scorers, 20 against 180, and common among high scorers, 80 "
            "against 20. "
            "So the two groups are different mixes of student, and comparing them is unfair. "
            "Apply the weights. "
            "Each enrolled low scorer counts 10, so those 20 students become 200. "
            "The 180 who did not enrol count a little over 1 each, and become 200 too. "
            "Every stratum has the same number in both groups: 200, 100, and 100. "
            "Enrolled and not enrolled are balanced on prior score by construction, so comparing them is fair."
        ) as t:
            self.play(Create(base), FadeIn(names), FadeIn(leg), FadeIn(cap), run_time=0.8)
            t.wait_until("Here are the raw")
            self.play(*[GrowFromEdge(b, DOWN) for b in raw], FadeIn(raw_lab), run_time=1.2)
            t.wait_until("Apply the weights")
            self.play(Transform(raw, wtd), Transform(cap, cap2), FadeOut(raw_lab), run_time=2.0)
            self.play(FadeIn(wtd_lab), run_time=0.6)
            t.wait_until("Every stratum has")
            self.play(Indicate(raw, color=th.INK, scale_factor=1.03), run_time=1.0)

    def variance_blowup(self):
        self.slide("variance-blowup", "Weights explode when overlap is thin",
                   book_section="s-weighting-by-the-inverse-propensity")
        ax = kit.axes([0.45, 1.0, 0.1], [0, 12, 2], width=7.4, height=3.8, x_numbers=[0.5, 0.6, 0.7, 0.8, 0.9, 1.0],
                      y_numbers=[0, 4, 8, 12], decimals=1, x_label=r"e \text{ in the second stratum}",
                      y_label=r"\text{standard error}")
        side = VGroup(
            kit.prose(r"$3{,}000$ studies of $1{,}000$ units each.", size=th.SIZE_SMALL, width=4.4),
            kit.prose(r"At $e = 0.98$ each untreated unit there weighs $50$.", size=th.SIZE_SMALL, width=4.4),
            kit.prose(r"Look at the weights before you estimate.", size=th.SIZE_SMALL, width=4.4, color=th.INK_3),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        leg = kit.legend([(r"\text{plain weighting}", th.ORANGE), (r"\text{normalised}", self.color)])
        right = VGroup(leg, side).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        group = VGroup(ax, right).arrange(RIGHT, buff=0.6)
        self.place(group)
        pts_h = [ax.c2p(e, v) for e, v in zip(SWEEP_E, SWEEP_HT)]
        pts_j = [ax.c2p(e, v) for e, v in zip(SWEEP_E, SWEEP_HJ)]
        lh = VMobject(color=th.ORANGE, stroke_width=th.STROKE_CURVE).set_points_smoothly(pts_h)
        lj = VMobject(color=self.color, stroke_width=th.STROKE_CURVE).set_points_smoothly(pts_j)
        dh = VGroup(*[Dot(p, radius=0.08, color=th.ORANGE) for p in pts_h])
        dj = VGroup(*[Dot(p, radius=0.08, color=self.color) for p in pts_j])
        with self.speak(
            "The price of weighting is variance. "
            "Squeeze the overlap: let the share treated in one stratum climb from one half towards 98 percent. "
            "Each untreated unit there then carries a weight of up to 50. "
            "This chart shows the standard error of two weighted estimators, over three thousand simulated "
            "studies of a thousand units. "
            f"The plain weighted estimator climbs from {SWEEP_HT[0]:.1f} to {SWEEP_HT[-1]:.1f}. "
            "Its estimates swing with a few heavily weighted units. "
            f"The normalised version, in blue, stays below {math_ceil(max(SWEEP_HJ)):.1f}. "
            "Thin overlap is the real danger in weighting, and you can see it before you estimate anything: look "
            "at the weights."
        ) as t:
            self.play(Create(ax), FadeIn(leg), run_time=0.9)
            t.wait_until("Squeeze the overlap")
            self.play(FadeIn(side[0]), run_time=0.6)
            t.wait_until("Each untreated")
            self.play(FadeIn(side[1]), run_time=0.6)
            t.wait_until("This chart shows")
            self.play(Create(lh), FadeIn(dh), run_time=1.2)
            self.play(Create(lj), FadeIn(dj), run_time=1.0)
            t.wait_until("Thin overlap")
            self.play(FadeIn(side[2]), run_time=0.6)

    def hajek(self):
        self.slide("hajek", "Normalising the weights",
                   book_section="s-weighting-by-the-inverse-propensity")
        f_pl = kit.formula(r"\hat\mu_1 = \frac1n\sum_i \frac{T_i Y_i}{e_i}", size=th.SIZE_MATH_SMALL)
        f_hj = kit.formula(r"\tilde\mu_1 = \frac{\sum_i T_i Y_i / e_i}{\sum_i T_i / e_i}", size=th.SIZE_MATH_SMALL)
        f_pl.set_color(th.ORANGE)
        f_hj.set_color(self.color)
        fs = VGroup(f_pl, f_hj).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        ax = kit.axes([-10, 22, 5], [0, 0.5, 0.1], width=6.4, height=2.9, show_y_axis=False,
                      x_numbers=[-10, 0, 6, 12, 22], x_label=r"\text{estimate of the effect}")
        note = kit.prose(rf"Standard errors at $e = 0.9$: ${float(HT90.std()):.1f}$ plain, ${float(HJ90.std()):.2f}$ "
                         r"normalised. The truth is $6$.", size=th.SIZE_LABEL, color=th.INK_2, width=6.4)
        right = VGroup(ax, note).arrange(DOWN, buff=0.4)
        group = VGroup(fs, right).arrange(RIGHT, buff=0.7)
        self.place(group)
        kh = stats.gaussian_kde(HT90)
        kj = stats.gaussian_kde(HJ90)
        ch = kit.density(ax, lambda v: float(kh(v)[0]), x_range=[-10, 22], color=th.ORANGE, fill_opacity=0.12)
        cj = kit.density(ax, lambda v: float(kj(v)[0]), x_range=[-10, 22], color=self.color, fill_opacity=0.12)
        tv = kit.vline(ax, 6, 0.5, color=th.INK)
        with self.speak(
            "The fix is to normalise. "
            "Instead of dividing each sum by n, divide by the sum of the weights in that arm. "
            "This is the Hájek estimator. "
            "The weights still correct the mix, but a run of large weights can no longer drag the level of the "
            "estimate with them. "
            "Here are three thousand estimates at a propensity of 0.9. "
            f"The plain estimator, wide and flat, has a standard error of {float(HT90.std()):.1f}. "
            f"The normalised one has {float(HJ90.std()):.2f}. "
            "Both centre near the truth, which is 6. "
            "The normalised estimator is no longer exactly unbiased, but it trades a little small-sample bias for a "
            "great deal of stability."
        ) as t:
            self.play(Write(f_pl), run_time=1.0)
            t.wait_until("Instead of dividing")
            self.play(Write(f_hj), run_time=1.2)
            t.wait_until("Here are three")
            self.play(Create(ax), Create(tv), run_time=0.7)
            self.play(Create(ch.curve), FadeIn(ch.area), run_time=1.0)
            t.wait_until("The normalised one")
            self.play(Create(cj.curve), FadeIn(cj.area), run_time=1.0)
            t.wait_until("Both centre")
            self.play(FadeIn(note), run_time=0.7)

    def trimming(self):
        self.slide("trimming", "Trimming buys precision and changes the question",
                   book_section="s-weighting-by-the-inverse-propensity")
        line = NumberLine(x_range=[0, 9, 1], length=10.0, color=th.INK_3, include_numbers=False,
                          stroke_width=th.STROKE_AXIS)
        nums = VGroup(*[kit.math_label(f"{v}", size=th.SIZE_LABEL - 2).next_to(line.n2p(v), DOWN, buff=0.18)
                        for v in range(10)])

        def bar(m, s, y, col, text):
            b = Line(line.n2p(m - s) + UP * y, line.n2p(m + s) + UP * y, color=col, stroke_width=9)
            caps = VGroup(*[Line(line.n2p(v) + UP * (y - 0.15), line.n2p(v) + UP * (y + 0.15), color=col,
                                 stroke_width=3) for v in (m - s, m + s)])
            dot = Dot(line.n2p(m) + UP * y, radius=0.1, color=col)
            return VGroup(b, caps, dot)

        mf, sf = float(TRIM_FULL.mean()), float(TRIM_FULL.std())
        mc, sc = float(TRIM_CUT.mean()), float(TRIM_CUT.std())
        full = bar(mf, sf, 2.4, self.color, "")
        cut = bar(mc, sc, 1.1, th.ORANGE, "")
        key = VGroup(
            kit.prose(rf"all units: ${mf:.1f} \pm {sf:.1f}$", size=th.SIZE_SMALL, color=self.color, width=None),
            kit.prose(rf"trimmed at $0.05$: ${mc:.1f} \pm {sc:.2f}$", size=th.SIZE_SMALL, color=th.ORANGE,
                      width=None),
        ).arrange(DOWN, buff=0.25, aligned_edge=LEFT).move_to(line.n2p(0) + UP * 3.4, aligned_edge=LEFT)
        truth = VGroup(DashedLine(line.n2p(6) + DOWN * 0.1, line.n2p(6) + UP * 3.6, color=th.INK, stroke_width=2),
                       kit.label("average effect, 6", size=th.SIZE_LABEL, color=th.INK).move_to(
                           line.n2p(6) + UP * 3.9))
        low = VGroup(DashedLine(line.n2p(2) + DOWN * 0.1, line.n2p(2) + UP * 2.0, color=th.ORANGE, stroke_width=2),
                     kit.label("effect where X = 0", size=th.SIZE_LABEL, color=th.ORANGE).move_to(
                         line.n2p(2) + UP * 2.3))
        group = VGroup(line, nums, full, cut, truth, low, key)
        self.place(group)
        with self.speak(
            "One practical remedy is to trim: drop units whose propensity is too close to zero or one. "
            "Return to the stratum where 98 percent are treated. "
            "Trimming at 0.05 removes that stratum entirely. "
            f"The standard error falls from {sf:.1f} to {sc:.2f}. "
            f"But look at the mean. It is {mc:.1f}, not 6. "
            "The trimmed estimate answers a different question: what is the effect among units that had a real "
            "chance of either treatment? "
            "Trimming is a fair bargain, as long as you say which population you describe."
        ) as t:
            self.play(Create(line), FadeIn(nums), Create(truth), run_time=0.9)
            self.play(FadeIn(full), FadeIn(key[0]), run_time=0.8)
            t.wait_until("Trimming at 0.05")
            self.play(FadeIn(cut), FadeIn(key[1]), run_time=0.8)
            t.wait_until("But look at the mean")
            self.play(Create(low), run_time=0.8)

    # Theme three: the propensity score ---------------------------------------

    def balance_step(self):
        self.slide("balance-step", "Step one: the score balances the covariates",
                   book_section="s-why-the-propensity-score-is-enough")
        goal = kit.formula(r"T \perp X \mid e(X)", size=th.SIZE_MATH)
        d = kit.Derivation([
            r"P(T=1 \mid X,\, e(X)) &= e(X)",
            r"P(T=1 \mid e(X)) &= \mathbb{E}\big[P(T=1 \mid X) \mid e(X)\big] = \mathbb{E}[e(X) \mid e(X)] = e(X)",
        ], size=th.SIZE_MATH_SMALL - 3)
        note = kit.prose(r"Same score, same chance of treatment, whatever else $X$ holds. So among units with one "
                         r"score, treated and untreated have the same covariates.", size=th.SIZE_SMALL, width=11.5,
                         color=th.INK_2)
        col = VGroup(goal, d, note).arrange(DOWN, buff=0.55, aligned_edge=LEFT)
        self.place(col)
        with self.speak(
            "Theme three: the propensity score. "
            "The undergraduate lecture states that adjusting for the score is as good as adjusting for all of X. "
            "Here is the proof, in two short steps. "
            "Step one: the score balances X. "
            "We want to show that, given the score, treatment does not depend on X. "
            "Given X, the chance of treatment is e of X, because the score is a function of X and adds nothing. "
            "Given only the score, the chance of treatment is the average of e of X over units with that score. "
            "Every such unit has the same e of X, so the average is e of X. "
            "The two chances agree. "
            "Among units with the same score, treated and untreated have the same spread of covariates, whatever "
            "the dimension of X."
        ) as t:
            self.play(Write(goal), run_time=1.0)
            t.wait_until("Given X, the chance")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("Given only the score")
            self.play(d.show(1), run_time=1.4)
            t.wait_until("Among units with")
            self.play(FadeIn(note), run_time=0.8)

    def ignorability_step(self):
        self.slide("ignorability-step", "Step two: the score carries the confounding",
                   book_section="s-why-the-propensity-score-is-enough")
        goal = kit.formula(r"\mathbf{Y} = (Y(1), Y(0)):\quad \mathbf{Y} \perp T \mid e(X)", size=th.SIZE_MATH_SMALL)
        d = kit.Derivation([
            r"P(T=1 \mid \mathbf{Y},\, e(X)) &= \mathbb{E}\big[P(T=1 \mid \mathbf{Y}, X) \mid \mathbf{Y},\, e(X)\big]",
            r"&= \mathbb{E}\big[e(X) \mid \mathbf{Y},\, e(X)\big]",
            r"&= e(X)",
        ], size=th.SIZE_MATH_SMALL - 3)
        notes = kit.bullets([
            r"The middle step is ignorability: given $X$, $\mathbf{Y}$ tells you nothing about $T$.",
            r"The theorem is about the true score; in practice you estimate it.",
            r"It does nothing for a confounder missing from $X$.",
        ], size=th.SIZE_SMALL, width=11.5, marker_color=self.color, buff=0.22)
        col = VGroup(goal, d, notes).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        self.place(col)
        with self.speak(
            "Step two: the score is enough for ignorability. "
            "Suppose the pair of potential outcomes is independent of treatment given X. "
            "By the tower property, the chance of treatment given the outcomes and the score is an average of the "
            "chance given the outcomes and X. "
            "By ignorability, that inner chance is e of X, with no dependence on the outcomes. "
            "Averaging e of X given the score returns the score itself. "
            "The answer does not mention the outcomes, so they are independent of treatment given the score. "
            "One number does the work of many covariates. "
            "Two caveats. "
            "The theorem is about the true score, and in practice you estimate it. "
            "And it does nothing for a confounder you did not measure."
        ) as t:
            self.play(FadeIn(goal), run_time=0.7)
            t.wait_until("By the tower")
            self.play(d.show(0), run_time=1.2)
            t.wait_until("By ignorability")
            self.play(d.show(1), FadeIn(notes[0], shift=RIGHT * 0.15), run_time=1.0)
            t.wait_until("Averaging e of X")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("Two caveats")
            self.play(FadeIn(notes[1], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("And it does nothing")
            self.play(FadeIn(notes[2], shift=RIGHT * 0.15), run_time=0.6)

    def love_plot(self):
        self.slide("love-plot", "Check balance, covariate by covariate",
                   book_section="s-why-the-propensity-score-is-enough")
        line = NumberLine(x_range=[-1, 1, 0.5], length=9.0, color=th.INK_3, include_numbers=False,
                          stroke_width=th.STROKE_AXIS)
        nums = VGroup(*[kit.math_label(minus(v, 1) if v else "0", size=th.SIZE_LABEL - 2).next_to(
            line.n2p(v), DOWN, buff=0.18) for v in (-1, -0.5, 0, 0.5, 1)])
        cap = kit.label("standardised mean difference", size=th.SIZE_LABEL, color=th.INK_3).next_to(nums, DOWN,
                                                                                                      buff=0.2)
        ys = [2.4, 1.6, 0.8]
        names = VGroup(*[kit.math_label(f"x_{j + 1}", size=th.SIZE_LABEL, color=th.INK_2).move_to(
            line.n2p(-1.12) + UP * y) for j, y in enumerate(ys)])
        zero = DashedLine(line.n2p(0) + DOWN * 0.1, line.n2p(0) + UP * 3.0, color=th.INK_4, stroke_width=2)
        band = Rectangle(width=line.n2p(0.1)[0] - line.n2p(-0.1)[0], height=3.0, fill_color=th.GOOD,
                         fill_opacity=0.10, stroke_width=0).move_to(line.n2p(0) + UP * 1.4)
        raw = VGroup(*[Dot(line.n2p(v) + UP * y, radius=0.13, color=th.ORANGE) for v, y in zip(SMD_RAW, ys)])
        wtd = VGroup(*[Dot(line.n2p(v) + UP * y, radius=0.13, color=self.color) for v, y in zip(SMD_WTD, ys)])
        tags = VGroup(*[kit.math_label(minus(v) if abs(v) >= 0.005 else "0.00", size=th.SIZE_LABEL - 2,
                                       color=th.ORANGE).next_to(
            d, UP, buff=0.12) for v, d in zip(SMD_RAW, raw)])
        tags2 = VGroup(*[kit.math_label(minus(v) if abs(v) >= 0.005 else "0.00", size=th.SIZE_LABEL - 2,
                                        color=self.color).next_to(
            d, UP, buff=0.12) for v, d in zip(SMD_WTD, wtd)])
        leg = VGroup(kit.pill("raw", th.ORANGE, size=th.SIZE_LABEL),
                     kit.pill("weighted", self.color, size=th.SIZE_LABEL)).arrange(RIGHT, buff=0.25)
        leg.next_to(line, UP, buff=3.5).align_to(line, RIGHT)
        group = VGroup(line, nums, cap, names, zero, band, raw, wtd, tags, tags2, leg)
        self.place(group)
        wtd.set_opacity(0)
        tags2.set_opacity(0)
        with self.speak(
            "Balance is something you can check. "
            "For each covariate, compute the standardised mean difference: the gap in means between treated and "
            "untreated, divided by the pooled standard deviation. "
            "Here are three covariates in a simulation of five thousand people, with a propensity that depends "
            "on all three. "
            f"Before weighting, the differences are {SMD_RAW[0]:.2f}, minus {abs(SMD_RAW[1]):.2f}, and "
            f"{SMD_RAW[2]:.2f}. "
            f"After weighting by the inverse propensity they are {SMD_WTD[0]:.2f}, {SMD_WTD[1]:.2f}, and "
            f"{abs(SMD_WTD[2]):.2f}. "
            "A common rule of thumb asks for every difference to sit within 0.1. "
            "A balance check can only look at the covariates you measured. "
            "It says nothing about the ones you did not."
        ) as t:
            self.play(Create(line), FadeIn(nums), FadeIn(cap), FadeIn(names), Create(zero), FadeIn(band),
                      FadeIn(leg), run_time=1.0)
            t.wait_until("Before weighting")
            self.play(FadeIn(raw), FadeIn(tags), run_time=1.0)
            t.wait_until("After weighting")
            self.play(wtd.animate.set_opacity(1), tags2.animate.set_opacity(1), run_time=1.2)
            t.wait_until("A common rule")
            self.play(Indicate(band, color=th.GOOD, scale_factor=1.02), run_time=0.9)

    # Theme four: what regression averages --------------------------------------

    def fwl(self):
        self.slide("fwl", "What the treatment coefficient is made of",
                   book_section="s-what-the-regression-coefficient-on-treatment-averages")
        f = kit.formula(r"\hat\beta_T = \frac{\sum_i \left(T_i - \hat e_{x_i}\right) Y_i}"
                        r"{\sum_i \left(T_i - \hat e_{x_i}\right)^2}", size=th.SIZE_MATH)
        notes = kit.bullets([
            r"Regress $Y$ on $T$ and a full set of indicators for the strata of $X$.",
            r"By Frisch-Waugh-Lovell, $\hat\beta_T$ regresses $Y$ on what is left of $T$ after the strata.",
            r"$\hat e_x$ is the treated share in stratum $x$.",
        ], size=th.SIZE_SMALL, width=11.5, marker_color=self.color, buff=0.22)
        # Residuals in a stratum where 90 per cent are treated.
        res_t = kit.prose(r"stratum with $\hat e = 0.9$: treated residual $+0.1$, untreated $-0.9$",
                          size=th.SIZE_LABEL, color=th.INK_3, width=None)
        col = VGroup(notes, f, res_t).arrange(DOWN, buff=0.55, aligned_edge=LEFT)
        self.place(col)
        with self.speak(
            "Theme four: what the regression coefficient on treatment really averages. "
            "The undergraduate lecture adjusted by regression and read the coefficient on T as the effect. "
            "That is right if the effect is the same everywhere. "
            "When it varies, the coefficient is a particular average, and it need not be the one you want. "
            "Regress the outcome on T and a full set of indicators for the strata of X. "
            "The Frisch-Waugh-Lovell theorem, from the chapter on the linear model, says the coefficient equals "
            "the slope from regressing Y on what is left of T after removing the strata. "
            "What is left is T minus the treated share in the unit's own stratum. "
            "In a stratum where 90 percent are treated, a treated unit leaves a residual of 0.1, and an "
            "untreated unit leaves minus 0.9."
        ) as t:
            self.play(FadeIn(notes[0], shift=RIGHT * 0.15), run_time=0.7)
            t.wait_until("The Frisch")
            self.play(FadeIn(notes[1], shift=RIGHT * 0.15), run_time=0.7)
            t.wait_until("What is left")
            self.play(Write(f), FadeIn(notes[2], shift=RIGHT * 0.15), run_time=1.4)
            t.wait_until("In a stratum")
            self.play(FadeIn(res_t), run_time=0.8)

    def weights_formula(self):
        self.slide("weights-formula", "A weighted average with its own weights",
                   book_section="s-what-the-regression-coefficient-on-treatment-averages")
        d = kit.Derivation([
            r"\text{numerator in stratum } x &= n_x\,\hat e_x(1 - \hat e_x)\,(\bar y_{1x} - \bar y_{0x})",
            r"\text{denominator in stratum } x &= n_x\,\hat e_x(1 - \hat e_x)",
        ], size=th.SIZE_MATH_SMALL - 2)
        f = kit.formula(r"\hat\beta_T = \sum_x w_x\,\hat\tau_x, \qquad "
                        r"w_x = \frac{n_x\,\hat e_x(1 - \hat e_x)}{\sum_{x'} n_{x'}\,\hat e_{x'}(1 - \hat e_{x'})}",
                        size=th.SIZE_MATH_SMALL)
        note = kit.prose(r"Weights follow the variance of treatment in each stratum, not its share of the "
                         r"population.", size=th.SIZE_SMALL, color=th.INK_2, width=11.5)
        col = VGroup(d, f, note).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col)
        with self.speak(
            "Work it out stratum by stratum. "
            "In stratum x the numerator contributes n x, times e hat, times one minus e hat, times the stratum's "
            "effect. "
            "The denominator contributes the same factor, without the effect. "
            "So the coefficient is a weighted average of the stratum effects. "
            "The weights are proportional to the variance of treatment within each stratum. "
            "Strata where nearly everyone, or nearly no one, was treated count for little. "
            "Strata with a fifty-fifty split count the most. "
            "Those weights are not the population's, and they are not the treated group's either."
        ) as t:
            self.play(d.show(0), run_time=1.2)
            t.wait_until("The denominator")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("So the coefficient")
            self.play(Write(f), run_time=1.4)
            t.wait_until("Strata where nearly")
            self.play(FadeIn(note), run_time=0.8)

    def two_strata(self):
        self.slide("two-strata", "Two strata, three answers",
                   book_section="s-what-the-regression-coefficient-on-treatment-averages")
        tab = kit.table(
            [
                ["A", "$100$", "$50$", "$2$", "$25$"],
                ["B", "$100$", "$90$", "$10$", "$9$"],
            ],
            header=["stratum", "units", "treated", "effect", r"$n\,e(1-e)$"], align=["l", "r", "r", "r", "r"],
            size=th.SIZE_SMALL, col_gap=0.6, row_gap=0.25,
        )
        res = VGroup(
            kit.prose(r"Average effect, by size: $\tfrac12(2) + \tfrac12(10) = 6$.", size=th.SIZE_SMALL, width=None),
            kit.prose(rf"Effect on the treated, by treated counts: $\dfrac{{50(2) + 90(10)}}{{140}} = "
                      rf"{ATT_REG:.2f}$.", size=th.SIZE_SMALL, width=None),
            kit.prose(rf"Regression, by $n\,e(1-e)$: $\dfrac{{25(2) + 9(10)}}{{34}} = {BETA_REG:.2f}$.",
                      size=th.SIZE_SMALL, width=None, color=th.BAD),
        ).arrange(DOWN, buff=0.38, aligned_edge=LEFT)
        col = VGroup(tab, res).arrange(DOWN, buff=0.6, aligned_edge=LEFT)
        self.place(col)
        with self.speak(
            "Take two strata of 100 units each. "
            "In stratum A, half are treated, and the effect is 2. "
            "In stratum B, 90 percent are treated, and the effect is 10. "
            "The average treatment effect weights the strata by size, and gives 6. "
            f"The effect on the treated weights them by how many were treated, 50 and 90, and gives {ATT_REG:.2f}. "
            "The regression weights are 100 times 0.5 times 0.5, which is 25, and 100 times 0.9 times 0.1, which "
            "is 9. "
            f"That gives {BETA_REG:.2f}, which is neither."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.6)
            t.wait_until("In stratum A")
            self.play(FadeIn(VGroup(*tab.cells[1])), run_time=0.6)
            t.wait_until("In stratum B")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.6)
            t.wait_until("The average treatment")
            self.play(FadeIn(res[0]), run_time=0.7)
            t.wait_until("The effect on the treated")
            self.play(FadeIn(res[1]), run_time=0.7)
            t.wait_until("The regression weights")
            self.play(FadeIn(res[2]), run_time=0.7)

    def weights_bars(self):
        self.slide("weights-bars", "The same effects, three sets of weights",
                   book_section="s-what-the-regression-coefficient-on-treatment-averages")
        width = 8.0
        rows = []
        specs = [("by size", SHARE_ATE, 6.0), ("by treated", SHARE_ATT, ATT_REG), ("regression", SHARE_REG, BETA_REG)]
        group = VGroup()
        for k, (name, sh, ans) in enumerate(specs):
            y = -k * 1.1
            a = Rectangle(width=width * sh[0], height=0.7, fill_color=self.color, fill_opacity=0.8, stroke_width=0)
            b = Rectangle(width=width * sh[1], height=0.7, fill_color=th.ORANGE, fill_opacity=0.8, stroke_width=0)
            a.move_to([-3.6 + a.width / 2, y, 0])
            b.next_to(a, RIGHT, buff=0)
            ta = kit.label(f"{100 * sh[0]:.0f}%", size=th.SIZE_LABEL, color=th.CANVAS, weight=SEMIBOLD).move_to(a)
            tb = kit.label(f"{100 * sh[1]:.0f}%", size=th.SIZE_LABEL, color=th.CANVAS, weight=SEMIBOLD).move_to(b)
            bar = VGroup(a, b, ta, tb)
            nm = kit.label(name, size=th.SIZE_LABEL, color=th.INK_3)
            nm.move_to([-3.9 - nm.width / 2, y, 0])
            an = kit.prose(rf"$\to {ans:.2f}$", size=th.SIZE_SMALL, color=th.INK, width=None)
            an.move_to([-3.6 + width + 0.4 + an.width / 2, y, 0])
            rows.append(VGroup(nm, bar, an))
            group.add(rows[-1])
        leg = VGroup(kit.pill("stratum A, effect 2", self.color, size=th.SIZE_LABEL),
                     kit.pill("stratum B, effect 10", th.ORANGE, size=th.SIZE_LABEL)).arrange(RIGHT, buff=0.25)
        col = VGroup(leg, group).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.speak(
            "Here are the three sets of weights side by side. "
            "By size, the strata count equally, and the answer is 6. "
            f"By number treated, stratum B counts for {100 * SHARE_ATT[1]:.0f} percent, and the answer is "
            f"{ATT_REG:.2f}. "
            f"By the regression, stratum A counts for {100 * SHARE_REG[0]:.0f} percent, and the answer is "
            f"{BETA_REG:.2f}. "
            "The same two effects, 2 and 10, give three different answers. "
            "The regression has not made a mistake. "
            "It has averaged with weights you did not choose."
        ) as t:
            self.play(FadeIn(leg), run_time=0.5)
            self.play(FadeIn(rows[0], shift=RIGHT * 0.2), run_time=0.9)
            t.wait_until("By number treated")
            self.play(FadeIn(rows[1], shift=RIGHT * 0.2), run_time=0.9)
            t.wait_until("By the regression")
            self.play(FadeIn(rows[2], shift=RIGHT * 0.2), run_time=0.9)

    def more_data(self):
        self.slide("more-data", "More data does not move it to 6",
                   book_section="s-what-the-regression-coefficient-on-treatment-averages")
        ax = lax([-0.5, 4.5, 1], 0, 10, 2, width=7.6, height=3.8, x_numbers=None, y_ticks=[0, 2, 4, 6, 8, 10],
                 y_label=r"\hat\beta_T")
        ns = [r[0] for r in REG_GROWTH]
        labs = VGroup(*[kit.label(f"{n:,}", size=th.SIZE_LABEL, color=th.INK_3).next_to(
            at(ax, i, 0), DOWN, buff=0.16) for i, n in enumerate(ns)])
        xl = kit.label("sample size", size=th.SIZE_LABEL, color=th.INK_3).next_to(labs, DOWN, buff=0.15)
        ate = hline(ax, 6, -0.5, 4.5, th.INK, stroke=2.5)
        lim = hline(ax, BETA_REG, -0.5, 4.5, th.BAD, stroke=2.5)
        ate_t = kit.label("average effect, 6", size=th.SIZE_LABEL, color=th.INK).next_to(at(ax, 4.5, 6), UP, buff=0.08
                                                                                      ).shift(LEFT * 1.2)
        lim_t = kit.label("regression limit, 4.12", size=th.SIZE_LABEL, color=th.BAD).next_to(
            at(ax, 4.5, BETA_REG), DOWN, buff=0.08).shift(LEFT * 1.2)
        group = VGroup(ax, labs, xl, ate, lim, ate_t, lim_t)
        self.place(group)
        pts = []
        for i, (n, b, s) in enumerate(REG_GROWTH):
            lo, hi = b - 1.96 * s, b + 1.96 * s
            bar = Line(at(ax, i, lo), at(ax, i, hi), color=self.color, stroke_width=4)
            caps = VGroup(*[Line(at(ax, i, v) + LEFT * 0.1, at(ax, i, v) + RIGHT * 0.1, color=self.color,
                                 stroke_width=3) for v in (lo, hi)])
            pts.append(VGroup(bar, caps, Dot(at(ax, i, b), radius=0.09, color=self.color)))
        with self.speak(
            "Does more data fix it? "
            "Take the confounded population from the scoreboard, draw samples from two hundred to a hundred "
            "thousand, and fit the regression each time. "
            "The black line is the average effect, 6. "
            "The red line is the 4.12 that the regression weights predict. "
            "The estimates settle on the red line, not the black one. "
            "The intervals shrink, and the gap stays. "
            "More data cannot repair a coefficient that answers a different question."
        ) as t:
            self.play(Create(ax), FadeIn(labs), FadeIn(xl), run_time=0.9)
            t.wait_until("The black line")
            self.play(Create(ate), FadeIn(ate_t), run_time=0.8)
            t.wait_until("The red line")
            self.play(Create(lim), FadeIn(lim_t), run_time=0.8)
            t.wait_until("The estimates settle")
            self.play(LaggedStart(*[FadeIn(p, scale=0.6) for p in pts], lag_ratio=0.35), run_time=2.0)

    def what_to_do(self):
        self.slide("what-to-do", "What to do instead",
                   book_section="s-what-the-regression-coefficient-on-treatment-averages")
        rows = kit.bullets(
            [
                r"Interact $T$ with the strata, then average the stratum effects with weights you choose.",
                r"Weight by the inverse propensity, which targets the average effect directly.",
                r"Report the stratum effects: they may matter more than any single average.",
                r"If the effect is the same everywhere, every average agrees, and the regression is fine.",
            ],
            size=th.SIZE_BODY, width=11.8, marker_color=self.color, buff=0.4,
        )
        self.place(rows)
        with self.speak(
            "So what should you do? "
            "One option is to interact treatment with the strata, and then average the stratum effects with "
            "weights you choose, such as the population's. "
            "Another is to weight by the inverse propensity, which targets the average effect directly. "
            "A third is to report the stratum effects themselves, which may matter more than any single average. "
            "And if the effect really is the same everywhere, every average agrees, and the plain regression is "
            "fine."
        ) as t:
            for row, frag in zip(rows, ["One option", "Another is", "A third", "And if the effect"]):
                t.wait_until(frag)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.7)

    # Theme five: assumptions broken --------------------------------------------

    def collider_number(self):
        self.slide("collider-number", "Controlling for a collider: an exact number",
                   book_section="s-each-assumption-broken-on-purpose")
        setup = kit.prose(r"$T$ and $Y$ independent $N(0,1)$, so the true effect is $0$. $C = T + Y + U$, with "
                          r"$U \sim N(0,1)$.", size=th.SIZE_SMALL, color=th.INK_2, width=11.5)
        d = kit.Derivation([
            r"\operatorname{Cov}\begin{bmatrix}T \\ C\end{bmatrix} &= \begin{bmatrix}1 & 1 \\ 1 & 3\end{bmatrix}, "
            r"\qquad \begin{bmatrix}\operatorname{Cov}(Y,T) \\ \operatorname{Cov}(Y,C)\end{bmatrix} = "
            r"\begin{bmatrix}0 \\ 1\end{bmatrix}",
            r"\begin{bmatrix}\beta_T \\ \beta_C\end{bmatrix} &= \tfrac12\begin{bmatrix}3 & -1 \\ -1 & 1"
            r"\end{bmatrix}\begin{bmatrix}0 \\ 1\end{bmatrix} = \begin{bmatrix}-0.5 \\ 0.5\end{bmatrix}",
        ], size=th.SIZE_MATH_SMALL - 5)
        res = kit.prose(r"Controlling for $C$ reports $-0.5$. The truth is $0$.", size=th.SIZE_BODY, color=th.BAD,
                        width=None)
        col = VGroup(setup, d, res).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col)
        with self.speak(
            "Theme five: breaking each assumption on purpose, with numbers. "
            "Start with a collider. "
            "Let T and Y be independent standard normals, so the true effect of T on Y is zero. "
            "Let C be T plus Y plus independent noise. "
            "The undergraduate lecture showed that conditioning on C creates a correlation. "
            "Here is the exact size of the damage. "
            "The variance of C is 3, and its covariance with both T and Y is 1. "
            "Solve the two normal equations, and the coefficient on T comes out as minus one half. "
            "Controlling for C reports an effect of minus 0.5, where the truth is zero."
        ) as t:
            self.play(FadeIn(setup), run_time=0.8)
            t.wait_until("Here is the exact")
            self.play(d.show(0), run_time=1.4)
            t.wait_until("Solve the two")
            self.play(d.show(1), run_time=1.4)
            t.wait_until("Controlling for C")
            self.play(FadeIn(res), run_time=0.8)

    def collider_more_data(self):
        self.slide("collider-more-data", "More data, the same wrong answer",
                   book_section="s-each-assumption-broken-on-purpose")
        ax = lax([0, 5, 1], -0.8, 0.3, 0.2, width=8.0, height=3.8, y_ticks=[-0.6, -0.4, -0.2, 0, 0.2],
                 y_decimals=1, y_label=r"\hat\beta_T")
        ns = [r[0] for r in COLLIDER]
        labs = VGroup(*[kit.label(f"{n:,}", size=th.SIZE_LABEL, color=th.INK_3).next_to(
            at(ax, i + 0.5, -0.8), DOWN, buff=0.16) for i, n in enumerate(ns)])
        xl = kit.label("sample size", size=th.SIZE_LABEL, color=th.INK_3).next_to(labs, DOWN, buff=0.15)
        zero = hline(ax, 0, 0, 5, th.INK, stroke=2.5)
        lim = hline(ax, -0.5, 0, 5, th.BAD, stroke=2.5)
        z_t = kit.label("truth, 0", size=th.SIZE_LABEL, color=th.INK).next_to(at(ax, 5, 0), UP, buff=0.08
                                                                          ).shift(LEFT * 0.7)
        l_t = kit.label("limit, −0.5", size=th.SIZE_LABEL, color=th.BAD).next_to(at(ax, 5, -0.5), DOWN, buff=0.08
                                                                              ).shift(LEFT * 0.7)
        leg = VGroup(kit.pill("controlling for C", th.BAD, size=th.SIZE_LABEL),
                     kit.pill("not controlling", self.color, size=th.SIZE_LABEL)).arrange(RIGHT, buff=0.25)
        group = VGroup(leg, VGroup(ax, labs, xl, zero, lim, z_t, l_t)).arrange(DOWN, buff=0.35)
        self.place(group)
        adj, una = [], []
        for i, (n, b, s, b0) in enumerate(COLLIDER):
            lo, hi = b - 1.96 * s, b + 1.96 * s
            adj.append(VGroup(Line(at(ax, i + 0.35, lo), at(ax, i + 0.35, hi), color=th.BAD, stroke_width=4),
                              Dot(at(ax, i + 0.35, b), radius=0.09, color=th.BAD)))
            una.append(Dot(at(ax, i + 0.65, b0), radius=0.09, color=self.color))
        with self.speak(
            "Ask what more data does. "
            "Each red mark is a regression of Y on T and C, with its interval. "
            f"At 100 observations the estimate is minus {abs(COLLIDER[0][1]):.2f}, with a wide interval. "
            "As the sample grows, the intervals shrink around minus 0.5. "
            "The truth, zero, ends up further and further outside them. "
            "The blue dots, which leave C out, stay near zero throughout. "
            "More data makes you more certain of the wrong number."
        ) as t:
            self.play(Create(ax), FadeIn(labs), FadeIn(xl), Create(zero), Create(lim), FadeIn(z_t), FadeIn(l_t),
                      FadeIn(leg), run_time=1.0)
            t.wait_until("Each red mark")
            self.play(LaggedStart(*[FadeIn(a, scale=0.6) for a in adj], lag_ratio=0.45), run_time=2.4)
            t.wait_until("The blue dots")
            self.play(LaggedStart(*[FadeIn(a, scale=0.6) for a in una], lag_ratio=0.3), run_time=1.4)

    def ovb(self):
        self.slide("omitted-variable", "An unmeasured confounder, in one line",
                   book_section="s-each-assumption-broken-on-purpose")
        d = kit.Derivation([
            r"T = U + V, \qquad Y &= \tau T + \gamma U + \varepsilon",
            r"\hat\beta_{\text{naive}} \to \tau + \gamma\,\frac{\operatorname{Cov}(T, U)}{\operatorname{Var}(T)} "
            r"&= \tau + \frac{\gamma}{2}",
        ], size=th.SIZE_MATH_SMALL - 3)
        ch = columns([1.0, OVB_NAIVE, OVB_ADJ], ["truth", "T alone", "T and U"], [th.INK_4, th.BAD, self.color],
                     3.2, width=4.8, height=2.9, fmt="{:.2f}")
        side = VGroup(d, kit.prose(r"$\tau = 1$, $\gamma = 3$: bias $\gamma/2 = 1.5$.", size=th.SIZE_SMALL,
                                    color=th.INK_2, width=None)).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(side, ch).arrange(RIGHT, buff=0.7, aligned_edge=DOWN)
        self.place(group)
        with self.speak(
            "An unmeasured confounder works the same way. "
            "Let U drive both treatment and outcome: T equals U plus V, and Y equals tau times T, plus gamma "
            "times U, plus noise. "
            "Regress Y on T alone, and the coefficient tends to tau, plus gamma times the covariance of T and U "
            "over the variance of T. "
            "That is tau plus gamma over 2. "
            f"With a true effect of 1 and a gamma of 3, the regression reports {OVB_NAIVE:.2f}. "
            f"Add U to the model, and it returns to {OVB_ADJ:.2f}. "
            "The size of the bias depends on gamma, and nothing in the data on T and Y can reveal gamma. "
            "That is the problem the last theme takes on."
        ) as t:
            self.play(d.show(0), run_time=1.2)
            t.wait_until("Regress Y on T alone")
            self.play(d.show(1), run_time=1.4)
            self.play(Create(ch[0]), FadeIn(ch.names), run_time=0.6)
            self.play(GrowFromEdge(ch.bars[0], DOWN), FadeIn(ch.values[0]), run_time=0.6)
            t.wait_until("With a true effect")
            self.play(GrowFromEdge(ch.bars[1], DOWN), FadeIn(ch.values[1]), run_time=0.8)
            t.wait_until("Add U to the model")
            self.play(GrowFromEdge(ch.bars[2], DOWN), FadeIn(ch.values[2]), run_time=0.8)
            t.wait_until("The size of the bias")
            self.play(FadeIn(side[1]), run_time=0.7)

    def interference(self):
        self.slide("interference", "Interference: your outcome depends on my treatment",
                   book_section="s-each-assumption-broken-on-purpose")
        ax = kit.axes([0, 1, 0.25], [0, 0.55, 0.1], width=6.8, height=3.7, x_numbers=[0, 0.5, 1],
                      y_numbers=[0, 0.25, 0.5], decimals=2, x_label=r"\text{share of town vaccinated}",
                      y_label=r"\text{risk of infection}")
        leg = kit.legend([(r"\text{unvaccinated}", th.ORANGE), (r"\text{vaccinated}", self.color)])
        side = VGroup(
            kit.prose(r"Invented toy model: risk $= 0.5(1 - 0.7v)(1 - 0.6c)$.", size=th.SIZE_LABEL, color=th.INK_3,
                      width=4.6),
            kit.prose(rf"Trial at $c = 0.5$: ${risk(0, .5):.2f}$ against ${risk(1, .5):.3f}$, a gap of "
                      rf"${risk(0, .5) - risk(1, .5):.3f}$.", size=th.SIZE_SMALL, width=4.6),
            kit.prose(rf"Programme: ${risk(0, 0):.2f}$ against ${risk(1, 1):.2f}$, a gap of "
                      rf"${risk(0, 0) - risk(1, 1):.2f}$.", size=th.SIZE_SMALL, width=4.6, color=th.BAD),
        ).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        right = VGroup(leg, side).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(ax, right).arrange(RIGHT, buff=0.5)
        self.place(group)
        un = ax.plot(lambda c: risk(0, c), x_range=[0, 1, 0.01], color=th.ORANGE, stroke_width=th.STROKE_CURVE)
        va = ax.plot(lambda c: risk(1, c), x_range=[0, 1, 0.01], color=self.color, stroke_width=th.STROKE_CURVE)
        trial = VGroup(
            Line(ax.c2p(0.5, risk(1, 0.5)), ax.c2p(0.5, risk(0, 0.5)), color=th.INK, stroke_width=5),
            Dot(ax.c2p(0.5, risk(0, 0.5)), radius=0.08, color=th.INK),
            Dot(ax.c2p(0.5, risk(1, 0.5)), radius=0.08, color=th.INK),
        )
        prog = VGroup(
            DashedLine(ax.c2p(0, risk(0, 0)), ax.c2p(1, risk(1, 1)), color=th.BAD, stroke_width=3),
            Dot(ax.c2p(0, risk(0, 0)), radius=0.08, color=th.BAD),
            Dot(ax.c2p(1, risk(1, 1)), radius=0.08, color=th.BAD),
        )
        with self.speak(
            "Interference breaks a quieter assumption: that one person's outcome does not depend on another "
            "person's treatment. "
            "Take a toy vaccine trial inside one town, with invented numbers. "
            "Everyone's risk falls as more of the town is vaccinated, and a vaccinated person's risk is lower "
            "still. "
            f"At 50 percent coverage, an unvaccinated person's risk is {risk(0, .5):.2f}, and a vaccinated "
            f"person's is {risk(1, .5):.3f}. "
            f"The trial's difference in means says the vaccine cuts risk by {risk(0, .5) - risk(1, .5):.3f}. "
            f"A programme that vaccinates everyone compares {risk(0, 0):.2f}, with nobody vaccinated, against "
            f"{risk(1, 1):.2f}. "
            f"That gap is {risk(0, 0) - risk(1, 1):.2f}, because vaccination protects others as well as you. "
            "The trial measured your own effect at that coverage, not the effect of the programme."
        ) as t:
            self.play(Create(ax), FadeIn(leg), run_time=0.8)
            t.wait_until("Everyone's risk falls")
            self.play(Create(un), Create(va), FadeIn(side[0]), run_time=1.4)
            t.wait_until("At 50 percent")
            self.play(Create(trial), run_time=0.9)
            t.wait_until("The trial's difference")
            self.play(FadeIn(side[1]), run_time=0.7)
            t.wait_until("A programme that")
            self.play(Create(prog), run_time=1.0)
            t.wait_until("That gap")
            self.play(FadeIn(side[2]), run_time=0.7)

    def versions(self):
        self.slide("versions", "Hidden versions of the treatment",
                   book_section="s-each-assumption-broken-on-purpose")
        ch = columns(list(VERS) + [VERS_MEAN], ["running", "swimming", "weights", "observed mix"],
                     [self.color, self.color, self.color, th.ORANGE], 4.6, width=7.2, height=3.0, fmt="{:.1f}")
        side = VGroup(
            kit.prose(r"Chosen in the ratio $60 : 30 : 10$.", size=th.SIZE_SMALL, width=4.4),
            kit.prose(rf"Observational estimate: ${VERS_MEAN:.1f}$.", size=th.SIZE_SMALL, width=4.4, color=th.ORANGE),
            kit.prose(r"A policy pushing weights: $0$.", size=th.SIZE_SMALL, width=4.4, color=th.BAD),
            kit.prose(r"Illustrative numbers.", size=th.SIZE_LABEL, width=4.4, color=th.INK_3),
        ).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        group = VGroup(ch, side).arrange(RIGHT, buff=0.7, aligned_edge=DOWN)
        self.place(group)
        with self.speak(
            "The last assumption is that the treatment has one version. "
            "Exercise covers running, swimming, and weights. "
            "Suppose, for illustration, their effects on a health score are 4, 2, and 0. "
            "People choose them in the ratio 60, 30, and 10. "
            f"An observational study averages the three and reports {VERS_MEAN:.1f}. "
            "A policy that pushes everyone into the weights room delivers 0. "
            "The question what does exercise do has no single answer until you say which exercise."
        ) as t:
            self.play(Create(ch[0]), FadeIn(ch.names[:3]), run_time=0.6)
            t.wait_until("Suppose, for illustration")
            self.play(*[GrowFromEdge(b, DOWN) for b in ch.bars[:3]], FadeIn(ch.values[:3]), run_time=1.0)
            t.wait_until("People choose")
            self.play(FadeIn(side[0]), run_time=0.6)
            t.wait_until("An observational study")
            self.play(FadeIn(ch.names[3]), GrowFromEdge(ch.bars[3], DOWN), FadeIn(ch.values[3]), FadeIn(side[1]),
                      run_time=1.0)
            t.wait_until("A policy that")
            self.play(FadeIn(side[2]), FadeIn(side[3]), run_time=0.7)

    # Theme six: sensitivity ------------------------------------------------------

    def how_strong(self):
        self.slide("how-strong", "Not whether, but how strong",
                   book_section="s-sensitivity-to-an-unmeasured-confounder")
        line = NumberLine(x_range=[0, 10, 1], length=10.5, color=th.INK_3, include_numbers=False,
                          stroke_width=th.STROKE_AXIS)
        safe = Rectangle(width=line.n2p(4.5)[0] - line.n2p(0)[0], height=0.9, fill_color=th.BAD, fill_opacity=0.12,
                         stroke_width=0).move_to((line.n2p(0) + line.n2p(4.5)) / 2 + UP * 0.7)
        far = Rectangle(width=line.n2p(10)[0] - line.n2p(4.5)[0], height=0.9, fill_color=th.GOOD,
                        fill_opacity=0.12, stroke_width=0).move_to((line.n2p(4.5) + line.n2p(10)) / 2 + UP * 0.7)
        sl = kit.label("a weak one could", size=th.SIZE_LABEL, color=th.BAD).move_to(safe)
        fl = kit.label("only a strong one", size=th.SIZE_LABEL, color=th.GOOD).move_to(far)
        mark = Line(line.n2p(4.5) + DOWN * 0.2, line.n2p(4.5) + UP * 1.4, color=th.INK, stroke_width=4)
        mt = kit.label("the threshold", size=th.SIZE_LABEL, color=th.INK).next_to(mark, UP, buff=0.1)
        ends = VGroup(kit.label("weak", size=th.SIZE_LABEL, color=th.INK_3).next_to(line.n2p(0), DOWN, buff=0.2),
                      kit.label("strength of the hidden confounder", size=th.SIZE_LABEL, color=th.INK_3).next_to(
                          line.n2p(5), DOWN, buff=0.75),
                      kit.label("strong", size=th.SIZE_LABEL, color=th.INK_3).next_to(line.n2p(10), DOWN, buff=0.2))
        top = kit.prose(r"Ignorability cannot be tested from the data. Measure the doubt instead.",
                        size=th.SIZE_SMALL, color=th.INK_2, width=11.5)
        group = VGroup(top, VGroup(line, safe, far, sl, fl, mark, mt, ends)).arrange(DOWN, buff=0.7)
        self.place(group)
        with self.speak(
            "Theme six: measuring your doubt. "
            "Everything so far rested on ignorability, and ignorability cannot be tested from the data. "
            "So change the question. "
            "Instead of asking whether a hidden confounder exists, ask how strong one would have to be to "
            "overturn your conclusion. "
            "If a weak one would do, the finding is fragile. "
            "If only an implausibly strong one would do, the finding is robust. "
            "Two standard tools put a number on this: Rosenbaum's bound for matched pairs, and the E-value."
        ) as t:
            self.play(FadeIn(top), Create(line), FadeIn(ends), run_time=1.0)
            t.wait_until("So change the question")
            self.play(Create(mark), FadeIn(mt), run_time=0.8)
            t.wait_until("If a weak one")
            self.play(FadeIn(safe), FadeIn(sl), run_time=0.8)
            t.wait_until("If only an implausibly")
            self.play(FadeIn(far), FadeIn(fl), run_time=0.8)

    def rosenbaum_pairs(self):
        self.slide("rosenbaum-pairs", "Rosenbaum: matched pairs and odds",
                   book_section="s-sensitivity-to-an-unmeasured-confounder")
        line = NumberLine(x_range=[0, 1, 0.25], length=10.0, color=th.INK_3, include_numbers=False,
                          stroke_width=th.STROKE_AXIS)
        nums = VGroup(*[kit.math_label(f"{v:g}", size=th.SIZE_LABEL - 2).next_to(line.n2p(v), DOWN, buff=0.18)
                        for v in (0, 0.25, 0.5, 0.75, 1)])
        cap = kit.prose(r"chance the treated unit has the higher outcome", size=th.SIZE_LABEL, color=th.INK_3,
                        width=None).next_to(nums, DOWN, buff=0.2)
        specs = [(1.0, th.INK), (1.5, self.color), (2.0, th.ORANGE)]
        bars = VGroup()
        for k, (g, col) in enumerate(specs):
            lo, hi = 1 / (1 + g), g / (1 + g)
            y = 0.9 + 0.95 * (2 - k)
            if g == 1.0:
                piece = VGroup(Dot(line.n2p(0.5) + UP * y, radius=0.12, color=col))
            else:
                piece = VGroup(Line(line.n2p(lo) + UP * y, line.n2p(hi) + UP * y, color=col, stroke_width=9),
                               Dot(line.n2p(lo) + UP * y, radius=0.1, color=col),
                               Dot(line.n2p(hi) + UP * y, radius=0.1, color=col))
            lab = kit.prose(rf"$\Gamma = {g:g}$: ${lo:.2f}$ to ${hi:.2f}$" if g != 1.0 else r"$\Gamma = 1$: exactly $0.50$",
                            size=th.SIZE_LABEL, color=col, width=None).next_to(line.n2p(1) + UP * y, LEFT, buff=0.0)
            lab.align_to(line.n2p(1), RIGHT)
            lab.shift(UP * 0.38)
            bars.add(VGroup(piece, lab))
        head = kit.prose(r"$\Gamma \ge 1$: the most a hidden confounder can shift the odds of treatment within a "
                         r"matched pair.", size=th.SIZE_SMALL, color=th.INK_2, width=11.5)
        group = VGroup(head, VGroup(line, nums, cap, bars)).arrange(DOWN, buff=0.5)
        self.place(group)
        with self.speak(
            "Rosenbaum starts from matched pairs. "
            "Each treated unit is matched to a control with the same measured covariates. "
            "With no hidden confounder, the odds of treatment would be equal within a pair. "
            "Let gamma, at least 1, be the largest factor by which a hidden confounder could make those odds "
            "differ. "
            "Under the sharp null of no effect, each pair's two outcomes are fixed. "
            "Then the chance that the treated unit is the one with the higher outcome lies between 1 over 1 plus "
            "gamma, and gamma over 1 plus gamma. "
            "At gamma equal to 1, that is exactly one half. "
            "At 1.5, it lies between 0.40 and 0.60. "
            "At 2, between 0.33 and 0.67."
        ) as t:
            self.play(FadeIn(head), Create(line), FadeIn(nums), FadeIn(cap), run_time=1.0)
            t.wait_until("At gamma equal to 1")
            self.play(FadeIn(bars[0]), run_time=0.7)
            t.wait_until("At 1.5")
            self.play(FadeIn(bars[1]), run_time=0.9)
            t.wait_until("At 2, between")
            self.play(FadeIn(bars[2]), run_time=0.9)

    def rosenbaum_table(self):
        self.slide("rosenbaum-table", "Seventy of 100 pairs favour the treated unit",
                   book_section="s-sensitivity-to-an-unmeasured-confounder")
        ax = kit.axes([1, 2.2, 0.2], [0, 0.35, 0.05], width=6.6, height=3.7, x_numbers=[1, 1.4, 1.8, 2.2],
                      y_numbers=[0, 0.1, 0.2, 0.3], decimals=1, x_label=r"\Gamma", y_label=r"\text{worst-case } p")
        side = kit.table(
            [[f"${g:g}$", f"${g / (1 + g):.3f}$", f"${worst_p(g):.5f}$".rstrip("0") if g == 1 else f"${worst_p(g):.3f}$"]
             for g in (1, 1.5, 2)],
            header=[r"$\Gamma$", r"$\Gamma/(1+\Gamma)$", "worst-case $p$"], align="r", size=th.SIZE_LABEL,
            col_gap=0.45, row_gap=0.22,
        )
        note = kit.prose(rf"Still significant at $5\%$ until $\Gamma \approx {GAMMA_CRIT:.2f}$.", size=th.SIZE_SMALL,
                         color=th.BAD, width=4.8)
        right = VGroup(side, note).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        group = VGroup(ax, right).arrange(RIGHT, buff=0.55)
        self.place(group)
        curve = ax.plot(lambda g: worst_p(g), x_range=[1, 2.2, 0.01], color=self.color, stroke_width=th.STROKE_CURVE)
        cut = DashedLine(ax.c2p(1, 0.05), ax.c2p(2.2, 0.05), color=th.BAD, stroke_width=2.5)
        ctag = kit.math_label(r"0.05", color=th.BAD).next_to(ax.c2p(2.2, 0.05), UP, buff=0.06)
        cross = Dot(ax.c2p(GAMMA_CRIT, 0.05), radius=0.1, color=th.BAD)
        pts = VGroup(*[Dot(ax.c2p(g, worst_p(g)), radius=0.08, color=self.color) for g in (1, 1.5, 2)])
        with self.speak(
            "Suppose 70 of 100 pairs with unequal outcomes favour the treated unit. "
            "The worst-case p-value comes from a binomial with success probability gamma over 1 plus gamma, and "
            "it grows as gamma grows. "
            f"At gamma equal to 1 it is {worst_p(1):.5f}. "
            f"At 1.5 it is {worst_p(1.5):.3f}. "
            f"At 2 it is {worst_p(2):.2f}. "
            f"The result stays significant at 5 percent until gamma reaches {GAMMA_CRIT:.2f}. "
            "So a hidden confounder able to shift the odds of treatment within a pair by a factor of 1.6 could "
            "explain the finding. "
            "Whether such a confounder is plausible is a question about the subject, not about the data."
        ) as t:
            self.play(Create(ax), run_time=0.8)
            t.wait_until("The worst-case")
            self.play(Create(curve), run_time=1.4)
            self.play(FadeIn(side.rules), FadeIn(VGroup(*side.cells[0])), run_time=0.5)
            t.wait_until("At gamma equal to 1")
            self.play(FadeIn(VGroup(*side.cells[1])), FadeIn(pts[0]), run_time=0.5)
            t.wait_until("At 1.5")
            self.play(FadeIn(VGroup(*side.cells[2])), FadeIn(pts[1]), run_time=0.5)
            t.wait_until("At 2 it")
            self.play(FadeIn(VGroup(*side.cells[3])), FadeIn(pts[2]), run_time=0.5)
            t.wait_until("The result stays")
            self.play(Create(cut), FadeIn(ctag), FadeIn(cross), FadeIn(note), run_time=0.9)

    def evalue_bound(self):
        self.slide("evalue-bound", "The E-value: a bound on what a confounder can do",
                   book_section="s-sensitivity-to-an-unmeasured-confounder")
        f = kit.formula(r"B = \frac{\mathrm{RR}_{EU}\,\mathrm{RR}_{UD}}{\mathrm{RR}_{EU} + \mathrm{RR}_{UD} - 1}",
                        size=th.SIZE_MATH)
        defs = kit.bullets([
            r"$\mathrm{RR}_{EU}$: risk ratio between treatment and the hidden confounder $U$.",
            r"$\mathrm{RR}_{UD}$: risk ratio between $U$ and the outcome.",
            r"The observed risk ratio can exceed the true one by at most $B$.",
        ], size=th.SIZE_SMALL, width=11.5, marker_color=self.color, buff=0.22)
        es = [2.0, 3.0, evalue(2.0)]
        tab = kit.table([[f"${e:.2f}$", f"${bias_factor(e):.2f}$"] for e in es],
                        header=[r"both strengths $=E$", r"$B = E^2/(2E - 1)$"], align="r", size=th.SIZE_SMALL,
                        col_gap=0.8, row_gap=0.2)
        col = VGroup(f, defs, tab).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        self.place(col)
        with self.speak(
            "The E-value works with risk ratios. "
            "Suppose the observed risk ratio between treatment and outcome is above 1. "
            "Let one risk ratio relate treatment to the hidden confounder U, and another relate U to the "
            "outcome. "
            "Ding and VanderWeele show that U can push the observed risk ratio above the true one by at most this "
            "factor B. "
            "The bound assumes nothing about the distribution of U. "
            f"If both strengths are 2, the factor is {bias_factor(2):.2f}. "
            f"If both are 3, it is {bias_factor(3):.2f}. "
            f"If both are {evalue(2):.2f}, it is {bias_factor(evalue(2)):.1f}."
        ) as t:
            self.play(Write(f), run_time=1.4)
            t.wait_until("Let one risk ratio")
            self.play(FadeIn(defs[0], shift=RIGHT * 0.15), FadeIn(defs[1], shift=RIGHT * 0.15), run_time=0.8)
            t.wait_until("Ding and")
            self.play(FadeIn(defs[2], shift=RIGHT * 0.15), run_time=0.7)
            t.wait_until("If both strengths")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(VGroup(*tab.cells[1])), run_time=0.8)
            t.wait_until("If both are 3, it")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.5)
            t.wait_until("If both are 3.41")
            self.play(FadeIn(VGroup(*tab.cells[3])), run_time=0.5)

    def evalue_solve(self):
        self.slide("evalue-solve", "Solving for the E-value",
                   book_section="s-sensitivity-to-an-unmeasured-confounder")
        d = kit.Derivation([
            r"\frac{E^2}{2E - 1} &= \mathrm{RR}",
            r"E^2 - 2\,\mathrm{RR}\,E + \mathrm{RR} &= 0",
            r"E &= \mathrm{RR} \pm \sqrt{\mathrm{RR}(\mathrm{RR} - 1)}",
            r"E &= \mathrm{RR} + \sqrt{\mathrm{RR}(\mathrm{RR} - 1)}",
        ], size=th.SIZE_MATH_SMALL, buff=0.3)
        ex = kit.prose(rf"$\mathrm{{RR}} = 2$: $E = 2 + \sqrt{{2}} = {evalue(2):.2f}$.", size=th.SIZE_BODY,
                       color=self.color, width=None)
        col = VGroup(d, ex).arrange(DOWN, buff=0.6, aligned_edge=LEFT)
        self.place(col)
        with self.speak(
            "To explain the observed effect away entirely, the bias factor has to reach the observed risk ratio. "
            "Set both strengths to a common value E, and solve. "
            "You get a quadratic in E. "
            "It has two roots. "
            "The smaller root is below 1, and risk ratios above 1 need a larger one, so take the larger root. "
            f"For an observed risk ratio of 2, the E-value is 2 plus root 2, which is {evalue(2):.2f}. "
            f"To explain it away, a confounder would need a risk ratio of at least {evalue(2):.2f} with the "
            f"treatment, and at least {evalue(2):.2f} with the outcome."
        ) as t:
            self.play(d.show(0), run_time=1.0)
            t.wait_until("You get a quadratic")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("It has two roots")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("The smaller root")
            self.play(d.show(3), run_time=1.0)
            t.wait_until("For an observed")
            self.play(FadeIn(ex), run_time=0.8)

    def evalue_curve(self):
        self.slide("evalue-curve", "E-values for common risk ratios",
                   book_section="s-sensitivity-to-an-unmeasured-confounder")
        ax = kit.axes([1, 4, 0.5], [1, 8, 1], width=7.4, height=3.8, x_numbers=[1, 2, 3, 4], y_numbers=[1, 2, 4, 6, 8],
                      x_label=r"\text{observed risk ratio}", y_label=r"E")
        curve = ax.plot(evalue, x_range=[1, 4, 0.01], color=self.color, stroke_width=th.STROKE_CURVE)
        diag = DashedLine(ax.c2p(1, 1), ax.c2p(4, 4), color=th.INK_4, stroke_width=2)
        marks = [1.5, 2, 3, 4]
        dots = VGroup(*[Dot(ax.c2p(r, evalue(r)), radius=0.09, color=th.ORANGE) for r in marks])
        tags = VGroup(*[kit.math_label(f"{evalue(r):.2f}", size=th.SIZE_LABEL - 2, color=th.ORANGE).next_to(
            d, UL, buff=0.08) for r, d in zip(marks, dots)])
        side = VGroup(
            kit.prose(r"$\mathrm{RR} = 1.5$: $E = " + f"{evalue(1.5):.2f}" + r"$", size=th.SIZE_SMALL, width=4.0),
            kit.prose(r"$\mathrm{RR} = 2$: $E = " + f"{evalue(2):.2f}" + r"$", size=th.SIZE_SMALL, width=4.0),
            kit.prose(r"$\mathrm{RR} = 3$: $E = " + f"{evalue(3):.2f}" + r"$", size=th.SIZE_SMALL, width=4.0),
        ).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.7)
        self.place(group)
        with self.speak(
            "Here are E-values across a range of risk ratios. "
            "The curve starts at 1, where there is nothing to explain, and rises faster than the risk ratio "
            "itself. "
            f"A risk ratio of 1.5 has an E-value of {evalue(1.5):.2f}. "
            f"A risk ratio of 2 has {evalue(2):.2f}. "
            f"A risk ratio of 3 has {evalue(3):.2f}. "
            "The weaker the observed association, the less it takes to explain it away. "
            "When you read a result, ask whether any plausible cause could have risk ratios that large with both "
            "the treatment and the outcome."
        ) as t:
            self.play(Create(ax), Create(diag), run_time=0.9)
            self.play(Create(curve), run_time=1.4)
            t.wait_until("A risk ratio of 1.5")
            self.play(FadeIn(dots[0]), FadeIn(tags[0]), FadeIn(side[0]), run_time=0.7)
            t.wait_until("A risk ratio of 2")
            self.play(FadeIn(dots[1]), FadeIn(tags[1]), FadeIn(side[1]), run_time=0.7)
            t.wait_until("A risk ratio of 3")
            self.play(FadeIn(dots[2]), FadeIn(tags[2]), FadeIn(dots[3]), FadeIn(tags[3]), FadeIn(side[2]),
                      run_time=0.7)

    def evalue_reading(self):
        self.slide("evalue-reading", "What a sensitivity number does and does not say",
                   book_section="s-sensitivity-to-an-unmeasured-confounder")
        rows = kit.bullets(
            [
                r"Both are worst-case statements about what a confounder \textit{could} do, not claims that one exists.",
                r"Neither tests ignorability; each turns it into a number you can argue about.",
                r"The argument is about the subject: which hidden cause could be this strong?",
                r"$\Gamma$ is about odds within matched pairs; the E-value is about risk ratios. They are not "
                r"interchangeable.",
                r"Report the number beside the estimate.",
            ],
            size=th.SIZE_SMALL, width=11.8, marker_color=self.color, buff=0.3,
        )
        self.place(rows)
        with self.speak(
            "Read these numbers with care. "
            "Both are worst-case statements about what a confounder could do. "
            "Neither claims that one exists. "
            "Neither tests ignorability either: each turns it into a number you can argue about. "
            "And the argument is about the subject, not the data. "
            "Which hidden cause could be this strong, with both treatment and outcome? "
            "Do not swap the two tools. "
            "Gamma is about odds within matched pairs, and the E-value is about risk ratios. "
            "Report whichever you use beside the estimate."
        ) as t:
            for row, frag in zip(rows, ["Both are worst", "Neither tests", "And the argument", "Do not swap",
                                        "Report whichever"]):
                t.wait_until(frag)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.7)

    # Scoreboard and workflow -------------------------------------------------------

    def scoreboard_setup(self):
        self.slide("scoreboard-setup", "One confounded population, five estimators",
                   book_section="s-a-simulation-to-run")
        tab = kit.table(
            [
                [r"$X = 0$", "$50\\%$", "$0.5$", "$2$"],
                [r"$X = 1$", "$50\\%$", "$0.9$", "$10$"],
            ],
            header=["stratum", "share", r"$e$", "effect"], align=["l", "r", "r", "r"], size=th.SIZE_SMALL,
            col_gap=0.7, row_gap=0.25,
        )
        facts = VGroup(
            kit.prose(r"$X = 1$ raises the outcome by $15$.", size=th.SIZE_SMALL, width=5.4),
            kit.prose(r"True average effect: $6$.", size=th.SIZE_SMALL, width=5.4, color=self.color),
            kit.prose(r"$100{,}000$ people, one draw.", size=th.SIZE_SMALL, width=5.4, color=th.INK_3),
        ).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        ests = kit.bullets([r"naive difference", r"stratification", r"inverse probability weighting",
                            r"the normalised version", r"regression on $T$ and $X$"], size=th.SIZE_SMALL, width=5.6,
                           marker_color=self.color, buff=0.22)
        left = VGroup(tab, facts).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        group = VGroup(left, ests).arrange(RIGHT, buff=0.9, aligned_edge=UP)
        self.place(group)
        with self.speak(
            "Run every estimator on one confounded population. "
            "A binary covariate X, present in half the population, raises the outcome by 15 points. "
            "It also raises the chance of treatment, from 0.5 to 0.9. "
            "The effect of treatment is 2 when X is 0, and 10 when X is 1, so the average effect is 6. "
            "Draw a hundred thousand people. "
            "Then apply five estimators: the naive difference, stratification, inverse probability weighting, "
            "the normalised version, and a regression of the outcome on treatment and X."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.6)
            t.wait_until("A binary covariate")
            self.play(FadeIn(VGroup(*tab.cells[1])), FadeIn(VGroup(*tab.cells[2])), FadeIn(facts[0]), run_time=0.9)
            t.wait_until("The effect of treatment")
            self.play(FadeIn(facts[1]), run_time=0.6)
            t.wait_until("Draw a hundred")
            self.play(FadeIn(facts[2]), run_time=0.6)
            t.wait_until("Then apply")
            self.play(*[FadeIn(r, shift=RIGHT * 0.15) for r in ests], run_time=1.2)

    def scoreboard(self):
        self.slide("scoreboard", "Five answers, one truth",
                   book_section="s-a-simulation-to-run")
        names = ["naive", "stratified", "plain weights", "normalised weights", "regression"]
        cols = [th.BAD, self.color, th.ORANGE, self.color, th.PURPLE]
        width = 9.0
        scale = width / 16.0
        rows = VGroup()
        bars = []
        for nm, v, col in zip(names, SCORE, cols):
            lab = kit.label(nm, size=th.SIZE_LABEL, color=th.INK_2)
            bar = Rectangle(width=v * scale, height=0.5, fill_color=col, fill_opacity=0.85, stroke_width=0)
            val = kit.label(f"{v:.2f}", size=th.SIZE_LABEL, color=th.INK, weight=MEDIUM)
            row = VGroup(lab, bar, val)
            rows.add(row)
            bars.append((lab, bar, val))
        x0 = -width / 2 + 2.2
        for i, (lab, bar, val) in enumerate(bars):
            y = 1.9 - i * 0.82
            lab.move_to([x0 - 0.2 - lab.width / 2, y, 0])
            bar.move_to([x0 + bar.width / 2, y, 0])
            val.next_to(bar, RIGHT, buff=0.15)
        truth = DashedLine([x0 + 6 * scale, 2.45, 0], [x0 + 6 * scale, -1.85, 0], color=th.INK, stroke_width=3)
        tt = kit.label("truth, 6", size=th.SIZE_LABEL, color=th.INK).next_to(truth, DOWN, buff=0.1)
        note = kit.prose(rf"200 repeats: standard deviation ${SD_HT40:.2f}$ plain, ${SD_HJ40:.2f}$ normalised.",
                         size=th.SIZE_SMALL, color=th.INK_3, width=None)
        note.next_to(tt, DOWN, buff=0.35).set_x(0)
        group = VGroup(rows, truth, tt, note)
        self.place(group)
        with self.speak(
            "Here are the answers. "
            f"The naive difference gives {SCORE[0]:.1f}, more than double the truth, because treated units come "
            "mostly from the high-outcome group. "
            f"Stratification gives {SCORE[1]:.2f}. "
            f"Plain weighting gives {SCORE[2]:.2f}, which is unbiased but noisy. "
            f"The normalised version gives {SCORE[3]:.2f}. "
            f"And the regression gives {SCORE[4]:.2f}, close to the 4.12 that its weights predict. "
            "Over 200 repeats, the plain weighting estimator has a standard deviation of "
            f"{SD_HT40:.2f}, against {SD_HJ40:.2f} for the normalised one. "
            "Every theme in the lecture shows up on this one chart."
        ) as t:
            self.play(Create(truth), FadeIn(tt), run_time=0.7)
            for frag, (lab, bar, val) in zip(["The naive difference", "Stratification gives", "Plain weighting gives",
                                              "The normalised version", "And the regression"], bars):
                t.wait_until(frag)
                self.play(FadeIn(lab), GrowFromEdge(bar, LEFT), FadeIn(val), run_time=0.9)
            t.wait_until("Over 200 repeats")
            self.play(FadeIn(note), run_time=0.8)

    def workflow(self):
        self.slide("workflow", "A workflow for a causal claim",
                   book_section="s-assumptions-and-when-they-fail")
        rows = kit.bullets(
            [
                r"Name the estimand: the average effect, the effect on the treated, or an effect among compliers.",
                r"If you randomised, analyse by the randomisation: a permutation test and a Neyman standard error.",
                r"If you did not, name the confounders and check the overlap before you estimate anything.",
                r"Estimate more than one way: stratified, weighted, regression with interactions. Compare.",
                r"Check balance on what you measured.",
                r"Measure your doubt about what you did not, and report that number beside the estimate.",
            ],
            size=th.SIZE_SMALL, width=11.8, marker_color=self.color, buff=0.26,
        )
        self.place(rows)
        with self.speak(
            "Here is a workflow for a causal claim, in six lines. "
            "First, name the estimand: the average effect, the effect on the treated, or an effect among "
            "compliers. "
            "Second, if you randomised, analyse by the randomisation, with a permutation test and a Neyman "
            "standard error. "
            "Third, if you did not, name the confounders, and check the overlap before you estimate anything. "
            "Fourth, estimate more than one way, with stratification, weighting, and regression with "
            "interactions, and compare the answers. "
            "Fifth, check balance on everything you measured. "
            "Sixth, measure your doubt about what you did not measure, and report that number beside the "
            "estimate."
        ) as t:
            for row, frag in zip(rows, ["First, name", "Second, if", "Third, if", "Fourth, estimate", "Fifth, check",
                                        "Sixth, measure"]):
                t.wait_until(frag)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.6)


def math_ceil(v: float, step: float = 0.1) -> float:
    return float(np.ceil(v / step) * step)
