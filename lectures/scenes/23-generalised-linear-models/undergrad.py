"""Chapter 23, undergraduate tier: distribution, link, likelihood, and IRLS.

Teaches from content/chapters/23-generalised-linear-models/undergrad.md.
Numbers (checked with numpy/scipy):
- Worked example x = (-1, 0, 1, 2), y = (0, 1, 0, 1), start beta = (0, 0):
  p_i = 0.5, w_i = 0.25, z = (-2, 2, -2, 2); X'WX = [[1, 0.5], [0.5, 1.5]],
  X'Wz = (0, 1); beta^(1) = (-0.4, 0.8). Later steps: (-0.452, 0.904),
  (-0.454, 0.908), then unchanged to three decimals; the MLE is
  (-0.4541, 0.9082).
- Separated data y = (0, 0, 1, 1): slopes 1.60, 2.84, 4.53, 6.58, 8.63,
  10.66 over six steps, and the log-likelihood climbs towards 0 (-0.92,
  -0.46, -0.20, -0.07, ...) without a maximum.
- Odds ratio e^0.7 = 2.014 (roughly double).
- Offset illustration: a rate of 3 complaints an hour gives means 24 (8 hours)
  and 36 (12 hours).
- Overdispersion illustration (seed 2311): 4000 negative binomial counts
  (n = 2.5, p = 1/3, mean 5, variance 15); sample mean 4.91, variance 14.0,
  1.5% above 15 against Poisson(5)'s 0.007%.
"""

from manim import *
from scipy import stats
from scipy.special import expit

import kit
from kit import theme as th

XS = np.array([-1.0, 0.0, 1.0, 2.0])
YS = np.array([0.0, 1.0, 0.0, 1.0])
XMAT = np.column_stack([np.ones(4), XS])


