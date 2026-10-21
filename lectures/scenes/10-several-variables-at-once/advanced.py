"""Chapter 10, advanced undergraduate tier: several variables at work.

A longer lecture that follows the undergraduate pages and their deep file. It
teaches what neither the undergraduate lecture (the triangle density, its
marginals and conditionals, the two conditioning laws stated, independence and
covariance, three routes to the law of a function, the maximum and minimum)
nor the postgraduate lecture (Fubini-Tonelli, the multivariate normal, whitening,
polar coordinates, independence of the sample mean and variance) covers:
conditioning as a working tool, the Jacobian at work, order statistics past the
extremes, the bivariate normal and regression to the mean, three strengths of
"unrelated", and traps.

Numbers (checked with numpy and scipy; simulated values are computed below):

- Foundations, f(x, y) = x + y on the unit square: integrates to 1;
  f_X(x) = x + 1/2; f(y | x) = (x + y)/(x + 1/2), which runs from 0.29 to 1.71
  at x = 0.2 and from 0.62 to 1.38 at x = 0.8. E[X] = 7/12, E[X^2] = 5/12,
  Var(X) = 11/144, E[XY] = 1/3, Cov = 1/3 - 49/144 = -1/144,
  rho = -1/11 = -0.091, Var(X + Y) = 22/144 - 2/144 = 5/36 = 0.139.
- Farms: means 90, 100, 110 g, equal shares, within-farm sd 6.
  E[Var(Y | X)] = 36, Var(E[Y | X]) = 66.7, Var(Y) = 102.7, sd 10.1.
  Strip plot: 30 tomatoes per farm, kit.rng(1031).
  Predictors: overall mean, MSE 102.7; halfway 100 + (m - 100)/2, MSE
  36 + 66.7/4 = 52.7; farm mean, MSE 36.
- Help desk: N ~ Poisson(25) tickets, each Gamma(shape 2.25, scale 16/3) minutes
  (mean 12, sd 8). E[S] = 300; Var(S) = 25 x 64 + 25 x 144 = 1600 + 3600 = 5200;
  sd 72.1. Fixed N = 25 gives sd 40. P(S > 450): exact Poisson mixture of gammas
  0.026; normal with sd 72.1, 0.019 (z = 2.08); normal with sd 40, 0.0001.
  Histogram: 20,000 days, kit.rng(1032), S | N ~ Gamma(2.25 N, 16/3).
  Three example days: kit.rng(1052).
- Convolution of Uniform(0, 1) and Exponential(1): f(z) = 1 - e^{-z} for
  0 < z < 1 and (e - 1) e^{-z} for z > 1; peak f(1) = 0.632; integrates to 1.
- Gamma-beta: X ~ Gamma(2, 1), Y ~ Gamma(4, 1), U = X + Y ~ Gamma(6, 1),
  V = X/U ~ Beta(2, 4), mean 1/3, mode 0.25, peak density 2.11. |J| = u.
  B(2, 4) = 1! 3!/5! = 1/20. 600 jobs, kit.rng(1034): split at the median
  total; sample correlations of (U, V) and (U^2, V^2) are printed below.
- Order statistics, n = 7 uniforms: X_(k) ~ Beta(k, 8 - k), mean k/8; the
  extremes peak at 7. Median ~ Beta(4, 4), sd 1/6 = 0.167,
  P(0.3 < M < 0.7) = 0.748; 20,000 medians, kit.rng(1035).
  Bulbs, exponential mean 1000 h: F(800) = 1 - e^{-0.8} = 0.551;
  P(median <= 800) = P(Bin(7, 0.551) >= 4) = 0.610, so P(median > 800) = 0.390.
  Median interval (X_(2), X_(6)): P(2 <= Bin(7, 1/2) <= 5) = 1 - 16/128 = 0.875;
  (X_(1), X_(7)): 1 - 2/128 = 0.984. Lognormal check, 20,000 samples of 7,
  kit.rng(1036). Range of 7 uniforms: 42 r^5 (1 - r), mean 6/8 = 0.75, mode
  5/6, peak 2.81; 20,000 ranges, kit.rng(1037).
- Bivariate normal: cloud of 300 (Z1, Z2) inside radius 3, kit.rng(1050),
  rho = 0.6, sqrt(1 - rho^2) = 0.8.
- Exams: mock and final N(60, 10^2), rho = 0.6. Mock 80: conditional mean 72,
  conditional sd 8, P(final > 80 | mock 80) = P(Z > 1) = 0.159.
  1,500 students, kit.rng(1038). Theory for a top tenth: mock mean 77.5, final
  70.5; for a bottom tenth the final rises by 7.0.
- Ring: 400 points uniform on the unit circle, kit.rng(1039); Cov = 0,
  E[Y | X] = 0, |Y| = sqrt(1 - X^2); at x = 0.6, y = +-0.8.
- Fan: X ~ U(0, 10), residual (0.5 + 0.4 X) W, 300 points, kit.rng(1049);
  sd 0.9 at x = 1 and 4.1 at x = 9 in theory.
- Triangle trap: f = 6x on 0 < x < y < 1 integrates to 1; f_X = 6x(1 - x),
  f_Y = 3y^2. At (0.25, 0.5) f = 1.5, product 0.84; at (0.5, 0.25) f = 0,
  product 0.28.
- Cauchy: 5,000 ratios of standard normals, kit.rng(1041); normal running
  mean, kit.rng(1042). The jump and final values are computed below.
- Borel-Kolmogorov: X, Y uniform; strip |Y - X| < 0.05 and wedge
  |Y/X - 1| < 0.1 on 4,000 points, kit.rng(1044); means of X in each computed
  below. 10^7 points (kit.rng(1043)) give 0.500 and 0.664; theory 1/2 and 2/3.
- Hiring: ability X ~ N(0, 1), score 0.6 X + 0.8 W, hire the top of five.
  E[max of 5 standard normals] = 1.163; expected ability 0.6 x 1.163 = 0.698.
  200,000 rounds, kit.rng(1045) (rho 0.6), kit.rng(1046) (rho 0.3),
  kit.rng(1047) (rho 0.9): expected ability about 0.35, 0.70, 1.05; chance
  the hire is truly the best about 0.31, 0.47, 0.72; chance the rho = 0.6
  hire is below average about 0.22.
"""

from manim import *
from scipy import integrate, special, stats

import kit
from kit import theme as th
from kit.narration import split_sentences, spoken

# The kit has no rule for these; the voice says the word instead.
EXTRA_SAY = [("ρ", "rho"), ("Γ", "gamma"), ("Dirichlet", "Deer-ih-klay")]


def voiced(text: str) -> str:
    out = []
    for sentence in split_sentences(text):
        for a, b in EXTRA_SAY:
            sentence = sentence.replace(a, b)
        v = spoken(sentence)
        out.append(v[:1].upper() + v[1:])
    return " ".join(out)


# Foundations -----------------------------------------------------------------

def sq_cond(x, y):
    return (x + y) / (x + 0.5)


# Farms -----------------------------------------------------------------------

FARM_MEANS = np.array([90.0, 100.0, 110.0])
FARM_SD = 6.0
WITHIN = FARM_SD**2
BETWEEN = float(np.var(FARM_MEANS))
TOTAL_VAR = WITHIN + BETWEEN
_r = kit.rng(1031)
FARM_W = [_r.normal(m, FARM_SD, 30) for m in FARM_MEANS]
FARM_JIT = [_r.uniform(-0.2, 0.2, 30) for _ in FARM_MEANS]
POOL_JIT = _r.uniform(-0.3, 0.3, 90)

# Help desk -------------------------------------------------------------------

DESK_LAM, DESK_M, DESK_SD = 25, 12.0, 8.0
DESK_SHAPE, DESK_SCALE = (DESK_M / DESK_SD) ** 2, DESK_SD**2 / DESK_M
DESK_ES = DESK_LAM * DESK_M
DESK_V1, DESK_V2 = DESK_LAM * DESK_SD**2, DESK_LAM * DESK_M**2
DESK_VS = DESK_V1 + DESK_V2
DESK_SDS = float(np.sqrt(DESK_VS))
DESK_NAIVE = float(np.sqrt(DESK_LAM) * DESK_SD)
_k = np.arange(1, 150)
DESK_EXACT = float(np.sum(stats.poisson.pmf(_k, DESK_LAM) * stats.gamma.sf(450, DESK_SHAPE * _k, scale=DESK_SCALE)))
DESK_NORM = float(stats.norm.sf(150 / DESK_SDS))
DESK_NAIVE_P = float(stats.norm.sf(150 / DESK_NAIVE))
_r = kit.rng(1032)
_n = _r.poisson(DESK_LAM, 20000)
DESK_S = _r.gamma(np.maximum(DESK_SHAPE * _n, 1e-9), DESK_SCALE)
_r = kit.rng(1052)
DESK_DAYS = []
for _ in range(3):
    n = int(_r.poisson(DESK_LAM))
    DESK_DAYS.append(_r.gamma(DESK_SHAPE, DESK_SCALE, n))

# Convolution -----------------------------------------------------------------


def conv_pdf(z):
    if z <= 0:
        return 0.0
    return float(1 - np.exp(-z)) if z < 1 else float((np.e - 1) * np.exp(-z))


# Gamma and beta --------------------------------------------------------------

GA, GB = 2, 4
_r = kit.rng(1034)
GX, GY = _r.gamma(GA, size=600), _r.gamma(GB, size=600)
GU, GV = GX + GY, GX / (GX + GY)
G_MED = float(np.median(GU))
G_CORR = float(np.corrcoef(GU, GV)[0, 1])
G_CORR2 = float(np.corrcoef(GU**2, GV**2)[0, 1])
G_LO, G_HI = GV[GU < G_MED], GV[GU >= G_MED]

# Order statistics ------------------------------------------------------------

N7 = 7
MED = stats.beta(4, 4)
MED_P = float(MED.cdf(0.7) - MED.cdf(0.3))
_r = kit.rng(1035)
MEDS = np.median(_r.random((20000, N7)), axis=1)
MED_SIM_P = float(np.mean((MEDS > 0.3) & (MEDS < 0.7)))
BULB_F = float(1 - np.exp(-0.8))
BULB_LE = float(stats.binom.sf(3, N7, BULB_F))
MI_COVER = float(stats.binom.cdf(5, N7, 0.5) - stats.binom.cdf(1, N7, 0.5))
_r = kit.rng(1036)
LOGN = np.sort(_r.lognormal(0, 1, (20000, N7)), axis=1)
MI_SIM = float(np.mean((LOGN[:, 1] < 1) & (LOGN[:, 5] > 1)))
_r = kit.rng(1037)
RANGES = np.ptp(_r.random((20000, N7)), axis=1)

# Bivariate normal ------------------------------------------------------------

RHO = 0.6
_z = kit.rng(1050).normal(size=(1200, 2))
BV_Z = _z[np.hypot(_z[:, 0], _z[:, 1]) < 3.0][:300]

EX_MU, EX_SD = 60.0, 10.0
EX_CM = EX_MU + RHO * (80 - EX_MU)
EX_CS = EX_SD * np.sqrt(1 - RHO**2)
EX_P = float(stats.norm.sf((80 - EX_CM) / EX_CS))
_r = kit.rng(1038)
_z1, _z2 = _r.standard_normal(1500), _r.standard_normal(1500)
MOCK = EX_MU + EX_SD * _z1
FINAL = EX_MU + EX_SD * (RHO * _z1 + np.sqrt(1 - RHO**2) * _z2)
TOP = MOCK >= np.quantile(MOCK, 0.9)
BOT = MOCK <= np.quantile(MOCK, 0.1)
TOPF = FINAL >= np.quantile(FINAL, 0.9)
TOP_M, TOP_F = float(MOCK[TOP].mean()), float(FINAL[TOP].mean())
BOT_M, BOT_F = float(MOCK[BOT].mean()), float(FINAL[BOT].mean())
TOPF_F, TOPF_M = float(FINAL[TOPF].mean()), float(MOCK[TOPF].mean())

# Ring and fan ----------------------------------------------------------------

_t = kit.rng(1039).uniform(0, 2 * np.pi, 400)
RING_X, RING_Y = np.cos(_t), np.sin(_t)
_r = kit.rng(1049)
FAN_X = _r.uniform(0, 10, 300)
FAN_R = (0.5 + 0.4 * FAN_X) * _r.standard_normal(300)

# Cauchy ----------------------------------------------------------------------

_r = kit.rng(1041)
CAU = _r.standard_normal(5000) / _r.standard_normal(5000)
CAU_RUN = np.cumsum(CAU) / np.arange(1, 5001)
CAU_J = int(np.argmax(np.abs(CAU)))
NOR_RUN = np.cumsum(kit.rng(1042).standard_normal(5000)) / np.arange(1, 5001)

# Borel-Kolmogorov ------------------------------------------------------------

_r = kit.rng(1044)
BK_X, BK_Y = _r.random(4000), _r.random(4000)
BK_D = np.abs(BK_Y - BK_X) < 0.05
BK_Q = np.abs(BK_Y / BK_X - 1) < 0.1
BK_DM, BK_QM = float(BK_X[BK_D].mean()), float(BK_X[BK_Q].mean())

# Hiring ----------------------------------------------------------------------

E_MAX5 = integrate.quad(lambda z: z * 5 * stats.norm.cdf(z) ** 4 * stats.norm.pdf(z), -10, 10)[0]


def _hire(seed: int, rho: float, k: int = 200_000):
    r = kit.rng(seed)
    x = r.standard_normal((k, 5))
    y = rho * x + np.sqrt(1 - rho**2) * r.standard_normal((k, 5))
    j = np.argmax(y, axis=1)
    xc = x[np.arange(k), j]
    return xc, float(xc.mean()), float(np.mean(j == np.argmax(x, axis=1)))


HIRE_X, HIRE_MEAN, HIRE_BEST = _hire(1045, 0.6)
HIRE_BELOW = float(np.mean(HIRE_X < 0))
_, HIRE_MEAN3, HIRE_BEST3 = _hire(1046, 0.3)
_, HIRE_MEAN9, HIRE_BEST9 = _hire(1047, 0.9)


# Axes helpers ----------------------------------------------------------------


def _num(v: float, decimals: int) -> str:
    return f"{v:.{decimals}f}" if decimals else f"{int(round(v))}"


def lax(x_range, lo, hi, step, width, height, x_numbers=None, x_label=None, y_ticks=(), decimals=0,
        y_decimals=0, y_label=None):
    """Axes for values that can be negative: the baseline sits at the bottom.

    Plot with `lplot` and place points with `at`.
    """
    ax = kit.axes(x_range, [0, hi - lo, step], width=width, height=height, x_numbers=x_numbers,
                  x_label=x_label, decimals=decimals)
    ax.y0 = lo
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


def zero_line(ax, x_range):
    return DashedLine(at(ax, x_range[0], 0), at(ax, x_range[1], 0), color=th.INK_4, stroke_width=th.STROKE_HAIRLINE)


def hist(ax, values, edges, color, opacity=0.35):
    counts, _ = np.histogram(values, bins=edges)
    h = counts / (len(values) * np.diff(edges))
    return kit.bars(ax, edges, h, color=color, fill_opacity=opacity)


