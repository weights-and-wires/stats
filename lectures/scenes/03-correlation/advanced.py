"""Chapter 3, advanced undergraduate tier: correlation in practice.

A longer lecture that follows the undergraduate pages and their deep file.
It teaches what neither the undergraduate lecture (covariance, the bound on
rho, X and X^2, the spread of r, Fisher's z interval, attenuation) nor the
postgraduate lecture (inner products, the bivariate normal, dependence
measures, copulas, partial correlation) covers: testing rho = 0, where
Fisher's z comes from, rank correlations from first principles, when the
standard test lies, and how a correct r can still mislead.

Numbers (checked with numpy and scipy; the scene recomputes them and asserts
the rounded values the narration says):

- Runners, n = 12: weekly km 12, 18, 22, 25, 30, 34, 38, 41, 45, 52, 58, 64;
  10 km time (min) 58.4, 61.0, 55.1, 57.9, 52.6, 56.3, 59.2, 51.8, 54.7,
  50.9, 53.8, 49.6. Means 36.58 km and 55.11 min; s_x = 16.20, s_y = 3.551.
  r = -0.7355; sum of z-products -8.09 = 11 r; 9 of 12 products negative.
  Angle between centred vectors arccos(r) = 137.3 degrees.
- Test of rho = 0: T = r sqrt(10)/sqrt(1 - r^2) = -3.43 on 10 df, two-sided
  p = 0.0064. Null simulation, 20,000 samples of n = 12 independent normal
  pairs (seed 3301): sd(r) = 0.302 (1/sqrt(11) = 0.302); |r| >= 0.7355 in
  0.56% of samples; |r| >= 0.5 in 9.8%.
- Null density of r: (1 - r^2)^((n-4)/2) / B(1/2, (n-2)/2); peak heights
  0.5 (n = 4), 0.75 (n = 6), 1.23 (n = 12), 2.09 (n = 30).
- Critical r at 5%, t_{n-2,0.025}/sqrt(n - 2 + t^2): 0.878 (n = 5),
  0.576 (12), 0.361 (30), 0.197 (100). r = 0.85 at n = 5: p = 0.068;
  r = 0.20 at n = 100: p = 0.046.
- Fisher's z, n = 20, 100,000 samples each. rho = 0.5 (seed 3302): mean r
  0.491, sd r 0.177 (asymptotic (1 - rho^2)/sqrt(n) = 0.168), skewness of r
  -0.64, mean z 0.565 against arctanh(0.5) + 0.5/38 = 0.562, skewness of z
  0.02, (n - 3) Var(z) = 0.99. rho = 0.9 (seed 3303): sd r 0.049
  (asymptotic 0.042), skewness of r -1.47, of z -0.01, (n - 3) Var(z) =
  0.97.
- Two correlations: r = 0.62 (n = 40), 0.41 (n = 45): z = 0.725, 0.436,
  difference 0.289, SE sqrt(1/37 + 1/42) = 0.225, Z = 1.28, p = 0.20.
- Ties: x ranks 1 to 6, y = 3, 3, 1, 5, 5, 5 with ranks 2.5, 2.5, 1, 5, 5,
  5; sum d^2 = 8.5; shortcut 1 - 6(8.5)/210 = 0.757; Pearson on the ranks
  0.741; S_QQ = 15 against n(n^2 - 1)/12 = 17.5.
- Y = e^X, X ~ N(0, 1): rho = 1/sqrt(e - 1) = 0.763, rho_S = 1.
- Kendall, five points (1, 2), (2, 1), (3, 4), (4, 5), (5, 3): 7 concordant,
  3 discordant, tau = 0.4; Spearman 0.6.
- Under the bivariate normal at rho = 0.5: tau = (2/pi) arcsin(0.5) = 0.333,
  rho_S = (6/pi) arcsin(0.25) = 0.483.
- Runners: Spearman -0.741, Kendall -0.576.
- Y = X e, n = 50, 40,000 samples (seed 3304): t test rejects 25.1%
  (approximation 2 Phi(-1.96/sqrt 3) = 0.258); Fisher z interval covers
  rho = 0 in 74.9%; robust statistic sum(uv)/sqrt(sum u^2 v^2) against
  +-1.96 rejects 4.3%. Independent pairs, same n (seed 3307): t test 4.9%,
  robust 4.8%. The robust statistic is the self-normalised sum of centred
  products: under rho = 0 the terms (X - mu_X)(Y - mu_Y) have mean 0, so the
  CLT with the sum of their squares as variance estimate gives N(0, 1)
  (finite fourth moments). Scatter of 200 points (seed 3305), sample r = -0.03.
- Two wards: A visits 2..6, pain 5, 6, 3, 4, 2; B visits 6..10, pain 9, 10,
  7, 8, 6. Within each r = -0.80, pooled r = +0.40. Divide-by-n pieces:
  within covariance -1.6, between 4.0, total 2.4; variances 2 + 4 = 6 for
  both; 2.4/6 = 0.40.
- Restricted range: 500 normal pairs with rho = 0.6 (seed 3313), sample r
  0.64; keeping x > 0 leaves 245 points with r 0.42. Population: sd ratio
  k = 0.603 for a normal cut at its mean (k^2 = 1 - 2/pi = 0.363),
  rho k / sqrt(1 - rho^2 + rho^2 k^2) = 0.412. Valid for selection on X
  alone, since W stays independent of X and unchanged. Signal share of Var(Y): 0.36 before, 0.17 after.
- Attenuation correction: 0.42/sqrt(0.7 x 0.8) = 0.561; 0.62/sqrt(0.6 x
  0.6) = 1.03.
- Runners interval: z = arctanh(-0.7355) = -0.941, SE 1/3, z interval -1.59
  to -0.29, r interval -0.92 to -0.28. Slope r s_y/s_x = -0.161 min per km,
  r^2 = 0.54.
- Critical r is close to 2/sqrt(n) for moderate n: 0.365 against 0.361 at
  n = 30, 0.200 against 0.197 at n = 100.
- tau implied by r = -0.7355 under normality: (2/pi) arcsin(r) = -0.53.
- Strength against significance panels: exact-r samples built from
  orthogonalised normal vectors (seeds 3308, 3312).
"""

from manim import *
from scipy import special, stats

import kit
from kit import theme as th
from kit.narration import split_sentences, spoken

# Spoken forms the kit's PRONUNCIATIONS table lacks. The kit is frozen, so
# this scene builds `say=` itself, sentence by sentence, from the kit's rules.
EXTRA_SAY = [("ρ", "rho"), ("τ", "tau"), ("ν", "nu"), ("arctanh", "arc tanh"), ("e^X", "e to the X")]


def voiced(text: str) -> str:
    out = []
    for sentence in split_sentences(text):
        for a, b in EXTRA_SAY:
            sentence = sentence.replace(a, b)
        v = spoken(sentence)
        out.append(v[:1].upper() + v[1:])
    return " ".join(out)


def rmat(x, y):
    """Sample correlation along the last axis."""
    xc = x - x.mean(-1, keepdims=True)
    yc = y - y.mean(-1, keepdims=True)
    return (xc * yc).sum(-1) / np.sqrt((xc**2).sum(-1) * (yc**2).sum(-1))


def orthonormal(seed: int, n: int, k: int):
    """k standardised, centred, mutually uncorrelated vectors of length n."""
    g = kit.rng(seed)
    out = []
    for _ in range(k):
        v = g.normal(size=n)
        v = v - v.mean()
        for u in out:
            v = v - (v @ u) / (u @ u) * u
        out.append(v / v.std())
    return out


def close(value, target, tol):
    assert abs(value - target) <= tol, (value, target)


# Runners ---------------------------------------------------------------------

RUN_X = np.array([12, 18, 22, 25, 30, 34, 38, 41, 45, 52, 58, 64], dtype=float)
RUN_Y = np.array([58.4, 61.0, 55.1, 57.9, 52.6, 56.3, 59.2, 51.8, 54.7, 50.9, 53.8, 49.6])
N_RUN = len(RUN_X)
R_RUN = float(np.corrcoef(RUN_X, RUN_Y)[0, 1])
ZX = (RUN_X - RUN_X.mean()) / RUN_X.std(ddof=1)
ZY = (RUN_Y - RUN_Y.mean()) / RUN_Y.std(ddof=1)
PRODS = ZX * ZY
T_RUN = R_RUN * np.sqrt(N_RUN - 2) / np.sqrt(1 - R_RUN**2)
P_RUN = 2 * stats.t.sf(abs(T_RUN), N_RUN - 2)
Z_RUN = np.arctanh(R_RUN)
SE_RUN = 1 / np.sqrt(N_RUN - 3)
Z95 = stats.norm.ppf(0.975)
CI_Z = (Z_RUN - Z95 * SE_RUN, Z_RUN + Z95 * SE_RUN)
CI_R = (np.tanh(CI_Z[0]), np.tanh(CI_Z[1]))
RS_RUN = stats.spearmanr(RUN_X, RUN_Y)[0]
TAU_RUN = stats.kendalltau(RUN_X, RUN_Y)[0]
SLOPE_RUN = R_RUN * RUN_Y.std(ddof=1) / RUN_X.std(ddof=1)
ANGLE_RUN = np.degrees(np.arccos(R_RUN))
close(R_RUN, -0.74, 0.005)
close(PRODS.sum(), -8.09, 0.005)
assert (PRODS < 0).sum() == 9
close(ANGLE_RUN, 137, 0.5)
close(T_RUN, -3.43, 0.005)
close(P_RUN, 0.0064, 0.00005)
close(CI_R[0], -0.92, 0.005)
close(CI_R[1], -0.28, 0.005)
close(RS_RUN, -0.74, 0.005)
close(TAU_RUN, -0.58, 0.005)
close(SLOPE_RUN, -0.16, 0.005)
close(R_RUN**2, 0.54, 0.005)


def r_crit(n: int) -> float:
    tc = stats.t.ppf(0.975, n - 2)
    return float(tc / np.sqrt(n - 2 + tc**2))


def p_of(r: float, n: int) -> float:
    t = r * np.sqrt(n - 2) / np.sqrt(1 - r**2)
    return float(2 * stats.t.sf(abs(t), n - 2))


def null_pdf(r, n):
    return (1 - r**2) ** ((n - 4) / 2) / special.beta(0.5, (n - 2) / 2)


close(r_crit(5), 0.878, 0.0005)
close(r_crit(12), 0.576, 0.0005)
close(r_crit(30), 0.361, 0.0005)
close(r_crit(100), 0.197, 0.0005)
close(p_of(0.85, 5), 0.068, 0.0005)
close(p_of(0.20, 100), 0.046, 0.0005)

# Null simulation -------------------------------------------------------------

_g = kit.rng(3301)
R_NULL = rmat(_g.standard_normal((20000, N_RUN)), _g.standard_normal((20000, N_RUN)))
FRAC_NULL = float(np.mean(np.abs(R_NULL) >= abs(R_RUN)))
FRAC_HALF = float(np.mean(np.abs(R_NULL) >= 0.5))
close(R_NULL.std(), 0.30, 0.005)
close(FRAC_NULL, 0.0056, 0.0001)
close(FRAC_HALF, 0.10, 0.005)

# Fisher's z simulation -------------------------------------------------------


def _fisher(rho, seed, n=20, reps=100000):
    g = kit.rng(seed)
    x = g.standard_normal((reps, n))
    y = rho * x + np.sqrt(1 - rho**2) * g.standard_normal((reps, n))
    r = rmat(x, y)
    return r, np.arctanh(r)


R5, Z5 = _fisher(0.5, 3302)
R9, Z9 = _fisher(0.9, 3303)
SKEW = {k: float(stats.skew(v)) for k, v in (("r5", R5), ("z5", Z5), ("r9", R9), ("z9", Z9))}
V5, V9 = Z5.var() * 17, Z9.var() * 17
close(SKEW["r5"], -0.64, 0.005)
close(SKEW["r9"], -1.47, 0.005)
close(SKEW["z5"], 0.02, 0.005)
close(SKEW["z9"], -0.01, 0.005)
close(V5, 0.99, 0.005)
close(V9, 0.97, 0.005)
close(R5.std(), 0.177, 0.0005)
close(Z5.mean(), 0.565, 0.0005)
close(np.arctanh(0.5) + 0.5 / 38, 0.562, 0.0005)

Z1, Z2 = np.arctanh(0.62), np.arctanh(0.41)
SE12 = np.sqrt(1 / 37 + 1 / 42)
Z12 = (Z1 - Z2) / SE12
close(Z12, 1.28, 0.005)
close(2 * stats.norm.sf(Z12), 0.20, 0.005)

# Funnel: uncorrelated, not independent ---------------------------------------


def _funnel(seed, dependent, n=50, reps=40000):
    g = kit.rng(seed)
    x = g.standard_normal((reps, n))
    e = g.standard_normal((reps, n))
    y = x * e if dependent else e
    r = rmat(x, y)
    t = r * np.sqrt(n - 2) / np.sqrt(1 - r**2)
    xc = x - x.mean(1, keepdims=True)
    yc = y - y.mean(1, keepdims=True)
    rob = (xc * yc).sum(1) / np.sqrt((xc**2 * yc**2).sum(1))
    cover = np.mean(np.abs(np.arctanh(r)) < Z95 / np.sqrt(n - 3))
    return t, float(np.mean(np.abs(t) > stats.t.ppf(0.975, n - 2))), float(np.mean(np.abs(rob) > Z95)), cover


T_FUN, REJ_T, REJ_ROB, COVER_Z = _funnel(3304, True)
_, REJ_T0, REJ_ROB0, _ = _funnel(3307, False)
close(REJ_T, 0.25, 0.005)
close(2 * stats.norm.cdf(-1.96 / np.sqrt(3)), 0.26, 0.005)
close(COVER_Z, 0.75, 0.005)
close(REJ_ROB, 0.043, 0.0005)
close(REJ_T0, 0.049, 0.0005)
close(REJ_ROB0, 0.048, 0.0005)

# Two wards -------------------------------------------------------------------

WA_X, WA_Y = np.array([2, 3, 4, 5, 6.0]), np.array([5, 6, 3, 4, 2.0])
WB_X, WB_Y = np.array([6, 7, 8, 9, 10.0]), np.array([9, 10, 7, 8, 6.0])
R_WARD = float(np.corrcoef(WA_X, WA_Y)[0, 1])
R_POOL = float(np.corrcoef(np.r_[WA_X, WB_X], np.r_[WA_Y, WB_Y])[0, 1])
close(R_WARD, -0.80, 1e-9)
close(np.corrcoef(WB_X, WB_Y)[0, 1], -0.80, 1e-9)
close(R_POOL, 0.40, 1e-9)

# Restricted range ------------------------------------------------------------

