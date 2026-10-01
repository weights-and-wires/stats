"""Chapter 19, undergraduate tier: Neyman-Pearson, likelihood ratio tests, UMP.

Teaches from content/chapters/19-optimal-tests/undergrad.md. Numbers
(checked with scipy):

- Worked example: mu_0 = 100, sigma = 15, n = 25, SE = 3; cut-off
  c = 100 + 1.645 * 3 = 104.94 (104.935); Z = (104.94 - 110)/3 = -1.687;
  power P(Z > -1.687) = 0.954.
- Likelihood ratio for xbar, mu_1 = 110 against mu_0 = 100:
  log Lambda = (25/450)(20 xbar - 2100), so Lambda > k is xbar > c; the k
  that matches c = 104.935 is exp(-0.0722) = 0.930.
- Power of xbar > 104.94 at mu = 100, 102, 104, 106, 108, 110, 112:
  0.05, 0.164, 0.378, 0.639, 0.847, 0.954, 0.991.
- Generalised likelihood ratio picture: xbar = 106, mu_0 = 100, SE = 3:
  lambda = exp(-36/18) = exp(-2) = 0.135, -2 log lambda = 4 = Z^2; the
  chi-square(1) upper tail at 4 is 0.0455; chi^2_{1,0.05} = 3.84.
- Wilks illustration (known mean, H0: sigma^2 = 1): 40000 samples with
  kit.rng(1902); P(-2 log lambda > 3.84) = 0.057 for n = 5.
- No UMP two-sided test: the upper-tail test xbar > 104.94 has power
  0.0001 at mu = 94; the mirrored lower-tail test has 0.639 there.
"""

from manim import *
from scipy import stats

import kit
from kit import theme as th
from kit.narration import split_sentences, spoken

MU0, MU1, SIGMA, N = 100, 110, 15, 25
SE = SIGMA / np.sqrt(N)  # 3
C = MU0 + 1.645 * SE  # 104.935
K = np.exp(N / (2 * SIGMA**2) * (20 * C - 2100))  # 0.930

_FIX = [("H₀", "H nought"), ("H₁", "H one"), ("Θ₀", "theta nought"), ("θ₀", "theta nought"),
        ("θ₁", "theta one"), ("μ₀", "mew nought"), ("μ₁", "mew one"), ("φ*", "fie star"), ("φ", "fie"),
        ("Λ", "big lambda"), ("−2 log λ", "minus 2 log lambda"), ("x̄", "x bar")]


def voice(text: str) -> str:
    """The spoken form of `text`, with the chapter's symbols read aloud."""
    out = []
    for s in split_sentences(text):
        for a, b in _FIX:
            s = s.replace(a, b)
        out.append(spoken(s))
    return " ".join(out)


def edge_axes(ax):
    """Moves an axis line that would cross the plot's interior to the plot's edge.

    Manim draws each axis through the origin. When the origin is inside the
    plot, the line splits the plot while the kit's tick numbers sit at the
    edge, so this hides that line and draws one along the edge instead.
    """
    (x0, x1), (y0, y1) = ax.x_range[:2], ax.y_range[:2]
    if y0 < 0 < y1:
        ax.x_axis.set_opacity(0)
        ax.add(Line(ax.c2p(x0, y0), ax.c2p(x1, y0), color=th.INK_3, stroke_width=th.STROKE_AXIS))
    if x0 < 0 < x1 and ax.y_axis.get_stroke_opacity() > 0:
        ax.y_axis.set_opacity(0)
        ax.add(Line(ax.c2p(x0, y0), ax.c2p(x0, y1), color=th.INK_3, stroke_width=th.STROKE_AXIS))
    return ax


