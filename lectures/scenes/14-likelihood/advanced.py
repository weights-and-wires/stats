"""Chapter 14, advanced undergraduate tier: likelihood in practice.

A longer lecture that follows the undergraduate pages and their deep file.
It teaches what neither the undergraduate lecture (closed-form estimates,
invariance, Fisher information, the exponential queue) nor the postgraduate
lecture (the proofs and their failures) covers: computing the estimate,
observed against expected information, several parameters and nuisance
parameters, profile-likelihood intervals, and the delta method.

Numbers (checked with numpy and scipy):

- Foundations: Poisson counts 2, 4, 3, 3 (total 12 in 4 hours), so
  l(lambda) = 12 ln lambda - 4 lambda + const, lambda-hat = 3,
  -l''(3) = 12/9 = 1.33, SE = 0.866.
- Cauchy location, scale 1, data -1.9, 0.4, 1.1, 1.6, 2.3, 9.8 (n = 6):
  mean 2.217, median 1.35. The score is zero only at theta-hat = 1.24878,
  where l = -8.121. Clearing denominators gives a polynomial of degree
  2n - 1 = 11. Observed information J = -l''(theta-hat) = 3.227; expected
  nI = 6 x 1/2 = 3. SEs 0.557 (observed) and 0.577 (expected).
  l'' changes sign at -2.59, -1.32, -0.12, 2.88, 8.93, 10.72.
- Newton from the median 1.35: 1.24915, 1.2487771; errors 0.10, 3.7e-4,
  1.2e-8. From the mean 2.217: 0.918, 1.277, 1.24884, 1.24878. From -0.5,
  l''(-0.5) = +0.776 and the iterates run -3.79, -8.42, -17.67, -36.66.
  From 4 (l''(4) = +0.855): 7.17, 9.25, 8.75, 9.99, never settling.
- Fisher scoring theta + u(theta)/3: from 1.35 errors 0.10, -8.4e-3,
  6.3e-4, -4.7e-5, 3.6e-6, ratio about 1 - J/(nI) = -0.076. From -0.5:
  0.350, 1.121, 1.256, 1.248. From 4: 3.10, 1.95, 1.238, 1.2495. From 5:
  4.34, 3.53, 2.49, 1.41, 1.236.
- Observed against expected information: 20,000 Cauchy samples of n = 20
  (seed 1441), MLE by grid search then Newton. J ranges 0.87 to 26.5, mean
  10.75 (nI = 10). Overall SD of theta-hat 0.344 (1/sqrt(nI) = 0.316).
  Grouped by quintile of J: SD 0.446, 0.358, 0.325, 0.300, 0.265 against
  mean 1/sqrt(J) 0.417, 0.337, 0.307, 0.283, 0.253.
- Gamma rainfall 3.2, 5.1, 2.8, 6.4, 4.0, 3.9 (n = 6): x-bar = 4.2333, mean
  log 1.40426, s = 0.038726, alpha_0 = 1/(2s) = 12.91, Newton 13.0735,
  13.07555; alpha-hat = 13.0756, beta-hat = 0.3238, l_max = -9.3034.
  Information matrix (observed = expected at the MLE)
  [[0.4769, 18.53], [18.53, 748.5]], determinant 13.47. Inverse
  [[55.57, -1.376], [-1.376, 0.0354]]: SE(alpha-hat) = 7.45,
  SE(beta-hat) = 0.188, correlation -0.981. With beta known,
  SE(alpha-hat) = 1/sqrt(0.4769) = 1.45. Schur: 0.4769 - 18.53^2/748.5 =
  0.4769 - 0.4589 = 0.0180 = n(psi'(alpha) - 1/alpha).
- Orthogonal (mu, alpha), mu = alpha beta: SE(mu-hat) = mu/sqrt(n alpha) =
  0.478; S/sqrt(n) = 0.540. Delta-method pieces for mu: beta^2 Var = 5.83,
  alpha^2 Var = 6.05, 2 alpha beta Cov = -11.65; total 0.228, SE 0.478;
  ignoring the covariance gives 3.45. Wald for mu: 3.30 to 5.17.
- Profile l_p(alpha) = l(alpha, x-bar/alpha), drop from the peak: -1.53 at
  4, -0.74 at 6, -0.10 at 10, -0.32 at 20, -2.88 at 40. Curvature at the
  peak 0.01799 = 1/55.57. Cut-off chi2_{1,0.05}/2 = 1.921, relative
  likelihood exp(-1.921) = 0.147. LR interval 3.37 to 33.64. Wald 13.08 +-
  1.96 x 7.45 = -1.54 to 27.69. Log scale: SE(ln alpha-hat) = 0.570, back-
  transformed 4.28 to 39.97. Contours at drops 0.5, 1, 1.92 reach beta up to
  1.33.
- Sampling distribution, alpha = 13, beta = 0.33, n = 6, 10,000 samples
  (seed 1442): alpha-hat median 17.9, mean 25.6, 2.5% and 97.5% points 6.1
  and 90.5. Coverage of nominal 95% intervals: LR 90.7%, Wald 97.2%
  (lower end below zero in every sample), log-Wald 86.3%. At n = 30 (seed
  1443): LR 94.1%, Wald 95.8%, log-Wald 93.0%.
- Coefficient of variation 1/sqrt(alpha): 0.2765. g'(alpha-hat) = -0.01057,
  delta SE 0.0788, Wald 0.122 to 0.431. LR interval transformed:
  1/sqrt(33.64) = 0.172 to 1/sqrt(3.37) = 0.545. Band alpha-hat +- 1 SE =
  5.62 to 20.53 maps through the curve to 0.221 to 0.422 and through the
  tangent to 0.198 to 0.355.
"""

from manim import *
from scipy import optimize, stats
from scipy.special import digamma, gammaln, polygamma

import kit
from kit import theme as th

# Data ------------------------------------------------------------------------

COUNTS = np.array([2, 4, 3, 3])
CAUCHY = np.array([-1.9, 0.4, 1.1, 1.6, 2.3, 9.8])
RAIN = np.array([3.2, 5.1, 2.8, 6.4, 4.0, 3.9])
Z95 = stats.norm.ppf(0.975)
CUT = stats.chi2.ppf(0.95, 1) / 2  # 1.921


def pois_ll(lam: float) -> float:
    return 12 * np.log(lam) - 4 * lam


def c_ll(t: float) -> float:
    return float(-np.sum(np.log1p((CAUCHY - t) ** 2)))


def c_score(t: float) -> float:
    r = CAUCHY - t
    return float(np.sum(2 * r / (1 + r**2)))


def c_hess(t: float) -> float:
    r = CAUCHY - t
    return float(np.sum(2 * (r**2 - 1) / (1 + r**2) ** 2))


TH_HAT = optimize.brentq(c_score, 0.0, 2.0)
C_MAX = c_ll(TH_HAT)


def c_drop(t: float) -> float:
    return c_ll(t) - C_MAX


N_R = len(RAIN)
XBAR = RAIN.mean()
SUMLOG = np.log(RAIN).sum()
S_STAT = np.log(XBAR) - np.log(RAIN).mean()


def g_ll(a: float, b: float) -> float:
    return float((a - 1) * SUMLOG - RAIN.sum() / b - N_R * a * np.log(b) - N_R * gammaln(a))


def _gamma_fit():
    a = 1 / (2 * S_STAT)
    steps = [a]
    for _ in range(6):
        a -= (np.log(a) - digamma(a) - S_STAT) / (1 / a - polygamma(1, a))
        steps.append(a)
    return a, steps


A_HAT, A_STEPS = _gamma_fit()
B_HAT = XBAR / A_HAT
G_MAX = g_ll(A_HAT, B_HAT)
INFO = N_R * np.array([[polygamma(1, A_HAT), 1 / B_HAT], [1 / B_HAT, A_HAT / B_HAT**2]])
COV = np.linalg.inv(INFO)
SE_A = float(np.sqrt(COV[0, 0]))


def g_prof(a: float) -> float:
    """Profile drop: l_p(alpha) - l_max."""
    return g_ll(a, XBAR / a) - G_MAX


LR_LO = optimize.brentq(lambda a: g_prof(a) + CUT, 0.5, A_HAT)
LR_HI = optimize.brentq(lambda a: g_prof(a) + CUT, A_HAT, 500)


# Axes helpers ----------------------------------------------------------------


def _num(v: float, decimals: int) -> str:
    return f"{v:.{decimals}f}" if decimals else f"{int(round(v))}"


