"""Chapter 23, postgraduate tier: the exponential dispersion family and GLM theory.

Teaches from content/chapters/23-generalised-linear-models/postgrad.md.
The illustrations reuse the undergraduate tier's four observations,
x = (-1, 0, 1, 2). Numbers (checked with numpy/scipy):
- y = (0, 1, 0, 1): logistic MLE (-0.454, 0.908), log-likelihood -2.3475;
  at beta_1 = 0 the profile log-likelihood is 4 ln(1/2) = -2.7726. Standard
  error of beta-hat_1 is 1.0852 (profile curvature 0.849 = 1/1.0852^2).
  Testing beta_1 = 0: Wald 0.700, score 0.800, likelihood ratio 0.850
  (p-values 0.403, 0.371, 0.356); chi^2_{1, 0.05} = 3.841.
- Probit link, same data, from (0, 0): Fisher scoring slopes 0.501, 0.578,
  0.589, 0.591; Newton slopes 0.501, 0.588, 0.591, 0.591. Both reach
  (-0.295, 0.591).
- y = (0, 0, 1, 1), separated at x = 0.5. Along beta = (-s/2, s) the
  log-likelihood is -2.773, -1.351, -0.724, -0.425, -0.259 at s = 0..4,
  rising towards 0. Firth's penalised log-likelihood l + (1/2) log det I
  peaks at s = 1.310 (value -1.560); the full two-parameter Firth fit is
  (-0.655, 1.310), on that line.
- Quasi-likelihood (seed 2321): n = 100, x evenly spaced on [0, 1],
  Y = 3 Poisson(mu/3) with mu = exp(1 + x), so Var(Y) = 3 mu; 4000 fits.
  Slope mean 1.003; empirical sd 0.280; Poisson standard error 0.163;
  quasi-Poisson standard error 0.283; mean phi-hat 3.01; 95% interval
  coverage 75% (Poisson) and 95% (quasi).
"""

from manim import *
from scipy import optimize, stats
from scipy.special import expit

import kit
from kit import theme as th

XS = np.array([-1.0, 0.0, 1.0, 2.0])
XMAT = np.column_stack([np.ones(4), XS])
Y_OK = np.array([0.0, 1.0, 0.0, 1.0])
Y_SEP = np.array([0.0, 0.0, 1.0, 1.0])


def loglik(b, y):
    eta = XMAT @ b
    return float((y * eta - np.logaddexp(0, eta)).sum())


def profile(b1, y=Y_OK):
    res = optimize.minimize_scalar(lambda b0: -loglik(np.array([b0, b1]), y))
    return -res.fun


def info(b):
    p = expit(XMAT @ b)
    return XMAT.T @ ((p * (1 - p))[:, None] * XMAT)


def sep_ll(s):
    return loglik(np.array([-0.5 * s, s]), Y_SEP)


