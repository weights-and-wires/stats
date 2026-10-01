"""Chapter 9, postgraduate tier: the exponential family template.

Teaches from content/chapters/09-the-standard-families/postgrad.md.
Numbers (checked with scipy / algebra):

- Poisson: A(η) = e^η, so A'(η) = A''(η) = e^η = λ (mean = variance).
- Bernoulli: η = log(p/(1-p)), A(η) = log(1+e^η), A'(η) = e^η/(1+e^η) = p.
  At p = 0.04, η = log(0.04/0.96) ≈ −3.178, and A'(η) = 0.04.
- Normal(μ, fixed σ²): η = μ/σ², A(η) = σ² η²/2, A'(η) = σ² η = μ.
- Gamma(fixed α, rate λ): η = −λ, A(η) = −α log(−η), A'(η) = α/(−η) = α/λ.
- N(θ, θ²): η₁ = 1/θ, η₂ = −η₁²/2 (parabola; curved family).
- Uniform(0, θ): n(θ − X_{(n)}) → Exp(rate 1/θ); for θ = 1, P(n(1−max) > 1)
  → e^{−1} ≈ 0.3679.
"""

from manim import *
from scipy import stats

import kit
from kit import theme as th


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "The standard families, as one template. Which distributions keep appearing, and why those?"
            )
        )
        self.one_template()
        self.ef_form()
        self.table()
        self.cumulants()
        self.poisson_check()
        self.bernoulli_check()
        self.curved()
        self.location_scale()
        self.why_tractable()
        self.conjugacy()
        self.uniform_breaks()
        self.conditions()
        self.closing_slide(
            [
                r"Exponential family: $h(x)\exp\{\eta T(x)-A(\eta)\}$.",
                r"$A'(\eta)=\mathbb{E}[T]$, $A''(\eta)=\operatorname{Var}(T)$.",
                r"Full vs curved; location-scale is a separate property.",
                r"Support depending on $\theta$ (Uniform) breaks the template.",
            ],
            narration=(
                "Here is what to keep. An exponential family is h of x times e to the η T of x minus A of η. "
                "Differentiating A once and twice recovers the mean and variance of the sufficient statistic. "
                "Full rank lets η roam freely; a curved family forces η onto a lower-dimensional path. "
                "Location-scale structure is a separate property from the exponential form. "
                "A support that moves with θ, such as Uniform from 0 to θ, breaks the template. "
                "The next chapter is Several variables at once."
            ),
            stepping_up=(
                "The research lecture asks what happens when A has no closed form: mixtures, simulators, "
                "and energy-based models."
            ),
            book_section="s-stepping-up",
        )

    def one_template(self):
        self.slide("one-template", "Five constructions, one algebraic template",
                   book_section="s-what-you-already-know")
        left = kit.callout(
            "note",
            r"Undergraduate: separate counting, limit, memorylessness, and MGF arguments for each family.",
            self.tier, title="Before", width=6.0, size=th.SIZE_SMALL,
        )
        right = kit.callout(
            "result",
            r"Postgraduate: binomial, Poisson, normal, gamma, and beta are instances of one form. "
            r"Mean and variance drop out by differentiating a single function $A$.",
            self.tier, title="Now", width=6.0, size=th.SIZE_SMALL,
        )
        row = VGroup(left, right).arrange(RIGHT, buff=0.45, aligned_edge=UP)
        q = kit.prose(
            r"Why did the same two facts — read the mean and variance without a fresh integral — keep "
            r"turning up?",
            size=th.SIZE_SMALL, color=th.INK_2, width=12.4,
        )
        col = VGroup(row, q).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "The undergraduate lecture built binomial, Poisson, normal, gamma, and beta from separate "
            "arguments. "
            "Each derivation worked, and none of them explained why the mean and variance could always be "
            "read off without a fresh integral. "
            "This lecture replaces five constructions with one algebraic template. "
            "The recurring convenience is a structural property of that template, not a coincidence."
        ) as t:
            self.play(FadeIn(left), run_time=0.9)
            t.wait_until("This lecture replaces")
            self.play(FadeIn(right), run_time=0.9)
            t.wait_until("The recurring")
            self.play(FadeIn(q), run_time=0.7)

    def ef_form(self):
        self.slide("ef-form", "The exponential family", book_section="s-the-exponential-family")
        form = kit.formula(
            r"f(x\mid\theta)=h(x)\exp\bigl\{\eta(\theta)\,T(x)-A\bigl(\eta(\theta)\bigr)\bigr\}"
        )
        parts = kit.bullets(
            [
                r"$h(x)\ge 0$: base measure, independent of $\theta$.",
                r"$T(x)$: sufficient statistic.",
                r"$\eta$: natural parameter; canonical form uses $\eta$ directly.",
                r"$A(\eta)=\log\int h(x)e^{\eta T(x)}\,dx$: log-partition (cumulant) function.",
            ],
            width=12.0, size=th.SIZE_SMALL,
        )
        col = VGroup(form, parts).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col, "top")
        with self.narrate(
            "A family is a one-parameter exponential family when its density or mass function factors as "
            "h of x times an exponential of η of θ times T of x, minus A of η. "
            "The function h does not depend on θ. "
            "T is a sufficient statistic. "
            "η is the natural parameter, and reparameterising by η gives the canonical form. "
            "A of η is fixed entirely by the requirement that the density integrate to 1: it is the log "
            "of the integral of h e to the η T."
        ) as t:
            self.play(Write(form), run_time=1.4)
            for i, cue in enumerate(["The function h", "T is a sufficient", "η is the natural",
                                     "A of η is fixed"]):
                t.wait_until(cue)
                self.play(FadeIn(parts[i], shift=RIGHT * 0.1), run_time=0.55)

    def table(self):
        self.slide("ef-table", "Four families in the template", book_section="s-the-exponential-family")
        rows = [
            [r"Bernoulli($p$)", r"$\log\frac{p}{1-p}$", r"$x$", r"$\log(1+e^{\eta})$"],
            [r"Poisson($\lambda$)", r"$\log\lambda$", r"$x$", r"$e^{\eta}$"],
            [r"Normal($\mu$, fixed $\sigma^{2}$)", r"$\mu/\sigma^{2}$", r"$x$",
             r"$\sigma^{2}\eta^{2}/2$"],
            [r"Gamma(fixed $\alpha$, rate $\lambda$)", r"$-\lambda$", r"$x$",
             r"$-\alpha\log(-\eta)$"],
        ]
        tab = kit.table(rows, header=[r"Family", r"$\eta(\theta)$", r"$T(x)$", r"$A(\eta)$"],
                        align=["l", "c", "c", "c"])
        note = kit.prose(
            r"Binomial($n$ fixed) shares Bernoulli's $\eta$. Beta is a two-parameter exponential family "
            r"with $T=(\log x,\log(1-x))$.",
            size=th.SIZE_SMALL, color=th.INK_3, width=12.2,
        )
        col = VGroup(tab, note).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "Four of the undergraduate families fit the template directly. "
            "For Bernoulli, η is the log odds, T is x, and A is log of one plus e to the η. "
            "For Poisson, η is log λ, T is x, and A is e to the η. "
            "For a normal with fixed variance, η is μ over σ squared. "
            "For a gamma with fixed shape, η is minus the rate. "
            "The binomial with n fixed shares the Bernoulli natural parameter, and beta is the "
            "two-parameter version with sufficient statistic log x and log of one minus x."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.8)
            t.wait_until("For Bernoulli")
            self.play(FadeIn(VGroup(*tab.cells[1])), run_time=0.55)
            t.wait_until("For Poisson")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.55)
            t.wait_until("For a normal")
            self.play(FadeIn(VGroup(*tab.cells[3])), run_time=0.55)
            t.wait_until("For a gamma")
            self.play(FadeIn(VGroup(*tab.cells[4])), FadeIn(note), run_time=0.8)

    def cumulants(self):
        self.slide("cumulants", "Mean and variance from derivatives of A",
                   book_section="s-cumulants-from-the-log-partition-function")
        d = kit.Derivation(
            [
                r"\int h(x)\exp\{\eta T(x)-A(\eta)\}\,dx &= 1\quad\text{for every }\eta",
                r"\frac{d}{d\eta}\Rightarrow\ \mathbb{E}[T(X)]-A'(\eta) &= 0",
                r"A'(\eta)&=\mathbb{E}[T(X)]",
                r"A''(\eta)&=\operatorname{Var}(T(X))",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        box = kit.callout(
            "theorem",
            r"Under the regularity of a full exponential family, every moment you need is a derivative "
            r"of one function.",
            self.tier, width=12.2, size=th.SIZE_SMALL,
        )
        col = VGroup(d, box).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        self.place(col, "top")
        with self.narrate(
            "Because the density integrates to 1 for every η, differentiate both sides with respect to η "
            "and swap the derivative with the integral. "
            "The result is that the expectation of T equals A prime of η. "
            "Differentiate again, and the variance of T equals A double prime of η. "
            "So every moment you need is a derivative of one function."
        ) as t:
            self.play(d.show(0), run_time=1.0)
            t.wait_until("differentiate both")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("The result is")
            self.play(d.show(2), run_time=0.9)
            t.wait_until("Differentiate again")
            self.play(d.show(3), FadeIn(box), run_time=1.1)

    def poisson_check(self):
        self.slide("poisson-check", "Check: Poisson in one line each",
                   book_section="s-cumulants-from-the-log-partition-function")
        d = kit.Derivation(
            [
                r"A(\eta)=e^{\eta},\qquad \eta=\log\lambda",
                r"A'(\eta)=e^{\eta}=\lambda=\mathbb{E}[X]",
                r"A''(\eta)=e^{\eta}=\lambda=\operatorname{Var}(X)",
            ],
            size=th.SIZE_MATH,
        )
        note = kit.prose(
            r"The undergraduate tier needed two separate sums. Here both moments fall out of $A$.",
            size=th.SIZE_SMALL, color=th.INK_3, width=12.0,
        )
        col = VGroup(d, note).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col, "top")
        with self.narrate(
            "For the Poisson, A of η is e to the η, which equals λ. "
            "A prime is again e to the η, so the mean is λ. "
            "A double prime is the same, so the variance is λ. "
            "Two facts that used to take two separate sums now take one differentiation each."
        ) as t:
            self.play(d.show(0), run_time=0.9)
            t.wait_until("A prime")
            self.play(d.show(1), run_time=0.9)
            t.wait_until("A double")
            self.play(d.show(2), FadeIn(note), run_time=1.0)

    def bernoulli_check(self):
        self.slide("bernoulli-check", "The same derivatives recover p",
                   book_section="s-cumulants-from-the-log-partition-function")
        d = kit.Derivation(
            [
                r"A(\eta)=\log(1+e^{\eta}),\qquad \eta=\log\frac{p}{1-p}",
                r"A'(\eta)=\frac{e^{\eta}}{1+e^{\eta}}=p=\mathbb{E}[X]",
                r"A''(\eta)=p(1-p)=\operatorname{Var}(X)",
            ],
            size=th.SIZE_MATH,
        )
        note = kit.prose(
            r"At the factory defect rate $p=0.04$, $\eta=\log(0.04/0.96)\approx -3.178$, and $A'(\eta)$ "
            r"returns $0.04$.",
            size=th.SIZE_SMALL, color=th.INK_3, width=12.0,
        )
        col = VGroup(d, note).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col, "top")
        with self.narrate(
            "The same two derivatives work for a Bernoulli trial. "
            "A of η is the log of one plus e to the η, and η is the log odds. "
            "Differentiate once: e to the η over one plus e to the η is exactly p, the mean. "
            "Differentiate again, and you get p times one minus p, the variance. "
            "At the factory defect rate of 0.04, η is about minus 3.178, and the first derivative returns "
            "0.04. No fresh sum is required."
        ) as t:
            self.play(d.show(0), run_time=1.0)
            t.wait_until("Differentiate once")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("Differentiate again")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("At the factory")
            self.play(FadeIn(note), run_time=0.7)

    def curved(self):
        self.slide("curved", "Full versus curved families",
                   book_section="s-curved-versus-full-families")
        full = kit.callout(
            "definition",
            r"Full rank: $\eta$ ranges over an open set in $\mathbb{R}^{k}$ with no constraint between "
            r"coordinates.",
            self.tier, title="Full", width=6.0, size=th.SIZE_SMALL,
        )
        curved = kit.callout(
            "definition",
            r"Curved: a lower-dimensional parameter forces $\eta$ onto a curve inside that open set.",
            self.tier, title="Curved", width=6.0, size=th.SIZE_SMALL,
        )
        d = kit.Derivation(
            [
                r"N(\mu,\sigma^{2}):\ \eta_{1}=\mu/\sigma^{2},\ \eta_{2}=-1/(2\sigma^{2})"
                r"\quad\text{(open in }\mathbb{R}^{2})",
                r"N(\theta,\theta^{2}):\ \eta_{1}=1/\theta,\ \eta_{2}=-\eta_{1}^{2}/2"
                r"\quad\text{(a parabola)}",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        # Simple parabola sketch
        ax = kit.axes([-3, 3, 1], [-5, 0.5, 1], width=4.5, height=2.6, show_y_axis=True,
                      x_numbers=[-2, 0, 2])
        parabola = ax.plot(lambda x: -0.5 * x ** 2, x_range=[-2.8, 2.8], color=self.color,
                           stroke_width=3)
        xlab = kit.math_label(r"\eta_{1}", size=th.SIZE_LABEL).next_to(ax, DOWN, buff=0.12)
        ylab = kit.math_label(r"\eta_{2}", size=th.SIZE_LABEL).next_to(ax, LEFT, buff=0.12)
        plot = VGroup(ax, parabola, xlab, ylab)
        top = VGroup(full, curved).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        bottom = VGroup(d, plot).arrange(RIGHT, buff=0.5)
        col = VGroup(top, bottom).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "A family is full rank when the natural parameter ranges freely over an open set. "
            "It is curved when a lower-dimensional parameter forces η onto a curve inside that set. "
            "The unconstrained normal has two free natural parameters. "
            "Setting mean equal to θ and variance equal to θ squared forces η two to equal minus η one "
            "squared over 2: a parabola. "
            "Curvature costs you the clean cumulant identities, because A is now restricted to the curve."
        ) as t:
            self.play(FadeIn(full), FadeIn(curved), run_time=1.0)
            t.wait_until("The unconstrained")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("Setting mean")
            self.play(d.show(1), Create(ax), Create(parabola), FadeIn(xlab), FadeIn(ylab),
                      run_time=1.5)

    def location_scale(self):
        self.slide("location-scale", "Location-scale is a separate property",
                   book_section="s-location-scale-families-and-their-group-structure")
        form = kit.formula(
            r"\Bigl\{f_{0}\!\bigl((x-\mu)/\sigma\bigr)/\sigma:\ \mu\in\mathbb{R},\ \sigma>0\Bigr\}"
        )
        group = kit.prose(
            r"Pairs $(\mu,\sigma)$ compose as the affine group: "
            r"$(\mu_{1},\sigma_{1})\ast(\mu_{2},\sigma_{2})=(\mu_{1}+\sigma_{1}\mu_{2},\ \sigma_{1}\sigma_{2})$.",
            size=th.SIZE_SMALL, color=th.INK_2, width=12.2,
        )
        items = kit.bullets(
            [
                r"Standardising works because $(X-\mu)/\sigma$ applies the group's inverse.",
                r"Normal and uniform are location-scale; Cauchy is location-scale but not exponential.",
                r"Being location-scale and being exponential are independent properties.",
            ],
            width=12.0, size=th.SIZE_SMALL,
        )
        col = VGroup(form, group, items).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        self.place(col, "top")
        with self.narrate(
            "A location-scale family is built by shifting and scaling a fixed density f zero. "
            "The pairs μ, σ compose under the affine group, and that is why standardising works: "
            "subtracting μ and dividing by σ is the group's own inverse applied to the data. "
            "Normal and uniform are location-scale families. "
            "Cauchy is location-scale but not exponential, because it has no moment generating function. "
            "The two properties are independent: a family can hold either, both, or neither."
        ) as t:
            self.play(Write(form), run_time=1.2)
            t.wait_until("The pairs")
            self.play(FadeIn(group), run_time=0.8)
            for i, cue in enumerate(["Normal and uniform", "Cauchy is", "The two properties"]):
                t.wait_until(cue)
                self.play(FadeIn(items[i], shift=RIGHT * 0.1), run_time=0.55)

    def why_tractable(self):
        self.slide("why-tractable", "Why exponential families keep recurring",
                   book_section="s-why-exponential-families-make-everything-else-tractable")
        items = kit.bullets(
            [
                r"Pitman–Koopman–Darmois: fixed-dimension sufficient statistics (support free of $\theta$) "
                r"characterise exponential families.",
                r"Completeness of $T$ plus Lehmann–Scheffé yields unique MVUEs.",
                r"Conjugacy: an exponential prior updates to an exponential posterior.",
                r"GLMs with the canonical link have a concave log-likelihood.",
            ],
            width=12.2, size=th.SIZE_SMALL, buff=0.32,
        )
        self.place(items, "top-left")
        with self.narrate(
            "Four consequences explain why this template dominates the rest of the subject. "
            "Among families whose support does not depend on θ, only exponential families admit a "
            "sufficient statistic whose dimension stays fixed as n grows. "
            "That statistic is complete for a full-rank family, so Lehmann Scheffé turns any unbiased "
            "function of it into the unique minimum-variance unbiased estimator. "
            "Conjugate priors exist because the exponential form reproduces itself under Bayes' rule. "
            "And generalised linear models with the canonical link inherit a concave log-likelihood."
        ) as t:
            for i, cue in enumerate(["Among families", "That statistic is complete",
                                     "Conjugate priors", "And generalised"]):
                t.wait_until(cue)
                self.play(FadeIn(items[i], shift=RIGHT * 0.12), run_time=0.6)

    def conjugacy(self):
        self.slide("conjugacy", "The exponential form reproduces itself",
                   book_section="s-why-exponential-families-make-everything-else-tractable")
        like = kit.formula(r"\text{likelihood}\propto\exp\{\eta\cdot T-nA(\eta)\}", size=th.SIZE_MATH_SMALL)
        prior = kit.formula(r"\text{prior}\propto\exp\{\eta\cdot\tau_{0}-n_{0}A(\eta)\}",
                            size=th.SIZE_MATH_SMALL)
        post = kit.formula(
            r"\text{posterior}\propto\exp\{\eta\cdot(\tau_{0}+T)-(n_{0}+n)A(\eta)\}",
            size=th.SIZE_MATH_SMALL, color=self.color,
        )
        note = kit.prose(
            r"Conjugate priors exist because the exponential form multiplies into a copy of itself. "
            r"The updated statistics are $(\tau_{0}+T,\ n_{0}+n)$.",
            size=th.SIZE_SMALL, color=th.INK_2, width=12.0,
        )
        col = VGroup(like, prior, post, note).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        self.place(col, "top")
        with self.narrate(
            "Conjugacy is closure of the exponential form under Bayes' rule. "
            "An exponential family likelihood from a sample of size n has the form e to the η dot T, minus "
            "n times A of η. "
            "Choose a prior of the matching form, with prior statistics τ zero and n zero. "
            "Multiply, and the posterior is the same family, with statistics τ zero plus T, and n zero "
            "plus n. "
            "Conjugate priors exist precisely because the exponential form reproduces itself under "
            "multiplication. "
            "That is why a beta prior stays beta after binomial data, and a gamma prior stays gamma after "
            "Poisson data."
        ) as t:
            self.play(Write(like), run_time=1.1)
            t.wait_until("Choose a prior")
            self.play(Write(prior), run_time=1.1)
            t.wait_until("Multiply")
            self.play(Write(post), run_time=1.2)
            t.wait_until("Conjugate priors exist")
            self.play(FadeIn(note), run_time=0.7)

    def uniform_breaks(self):
        self.slide("uniform-breaks", "Uniform(0, θ) refuses the template",
                   book_section="s-where-the-conditions-bite")
        why = kit.callout(
            "warning",
            r"Exponential form needs support $\{x:f(x\mid\theta)>0\}$ the same for every $\theta$. "
            r"Uniform$(0,\theta)$ has support $[0,\theta]$, which moves with $\theta$.",
            self.tier, width=12.2, size=th.SIZE_SMALL,
        )
        d = kit.Derivation(
            [
                r"\hat\theta &= X_{(n)}\quad\text{(MLE = sample maximum)}",
                r"P\!\bigl(n(\theta-\hat\theta)>y\bigr)&\to e^{-y/\theta}",
                r"n(\theta-\hat\theta)&\xrightarrow{d}\mathrm{Exp}(\text{rate }1/\theta)",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        note = kit.prose(
            r"Rate $n$, not $\sqrt n$; limit exponential, not normal. Moving support breaks both the "
            r"template and regular MLE asymptotics.",
            size=th.SIZE_SMALL, color=th.INK_3, width=12.2,
        )
        col = VGroup(why, d, note).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        self.place(col, "top")
        with self.narrate(
            "Uniform from 0 to θ is the standard counterexample. "
            "Its support depends on θ, so no rearrangement puts it in exponential form. "
            "The maximum likelihood estimator is the sample maximum. "
            "n times θ minus that maximum converges in distribution to an exponential, not a normal. "
            "The estimator converges at rate n rather than root n: a moving support breaks both the "
            "template and the usual asymptotic theory."
        ) as t:
            self.play(FadeIn(why), run_time=1.0)
            t.wait_until("The maximum likelihood")
            self.play(d.show(0), run_time=0.8)
            t.wait_until("n times")
            self.play(d.show(1), d.show(2), FadeIn(note), run_time=1.4)

    def conditions(self):
        self.slide("conditions", "Where else the conditions bite",
                   book_section="s-where-the-conditions-bite")
        items = kit.bullets(
            [
                r"Natural parameter needs an interior point: all successes push $\hat p$ to the boundary.",
                r"Curvature reduces Fisher information about the scalar parameter below the full family's.",
                r"Mixtures of exponential-family members are generally not exponential families.",
            ],
            width=12.2, size=th.SIZE_SMALL, marker_color=th.BAD, buff=0.35,
        )
        self.place(items, "top-left")
        with self.narrate(
            "Three more places the conditions bite. "
            "The differentiation argument needs η in the open natural parameter space; a Bernoulli "
            "sequence of all successes pushes the estimate to the boundary. "
            "Curvature reduces the information a curved family carries about its scalar parameter. "
            "And mixtures of exponential family members are, in general, not themselves exponential "
            "families: the Pitman Koopman Darmois theorem's converse at work. "
            "A two-component normal mixture has no sufficient statistic whose dimension stays fixed as "
            "the sample grows. "
            "Near the boundary, the usual asymptotic guarantees degrade as well, because the Fisher "
            "information argument needed an interior point."
        ) as t:
            for i, cue in enumerate(["The differentiation", "Curvature reduces", "And mixtures"]):
                t.wait_until(cue)
                self.play(FadeIn(items[i], shift=RIGHT * 0.12), run_time=0.55)