def irls(y, steps):
    b = np.zeros(2)
    out = []
    for _ in range(steps):
        eta = XMAT @ b
        p = expit(eta)
        w = p * (1 - p)
        z = eta + (y - p) / w
        b = np.linalg.solve(XMAT.T @ (w[:, None] * XMAT), XMAT.T @ (w * z))
        out.append(b.copy())
    return out


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "Generalised linear models, derived. What do you do when the response is a count, or a yes or no?"
            )
        )
        self.three_pieces()
        self.links()
        self.likelihood()
        self.odds_ratio()
        self.poisson()
        self.offset()
        self.canonical()
        self.irls_slide()
        self.deviance()
        self.assumptions()
        self.worked_first()
        self.worked_repeat()
        self.separation()
        self.closing_slide(
            [
                r"A GLM is a distribution, a linear predictor $\eta = \mathbf x^\top\boldsymbol\beta$, and a link "
                r"$g(\mu) = \eta$.",
                r"Canonical links give the score $X^\top(\mathbf y - \boldsymbol\mu)$.",
                r"Fit by IRLS: Newton's method as repeated weighted least squares.",
                r"Deviance replaces RSS; overdispersion and separation are the traps.",
            ],
            narration=(
                "Here is what to keep. A generalised linear model is a distribution for the response, a linear "
                "predictor, and a link between the mean and that predictor. "
                "Canonical links give logistic and Poisson regression the same score, X transpose times y minus "
                "the mean. "
                "Software fits them by iteratively reweighted least squares, which is Newton's method. "
                "Deviance takes over from the residual sum of squares, and overdispersion and separation are the "
                "traps to watch. "
                "The next chapter asks what to do when you would rather not name a distribution at all."
            ),
            stepping_up=(
                "The postgraduate lecture houses every GLM in one exponential dispersion family, proves the "
                "log-likelihood concave, and builds Wald, score, and likelihood ratio tests."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def three_pieces(self):
        self.slide("three-pieces", "Three pieces of a generalised linear model",
                   book_section="s-the-three-pieces-of-a-generalised-linear-model")

        def box(title, body, color):
            t = kit.label(title, size=th.SIZE_LABEL, color=color, weight=SEMIBOLD)
            b = kit.prose(body, size=th.SIZE_SMALL, color=th.INK_2, width=3.4)
            col = VGroup(t, b).arrange(DOWN, buff=0.22, aligned_edge=LEFT)
            panel = RoundedRectangle(width=3.9, height=2.9, corner_radius=0.12, fill_color=th.tint(color, 0.08),
                                     fill_opacity=1, stroke_color=color, stroke_width=2)
            col.move_to(panel)
            return VGroup(panel, col)

        b1 = box("1. Random component", r"$Y_i \sim$ Bernoulli$(p_i)$ for yes or no; Poisson$(\mu_i)$ for a count.",
                 self.colors[1])
        b2 = box("3. Link function", r"$g(\mu_i) = \eta_i$, with $\mu_i = \mathbb{E}[Y_i]$.", self.color)
        b3 = box("2. Linear predictor", r"$\eta_i = \mathbf x_i^\top\boldsymbol\beta$, exactly as in the linear "
                 r"model.", self.colors[2])
        row = VGroup(b1, b2, b3).arrange(RIGHT, buff=0.7)
        arrows = VGroup(
            Arrow(b1.get_right(), b2.get_left(), buff=0.08, color=th.INK_4, stroke_width=3),
            Arrow(b3.get_left(), b2.get_right(), buff=0.08, color=th.INK_4, stroke_width=3),
        )
        q = kit.prose(r"Why the log-odds? Where do the coefficients come from? Name the structure, and both "
                      r"answers follow: the S-curve from the link, the coefficients from maximum likelihood.",
                      size=th.SIZE_SMALL, color=th.INK_3, width=12.0)
        col = VGroup(VGroup(row, arrows), q).arrange(DOWN, buff=0.7)
        self.place(col)
        with self.narrate(
            "The school lecture fitted a line to the log-odds without saying why the log-odds, or where the "
            "coefficients come from. "
            "Naming the model's structure answers both. "
            "A generalised linear model is three choices. "
            "First, a random component: a distribution for each response, such as Bernoulli for a yes or no, or "
            "Poisson for a count. "
            "Second, a linear predictor, eta, exactly the linear combination from the linear model. "
            "Third, a link function g, which sets g of the mean equal to eta."
        ) as t:
            t.wait_until("A generalised linear")
            self.play(FadeIn(q), run_time=0.8)
            t.wait_until("First, a random")
            self.play(FadeIn(b1, shift=UP * 0.1), run_time=0.8)
            t.wait_until("Second, a linear")
            self.play(FadeIn(b3, shift=UP * 0.1), run_time=0.8)
            t.wait_until("Third, a link")
            self.play(FadeIn(b2, shift=UP * 0.1), GrowArrow(arrows[0]), GrowArrow(arrows[1]), run_time=1.0)

    def links(self):
        self.slide("links", "The link keeps the mean in range",
                   book_section="s-the-three-pieces-of-a-generalised-linear-model")
        ax1 = kit.axes([-6, 6, 2], [0, 1, 0.5], width=5.2, height=3.0, x_numbers=[-6, -3, 0, 3, 6],
                       x_label=r"\eta", y_label=r"\mu")
        for v, txt in [(0, "0"), (0.5, "0.5"), (1, "1")]:
            ax1.add(kit.math_label(txt, size=th.SIZE_LABEL - 2, color=th.INK_3).next_to(ax1.c2p(-6, v), LEFT, 0.14))
        ax2 = kit.axes([-3, 2.5, 1], [0, 12, 4], width=5.2, height=3.0, x_numbers=[-3, -2, -1, 0, 1, 2],
                       y_numbers=[0, 4, 8, 12], x_label=r"\eta", y_label=r"\mu")
        logistic = ax1.plot(lambda e: float(expit(e)), x_range=[-6, 6, 0.05], color=self.color, stroke_width=4)
        expo = ax2.plot(lambda e: float(np.exp(e)), x_range=[-3, 2.48, 0.02], color=self.colors[1], stroke_width=4)
        f1 = kit.formula(r"g(\mu) = \ln\frac{\mu}{1-\mu}\ \Rightarrow\ \mu = \frac{1}{1+e^{-\eta}}",
                         size=th.SIZE_MATH_SMALL - 4, color=self.color)
        f2 = kit.formula(r"g(\mu) = \ln\mu\ \Rightarrow\ \mu = e^{\eta}", size=th.SIZE_MATH_SMALL - 4,
                         color=self.colors[1])
        n1 = kit.prose(r"Bernoulli: the logit maps $(0,1)$ onto the whole line.", size=th.SIZE_SMALL,
                       color=th.INK_3, width=5.2)
        n2 = kit.prose(r"Poisson: the log maps $(0,\infty)$ onto the whole line.", size=th.SIZE_SMALL,
                       color=th.INK_3, width=5.2)
        c1 = VGroup(n1, f1, VGroup(ax1, logistic)).arrange(DOWN, buff=0.35)
        c2 = VGroup(n2, f2, VGroup(ax2, expo)).arrange(DOWN, buff=0.35)
        row = VGroup(c1, c2).arrange(RIGHT, buff=0.9, aligned_edge=UP)
        self.place(row)
        with self.narrate(
            "The link does the work the school lecture could only assert. "
            "For a Bernoulli response the mean is a probability, stuck between 0 and 1. "
            "The logit link maps that interval onto the whole real line, where the linear predictor is free to "
            "live. "
            "Solve the link for the mean, and out comes the logistic curve the school lecture handed you. "
            "For a Poisson response the mean must stay positive. "
            "The log link does the same job, and the mean is e to the eta."
        ) as t:
            t.wait_until("For a Bernoulli")
            self.play(FadeIn(n1), Create(ax1), run_time=0.9)
            t.wait_until("Solve the link")
            self.play(Write(f1), Create(logistic), run_time=1.6)
            t.wait_until("For a Poisson")
            self.play(FadeIn(n2), Create(ax2), run_time=0.9)
            t.wait_until("The log link")
            self.play(Write(f2), Create(expo), run_time=1.4)

    def likelihood(self):
        self.slide("logistic-score", "Logistic regression: likelihood and score",
                   book_section="s-logistic-regression-the-likelihood-and-its-score")
        d = kit.Derivation(
            [
                r"L(\boldsymbol\beta) &= \prod_{i=1}^{n} p_i^{y_i}(1-p_i)^{1-y_i}, \qquad p_i = \frac{1}{1+e^{-\eta_i}}",
                r"\ell(\boldsymbol\beta) &= \sum_{i=1}^{n}\left[y_i\eta_i - \ln(1+e^{\eta_i})\right]",
                r"U(\boldsymbol\beta) &= \sum_{i=1}^{n}(y_i - p_i)\mathbf x_i = X^\top(\mathbf y - \mathbf p)",
            ],
            size=th.SIZE_MATH_SMALL - 2,
            buff=0.5,
        )
        warn = kit.callout("warning", r"$\mathbf p$ depends on $\boldsymbol\beta$ through the logistic function, "
                           r"so $U(\boldsymbol\beta) = \mathbf 0$ has no closed-form solution.", self.tier,
                           width=11.5, size=th.SIZE_SMALL)
        col = VGroup(d, warn).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.narrate(
            "Now fit it. "
            "Take n independent Bernoulli responses. "
            "The likelihood is the product of p i to the y i, times 1 minus p i to the 1 minus y i. "
            "Take logs, substitute the linear predictor, and simplify the log of 1 minus p. "
            "The log-likelihood becomes a sum of y i times eta i, minus the log of 1 plus e to the eta i. "
            "Differentiate, using the fact that eta i changes with beta at rate x i. "
            "The score is X transpose, times y minus p. "
            "Unlike the normal equations, setting this to zero has no closed-form solution, because p depends "
            "on beta through the logistic curve."
        ) as t:
            t.wait_until("Take n independent")
            self.play(d.show(0), run_time=1.2)
            t.wait_until("Take logs")
            self.play(d.show(1), run_time=1.2)
            t.wait_until("Differentiate")
            self.play(d.show(2), run_time=1.2)
            t.wait_until("Unlike the normal")
            self.play(FadeIn(warn, shift=UP * 0.1), run_time=0.8)

    def odds_ratio(self):
        self.slide("odds-ratio", "Reading a coefficient: the odds ratio",
                   book_section="s-logistic-regression-the-likelihood-and-its-score")
        bj = 0.7
        ax = kit.axes([0, 4, 1], [-1.5, 2.0, 0.5], width=6.0, height=3.8, x_numbers=[0, 1, 2, 3, 4],
                      x_label=r"x_j", y_label=r"\text{log-odds}")
        line = ax.plot(lambda x: -1.2 + bj * x, x_range=[0, 4], color=self.color, stroke_width=4)
        stairs = VGroup()
        for k in range(3):
            run = Line(ax.c2p(k + 0.5, -1.2 + bj * (k + 0.5)), ax.c2p(k + 1.5, -1.2 + bj * (k + 0.5)),
                       color=th.INK_4, stroke_width=2.5)
            rise = Line(ax.c2p(k + 1.5, -1.2 + bj * (k + 0.5)), ax.c2p(k + 1.5, -1.2 + bj * (k + 1.5)),
                        color=self.colors[1], stroke_width=4)
            tag = kit.math_label(r"+\beta_j", size=th.SIZE_LABEL - 2, color=self.colors[1]).next_to(rise, RIGHT,
                                                                                                    buff=0.08)
            stairs.add(VGroup(run, rise, tag))
        plot = VGroup(ax, line, stairs)
        d = kit.Derivation(
            [
                r"\eta(x_j + 1) - \eta(x_j) &= \beta_j",
                r"\frac{\text{odds}(x_j+1)}{\text{odds}(x_j)} &= e^{\beta_j}",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.45,
        )
        ex = kit.prose(r"Treatment coefficient $0.7$: odds ratio $e^{0.7} \approx 2.01$, roughly double the odds, "
                       r"with the other predictors held fixed.", size=th.SIZE_SMALL, color=th.INK_2, width=4.8)
        side = VGroup(d, ex).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "The odds multiplier from the school lecture now follows in one line. "
            "Raise x j by one, holding every other predictor fixed. "
            "The linear predictor rises by exactly beta j, so the log-odds rises by beta j. "
            "The odds are therefore multiplied by e to the beta j, the odds ratio. "
            "A treatment coefficient of 0.7 gives an odds ratio of about 2.01: roughly double the odds. "
            "It says nothing directly about percentage points of probability, which depend on where you sit on "
            "the curve."
        ) as t:
            self.play(Create(ax), Create(line), run_time=1.0)
            t.wait_until("Raise x j")
            self.play(LaggedStart(*[Create(s[0]) for s in stairs], lag_ratio=0.3), run_time=1.0)
            t.wait_until("The linear predictor rises")
            self.play(LaggedStart(*[AnimationGroup(Create(s[1]), FadeIn(s[2])) for s in stairs], lag_ratio=0.3),
                      d.show(0), run_time=1.4)
            t.wait_until("The odds are therefore")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("A treatment coefficient")
            self.play(FadeIn(ex), run_time=0.8)

    def poisson(self):
        self.slide("poisson", "Poisson regression has the same score",
                   book_section="s-poisson-regression-and-the-offset-for-exposure")
        ll = kit.formula(r"\ell(\boldsymbol\beta) = \sum_{i=1}^{n}\left[y_i\eta_i - e^{\eta_i} - \ln(y_i!)\right],"
                         r"\qquad \mu_i = e^{\eta_i}", size=th.SIZE_MATH_SMALL - 2)
        log_card = kit.callout("result", kit.formula(r"U(\boldsymbol\beta) = X^\top(\mathbf y - \mathbf p)",
                                                     size=th.SIZE_MATH_SMALL), self.tier,
                               title="Logistic, logit link", width=5.4)
        poi_card = kit.callout("result", kit.formula(r"U(\boldsymbol\beta) = X^\top(\mathbf y - \boldsymbol\mu)",
                                                     size=th.SIZE_MATH_SMALL), self.tier,
                               title="Poisson, log link", width=5.4)
        cards = VGroup(log_card, poi_card).arrange(RIGHT, buff=0.6)
        note = kit.prose(r"Observed minus fitted, weighted by the predictors, in both models.", size=th.SIZE_SMALL,
                         color=th.INK_3, width=None)
        col = VGroup(ll, cards, note).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "For a count, use the Poisson distribution with the log link, so the mean is e to the eta. "
            "The log-likelihood is a sum of y i times eta i, minus e to the eta i, minus the log of y i "
            "factorial. "
            "Differentiate exactly as before. "
            "The score is X transpose, times y minus mu: identical in form to the logistic score, with mu in "
            "place of p. "
            "In both models, the score is observed minus fitted, weighted by the predictors."
        ) as t:
            t.wait_until("The log-likelihood is")
            self.play(Write(ll), run_time=1.6)
            t.wait_until("Differentiate exactly")
            self.play(FadeIn(log_card, shift=UP * 0.1), run_time=0.8)
            t.wait_until("The score is X")
            self.play(FadeIn(poi_card, shift=UP * 0.1), run_time=0.8)
            t.wait_until("In both models")
            self.play(FadeIn(note), run_time=0.7)

    def offset(self):
        self.slide("offset", "Exposure enters as an offset",
                   book_section="s-poisson-regression-and-the-offset-for-exposure")
        rate = 3
        unit = 0.62
        stores = VGroup()
        for hours, name in [(8, "Store open 8 hours"), (12, "Store open 12 hours")]:
            blocks = VGroup(*[Rectangle(width=0.5, height=unit, fill_color=th.tint(self.colors[1], 0.35),
                                        fill_opacity=1, stroke_color=self.colors[1], stroke_width=1.5)
                              for _ in range(hours)]).arrange(RIGHT, buff=0.04)
            lab = kit.label(name, size=th.SIZE_LABEL, color=th.INK_2)
            tot = kit.math_label(rf"\mu = {rate} \times {hours} = {rate * hours}", size=th.SIZE_LABEL,
                                 color=self.colors[1])
            row = VGroup(lab, blocks, tot).arrange(DOWN, buff=0.18, aligned_edge=LEFT)
            stores.add(row)
        stores.arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        key = kit.prose(r"Each block: one hour at $3$ complaints an hour.", size=th.SIZE_LABEL, color=th.INK_3,
                        width=None)
        left = VGroup(stores, key).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        d = kit.Derivation(
            [
                r"\frac{\mu_i}{t_i} &= e^{\eta_i}",
                r"\ln\mu_i &= \ln t_i + \eta_i",
            ],
            size=th.SIZE_MATH,
            buff=0.5,
        )
        why = kit.prose(r"$\ln t_i$ is an \textbf{offset}: its coefficient is fixed at 1, because exposure is "
                        r"known, not estimated.", size=th.SIZE_SMALL, color=th.INK_2, width=4.6)
        right = VGroup(d, why).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(left, right).arrange(RIGHT, buff=0.8)
        self.place(row)
        with self.narrate(
            "Counts often pile up over different amounts of exposure. "
            "One store is open for 8 hours and another for 12. "
            "At the same rate of 3 complaints an hour, you expect 24 at the first and 36 at the second. "
            "The quantity worth modelling is the rate per hour, not the raw total. "
            "Write t i for the exposure and set the rate, mu i over t i, equal to e to the eta i. "
            "Taking logs, the log of the mean is the log of the exposure plus eta i. "
            "The log of t i is an offset: it enters with its coefficient fixed at 1, because exposure is "
            "something you know, not something you estimate."
        ) as t:
            t.wait_until("One store is open")
            for s in stores:
                self.play(FadeIn(s[0]), LaggedStart(*[FadeIn(b, scale=0.6) for b in s[1]], lag_ratio=0.08),
                          run_time=1.0)
            t.wait_until("At the same rate")
            self.play(FadeIn(stores[0][2]), FadeIn(stores[1][2]), FadeIn(key), run_time=0.8)
            t.wait_until("Write t i")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("Taking logs")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("The log of t i is")
            self.play(FadeIn(why), run_time=0.8)

    def canonical(self):
        self.slide("canonical-link", "The canonical link", book_section="s-the-canonical-link")
        defn = kit.callout("definition", r"A link is \textbf{canonical} when it sets the linear predictor equal to "
                           r"the natural parameter $\theta$ of the response's exponential family: $\eta = \theta$. "
                           r"The logit is canonical for Bernoulli, the log for Poisson.", self.tier, width=12.0,
                           size=th.SIZE_SMALL)
        chain = kit.formula(r"\frac{\partial \ell_i}{\partial\boldsymbol\beta}", r"=",
                            r"\frac{\partial \ell_i}{\partial\theta_i}", r"\quad\cdot\quad",
                            r"\frac{\partial\theta_i}{\partial\eta_i}", r"\quad\cdot\quad",
                            r"\frac{\partial\eta_i}{\partial\boldsymbol\beta}", size=th.SIZE_MATH_SMALL)
        caps = VGroup(
            kit.prose(r"$y_i-\mu_i$", size=th.SIZE_SMALL, color=self.color, width=2.6),
            kit.prose(r"$1$ if canonical", size=th.SIZE_SMALL, color=self.colors[1], width=2.8),
            kit.prose(r"$\mathbf{x}_i$", size=th.SIZE_SMALL, color=self.color, width=1.6),
        ).arrange(RIGHT, buff=0.9)
        probit = kit.prose(r"A non-canonical link, such as the probit for a binary response, leaves an extra "
                           r"derivative in the middle, and the score no longer reduces to "
                           r"$X^\top(\mathbf y - \boldsymbol\mu)$.", size=th.SIZE_SMALL, color=th.INK_3, width=12.0)
        col = VGroup(defn, chain, caps, probit).arrange(DOWN, buff=0.4)
        self.place(col)
        cross = Cross(chain[4], stroke_color=self.colors[1], stroke_width=4, scale_factor=0.9)
        with self.narrate(
            "The logit for Bernoulli and the log for Poisson share a property. "
            "Each sets the linear predictor equal to the natural parameter of the response's exponential family. "
            "A link with that property is called canonical. "
            "Here is why it tidies the score. "
            "By the chain rule, the derivative of one observation's log-likelihood passes through the natural "
            "parameter and then the linear predictor. "
            "The first factor is y i minus mu i, and the last is x i. "
            "Under the canonical link, theta is eta, so the middle factor is 1 and drops out. "
            "A non-canonical link, such as the probit, keeps an extra derivative there, and the score no longer "
            "simplifies the same way."
        ) as t:
            self.play(FadeIn(defn, shift=UP * 0.1), run_time=1.0)
            t.wait_until("By the chain rule")
            self.play(Write(chain), run_time=1.6)
            t.wait_until("The first factor")
            self.play(FadeIn(caps[0]), FadeIn(caps[2]), run_time=0.8)
            t.wait_until("Under the canonical")
            self.play(FadeIn(caps[1]), run_time=0.6)
            self.play(Create(cross), run_time=0.6)
            t.wait_until("A non-canonical")
            self.play(FadeIn(probit), run_time=0.8)

    def irls_slide(self):
        self.slide("irls", "Fitting by iteratively reweighted least squares",
                   book_section="s-fitting-by-iteratively-reweighted-least-squares")
        newton = kit.formula(r"\boldsymbol\beta^{(t+1)} = \boldsymbol\beta^{(t)} + I(\boldsymbol\beta^{(t)})^{-1}"
                             r"U(\boldsymbol\beta^{(t)})", size=th.SIZE_MATH_SMALL - 2)
        wls = kit.formula(r"\boldsymbol\beta^{(t+1)} = (X^\top W X)^{-1}X^\top W\mathbf z", size=th.SIZE_MATH_SMALL - 2,
                          color=self.color)
        parts = kit.formula(r"w_i = \frac{(\partial\mu_i/\partial\eta_i)^2}{\operatorname{Var}(Y_i)}, \qquad "
                            r"z_i = \eta_i^{(t)} + \frac{y_i - \mu_i^{(t)}}{\partial\mu_i/\partial\eta_i}",
                            size=th.SIZE_MATH_SMALL - 4)
        left = VGroup(newton, wls, parts).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        nodes = ["current $\\boldsymbol\\beta^{(t)}$", "fitted $\\eta_i$, $\\mu_i$", "weights $W$, working $\\mathbf z$",
                 "weighted least squares"]
        r = 1.55
        pos = [r * np.array([np.cos(a), np.sin(a), 0]) for a in [PI / 2, 0, -PI / 2, PI]]
        boxes = VGroup()
        for text, p in zip(nodes, pos):
            lab = kit.prose(text, size=th.SIZE_LABEL, color=th.INK_2, width=None)
            panel = RoundedRectangle(width=lab.width + 0.35, height=lab.height + 0.3, corner_radius=0.1,
                                     fill_color=th.tint(self.color, 0.08), fill_opacity=1, stroke_color=self.color,
                                     stroke_width=1.5)
            boxes.add(VGroup(panel, lab).move_to(p))
        arcs = VGroup(*[CurvedArrow(boxes[i].get_critical_point(d1), boxes[(i + 1) % 4].get_critical_point(d2),
                                    angle=-PI / 3, color=th.INK_4, stroke_width=2.5, tip_length=0.15)
                        for i, (d1, d2) in enumerate([(RIGHT, UP), (DOWN, RIGHT), (LEFT, DOWN), (UP, LEFT)])])
        loop = VGroup(arcs, boxes)
        row = VGroup(left, loop).arrange(RIGHT, buff=0.7)
        self.place(row)
        with self.narrate(
            "Because the score has no closed form, software uses Newton's method. "
            "Guess beta, then step by the inverse information times the score, and repeat until the updates "
            "stop moving. "
            "For a generalised linear model, that step can be rewritten as an ordinary weighted least squares "
            "fit. "
            "The weights and a working response, z, are both computed from the current fit. "
            "Each step linearises the mean around the current fit and solves a weighted least squares problem. "
            "Then the fit has moved, so the weights are stale. Recompute them, and solve again. "
            "That loop is iteratively reweighted least squares."
        ) as t:
            t.wait_until("Guess beta")
            self.play(Write(newton), run_time=1.4)
            t.wait_until("For a generalised")
            self.play(Write(wls), run_time=1.2)
            t.wait_until("The weights and")
            self.play(FadeIn(parts), run_time=1.0)
            t.wait_until("Each step linearises")
            self.play(LaggedStart(*[FadeIn(b) for b in boxes], lag_ratio=0.25), run_time=1.2)
            t.wait_until("Then the fit")
            self.play(LaggedStart(*[Create(a) for a in arcs], lag_ratio=0.3), run_time=1.6)

    def deviance(self):
        self.slide("deviance", "Deviance, overdispersion, and quasi-likelihood",
                   book_section="s-deviance-overdispersion-and-quasi-likelihood")
        dev = kit.formula(r"D = 2\left[\ell(\boldsymbol\beta_{\text{saturated}}) - \ell(\hat{\boldsymbol\beta})\right]",
                          size=th.SIZE_MATH_SMALL)
        dev_note = kit.prose(r"The saturated model fits one parameter per observation: the ceiling. Comparing "
                             r"deviances of nested models tests the extra parameters.", size=th.SIZE_SMALL,
                             color=th.INK_2, width=5.4)
        quasi = kit.prose(r"\textbf{Quasi-likelihood}: $\operatorname{Var}(Y_i) = \phi\mu_i$, with $\phi$ "
                          r"estimated. Same coefficients, wider standard errors.", size=th.SIZE_SMALL,
                          color=self.color, width=5.4)
        left = VGroup(dev, dev_note, quasi).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        r = kit.rng(2311)
        counts = r.negative_binomial(2.5, 1 / 3, 4000)
        ks = np.arange(0, 21)
        freq = np.array([(counts == k).mean() for k in ks])
        ax = kit.axes([-0.5, 20.5, 5], [0, 0.2, 0.05], width=5.6, height=3.2, show_y_axis=False,
                      x_numbers=[0, 5, 10, 15, 20], x_label=r"\text{count}")
        bars = kit.bars(ax, np.arange(-0.5, 20.51, 1.0), freq, color=self.colors[1], fill_opacity=0.35)
        pois = VGroup(*[Dot(ax.c2p(k, stats.poisson.pmf(k, 5)), radius=0.06, color=self.color) for k in ks])
        key = kit.legend([(r"\text{observed, variance } 14", self.colors[1]),
                          (r"\text{Poisson, variance } 5", self.color)])
        key.move_to(ax.c2p(14.5, 0.155))
        cap = kit.prose(r"4000 counts with mean about 5.", size=th.SIZE_LABEL, color=th.INK_3, width=None)
        right = VGroup(cap, VGroup(ax, bars, pois, key)).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        row = VGroup(left, right).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "The deviance generalises the residual sum of squares. "
            "It is twice the gap between the log-likelihood of the saturated model, which fits one parameter per "
            "observation, and that of your fit. "
            "Comparing the deviances of two nested models tests whether the extra parameters earned their place. "
            "The Poisson model assumes the variance equals the mean exactly. "
            "Real counts often spread more: here the mean is about 5 but the variance is about 14, and the long "
            "tail is far heavier than Poisson allows. "
            "Left alone, this overdispersion makes the standard errors too small. "
            "Quasi-likelihood adds a dispersion parameter, estimated from the data, which widens the standard "
            "errors and leaves the coefficients unchanged."
        ) as t:
            self.play(Write(dev), run_time=1.2)
            t.wait_until("It is twice")
            self.play(FadeIn(dev_note), run_time=0.8)
            t.wait_until("The Poisson model")
            self.play(Create(ax), FadeIn(cap), LaggedStart(*[FadeIn(p) for p in pois], lag_ratio=0.03), run_time=1.2)
            t.wait_until("Real counts often")
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.03), FadeIn(key), run_time=1.6)
            t.wait_until("Quasi-likelihood adds")
            self.play(FadeIn(quasi), run_time=0.8)

    def assumptions(self):
        self.slide("assumptions", "Assumptions, and when they fail", book_section="s-assumptions-and-when-they-fail")
        items = kit.bullets(
            [
                r"\textbf{The link is right.} A curved log-odds makes the fitted probabilities off in one direction.",
                r"\textbf{The mean-variance relationship is right.} Overdispersion makes standard errors too small.",
                r"\textbf{Observations are independent.} Clusters and repeated measures understate the errors.",
                r"\textbf{The classes are not separable.} Otherwise the score has no finite solution.",
                r"\textbf{The linear predictor has the right terms.} An omitted term biases every coefficient.",
            ],
            size=th.SIZE_SMALL,
            width=12.4,
            buff=0.32,
        )
        self.place(items, "top-left")
        with self.narrate(
            "Five assumptions carry the model. "
            "The link must be right: if the log-odds really curves, the fitted probabilities are off in the same "
            "direction across a range of x. "
            "The mean-variance relationship must be right, or the standard errors are too small. "
            "Observations must be independent; clusters and repeated measures break that. "
            "The classes must not be separable, or the coefficients run off to infinity. "
            "And the linear predictor needs the right terms, because one omitted interaction biases every "
            "coefficient."
        ) as t:
            for i, cue in enumerate(["The link must", "The mean-variance", "Observations must", "The classes must",
                                     "And the linear"]):
                t.wait_until(cue)
                self.play(FadeIn(items[i], shift=RIGHT * 0.15), run_time=0.6)

    def worked_first(self):
        self.slide("worked-first-step", "Worked example: the first IRLS step", book_section="s-a-worked-example")
        rows = [[f"${int(x)}$", f"${int(y)}$", "$0.5$", "$0.25$", f"${int((y - 0.5) / 0.25)}$"]
                for x, y in zip(XS, YS)]
        tab = kit.table(rows, header=["$x_i$", "$y_i$", "$p_i$", "$w_i$", "$z_i$"], align="r", size=th.SIZE_SMALL,
                        row_gap=0.24, col_gap=0.7)
        rules = kit.prose(r"Start at $\boldsymbol\beta^{(0)} = (0, 0)$: every $\eta_i = 0$. Then "
                          r"$p_i = 1/(1+e^0)$, $w_i = p_i(1-p_i)$, and $z_i = \eta_i + (y_i - p_i)/w_i$.",
                          size=th.SIZE_SMALL, color=th.INK_2, width=5.2)
        ax = kit.axes([-1.5, 2.5, 1], [0, 1, 0.5], width=4.6, height=2.8, x_numbers=[-1, 0, 1, 2],
                      y_numbers=[0, 0.5, 1], decimals=1, x_label="x", y_label="y")
        dots = kit.scatter(ax, XS, YS, color=th.INK_2, radius=0.08, opacity=1.0)
        flat = DashedLine(ax.c2p(-1.5, 0.5), ax.c2p(2.5, 0.5), color=self.color, stroke_width=3)
        left = VGroup(rules, VGroup(ax, dots, flat)).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(left, tab).arrange(RIGHT, buff=0.8)
        self.place(row)
        with self.narrate(
            "Here is the algorithm by hand. "
            "Four observations have x equal to minus 1, 0, 1, and 2, and outcomes 0, 1, 0, 1. "
            "Start at beta equal to zero, zero. "
            "Every linear predictor is 0, so every fitted probability is 0.5: the flat line. "
            "Each weight is p times 1 minus p, which is 0.25. "
            "The working response is eta plus y minus p over w, so it is minus 2 for every 0 and plus 2 for "
            "every 1."
        ) as t:
            self.play(Create(ax), FadeIn(dots), FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=1.0)
            t.wait_until("Four observations")
            self.play(*[FadeIn(tab.cells[r][c]) for r in range(1, 5) for c in (0, 1)], run_time=0.8)
            t.wait_until("Start at beta")
            self.play(FadeIn(rules), run_time=0.8)
            t.wait_until("Every linear predictor")
            self.play(Create(flat), *[FadeIn(tab.cells[r][2]) for r in range(1, 5)], run_time=1.0)
            t.wait_until("Each weight is")
            self.play(*[FadeIn(tab.cells[r][3]) for r in range(1, 5)], run_time=0.7)
            t.wait_until("The working response")
            self.play(*[FadeIn(tab.cells[r][4]) for r in range(1, 5)], run_time=0.7)

    def worked_repeat(self):
        self.slide("worked-iterations", "Worked example: solve, then repeat", book_section="s-a-worked-example")
        sys_ = kit.formula(r"X^\top W X = \begin{bmatrix}1 & 0.5 \\ 0.5 & 1.5\end{bmatrix},\quad "
                           r"X^\top W\mathbf z = \begin{bmatrix}0 \\ 1\end{bmatrix}", size=th.SIZE_MATH_SMALL - 4)
        sol = kit.formula(r"\boldsymbol\beta^{(1)} = (-0.4,\ 0.8)", size=th.SIZE_MATH_SMALL - 2, color=self.color)
        path = irls(YS, 3)
        rows = [[f"${k + 1}$", f"${b[0]:.3f}$", f"${b[1]:.3f}$"] for k, b in enumerate(path)]
        tab = kit.table(rows, header=["step", r"$\beta_0$", r"$\beta_1$"], align="r", size=th.SIZE_SMALL,
                        row_gap=0.22)
        left = VGroup(sys_, sol, tab).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        ax = kit.axes([-1.5, 2.5, 1], [0, 1, 0.5], width=5.4, height=3.4, x_numbers=[-1, 0, 1, 2],
                      y_numbers=[0, 0.5, 1], decimals=1, x_label="x", y_label="y")
        dots = kit.scatter(ax, XS, YS, color=th.INK_2, radius=0.08, opacity=1.0)
        b0 = ValueTracker(0.0)
        b1 = ValueTracker(0.0)
        curve = always_redraw(lambda: ax.plot(lambda x: float(expit(b0.get_value() + b1.get_value() * x)),
                                              x_range=[-1.5, 2.5, 0.02], color=self.color, stroke_width=4))
        plot = VGroup(ax, dots)
        row = VGroup(left, plot).arrange(RIGHT, buff=0.8)
        self.place(row)
        with self.narrate(
            "With the weights all 0.25, X transpose W X and X transpose W z are these small matrices. "
            "Solving gives a slope of 0.8 and an intercept of minus 0.4. "
            "One step already tilts the curve the way the data lean: y tends to rise with x. "
            "Now recompute the probabilities, weights, and working response from the new beta, and solve again. "
            "Two more steps reach minus 0.454 and 0.908, to three decimal places, and further steps change "
            "nothing at that precision."
        ) as t:
            self.add(curve)
            self.play(Create(ax), FadeIn(dots), Write(sys_), run_time=1.4)
            t.wait_until("Solving gives")
            self.play(FadeIn(sol), run_time=0.8)
            t.wait_until("One step already")
            self.play(b0.animate.set_value(path[0][0]), b1.animate.set_value(path[0][1]), FadeIn(tab.rules),
                      FadeIn(VGroup(*tab.cells[0])), FadeIn(VGroup(*tab.cells[1])), run_time=1.4)
            t.wait_until("Two more steps")
            for k in (1, 2):
                self.play(b0.animate.set_value(path[k][0]), b1.animate.set_value(path[k][1]),
                          FadeIn(VGroup(*tab.cells[k + 1])), run_time=1.0)

    def separation(self):
        self.slide("separation", "When the steps never settle", book_section="s-a-worked-example")
        y_sep = np.array([0.0, 0.0, 1.0, 1.0])
        path = irls(y_sep, 6)
        ax = kit.axes([-1.5, 2.5, 1], [0, 1, 0.5], width=5.6, height=3.4, x_numbers=[-1, 0, 1, 2],
                      y_numbers=[0, 0.5, 1], decimals=1, x_label="x", y_label="y")
        dots = kit.scatter(ax, XS, y_sep, color=th.INK_2, radius=0.08, opacity=1.0)
        cut = kit.vline(ax, 0.5, 1.0, color=th.BAD)
        cut_tag = kit.math_label(r"x = 0.5", size=th.SIZE_LABEL, color=th.BAD).next_to(ax.c2p(0.5, 1.0), UP, 0.08)
        b0 = ValueTracker(0.0)
        b1 = ValueTracker(0.0)
        curve = always_redraw(lambda: ax.plot(lambda x: float(expit(b0.get_value() + b1.get_value() * x)),
                                              x_range=[-1.5, 2.5, 0.01], color=self.color, stroke_width=4))
        plot = VGroup(ax, dots, cut, cut_tag)
        rows = [[f"${k + 1}$", f"${b[1]:.2f}$"] for k, b in enumerate(path)]
        tab = kit.table(rows, header=["step", r"$\beta_1$"], align="r", size=th.SIZE_SMALL, row_gap=0.1)
        note = kit.prose(r"$y = (0, 0, 1, 1)$: $x = 0.5$ separates the outcomes. The slope grows without bound.",
                         size=th.SIZE_SMALL, color=th.INK_2, width=4.4)
        side = VGroup(note, tab).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.7)
        self.place(row)
        with self.narrate(
            "Change the outcomes to 0, 0, 1, 1. "
            "Now the point x equals 0.5 separates the failures from the successes perfectly. "
            "Run the same steps. "
            "The slope goes 1.6, then 2.84, then 4.53, and keeps climbing. "
            "Every step makes the curve steeper, because a steeper curve always fits these points a little "
            "better. "
            "The iteration never settles, and software reports a warning or a suspiciously huge standard error."
        ) as t:
            self.add(curve)
            self.play(Create(ax), FadeIn(dots), run_time=0.9)
            t.wait_until("Now the point")
            self.play(Create(cut), FadeIn(cut_tag), FadeIn(note), run_time=0.9)
            t.wait_until("Run the same")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.5)
            for k in range(6):
                self.play(b0.animate.set_value(path[k][0]), b1.animate.set_value(path[k][1]),
                          FadeIn(VGroup(*tab.cells[k + 1])), run_time=0.9)
