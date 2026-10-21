"""Chapter 22, advanced undergraduate tier: the linear model in practice.

A longer lecture that follows the undergraduate pages and their deep file.
It teaches what neither the undergraduate lecture (the matrix form, the
normal equations, Gauss-Markov, t and F tests, ANOVA as regression, intervals,
residual plots) nor the postgraduate lecture (projection, Cochran's theorem,
estimability, generalised least squares, the cost of linearity) covers: what a
coefficient means once the other inputs are in, collinearity and the variance
inflation factor, leverage and Cook's distance, R-squared and its adjustment,
sandwich standard errors, and a complete two-predictor analysis.

Numbers (checked with numpy and scipy):

- Coffee van, 8 days, temperature 8, 11, ..., 29 and cups 61, 55, 52, 40, 41,
  30, 29, 18: fit 77.16 - 1.968 x; SE 2.845 and 0.1441; t = -13.66;
  RSS = 47.12 on 6 df, sigma-hat = 2.80; R^2 = 0.969; S_xx = 378, so
  RSS(b) = 47.12 + 378 (b + 1.968)^2 exactly (intercept refitted).
- Ten flats (rent, area, distance as in the deep file): beta-hat = 3.557,
  0.2629, -2.1815; SE 0.6879, 0.01427, 0.1774; t = 5.17, 18.43, -12.29;
  p = 0.0013, 3e-7, 5e-6. RSS = 1.7126 on 7 df, sigma-hat = 0.4946;
  SST = 88.1; R^2 = 0.9806, adjusted 0.9750; F = 176.55 on (2, 7), 5% cutoff
  4.737. Rent on distance alone: slope +0.40. Area on distance: 42 + 9.818 d.
  Bridge 9.818 x 0.2629 = 2.58 and -2.18 + 2.58 = 0.40. Leftovers on area:
  slope of rent leftover on distance leftover -2.1815 (equal to the multiple
  regression weight), squared length of the distance leftover 7.770, SE
  0.1774. R^2 of area on distance 0.6233, VIF 2.654, SE factor 1.629.
  corr(y, y-hat) = 0.9902, squared 0.9806.
- Intervals at (area 70, distance 1): fit 19.781, h0 = 0.5236, t_{7,0.025} =
  2.365, CI half-width 0.846, PI half-width 1.444. At the centre (69, 2.75):
  h0 = 0.1 = 1/n, CI half-width 0.370. Leverages of the ten flats range 0.185
  to 0.412; they sum to 3. The level set h = h0 is an ellipse about the
  centre.
- Collinearity (seeds 2301, 2302, 2303; 5000 samples each, n = 40, true
  weights 1 and 1, noise sd 1, correlation 0, 0.9, 0.99): sd of beta-hat_1
  0.168, 0.380, 1.175; sd of the sum 0.239, 0.172, 0.167; both t tests reject
  in 99.9%, 47.9%, 0.5% of samples; the F test rejects in 100%, 100%, 100%.
  Correlation of the estimates 0.006, -0.898, -0.990. Theory 1/(1 - rho^2) =
  1, 5.26, 50.25; its root 1, 2.29, 7.09. VIF 10 means R^2 = 0.9, a
  correlation of sqrt(0.9) = 0.949 for two inputs. The scatter clouds use seeds 2310
  and 2311, n = 40.
- Influence: x = 1..5, y = 2.1, 3.9, 6.2, 7.8, 10.1 give slope 1.99 and
  residuals -0.2 to +0.2. Adding (15, 12): slope 0.613; leverages 0.290,
  0.236, 0.197, 0.174, 0.167, 0.936 (sum 2); residuals -2.46, -1.28, 0.41,
  1.40, 3.08, -1.15; Cook's distance 0.338, 0.064, 0.005, 0.048, 0.221,
  29.05. The rule 2p/n = 0.667. The old line predicts 29.9 at x = 15.
  Studentised residuals e/(sigma-hat sqrt(1 - h)): -1.29, -0.64, 0.20, 0.68,
  1.49, -1.99 (sigma-hat 2.27).
- R^2 against noise columns (seed 2304, 5000 samples, n = 30, y = 1 + 0.5 x +
  N(0, 1), population R^2 = 0.2): mean R^2 0.215 with no noise columns,
  0.776 with 20; adjusted 0.187 and 0.187, between 0.184 and 0.188 for every
  number of columns (a little under 0.2: adjusted R^2 is only approximately
  unbiased; an independent 20000-sample run gives 0.190). Adding one column raises adjusted
  R^2 exactly when |t| > 1 (checked on 2000 random fits, seed 2308).
  t_{27, 0.025} = 2.052.
- Why n - p (seed 2307, 20000 samples): n = 15, p = 4 (intercept and three
  N(0, 1) inputs, design seed 2312), sigma^2 = 4. Mean RSS/n = 2.94 (theory
  4 x 11/15 = 2.93), mean RSS/(n - p) = 4.01.
- Unequal variances (seed 2305, 20000 samples; display data seed 2306):
  n = 50, x from 0.5 to 10, sd(eps) = 0.3 x^2, true slope 2. Coverage of the
  nominal 95% interval: classical 0.880, HC0 0.924, HC2 0.932, HC3 0.939.
  Mean reported SE 0.691, 0.819, 0.845, 0.872 against true sd 0.874.
"""

import re

from manim import *
from scipy import stats

import kit
from kit import theme as th
from kit.narration import split_sentences, spoken

# Data ------------------------------------------------------------------------


def ols(X, y):
    """Coefficients, (X'X)^-1, residuals, and the unbiased variance estimate."""
    XtXi = np.linalg.inv(X.T @ X)
    b = XtXi @ X.T @ y
    e = y - X @ b
    s2 = float(e @ e) / (X.shape[0] - X.shape[1])
    return b, XtXi, e, s2


# Foundation: a coffee van, eight days.
TEMP = np.array([8, 11, 14, 17, 20, 23, 26, 29.0])
CUPS = np.array([61, 55, 52, 40, 41, 30, 29, 18.0])
XV = np.c_[np.ones(8), TEMP]
BV, XTXI_V, EV, S2V = ols(XV, CUPS)
SEV = np.sqrt(S2V * np.diag(XTXI_V))
SSTV = float(((CUPS - CUPS.mean()) ** 2).sum())
RSSV = float(EV @ EV)
R2V = 1 - RSSV / SSTV
SXXV = float(((TEMP - TEMP.mean()) ** 2).sum())

# Ten flats: rent (thousand rupees), area (m^2), distance to the metro (km).
AREA = np.array([40, 65, 50, 70, 55, 85, 60, 90, 75, 100.0])
DIST = np.arange(1, 11) * 0.5
RENT = np.array([13, 18, 14, 18, 12, 19, 12, 19, 13, 19.0])
N_F = 10
XF = np.c_[np.ones(N_F), AREA, DIST]
BF, XTXI_F, EF, S2F = ols(XF, RENT)
SEF = np.sqrt(S2F * np.diag(XTXI_F))
TF = BF / SEF
PF = 2 * stats.t.sf(np.abs(TF), N_F - 3)
RSSF = float(EF @ EF)
SSTF = float(((RENT - RENT.mean()) ** 2).sum())
R2F = 1 - RSSF / SSTF
R2ADJF = 1 - (RSSF / (N_F - 3)) / (SSTF / (N_F - 1))
FSTAT = ((SSTF - RSSF) / 2) / S2F
FCRIT = stats.f.isf(0.05, 2, N_F - 3)
TCRIT7 = stats.t.isf(0.025, N_F - 3)
HF = np.einsum("ij,jk,ik->i", XF, XTXI_F, XF)

# Distance alone, area on distance, and the leftovers.
SHORT_SLOPE = np.polyfit(DIST, RENT, 1)[0]
DELTA = np.polyfit(DIST, AREA, 1)  # area on distance: slope, intercept
BRIDGE = DELTA[0] * BF[1]
A1 = np.c_[np.ones(N_F), AREA]
M_A = np.eye(N_F) - A1 @ np.linalg.inv(A1.T @ A1) @ A1.T
DT = M_A @ DIST  # distance leftover after area
YT = M_A @ RENT  # rent leftover after area
LEFT_SLOPE = float(DT @ YT / (DT @ DT))
LEFT_SE = float(np.sqrt(S2F / (DT @ DT)))
DT_SS = float(DT @ DT)
FIT_DIST_ON_AREA = np.polyfit(AREA, DIST, 1)
FIT_RENT_ON_AREA = np.polyfit(AREA, RENT, 1)
R2_AD = float(np.corrcoef(AREA, DIST)[0, 1] ** 2)
VIF10_RHO = float(np.sqrt(1 - 1 / 10))  # factor 10 <=> R^2 = 0.9 <=> correlation 0.949 for two inputs
VIF_F = 1 / (1 - R2_AD)
CORR_YYHAT = float(np.corrcoef(RENT, XF @ BF)[0, 1])

# Intervals at 70 m^2, 1 km, and at the centre of the data.
X0 = np.array([1, 70, 1.0])
H0 = float(X0 @ XTXI_F @ X0)
FIT0 = float(X0 @ BF)
CI0 = float(TCRIT7 * np.sqrt(S2F * H0))
PI0 = float(TCRIT7 * np.sqrt(S2F * (1 + H0)))
XC = np.array([1, AREA.mean(), DIST.mean()])
HC = float(XC @ XTXI_F @ XC)
CIC = float(TCRIT7 * np.sqrt(S2F * HC))
SCAT = np.cov(np.c_[AREA, DIST].T, bias=False) * (N_F - 1)  # scatter matrix about the mean
CHOL = np.linalg.cholesky(SCAT)
ELL_C = H0 - 1 / N_F  # level set of the quadratic form


def ellipse_points(level, count=240):
    th_ = np.linspace(0, 2 * np.pi, count)
    unit = np.c_[np.cos(th_), np.sin(th_)] * np.sqrt(level)
    return np.array([AREA.mean(), DIST.mean()]) + unit @ CHOL.T


# Collinearity simulation: n = 40, y = 1 + x1 + x2 + N(0, 1).
RHOS = [0.0, 0.9, 0.99]
COL_SEEDS = {0.0: 2301, 0.9: 2302, 0.99: 2303}


def col_sim(rho, seed, n=40, reps=5000):
    r = kit.rng(seed)
    tcrit = stats.t.isf(0.025, n - 3)
    bs, both, fsig = [], [], []
    for _ in range(reps):
        z = r.standard_normal((n, 2))
        x1 = z[:, 0]
        x2 = rho * z[:, 0] + np.sqrt(1 - rho**2) * z[:, 1]
        y = 1 + x1 + x2 + r.standard_normal(n)
        X = np.c_[np.ones(n), x1, x2]
        b, XtXi, e, s2 = ols(X, y)
        se = np.sqrt(s2 * np.diag(XtXi))
        bs.append(b[1:])
        both.append(bool(np.all(np.abs(b[1:] / se[1:]) > tcrit)))
        sst = float(((y - y.mean()) ** 2).sum())
        fstat = ((sst - e @ e) / 2) / s2
        fsig.append(stats.f.sf(fstat, 2, n - 3) < 0.05)
    bs = np.array(bs)
    return {
        "sd1": float(bs[:, 0].std()),
        "sdsum": float((bs[:, 0] + bs[:, 1]).std()),
        "mean1": float(bs[:, 0].mean()),
        "both": float(np.mean(both)),
        "f": float(np.mean(fsig)),
        "corr": float(np.corrcoef(bs.T)[0, 1]),
        "pairs": bs[:300],
    }


COL = {rho: col_sim(rho, COL_SEEDS[rho]) for rho in RHOS}


def cloud_sample(rho, seed, n=40):
    r = kit.rng(seed)
    z = r.standard_normal((n, 2))
    return z[:, 0], rho * z[:, 0] + np.sqrt(1 - rho**2) * z[:, 1]


# An influential point.
XI = np.array([1, 2, 3, 4, 5.0])
YI = np.array([2.1, 3.9, 6.2, 7.8, 10.1])
XI6 = np.r_[XI, 15.0]
YI6 = np.r_[YI, 12.0]


def line_diag(x, y):
    X = np.c_[np.ones(len(x)), x]
    b, XtXi, e, s2 = ols(X, y)
    h = np.einsum("ij,jk,ik->i", X, XtXi, X)
    cook = e**2 / (2 * s2) * h / (1 - h) ** 2
    return b, e, h, cook, np.sqrt(s2)


B5, E5, H5, D5, S5 = line_diag(XI, YI)
B6, E6, H6, D6, S6 = line_diag(XI6, YI6)
STUD6 = E6 / (S6 * np.sqrt(1 - H6))  # internally studentised residuals

# R-squared and adjusted R-squared against noise columns: n = 30.
N_R2 = 30
KS = list(range(0, 21))


def r2_sim(seed=2304, reps=5000):
    r = kit.rng(seed)
    r2 = np.zeros((reps, len(KS)))
    adj = np.zeros((reps, len(KS)))
    for i in range(reps):
        x = r.standard_normal(N_R2)
        y = 1 + 0.5 * x + r.standard_normal(N_R2)
        Z = r.standard_normal((N_R2, max(KS)))
        sst = float(((y - y.mean()) ** 2).sum())
        for j, k in enumerate(KS):
            X = np.c_[np.ones(N_R2), x, Z[:, :k]]
            p = X.shape[1]
            e = y - X @ np.linalg.lstsq(X, y, rcond=None)[0]
            rss = float(e @ e)
            r2[i, j] = 1 - rss / sst
            adj[i, j] = 1 - (rss / (N_R2 - p)) / (sst / (N_R2 - 1))
    return r2.mean(0), adj.mean(0)


R2_MEAN, ADJ_MEAN = r2_sim()
TCRIT27 = stats.t.isf(0.025, 27)

# Why n - p: a regression design with an intercept and three random inputs,
# n = 15, p = 4, sigma^2 = 4 (not the fertiliser design of the other lectures).
N_G, P_G = 15, 4
XG = np.c_[np.ones(N_G), kit.rng(2312).standard_normal((N_G, P_G - 1))]


def rss_sim(seed=2307, reps=20000, sigma=2.0):
    r = kit.rng(seed)
    H = XG @ np.linalg.inv(XG.T @ XG) @ XG.T
    M = np.eye(N_G) - H
    rss = np.array([float(e @ e) for e in (M @ r.normal(0, sigma, N_G) for _ in range(reps))])
    return rss.mean() / N_G, rss.mean() / (N_G - P_G)


RSS_N, RSS_NP = rss_sim()