class Lecture(kit.Lecture):
    def narrate(self, text, say=None, **kw):
        return super().narrate(text, say=say or voice(text), **kw)

    def construct(self):
        self.title_slide(
            narration=(
                "Optimal tests, proved. Among all tests with the same error rate, which one is the most "
                "powerful?"
            )
        )
        self.not_a_proof()
        self.simple_vs_simple()
        self.lemma()
        self.proof()
        self.glrt()
        self.z_squared()
        self.wilks()
        self.mlr()
        self.ump()
        self.no_two_sided()
        self.assumptions()
        self.worked_example()
        self.closing_slide(
            [
                r"Neyman-Pearson: reject for large $L(\theta_1)/L(\theta_0)$; nothing beats it at its size.",
                r"$\lambda = \sup_{\Theta_0} L / \sup_\Theta L$; for a normal mean, $-2\log\lambda = Z^2$.",
                r"Wilks: $-2\log\lambda \xrightarrow{d} \chi^2_r$ under regularity conditions.",
                r"A monotone likelihood ratio makes the one-sided test uniformly most powerful.",
            ],
            narration=(
                "Here is what to keep. For two exact hypotheses, the test that rejects for a large likelihood "
                "ratio is the most powerful at its size. "
                "The generalised likelihood ratio compares the best the null can do with the best anything can "
                "do, and for a normal mean it gives Z² exactly. "
                "Elsewhere, Wilks' theorem supplies a chi-square approximation for large samples. "
                "And a monotone likelihood ratio turns one most powerful test into a uniformly most powerful "
                "one. "
                "The next chapter turns to data that arrive as counts in categories."
            ),
            stepping_up=(
                "The postgraduate lecture makes the lemma exact for discrete data, proves Karlin-Rubin, repairs "
                "the two-sided case with unbiased tests, and derives the Wald and score statistics."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def not_a_proof(self):
        self.slide("not-a-proof", "One comparison is not a proof", book_section="s-what-you-already-know")
        known = kit.bullets(
            [
                r"A size-$\alpha$ test rejects with probability at most $\alpha$ under $H_0$; its power function "
                r"is $\beta(\theta)$.",
                r"The likelihood $L(\theta \mid x)$ is the density of the data, read as a function of $\theta$.",
                r"For a normal sample with known variance, $\bar X \sim N(\mu, \sigma^2/n)$ exactly.",
            ],
            size=th.SIZE_SMALL, width=12.4, buff=0.3,
        )
        head = kit.label("What you already know", size=th.SIZE_LABEL, color=self.color, weight=SEMIBOLD)
        box = kit.callout(
            "note",
            r"The school tier compared two rules at $\alpha = 0.05$: one-sided power $0.64$, two-sided $0.52$. "
            r"That shows one rule beats another. It does not show that no third rule beats both.",
            self.tier, title="The gap", width=12.4, size=th.SIZE_SMALL,
        )
        col = VGroup(VGroup(head, known).arrange(DOWN, buff=0.3, aligned_edge=LEFT), box).arrange(
            DOWN, buff=0.6, aligned_edge=LEFT)
        self.place(col, "top")
        with self.narrate(
            "You already know what a size α test is, what a power function is, and what a likelihood is. "
            "The school tier showed, by example, that a one-sided test can out-detect a two-sided one at the "
            "same false-alarm rate. "
            "But comparing two rules and finding a winner is not a proof that no third rule beats both. "
            "This lecture supplies that proof, for the cleanest version of the problem, and then extends it "
            "as far as it reaches."
        ) as t:
            self.play(FadeIn(head), LaggedStart(*[FadeIn(r, shift=RIGHT * 0.15) for r in known], lag_ratio=0.4),
                      run_time=1.8)
            t.wait_until("The school tier")
            self.play(FadeIn(box, shift=UP * 0.1), run_time=0.9)

    def simple_vs_simple(self):
        self.slide("simple-vs-simple", "Simple against simple: the likelihood ratio test",
                   book_section="s-the-neyman-pearson-lemma")
        f = kit.formula(r"\Lambda(x) = \frac{L(\theta_1 \mid x)}{L(\theta_0 \mid x)} > k", size=th.SIZE_MATH)
        sub = kit.prose(r"$H_0: \theta = \theta_0$ against $H_1: \theta = \theta_1$, one named value each. Choose $k$ "
                        r"so the size is exactly $\alpha$.", size=th.SIZE_SMALL, color=th.INK_3, width=5.6)
        left = VGroup(f, sub).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        ax = kit.axes([94, 116, 2], [0, 0.15, 0.05], width=6.4, height=3.0, show_y_axis=False,
                      x_numbers=[95, 100, 105, 110, 115])
        f0 = kit.density(ax, lambda x: stats.norm.pdf(x, MU0, SE), color=th.INK_3, fill_opacity=0)
        f1 = kit.density(ax, lambda x: stats.norm.pdf(x, MU1, SE), color=self.color, fill_opacity=0)
        l0 = kit.math_label(r"L(\theta_0)", color=th.INK_3).move_to(ax.c2p(96.0, 0.12))
        l1 = kit.math_label(r"L(\theta_1)", color=self.color).move_to(ax.c2p(114.0, 0.12))
        reg = kit.tail(ax, f0.curve, C, 116, color=th.BAD, opacity=0.5)
        cut = kit.vline(ax, C, 0.145, color=th.BAD)
        ctag = kit.prose(r"$\Lambda > k$ exactly when $\bar x > 104.94$", size=th.SIZE_LABEL, color=th.BAD,
                         width=None).next_to(ax, DOWN, buff=0.55)
        cap = kit.prose(r"$N(\mu, 15^2)$, $n = 25$: $\mu_0 = 100$, $\mu_1 = 110$.", size=th.SIZE_LABEL,
                        color=th.INK_3, width=None).next_to(ax, UP, buff=0.15)
        plot = VGroup(ax, f0, f1, l0, l1, reg, cut, ctag, cap)
        row = VGroup(left, plot).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "Take the narrowest testing problem there is: a simple null, θ₀, against a simple alternative, "
            "θ₁, each a single named value. "
            "The likelihood ratio test rejects when the likelihood under θ₁, divided by the likelihood under "
            "θ₀, exceeds a threshold k. "
            "The threshold is chosen so the test has size exactly α. "
            "For a normal mean with known σ, the ratio grows with the sample mean, so rejecting for a large "
            "ratio is the same as rejecting for a large x̄: here, above 104.94."
        ) as t:
            self.play(Create(ax), FadeIn(cap), Create(f0.curve), Create(f1.curve), FadeIn(l0), FadeIn(l1),
                      run_time=1.2)
            t.wait_until("The likelihood ratio test")
            self.play(Write(f), run_time=1.4)
            t.wait_until("The threshold is")
            self.play(FadeIn(sub), run_time=0.7)
            t.wait_until("For a normal mean")
            self.play(Create(cut), FadeIn(reg), FadeIn(ctag), run_time=1.0)

    def lemma(self):
        self.slide("lemma", "The Neyman-Pearson lemma", book_section="s-the-neyman-pearson-lemma")
        thm = kit.callout(
            "theorem",
            r"Among all tests of size at most $\alpha$ for $H_0: \theta = \theta_0$ against $H_1: \theta = "
            r"\theta_1$, the likelihood ratio test with size exactly $\alpha$ has the largest possible power "
            r"against $\theta_1$.",
            self.tier, title="Neyman-Pearson lemma", width=12.0, size=th.SIZE_BODY,
        )
        mean = kit.prose(r"\textit{Most powerful} means no other test with the same or smaller false-alarm rate "
                         r"detects $\theta_1$ more often. It says nothing about any other alternative.",
                         size=th.SIZE_SMALL, color=th.INK_2, width=12.0)
        col = VGroup(thm, mean).arrange(DOWN, buff=0.6, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Here is the result. "
            "Among all tests whose size is at most α, the likelihood ratio test with size exactly α has the "
            "largest possible power against θ₁. "
            "Most powerful has a precise meaning: no other test with the same or a smaller false-alarm rate "
            "detects θ₁ more often. "
            "It says nothing yet about how the test does against any other alternative."
        ) as t:
            t.wait_until("Among all tests")
            self.play(FadeIn(thm, shift=UP * 0.1), run_time=1.0)
            t.wait_until("Most powerful has")
            self.play(FadeIn(mean), run_time=0.8)

    def proof(self):
        self.slide("proof", "The proof is one inequality", book_section="s-the-neyman-pearson-lemma")
        ax = kit.axes([94, 116, 2], [-0.06, 0.14, 0.05], width=6.0, height=3.0, show_y_axis=False)
        edge_axes(ax)
        zero = Line(ax.c2p(94, 0), ax.c2p(116, 0), color=th.INK_4, stroke_width=1.5)
        g = ax.plot(lambda x: stats.norm.pdf(x, MU1, SE) - K * stats.norm.pdf(x, MU0, SE), x_range=[94, 116, 0.05],
                    color=self.color, stroke_width=th.STROKE_CURVE)
        pos = ax.get_area(g, x_range=[C, 116], color=self.color, opacity=0.3)
        neg = ax.get_area(g, x_range=[94, C], color=th.INK_4, opacity=0.3)
        gl = kit.math_label(r"L(\theta_1) - kL(\theta_0)", color=self.color).move_to(ax.c2p(110.5, 0.115))
        t1 = kit.prose(r"$\phi^* = 1 \ge \phi$", size=th.SIZE_LABEL, color=self.color, width=None)
        t1.move_to(ax.c2p(110.0, -0.035))
        t0 = kit.prose(r"$\phi^* = 0 \le \phi$", size=th.SIZE_LABEL, color=th.INK_3, width=None)
        t0.move_to(ax.c2p(99.0, 0.03))
        plot = VGroup(ax, zero, neg, pos, g, gl, t1, t0)
        d = kit.Derivation(
            [
                r"(\phi^* - \phi)\bigl(L(\theta_1) - kL(\theta_0)\bigr) &\ge 0",
                r"\textstyle\int \phi^* L(\theta_1) - \int \phi L(\theta_1) &\ge k\bigl(\alpha - "
                r"\mathbb{E}_{\theta_0}[\phi]\bigr)",
                r"\operatorname{power}(\phi^*) - \operatorname{power}(\phi) &\ge 0",
            ],
            size=th.SIZE_MATH_SMALL - 2,
            buff=0.45,
        )
        foot = kit.prose(r"No assumption about the shape of $L$ entered the argument.", size=th.SIZE_SMALL,
                         color=th.INK_3, width=None)
        col_right = VGroup(d, foot).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(plot, col_right).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "The proof is a direct argument, and nothing in it is special to normal data. "
            "Let φ* be the likelihood ratio test, and φ any other test with size at most α. "
            "Where the ratio exceeds k, φ* is one, at least φ, and the second factor is positive. "
            "Where the ratio is below k, φ* is zero, at most φ, and the second factor is negative. "
            "Either way the product is never negative. "
            "Integrate over x. The right side is k times α minus the size of φ, which is at least zero. "
            "The left side is the power of φ* minus the power of φ, so φ* is at least as powerful as every "
            "competitor."
        ) as t:
            self.play(Create(ax), Create(zero), run_time=0.8)
            self.play(Create(g), FadeIn(gl), run_time=1.0)
            t.wait_until("Where the ratio exceeds")
            self.play(FadeIn(pos), FadeIn(t1), run_time=0.8)
            t.wait_until("Where the ratio is below")
            self.play(FadeIn(neg), FadeIn(t0), run_time=0.8)
            t.wait_until("Either way")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("Integrate over x")
            self.play(d.show(1), run_time=1.2)
            t.wait_until("The left side")
            self.play(d.show(2), FadeIn(foot), run_time=1.2)

    def glrt(self):
        self.slide("glrt", "The generalised likelihood ratio", book_section="s-the-likelihood-ratio-test-in-general")
        f = kit.formula(r"\lambda(x) = \frac{\sup_{\theta \in \Theta_0} L(\theta \mid x)}"
                        r"{\sup_{\theta \in \Theta} L(\theta \mid x)}", size=th.SIZE_MATH_SMALL)
        sub = kit.prose(r"$0 < \lambda \le 1$. Small $\lambda$: the best the null can do falls well short of the "
                        r"best any value can do. Reject for small $\lambda$.", size=th.SIZE_SMALL, color=th.INK_2,
                        width=5.2)
        left = VGroup(f, sub).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        ax = kit.axes([92, 114, 2], [0, 1.1, 0.25], width=6.6, height=3.4, x_numbers=[95, 100, 105, 110],
                      y_numbers=[0, 0.5, 1], decimals=1, x_label=r"\mu")
        xb = ValueTracker(101.0)
        curve = always_redraw(lambda: ax.plot(lambda m: np.exp(-(xb.get_value() - m) ** 2 / (2 * SE**2)),
                                              x_range=[92, 114, 0.05], color=self.color,
                                              stroke_width=th.STROKE_CURVE))
        top = always_redraw(lambda: DashedLine(ax.c2p(xb.get_value(), 0), ax.c2p(xb.get_value(), 1.0),
                                               color=self.color, stroke_width=2))
        null_h = always_redraw(lambda: Line(ax.c2p(MU0, 0), ax.c2p(MU0, np.exp(-(xb.get_value() - MU0) ** 2 /
                                                                               (2 * SE**2))),
                                            color=th.BAD, stroke_width=7))
        mu0 = kit.math_label(r"\mu_0", color=th.BAD).next_to(ax.c2p(MU0, 0), DOWN, buff=0.5)
        hat = always_redraw(lambda: kit.math_label(r"\hat\mu = \bar x", color=self.color)
                            .next_to(ax.c2p(xb.get_value(), 1.0), UP, buff=0.08))
        lam_name = kit.math_label(r"\lambda =", size=th.SIZE_BODY, color=th.BAD)
        lam_val = DecimalNumber(1.0, num_decimal_places=2, color=th.BAD, font_size=th.SIZE_BODY * th.TEX_SCALE)
        lam = VGroup(lam_name, lam_val)
        lam_val.add_updater(lambda m: m.set_value(np.exp(-(xb.get_value() - MU0) ** 2 / (2 * SE**2)))
                            .next_to(lam_name, RIGHT, buff=0.15))
        cap = kit.prose(r"Normal mean, $\sigma/\sqrt n = 3$; the likelihood scaled to peak at 1.", size=th.SIZE_LABEL,
                        color=th.INK_3, width=None).next_to(ax, DOWN, buff=0.55)
        row = VGroup(left, VGroup(ax, mu0, cap)).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "Real hypotheses rarely name a single value on each side. "
            "The generalised likelihood ratio compares the best explanation each side can offer: the largest "
            "likelihood over the null, divided by the largest over the whole parameter space. "
            "For a normal mean, the whole-space maximum sits at the estimate, x̄, and the null's best is its "
            "only value, μ₀. "
            "When x̄ is close to μ₀, the ratio is near one. "
            "As x̄ moves away, the null's best falls short, and λ shrinks. "
            "At x̄ equal to 106, λ is about 0.14. "
            "Reject when λ falls below a threshold chosen for size α."
        ) as t:
            t.wait_until("The generalised")
            self.play(Write(f), run_time=1.4)
            t.wait_until("For a normal mean")
            self.play(Create(ax), FadeIn(mu0), FadeIn(cap), run_time=0.8)
            lam_name.move_to(ax.c2p(95.5, 0.85))
            lam_val.next_to(lam_name, RIGHT, buff=0.15)
            self.add(curve, top, null_h, hat)
            self.play(FadeIn(curve), FadeIn(lam), run_time=0.6)
            t.wait_until("As x̄ moves away")
            self.play(xb.animate.set_value(106.0), FadeIn(sub), run_time=t.until("At x̄ equal") or 3.0)

    def z_squared(self):
        self.slide("z-squared", "For a normal mean, −2 log λ is exactly Z²",
                   book_section="s-the-likelihood-ratio-test-in-general")
        d = kit.Derivation(
            [
                r"\lambda(x) &= \frac{L(\mu_0 \mid x)}{L(\bar x \mid x)} = \exp\!\left(-\frac{n(\bar x - \mu_0)^2}"
                r"{2\sigma^2}\right)",
                r"-2\log\lambda(x) &= \frac{(\bar x - \mu_0)^2}{\sigma^2/n} = Z^2",
                r"Z^2 &\sim \chi^2_1 \ \text{exactly, for every } n",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.45,
        )
        ex = kit.prose(r"At $\bar x = 106$: $\lambda = e^{-2} \approx 0.135$, so $-2\log\lambda = 4 = (6/3)^2$, past "
                       r"$\chi^2_{1,0.05} = 3.84$.", size=th.SIZE_SMALL, color=self.color, width=11.8)
        rec = kit.prose(r"The generalised likelihood ratio test recovers the two-sided $Z$ test.", size=th.SIZE_SMALL,
                        color=th.INK_3, width=11.8)
        col = VGroup(d, ex, rec).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "For the two-sided normal mean problem the algebra is short. "
            "Substitute the two maxima. The ratio is the exponential of minus n times x̄ minus μ₀ squared, over "
            "two σ². "
            "So minus 2 log λ is x̄ minus μ₀ squared over σ² over n, which is Z². "
            "Z is exactly standard normal under the null, so Z² is exactly chi-square with one degree of "
            "freedom, at every sample size. "
            "At x̄ equal to 106, minus 2 log λ is 4, past the 5 percent point, 3.84. "
            "The generalised test recovers the ordinary two-sided z-test."
        ) as t:
            t.wait_until("Substitute the two")
            self.play(d.show(0), run_time=1.2)
            t.wait_until("So minus 2 log")
            self.play(d.show(1), run_time=1.2)
            t.wait_until("Z is exactly")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("At x̄ equal to 106")
            self.play(FadeIn(ex), run_time=0.8)
            t.wait_until("The generalised test")
            self.play(FadeIn(rec), run_time=0.7)

    def wilks(self):
        self.slide("wilks", "When the exact law runs out: Wilks' theorem",
                   book_section="s-the-likelihood-ratio-test-in-general")
        n = 5
        x = kit.rng(1902).normal(size=(40000, n))
        s2 = (x**2).mean(axis=1)
        stat = n * (np.log(1 / s2) + s2 - 1)
        edges = np.arange(0, 8.01, 0.25)
        counts, _ = np.histogram(stat, bins=edges)
        ax = kit.axes([0, 8, 1], [0, 1.2, 0.25], width=6.0, height=3.2, x_numbers=[0, 2, 4, 6, 8],
                      y_numbers=[0, 0.5, 1], decimals=1, x_label=r"-2\log\lambda")
        hist = kit.bars(ax, edges, counts / (len(stat) * 0.25), color=self.colors[1], fill_opacity=0.3)
        chi = ax.plot(lambda v: min(stats.chi2.pdf(v, 1), 1.2), x_range=[0.12, 8, 0.02], color=self.color,
                      stroke_width=th.STROKE_CURVE)
        key = kit.legend([(r"\text{simulated},\ n = 5", self.colors[1]), (r"\chi^2_1", self.color)])
        key.move_to(ax.c2p(5.6, 0.95))
        plot = VGroup(ax, hist, chi, key)
        var = kit.formula(r"-2\log\lambda = n\left[\log\frac{\sigma_0^2}{\hat\sigma^2} + \frac{\hat\sigma^2}{\sigma_0^2}"
                          r" - 1\right]", size=th.SIZE_MATH_SMALL - 2)
        vcap = kit.prose(r"Known mean, $H_0: \sigma^2 = \sigma_0^2$: no simple exact law.", size=th.SIZE_SMALL,
                         color=th.INK_3, width=5.2)
        thm = kit.callout(
            "theorem",
            r"Under regularity conditions, $-2\log\lambda(X) \xrightarrow{d} \chi^2_r$, with $r$ the number of free "
            r"parameters $\Theta$ has beyond $\Theta_0$.",
            self.tier, title="Wilks", width=5.6, size=th.SIZE_SMALL,
        )
        res = kit.prose(r"At $n = 5$ it passes $3.84$ in $5.7\%$ of samples.", size=th.SIZE_LABEL, color=th.INK_3,
                        width=5.6)
        right = VGroup(vcap, var, thm, res).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "Exact laws like that are special. "
            "Test a variance with the mean known, and the same substitution gives this statistic, which has no "
            "simple exact distribution. "
            "Elsewhere you fall back on Wilks' theorem. "
            "Under regularity conditions, minus 2 log λ converges in distribution to a chi-square, with degrees "
            "of freedom equal to the number of free parameters the full space has beyond the null. "
            "Here the variance statistic is simulated with only 5 observations, against chi-square with one "
            "degree of freedom. "
            "It is close, and it rejects at the 5 percent point about 5.7 percent of the time. "
            "Wilks is a large-sample statement, and it can be poor at small n."
        ) as t:
            t.wait_until("Test a variance")
            self.play(FadeIn(vcap), Write(var), run_time=1.4)
            t.wait_until("Under regularity")
            self.play(FadeIn(thm, shift=UP * 0.1), run_time=0.9)
            t.wait_until("Here the variance")
            self.play(Create(ax), run_time=0.6)
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in hist], lag_ratio=0.03), run_time=1.4)
            self.play(Create(chi), FadeIn(key), run_time=1.0)
            t.wait_until("It is close")
            self.play(FadeIn(res), run_time=0.7)

    def mlr(self):
        self.slide("mlr", "Monotone likelihood ratio",
                   book_section="s-monotone-likelihood-ratio-and-uniformly-most-powerful-tests")
        ax = kit.axes([96, 112, 2], [-12, 12, 4], width=6.4, height=3.8, x_numbers=[96, 100, 104, 108, 112],
                      y_numbers=[-8, 0, 8], x_label=r"\bar x", y_label=r"\log\Lambda")
        edge_axes(ax)
        lines = VGroup()
        tags = VGroup()
        for th1, c in zip((102, 106, 110), self.colors[:3]):
            fn = lambda xb, a=th1: N / (2 * SIGMA**2) * ((xb - MU0) ** 2 - (xb - a) ** 2)
            lines.add(ax.plot(fn, x_range=[96, 112, 0.1], color=c, stroke_width=th.STROKE_CURVE))
            tags.add(kit.math_label(rf"\theta_1 = {th1}", color=c).next_to(ax.c2p(112, fn(112)), RIGHT, buff=0.1))
        plot = VGroup(ax, lines, tags)
        defn = kit.callout(
            "definition",
            r"For every $\theta_1 > \theta_0$, $L(\theta_1 \mid x)/L(\theta_0 \mid x)$ is non-decreasing in a "
            r"statistic $T(x)$.",
            self.tier, title="Monotone likelihood ratio in $T$", width=5.4, size=th.SIZE_SMALL,
        )
        who = kit.prose(r"The normal family with known variance has it in $\bar x$; so does every one-parameter "
                        r"exponential family in its natural sufficient statistic.", size=th.SIZE_SMALL,
                        color=th.INK_2, width=5.4)
        right = VGroup(defn, who).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.9)
        self.place(row)
        with self.narrate(
            "The lemma answers one alternative at a time. To go further you need a property of the family. "
            "A family has a monotone likelihood ratio in a statistic T when, for every pair θ₁ above θ₀, the "
            "likelihood ratio never decreases as T grows. "
            "For the normal mean, the log ratio is a straight line in x̄. "
            "Whichever alternative you name, 102, 106, or 110, the line slopes upwards. "
            "Every one-parameter exponential family has the same property in its natural sufficient statistic."
        ) as t:
            t.wait_until("A family has")
            self.play(FadeIn(defn, shift=UP * 0.1), run_time=0.9)
            t.wait_until("For the normal mean")
            self.play(Create(ax), run_time=0.8)
            t.wait_until("Whichever alternative")
            self.play(LaggedStart(*[AnimationGroup(Create(l), FadeIn(g)) for l, g in zip(lines, tags)],
                                  lag_ratio=0.4), run_time=2.2)
            t.wait_until("Every one-parameter")
            self.play(FadeIn(who), run_time=0.8)

    def ump(self):
        self.slide("ump", "One region, best against every alternative",
                   book_section="s-monotone-likelihood-ratio-and-uniformly-most-powerful-tests")
        ax = kit.axes([98, 114, 2], [0, 1.05, 0.25], width=7.2, height=3.6, x_numbers=[100, 104, 108, 112],
                      y_numbers=[0, 0.5, 1], decimals=1, x_label=r"\mu_1")
        power = lambda m: stats.norm.sf((C - m) / SE)
        curve = ax.plot(power, x_range=[98, 114, 0.05], color=self.color, stroke_width=th.STROKE_CURVE)
        aline = DashedLine(ax.c2p(98, 0.05), ax.c2p(114, 0.05), color=th.BAD, stroke_width=2)
        dots = VGroup(*[Dot(ax.c2p(m, power(m)), radius=0.07, color=self.color) for m in (102, 106, 110)])
        dtags = VGroup(*[kit.math_label(f"{power(m):.2f}", color=self.color).next_to(d, UL, buff=0.06)
                         for m, d in zip((102, 106, 110), dots)])
        plot = VGroup(ax, aline, curve, dots, dtags)
        steps = kit.bullets(
            [r"For any $\theta_1 > \theta_0$, the lemma gives a region $T(x) > c$.",
             r"The cut-off $c$ is fixed by the size at $\theta_0$ alone, not by $\theta_1$.",
             r"So one region is most powerful against every $\theta_1 > \theta_0$: \textbf{uniformly most "
             r"powerful}."],
            size=th.SIZE_SMALL, width=5.0, buff=0.32,
        )
        rule = kit.prose(r"Here: reject when $\bar x > 104.94$.", size=th.SIZE_SMALL, color=self.color, width=None)
        right = VGroup(steps, rule).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "Now the payoff. "
            "With a monotone likelihood ratio, the lemma applied to any alternative above θ₀ produces a region "
            "of the same shape: T above some cut-off. "
            "And the cut-off is pinned down by the size at θ₀ alone. It does not depend on which alternative "
            "you plugged in. "
            "So the identical region is most powerful against every alternative at once. That is a uniformly "
            "most powerful test. "
            "Here is its power function, for the rule reject when x̄ exceeds 104.94. "
            "The school tier's one-sided rule was not merely a good guess. It is the single best rule for "
            "detecting an increase of any size."
        ) as t:
            t.wait_until("With a monotone")
            self.play(FadeIn(steps[0], shift=RIGHT * 0.15), run_time=0.7)
            t.wait_until("And the cut-off")
            self.play(FadeIn(steps[1], shift=RIGHT * 0.15), run_time=0.7)
            t.wait_until("So the identical")
            self.play(FadeIn(steps[2], shift=RIGHT * 0.15), run_time=0.7)
            t.wait_until("Here is its power")
            self.play(Create(ax), Create(aline), FadeIn(rule), run_time=0.8)
            self.play(Create(curve), run_time=1.4)
            self.play(LaggedStart(*[FadeIn(VGroup(d, g)) for d, g in zip(dots, dtags)], lag_ratio=0.3), run_time=1.0)

    def no_two_sided(self):
        self.slide("no-two-sided", "Two-sided alternatives have no single best test",
                   book_section="s-assumptions-and-when-they-fail")
        ax = kit.axes([90, 110, 2], [0, 1.05, 0.25], width=7.6, height=3.6, x_numbers=[90, 95, 100, 105, 110],
                      y_numbers=[0, 0.5, 1], decimals=1, x_label=r"\mu")
        up = ax.plot(lambda m: stats.norm.sf((C - m) / SE), x_range=[90, 110, 0.05], color=self.color,
                     stroke_width=th.STROKE_CURVE)
        lo_cut = MU0 - 1.645 * SE
        down = ax.plot(lambda m: stats.norm.cdf((lo_cut - m) / SE), x_range=[90, 110, 0.05], color=th.ORANGE,
                       stroke_width=th.STROKE_CURVE)
        aline = DashedLine(ax.c2p(90, 0.05), ax.c2p(110, 0.05), color=th.BAD, stroke_width=2)
        key = kit.legend([(r"\text{best against } \mu > 100", self.color),
                          (r"\text{best against } \mu < 100", th.ORANGE)])
        key.move_to(ax.c2p(100, 0.95))
        plot = VGroup(ax, aline, up, down, key)
        text = kit.prose(r"Each one-sided region is most powerful on its own side and nearly powerless on the "
                         r"other. No single region does both jobs.", size=th.SIZE_SMALL, color=th.INK_2, width=4.6)
        num = kit.prose(r"At $\mu = 94$: $0.0001$ against $0.64$.", size=th.SIZE_LABEL, color=th.INK_3, width=4.6)
        right = VGroup(text, num).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "The construction stops at one-sided alternatives. "
            "Against means above 100, the best region rejects for large x̄. "
            "Against means below 100, the best region rejects for small x̄. "
            "Each is most powerful on its own side and nearly powerless on the other: at 94, one has power "
            "0.0001 and the other 0.64. "
            "No single region does both jobs, so a two-sided alternative generally has no uniformly most "
            "powerful test at all."
        ) as t:
            self.play(Create(ax), Create(aline), run_time=0.8)
            t.wait_until("Against means above")
            self.play(Create(up), FadeIn(key[0]), run_time=1.2)
            t.wait_until("Against means below")
            self.play(Create(down), FadeIn(key[1]), run_time=1.2)
            t.wait_until("Each is most")
            self.play(FadeIn(text), FadeIn(num), run_time=0.8)

    def assumptions(self):
        self.slide("assumptions", "Assumptions, and when they fail", book_section="s-assumptions-and-when-they-fail")
        items = kit.bullets(
            [
                r"\textbf{Two exact hypotheses.} The lemma says nothing about a composite alternative unless a "
                r"monotone likelihood ratio extends it.",
                r"\textbf{A continuous null for $\Lambda(X)$.} With discrete data, sizes jump in steps and no "
                r"threshold may hit $\alpha$.",
                r"\textbf{A monotone likelihood ratio for UMP.} The Cauchy location family has none, so no UMP "
                r"test, even one-sided.",
                r"\textbf{One-sided alternatives.} A two-sided alternative generally has no UMP test.",
                r"\textbf{Wilks needs large $n$}, $\theta_0$ inside the parameter space, and a smooth likelihood.",
            ],
            size=th.SIZE_SMALL,
            width=12.4,
            buff=0.3,
        )
        self.place(items, "top-left")
        with self.narrate(
            "Five conditions carry these results. "
            "The lemma needs two exact hypotheses, unless a monotone likelihood ratio extends it. "
            "Hitting size α exactly needs a continuous null distribution for the ratio. With discrete data the "
            "achievable sizes jump in steps. "
            "A uniformly most powerful test needs a monotone likelihood ratio, and not every family has one: "
            "the Cauchy location family does not. "
            "A two-sided alternative generally has no uniformly most powerful test. "
            "And Wilks' approximation needs a large sample, θ₀ inside the parameter space, and a smooth "
            "likelihood."
        ) as t:
            for i, cue in enumerate(["The lemma needs", "Hitting size", "A uniformly most", "A two-sided",
                                     "And Wilks"]):
                t.wait_until(cue)
                self.play(FadeIn(items[i], shift=RIGHT * 0.15), run_time=0.6)

    def worked_example(self):
        self.slide("worked-example", "Worked example: a miscalibrated line", book_section="s-a-worked-example")
        given = kit.prose(r"Weights $N(\mu, 15^2)$, $n = 25$. $H_0: \mu = 100$ against $\mu_1 = 110$, $\alpha = 0.05$.",
                          size=th.SIZE_SMALL, color=th.INK_2, width=None)
        d = kit.Derivation(
            [
                r"c &= 100 + 1.645 \times \frac{15}{5} = 100 + 4.935 = 104.94",
                r"Z &= \frac{104.94 - 110}{15/5} = \frac{-5.06}{3} = -1.687",
                r"\text{power} &= P(Z > -1.687) \approx 0.954",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.45,
        )
        ax = kit.axes([92, 120, 4], [0, 0.15, 0.05], width=5.6, height=2.8, show_y_axis=False,
                      x_numbers=[92, 100, 108, 116])
        f0 = kit.density(ax, lambda x: stats.norm.pdf(x, MU0, SE), color=th.INK_3, fill_opacity=0)
        f1 = kit.density(ax, lambda x: stats.norm.pdf(x, MU1, SE), color=self.color, fill_opacity=0)
        a = kit.tail(ax, f0.curve, C, 120, color=th.BAD, opacity=0.55)
        p = kit.tail(ax, f1.curve, C, 120, color=self.color, opacity=0.3)
        cut = kit.vline(ax, C, 0.145, color=th.INK_2)
        ctag = kit.math_label(r"104.94", color=th.INK_2).next_to(cut, UP, buff=0.08)
        ptag = kit.math_label(r"0.954", color=self.color).move_to(ax.c2p(115.5, 0.1))
        plot = VGroup(ax, f0, f1, a, p, cut, ctag, ptag)
        row = VGroup(d, plot).arrange(RIGHT, buff=0.5)
        note = kit.prose(r"By the monotone likelihood ratio, the same rule is the UMP test against every "
                         r"$\mu_1 > 100$, with no recalculation.", size=th.SIZE_SMALL, color=self.color, width=12.4)
        col = VGroup(given, row, note).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "A factory line makes components of 100 grams, with σ equal to 15. "
            "Engineers want the most powerful 5 percent test of an upward shift to 110, from 25 components. "
            "The lemma says reject for large x̄, and the size fixes the cut-off: 100 plus 1.645 times 3, which "
            "is 104.94. "
            "Against a true mean of 110, the cut-off sits 1.687 standard errors below it. "
            "So the power is about 0.954: the test catches a shift to 110 about 95 percent of the time. "
            "And because the likelihood ratio is monotone, the same rule is the uniformly most powerful test "
            "against every shift upwards, with nothing to recalculate."
        ) as t:
            self.play(FadeIn(given), Create(ax), Create(f0.curve), Create(f1.curve), run_time=1.0)
            t.wait_until("The lemma says")
            self.play(d.show(0), Create(cut), FadeIn(ctag), FadeIn(a), run_time=1.2)
            t.wait_until("Against a true mean")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("So the power")
            self.play(d.show(2), FadeIn(p), FadeIn(ptag), run_time=1.2)
            t.wait_until("And because")
            self.play(FadeIn(note), run_time=0.8)
