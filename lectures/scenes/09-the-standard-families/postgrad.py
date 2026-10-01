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
  → e^{−1} ≈ 0.3679 (exact at n = 50: 0.98^50 = 0.3642). The histogram
  simulates n = 50, θ = 1 with seed 921.
- Poisson tangent picture: slope of e^η equals its height λ at every η.
- Bernoulli tangent at η = −3.178 has slope 0.04 = p.
- Conjugacy picture: Beta(2, 2) prior, 7 successes in 10 trials, Beta(9, 5)
  posterior (mean 9/14 = 0.643; peak density 3.10 at 2/3).
- Location-scale picture: standard Cauchy f0, shifted to μ = 2 and scaled to
  σ = 0.6 (peak 1/(0.6π) = 0.531), then standardised back.
- Cauchy is not exponential: log f = −log(πσ) − log(1 + ((x − μ)/σ)²) has no
  η(θ)·T(x) split with T of fixed dimension; its minimal sufficient statistic
  is the order statistic. (No MGF is not the reason: Pareto with fixed scale
  and the lognormal are exponential families without an MGF.)
- Mixture picture: ½N(−1.5, 0.8²) + ½N(1.5, 1); PKD read in contrapositive.
"""

from manim import *
from scipy import stats

import kit
from kit import theme as th
from kit.narration import split_sentences, spoken


class Lecture(kit.Lecture):
    def narrate(self, text, say=None, **kwargs):
        # PRONUNCIATIONS has no rule for η or τ, so spell them out for the voice.
        if say is None and ("η" in text or "τ" in text):
            plain = text.replace("η", "eta").replace("τ", "tau")
            say = " ".join(spoken(s) for s in split_sentences(plain))
        return super().narrate(text, say=say, **kwargs)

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
            self.tier, title="Before", width=6.2, size=th.SIZE_SMALL,
        )
        right = kit.callout(
            "result",
            r"Postgraduate: binomial, Poisson, normal, gamma, and beta are instances of one form. "
            r"Mean and variance drop out by differentiating a single function $A$.",
            self.tier, title="Now", width=6.2, size=th.SIZE_SMALL,
        )
        row = VGroup(left, right).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        q = kit.prose(
            r"Why did the same two facts — read the mean and variance without a fresh integral — keep "
            r"turning up?",
            size=th.SIZE_SMALL, color=th.INK_2, width=12.4,
        )
        col = VGroup(row, q).arrange(DOWN, buff=0.4)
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
        box = kit.prose(
            r"In a full exponential family, every moment you need is a derivative of one function.",
            size=th.SIZE_SMALL, color=self.color, width=12.4,
        )
        col = VGroup(d, box).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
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

    def tangent_plot(self, A, dA, x_range, y_range, x_numbers, start, width=5.2, height=3.0, span=1.0):
        """Axes with A(eta) and a tangent driven by a tracker; returns (plot, tracker, build).

        The y-axis is hidden: the kit would draw it at eta = 0 with its numbers at the left edge.
        """
        ax = kit.axes(x_range, y_range, width=width, height=height, x_numbers=x_numbers, show_y_axis=False,
                      x_label=r"\eta")
        curve = ax.plot(A, x_range=[x_range[0], x_range[1], (x_range[1] - x_range[0]) / 300],
                        color=self.color, stroke_width=th.STROKE_CURVE)
        eta = ValueTracker(start)

        def build():
            e = eta.get_value()
            y, m = A(e), dA(e)
            lo, hi = max(e - span, x_range[0]), min(e + span, x_range[1])
            line = Line(ax.c2p(lo, y + m * (lo - e)), ax.c2p(hi, y + m * (hi - e)), color=self.colors[1],
                        stroke_width=3)
            dot = Dot(ax.c2p(e, y), radius=0.07, color=self.colors[1])
            return VGroup(line, dot)

        return VGroup(ax, curve), eta, build

    def poisson_check(self):
        self.slide("poisson-check", "Check: Poisson in one line each",
                   book_section="s-cumulants-from-the-log-partition-function")
        d = kit.Derivation(
            [
                r"A(\eta)=e^{\eta},\qquad \eta=\log\lambda",
                r"A'(\eta)=e^{\eta}=\lambda=\mathbb{E}[X]",
                r"A''(\eta)=e^{\eta}=\lambda=\operatorname{Var}(X)",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        plot, eta, build = self.tangent_plot(np.exp, np.exp, [-2, 1.6, 1], [0, 5, 1], [-2, -1, 0, 1],
                                             start=-1.5, span=0.9)
        ax = plot[0]
        name = kit.math_label(r"A(\eta)=e^{\eta}", size=th.SIZE_LABEL, color=self.color)
        name.move_to(ax.c2p(0.45, 4.4))
        plot.add(name)
        key = kit.math_label(r"\text{slope}=\text{height}=\lambda", size=th.SIZE_LABEL, color=self.colors[1])
        key.move_to(ax.c2p(-1.05, 2.6))
        plot.add(key)
        note = kit.prose(
            r"The undergraduate tier needed two separate sums. Here both moments fall out of $A$.",
            size=th.SIZE_SMALL, color=th.INK_3, width=12.0,
        )
        row = VGroup(d, plot).arrange(RIGHT, buff=0.7)
        col = VGroup(row, note).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        self.place(col, "top")
        tangent = always_redraw(build)
        with self.narrate(
            "For the Poisson, A of η is e to the η, which equals λ. "
            "A prime is again e to the η, so the mean is λ. "
            "Slide along the curve: at every point, the slope of the tangent equals the height. "
            "A double prime is the same, so the variance is λ. "
            "Two facts that used to take two separate sums now take one differentiation each."
        ) as t:
            self.play(d.show(0), Create(plot[0]), Create(plot[1]), FadeIn(name), run_time=1.2)
            t.wait_until("A prime")
            self.play(d.show(1), FadeIn(tangent), run_time=0.9)
            t.wait_until("Slide along")
            self.play(eta.animate.set_value(1.2), run_time=2.6)
            self.play(FadeIn(key), run_time=0.5)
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
            size=th.SIZE_MATH_SMALL,
        )
        A = lambda e: float(np.log1p(np.exp(e)))
        dA = lambda e: float(1 / (1 + np.exp(-e)))
        eta0 = float(np.log(0.04 / 0.96))
        plot, eta, build = self.tangent_plot(A, dA, [-5, 3, 1], [0, 3.2, 1], [-4, -2, 0, 2],
                                             start=1.5, span=1.0, width=4.7)
        ax = plot[0]
        name = kit.math_label(r"A(\eta)", size=th.SIZE_LABEL, color=self.color)
        name.move_to(ax.c2p(1.0, 2.6))
        plot.add(name)
        mark = kit.vline(ax, eta0, A(eta0) + 0.9, color=th.INK_3)
        tag = kit.math_label(r"\text{slope }0.04=p", size=th.SIZE_LABEL, color=self.colors[1])
        tag.next_to(ax.c2p(eta0, A(eta0) + 0.9), UP, buff=0.1).align_to(ax.c2p(-5.0, 0), LEFT)
        plot.add(mark, tag)
        note = kit.prose(
            r"At the factory defect rate $p=0.04$, $\eta=\log(0.04/0.96)\approx -3.178$, and $A'(\eta)$ "
            r"returns $0.04$.",
            size=th.SIZE_SMALL, color=th.INK_3, width=12.0,
        )
        row = VGroup(d, plot).arrange(RIGHT, buff=0.7)
        col = VGroup(row, note).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        self.place(col, "top")
        tangent = always_redraw(build)
        with self.narrate(
            "The same two derivatives work for a Bernoulli trial. "
            "A of η is the log of one plus e to the η, and η is the log odds. "
            "Differentiate once: e to the η over one plus e to the η is exactly p, the mean. "
            "Differentiate again, and you get p times one minus p, the variance. "
            "At the factory defect rate of 0.04, η is about minus 3.178, and the tangent there has slope "
            "0.04. No fresh sum is required."
        ) as t:
            self.play(d.show(0), Create(plot[0]), Create(plot[1]), FadeIn(name), run_time=1.2)
            t.wait_until("Differentiate once")
            self.play(d.show(1), FadeIn(tangent), run_time=1.0)
            t.wait_until("Differentiate again")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("At the factory")
            self.play(eta.animate.set_value(eta0), run_time=2.4)
            self.play(Create(mark), FadeIn(tag), FadeIn(note), run_time=0.8)

    def curved(self):
        self.slide("curved", "Full versus curved families",
                   book_section="s-curved-versus-full-families")
        full = kit.callout(
            "definition",
            r"$\eta$ ranges freely over an open set in $\mathbb{R}^{k}$.",
            self.tier, title="Full", width=6.2, size=th.SIZE_SMALL,
        )
        curved = kit.callout(
            "definition",
            r"A lower-dimensional parameter forces $\eta$ onto a curve.",
            self.tier, title="Curved", width=6.2, size=th.SIZE_SMALL,
        )
        d = kit.Derivation(
            [
                r"N(\mu,\sigma^{2}):\ \eta_{1}=\mu/\sigma^{2},\ \eta_{2}=-1/(2\sigma^{2})",
                r"N(\theta,\theta^{2}):\ \eta_{1}=1/\theta,\ \eta_{2}=-\eta_{1}^{2}/2",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        # Simple parabola sketch
        ax = kit.axes([-3, 3, 1], [-5, 0.5, 1], width=4.4, height=2.2, show_y_axis=True,
                      x_numbers=[-2, 0, 2])
        parabola = ax.plot(lambda x: -0.5 * x ** 2, x_range=[-2.8, 2.8], color=self.color,
                           stroke_width=3)
        xlab = kit.math_label(r"\eta_{1}", size=th.SIZE_LABEL).next_to(ax.c2p(3, 0), RIGHT, buff=0.12)
        ylab = kit.math_label(r"\eta_{2}", size=th.SIZE_LABEL).next_to(ax.c2p(0, -5), RIGHT, buff=0.15)
        plot = VGroup(ax, parabola, xlab, ylab)
        top = VGroup(full, curved).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        bottom = VGroup(d, plot).arrange(RIGHT, buff=0.6)
        col = VGroup(top, bottom).arrange(DOWN, buff=0.35)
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
            r"\Bigl\{f_{0}\!\bigl((x-\mu)/\sigma\bigr)/\sigma:\ \mu\in\mathbb{R},\ \sigma>0\Bigr\}",
            size=th.SIZE_MATH_SMALL,
        )
        group = kit.formula(
            r"(\mu_{1},\sigma_{1})\ast(\mu_{2},\sigma_{2})=(\mu_{1}+\sigma_{1}\mu_{2},\ \sigma_{1}\sigma_{2})",
            size=th.SIZE_MATH_SMALL, color=th.INK_2,
        )
        items = kit.bullets(
            [
                r"Standardising applies the group's inverse.",
                r"Normal, uniform, Cauchy: all location-scale.",
                r"Location-scale and exponential are independent.",
            ],
            width=7.6, size=th.SIZE_SMALL, buff=0.25,
        )
        cauchy = kit.prose(
            r"Cauchy: $\log\bigl(1+((x-\mu)/\sigma)^{2}\bigr)$ never splits as $\eta(\theta)\,T(x)$.",
            size=th.SIZE_SMALL, color=th.INK, width=12.4,
        )
        ax = kit.axes([-5, 5, 1], [0, 0.6, 0.1], width=4.4, height=2.0, show_y_axis=False,
                      x_numbers=[-4, -2, 0, 2, 4], x_label="x")
        f0 = kit.density(ax, lambda x: stats.cauchy.pdf(x), color=th.INK_4, fill_opacity=0)
        f0.curve.set_stroke(width=2)
        f0_tag = kit.math_label(r"f_{0}:\ \text{standard Cauchy}", size=th.SIZE_LABEL, color=th.INK_3)
        f0_tag.move_to(ax.c2p(-2.6, 0.5))
        plot = VGroup(ax, f0, f0_tag)
        row = VGroup(items, plot).arrange(RIGHT, buff=0.5, aligned_edge=UP)
        col = VGroup(form, group, row, cauchy).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        self.place(col, "top")
        mu, sig = ValueTracker(0.0), ValueTracker(1.0)
        live = always_redraw(lambda: kit.density(
            ax, lambda x: stats.cauchy.pdf(x, mu.get_value(), sig.get_value()), color=self.color))
        with self.narrate(
            "A location-scale family is built by shifting and scaling a fixed density f zero. "
            "Shift it by μ and stretch it by σ, and you get another member of the family. "
            "The pairs μ, σ compose under the affine group. "
            "That is why standardising works: subtracting μ and dividing by σ is the group's own inverse "
            "applied to the data. "
            "Normal and uniform are location-scale families. "
            "Cauchy is location-scale but not exponential: the log of one plus x minus μ over σ, squared, "
            "never splits into a parameter part times a data part, and its minimal sufficient statistic is "
            "the whole sample, sorted. "
            "The two properties are independent: a family can hold either, both, or neither."
        ) as t:
            self.play(Write(form), Create(ax), FadeIn(f0), FadeIn(f0_tag), FadeIn(live), run_time=1.3)
            t.wait_until("Shift it by")
            self.play(mu.animate.set_value(2.0), sig.animate.set_value(0.6), run_time=2.0)
            t.wait_until("The pairs")
            self.play(FadeIn(group), run_time=0.8)
            t.wait_until("That is why")
            self.play(mu.animate.set_value(0.0), sig.animate.set_value(1.0), FadeIn(items[0], shift=RIGHT * 0.1),
                      run_time=2.0)
            t.wait_until("Normal and uniform")
            self.play(FadeIn(items[1], shift=RIGHT * 0.1), run_time=0.55)
            t.wait_until("Cauchy is")
            self.play(FadeIn(cauchy), run_time=0.8)
            t.wait_until("The two properties")
            self.play(FadeIn(items[2], shift=RIGHT * 0.1), run_time=0.55)

    def why_tractable(self):
        self.slide("why-tractable", "Why exponential families keep recurring",
                   book_section="s-why-exponential-families-make-everything-else-tractable")
        items = kit.bullets(
            [
                r"Pitman–Koopman–Darmois: fixed-dimension sufficient statistics (support free of $\theta$) "
                r"characterise exponential families.",
                r"Completeness of $T$ plus Lehmann–Scheffé yields unique MVUEs.",
                r"Conjugacy: a prior of matching exponential-family form updates to a posterior of the same "
                r"form.",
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
            r"\text{posterior}\propto\exp\{\eta\cdot(\tau_{0}+T)",
            r"-(n_{0}+n)A(\eta)\}",
            size=th.SIZE_MATH_SMALL, color=self.color,
        )
        post[1].next_to(post[0], DOWN, buff=0.15).align_to(post[0], RIGHT)
        left = VGroup(like, prior, post).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        ax = kit.axes([0, 1, 0.25], [0, 3.4, 1], width=5.0, height=3.0, show_y_axis=False,
                      x_numbers=[0, 0.5, 1], decimals=1, x_label="p")
        ghost = kit.density(ax, lambda x: stats.beta.pdf(x, 2, 2), color=th.INK_4, fill_opacity=0)
        ghost.curve.set_stroke(width=2)
        t_prior = kit.math_label(r"\text{prior }\mathrm{Beta}(2,2)", size=th.SIZE_LABEL, color=th.INK_3)
        t_prior.move_to(ax.c2p(0.22, 2.0))
        t_post = kit.math_label(r"\text{7 of 10}\ \Rightarrow\ \mathrm{Beta}(9,5)", size=th.SIZE_LABEL,
                                color=self.color)
        t_post.move_to(ax.c2p(0.24, 3.1))
        plot = VGroup(ax, ghost, t_prior, t_post)
        row = VGroup(left, plot).arrange(RIGHT, buff=0.6)
        note = kit.prose(
            r"The updated statistics are $(\tau_{0}+T,\ n_{0}+n)$: a beta prior stays beta after binomial data.",
            size=th.SIZE_SMALL, color=th.INK_2, width=12.4,
        )
        col = VGroup(row, note).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        self.place(col, "top")
        u = ValueTracker(0.0)
        live = always_redraw(lambda: kit.density(
            ax, lambda x: stats.beta.pdf(x, 2 + 7 * u.get_value(), 2 + 3 * u.get_value()), color=self.color))
        with self.narrate(
            "Conjugacy is closure of the exponential form under Bayes' rule. "
            "An exponential family likelihood from a sample of size n has the form e to the η dot T, minus "
            "n times A of η. "
            "Choose a prior of the matching form, with prior statistics τ zero and n zero. "
            "Multiply, and the posterior is the same family, with statistics τ zero plus T, and n zero "
            "plus n. "
            "A beta prior centred on one half meets seven successes in ten trials, and comes out a beta "
            "again, shifted and sharpened. "
            "That is why a beta prior stays beta after binomial data, and a gamma prior stays gamma after "
            "Poisson data."
        ) as t:
            self.play(Write(like), run_time=1.1)
            t.wait_until("Choose a prior")
            self.play(Write(prior), Create(ax), FadeIn(live), FadeIn(t_prior), run_time=1.2)
            t.wait_until("Multiply")
            self.play(Write(post), run_time=1.2)
            t.wait_until("A beta prior")
            self.add(ghost)
            self.play(u.animate.set_value(1.0), run_time=2.4)
            self.play(FadeIn(t_post), run_time=0.5)
            t.wait_until("That is why")
            self.play(FadeIn(note), run_time=0.7)

    def uniform_breaks(self):
        self.slide("uniform-breaks", "Uniform(0, θ) refuses the template",
                   book_section="s-where-the-conditions-bite")
        why = kit.prose(
            r"Exponential form needs support $\{x:f(x\mid\theta)>0\}$ the same for every $\theta$. "
            r"Uniform$(0,\theta)$ has support $[0,\theta]$, which moves with $\theta$.",
            size=th.SIZE_SMALL, color=th.BAD, width=12.4,
        )
        d = kit.Derivation(
            [
                r"\hat\theta_{\mathrm{MLE}} &= X_{(n)}",
                r"P\!\bigl(n(\theta-\hat\theta)>y\bigr)&\to e^{-y/\theta}",
                r"n(\theta-\hat\theta)&\xrightarrow{d}\mathrm{Exp}(\text{rate }1/\theta)",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        n = 50
        ax = kit.axes([0, 5, 1], [0, 1.05, 0.25], width=4.6, height=2.2, show_y_axis=False,
                      x_numbers=[0, 1, 2, 3, 4, 5], x_label=r"n(\theta-\hat\theta)")
        hist = kit.RunningHistogram(ax, np.arange(0, 5.01, 0.25), color=self.color, fill_opacity=0.3)
        curve = kit.density(ax, lambda x: np.exp(-x), color=self.colors[1], fill_opacity=0)
        tag = kit.math_label(r"\mathrm{Exp}(1)", size=th.SIZE_LABEL, color=self.colors[1]).move_to(ax.c2p(2.0, 0.5))
        sub = kit.math_label(r"\theta=1,\ n=50", size=th.SIZE_LABEL, color=th.INK_3).move_to(ax.c2p(3.8, 0.85))
        plot = VGroup(ax, hist.bars, curve, tag, sub)
        row = VGroup(d, plot).arrange(RIGHT, buff=0.6)
        note = kit.prose(r"Rate $n$, not $\sqrt n$; limit exponential, not normal.",
                         size=th.SIZE_SMALL, color=th.INK_3, width=12.4)
        col = VGroup(why, row, note).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        self.place(col, "top")
        r = kit.rng(921)
        with self.narrate(
            "Uniform from 0 to θ is the standard counterexample. "
            "Its support depends on θ, so no rearrangement puts it in exponential form. "
            "The maximum likelihood estimator is the sample maximum. "
            "n times θ minus that maximum converges in distribution to an exponential, not a normal. "
            "Simulate samples of 50 with θ equal to 1, and the scaled gaps pile up on the exponential "
            "density. "
            "The estimator converges at rate n rather than root n: a moving support breaks both the "
            "template and the usual asymptotic theory."
        ) as t:
            self.play(FadeIn(why), run_time=1.0)
            t.wait_until("The maximum likelihood")
            self.play(d.show(0), run_time=0.8)
            t.wait_until("n times")
            self.play(d.show(1), d.show(2), run_time=1.4)
            t.wait_until("Simulate samples")
            self.play(Create(ax), FadeIn(hist.bars), FadeIn(sub), run_time=0.7)
            for size in [20, 100, 500, 2500]:
                hist.add(n * (1 - r.uniform(0, 1, (size, n)).max(axis=1)))
                self.play(hist.update(), run_time=0.7)
            self.play(Create(curve.curve), FadeIn(tag), run_time=0.9)
            t.wait_until("The estimator converges")
            self.play(FadeIn(note), run_time=0.7)

    def conditions(self):
        self.slide("conditions", "Where else the conditions bite",
                   book_section="s-where-the-conditions-bite")
        items = kit.bullets(
            [
                r"Natural parameter needs an interior point: all successes push $\hat p$ to the boundary.",
                r"Curvature reduces Fisher information about the scalar parameter below the full family's.",
                r"Mixtures of exponential-family members are generally not exponential families.",
            ],
            width=7.0, size=th.SIZE_SMALL, marker_color=th.BAD, buff=0.35,
        )
        ax = kit.axes([-4.5, 4.5, 1], [0, 0.32, 0.1], width=5.0, height=2.6, show_y_axis=False,
                      x_numbers=[-4, -2, 0, 2, 4], x_label="x")
        c1 = lambda x: 0.5 * stats.norm.pdf(x, -1.5, 0.8)
        c2 = lambda x: 0.5 * stats.norm.pdf(x, 1.5, 1.0)
        comp = VGroup(
            ax.plot(c1, x_range=[-4.5, 4.5, 0.03], color=th.INK_4, stroke_width=2),
            ax.plot(c2, x_range=[-4.5, 4.5, 0.03], color=th.INK_4, stroke_width=2),
        )
        mix = kit.density(ax, lambda x: c1(x) + c2(x), color=self.color)
        tag = kit.math_label(r"\tfrac12 N(-1.5,0.8^{2})+\tfrac12 N(1.5,1)", size=th.SIZE_LABEL,
                             color=self.color)
        tag.next_to(ax, UP, buff=0.15)
        plot = VGroup(ax, comp, mix, tag)
        row = VGroup(items, plot).arrange(RIGHT, buff=0.6, aligned_edge=UP)
        self.place(row, "top")
        with self.narrate(
            "Three more places the conditions bite. "
            "The differentiation argument needs η in the open natural parameter space; a Bernoulli "
            "sequence of all successes pushes the estimate to the boundary. "
            "Near the boundary, the usual asymptotic guarantees degrade as well, because the Fisher "
            "information argument needed an interior point. "
            "Curvature reduces the information a curved family carries about its scalar parameter. "
            "And mixtures of exponential family members are, in general, not themselves exponential "
            "families. "
            "A two-component normal mixture keeps a support that does not move, yet it is not an "
            "exponential family. "
            "So the Pitman Koopman Darmois theorem, read in contrapositive, says it has no sufficient "
            "statistic of fixed dimension as the sample grows."
        ) as t:
            for i, cue in enumerate(["The differentiation", "Curvature reduces", "And mixtures"]):
                t.wait_until(cue)
                self.play(FadeIn(items[i], shift=RIGHT * 0.12), run_time=0.55)
            t.wait_until("A two-component")
            self.play(Create(ax), Create(comp), run_time=1.0)
            self.play(FadeIn(mix), FadeIn(tag), run_time=1.0)