def firth_ll(s):
    b = np.array([-0.5 * s, s])
    return sep_ll(s) + 0.5 * float(np.log(np.linalg.det(info(b))))


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "Generalised linear models, as one family. What do you do when the response is a count, or a yes "
                "or no?"
            )
        )
        self.one_family()
        self.family()
        self.members()
        self.concavity()
        self.fisher_scoring()
        self.three_tests()
        self.deviance_lr()
        self.separation()
        self.firth()
        self.quasi()
        self.conditions()
        self.closing_slide(
            [
                r"$f(y\mid\theta,\phi) = \exp\{(y\theta - b(\theta))/a(\phi) + c(y,\phi)\}$; "
                r"$\operatorname{Var}(Y) = a(\phi)V(\mu)$.",
                r"Canonical link: concave log-likelihood, and Fisher scoring is Newton is IRLS.",
                r"Wald, score, and LR share one $\chi^2$ limit; the deviance difference is the LR.",
                r"Concavity gives uniqueness, not existence: separation, and Firth.",
            ],
            narration=(
                "Here is what to keep. Every generalised linear model is a member of one exponential dispersion "
                "family, and inherits its mean-variance relationship from it. "
                "Under the canonical link the log-likelihood is concave, and Fisher scoring, Newton's method, and "
                "reweighted least squares are one algorithm. "
                "Wald, score, and likelihood ratio tests share one chi-square limit, and the deviance difference is "
                "the likelihood ratio. "
                "And concavity gives uniqueness, never existence: separation breaks existence, and Firth's penalty "
                "restores it. "
                "The next chapter asks what to do when you would rather not name a distribution at all."
            ),
            stepping_up=(
                r"The research lecture lets $p$ grow with $n$, where the logistic MLE is biased and the classical "
                r"$\chi^2$ limits fail."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def one_family(self):
        self.slide("one-family", "Two stories, one family", book_section="s-what-you-already-know")
        c1 = kit.callout("note", kit.formula(r"U = X^\top(\mathbf y - \mathbf p)", size=th.SIZE_MATH_SMALL),
                         self.tier, title="Logistic regression", width=5.2)
        c2 = kit.callout("note", kit.formula(r"U = X^\top(\mathbf y - \boldsymbol\mu)", size=th.SIZE_MATH_SMALL),
                         self.tier, title="Poisson regression", width=5.2)
        pair = VGroup(c1, c2).arrange(RIGHT, buff=0.7, aligned_edge=UP)
        fam = kit.callout("result", r"Both are members of one \textbf{exponential dispersion family}. Every "
                          r"property proved for the family holds for each member at once.", self.tier,
                          width=11.0, size=th.SIZE_SMALL)
        catch = kit.prose(r"And one condition the informal story missed: a concave log-likelihood need not have a "
                          r"maximum.", size=th.SIZE_SMALL, color=th.BAD, width=11.0)
        arrows = VGroup(Arrow(c1.get_bottom(), c1.get_bottom() + DOWN * 0.6 + RIGHT * 1.0, buff=0.1,
                              color=th.INK_4, stroke_width=3),
                        Arrow(c2.get_bottom(), c2.get_bottom() + DOWN * 0.6 + LEFT * 1.0, buff=0.1,
                              color=th.INK_4, stroke_width=3))
        col = VGroup(VGroup(pair, arrows), fam, catch).arrange(DOWN, buff=0.35)
        self.place(col)
        arrows[0].put_start_and_end_on(c1.get_bottom() + DOWN * 0.08, fam.get_top() + LEFT * 2.0 + UP * 0.08)
        arrows[1].put_start_and_end_on(c2.get_bottom() + DOWN * 0.08, fam.get_top() + RIGHT * 2.0 + UP * 0.08)
        with self.narrate(
            "The undergraduate lecture told logistic and Poisson regression as two stories that happened to share "
            "a score equation. "
            "This lecture gives the reason they share it. "
            "Both belong to one exponential dispersion family, and every property proved for that family, the "
            "score, the concavity, the asymptotics, applies to every member at once. "
            "The unification also attaches a condition the informal story missed. "
            "A concave log-likelihood is not the same as a log-likelihood with a maximum."
        ) as t:
            self.play(FadeIn(c1, shift=UP * 0.1), FadeIn(c2, shift=UP * 0.1), run_time=1.0)
            t.wait_until("Both belong")
            self.play(GrowArrow(arrows[0]), GrowArrow(arrows[1]), FadeIn(fam, shift=UP * 0.1), run_time=1.2)
            t.wait_until("A concave log-likelihood")
            self.play(FadeIn(catch), run_time=0.8)

    def family(self):
        self.slide("dispersion-family", "The exponential dispersion family",
                   book_section="s-the-exponential-dispersion-family")
        f = kit.formula(r"f(y \mid \theta, \phi) = \exp\left\{\frac{y\theta - b(\theta)}{a(\phi)} + c(y,\phi)\right\}",
                        size=th.SIZE_MATH)
        names = kit.prose(r"$\theta$: natural parameter. \quad $\phi$: dispersion parameter.", size=th.SIZE_SMALL,
                          color=th.INK_3, width=None)
        d = kit.Derivation(
            [
                r"\frac{d}{d\theta}\int f\,dy = 0 &\implies \mathbb{E}[Y] = b'(\theta)",
                r"\frac{d^2}{d\theta^2}\int f\,dy = 0 &\implies \operatorname{Var}(Y) = b''(\theta)\,a(\phi)",
                r"\mu = b'(\theta),\quad V(\mu) = b''(\theta(\mu)) &\implies \operatorname{Var}(Y) = a(\phi)V(\mu)",
            ],
            size=th.SIZE_MATH_SMALL - 2,
            buff=0.45,
        )
        col = VGroup(f, names, d).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "A response belongs to an exponential dispersion family if its density has this form. "
            "Theta is the natural parameter, and phi is the dispersion parameter. "
            "Differentiate the identity that the density integrates to 1 once with respect to theta, and the mean "
            "is b prime of theta. "
            "Differentiate twice, and the variance is b double prime of theta, times a of phi. "
            "Write mu for the mean, invert to get theta as a function of mu, and define the variance function V of "
            "mu. "
            "Every generalised linear model inherits this mean-variance relationship from its family."
        ) as t:
            self.play(Write(f), run_time=1.6)
            t.wait_until("Theta is the natural")
            self.play(FadeIn(names), run_time=0.7)
            t.wait_until("Differentiate the identity")
            self.play(d.show(0), run_time=1.2)
            t.wait_until("Differentiate twice")
            self.play(d.show(1), run_time=1.2)
            t.wait_until("Write mu for")
            self.play(d.show(2), run_time=1.2)

    def members(self):
        self.slide("members", "Three members, three variance functions",
                   book_section="s-the-exponential-dispersion-family")
        rows = [
            ["Bernoulli", r"$\mu(1-\mu)$", "$1$", r"$\ln\frac{\mu}{1-\mu}$"],
            ["Poisson", r"$\mu$", "$1$", r"$\ln\mu$"],
            ["Gaussian", "$1$", r"$\sigma^2$", r"$\mu$"],
        ]
        tab = kit.table(rows, header=["Family", r"$V(\mu)$", r"$a(\phi)$", "canonical link"],
                        align=["l", "c", "c", "c"], size=th.SIZE_SMALL, row_gap=0.32)
        canon = kit.prose(r"Canonical link: $g = (b')^{-1}$, so $\eta = \theta$.", size=th.SIZE_SMALL,
                          color=self.color, width=None)
        left = VGroup(tab, canon).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        ax = kit.axes([0, 2, 0.5], [0, 2, 0.5], width=4.6, height=3.6, x_numbers=[0, 1, 2], y_numbers=[0, 1, 2],
                      x_label=r"\mu", y_label=r"V(\mu)")
        cols = [self.colors[1], self.color, self.colors[2]]
        bern = ax.plot(lambda m: m * (1 - m), x_range=[0, 1], color=cols[0], stroke_width=4)
        pois = ax.plot(lambda m: m, x_range=[0, 2], color=cols[1], stroke_width=4)
        gaus = ax.plot(lambda m: 1.0, x_range=[0, 2], color=cols[2], stroke_width=4)
        tags = VGroup(
            kit.label("Bernoulli", size=th.SIZE_LABEL - 2, color=cols[0]).next_to(ax.c2p(0.5, 0.25), UP, 0.1),
            kit.label("Poisson", size=th.SIZE_LABEL - 2, color=cols[1]).next_to(ax.c2p(1.75, 1.75), RIGHT, 0.05),
            kit.label("Gaussian", size=th.SIZE_LABEL - 2, color=cols[2]).next_to(ax.c2p(1.4, 1.0), UP, 0.1),
        )
        tags[1].shift(LEFT * 0.6 + DOWN * 0.35)
        plot = VGroup(ax, bern, pois, gaus, tags)
        row = VGroup(left, plot).arrange(RIGHT, buff=0.8)
        self.place(row)
        with self.narrate(
            "Three members cover the book so far. "
            "Bernoulli has variance function mu times 1 minus mu. "
            "Poisson has variance equal to the mean. "
            "The Gaussian has a flat variance function, with a of phi equal to σ², which is the constant-variance "
            "linear model as a special case. "
            "The canonical link is the inverse of b prime, which makes the linear predictor equal to the natural "
            "parameter."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), Create(ax), run_time=1.0)
            t.wait_until("Bernoulli has")
            self.play(FadeIn(VGroup(*tab.cells[1])), Create(bern), FadeIn(tags[0]), run_time=1.0)
            t.wait_until("Poisson has")
            self.play(FadeIn(VGroup(*tab.cells[2])), Create(pois), FadeIn(tags[1]), run_time=1.0)
            t.wait_until("The Gaussian has")
            self.play(FadeIn(VGroup(*tab.cells[3])), Create(gaus), FadeIn(tags[2]), run_time=1.0)
            t.wait_until("The canonical link")
            self.play(FadeIn(canon), run_time=0.8)

    def concavity(self):
        self.slide("concavity", "Canonical links give a concave log-likelihood",
                   book_section="s-canonical-links-concavity-and-a-unique-maximum")
        thm = kit.callout("theorem", r"Under the canonical link, $\ell(\boldsymbol\beta)$ is concave, and strictly "
                          r"concave when $X$ has full column rank and every $b''(\eta_i) > 0$.", self.tier,
                          width=5.6, size=th.SIZE_SMALL)
        hess = kit.formula(r"\frac{\partial^2\ell}{\partial\boldsymbol\beta\,\partial\boldsymbol\beta^\top} = "
                           r"-\frac{X^\top W X}{a(\phi)}", size=th.SIZE_MATH_SMALL - 2)
        w = kit.prose(r"$W = \operatorname{diag}(b''(\eta_i))$, and $b''$ is a variance, so $W \succeq 0$.",
                      size=th.SIZE_SMALL, color=th.INK_2, width=5.6)
        left = VGroup(thm, hess, w).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        grid = np.linspace(-1.0, 3.0, 81)
        prof = [profile(b) for b in grid]
        ax = kit.axes([-1, 3, 1], [-4.5, -2, 0.5], width=5.4, height=3.6, x_numbers=[-1, 0, 1, 2, 3],
                      y_numbers=[-4, -3, -2], x_label=r"\beta_1", y_label=r"\ell")
        curve = VMobject(color=self.color, stroke_width=4).set_points_smoothly(
            [ax.c2p(b, v) for b, v in zip(grid, prof)])
        peak = Dot(ax.c2p(0.908, -2.3475), radius=0.08, color=self.colors[1])
        peak_tag = kit.math_label(r"\hat\beta_1 = 0.908", size=th.SIZE_LABEL, color=self.colors[1]).next_to(
            peak, UR, buff=0.08)
        cap = kit.prose(r"Profile log-likelihood, $x = (-1, 0, 1, 2)$, $y = (0, 1, 0, 1)$.", size=th.SIZE_LABEL,
                        color=th.INK_3, width=5.4)
        right = VGroup(cap, VGroup(ax, curve, peak, peak_tag)).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        row = VGroup(left, right).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "Under the canonical link the log-likelihood is concave in beta. "
            "The one step that carries the proof is the Hessian. "
            "It is minus X transpose W X over a of phi, where W holds b double prime at each linear predictor. "
            "Each b double prime is a variance, so it is never negative, and the Hessian is negative "
            "semidefinite for any X. "
            "With full column rank and every weight positive, it is strictly negative definite. "
            "For the undergraduate example, the profile log-likelihood is a single smooth hill with its top at "
            "0.908. "
            "Concavity says a stationary point, if one exists, is the global maximum. It says nothing about "
            "whether one exists."
        ) as t:
            self.play(FadeIn(thm, shift=UP * 0.1), run_time=1.0)
            t.wait_until("It is minus X")
            self.play(Write(hess), run_time=1.2)
            t.wait_until("Each b double prime")
            self.play(FadeIn(w), run_time=0.8)
            t.wait_until("For the undergraduate")
            self.play(FadeIn(cap), Create(ax), run_time=0.8)
            self.play(Create(curve), run_time=1.4)
            self.play(FadeIn(peak, scale=0.5), FadeIn(peak_tag), run_time=0.6)

    def fisher_scoring(self):
        self.slide("fisher-scoring", "Fisher scoring, Newton, and IRLS coincide",
                   book_section="s-fisher-scoring-equals-iteratively-reweighted-least-squares")
        top = kit.formula(r"\boldsymbol\beta^{(t+1)} = \boldsymbol\beta^{(t)} + I(\boldsymbol\beta^{(t)})^{-1}"
                          r"U(\boldsymbol\beta^{(t)}),\qquad I(\boldsymbol\beta) = \mathbb{E}\Big[-\frac{\partial^2\ell}"
                          r"{\partial\boldsymbol\beta\,\partial\boldsymbol\beta^\top}\Big]", size=th.SIZE_MATH_SMALL - 4)
        canon = kit.callout("result", r"Canonical link: the Hessian $-X^\top WX/a(\phi)$ has no $y$ in it, so "
                            r"observed and expected information are equal. Newton is Fisher scoring is IRLS.",
                            self.tier, width=5.8, size=th.SIZE_SMALL)
        other = kit.callout("warning", r"Non-canonical link: the Hessian gains a term in $y_i - \mu_i$. Its mean is "
                            r"zero, but it does not vanish for the data, so the two methods differ.", self.tier,
                            width=5.8, size=th.SIZE_SMALL)
        left = VGroup(canon, other).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        fisher = [0.5013, 0.5777, 0.5892, 0.5906]
        newton = [0.5013, 0.5875, 0.5908, 0.5908]
        rows = [[f"${k + 1}$", f"${a:.3f}$", f"${b:.3f}$"] for k, (a, b) in enumerate(zip(fisher, newton))]
        tab = kit.table(rows, header=["step", "Fisher scoring", "Newton"], align="r", size=th.SIZE_SMALL,
                        row_gap=0.24)
        cap = kit.prose(r"Probit link, the same four points: slope $\beta_1$ by step. Different paths, the same "
                        r"limit $0.591$.", size=th.SIZE_LABEL, color=th.INK_3, width=4.8)
        right = VGroup(cap, tab).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        row = VGroup(left, right).arrange(RIGHT, buff=0.6, aligned_edge=UP)
        col = VGroup(top, row).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "Fisher scoring is Newton's method with the observed information replaced by its expectation. "
            "Under a canonical link, the Hessian depends on beta only through the linear predictors, and not on "
            "the data y at all. "
            "So it already equals its own expectation, and Newton's method and Fisher scoring are the same "
            "algorithm, which is the reweighted least squares of the undergraduate lecture. "
            "For a non-canonical link, the Hessian picks up a term in y minus mu. "
            "Its expectation is zero, but it does not vanish observation by observation. "
            "Fit a probit model to the same four points, and the two methods take different paths to the same "
            "answer. "
            "Most software fits every generalised linear model by Fisher scoring."
        ) as t:
            self.play(Write(top), run_time=1.6)
            t.wait_until("Under a canonical")
            self.play(FadeIn(canon, shift=UP * 0.1), run_time=0.9)
            t.wait_until("For a non-canonical")
            self.play(FadeIn(other, shift=UP * 0.1), run_time=0.9)
            t.wait_until("Fit a probit")
            self.play(FadeIn(cap), FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.7)
            self.play(LaggedStart(*[FadeIn(VGroup(*tab.cells[r])) for r in range(1, 5)], lag_ratio=0.3),
                      run_time=1.6)

    def three_tests(self):
        self.slide("three-tests", "Wald, score, and likelihood ratio",
                   book_section="s-asymptotic-inference-wald-score-and-likelihood-ratio")
        lim = kit.formula(r"\hat{\boldsymbol\beta} \xrightarrow{d} N\big(\boldsymbol\beta, I(\boldsymbol\beta)^{-1}\big)",
                          size=th.SIZE_MATH_SMALL - 2)
        grid = np.linspace(-0.8, 2.6, 69)
        prof = [profile(b) for b in grid]
        ax = kit.axes([-0.8, 2.6, 0.5], [-3.6, -2.2, 0.2], width=6.4, height=4.0, x_numbers=[0, 1, 2],
                      x_label=r"\beta_1", y_label=r"\ell")
        curve = VMobject(color=th.INK_3, stroke_width=4).set_points_smoothly([ax.c2p(b, v) for b, v in zip(grid, prof)])
        l_hat, l_0 = -2.3475, -2.7726
        b_hat = 0.9082
        lr = Line(ax.c2p(2.3, l_hat), ax.c2p(2.3, l_0), color=self.color, stroke_width=5)
        lr_guides = VGroup(DashedLine(ax.c2p(b_hat, l_hat), ax.c2p(2.3, l_hat), color=th.INK_4, stroke_width=1.5),
                           DashedLine(ax.c2p(0, l_0), ax.c2p(2.3, l_0), color=th.INK_4, stroke_width=1.5))
        wald = Line(ax.c2p(0, -3.45), ax.c2p(b_hat, -3.45), color=self.colors[1], stroke_width=5)
        wald_guides = VGroup(DashedLine(ax.c2p(b_hat, -3.45), ax.c2p(b_hat, l_hat), color=th.INK_4, stroke_width=1.5),
                             DashedLine(ax.c2p(0, -3.45), ax.c2p(0, l_0), color=th.INK_4, stroke_width=1.5))
        h = 1e-3
        slope0 = (profile(h) - profile(-h)) / (2 * h)
        tangent = Line(ax.c2p(-0.6, l_0 - 0.6 * slope0), ax.c2p(0.6, l_0 + 0.6 * slope0), color=self.colors[2],
                       stroke_width=4)
        d0 = Dot(ax.c2p(0, l_0), radius=0.07, color=th.INK)
        dh = Dot(ax.c2p(b_hat, l_hat), radius=0.07, color=th.INK)
        t_lr = kit.label("LR", size=th.SIZE_LABEL, color=self.color, weight=SEMIBOLD).next_to(lr, RIGHT, 0.1)
        t_w = kit.label("Wald", size=th.SIZE_LABEL, color=self.colors[1], weight=SEMIBOLD).next_to(wald, DOWN, 0.1)
        t_s = kit.label("score", size=th.SIZE_LABEL, color=self.colors[2], weight=SEMIBOLD).next_to(
            tangent.get_start(), UP, 0.1)
        plot = VGroup(ax, curve, lr_guides, wald_guides, lr, wald, tangent, d0, dh, t_lr, t_w, t_s)
        rows = [["Wald", "$0.700$", "$0.403$"], ["score", "$0.800$", "$0.371$"], ["LR", "$0.850$", "$0.356$"]]
        tab = kit.table(rows, header=["test of $\\beta_1 = 0$", "statistic", "p-value"], align=["l", "r", "r"],
                        size=th.SIZE_SMALL, row_gap=0.24)
        note = kit.prose(r"All three $\to \chi^2$ under $H_0$. Here $n = 4$, so they disagree, and all sit far "
                         r"below $3.84$.", size=th.SIZE_SMALL, color=th.INK_3, width=4.6)
        side = VGroup(lim, tab, note).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "As information accumulates, beta hat is approximately normal around beta, with covariance the "
            "inverse information. "
            "Three tests follow from that one limit, each using the likelihood differently. "
            "The Wald test needs only the unrestricted fit: how far beta hat sits from the null value, scaled by "
            "the information. "
            "The score test needs no fit under the alternative at all: only the slope of the log-likelihood at "
            "the null. "
            "The likelihood ratio test compares the two heights directly. "
            "All three tend to chi-square under the null hypothesis. "
            "In the four-point example they give 0.70, 0.80, and 0.85: close, but not equal, as expected in a "
            "tiny sample."
        ) as t:
            self.play(Write(lim), Create(ax), Create(curve), FadeIn(d0), FadeIn(dh), run_time=1.4)
            t.wait_until("The Wald test")
            self.play(Create(wald_guides), Create(wald), FadeIn(t_w), run_time=1.0)
            t.wait_until("The score test")
            self.play(Create(tangent), FadeIn(t_s), run_time=1.0)
            t.wait_until("The likelihood ratio test")
            self.play(Create(lr_guides), Create(lr), FadeIn(t_lr), run_time=1.0)
            t.wait_until("In the four-point")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])),
                      LaggedStart(*[FadeIn(VGroup(*tab.cells[r])) for r in range(1, 4)], lag_ratio=0.3),
                      FadeIn(note), run_time=1.6)

    def deviance_lr(self):
        self.slide("deviance-lr", "The deviance difference is the likelihood ratio",
                   book_section="s-asymptotic-inference-wald-score-and-likelihood-ratio")
        d = kit.Derivation(
            [
                r"D_0 - D_1 &= 2\big[\ell(\hat{\boldsymbol\beta}_1) - \ell(\hat{\boldsymbol\beta}_0)\big]",
                r"&\xrightarrow{d} \chi^2_k \quad \text{under } H_0",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.4,
        )
        conds = kit.bullets(
            [
                r"the smaller model nested in the larger, both fitted by maximum likelihood;",
                r"$k$ the difference in parameter counts, fixed while $n$ grows.",
            ],
            size=th.SIZE_SMALL,
            width=5.6,
        )
        left = VGroup(d, conds).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        ax = kit.axes([0, 6, 1], [0, 1.2, 0.4], width=5.4, height=3.0, show_y_axis=False, x_numbers=[0, 1, 2, 3, 4, 5, 6])
        dens = kit.density(ax, lambda x: min(stats.chi2.pdf(x, 1), 1.2), x_range=[0.02, 6], color=th.INK_3,
                           fill_opacity=0.06)
        crit = float(stats.chi2.ppf(0.95, 1))
        tail = kit.tail(ax, dens.curve, crit, 6, color=th.BAD, opacity=0.45)
        cut = kit.vline(ax, crit, 0.5, color=th.BAD)
        cut_tag = kit.math_label(r"3.84", size=th.SIZE_LABEL, color=th.BAD).next_to(cut, UP, buff=0.08)
        obs = Line(ax.c2p(0.85, 0), ax.c2p(0.85, 0.75), color=self.color, stroke_width=5)
        obs_tag = kit.math_label(r"0.85", size=th.SIZE_LABEL, color=self.color).next_to(obs, UP, buff=0.08)
        name = kit.math_label(r"\chi^2_1", size=th.SIZE_SMALL, color=th.INK_3).move_to(ax.c2p(2.3, 0.6))
        cap = kit.prose(r"Four-point example: deviance drop $0.85$ on 1 degree of freedom.", size=th.SIZE_LABEL,
                        color=th.INK_3, width=5.4)
        right = VGroup(cap, VGroup(ax, dens, tail, cut, cut_tag, obs, obs_tag, name)).arrange(DOWN, buff=0.25,
                                                                                            aligned_edge=LEFT)
        row = VGroup(left, right).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "The likelihood ratio links straight back to the deviance. "
            "Each deviance is measured from the same saturated model, so the saturated term cancels in a "
            "difference. "
            "The drop in deviance between two nested models is exactly twice the gain in log-likelihood: the "
            "likelihood ratio statistic. "
            "Compared with chi-square on the difference in parameter counts, it is the analysis-of-deviance test. "
            "The limit needs the smaller model nested in the larger, both fitted by maximum likelihood, and a "
            "fixed number of parameters as n grows. "
            "For the four points, adding the slope drops the deviance by 0.85, well short of 3.84."
        ) as t:
            t.wait_until("The drop in deviance")
            self.play(d.show(0), run_time=1.2)
            t.wait_until("Compared with chi-square")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("The limit needs")
            self.play(LaggedStart(*[FadeIn(c, shift=RIGHT * 0.1) for c in conds], lag_ratio=0.4), run_time=1.0)
            t.wait_until("For the four points")
            self.play(FadeIn(cap), Create(ax), Create(dens.curve), FadeIn(dens.area), FadeIn(name), run_time=1.0)
            self.play(FadeIn(tail), Create(cut), FadeIn(cut_tag), Create(obs), FadeIn(obs_tag), run_time=1.0)

    def _sep_axes(self):
        return kit.axes([0, 8, 1], [-3, 0.3, 0.5], width=6.2, height=3.8, x_numbers=[0, 2, 4, 6, 8],
                        y_numbers=[-3, -2, -1, 0], x_label="s", y_label=r"\ell")

    def separation(self):
        self.slide("separation", "Separation: concave, with no maximum",
                   book_section="s-separation-and-firth-s-correction")
        defn = kit.callout("definition", r"\textbf{Complete separation}: some $\mathbf v$ has "
                           r"$\mathbf x_i^\top\mathbf v > 0$ for every $y_i = 1$ and $\mathbf x_i^\top\mathbf v < 0$ "
                           r"for every $y_i = 0$.", self.tier, width=5.4, size=th.SIZE_SMALL)
        ex = kit.prose(r"$y = (0, 0, 1, 1)$ at $x = (-1, 0, 1, 2)$: the line $x = 0.5$ sorts them. Walk along "
                       r"$\boldsymbol\beta = s\,(-\tfrac12, 1)$.", size=th.SIZE_SMALL, color=th.INK_2, width=5.4)
        verdict = kit.prose(r"Still concave, but the supremum $0$ is never attained: existence fails.",
                            size=th.SIZE_SMALL, color=th.BAD, width=5.4)
        left = VGroup(defn, ex, verdict).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        ax = self._sep_axes()
        grid = np.linspace(0, 8, 81)
        curve = VMobject(color=self.colors[1], stroke_width=4).set_points_smoothly(
            [ax.c2p(s, sep_ll(s)) for s in grid])
        roof = DashedLine(ax.c2p(0, 0), ax.c2p(8, 0), color=th.INK_4, stroke_width=2)
        row = VGroup(left, VGroup(ax, roof, curve)).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "In logistic regression, complete separation means some direction puts every success on one side of "
            "a hyperplane and every failure on the other. "
            "Take the four points with outcomes 0, 0, 1, 1. The point x equals 0.5 sorts them perfectly. "
            "Walk along the separating direction. "
            "Every step pushes each fitted probability closer to its observed outcome, so the log-likelihood "
            "keeps rising towards 0. "
            "It is still concave, exactly as the theorem says. "
            "But it never reaches its supremum, so no finite maximiser exists. "
            "Existence fails even though uniqueness would hold."
        ) as t:
            self.play(FadeIn(defn, shift=UP * 0.1), run_time=1.0)
            t.wait_until("Take the four")
            self.play(FadeIn(ex), Create(ax), Create(roof), run_time=1.0)
            t.wait_until("Every step pushes")
            self.play(Create(curve), run_time=2.0)
            t.wait_until("But it never")
            self.play(FadeIn(verdict), run_time=0.8)

    def firth(self):
        self.slide("firth", "Firth's correction restores a maximum", book_section="s-separation-and-firth-s-correction")
        u = kit.formula(r"U^\star(\boldsymbol\beta) = U(\boldsymbol\beta) + \tfrac12\,\frac{\partial \log\det "
                        r"I(\boldsymbol\beta)}{\partial\boldsymbol\beta}", size=th.SIZE_MATH_SMALL - 2)
        jeff = kit.prose(r"Equivalent to maximising $L(\boldsymbol\beta)$ times a Jeffreys prior, "
                         r"$\det I(\boldsymbol\beta)^{1/2}$.", size=th.SIZE_SMALL, color=th.INK_2, width=5.4)
        res = kit.prose(r"Penalised fit: $\hat{\boldsymbol\beta} = (-0.655,\ 1.310)$. A finite maximiser always "
                        r"exists, at the cost of a small bias towards zero.", size=th.SIZE_SMALL, color=self.color,
                        width=5.4)
        left = VGroup(u, jeff, res).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        ax = self._sep_axes()
        grid = np.linspace(0, 8, 81)
        plain = VMobject(color=self.colors[1], stroke_width=4).set_points_smoothly(
            [ax.c2p(s, sep_ll(s)) for s in grid])
        pen_pts = [(s, firth_ll(s)) for s in grid if firth_ll(s) > -3.0]
        pen = VMobject(color=self.color, stroke_width=4).set_points_smoothly([ax.c2p(s, v) for s, v in pen_pts])
        peak = Dot(ax.c2p(1.310, -1.560), radius=0.08, color=self.color)
        key = kit.legend([(r"\ell", self.colors[1]), (r"\ell + \tfrac12\log\det I", self.color)])
        key.move_to(ax.c2p(5.6, -1.9))
        row = VGroup(left, VGroup(ax, plain, pen, peak, key)).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "Firth's correction repairs this. "
            "It adds to the score half the gradient of the log determinant of the Fisher information. "
            "That is the same as maximising the likelihood times a Jeffreys prior. "
            "Along the separating direction, the plain log-likelihood climbs forever, but the penalty falls away "
            "faster. "
            "The penalised curve has a peak, at a slope of 1.31. "
            "A finite maximiser now always exists, at the cost of a small bias towards zero when separation was "
            "never a problem."
        ) as t:
            self.play(Write(u), Create(ax), Create(plain), run_time=1.4)
            t.wait_until("That is the same")
            self.play(FadeIn(jeff), run_time=0.8)
            t.wait_until("Along the separating")
            self.play(Create(pen), FadeIn(key), run_time=1.6)
            t.wait_until("The penalised curve")
            self.play(FadeIn(peak, scale=0.5), FadeIn(res), run_time=0.9)

    def quasi(self):
        self.slide("quasi-likelihood", "Quasi-likelihood and estimating equations",
                   book_section="s-quasi-likelihood-and-generalised-estimating-equations")
        ee = kit.formula(r"D^\top\operatorname{diag}\{V(\mu_i)\}^{-1}(\mathbf y - \boldsymbol\mu) = \mathbf 0,"
                         r"\qquad D = \frac{\partial\boldsymbol\mu}{\partial\boldsymbol\beta^\top}",
                         size=th.SIZE_MATH_SMALL - 2)
        pts = kit.bullets(
            [
                r"Only two moments: $\mathbb E[Y_i] = \mu_i$, $\operatorname{Var}(Y_i) = \phi V(\mu_i)$.",
                r"$\phi$ cancels, so it need not be known; it rescales the standard errors.",
                r"\textbf{GEE}: a working correlation within clusters. $\hat{\boldsymbol\beta}$ stays consistent "
                r"even if it is wrong, provided $g(\mu_i) = \eta_i$ is right.",
            ],
            size=th.SIZE_SMALL,
            width=6.2,
        )
        left = VGroup(ee, pts).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        rows = [
            ["true sd of the slope", "$0.280$"],
            ["Poisson standard error", "$0.163$"],
            ["quasi-Poisson standard error", "$0.283$"],
            ["95\\% coverage, Poisson", r"$75\%$"],
            ["95\\% coverage, quasi", r"$95\%$"],
        ]
        tab = kit.table(rows, header=None, align=["l", "r"], size=th.SIZE_SMALL, row_gap=0.22)
        cap = kit.prose(r"Counts with $\operatorname{Var}(Y) = 3\mu$, 4000 fits of $\ln\mu = \beta_0 + \beta_1 x$, "
                        r"$n = 100$.", size=th.SIZE_LABEL, color=th.INK_3, width=4.8)
        right = VGroup(cap, tab).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        row = VGroup(left, right).arrange(RIGHT, buff=0.6, aligned_edge=UP)
        self.place(row)
        with self.narrate(
            "Quasi-likelihood drops the full distribution and keeps only two moments: a mean, and a variance phi "
            "times V of mu. "
            "Estimate beta by solving this equation. "
            "It is the score a full likelihood would have given, and under the canonical link it reduces to X "
            "transpose, times y minus mu. "
            "Phi cancels from it, so phi need not be known. It only rescales the standard errors. "
            "Here the counts have three times the Poisson variance. "
            "The plain Poisson standard error is far too small, and its intervals cover only 75 percent of the "
            "time. The quasi standard error matches the truth. "
            "Generalised estimating equations go further, with a working correlation inside clusters. "
            "The estimate stays consistent even when that correlation is wrong, provided the mean model is right."
        ) as t:
            t.wait_until("Estimate beta by")
            self.play(Write(ee), FadeIn(pts[0]), run_time=1.4)
            t.wait_until("Phi cancels")
            self.play(FadeIn(pts[1], shift=RIGHT * 0.1), run_time=0.7)
            t.wait_until("Here the counts")
            self.play(FadeIn(cap), FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.8)
            t.wait_until("The plain Poisson")
            self.play(FadeIn(VGroup(*tab.cells[1])), FadeIn(VGroup(*tab.cells[3])), run_time=0.8)
            t.wait_until("The quasi standard")
            self.play(FadeIn(VGroup(*tab.cells[2])), FadeIn(VGroup(*tab.cells[4])), run_time=0.8)
            t.wait_until("Generalised estimating")
            self.play(FadeIn(pts[2], shift=RIGHT * 0.1), run_time=0.7)

    def conditions(self):
        self.slide("conditions", "Where the conditions bite", book_section="s-where-the-conditions-bite")
        items = kit.bullets(
            [
                r"\textbf{Concavity gives uniqueness, not existence.} Separation is a property of the data, not "
                r"a bug in the code.",
                r"\textbf{Fisher scoring equals Newton only for the canonical link.} For probit, or Poisson with "
                r"an identity link, the choice is a modelling decision.",
                r"\textbf{The $\chi^2$ limits need fixed $p$ and growing $n$.} Growing $p$ with $n$ breaks them "
                r"well before $p$ nears $n$.",
                r"\textbf{Quasi-likelihood needs the mean model right.} A wrong link or a missing predictor biases "
                r"$\hat{\boldsymbol\beta}$ whatever the variance model.",
            ],
            size=th.SIZE_SMALL,
            width=12.4,
            buff=0.36,
        )
        self.place(items, "top-left")
        with self.narrate(
            "Four conditions bite. "
            "Concavity guarantees uniqueness, not existence. A fit that fails under separation is telling you "
            "about the data, not about a bug. "
            "The equivalence of Fisher scoring and Newton's method needs the canonical link. For a probit model, "
            "the algorithm a package chooses is a modelling decision worth knowing. "
            "The chi-square limits need the number of parameters fixed while n grows. Let p grow with n, and the "
            "approximation breaks, sometimes badly, well before p approaches n. "
            "And quasi-likelihood buys robustness to the variance, not to the mean. A wrong link or an omitted "
            "predictor biases beta hat exactly as it would under full maximum likelihood."
        ) as t:
            for i, cue in enumerate(["Concavity guarantees", "The equivalence of", "The chi-square limits",
                                     "And quasi-likelihood"]):
                t.wait_until(cue)
                self.play(FadeIn(items[i], shift=RIGHT * 0.15), run_time=0.6)