# Unequal variances: n = 50, sd(eps_i) = 0.3 x_i^2, true slope 2.
N_H = 50
XH = np.linspace(0.5, 10, N_H)
XHM = np.c_[np.ones(N_H), XH]
XTXI_H = np.linalg.inv(XHM.T @ XHM)
HH = np.einsum("ij,jk,ik->i", XHM, XTXI_H, XHM)
SD_H = 0.3 * XH**2


def sandwich(weights):
    return (XTXI_H @ (XHM.T * weights) @ XHM @ XTXI_H)[1, 1]


TRUE_SD_SLOPE = float(np.sqrt(sandwich(SD_H**2)))


def hc_sim(seed=2305, reps=20000, beta=2.0):
    r = kit.rng(seed)
    tc = stats.t.isf(0.025, N_H - 2)
    hits = np.zeros(4)
    widths = np.zeros(4)
    for _ in range(reps):
        y = 1 + beta * XH + r.normal(0, SD_H)
        b = XTXI_H @ XHM.T @ y
        e = y - XHM @ b
        v = [float(e @ e) / (N_H - 2) * XTXI_H[1, 1], sandwich(e**2), sandwich(e**2 / (1 - HH)),
             sandwich(e**2 / (1 - HH) ** 2)]
        hits += [abs(b[1] - beta) <= tc * np.sqrt(vi) for vi in v]
        widths += np.sqrt(v)
    return hits / reps, widths / reps


HC_COVER, HC_SE = hc_sim()
_rh = kit.rng(2306)
YH = 1 + 2.0 * XH + _rh.normal(0, SD_H)
BH = XTXI_H @ XHM.T @ YH


# Drawing helpers ---------------------------------------------------------------


def pct(v: float) -> str:
    return f"{100 * v:.0f}"


def pct1(v: float) -> str:
    return f"{100 * v:.1f}"


def bar_set(ax, vals, colors, width=0.55):
    """Vertical bars at x = 1, 2, ...; build after the axes are placed."""
    bars = VGroup()
    for i, (v, c) in enumerate(zip(vals, colors)):
        x = i + 1
        base = ax.c2p(x, 0)
        w = ax.c2p(x + width / 2, 0)[0] - ax.c2p(x - width / 2, 0)[0]
        h = ax.c2p(0, v)[1] - base[1]
        r = Rectangle(width=w, height=max(abs(h), 0.02), fill_color=c, fill_opacity=0.85, stroke_width=0)
        r.move_to(base + UP * h / 2)
        bars.add(r)
    return bars


def under_labels(ax, names, y=None, size=th.SIZE_LABEL):
    y0 = ax.y_range[0] if y is None else y
    out = VGroup()
    for i, nm in enumerate(names):
        lab = kit.math_label(nm, size=size, color=th.INK_3) if nm.startswith("\\") or "_" in nm or "^" in nm else \
            kit.label(nm, size=size, color=th.INK_3)
        lab.next_to(ax.c2p(i + 1, y0), DOWN, buff=0.18)
        out.add(lab)
    return out


def lineplot(ax, f, x_range, color, stroke=th.STROKE_CURVE):
    lo, hi = x_range
    return ax.plot(lambda v: float(f(v)), x_range=[lo, hi, (hi - lo) / 200], color=color, stroke_width=stroke)


def resid_segments(ax, xs, ys, yhat, color=th.BAD):
    return VGroup(*[Line(ax.c2p(x, y), ax.c2p(x, f), color=color, stroke_width=2.2) for x, y, f in zip(xs, ys, yhat)])


def tag(text, color, size=th.SIZE_LABEL):
    return kit.label(text, size=size, color=color, weight=SEMIBOLD)