_g = kit.rng(3313)
RR_X = _g.standard_normal(500)
RR_Y = 0.6 * RR_X + 0.8 * _g.standard_normal(500)
RR_SEL = RR_X > 0
R_FULL = float(np.corrcoef(RR_X, RR_Y)[0, 1])
R_SEL = float(np.corrcoef(RR_X[RR_SEL], RR_Y[RR_SEL])[0, 1])
K_CUT = float(np.sqrt(stats.truncnorm(0, np.inf).var()))
R_SEL_POP = 0.6 * K_CUT / np.sqrt(1 - 0.36 + 0.36 * K_CUT**2)
close(R_FULL, 0.64, 0.005)
close(R_SEL, 0.42, 0.005)
assert RR_SEL.sum() == 245
close(R_SEL_POP, 0.41, 0.005)


class Lecture(kit.Lecture):
    def narrate(self, text, say=None, **kwargs):
        if say is None and any(a in text for a, _ in EXTRA_SAY):
            say = voiced(text)
        return super().narrate(text, say=say, **kwargs)

    def construct(self):
        self.title_slide(
            narration="Correlation, in practice. How do you measure whether two things move together?"
        )
        self.recap()
        self.z_products()
        self.cosine()
        self.plan()
        # Is the correlation real?
        self.chance_alone()
        self.t_statistic()
        self.why_t()
        self.null_shape()
        self.critical_r()
        self.strength_significance()
        # Where Fisher's z comes from.
        self.spread_depends()
        self.delta_method()
        self.solve_for_g()
        self.stretch()
        self.check_sim()
        self.stabilising()
        self.two_groups()
        # Ranks.
        self.spearman_derived()
        self.ties()
        self.monotone()
        self.kendall_pairs()
        self.normal_links()
        self.which_coefficient()
        # When the test lies.
        self.funnel()
        self.three_times()
        self.false_alarms()
        self.robust_fix()
        # A correct r that misleads.
        self.two_wards()
        self.total_covariance()
        self.restricted_range()
        self.range_why()
        self.two_noisy()
        self.correct_attenuation()
        # Worked example.
        self.worked_question()
        self.worked_test()
        self.worked_interval()
        self.worked_ranks()
        self.worked_report()
        self.to_a_line()
        self.checklist()
        self.closing_slide(
            [
                r"Test $\rho = 0$ with $T = r\sqrt{n-2}/\sqrt{1-r^2}$ on $n-2$ degrees of freedom.",
                r"Fisher's $z$ is chosen to make the variance constant; compare correlations on that scale.",
                r"Spearman is Pearson on ranks; Kendall counts concordant pairs.",
                r"Uncorrelated but dependent data break the $t$ test.",
                r"Groups, a restricted range, and noisy measurements move $r$.",
            ],
            narration=(
                "Here is what to keep. "
                "To ask whether a correlation could be chance, use the t statistic on n minus 2 degrees of "
                "freedom, and remember that significance and strength are different questions. "
                "Fisher's z is the transformation that makes the variance of r constant, and that scale is "
                "where you build intervals and compare two correlations. "
                "Spearman's coefficient is Pearson's on ranks, and Kendall's counts concordant pairs. "
                "Data that are uncorrelated but dependent break the standard test. "
                "And a correct r can still mislead when groups are pooled, when the range is cut, or when "
                "the measurements are noisy. "
                "The next chapter turns a correlation into a line for prediction."
            ),
            stepping_up=(
                r"The postgraduate lecture reads covariance as an inner product, proves when zero correlation "
                r"means independence, and meets measures of dependence that catch what $\rho$ misses."
            ),
            book_section="s-stepping-up",
        )

    # Helpers ---------------------------------------------------------------

    def run_axes(self, width=6.0, height=4.0):
        ax = kit.axes([0, 70, 10], [48, 62, 2], width=width, height=height, x_numbers=[0, 20, 40, 60],
                      y_numbers=[48, 52, 56, 60], x_label=r"\text{km per week}", y_label=r"\text{10 km time (min)}")
        return ax

    def boxed(self, xr, yr, width, height, x_label=None, y_label=None):
        """Axes with hidden axis lines inside a thin frame, for centred data."""
        ax = kit.axes(xr, yr, width=width, height=height)
        ax.x_axis.set_opacity(0)
        ax.y_axis.set_opacity(0)
        box = Rectangle(width=width, height=height, color=th.RULE_STRONG, stroke_width=th.STROKE_HAIRLINE)
        box.move_to(ax.c2p((xr[0] + xr[1]) / 2, (yr[0] + yr[1]) / 2))
        ax.add(box)
        if x_label:
            xl = kit.math_label(x_label, size=th.SIZE_LABEL, color=th.INK_3).next_to(box, DOWN, buff=0.12)
            ax.add(xl)
        if y_label:
            yl = kit.math_label(y_label, size=th.SIZE_LABEL, color=th.INK_3).next_to(box, LEFT, buff=0.12)
            ax.add(yl)
        return ax

    def hist(self, ax, data, edges, color, opacity=0.3):
        w = np.diff(edges)
        h = np.histogram(data, bins=edges)[0] / (len(data) * w)
        return kit.bars(ax, edges, h, color=color, fill_opacity=opacity)

    # Opening ---------------------------------------------------------------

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
                  r"Covariance and its units; the bound $|\rho| \le 1$ and when it is reached; $Y = X^2$; "
                  r"the spread of $r$; Fisher's $z$ interval; attenuation from measurement error.")
        pg = card("Postgraduate lecture", th.tier_color("postgrad"),
                  r"Covariance as an inner product; when zero correlation means independence; mutual "
                  r"information and distance correlation; copulas; partial correlation.")
        me = card("New in this lecture", self.color,
                  r"Testing $\rho = 0$; where Fisher's $z$ comes from; Spearman and Kendall from first "
                  r"principles; when the standard test lies; pooled groups, a cut range, and correcting "
                  r"for noise.", filled=True)
        tallest = max(c[1].height for c in (ug, pg, me)) + 0.6
        for c in (ug, pg, me):
            c[0].stretch_to_fit_height(tallest)
            c[1].align_to(c[0], UP).shift(DOWN * 0.3)
        row = VGroup(ug, pg, me).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        self.place(row)
        with self.narrate(
            "Here is where this lecture sits. "
            "The undergraduate lecture covers covariance and its units, proves that ρ lies between minus 1 "
            "and 1, shows that Y equal to X squared can have zero correlation, and builds Fisher's z interval "
            "and the attenuation formula. "
            "The postgraduate lecture covers the geometry: covariance as an inner product, the bivariate normal, "
            "measures of dependence beyond correlation, copulas, and partial correlation. "
            "This lecture is new material. "
            "It is about using r on real data: deciding whether it could be chance, comparing two of them, "
            "choosing a rank coefficient, and spotting when a correct number misleads. "
            "If Fisher's z or attenuation is new to you, watch the undergraduate slides called Fisher's z "
            "steadies the spread, and Measurement error shrinks correlation, first. "
            "The next two slides rebuild the rest."
        ) as t:
            t.wait_until("The undergraduate lecture covers")
            self.play(FadeIn(ug, shift=UP * 0.1), run_time=0.8)
            t.wait_until("The postgraduate lecture covers")
            self.play(FadeIn(pg, shift=UP * 0.1), run_time=0.8)
            t.wait_until("This lecture is new")
            self.play(FadeIn(me, shift=UP * 0.1), run_time=0.8)

    def z_products(self):
        self.slide("z-products", "r is an average product of z-scores",
                   book_section="s-the-sample-coefficient-as-a-cosine")
        ax = self.run_axes(width=6.2, height=4.2)
        f = kit.formula(r"r = \frac{1}{n-1}\sum_{i=1}^{n} z_{x,i}\, z_{y,i}", size=th.SIZE_MATH_SMALL)
        notes = VGroup(
            kit.prose(r"$z_{x,i} = (x_i - \bar x)/s_x$, and the same for $y$.", size=th.SIZE_SMALL, width=5.2,
                      color=th.INK_3),
            kit.prose(r"9 of the 12 products are negative.", size=th.SIZE_SMALL, width=5.2),
            kit.prose(r"Sum $-8.09$, divided by $11$: \ $r \approx -0.74$.", size=th.SIZE_SMALL, width=5.2,
                      color=self.color),
        ).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        side = VGroup(f, notes).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.7)
        self.place(group)
        dots = kit.scatter(ax, RUN_X, RUN_Y, color=th.INK_3, radius=0.08, opacity=0.9)
        mx = DashedLine(ax.c2p(RUN_X.mean(), 48), ax.c2p(RUN_X.mean(), 62), color=th.INK_4,
                        stroke_width=th.STROKE_HAIRLINE)
        my = DashedLine(ax.c2p(0, RUN_Y.mean()), ax.c2p(70, RUN_Y.mean()), color=th.INK_4,
                        stroke_width=th.STROKE_HAIRLINE)
        colored = VGroup(*[
            Dot(ax.c2p(x, y), radius=0.08, color=(self.color if p > 0 else th.ORANGE))
            for x, y, p in zip(RUN_X, RUN_Y, PRODS)
        ])
        leg = kit.legend([(r"\text{product} > 0", self.color), (r"\text{product} < 0", th.ORANGE)])
        leg.next_to(ax.c2p(42, 61.5), RIGHT, buff=0)
        with self.narrate(
            "Start with a fresh example. "
            "A running club records, for 12 members, the distance each runs in a typical week and their time "
            "for a 10 kilometre race. "
            "Draw a line through the mean of each variable. "
            "Now standardise: subtract each variable's mean and divide by its standard deviation, so every "
            "runner has two z-scores. "
            "Multiply them. "
            "A runner above average on both, or below average on both, gives a positive product. "
            "Here runners who train more tend to run faster, so most products are negative: 9 of the 12. "
            "Add the 12 products and divide by n minus 1, which is 11. "
            "The result is the sample correlation, about −0.74. "
            "So r is an average product of standardised values."
        ) as t:
            self.play(Create(ax), run_time=0.8)
            t.wait_until("A running club")
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in dots], lag_ratio=0.1), run_time=1.4)
            t.wait_until("Draw a line")
            self.play(Create(mx), Create(my), run_time=0.8)
            t.wait_until("Now standardise")
            self.play(Write(f), FadeIn(notes[0]), run_time=1.0)
            t.wait_until("Here runners")
            self.play(Transform(dots, colored), FadeIn(leg), FadeIn(notes[1]), run_time=1.0)
            t.wait_until("The result is")
            self.play(FadeIn(notes[2]), run_time=0.7)

    def cosine(self):
        self.slide("cosine", "r is a cosine, so two points always give ±1",
                   book_section="s-the-sample-coefficient-as-a-cosine")
        f = kit.formula(r"r = \frac{\mathbf{u}^\top\mathbf{v}}{\lVert\mathbf{u}\rVert\,\lVert\mathbf{v}\rVert}"
                        r" = \cos\theta", size=th.SIZE_MATH_SMALL)
        cap = kit.prose(r"$\mathbf{u} = (x_i - \bar x)_i$, \ $\mathbf{v} = (y_i - \bar y)_i$: the centred data.",
                        size=th.SIZE_SMALL, color=th.INK_3, width=5.6)
        # The angle picture.
        ang = np.arccos(R_RUN)
        o = ORIGIN
        u = Arrow(o, o + RIGHT * 2.6, buff=0, color=th.INK_2, stroke_width=4, max_tip_length_to_length_ratio=0.12)
        v = Arrow(o, o + 2.6 * np.array([np.cos(ang), np.sin(ang), 0]), buff=0, color=self.color, stroke_width=4,
                  max_tip_length_to_length_ratio=0.12)
        arc = Arc(radius=0.6, start_angle=0, angle=ang, color=th.ORANGE, stroke_width=3)
        ul = kit.math_label(r"\mathbf{u}", color=th.INK_2).next_to(u.get_end(), DOWN, buff=0.15)
        vl = kit.math_label(r"\mathbf{v}", color=self.color).next_to(v.get_end(), UP, buff=0.15)
        al = kit.math_label(r"\theta \approx 137^\circ", color=th.ORANGE).next_to(arc, UP, buff=0.15)
        pic = VGroup(u, v, arc, ul, vl, al)
        left = VGroup(f, cap, pic).arrange(DOWN, buff=0.45)
        facts = kit.bullets([
            r"$n = 2$: $\mathbf{u} = (a, -a)$ and $\mathbf{v} = (b, -b)$ are parallel, so $r = \pm 1$.",
            r"Centred entries sum to zero: $n - 1$ free directions.",
        ], size=th.SIZE_SMALL, width=5.4, marker_color=self.color, buff=0.4)
        group = VGroup(left, facts).arrange(RIGHT, buff=0.8)
        self.place(group)
        with self.narrate(
            "The same number has a geometric reading. "
            "Stack the 12 centred distances into one vector, u, and the 12 centred times into another, v. "
            "Then r is their dot product divided by both lengths, which is the cosine of the angle between them. "
            "For the runners the angle is about 137 degrees, wider than a right angle, so r is negative. "
            "Two facts follow at once. "
            "With only two points, the centred vectors are a, minus a, and b, minus b, which always lie along "
            "one line, so r is plus or minus 1 for any two distinct points. "
            "A perfect correlation from two observations tells you nothing. "
            "And centring forces the entries of each vector to sum to zero, which leaves n minus 1 free "
            "directions. "
            "That lost direction returns as degrees of freedom in the test that comes next."
        ) as t:
            self.play(Write(f), FadeIn(cap), run_time=1.2)
            t.wait_until("For the runners")
            self.play(GrowArrow(u), GrowArrow(v), FadeIn(ul), FadeIn(vl), run_time=1.0)
            self.play(Create(arc), FadeIn(al), run_time=0.7)
            t.wait_until("With only two")
            self.play(FadeIn(facts[0], shift=RIGHT * 0.15), run_time=0.7)
            t.wait_until("And centring")
            self.play(FadeIn(facts[1], shift=RIGHT * 0.15), run_time=0.7)

    def plan(self):
        self.slide("plan", "Five practical questions", book_section="s-what-you-already-know")
        rows = kit.bullets(
            [
                r"Is a correlation real, or could chance alone produce it?",
                r"Where does Fisher's $z$ come from, and how do you compare two correlations?",
                r"What exactly do Spearman's and Kendall's coefficients measure?",
                r"When does the standard test of $\rho = 0$ lie?",
                r"When does a correctly computed $r$ still mislead?",
            ],
            size=th.SIZE_BODY,
            width=11.5,
            marker_color=self.color,
        )
        foot = kit.prose(r"\textit{The runners return at the end as a worked example.}", size=th.SIZE_SMALL,
                         color=th.INK_3, width=None)
        col = VGroup(rows, foot).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Five practical questions organise the rest of the lecture. "
            "First, is a correlation real, or could chance alone produce it? "
            "Second, where does Fisher's z come from, and how do you compare two correlations? "
            "Third, what exactly do the rank coefficients of Spearman and Kendall measure? "
            "Fourth, when does the standard test lie? "
            "Fifth, when does a correctly computed r still mislead you? "
            "The runners return at the end as a worked example."
        ) as t:
            for row, frag in zip(rows, ["First, is", "Second, where", "Third, what", "Fourth, when", "Fifth, when"]):
                t.wait_until(frag)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("The runners return")
            self.play(FadeIn(foot), run_time=0.6)

    # Is the correlation real? ------------------------------------------------

    def chance_alone(self):
        self.slide("chance-alone", "Could chance alone give r = −0.74?",
                   book_section="s-testing-whether-the-population-correlation-is-zero")
        edges = np.arange(-1, 1.0001, 0.05)
        ax = kit.axes([-1, 1, 0.25], [0, 1.5, 0.5], width=8.0, height=3.8, show_y_axis=False,
                      x_numbers=[-1, -0.5, 0, 0.5, 1], decimals=1, x_label="r")
        side = VGroup(
            kit.prose(r"$20{,}000$ clubs of $12$, distance and time independent.", size=th.SIZE_SMALL,
                      width=3.9, color=th.INK_3),
            kit.prose(r"sd of $r$: $0.30 = 1/\sqrt{11}$", size=th.SIZE_SMALL, width=3.9),
            kit.prose(r"$|r| \ge 0.74$: \ $0.56\%$ of clubs", size=th.SIZE_SMALL, width=3.9, color=th.BAD),
            kit.prose(r"$|r| \ge 0.5$: \ about $1$ in $10$", size=th.SIZE_SMALL, width=3.9, color=th.INK_3),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        bars = self.hist(ax, R_NULL, edges, self.colors[1])
        w = np.diff(edges)
        h = np.histogram(R_NULL, bins=edges)[0] / (len(R_NULL) * w)
        tails = VGroup(*[b for b, lo, hi in zip(bars, edges[:-1], edges[1:]) if hi <= -0.74 + 1e-9 or lo >= 0.74 - 1e-9])
        tails_red = tails.copy().set_fill(th.BAD, opacity=0.6).set_stroke(th.BAD)
        m1 = kit.vline(ax, R_RUN, 1.3, color=th.BAD)
        m2 = kit.vline(ax, -R_RUN, 1.3, color=th.BAD)
        ml = kit.math_label(r"r = -0.74", color=th.BAD).next_to(ax.c2p(R_RUN, 1.3), UP, buff=0.08)
        with self.narrate(
            "Is the runners' correlation real? "
            "Suppose distance and race time were unrelated in the population. "
            "Simulate twenty thousand clubs of 12 runners whose two measurements are independent and normal, "
            "and compute r for each. "
            "The values spread widely, with a standard deviation of about 0.30, which is one over root 11. "
            "Only about 0.56 percent of these clubs give an r at least as far from zero as −0.74. "
            "So chance alone rarely produces a correlation this strong with 12 runners. "
            "But an r of 0.5 or more in size turns up in about 1 club in 10, with no relationship at all."
        ) as t:
            self.play(Create(ax), FadeIn(side[0]), run_time=0.8)
            t.wait_until("Simulate twenty")
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.02), run_time=1.8)
            t.wait_until("The values spread")
            self.play(FadeIn(side[1]), run_time=0.6)
            t.wait_until("Only about")
            self.play(Create(m1), Create(m2), FadeIn(ml), Transform(tails, tails_red), FadeIn(side[2]),
                      run_time=1.0)
            t.wait_until("But an r")
            self.play(FadeIn(side[3]), run_time=0.6)

    def t_statistic(self):
        self.slide("t-statistic", "A t statistic for ρ = 0",
                   book_section="s-testing-whether-the-population-correlation-is-zero")
        f = kit.formula(r"T = \frac{r\sqrt{n-2}}{\sqrt{1-r^2}} \;\sim\; t_{n-2}", size=th.SIZE_MATH_SMALL)
        cond = kit.prose(r"Under $H_0: \rho = 0$, for a random sample from a bivariate normal.",
                         size=th.SIZE_SMALL, width=5.0, color=th.INK_3)
        d = kit.Derivation([
            r"T &= \frac{-0.74\sqrt{10}}{\sqrt{1 - 0.74^2}}",
            r"&\approx -3.43",
            r"p &\approx 0.0064",
        ], size=th.SIZE_MATH_SMALL)
        side = VGroup(f, cond, d).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        ax = kit.axes([-5, 5, 1], [0, 0.42, 0.1], width=6.0, height=3.4, show_y_axis=False,
                      x_numbers=[-4, -2, 0, 2, 4], x_label="t")
        group = VGroup(ax, side).arrange(RIGHT, buff=0.7)
        self.place(group)
        dens = kit.density(ax, lambda v: stats.t.pdf(v, 10), color=self.colors[1])
        lt = kit.tail(ax, dens.curve, -5, T_RUN, color=th.BAD, opacity=0.6)
        rt = kit.tail(ax, dens.curve, -T_RUN, 5, color=th.BAD, opacity=0.6)
        mk = kit.vline(ax, T_RUN, 0.25, color=th.BAD)
        mkl = kit.math_label(r"-3.43", color=th.BAD).next_to(ax.c2p(T_RUN, 0.25), UP, buff=0.08)
        dl = kit.math_label(r"t_{10}", color=self.colors[1]).next_to(ax.c2p(1.2, 0.33), RIGHT, buff=0.1)
        with self.narrate(
            "You do not need a simulation each time. "
            "Under the null hypothesis that ρ is zero, for a random sample from a bivariate normal, the "
            "statistic r times root n minus 2, over root of 1 minus r squared, has a t distribution with "
            "n minus 2 degrees of freedom. "
            "For the runners, n minus 2 is 10, and T is about −3.43. "
            "The two tails beyond 3.43 in size hold a probability of about 0.0064. "
            "That is close to the simulation's 0.56 percent. "
            "The two lost degrees of freedom belong to the fitted line on the next slide: its intercept and its slope."
        ) as t:
            self.play(Write(f), FadeIn(cond), run_time=1.2)
            t.wait_until("For the runners")
            self.play(d.show(0), run_time=0.8)
            self.play(d.show(1), Create(ax), Create(dens.curve), FadeIn(dens.area), FadeIn(dl), run_time=1.0)
            self.play(Create(mk), FadeIn(mkl), run_time=0.6)
            t.wait_until("The two tails")
            self.play(d.show(2), FadeIn(lt), FadeIn(rt), run_time=0.8)

    def why_t(self):
        self.slide("why-t", "Why it is a t: test the slope of a line",
                   book_section="s-testing-whether-the-population-correlation-is-zero")
        d = kit.Derivation([
            r"Y \mid X = x \;&\sim\; N\!\big(\beta_0 + \beta_1 x,\ \sigma_Y^2(1-\rho^2)\big),\quad"
            r"\beta_1 = \rho\,\sigma_Y/\sigma_X",
            r"\hat\beta_1 &= r\sqrt{S_{yy}/S_{xx}},\qquad \text{RSS} = S_{yy}(1-r^2)",
            r"\frac{\hat\beta_1}{\hat\sigma/\sqrt{S_{xx}}} &= \frac{r\sqrt{n-2}}{\sqrt{1-r^2}},"
            r"\qquad \hat\sigma^2 = \frac{\text{RSS}}{n-2}",
        ], size=th.SIZE_MATH_SMALL, buff=0.5)
        steps = VGroup(*[kit.label(s, size=th.SIZE_LABEL, color=th.INK_3) for s in
                         ("1  condition on the x values", "2  rewrite the slope in terms of r",
                          "3  the slope's t statistic is T")])
        for s, line in zip(steps, d.lines):
            s.next_to(line, UP, buff=0.12, aligned_edge=LEFT)
        col = VGroup(*[VGroup(s, l) for s, l in zip(steps, d.lines)]).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        foot = kit.prose(r"Testing $\rho = 0$ is testing $\beta_1 = 0$. \ The RSS identity is in "
                         r"\textit{Fitting a line}; the slope's $t_{n-2}$ is proved in \textit{The linear model}.",
                         size=th.SIZE_LABEL, color=th.INK_3, width=11.5)
        whole = VGroup(col, foot).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        self.place(whole)
        with self.narrate(
            "Why a t distribution? "
            "The argument goes through a fitted line, which is why the next chapter sits beside this one. "
            "Step one: for a bivariate normal pair, Y given X is normal, with a mean that is linear in x and a "
            "variance that does not depend on x. "
            "The slope of that line is ρ times σ Y over σ X, so testing ρ equal to zero is testing a zero slope. "
            "Step two: write the fitted slope and the residual sum of squares in terms of r. "
            "Step three: the slope's usual t statistic then simplifies to exactly T. "
            "Given the x values, it has a t distribution on n minus 2 degrees of freedom. "
            "That distribution is the same whatever the x values were, so it holds without the conditioning too."
        ) as t:
            t.wait_until("Step one")
            self.play(FadeIn(steps[0]), d.show(0), run_time=1.0)
            t.wait_until("Step two")
            self.play(FadeIn(steps[1]), d.show(1), run_time=1.0)
            t.wait_until("Step three")
            self.play(FadeIn(steps[2]), d.show(2), run_time=1.0)
            t.wait_until("That distribution")
            self.play(FadeIn(foot), run_time=0.7)

    def null_shape(self):
        self.slide("null-shape", "Under the null, small samples spread r widely",
                   book_section="s-testing-whether-the-population-correlation-is-zero")
        f = kit.formula(r"f(r) \propto (1 - r^2)^{(n-4)/2}, \quad -1 < r < 1", size=th.SIZE_MATH_SMALL)
        ax = kit.axes([-1, 1, 0.25], [0, 2.2, 0.5], width=8.4, height=3.6, show_y_axis=False,
                      x_numbers=[-1, -0.5, 0, 0.5, 1], decimals=1, x_label="r")
        col = VGroup(f, ax).arrange(DOWN, buff=0.5)
        self.place(col)
        ns = [4, 6, 12, 30]
        cols = [th.ORANGE, th.PURPLE, self.color, th.INK_2]
        curves = [kit.density(ax, lambda v, m=m: null_pdf(v, m), x_range=[-0.999, 0.999], color=c,
                              fill_opacity=0.05) for m, c in zip(ns, cols)]
        labs = [
            kit.math_label(r"n = 4", color=cols[0]).next_to(ax.c2p(-0.92, 0.5), UP, buff=0.1),
            kit.math_label(r"n = 6", color=cols[1]).next_to(ax.c2p(0.6, 0.48), UR, buff=0.05),
            kit.math_label(r"n = 12", color=cols[2]).next_to(ax.c2p(0.38, 0.85), RIGHT, buff=0.12),
            kit.math_label(r"n = 30", color=cols[3]).next_to(ax.c2p(0.16, 1.85), RIGHT, buff=0.12),
        ]
        with self.narrate(
            "Change variables from T back to r, and you get the exact null density of r itself. "
            "It is proportional to 1 minus r squared, raised to the power n minus 4 over 2. "
            "At n equal to 4 the power is zero, so the density is flat. "
            "With four pairs and no relationship at all, every value of r between minus 1 and 1 is equally "
            "likely. "
            "At n equal to 6 the curve is a dome. "
            "At 12 it starts to gather around zero. "
            "Only by 30 is it reasonably tight. "
            "Correlation settles slowly, so small samples produce large values of r by chance far more often "
            "than intuition suggests."
        ) as t:
            self.play(Write(f), Create(ax), run_time=1.0)
            for i, frag in enumerate(["At n equal to 4", "At n equal to 6", "At 12", "Only by 30"]):
                t.wait_until(frag)
                self.play(Create(curves[i].curve), FadeIn(curves[i].area), FadeIn(labs[i]), run_time=0.9)

    def critical_r(self):
        self.slide("critical-r", "The smallest significant r falls slowly with n",
                   book_section="s-testing-whether-the-population-correlation-is-zero")
        ax = kit.axes([0, 100, 10], [0, 1, 0.2], width=7.2, height=3.8, x_numbers=[0, 20, 40, 60, 80, 100],
                      x_label="n", y_label=r"r_{\text{crit}}")
        for v in (0, 0.2, 0.4, 0.6, 0.8, 1.0):
            ax.add(kit.math_label(f"{v:.1f}", size=th.SIZE_LABEL - 2, color=th.INK_3).next_to(ax.c2p(0, v), LEFT,
                                                                                            buff=0.14))
        f = kit.formula(r"r_{\text{crit}} = \frac{t_{n-2,\,0.025}}{\sqrt{n - 2 + t_{n-2,\,0.025}^2}}",
                        size=th.SIZE_MATH_SMALL)
        rows = [[f"${m}$", f"${r_crit(m):.3f}$"] for m in (5, 12, 30, 100)]
        tab = kit.table(rows, header=["$n$", r"$r_{\text{crit}}$"], align="r", size=th.SIZE_SMALL)
        side = VGroup(f, tab).arrange(DOWN, buff=0.5)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.7)
        self.place(group)
        curve = ax.plot(lambda v: r_crit(int(round(v))) if v >= 4 else 1.0, x_range=[4, 100, 1], color=self.color,
                        stroke_width=th.STROKE_CURVE)
        pts = VGroup(*[Dot(ax.c2p(m, r_crit(m)), radius=0.07, color=self.color) for m in (5, 12, 30, 100)])
        with self.narrate(
            "Invert the test, and you get the smallest r in size that is significant at the 5 percent level. "
            "It depends on n alone. "
            "With 5 pairs you need 0.878. "
            "With 12, like the runners, you need 0.576, and the runners' 0.74 clears it. "
            "With 30 you need 0.361, and with a hundred, 0.197. "
            "The curve falls roughly like 2 over root n once n is moderate. "
            "So before you call a correlation from a small study impressive, check it against this curve."
        ) as t:
            self.play(Create(ax), Write(f), run_time=1.0)
            t.wait_until("It depends")
            self.play(Create(curve), FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=1.4)
            t.wait_until("With 5 pairs")
            self.play(FadeIn(pts[0], scale=0.5), FadeIn(VGroup(*tab.cells[1])), run_time=0.6)
            t.wait_until("With 12")
            self.play(FadeIn(pts[1], scale=0.5), FadeIn(VGroup(*tab.cells[2])), run_time=0.6)
            t.wait_until("With 30")
            self.play(FadeIn(pts[2:], scale=0.5), FadeIn(VGroup(*tab.cells[3], *tab.cells[4])), run_time=0.8)

    def strength_significance(self):
        self.slide("strength-significance", "Significance and strength are different questions",
                   book_section="s-testing-whether-the-population-correlation-is-zero")

        def panel(n, r, seed, title, verdict, good):
            x, w = orthonormal(seed, n, 2)
            y = r * x + np.sqrt(1 - r**2) * w
            lim = 3.2
            assert np.abs(x).max() < lim and np.abs(y).max() < lim
            ax = self.boxed([-lim, lim, 1], [-lim, lim, 1], 3.6, 3.6)
            dots = kit.scatter(ax, x, y, color=self.color, radius=0.09 if n < 20 else 0.05, opacity=0.85)
            head = kit.prose(title, size=th.SIZE_SMALL, width=None)
            foot = kit.prose(verdict, size=th.SIZE_SMALL, width=None, color=th.GOOD if good else th.BAD)
            return VGroup(head, VGroup(ax, dots), foot).arrange(DOWN, buff=0.25), dots

        a, da = panel(5, 0.85, 3308, r"$n = 5$, \ $r = 0.85$", r"$p = 0.068$: not significant", False)
        b, db = panel(100, 0.20, 3312, r"$n = 100$, \ $r = 0.20$", r"$p = 0.046$: significant", True)
        row = VGroup(a, b).arrange(RIGHT, buff=1.4)
        self.place(row)
        with self.narrate(
            "Here is the trap the critical values set. "
            "On the left, five pairs with r equal to 0.85: a steep, tight-looking pattern. "
            "Its p-value is about 0.068, so at the 5 percent level it is not significant. "
            "On the right, a hundred pairs with r equal to 0.2: a cloud with barely any tilt. "
            "Its p-value is about 0.046, so it is significant. "
            "Significance asks whether ρ could be zero. "
            "Strength asks how large ρ is. "
            "A large sample can detect a weak relationship, and a small one can miss a strong one, so report r "
            "with an interval, not a p-value alone."
        ) as t:
            t.wait_until("On the left")
            self.play(FadeIn(a[0]), FadeIn(a[1][0]), LaggedStart(*[FadeIn(d, scale=0.5) for d in da], lag_ratio=0.1),
                      run_time=1.0)
            t.wait_until("Its p-value is about 0.068")
            self.play(FadeIn(a[2]), run_time=0.6)
            t.wait_until("On the right")
            self.play(FadeIn(b[0]), FadeIn(b[1][0]), LaggedStart(*[FadeIn(d) for d in db], lag_ratio=0.01),
                      run_time=1.2)
            t.wait_until("Its p-value is about 0.046")
            self.play(FadeIn(b[2]), run_time=0.6)

    # Where Fisher's z comes from ---------------------------------------------

    def spread_depends(self):
        self.slide("spread-depends", "The spread of r depends on ρ",
                   book_section="s-where-fisher-s-transformation-comes-from")
        ax = kit.axes([-1, 1, 0.25], [0, 0.25, 0.05], width=7.4, height=3.8, x_numbers=[-1, -0.5, 0, 0.5, 1],
                      y_numbers=[0, 0.1, 0.2], decimals=1, x_label=r"\rho", y_label=r"\operatorname{sd}(r)")
        f = kit.formula(r"\sqrt{n}\,(r - \rho) \xrightarrow{d} N\!\big(0,\ (1-\rho^2)^2\big)",
                        size=th.SIZE_MATH_SMALL)
        notes = VGroup(
            kit.prose(r"So $\operatorname{sd}(r) \approx (1-\rho^2)/\sqrt{n}$.", size=th.SIZE_SMALL, width=4.6),
            kit.prose(r"Simulated, $n = 20$: \ $0.177$ at $\rho = 0.5$, \ $0.049$ at $\rho = 0.9$.",
                      size=th.SIZE_SMALL, width=4.6, color=th.INK_3),
        ).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        side = VGroup(f, notes).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        curve = ax.plot(lambda v: (1 - v**2) / np.sqrt(20), x_range=[-1, 1, 0.01], color=self.color,
                        stroke_width=th.STROKE_CURVE)
        cl = kit.math_label(r"n = 20", color=self.color).next_to(ax.c2p(0.3, (1 - 0.09) / np.sqrt(20)), UR, buff=0.1)
        sims = VGroup(Dot(ax.c2p(0.5, R5.std()), radius=0.08, color=th.ORANGE),
                      Dot(ax.c2p(0.9, R9.std()), radius=0.08, color=th.ORANGE))
        with self.narrate(
            "Fisher's z exists because the spread of r depends on the thing you are estimating. "
            "For bivariate normal data, root n times r minus ρ tends to a normal distribution with variance 1 "
            "minus ρ squared, all squared. "
            "The postgraduate deep dive proves it. "
            "So the standard deviation of r is about 1 minus ρ squared, over root n. "
            "It is largest at ρ equal to zero and collapses to nothing near plus or minus 1. "
            "Simulations at n equal to 20 sit close to the curve, a little above it: 0.177 at ρ equal to 0.5, "
            "and 0.049 at 0.9. "
            "An interval built from r directly would need the very ρ you do not know."
        ) as t:
            self.play(Create(ax), Write(f), run_time=1.0)
            t.wait_until("So the standard")
            self.play(Create(curve), FadeIn(cl), FadeIn(notes[0]), run_time=1.2)
            t.wait_until("Simulations at")
            self.play(FadeIn(sims, scale=0.5), FadeIn(notes[1]), run_time=0.8)

    def delta_method(self):
        self.slide("delta-method", "A smooth function rescales a small spread",
                   book_section="s-where-fisher-s-transformation-comes-from")
        ax = kit.axes([0, 1, 0.1], [0, 1.8, 0.2], width=6.0, height=4.4, x_numbers=[0, 0.5, 1], decimals=1,
                      x_label="r", y_label="g(r)")
        f = kit.formula(r"g(r) \approx g(\rho) + g'(\rho)(r - \rho)", size=th.SIZE_MATH_SMALL)
        f2 = kit.formula(r"\operatorname{sd}\big(g(r)\big) \approx |g'(\rho)|\,\operatorname{sd}(r)",
                         size=th.SIZE_MATH_SMALL, color=self.color)
        note = kit.prose(r"The delta method: \textit{Large samples} develops it.", size=th.SIZE_SMALL,
                         color=th.INK_3, width=5.0)
        side = VGroup(f, f2, note).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.7)
        self.place(group)
        g = np.arctanh
        curve = ax.plot(lambda v: float(g(v)), x_range=[0, 0.94, 0.005], color=th.INK_2,
                        stroke_width=th.STROKE_CURVE)
        rho, h = 0.5, 0.12
        slope = 1 / (1 - rho**2)
        tan = Line(ax.c2p(rho - 0.35, g(rho) - 0.35 * slope), ax.c2p(rho + 0.35, g(rho) + 0.35 * slope),
                   color=th.ORANGE, stroke_width=3)
        xb = Line(ax.c2p(rho - h, 0), ax.c2p(rho + h, 0), color=self.color, stroke_width=8)
        yb = Line(ax.c2p(0, g(rho) - h * slope), ax.c2p(0, g(rho) + h * slope), color=self.color,
                  stroke_width=8)
        guides = VGroup(*[
            DashedLine(ax.c2p(v, 0), ax.c2p(v, g(rho) + (v - rho) * slope), color=th.INK_4,
                       stroke_width=th.STROKE_HAIRLINE) for v in (rho - h, rho + h)
        ], *[
            DashedLine(ax.c2p(v, g(rho) + (v - rho) * slope), ax.c2p(0, g(rho) + (v - rho) * slope),
                       color=th.INK_4, stroke_width=th.STROKE_HAIRLINE) for v in (rho - h, rho + h)
        ])
        with self.narrate(
            "The tool is the delta method, which the chapter on large samples develops. "
            "Near ρ, a smooth function g is close to its tangent line. "
            "So a small spread of r around ρ becomes a spread of g of r around g of ρ, stretched by the slope "
            "of the tangent. "
            "The standard deviation of g of r is about the size of g prime of ρ, times the standard deviation "
            "of r. "
            "Where g is steep, it widens the spread; where g is flat, it narrows it. "
            "That suggests a plan: choose g steep exactly where r is crowded."
        ) as t:
            self.play(Create(ax), Create(curve), run_time=1.0)
            t.wait_until("Near ρ")
            self.play(Create(tan), Write(f), run_time=1.0)
            t.wait_until("So a small")
            self.play(Create(xb), run_time=0.6)
            self.play(Create(guides), run_time=0.8)
            self.play(Create(yb), run_time=0.6)
            t.wait_until("The standard deviation of g")
            self.play(Write(f2), run_time=1.0)
            t.wait_until("That suggests")
            self.play(FadeIn(note), run_time=0.6)

    def solve_for_g(self):
        self.slide("solve-for-g", "Choose g to make the variance constant",
                   book_section="s-where-fisher-s-transformation-comes-from")
        d = kit.Derivation([
            r"\operatorname{sd}\big(g(r)\big) &\approx |g'(\rho)|\,\frac{1-\rho^2}{\sqrt n}",
            r"g'(\rho) &= \frac{1}{1-\rho^2} = \frac12\Big[\frac{1}{1-\rho} + \frac{1}{1+\rho}\Big]",
            r"g(\rho) &= \frac12 \ln\frac{1+\rho}{1-\rho} = \operatorname{arctanh}(\rho)",
            r"\operatorname{Var}(z) &\approx \frac1n \quad\text{(Fisher's finer version: } \tfrac{1}{n-3}\text{)}",
        ], size=th.SIZE_MATH_SMALL, buff=0.4)
        self.place(d)
        with self.narrate(
            "Now run the plan. "
            "Put the spread of r into the delta method. "
            "To make the result free of ρ, choose g prime of ρ to be 1 over 1 minus ρ squared. "
            "Partial fractions split that into a half of 1 over 1 minus ρ, plus 1 over 1 plus ρ. "
            "Integrate, and g is a half the log of 1 plus ρ over 1 minus ρ: the inverse hyperbolic tangent. "
            "That is Fisher's z, and its variance is about 1 over n whatever ρ is. "
            "Fisher expanded the exact distribution of r to get the finer value, 1 over n minus 3. "
            "A transformation chosen this way is called variance stabilising."
        ) as t:
            t.wait_until("Put the spread")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("To make the result")
            self.play(d.show(1), run_time=1.2)
            t.wait_until("Integrate")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("That is Fisher's")
            self.play(d.show(3), run_time=1.0)

    def stretch(self):
        self.slide("stretch", "z stretches the crowded ends",
                   book_section="s-where-fisher-s-transformation-comes-from")
        ax = kit.axes([-1, 1, 0.25], [-2.6, 2.6, 0.5], width=6.2, height=4.6, x_numbers=[-1, -0.5, 0, 0.5, 1],
                      decimals=1, x_label="r")
        ax.x_axis.set_opacity(0)
        ax.y_axis.set_opacity(0)
        frame = VGroup(
            Line(ax.c2p(-1, -2.6), ax.c2p(1, -2.6), color=th.INK_3, stroke_width=th.STROKE_AXIS),
            Line(ax.c2p(-1, -2.6), ax.c2p(-1, 2.6), color=th.INK_3, stroke_width=th.STROKE_AXIS),
        )
        for v in (-2, -1, 0, 1, 2):
            frame.add(kit.math_label(str(v), size=th.SIZE_LABEL - 2, color=th.INK_3).next_to(ax.c2p(-1, v), LEFT,
                                                                                             buff=0.14))
        frame.add(kit.math_label("z", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax.c2p(-1, 2.6), UP, buff=0.15))
        ax.add(frame)
        notes = VGroup(
            kit.prose(r"Equal steps of $0.5$ in $z$ \ldots", size=th.SIZE_SMALL, width=4.6),
            kit.prose(r"\ldots are wide steps in $r$ near $0$ and narrow ones near $\pm 1$.", size=th.SIZE_SMALL,
                      width=4.6),
            kit.prose(r"Back-transform with $\tanh$: intervals for $\rho$ come out lopsided near $\pm 1$, as they "
                      r"should.", size=th.SIZE_SMALL, width=4.6, color=th.INK_3),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        group = VGroup(ax, notes).arrange(RIGHT, buff=0.7)
        self.place(group)
        curve = ax.plot(lambda v: float(np.arctanh(v)), x_range=[-0.989, 0.989, 0.002], color=self.color,
                        stroke_width=th.STROKE_CURVE)
        levels = np.arange(-2.5, 2.51, 0.5)
        hs = VGroup(*[DashedLine(ax.c2p(-1, z), ax.c2p(np.tanh(z), z), color=th.INK_4,
                                 stroke_width=th.STROKE_HAIRLINE) for z in levels])
        vs = VGroup(*[DashedLine(ax.c2p(np.tanh(z), z), ax.c2p(np.tanh(z), -2.6), color=th.ORANGE,
                                 stroke_width=2) for z in levels])
        ticks = VGroup(*[Dot(ax.c2p(np.tanh(z), -2.6), radius=0.05, color=th.ORANGE) for z in levels])
        with self.narrate(
            "Here is what the transformation does to the scale. "
            "The curve is z equal to arctanh of r. "
            "Take equal steps of 0.5 on the z scale. "
            "Follow them across to the curve and down to the r axis. "
            "Near zero the steps in r are wide. "
            "Near plus or minus 1 they crowd together. "
            "That is exactly where r itself is crowded, so on the z scale every value of ρ gets the same spread. "
            "When you map an interval back with the hyperbolic tangent, it comes out lopsided near the ends, "
            "which is the honest shape."
        ) as t:
            self.play(Create(ax), run_time=0.8)
            t.wait_until("The curve is")
            self.play(Create(curve), run_time=1.2)
            t.wait_until("Take equal steps")
            self.play(Create(hs), FadeIn(notes[0]), run_time=1.0)
            t.wait_until("Follow them")
            self.play(Create(vs), FadeIn(ticks), run_time=1.2)
            t.wait_until("Near zero")
            self.play(FadeIn(notes[1]), run_time=0.7)
            t.wait_until("When you map")
            self.play(FadeIn(notes[2]), run_time=0.7)

    def check_sim(self):
        self.slide("check-sim", "A simulation checks the claims",
                   book_section="s-where-fisher-s-transformation-comes-from")
        er = np.arange(-0.2, 1.0001, 0.025)
        ez = np.arange(-0.6, 1.8001, 0.05)
        axr = kit.axes([-0.2, 1, 0.2], [0, 2.6, 0.5], width=4.6, height=2.5, show_y_axis=False,
                       x_numbers=[0, 0.5, 1], decimals=1, x_label="r")
        axz = kit.axes([-0.6, 1.8, 0.2], [0, 1.8, 0.5], width=4.6, height=2.5, show_y_axis=False,
                       x_numbers=[0, 0.5, 1, 1.5], decimals=1, x_label="z")
        plots = VGroup(axr, axz).arrange(RIGHT, buff=1.0)
        rows = [
            [r"$0.5$", f"${SKEW['r5']:.2f}$", f"${SKEW['z5']:.2f}$", f"${V5:.2f}$"],
            [r"$0.9$", f"${SKEW['r9']:.2f}$", f"${SKEW['z9']:.2f}$", f"${V9:.2f}$"],
        ]
        tab = kit.table(rows, header=[r"$\rho$", r"skewness of $r$", r"skewness of $z$", r"$(n-3)\operatorname{Var}(z)$"],
                        align="r", size=th.SIZE_SMALL)
        col = VGroup(plots, tab).arrange(DOWN, buff=0.5)
        self.place(col)
        br = self.hist(axr, R5, er, self.colors[1])
        bz = self.hist(axz, Z5, ez, self.color)
        nz = axz.plot(lambda v: stats.norm.pdf(v, np.arctanh(0.5) + 0.5 / 38, 1 / np.sqrt(17)), x_range=[-0.6, 1.8, 0.01],
                      color=th.INK_2, stroke_width=2.5)
        cap_r = kit.math_label(r"\rho = 0.5,\ n = 20", color=self.colors[1]).next_to(axr.c2p(-0.2, 2.6), RIGHT,
                                                                                    buff=0.05)
        with self.narrate(
            "A simulation checks every claim. "
            "Take a hundred thousand samples of 20 pairs with ρ equal to 0.5. "
            "The histogram of r leans to the left, with skewness about −0.64. "
            "Transform each value to z, and the histogram becomes symmetric, matching a normal curve. "
            "Its mean, 0.565, sits a little above arctanh of 0.5, as Fisher's bias term, ρ over 2 times n "
            "minus 1, predicts. "
            "And n minus 3 times its variance is 0.99, close to 1. "
            "Repeat at ρ equal to 0.9. "
            "Now r is badly skewed, about −1.47, yet z stays symmetric, and the scaled variance is still "
            "0.97. "
            "That stability is the reason to work on the z scale."
        ) as t:
            self.play(Create(axr), FadeIn(cap_r), run_time=0.6)
            t.wait_until("The histogram of r")
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in br], lag_ratio=0.02), run_time=1.4)
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.6)
            t.wait_until("Transform each")
            self.play(Create(axz), LaggedStart(*[GrowFromEdge(b, DOWN) for b in bz], lag_ratio=0.02), run_time=1.4)
            self.play(Create(nz), run_time=0.8)
            t.wait_until("And n minus 3")
            self.play(FadeIn(VGroup(*tab.cells[1])), run_time=0.6)
            t.wait_until("Now r is badly")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.6)

    def stabilising(self):
        self.slide("stabilising", "The same trick for other statistics",
                   book_section="s-where-fisher-s-transformation-comes-from")
        rows = [
            [r"sample correlation $r$", r"$(1-\rho^2)^2/n$", r"$\operatorname{arctanh}(r)$"],
            [r"proportion $\hat p$", r"$p(1-p)/n$", r"$\arcsin\sqrt{\hat p}$"],
            [r"Poisson count $X$", r"$\lambda$", r"$\sqrt{X}$"],
        ]
        tab = kit.table(rows, header=["statistic", "variance", "stabilising transform"], size=th.SIZE_SMALL,
                        col_gap=0.9)
        rule = kit.callout("result", r"Choose $g' \propto 1/\operatorname{sd}$: then "
                           r"$\operatorname{sd}(g) \approx$ constant.", self.tier, title="The recipe", width=8.0)
        col = VGroup(tab, rule).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "The recipe is general. "
            "When a statistic's standard deviation depends on its own parameter, choose g with a slope "
            "proportional to one over that standard deviation. "
            "For the correlation, that gives arctanh. "
            "For a sample proportion, whose variance is p times 1 minus p over n, it gives the arcsine of the "
            "square root. "
            "For a Poisson count, whose variance equals its mean, it gives the square root. "
            "Each one puts the statistic on a scale where a plus or minus 1.96 interval makes sense."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(rule), run_time=0.8)
            for i, frag in enumerate(["For the correlation", "For a sample proportion", "For a Poisson"]):
                t.wait_until(frag)
                self.play(FadeIn(VGroup(*tab.cells[i + 1])), run_time=0.6)

    def two_groups(self):
        self.slide("two-groups", "Comparing two correlations on the z scale",
                   book_section="s-where-fisher-s-transformation-comes-from")
        d = kit.Derivation([
            r"z_1 &= \operatorname{arctanh}(0.62) \approx 0.725, \quad z_2 = \operatorname{arctanh}(0.41) \approx 0.436",
            r"Z &= \frac{z_1 - z_2}{\sqrt{1/(n_1-3) + 1/(n_2-3)}} = \frac{0.289}{0.225} \approx 1.28",
            r"p &\approx 0.20",
        ], size=th.SIZE_MATH_SMALL, buff=0.4)
        ax = kit.axes([0, 1.2, 0.1], [0, 1, 1], width=9.0, height=1.4, show_y_axis=False,
                      x_numbers=[0, 0.2, 0.4, 0.6, 0.8, 1.0, 1.2], decimals=1, x_label="z")
        col = VGroup(d, ax).arrange(DOWN, buff=0.6)
        self.place(col)

        def bar(z, n, y, color, lab):
            h = Z95 / np.sqrt(n - 3)
            ln = Line(ax.c2p(z - h, y), ax.c2p(z + h, y), color=color, stroke_width=6)
            dt = Dot(ax.c2p(z, y), radius=0.08, color=color)
            tx = kit.math_label(lab, color=color).next_to(ln, RIGHT, buff=0.2)
            return VGroup(ln, dt, tx)

        b1 = bar(Z1, 40, 0.7, self.color, r"\text{boys},\ n = 40")
        b2 = bar(Z2, 45, 0.3, th.ORANGE, r"\text{girls},\ n = 45")
        with self.narrate(
            "The stable variance pays off most when you compare two correlations. "
            "Study time and marks correlate at 0.62 in a sample of 40 boys, and at 0.41 in an independent "
            "sample of 45 girls. "
            "On the r scale you cannot compare them directly, because their variances differ and depend on the "
            "unknown ρ. "
            "On the z scale they are 0.725 and 0.436, each with a known variance. "
            "The samples are independent, so the variance of the difference is the sum. "
            "The difference, 0.289, over its standard error, 0.225, is about 1.28. "
            "The two-sided p-value is about 0.20. "
            "A gap of 0.21 in r looks large, but samples this size cannot tell it from chance."
        ) as t:
            self.play(Create(ax), run_time=0.6)
            t.wait_until("On the z scale")
            self.play(d.show(0), FadeIn(b1), FadeIn(b2), run_time=1.2)
            t.wait_until("The difference")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("The two-sided")
            self.play(d.show(2), run_time=0.8)

    # Ranks -------------------------------------------------------------------

    def spearman_derived(self):
        self.slide("spearman-derived", "Spearman's formula is Pearson's on ranks",
                   book_section="s-spearman-and-kendall-from-first-principles")
        d = kit.Derivation([
            r"\textstyle\sum R_i &= \tfrac{n(n+1)}{2}, \qquad \textstyle\sum R_i^2 = \tfrac{n(n+1)(2n+1)}{6}",
            r"S_{RR} &= \textstyle\sum R_i^2 - n\big(\tfrac{n+1}{2}\big)^2 = \tfrac{n(n^2-1)}{12} = S_{QQ}",
            r"\textstyle\sum d_i^2 &= S_{RR} + S_{QQ} - 2S_{RQ}, \qquad d_i = R_i - Q_i",
            r"r_s &= \frac{S_{RQ}}{\sqrt{S_{RR}S_{QQ}}} = 1 - \frac{6\sum d_i^2}{n(n^2-1)}",
        ], size=th.SIZE_MATH_SMALL, buff=0.4)
        self.place(d)
        with self.narrate(
            "Spearman's coefficient has a shortcut formula, and here is where it comes from. "
            "Replace each x by its rank R, and each y by its rank Q. "
            "With no ties, each set of ranks is a rearrangement of 1 to n, so its sum and its sum of squares "
            "are fixed. "
            "That fixes the sum of squared deviations of the ranks: n times n squared minus 1, over 12, the "
            "same for both. "
            "Write d for the difference of the two ranks. "
            "Because both rank sets share a mean, the sum of d squared splits into the two sums of squares "
            "minus twice the cross term. "
            "Solve for the cross term and put it into Pearson's formula. "
            "Out comes 1 minus 6 times the sum of d squared, over n times n squared minus 1. "
            "So Spearman's coefficient is exactly Pearson's r computed on the ranks."
        ) as t:
            t.wait_until("With no ties")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("That fixes")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("Because both")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("Out comes")
            self.play(d.show(3), run_time=1.0)

    def ties(self):
        self.slide("ties", "Ties break the shortcut", book_section="s-spearman-and-kendall-from-first-principles")
        rx = [1, 2, 3, 4, 5, 6]
        yv = [3, 3, 1, 5, 5, 5]
        ry = stats.rankdata(yv)
        dd = np.array(rx) - ry
        fmt = lambda v: f"${v:g}$"
        rows = [["rank of $x$", *[fmt(v) for v in rx]], ["$y$", *[fmt(v) for v in yv]],
                ["rank of $y$", *[fmt(v) for v in ry]], ["$d^2$", *[fmt(v) for v in dd**2]]]
        tab = kit.table(rows, align=["l"] + ["r"] * 6, size=th.SIZE_SMALL, col_gap=0.55)
        shortcut = 1 - 6 * (dd**2).sum() / (6 * 35)
        exact = np.corrcoef(rx, ry)[0, 1]
        close(shortcut, 0.757, 0.0005)
        close(exact, 0.741, 0.0005)
        res = VGroup(
            kit.prose(r"Shortcut: $1 - 6(8.5)/210 \approx 0.757$", size=th.SIZE_SMALL, width=None, color=th.BAD),
            kit.prose(r"Pearson on the ranks: $0.741$", size=th.SIZE_SMALL, width=None, color=self.color),
            kit.prose(r"With ties, $S_{QQ} = 15$, not $n(n^2-1)/12 = 17.5$.", size=th.SIZE_SMALL, width=None,
                      color=th.INK_3),
        ).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        col = VGroup(tab, res).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "The derivation needed one assumption: no ties. "
            "Here six judges' scores for y include two 3s and three 5s. "
            "Tied values share the average of the ranks they occupy, so the two 3s each get 2.5, and the three "
            "5s each get 5. "
            "The shortcut formula gives about 0.757. "
            "Pearson's r on the same ranks gives 0.741. "
            "They disagree because averaged ranks have less spread: the sum of squares is 15, not 17.5. "
            "With ties, compute Pearson's r on the ranks directly."
        ) as t:
            self.play(FadeIn(VGroup(*tab.cells[0])), FadeIn(VGroup(*tab.cells[1])), FadeIn(tab.rules), run_time=0.8)
            t.wait_until("Tied values")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.7)
            t.wait_until("The shortcut")
            self.play(FadeIn(VGroup(*tab.cells[3])), FadeIn(res[0]), run_time=0.8)
            t.wait_until("Pearson's r on the same")
            self.play(FadeIn(res[1]), run_time=0.6)
            t.wait_until("They disagree")
            self.play(FadeIn(res[2]), run_time=0.6)

    def monotone(self):
        self.slide("monotone", "Ranks ignore any increasing transformation",
                   book_section="s-spearman-and-kendall-from-first-principles")
        g = kit.rng(3310)
        x = np.sort(g.standard_normal(60))
        x = x[np.abs(x) < 2.4]
        y = np.exp(x)
        ax1 = kit.axes([-2.5, 2.5, 1], [0, 12, 2], width=4.6, height=3.6, x_numbers=[-2, 0, 2], y_numbers=[0, 5, 10],
                       x_label="X", y_label="Y = e^X")
        m = len(x)
        ax2 = kit.axes([0, m + 1, 10], [0, m + 1, 10], width=3.6, height=3.6, x_label=r"\text{rank of }X",
                       y_label=r"\text{rank of }Y")
        plots = VGroup(ax1, ax2).arrange(RIGHT, buff=1.0)
        fs = VGroup(
            kit.formula(r"\rho = \frac{1}{\sqrt{e-1}} \approx 0.76", size=th.SIZE_MATH_SMALL, color=th.ORANGE),
            kit.formula(r"\rho_S = \operatorname{Corr}\big(F_X(X), F_Y(Y)\big) = 1", size=th.SIZE_MATH_SMALL,
                        color=self.color),
        ).arrange(RIGHT, buff=0.8)
        col = VGroup(plots, fs).arrange(DOWN, buff=0.5)
        self.place(col)
        d1 = kit.scatter(ax1, x, y, color=th.ORANGE, radius=0.06)
        d2 = kit.scatter(ax2, np.arange(1, m + 1), np.arange(1, m + 1), color=self.color, radius=0.05)
        with self.narrate(
            "Ranking does more than resist outliers. "
            "Let X be standard normal, and let Y be e^X. "
            "The relationship is perfectly increasing, but it curves. "
            "Pearson's ρ works out to 1 over the root of e minus 1, about 0.76: it reports that the points are "
            "not on a straight line. "
            "Now rank both variables. "
            "Every increasing function keeps the order, so the ranks fall on a perfect line. "
            "In the population, Spearman's ρ is the correlation of F of X with F of Y, the two variables "
            "after each is made uniform. "
            "Here it is exactly 1. "
            "Spearman's coefficient measures how monotone a relationship is, not how straight."
        ) as t:
            self.play(Create(ax1), run_time=0.6)
            t.wait_until("The relationship")
            self.play(LaggedStart(*[FadeIn(dt, scale=0.5) for dt in d1], lag_ratio=0.03), run_time=1.2)
            t.wait_until("Pearson's ρ")
            self.play(Write(fs[0]), run_time=0.8)
            t.wait_until("Now rank")
            self.play(Create(ax2), LaggedStart(*[FadeIn(dt, scale=0.5) for dt in d2], lag_ratio=0.03), run_time=1.2)
            t.wait_until("In the population")
            self.play(Write(fs[1]), run_time=1.0)

    def kendall_pairs(self):
        self.slide("kendall-pairs", "Kendall's τ counts pairs that agree",
                   book_section="s-spearman-and-kendall-from-first-principles")
        px = [1, 2, 3, 4, 5]
        py = [2, 1, 4, 5, 3]
        ax = kit.axes([0, 6, 1], [0, 6, 1], width=4.6, height=4.6, x_numbers=[1, 2, 3, 4, 5],
                      y_numbers=[1, 2, 3, 4, 5], x_label="x", y_label="y")
        f = kit.formula(r"\tau = \frac{C - D}{\binom{n}{2}} = \frac{7 - 3}{10} = 0.4", size=th.SIZE_MATH_SMALL)
        notes = VGroup(
            kit.prose(r"Concordant: $(x_i - x_j)(y_i - y_j) > 0$.", size=th.SIZE_SMALL, width=5.4, color=th.GOOD),
            kit.prose(r"Discordant: $(x_i - x_j)(y_i - y_j) < 0$.", size=th.SIZE_SMALL, width=5.4, color=th.BAD),
            kit.prose(r"Population: $\tau = P(\text{concordant}) - P(\text{discordant})$.", size=th.SIZE_SMALL,
                      width=5.4),
            kit.prose(r"Spearman on the same five points: $0.6$.", size=th.SIZE_SMALL, width=5.4, color=th.INK_3),
        ).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        side = VGroup(notes[:2], f, notes[2:]).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.8)
        self.place(group)
        segs_c, segs_d = VGroup(), VGroup()
        for i in range(5):
            for j in range(i + 1, 5):
                s = (px[i] - px[j]) * (py[i] - py[j])
                ln = Line(ax.c2p(px[i], py[i]), ax.c2p(px[j], py[j]), stroke_width=2.5,
                          color=th.GOOD if s > 0 else th.BAD, stroke_opacity=0.7)
                (segs_c if s > 0 else segs_d).add(ln)
        assert len(segs_c) == 7 and len(segs_d) == 3
        dots = VGroup(*[Dot(ax.c2p(a, b), radius=0.1, color=th.INK) for a, b in zip(px, py)])
        with self.narrate(
            "Kendall's coefficient looks at pairs of individuals. "
            "Take two points. "
            "If the one with the larger x also has the larger y, the pair is concordant. "
            "If it has the smaller y, the pair is discordant. "
            "Five points make 10 pairs. "
            "Here 7 are concordant, drawn rising, and 3 are discordant. "
            "Kendall's τ is the number concordant minus the number discordant, over the number of pairs: 0.4. "
            "In the population, τ is the probability that a random pair is concordant, minus the probability "
            "that it is discordant. "
            "So τ equal to 0.4 means a random pair is 40 percentage points more likely to be ordered the same "
            "way on both variables than the opposite way. "
            "Spearman's coefficient on the same points is 0.6, so the two coefficients live on different scales."
        ) as t:
            self.play(Create(ax), FadeIn(dots), run_time=0.8)
            t.wait_until("If the one")
            self.play(Create(segs_c), FadeIn(notes[0]), run_time=1.2)
            t.wait_until("If it has")
            self.play(Create(segs_d), FadeIn(notes[1]), run_time=1.0)
            t.wait_until("Kendall's τ is")
            self.play(Write(f), run_time=1.0)
            t.wait_until("In the population")
            self.play(FadeIn(notes[2]), run_time=0.6)
            t.wait_until("Spearman's coefficient on")
            self.play(FadeIn(notes[3]), run_time=0.6)

    def normal_links(self):
        self.slide("normal-links", "Under normality, all three are tied to ρ",
                   book_section="s-spearman-and-kendall-from-first-principles")
        ax = kit.axes([0, 1, 0.1], [0, 1, 0.1], width=5.0, height=4.4, x_numbers=[0, 0.5, 1],
                      y_numbers=[0, 0.5, 1], decimals=1, x_label=r"\rho", y_label=r"\text{coefficient}")
        fs = VGroup(
            kit.formula(r"\rho_S = \tfrac{6}{\pi}\arcsin(\rho/2)", size=th.SIZE_MATH_SMALL, color=th.ORANGE),
            kit.formula(r"\tau = \tfrac{2}{\pi}\arcsin\rho", size=th.SIZE_MATH_SMALL, color=th.PURPLE),
            kit.prose(r"At $\rho = 0.5$: \ $\rho_S \approx 0.48$, \ $\tau \approx 0.33$.", size=th.SIZE_SMALL,
                      width=5.0),
            kit.prose(r"Compare a $\tau$ only with another $\tau$.", size=th.SIZE_SMALL, width=5.0,
                      color=th.INK_3),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(ax, fs).arrange(RIGHT, buff=0.8)
        self.place(group)
        idl = ax.plot(lambda v: v, x_range=[0, 1, 0.01], color=th.INK_4, stroke_width=2.5)
        cs = ax.plot(lambda v: 6 / np.pi * np.arcsin(v / 2), x_range=[0, 1, 0.01], color=th.ORANGE,
                     stroke_width=th.STROKE_CURVE)
        ct = ax.plot(lambda v: 2 / np.pi * np.arcsin(v), x_range=[0, 1, 0.005], color=th.PURPLE,
                     stroke_width=th.STROKE_CURVE)
        il = kit.math_label(r"\rho", color=th.INK_4).next_to(ax.c2p(0.25, 0.25), UL, buff=0.08)
        mk = VGroup(Dot(ax.c2p(0.5, 6 / np.pi * np.arcsin(0.25)), radius=0.07, color=th.ORANGE),
                    Dot(ax.c2p(0.5, 1 / 3), radius=0.07, color=th.PURPLE),
                    DashedLine(ax.c2p(0.5, 0), ax.c2p(0.5, 0.5), color=th.INK_4, stroke_width=th.STROKE_HAIRLINE))
        with self.narrate(
            "For bivariate normal data the three coefficients are tied together. "
            "Spearman's ρ is 6 over pi times the arcsine of ρ over 2, which hugs ρ closely. "
            "Kendall's τ is 2 over pi times the arcsine of ρ, which sits well below it. "
            "At ρ equal to 0.5, Spearman's is about 0.48 and Kendall's about 0.33. "
            "The postgraduate deep dive proves both formulas. "
            "These formulas belong to the bivariate normal. "
            "For other distributions the links change, so do not convert one coefficient into another "
            "unless the data look close to normal. "
            "The practical lesson: for normal data, a τ of 0.33 is not weaker than a Pearson r of 0.5. "
            "Compare a τ only with another τ."
        ) as t:
            self.play(Create(ax), Create(idl), FadeIn(il), run_time=0.8)
            t.wait_until("Spearman's ρ is")
            self.play(Create(cs), Write(fs[0]), run_time=1.0)
            t.wait_until("Kendall's τ is")
            self.play(Create(ct), Write(fs[1]), run_time=1.0)
            t.wait_until("At ρ equal")
            self.play(FadeIn(mk), FadeIn(fs[2]), run_time=0.7)
            t.wait_until("Compare a τ")
            self.play(FadeIn(fs[3]), run_time=0.6)

    def which_coefficient(self):
        self.slide("which-coefficient", "Which coefficient answers your question",
                   book_section="s-spearman-and-kendall-from-first-principles")
        rows = [
            ["Pearson $r$", "how close to a straight line", "the slope of the next chapter"],
            [r"Spearman $r_s$", "how close to monotone", "curved but ordered data, outliers"],
            [r"Kendall $\tau$", "concordant minus discordant", "a probability you can say aloud"],
        ]
        tab = kit.table(rows, header=["coefficient", "measures", "suits"], size=th.SIZE_SMALL, col_gap=0.8)
        foot = kit.prose(r"Each is $0$ under independence, and none of them is a test of independence.",
                         size=th.SIZE_SMALL, color=th.INK_3, width=None)
        col = VGroup(tab, foot).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "So which should you report? "
            "Pearson's r measures how close the points are to a straight line, and it is the one that turns "
            "into the slope of a fitted line in the next chapter. "
            "Spearman's measures how close the relationship is to monotone, which suits curved but ordered "
            "data, and data with a few extreme values. "
            "Kendall's τ is a difference of two probabilities, which you can state in plain words. "
            "Each is zero when the variables are independent. "
            "But a coefficient of zero, of any of the three kinds, does not establish independence."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.6)
            for i, frag in enumerate(["Pearson's r measures", "Spearman's measures", "Kendall's τ is"]):
                t.wait_until(frag)
                self.play(FadeIn(VGroup(*tab.cells[i + 1])), run_time=0.6)
            t.wait_until("Each is zero")
            self.play(FadeIn(foot), run_time=0.6)

    # When the test lies ------------------------------------------------------

    def funnel(self):
        self.slide("funnel", "Uncorrelated, but not independent", book_section="s-three-failures-worked-through")
        g = kit.rng(3305)
        x = g.standard_normal(200)
        y = x * g.standard_normal(200)
        keep = (np.abs(x) < 3) & (np.abs(y) < 6.5)
        ax = self.boxed([-3, 3, 1], [-6.5, 6.5, 1], 5.4, 4.4, x_label="X", y_label="Y")
        d = kit.Derivation([
            r"Y = X e, \quad X, e \sim N(0,1) \text{ independent}",
            r"\operatorname{Cov}(X, Y) = \mathbb{E}[X^2]\,\mathbb{E}[e] = 0",
            r"\operatorname{Var}(Y \mid X = x) = x^2",
        ], size=th.SIZE_MATH_SMALL, buff=0.4)
        group = VGroup(ax, d).arrange(RIGHT, buff=0.7)
        self.place(group)
        dots = kit.scatter(ax, x[keep], y[keep], color=self.color, radius=0.05, opacity=0.7)
        with self.narrate(
            "The t test of ρ equal to zero is derived under bivariate normality, where zero correlation means "
            "independence. "
            "Here is data where the two come apart. "
            "Take X standard normal, an independent standard normal e, and let Y be X times e. "
            "The covariance is the mean of X squared times the mean of e, which is zero. "
            "So ρ is zero, and the null hypothesis is true. "
            "Yet the picture is a funnel: given X equal to x, the variance of Y is x squared. "
            "The two variables are uncorrelated, and still strongly dependent. "
            "Shapes like this are common in real data, wherever the spread grows with the level, such as "
            "spending against income."
        ) as t:
            self.play(Create(ax), run_time=0.6)
            t.wait_until("Take X")
            self.play(d.show(0), LaggedStart(*[FadeIn(dt) for dt in dots], lag_ratio=0.005), run_time=1.4)
            t.wait_until("The covariance")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("Yet the picture")
            self.play(d.show(2), run_time=1.0)

    def three_times(self):
        self.slide("three-times", "The numerator varies three times as much",
                   book_section="s-three-failures-worked-through")
        d = kit.Derivation([
            r"r &\approx \frac1n \textstyle\sum X_i Y_i \quad (\text{means near } 0,\ \text{sds near } 1)",
            r"\operatorname{Var}\Big(\frac1n \textstyle\sum X_i Y_i\Big) &= \frac{\mathbb{E}[X^2 Y^2]}{n}"
            r" = \frac{\mathbb{E}[X^4]\,\mathbb{E}[e^2]}{n} = \frac{3}{n}",
            r"\sqrt n\, r &\approx N(0, 3) \quad\text{not}\quad N(0, 1)",
            r"P(\text{reject}) &\approx 2\,\Phi\big(-1.96/\sqrt3\big) \approx 0.26",
        ], size=th.SIZE_MATH_SMALL, buff=0.4)
        self.place(d)
        with self.narrate(
            "How much damage does that do? "
            "With means near zero and standard deviations near 1, r behaves like the average of X times Y. "
            "Under independence that average has variance 1 over n. "
            "Here its variance is the mean of X squared Y squared, over n. "
            "That is the fourth moment of X, which is 3, times the mean of e squared, which is 1: so 3 over n. "
            "So root n times r is roughly normal with variance 3, not 1. "
            "The test compares it with the wrong yardstick, and a nominal 5 percent test rejects about 26 "
            "percent of the time."
        ) as t:
            t.wait_until("With means")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("Here its variance")
            self.play(d.show(1), run_time=1.2)
            t.wait_until("So root n")
            self.play(d.show(2), run_time=0.8)
            t.wait_until("The test compares")
            self.play(d.show(3), run_time=0.8)

    def false_alarms(self):
        self.slide("false-alarms", "One false alarm in four", book_section="s-three-failures-worked-through")
        edges = np.arange(-6, 6.0001, 0.25)
        ax = kit.axes([-6, 6, 1], [0, 0.42, 0.1], width=8.0, height=3.6, show_y_axis=False,
                      x_numbers=[-6, -4, -2, 0, 2, 4, 6], x_label="T")
        side = VGroup(
            kit.prose(r"$40{,}000$ samples, $n = 50$, $\rho = 0$.", size=th.SIZE_SMALL, width=3.8, color=th.INK_3),
            kit.prose(r"$|T| > t_{48,0.025}$: \ $25\%$", size=th.SIZE_SMALL, width=3.8, color=th.BAD),
            kit.prose(r"$z$ interval covers $\rho = 0$: \ $75\%$", size=th.SIZE_SMALL, width=3.8, color=th.BAD),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        bars = self.hist(ax, np.clip(T_FUN, -5.99, 5.99), edges, self.color)
        tc = stats.t.ppf(0.975, 48)
        dens = ax.plot(lambda v: stats.t.pdf(v, 48), x_range=[-6, 6, 0.02], color=th.INK_2, stroke_width=3)
        dl = kit.math_label(r"t_{48}", color=th.INK_2).next_to(ax.c2p(1.0, 0.39), RIGHT, buff=0.1)
        cuts = VGroup(kit.vline(ax, -tc, 0.3, color=th.BAD), kit.vline(ax, tc, 0.3, color=th.BAD))
        with self.narrate(
            "A simulation confirms it. "
            "Take forty thousand samples of 50 pairs from the funnel, where ρ really is zero, and compute T for "
            "each. "
            "Compare the histogram with the t curve the test assumes. "
            "The histogram is lower in the middle and much wider. "
            "About 25 percent of the samples land beyond the critical values. "
            "A test that claims a 5 percent false alarm rate raises one about one time in four. "
            "Fisher's z interval fails in the same way: it covers the true value of zero only about 75 percent "
            "of the time. "
            "More data does not help. "
            "The ratio of 3 to 1 holds at every n, so a larger sample only settles the false alarm rate near "
            "26 percent."
        ) as t:
            self.play(Create(ax), FadeIn(side[0]), run_time=0.6)
            t.wait_until("Take forty")
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.02), run_time=1.6)
            t.wait_until("Compare the histogram")
            self.play(Create(dens), FadeIn(dl), run_time=1.0)
            t.wait_until("About 25")
            self.play(Create(cuts), FadeIn(side[1]), run_time=0.8)
            t.wait_until("Fisher's z interval")
            self.play(FadeIn(side[2]), run_time=0.6)

    def robust_fix(self):
        self.slide("robust-fix", "Estimate the numerator's variance from the data",
                   book_section="s-three-failures-worked-through")
        f = kit.formula(r"T_{\text{rob}} = \frac{\sum u_i v_i}{\sqrt{\sum u_i^2 v_i^2}} \;\approx\; N(0,1)"
                        r"\ \text{ when } \rho = 0", size=th.SIZE_MATH_SMALL)
        cap = kit.prose(r"$u_i = x_i - \bar x$, \ $v_i = y_i - \bar y$. \ It tests $\rho = 0$, not independence.",
                        size=th.SIZE_SMALL, color=th.INK_3, width=None)
        ax = kit.axes([0, 4, 1], [0, 0.3, 0.05], width=7.6, height=3.0, y_numbers=[0, 0.1, 0.2, 0.3], decimals=1,
                      y_label=r"\text{rejection rate}")
        top = VGroup(f, cap).arrange(DOWN, buff=0.25)
        col = VGroup(top, ax).arrange(DOWN, buff=0.55)
        rates = [REJ_T0, REJ_T, REJ_ROB0, REJ_ROB]
        cols = [th.INK_3, th.BAD, th.INK_3, self.color]
        names = [("t test", "independent"), ("t test", "funnel"), ("robust", "independent"), ("robust", "funnel")]
        bars = VGroup()
        labs = VGroup()
        vals = VGroup()
        for i, (rt, c, nm) in enumerate(zip(rates, cols, names)):
            p0, p1 = ax.c2p(i + 0.2, 0), ax.c2p(i + 0.8, rt)
            b = Rectangle(width=p1[0] - p0[0], height=p1[1] - p0[1], fill_color=c, fill_opacity=0.5, stroke_color=c,
                          stroke_width=1.5)
            b.move_to([(p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, 0])
            bars.add(b)
            lab = VGroup(*[kit.label(w, size=th.SIZE_LABEL - 2, color=th.INK_3) for w in nm]).arrange(DOWN, buff=0.08)
            labs.add(lab.next_to(ax.c2p(i + 0.5, 0), DOWN, buff=0.15))
            vals.add(kit.math_label(f"{100 * rt:.1f}\\%", size=th.SIZE_LABEL, color=c).next_to(b, UP, buff=0.2))
        five = DashedLine(ax.c2p(0, 0.05), ax.c2p(4, 0.05), color=th.INK_4, stroke_width=th.STROKE_HAIRLINE)
        fl = kit.math_label(r"5\%", size=th.SIZE_LABEL - 2, color=th.INK_4).next_to(ax.c2p(4, 0.05), RIGHT, buff=0.1)
        col.add(bars, labs, vals, five, fl)
        self.place(col)
        with self.narrate(
            "The fix is to stop assuming the variance of the numerator and estimate it from the data. "
            "Centre both variables, and divide the sum of their products by the square root of the sum of the "
            "squared products. "
            "When ρ is zero and the pairs are independent draws with finite fourth moments, this statistic is "
            "approximately standard normal for large n, with or without a funnel. "
            "Here are the rejection rates at the 5 percent level. "
            "For independent pairs, the usual t test rejects 4.9 percent of the time. "
            "On the funnel it rejects 25 percent. "
            "The robust statistic rejects 4.8 percent for independent pairs, and 4.3 percent on the funnel. "
            "Both are close to the 5 percent it promises. "
            "Notice what it tests: whether ρ is zero, not whether the variables are independent."
        ) as t:
            self.play(Write(f), run_time=1.2)
            t.wait_until("When ρ is zero")
            self.play(FadeIn(cap), run_time=0.6)
            t.wait_until("Here are the")
            self.play(Create(ax), Create(five), FadeIn(fl), FadeIn(labs), run_time=0.9)
            t.wait_until("For independent pairs, the usual")
            self.play(GrowFromEdge(bars[0], DOWN), FadeIn(vals[0]), run_time=0.6)
            t.wait_until("On the funnel")
            self.play(GrowFromEdge(bars[1], DOWN), FadeIn(vals[1]), run_time=0.6)
            t.wait_until("The robust statistic")
            self.play(GrowFromEdge(bars[2], DOWN), FadeIn(vals[2]), GrowFromEdge(bars[3], DOWN), FadeIn(vals[3]),
                      run_time=0.8)

    # A correct r that misleads ----------------------------------------------

    def two_wards(self):
        self.slide("two-wards", "Pooling two groups can flip the sign", book_section="s-three-failures-worked-through")
        ax = kit.axes([0, 12, 2], [0, 12, 2], width=5.2, height=4.4, x_numbers=[0, 2, 4, 6, 8, 10, 12],
                      y_numbers=[0, 4, 8, 12], x_label=r"\text{visits per day}", y_label=r"\text{pain score}")
        notes = VGroup(
            kit.prose(r"Within each ward: $r = -0.80$", size=th.SIZE_SMALL, width=5.0, color=self.color),
            kit.prose(r"Both wards pooled: $r = +0.40$", size=th.SIZE_SMALL, width=5.0, color=th.BAD),
            kit.prose(r"Ward B's patients are sicker: more visits \textit{and} more pain.", size=th.SIZE_SMALL,
                      width=5.0, color=th.INK_3),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        group = VGroup(ax, notes).arrange(RIGHT, buff=0.8)
        self.place(group)
        da = kit.scatter(ax, WA_X, WA_Y, color=self.color, radius=0.09, opacity=1)
        db = kit.scatter(ax, WB_X, WB_Y, color=th.ORANGE, radius=0.09, opacity=1)
        la = kit.math_label(r"\text{ward A}", color=self.color).next_to(ax.c2p(2, 6.2), UP, buff=0.15)
        lb = kit.math_label(r"\text{ward B}", color=th.ORANGE).next_to(ax.c2p(7, 10.2), UP, buff=0.15)

        def fit_line(xs, ys, lo, hi, color):
            b = np.polyfit(xs, ys, 1)
            return Line(ax.c2p(lo, np.polyval(b, lo)), ax.c2p(hi, np.polyval(b, hi)), color=color, stroke_width=3)

        wa = fit_line(WA_X, WA_Y, 1.5, 6.5, self.color)
        wb = fit_line(WB_X, WB_Y, 5.5, 10.5, th.ORANGE)
        pl = fit_line(np.r_[WA_X, WB_X], np.r_[WA_Y, WB_Y], 1, 11, th.BAD)
        pl = DashedLine(pl.get_start(), pl.get_end(), color=th.BAD, stroke_width=3)
        with self.narrate(
            "Now a correct r that answers the wrong question. "
            "In each of two hospital wards, five patients report how many nurse visits they get a day, and "
            "their pain score. "
            "Within ward A, patients who are visited more report less pain: r is −0.8. "
            "Ward B shows the same pattern, also −0.8. "
            "But ward B's patients are sicker, so they get more visits and report more pain overall. "
            "Pool all ten patients, and the correlation is +0.4. "
            "Both numbers are correct. "
            "The pooled one compares patients across wards; the within-ward one compares patients in the same "
            "ward. "
            "Which one you want depends on the question: whether more visits go with less pain for a patient, "
            "or whether busier wards hold sicker patients."
        ) as t:
            self.play(Create(ax), run_time=0.6)
            t.wait_until("Within ward A")
            self.play(FadeIn(da), FadeIn(la), Create(wa), FadeIn(notes[0]), run_time=1.0)
            t.wait_until("Ward B shows")
            self.play(FadeIn(db), FadeIn(lb), Create(wb), run_time=1.0)
            t.wait_until("But ward B's")
            self.play(FadeIn(notes[2]), run_time=0.6)
            t.wait_until("Pool all")
            self.play(Create(pl), FadeIn(notes[1]), run_time=1.0)

    def total_covariance(self):
        self.slide("total-covariance", "The law of total covariance explains the flip",
                   book_section="s-three-failures-worked-through")
        f = kit.formula(r"\operatorname{Cov}(X,Y)", r"=", r"\mathbb{E}\big[\operatorname{Cov}(X,Y\mid G)\big]", r"+",
                        r"\operatorname{Cov}\big(\mathbb{E}[X\mid G],\ \mathbb{E}[Y\mid G]\big)",
                        size=th.SIZE_MATH_SMALL)
        lw = kit.label("within the groups", size=th.SIZE_LABEL, color=self.color).next_to(f[2], DOWN, buff=0.25)
        lb = kit.label("between the group means", size=th.SIZE_LABEL, color=th.ORANGE).next_to(f[4], DOWN, buff=0.25)
        top = VGroup(f, lw, lb)
        d = kit.Derivation([
            r"\operatorname{Cov} &= -1.6 + 4.0 = 2.4",
            r"\operatorname{Var}(X) &= 2 + 4 = 6, \qquad \operatorname{Var}(Y) = 2 + 4 = 6",
            r"r &= 2.4/\sqrt{6 \times 6} = 0.40",
        ], size=th.SIZE_MATH_SMALL, buff=0.35)
        foot = kit.prose(r"Dividing by the group size. Group means $(4, 4)$ and $(8, 8)$.", size=th.SIZE_LABEL,
                         color=th.INK_3, width=None)
        col = VGroup(top, d, foot).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "The law of total covariance shows where the sign came from. "
            "With G the group label, the covariance splits into two parts. "
            "The first is the average covariance within the groups. "
            "The second is the covariance between the group means. "
            "For the wards, dividing by the group size, the within part is −1.6. "
            "The ward means are 4 and 4 for ward A, and 8 and 8 for ward B, so the between part is +4. "
            "The total is 2.4. "
            "The variances split the same way, into 2 within plus 4 between, so 6 for each variable. "
            "And 2.4 over 6 is 0.4. "
            "The large, positive between-group term swamps the negative within-group one. "
            "This is the arithmetic behind Simpson's paradox for correlations."
        ) as t:
            self.play(Write(f), run_time=1.4)
            t.wait_until("The first is")
            self.play(FadeIn(lw), run_time=0.6)
            t.wait_until("The second is")
            self.play(FadeIn(lb), run_time=0.6)
            t.wait_until("The total")
            self.play(d.show(0), FadeIn(foot), run_time=0.8)
            t.wait_until("The variances")
            self.play(d.show(1), run_time=0.8)
            t.wait_until("And 2.4")
            self.play(d.show(2), run_time=0.8)

    def restricted_range(self):
        self.slide("restricted-range", "Cutting the range weakens r", book_section="s-assumptions-and-when-they-fail")
        lim = 3.4
        assert np.abs(RR_X).max() < lim and np.abs(RR_Y).max() < lim
        ax = self.boxed([-lim, lim, 1], [-lim, lim, 1], 4.8, 4.8, x_label="X", y_label="Y")
        notes = VGroup(
            kit.prose(r"$500$ pairs, $\rho = 0.6$: \ sample $r = 0.64$.", size=th.SIZE_SMALL, width=5.2),
            kit.prose(r"Keep only $X > 0$: \ $r = 0.42$.", size=th.SIZE_SMALL, width=5.2, color=th.BAD),
            kit.prose(r"Admissions, hiring, and trials that select on $X$ all do this.", size=th.SIZE_SMALL,
                      width=5.2, color=th.INK_3),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        group = VGroup(ax, notes).arrange(RIGHT, buff=0.8)
        self.place(group)
        dots = kit.scatter(ax, RR_X, RR_Y, color=self.color, radius=0.04, opacity=0.75)
        out = VGroup(*[d for d, keep in zip(dots, RR_SEL) if not keep])
        cut = DashedLine(ax.c2p(0, -lim), ax.c2p(0, lim), color=th.BAD, stroke_width=3)
        with self.narrate(
            "A second way a correct r misleads is a restricted range. "
            "Here are 500 pairs from a population with ρ equal to 0.6, and the sample r is 0.64. "
            "Now suppose you only ever see the cases with X above its mean, like a college that only sees the "
            "students it admitted. "
            "Among the 245 kept, r falls to 0.42. "
            "Nothing about the relationship changed. "
            "Selection on X removed much of the variation that X was good at explaining. "
            "A weak correlation inside a selected group says little about the whole population. "
            "The same happens in hiring, where you only see how the people you hired perform, and in trials "
            "that enrol only severe cases."
        ) as t:
            self.play(Create(ax), LaggedStart(*[FadeIn(d) for d in dots], lag_ratio=0.002), FadeIn(notes[0]),
                      run_time=1.4)
            t.wait_until("Now suppose")
            self.play(Create(cut), run_time=0.6)
            t.wait_until("Among the 245")
            self.play(out.animate.set_opacity(0.12), FadeIn(notes[1]), run_time=1.0)
            t.wait_until("A weak correlation")
            self.play(FadeIn(notes[2]), run_time=0.6)

    def range_why(self):
        self.slide("range-why", "Selection shrinks the signal, not the noise",
                   book_section="s-assumptions-and-when-they-fail")
        d = kit.Derivation([
            r"&Y = \rho X + \sqrt{1-\rho^2}\,W, \qquad \operatorname{Corr}^2 = \frac{\rho^2\operatorname{Var}(X)}"
            r"{\rho^2\operatorname{Var}(X) + (1-\rho^2)}",
            r"&\text{all } X: \ \operatorname{Corr}^2 = \frac{0.36}{0.36 + 0.64} = 0.36",
            r"&X > 0: \ \operatorname{Var}(X) = 1 - \tfrac{2}{\pi} \approx 0.36, \ \ \operatorname{Corr}^2 = "
            r"\frac{0.36 \times 0.36}{0.13 + 0.64} \approx 0.17",
            r"&\operatorname{Corr}(X, Y \mid X > 0) \approx 0.41",
        ], size=th.SIZE_MATH_SMALL, buff=0.4)
        foot = kit.prose(r"$X$ and $W$ independent standard normal, $\rho = 0.6$. The sample above gave $0.42$; "
                         r"the population value is $0.41$.", size=th.SIZE_LABEL, color=th.INK_3, width=None)
        col = VGroup(d, foot).arrange(DOWN, buff=0.5)
        self.place(col)
        close(K_CUT**2, 0.36, 0.005)
        close(0.36 * K_CUT**2 / (0.36 * K_CUT**2 + 0.64), 0.17, 0.005)
        with self.narrate(
            "Here is why. "
            "For a bivariate normal pair with standard margins, write Y as ρ times X plus independent noise. "
            "Then the squared correlation is the share of Y's variance that comes from X. "
            "Over the whole range, that share is 0.36. "
            "Keeping only X above its mean cuts the variance of X from 1 to about 0.36. "
            "The noise is untouched, so the share falls to about 0.17. "
            "Its square root, about 0.41, is the population correlation inside the selected group. "
            "The 500-point sample gave 0.42, close to it."
        ) as t:
            t.wait_until("For a bivariate")
            self.play(d.show(0), run_time=1.2)
            t.wait_until("Over the whole")
            self.play(d.show(1), run_time=0.8)
            t.wait_until("Keeping only")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("Its square root")
            self.play(d.show(3), FadeIn(foot), run_time=0.8)

    def two_noisy(self):
        self.slide("two-noisy", "Noise in both variables multiplies the shrinkage",
                   book_section="s-three-failures-worked-through")
        d = kit.Derivation([
            r"X' &= X + e_1, \qquad Y' = Y + e_2",
            r"\lambda_X &= \frac{\sigma_X^2}{\sigma_X^2 + \sigma_{e_1}^2}, \qquad \lambda_Y = "
            r"\frac{\sigma_Y^2}{\sigma_Y^2 + \sigma_{e_2}^2}",
            r"\rho_{X'Y'} &= \rho_{XY}\sqrt{\lambda_X\lambda_Y}",
        ], size=th.SIZE_MATH_SMALL, buff=0.45)
        note = kit.prose(r"Errors independent of each other and of $(X, Y)$. \ $\lambda$ is the "
                         r"\textit{reliability}: the share of a measurement's variance that is signal.",
                         size=th.SIZE_SMALL, color=th.INK_3, width=10.5)
        col = VGroup(d, note).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.narrate(
            "The undergraduate lecture showed that noise in one variable shrinks the correlation. "
            "Real studies usually measure both variables with error. "
            "Suppose the errors are independent of each other and of the true values. "
            "Define the reliability of a measurement as the share of its variance that is signal: lambda X for "
            "one variable, lambda Y for the other. "
            "The same covariance calculation gives the observed correlation as the true one times the square "
            "root of the product of the two reliabilities. "
            "Two tests with reliabilities of 0.7 and 0.8 shrink any true correlation by a factor of about 0.75."
        ) as t:
            t.wait_until("Real studies")
            self.play(d.show(0), run_time=0.8)
            t.wait_until("Define the reliability")
            self.play(d.show(1), FadeIn(note), run_time=1.0)
            t.wait_until("The same covariance")
            self.play(d.show(2), run_time=0.8)
        close(np.sqrt(0.7 * 0.8), 0.75, 0.005)

    def correct_attenuation(self):
        self.slide("correct-attenuation", "Correcting for attenuation, and its limits",
                   book_section="s-three-failures-worked-through")
        f = kit.formula(r"\hat\rho_{XY} = \frac{r_{X'Y'}}{\sqrt{\lambda_X\lambda_Y}}", size=th.SIZE_MATH_SMALL)
        ax = kit.axes([0, 1.2, 0.1], [0, 1, 1], width=9.4, height=1.6, show_y_axis=False,
                      x_numbers=[0, 0.2, 0.4, 0.6, 0.8, 1.0, 1.2], decimals=1, x_label=r"\text{correlation}")
        col = VGroup(f, ax).arrange(DOWN, buff=0.7)
        self.place(col)
        one = DashedLine(ax.c2p(1, 0), ax.c2p(1, 0.5), color=th.INK_3, stroke_width=th.STROKE_HAIRLINE)

        def jump(a, b, y, color, la, lb):
            p, q = Dot(ax.c2p(a, y), radius=0.08, color=th.INK_3), Dot(ax.c2p(b, y), radius=0.08, color=color)
            ar = Arrow(ax.c2p(a, y), ax.c2p(b, y), buff=0.1, color=color, stroke_width=3, tip_length=0.18,
                       max_tip_length_to_length_ratio=0.5)
            tl = kit.math_label(la, color=th.INK_3).next_to(p, UP, buff=0.12)
            tr = kit.math_label(lb, color=color).next_to(q, RIGHT if b > 1 else UP, buff=0.12)
            return VGroup(p, ar, q, tl, tr)

        j1 = jump(0.42, 0.42 / np.sqrt(0.56), 0.75, self.color, r"0.42", r"0.56")
        j2 = jump(0.62, 0.62 / 0.6, 0.25, th.BAD, r"0.62", r"1.03")
        n1 = kit.prose(r"$\lambda = 0.7, 0.8$", size=th.SIZE_LABEL, color=self.color, width=None)
        n1.next_to(ax.c2p(0.0, 0.75), RIGHT, buff=0)
        n2 = kit.prose(r"$\lambda = 0.6, 0.6$", size=th.SIZE_LABEL, color=th.BAD, width=None)
        n2.next_to(ax.c2p(0.0, 0.25), RIGHT, buff=0)
        with self.narrate(
            "Spearman proposed reversing the shrinkage in 1904: divide the observed correlation by the square "
            "root of the product of the reliabilities. "
            "If two tests with reliabilities 0.7 and 0.8 correlate at 0.42, the corrected estimate is about "
            "0.56. "
            "The correction is only as good as the reliability estimates. "
            "Suppose two measures correlate at 0.62, and you believe each has a reliability of 0.6. "
            "The corrected value is 1.03, which no correlation can be. "
            "A corrected value above 1 is a sign that an input is wrong, often an underestimated reliability, "
            "not a discovery."
        ) as t:
            self.play(Write(f), Create(ax), Create(one), run_time=1.0)
            t.wait_until("If two tests")
            self.play(FadeIn(n1), FadeIn(j1[0]), FadeIn(j1[3]), run_time=0.6)
            self.play(GrowArrow(j1[1]), FadeIn(j1[2]), FadeIn(j1[4]), run_time=0.8)
            t.wait_until("Suppose two")
            self.play(FadeIn(n2), FadeIn(j2[0]), FadeIn(j2[3]), run_time=0.6)
            t.wait_until("The corrected value is")
            self.play(GrowArrow(j2[1]), FadeIn(j2[2]), FadeIn(j2[4]), run_time=0.8)
        close(0.42 / np.sqrt(0.56), 0.56, 0.005)
        close(0.62 / 0.6, 1.03, 0.005)

    # Worked example ----------------------------------------------------------

    def worked_question(self):
        self.slide("worked-question", "Worked example: does training go with speed?",
                   book_section="s-a-worked-example")
        ax = self.run_axes(width=6.4, height=4.2)
        checks = kit.bullets([
            r"Roughly linear, no curve.",
            r"No funnel: the spread looks even.",
            r"No single point far from the rest.",
            r"One club, no hidden groups.",
        ], size=th.SIZE_SMALL, width=5.0, marker_color=self.color, buff=0.3)
        head = kit.prose(r"Plot first:", size=th.SIZE_SMALL, width=None, color=th.INK_3)
        side = VGroup(head, checks).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.7)
        self.place(group)
        dots = kit.scatter(ax, RUN_X, RUN_Y, color=self.color, radius=0.08, opacity=0.9)
        with self.narrate(
            "Return to the running club for a worked example. "
            "The coach wants to know whether runners who train more are faster, and how strongly. "
            "First, look at the plot, with this lecture's failures in mind. "
            "The pattern is roughly linear, with no curve. "
            "The spread looks even across the range, so there is no funnel. "
            "No single runner sits far from the rest. "
            "And the runners come from one club, with no obvious groups pooled together. "
            "So Pearson's r and its t test are reasonable here."
        ) as t:
            self.play(Create(ax), LaggedStart(*[FadeIn(d, scale=0.5) for d in dots], lag_ratio=0.08), run_time=1.4)
            t.wait_until("First, look")
            self.play(FadeIn(head), run_time=0.5)
            for i, frag in enumerate(["The pattern is", "The spread looks", "No single", "And the runners"]):
                t.wait_until(frag)
                self.play(FadeIn(checks[i], shift=RIGHT * 0.15), run_time=0.6)

    def worked_test(self):
        self.slide("worked-test", "Step 1: could it be chance?", book_section="s-a-worked-example")
        d = kit.Derivation([
            r"r &\approx -0.74, \qquad n = 12",
            r"T &= \frac{r\sqrt{10}}{\sqrt{1 - r^2}} \approx -3.43 \quad \text{on } 10 \text{ degrees of freedom}",
            r"p &\approx 0.0064",
            r"|r| = 0.74 &> r_{\text{crit}} = 0.576",
        ], size=th.SIZE_MATH_SMALL, buff=0.4)
        self.place(d)
        with self.narrate(
            "Step one asks whether the correlation could be chance. "
            "The sample correlation is about −0.74, from 12 runners. "
            "The t statistic is about −3.43, on 10 degrees of freedom. "
            "The two-sided p-value is about 0.0064. "
            "Equivalently, 0.74 in size clears the critical value of 0.576 for 12 pairs. "
            "So a population correlation of zero is hard to square with these data."
        ) as t:
            t.wait_until("The sample correlation")
            self.play(d.show(0), run_time=0.8)
            t.wait_until("The t statistic")
            self.play(d.show(1), run_time=0.9)
            t.wait_until("The two-sided")
            self.play(d.show(2), run_time=0.7)
            t.wait_until("Equivalently")
            self.play(d.show(3), run_time=0.7)

    def worked_interval(self):
        self.slide("worked-interval", "Step 2: how strong could it be?", book_section="s-a-worked-example")
        d = kit.Derivation([
            r"z = \operatorname{arctanh}(-0.74) \approx -0.94, \qquad \operatorname{SE} = 1/\sqrt{9} = 1/3",
            r"z \pm 1.96\,\operatorname{SE}: \quad {-1.59} \text{ to } {-0.29}",
            r"\text{back through } \tanh: \quad {-0.92} \text{ to } {-0.28}",
        ], size=th.SIZE_MATH_SMALL, buff=0.4)
        ax = kit.axes([-1, 0, 0.1], [0, 1, 1], width=9.0, height=1.2, show_y_axis=False,
                      x_numbers=[-1, -0.8, -0.6, -0.4, -0.2, 0], decimals=1, x_label=r"\rho")
        col = VGroup(d, ax).arrange(DOWN, buff=0.6)
        self.place(col)
        band = Line(ax.c2p(CI_R[0], 0.5), ax.c2p(CI_R[1], 0.5), color=self.color, stroke_width=8)
        pt = Dot(ax.c2p(R_RUN, 0.5), radius=0.1, color=th.INK)
        pl = kit.math_label(r"r = -0.74", color=th.INK).next_to(pt, UP, buff=0.15)
        with self.narrate(
            "Step two asks how strong the relationship could be. "
            "On the z scale, arctanh of −0.74 is about −0.94, and the standard error is 1 over root 9, a third. "
            "Plus or minus 1.96 standard errors gives −1.59 to −0.29. "
            "Map both ends back with the hyperbolic tangent: −0.92 to −0.28. "
            "The interval is lopsided around −0.74, longer towards zero, because the z scale stretches the end "
            "near minus 1. "
            "The data fix the direction firmly, and the strength only loosely."
        ) as t:
            self.play(Create(ax), run_time=0.5)
            t.wait_until("On the z scale")
            self.play(d.show(0), FadeIn(pt), FadeIn(pl), run_time=0.9)
            t.wait_until("Plus or minus")
            self.play(d.show(1), run_time=0.8)
            t.wait_until("Map both")
            self.play(d.show(2), Create(band), run_time=1.0)

    def worked_ranks(self):
        self.slide("worked-ranks", "Step 3: do the rank coefficients agree?", book_section="s-a-worked-example")
        rows = [["Pearson $r$", "$-0.74$", "close to a straight line"],
                [r"Spearman $r_s$", "$-0.74$", "close to monotone"],
                [r"Kendall $\tau$", "$-0.58$", "pairs: 58 points more often opposite"]]
        tab = kit.table(rows, header=["coefficient", "value", "reading"], align=["l", "r", "l"], size=th.SIZE_SMALL,
                        col_gap=0.8)
        foot = kit.prose(r"Under normality, $\rho = -0.74$ predicts $\tau \approx -0.53$.", size=th.SIZE_SMALL,
                         color=th.INK_3, width=None)
        close(2 / np.pi * np.arcsin(R_RUN), -0.53, 0.005)
        col = VGroup(tab, foot).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "Step three checks the rank coefficients. "
            "Spearman's coefficient is also about −0.74, so the relationship is about as monotone as it is "
            "straight. "
            "Kendall's τ is about −0.58. "
            "Pick two runners at random, and they are 58 percentage points more likely to be ordered opposite "
            "ways, more distance with less time, than the same way. "
            "Under normality, a Pearson correlation of −0.74 would predict a τ of about −0.53, so the three "
            "coefficients tell one consistent story."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(VGroup(*tab.cells[1])), run_time=0.7)
            t.wait_until("Spearman's coefficient is")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.6)
            t.wait_until("Kendall's τ is")
            self.play(FadeIn(VGroup(*tab.cells[3])), run_time=0.6)
            t.wait_until("Under normality")
            self.play(FadeIn(foot), run_time=0.6)

    def worked_report(self):
        self.slide("worked-report", "Step 4: report it", book_section="s-a-worked-example")
        box = kit.callout(
            "example",
            r"Among 12 club runners, weekly distance and 10 km time were negatively correlated, "
            r"$r = -0.74$ (95\% interval $-0.92$ to $-0.28$; $t_{10} = -3.43$, $p = 0.006$). "
            r"Spearman's $r_s = -0.74$. The data are observational: they do not show that training more "
            r"makes a runner faster.",
            self.tier, title="The report", width=10.5, size=th.SIZE_SMALL)
        self.place(box)
        with self.narrate(
            "Step four puts it into words. "
            "Give the coefficient, the interval, and the test, in that order of importance. "
            "Say which coefficient you used, and that a rank coefficient agrees. "
            "And say what the number cannot carry. "
            "These are observational data from one club. "
            "Keen runners may both train more and race harder, so a third factor could drive both. "
            "The correlation does not tell you that training more would make any one runner faster."
        ) as t:
            self.play(FadeIn(box, shift=UP * 0.1), run_time=1.0)

    def to_a_line(self):
        self.slide("to-a-line", "From correlation to a slope", book_section="s-how-this-chapter-connects")
        ax = self.run_axes(width=6.2, height=4.2)
        f = kit.formula(r"\hat\beta_1 = r\,\frac{s_y}{s_x} = -0.74 \times \frac{3.55}{16.2} \approx -0.16",
                        size=th.SIZE_MATH_SMALL)
        notes = VGroup(
            kit.prose(r"About $0.16$ minutes faster per extra km a week, on average.", size=th.SIZE_SMALL,
                      width=5.0),
            kit.prose(r"$r^2 \approx 0.54$: the share of the variance in times that the line accounts for.",
                      size=th.SIZE_SMALL, width=5.0, color=th.INK_3),
        ).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        side = VGroup(f, notes).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        close(RUN_Y.std(ddof=1), 3.55, 0.005)
        close(RUN_X.std(ddof=1), 16.2, 0.005)
        dots = kit.scatter(ax, RUN_X, RUN_Y, color=self.color, radius=0.08, opacity=0.9)
        b0 = RUN_Y.mean() - SLOPE_RUN * RUN_X.mean()
        line = Line(ax.c2p(5, b0 + SLOPE_RUN * 5), ax.c2p(68, b0 + SLOPE_RUN * 68), color=th.ORANGE, stroke_width=3)
        with self.narrate(
            "One connection points forward. "
            "Multiply r by the ratio of the two standard deviations, and you get the slope of the least-squares "
            "line. "
            "For the runners that is −0.74 times 3.55 over 16.2, about −0.16. "
            "On average, each extra kilometre a week goes with a time about 0.16 minutes faster. "
            "And r squared, about 0.54, is the share of the variation in race times that the line accounts for. "
            "The next chapter builds that line properly."
        ) as t:
            self.play(Create(ax), FadeIn(dots), run_time=0.8)
            t.wait_until("Multiply r")
            self.play(Write(f), run_time=1.2)
            t.wait_until("For the runners")
            self.play(Create(line), run_time=1.0)
            t.wait_until("On average")
            self.play(FadeIn(notes[0]), run_time=0.6)
            t.wait_until("And r squared")
            self.play(FadeIn(notes[1]), run_time=0.6)

    def checklist(self):
        self.slide("checklist", "A checklist for a correlation", book_section="s-assumptions-and-when-they-fail")
        rows = kit.bullets([
            r"Plot first: look for curves, funnels, outliers, groups, and a cut range.",
            r"Test $\rho = 0$ with $t_{n-2}$; if the spread changes with $x$, use the robust statistic.",
            r"Report an interval from Fisher's $z$, and compare correlations on that scale.",
            r"For monotone or outlier-prone data, add Spearman's or Kendall's coefficient.",
            r"Noisy measurements shrink $r$; correct only with trusted reliabilities.",
            r"A correlation alone never shows cause.",
        ], size=th.SIZE_SMALL, width=11.6, marker_color=self.color, buff=0.3)
        self.place(rows)
        with self.narrate(
            "Here is the practice in six lines. "
            "Plot the data first, and look for curves, funnels, outliers, hidden groups, and a cut range. "
            "Test ρ equal to zero with the t distribution on n minus 2 degrees of freedom, and if the spread "
            "changes with x, use the robust statistic instead. "
            "Report an interval from Fisher's z, and compare correlations on the z scale. "
            "For monotone or outlier-prone data, add a rank coefficient. "
            "Remember that noisy measurements shrink r, and correct for that only with reliabilities you trust. "
            "And a correlation on its own never shows cause."
        ) as t:
            for row, frag in zip(rows, ["Plot the data", "Test ρ", "Report an", "For monotone", "Remember that",
                                        "And a correlation"]):
                t.wait_until(frag)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.6)