def bar_rect(ax, x0, x1, y0, y1, color, opacity=0.6):
    p0, p1 = ax.c2p(x0, y0), ax.c2p(x1, y1)
    r = Rectangle(width=p1[0] - p0[0], height=max(p1[1] - p0[1], 1e-3), fill_color=color, fill_opacity=opacity,
                  stroke_color=color, stroke_width=1.5)
    r.move_to([(p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, 0])
    return r


def note(tex, size=th.SIZE_SMALL, color=th.INK_2, width=5.0):
    return kit.prose(tex, size=size, color=color, width=width)


class Lecture(kit.Lecture):
    def narrate(self, text, say=None, **kwargs):
        if say is None and any(a in text for a, _ in EXTRA_SAY):
            say = voiced(text)
        return super().narrate(text, say=say, **kwargs)

    def construct(self):
        self.title_slide(
            narration=(
                "Several variables at once, at work. What happens when the quantities you care about are tangled "
                "together?"
            )
        )
        self.recap()
        self.found_joint()
        self.found_moments()
        self.plan()
        # Conditioning as a tool.
        self.tower()
        self.total_var_proof()
        self.farms()
        self.best_predictor()
        self.best_predictor_farms()
        self.desk_setup()
        self.desk_moments()
        self.desk_tail()
        # The Jacobian at work.
        self.convolution()
        self.jacobian_recipe()
        self.gamma_beta()
        self.gamma_beta_sim()
        self.two_bonuses()
        # Order statistics past the extremes.
        self.kth_count()
        self.uniform_beta()
        self.median_exact()
        self.cdf_binomial()
        self.median_interval()
        self.range_slide()
        # The bivariate normal.
        self.bvn_build()
        self.bvn_conditional()
        self.exam_setup()
        self.regression_sim()
        self.regression_illusion()
        # Three strengths of unrelated.
        self.three_rungs()
        self.ring()
        self.fan()
        # Traps.
        self.triangle_trap()
        self.cauchy_ratio()
        self.bk_strips()
        self.bk_explain()
        # Worked example.
        self.hire_setup()
        self.hire_tower()
        self.hire_sim()
        self.hire_lessons()
        self.checklist()
        self.closing_slide(
            [
                r"Condition on what makes the problem easy, then average.",
                r"$\operatorname{Var}(Y)$ splits into within and between.",
                r"A Jacobian with a helper variable gives ratios and shares.",
                r"Order statistics are counts: a binomial tail.",
                r"$|\rho| < 1$ alone produces regression to the mean.",
            ],
            narration=(
                "Here is what to keep. "
                "When a problem is hard, condition on the quantity that would make it easy, then average over "
                "that quantity. "
                "The law of total variance splits any spread into the part within groups and the part between "
                "them, and forgetting the second part understates risk. "
                "A Jacobian with a well-chosen helper variable gives the law of a ratio or a share, and sometimes "
                "independence for free. "
                "Every order statistic is a count in disguise, so its distribution is a binomial tail. "
                "And any correlation short of one produces regression to the mean, with no force pulling anyone "
                "anywhere. "
                "The next chapter, Transformations and generating functions, turns the functions of several "
                "variables you met here into a full toolkit."
            ),
            stepping_up=(
                r"The postgraduate lecture develops the multivariate normal in matrix form, allows singular "
                r"covariances, and proves that $\bar X$ and $S^2$ are independent for a normal sample."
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
                  r"A density on a triangle: its marginals and conditionals, the laws of total expectation and "
                  r"variance, independence and covariance, three routes to the law of a function, and the "
                  r"maximum and minimum.")
        pg = card("Postgraduate lecture", th.tier_color("postgrad"),
                  r"Fubini and Tonelli; the multivariate normal as an affine image, singular covariances, "
                  r"normal conditionals, whitening, polar coordinates; why $\bar X$ and $S^2$ are independent.")
        me = card("In this lecture", self.color,
                  r"Conditioning as a tool; the Jacobian at work; order statistics past the extremes; the "
                  r"bivariate normal and regression to the mean; three strengths of unrelated; four traps.",
                  filled=True)
        tallest = max(c[1].height for c in (ug, pg, me)) + 0.6
        for c in (ug, pg, me):
            c[0].stretch_to_fit_height(tallest)
            c[1].align_to(c[0], UP).shift(DOWN * 0.3)
        row = VGroup(ug, pg, me).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        self.place(row)
        with self.narrate(
            "Here is where this lecture sits. "
            "The undergraduate lecture works one density on a triangle: its marginals and conditionals, the laws "
            "of total expectation and total variance, independence and covariance, three routes to the law of a "
            "function, and the maximum and minimum of a sample. "
            "The postgraduate lecture covers the theory: Fubini and Tonelli, the multivariate normal as an affine "
            "image, its conditionals, and why the sample mean and variance are independent for a normal sample. "
            "This lecture is all fresh material, with fresh examples. "
            "It puts those tools to work: conditioning as a method, the Jacobian on a real problem, order "
            "statistics past the extremes, regression to the mean, and the traps that catch people. "
            "If the basics are unfamiliar, watch the undergraduate lecture first, especially its slides on "
            "integrating out the marginals, the conditional slice, the law of total expectation, and the maximum "
            "and minimum. "
            "The next two slides give you the minimum you need."
        ) as t:
            t.wait_until("The undergraduate lecture works")
            self.play(FadeIn(ug, shift=UP * 0.1), run_time=0.8)
            t.wait_until("The postgraduate lecture covers")
            self.play(FadeIn(pg, shift=UP * 0.1), run_time=0.8)
            t.wait_until("This lecture is all")
            self.play(FadeIn(me, shift=UP * 0.1), run_time=0.8)

    def found_joint(self):
        self.slide("found-joint", "A joint density on the unit square",
                   book_section="s-joint-and-marginal-distributions")
        sq = kit.axes([0, 1, 0.25], [0, 1, 0.25], width=3.8, height=3.8, x_numbers=[0, 1], y_numbers=[0, 1],
                      x_label="x", y_label="y")
        cond = kit.axes([0, 1, 0.25], [0, 2, 0.5], width=3.6, height=2.2, x_numbers=[0, 1], y_numbers=[0, 1, 2],
                        x_label="y")
        forms = VGroup(
            kit.formula(r"f(x,y) = x + y,\quad 0<x,y<1", size=th.SIZE_MATH_SMALL),
            kit.formula(r"f_X(x) = \int_0^1 (x+y)\,dy = x + \tfrac12", size=th.SIZE_MATH_SMALL),
            kit.formula(r"f_{Y\mid X}(y\mid x) = \frac{x+y}{x+\frac12}", size=th.SIZE_MATH_SMALL),
        ).arrange(DOWN, buff=0.32, aligned_edge=LEFT)
        right = VGroup(forms, cond).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        group = VGroup(sq, right).arrange(RIGHT, buff=0.8)
        self.place(group)
        cells = VGroup()
        k = 12
        for i in range(k):
            for j in range(k):
                x, y = (i + 0.5) / k, (j + 0.5) / k
                p0, p1 = sq.c2p(i / k, j / k), sq.c2p((i + 1) / k, (j + 1) / k)
                cells.add(Rectangle(width=p1[0] - p0[0], height=p1[1] - p0[1], stroke_width=0,
                                    fill_color=self.color, fill_opacity=0.08 + 0.32 * (x + y) / 2).move_to(
                    [(p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, 0]))
        c1, c2 = self.colors[1], self.colors[3]
        s1 = Line(sq.c2p(0.2, 0), sq.c2p(0.2, 1), color=c1, stroke_width=4)
        s2 = Line(sq.c2p(0.8, 0), sq.c2p(0.8, 1), color=c2, stroke_width=4)
        l1 = cond.plot(lambda y: sq_cond(0.2, y), x_range=[0, 1], color=c1, stroke_width=th.STROKE_CURVE)
        l2 = cond.plot(lambda y: sq_cond(0.8, y), x_range=[0, 1], color=c2, stroke_width=th.STROKE_CURVE)
        t1 = kit.math_label(r"x = 0.2", color=c1).next_to(cond.c2p(1, sq_cond(0.2, 1)), RIGHT, buff=0.1)
        t2 = kit.math_label(r"x = 0.8", color=c2).next_to(cond.c2p(1, sq_cond(0.8, 1)), RIGHT, buff=0.1)
        t2.shift(DOWN * 0.15)
        with self.narrate(
            "Here is a fresh example to rebuild the basics. "
            "Two scores X and Y lie between 0 and 1, with joint density x plus y. "
            "The shading is darker where the density is higher, towards the top right corner. "
            "Integrate y out, and the marginal density of X is x plus one half. "
            "Divide the joint by that marginal, and you get the conditional density of Y given X. "
            "Take a slice at x equal to 0.2: the conditional density rises steeply in y. "
            "At x equal to 0.8 it is much flatter. "
            "The slices differ, so knowing X changes what you expect of Y, even though the support is a square."
        ) as t:
            self.play(Create(sq), FadeIn(forms[0]), run_time=0.8)
            t.wait_until("The shading")
            self.play(FadeIn(cells), run_time=1.0)
            t.wait_until("Integrate y out")
            self.play(Write(forms[1]), run_time=1.0)
            t.wait_until("Divide the joint")
            self.play(Write(forms[2]), Create(cond), run_time=1.0)
            t.wait_until("Take a slice")
            self.play(Create(s1), Create(l1), FadeIn(t1), run_time=1.0)
            t.wait_until("At x equal to 0.8")
            self.play(Create(s2), Create(l2), FadeIn(t2), run_time=1.0)

    def found_moments(self):
        self.slide("found-moments", "Moments from the joint: a small negative covariance",
                   book_section="s-independence-and-covariance")
        d = kit.Derivation([
            r"\mathbb{E}[X] &= \textstyle\int_0^1\!\int_0^1 x(x+y)\,dy\,dx = \tfrac{7}{12}",
            r"\mathbb{E}[XY] &= \textstyle\int_0^1\!\int_0^1 xy(x+y)\,dy\,dx = \tfrac13",
            r"\operatorname{Cov}(X,Y) &= \tfrac13 - \left(\tfrac{7}{12}\right)^2 = -\tfrac{1}{144}",
            r"\operatorname{Var}(X+Y) &= \tfrac{11}{144} + \tfrac{11}{144} - \tfrac{2}{144} = \tfrac{5}{36}",
        ], size=th.SIZE_MATH_SMALL)
        box = kit.callout("note", r"A square support is necessary for independence, not sufficient: "
                                  r"$x + y$ is not a function of $x$ times a function of $y$.",
                          self.tier, width=10.5, size=th.SIZE_SMALL)
        col = VGroup(d, box).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "Moments come from the joint density by integrating. "
            "The mean of X is 7 over 12, and by symmetry so is the mean of Y. "
            "The mean of the product X Y is one third. "
            "Subtract the product of the means, and the covariance is minus 1 over 144: small and negative. "
            "The variance of X is 11 over 144, so the correlation is minus 1 over 11, about minus 0.09. "
            "The variance of the sum picks up twice the covariance, so it is 5 over 36, a little less than the two "
            "variances added. "
            "And the support is a square, yet X and Y are dependent, because x plus y does not factor."
        ) as t:
            self.play(d.show(0), run_time=0.8)
            t.wait_until("The mean of the product")
            self.play(d.show(1), run_time=0.8)
            t.wait_until("Subtract the product")
            self.play(d.show(2), run_time=0.8)
            t.wait_until("The variance of the sum")
            self.play(d.show(3), run_time=0.8)
            t.wait_until("And the support")
            self.play(FadeIn(box, shift=UP * 0.1), run_time=0.7)

    def plan(self):
        self.slide("plan", "Six themes", book_section="s-what-you-already-know")
        rows = kit.bullets(
            [
                r"Conditioning as a tool: proofs of the two laws, the best predictor, a random number of amounts.",
                r"The Jacobian at work: a sum by convolution, and a total and a share that come apart.",
                r"Order statistics past the extremes: the median, binomial tails, the range.",
                r"The bivariate normal from independent pieces, and regression to the mean.",
                r"Three strengths of \textit{unrelated}, and examples that separate them.",
                r"Traps: a fake factorisation, a ratio with no mean, and conditioning on a zero-probability event.",
            ],
            size=th.SIZE_SMALL,
            width=11.8,
            marker_color=self.color,
        )
        foot = kit.prose(r"\textit{A worked example on hiring ties them together.}", size=th.SIZE_SMALL,
                         color=th.INK_3, width=None)
        col = VGroup(rows, foot).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        self.place(col)
        frags = ["First, conditioning", "Second, the Jacobian", "Third, order", "Fourth, the bivariate",
                 "Fifth, three", "Sixth, traps"]
        with self.narrate(
            "Six themes organise the rest of the lecture. "
            "First, conditioning as a working tool: why the two conditioning laws hold, why the conditional mean "
            "is the best predictor, and what to do with a random number of random amounts. "
            "Second, the Jacobian at work, on a sum and on a total split into shares. "
            "Third, order statistics past the maximum and minimum: the median, and intervals that need no model. "
            "Fourth, the bivariate normal built from two independent pieces, and the regression to the mean it "
            "produces. "
            "Fifth, three different strengths of the word unrelated. "
            "Sixth, traps that catch careful people. "
            "A worked example on hiring ties them together."
        ) as t:
            for row, frag in zip(rows, frags):
                t.wait_until(frag)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("A worked example")
            self.play(FadeIn(foot), run_time=0.6)

    # Conditioning as a tool ----------------------------------------------------

    def tower(self):
        self.slide("tower", "Why the law of total expectation holds", book_section="s-conditioning-laws-proved")
        d = kit.Derivation([
            r"\mathbb{E}\big[\mathbb{E}[Y\mid X]\big] &= \int \left(\int y\,\frac{f(x,y)}{f_X(x)}\,dy\right) f_X(x)\,dx",
            r"&= \iint y\,f(x,y)\,dy\,dx",
            r"&= \mathbb{E}[Y]",
        ], size=th.SIZE_MATH_SMALL)
        notes = VGroup(
            note(r"The marginal $f_X(x)$ cancels: what is left is $\mathbb{E}[Y]$ from the joint.", width=10.5),
            note(r"Replace $Y$ by $g(Y)$ and the same lines give $\mathbb{E}\big[\mathbb{E}[g(Y)\mid X]\big] "
                 r"= \mathbb{E}[g(Y)]$.", width=10.5, color=th.INK_3),
        ).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        col = VGroup(d, notes).arrange(DOWN, buff=0.55, aligned_edge=LEFT)
        self.place(col)
        strike = Line(d.lines[0].get_corner(DR) + LEFT * 1.5 + UP * 0.05, d.lines[0].get_corner(DR) + UP * 0.6,
                      color=th.BAD, stroke_width=3)
        with self.narrate(
            "The first theme starts with a proof, because it is short and it shows why the law always works. "
            "The conditional mean of Y given x is an integral against the conditional density, the joint divided "
            "by the marginal of X. "
            "To average it over X, multiply by that same marginal and integrate. "
            "The marginal cancels. "
            "What remains is the double integral of y times the joint density, which is the mean of Y. "
            "Put any function of Y in place of Y, and the same three lines go through. "
            "That small extension is what proves the law of total variance."
        ) as t:
            self.play(d.show(0), run_time=1.0)
            t.wait_until("The marginal cancels")
            self.play(Create(strike), run_time=0.5)
            self.play(d.show(1), run_time=0.8)
            t.wait_until("What remains")
            self.play(d.show(2), FadeIn(notes[0]), run_time=0.8)
            t.wait_until("Put any function")
            self.play(FadeIn(notes[1]), run_time=0.7)

    def total_var_proof(self):
        self.slide("total-var-proof", "The law of total variance in three lines",
                   book_section="s-conditioning-laws-proved")
        d = kit.Derivation([
            r"\mathbb{E}[Y^2 \mid X] &= \operatorname{Var}(Y\mid X) + m(X)^2, \qquad m(X) = \mathbb{E}[Y\mid X]",
            r"\mathbb{E}[Y^2] &= \mathbb{E}\big[\operatorname{Var}(Y\mid X)\big] + \mathbb{E}\big[m(X)^2\big]",
            r"\operatorname{Var}(Y) &= \mathbb{E}\big[\operatorname{Var}(Y\mid X)\big] + "
            r"\Big(\mathbb{E}\big[m(X)^2\big] - \mathbb{E}\big[m(X)\big]^2\Big)",
            r"&= \underbrace{\mathbb{E}\big[\operatorname{Var}(Y\mid X)\big]}_{\text{within}} + "
            r"\underbrace{\operatorname{Var}\big(m(X)\big)}_{\text{between}}",
        ], size=th.SIZE_MATH_SMALL)
        self.place(d)
        with self.narrate(
            "Write m of X for the conditional mean. "
            "Given X, the mean of Y squared is the conditional variance plus m squared, which is the usual "
            "variance identity applied inside one slice. "
            "Average both sides over X, using the tower law you saw a moment ago. "
            "Subtract the squared mean of Y, which equals the squared mean of m of X. "
            "The last two terms become the variance of m of X. "
            "So the variance of Y is the average spread within the slices, plus the spread of the slice centres "
            "between them."
        ) as t:
            self.play(d.show(0), run_time=0.9)
            t.wait_until("Average both sides")
            self.play(d.show(1), run_time=0.8)
            t.wait_until("Subtract the squared")
            self.play(d.show(2), run_time=0.8)
            t.wait_until("So the variance")
            self.play(d.show(3), run_time=0.9)

    def farms(self):
        self.slide("farms", "Within-farm spread plus between-farm spread", book_section="s-conditioning-laws-proved")
        ax = kit.axes([0, 5, 1], [70, 130, 10], width=6.6, height=4.2, y_numbers=[80, 100, 120],
                      y_label=r"\text{grams}")
        ax.x_axis.set_opacity(0)
        forms = VGroup(
            kit.formula(r"\mathbb{E}\big[\operatorname{Var}(Y\mid X)\big] = 6^2 = 36", size=th.SIZE_MATH_SMALL),
            kit.formula(rf"\operatorname{{Var}}\big(\mathbb{{E}}[Y\mid X]\big) = {BETWEEN:.1f}",
                        size=th.SIZE_MATH_SMALL),
            kit.formula(rf"\operatorname{{Var}}(Y) = {TOTAL_VAR:.1f},\ \ \text{{sd}}\ {np.sqrt(TOTAL_VAR):.1f}",
                        size=th.SIZE_MATH_SMALL),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(ax, forms).arrange(RIGHT, buff=0.7)
        self.place(group)
        cols = [self.colors[1], self.colors[2], self.colors[3]]
        groups, means, names = VGroup(), VGroup(), VGroup()
        for i, (w, jit) in enumerate(zip(FARM_W, FARM_JIT)):
            pos = i + 1
            groups.add(VGroup(*[Dot(ax.c2p(pos + j, v), radius=0.045, color=cols[i], fill_opacity=0.8,
                                    stroke_width=0) for v, j in zip(w, jit)]))
            means.add(Line(ax.c2p(pos - 0.3, FARM_MEANS[i]), ax.c2p(pos + 0.3, FARM_MEANS[i]), color=th.INK,
                           stroke_width=4))
            names.add(kit.label(f"Farm {'ABC'[i]}", size=th.SIZE_LABEL, color=cols[i]).next_to(
                ax.c2p(pos, 70), DOWN, buff=0.2))
        allw = np.concatenate(FARM_W)
        pool_pts = [ax.c2p(4.3 + j, v) for v, j in zip(allw, POOL_JIT)]
        pooled = VGroup(*[d.copy() for g in groups for d in g])
        target = VGroup(*[d.copy().move_to(p) for d, p in zip(pooled, pool_pts)])
        pname = kit.label("All", size=th.SIZE_LABEL, color=th.INK_2).next_to(ax.c2p(4.3, 70), DOWN, buff=0.2)
        pmean = Line(ax.c2p(4.0, 100), ax.c2p(4.6, 100), color=th.INK, stroke_width=4)
        with self.narrate(
            "Here is the law at work on a fresh example. "
            "A market buys tomatoes in equal shares from three farms. "
            "Farm A's tomatoes average 90 grams, farm B's 100, and farm C's 110. "
            "Within each farm the standard deviation is 6 grams. "
            "So the average variance within a farm is 36. "
            "The farm means themselves vary, with variance about 66.7. "
            "Pour all the tomatoes into one crate, and the total variance is the sum, about 102.7. "
            "The standard deviation of a random tomato is about 10.1 grams, much more than the 6 grams within a "
            "farm. "
            "Most of the spread in the crate comes from mixing the farms."
        ) as t:
            self.play(Create(ax), FadeIn(names), run_time=0.8)
            t.wait_until("Farm A's")
            self.play(LaggedStart(*[FadeIn(g) for g in groups], lag_ratio=0.3), FadeIn(means), run_time=1.6)
            t.wait_until("So the average variance")
            self.play(Write(forms[0]), run_time=0.8)
            t.wait_until("The farm means")
            self.play(Write(forms[1]), run_time=0.8)
            t.wait_until("Pour all")
            self.add(pooled)
            self.play(Transform(pooled, target), FadeIn(pname), FadeIn(pmean), run_time=1.6)
            self.play(Write(forms[2]), run_time=0.8)

    def best_predictor(self):
        self.slide("best-predictor", "The conditional mean is the best predictor",
                   book_section="s-conditioning-laws-proved")
        f = kit.formula(
            r"\mathbb{E}\big[(Y-g(X))^2\big] = \mathbb{E}\big[(Y-m(X))^2\big] + \mathbb{E}\big[(m(X)-g(X))^2\big]"
            r" + 2\,\mathbb{E}\big[(Y-m(X))(m(X)-g(X))\big]",
            size=th.SIZE_MATH_SMALL)
        cross = kit.formula(
            r"\mathbb{E}\big[(Y-m(X))(m(X)-g(X)) \mid X\big] = (m(X)-g(X))\cdot\underbrace{\mathbb{E}[Y-m(X)\mid X]}_{0}",
            size=th.SIZE_MATH_SMALL)
        lines = VGroup(
            note(r"The cross term is zero, and the middle term is at least zero.", width=11),
            note(r"So $g = m$ minimises the mean squared error: regression in chapters 4 and 22 estimates "
                 r"$\mathbb{E}[Y\mid X]$ because squared error points there.", width=11, color=th.INK_3),
        ).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        col = VGroup(f, cross, lines).arrange(DOWN, buff=0.55)
        lines.align_to(f, LEFT)
        self.place(col)
        with self.narrate(
            "The conditional mean has a second job. "
            "Suppose you must predict Y with some function g of X, and you pay the squared error. "
            "Add and subtract m of X inside the square, and the expected loss splits into three terms. "
            "Look at the cross term given X. "
            "There, m minus g is a fixed number, and Y minus m averages to zero. "
            "So the cross term vanishes, and the middle term can only add to the loss. "
            "The best predictor under squared error is the conditional mean. "
            "That is why regression, in the chapters on fitting a line and the linear model, estimates a "
            "conditional mean."
        ) as t:
            t.wait_until("Add and subtract")
            self.play(Write(f), run_time=1.4)
            t.wait_until("Look at the cross")
            self.play(Write(cross), run_time=1.2)
            t.wait_until("So the cross term")
            self.play(FadeIn(lines[0]), run_time=0.7)
            t.wait_until("That is why")
            self.play(FadeIn(lines[1]), run_time=0.7)

    def best_predictor_farms(self):
        self.slide("best-predictor-farms", "Knowing the farm cuts the error",
                   book_section="s-conditioning-laws-proved")
        ax = kit.axes([0, 3.6, 1], [0, 110, 20], width=6.4, height=4.0, y_numbers=[0, 20, 40, 60, 80, 100],
                      y_label=r"\text{mean squared error}")
        ax.x_axis.set_opacity(1)
        side = VGroup(
            kit.legend([(r"\text{within: } 36", self.color), (r"\mathbb{E}[(m-g)^2]", self.colors[1])]),
            note(r"Any guess other than the farm mean pays the within part plus its own distance from $m$.",
                 width=4.4),
        ).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        extras = [BETWEEN, BETWEEN / 4, 0.0]
        names = [r"$g = 100$", r"halfway", r"$g = m(X)$"]
        bars, tops, labs = VGroup(), VGroup(), VGroup()
        for i, e in enumerate(extras):
            x0, x1 = 0.35 + i * 1.1, 0.35 + i * 1.1 + 0.7
            bars.add(bar_rect(ax, x0, x1, 0, WITHIN, self.color))
            tops.add(bar_rect(ax, x0, x1, WITHIN, WITHIN + e, self.colors[1]) if e > 0 else VGroup())
            labs.add(VGroup(
                kit.prose(names[i], size=th.SIZE_LABEL, color=th.INK_2, width=None).next_to(
                    ax.c2p((x0 + x1) / 2, 0), DOWN, buff=0.18),
                kit.math_label(f"{WITHIN + e:.1f}", color=th.INK).next_to(ax.c2p((x0 + x1) / 2, WITHIN + e), UP,
                                                                          buff=0.1),
            ))
        with self.narrate(
            "Back to the tomatoes, to see the result in numbers. "
            "Predict a tomato's weight by the overall mean of 100 grams, and the mean squared error is the whole "
            "variance, about 102.7. "
            "Predict it by the mean of its own farm, and the error drops to 36, the within-farm part alone. "
            "A compromise halfway between the two pays 36 plus a quarter of the between part, about 52.7. "
            "Every predictor pays the 36. "
            "Only the conditional mean pays nothing more."
        ) as t:
            self.play(Create(ax), FadeIn(side[0]), run_time=0.8)
            t.wait_until("Predict a tomato's")
            self.play(GrowFromEdge(bars[0], DOWN), GrowFromEdge(tops[0], DOWN), FadeIn(labs[0]), run_time=0.9)
            t.wait_until("Predict it by the mean")
            self.play(GrowFromEdge(bars[2], DOWN), FadeIn(labs[2]), run_time=0.9)
            t.wait_until("A compromise")
            self.play(GrowFromEdge(bars[1], DOWN), GrowFromEdge(tops[1], DOWN), FadeIn(labs[1]), run_time=0.9)
            t.wait_until("Every predictor")
            self.play(FadeIn(side[1]), run_time=0.7)

    def desk_setup(self):
        self.slide("desk-setup", "A random number of random amounts",
                   book_section="s-an-extended-example-a-random-number-of-random-amounts")
        ax = kit.axes([0, 480, 60], [0, 3.2, 1], width=8.0, height=2.8, x_numbers=[0, 120, 240, 360, 480],
                      x_label=r"\text{minutes}", show_y_axis=False)
        forms = VGroup(
            kit.formula(r"S = X_1 + \dots + X_N", size=th.SIZE_MATH_SMALL),
            kit.formula(r"N \sim \text{Poisson}(25),\ \ \mathbb{E}[X_i] = 12,\ \ \text{sd}(X_i) = 8",
                        size=th.SIZE_MATH_SMALL),
            kit.formula(r"\mathbb{E}[S\mid N] = 12N, \qquad \operatorname{Var}(S\mid N) = 64N",
                        size=th.SIZE_MATH_SMALL),
        ).arrange(DOWN, buff=0.28)
        col = VGroup(ax, forms).arrange(DOWN, buff=0.55)
        self.place(col)
        rows = VGroup()
        cols = [self.color, self.colors[1]]
        for d, xs in enumerate(DESK_DAYS):
            y = 2.6 - d
            segs = VGroup()
            start = 0.0
            for i, x in enumerate(xs):
                segs.add(Rectangle(width=ax.c2p(start + x, 0)[0] - ax.c2p(start, 0)[0], height=0.42,
                                   fill_color=cols[i % 2], fill_opacity=0.55, stroke_color=th.CANVAS,
                                   stroke_width=1).move_to(ax.c2p(start + x / 2, y)))
                start += x
            tag = kit.math_label(rf"N = {len(xs)},\ S = {start:.0f}", color=th.INK_2)
            tag.next_to(ax.c2p(start, y), RIGHT, buff=0.15)
            rows.add(VGroup(segs, tag))
        with self.narrate(
            "The law of total variance earns its keep on sums with a random number of terms. "
            "A help desk receives a Poisson number of tickets a day, 25 on average. "
            "Each ticket takes a random time, averaging 12 minutes with a standard deviation of 8. "
            "The day's workload S adds up all the ticket times. "
            "Here are three simulated days, each bar a ticket. "
            "The number of tickets changes from day to day, and so does each ticket. "
            "A sum with a fixed number of terms you could handle directly. "
            "So condition on the number of tickets, N. "
            "Given N, the mean is 12 N and the variance is 64 N."
        ) as t:
            self.play(Write(forms[0]), run_time=0.8)
            t.wait_until("A help desk")
            self.play(FadeIn(forms[1]), run_time=0.8)
            t.wait_until("Here are three")
            self.play(Create(ax), run_time=0.6)
            for r in rows:
                self.play(LaggedStart(*[FadeIn(s) for s in r[0]], lag_ratio=0.04), FadeIn(r[1]), run_time=1.0)
            t.wait_until("So condition")
            self.play(Write(forms[2]), run_time=1.0)

    def desk_moments(self):
        self.slide("desk-moments", "Two sources of spread in the day's total",
                   book_section="s-an-extended-example-a-random-number-of-random-amounts")
        d = kit.Derivation([
            r"\mathbb{E}[S] &= \mathbb{E}\big[12N\big] = 12 \times 25 = 300",
            r"\operatorname{Var}(S) &= \mathbb{E}\big[64N\big] + \operatorname{Var}\big(12N\big)",
            rf"&= 64 \times 25 + 144 \times 25 = {DESK_V1:.0f} + {DESK_V2:.0f} = {DESK_VS:.0f}",
        ], size=th.SIZE_MATH_SMALL)
        bar = kit.axes([0, 5200, 1000], [0, 1, 1], width=9.0, height=0.6, show_y_axis=False)
        bar.x_axis.set_opacity(0)
        col = VGroup(d, bar).arrange(DOWN, buff=0.7)
        self.place(col)
        col.shift(UP * 0.5)
        b1 = bar_rect(bar, 0, DESK_V1, 0, 1, self.color)
        b2 = bar_rect(bar, DESK_V1, DESK_VS, 0, 1, self.colors[1])
        l1 = kit.label("ticket times vary: 1600", size=th.SIZE_LABEL, color=self.color).next_to(b1, DOWN, buff=0.2)
        l2 = kit.label("ticket count varies: 3600", size=th.SIZE_LABEL, color=self.colors[1]).next_to(b2, DOWN,
                                                                                                   buff=0.2)
        res = kit.prose(rf"$\operatorname{{sd}}(S) = \sqrt{{5200}} \approx {DESK_SDS:.1f}$ minutes; "
                        rf"with $N$ fixed at 25 it would be {DESK_NAIVE:.0f}.", size=th.SIZE_SMALL, width=None)
        res.next_to(VGroup(l1, l2), DOWN, buff=0.4)
        with self.narrate(
            "The law of total expectation gives the mean: 12 times the mean of N, which is 300 minutes. "
            "The law of total variance gives two pieces. "
            "The average of 64 N is 64 times 25, which is 1600. "
            "The variance of 12 N is 144 times the variance of N, and a Poisson's variance equals its mean, so "
            "that is 3600. "
            "The total is 5200, a standard deviation of about 72 minutes. "
            "More than two thirds of the variance comes from how many tickets arrive, not from how long each one "
            "takes. "
            "Pretend N is fixed at 25, and the standard deviation would be 40, little more than half the truth. "
            "So when a total has a random count, ask which part of the spread comes from the count and which "
            "from the items. "
            "Here the count supplies 3600 of the 5200, the larger part, and treating it as fixed hides it."
        ) as t:
            self.play(d.show(0), run_time=0.8)
            t.wait_until("The law of total variance")
            self.play(d.show(1), run_time=0.8)
            t.wait_until("The average of 64")
            self.play(d.show(2), GrowFromEdge(b1, LEFT), FadeIn(l1), run_time=0.9)
            t.wait_until("The variance of 12")
            self.play(GrowFromEdge(b2, LEFT), FadeIn(l2), run_time=0.9)
            t.wait_until("Pretend N")
            self.play(FadeIn(res), run_time=0.7)

    def desk_tail(self):
        self.slide("desk-tail", "Ignoring the random count understates the risk",
                   book_section="s-an-extended-example-a-random-number-of-random-amounts")
        ax = kit.axes([100, 600, 50], [0, 0.0105, 0.002], width=7.4, height=4.0,
                      x_numbers=[100, 200, 300, 400, 500, 600], x_label=r"S\ \text{(minutes)}", show_y_axis=False)
        rows = [
            ["exact", f"${DESK_EXACT:.3f}$"],
            [r"normal, sd 72", f"${DESK_NORM:.3f}$"],
            [r"normal, sd 40", f"${DESK_NAIVE_P:.4f}$"],
        ]
        tab = kit.table(rows, header=["", r"$P(S > 450)$"], align=["l", "r"], size=th.SIZE_SMALL)
        side = VGroup(tab, note(r"A simulation of 20,000 days shows the skew to the right that a normal curve "
                                r"misses.", width=4.2, color=th.INK_3)).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        h = hist(ax, DESK_S, np.linspace(100, 600, 41), self.color, opacity=0.3)
        good = kit.density(ax, lambda v: stats.norm.pdf(v, DESK_ES, DESK_SDS), color=self.colors[1],
                           fill_opacity=0.0)
        bad = kit.density(ax, lambda v: stats.norm.pdf(v, DESK_ES, DESK_NAIVE), color=th.BAD, fill_opacity=0.0)
        bad.curve.set_stroke(width=3)
        cut = kit.vline(ax, 450, 0.0085, color=th.INK)
        cut_l = kit.math_label(r"450", color=th.INK).next_to(ax.c2p(450, 0.0085), UP, buff=0.08)
        leg = kit.legend([(r"\text{sd } 72", self.colors[1]), (r"\text{sd } 40", th.BAD)]).move_to(
            ax.c2p(530, 0.0092))
        with self.narrate(
            "Does the difference matter? "
            "Ask how often a day needs more than 450 minutes, seven and a half hours. "
            "Twenty thousand simulated days give this histogram, with a long right tail. "
            "Mixing over the Poisson count gives the exact answer: about 0.026, roughly one day in 38. "
            "A normal curve with the right standard deviation says about 0.019, which misses some of the skew. "
            "A normal curve with N treated as fixed says about one day in eleven thousand. "
            "A manager who staffs from that figure is short of time far more often than planned. "
            "The next chapter handles sums like this exactly, with generating functions."
        ) as t:
            self.play(Create(ax), run_time=0.6)
            t.wait_until("Twenty thousand")
            self.play(FadeIn(h), run_time=1.0)
            t.wait_until("Mixing over")
            self.play(Create(cut), FadeIn(cut_l), FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])),
                      FadeIn(VGroup(*tab.cells[1])), run_time=0.8)
            t.wait_until("A normal curve with the right")
            self.play(Create(good.curve), FadeIn(leg[0]), FadeIn(VGroup(*tab.cells[2])), run_time=1.0)
            t.wait_until("A normal curve with N")
            self.play(Create(bad.curve), FadeIn(leg[1]), FadeIn(VGroup(*tab.cells[3])), run_time=1.0)
            t.wait_until("The next chapter")
            self.play(FadeIn(side[1]), run_time=0.6)

    # The Jacobian at work ------------------------------------------------------

    def convolution(self):
        self.slide("convolution", "A sum by sliding one density across another",
                   book_section="s-the-jacobian-at-work-gamma-and-beta-together")
        top = kit.axes([-0.5, 3.5, 0.5], [0, 1.25, 0.5], width=6.4, height=2.2, x_numbers=[0, 1, 2, 3],
                       x_label="x", show_y_axis=False)
        bot = kit.axes([0, 3.5, 0.5], [0, 0.75, 0.25], width=5.6, height=2.0, x_numbers=[0, 1, 2, 3],
                       y_numbers=[0, 0.5], decimals=1, x_label="z")
        bot.shift(RIGHT * (top.c2p(0, 0)[0] - bot.c2p(0, 0)[0]))
        plots = VGroup(top, bot).arrange(DOWN, buff=0.55, aligned_edge=LEFT)
        bot.shift(RIGHT * (top.c2p(0, 0)[0] - bot.c2p(0, 0)[0]))
        f = kit.formula(r"f_{X+Y}(z) = \int f_X(x)\,f_Y(z-x)\,dx", size=th.SIZE_MATH_SMALL)
        side = VGroup(
            f,
            note(r"$X \sim$ Uniform$(0,1)$, $Y \sim$ Exponential$(1)$, independent.", width=4.6),
            note(r"$f_{X+Y}(z) = 1 - e^{-z}$ for $z < 1$, and $(e-1)e^{-z}$ after.", width=4.6,
                 color=th.INK_3),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(plots, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        box = VGroup(
            Line(top.c2p(-0.5, 0), top.c2p(0, 0), color=self.color, stroke_width=th.STROKE_CURVE),
            Line(top.c2p(0, 0), top.c2p(0, 1), color=self.color, stroke_width=th.STROKE_CURVE),
            Line(top.c2p(0, 1), top.c2p(1, 1), color=self.color, stroke_width=th.STROKE_CURVE),
            Line(top.c2p(1, 1), top.c2p(1, 0), color=self.color, stroke_width=th.STROKE_CURVE),
        )
        z = ValueTracker(0.02)

        def flipped():
            zz = z.get_value()
            lo = max(-0.5, zz - 3.6)
            return top.plot(lambda x: float(np.exp(-(zz - x))), x_range=[lo, zz, (zz - lo) / 120],
                            color=self.colors[1], stroke_width=3)

        def overlap():
            zz = z.get_value()
            hi = min(zz, 1.0)
            if hi <= 0.005:
                return VGroup()
            c = top.plot(lambda x: float(np.exp(-(zz - x))), x_range=[0, hi, hi / 80])
            a = top.get_area(c, x_range=[0, hi], color=self.colors[1], opacity=0.4)
            a.set_stroke(width=0)
            return a

        def traced():
            zz = z.get_value()
            return bot.plot(conv_pdf, x_range=[0.001, zz, max(zz / 200, 0.002)], color=self.color,
                            stroke_width=th.STROKE_CURVE)

        def marker():
            zz = z.get_value()
            return VGroup(
                DashedLine(top.c2p(zz, 0), top.c2p(zz, 1.2), color=th.INK_3, stroke_width=th.STROKE_HAIRLINE),
                Dot(bot.c2p(zz, conv_pdf(zz)), radius=0.06, color=self.color),
            )

        fl, ov, tr, mk = (always_redraw(flipped), always_redraw(overlap), always_redraw(traced),
                          always_redraw(marker))
        with self.narrate(
            "The second theme puts the Jacobian and its relatives to work, starting with a sum. "
            "Add a uniform on zero to one and an independent exponential with rate 1. "
            "The cdf method gives a formula: the density of the sum at z is the integral of f X of x times f Y "
            "of z minus x. "
            "Read it as a picture. "
            "Flip the exponential density round and slide it to position z. "
            "The area where it overlaps the uniform box is the density of the sum at z. "
            "As z grows to 1, the overlap grows, up to about 0.63. "
            "Past 1, the flipped curve's tail is all that still covers the box, and the density decays. "
            "The next chapter makes this sliding picture a general method."
        ) as t:
            self.play(Create(top), Create(bot), FadeIn(side[1]), run_time=0.8)
            t.wait_until("The cdf method")
            self.play(Write(f), run_time=1.0)
            t.wait_until("Read it as")
            self.play(Create(box), run_time=0.6)
            t.wait_until("Flip the exponential")
            self.add(fl, ov, tr, mk)
            self.play(z.animate.set_value(0.5), run_time=t.until("The area where") + 0.1)
            t.wait_until("As z grows")
            self.play(z.animate.set_value(1.0), run_time=t.until("Past 1") + 0.1, rate_func=linear)
            self.play(z.animate.set_value(3.3), run_time=t.until("The next chapter") - 0.2, rate_func=linear)
            self.play(FadeIn(side[2]), run_time=0.6)

    def jacobian_recipe(self):
        self.slide("jacobian-recipe", "The Jacobian recipe with a helper variable",
                   book_section="s-the-jacobian-at-work-gamma-and-beta-together")
        steps = kit.bullets(
            [
                r"Want $V = X/(X+Y)$. Add a helper, $U = X + Y$, so the map is one-to-one.",
                r"Invert: $x = uv$, $y = u(1-v)$.",
                r"Jacobian of the inverse: "
                r"$\det\begin{bmatrix} v & u \\ 1-v & -u \end{bmatrix} = -u$, so $|J| = u$.",
                r"Substitute: $f_{U,V}(u,v) = f_X(uv)\,f_Y\big(u(1-v)\big)\,u$ on $u>0$, $0<v<1$.",
                r"Integrate $u$ out if you only want $V$.",
            ],
            size=th.SIZE_SMALL, width=11.6, marker_color=self.color,
        )
        self.place(steps)
        with self.narrate(
            "Next, a ratio. "
            "Two stages of a job take independent times X and Y, and you want the share of the total spent on "
            "the first stage. "
            "A share is one number, but the change-of-variables formula needs a one-to-one map between pairs. "
            "So add a helper variable, the total U. "
            "Invert the map: x is u times v, and y is u times one minus v. "
            "The Jacobian of that inverse has determinant minus u, so its absolute value is u. "
            "Multiply the joint density of X and Y, evaluated at the inverse, by u. "
            "If you only want the share, integrate the helper out at the end."
        ) as t:
            t.wait_until("A share is one")
            self.play(FadeIn(steps[0], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("Invert the map")
            self.play(FadeIn(steps[1], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("The Jacobian of that")
            self.play(FadeIn(steps[2], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("Multiply the joint")
            self.play(FadeIn(steps[3], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("If you only")
            self.play(FadeIn(steps[4], shift=RIGHT * 0.15), run_time=0.6)

    def gamma_beta(self):
        self.slide("gamma-beta", "The total and the share come apart",
                   book_section="s-the-jacobian-at-work-gamma-and-beta-together")
        setup = kit.prose(r"$X \sim \text{Gamma}(a, 1)$ and $Y \sim \text{Gamma}(b, 1)$, independent:",
                          size=th.SIZE_SMALL, width=None)
        f1 = kit.formula(r"f_{U,V}(u,v) = \frac{(uv)^{a-1}e^{-uv}}{\Gamma(a)}\cdot"
                         r"\frac{\big(u(1-v)\big)^{b-1}e^{-u(1-v)}}{\Gamma(b)}\cdot u", size=th.SIZE_MATH_SMALL)
        f2 = kit.formula(r"= \underbrace{\frac{u^{a+b-1}e^{-u}}{\Gamma(a+b)}}_{\text{Gamma}(a+b,\,1)}\cdot"
                         r"\underbrace{\frac{\Gamma(a+b)}{\Gamma(a)\Gamma(b)}\,v^{a-1}(1-v)^{b-1}}_{\text{Beta}(a,\,b)}",
                         size=th.SIZE_MATH_SMALL)
        concl = kit.callout("result", r"$U$ and $V$ are independent: a product on a rectangle. "
                                      r"With $a = 2$, $b = 4$ the share has mean $\tfrac13$.",
                            self.tier, width=10.0, size=th.SIZE_SMALL)
        col = VGroup(setup, f1, f2, concl).arrange(DOWN, buff=0.38)
        setup.align_to(f1, LEFT)
        self.place(col)
        with self.narrate(
            "Take both stage times to be gamma, with shapes a and b and rate 1. "
            "Substitute the inverse into the product of the two gamma densities, and multiply by u. "
            "Collect the powers of u and the powers of v, and the exponentials combine to e to the minus u. "
            "The result splits into a gamma density in u times a beta density in v, on a rectangle. "
            "Three facts fall out at once. "
            "The total is gamma with shape a plus b. "
            "The share is beta with parameters a and b. "
            "And the total and the share are independent. "
            "With shapes 2 and 4, the first stage takes a third of the job on average, whether the job is short "
            "or long."
        ) as t:
            self.play(FadeIn(setup), run_time=0.6)
            t.wait_until("Substitute")
            self.play(Write(f1), run_time=1.4)
            t.wait_until("The result splits")
            self.play(Write(f2), run_time=1.4)
            t.wait_until("And the total and")
            self.play(FadeIn(concl, shift=UP * 0.1), run_time=0.7)

    def gamma_beta_sim(self):
        self.slide("gamma-beta-sim", "Six hundred jobs: the share ignores the total",
                   book_section="s-the-jacobian-at-work-gamma-and-beta-together")
        sc = kit.axes([0, 16, 2], [0, 1, 0.25], width=5.4, height=4.0, x_numbers=[0, 4, 8, 12, 16],
                      y_numbers=[0, 0.5, 1], decimals=1, x_label=r"U\ \text{(total)}", y_label=r"V\ \text{(share)}")
        h1 = kit.axes([0, 1, 0.25], [0, 2.6, 1], width=3.6, height=1.6, x_numbers=[0, 0.5, 1], decimals=1,
                      show_y_axis=False)
        h2 = kit.axes([0, 1, 0.25], [0, 2.6, 1], width=3.6, height=1.6, x_numbers=[0, 0.5, 1], decimals=1,
                      show_y_axis=False)
        t1 = kit.label("short jobs", size=th.SIZE_LABEL, color=self.colors[1])
        t2 = kit.label("long jobs", size=th.SIZE_LABEL, color=self.colors[2])
        right = VGroup(VGroup(t1, h1).arrange(DOWN, buff=0.15, aligned_edge=LEFT),
                       VGroup(t2, h2).arrange(DOWN, buff=0.15, aligned_edge=LEFT)).arrange(DOWN, buff=0.4,
                                                                                            aligned_edge=LEFT)
        group = VGroup(sc, right).arrange(RIGHT, buff=0.8)
        self.place(group)
        group.shift(UP * 0.55)
        lo = GU < G_MED
        d_lo = kit.scatter(sc, GU[lo], GV[lo], color=self.colors[1], radius=0.035, opacity=0.6)
        d_hi = kit.scatter(sc, GU[~lo], GV[~lo], color=self.colors[2], radius=0.035, opacity=0.6)
        split = kit.vline(sc, G_MED, 1.0, color=th.INK_3)
        edges = np.linspace(0, 1, 21)
        b1 = hist(h1, G_LO, edges, self.colors[1])
        b2 = hist(h2, G_HI, edges, self.colors[2])
        beta = lambda v: stats.beta.pdf(v, GA, GB)
        c1 = h1.plot(beta, x_range=[0.001, 0.999, 0.005], color=th.INK, stroke_width=3)
        c2 = h2.plot(beta, x_range=[0.001, 0.999, 0.005], color=th.INK, stroke_width=3)
        foot = kit.prose(rf"Sample correlation of $U, V$: ${G_CORR:.2f}$; of $U^2, V^2$: ${G_CORR2:.2f}$.",
                         size=th.SIZE_LABEL, color=th.INK_3, width=None)
        foot.next_to(group, DOWN, buff=0.2).align_to(group, LEFT)
        with self.narrate(
            "Here is a simulation of six hundred jobs, with the total across and the share up the page. "
            "The cloud shows no trend, and no change in spread from left to right. "
            f"Split the jobs at the median total, about {G_MED:.1f}, into short and long. "
            "The shares of the short jobs follow the beta curve with parameters 2 and 4. "
            "So do the shares of the long jobs. "
            "The correlation between total and share is close to zero, and so is the correlation between their "
            "squares. "
            "That is a probe, not a proof: no finite list of zero correlations establishes independence. "
            "The factorised density does. "
            "The result also needs both stages to share the same rate. "
            "Give them different rates, and the share starts to depend on the total."
        ) as t:
            self.play(Create(sc), run_time=0.7)
            self.play(FadeIn(d_lo), FadeIn(d_hi), run_time=1.0)
            t.wait_until("Split the jobs")
            self.play(Create(split), Create(h1), Create(h2), FadeIn(t1), FadeIn(t2), run_time=0.8)
            t.wait_until("The shares of the short")
            self.play(FadeIn(b1), Create(c1), run_time=0.9)
            t.wait_until("So do the shares")
            self.play(FadeIn(b2), Create(c2), run_time=0.9)
            t.wait_until("The correlation between")
            self.play(FadeIn(foot), run_time=0.6)

    def two_bonuses(self):
        self.slide("two-bonuses", "Two bonuses from one Jacobian",
                   book_section="s-change-of-variables-in-many-dimensions")
        b1 = kit.callout("result", kit.formula(r"B(a,b) = \int_0^1 v^{a-1}(1-v)^{b-1}\,dv = "
                                               r"\frac{\Gamma(a)\,\Gamma(b)}{\Gamma(a+b)}", size=th.SIZE_MATH_SMALL),
                         self.tier, title="The beta function", width=10.0)
        ex = kit.prose(r"For $a = 2$, $b = 4$: $B = \dfrac{1!\,3!}{5!} = \dfrac{1}{20}$.", size=th.SIZE_SMALL,
                       width=None)
        b2 = kit.callout("note", r"Normalise $k$ independent gammas, $G_j/\sum_i G_i$, and the shares are "
                                 r"Dirichlet, independent of the total. The same Jacobian, in $k$ dimensions.",
                         self.tier, title="Many shares at once", width=10.0, size=th.SIZE_SMALL)
        col = VGroup(b1, ex, b2).arrange(DOWN, buff=0.4)
        ex.align_to(b1, LEFT).shift(RIGHT * 0.4)
        self.place(col)
        with self.narrate(
            "The calculation pays out twice more. "
            "The beta density must integrate to 1, so its constant must be right. "
            "That proves the beta function equals gamma of a, times gamma of b, over gamma of a plus b. "
            "With 2 and 4, that is one times six over a hundred and twenty, which is one twentieth. "
            "Second, the same Jacobian works in k dimensions. "
            "Divide k independent gammas by their total, and the shares follow the Dirichlet distribution, "
            "independent of the total. "
            "That is how software draws random proportions."
        ) as t:
            t.wait_until("That proves")
            self.play(FadeIn(b1, shift=UP * 0.1), run_time=0.8)
            t.wait_until("With 2 and 4")
            self.play(FadeIn(ex), run_time=0.6)
            t.wait_until("Second, the same")
            self.play(FadeIn(b2, shift=UP * 0.1), run_time=0.8)

    # Order statistics ----------------------------------------------------------

    def kth_count(self):
        self.slide("kth-count", "The k-th order statistic by counting",
                   book_section="s-order-statistics-beyond-the-extremes")
        line = kit.axes([0, 1, 0.1], [0, 1, 1], width=10.0, height=0.5, show_y_axis=False, x_numbers=[0, 1])
        f = kit.formula(r"f_{X_{(k)}}(x) = \frac{n!}{(k-1)!\,1!\,(n-k)!}\,", r"F(x)^{k-1}", r"\,f(x)\,",
                        r"[1-F(x)]^{n-k}", size=th.SIZE_MATH)
        col = VGroup(line, f).arrange(DOWN, buff=1.2)
        self.place(col)
        pts = [0.08, 0.21, 0.33, 0.47, 0.62, 0.79, 0.9]
        xk = 0.47
        cols = [self.colors[1]] * 3 + [self.color] + [self.colors[3]] * 3
        dots = VGroup(*[Dot(line.c2p(p, 0), radius=0.11, color=c) for p, c in zip(pts, cols)])
        win = Rectangle(width=0.5, height=0.7, stroke_color=self.color, stroke_width=2,
                        fill_color=self.color, fill_opacity=0.08).move_to(line.c2p(xk, 0))
        below = Brace(VGroup(*dots[:3]), DOWN, color=self.colors[1])
        above = Brace(VGroup(*dots[4:]), DOWN, color=self.colors[3])
        bl = kit.math_label(r"k-1 \text{ below}", color=self.colors[1]).next_to(below, DOWN, buff=0.1)
        al = kit.math_label(r"n-k \text{ above}", color=self.colors[3]).next_to(above, DOWN, buff=0.1)
        wl = kit.math_label(r"\text{one in } [x, x+dx]", color=self.color).next_to(win, UP, buff=0.1)
        with self.narrate(
            "The third theme goes past the maximum and minimum to any order statistic. "
            "Sort a sample of n and ask for the density of the k-th smallest value at x. "
            "For it to land in a small interval at x, three things must happen together. "
            "Exactly k minus 1 observations fall below x, each with chance F of x. "
            "One falls in the interval, with chance f of x times its width. "
            "The other n minus k fall above, each with chance 1 minus F. "
            "Count the ways to assign the observations to the three groups, a multinomial coefficient, and "
            "multiply. "
            "With k equal to n you get back the maximum, and with k equal to 1 the minimum."
        ) as t:
            self.play(Create(line), run_time=0.6)
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in dots], lag_ratio=0.1), run_time=1.0)
            t.wait_until("For it to land")
            self.play(FadeIn(win), FadeIn(wl), run_time=0.6)
            t.wait_until("Exactly k minus 1")
            self.play(FadeIn(below), FadeIn(bl), FadeIn(f[1]), run_time=0.8)
            t.wait_until("One falls")
            self.play(FadeIn(f[2]), run_time=0.6)
            t.wait_until("The other n minus k")
            self.play(FadeIn(above), FadeIn(al), FadeIn(f[3]), run_time=0.8)
            t.wait_until("Count the ways")
            self.play(Write(f[0]), run_time=0.9)

    def uniform_beta(self):
        self.slide("uniform-beta", "Seven uniforms split the interval evenly, on average",
                   book_section="s-order-statistics-beyond-the-extremes")
        ax = kit.axes([0, 1, 0.125], [0, 7.5, 1], width=7.6, height=4.2, x_numbers=[0, 0.25, 0.5, 0.75, 1],
                      y_numbers=[0, 2, 4, 6], decimals=2, x_label="x")
        side = VGroup(
            kit.formula(r"X_{(k)} \sim \text{Beta}(k,\ n-k+1)", size=th.SIZE_MATH_SMALL),
            kit.formula(r"\mathbb{E}\big[X_{(k)}\big] = \frac{k}{n+1}", size=th.SIZE_MATH_SMALL),
            note(r"With $n = 7$ the means sit at $\tfrac18, \tfrac28, \dots, \tfrac78$.", width=3.8),
        ).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        palette = [self.colors[1], self.colors[2], self.colors[3], self.color]
        curves = VGroup()
        for k in range(1, 8):
            fk = lambda x, k=k: float(stats.beta.pdf(x, k, 8 - k))
            curves.add(ax.plot(fk, x_range=[0.002, 0.998, 0.004], color=palette[(k - 1) % 4],
                               stroke_width=3))
        ticks = VGroup(*[Line(ax.c2p(k / 8, 0), ax.c2p(k / 8, -0.35), color=th.INK, stroke_width=3)
                         for k in range(1, 8)])
        ticks.shift(DOWN * 0.02)
        with self.narrate(
            "For uniform samples on zero to one, F of x is x, and the density becomes a beta. "
            "The k-th order statistic of n uniforms is beta with parameters k and n minus k plus 1. "
            "Here are all seven for a sample of seven. "
            "The smallest and largest pile up against the edges. "
            "The middle ones are broad humps. "
            "Their means sit at k over 8, so seven points cut the interval into eight pieces of equal expected "
            "length. "
            "For a sample from any continuous distribution, F of the k-th order statistic has this same beta "
            "law."
        ) as t:
            self.play(Create(ax), run_time=0.6)
            t.wait_until("The k-th order")
            self.play(Write(side[0]), run_time=0.8)
            t.wait_until("Here are all")
            self.play(LaggedStart(*[Create(c) for c in curves], lag_ratio=0.2), run_time=2.0)
            t.wait_until("Their means")
            self.play(FadeIn(ticks), Write(side[1]), FadeIn(side[2]), run_time=0.9)

    def median_exact(self):
        self.slide("median-exact", "The exact distribution of a sample median",
                   book_section="s-order-statistics-beyond-the-extremes")
        ax = kit.axes([0, 1, 0.1], [0, 2.6, 0.5], width=7.0, height=4.0, x_numbers=[0, 0.3, 0.5, 0.7, 1],
                      decimals=1, x_label="M", show_y_axis=False)
        side = VGroup(
            kit.formula(r"M = X_{(4)} \sim \text{Beta}(4,4)", size=th.SIZE_MATH_SMALL),
            kit.formula(r"\text{sd}(M) = \tfrac16 \approx 0.167", size=th.SIZE_MATH_SMALL),
            kit.formula(rf"P(0.3 < M < 0.7) = {MED_P:.3f}", size=th.SIZE_MATH_SMALL),
            note(rf"20,000 simulated medians: sd {MEDS.std():.3f}, and {MED_SIM_P:.3f} inside.", width=4.2,
                 color=th.INK_3),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        h = hist(ax, MEDS, np.linspace(0, 1, 41), self.color, opacity=0.3)
        dens = kit.density(ax, MED.pdf, x_range=[0, 1], color=self.color, fill_opacity=0.0)
        shade = kit.tail(ax, dens.curve, 0.3, 0.7, color=self.colors[1], opacity=0.3)
        with self.narrate(
            "The median of seven uniforms is the fourth order statistic, a beta with parameters 4 and 4. "
            "Its standard deviation is one sixth, about 0.17. "
            "The chance that it lands between 0.3 and 0.7 is about 0.75. "
            "Twenty thousand simulated medians fill out the same curve. "
            "This is an exact sampling distribution for a median, with no large-sample approximation. "
            "The sampling distributions chapter builds the same kind of result for the mean."
        ) as t:
            self.play(Create(ax), Write(side[0]), run_time=0.8)
            self.play(Create(dens.curve), run_time=0.8)
            t.wait_until("Its standard")
            self.play(Write(side[1]), run_time=0.7)
            t.wait_until("The chance that")
            self.play(FadeIn(shade), Write(side[2]), run_time=0.8)
            t.wait_until("Twenty thousand")
            self.play(FadeIn(h), FadeIn(side[3]), run_time=1.0)

    def cdf_binomial(self):
        self.slide("cdf-binomial", "An order statistic's cdf is a binomial tail",
                   book_section="s-order-statistics-beyond-the-extremes")
        f = kit.formula(r"P\big(X_{(k)} \le x\big) = P\big(\text{at least } k \text{ of } n \text{ are} \le x\big)"
                        r" = \sum_{j=k}^{n}\binom{n}{j}F(x)^j\,[1-F(x)]^{n-j}", size=th.SIZE_MATH_SMALL)
        ax = kit.axes([-0.5, 7.5, 1], [0, 0.32, 0.1], width=5.8, height=3.0, x_numbers=list(range(8)),
                      x_label=r"j\ \text{bulbs dead by 800 h}", show_y_axis=False)
        side = VGroup(
            note(r"Seven bulbs, exponential lifetimes with mean 1000 hours.", width=4.6),
            kit.formula(rf"F(800) = 1 - e^{{-0.8}} = {BULB_F:.3f}", size=th.SIZE_MATH_SMALL),
            kit.formula(rf"P(\text{{median}} \le 800) = {BULB_LE:.3f}", size=th.SIZE_MATH_SMALL),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        row = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        col = VGroup(f, row).arrange(DOWN, buff=0.6)
        self.place(col)
        pm = stats.binom.pmf(np.arange(8), N7, BULB_F)
        bars = VGroup(*[bar_rect(ax, j - 0.35, j + 0.35, 0, pm[j], self.color if j >= 4 else th.INK_4,
                                 opacity=0.6 if j >= 4 else 0.3) for j in range(8)])
        with self.narrate(
            "There is a quicker route to the cdf, with no integral at all. "
            "The k-th smallest value is at most x exactly when at least k of the n observations are at most x. "
            "That count is binomial, with n trials and success chance F of x. "
            "Take seven bulbs whose lifetimes are exponential with mean a thousand hours. "
            "The chance that one bulb has died by 800 hours is about 0.55. "
            "The median lifetime is at most 800 when four or more of the seven have died. "
            "Add those binomial bars, and the chance is about 0.61. "
            "So the median bulb outlives 800 hours with chance about 0.39."
        ) as t:
            self.play(Write(f), run_time=1.4)
            t.wait_until("Take seven")
            self.play(FadeIn(side[0]), Create(ax), run_time=0.7)
            t.wait_until("The chance that one")
            self.play(Write(side[1]), run_time=0.7)
            t.wait_until("The median lifetime")
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.1), run_time=1.2)
            t.wait_until("Add those")
            self.play(Write(side[2]), run_time=0.7)

    def median_interval(self):
        self.slide("median-interval", "An interval for the median that needs no model",
                   book_section="s-order-statistics-beyond-the-extremes")
        f = kit.formula(r"P\big(X_{(2)} < m < X_{(6)}\big) = P\big(2 \le \text{Bin}(7, \tfrac12) \le 5\big)"
                        rf" = 1 - \tfrac{{16}}{{128}} = {MI_COVER:.3f}", size=th.SIZE_MATH_SMALL)
        ax = kit.axes([-1.3, 1.3, 0.5], [0, 15.5, 1], width=6.0, height=3.6, show_y_axis=False)
        for v, s in [(-1, "0.1"), (0, "1"), (1, "10")]:
            ax.add(kit.math_label(s, size=th.SIZE_LABEL - 2).next_to(ax.c2p(v, 0), DOWN, buff=0.16))
        ax.add(kit.math_label(r"\text{lognormal data, log scale}", size=th.SIZE_LABEL).next_to(
            ax.c2p(1.3, 0), DOWN, buff=0.55).align_to(ax.c2p(1.3, 0), RIGHT))
        side = VGroup(
            note(r"Holds for every continuous distribution: each observation is below the median with "
                 r"chance $\tfrac12$.", width=4.6),
            note(rf"20,000 lognormal samples of 7: {MI_SIM:.3f} of the intervals cover $m = 1$.", width=4.6,
                 color=th.INK_3),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        col = VGroup(f, row).arrange(DOWN, buff=0.55)
        self.place(col)
        segs = VGroup()
        for i in range(15):
            lo, hi = np.log10(LOGN[i, 1]), np.log10(LOGN[i, 5])
            ok = LOGN[i, 1] < 1 < LOGN[i, 5]
            c = self.color if ok else th.BAD
            y = 15 - i
            segs.add(VGroup(Line(ax.c2p(max(lo, -1.3), y), ax.c2p(min(hi, 1.3), y), color=c, stroke_width=4),
                            *[Dot(ax.c2p(float(np.clip(np.log10(v), -1.3, 1.3)), y), radius=0.035, color=th.INK_3)
                              for v in LOGN[i]]))
        mline = DashedLine(ax.c2p(0, 0), ax.c2p(0, 15.5), color=th.INK, stroke_width=2)
        with self.narrate(
            "Counting also gives an interval for a median that needs no model at all. "
            "Each observation falls below the population median m with chance one half, whatever the "
            "distribution. "
            "So the second smallest of seven is below m and the sixth is above it exactly when between 2 and 5 "
            "observations fall below m. "
            "That binomial chance is 0.875. "
            "Here are fifteen samples from a skewed lognormal population, each with its interval from the second "
            "to the sixth value. "
            "Most cover the true median, and the red ones miss. "
            f"Across twenty thousand samples, the share that cover is about {MI_SIM:.3f}, as the count promised. "
            "The confidence intervals and rank methods chapters build on this idea."
        ) as t:
            t.wait_until("So the second")
            self.play(Write(f), run_time=1.4)
            t.wait_until("Here are fifteen")
            self.play(Create(ax), Create(mline), run_time=0.6)
            self.play(LaggedStart(*[FadeIn(s) for s in segs], lag_ratio=0.1), FadeIn(side[0]), run_time=1.6)
            t.wait_until("Across twenty")
            self.play(FadeIn(side[1]), run_time=0.7)

    def range_slide(self):
        self.slide("range", "The minimum and maximum together, and the range",
                   book_section="s-order-statistics-beyond-the-extremes")
        f1 = kit.formula(r"f_{X_{(1)},X_{(n)}}(x,y) = n(n-1)\,[F(y)-F(x)]^{n-2}f(x)f(y),\quad x<y",
                         size=th.SIZE_MATH_SMALL)
        ax = kit.axes([0, 1, 0.1], [0, 3.2, 1], width=6.0, height=3.2, x_numbers=[0, 0.5, 0.75, 1], decimals=2,
                      x_label="r", show_y_axis=False)
        side = VGroup(
            kit.formula(r"f_R(r) = 42\,r^5(1-r)", size=th.SIZE_MATH_SMALL),
            kit.formula(r"\mathbb{E}[R] = \tfrac{n-1}{n+1} = 0.75", size=th.SIZE_MATH_SMALL),
            note(rf"20,000 simulated ranges: mean {RANGES.mean():.3f}.", width=4.2, color=th.INK_3),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        col = VGroup(f1, row).arrange(DOWN, buff=0.55)
        self.place(col)
        h = hist(ax, RANGES, np.linspace(0, 1, 41), self.color, opacity=0.3)
        dens = kit.density(ax, lambda r: 42 * r**5 * (1 - r), x_range=[0, 1], color=self.color, fill_opacity=0.0)
        mean = kit.vline(ax, 0.75, 2.9, color=self.colors[1])
        with self.narrate(
            "The same counting with two special points gives the joint density of the minimum and the maximum. "
            "Its support is the triangle where the minimum is below the maximum, so the two are dependent. "
            "Integrate along lines where the gap is fixed, and you get the density of the range. "
            "For seven uniforms it is 42 r to the fifth, times 1 minus r. "
            "The expected range is 6 over 8, or 0.75. "
            "Twenty thousand simulated ranges agree. "
            "Because this distribution is known and cheap, quality control charts estimate spread from the "
            "range of small samples."
        ) as t:
            self.play(Write(f1), run_time=1.2)
            t.wait_until("Integrate along")
            self.play(Create(ax), run_time=0.6)
            t.wait_until("For seven uniforms")
            self.play(Create(dens.curve), Write(side[0]), run_time=1.0)
            t.wait_until("The expected range")
            self.play(Create(mean), Write(side[1]), run_time=0.8)
            t.wait_until("Twenty thousand")
            self.play(FadeIn(h), FadeIn(side[2]), run_time=0.9)

    # The bivariate normal ------------------------------------------------------

    def bvn_build(self):
        self.slide("bvn-build", "Correlated normals from two independent ones",
                   book_section="s-the-bivariate-normal-built-from-independent-pieces")
        ax = kit.axes([-3.2, 3.2, 1], [-3.2, 3.2, 1], width=4.4, height=4.4, x_numbers=[-2, 0, 2],
                      y_numbers=[-2, 0, 2])
        forms = VGroup(
            kit.formula(r"X = \mu_X + \sigma_X Z_1", size=th.SIZE_MATH_SMALL),
            kit.formula(r"Y = \mu_Y + \sigma_Y\big(\rho Z_1 + \sqrt{1-\rho^2}\,Z_2\big)", size=th.SIZE_MATH_SMALL),
            kit.formula(r"\operatorname{Var}(Y) = \sigma_Y^2(\rho^2 + 1 - \rho^2) = \sigma_Y^2",
                        size=th.SIZE_MATH_SMALL),
            kit.formula(r"\operatorname{Cov}(X,Y) = \rho\,\sigma_X\sigma_Y", size=th.SIZE_MATH_SMALL),
        ).arrange(DOWN, buff=0.38, aligned_edge=LEFT)
        group = VGroup(ax, forms).arrange(RIGHT, buff=0.7)
        self.place(group)
        z1, z2 = BV_Z[:, 0], BV_Z[:, 1]
        dots = kit.scatter(ax, z1, z2, color=self.color, radius=0.035, opacity=0.65)
        target = kit.scatter(ax, z1, RHO * z1 + np.sqrt(1 - RHO**2) * z2, color=self.color, radius=0.035,
                             opacity=0.65)
        tag0 = kit.math_label(r"(Z_1, Z_2)", color=th.INK_2).next_to(ax, UP, buff=0.1)
        tag1 = kit.math_label(r"\rho = 0.6", color=self.color).next_to(ax, UP, buff=0.1)
        with self.narrate(
            "The fourth theme builds the bivariate normal from two independent standard normals. "
            "Start with a round cloud of independent pairs, Z 1 and Z 2. "
            "Let X be a shifted and scaled Z 1. "
            "Let Y mix Z 1 and Z 2, with weights ρ and the square root of 1 minus ρ squared. "
            "With ρ equal to 0.6, the cloud tilts into an ellipse. "
            "The variance of Y is σ Y squared times ρ squared plus 1 minus ρ squared, which is σ Y squared. "
            "The covariance comes only from the shared Z 1, so it is ρ times the two standard deviations. "
            "This is also how software simulates correlated normals."
        ) as t:
            self.play(Create(ax), FadeIn(dots), FadeIn(tag0), run_time=1.0)
            t.wait_until("Let X be")
            self.play(Write(forms[0]), run_time=0.7)
            t.wait_until("Let Y mix")
            self.play(Write(forms[1]), run_time=0.9)
            t.wait_until("With ρ equal")
            self.play(Transform(dots, target), FadeOut(tag0), FadeIn(tag1), run_time=1.6)
            t.wait_until("The variance of Y")
            self.play(Write(forms[2]), run_time=0.8)
            t.wait_until("The covariance comes")
            self.play(Write(forms[3]), run_time=0.8)

    def bvn_conditional(self):
        self.slide("bvn-conditional", "Fixing X fixes Z₁ and leaves Z₂ alone",
                   book_section="s-the-bivariate-normal-built-from-independent-pieces")
        d = kit.Derivation([
            r"X = x \ &\Longrightarrow\ Z_1 = \frac{x-\mu_X}{\sigma_X}",
            r"Y &= \mu_Y + \rho\,\sigma_Y\,\frac{x-\mu_X}{\sigma_X} + \sigma_Y\sqrt{1-\rho^2}\,Z_2",
            r"Y \mid X = x \ &\sim\ N\!\left(\mu_Y + \rho\,\frac{\sigma_Y}{\sigma_X}(x-\mu_X),\ "
            r"\sigma_Y^2(1-\rho^2)\right)",
        ], size=th.SIZE_MATH_SMALL)
        notes = VGroup(
            note(r"The mean is a straight line with slope $\rho\,\sigma_Y/\sigma_X$: the regression line.",
                 width=11),
            note(r"The variance shrinks by $1-\rho^2$, the same at every $x$.", width=11),
        ).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        col = VGroup(d, notes).arrange(DOWN, buff=0.6, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "In this form, conditioning is transparent. "
            "Knowing X equals x pins down Z 1. "
            "Substitute it into Y, and the only randomness left is Z 2, which X knows nothing about. "
            "So Y given X is normal. "
            "Its mean is a straight line in x, with slope ρ times σ Y over σ X, the regression line from the "
            "chapter on fitting a line. "
            "Its variance is σ Y squared times 1 minus ρ squared, smaller than before and the same at every x. "
            "The postgraduate lecture gives the matrix version for any number of variables."
        ) as t:
            t.wait_until("Knowing X")
            self.play(d.show(0), run_time=0.8)
            t.wait_until("Substitute it")
            self.play(d.show(1), run_time=0.8)
            t.wait_until("So Y given X")
            self.play(d.show(2), run_time=0.9)
            t.wait_until("Its mean is")
            self.play(FadeIn(notes[0]), run_time=0.6)
            t.wait_until("Its variance is")
            self.play(FadeIn(notes[1]), run_time=0.6)

    def exam_setup(self):
        self.slide("exam-setup", "A mock exam predicts the final, but only partly",
                   book_section="s-the-bivariate-normal-built-from-independent-pieces")
        ax = kit.axes([20, 100, 10], [0, 0.056, 0.01], width=7.2, height=3.8, x_numbers=[20, 40, 60, 72, 80, 100],
                      x_label=r"\text{final score}", show_y_axis=False)
        side = VGroup(
            note(r"Mock and final: both $N(60, 10^2)$, $\rho = 0.6$.", width=4.4),
            kit.formula(r"\mathbb{E}[\text{final}\mid 80] = 60 + 0.6 \times 20 = 72", size=th.SIZE_MATH_SMALL),
            kit.formula(r"\text{sd} = 10\sqrt{1 - 0.36} = 8", size=th.SIZE_MATH_SMALL),
            kit.formula(rf"P(\text{{final}} > 80 \mid 80) = {EX_P:.3f}", size=th.SIZE_MATH_SMALL),
        ).arrange(DOWN, buff=0.38, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        marg = kit.density(ax, lambda v: stats.norm.pdf(v, EX_MU, EX_SD), color=th.INK_4, fill_opacity=0.0)
        marg.curve.set_stroke(width=2.5)
        cond = kit.density(ax, lambda v: stats.norm.pdf(v, EX_CM, EX_CS), color=self.color, fill_opacity=0.12)
        tail = kit.tail(ax, cond.curve, 80, 100, color=self.colors[1], opacity=0.45)
        v80 = kit.vline(ax, 80, 0.054, color=th.INK)
        v72 = kit.vline(ax, 72, stats.norm.pdf(72, EX_CM, EX_CS), color=self.color)
        with self.narrate(
            "Here it is with numbers. "
            "Scores on a mock exam and on the final are both normal with mean 60 and standard deviation 10, and "
            "their correlation is 0.6. "
            "A student scores 80 on the mock, two standard deviations above the mean. "
            "The conditional mean of her final is 60 plus 0.6 times 20, which is 72. "
            "That is only 1.2 standard deviations above the mean. "
            "The conditional standard deviation is 10 times the root of 0.64, which is 8. "
            "So the chance she beats her mock score on the final is the chance a normal exceeds one standard "
            "deviation above its mean, about 0.16."
        ) as t:
            self.play(Create(ax), Create(marg.curve), FadeIn(side[0]), run_time=1.0)
            t.wait_until("A student scores")
            self.play(Create(v80), run_time=0.6)
            t.wait_until("The conditional mean of her")
            self.play(Create(cond.curve), FadeIn(cond.area), Create(v72), Write(side[1]), run_time=1.2)
            t.wait_until("The conditional standard")
            self.play(Write(side[2]), run_time=0.7)
            t.wait_until("So the chance")
            self.play(FadeIn(tail), Write(side[3]), run_time=0.8)

    def regression_sim(self):
        self.slide("regression-sim", "Top of the class on the mock, nearer average on the final",
                   book_section="s-the-bivariate-normal-built-from-independent-pieces")
        ax = kit.axes([25, 95, 5], [25, 95, 5], width=4.8, height=4.8, x_numbers=[30, 60, 90], y_numbers=[30, 60, 90],
                      x_label=r"\text{mock}", y_label=r"\text{final}")
        rows = [
            [r"top tenth on mock", f"${TOP_M:.1f}$", f"${TOP_F:.1f}$"],
            [r"top tenth on final", f"${TOPF_M:.1f}$", f"${TOPF_F:.1f}$"],
        ]
        tab = kit.table(rows, header=["group", "mock", "final"], align=["l", "r", "r"], size=th.SIZE_SMALL)
        leg = kit.legend([(r"y = x", th.INK_3), (r"\mathbb{E}[\text{final}\mid \text{mock}]", self.colors[1])])
        side = VGroup(tab, leg).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.7)
        self.place(group)
        keep = (MOCK > 25) & (MOCK < 95) & (FINAL > 25) & (FINAL < 95)
        base = kit.scatter(ax, MOCK[keep & ~TOP], FINAL[keep & ~TOP], color=th.INK_4, radius=0.022, opacity=0.5)
        top = kit.scatter(ax, MOCK[keep & TOP], FINAL[keep & TOP], color=self.color, radius=0.03, opacity=0.85)
        diag = DashedLine(ax.c2p(25, 25), ax.c2p(95, 95), color=th.INK_3, stroke_width=2)
        reg = Line(ax.c2p(25, 60 + RHO * (25 - 60)), ax.c2p(95, 60 + RHO * 35), color=self.colors[1],
                   stroke_width=4)
        cen = Dot(ax.c2p(TOP_M, TOP_F), radius=0.09, color=self.colors[1])
        with self.narrate(
            "Simulate fifteen hundred students and plot final against mock. "
            "Pick out the top tenth on the mock, in colour. "
            f"Their average mock score is about {TOP_M:.0f}. "
            f"Their average final is about {TOP_F:.0f}, lower, and close to the conditional-mean line rather "
            "than the diagonal. "
            "Then run it backwards. "
            f"The top tenth on the final averaged about {TOPF_M:.0f} on the mock. "
            "Extreme values in one variable come with less extreme values in the other, in both directions. "
            "Nothing in the model pulls anyone towards the mean: the effect comes entirely from a correlation "
            "below one."
        ) as t:
            self.play(Create(ax), FadeIn(base), FadeIn(top), run_time=1.2)
            t.wait_until("Pick out")
            self.play(Indicate(top, color=self.color, scale_factor=1.0), Create(diag), FadeIn(leg[0]), run_time=1.0)
            t.wait_until("Their average mock")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(VGroup(*tab.cells[1])),
                      run_time=0.7)
            t.wait_until("Their average final")
            self.play(Create(reg), FadeIn(leg[1]), FadeIn(cen, scale=0.5), run_time=0.9)
            t.wait_until("The top tenth on the final")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.7)

    def regression_illusion(self):
        self.slide("regression-illusion", "A tutoring scheme that does nothing still looks good",
                   book_section="s-the-bivariate-normal-built-from-independent-pieces")
        ax = kit.axes([20, 85, 5], [0, 3, 1], width=9.0, height=2.6, x_numbers=[40, 50, 60, 70, 80],
                      x_label=r"\text{average score}", show_y_axis=False)
        box = kit.callout("warning", r"Select people for extreme first readings and their second readings move "
                                     r"towards the mean on their own. Compare with an untreated group chosen the "
                                     r"same way.", self.tier, width=10.5, size=th.SIZE_SMALL)
        col = VGroup(ax, box).arrange(DOWN, buff=0.6)
        self.place(col)

        def row(y, a, b, name, color):
            p, q = ax.c2p(a, y), ax.c2p(b, y)
            return VGroup(
                Dot(p, radius=0.09, color=th.INK_3),
                Arrow(p, q, buff=0.1, color=color, stroke_width=5, max_tip_length_to_length_ratio=0.25),
                Dot(q, radius=0.09, color=color),
                kit.label(name, size=th.SIZE_LABEL, color=color).next_to(ax.c2p(20, y), RIGHT, buff=0.1),
                kit.math_label(rf"{b - a:+.1f}", color=color).next_to((p + q) / 2, UP, buff=0.12),
            )

        bot = row(2.2, BOT_M, BOT_F, "bottom tenth", self.color)
        top = row(0.9, TOP_M, TOP_F, "top tenth", self.colors[1])
        with self.narrate(
            "Regression to the mean fools people every year. "
            "Suppose the school gives extra tutoring to the bottom tenth on the mock. "
            f"In the simulation, with no tutoring at all, that group's average rises by about {BOT_F - BOT_M:.0f} "
            "points on the final. "
            "A report would credit the tutoring. "
            "The top tenth falls by about as much, and nobody blames their teachers. "
            "Both moves are the same correlation at work. "
            "The cure is a comparison group, chosen the same way, that does not get the treatment."
        ) as t:
            self.play(Create(ax), run_time=0.6)
            t.wait_until("In the simulation")
            self.play(FadeIn(bot[0]), FadeIn(bot[3]), run_time=0.4)
            self.play(GrowArrow(bot[1]), FadeIn(bot[2]), FadeIn(bot[4]), run_time=0.9)
            t.wait_until("The top tenth falls")
            self.play(FadeIn(top[0]), FadeIn(top[3]), run_time=0.4)
            self.play(GrowArrow(top[1]), FadeIn(top[2]), FadeIn(top[4]), run_time=0.9)
            t.wait_until("The cure")
            self.play(FadeIn(box, shift=UP * 0.1), run_time=0.7)

    # Three strengths of unrelated ----------------------------------------------

    def three_rungs(self):
        self.slide("three-rungs", "Three strengths of unrelated",
                   book_section="s-assumptions-and-a-concrete-failure-for-each")
        chain = kit.formula(r"X, Y \text{ independent}", r"\ \Longrightarrow\ ", r"\mathbb{E}[Y\mid X] = \mathbb{E}[Y]",
                            r"\ \Longrightarrow\ ", r"\operatorname{Cov}(X,Y) = 0", size=th.SIZE_MATH_SMALL)
        proof = kit.formula(r"\mathbb{E}[XY] = \mathbb{E}\big[X\,\mathbb{E}[Y\mid X]\big] = "
                            r"\mathbb{E}[X]\,\mathbb{E}[Y]", size=th.SIZE_MATH_SMALL)
        names = VGroup(
            kit.label("independent", size=th.SIZE_LABEL, color=self.color),
            kit.label("mean-independent", size=th.SIZE_LABEL, color=self.colors[1]),
            kit.label("uncorrelated", size=th.SIZE_LABEL, color=self.colors[3]),
        )
        for n, part in zip(names, [chain[0], chain[2], chain[4]]):
            n.next_to(part, UP, buff=0.3)
        notes = VGroup(
            note(r"Neither arrow reverses.", width=11),
            note(r"The undergraduate lecture's $X$ and $X^2$ is uncorrelated but not mean-independent. "
                 r"The next two slides separate the top two rungs.", width=11, color=th.INK_3),
        ).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        col = VGroup(VGroup(names, chain), proof, notes).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "The fifth theme is about the word unrelated, which hides three different claims. "
            "The strongest is independence. "
            "Weaker is mean independence: the conditional mean of Y is the same whatever X is. "
            "Weakest is zero covariance. "
            "Independence gives mean independence at once. "
            "Mean independence gives zero covariance by the tower law: the mean of X Y is the mean of X times "
            "the conditional mean, which is a constant. "
            "Neither arrow reverses. "
            "The undergraduate lecture's example of X and X squared is uncorrelated, yet its conditional mean "
            "moves, so it sits on the bottom rung. "
            "The next two slides separate the top two."
        ) as t:
            t.wait_until("The strongest")
            self.play(FadeIn(chain[0]), FadeIn(names[0]), run_time=0.6)
            t.wait_until("Weaker is")
            self.play(FadeIn(chain[1]), FadeIn(chain[2]), FadeIn(names[1]), run_time=0.6)
            t.wait_until("Weakest is")
            self.play(FadeIn(chain[3]), FadeIn(chain[4]), FadeIn(names[2]), run_time=0.6)
            t.wait_until("Mean independence gives")
            self.play(Write(proof), run_time=1.0)
            t.wait_until("Neither arrow")
            self.play(FadeIn(notes[0]), run_time=0.5)
            t.wait_until("The undergraduate lecture's")
            self.play(FadeIn(notes[1]), run_time=0.6)

    def ring(self):
        self.slide("ring", "Mean-independent, yet dependent: points on a ring",
                   book_section="s-assumptions-and-a-concrete-failure-for-each")
        ax = kit.axes([-1.3, 1.3, 0.5], [-1.3, 1.3, 0.5], width=4.6, height=4.6, x_numbers=[-1, 0, 1],
                      y_numbers=[-1, 0, 1], x_label="X", y_label="Y")
        side = VGroup(
            kit.formula(r"\mathbb{E}[Y \mid X = x] = 0 \text{ for every } x", size=th.SIZE_MATH_SMALL),
            kit.formula(r"|Y| = \sqrt{1 - X^2}", size=th.SIZE_MATH_SMALL),
            note(r"Knowing $X$ leaves only the sign of $Y$ unknown.", width=4.6),
        ).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.8)
        self.place(group)
        dots = kit.scatter(ax, RING_X, RING_Y, color=th.INK_4, radius=0.035, opacity=0.7)
        x0 = ValueTracker(-0.9)

        def slice_():
            x = x0.get_value()
            y = np.sqrt(1 - x * x)
            return VGroup(
                DashedLine(ax.c2p(x, -1.25), ax.c2p(x, 1.25), color=th.INK_3, stroke_width=th.STROKE_HAIRLINE),
                Dot(ax.c2p(x, y), radius=0.09, color=self.color),
                Dot(ax.c2p(x, -y), radius=0.09, color=self.color),
                Dot(ax.c2p(x, 0), radius=0.08, color=self.colors[1]),
            )

        sl = always_redraw(slice_)
        with self.narrate(
            "Pick a point at random on a ring of radius 1. "
            "By symmetry, the covariance of its coordinates is zero. "
            "Slide a vertical line across. "
            "At every x, the two possible values of Y are mirror images, so their average, the conditional mean, "
            "is zero. "
            "That is mean independence. "
            "Yet the size of Y is fixed by X: at x equal to 0.6, Y must be 0.8 or minus 0.8. "
            "The variables are as dependent as they can be, short of one determining the other completely."
        ) as t:
            self.play(Create(ax), FadeIn(dots), run_time=1.0)
            t.wait_until("Slide a vertical")
            self.add(sl)
            self.play(x0.animate.set_value(0.6), run_time=t.until("That is mean") - 0.1)
            self.play(Write(side[0]), run_time=0.7)
            t.wait_until("Yet the size")
            self.play(Write(side[1]), run_time=0.7)
            t.wait_until("The variables are")
            self.play(FadeIn(side[2]), run_time=0.6)

    def fan(self):
        self.slide("fan", "Errors that average zero but still depend on x",
                   book_section="s-assumptions-and-a-concrete-failure-for-each")
        ax = lax([0, 10, 1], -12, 12, 4, width=6.6, height=4.2, x_numbers=[0, 2, 4, 6, 8, 10], x_label="x",
                 y_ticks=[-8, 0, 8], y_label=r"\text{error}")
        side = VGroup(
            kit.formula(r"\varepsilon = (0.5 + 0.4x)\,W", size=th.SIZE_MATH_SMALL),
            kit.formula(r"\mathbb{E}[\varepsilon \mid X] = 0", size=th.SIZE_MATH_SMALL),
            kit.formula(r"\text{sd}(\varepsilon\mid X=x) = 0.5 + 0.4x", size=th.SIZE_MATH_SMALL),
            note(r"Regression's assumption is the middle rung. Standard errors that assume constant spread need "
                 r"more.", width=4.4, color=th.INK_3),
        ).arrange(DOWN, buff=0.38, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        dots = VGroup(*[Dot(at(ax, x, r), radius=0.035, color=self.color, fill_opacity=0.7, stroke_width=0)
                        for x, r in zip(FAN_X, FAN_R) if abs(r) < 11.8])
        zl = zero_line(ax, [0, 10])
        env = VGroup(
            DashedLine(at(ax, 0, 1.0), at(ax, 10, 9.0), color=self.colors[1], stroke_width=2.5),
            DashedLine(at(ax, 0, -1.0), at(ax, 10, -9.0), color=self.colors[1], stroke_width=2.5),
        )
        with self.narrate(
            "The ring looks artificial, but the same gap appears in every regression. "
            "Here are errors around a fitted line, where the spread grows with x. "
            "At each x the errors average zero, so they are mean independent of x. "
            "But their size depends on x: the standard deviation is about 0.9 at x equal to 1, and 4.1 at x equal to 9. "
            "The dashed lines mark two standard deviations. "
            "Regression needs only the middle rung for its line to target the conditional mean. "
            "The usual standard errors also assume constant spread, and this fan breaks that."
        ) as t:
            self.play(Create(ax), Create(zl), run_time=0.7)
            t.wait_until("Here are errors")
            self.play(FadeIn(dots), Write(side[0]), run_time=1.0)
            t.wait_until("At each x")
            self.play(Write(side[1]), run_time=0.7)
            t.wait_until("But their size")
            self.play(Write(side[2]), run_time=0.7)
            t.wait_until("The dashed lines")
            self.play(Create(env), run_time=0.8)
            t.wait_until("Regression needs")
            self.play(FadeIn(side[3]), run_time=0.6)

    # Traps -------------------------------------------------------------------

    def triangle_trap(self):
        self.slide("triangle-trap", "A formula that factors on a triangle is not independence",
                   book_section="s-assumptions-and-a-concrete-failure-for-each")
        sq = kit.axes([0, 1, 0.25], [0, 1, 0.25], width=4.0, height=4.0, x_numbers=[0, 0.5, 1],
                      y_numbers=[0, 0.5, 1], decimals=1, x_label="x", y_label="y")
        side = VGroup(
            kit.formula(r"f(x,y) = 6x,\quad 0 < x < y < 1", size=th.SIZE_MATH_SMALL),
            kit.formula(r"f_X(x) = 6x(1-x), \qquad f_Y(y) = 3y^2", size=th.SIZE_MATH_SMALL),
            kit.formula(r"f_X f_Y \ne f", size=th.SIZE_MATH_SMALL),
            note(r"The indicator $\mathbf{1}\{x<y\}$ is part of the density, and it ties $x$ to $y$.",
                 width=5.2, color=th.INK_3),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(sq, side).arrange(RIGHT, buff=0.8)
        self.place(group)
        tri = Polygon(sq.c2p(0, 0), sq.c2p(1, 1), sq.c2p(0, 1), stroke_width=0, fill_color=self.color,
                      fill_opacity=0.18)
        p_in = Dot(sq.c2p(0.25, 0.5), radius=0.08, color=self.colors[1])
        p_out = Dot(sq.c2p(0.5, 0.25), radius=0.08, color=th.BAD)
        t_in = kit.math_label(r"f = 1.5,\ f_Xf_Y = 0.84", color=self.colors[1]).next_to(p_in, UP, buff=0.12)
        t_out = kit.math_label(r"f = 0,\ f_Xf_Y = 0.28", color=th.BAD).next_to(p_out, DOWN, buff=0.12)
        t_out.shift(RIGHT * 0.3)
        with self.narrate(
            "The sixth theme collects traps. "
            "The first is a density that looks as if it factors. "
            "Take f equal to 6 x on the triangle where x is below y. "
            "It is a function of x times the constant function of y, so it is tempting to call X and Y "
            "independent. "
            "Work out the marginals: 6 x times 1 minus x, and 3 y squared. "
            "Inside the triangle, at a quarter and a half, the joint density is 1.5 but the product is 0.84. "
            "Below the diagonal the joint density is zero, while the product is not. "
            "The support is part of the formula, and a triangle ties the variables together."
        ) as t:
            self.play(Create(sq), Write(side[0]), run_time=0.9)
            t.wait_until("Take f equal")
            self.play(FadeIn(tri), run_time=0.6)
            t.wait_until("Work out")
            self.play(Write(side[1]), run_time=0.9)
            t.wait_until("Inside the triangle")
            self.play(FadeIn(p_in, scale=0.5), FadeIn(t_in), Write(side[2]), run_time=0.8)
            t.wait_until("Below the diagonal")
            self.play(FadeIn(p_out, scale=0.5), FadeIn(t_out), run_time=0.8)
            t.wait_until("The support is part")
            self.play(FadeIn(side[3]), run_time=0.6)

    def cauchy_ratio(self):
        self.slide("cauchy-ratio", "The ratio of two normals has no mean",
                   book_section="s-assumptions-and-a-concrete-failure-for-each")
        top = float(np.ceil(CAU_RUN.max() + 1))
        bottom = float(np.floor(min(CAU_RUN.min(), NOR_RUN.min()) - 1))
        ax = lax([0, 5000, 500], bottom, top, 2, width=7.6, height=4.0, x_numbers=[0, 1000, 2000, 3000, 4000, 5000],
                 x_label=r"n", y_ticks=[v for v in range(int(bottom), int(top) + 1) if v % 4 == 0],
                 y_label=r"\text{running mean}")
        side = VGroup(
            kit.formula(r"Z_1/Z_2 \sim \text{Cauchy}", size=th.SIZE_MATH_SMALL),
            note(r"No mean, no moment generating function.", width=4.2),
            note(rf"Draw {CAU_J + 1} is about {abs(CAU[CAU_J]):,.0f} in size.", width=4.2, color=th.INK_3),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        idx = np.unique(np.concatenate([np.arange(0, 5000, 5), [CAU_J - 1, CAU_J, CAU_J + 1, 4999]]))
        idx = idx[(idx >= 0) & (idx < 5000)]

        def path(run, color, width=3):
            pts = [at(ax, i + 1, float(np.clip(run[i], bottom, top))) for i in idx]
            return VMobject(color=color, stroke_width=width).set_points_as_corners(pts)

        zl = zero_line(ax, [0, 5000])
        nor = path(NOR_RUN, th.INK_4, 3)
        cau = path(CAU_RUN, self.color, 3)
        leg = kit.legend([(r"\text{normal draws}", th.INK_4), (r"\text{ratios } Z_1/Z_2", self.color)])
        leg.next_to(ax.c2p(5000, top - bottom), DL, buff=0.1)
        with self.narrate(
            "The second trap is a method used where it cannot work. "
            "Divide one independent standard normal by another, and the ratio has a Cauchy distribution. "
            "The Cauchy has no mean, so it has no moment generating function, and the generating-function method "
            "offers nothing. "
            "Watch running averages. "
            "The average of normal draws settles at zero. "
            f"The average of the ratios wanders, then jumps when draw {CAU_J + 1} lands near "
            f"{abs(CAU[CAU_J]) / 1000:.0f} thousand. "
            "The average of n Cauchy variables is again standard Cauchy, however large n is, so it never "
            "settles. "
            "The large samples chapter explains why the usual laws need a mean."
        ) as t:
            self.play(Create(ax), Create(zl), Write(side[0]), run_time=0.9)
            t.wait_until("The Cauchy has")
            self.play(FadeIn(side[1]), run_time=0.6)
            t.wait_until("The average of normal")
            self.play(Create(nor), FadeIn(leg[0]), run_time=1.4)
            t.wait_until("The average of the ratios")
            self.play(Create(cau), FadeIn(leg[1]), run_time=2.2)
            self.play(FadeIn(side[2]), run_time=0.5)

    def bk_strips(self):
        self.slide("bk-strips", "Conditioning on X = Y: two strips, two answers",
                   book_section="s-two-measure-theoretic-traps")

        def panel(mask, poly_pts, color, head, mean):
            ax = kit.axes([0, 1, 0.5], [0, 1, 0.5], width=3.7, height=3.7, x_numbers=[0, 1], y_numbers=[0, 1],
                          x_label="x", y_label="y")
            h = kit.prose(head, size=th.SIZE_SMALL, width=None)
            m = kit.prose(rf"mean of $X$ in the strip: ${mean:.2f}$", size=th.SIZE_SMALL, color=color, width=None)
            return VGroup(h, ax, m).arrange(DOWN, buff=0.3), ax, mask, poly_pts, color

        lp = panel(BK_D, None, self.colors[1], r"$|Y - X| < 0.05$", BK_DM)
        rp = panel(BK_Q, None, self.colors[3], r"$|Y/X - 1| < 0.1$", BK_QM)
        row = VGroup(lp[0], rp[0]).arrange(RIGHT, buff=1.4)
        self.place(row)
        stuff = []
        for grp, ax, mask, _, color in (lp, rp):
            faint = kit.scatter(ax, BK_X[~mask], BK_Y[~mask], color=th.INK_4, radius=0.02, opacity=0.35)
            hot = kit.scatter(ax, BK_X[mask], BK_Y[mask], color=color, radius=0.035, opacity=0.9)
            stuff.append((faint, hot))
        band = Polygon(lp[1].c2p(0, 0.05), lp[1].c2p(0.95, 1), lp[1].c2p(1, 1), lp[1].c2p(1, 0.95),
                       lp[1].c2p(0.05, 0), lp[1].c2p(0, 0), stroke_color=self.colors[1], stroke_width=2,
                       fill_opacity=0)
        wedge = Polygon(rp[1].c2p(0, 0), rp[1].c2p(1 / 1.1, 1), rp[1].c2p(1, 1), rp[1].c2p(1, 0.9),
                        stroke_color=self.colors[3], stroke_width=2, fill_opacity=0)
        with self.narrate(
            "The last trap is subtler, and it comes from the Going deeper section of the postgraduate page. "
            "Take X and Y independent and uniform on zero to one, and ask for the mean of X given that X equals "
            "Y. "
            "That event has probability zero, so you must approach it through a thin strip. "
            "One way is the strip where Y minus X is close to zero, a band of constant width. "
            f"The points inside have X averaging about {BK_DM:.2f}. "
            "Another way is the strip where Y over X is close to 1, a wedge that widens to the right. "
            f"There X averages about {BK_QM:.2f}. "
            "Both strips shrink onto the same diagonal, yet they give different answers."
        ) as t:
            self.play(FadeIn(lp[0][1]), FadeIn(rp[0][1]), FadeIn(stuff[0][0]), FadeIn(stuff[0][1]),
                      FadeIn(stuff[1][0]), FadeIn(stuff[1][1]), run_time=0.9)
            t.wait_until("One way is")
            self.play(FadeIn(lp[0][0]), Create(band), Indicate(stuff[0][1], scale_factor=1.0), run_time=1.0)
            t.wait_until("The points inside")
            self.play(FadeIn(lp[0][2]), run_time=0.6)
            t.wait_until("Another way")
            self.play(FadeIn(rp[0][0]), Create(wedge), Indicate(stuff[1][1], scale_factor=1.0), run_time=1.0)
            t.wait_until("There X averages")
            self.play(FadeIn(rp[0][2]), run_time=0.6)

    def bk_explain(self):
        self.slide("bk-explain", "Say what you condition on", book_section="s-two-measure-theoretic-traps")
        rows = [
            [r"$D = Y - X$", r"$|J| = 1$", r"$f(x \mid D = 0) = 1$", r"$\tfrac12$"],
            [r"$Q = Y/X$", r"$|J| = x$", r"$f(x \mid Q = 1) = 2x$", r"$\tfrac23$"],
        ]
        tab = kit.table(rows, header=["route", "Jacobian", "conditional density of $X$", "mean"],
                        align=["l", "l", "l", "c"], size=th.SIZE_SMALL)
        box = kit.callout("warning", r"A conditional distribution given a zero-probability event depends on the "
                                     r"variable you condition on, not only on the event.", self.tier, width=10.5,
                          size=th.SIZE_SMALL)
        foot = kit.prose(r"With $10^7$ points the strip means are $0.500$ and $0.664$.", size=th.SIZE_SMALL,
                         color=th.INK_3, width=None)
        col = VGroup(tab, box, foot).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.narrate(
            "The Jacobian explains the difference. "
            "Change variables from x and y to x and the difference D, and the Jacobian is 1. "
            "Given D equals zero, X stays uniform, with mean one half. "
            "Change to x and the ratio Q instead, and the Jacobian is x. "
            "Given Q equals 1, X has density 2 x, with mean two thirds. "
            "Both are correct. "
            "They answer two different questions that happen to share a zero-probability event. "
            "With continuous variables, always say which variable you condition on."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.6)
            t.wait_until("Change variables from")
            self.play(FadeIn(VGroup(*tab.cells[1])), run_time=0.8)
            t.wait_until("Change to x and the ratio")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.8)
            t.wait_until("They answer")
            self.play(FadeIn(box, shift=UP * 0.1), FadeIn(foot), run_time=0.8)

    # Worked example ----------------------------------------------------------

    def hire_setup(self):
        self.slide("hire-setup", "Worked example: hiring the top scorer of five", book_section="s-a-worked-example")
        rows = kit.bullets(
            [
                r"Five candidates; true abilities $X_1,\dots,X_5$ i.i.d.\ $N(0,1)$.",
                r"Test scores $Y_i = 0.6\,X_i + 0.8\,W_i$, with $W_i$ independent $N(0,1)$: "
                r"each pair is bivariate normal with $\rho = 0.6$.",
                r"You hire the candidate with the highest score.",
                r"Question: what is the hire's expected ability?",
            ],
            size=th.SIZE_BODY, width=11.4, marker_color=self.color,
        )
        self.place(rows)
        with self.narrate(
            "A worked example ties the themes together. "
            "Five candidates apply for a job. "
            "Their true abilities are independent standard normals, measured in standard deviations. "
            "Each sits a test whose score correlates 0.6 with ability, built from ability plus independent noise, "
            "the bivariate normal recipe. "
            "You hire whoever scores highest. "
            "How good, on average, is the person you hire?"
        ) as t:
            t.wait_until("Their true")
            self.play(FadeIn(rows[0], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("Each sits")
            self.play(FadeIn(rows[1], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("You hire")
            self.play(FadeIn(rows[2], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("How good")
            self.play(FadeIn(rows[3], shift=RIGHT * 0.15), run_time=0.6)

    def hire_tower(self):
        self.slide("hire-tower", "Condition on the scores, then average", book_section="s-a-worked-example")
        d = kit.Derivation([
            r"\mathbb{E}[X_J \mid Y_1,\dots,Y_5] &= 0.6\,Y_J = 0.6\,Y_{(5)}",
            r"\mathbb{E}[X_J] &= 0.6\,\mathbb{E}\big[Y_{(5)}\big]",
            r"\mathbb{E}\big[Y_{(5)}\big] &= \int y\cdot 5\,\Phi(y)^4\phi(y)\,dy = " + f"{E_MAX5:.3f}",
            rf"\mathbb{{E}}[X_J] &= 0.6 \times {E_MAX5:.3f} = {0.6 * E_MAX5:.3f}",
        ], size=th.SIZE_MATH_SMALL)
        ax = kit.axes([-2, 4, 1], [0, 0.72, 0.2], width=4.2, height=2.6, x_numbers=[-2, 0, 2, 4], x_label="y",
                      show_y_axis=False)
        group = VGroup(d, ax).arrange(RIGHT, buff=0.6)
        self.place(group)
        dens = kit.density(ax, lambda y: 5 * stats.norm.cdf(y) ** 4 * stats.norm.pdf(y), color=self.color)
        m1 = kit.vline(ax, E_MAX5, 0.68, color=self.color)
        m2 = kit.vline(ax, 0.6 * E_MAX5, 0.68, color=self.colors[1])
        l1 = kit.math_label(f"{E_MAX5:.2f}", color=self.color).next_to(ax.c2p(E_MAX5, 0.68), UR, buff=0.05)
        l2 = kit.math_label(f"{0.6 * E_MAX5:.2f}", color=self.colors[1]).next_to(ax.c2p(0.6 * E_MAX5, 0.68), UL,
                                                                                  buff=0.05)
        with self.narrate(
            "Call the hire J, the index of the top score. "
            "J depends only on the scores, so condition on all five of them. "
            "Given the scores, each candidate's ability has conditional mean 0.6 times their own score, from the "
            "bivariate normal. "
            "So the hire's conditional mean ability is 0.6 times the largest score. "
            "The tower law averages that over the scores. "
            "The largest of five standard normals has density 5 times the normal cdf to the fourth, times the "
            "normal density: the order statistic formula. "
            "Its mean is about 1.16. "
            "So the hire's expected ability is about 0.70 standard deviations, well below the 1.16 the test "
            "suggested."
        ) as t:
            t.wait_until("Given the scores")
            self.play(d.show(0), run_time=0.9)
            t.wait_until("The tower law")
            self.play(d.show(1), run_time=0.8)
            t.wait_until("The largest of five")
            self.play(Create(ax), Create(dens.curve), FadeIn(dens.area), d.show(2), run_time=1.0)
            t.wait_until("Its mean is")
            self.play(Create(m1), FadeIn(l1), run_time=0.6)
            t.wait_until("So the hire's expected")
            self.play(d.show(3), Create(m2), FadeIn(l2), run_time=0.9)

    def hire_sim(self):
        self.slide("hire-sim", "Two hundred thousand hiring rounds agree", book_section="s-a-worked-example")
        rows = [
            [r"$0.3$", f"${0.3 * E_MAX5:.2f}$", f"${HIRE_MEAN3:.2f}$", f"${HIRE_BEST3:.2f}$"],
            [r"$0.6$", f"${0.6 * E_MAX5:.2f}$", f"${HIRE_MEAN:.2f}$", f"${HIRE_BEST:.2f}$"],
            [r"$0.9$", f"${0.9 * E_MAX5:.2f}$", f"${HIRE_MEAN9:.2f}$", f"${HIRE_BEST9:.2f}$"],
        ]
        tab = kit.table(rows, header=[r"$\rho$", "formula", "simulated", "hire truly best"], align="r",
                        size=th.SIZE_SMALL, highlight_rows=[1])
        ax = kit.axes([-3, 4, 1], [0, 0.5, 0.1], width=4.6, height=2.8, x_numbers=[-2, 0, 2, 4],
                      x_label=r"\text{hire's ability}", show_y_axis=False)
        group = VGroup(tab, ax).arrange(RIGHT, buff=0.7)
        foot = note(rf"With $\rho = 0.6$, the hire is below average ability {HIRE_BELOW * 100:.0f}\% of the time.",
                    width=11, color=th.INK_3)
        col = VGroup(group, foot).arrange(DOWN, buff=0.5)
        self.place(col)
        h = hist(ax, HIRE_X, np.linspace(-3, 4, 36), self.color, opacity=0.35)
        mline = kit.vline(ax, HIRE_MEAN, 0.48, color=self.colors[1])
        neg = kit.vline(ax, 0, 0.48, color=th.INK_3)
        with self.narrate(
            "A simulation of two hundred thousand hiring rounds checks the formula. "
            f"With correlation 0.6, the simulated hire averages {HIRE_MEAN:.2f}, matching 0.70. "
            f"The hire is truly the best of the five only about {HIRE_BEST * 100:.0f} percent of the time. "
            f"And about {HIRE_BELOW * 100:.0f} percent of hires are below average ability. "
            "A weaker test, with correlation 0.3, picks the best candidate less than a third of the time. "
            f"A strong test, with correlation 0.9, raises that to about {HIRE_BEST9 * 100:.0f} percent. "
            "The gap between the winning score and the winner's ability is regression to the mean, "
            "applied to a maximum."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), Create(ax), run_time=0.7)
            t.wait_until("With correlation 0.6")
            self.play(FadeIn(tab.bands), FadeIn(VGroup(*tab.cells[2])), FadeIn(h), Create(mline), run_time=1.0)
            t.wait_until("And about")
            self.play(Create(neg), FadeIn(foot), run_time=0.7)
            t.wait_until("A weaker test")
            self.play(FadeIn(VGroup(*tab.cells[1])), run_time=0.6)
            t.wait_until("A strong test")
            self.play(FadeIn(VGroup(*tab.cells[3])), run_time=0.6)

    def hire_lessons(self):
        self.slide("hire-lessons", "What each tool contributed", book_section="s-a-worked-example")
        rows = kit.bullets(
            [
                r"\textbf{Bivariate normal:} each candidate's $\mathbb{E}[X_i \mid Y_i] = 0.6\,Y_i$.",
                r"\textbf{Conditioning:} $J$ depends on the scores only, so condition on them, then average.",
                r"\textbf{Order statistics:} the top score's density $5\Phi^4\phi$ gives $\mathbb{E}[Y_{(5)}]$.",
                r"\textbf{Regression to the mean:} the winner's ability falls short of the winning score.",
            ],
            size=th.SIZE_SMALL, width=11.6, marker_color=self.color,
        )
        self.place(rows)
        with self.narrate(
            "Each theme did one job. "
            "The bivariate normal turned each score into a conditional mean ability. "
            "Conditioning on all the scores fixed who was hired, and the tower law averaged over them. "
            "The order statistic formula gave the mean of the top score. "
            "And regression to the mean explains the shortfall, sometimes called the winner's curse: whoever wins "
            "on a noisy test was probably also lucky. "
            "The gap is 1 minus ρ, times the expected top score. "
            "That top score grows as you screen more candidates, so the winner's curse grows with it."
        ) as t:
            for row, frag in zip(rows, ["The bivariate normal turned", "Conditioning on all", "The order statistic",
                                        "And regression"]):
                t.wait_until(frag)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.6)

    def checklist(self):
        self.slide("checklist", "Which tool for which question", book_section="s-functions-of-several-random-variables")
        rows = [
            [r"moments of a total with a random count", r"condition on the count; total variance"],
            [r"the law of a sum", r"convolution, or a generating function"],
            [r"the law of a ratio or a share", r"Jacobian with a helper variable"],
            [r"the law of a sorted value", r"count those below: a binomial tail"],
            [r"predicting $Y$ from $X$", r"the conditional mean"],
            [r"claiming \textit{unrelated}", r"name the rung you mean"],
        ]
        tab = kit.table(rows, header=["question", "tool"], align="l", size=th.SIZE_SMALL, col_gap=0.9)
        self.place(tab)
        with self.narrate(
            "Here is the lecture as a checklist. "
            "For the moments of a total with a random count, condition on the count and use total variance. "
            "For the law of a sum, convolve, or use a generating function. "
            "For a ratio or a share, use a Jacobian with a helper variable. "
            "For a sorted value, count how many fall below, and you have a binomial tail. "
            "For prediction under squared error, aim at the conditional mean. "
            "And before you call two quantities unrelated, say which of the three rungs you mean. "
            "Each row comes from one theme of this lecture, so rewatch that theme if a row feels thin. "
            "Choose the row before you start computing."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.6)
            for i, frag in enumerate(["For the moments", "For the law of a sum", "For a ratio", "For a sorted",
                                      "For prediction", "And before"]):
                t.wait_until(frag)
                self.play(FadeIn(VGroup(*tab.cells[i + 1])), run_time=0.5)