def lax(x_range, lo, hi, step, width, height, x_numbers=None, x_label=None, y_ticks=(), decimals=0,
        y_decimals=0, y_label=None):
    """Axes for curves that can be negative.

    Manim draws the x-axis at y = 0. These axes run from 0 to `hi - lo`, so the
    baseline sits at the bottom; plot with `lplot` and place with `at`.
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


def lplot(ax, f, x_range, color, stroke=th.STROKE_CURVE, samples=500, floor=None):
    """Plots `f` on `lax` axes, clipped to the vertical range."""
    lo, hi = x_range
    top = ax.y_range[1]
    grid = np.linspace(lo, hi, 800)
    vals = np.array([f(v) for v in grid]) - ax.y0
    bottom = 0 if floor is None else floor - ax.y0
    idx = np.flatnonzero((vals >= bottom) & (vals <= top))
    lo, hi = grid[idx[0]], grid[idx[-1]]

    def g(v):
        return float(np.clip(f(v) - ax.y0, 0, top))

    return ax.plot(g, x_range=[lo, hi, (hi - lo) / samples], color=color, stroke_width=stroke)


def zero_line(ax, x_range):
    return DashedLine(at(ax, x_range[0], 0), at(ax, x_range[1], 0), color=th.INK_4, stroke_width=th.STROKE_HAIRLINE)


def sci(v: float) -> str:
    """TeX for a small number such as 3.7e-04."""
    m, e = f"{abs(v):.1e}".split("e")
    sign = "-" if v < 0 else ""
    return rf"${sign}{m}\times 10^{{{int(e)}}}$"


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "Likelihood, in practice. Which parameter value makes the data you actually saw least surprising?"
            )
        )
        self.recap()
        self.foundations_hill()
        self.foundations_curvature()
        self.plan()
        # Computing the estimate.
        self.cauchy_data()
        self.no_formula()
        self.newton_step()
        self.newton_converges()
        self.newton_fails()
        self.fisher_scoring()
        self.scoring_run()
        self.fast_or_safe()
        # Observed against expected information.
        self.two_curvatures()
        self.j_varies()
        self.conditional_spread()
        # Several parameters.
        self.rainfall()
        self.one_equation()
        self.information_matrix()
        self.inverse_matrix()
        self.ridge()
        self.nuisance_price()
        self.schur()
        self.orthogonal()
        # Profile likelihood.
        self.profile_def()
        self.profile_curvature()
        self.relative_likelihood()
        self.lr_interval()
        self.wald_parabola()
        self.skewed_sampling()
        self.log_scale()
        self.coverage()
        self.profile_caveat()
        # Functions of the parameters.
        self.plug_in()
        self.delta_tangent()
        self.delta_cv()
        self.delta_gradient()
        self.endpoints()
        # Worked example.
        self.worked_question()
        self.worked_fit()
        self.worked_intervals()
        self.worked_report()
        self.checklist()
        self.closing_slide(
            [
                r"Newton near the peak; Fisher scoring far from it.",
                r"Standard errors from the observed information.",
                r"Invert the whole matrix: nuisance parameters cost precision.",
                r"Profile-likelihood intervals follow the curve's shape.",
                r"Delta method on a scale where $\ell$ is closer to a parabola.",
            ],
            narration=(
                "Here is what to keep. "
                "When the score equation has no formula, Newton's method is fast near a peak, and Fisher scoring "
                "is the safer way to get there. "
                "For a standard error, the observed information describes the sample you have. "
                "With several parameters, invert the whole information matrix, and expect a nuisance parameter "
                "to cost you precision. "
                "Profile-likelihood intervals follow the shape of the curve and carry over to any function of the "
                "parameter. "
                "And the delta method gives a standard error for that function, best used on a scale where the "
                "likelihood is closer to a parabola; when it and the likelihood-ratio interval disagree, prefer "
                "the likelihood-ratio interval. "
                "The next chapter notices that the likelihood depends on the data through only a few numbers, "
                "and asks what that means."
            ),
            stepping_up=(
                r"The postgraduate lecture proves why these approximations work, and shows where they fail: "
                r"boundaries, non-identifiable models, many nuisance parameters, and wrong models."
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
                  r"The likelihood and the score equation; closed-form estimates for the normal, exponential, "
                  r"and uniform; invariance; Fisher information as the curvature behind a "
                  r"standard error.")
        pg = card("Postgraduate lecture", th.tier_color("postgrad"),
                  r"The proofs: the score identity, consistency, asymptotic normality; and how they fail at a "
                  r"boundary, without identifiability, with many parameters, and under a wrong model.")
        me = card("New in this lecture", self.color,
                  r"New ground: computing the estimate when no formula exists; observed against expected information; "
                  r"several parameters and nuisance parameters; profile-likelihood intervals; the delta method.",
                  filled=True)
        tallest = max(c[1].height for c in (ug, pg, me)) + 0.6
        for c in (ug, pg, me):
            c[0].stretch_to_fit_height(tallest)
            c[1].align_to(c[0], UP).shift(DOWN * 0.3)
        row = VGroup(ug, pg, me).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        self.place(row)
        with self.narrate(
            "Here is where this lecture sits. "
            "The undergraduate lecture covers the likelihood function and the score equation, the closed-form "
            "estimates for the normal, exponential, and uniform models, invariance, and Fisher information as "
            "the curvature behind a standard error. "
            "The postgraduate lecture covers the theory: it proves the score identity, consistency, and asymptotic "
            "normality, and shows how they fail at a boundary, without identifiability, with too many "
            "parameters, and under a wrong model. "
            "This lecture is new material. "
            "Where it touches ideas you have met, such as invariance or a two-parameter contour, it goes further. "
            "It is about using likelihood when the algebra runs out: computing the estimate, choosing which "
            "information to trust, handling several parameters at once, and building intervals that respect "
            "the shape of the likelihood. "
            "You do not need either lecture first. "
            "The next two slides build what you need."
        ) as t:
            t.wait_until("The undergraduate lecture covers")
            self.play(FadeIn(ug, shift=UP * 0.1), run_time=0.8)
            t.wait_until("The postgraduate lecture covers")
            self.play(FadeIn(pg, shift=UP * 0.1), run_time=0.8)
            t.wait_until("This lecture is new")
            self.play(FadeIn(me, shift=UP * 0.1), run_time=0.8)

    def foundations_hill(self):
        self.slide("hill", "A log-likelihood is a hill", book_section="s-the-likelihood-function")
        xr = [1.0, 7.0]
        lo, hi = pois_ll(1.0) - 0.5, pois_ll(3) + 1.0
        ax = lax([1.0, 7.0, 1], lo, hi, 2, width=6.6, height=3.8, x_numbers=[1, 2, 3, 4, 5, 6, 7],
                 x_label=r"\lambda")
        defs = VGroup(
            kit.formula(r"\ell(\theta) = \sum_{i=1}^n \ln f(x_i;\theta)", size=th.SIZE_MATH_SMALL),
            kit.formula(r"u(\theta) = \ell'(\theta)", size=th.SIZE_MATH_SMALL),
            kit.formula(r"u(\hat\theta) = 0", size=th.SIZE_MATH_SMALL),
        ).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        caps = VGroup(
            kit.label("log-likelihood: data fixed, θ varies", size=th.SIZE_LABEL, color=th.INK_3),
            kit.label("score: the slope of the hill", size=th.SIZE_LABEL, color=th.INK_3),
            kit.label("the estimate sits at the top", size=th.SIZE_LABEL, color=th.INK_3),
        )
        for c, d in zip(caps, defs):
            c.next_to(d, DOWN, buff=0.12, aligned_edge=LEFT)
        side = VGroup(*[VGroup(d, c) for d, c in zip(defs, caps)]).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.7)
        self.place(group)
        curve2 = lplot(ax, pois_ll, xr, self.color)
        lam = ValueTracker(1.2)

        def tangent():
            x0 = lam.get_value()
            y0 = pois_ll(x0)
            slope = 12 / x0 - 4
            xs = np.array([x0 - 0.9, x0 + 0.9])
            ys = y0 + slope * (xs - x0)
            ys = np.clip(ys - ax.y0, 0, ax.y_range[1])
            return VGroup(
                Line(ax.c2p(xs[0], ys[0]), ax.c2p(xs[1], ys[1]), color=th.ORANGE, stroke_width=3),
                Dot(at(ax, x0, y0), radius=0.07, color=th.ORANGE),
            )

        tan = always_redraw(tangent)
        peak = kit.vline(ax, 3, pois_ll(3) - ax.y0, color=self.color)
        tag = kit.math_label(r"\hat\lambda = 3", color=self.color).next_to(at(ax, 3, pois_ll(3)), UP, buff=0.3)
        with self.narrate(
            "Start from scratch with a small example. "
            "An inbox receives 2, 4, 3, and 3 emails in four hours, and you model each hour's count as Poisson "
            "with rate λ. "
            "Multiply the four probabilities, take logarithms, and you get the log-likelihood: a function of λ, "
            "with the data held fixed. "
            "Here it is 12 log λ minus 4 λ, plus a constant. "
            "Its slope is called the score. "
            "Climb the hill and the slope shrinks, until at the top it is zero. "
            "The maximum likelihood estimate is the top of the hill, here λ hat equal to 3."
        ) as t:
            self.play(Create(ax), run_time=1.0)
            t.wait_until("Multiply the four")
            self.play(Create(curve2), FadeIn(side[0]), run_time=1.4)
            t.wait_until("Its slope")
            self.play(FadeIn(side[1]), FadeIn(tan), run_time=0.8)
            t.wait_until("Climb the hill")
            self.play(lam.animate.set_value(3.0), run_time=t.until("The maximum likelihood") + 0.1)
            self.play(FadeIn(side[2]), Create(peak), FadeIn(tag), run_time=0.8)

    def foundations_curvature(self):
        self.slide("curvature", "Curvature becomes a standard error",
                   book_section="s-fisher-information-and-the-spread-of-the-estimate")
        xr = [1.0, 7.0]
        lo, hi = pois_ll(1.0) - 0.5, pois_ll(3) + 1.0
        ax = lax([1.0, 7.0, 1], lo, hi, 2, width=6.2, height=3.6, x_numbers=[1, 2, 3, 4, 5, 6, 7],
                 x_label=r"\lambda")
        side = VGroup(
            kit.formula(r"J(\hat\theta) = -\ell''(\hat\theta)", size=th.SIZE_MATH_SMALL),
            kit.formula(r"\widehat{\operatorname{SE}}(\hat\theta) = \frac{1}{\sqrt{J(\hat\theta)}}",
                        size=th.SIZE_MATH_SMALL),
            kit.prose(r"Here $J = 12/9 \approx 1.33$, so the standard error is about $0.87$.",
                      size=th.SIZE_SMALL, width=5.0),
            kit.prose(r"Valid for large $n$ when the true $\theta$ is interior, the support does not move "
                      r"with $\theta$, and $0 < I(\theta) < \infty$.", size=th.SIZE_LABEL, color=th.INK_3,
                      width=5.0),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.7)
        self.place(group)
        curve = lplot(ax, pois_ll, xr, self.color)
        para = lplot(ax, lambda v: pois_ll(3) - (12 / 9) * (v - 3) ** 2 / 2, [1.0, 7.0], th.ORANGE, stroke=3)
        para.set_stroke(opacity=0.9)
        band = Line(at(ax, 3 - 0.866, lo + 0.6), at(ax, 3 + 0.866, lo + 0.6), color=th.ORANGE, stroke_width=6)
        band_l = kit.math_label(r"\hat\lambda \pm \widehat{\operatorname{SE}}", color=th.ORANGE)
        band_l.next_to(band, UP, buff=0.1)
        self.add(curve)
        with self.narrate(
            "The height of the peak tells you little. "
            "Its sharpness tells you a lot. "
            "Fit a parabola that matches the curve at the top: its curvature is minus the second derivative of "
            "the log-likelihood, called the observed information, J. "
            "A sharp peak means a large J, and the data pin λ down tightly. "
            "One over the square root of J is the standard error. "
            "For the inbox, J is 12 over 9, so the standard error is about 0.87. "
            "Behind this sits a large-sample result: under regularity conditions, the estimate is approximately "
            "normal, with variance one over the expected information, n times I of θ."
        ) as t:
            self.play(FadeIn(curve), Create(ax), run_time=0.8)
            t.wait_until("Fit a parabola")
            self.play(Create(para), FadeIn(side[0]), run_time=1.4)
            t.wait_until("One over the square root")
            self.play(FadeIn(side[1]), run_time=0.8)
            t.wait_until("For the inbox")
            self.play(Create(band), FadeIn(band_l), FadeIn(side[2]), run_time=1.0)
            t.wait_until("Behind this")
            self.play(FadeIn(side[3]), run_time=0.8)

    def plan(self):
        self.slide("plan", "Five practical questions", book_section="s-what-you-already-know")
        rows = kit.bullets(
            [
                r"How do you find $\hat\theta$ when the score equation has no formula?",
                r"Which curvature should you trust: observed or expected?",
                r"What changes when there are several parameters, and you only care about one?",
                r"How do you build an interval that follows the likelihood's shape?",
                r"What is the standard error of a function of the parameters?",
            ],
            size=th.SIZE_BODY,
            width=11.5,
            marker_color=self.color,
        )
        foot = kit.prose(r"\textit{A worked example at the end ties all five together.}", size=th.SIZE_SMALL,
                         color=th.INK_3, width=None)
        col = VGroup(rows, foot).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Five practical questions organise the rest of the lecture. "
            "First, how do you find the estimate when the score equation cannot be solved by algebra? "
            "Second, which curvature should you trust for a standard error? "
            "Third, what changes when the model has several parameters, and you care about only one? "
            "Fourth, how do you build an interval that follows the shape of the likelihood, rather than "
            "a parabola? "
            "Fifth, what is the standard error of a function of the parameters? "
            "A worked example at the end ties all five together."
        ) as t:
            for row, frag in zip(rows, ["First, how", "Second, which", "Third, what", "Fourth, how", "Fifth, what"]):
                t.wait_until(frag)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("A worked example")
            self.play(FadeIn(foot), run_time=0.6)

    # Computing the estimate --------------------------------------------------

    def cauchy_data(self):
        self.slide("cauchy-data", "Six readings and one wild value",
                   book_section="s-four-ways-maximum-likelihood-misbehaves-with-numbers")
        ax = kit.axes([-5, 12, 1], [0, 0.52, 0.1], width=10.5, height=3.8, show_y_axis=False,
                      x_numbers=[-4, -2, 0, 2, 4, 6, 8, 10, 12], x_label="x")
        self.place(ax)
        normal = kit.density(ax, lambda v: stats.norm.pdf(v, 1.25, 1.0), color=th.INK_4, fill_opacity=0.0)
        normal.curve.set_stroke(width=2.5)
        cauchy = kit.density(ax, lambda v: stats.cauchy.pdf(v, 1.25, 1.0), color=self.color, fill_opacity=0.12)
        leg = kit.legend([(r"\text{Cauchy, scale 1}", self.color), (r"\text{normal, sd 1}", th.INK_4)])
        leg.next_to(ax.c2p(6.5, 0.45), RIGHT, buff=0)
        dots = kit.dots_on_axis(ax, CAUCHY, color=th.INK, radius=0.08)
        mean_l = kit.vline(ax, CAUCHY.mean(), 0.46, color=th.BAD)
        med_l = kit.vline(ax, np.median(CAUCHY), 0.46, color=th.GOOD)
        mean_t = kit.math_label(r"\bar x = 2.22", color=th.BAD).next_to(ax.c2p(CAUCHY.mean(), 0.46), UR, buff=0.05)
        med_t = kit.math_label(r"\text{median } 1.35", color=th.GOOD).next_to(ax.c2p(np.median(CAUCHY), 0.46), UL,
                                                                             buff=0.05)
        with self.narrate(
            "Here is the first running example. "
            "Six readings come from a Cauchy distribution with scale 1, centred at an unknown location θ. "
            "Near the middle a Cauchy looks like a normal curve, but its tails are so heavy that it has no mean "
            "at all. "
            "The readings are −1.9, 0.4, 1.1, 1.6, 2.3, and 9.8. "
            "The last one is the kind of wild value heavy tails produce. "
            "The sample mean, 2.22, is dragged towards it. "
            "The median, 1.35, is not. "
            "Where does maximum likelihood put θ? "
            "This time there is no formula to tell you."
        ) as t:
            self.play(Create(ax), run_time=0.8)
            t.wait_until("Near the middle")
            self.play(Create(normal.curve), FadeIn(cauchy), FadeIn(leg), run_time=1.4)
            t.wait_until("The readings are")
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in dots], lag_ratio=0.25), run_time=1.6)
            t.wait_until("The sample mean")
            self.play(Create(mean_l), FadeIn(mean_t), run_time=0.7)
            t.wait_until("The median")
            self.play(Create(med_l), FadeIn(med_t), run_time=0.7)

    def no_formula(self):
        self.slide("no-formula", "A score equation with no formula",
                   book_section="s-four-ways-maximum-likelihood-misbehaves-with-numbers")
        f1 = kit.formula(r"\ell(\theta) = -\sum_{i=1}^{6} \ln\!\big(1 + (x_i - \theta)^2\big)",
                         size=th.SIZE_MATH_SMALL)
        f2 = kit.formula(r"u(\theta) = \sum_{i=1}^{6} \frac{2(x_i - \theta)}{1 + (x_i - \theta)^2} = 0",
                         size=th.SIZE_MATH_SMALL)
        note = kit.prose(r"Clearing denominators: a polynomial of degree $2n-1 = 11$.", size=th.SIZE_SMALL,
                         width=5.2)
        side = VGroup(f1, f2, note).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        xr = [-4, 12]
        ax = lax([-4, 12, 2], -20, 1, 5, width=6.3, height=3.8, x_numbers=[-4, 0, 4, 8, 12], x_label=r"\theta",
                 y_ticks=[0, -5, -10, -15], y_label=r"\ell - \ell_{\max}")
        group = VGroup(side, ax).arrange(RIGHT, buff=0.6)
        self.place(group)
        curve = lplot(ax, c_drop, xr, self.color)
        dots = VGroup(*[Dot(at(ax, v, -19.6), radius=0.06, color=th.INK) for v in CAUCHY])
        peak = Dot(at(ax, TH_HAT, 0), radius=0.08, color=self.color)
        ptag = kit.math_label(r"\hat\theta \approx 1.25", color=self.color).next_to(peak, RIGHT, buff=0.15)
        with self.narrate(
            "Each reading contributes minus the log of one plus its squared distance from θ. "
            "Differentiate, and the score is a sum of six fractions. "
            "Set it to zero and clear the denominators, and you face a polynomial of degree eleven. "
            "No formula solves that. "
            "The picture shows what you are looking for: a single peak, near 1.25, and a shoulder out by the "
            "wild reading, where the curve flattens without turning over. "
            "You need a method that climbs to the peak by steps."
        ) as t:
            self.play(Write(f1), run_time=1.0)
            t.wait_until("Differentiate")
            self.play(Write(f2), run_time=1.0)
            t.wait_until("Set it to zero")
            self.play(FadeIn(note), run_time=0.7)
            t.wait_until("The picture shows")
            self.play(Create(ax), FadeIn(dots), run_time=0.8)
            self.play(Create(curve), run_time=1.6)
            self.play(FadeIn(peak, scale=0.5), FadeIn(ptag), run_time=0.6)

    def newton_step(self):
        self.slide("newton-step", "Newton's method follows the tangent",
                   book_section="s-four-ways-maximum-likelihood-misbehaves-with-numbers")
        xr = [-1.5, 4.5]
        ax = lax([-1.5, 4.5, 0.5], -4, 4, 1, width=6.6, height=4.0, x_numbers=[-1, 0, 1, 2, 3, 4],
                 x_label=r"\theta", y_ticks=[-3, 0, 3], y_label=r"u(\theta)")
        f = kit.formula(r"\theta_{k+1} = \theta_k + \frac{u(\theta_k)}{J(\theta_k)}", size=th.SIZE_MATH_SMALL)
        notes = VGroup(
            kit.prose(r"$J(\theta) = -\ell''(\theta)$, the curvature at the current point.", size=th.SIZE_SMALL,
                      width=4.8),
            kit.prose(r"Equivalently: jump to the top of the parabola that matches $\ell$ at $\theta_k$.",
                      size=th.SIZE_SMALL, width=4.8, color=th.INK_3),
        ).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        side = VGroup(f, notes).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        zl = zero_line(ax, xr)
        curve = lplot(ax, c_score, xr, self.color)
        t0 = CAUCHY.mean()
        t1 = t0 - c_score(t0) / c_hess(t0)
        slope = c_hess(t0)

        def tline(a, b):
            return Line(at(ax, a, c_score(t0) + slope * (a - t0)), at(ax, b, c_score(t0) + slope * (b - t0)),
                        color=th.ORANGE, stroke_width=3)

        p0 = Dot(at(ax, t0, c_score(t0)), radius=0.08, color=th.ORANGE)
        l0 = kit.math_label(r"\theta_0 = \bar x", color=th.ORANGE).next_to(p0, RIGHT, buff=0.15)
        tan = tline(t1 - 0.3, t0 + 0.25)
        p1 = Dot(at(ax, t1, 0), radius=0.08, color=th.ORANGE)
        l1 = kit.math_label(r"\theta_1 = 0.92", color=th.ORANGE).next_to(p1, DL, buff=0.12)
        root = Dot(at(ax, TH_HAT, 0), radius=0.07, color=self.color)
        with self.narrate(
            "Newton's method looks for the zero of the score. "
            "Here is the score near the peak, crossing zero once. "
            "Start somewhere, say at the sample mean, 2.22. "
            "Replace the score by its tangent line there, and see where the tangent crosses zero. "
            "That crossing, about 0.92, is the next guess. "
            "The slope of the score is minus the curvature J, so the step is the score divided by J. "
            "Seen on the log-likelihood itself, Newton fits the matching parabola and jumps to its top. "
            "From 0.92 the next steps are 1.28, then 1.24884, then 1.24878, where the score vanishes."
        ) as t:
            self.play(Create(ax), Create(zl), run_time=0.8)
            t.wait_until("Here is the score")
            self.play(Create(curve), run_time=1.2)
            t.wait_until("Start somewhere")
            self.play(FadeIn(p0, scale=0.5), FadeIn(l0), run_time=0.6)
            t.wait_until("Replace the score")
            self.play(Create(tan), run_time=1.0)
            t.wait_until("That crossing")
            self.play(FadeIn(p1, scale=0.5), FadeIn(l1), run_time=0.6)
            t.wait_until("The slope of the score")
            self.play(Write(f), FadeIn(notes[0]), run_time=1.0)
            t.wait_until("Seen on the log-likelihood")
            self.play(FadeIn(notes[1]), run_time=0.7)
            t.wait_until("From 0.92")
            self.play(FadeIn(root, scale=0.5), run_time=0.6)

    def newton_converges(self):
        self.slide("newton-converges", "From the median, the digits double",
                   book_section="s-four-ways-maximum-likelihood-misbehaves-with-numbers")
        its = [1.35]
        for _ in range(2):
            its.append(its[-1] - c_score(its[-1]) / c_hess(its[-1]))
        rows = [[f"${k}$", f"${v:.7f}$", sci(v - TH_HAT)] for k, v in enumerate(its)]
        tab = kit.table(rows, header=["step $k$", r"$\theta_k$", r"error $\theta_k - \hat\theta$"], align="r",
                        size=th.SIZE_SMALL)
        xr = [1.15, 1.45]
        ax = lax([1.15, 1.45, 0.05], -0.7, 0.45, 0.15, width=5.4, height=3.4, x_numbers=[1.2, 1.3, 1.4],
                 decimals=1, x_label=r"\theta", y_label=r"u(\theta)")
        group = VGroup(tab, ax).arrange(RIGHT, buff=0.8)
        self.place(group)
        zl = zero_line(ax, xr)
        curve = lplot(ax, c_score, xr, self.color)
        t0 = its[0]
        tan = Line(at(ax, its[1] - 0.02, c_score(t0) + c_hess(t0) * (its[1] - 0.02 - t0)),
                   at(ax, t0 + 0.02, c_score(t0) + c_hess(t0) * 0.02), color=th.ORANGE, stroke_width=3)
        p0 = Dot(at(ax, t0, c_score(t0)), radius=0.07, color=th.ORANGE)
        p1 = Dot(at(ax, its[1], 0), radius=0.07, color=th.ORANGE)
        with self.narrate(
            "A better start makes Newton look magical. "
            "Begin at the median, 1.35, which is 0.1 away from the peak. "
            "Near the peak the score is almost a straight line, so its tangent lands almost exactly on the zero. "
            "After one step the error is about four in ten thousand. "
            "After two, it is about one in a hundred million. "
            "The number of correct digits roughly doubles at each step. "
            "This is quadratic convergence, and it holds once you are close to a peak where the curvature is "
            "smooth and negative."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), Create(ax), Create(zl), run_time=0.8)
            self.play(Create(curve), run_time=0.8)
            t.wait_until("Begin at the median")
            self.play(FadeIn(VGroup(*tab.cells[1])), FadeIn(p0, scale=0.5), run_time=0.7)
            t.wait_until("Near the peak")
            self.play(Create(tan), FadeIn(p1, scale=0.5), run_time=1.0)
            t.wait_until("After one step")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.6)
            t.wait_until("After two")
            self.play(FadeIn(VGroup(*tab.cells[3])), run_time=0.6)
            t.wait_until("The number of correct")
            self.play(FadeIn(kit.mark(VGroup(*tab.cells[1][2], *tab.cells[3][2]))), run_time=0.6)

    def newton_fails(self):
        self.slide("newton-fails", "From a poor start, Newton runs away",
                   book_section="s-four-ways-maximum-likelihood-misbehaves-with-numbers")
        xr = [-10, 6]
        ax = lax([-10, 6, 2], -25, 1.5, 5, width=7.6, height=3.9, x_numbers=[-10, -8, -6, -4, -2, 0, 2, 4, 6],
                 x_label=r"\theta", y_ticks=[0, -10, -20], y_label=r"\ell - \ell_{\max}")
        side = VGroup(
            kit.prose(r"At $\theta_0 = -0.5$: $\ell''(\theta_0) = +0.78$.", size=th.SIZE_SMALL, width=4.4),
            kit.prose(r"The matching parabola opens upwards; its stationary point is a minimum.",
                      size=th.SIZE_SMALL, width=4.4, color=th.INK_3),
            kit.prose(r"Iterates: $-3.79,\ -8.42,\ -17.7,\ -36.7,\ \dots$", size=th.SIZE_SMALL, width=4.4),
            kit.prose(r"From $\theta_0 = 4$: $7.17,\ 9.25,\ 8.75,\ 9.99,\ \dots$, never settling.",
                      size=th.SIZE_SMALL, width=4.4, color=th.INK_3),
        ).arrange(DOWN, buff=0.32, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.5)
        self.place(group)
        curve = lplot(ax, c_drop, xr, self.color)
        t0 = -0.5
        y0, d1, d2 = c_drop(t0), c_score(t0), c_hess(t0)
        para = lplot(ax, lambda v: y0 + d1 * (v - t0) + d2 * (v - t0) ** 2 / 2, [-6.2, 0.9], th.ORANGE, stroke=3)
        its = [t0]
        for _ in range(2):
            its.append(its[-1] - c_score(its[-1]) / c_hess(its[-1]))
        pts = [Dot(at(ax, v, c_drop(v)), radius=0.08, color=th.ORANGE) for v in its]
        arrows = VGroup(*[
            CurvedArrow(at(ax, a, c_drop(a)) + UP * 0.15, at(ax, b, c_drop(b)) + UP * 0.15, angle=0.6,
                        color=th.ORANGE, stroke_width=2.5, tip_length=0.15)
            for a, b in zip(its[:-1], its[1:])
        ])
        off = Arrow(at(ax, -9.2, -21.5), at(ax, -10.3, -21.5), buff=0, color=th.BAD, stroke_width=4,
                    max_tip_length_to_length_ratio=0.5)
        with self.narrate(
            "Start Newton in the wrong place and it can fail badly. "
            "Begin at −0.5. "
            "There the log-likelihood curves upwards: its second derivative is positive, about 0.78. "
            "The parabola Newton fits opens upwards, and its stationary point is a minimum, at −3.79. "
            "Newton goes there anyway, downhill. "
            "The next steps are −8.4, −17.7, −36.7, off towards minus infinity. "
            "Start at 4 instead, and Newton bounces between 7 and 10 without settling. "
            "Newton finds a stationary point of a parabola, and it cannot tell a peak from a trough."
        ) as t:
            self.play(Create(ax), Create(curve), run_time=1.0)
            t.wait_until("Begin at")
            self.play(FadeIn(pts[0], scale=0.5), run_time=0.5)
            t.wait_until("There the log-likelihood")
            self.play(FadeIn(side[0]), run_time=0.6)
            t.wait_until("The parabola Newton")
            self.play(Create(para), FadeIn(side[1]), run_time=1.2)
            t.wait_until("Newton goes there")
            self.play(Create(arrows[0]), FadeIn(pts[1], scale=0.5), run_time=0.8)
            t.wait_until("The next steps")
            self.play(Create(arrows[1]), FadeIn(pts[2], scale=0.5), run_time=0.8)
            self.play(GrowArrow(off), FadeIn(side[2]), run_time=0.8)
            t.wait_until("Start at 4")
            self.play(FadeIn(side[3]), run_time=0.7)

    def fisher_scoring(self):
        self.slide("fisher-scoring", "Fisher scoring uses the expected curvature",
                   book_section="s-how-likelihood-connects-the-chapters-around-it")
        d = kit.Derivation([
            r"\theta_{k+1} &= \theta_k + \frac{u(\theta_k)}{n\,I(\theta_k)}",
            r"n\,I(\theta) &= 6 \times \tfrac12 = 3 \quad\text{for every } \theta",
            r"\theta_{k+1} &= \theta_k + \tfrac13\, u(\theta_k)",
        ])
        notes = kit.bullets([
            r"$nI(\theta) > 0$ always, so each step moves the way the score points: uphill.",
            r"From $-0.5$: $0.350,\ 1.121,\ 1.256,\ 1.248,\ \dots$",
        ], size=th.SIZE_SMALL, width=10.5, marker_color=self.color)
        col = VGroup(d, notes).arrange(DOWN, buff=0.6, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Fisher scoring makes one change. "
            "It replaces the observed curvature J, which depends on where you stand, by its expected value, n "
            "times the Fisher information. "
            "For the Cauchy location model the information per reading is one half, whatever θ is, so for six "
            "readings it is 3. "
            "Each scoring step adds one third of the score. "
            "Because the expected information is always positive, the step always moves in the direction the "
            "score points, which is uphill. "
            "From −0.5, where Newton ran away, scoring goes to 0.35, then 1.12, then 1.256, and settles at 1.249."
        ) as t:
            self.play(d.show(0), run_time=1.0)
            t.wait_until("For the Cauchy")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("Each scoring step")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("Because the expected")
            self.play(FadeIn(notes[0], shift=RIGHT * 0.15), run_time=0.7)
            t.wait_until("From −0.5")
            self.play(FadeIn(notes[1], shift=RIGHT * 0.15), run_time=0.7)

    def scoring_run(self):
        self.slide("scoring-run", "Scoring climbs from every start",
                   book_section="s-how-likelihood-connects-the-chapters-around-it")
        xr = [-2, 6]
        ax = lax([-2, 6, 1], -10, 1, 2, width=9.0, height=4.2, x_numbers=[-2, -1, 0, 1, 2, 3, 4, 5, 6],
                 x_label=r"\theta", y_ticks=[0, -4, -8], y_label=r"\ell - \ell_{\max}")
        self.place(ax)
        curve = lplot(ax, c_drop, xr, self.color)
        peak = kit.vline(ax, TH_HAT, 0 - ax.y0, color=self.color)
        starts = [-0.5, CAUCHY.mean(), 4.0, 5.0]
        cols = [th.ORANGE, th.PURPLE, th.ACCENT, th.BAD]
        paths = []
        for s0 in starts:
            p = [s0]
            for _ in range(8):
                p.append(p[-1] + c_score(p[-1]) / 3)
            paths.append(p)
        trackers = [ValueTracker(0) for _ in starts]

        def mover(path, tr, col):
            def make():
                k = tr.get_value()
                i = int(np.floor(k))
                frac = k - i
                i = min(i, len(path) - 2)
                v = path[i] + (path[i + 1] - path[i]) * min(1.0, frac if k < len(path) - 1 else 1.0)
                return Dot(at(ax, v, c_drop(v)), radius=0.09, color=col)
            return always_redraw(make)

        dots = [mover(p, tr, c) for p, tr, c in zip(paths, trackers, cols)]
        labels = VGroup(*[
            kit.math_label(lab, color=c).next_to(at(ax, s0, c_drop(s0)), d, buff=0.3)
            for s0, c, lab, d in zip(starts, cols, ["-0.5", r"\bar x", "4", "5"], [UL, UR, UR, UR])
        ])
        rings = VGroup(*[Circle(radius=0.12, color=c, stroke_width=2.5).move_to(at(ax, s0, c_drop(s0)))
                         for s0, c in zip(starts, cols)])
        with self.narrate(
            "Here are four starting points: −0.5, the sample mean, 4, and 5. "
            "Newton fails from three of them. "
            "Watch what Fisher scoring does with each. "
            "Every path climbs. "
            "Far from the peak the Cauchy score is small, so the paths that start far out move slowly at first. "
            "But every step goes uphill, and all four arrive at the same peak, 1.249."
        ) as t:
            self.play(Create(ax), Create(curve), Create(peak), run_time=1.0)
            self.play(*[FadeIn(dt) for dt in dots], FadeIn(labels), FadeIn(rings), run_time=0.8)
            t.wait_until("Watch what")
            self.play(*[tr.animate.set_value(7.0) for tr in trackers], run_time=max(3.0, t.until_end("all four") - 0.3),
                      rate_func=linear)

    def fast_or_safe(self):
        self.slide("fast-or-safe", "Newton is fast; scoring is steady",
                   book_section="s-how-likelihood-connects-the-chapters-around-it")
        n_its, s_its = [1.35], [1.35]
        for _ in range(4):
            n_its.append(n_its[-1] - c_score(n_its[-1]) / c_hess(n_its[-1]))
            s_its.append(s_its[-1] + c_score(s_its[-1]) / 3)
        rows = []
        for k in range(5):
            ne = n_its[k] - TH_HAT
            rows.append([f"${k}$", sci(ne) if abs(ne) > 1e-12 else r"$< 10^{-12}$", sci(s_its[k] - TH_HAT)])
        tab = kit.table(rows, header=["step", "Newton error", "scoring error"], align="r", size=th.SIZE_SMALL)
        side = kit.bullets([
            r"Scoring shrinks the error by a factor $1 - J/(nI) \approx -0.076$ per step.",
            r"In practice: scoring first, Newton to finish; halve any step that lowers $\ell$; try several starts.",
            r"For logistic and Poisson regression the two methods coincide.",
        ], size=th.SIZE_SMALL, width=5.6, marker_color=self.color)
        group = VGroup(tab, side).arrange(RIGHT, buff=0.7)
        self.place(group)
        with self.narrate(
            "Put the two side by side, both starting from the median. "
            "Newton's error collapses: one tenth, then four in ten thousand, then one in a hundred million. "
            "Scoring's error shrinks by a steady factor, here about 0.076 per step, and it alternates in sign. "
            "That factor is one minus the ratio of observed to expected information, which is small when the two "
            "agree. "
            "So software usually combines them. "
            "It takes scoring steps, or Newton steps checked for ascent, until it is close, then finishes with "
            "Newton, and it tries several starting points. "
            "For logistic and Poisson regression the two methods coincide, as the chapter on generalised linear "
            "models shows."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.6)
            t.wait_until("Newton's error")
            self.play(*[FadeIn(VGroup(*r[:2])) for r in tab.cells[1:]], run_time=1.2)
            t.wait_until("Scoring's error")
            self.play(*[FadeIn(r[2]) for r in tab.cells[1:]], run_time=1.2)
            t.wait_until("That factor")
            self.play(FadeIn(side[0], shift=RIGHT * 0.15), run_time=0.7)
            t.wait_until("So software")
            self.play(FadeIn(side[1], shift=RIGHT * 0.15), run_time=0.7)
            t.wait_until("For logistic")
            self.play(FadeIn(side[2], shift=RIGHT * 0.15), run_time=0.7)

    # Observed against expected information -----------------------------------

    def two_curvatures(self):
        self.slide("two-curvatures", "Observed or expected information?",
                   book_section="s-four-ways-maximum-likelihood-misbehaves-with-numbers")
        f1 = kit.formula(r"J(\hat\theta) = \sum_{i=1}^{6} \frac{2\,(1 - r_i^2)}{(1 + r_i^2)^2},"
                         r"\quad r_i = x_i - \hat\theta", size=th.SIZE_MATH_SMALL)
        f2 = kit.formula(r"n\,I(\theta) = n \times \tfrac12 \quad\text{for every sample}",
                         size=th.SIZE_MATH_SMALL)
        tab = kit.table(
            [
                [r"observed $J(\hat\theta)$", "$3.23$", "$0.557$"],
                [r"expected $nI(\hat\theta)$", "$3.00$", "$0.577$"],
            ],
            header=["information", "value", "standard error"],
            align=["l", "r", "r"],
            size=th.SIZE_SMALL,
        )
        notes = kit.prose(r"$J$ is computed from this sample. $nI$ averages over samples you did not see.",
                          size=th.SIZE_SMALL, width=None, color=th.INK_3)
        col = VGroup(f1, f2, tab, notes).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "At the peak you have two curvatures to choose from. "
            "The observed information is minus the second derivative of this sample's log-likelihood. "
            "It depends on where each reading sits relative to the estimate, and here it is 3.23. "
            "The expected information is the average curvature over all the samples the model could have "
            "produced, n over 2, which is 3. "
            "They give standard errors of 0.557 and 0.577. "
            "In the exponential model the two always agree at the estimate. "
            "In the Cauchy model they differ, because the curvature depends on how this sample happens to be "
            "spread. "
            "Which one describes the uncertainty in your estimate?"
        ) as t:
            t.wait_until("The observed information")
            self.play(Write(f1), run_time=1.2)
            t.wait_until("It depends on where")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(VGroup(*tab.cells[1][:2])),
                      run_time=0.9)
            t.wait_until("The expected information")
            self.play(Write(f2), FadeIn(VGroup(*tab.cells[2][:2])), run_time=1.0)
            t.wait_until("They give")
            self.play(FadeIn(tab.cells[1][2]), FadeIn(tab.cells[2][2]), run_time=0.7)
            t.wait_until("In the Cauchy")
            self.play(FadeIn(notes), run_time=0.7)

    def _cauchy_sim(self):
        if hasattr(self, "_csim"):
            return self._csim
        r = kit.rng(1441)
        n, reps = 20, 20000
        X = r.standard_cauchy((reps, n))
        med = np.median(X, axis=1)
        off = np.linspace(-4, 4, 321)
        best = np.empty(reps)
        for i in range(0, reps, 1000):
            Xi = X[i:i + 1000]
            T = med[i:i + 1000, None] + off[None, :]
            L = -np.log1p((Xi[:, :, None] - T[:, None, :]) ** 2).sum(1)
            best[i:i + 1000] = T[np.arange(len(Xi)), L.argmax(1)]
        t = best
        for _ in range(20):
            rr = X - t[:, None]
            s = np.sum(2 * rr / (1 + rr**2), 1)
            h = np.sum(2 * (rr**2 - 1) / (1 + rr**2) ** 2, 1)
            t = np.where(h < 0, t - s / h, t)
        rr = X - t[:, None]
        J = -np.sum(2 * (rr**2 - 1) / (1 + rr**2) ** 2, 1)
        self._csim = (t, J)
        return self._csim

    def j_varies(self):
        self.slide("j-varies", "Observed information varies from sample to sample",
                   book_section="s-four-ways-maximum-likelihood-misbehaves-with-numbers")
        t_hat, J = self._cauchy_sim()
        edges = np.arange(0, 27.01, 1.0)
        counts, _ = np.histogram(np.clip(J, 0, 26.99), bins=edges)
        dens = counts / (len(J) * 1.0)
        ax = kit.axes([0, 27, 1], [0, 0.16, 0.04], width=8.6, height=3.6, show_y_axis=False,
                      x_numbers=[0, 5, 10, 15, 20, 25], x_label=r"J(\hat\theta)")
        side = kit.prose(r"$20{,}000$ samples of $n = 20$ from a Cauchy with $\theta = 0$. Expected information "
                         r"$nI = 10$ for every one of them.", size=th.SIZE_SMALL, width=3.6, color=th.INK_3)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.5)
        self.place(group)
        hist = kit.RunningHistogram(ax, edges, color=self.color, fill_opacity=0.35)
        self.add(hist.bars)
        line = kit.vline(ax, 10, 0.15, color=th.INK)
        ltag = kit.math_label(r"nI = 10", color=th.INK).next_to(ax.c2p(10, 0.15), UP, buff=0.08)
        with self.narrate(
            "To find out, simulate. "
            "Draw twenty thousand samples of 20 from a Cauchy centred at zero, fit each one, and record its "
            "observed information. "
            "The expected information is 10 for every sample. "
            "The observed information is not: it runs from below 1 to above 26. "
            "Some samples happen to bunch tightly around their centre, and their log-likelihood is sharply "
            "peaked. "
            "Others are scattered, and their peak is flat. "
            "The question is whether the flat-peaked samples really give less precise estimates."
        ) as t:
            self.play(Create(ax), FadeIn(side), run_time=0.8)
            t.wait_until("Draw twenty")
            chunks = np.array_split(J, 6)
            for c in chunks:
                hist.add(np.clip(c, 0, 26.99))
                self.play(hist.update(), run_time=0.45)
            t.wait_until("The expected information is 10")
            self.play(Create(line), FadeIn(ltag), run_time=0.7)

    def conditional_spread(self):
        self.slide("conditional-spread", "The observed information predicts your precision",
                   book_section="s-four-ways-maximum-likelihood-misbehaves-with-numbers")
        t_hat, J = self._cauchy_sim()
        q = np.quantile(J, [0, 0.2, 0.4, 0.6, 0.8, 1.0])
        xs, ys = [], []
        for a, b in zip(q[:-1], q[1:]):
            m = (J >= a) & (J <= b)
            xs.append(float(np.mean(1 / np.sqrt(J[m]))))
            ys.append(float(t_hat[m].std()))
        ax = kit.axes([0.2, 0.5, 0.05], [0.2, 0.5, 0.05], width=5.0, height=4.0,
                      x_numbers=[0.2, 0.3, 0.4, 0.5], y_numbers=[0.2, 0.3, 0.4, 0.5], decimals=1,
                      x_label=r"\text{average } 1/\sqrt{J}", y_label=r"\text{actual SD of } \hat\theta")
        side = VGroup(
            kit.prose(r"Samples grouped into fifths by $J$.", size=th.SIZE_SMALL, width=5.4),
            kit.prose(r"The actual spread tracks $1/\sqrt{J}$, not the constant $1/\sqrt{nI} = 0.316$.",
                      size=th.SIZE_SMALL, width=5.4),
            kit.prose(r"Efron and Hinkley (1978): report the observed information.", size=th.SIZE_SMALL,
                      width=5.4, color=th.INK_3),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.8)
        self.place(group)
        diag = DashedLine(ax.c2p(0.2, 0.2), ax.c2p(0.5, 0.5), color=th.INK_4, stroke_width=2)
        flat = Line(ax.c2p(0.2, np.sqrt(2 / 20)), ax.c2p(0.5, np.sqrt(2 / 20)), color=th.BAD, stroke_width=3)
        ftag = kit.math_label(r"1/\sqrt{nI}", color=th.BAD).next_to(ax.c2p(0.5, np.sqrt(2 / 20)), UP, buff=0.08)
        ftag.shift(LEFT * 0.4)
        pts = VGroup(*[Dot(ax.c2p(x, y), radius=0.09, color=self.color) for x, y in zip(xs, ys)])
        with self.narrate(
            "Sort the twenty thousand samples into five groups by their observed information. "
            "For each group, compare two numbers: the standard error that one over root J promises, and the "
            "actual spread of the estimates in that group. "
            "If the expected information told the whole story, every group would have the same spread, 0.316. "
            "Instead the spread runs from 0.45 in the flattest group down to 0.27 in the sharpest, close to what "
            "one over root J predicts. "
            "Efron and Hinkley made this argument in 1978. "
            "The observed information describes the precision of the sample you actually have, so it is "
            "usually the one to report."
        ) as t:
            self.play(Create(ax), Create(diag), FadeIn(side[0]), run_time=1.0)
            t.wait_until("If the expected")
            self.play(Create(flat), FadeIn(ftag), run_time=0.8)
            t.wait_until("Instead the spread")
            self.play(LaggedStart(*[FadeIn(p, scale=0.5) for p in pts], lag_ratio=0.25), FadeIn(side[1]),
                      run_time=1.4)
            t.wait_until("Efron and Hinkley")
            self.play(FadeIn(side[2]), run_time=0.7)

    # Several parameters ------------------------------------------------------

    def rainfall(self):
        self.slide("rainfall", "Six rainfall totals, two unknowns",
                   book_section="s-when-the-score-equation-has-no-closed-form-gamma-rainfall-by-newton-s-method")
        ax = kit.axes([0, 9, 1], [0, 0.4, 0.1], width=7.0, height=3.6, show_y_axis=False,
                      x_numbers=[0, 2, 4, 6, 8], x_label=r"x \text{ (mm)}")
        f = kit.formula(r"f(x;\alpha,\beta) = \frac{x^{\alpha-1}e^{-x/\beta}}{\Gamma(\alpha)\,\beta^{\alpha}}",
                        size=th.SIZE_MATH_SMALL)
        notes = VGroup(
            kit.prose(r"$\alpha$: shape, $\beta$: scale.", size=th.SIZE_SMALL, width=4.6),
            kit.prose(r"Mean $\alpha\beta$, variance $\alpha\beta^2$.", size=th.SIZE_SMALL, width=4.6),
            kit.prose(r"Data: $3.2,\ 5.1,\ 2.8,\ 6.4,\ 4.0,\ 3.9$ mm.", size=th.SIZE_SMALL, width=4.6),
        ).arrange(DOWN, buff=0.28, aligned_edge=LEFT)
        side = VGroup(f, notes).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        dots = kit.dots_on_axis(ax, RAIN, color=th.INK, radius=0.08)
        fit = kit.density(ax, lambda v: stats.gamma.pdf(v, A_HAT, scale=B_HAT), x_range=[0.01, 9],
                          color=self.color)
        with self.narrate(
            "The second running example has two parameters. "
            "Six rainfall totals, in millimetres: 3.2, 5.1, 2.8, 6.4, 4.0, and 3.9. "
            "Rainfall is positive and skewed, so a gamma distribution is a natural model. "
            "It has a shape α and a scale β. "
            "In this example, α and β are the gamma's parameters, not error rates. "
            "The mean is α times β, and the variance is α times β squared. "
            "Here is the gamma you are about to find."
        ) as t:
            self.play(Create(ax), run_time=0.7)
            t.wait_until("Six rainfall")
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in dots], lag_ratio=0.2), FadeIn(notes[2]),
                      run_time=1.2)
            t.wait_until("Rainfall is positive")
            self.play(Write(f), run_time=1.0)
            t.wait_until("It has a shape")
            self.play(FadeIn(notes[0]), run_time=0.6)
            t.wait_until("The mean is")
            self.play(FadeIn(notes[1]), run_time=0.6)
            t.wait_until("Here is the gamma")
            self.play(Create(fit.curve), FadeIn(fit.area), run_time=1.2)

    def one_equation(self):
        self.slide("one-equation", "Two score equations become one",
                   book_section="s-when-the-score-equation-has-no-closed-form-gamma-rainfall-by-newton-s-method")
        d = kit.Derivation([
            r"\frac{\partial\ell}{\partial\beta} = 0 \;&\Rightarrow\; \beta = \bar x/\alpha",
            r"\frac{\partial\ell}{\partial\alpha} = 0 \;&\Rightarrow\; \ln\alpha - \psi(\alpha) = "
            r"\ln\bar x - \tfrac1n\textstyle\sum_i \ln x_i = s",
            r"s = 0.0387 \;&\Rightarrow\; \alpha_0 = \tfrac{1}{2s} = 12.91",
        ])
        tab = kit.table(
            [["$0$", "$12.911$"], ["$1$", "$13.0735$"], ["$2$", "$13.07555$"], ["$3$", "$13.07555$"]],
            header=["Newton step", r"$\alpha_k$"], align="r", size=th.SIZE_SMALL,
        )
        res = kit.prose(r"$\hat\alpha = 13.08$, $\hat\beta = \bar x/\hat\alpha = 0.324$.", size=th.SIZE_SMALL,
                        width=None)
        defs = kit.prose(r"$\psi = (\ln\Gamma)'$ (digamma), $\psi'$ (trigamma); "
                         r"$\ln\alpha - \psi(\alpha) \approx 1/(2\alpha)$.", size=th.SIZE_LABEL, width=None,
                         color=th.INK_3)
        right = VGroup(tab, res).arrange(DOWN, buff=0.4)
        top = VGroup(d, right).arrange(RIGHT, buff=0.7)
        group = VGroup(top, defs).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        self.place(group)
        with self.narrate(
            "Differentiate the log-likelihood with respect to β and set it to zero: for any shape, the best "
            "scale is x̄ over α. "
            "Substitute that into the α equation, and you are left with one equation in one unknown. "
            "The digamma function, psi, is the derivative of the log of the gamma function, and trigamma, psi "
            "prime, is its derivative. "
            "The log of α minus the digamma function of α equals s, the gap between the log of the mean and the "
            "mean of the logs. "
            "Here s is 0.0387. "
            "No formula solves this either, but you have a tool. "
            "Because the log of α minus psi of α is close to one over 2 α, a starting value is one over 2 s, "
            "about 12.91. "
            "Newton's method gives 13.0735 after one step and 13.07555 after two, and then the digits stop "
            "changing. "
            "So α hat is 13.08, and β hat is 0.324."
        ) as t:
            self.play(d.show(0), run_time=1.0)
            t.wait_until("Substitute that")
            self.play(d.show(1), run_time=1.2)
            t.wait_until("The digamma function")
            self.play(FadeIn(defs), run_time=0.7)
            t.wait_until("Because the log of α")
            self.play(d.show(2), run_time=1.0)
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(VGroup(*tab.cells[1])),
                      run_time=0.6)
            t.wait_until("Newton's method gives")
            for r in tab.cells[2:]:
                self.play(FadeIn(VGroup(*r)), run_time=0.5)
            t.wait_until("So α hat")
            self.play(FadeIn(res), run_time=0.6)

    def information_matrix(self):
        self.slide("information-matrix", "The curvature becomes a matrix",
                   book_section="s-the-normal-model-in-full-two-score-equations-and-a-global-maximum")
        f1 = kit.formula(r"u(\theta) = \begin{bmatrix} \partial\ell/\partial\alpha \\ "
                         r"\partial\ell/\partial\beta \end{bmatrix}", size=th.SIZE_MATH_SMALL)
        f2 = kit.formula(r"J(\theta) = -\begin{bmatrix} \partial^2\ell/\partial\alpha^2 & "
                         r"\partial^2\ell/\partial\alpha\partial\beta \\ \partial^2\ell/\partial\beta\partial\alpha "
                         r"& \partial^2\ell/\partial\beta^2 \end{bmatrix}", size=th.SIZE_MATH_SMALL)
        f3 = kit.formula(r"\theta_{k+1} = \theta_k + J(\theta_k)^{-1}\, u(\theta_k)", size=th.SIZE_MATH_SMALL)
        f4 = kit.formula(r"nI = n\begin{bmatrix} \psi'(\alpha) & 1/\beta \\ 1/\beta & \alpha/\beta^2 "
                         r"\end{bmatrix} = \begin{bmatrix} 0.477 & 18.5 \\ 18.5 & 748 \end{bmatrix}",
                         size=th.SIZE_MATH_SMALL)
        top = VGroup(f1, f2).arrange(RIGHT, buff=0.8)
        col = VGroup(top, f3, f4).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "With several parameters every object grows by one dimension. "
            "The score becomes a vector of partial derivatives, and the estimate is where the whole vector is "
            "zero. "
            "The curvature becomes a matrix: minus the matrix of second derivatives, the observed information "
            "matrix. "
            "Newton's step becomes a matrix equation: multiply the score by the inverse of that matrix. "
            "For the gamma the expected information matrix is n times this: trigamma of α, one over β, and α "
            "over β squared. "
            "At the estimates it is 0.477, 18.5, and 748. "
            "For the gamma, the observed and expected matrices are exactly equal at the peak."
        ) as t:
            t.wait_until("The score becomes")
            self.play(Write(f1), run_time=1.0)
            t.wait_until("The curvature becomes")
            self.play(Write(f2), run_time=1.2)
            t.wait_until("Newton's step")
            self.play(Write(f3), run_time=1.0)
            t.wait_until("For the gamma the expected")
            self.play(Write(f4), run_time=1.4)

    def inverse_matrix(self):
        self.slide("inverse-matrix", "Standard errors come from the inverse",
                   book_section="s-when-the-score-equation-has-no-closed-form-gamma-rainfall-by-newton-s-method")
        f = kit.formula(r"(nI)^{-1} = \begin{bmatrix} 55.6 & -1.38 \\ -1.38 & 0.0354 \end{bmatrix}",
                        size=th.SIZE_MATH)
        tab = kit.table(
            [
                [r"$\widehat{\operatorname{SE}}(\hat\alpha)$", r"$\sqrt{55.6}$", "$7.45$"],
                [r"$\widehat{\operatorname{SE}}(\hat\beta)$", r"$\sqrt{0.0354}$", "$0.188$"],
                [r"$\operatorname{corr}(\hat\alpha, \hat\beta)$", r"$-1.38/(7.45 \times 0.188)$", "$-0.98$"],
            ],
            align=["l", "l", "r"], size=th.SIZE_SMALL,
        )
        note = kit.prose(r"A shape of 13 with a standard error of 7: six days barely constrain $\alpha$.",
                         size=th.SIZE_SMALL, width=None, color=th.INK_3)
        col = VGroup(f, tab, note).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "Invert the information matrix, and the result is the approximate covariance matrix of the two "
            "estimates. "
            "The square roots of its diagonal are the standard errors: 7.45 for α hat, and 0.188 for β hat. "
            "The off-diagonal entry, scaled by both standard errors, is the correlation between the estimates: "
            "minus 0.98. "
            "A shape estimate of 13 with a standard error of 7 says that six rainfall totals tell you very little "
            "about the shape. "
            "And a correlation that close to minus one says the two estimates are tangled together."
        ) as t:
            self.play(Write(f), run_time=1.2)
            t.wait_until("The square roots")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(VGroup(*tab.cells[1])), run_time=0.9)
            t.wait_until("The off-diagonal")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.7)
            t.wait_until("A shape estimate")
            self.play(FadeIn(note), run_time=0.7)

    def _contours(self, width=6.4, height=4.0):
        ax = kit.axes([0, 40, 5], [0, 1.4, 0.2], width=width, height=height, x_numbers=[0, 10, 20, 30, 40],
                      y_numbers=[0, 0.4, 0.8, 1.2], decimals=0, x_label=r"\alpha", y_label=r"\beta")
        # y numbers need one decimal; rebuild them.
        ax.remove(ax.number_labels)
        nums = VGroup()
        for v in [0, 10, 20, 30, 40]:
            nums.add(kit.math_label(f"{v}", size=th.SIZE_LABEL - 2).next_to(ax.c2p(v, 0), DOWN, buff=0.16))
        for v in [0.4, 0.8, 1.2]:
            nums.add(kit.math_label(f"{v:.1f}", size=th.SIZE_LABEL - 2).next_to(ax.c2p(0, v), LEFT, buff=0.14))
        ax.add(nums)
        return ax

    def _rings(self, ax, levels=(0.5, 1.0, CUT)):
        rings = VGroup()
        for c in levels:
            a_lo = optimize.brentq(lambda a: g_prof(a) + c, 0.5, A_HAT)
            a_hi = optimize.brentq(lambda a: g_prof(a) + c, A_HAT, 500)
            alphas = a_lo + (a_hi - a_lo) * (1 - np.cos(np.linspace(0, np.pi, 400))) / 2
            lower, upper = [], []
            for a in alphas:
                bs = XBAR / a

                def h(b, a=a, c=c):
                    return g_ll(a, b) - G_MAX + c

                if h(bs) <= 1e-12:
                    b1 = b2 = bs
                else:
                    b1 = optimize.brentq(h, bs * 1e-3, bs)
                    b2 = optimize.brentq(h, bs, bs * 100)
                lower.append(ax.c2p(a, b1))
                upper.append(ax.c2p(a, min(b2, 1.4)))
            pts = lower + upper[::-1]
            ring = VMobject(color=self.color, stroke_width=3, stroke_opacity=1.0 if c == CUT else 0.6)
            ring.set_points_as_corners(pts + [pts[0]])
            rings.add(ring)
        return rings

    def _ridge(self, ax):
        return ax.plot(lambda a: XBAR / a, x_range=[XBAR / 1.4, 40, 0.1], color=th.ORANGE, stroke_width=3)

    def ridge(self):
        self.slide("ridge", "A long, thin ridge",
                   book_section="s-when-the-score-equation-has-no-closed-form-gamma-rainfall-by-newton-s-method")
        ax = self._contours()
        side = VGroup(
            kit.prose(r"Contours of $\ell$ at $0.5$, $1$, and $1.92$ below the peak.", size=th.SIZE_SMALL,
                      width=4.6),
            kit.prose(r"The ridge $\beta = \bar x/\alpha$: every point on it has mean $\alpha\beta = \bar x$.",
                      size=th.SIZE_SMALL, width=4.6),
            kit.prose(r"The data fix the mean; they barely fix how it splits into shape and scale.",
                      size=th.SIZE_SMALL, width=4.6, color=th.INK_3),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        rings = self._rings(ax)
        ridge = self._ridge(ax)
        peak = Dot(ax.c2p(A_HAT, B_HAT), radius=0.08, color=th.INK)
        with self.narrate(
            "Here is why. "
            "These are contours of the log-likelihood over shape and scale, drawn at 0.5, 1, and 1.92 below the "
            "peak. "
            "They are not ellipses around a point. "
            "They are a long, thin, curved ridge. "
            "Along the orange curve, β equals x̄ over α, so every point on it gives the same mean, α times β, "
            "equal to the sample mean. "
            "The data pin down the mean firmly. "
            "They say very little about how that mean splits into a shape and a scale."
        ) as t:
            self.play(Create(ax), run_time=0.8)
            t.wait_until("These are contours")
            self.play(LaggedStart(*[Create(r) for r in rings], lag_ratio=0.3), FadeIn(peak), FadeIn(side[0]),
                      run_time=1.8)
            t.wait_until("Along the orange")
            self.play(Create(ridge), FadeIn(side[1]), run_time=1.2)
            t.wait_until("They say very little")
            self.play(FadeIn(side[2]), run_time=0.7)

    def nuisance_price(self):
        self.slide("nuisance-price", "The price of a nuisance parameter",
                   book_section="s-when-the-score-equation-has-no-closed-form-gamma-rainfall-by-newton-s-method")
        ax = self._contours(width=6.0, height=3.8)
        rows = kit.table(
            [
                [r"$\beta$ known", r"$1/\sqrt{(nI)_{\alpha\alpha}}$", "$1.45$"],
                [r"$\beta$ unknown", r"$\sqrt{[(nI)^{-1}]_{\alpha\alpha}}$", "$7.45$"],
            ],
            header=["", "formula", r"$\widehat{\operatorname{SE}}(\hat\alpha)$"],
            align=["l", "l", "r"], size=th.SIZE_SMALL,
        )
        note = kit.prose(r"Not knowing $\beta$ makes the standard error five times larger.", size=th.SIZE_SMALL,
                         width=5.4, color=th.INK_3)
        side = VGroup(rows, note).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.5)
        self.place(group)
        rings = self._rings(ax, levels=(CUT,))
        ridge = self._ridge(ax)
        peak = Dot(ax.c2p(A_HAT, B_HAT), radius=0.08, color=th.INK)
        # Width of the 1.92 contour along beta = beta-hat.
        hb = lambda a: g_ll(a, B_HAT) - G_MAX + CUT
        s_lo = optimize.brentq(hb, 1, A_HAT)
        s_hi = optimize.brentq(hb, A_HAT, 40)
        slice_ = Line(ax.c2p(s_lo, B_HAT), ax.c2p(s_hi, B_HAT), color=th.ACCENT, stroke_width=7)
        span = Line(ax.c2p(LR_LO, 0.04), ax.c2p(LR_HI, 0.04), color=th.ORANGE, stroke_width=7)
        slice_t = kit.math_label(r"\beta \text{ known}", color=th.ACCENT).next_to(slice_, UR, buff=0.08)
        span_t = kit.math_label(r"\beta \text{ unknown}", color=th.ORANGE).next_to(span, UP, buff=0.08)
        span_t.align_to(span, LEFT).shift(RIGHT * 0.3)
        self.add(ax, rings, peak)
        with self.narrate(
            "In this model the scale β is a nuisance parameter. "
            "You need it to write down the model, but suppose your question is about the shape alone. "
            "If β were known, you would read α off a horizontal slice through the contours, and the slice is "
            "short. "
            "The standard error would be one over the root of the α α entry of the information, 1.45. "
            "With β unknown, α can slide along the ridge, and the range it covers is far longer. "
            "The standard error comes from the inverse matrix: 7.45, five times larger. "
            "Estimating a nuisance parameter costs you information about the parameter you care about."
        ) as t:
            self.play(Create(ridge), run_time=0.8)
            t.wait_until("If β were known")
            self.play(Create(slice_), FadeIn(slice_t), run_time=1.0)
            t.wait_until("The standard error would be")
            self.play(FadeIn(rows.rules), FadeIn(VGroup(*rows.cells[0])), FadeIn(VGroup(*rows.cells[1])),
                      run_time=0.8)
            t.wait_until("With β unknown")
            self.play(Create(span), FadeIn(span_t), run_time=1.0)
            t.wait_until("The standard error comes")
            self.play(FadeIn(VGroup(*rows.cells[2])), run_time=0.7)
            t.wait_until("Estimating a nuisance")
            self.play(FadeIn(note), run_time=0.7)

    def schur(self):
        self.slide("schur", "Why the inverse, not the reciprocal",
                   book_section="s-when-the-score-equation-has-no-closed-form-gamma-rainfall-by-newton-s-method")
        d = kit.Derivation([
            r"\frac{1}{[(nI)^{-1}]_{\alpha\alpha}} &= (nI)_{\alpha\alpha} - \frac{(nI)_{\alpha\beta}^2}{(nI)_{\beta\beta}}",
            r"&= 0.4769 - \frac{18.53^2}{748.5}",
            r"&= 0.4769 - 0.4589 = 0.0180",
        ])
        notes = kit.bullets([
            r"What is left of the information about $\alpha$ once $\beta$ has been estimated.",
            r"No loss exactly when $(nI)_{\alpha\beta} = 0$: the parameters are \textit{orthogonal}.",
        ], size=th.SIZE_SMALL, width=10.5, marker_color=self.color)
        col = VGroup(d, notes).arrange(DOWN, buff=0.6, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "The formula for the inverse of a two by two matrix shows exactly what is lost. "
            "One over the α α entry of the inverse equals the α α information, minus the squared cross term "
            "divided by the β β information. "
            "For the rainfall, that is 0.4769 minus 0.4589. "
            "Almost all of the information about the shape is cancelled, leaving 0.018. "
            "Read it as the information about α that remains once β has been estimated from the same data. "
            "The subtraction is never negative, so a nuisance parameter never helps. "
            "There is no loss at all exactly when the cross term is zero, and then the parameters are called "
            "orthogonal."
        ) as t:
            self.play(d.show(0), run_time=1.2)
            t.wait_until("For the rainfall")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("Almost all")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("Read it as")
            self.play(FadeIn(notes[0], shift=RIGHT * 0.15), run_time=0.7)
            t.wait_until("There is no loss")
            self.play(FadeIn(notes[1], shift=RIGHT * 0.15), run_time=0.7)

    def orthogonal(self):
        self.slide("orthogonal", "Orthogonal parameters stop the tangle",
                   book_section="s-when-the-score-equation-has-no-closed-form-gamma-rainfall-by-newton-s-method")
        f = kit.formula(r"\mu = \alpha\beta: \qquad nI(\mu, \alpha) = n\begin{bmatrix} \alpha/\mu^2 & 0 \\ "
                        r"0 & \psi'(\alpha) - 1/\alpha \end{bmatrix}", size=th.SIZE_MATH_SMALL)
        tab = kit.table(
            [
                [r"$\widehat{\operatorname{SE}}(\hat\mu)$, gamma model", r"$\hat\mu/\sqrt{n\hat\alpha}$",
                 "$0.478$ mm"],
                [r"$\widehat{\operatorname{SE}}(\bar x)$, no model", r"$S/\sqrt n$", "$0.540$ mm"],
                [r"$\widehat{\operatorname{SE}}(\hat\alpha)$", r"$1/\sqrt{0.0180}$", "$7.45$"],
            ],
            align=["l", "l", "r"], size=th.SIZE_SMALL,
        )
        note = kit.prose(r"Orthogonality does not create information about $\alpha$. It makes $\hat\mu$ and "
                         r"$\hat\alpha$ asymptotically uncorrelated.", size=th.SIZE_SMALL, width=10.0,
                         color=th.INK_3)
        col = VGroup(f, tab, note).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "Reparameterise by the mean μ, which is α times β, and the shape α. "
            "The information matrix becomes diagonal, so the mean and the shape are orthogonal parameters. "
            "The standard error of the mean estimate is μ hat over the root of n α hat, 0.478 millimetres, "
            "whether or not α is known. "
            "Compare 0.540 from the sample standard deviation alone, with no model. "
            "The shape's standard error is still 7.45. "
            "Changing coordinates cannot create information about the shape. "
            "What it does is untangle the estimates, so that an error in one says nothing about the error in "
            "the other."
        ) as t:
            self.play(Write(f), run_time=1.4)
            t.wait_until("The standard error of the mean")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.7)
            t.wait_until("Compare 0.540")
            self.play(FadeIn(VGroup(*tab.cells[1])), run_time=0.6)
            t.wait_until("The shape's standard error")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.6)
            t.wait_until("Changing coordinates")
            self.play(FadeIn(note), run_time=0.7)

    # Profile likelihood ------------------------------------------------------

    def profile_def(self):
        self.slide("profile-def", "Profiling: maximise the nuisance away",
                   book_section="s-the-normal-model-in-full-two-score-equations-and-a-global-maximum")
        cax = self._contours(width=5.4, height=3.5)
        pax = lax([0, 40, 5], -3.5, 0.3, 0.5, width=5.4, height=3.5, x_numbers=[0, 10, 20, 30, 40],
                  x_label=r"\alpha", y_ticks=[0, -1, -2, -3], y_label=r"\ell_p - \ell_{\max}")
        f = kit.formula(r"\ell_p(\alpha) = \max_\beta \ell(\alpha, \beta) = \ell(\alpha, \bar x/\alpha)",
                        size=th.SIZE_MATH_SMALL)
        panels = VGroup(cax, pax).arrange(RIGHT, buff=0.9)
        col = VGroup(f, panels).arrange(DOWN, buff=0.45)
        self.place(col)
        rings = self._rings(cax)
        ridge = self._ridge(cax)
        a = ValueTracker(3.4)
        slider = always_redraw(lambda: DashedLine(cax.c2p(a.get_value(), 0), cax.c2p(a.get_value(), 1.4),
                                                  color=th.INK_4, stroke_width=2))
        rider = always_redraw(lambda: Dot(cax.c2p(a.get_value(), min(XBAR / a.get_value(), 1.4)), radius=0.08,
                                          color=th.ORANGE))
        trace = always_redraw(lambda: lplot(pax, g_prof, [3.0, max(3.05, a.get_value())], self.color))
        head = always_redraw(lambda: Dot(at(pax, a.get_value(), max(g_prof(a.get_value()), -3.5)), radius=0.07,
                                         color=self.color))
        with self.narrate(
            "To make an interval for the shape alone, you need a likelihood for the shape alone. "
            "The profile log-likelihood gets one by brute force. "
            "Fix a value of α, and find the β that fits best for that α. "
            "For the gamma that best β is x̄ over α, a point on the ridge. "
            "Record the height of the log-likelihood there. "
            "Slide α along, and the recorded heights trace a curve: the profile log-likelihood. "
            "It is the view of the ridge from the side."
        ) as t:
            self.play(Write(f), Create(cax), Create(pax), FadeIn(rings), run_time=1.2)
            t.wait_until("Fix a value")
            self.play(FadeIn(slider), run_time=0.6)
            t.wait_until("For the gamma that best")
            self.play(Create(ridge), FadeIn(rider), run_time=0.8)
            t.wait_until("Record the height")
            self.add(trace, head)
            t.wait_until("Slide α along")
            self.play(a.animate.set_value(40), run_time=max(2.5, t.until("It is the view") + 0.4), rate_func=linear)

    def _profile_axes(self, width=7.6, height=3.9, x_hi=50):
        ax = lax([0, x_hi, 5], -4.5, 0.4, 0.5, width=width, height=height,
                 x_numbers=list(range(0, x_hi + 1, 10)), x_label=r"\alpha", y_ticks=[0, -1, -2, -3, -4],
                 y_label=r"\ell_p - \ell_{\max}")
        return ax

    def profile_curvature(self):
        self.slide("profile-curvature", "The profile's curvature is the information left",
                   book_section="s-the-normal-model-in-full-two-score-equations-and-a-global-maximum")
        ax = self._profile_axes(width=6.8)
        side = VGroup(
            kit.formula(r"-\ell_p''(\hat\alpha) = 0.0180 = \frac{1}{55.6}", size=th.SIZE_MATH_SMALL),
            kit.prose(r"Exactly $1/[J^{-1}]_{\alpha\alpha}$, from the observed information matrix (equal to "
                      r"$nI$ here): the profile already pays for not knowing $\beta$.", size=th.SIZE_SMALL,
                      width=4.8),
            kit.prose(r"Its parabola gives the same standard error, $7.45$.", size=th.SIZE_SMALL, width=4.8,
                      color=th.INK_3),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        curve = lplot(ax, g_prof, [1.5, 50], self.color)
        para = lplot(ax, lambda v: -(v - A_HAT) ** 2 / (2 * COV[0, 0]), [0, 50], th.ORANGE, stroke=3)
        peak = Dot(at(ax, A_HAT, 0), radius=0.08, color=self.color)
        with self.narrate(
            "Here is the profile for the shape, measured as a drop below the peak. "
            "Its curvature at the peak is 0.018. "
            "That is exactly the leftover information from the previous slide: one over 55.6. "
            "This is no coincidence. "
            "At the maximum, the curvature of a profile always equals one over the matching diagonal entry of "
            "the inverse observed information matrix, which for the gamma equals the expected one at the peak. "
            "So the profile has already paid for not knowing β, and the parabola fitted at its top gives the "
            "same standard error, 7.45. "
            "But look at how poorly that parabola follows the curve away from the peak."
        ) as t:
            self.play(Create(ax), Create(curve), FadeIn(peak), run_time=1.2)
            t.wait_until("Its curvature")
            self.play(FadeIn(side[0]), run_time=0.8)
            t.wait_until("At the maximum")
            self.play(FadeIn(side[1]), run_time=0.7)
            t.wait_until("So the profile")
            self.play(Create(para), FadeIn(side[2]), run_time=1.2)

    def relative_likelihood(self):
        self.slide("relative-likelihood", "Relative likelihood and a cut-off",
                   book_section="s-how-likelihood-connects-the-chapters-around-it")
        ax = kit.axes([0, 50, 5], [0, 1.1, 0.25], width=6.6, height=3.8, x_numbers=[0, 10, 20, 30, 40, 50],
                      y_numbers=[0, 1], x_label=r"\alpha", y_label=r"R(\alpha)")
        side = VGroup(
            kit.formula(r"R(\alpha) = \exp\{\ell_p(\alpha) - \ell_p(\hat\alpha)\}", size=th.SIZE_MATH_SMALL),
            kit.formula(r"\{\alpha : 2[\ell_p(\hat\alpha) - \ell_p(\alpha)] \le \chi^2_{1,0.05} = 3.84\}",
                        size=th.SIZE_MATH_SMALL),
            kit.prose(r"Drop at most $1.92$, so $R(\alpha) \ge e^{-1.92} = 0.147$.", size=th.SIZE_SMALL,
                      width=5.2),
            kit.prose(r"Wilks' theorem makes this an approximate $95\%$ interval (Optimal tests proves it).",
                      size=th.SIZE_SMALL, width=5.2, color=th.INK_3),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.5)
        self.place(group)
        curve = kit.density(ax, lambda v: float(np.exp(g_prof(v))) if v > 0.6 else 0.0, x_range=[0.6, 50],
                            color=self.color, fill_opacity=0.1)
        cut = DashedLine(ax.c2p(0, np.exp(-CUT)), ax.c2p(50, np.exp(-CUT)), color=th.BAD, stroke_width=2.5)
        ctag = kit.math_label(r"0.147", color=th.BAD).next_to(ax.c2p(50, np.exp(-CUT)), UP, buff=0.08)
        with self.narrate(
            "Exponentiate the drop and you get the relative likelihood: how plausible each shape is compared "
            "with the best one. "
            "It is 1 at the peak and falls towards zero. "
            "A likelihood interval keeps every value whose relative likelihood is above a cut-off. "
            "Which cut-off? "
            "Wilks' theorem says that, at the true value, twice the drop in the profile is approximately "
            "chi-square with one degree of freedom, even with the nuisance parameter profiled out. "
            "The chapter on optimal tests proves it. "
            "So keep the values where twice the drop is at most 3.84, the drop itself at most 1.92, and the "
            "relative likelihood at least 0.147."
        ) as t:
            self.play(Create(ax), FadeIn(side[0]), run_time=1.0)
            self.play(Create(curve.curve), FadeIn(curve.area), run_time=1.2)
            t.wait_until("Wilks' theorem says")
            self.play(FadeIn(side[1]), run_time=0.9)
            t.wait_until("The chapter on optimal")
            self.play(FadeIn(side[3]), run_time=0.6)
            t.wait_until("So keep")
            self.play(Create(cut), FadeIn(ctag), FadeIn(side[2]), run_time=1.0)

    def lr_interval(self):
        self.slide("lr-interval", "The likelihood-ratio interval for the shape",
                   book_section="s-how-likelihood-connects-the-chapters-around-it")
        ax = self._profile_axes(width=8.4, height=3.7)
        gaps = kit.prose(r"$9.7$ below the estimate, $20.6$ above it.", size=th.SIZE_SMALL, width=None,
                         color=th.INK_3)
        gaps.next_to(ax, DOWN, buff=0.15).align_to(ax, RIGHT)
        self.place(VGroup(ax, gaps))
        curve = lplot(ax, g_prof, [1.5, 50], self.color, floor=-3.4)
        cut = DashedLine(at(ax, 0, -CUT), at(ax, 50, -CUT), color=th.BAD, stroke_width=2.5)
        ctag = kit.math_label(r"-1.92", color=th.BAD).next_to(at(ax, 50, -CUT), UP, buff=0.08)
        lo_l = kit.vline(ax, LR_LO, -CUT - ax.y0, color=self.color)
        hi_l = kit.vline(ax, LR_HI, -CUT - ax.y0, color=self.color)
        span = Line(at(ax, LR_LO, -3.9), at(ax, LR_HI, -3.9), color=self.color, stroke_width=8)
        lo_t = kit.math_label("3.37", color=self.color).next_to(at(ax, LR_LO, -3.9), UP, buff=0.12)
        hi_t = kit.math_label("33.6", color=self.color).next_to(at(ax, LR_HI, -3.9), UP, buff=0.12)
        pk = Dot(at(ax, A_HAT, -3.9), radius=0.08, color=th.INK)
        pk_t = kit.math_label(r"\hat\alpha = 13.1", color=th.INK).next_to(pk, UP, buff=0.12)
        with self.narrate(
            "Draw the cut-off on the profile, 1.92 below the peak. "
            "The curve crosses it twice. "
            "Those crossings are the ends of the likelihood-ratio interval: from 3.37 to 33.6. "
            "Every shape inside is supported by the data at least 14.7 percent as well as the best one. "
            "The interval is lopsided. "
            "It reaches 9.7 below the estimate and 20.6 above it, because the curve falls steeply on the left and "
            "slowly on the right."
        ) as t:
            self.play(Create(ax), Create(curve), run_time=1.0)
            self.play(Create(cut), FadeIn(ctag), run_time=0.7)
            t.wait_until("Those crossings")
            self.play(Create(lo_l), Create(hi_l), run_time=0.8)
            self.play(Create(span), FadeIn(lo_t), FadeIn(hi_t), FadeIn(pk), FadeIn(pk_t), run_time=0.9)
            t.wait_until("It reaches")
            self.play(FadeIn(gaps), run_time=0.7)

    def wald_parabola(self):
        self.slide("wald-parabola", "Wald's parabola misses the shape",
                   book_section="s-how-likelihood-connects-the-chapters-around-it")
        ax = lax([-5, 50, 5], -4.5, 0.4, 0.5, width=8.6, height=3.5, x_numbers=[0, 10, 20, 30, 40, 50],
                 x_label=r"\alpha", y_ticks=[0, -2, -4], y_label=r"\ell_p - \ell_{\max}")
        wt = kit.prose(r"Wald: $13.1 \pm 1.96 \times 7.45 = (-1.5,\ 27.7)$", size=th.SIZE_SMALL, width=None,
                       color=th.ORANGE)
        lt = kit.prose(r"Likelihood ratio: $(3.4,\ 33.6)$", size=th.SIZE_SMALL, width=None, color=self.color)
        labs = VGroup(wt, lt).arrange(RIGHT, buff=0.8).next_to(ax, DOWN, buff=0.2)
        self.place(VGroup(ax, labs))
        curve = lplot(ax, g_prof, [1.5, 50], self.color, floor=-3.3)
        para = lplot(ax, lambda v: -(v - A_HAT) ** 2 / (2 * COV[0, 0]), [-5, 50], th.ORANGE, stroke=3, floor=-3.3)
        cut = DashedLine(at(ax, -5, -CUT), at(ax, 50, -CUT), color=th.BAD, stroke_width=2.5)
        zero = DashedLine(at(ax, 0, -4.5), at(ax, 0, 0.4), color=th.BAD, stroke_width=2)
        w_lo, w_hi = A_HAT - Z95 * SE_A, A_HAT + Z95 * SE_A
        wspan = Line(at(ax, w_lo, -3.65), at(ax, w_hi, -3.65), color=th.ORANGE, stroke_width=8)
        lspan = Line(at(ax, LR_LO, -4.1), at(ax, LR_HI, -4.1), color=self.color, stroke_width=8)
        self.add(ax, curve, cut)
        with self.narrate(
            "The Wald interval is the estimate plus or minus 1.96 standard errors. "
            "In picture form, it applies the same 1.92 cut-off to the parabola instead of the curve. "
            "That gives 13.1 plus or minus 14.6, from −1.5 to 27.7. "
            "The lower end is a negative shape, which no gamma distribution has. "
            "The likelihood-ratio interval, from 3.4 to 33.6, stays inside the parameter space and follows the "
            "skew of the curve."
        ) as t:
            t.wait_until("In picture form")
            self.play(Create(para), run_time=1.2)
            t.wait_until("That gives")
            self.play(Create(wspan), FadeIn(wt), run_time=0.9)
            t.wait_until("The lower end")
            self.play(Create(zero), run_time=0.7)
            t.wait_until("The likelihood-ratio interval")
            self.play(Create(lspan), FadeIn(lt), run_time=0.9)

    def skewed_sampling(self):
        self.slide("skewed-sampling", "A skewed curve means a skewed estimator",
                   book_section="s-how-likelihood-connects-the-chapters-around-it")
        r = kit.rng(1442)
        X = r.gamma(13.0, 0.33, size=(10000, 6))
        xb = X.mean(1)
        s = np.log(xb) - np.log(X).mean(1)
        a = 1 / (2 * s)
        for _ in range(30):
            a = a - (np.log(a) - digamma(a) - s) / (1 / a - polygamma(1, a))
        edges = np.arange(0, 80.01, 2.5)
        ax = kit.axes([0, 80, 10], [0, 0.06, 0.01], width=8.2, height=3.6, show_y_axis=False,
                      x_numbers=[0, 10, 20, 30, 40, 50, 60, 70, 80], x_label=r"\hat\alpha")
        side = VGroup(
            kit.prose(r"$10{,}000$ samples of $n = 6$, true $\alpha = 13$.", size=th.SIZE_SMALL, width=3.8),
            kit.prose(r"Median $17.9$, mean $25.6$; $3\%$ lie beyond $80$.", size=th.SIZE_SMALL, width=3.8),
            kit.prose(r"A symmetric $\pm$ interval cannot describe this.", size=th.SIZE_SMALL, width=3.8,
                      color=th.INK_3),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.5)
        self.place(group)
        hist = kit.RunningHistogram(ax, edges, color=self.color, fill_opacity=0.35)
        self.add(hist.bars)
        truth = kit.vline(ax, 13, 0.055, color=th.INK)
        ttag = kit.math_label(r"\alpha = 13", color=th.INK).next_to(ax.c2p(13, 0.055), UR, buff=0.05)
        with self.narrate(
            "The skew in the curve reflects a skew in the estimator itself. "
            "Simulate ten thousand samples of six rainfall totals from a gamma with shape 13, and estimate the "
            "shape each time. "
            "The estimates pile up on the left and trail far to the right. "
            "Their median is 17.9, their mean 25.6, and three percent are beyond 80. "
            "With six observations, the estimator is nowhere near its normal limit. "
            "An interval of the form estimate plus or minus a multiple of the standard error cannot describe "
            "a distribution like this."
        ) as t:
            self.play(Create(ax), FadeIn(side[0]), Create(truth), FadeIn(ttag), run_time=1.0)
            t.wait_until("The estimates pile")
            for c in np.array_split(a, 6):
                hist.add(np.clip(c, 0, 79.99)[c < 80])
                self.play(hist.update(), run_time=0.4)
            t.wait_until("Their median")
            self.play(FadeIn(side[1]), run_time=0.7)
            t.wait_until("An interval of the form")
            self.play(FadeIn(side[2]), run_time=0.7)

    def log_scale(self):
        self.slide("log-scale", "On a log scale the curve is closer to a parabola",
                   book_section="s-how-likelihood-connects-the-chapters-around-it")
        ax = lax([0.5, 4.5, 0.5], -4.5, 0.4, 0.5, width=7.0, height=3.8, x_numbers=[1, 2, 3, 4],
                 x_label=r"\ln\alpha", y_ticks=[0, -2, -4], y_label=r"\ell_p - \ell_{\max}")
        side = VGroup(
            kit.prose(r"$\widehat{\operatorname{SE}}(\ln\hat\alpha) = 7.45/13.08 = 0.570$", size=th.SIZE_SMALL,
                      width=None),
            kit.prose(r"Wald on $\ln\alpha$, back-transformed: $(4.3,\ 40.0)$", size=th.SIZE_SMALL, width=None,
                      color=th.ORANGE),
            kit.prose(r"Likelihood ratio, any scale: $(3.4,\ 33.6)$", size=th.SIZE_SMALL, width=None,
                      color=self.color),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.5)
        self.place(group)
        la = np.log(A_HAT)
        sel = SE_A / A_HAT
        curve = lplot(ax, lambda v: g_prof(np.exp(v)), [0.5, 4.5], self.color)
        para = lplot(ax, lambda v: -(v - la) ** 2 / (2 * sel**2), [0.5, 4.5], th.ORANGE, stroke=3)
        cut = DashedLine(at(ax, 0.5, -CUT), at(ax, 4.5, -CUT), color=th.BAD, stroke_width=2.5)
        with self.narrate(
            "Redraw the same profile against the log of α. "
            "The heights do not change; the horizontal axis is stretched unevenly, and on this scale the curve "
            "is closer to a parabola, though still lopsided. "
            "The delta method, coming up shortly, gives the standard error of log α hat as 7.45 over 13.08, "
            "about 0.57. "
            "A Wald interval on this scale, transformed back, runs from 4.3 to 40. "
            "Its lower end is much nearer the likelihood-ratio interval than the raw Wald interval was, but its "
            "upper end overshoots. "
            "The likelihood-ratio interval needs no such choice. "
            "It reads its endpoints off the curve, and relabelling the axis cannot move them."
        ) as t:
            self.play(Create(ax), Create(curve), Create(cut), run_time=1.2)
            t.wait_until("The delta method")
            self.play(Create(para), FadeIn(side[0]), run_time=1.0)
            t.wait_until("A Wald interval on this")
            self.play(FadeIn(side[1]), run_time=0.7)
            t.wait_until("The likelihood-ratio interval needs")
            self.play(FadeIn(side[2]), run_time=0.7)

    def coverage(self):
        self.slide("coverage", "Both are approximations",
                   book_section="s-how-likelihood-connects-the-chapters-around-it")
        tab = kit.table(
            [
                ["Wald", r"$97.2\%$", r"$95.8\%$"],
                ["Wald on $\\ln\\alpha$", r"$86.3\%$", r"$93.0\%$"],
                ["likelihood ratio", r"$90.7\%$", r"$94.1\%$"],
            ],
            header=["nominal $95\\%$ interval", "$n = 6$", "$n = 30$"],
            align=["l", "r", "r"], size=th.SIZE_SMALL,
        )
        notes = kit.bullets([
            r"At $n = 6$ the Wald interval reaches below zero in every one of $10{,}000$ samples.",
            r"No method is exact here; all improve as $n$ grows.",
            r"The likelihood-ratio interval respects the parameter space and every reparameterisation.",
        ], size=th.SIZE_SMALL, width=10.5, marker_color=self.color)
        col = VGroup(tab, notes).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.narrate(
            "How often does each interval catch the true shape? "
            "Simulate with shape 13 and count. "
            "With six observations the Wald interval catches it 97 percent of the time, but only because it is "
            "absurdly wide: in every one of ten thousand samples it reached below zero. "
            "The log-scale Wald interval catches it 86 percent of the time, and the likelihood-ratio interval "
            "91 percent. "
            "With thirty observations all three move towards 95. "
            "So none of these intervals is exact with six observations. "
            "The log scale helps, but at six observations the curve is still not a parabola on it, which is "
            "why the log-scale Wald interval falls short. "
            "The case for the likelihood-ratio interval is not perfect coverage. "
            "It is that the interval respects the parameter space and gives the same answer in any "
            "parameterisation."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.6)
            t.wait_until("With six observations the Wald")
            self.play(FadeIn(VGroup(*tab.cells[1][:2])), FadeIn(notes[0], shift=RIGHT * 0.15), run_time=0.8)
            t.wait_until("The log-scale Wald")
            self.play(FadeIn(VGroup(*tab.cells[2][:2])), FadeIn(VGroup(*tab.cells[3][:2])), run_time=0.8)
            t.wait_until("With thirty")
            self.play(*[FadeIn(r[2]) for r in tab.cells[1:]], run_time=0.8)
            t.wait_until("So none")
            self.play(FadeIn(notes[1], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("It is that")
            self.play(FadeIn(notes[2], shift=RIGHT * 0.15), run_time=0.6)

    def profile_caveat(self):
        self.slide("profile-caveat", "When profiling misleads",
                   book_section="s-neyman-scott-repaired-marginal-and-conditional-likelihood")
        box = kit.callout(
            "warning",
            r"A profile treats the best-fitting nuisance value as if it were known. With one or two nuisance "
            r"parameters and a moderate sample, that costs little. When the number of nuisance parameters grows "
            r"with $n$, as in Neyman and Scott's paired means, the profile peaks in the wrong place and its "
            r"intervals are too narrow.",
            self.tier, title="Profiles ignore the uncertainty in the nuisance fit", width=11.5, size=th.SIZE_SMALL,
        )
        fix = kit.prose(r"Remedies: conditional, marginal, or modified profile likelihoods (postgraduate pages).",
                        size=th.SIZE_SMALL, width=None, color=th.INK_3)
        col = VGroup(box, fix).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "One caution before moving on. "
            "A profile plugs in the best-fitting nuisance value at each α as though it were known. "
            "With one nuisance parameter and a moderate sample, that is a small error. "
            "When the number of nuisance parameters grows with the sample, as in Neyman and Scott's example of "
            "pairs with their own means, the profile peaks in the wrong place, and its intervals are too "
            "narrow. "
            "The postgraduate pages show conditional, marginal, and modified profile likelihoods that repair this."
        ) as t:
            self.play(FadeIn(box, shift=UP * 0.1), run_time=1.0)
            t.wait_until("The postgraduate pages")
            self.play(FadeIn(fix), run_time=0.7)

    # Functions of the parameters ---------------------------------------------

    def plug_in(self):
        self.slide("plug-in", "Any function of the parameters: plug in",
                   book_section="s-invariance-of-the-maximum-likelihood-estimate")
        tab = kit.table(
            [
                [r"mean rainfall", r"$\mu = \alpha\beta$", r"$\hat\alpha\hat\beta = \bar x = 4.23$ mm"],
                [r"coefficient of variation", r"$\mathrm{CV} = \sqrt{\alpha\beta^2}/(\alpha\beta) = 1/\sqrt\alpha$",
                 r"$1/\sqrt{13.08} = 0.277$"],
            ],
            header=["quantity", r"$g(\alpha,\beta)$", "estimate"],
            align=["l", "l", "l"], size=th.SIZE_SMALL,
        )
        f = kit.formula(r"\widehat{g(\theta)} = g(\hat\theta)", size=th.SIZE_MATH)
        q = kit.prose(r"\textit{The estimate is free. Its standard error is not.}", size=th.SIZE_BODY,
                      width=None, color=th.INK_3)
        col = VGroup(f, tab, q).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.narrate(
            "Often the parameters are not what you want to report. "
            "A hydrologist may care about the mean rainfall, α times β, or about how variable rainfall is "
            "relative to its mean. "
            "That is the coefficient of variation, the standard deviation over the mean, which for a gamma is one "
            "over the square root of α. "
            "Invariance says the maximum likelihood estimate of any function is the function of the estimates. "
            "So the mean is estimated by x̄, 4.23 millimetres, and the coefficient of variation by 0.277. "
            "The estimate comes for free. "
            "Its standard error needs one more step."
        ) as t:
            self.play(Write(f), run_time=0.9)
            t.wait_until("A hydrologist")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(VGroup(*tab.cells[1][:2])),
                      run_time=0.8)
            t.wait_until("That is the coefficient")
            self.play(FadeIn(VGroup(*tab.cells[2][:2])), run_time=0.7)
            t.wait_until("So the mean")
            self.play(FadeIn(tab.cells[1][2]), FadeIn(tab.cells[2][2]), run_time=0.8)
            t.wait_until("The estimate comes")
            self.play(FadeIn(q), run_time=0.6)

    def delta_tangent(self):
        self.slide("delta-tangent", "The delta method: replace g by its tangent",
                   book_section="s-why-the-variance-is-one-over-the-total-information")
        ax = kit.axes([0, 30, 5], [0.1, 0.5, 0.1], width=6.6, height=4.0, x_numbers=[0, 10, 20, 30],
                      x_label=r"\alpha", y_label=r"1/\sqrt{\alpha}")
        ax.remove(ax.number_labels)
        nums = VGroup(*[kit.math_label(f"{v}", size=th.SIZE_LABEL - 2).next_to(ax.c2p(v, 0.1), DOWN, buff=0.16)
                        for v in [0, 10, 20, 30]])
        nums.add(*[kit.math_label(f"{v:.1f}", size=th.SIZE_LABEL - 2).next_to(ax.c2p(0, v), LEFT, buff=0.14)
                   for v in [0.2, 0.3, 0.4, 0.5]])
        ax.add(nums)
        side = VGroup(
            kit.formula(r"g(\hat\theta) - g(\theta) \approx g'(\theta)\,(\hat\theta - \theta)",
                        size=th.SIZE_MATH_SMALL),
            kit.formula(r"\widehat{\operatorname{SE}}\big(g(\hat\theta)\big) = |g'(\hat\theta)|\,"
                        r"\widehat{\operatorname{SE}}(\hat\theta)", size=th.SIZE_MATH_SMALL),
            kit.prose(r"Needs $g$ differentiable with $g'(\theta) \ne 0$, and $\hat\theta$ near-normal.",
                      size=th.SIZE_SMALL, width=4.8, color=th.INK_3),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        g = lambda v: 1 / np.sqrt(v)
        gp = -0.5 * A_HAT**-1.5
        curve = ax.plot(g, x_range=[4.5, 30, 0.05], color=self.color, stroke_width=th.STROKE_CURVE)
        tan = ax.plot(lambda v: g(A_HAT) + gp * (v - A_HAT), x_range=[2, 28, 0.1], color=th.ORANGE, stroke_width=3)
        a1, a2 = A_HAT - SE_A, A_HAT + SE_A
        band = Line(ax.c2p(a1, 0.1), ax.c2p(a2, 0.1), color=th.INK, stroke_width=8)
        btag = kit.math_label(r"\hat\alpha \pm \widehat{\operatorname{SE}}", color=th.INK).next_to(
            band, UP, buff=0.1)
        def drops(f, col):
            out = VGroup()
            for a in (a1, a2):
                out.add(DashedLine(ax.c2p(a, 0.1), ax.c2p(a, f(a)), color=col, stroke_width=2))
                out.add(DashedLine(ax.c2p(a, f(a)), ax.c2p(0, f(a)), color=col, stroke_width=2))
            return out
        dc = drops(g, self.color)
        dt = drops(lambda v: g(A_HAT) + gp * (v - A_HAT), th.ORANGE)
        yc = Line(ax.c2p(0, g(a2)), ax.c2p(0, g(a1)), color=self.color, stroke_width=8).shift(RIGHT * 0.12)
        yt = Line(ax.c2p(0, g(A_HAT) - gp * SE_A * -1), ax.c2p(0, g(A_HAT) + gp * SE_A * -1), color=th.ORANGE,
                  stroke_width=8).shift(RIGHT * 0.26)
        with self.narrate(
            "The delta method gets a standard error by replacing the function with its tangent line at the "
            "estimate. "
            "Here the function is one over root α. "
            "Take a band one standard error either side of α hat, from 5.6 to 20.5. "
            "Pass it through the tangent line, and you get a symmetric band whose half-width is the slope times "
            "the standard error. "
            "That is the delta method's answer. "
            "Pass the same band through the curve itself, and the image is lopsided, from 0.22 to 0.42. "
            "The tangent is a good stand-in only when the band is narrow enough for the curve to look straight "
            "across it."
        ) as t:
            self.play(Create(ax), Create(curve), run_time=1.0)
            t.wait_until("Take a band")
            self.play(Create(band), FadeIn(btag), run_time=0.8)
            t.wait_until("Pass it through the tangent")
            self.play(Create(tan), Create(dt), Create(yt), FadeIn(side[0]), run_time=1.4)
            t.wait_until("That is the delta")
            self.play(FadeIn(side[1]), run_time=0.8)
            t.wait_until("Pass the same band")
            self.play(Create(dc), Create(yc), run_time=1.2)
            t.wait_until("The tangent is a good")
            self.play(FadeIn(side[2]), run_time=0.7)

    def delta_cv(self):
        self.slide("delta-cv", "A standard error for the coefficient of variation",
                   book_section="s-why-the-variance-is-one-over-the-total-information")
        d = kit.Derivation([
            r"g(\alpha) &= \alpha^{-1/2}, \qquad g'(\alpha) = -\tfrac12\,\alpha^{-3/2}",
            r"|g'(\hat\alpha)| &= \tfrac12 \times 13.08^{-3/2} = 0.0106",
            r"\widehat{\operatorname{SE}}(\widehat{\mathrm{CV}}) &= 0.0106 \times 7.45 = 0.079",
            r"\widehat{\mathrm{CV}} \pm 1.96\,\widehat{\operatorname{SE}} &= 0.277 \pm 0.155 = (0.12,\ 0.43)",
        ])
        self.place(d)
        with self.narrate(
            "Apply it to the coefficient of variation. "
            "The function is α to the minus one half, and its derivative is minus one half times α to the minus "
            "three halves. "
            "At α hat, 13.08, the size of that derivative is 0.0106. "
            "Multiply by the standard error of α hat, 7.45, and the coefficient of variation has a standard "
            "error of about 0.079. "
            "The Wald interval built from it is 0.277 plus or minus 0.155: from 0.12 to 0.43. "
            "Keep that interval in mind; the worked example compares it with the likelihood-ratio one."
        ) as t:
            self.play(d.show(0), run_time=1.0)
            t.wait_until("At α hat")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("Multiply by")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("The Wald interval built")
            self.play(d.show(3), run_time=1.0)

    def delta_gradient(self):
        self.slide("delta-gradient", "Several parameters: use the gradient",
                   book_section="s-why-the-variance-is-one-over-the-total-information")
        f = kit.formula(r"\operatorname{Var}\big(g(\hat\theta)\big) \approx \nabla g^\top (nI)^{-1} \nabla g",
                        size=th.SIZE_MATH_SMALL)
        d = kit.Derivation([
            r"\mu = \alpha\beta, \quad \nabla\mu &= (\beta,\ \alpha) = (0.324,\ 13.08)",
            r"\operatorname{Var}(\hat\mu) &\approx \beta^2\,\operatorname{Var}(\hat\alpha) + \alpha^2\,"
            r"\operatorname{Var}(\hat\beta) + 2\alpha\beta\,\operatorname{Cov}(\hat\alpha,\hat\beta)",
            r"&= 5.83 + 6.05 - 11.65 = 0.228",
            r"\widehat{\operatorname{SE}}(\hat\mu) &= \sqrt{0.228} = 0.478",
        ])
        note = kit.prose(r"Drop the covariance and you would report $\sqrt{11.88} = 3.45$: seven times too large.",
                         size=th.SIZE_SMALL, width=None, color=th.BAD)
        col = VGroup(f, d, note).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "With several parameters, the derivative becomes a gradient, and the variance is the gradient "
            "sandwiched around the inverse information matrix. "
            "For the mean, α times β, the gradient is β and α. "
            "Expanding gives three terms: two variances and a covariance. "
            "The two variance terms are 5.83 and 6.05. "
            "The covariance term is minus 11.65, and it cancels almost all of them, leaving 0.228. "
            "The standard error is 0.478, the same answer the orthogonal parameterisation gave. "
            "Forget the covariance and you would report 3.45, seven times too large. "
            "The off-diagonal entries of the inverse are not optional."
        ) as t:
            self.play(Write(f), run_time=1.2)
            t.wait_until("For the mean")
            self.play(d.show(0), run_time=0.9)
            t.wait_until("Expanding gives")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("The covariance term")
            self.play(d.show(2), run_time=0.9)
            t.wait_until("The standard error is 0.478")
            self.play(d.show(3), run_time=0.8)
            t.wait_until("Forget the covariance")
            self.play(FadeIn(note), run_time=0.7)

    def endpoints(self):
        self.slide("endpoints", "Likelihood intervals carry over; Wald intervals do not",
                   book_section="s-invariance-of-the-maximum-likelihood-estimate")
        d = kit.Derivation([
            r"\alpha \in (3.37,\ 33.6) &\iff 1/\sqrt\alpha \in (1/\sqrt{33.6},\ 1/\sqrt{3.37})",
            r"&\iff \mathrm{CV} \in (0.172,\ 0.545)",
        ])
        notes = kit.bullets([
            r"The relative likelihood of a CV value equals that of the matching $\alpha$: same curve, relabelled.",
            r"So the likelihood-ratio interval for any monotone function of the parameter of interest is that "
            r"function applied to its interval.",
            r"A Wald interval depends on the scale the delta method used.",
        ], size=th.SIZE_SMALL, width=10.8, marker_color=self.color)
        col = VGroup(d, notes).arrange(DOWN, buff=0.6, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "The likelihood-ratio interval needs no delta method at all. "
            "The coefficient of variation is a decreasing function of α, so a value of the coefficient has "
            "exactly the relative likelihood of the α it came from. "
            "The curve is the same; only the axis labels change. "
            "So the interval for the coefficient is the interval for α, transformed: one over root 33.6 to one "
            "over root 3.37, which is 0.172 to 0.545. "
            "This works for any monotone function. "
            "A Wald interval has no such property: its answer depends on which scale you applied the delta "
            "method on."
        ) as t:
            self.play(d.show(0), run_time=1.2)
            t.wait_until("The coefficient of variation is a decreasing")
            self.play(FadeIn(notes[0], shift=RIGHT * 0.15), run_time=0.7)
            t.wait_until("So the interval for the coefficient")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("This works")
            self.play(FadeIn(notes[1], shift=RIGHT * 0.15), run_time=0.7)
            t.wait_until("A Wald interval has")
            self.play(FadeIn(notes[2], shift=RIGHT * 0.15), run_time=0.7)

    # Worked example ----------------------------------------------------------

    def worked_question(self):
        self.slide("worked-question", "Worked example: how variable is the rainfall?", book_section="s-a-worked-example")
        q = kit.callout(
            "example",
            r"A hydrologist has six daily rainfall totals, $3.2,\ 5.1,\ 2.8,\ 6.4,\ 4.0,\ 3.9$ mm, and a gamma "
            r"model. She wants the coefficient of variation, $\mathrm{CV} = 1/\sqrt\alpha$, with a $95\%$ interval.",
            self.tier, width=11.5, size=th.SIZE_SMALL,
        )
        steps = kit.bullets([
            r"Fit $(\alpha, \beta)$ by Newton's method and check it is the maximum.",
            r"Get the standard error of $\hat\alpha$ from the inverse information matrix.",
            r"Build a delta-method interval and a likelihood-ratio interval for the CV.",
            r"Decide what to report, and say what it means.",
        ], size=th.SIZE_SMALL, width=11.0, marker_color=self.color)
        col = VGroup(q, steps).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Here is a worked example that uses every thread. "
            "A hydrologist has the six rainfall totals and a gamma model. "
            "She wants to know how variable the rainfall is relative to its level: the coefficient of variation, "
            "one over root α, with a 95 percent interval. "
            "There are four steps. "
            "Fit the model and check the fit. "
            "Get a standard error that accounts for the unknown scale. "
            "Build two intervals and compare them. "
            "Then decide what to report."
        ) as t:
            self.play(FadeIn(q, shift=UP * 0.1), run_time=1.0)
            for row, frag in zip(steps, ["Fit the model", "Get a standard", "Build two", "Then decide"]):
                t.wait_until(frag)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.6)

    def worked_fit(self):
        self.slide("worked-fit", "Steps 1 and 2: fit, check, and invert", book_section="s-a-worked-example")
        rows = kit.bullets([
            r"$s = 0.0387 > 0$, so $\ln\alpha - \psi(\alpha) = s$ has exactly one root.",
            r"Newton from $12.91$: $\hat\alpha = 13.08$, $\hat\beta = 0.324$.",
            r"Observed information matrix: positive diagonal, determinant $13.5 > 0$, so a maximum.",
            r"$\widehat{\operatorname{SE}}(\hat\alpha) = \sqrt{55.6} = 7.45$, from the inverse, not $1.45$.",
        ], size=th.SIZE_SMALL, width=11.5, marker_color=self.color)
        self.place(rows)
        with self.narrate(
            "Step one. "
            "The statistic s is 0.0387, which is positive, so the shape equation has exactly one root, and "
            "there is no risk of finding the wrong peak. "
            "Newton's method from 12.91 gives α hat equal to 13.08 and β hat equal to 0.324. "
            "To confirm a maximum, check the observed information matrix: positive diagonal, positive "
            "determinant, 13.5, "
            "so the log-likelihood curves downward in every direction. "
            "Step two. "
            "The standard error of α hat comes from the inverse matrix: 7.45, not the 1.45 you would get by "
            "pretending the scale were known."
        ) as t:
            for row, frag in zip(rows, ["The statistic s", "Newton's method from", "To confirm", "The standard"]):
                t.wait_until(frag)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.6)

    def worked_intervals(self):
        self.slide("worked-intervals", "Step 3: two intervals for the coefficient", book_section="s-a-worked-example")
        line = NumberLine(x_range=[0, 0.6, 0.1], length=10.5, color=th.INK_3, include_numbers=False,
                          stroke_width=th.STROKE_AXIS)
        nums = VGroup(*[kit.math_label(f"{v:.1f}", size=th.SIZE_LABEL - 2).next_to(line.n2p(v), DOWN, buff=0.18)
                        for v in [0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6]])
        cap = kit.math_label(r"\mathrm{CV}", color=th.INK_3).next_to(line.n2p(0.6), DOWN, buff=0.55)
        cv = 1 / np.sqrt(A_HAT)
        sec = 0.5 * A_HAT**-1.5 * SE_A
        w = (cv - Z95 * sec, cv + Z95 * sec)
        lr = (1 / np.sqrt(LR_HI), 1 / np.sqrt(LR_LO))

        def bar(span, y, col, text):
            b = Line(line.n2p(span[0]) + UP * y, line.n2p(span[1]) + UP * y, color=col, stroke_width=9)
            caps = VGroup(*[Line(line.n2p(v) + UP * (y - 0.15), line.n2p(v) + UP * (y + 0.15), color=col,
                                 stroke_width=3) for v in span])
            lab = kit.prose(text, size=th.SIZE_SMALL, width=None, color=col)
            lab.next_to(b, UP, buff=0.15)
            return VGroup(b, caps, lab)

        wb = bar(w, 2.4, th.ORANGE, r"delta-method Wald: $(0.12,\ 0.43)$")
        lb = bar(lr, 1.1, self.color, r"likelihood ratio: $(0.17,\ 0.54)$")
        pt = VGroup(DashedLine(line.n2p(cv), line.n2p(cv) + UP * 0.95, color=th.INK, stroke_width=2),
                    Dot(line.n2p(cv) + UP * 1.1, radius=0.09, color=th.INK),
                    Dot(line.n2p(cv) + UP * 2.4, radius=0.09, color=th.INK))
        pl = kit.math_label(r"\widehat{\mathrm{CV}} = 0.277", color=th.INK).next_to(
            line.n2p(cv) + UP * 0.45, RIGHT, buff=0.12)
        group = VGroup(line, nums, cap, wb, lb, pt, pl)
        self.place(group)
        with self.narrate(
            "Step three: two intervals for the coefficient of variation. "
            "The delta-method Wald interval is symmetric about 0.277, from 0.12 to 0.43. "
            "The likelihood-ratio interval comes from transforming the shape interval: from 0.17 to 0.54. "
            "They disagree at both ends. "
            "It reaches 0.104 below the estimate and 0.268 above it. "
            "On this scale the likelihood is skewed the other way: one over root α squeezes the long tail at "
            "large α into a short stretch near 0.17, and stretches the steep side at small α out to 0.54."
        ) as t:
            self.play(Create(line), FadeIn(nums), FadeIn(cap), Create(pt), FadeIn(pl), run_time=1.0)
            t.wait_until("The delta-method")
            self.play(FadeIn(wb), run_time=0.8)
            t.wait_until("The likelihood-ratio interval comes")
            self.play(FadeIn(lb), run_time=0.8)

    def worked_report(self):
        self.slide("worked-report", "Step 4: what to report", book_section="s-a-worked-example")
        box = kit.callout(
            "result",
            r"Coefficient of variation $0.28$, $95\%$ likelihood-ratio interval $0.17$ to $0.54$. The daily "
            r"standard deviation is somewhere between about a sixth and a half of the mean.",
            self.tier, title="Report", width=11.5, size=th.SIZE_SMALL,
        )
        notes = kit.bullets([
            r"The mean is far better determined: $4.23 \pm 1.96 \times 0.478$, about $3.3$ to $5.2$ mm.",
            r"Six days say a lot about the level of rainfall and little about its variability.",
        ], size=th.SIZE_SMALL, width=11.0, marker_color=self.color)
        col = VGroup(box, notes).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Step four. "
            "Report the coefficient of variation as 0.28, with a likelihood-ratio interval from 0.17 to 0.54. "
            "The likelihood-ratio interval is the better choice here: the shape's likelihood is skewed, and this "
            "interval does not depend on the scale you happened to work on. "
            "In words, the daily standard deviation is somewhere between about a sixth and a half of the mean. "
            "Compare the mean itself, which is orthogonal to the shape and close to normal: 4.23 millimetres, "
            "with an interval from about 3.3 to 5.2. "
            "Six days of data say a lot about the level of rainfall and little about its variability."
        ) as t:
            self.play(FadeIn(box, shift=UP * 0.1), run_time=1.0)
            t.wait_until("Compare the mean")
            self.play(FadeIn(notes[0], shift=RIGHT * 0.15), run_time=0.7)
            t.wait_until("Six days")
            self.play(FadeIn(notes[1], shift=RIGHT * 0.15), run_time=0.7)

    def checklist(self):
        self.slide("checklist", "A checklist for fitting by likelihood",
                   book_section="s-how-likelihood-connects-the-chapters-around-it")
        rows = kit.bullets([
            r"Try several starting values; use scoring or checked steps far out, Newton near the peak.",
            r"Confirm the score is zero and $J(\hat\theta)$ is positive definite.",
            r"Report standard errors from the observed information.",
            r"With nuisance parameters, invert the whole matrix; never take reciprocals of the diagonal.",
            r"For a skewed likelihood, prefer a profile-likelihood interval.",
            r"For a function $g(\theta)$: plug in; delta method on a scale where $\ell$ is closer to a parabola, "
            r"or transform the likelihood interval, and prefer it when they disagree.",
        ], size=th.SIZE_SMALL, width=11.6, marker_color=self.color, buff=0.28)
        self.place(rows)
        with self.narrate(
            "Here is the practice in six lines. "
            "Try several starting values, and use scoring or ascent-checked steps far from the peak, with Newton "
            "to finish. "
            "Confirm the score is zero and the observed information matrix is positive definite. "
            "Report standard errors from the observed information. "
            "With nuisance parameters, invert the whole matrix, never the diagonal entries one at a time. "
            "When the likelihood is skewed, prefer a profile-likelihood interval. "
            "For a function of the parameters, plug in the estimates, and either use the delta method on a "
            "scale where the likelihood is closer to a parabola, or transform the likelihood interval, and "
            "prefer the likelihood interval when the two disagree."
        ) as t:
            for row, frag in zip(rows, ["Try several", "Confirm the score", "Report standard", "With nuisance",
                                        "When the likelihood", "For a function"]):
                t.wait_until(frag)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.6)