class Lecture(kit.Lecture):
    def narrate(self, text, say=None, tail=th.NARRATION_TAIL):
        """Adds spoken forms for names the voice misreads: HC0, HC2, HC3, and Frisch-Waugh-Lovell."""
        if say is None:
            fixed = re.sub(r"\bHC(\d)", r"H C \1", text).replace("Frisch-Waugh-Lovell", "Frish, Waw, Lovell")
            if fixed != text:
                say = " ".join(spoken(sentence) for sentence in split_sentences(fixed))
        return super().narrate(text, say=say, tail=tail)

    def construct(self):
        self.title_slide(
            narration=(
                "The linear model, in depth. How do you fit and test a relationship with many inputs at once?"
            )
        )
        self.recap()
        self.van_fit()
        self.bowl_global()
        self.two_inputs()
        self.plan()
        # What a coefficient means.
        self.distance_flip()
        self.why_flip()
        self.residualise()
        self.partial_slope()
        self.fwl_proof()
        self.comparison()
        # Correlated inputs.
        self.variance_formula()
        self.vif_curve()
        self.two_clouds()
        self.estimate_cloud()
        self.t_versus_f()
        self.living_with()
        # Leverage and influence.
        self.line_five()
        self.sixth_point()
        self.leverage()
        self.hidden_residual()
        self.cooks()
        self.influential_actions()
        # R squared.
        self.r2_correlation()
        self.r2_never_falls()
        self.noise_columns()
        self.n_minus_p()
        self.adjusted_r2()
        self.adjusted_bar()
        # Unequal variances.
        self.fan()
        self.bread_meat()
        self.meat_estimates()
        self.coverage()
        self.se_compare()
        self.choose_repair()
        # A complete analysis.
        self.analysis_table()
        self.overall_f()
        self.two_intervals()
        self.leverage_map()
        self.centre_edge()
        self.write_up()
        self.closing_slide(
            [
                r"A coefficient compares flats alike on the other inputs.",
                r"Correlated inputs inflate variances by $1/(1-R_j^2)$.",
                r"Leverage and Cook's distance find points the residuals hide.",
                r"$R^2$ never falls; adjust it, and use it to describe.",
                r"Sandwich standard errors survive unequal variances.",
            ],
            narration=(
                "Here is what to keep. "
                "A coefficient compares units that look alike on every other input, so change the inputs and "
                "it can change, even flip. "
                "Correlated inputs inflate the variance of their coefficients by one over one minus R², so test "
                "them together with F. "
                "Leverage and Cook's distance find the points that the residuals hide. "
                "R² never falls when you add a column, so adjust it, and use it to describe a fit, not to choose "
                "one. "
                "When the variance is not constant, sandwich standard errors repair the intervals. "
                "And an interval is only as good as the distance between your question and the cloud of inputs. "
                "The next chapter asks which groups differ, and how to cope with a response that is not "
                "continuous and roughly normal."
            ),
            stepping_up=(
                r"The postgraduate lecture proves the distribution theory behind these tools, and shows what "
                r"changes when $X$ is rank-deficient, when the errors are correlated, or when linear is too "
                r"narrow a class."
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
                  r"The matrix form and the normal equations; unbiasedness and Gauss-Markov; $t$ and $F$ tests; "
                  r"ANOVA as regression; intervals; a first look at residual plots.")
        pg = card("Postgraduate lecture", th.tier_color("postgrad"),
                  r"Least squares as a projection; the hat matrix; Cochran's theorem; the general linear "
                  r"hypothesis; estimability; generalised least squares; what linearity costs.")
        me = card("This lecture", self.color,
                  r"What a coefficient means; correlated inputs; leverage and influence; $R^2$ and its "
                  r"adjustment; sandwich standard errors; a full analysis. If the basics are unfamiliar, first watch "
                  r"the undergraduate slides on the matrix form, the normal equations, and testing.",
                  filled=True)
        tallest = max(c[1].height for c in (ug, pg, me)) + 0.6
        for c in (ug, pg, me):
            c[0].stretch_to_fit_height(tallest)
            c[1].align_to(c[0], UP).shift(DOWN * 0.3)
        row = VGroup(ug, pg, me).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        self.place(row)
        with self.narrate(
            "Here is where this lecture sits. "
            "The undergraduate lecture writes the model in matrix form and derives the normal equations. "
            "It shows that least squares is unbiased and best among linear unbiased estimators, and it builds "
            "the t and F tests, including analysis of variance as regression. "
            "The postgraduate lecture reads least squares as a projection and gets the distribution theory from "
            "Cochran's theorem. "
            "It also handles rank deficiency, generalised least squares, and what the word linear costs. "
            "This lecture goes beyond both. "
            "It asks what a coefficient really means, what correlated inputs do to it, which single points can "
            "bend a fit, what R² can and cannot tell you, and what to do when the variance is not constant. "
            "If the basics are unfamiliar to you, watch the undergraduate slides on the matrix form, the normal "
            "equations, and testing first. "
            "Then come back."
        ) as t:
            t.wait_until("The undergraduate lecture writes")
            self.play(FadeIn(ug, shift=UP * 0.1), run_time=0.8)
            t.wait_until("The postgraduate lecture reads")
            self.play(FadeIn(pg, shift=UP * 0.1), run_time=0.8)
            t.wait_until("This lecture goes beyond")
            self.play(FadeIn(me, shift=UP * 0.1), run_time=0.8)

    def van_fit(self):
        self.slide("van-fit", "A fitted line, read properly", book_section="s-least-squares-and-the-normal-equations")
        ax = kit.axes([5, 32, 5], [0, 70, 10], width=6.4, height=3.8, x_numbers=[10, 15, 20, 25, 30],
                      y_numbers=[0, 20, 40, 60], x_label=r"\text{temperature}", y_label=r"\text{cups}")
        rows = [
            [r"intercept", f"${BV[0]:.2f}$", f"${SEV[0]:.2f}$"],
            [r"slope", f"$-{abs(BV[1]):.2f}$", f"${SEV[1]:.3f}$"],
        ]
        tab = kit.table(rows, header=["", "estimate", "standard error"], align=["l", "r", "r"], size=th.SIZE_SMALL)
        notes = VGroup(
            kit.prose(rf"$t = {BV[1] / SEV[1]:.1f}$ for the slope", size=th.SIZE_SMALL, width=5.4),
            kit.prose(rf"$R^2 = {R2V:.3f}$, residual spread $\hat\sigma = {np.sqrt(S2V):.2f}$ cups",
                      size=th.SIZE_SMALL, width=5.4),
        ).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        side = VGroup(tab, notes).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        pts = kit.scatter(ax, TEMP, CUPS, color=self.color, radius=0.09, opacity=1)
        fit_line = lineplot(ax, lambda v: BV[0] + BV[1] * v, [6, 31], th.ORANGE)
        segs = resid_segments(ax, TEMP, CUPS, XV @ BV)
        with self.narrate(
            "Start with a fresh example. "
            "A coffee van records the cups it sells on eight days, against the temperature at midday. "
            "Each dot is one day. The cooler days sell more, and the hot days sell less. "
            f"Least squares gives the line {BV[0]:.1f} minus {abs(BV[1]):.2f} times the temperature. "
            "So every extra degree costs the van about two cups. "
            "The gaps between the dots and the line are the residuals, and they add up to zero. "
            f"Their typical size, the residual spread, is {np.sqrt(S2V):.1f} cups. "
            f"The slope has a standard error of {SEV[1]:.3f}, so its t statistic is about minus "
            f"{abs(BV[1] / SEV[1]):.1f}. "
            f"And R² is {R2V:.3f}: the line accounts for {pct(R2V)} percent of the variation in sales."
        ) as t:
            self.play(Create(ax), run_time=0.8)
            t.wait_until("Each dot is one day")
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in pts], lag_ratio=0.15), run_time=1.4)
            t.wait_until("Least squares gives")
            self.play(Create(fit_line), FadeIn(tab), run_time=1.2)
            t.wait_until("The gaps between")
            self.play(FadeIn(segs), run_time=0.9)
            t.wait_until("Their typical size")
            self.play(FadeIn(notes[1]), run_time=0.7)
            t.wait_until("The slope has")
            self.play(FadeIn(notes[0]), run_time=0.7)

    def bowl_global(self):
        self.slide("bowl-global", "Why the bottom of the bowl is the bottom",
                   book_section="s-least-squares-by-completing-the-square")
        d = kit.Derivation(
            [
                r"\operatorname{RSS}(\boldsymbol\beta) &= \lVert \mathbf e + X(\hat{\boldsymbol\beta}-"
                r"\boldsymbol\beta)\rVert^2",
                r"&= \mathbf e^\top\mathbf e + 2\,\mathbf e^\top X(\hat{\boldsymbol\beta}-\boldsymbol\beta) "
                r"+ \lVert X(\hat{\boldsymbol\beta}-\boldsymbol\beta)\rVert^2",
                r"&= \operatorname{RSS}(\hat{\boldsymbol\beta}) + \lVert X(\hat{\boldsymbol\beta}-"
                r"\boldsymbol\beta)\rVert^2",
            ],
            size=th.SIZE_MATH_SMALL - 6,
        )
        ax = kit.axes([-2.8, -1.1, 0.5], [0, 300, 100], width=4.6, height=3.4, x_numbers=[-2.5, -2, -1.5],
                      decimals=1, y_numbers=[0, 100, 200, 300], x_label=r"\text{slope}", y_label=r"\operatorname{RSS}")
        # All x values are negative, so Manim crosses the axes at the right edge; hide that line and draw
        # the y axis at the left edge after placing.
        ax.y_axis.set_opacity(0)
        group = VGroup(d, ax).arrange(RIGHT, buff=0.5)
        self.place(group)
        yline = VGroup(Line(ax.c2p(-2.8, 0), ax.c2p(-2.8, 300), color=th.INK_3, stroke_width=th.STROKE_AXIS),
                       *[Line(ax.c2p(-2.8, v), ax.c2p(-2.8, v) + RIGHT * 0.06, color=th.INK_3,
                              stroke_width=th.STROKE_AXIS) for v in (0, 100, 200, 300)])
        bowl = lineplot(ax, lambda b: RSSV + SXXV * (b - BV[1]) ** 2, [-2.8, -1.1], self.color)
        low = Dot(ax.c2p(BV[1], RSSV), radius=0.09, color=th.ORANGE)
        with self.narrate(
            "The undergraduate lecture found the line by setting a derivative to zero. "
            "That finds a flat spot. "
            "It does not say the flat spot is the lowest point, or the only one. "
            "Here is an argument with no calculus. "
            "Take any other choice of coefficients, and write its residuals as the best fit's residuals plus a "
            "correction. "
            "Expand the square. "
            "The cross term vanishes, because the best fit's residuals are orthogonal to every column of X. "
            "What is left is the minimum, plus a squared length that can never be negative. "
            "So the best fit wins, and it wins alone, because that length is zero only at the best fit itself. "
            f"For the van, the sum of squares against the slope is exactly a parabola, with its bottom at "
            f"minus {abs(BV[1]):.2f}."
        ) as t:
            t.wait_until("Take any other")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("Expand the square")
            self.play(d.show(1), run_time=1.2)
            t.wait_until("What is left is")
            self.play(d.show(2), run_time=1.2)
            t.wait_until("For the van")
            self.play(Create(ax), Create(yline), Create(bowl), run_time=1.4)
            self.play(FadeIn(low, scale=0.5), run_time=0.5)

    def two_inputs(self):
        self.slide("two-inputs", "Ten flats, two inputs", book_section="s-the-model-in-matrix-form")
        ax = kit.axes([30, 110, 10], [8, 22, 2], width=5.6, height=3.6, x_numbers=[40, 60, 80, 100],
                      y_numbers=[10, 15, 20], x_label=r"\text{area}", y_label=r"\text{rent}")
        names = ["intercept", "area", "distance"]
        rows = []
        for i, nm in enumerate(names):
            est = f"${BF[i]:.3f}$" if BF[i] > 0 else f"$-{abs(BF[i]):.2f}$"
            if i == 1:
                est = f"${BF[i]:.3f}$"
            rows.append([nm, est, f"${SEF[i]:.3f}$", f"${TF[i]:.1f}$" if TF[i] > 0 else f"$-{abs(TF[i]):.1f}$"])
        tab = kit.table(rows, header=["", "estimate", "SE", "$t$"], align=["l", "r", "r", "r"], size=th.SIZE_SMALL)
        eq = kit.formula(r"\text{rent} = \beta_0 + \beta_1\,\text{area} + \beta_2\,\text{distance} + \varepsilon",
                         size=th.SIZE_MATH_SMALL - 6)
        side = VGroup(eq, tab).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        pts = kit.scatter(ax, AREA, RENT, color=self.color, radius=0.09, opacity=1)
        with self.narrate(
            "The rest of the lecture leans on one small dataset. "
            "It has ten flats, with monthly rent in thousands of rupees, area in square metres, and distance to "
            "the metro in kilometres. "
            "The model says rent equals an intercept, plus a weight on area, plus a weight on distance. "
            f"Least squares gives {BF[0]:.2f}, {BF[1]:.3f}, and minus {abs(BF[2]):.2f}. "
            "Each extra square metre adds about 263 rupees of rent. "
            "Each extra kilometre from the metro takes about two thousand, one hundred and eighty rupees off. "
            "Both weights come with a standard error, and both t statistics are large. "
            "Remember that second weight, and its sign. "
            "Soon it will look odd."
        ) as t:
            self.play(Create(ax), run_time=0.7)
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in pts], lag_ratio=0.1), run_time=1.2)
            t.wait_until("The model says")
            self.play(Write(eq), run_time=1.4)
            t.wait_until("Least squares gives")
            self.play(FadeIn(tab), run_time=1.0)
            t.wait_until("Remember that second")
            self.play(FadeIn(kit.mark(VGroup(*tab.cells[3]))), run_time=0.7)

    def plan(self):
        self.slide("plan", "Six practical themes", book_section="s-what-you-already-know")
        rows = kit.bullets(
            [
                r"What does a coefficient mean once the other inputs are in the model?",
                r"What do correlated inputs do to its precision?",
                r"How can one point bend a fit, and how do you catch it?",
                r"What can $R^2$ and its adjusted version tell you?",
                r"What if the error variance is not constant?",
                r"What does a complete analysis, with intervals, look like?",
            ],
            size=th.SIZE_BODY,
            width=11.5,
            marker_color=self.color,
            buff=0.3,
        )
        self.place(rows)
        with self.narrate(
            "Six themes organise the rest. "
            "First, what a coefficient means once the other inputs are in the model. "
            "Second, what correlated inputs do to a coefficient's precision. "
            "Third, how a single point can bend a fit, and how to catch it. "
            "Fourth, what R² and its adjusted version can and cannot tell you. "
            "Fifth, what to do when the error variance is not constant. "
            "And sixth, a complete analysis of the flats, with its intervals, and the trap of extrapolating "
            "inside the ranges."
        ) as t:
            for row, frag in zip(rows, ["First, what", "Second, what", "Third, how", "Fourth, what", "Fifth, what",
                                        "And sixth"]):
                t.wait_until(frag)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.6)

    # What a coefficient means ----------------------------------------------------

    def distance_flip(self):
        self.slide("distance-flip", "One input, two opposite signs",
                   book_section="s-what-holding-the-others-fixed-means-exactly")
        ax = kit.axes([0, 5.5, 1], [8, 22, 2], width=5.6, height=3.6, x_numbers=[1, 2, 3, 4, 5],
                      y_numbers=[10, 15, 20], x_label=r"\text{distance}", y_label=r"\text{rent}")
        c1 = VGroup(
            tag("Rent on distance alone", th.INK_3),
            kit.formula(rf"+{SHORT_SLOPE:.2f}", size=th.SIZE_MATH, color=th.INK),
            kit.label("thousand rupees per km", size=th.SIZE_LABEL, color=th.INK_3),
        ).arrange(DOWN, buff=0.15, aligned_edge=LEFT)
        c2 = VGroup(
            tag("Rent on area and distance", th.BAD),
            kit.formula(rf"-{abs(BF[2]):.2f}", size=th.SIZE_MATH, color=th.BAD),
            kit.label("thousand rupees per km", size=th.SIZE_LABEL, color=th.INK_3),
        ).arrange(DOWN, buff=0.15, aligned_edge=LEFT)
        side = VGroup(c1, c2).arrange(DOWN, buff=0.7, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.8)
        self.place(group)
        pts = kit.scatter(ax, DIST, RENT, color=self.color, radius=0.09, opacity=1)
        b = np.polyfit(DIST, RENT, 1)
        short = lineplot(ax, lambda v: b[1] + b[0] * v, [0.3, 5.2], th.ORANGE)
        with self.narrate(
            "Fit rent on distance alone, and you get a surprise. "
            f"The line slopes upward: {SHORT_SLOPE:.2f} thousand rupees more rent for each kilometre from the "
            "metro. "
            "Do farther flats cost more? "
            "Next, fit rent on area and distance together. "
            f"The distance weight is minus {abs(BF[2]):.2f}. "
            "Same data, same input, opposite sign. "
            "Neither fit is wrong. "
            "They answer different questions. "
            "The short fit compares flats that differ in distance, and in everything that travels with distance. "
            "The long fit compares flats of the same area."
        ) as t:
            self.play(Create(ax), run_time=0.6)
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in pts], lag_ratio=0.08), run_time=1.0)
            t.wait_until("Fit rent on distance")
            self.play(Create(short), FadeIn(c1, shift=UP * 0.1), run_time=1.2)
            t.wait_until("Next, fit rent on area")
            self.play(FadeIn(c2, shift=UP * 0.1), run_time=1.0)
            t.wait_until("Neither fit is wrong")
            self.play(FadeIn(kit.underline(c2[1], th.BAD)), run_time=0.6)

    def why_flip(self):
        self.slide("why-flip", "Where the missing weight went",
                   book_section="s-what-holding-the-others-fixed-means-exactly")
        ax = kit.axes([0, 5.5, 1], [30, 110, 20], width=5.0, height=3.6, x_numbers=[1, 2, 3, 4, 5],
                      y_numbers=[40, 60, 80, 100], x_label=r"\text{distance}", y_label=r"\text{area}")
        f1 = kit.formula(rf"{SHORT_SLOPE:.2f} = -{abs(BF[2]):.2f} + {DELTA[0]:.2f}\times {BF[1]:.3f}",
                         size=th.SIZE_MATH_SMALL - 4)
        f2 = kit.formula(rf"= -{abs(BF[2]):.2f} + {BRIDGE:.2f}", size=th.SIZE_MATH_SMALL - 4)
        cap = VGroup(
            kit.label("short slope", size=th.SIZE_LABEL, color=th.INK_3),
            kit.label("long slope on distance", size=th.SIZE_LABEL, color=th.BAD),
            kit.label("area on distance, times the area weight", size=th.SIZE_LABEL, color=self.color),
        ).arrange(DOWN, buff=0.12, aligned_edge=LEFT)
        side = VGroup(f1, f2, cap).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.7)
        self.place(group)
        pts = kit.scatter(ax, DIST, AREA, color=self.color, radius=0.09, opacity=1)
        line = lineplot(ax, lambda v: DELTA[1] + DELTA[0] * v, [0.3, 5.2], th.ORANGE)
        tg = kit.math_label(rf"+{DELTA[0]:.1f}\ \text{{m}}^2\text{{ per km}}", color=th.ORANGE)
        tg.next_to(ax.c2p(1.0, 100), RIGHT, buff=0.1)
        with self.narrate(
            "Look at how the two inputs are related. "
            f"Regress area on distance, and flats one kilometre farther out turn out to be about "
            f"{DELTA[0]:.1f} square metres bigger. "
            "So distance carries area along with it. "
            "Leave area out of the model, and distance takes the credit for it. "
            "The bookkeeping is exact. "
            "The short slope equals the long slope on distance, plus the slope of area on distance, times the "
            "area weight. "
            f"That is minus {abs(BF[2]):.2f}, plus {DELTA[0]:.2f} times {BF[1]:.3f}. "
            f"The second term is {BRIDGE:.2f}. "
            f"The total is {SHORT_SLOPE:.2f}, the slope we saw."
        ) as t:
            self.play(Create(ax), run_time=0.6)
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in pts], lag_ratio=0.08), run_time=0.9)
            t.wait_until("Regress area on distance")
            self.play(Create(line), FadeIn(tg), run_time=1.2)
            t.wait_until("The bookkeeping is exact")
            self.play(Write(f1), run_time=1.2)
            t.wait_until("The second term")
            self.play(Write(f2), FadeIn(cap), run_time=1.0)

    def residualise(self):
        self.slide("residualise", "Take out what area explains",
                   book_section="s-what-holding-the-others-fixed-means-exactly")

        def panel(ys, ylo, yhi, ystep, ynums, ylab, fit):
            ax = kit.axes([30, 110, 20], [ylo, yhi, ystep], width=4.9, height=3.3, x_numbers=[40, 60, 80, 100],
                          y_numbers=ynums, x_label=r"\text{area}", y_label=ylab, decimals=0)
            return ax

        ax1 = panel(DIST, 0, 5.5, 1, [1, 2, 3, 4, 5], r"\text{distance}", FIT_DIST_ON_AREA)
        ax2 = panel(RENT, 8, 22, 2, [10, 15, 20], r"\text{rent}", FIT_RENT_ON_AREA)
        cap1 = kit.label("distance, and what area leaves of it", size=th.SIZE_LABEL, color=th.INK_3)
        cap2 = kit.label("rent, and what area leaves of it", size=th.SIZE_LABEL, color=th.INK_3)
        p1 = VGroup(ax1, cap1).arrange(DOWN, buff=0.35)
        p2 = VGroup(ax2, cap2).arrange(DOWN, buff=0.35)
        row = VGroup(p1, p2).arrange(RIGHT, buff=0.8, aligned_edge=UP)
        self.place(row)
        pts1 = kit.scatter(ax1, AREA, DIST, color=self.color, radius=0.08, opacity=1)
        pts2 = kit.scatter(ax2, AREA, RENT, color=self.color, radius=0.08, opacity=1)
        l1 = lineplot(ax1, lambda v: FIT_DIST_ON_AREA[1] + FIT_DIST_ON_AREA[0] * v, [33, 107], th.ORANGE)
        l2 = lineplot(ax2, lambda v: FIT_RENT_ON_AREA[1] + FIT_RENT_ON_AREA[0] * v, [33, 107], th.ORANGE)
        s1 = resid_segments(ax1, AREA, DIST, FIT_DIST_ON_AREA[1] + FIT_DIST_ON_AREA[0] * AREA)
        s2 = resid_segments(ax2, AREA, RENT, FIT_RENT_ON_AREA[1] + FIT_RENT_ON_AREA[0] * AREA)
        with self.narrate(
            "To read the distance weight, first remove what area explains. "
            "Regress distance on area, and keep the residuals. "
            "They are the part of each flat's distance that its area cannot predict. "
            "Do the same for rent. "
            "Each flat has two leftovers. "
            "A negative distance leftover means the flat is closer to the metro than its size suggests. "
            "A negative rent leftover means it is cheaper than its size suggests. "
            "These leftovers no longer carry any area. That is the whole point of making them. Whatever relationship remains between them cannot be area in disguise."
        ) as t:
            self.play(Create(ax1), FadeIn(cap1), run_time=0.7)
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in pts1], lag_ratio=0.06), run_time=0.8)
            t.wait_until("Regress distance on area")
            self.play(Create(l1), run_time=0.8)
            self.play(FadeIn(s1), run_time=0.8)
            t.wait_until("Do the same for rent")
            self.play(Create(ax2), FadeIn(cap2), run_time=0.7)
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in pts2], lag_ratio=0.06), Create(l2), run_time=1.0)
            self.play(FadeIn(s2), run_time=0.8)

    def partial_slope(self):
        self.slide("partial-slope", "The slope of the leftovers",
                   book_section="s-what-holding-the-others-fixed-means-exactly")
        ax = kit.axes([-2, 2, 1], [-4, 4, 2], width=5.8, height=3.9, x_numbers=None, y_numbers=[-4, -2, 2, 4],
                      x_label=r"\text{distance leftover}", y_label=r"\text{rent leftover}")
        f = kit.formula(rf"\hat\beta_2 = \frac{{\tilde{{\mathbf x}}_2^\top\tilde{{\mathbf y}}}}"
                        rf"{{\tilde{{\mathbf x}}_2^\top\tilde{{\mathbf x}}_2}} = -{abs(LEFT_SLOPE):.2f}",
                        size=th.SIZE_MATH_SMALL - 2)
        se = kit.formula(rf"\operatorname{{SE}} = \frac{{\hat\sigma}}{{\lVert\tilde{{\mathbf x}}_2\rVert}} "
                         rf"= \frac{{{np.sqrt(S2F):.3f}}}{{\sqrt{{{DT_SS:.2f}}}}} = {LEFT_SE:.3f}",
                         size=th.SIZE_MATH_SMALL - 2)
        side = VGroup(f, se).arrange(DOWN, buff=0.6, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.7)
        self.place(group)
        pts = kit.scatter(ax, DT, YT, color=self.color, radius=0.09, opacity=1)
        line = lineplot(ax, lambda v: LEFT_SLOPE * v, [-1.7, 1.7], th.BAD)
        with self.narrate(
            "Plot the rent leftovers against the distance leftovers. "
            "The points fall along a downward line. "
            f"Fit a line through them, and its slope is minus {abs(LEFT_SLOPE):.2f}. "
            "That is exactly the distance weight from the multiple regression, to every digit. "
            "The leftovers give the standard error too. "
            f"Their squared lengths sum to {DT_SS:.1f}, and dividing the residual spread by the square root of "
            f"that gives {LEFT_SE:.3f}. "
            "So a coefficient in a multiple regression is a simple slope, taken on whatever the other inputs "
            "leave unexplained."
        ) as t:
            self.play(Create(ax), run_time=0.7)
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in pts], lag_ratio=0.08), run_time=1.0)
            t.wait_until("Fit a line through")
            self.play(Create(line), Write(f), run_time=1.4)
            t.wait_until("The leftovers give")
            self.play(Write(se), run_time=1.4)

    def fwl_proof(self):
        self.slide("fwl-proof", "Why the leftover slope works",
                   book_section="s-what-holding-the-others-fixed-means-exactly")
        d = kit.Derivation(
            [
                r"\mathbf y &= X_1\hat{\boldsymbol\beta}_1 + \mathbf x_2\hat\beta_2 + \mathbf e",
                r"M_1\mathbf y &= M_1X_1\hat{\boldsymbol\beta}_1 + M_1\mathbf x_2\hat\beta_2 + M_1\mathbf e",
                r"\tilde{\mathbf y} &= \tilde{\mathbf x}_2\hat\beta_2 + \mathbf e",
                r"\tilde{\mathbf x}_2^\top\tilde{\mathbf y} &= \tilde{\mathbf x}_2^\top\tilde{\mathbf x}_2\,"
                r"\hat\beta_2",
            ],
            size=th.SIZE_MATH_SMALL - 2,
        )
        note = kit.prose(r"$M_1 = I - X_1(X_1^\top X_1)^{-1}X_1^\top$ removes whatever $X_1$ can explain. "
                         r"So $M_1X_1 = 0$, and $M_1\mathbf e = \mathbf e$.", size=th.SIZE_SMALL, width=10.5,
                         color=th.INK_3)
        col = VGroup(d, note).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col)
        fwl_text = (
            "Here is the short proof. "
            "Write the fit with two parts: the other inputs, called X one, and the input of interest, x two. "
            "Multiply every term by the matrix that removes whatever X one can explain. "
            "That wipes out the X one term, because nothing is left in it to explain. "
            "The residuals e are untouched, since they were already orthogonal to X one. "
            "What remains says the rent leftover equals the distance leftover times beta two, plus e. "
            "Multiply by the distance leftover, transposed. "
            "The residuals drop out, because they are orthogonal to x two as well. "
            "So beta two is the slope of the leftovers. "
            "This is the Frisch-Waugh-Lovell theorem."
        )
        with self.narrate(fwl_text) as t:
            t.wait_until("Write the fit")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("Multiply every term")
            self.play(d.show(1), run_time=1.2)
            t.wait_until("That wipes out")
            self.play(FadeIn(note), run_time=0.8)
            t.wait_until("What remains says")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("Multiply by the distance")
            self.play(d.show(3), run_time=1.0)

    def comparison(self):
        self.slide("comparison", "A coefficient is a comparison, not an experiment",
                   book_section="s-what-holding-the-others-fixed-means-exactly")
        rows = kit.bullets(
            [
                r"It compares flats that look alike on every \textbf{other input in the model}.",
                r"Change the list of inputs and it can change, even flip.",
                r"It is only as honest as what you adjusted for, and what you left out.",
                r"It describes association. Whether a move would change rent is a causal question.",
            ],
            size=th.SIZE_BODY,
            width=11.5,
            marker_color=self.color,
            buff=0.4,
        )
        self.place(rows)
        with self.narrate(
            "So what does a weight mean? "
            "It is a comparison made inside your data, between flats that look alike on every other input in the "
            "model. "
            "Nobody held anything fixed. "
            "Three consequences follow. "
            "Change the list of inputs and the weight can change, even flip, as it did here. "
            "A weight is only as honest as the inputs you adjusted for, and those you left out. "
            "And a weight describes association. "
            "Whether moving a flat closer to the metro would change its rent is a causal question, and the "
            "model alone cannot answer it. Keep that distinction in mind whenever you read a table of coefficients. The table tells you what the data say about comparisons, and nothing about what would happen if you intervened."
        ) as t:
            t.wait_until("It is a comparison")
            self.play(FadeIn(rows[0], shift=RIGHT * 0.15), run_time=0.7)
            t.wait_until("Change the list")
            self.play(FadeIn(rows[1], shift=RIGHT * 0.15), run_time=0.7)
            t.wait_until("A weight is only")
            self.play(FadeIn(rows[2], shift=RIGHT * 0.15), run_time=0.7)
            t.wait_until("And a weight describes")
            self.play(FadeIn(rows[3], shift=RIGHT * 0.15), run_time=0.7)

    # Correlated inputs -------------------------------------------------------------

    def variance_formula(self):
        self.slide("variance-formula", "What a correlated input costs",
                   book_section="s-what-holding-the-others-fixed-means-exactly")
        d = kit.Derivation(
            [
                r"\operatorname{Var}(\hat\beta_2) &= \frac{\sigma^2}{\lVert\tilde{\mathbf x}_2\rVert^2}",
                r"\lVert\tilde{\mathbf x}_2\rVert^2 &= S_{22}\,(1 - R_2^2)",
                r"\operatorname{Var}(\hat\beta_2) &= \frac{\sigma^2}{S_{22}}\cdot\frac{1}{1 - R_2^2}",
            ],
            size=th.SIZE_MATH_SMALL - 2,
        )
        card = kit.callout(
            "result",
            rf"For the flats, $R^2$ between area and distance is ${R2_AD:.3f}$. The factor is ${VIF_F:.2f}$, and "
            rf"standard errors are ${np.sqrt(VIF_F):.2f}$ times larger.",
            "advanced", title="Variance inflation factor", width=10.0, size=th.SIZE_SMALL,
        )
        col = VGroup(d, card).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "The same leftovers give the variance. "
            "The coefficient is a weighted sum of the responses, with weights proportional to the distance "
            "leftover. "
            "So its variance is sigma squared over the squared length of that leftover. "
            "That squared length is the residual sum of squares from regressing distance on the other inputs. "
            "It equals the spread of distance on its own, times one minus R squared of that regression. "
            "Put together, the variance is the one-input variance, times one over one minus R squared. "
            "That second factor is the variance inflation factor. "
            f"For the flats, R² between area and distance is {R2_AD:.3f}, so the factor is {VIF_F:.2f}. "
            f"Standard errors are {np.sqrt(VIF_F):.2f} times larger than uncorrelated inputs would give."
        ) as t:
            t.wait_until("The same leftovers")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("That squared length")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("Put together")
            self.play(d.show(2), run_time=1.2)
            t.wait_until("That second factor")
            self.play(Indicate(d.lines[2], color=th.ORANGE, scale_factor=1.02), run_time=0.8)
            t.wait_until("For the flats")
            self.play(FadeIn(card, shift=UP * 0.1), run_time=0.9)

    def vif_curve(self):
        self.slide("vif-curve", "The price climbs steeply", book_section="s-what-holding-the-others-fixed-means-exactly")
        ax = kit.axes([0, 1.0, 0.2], [0, 60, 10], width=7.0, height=3.9, x_numbers=[0, 0.2, 0.4, 0.6, 0.8, 1.0],
                      decimals=1, y_numbers=[0, 20, 40, 60], x_label=r"\text{correlation } \rho",
                      y_label=r"\text{variance inflation}")
        side = VGroup(
            *[kit.prose(rf"$\rho = {r}$: factor ${1 / (1 - r**2):.1f}$, standard error $\times{np.sqrt(1 / (1 - r**2)):.1f}$",
                        size=th.SIZE_SMALL, width=5.0) for r in (0.0, 0.9, 0.99)]
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        curve = lineplot(ax, lambda r: min(1 / (1 - r**2), 60), [0, 0.9916], self.color)
        dots = VGroup(*[Dot(ax.c2p(r, min(1 / (1 - r**2), 60)), radius=0.09, color=th.ORANGE) for r in (0.0, 0.9, 0.99)])
        with self.narrate(
            "Plot the factor against the correlation between two inputs. "
            "At zero correlation it is 1, so correlation costs nothing. "
            f"At 0.9 it is {1 / (1 - 0.81):.1f}. "
            f"The standard error is the square root of that, about {np.sqrt(1 / (1 - 0.81)):.1f} times larger. "
            f"At 0.99 the factor is {1 / (1 - 0.99**2):.0f}, and the standard error is "
            f"{np.sqrt(1 / (1 - 0.99**2)):.1f} times larger. "
            "The curve is gentle for a while and then turns sharply upward. "
            "A correlation of 0.7 is a nuisance. A correlation of 0.99 is a disaster. "
            "With more than two inputs, the R² of each input on all the others plays the same role. "
            "Statistical packages report this factor for every input, so you can check it in seconds. "
            "A common warning level is a factor above 10. "
            f"A factor of 10 means an R² of 0.9, which for two inputs is a correlation of {VIF10_RHO:.3f}."
        ) as t:
            self.play(Create(ax), run_time=0.7)
            self.play(Create(curve), run_time=1.4)
            t.wait_until("At zero correlation")
            self.play(FadeIn(dots[0], scale=0.5), FadeIn(side[0]), run_time=0.6)
            t.wait_until("At 0.9 it is")
            self.play(FadeIn(dots[1], scale=0.5), FadeIn(side[1]), run_time=0.6)
            t.wait_until("At 0.99")
            self.play(FadeIn(dots[2], scale=0.5), FadeIn(side[2]), run_time=0.6)

    def two_clouds(self):
        self.slide("two-clouds", "Two designs: spread out, and strung out",
                   book_section="s-what-holding-the-others-fixed-means-exactly")

        def panel(rho, seed, cap, color):
            x1, x2 = cloud_sample(rho, seed)
            ax = kit.axes([-3, 3, 1], [-3, 3, 1], width=3.9, height=3.9, x_label=r"x_1", y_label=r"x_2")
            c = kit.label(cap, size=th.SIZE_LABEL, color=color, weight=SEMIBOLD)
            return VGroup(ax, c).arrange(DOWN, buff=0.3), ax, x1, x2

        pa, axa, xa1, xa2 = panel(0.0, 2310, "unrelated: correlation 0", self.color)
        pb, axb, xb1, xb2 = panel(0.99, 2311, "correlation 0.99", th.BAD)
        row = VGroup(pa, pb).arrange(RIGHT, buff=1.2)
        self.place(row)
        da = kit.scatter(axa, xa1, xa2, color=self.color, radius=0.06, opacity=0.85)
        db = kit.scatter(axb, xb1, xb2, color=th.BAD, radius=0.06, opacity=0.85)
        with self.narrate(
            "Here is what those correlations look like in the inputs. "
            "Both clouds hold 40 points. "
            "On the left the two inputs are unrelated, so the points fill the square. "
            "On the right the correlation is 0.99, and the points hug a line. "
            "Picture the fit as a plane that must tilt over these points. "
            "In the left cloud, the points pin the plane down in every direction. "
            "In the right cloud, they pin it along the line, but give almost no grip to tilt it across the line. "
            "Many different planes fit nearly as well."
        ) as t:
            self.play(Create(axa), FadeIn(pa[1]), run_time=0.6)
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in da], lag_ratio=0.02), run_time=1.0)
            t.wait_until("On the right")
            self.play(Create(axb), FadeIn(pb[1]), run_time=0.6)
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in db], lag_ratio=0.02), run_time=1.0)

    def estimate_cloud(self):
        self.slide("estimate-cloud", "Estimates that trade off against each other",
                   book_section="s-what-holding-the-others-fixed-means-exactly")
        ax = kit.axes([-2, 4, 1], [-2, 4, 1], width=4.8, height=4.4, x_numbers=[-2, 0, 2, 4], y_numbers=[-2, 0, 2, 4],
                      x_label=r"\hat\beta_1", y_label=r"\hat\beta_2")
        c0, c9 = COL[0.0], COL[0.99]
        cards = VGroup(
            VGroup(tag("unrelated inputs", self.color),
                   kit.prose(rf"sd of $\hat\beta_1$: ${c0['sd1']:.2f}$", size=th.SIZE_SMALL, width=5.0)).arrange(
                DOWN, buff=0.12, aligned_edge=LEFT),
            VGroup(tag("correlation 0.99", th.BAD),
                   kit.prose(rf"sd of $\hat\beta_1$: ${c9['sd1']:.2f}$", size=th.SIZE_SMALL, width=5.0),
                   kit.prose(rf"sd of $\hat\beta_1+\hat\beta_2$: ${c9['sdsum']:.2f}$", size=th.SIZE_SMALL,
                             width=5.0)).arrange(DOWN, buff=0.12, aligned_edge=LEFT),
        ).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        group = VGroup(ax, cards).arrange(RIGHT, buff=0.7)
        self.place(group)
        d0 = kit.scatter(ax, c0["pairs"][:, 0], c0["pairs"][:, 1], color=self.color, radius=0.035, opacity=0.7)
        d9 = kit.scatter(ax, c9["pairs"][:, 0], c9["pairs"][:, 1], color=th.BAD, radius=0.035, opacity=0.7)
        truth = Dot(ax.c2p(1, 1), radius=0.08, color=th.INK)
        ridge = DashedLine(ax.c2p(-1.9, 3.9), ax.c2p(3.9, -1.9), color=th.INK_4, stroke_width=th.STROKE_HAIRLINE)
        with self.narrate(
            "To see the damage, simulate. "
            "The true weights are both 1, the noise has standard deviation 1, and each dot is the pair of "
            "estimates from one fresh sample of 40. "
            "With unrelated inputs, the dots form a tight ball. "
            f"The standard deviation of the first estimate is {c0['sd1']:.2f}. "
            "With correlation 0.99, the dots smear along a diagonal. "
            f"The standard deviation of the first estimate is {c9['sd1']:.2f}, seven times larger. "
            "The two estimates trade off: when one is too high, the other is too low. "
            f"Their sum, however, stays steady, with a standard deviation of only {c9['sdsum']:.2f}."
        ) as t:
            self.play(Create(ax), FadeIn(truth), run_time=0.7)
            t.wait_until("With unrelated inputs")
            self.play(FadeIn(d0), FadeIn(cards[0]), run_time=1.0)
            t.wait_until("With correlation 0.99")
            self.play(FadeIn(d9), FadeIn(cards[1][:2]), run_time=1.2)
            t.wait_until("The two estimates trade")
            self.play(Create(ridge), run_time=0.8)
            t.wait_until("Their sum, however")
            self.play(FadeIn(cards[1][2]), run_time=0.7)

    def t_versus_f(self):
        self.slide("t-versus-f", "Each t test fails; the F test does not",
                   book_section="s-testing-individual-coefficients-and-groups-of-them")
        rows = []
        for r in RHOS:
            c = COL[r]
            rows.append([f"${r:g}$", f"${c['sd1']:.2f}$", f"${pct1(c['both'])}\\%$", f"${pct(c['f'])}\\%$"])
        tab = kit.table(rows, header=["correlation", r"sd of $\hat\beta_1$", "both $t$ tests reject", "$F$ test rejects"],
                        align=["c", "r", "r", "r"], size=th.SIZE_SMALL)
        foot = kit.prose(r"Both inputs matter in every sample: the true weights are 1 and 1. 5000 samples each, $n=40$.",
                         size=th.SIZE_LABEL, color=th.INK_3, width=10.5)
        col = VGroup(tab, foot).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col)
        fpct = [pct(COL[r]["f"]) for r in RHOS]
        with self.narrate(
            "Here is what that does to testing. "
            "In the same simulation, both inputs matter, because both true weights are 1. "
            f"With unrelated inputs, both t tests reject in {pct1(COL[0.0]['both'])} percent of samples. "
            f"At correlation 0.9, they both reject in only {pct1(COL[0.9]['both'])} percent. "
            f"At 0.99, they both reject in {pct1(COL[0.99]['both'])} percent of samples, about one in 200. "
            f"Yet the overall F test, which asks whether the two weights are zero together, rejects in {fpct[2]} "
            "percent of samples, whatever the correlation. "
            "The data say that the inputs matter jointly. "
            "They cannot say which one deserves the credit."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.8)
            t.wait_until("With unrelated inputs")
            self.play(FadeIn(VGroup(*tab.cells[1])), run_time=0.7)
            t.wait_until("At correlation 0.9")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.7)
            t.wait_until("At 0.99")
            self.play(FadeIn(VGroup(*tab.cells[3])), run_time=0.7)
            t.wait_until("Yet the overall")
            self.play(FadeIn(kit.mark(VGroup(*[tab.cells[r][3] for r in (1, 2, 3)]))), FadeIn(foot), run_time=0.8)

    def living_with(self):
        self.slide("living-with", "Living with correlated inputs", book_section="s-assumptions-and-when-they-fail")
        rows = kit.bullets(
            [
                r"Do not drop an input because its $t$ is small. Test the pair together with $F$.",
                r"Report what the data can pin down, such as the sum $\hat\beta_1 + \hat\beta_2$.",
                r"Predictions inside the cloud stay precise. Predictions off the line do not.",
                r"More of the same data helps slowly; data that break the correlation help far more.",
            ],
            size=th.SIZE_BODY,
            width=11.5,
            marker_color=self.color,
            buff=0.4,
        )
        self.place(rows)
        with self.narrate(
            "So what do you do with correlated inputs? "
            "Do not drop an input only because its t statistic is small. "
            "Test the pair together with an F statistic, which stays powerful. "
            "Report the combination the data can pin down, such as the sum of the two weights. "
            "Predictions for points inside the cloud stay precise, because the plane is well pinned there. "
            "Predictions off the line are not. "
            "And more data of the same pattern helps only slowly. "
            "The variance shrinks in proportion to the sample size, but the inflation factor stays. "
            "Flats that break the pattern, such as large flats near the metro, help far more."
        ) as t:
            t.wait_until("Do not drop")
            self.play(FadeIn(rows[0], shift=RIGHT * 0.15), run_time=0.7)
            t.wait_until("Report the combination")
            self.play(FadeIn(rows[1], shift=RIGHT * 0.15), run_time=0.7)
            t.wait_until("Predictions for points")
            self.play(FadeIn(rows[2], shift=RIGHT * 0.15), run_time=0.7)
            t.wait_until("And more data of the same")
            self.play(FadeIn(rows[3], shift=RIGHT * 0.15), run_time=0.7)

    # Leverage and influence ------------------------------------------------------

    def line_five(self):
        self.slide("line-five", "Five points on a line", book_section="s-diagnostics")
        ax = kit.axes([0, 16, 2], [0, 32, 8], width=7.6, height=3.9, x_numbers=[0, 5, 10, 15], y_numbers=[0, 10, 20, 30],
                      x_label="x", y_label="y")
        side = VGroup(
            kit.prose(rf"slope $= {B5[1]:.2f}$", size=th.SIZE_BODY, width=4.0),
            kit.prose(rf"residuals between ${E5.min():.1f}$ and ${E5.max():.1f}$", size=th.SIZE_SMALL, width=4.0,
                      color=th.INK_3),
        ).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.7)
        self.place(group)
        pts = kit.scatter(ax, XI, YI, color=self.color, radius=0.1, opacity=1)
        line = lineplot(ax, lambda v: B5[0] + B5[1] * v, [0.3, 15.5], th.ORANGE)
        with self.narrate(
            "Take five points close to the line y equals 2 x. "
            f"The fitted slope is {B5[1]:.2f}, and every residual is small, between minus {abs(E5.min()):.1f} "
            f"and plus {E5.max():.1f}. "
            "Nothing here is surprising. "
            "Look at where the points sit: x runs from 1 to 5, bunched at the left. "
            "Hold that thought, because the next slide adds one more point."
        ) as t:
            self.play(Create(ax), run_time=0.7)
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in pts], lag_ratio=0.15), run_time=1.0)
            t.wait_until("The fitted slope")
            self.play(Create(line), FadeIn(side), run_time=1.2)

    def sixth_point(self):
        self.slide("sixth-point", "One more point, far to the right", book_section="s-diagnostics")
        ax = kit.axes([0, 16, 2], [0, 32, 8], width=7.6, height=3.9, x_numbers=[0, 5, 10, 15], y_numbers=[0, 10, 20, 30],
                      x_label="x", y_label="y")
        side = VGroup(
            kit.prose(rf"slope: ${B5[1]:.2f}\ \to\ {B6[1]:.2f}$", size=th.SIZE_BODY, width=4.4),
            kit.prose(rf"the line predicted about ${B5[0] + B5[1] * 15:.0f}$ at $x=15$; the point is at $12$",
                      size=th.SIZE_SMALL, width=4.4, color=th.INK_3),
        ).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.7)
        self.place(group)
        pts = kit.scatter(ax, XI, YI, color=self.color, radius=0.1, opacity=1)
        old = DashedLine(ax.c2p(0.3, B5[0] + B5[1] * 0.3), ax.c2p(15.5, B5[0] + B5[1] * 15.5), color=th.INK_4,
                         stroke_width=th.STROKE_HAIRLINE + 0.5)
        new_pt = Dot(ax.c2p(15, 12), radius=0.12, color=th.BAD)
        new_line = lineplot(ax, lambda v: B6[0] + B6[1] * v, [0.3, 15.5], th.ORANGE)
        with self.narrate(
            "Here are the same five points, with the old line dashed. "
            "Add one more observation at x equal to 15. "
            f"The old line predicted about {B5[0] + B5[1] * 15:.0f} there, and the extra point sits at 12. "
            f"The refitted slope falls from {B5[1]:.2f} to {B6[1]:.2f}. "
            "The line swings down to meet the lone point, and the first five no longer sit close to it. "
            "One observation out of six has rewritten the fit. "
            "Why does a single point have that much say?"
        ) as t:
            self.play(Create(ax), FadeIn(pts), Create(old), run_time=0.8)
            t.wait_until("Add one more")
            self.play(FadeIn(new_pt, scale=0.4), run_time=0.8)
            t.wait_until("The refitted slope")
            self.play(Create(new_line), FadeIn(side), run_time=1.4)

    def leverage(self):
        self.slide("leverage", "Leverage: pull that comes from the inputs", book_section="s-diagnostics")
        f = kit.formula(r"h_i = \frac{1}{n} + \frac{(x_i-\bar x)^2}{S_{xx}}", size=th.SIZE_MATH_SMALL)
        ax = kit.axes([0.4, 6.6, 1], [0, 1.0, 0.25], width=5.6, height=3.4, y_numbers=[0, 0.5, 1.0], decimals=1,
                      y_label=r"h_i")
        thr = 2 * 2 / 6
        group = VGroup(f, ax).arrange(RIGHT, buff=0.9)
        self.place(group)
        bars = bar_set(ax, H6, [self.color] * 5 + [th.BAD])
        names = under_labels(ax, ["1", "2", "3", "4", "5", "6"])
        rule = DashedLine(ax.c2p(0.4, thr), ax.c2p(6.6, thr), color=th.ORANGE, stroke_width=th.STROKE_HAIRLINE + 0.5)
        rtag = kit.math_label(r"2p/n", color=th.ORANGE, size=th.SIZE_LABEL).next_to(ax.c2p(6.6, thr), RIGHT, buff=0.1)
        with self.narrate(
            "The answer is leverage. "
            "It depends only on the inputs, never on the response. "
            "For one input, it is one over n, plus the squared distance of x from its mean, over S x x, the spread of x. "
            f"The first five points have leverage between {H6[:5].min():.2f} and {H6[:5].max():.2f}. "
            f"The sixth has {H6[5]:.2f}. "
            f"Leverages always add up to p, the number of columns, which is 2 here, so the average is one third. "
            f"A common rule flags anything above twice the average, {thr:.2f}. "
            f"A leverage of {H6[5]:.2f} means the fitted value at that point moves almost one for one with its own "
            "response. "
            "The line has little choice but to pass close to it. Leverage is a property of where the inputs sit. A point can have high leverage and still agree with the line, in which case it does no harm. The danger is high leverage together with a surprising response."
        ) as t:
            self.play(Write(f), run_time=1.4)
            t.wait_until("The first five")
            self.play(Create(ax), FadeIn(names), LaggedStart(*[FadeIn(b, shift=UP * 0.1) for b in bars[:5]],
                                                              lag_ratio=0.15), run_time=1.4)
            t.wait_until("The sixth has")
            self.play(FadeIn(bars[5], shift=UP * 0.1), run_time=0.8)
            t.wait_until("A common rule")
            self.play(Create(rule), FadeIn(rtag), run_time=0.8)

    def hidden_residual(self):
        self.slide("hidden-residual", "The residual hides the point", book_section="s-diagnostics")
        ax = kit.axes([0.4, 6.6, 1], [-4, 4, 2], width=7.0, height=3.9, y_numbers=[-4, -2, 2, 4], y_label=r"e_i")
        side = VGroup(
            kit.prose(rf"$e_6 = {E6[5]:.2f}$".replace("= -", "= -"), size=th.SIZE_BODY, width=4.2, color=th.BAD),
            kit.prose("smaller than four of the other five", size=th.SIZE_SMALL, width=4.2, color=th.INK_3),
        ).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.7)
        self.place(group)
        bars = bar_set(ax, E6, [self.color] * 5 + [th.BAD])
        names = under_labels(ax, ["1", "2", "3", "4", "5", "6"], y=-4)
        with self.narrate(
            "You might hope the residual plot would warn you. "
            "It does not. "
            f"The sixth point's residual is minus {abs(E6[5]):.2f}. "
            f"That is smaller than four of the other five, whose residuals run from minus "
            f"{abs(E6.min()):.1f} to plus {E6.max():.1f}. "
            "The line bent towards the point, and so hid its error. "
            "This is why a high-leverage point can look ordinary in a residual plot. "
            "Leverage says the point could be influential. "
            "The residual says how far it sits from the fit. "
            "Neither alone says what the point did."
        ) as t:
            self.play(Create(ax), FadeIn(names), run_time=0.7)
            self.play(LaggedStart(*[FadeIn(b, shift=UP * 0.05) for b in bars[:5]], lag_ratio=0.15), run_time=1.2)
            t.wait_until("The sixth point's residual")
            self.play(FadeIn(bars[5], shift=UP * 0.05), FadeIn(side), run_time=0.9)

    def cooks(self):
        self.slide("cooks-distance", "Cook's distance puts the two together", book_section="s-diagnostics")
        f = kit.formula(r"D_i = \frac{e_i^2}{p\,\hat\sigma^2}\cdot\frac{h_i}{(1-h_i)^2}", size=th.SIZE_MATH_SMALL)
        ax = kit.axes([0.4, 6.6, 1], [0, 30, 10], width=5.4, height=3.4, y_numbers=[0, 10, 20, 30], y_label=r"D_i")
        group = VGroup(f, ax).arrange(RIGHT, buff=0.8)
        self.place(group)
        bars = bar_set(ax, D6, [self.color] * 5 + [th.BAD])
        names = under_labels(ax, ["1", "2", "3", "4", "5", "6"])
        vtag = kit.math_label(rf"{D6[5]:.1f}", color=th.BAD, size=th.SIZE_LABEL).next_to(bars[5], UP, buff=0.1)
        with self.narrate(
            "Cook's distance multiplies the two ingredients. "
            "The first factor is the squared residual, in units of the variance. "
            "The second grows with leverage, and explodes as leverage approaches 1. "
            f"For the first five points, Cook's distance is at most {D6[:5].max():.2f}. "
            f"For the sixth point, it is {D6[5]:.0f}. "
            "A value above 1 deserves a look. "
            "Cook's distance measures how far all the fitted values move when that one point is deleted. "
            "It finds the point whose own residual tried to hide. A related quantity, the studentised residual, divides each residual by its estimated standard deviation, sigma hat times the square root of one minus the leverage. "
            f"The sixth point scores minus {abs(STUD6[5]):.2f}, the largest of the six in size, but a far weaker alarm than a Cook's distance of {D6[5]:.0f}."
        ) as t:
            self.play(Write(f), run_time=1.6)
            t.wait_until("For the first five")
            self.play(Create(ax), FadeIn(names), LaggedStart(*[FadeIn(b, shift=UP * 0.05) for b in bars[:5]],
                                                              lag_ratio=0.15), run_time=1.2)
            t.wait_until("For the sixth point")
            self.play(FadeIn(bars[5], shift=UP * 0.1), FadeIn(vtag), run_time=1.0)

    def influential_actions(self):
        self.slide("influential-actions", "What to do with an influential point", book_section="s-diagnostics")
        pills = VGroup(
            VGroup(kit.label("slope with the point", size=th.SIZE_LABEL, color=th.INK_3),
                   kit.formula(rf"{B6[1]:.2f}", size=th.SIZE_MATH, color=th.BAD)).arrange(DOWN, buff=0.15),
            VGroup(kit.label("slope without it", size=th.SIZE_LABEL, color=th.INK_3),
                   kit.formula(rf"{B5[1]:.2f}", size=th.SIZE_MATH, color=th.GOOD)).arrange(DOWN, buff=0.15),
        ).arrange(RIGHT, buff=1.2)
        steps = kit.bullets(
            [
                r"Check the point: a typing error, a different kind of unit, or a real observation?",
                r"Report the fit with it and without it, and say how they differ.",
                r"If it is real, consider a method that limits the pull of any one point.",
                r"If you can still design the study, spread the inputs.",
            ],
            size=th.SIZE_SMALL,
            width=11.5,
            marker_color=self.color,
            buff=0.3,
        )
        col = VGroup(pills, steps).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "Cook's distance asks one question: how far do the results move if this point goes? "
            f"Here the slope moves from {B6[1]:.2f} back to {B5[1]:.2f}. "
            "So what do you do? "
            "First, check the point. Is it a typing error, a unit of a different kind, or a real observation? "
            "Second, report the fit with it and without it, and say how they differ. "
            "Third, if the point is real, and the line should not hinge on it, consider a method that limits the "
            "pull of any one point. "
            "Fourth, if you can still design the study, spread the inputs, so that no point has such a lopsided "
            "say."
        ) as t:
            self.play(FadeIn(pills[0], shift=UP * 0.1), FadeIn(pills[1], shift=UP * 0.1), run_time=1.0)
            t.wait_until("First, check")
            self.play(FadeIn(steps[0], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("Second, report")
            self.play(FadeIn(steps[1], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("Third, if")
            self.play(FadeIn(steps[2], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("Fourth, if")
            self.play(FadeIn(steps[3], shift=RIGHT * 0.15), run_time=0.6)

    # R squared -----------------------------------------------------------------

    def r2_correlation(self):
        self.slide("r2-correlation", "R² is a squared correlation", book_section="s-why-the-variance-estimate-is-"
                   "unbiased-and-what-the-mean-squares-estimate")
        fitted = XF @ BF
        ax = kit.axes([10, 21, 2], [10, 21, 2], width=4.4, height=4.4, x_numbers=[12, 16, 20], y_numbers=[12, 16, 20],
                      x_label=r"\text{fitted}", y_label=r"\text{actual}")
        f = VGroup(
            kit.formula(rf"r = {CORR_YYHAT:.3f}", size=th.SIZE_MATH_SMALL),
            kit.formula(rf"r^2 = {CORR_YYHAT**2:.3f} = R^2", size=th.SIZE_MATH_SMALL),
            kit.formula(r"R^2 = 1 - \frac{\operatorname{RSS}}{\operatorname{SST}}", size=th.SIZE_MATH_SMALL),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(ax, f).arrange(RIGHT, buff=0.8)
        self.place(group)
        diag = DashedLine(ax.c2p(10, 10), ax.c2p(21, 21), color=th.INK_4, stroke_width=th.STROKE_HAIRLINE)
        pts = kit.scatter(ax, fitted, RENT, color=self.color, radius=0.09, opacity=1)
        with self.narrate(
            "Return to the flats. "
            "Plot the actual rents against the fitted rents. "
            "The points hug the 45 degree line. "
            f"Their correlation is {CORR_YYHAT:.3f}. "
            f"Square it, and you get {CORR_YYHAT**2:.3f}, which is the R² of the fit. "
            "That is what R² is: the squared correlation between the response and its fitted values. "
            "With an intercept in the model, it also equals one minus the residual sum of squares over the total sum of "
            "squares, because the residuals are orthogonal to the fitted values. "
            "It is a measure of fit, and nothing more. It does not say the model is right, that the weights are precise, or that predictions will hold up elsewhere. A high R² can sit beside a badly misspecified model, and a low one beside a perfectly good model with noisy data."
        ) as t:
            self.play(Create(ax), Create(diag), run_time=0.7)
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in pts], lag_ratio=0.1), run_time=1.0)
            t.wait_until("Their correlation")
            self.play(Write(f[0]), run_time=0.8)
            t.wait_until("Square it")
            self.play(Write(f[1]), run_time=1.0)
            t.wait_until("With an intercept")
            self.play(Write(f[2]), run_time=1.0)

    def r2_never_falls(self):
        self.slide("r2-never-falls", "R² can only go up when you add a column",
                   book_section="s-why-the-variance-estimate-is-unbiased-and-what-the-mean-squares-estimate")
        big = RoundedRectangle(width=7.6, height=3.6, corner_radius=0.2, fill_color=th.tint(self.color, 0.06),
                               fill_opacity=1, stroke_color=self.color, stroke_width=2.5)
        small = RoundedRectangle(width=4.6, height=1.7, corner_radius=0.15, fill_color=th.tint(th.ORANGE, 0.12),
                                 fill_opacity=1, stroke_color=th.ORANGE, stroke_width=2.5)
        small.move_to(big.get_center() + DOWN * 0.35)
        bt = kit.label("every choice of weights, added column included", size=th.SIZE_LABEL, color=self.color,
                       weight=SEMIBOLD).move_to(big.get_top() + DOWN * 0.45)
        st = kit.label("added weight fixed at 0:", size=th.SIZE_LABEL, color=th.ORANGE, weight=SEMIBOLD)
        st2 = kit.label("the old model", size=th.SIZE_LABEL, color=th.ORANGE, weight=SEMIBOLD)
        VGroup(st, st2).arrange(DOWN, buff=0.1).move_to(small)
        diagram = VGroup(big, small, bt, st, st2)
        f = kit.formula(r"\operatorname{RSS}_{\text{bigger}} \le \operatorname{RSS}_{\text{smaller}}",
                        size=th.SIZE_MATH_SMALL)
        col = VGroup(diagram, f).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "There is a catch. "
            "Add any input to the model, even a column of random numbers, and R² cannot go down. "
            "The reason is short. "
            "The old fit is still available inside the bigger model: give the added input a weight of zero. "
            "Least squares searches over all weights, that one included. "
            "So the minimum over the bigger set can only be as small, or smaller. "
            "In practice R² rises a little, because a random column always correlates a little with the noise. "
            "R² rewards every column you add. "
            "It cannot tell a useful column from a useless one."
        ) as t:
            self.play(FadeIn(big), FadeIn(bt), run_time=0.8)
            t.wait_until("The old fit is")
            self.play(FadeIn(small), FadeIn(st), FadeIn(st2), run_time=1.0)
            t.wait_until("So the minimum")
            self.play(Write(f), run_time=1.2)

    def noise_columns(self):
        self.slide("noise-columns", "Pure noise raises R²", book_section="s-why-the-variance-estimate-is-unbiased-"
                   "and-what-the-mean-squares-estimate")
        ax = kit.axes([0, 20, 5], [0, 1.0, 0.25], width=7.2, height=3.9, x_numbers=[0, 5, 10, 15, 20], y_numbers=[0, 0.5, 1.0],
                      decimals=1, x_label=r"\text{noise columns added}", y_label=r"\text{value}")
        side = VGroup(
            kit.legend([(r"R^2", self.color), (r"\text{adjusted } R^2", th.ORANGE)]),
            kit.prose(rf"With 20 noise columns: $R^2 = {R2_MEAN[-1]:.2f}$, adjusted ${ADJ_MEAN[-1]:.2f}$.",
                      size=th.SIZE_SMALL, width=4.4),
            kit.prose(r"$n = 30$; one real input, population $R^2 = 0.2$.", size=th.SIZE_LABEL, color=th.INK_3,
                      width=4.4),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        xs = np.array(KS, dtype=float)
        c1 = ax.plot_line_graph(xs, R2_MEAN, line_color=self.color, add_vertex_dots=False, stroke_width=4)
        c2 = ax.plot_line_graph(xs, ADJ_MEAN, line_color=th.ORANGE, add_vertex_dots=False, stroke_width=4)
        l1, l2 = c1["line_graph"], c2["line_graph"]
        with self.narrate(
            "Test it. "
            "Thirty observations, one real input that explains a fifth of the variance, and then columns of "
            "pure noise added one at a time. "
            "The average R² climbs steadily. "
            f"With 20 noise columns, it reaches {R2_MEAN[-1]:.2f}, and the model looks as if it explains most of "
            "the variation. "
            "It explains none of the added part. "
            "The adjusted version tells a different story. "
            f"It stays between {ADJ_MEAN.min():.2f} and {ADJ_MEAN.max():.2f} however many noise columns you add. "
            "That is a little under the true fifth, because adjusted R² is only approximately unbiased, but it does not drift. "
            "Where does that adjustment come from? The answer starts with how the variance is estimated. It is worth a minute, because the same fact sits behind every F test and every standard error in this chapter."
        ) as t:
            self.play(Create(ax), FadeIn(side[0]), run_time=0.7)
            t.wait_until("The average R²")
            self.play(Create(l1), run_time=2.0)
            t.wait_until("With 20 noise columns")
            self.play(FadeIn(side[1]), FadeIn(side[2]), run_time=0.8)
            t.wait_until("The adjusted version")
            self.play(Create(l2), run_time=1.6)

    def n_minus_p(self):
        self.slide("n-minus-p", "Why divide by n − p",
                   book_section="s-why-the-variance-estimate-is-unbiased-and-what-the-mean-squares-estimate")
        d = kit.Derivation(
            [
                r"\mathbb{E}[\mathbf y^\top A\,\mathbf y] &= \sigma^2\operatorname{tr}(A) + "
                r"\boldsymbol\mu^\top A\boldsymbol\mu",
                r"A = I - H:\quad (I-H)X\boldsymbol\beta &= \mathbf 0",
                r"\mathbb{E}[\operatorname{RSS}] &= \sigma^2\operatorname{tr}(I-H) = (n-p)\,\sigma^2",
            ],
            size=th.SIZE_MATH_SMALL - 6,
        )
        ax = kit.axes([0.4, 2.6, 1], [0, 5, 1], width=3.6, height=3.0, y_numbers=[0, 2, 4], decimals=0,
                      y_label=r"\text{mean}")
        group = VGroup(d, ax).arrange(RIGHT, buff=0.6)
        self.place(group)
        bars = bar_set(ax, [RSS_N, RSS_NP], [th.INK_4, self.color])
        names = under_labels(ax, [r"\mathrm{RSS}/n", r"\mathrm{RSS}/(n-p)"], size=th.SIZE_LABEL - 2)
        truth = DashedLine(ax.c2p(0.4, 4), ax.c2p(2.6, 4), color=th.ORANGE, stroke_width=th.STROKE_HAIRLINE + 0.5)
        ttag = kit.math_label(r"\sigma^2 = 4", color=th.ORANGE, size=th.SIZE_LABEL).next_to(ax.c2p(2.6, 4), UP,
                                                                                         buff=0.12).shift(LEFT * 1.0)
        with self.narrate(
            "The residual sum of squares runs small, because the fit has bent to chase the data. "
            "A trace identity says by how much. "
            "The expected value of the quadratic form y transpose A y is sigma squared times the trace of A, plus "
            "a term from the mean. "
            "Take A equal to I minus H, and the mean term vanishes, because the fit reproduces X beta exactly. "
            "The trace of I minus H is n minus p. "
            "So the residual sum of squares has expected value n minus p, times sigma squared. "
            "The postgraduate lecture shows its whole distribution, and here only the mean matters. "
            "A simulation shows it: 15 points, 4 columns, and sigma squared equal to 4. "
            f"Dividing by n gives {RSS_N:.1f} on average. "
            f"Dividing by n minus p gives {RSS_NP:.1f}."
        ) as t:
            t.wait_until("The expected value")
            self.play(d.show(0), run_time=1.2)
            t.wait_until("Take A equal")
            self.play(d.show(1), run_time=1.2)
            t.wait_until("So the residual sum")
            self.play(d.show(2), run_time=1.2)
            t.wait_until("A simulation shows")
            self.play(Create(ax), FadeIn(names), Create(truth), FadeIn(ttag), run_time=0.9)
            t.wait_until("Dividing by n gives")
            self.play(FadeIn(bars[0], shift=UP * 0.1), run_time=0.7)
            t.wait_until("Dividing by n minus p")
            self.play(FadeIn(bars[1], shift=UP * 0.1), run_time=0.7)

    def adjusted_r2(self):
        self.slide("adjusted-r2", "Adjusted R²: unbiased variances in the ratio",
                   book_section="s-why-the-variance-estimate-is-unbiased-and-what-the-mean-squares-estimate")
        f1 = kit.formula(r"R^2 = 1 - \frac{\operatorname{RSS}}{\operatorname{SST}}", size=th.SIZE_MATH_SMALL)
        f2 = kit.formula(r"R^2_{\text{adj}} = 1 - \frac{\operatorname{RSS}/(n-p)}{\operatorname{SST}/(n-1)}",
                         size=th.SIZE_MATH_SMALL)
        c1 = VGroup(kit.label("R² with 20 noise columns", size=th.SIZE_LABEL, color=th.INK_3),
                    kit.formula(rf"{R2_MEAN[-1]:.2f}", size=th.SIZE_MATH, color=th.BAD)).arrange(DOWN, buff=0.15)
        c2 = VGroup(kit.label("adjusted R², same fits", size=th.SIZE_LABEL, color=th.INK_3),
                    kit.formula(rf"{ADJ_MEAN[-1]:.2f}", size=th.SIZE_MATH, color=th.GOOD)).arrange(DOWN, buff=0.15)
        left = VGroup(f1, f2).arrange(DOWN, buff=0.7, aligned_edge=LEFT)
        right = VGroup(c1, c2).arrange(DOWN, buff=0.6)
        group = VGroup(left, right).arrange(RIGHT, buff=1.2)
        self.place(group)
        with self.narrate(
            "Adjusted R squared replaces both sums of squares by their unbiased variance estimates. "
            "The residual sum divides by n minus p. "
            "The total sum divides by n minus 1. "
            "The ratio can fall when a column does not earn its place. "
            f"In the noise experiment with 20 noise columns, R² averages {R2_MEAN[-1]:.2f}. "
            f"Adjusted R² averages {ADJ_MEAN[-1]:.2f}. "
            "The true value in this setup is 0.2. "
            "Adjusted R² sits a little under it, and far closer to it than R² does."
        ) as t:
            self.play(Write(f1), run_time=1.0)
            t.wait_until("Adjusted R squared replaces")
            self.play(Write(f2), run_time=1.6)
            t.wait_until("In the noise experiment")
            self.play(FadeIn(c1, shift=UP * 0.1), run_time=0.8)
            t.wait_until("Adjusted R² averages")
            self.play(FadeIn(c2, shift=UP * 0.1), run_time=0.8)

    def adjusted_bar(self):
        self.slide("adjusted-bar", "A weak bar for an added input", book_section="s-why-the-variance-estimate-is-unbiased-"
                   "and-what-the-mean-squares-estimate")
        nl = NumberLine(x_range=[0, 3.2, 0.5], length=9.5, color=th.INK_3, stroke_width=th.STROKE_AXIS,
                        include_ticks=True, tick_size=0.06)
        nums = VGroup(*[kit.math_label(f"{v:g}", size=th.SIZE_LABEL - 2, color=th.INK_3).next_to(nl.n2p(v), DOWN, buff=0.16)
                        for v in (0, 1, 2, 3)])
        cap = kit.label("|t| of the added input", size=th.SIZE_LABEL, color=th.INK_3).next_to(nl, DOWN, buff=0.7)
        one = VGroup(Line(nl.n2p(1), nl.n2p(1) + UP * 1.2, color=th.ORANGE, stroke_width=3),
                     kit.label("adjusted R² rises", size=th.SIZE_LABEL, color=th.ORANGE, weight=SEMIBOLD))
        one[1].next_to(one[0], UP, buff=0.12)
        two = VGroup(Line(nl.n2p(TCRIT27), nl.n2p(TCRIT27) + UP * 1.2, color=th.GOOD, stroke_width=3),
                     kit.label("significant at 5%", size=th.SIZE_LABEL, color=th.GOOD, weight=SEMIBOLD))
        two[1].next_to(two[0], UP, buff=0.12)
        gap = Line(nl.n2p(1), nl.n2p(TCRIT27), color=th.MARK, stroke_width=14).set_z_index(-1)
        gap.shift(UP * 0.0)
        grp = VGroup(nl, nums, cap, one, two, gap)
        self.place(grp)
        with self.narrate(
            "There is a clean rule. "
            "Adding one input raises adjusted R² exactly when that input's t statistic, in the bigger model, "
            "exceeds 1 in absolute value. "
            f"The bar for significance at 5 percent is higher: about {TCRIT27:.2f}, for 30 observations and 3 columns, which leaves 27 degrees of freedom. "
            "So an input with a t of 1.5 raises adjusted R², and is not significant. "
            "Adjusted R² therefore welcomes more inputs than a test would. "
            "Use it to describe how well a model fits. "
            "Do not use it as the only tool for choosing which inputs to keep."
        ) as t:
            self.play(Create(nl), FadeIn(nums), FadeIn(cap), run_time=0.8)
            t.wait_until("Adding one input")
            self.play(Create(one[0]), FadeIn(one[1]), run_time=0.8)
            t.wait_until("The bar for significance")
            self.play(Create(two[0]), FadeIn(two[1]), run_time=0.8)
            t.wait_until("So an input with")
            self.play(FadeIn(gap), run_time=0.8)

    # Unequal variances -----------------------------------------------------------

    def fan(self):
        self.slide("fan", "A fan of errors", book_section="s-breaking-two-assumptions-on-purpose")
        ax = kit.axes([0, 10.5, 2], [-40, 100, 20], width=7.2, height=3.9, x_numbers=[2, 4, 6, 8, 10],
                      y_numbers=[0, 50, 100], x_label="x", y_label="y")
        side = VGroup(
            kit.prose(r"$\operatorname{sd}(\varepsilon_i) = 0.3\,x_i^2$", size=th.SIZE_BODY, width=4.4),
            kit.prose("The line is fine on average. Its stated precision is not.", size=th.SIZE_SMALL, width=4.4,
                      color=th.INK_3),
        ).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        pts = kit.scatter(ax, XH, YH, color=self.color, radius=0.07, opacity=0.9)
        line = lineplot(ax, lambda v: BH[0] + BH[1] * v, [0.3, 10.2], th.ORANGE)
        with self.narrate(
            "Here are 50 points whose scatter grows with x. "
            "The fitted line is fine on average. "
            "But the vertical spread is narrow on the left and wide on the right: a fan. "
            "The undergraduate lecture named this as a failed assumption. "
            "What it costs is easier to miss. "
            "The slope estimate stays unbiased. "
            "The trouble is the formula for its uncertainty, which assumes one common sigma. "
            "In this fan, the biggest errors sit at the largest x, exactly where points have the most pull on "
            "the slope."
        ) as t:
            self.play(Create(ax), run_time=0.7)
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in pts], lag_ratio=0.02), run_time=1.4)
            t.wait_until("The fitted line")
            self.play(Create(line), FadeIn(side[0]), run_time=1.0)
            t.wait_until("The trouble is")
            self.play(FadeIn(side[1]), run_time=0.7)

    def bread_meat(self):
        self.slide("bread-meat", "The sandwich formula", book_section="s-breaking-two-assumptions-on-purpose")
        f = kit.formula(r"\operatorname{Var}(\hat{\boldsymbol\beta}) =",
                        r"(X^\top X)^{-1}", r"X^\top\,\Omega\,X", r"(X^\top X)^{-1}", size=th.SIZE_MATH_SMALL)
        f[1].set_color(th.INK_3)
        f[3].set_color(th.INK_3)
        f[2].set_color(self.color)
        b1 = kit.label("bread", size=th.SIZE_LABEL, color=th.INK_3).next_to(f[1], DOWN, buff=0.35)
        m = kit.label("meat", size=th.SIZE_LABEL, color=self.color, weight=SEMIBOLD).next_to(f[2], DOWN, buff=0.35)
        b2 = kit.label("bread", size=th.SIZE_LABEL, color=th.INK_3).next_to(f[3], DOWN, buff=0.35)
        om = kit.formula(r"\Omega = \operatorname{diag}(\sigma_1^2,\dots,\sigma_n^2)", size=th.SIZE_MATH_SMALL - 4,
                         color=th.INK_2)
        spec = kit.formula(r"\Omega = \sigma^2 I \;\Rightarrow\; \operatorname{Var}(\hat{\boldsymbol\beta}) = "
                           r"\sigma^2(X^\top X)^{-1}", size=th.SIZE_MATH_SMALL - 4, color=th.INK_2)
        col = VGroup(VGroup(f, VGroup(b1, m, b2)), om, spec).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.narrate(
            "Drop the equal-variance assumption, and let each error have its own variance, collected in a "
            "diagonal matrix omega. "
            "The estimator is still a linear function of y, so its variance follows the same rule as before. "
            "You get X transpose X inverse, then X transpose omega X, then X transpose X inverse again. "
            "Statisticians call the outer pieces the bread, and the middle the meat. "
            "If omega is sigma squared times the identity, the meat collapses and you recover the familiar "
            "formula. "
            "Otherwise the familiar formula is wrong."
        ) as t:
            self.play(FadeIn(om), run_time=0.9)
            t.wait_until("You get X transpose")
            self.play(Write(f), run_time=1.6)
            t.wait_until("Statisticians call")
            self.play(FadeIn(b1), FadeIn(m), FadeIn(b2), run_time=0.9)
            t.wait_until("If omega is")
            self.play(FadeIn(spec), run_time=1.0)

    def meat_estimates(self):
        self.slide("meat-estimates", "Estimate the meat from the residuals",
                   book_section="s-breaking-two-assumptions-on-purpose")
        tab = kit.table(
            [
                ["HC0", r"$e_i^2$", "White's original"],
                ["HC2", r"$e_i^2/(1-h_i)$", "unbiased if variances are equal"],
                ["HC3", r"$e_i^2/(1-h_i)^2$", "errs towards caution"],
            ],
            header=["name", r"weight on $\mathbf x_i\mathbf x_i^\top$", "idea"], align=["l", "l", "l"],
            size=th.SIZE_SMALL,
        )
        note = kit.prose(r"Under equal variances, $\mathbb{E}[e_i^2] = \sigma^2(1-h_i)$.", size=th.SIZE_SMALL, width=10.0,
                         color=th.INK_3)
        col = VGroup(tab, note).arrange(DOWN, buff=0.6, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "You cannot estimate n separate variances from n points. "
            "White's insight is that you do not need to. "
            "The meat only needs a weighted sum, and each squared residual is a rough one-point stand-in for its "
            "own variance. "
            "Put the squared residuals on the diagonal, and you have the sandwich estimator, called HC0. "
            "Residuals run small, though. "
            "Under equal variances, the expected squared residual is sigma squared times one minus the leverage. "
            "So HC2 divides by one minus the leverage. "
            "HC3 divides by its square, which errs towards caution."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.7)
            t.wait_until("Put the squared residuals")
            self.play(FadeIn(VGroup(*tab.cells[1])), run_time=0.8)
            t.wait_until("Residuals run small")
            self.play(FadeIn(note), run_time=0.8)
            t.wait_until("So HC2")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.8)
            t.wait_until("HC3 divides")
            self.play(FadeIn(VGroup(*tab.cells[3])), run_time=0.8)

    def coverage(self):
        self.slide("coverage", "How often the 95% interval covers the slope",
                   book_section="s-breaking-two-assumptions-on-purpose")
        ax = kit.axes([0.4, 4.6, 1], [0, 1.0, 0.25], width=6.4, height=3.8, y_numbers=[0, 0.5, 0.95], decimals=2,
                      y_label=r"\text{coverage}")
        side = VGroup(
            kit.prose(r"$n = 50$, $\operatorname{sd}(\varepsilon_i) = 0.3\,x_i^2$, 20000 samples.", size=th.SIZE_LABEL,
                      width=4.4, color=th.INK_3),
        )
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6, aligned_edge=UP)
        self.place(group)
        bars = bar_set(ax, HC_COVER, [th.BAD, self.color, self.color, self.color])
        names = under_labels(ax, ["classical", "HC0", "HC2", "HC3"])
        nom = DashedLine(ax.c2p(0.4, 0.95), ax.c2p(4.6, 0.95), color=th.ORANGE, stroke_width=th.STROKE_HAIRLINE + 0.5)
        vals = VGroup(*[kit.math_label(f"{v:.2f}", size=th.SIZE_LABEL, color=th.INK_2).next_to(b, UP, buff=0.08)
                        for v, b in zip(HC_COVER, bars)])
        with self.narrate(
            "Here is the test. "
            "Fit a line to 50 points whose error standard deviation is 0.3 times x squared. "
            "Do it twenty thousand times, and build a 95 percent interval for the slope four ways. "
            f"The classical interval covers the true slope {pct(HC_COVER[0])} percent of the time. "
            f"HC0 covers {pct(HC_COVER[1])} percent. "
            f"HC2 covers {pct(HC_COVER[2])} percent. "
            f"HC3 covers {pct(HC_COVER[3])} percent. "
            "None quite reaches 95, because 50 points is not many for a variance that is itself estimated. "
            "But the sandwich closes most of the gap, and the classical formula alone fails. The fan in this example is severe. With a milder fan, the classical interval would fall short by less, and the repair would matter less too."
        ) as t:
            self.play(Create(ax), FadeIn(names), Create(nom), FadeIn(side), run_time=0.9)
            t.wait_until("The classical interval")
            self.play(FadeIn(bars[0], shift=UP * 0.1), FadeIn(vals[0]), run_time=0.7)
            t.wait_until("HC0 covers")
            self.play(FadeIn(bars[1], shift=UP * 0.1), FadeIn(vals[1]), run_time=0.7)
            t.wait_until("HC2 covers")
            self.play(FadeIn(bars[2], shift=UP * 0.1), FadeIn(vals[2]), run_time=0.7)
            t.wait_until("HC3 covers")
            self.play(FadeIn(bars[3], shift=UP * 0.1), FadeIn(vals[3]), run_time=0.7)

    def se_compare(self):
        self.slide("se-compare", "The classical standard error is too small",
                   book_section="s-breaking-two-assumptions-on-purpose")
        ax = kit.axes([0.4, 4.6, 1], [0, 1.0, 0.25], width=6.4, height=3.8, y_numbers=[0, 0.5, 1.0], decimals=1,
                      y_label=r"\text{reported SE}")
        group = VGroup(ax)
        self.place(group)
        bars = bar_set(ax, HC_SE, [th.BAD, self.color, self.color, self.color])
        names = under_labels(ax, ["classical", "HC0", "HC2", "HC3"])
        true = DashedLine(ax.c2p(0.4, TRUE_SD_SLOPE), ax.c2p(4.6, TRUE_SD_SLOPE), color=th.ORANGE,
                          stroke_width=th.STROKE_HAIRLINE + 0.5)
        ttag = kit.math_label(rf"\text{{true sd }} {TRUE_SD_SLOPE:.2f}", color=th.ORANGE, size=th.SIZE_LABEL).next_to(
            ax.c2p(4.6, TRUE_SD_SLOPE), RIGHT, buff=0.15)
        vals = VGroup(*[kit.math_label(f"{v:.2f}", size=th.SIZE_LABEL, color=th.INK_2).next_to(b, UP, buff=0.08)
                        for v, b in zip(HC_SE, bars)])
        with self.narrate(
            "The same simulation shows why. "
            f"The true standard deviation of the slope estimate is {TRUE_SD_SLOPE:.2f}. "
            f"The classical formula reports {HC_SE[0]:.2f} on average, about a fifth too small. "
            f"HC0 reports {HC_SE[1]:.2f}, HC2 {HC_SE[2]:.2f}, and HC3 {HC_SE[3]:.2f}. "
            "The classical formula pools one variance across all x, so it averages away the large errors that "
            "matter most for the slope. "
            "The sandwich weights each residual by how much its point pulls on the slope, and so it keeps them."
        ) as t:
            self.play(Create(ax), FadeIn(names), Create(true), FadeIn(ttag), run_time=1.0)
            t.wait_until("The classical formula reports")
            self.play(FadeIn(bars[0], shift=UP * 0.1), FadeIn(vals[0]), run_time=0.8)
            t.wait_until("HC0 reports")
            self.play(FadeIn(bars[1:], shift=UP * 0.1), FadeIn(vals[1:]), run_time=1.0)

    def choose_repair(self):
        self.slide("choose-repair", "Choosing between the repairs", book_section="s-breaking-two-assumptions-on-purpose")
        rows = kit.bullets(
            [
                r"Variance pattern known? Weighted least squares is more efficient.",
                r"Pattern unknown? Keep ordinary least squares and report HC3 errors.",
                r"Sandwich errors fix the interval, not a wrong mean: a curve in the residuals needs a better model.",
                r"With equal variances the classical formula is fine, and the sandwich costs little.",
            ],
            size=th.SIZE_BODY,
            width=11.5,
            marker_color=self.color,
            buff=0.4,
        )
        self.place(rows)
        with self.narrate(
            "So which repair? "
            "If you know how the variance changes, weight the points and use weighted least squares. "
            "The postgraduate lecture's slide on generalised least squares shows why it is more efficient. "
            "If you do not know the pattern, keep ordinary least squares and report HC3 standard errors. "
            "The sandwich fixes the interval, not the model. "
            "A curve in the residuals still needs a better mean function. "
            "And when the variances really are equal, the classical formula is fine, and the sandwich costs "
            "you little."
        ) as t:
            t.wait_until("If you know how")
            self.play(FadeIn(rows[0], shift=RIGHT * 0.15), run_time=0.7)
            t.wait_until("If you do not know")
            self.play(FadeIn(rows[1], shift=RIGHT * 0.15), run_time=0.7)
            t.wait_until("The sandwich fixes")
            self.play(FadeIn(rows[2], shift=RIGHT * 0.15), run_time=0.7)
            t.wait_until("And when the variances")
            self.play(FadeIn(rows[3], shift=RIGHT * 0.15), run_time=0.7)

    # A complete analysis ----------------------------------------------------------

    def analysis_table(self):
        self.slide("analysis-table", "Estimates and standard errors", book_section="s-a-complete-two-predictor-analysis")

        def pfmt(p):
            return f"${p:.4f}$" if p >= 1e-3 else rf"$<10^{{-{int(np.floor(-np.log10(p)))}}}$"

        names = ["intercept", "area", "distance"]
        rows = []
        for i, nm in enumerate(names):
            est = f"${BF[i]:.3f}$" if BF[i] > 0 else f"$-{abs(BF[i]):.3f}$"
            t_ = f"${TF[i]:.2f}$" if TF[i] > 0 else f"$-{abs(TF[i]):.2f}$"
            rows.append([nm, est, f"${SEF[i]:.4f}$", t_, pfmt(PF[i])])
        tab = kit.table(rows, header=["term", "estimate", "SE", r"$t$ on 7 df", r"$p$"], align=["l", "r", "r", "r", "r"],
                        size=th.SIZE_SMALL)
        foot = kit.prose(rf"$\mathrm{{RSS}} = {RSSF:.3f}$ on 7 degrees of freedom, so $\hat\sigma = {np.sqrt(S2F):.3f}$.",
                         size=th.SIZE_SMALL, color=th.INK_3, width=10.5)
        col = VGroup(tab, foot).arrange(DOWN, buff=0.6, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Put it all together on the flats. "
            "The fit has three weights. "
            f"The intercept is {BF[0]:.2f}, with a standard error of {SEF[0]:.2f}, and a t of {TF[0]:.1f}. "
            f"Area is {BF[1]:.3f}, with a standard error of {SEF[1]:.3f}, and a t of {TF[1]:.1f}. "
            f"Distance is minus {abs(BF[2]):.2f}, with a standard error of {SEF[2]:.3f}, and a t of minus "
            f"{abs(TF[2]):.1f}. "
            "All three p values are below 0.002, on 7 degrees of freedom. "
            f"The residual spread is {np.sqrt(S2F):.3f} thousand rupees. "
            "So a typical flat's rent is off from the fit by about five hundred rupees."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.7)
            t.wait_until("The intercept is")
            self.play(FadeIn(VGroup(*tab.cells[1])), run_time=0.7)
            t.wait_until("Area is")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.7)
            t.wait_until("Distance is minus")
            self.play(FadeIn(VGroup(*tab.cells[3])), run_time=0.7)
            t.wait_until("The residual spread")
            self.play(FadeIn(foot), run_time=0.7)

    def overall_f(self):
        self.slide("overall-f", "The overall F test", book_section="s-a-complete-two-predictor-analysis")
        f = kit.formula(rf"F = \frac{{({SSTF:.1f} - {RSSF:.3f})/2}}{{{RSSF:.3f}/7}} = {FSTAT:.1f}",
                        size=th.SIZE_MATH_SMALL + 2)
        cards = VGroup(
            kit.prose(rf"$5\%$ cutoff for $(2, 7)$ df: ${FCRIT:.2f}$", size=th.SIZE_SMALL, width=8.0),
            kit.prose(rf"$R^2 = {R2F:.3f}$, adjusted $R^2 = {R2ADJF:.3f}$", size=th.SIZE_SMALL, width=8.0),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        col = VGroup(f, cards).arrange(DOWN, buff=0.7, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "The overall test asks whether area and distance together explain anything. "
            f"The total sum of squares is {SSTF:.1f}. "
            f"The residual sum of squares is {RSSF:.2f}. "
            f"Their difference, shared over 2 constraints, is {(SSTF - RSSF) / 2:.1f}, and the residual mean "
            f"square is {S2F:.3f}. "
            f"The ratio, F, is {FSTAT:.1f}. "
            f"The 5 percent cutoff for 2 and 7 degrees of freedom is {FCRIT:.2f}, so the verdict is not close. "
            f"R² is {R2F:.3f}, and adjusted R² is {R2ADJF:.3f}. "
            "The adjustment barely matters here, because the model uses its three columns well."
        ) as t:
            t.wait_until("The total sum of squares")
            self.play(Write(f), run_time=2.0)
            t.wait_until("The 5 percent cutoff")
            self.play(FadeIn(cards[0]), run_time=0.8)
            t.wait_until("R² is")
            self.play(FadeIn(cards[1]), run_time=0.8)

    def two_intervals(self):
        self.slide("two-intervals", "Two intervals for one flat", book_section="s-a-complete-two-predictor-analysis")
        lo, hi = 17.5, 22.0
        nl = NumberLine(x_range=[lo, hi, 0.5], length=9.5, color=th.INK_3, stroke_width=th.STROKE_AXIS,
                        include_ticks=True, tick_size=0.06)
        nums = VGroup(*[kit.math_label(f"{v:g}", size=th.SIZE_LABEL - 2, color=th.INK_3).next_to(nl.n2p(v), DOWN, buff=0.16)
                        for v in (18, 19, 20, 21, 22)])

        def bar(half, color, y, name):
            line = Line(nl.n2p(FIT0 - half) + UP * y, nl.n2p(FIT0 + half) + UP * y, color=color, stroke_width=10)
            ends = VGroup(*[Line(p + DOWN * 0.12, p + UP * 0.12, color=color, stroke_width=4)
                            for p in (line.get_start(), line.get_end())])
            lab = kit.label(name, size=th.SIZE_LABEL, color=color, weight=SEMIBOLD).next_to(line, UP, buff=0.18)
            rng_ = kit.math_label(rf"{FIT0 - half:.1f}\ \text{{ to }}\ {FIT0 + half:.1f}", size=th.SIZE_LABEL,
                                  color=th.INK_2).next_to(line, DOWN, buff=0.15)
            return VGroup(line, ends, lab, rng_)

        mid = Dot(nl.n2p(FIT0), radius=0.1, color=th.INK)
        ci = bar(CI0, self.color, 1.2, "mean rent of flats like this")
        pi = bar(PI0, th.ORANGE, 2.8, "rent of one such flat")
        mid_tag = kit.math_label(rf"\hat y_0 = {FIT0:.2f}", size=th.SIZE_LABEL, color=th.INK).next_to(mid, DOWN, buff=0.5)
        rows = VGroup(pi, ci)
        note = kit.prose(rf"half-widths ${PI0:.2f}$ and ${CI0:.2f}$; $h_0 = {H0:.2f}$", size=th.SIZE_SMALL,
                         color=th.INK_3, width=None)
        grp = VGroup(VGroup(nl, nums, rows, mid, mid_tag), note).arrange(DOWN, buff=0.5)
        self.place(grp)
        with self.narrate(
            "The undergraduate lecture derived both intervals, so here they are with numbers. "
            "Take a flat of 70 square metres, 1 kilometre from the metro. "
            f"The fitted rent is {FIT0:.2f} thousand rupees. "
            f"The interval for the average rent of such flats is plus or minus {CI0:.2f}, so {FIT0 - CI0:.1f} to "
            f"{FIT0 + CI0:.1f}. "
            f"The interval for one such flat is wider, plus or minus {PI0:.2f}, so {FIT0 - PI0:.1f} to "
            f"{FIT0 + PI0:.1f}. "
            "The difference is the flat's own error, which no sample size removes. With a million flats, the first interval would shrink to a point, and the second would stay about one thousand rupees either side. "
            "Both intervals scale with one more number: h zero, the quadratic form of this flat's inputs. "
            f"For this flat it is {H0:.2f}."
        ) as t:
            self.play(Create(nl), FadeIn(nums), FadeIn(mid), FadeIn(mid_tag), run_time=0.8)
            t.wait_until("The interval for the average")
            self.play(FadeIn(ci), run_time=1.0)
            t.wait_until("The interval for one such")
            self.play(FadeIn(pi), run_time=1.0)
            t.wait_until("Both intervals scale")
            self.play(FadeIn(note), run_time=0.8)

    def leverage_map(self):
        self.slide("leverage-map", "Inside each range, outside the cloud", book_section="s-a-complete-two-predictor-analysis")
        ax = kit.axes([20, 120, 20], [-0.5, 6, 1], width=6.6, height=4.0, x_numbers=[40, 60, 80, 100],
                      y_numbers=[1, 2, 3, 4, 5], x_label=r"\text{area}", y_label=r"\text{distance}")
        # Manim crosses the axes at y = 0; move the x axis to the bottom of the plot.
        ax.x_axis.shift(DOWN * (ax.c2p(0, 0)[1] - ax.c2p(0, -0.5)[1]))
        side = VGroup(
            kit.prose(rf"$h_0 = {H0:.2f}$ at $(70, 1)$", size=th.SIZE_BODY, width=4.4),
            kit.prose(rf"every flat in the data has $h_i \le {HF.max():.2f}$", size=th.SIZE_SMALL, width=4.4,
                      color=th.INK_3),
        ).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        pts = kit.scatter(ax, AREA, DIST, color=self.color, radius=0.09, opacity=1)
        ell = ellipse_points(ELL_C)
        curve = VMobject(color=th.ORANGE, stroke_width=3.5)
        curve.set_points_as_corners([ax.c2p(a, d) for a, d in ell] + [ax.c2p(*ell[0])])
        q = Dot(ax.c2p(70, 1), radius=0.12, color=th.BAD)
        qtag = kit.math_label(r"(70,\,1)", color=th.BAD, size=th.SIZE_LABEL).next_to(q, DOWN, buff=0.12)
        with self.narrate(
            "Why is h zero so large? "
            "Both 70 square metres and 1 kilometre lie inside the observed ranges. "
            "But in these data, flats near the metro are small. "
            "The ten flats lie along a diagonal, and a 70 square metre flat at 1 kilometre sits off it. "
            "The orange curve marks every combination with the same h zero. "
            "Our flat lies on it. "
            f"Every flat in the data has leverage below {HF.max() + 0.01:.2f}, so none reaches that curve. "
            "Extrapolation in a multiple regression is a question about the joint pattern of the inputs, not "
            "about each one alone."
        ) as t:
            self.play(Create(ax), run_time=0.6)
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in pts], lag_ratio=0.08), run_time=0.9)
            t.wait_until("The ten flats lie")
            self.play(FadeIn(q, scale=0.5), FadeIn(qtag), run_time=0.8)
            t.wait_until("The orange curve")
            self.play(Create(curve), run_time=1.6)
            t.wait_until("Every flat in the data")
            self.play(FadeIn(side), run_time=0.8)

    def centre_edge(self):
        self.slide("centre-edge", "Same model, different precision", book_section="s-a-complete-two-predictor-analysis")
        ax = kit.axes([0.4, 2.6, 1], [0, 1.0, 0.25], width=4.6, height=3.6, y_numbers=[0, 0.5, 1.0], decimals=1,
                      y_label=r"\text{CI half-width}")
        side = VGroup(
            kit.prose(rf"centre $(69,\,2.75)$: $h_0 = {HC:.2f} = 1/n$", size=th.SIZE_SMALL, width=5.0),
            kit.prose(rf"$(70,\,1)$: $h_0 = {H0:.2f}$", size=th.SIZE_SMALL, width=5.0),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.7)
        self.place(group)
        bars = bar_set(ax, [CIC, CI0], [self.color, th.ORANGE])
        names = under_labels(ax, ["centre", "(70, 1)"])
        vals = VGroup(*[kit.math_label(f"{v:.2f}", size=th.SIZE_LABEL, color=th.INK_2).next_to(b, UP, buff=0.08)
                        for v, b in zip([CIC, CI0], bars)])
        with self.narrate(
            "Compare a flat at the centre of the data, 69 square metres and 2.75 kilometres. "
            f"There, h zero is {HC:.2f}, which is exactly one over n, the smallest it can be. "
            f"The confidence half-width falls to {CIC:.2f}, less than half of {CI0:.2f}. "
            "Same model, same noise, same sample. "
            "The only change is where you ask. "
            "A prediction is only as good as its distance from the data, in this joint sense. "
            "So report the interval together with h zero, and say when a request falls outside the cloud. Software returns h zero for any set of inputs you give it. Checking it against the largest leverage in the data is a cheap guard against an interval that looks tight and means nothing."
        ) as t:
            self.play(Create(ax), FadeIn(names), run_time=0.7)
            t.wait_until("There, h zero")
            self.play(FadeIn(bars[0], shift=UP * 0.1), FadeIn(vals[0]), FadeIn(side[0]), run_time=0.9)
            t.wait_until("The confidence half-width")
            self.play(FadeIn(bars[1], shift=UP * 0.1), FadeIn(vals[1]), FadeIn(side[1]), run_time=0.9)

    def write_up(self):
        self.slide("write-up", "Writing the result honestly", book_section="s-a-complete-two-predictor-analysis")
        body = (
            rf"Among these ten flats, rent rises by ${BF[1]:.3f}$ thousand rupees per square metre "
            rf"(SE ${SEF[1]:.3f}$) and falls by ${abs(BF[2]):.2f}$ per kilometre from the metro (SE ${SEF[2]:.3f}$), "
            rf"comparing flats alike on the other input. "
            rf"The model fits well ($F = {FSTAT:.1f}$ on $2$ and $7$ df, $R^2 = {R2F:.3f}$). "
            rf"Intervals hold for flats whose area and distance resemble the sample's joint pattern."
        )
        card = kit.callout("note", body, "advanced", title="A sentence you can defend", width=11.0, size=th.SIZE_SMALL)
        self.place(card)
        with self.narrate(
            "Here is how the result reads when you write it honestly. "
            f"Rent rises {BF[1]:.3f} thousand rupees per square metre, and falls {abs(BF[2]):.2f} per kilometre "
            "from the metro. "
            "Each statement is a comparison between flats that are alike on the other input. "
            "The fit is strong, and the standard errors say how precisely each weight is known. "
            "The intervals apply to flats whose area and distance resemble the joint pattern in the sample. "
            "Nothing in that sentence claims more than the data can carry."
        ) as t:
            t.wait_until("Here is how")
            self.play(FadeIn(card, shift=UP * 0.1), run_time=1.2)
