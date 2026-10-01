"""Chapter 18, undergraduate tier: tests as rejection regions, power, t-tests.

Teaches from content/chapters/18-hypothesis-tests/undergrad.md. Numbers
(checked with scipy):

- z_0.05 = 1.645, z_0.2 = 0.842, t_{9,0.05} = 1.833, t_{9,0.025} = 2.262.
- Sample-space picture: n = 2, sigma = 1, R = {x1 + x2 > 1.645 * sqrt(2) =
  2.326}; 400 points from N(0, I) with kit.rng(1821), 25 of them in R.
- Power curves, sigma = 1, alpha = 0.05, power = P(Z > 1.645 - delta sqrt n):
  n = 10: 0.196, 0.475, 0.766 at delta = 0.25, 0.5, 0.75; n = 25: 0.346,
  0.804, 0.982; n = 50: 0.549, 0.971, 1.000.
- Sample size, one-sided, alpha 0.05, power 0.8: n = (1.645 + 0.842)^2 /
  (delta/sigma)^2 = 24.7 for delta = sigma/2 (so 25), 98.9 for sigma/4 (99).
- p-values: 4000 one-sided z-test p-values under H0 with kit.rng(1811);
  5.35% fall below 0.05.
- Practical significance (an added illustration): true difference 0.3,
  sigma = 10 per group, SE = 10 sqrt(2/n): n = 100, 1000, 10000, 50000 give
  z = 0.21, 0.67, 2.12, 4.74 and two-sided p = 0.83, 0.50, 0.034, 2.1e-6.
- Worked example (paired differences 2.1, 1.4, 3.0, 0.8, 1.9, 2.4, -0.3,
  1.6, 2.0, 1.1): sum 16.0, mean 1.60, sum of squared deviations 7.64,
  s_D = sqrt(7.64/9) = 0.921, SE = 0.291, t = 5.49, two-sided p = 0.0004;
  95% interval 1.60 +/- 2.262 * 0.291 = (0.94, 2.26). The chapter text
  prints 8.34, 0.963, 0.305, and 5.25; those are arithmetic slips (the
  squared deviations sum to 7.64), so the scene shows the computed values.
  The conclusion (reject, p < 0.001) is unchanged.
"""

from manim import *
from scipy import stats

import kit
from kit import theme as th
from kit.narration import split_sentences, spoken

ZA = stats.norm.isf(0.05)
D = np.array([2.1, 1.4, 3.0, 0.8, 1.9, 2.4, -0.3, 1.6, 2.0, 1.1])

_FIX = [("Type II", "Type two"), ("Type I", "Type one"), ("H₀", "H nought"), ("H₁", "H one"),
        ("μ₀", "mew nought"), ("Θ₀", "theta nought")]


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
                "Hypothesis tests, built from the sampling distribution. When is a difference big enough to "
                "believe?"
            )
        )
        self.decision_rule()
        self.critical_value()
        self.power_function()
        self.what_moves_power()
        self.t_test()
        self.two_samples()
        self.sample_size()
        self.duality()
        self.p_uniform()
        self.practical()
        self.assumptions()
        self.worked_example()
        self.closing_slide(
            [
                r"A test is a rejection region $R$; its size is $P_{\theta_0}(X \in R)$.",
                r"The power function $\beta(\mu)$ is $\alpha$ at $\mu_0$ and rises with $\delta$ and $n$.",
                r"Unknown $\sigma$: $s$ and $t_{n-1,\alpha}$; paired data: test the differences.",
                r"$n = \sigma^2(z_\alpha + z_\beta)^2/\delta^2$; a test and an interval are one calculation.",
            ],
            narration=(
                "Here is what to keep. A test is a rejection region, and its size is the probability of "
                "landing in it when the null is true. "
                "The power function equals α at the null and rises with the effect and the sample size. "
                "With σ unknown, use s and a t critical value; with paired data, test the differences. "
                "Sample size comes from running power backwards, and a two-sided test and a confidence "
                "interval are the same calculation. "
                "The next chapter asks which test, among all those with the same α, you should use."
            ),
            stepping_up=(
                r"The postgraduate lecture generalises $R$ to a test function $\phi$ that can randomise, and "
                r"treats the p-value as a random variable."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def decision_rule(self):
        self.slide("decision-rule", "A test is a rule on the sample space",
                   book_section="s-a-test-as-a-decision-rule")
        lim = 3.2
        ax = kit.axes([-lim, lim, 1], [-lim, lim, 1], width=4.8, height=4.8, x_numbers=[-3, 0, 3],
                      y_numbers=[-3, 0, 3], x_label="x_1", y_label="x_2")
        edge_axes(ax)
        thr = ZA * np.sqrt(2)
        corners = [ax.c2p(thr - lim, lim), ax.c2p(lim, lim), ax.c2p(lim, thr - lim)]
        region = Polygon(*corners, fill_color=th.BAD, fill_opacity=0.14, stroke_width=0)
        edge = Line(ax.c2p(thr - lim, lim), ax.c2p(lim, thr - lim), color=th.BAD, stroke_width=3)
        rtag = kit.math_label("R", size=th.SIZE_BODY, color=th.BAD).move_to(ax.c2p(2.5, 2.4))
        pts = kit.rng(1821).normal(size=(400, 2))
        pts = pts[(np.abs(pts) < lim - 0.05).all(axis=1)]
        inside = pts.sum(axis=1) > thr
        cloud_out = kit.scatter(ax, pts[~inside, 0], pts[~inside, 1], color=th.INK_4, radius=0.035, opacity=0.7)
        cloud_in = kit.scatter(ax, pts[inside, 0], pts[inside, 1], color=th.BAD, radius=0.05, opacity=0.95)
        plot = VGroup(ax, region, edge, rtag)
        text = kit.bullets(
            [
                r"You observe $x$, and reject $H_0$ exactly when $x \in R$.",
                r"The \textbf{size} is $P_{\theta_0}(X \in R)$: the chance of rejecting when $H_0$ is true.",
                r"For a composite null it is $\sup_{\theta \in \Theta_0} P_\theta(X \in R)$; a \textbf{level} is "
                r"any bound you claim for it.",
            ],
            size=th.SIZE_SMALL,
            width=6.8,
        )
        cap = kit.prose(r"Here $n = 2$, and $R$ is the half-plane $\bar x > z_{0.05}\,\sigma/\sqrt 2$. "
                        r"Of 400 samples drawn under $H_0$, 25 land in $R$.",
                        size=th.SIZE_LABEL, color=th.INK_3, width=6.8)
        side = VGroup(text, cap).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(VGroup(plot, cloud_out, cloud_in), side).arrange(RIGHT, buff=0.7)
        self.place(row)
        with self.narrate(
            "A hypothesis test is a rule that splits the sample space into a rejection region, R, and the "
            "rest. "
            "You observe the data, and you reject the null exactly when the data land in R. "
            "With two observations the sample space is a plane, and the one-sided z-test's region is this "
            "half-plane, where the mean of the two is large. "
            "Draw samples with the null true, and a small share of them land in R. "
            "That long-run share is the size of the test. "
            "For a composite null, the size is the worst case over the null, and a level is any upper bound "
            "you claim for it."
        ) as t:
            t.wait_until("A hypothesis test is")
            self.play(Create(ax), run_time=0.8)
            t.wait_until("You observe the data")
            self.play(FadeIn(text[0], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("With two observations")
            self.play(FadeIn(region), Create(edge), FadeIn(rtag), run_time=1.0)
            t.wait_until("Draw samples")
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in cloud_out], lag_ratio=0.004), run_time=2.0)
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in cloud_in], lag_ratio=0.05), FadeIn(cap),
                      run_time=1.0)
            t.wait_until("That long-run share")
            self.play(FadeIn(text[1], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("For a composite null")
            self.play(FadeIn(text[2], shift=RIGHT * 0.15), run_time=0.6)

    def critical_value(self):
        self.slide("critical-value", "The critical value is derived, not assumed",
                   book_section="s-a-test-as-a-decision-rule")
        d = kit.Derivation(
            [
                r"R &= \left\{ x : \frac{\bar x - \mu_0}{\sigma/\sqrt n} > z_\alpha \right\}",
                r"P_{\mu_0}(X \in R) &= P(Z > z_\alpha)",
                r"&= \alpha",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.4,
        )
        why = kit.prose(r"Under $H_0$, $(\bar X - \mu_0)/(\sigma/\sqrt n)$ is exactly $N(0,1)$.",
                        size=th.SIZE_SMALL, color=th.INK_3, width=5.6)
        left = VGroup(d, why).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        ax = kit.axes([-4, 4, 1], [0, 0.42, 0.1], width=5.6, height=2.8, show_y_axis=False,
                      x_numbers=[-3, -2, -1, 0, 1, 2, 3])
        dens = kit.density(ax, stats.norm.pdf, color=th.INK_3, fill_opacity=0.06)
        area = kit.tail(ax, dens.curve, ZA, 4, color=th.BAD, opacity=0.5)
        cut = kit.vline(ax, ZA, 0.25, color=th.BAD)
        ctag = kit.math_label(r"z_\alpha", size=th.SIZE_LABEL, color=th.BAD).next_to(cut, UP, buff=0.08)
        atag = kit.math_label(r"\alpha", size=th.SIZE_LABEL, color=th.BAD).move_to(ax.c2p(2.7, 0.06))
        plot = VGroup(ax, dens, area, cut, ctag, atag)
        row = VGroup(left, plot).arrange(RIGHT, buff=0.7)
        foot = kit.prose(r"$1.645$ is the value that makes the size come out to $0.05$, nothing more.",
                         size=th.SIZE_SMALL, color=self.color, width=None)
        col = VGroup(row, foot).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "For the one-sided z-test of μ equal to μ₀ against μ above μ₀, the region is not a guess. "
            "Reject when the standardised mean exceeds z α. "
            "Under the null, the standardised mean is exactly standard normal. "
            "So the probability of landing in R is the probability that Z exceeds z α, which is α by the "
            "definition of z α. "
            "The 1.645 the school tier quoted is the value that makes the size come out to 0.05, and nothing "
            "more."
        ) as t:
            self.play(Create(ax), FadeIn(dens), run_time=0.8)
            t.wait_until("Reject when")
            self.play(d.show(0), Create(cut), FadeIn(ctag), run_time=1.2)
            t.wait_until("Under the null")
            self.play(FadeIn(why), run_time=0.7)
            t.wait_until("So the probability")
            self.play(d.show(1), run_time=1.0)
            self.play(d.show(2), FadeIn(area), FadeIn(atag), run_time=1.0)
            t.wait_until("The 1.645")
            self.play(FadeIn(foot), run_time=0.7)

    def power_function(self):
        self.slide("power-function", "Power as a function of the alternative",
                   book_section="s-power-as-a-function-of-the-alternative")
        n = 25
        top = kit.axes([-3, 7, 1], [0, 0.42, 0.2], width=7.0, height=1.9, show_y_axis=False,
                       x_numbers=[-2, 0, 2, 4, 6])
        bottom = kit.axes([0, 0.8, 0.1], [0, 1.05, 0.25], width=7.0, height=2.3,
                          x_numbers=[0, 0.2, 0.4, 0.6, 0.8], y_numbers=[0, 0.5, 1], decimals=1,
                          x_label=r"\delta/\sigma")
        stack = VGroup(top, bottom).arrange(DOWN, buff=0.55)
        f = kit.formula(r"\beta(\mu_0 + \delta) = P\!\left(Z > z_\alpha - \frac{\delta\sqrt n}{\sigma}\right)",
                        size=th.SIZE_MATH_SMALL)
        notes = kit.bullets(
            [r"At $\delta = 0$ it equals the size, $\alpha$.",
             r"At $\delta > 0$ it is the chance of catching that alternative; $1 - \beta(\mu)$ is the Type II "
             r"error rate there."],
            size=th.SIZE_SMALL, width=5.2, buff=0.3,
        )
        cap = kit.prose(r"Here $\alpha = 0.05$ and $n = 25$.", size=th.SIZE_LABEL, color=th.INK_3, width=None)
        side = VGroup(f, notes, cap).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(stack, side).arrange(RIGHT, buff=0.5)
        self.place(row)
        null = kit.density(top, stats.norm.pdf, color=th.INK_3, fill_opacity=0)
        cut = kit.vline(top, ZA, 0.42, color=th.INK_2)
        dt = ValueTracker(0.0)

        def shift():
            return dt.get_value() * np.sqrt(n)

        alt = always_redraw(lambda: kit.density(top, lambda x: stats.norm.pdf(x - shift()), color=self.color,
                                                fill_opacity=0))
        shade = always_redraw(lambda: kit.tail(top, top.plot(lambda x: stats.norm.pdf(x - shift()),
                                                             x_range=[ZA, 7, 0.05]), ZA, 7,
                                               color=self.color, opacity=0.4))
        power = lambda d: stats.norm.sf(ZA - d * np.sqrt(n))
        trace = always_redraw(lambda: bottom.plot(power, x_range=[0, max(dt.get_value(), 0.005), 0.005],
                                                  color=self.color, stroke_width=th.STROKE_CURVE))
        dot = always_redraw(lambda: Dot(bottom.c2p(dt.get_value(), power(dt.get_value())), radius=0.08,
                                        color=self.color))
        alpha_line = DashedLine(bottom.c2p(0, 0.05), bottom.c2p(0.8, 0.05), color=th.BAD, stroke_width=2)
        alpha_tag = kit.math_label(r"\alpha", color=th.BAD).next_to(bottom.c2p(0.8, 0.05), UP, buff=0.08)
        ltop = kit.prose(r"$H_0$ and the true distribution of the $z$ statistic", size=th.SIZE_LABEL,
                         color=th.INK_3, width=None).next_to(top, UP, buff=0.05).align_to(top, LEFT)
        lbot = kit.prose(r"power function $\beta(\mu)$", size=th.SIZE_LABEL, color=self.color,
                         width=None).next_to(bottom.c2p(0, 1.05), RIGHT, buff=0.25)
        with self.narrate(
            "The power function reports the probability of rejecting at every value of μ, not only at μ₀. "
            "Substitute the true mean, μ₀ plus δ, into the rejection event, and you get this formula. "
            "When δ is zero, the true distribution sits on the null, and the power is the size, α. "
            "Now slide the true mean upwards. "
            "The distribution of the statistic moves right, more of it passes the cut-off, and the power climbs "
            "towards one. "
            "At any alternative, one minus the power is the Type II error rate against it."
        ) as t:
            self.play(Create(top), Create(null.curve), Create(cut), FadeIn(ltop), run_time=1.0)
            self.play(Create(bottom), FadeIn(lbot), Create(alpha_line), FadeIn(alpha_tag), run_time=1.0)
            t.wait_until("Substitute the true")
            self.play(Write(f), run_time=1.4)
            self.add(alt, shade, trace)
            t.wait_until("When δ is zero")
            self.play(FadeIn(dot, scale=0.5), FadeIn(notes[0]), run_time=1.0)
            t.wait_until("Now slide")
            self.play(dt.animate.set_value(0.8), run_time=t.until_end("The distribution of") or 5.0,
                      rate_func=linear)
            t.wait_until("At any alternative")
            self.play(FadeIn(notes[1]), FadeIn(cap), run_time=0.8)

    def what_moves_power(self):
        self.slide("what-moves-power", "Bigger effect, bigger sample, less noise",
                   book_section="s-power-as-a-function-of-the-alternative")
        ax = kit.axes([0, 1, 0.1], [0, 1.05, 0.25], width=7.4, height=4.0, x_numbers=[0, 0.25, 0.5, 0.75, 1],
                      y_numbers=[0, 0.5, 1], decimals=2, x_label=r"\delta/\sigma", y_label=r"\text{power}")
        for lab in ax.number_labels:
            pass
        curves = VGroup()
        tags = VGroup()
        spots = {10: 0.62, 25: 0.4, 50: 0.2}
        for n, c in zip((10, 25, 50), self.colors[:3]):
            fn = lambda d, n=n: stats.norm.sf(ZA - d * np.sqrt(n))
            curves.add(ax.plot(fn, x_range=[0, 1, 0.005], color=c, stroke_width=th.STROKE_CURVE))
            x = spots[n]
            tags.add(kit.math_label(rf"n = {n}", color=c).next_to(ax.c2p(x, fn(x)), RIGHT, buff=0.15))
        alpha_line = DashedLine(ax.c2p(0, 0.05), ax.c2p(1, 0.05), color=th.BAD, stroke_width=2)
        plot = VGroup(ax, alpha_line, curves, tags)
        notes = kit.bullets(
            [r"Larger $\delta$: a bigger effect is easier to tell from zero.",
             r"Larger $n$: the standard error shrinks.",
             r"Larger $\sigma$: more noise buries the same signal."],
            size=th.SIZE_SMALL, width=4.6, buff=0.35,
        )
        row = VGroup(plot, notes).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "Three facts fall straight out of the formula. "
            "Power increases as δ grows, because a larger true effect is easier to distinguish from zero. "
            "Power increases with n, because the standard error shrinks: here are the curves for 10, 25, and "
            "50 observations. "
            "And power falls as σ grows, because more population noise buries the same signal. "
            "Every curve starts at α when δ is zero, and rises smoothly towards one."
        ) as t:
            self.play(Create(ax), Create(alpha_line), run_time=1.0)
            t.wait_until("Power increases as δ")
            self.play(Create(curves[0]), FadeIn(tags[0]), FadeIn(notes[0]), run_time=1.2)
            t.wait_until("Power increases with n")
            self.play(Create(curves[1]), FadeIn(tags[1]), FadeIn(notes[1]), run_time=1.0)
            self.play(Create(curves[2]), FadeIn(tags[2]), run_time=1.0)
            t.wait_until("And power falls")
            self.play(FadeIn(notes[2]), run_time=0.7)

    def t_test(self):
        self.slide("t-test", "When σ is unknown: the t-test", book_section="s-the-t-test-one-mean-and-two")
        f = kit.formula(r"R = \left\{ x : \frac{\bar x - \mu_0}{s/\sqrt n} > t_{n-1,\alpha} \right\}",
                        size=th.SIZE_MATH_SMALL)
        why = kit.prose(r"The random denominator $s$ adds its own variability. For normal data, under $H_0$ the "
                        r"statistic follows $t_{n-1}$.", size=th.SIZE_SMALL, color=th.INK_2, width=5.2)
        num = kit.prose(r"With $n = 10$: $t_{9,0.05} = 1.833$, against $z_{0.05} = 1.645$.", size=th.SIZE_SMALL,
                        color=self.color, width=5.2)
        left = VGroup(f, why, num).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        ax = kit.axes([-4, 4, 1], [0, 0.42, 0.1], width=6.2, height=3.2, show_y_axis=False,
                      x_numbers=[-3, -2, -1, 0, 1, 2, 3])
        normal = kit.density(ax, stats.norm.pdf, color=th.INK_4, fill_opacity=0)
        t9 = kit.density(ax, lambda x: stats.t.pdf(x, 9), color=self.color, fill_opacity=0.08)
        tc = stats.t.isf(0.05, 9)
        shade = kit.tail(ax, t9.curve, tc, 4, color=self.color, opacity=0.45)
        c1 = kit.vline(ax, ZA, 0.3, color=th.INK_4)
        c2 = kit.vline(ax, tc, 0.3, color=self.color)
        g1 = kit.math_label(r"1.645", color=th.INK_4).move_to(ax.c2p(1.15, 0.16))
        g2 = kit.math_label(r"1.833", color=self.color).move_to(ax.c2p(2.45, 0.30))
        key = kit.legend([(r"N(0,1)", th.INK_4), (r"t_9", self.color)])
        key.move_to(ax.c2p(-2.9, 0.33))
        plot = VGroup(ax, normal, t9, shade, c1, c2, g1, g2, key)
        row = VGroup(left, plot).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "You almost never know σ. "
            "Replace it with the sample standard deviation s, and the statistic is no longer standard normal, "
            "because the random denominator adds variability of its own. "
            "For normally distributed data, under the null it follows a t-distribution with n minus 1 degrees "
            "of freedom. "
            "So the one-sample t-test uses the z-test's region, with s in place of σ and a t critical value in "
            "place of z α. "
            "With 10 observations the cut-off moves out from 1.645 to 1.833, because t has heavier tails."
        ) as t:
            self.play(Create(ax), Create(normal.curve), run_time=0.8)
            t.wait_until("Replace it")
            self.play(FadeIn(why), run_time=0.7)
            t.wait_until("For normally")
            self.play(FadeIn(t9), FadeIn(key), run_time=1.0)
            t.wait_until("So the one-sample")
            self.play(Write(f), run_time=1.4)
            t.wait_until("With 10 observations")
            self.play(Create(c1), FadeIn(g1), Create(c2), FadeIn(g2), FadeIn(shade), FadeIn(num), run_time=1.2)

    def two_samples(self):
        self.slide("two-samples", "Two samples, and pairs", book_section="s-the-t-test-one-mean-and-two")
        pooled = kit.callout(
            "result",
            kit.formula(r"s_p^2 = \frac{(n_1-1)s_1^2 + (n_2-1)s_2^2}{n_1+n_2-2}, \qquad "
                        r"T = \frac{\bar X_1 - \bar X_2}{s_p\sqrt{1/n_1 + 1/n_2}} \sim t_{n_1+n_2-2}",
                        size=th.SIZE_MATH_SMALL),
            self.tier, title="Pooled, common unknown variance", width=12.4,
        )
        welch = kit.prose(
            r"\textbf{Welch}, for unequal variances: the unpooled $\sqrt{s_1^2/n_1 + s_2^2/n_2}$, with approximate, "
            r"generally fractional, degrees of freedom.", size=th.SIZE_SMALL, color=th.INK_2, width=12.0,
        )
        paired = kit.callout(
            "result",
            kit.formula(r"D_i = X_i - Y_i, \qquad T = \frac{\bar D}{s_D/\sqrt n} \sim t_{n-1}",
                        size=th.SIZE_MATH_SMALL),
            self.tier, title="Paired: a one-sample test on the differences", width=12.4,
        )
        why = kit.prose("Pairing removes between-subject variability, so it detects a smaller effect at the same "
                        "$n$.", size=th.SIZE_SMALL, color=th.INK_3, width=12.0)
        col = VGroup(pooled, welch, paired, why).arrange(DOWN, buff=0.35)
        self.place(col)
        with self.narrate(
            "For two independent samples with a common unknown variance, pool the two sample variances into "
            "one estimate. "
            "The difference of means over its standard error then follows t with n1 plus n2 minus 2 degrees "
            "of freedom. "
            "When the variances cannot be assumed equal, Welch's test keeps them separate, with approximate "
            "degrees of freedom. "
            "When the samples are paired, such as the same students before and after a course, run a "
            "one-sample test on the differences. "
            "Pairing removes the variation between subjects, so it detects a smaller effect with the same "
            "number of people."
        ) as t:
            self.play(FadeIn(pooled, shift=UP * 0.1), run_time=1.0)
            t.wait_until("When the variances")
            self.play(FadeIn(welch, shift=UP * 0.1), run_time=0.8)
            t.wait_until("When the samples are paired")
            self.play(FadeIn(paired, shift=UP * 0.1), run_time=1.0)
            t.wait_until("Pairing removes")
            self.play(FadeIn(why), run_time=0.7)

    def sample_size(self):
        self.slide("sample-size", "Sample size for a required power", book_section="s-sample-size-for-a-required-power")
        d = kit.Derivation(
            [
                r"\beta(\mu_0 + \delta) &= P\!\left(Z > z_\alpha - \tfrac{\delta\sqrt n}{\sigma}\right) = 1 - \beta",
                r"z_\alpha - \frac{\delta\sqrt n}{\sigma} &= -z_\beta",
                r"n &= \frac{\sigma^2 (z_\alpha + z_\beta)^2}{\delta^2}",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.4,
        )
        note = kit.prose(r"With an argument, $\beta(\mu)$ is the power function. Alone, $\beta$ is the Type II "
                         r"error rate at the named alternative: $\beta = 1 - \beta(\mu_0 + \delta)$.",
                         size=th.SIZE_LABEL, color=th.INK_3, width=6.4)
        left = VGroup(d, note).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        tab = kit.table(
            [[r"$\sigma/2$", r"$24.7 \to 25$"], [r"$\sigma/4$", r"$98.9 \to 99$"]],
            header=[r"$\delta$", r"$n$"], align=["l", "r"], size=th.SIZE_SMALL,
        )
        tcap = kit.prose(r"One-sided, $\alpha = 0.05$, power $0.8$: $z_\alpha + z_\beta = 1.645 + 0.842$.",
                         size=th.SIZE_LABEL, color=th.INK_3, width=4.6)
        punch = kit.prose(r"Halve $\delta$, and $n$ quadruples.", size=th.SIZE_SMALL, color=self.color, width=4.6)
        right = VGroup(tcap, tab, punch).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(left, right).arrange(RIGHT, buff=0.7)
        self.place(row)
        with self.narrate(
            "Design questions run the power calculation backwards: fix a target power, one minus β, at an "
            "alternative δ. "
            "Here β appears in two roles: with an argument it is the power function, and alone it is the Type "
            "II error rate at that alternative. "
            "Setting the power equal to one minus β means z α minus δ root n over σ must equal minus z β. "
            "Solve for n. "
            "For a one-sided test at 5 percent with power 0.8, an effect of half a standard deviation needs "
            "about 25 observations. "
            "Halve the effect to a quarter of a standard deviation, and you need 99. "
            "Sample size scales with σ² over δ²."
        ) as t:
            self.play(d.show(0), run_time=1.2)
            t.wait_until("Here β appears")
            self.play(FadeIn(note), run_time=0.7)
            t.wait_until("Setting the power")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("Solve for n")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("For a one-sided test")
            self.play(FadeIn(tcap), FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(VGroup(*tab.cells[1])),
                      run_time=0.9)
            t.wait_until("Halve the effect")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.7)
            t.wait_until("Sample size scales")
            self.play(FadeIn(punch), run_time=0.7)

    def duality(self):
        self.slide("duality", "A test and an interval are one calculation",
                   book_section="s-the-duality-with-confidence-intervals")
        f = kit.formula(
            r"\left|\frac{\bar x - \mu_0}{s/\sqrt n}\right| > t_{n-1,\alpha/2}",
            r"\quad\Longleftrightarrow\quad",
            r"\mu_0 \notin \bar x \pm t_{n-1,\alpha/2}\frac{s}{\sqrt n}",
            size=th.SIZE_MATH_SMALL,
        )
        mean, se = D.mean(), D.std(ddof=1) / np.sqrt(len(D))
        tc = stats.t.isf(0.025, 9)
        lo, hi = mean - tc * se, mean + tc * se
        line = NumberLine(x_range=[-0.5, 3.0, 0.5], length=11.0, color=th.INK_3, stroke_width=th.STROKE_AXIS,
                          include_numbers=False)
        nums = VGroup(*[kit.math_label(f"{v:g}", size=th.SIZE_LABEL - 2).next_to(line.n2p(v), DOWN, 0.18)
                        for v in (-0.5, 0, 0.5, 1, 1.5, 2, 2.5, 3)])
        band = Line(line.n2p(lo), line.n2p(hi), color=th.GOOD, stroke_width=12).shift(UP * 0.55)
        ends = VGroup(*[Line(line.n2p(v) + UP * 0.35, line.n2p(v) + UP * 0.75, color=th.GOOD, stroke_width=4)
                        for v in (lo, hi)])
        centre = Dot(line.n2p(mean) + UP * 0.55, radius=0.1, color=th.INK)
        ctag = kit.math_label(r"\bar d = 1.60", color=th.INK).next_to(centre, UP, buff=0.22)
        mu0 = ValueTracker(2.8)

        def marker():
            v = mu0.get_value()
            colour = th.GOOD if lo <= v <= hi else th.BAD
            tri = Triangle(fill_color=colour, fill_opacity=1, stroke_width=0).scale(0.13).rotate(PI)
            return tri.move_to(line.n2p(v) + DOWN * 0.75)

        m = always_redraw(marker)
        mlab = always_redraw(lambda: kit.math_label(r"\mu_0", color=th.INK_2).next_to(m, DOWN, buff=0.1))
        legend = VGroup(
            kit.prose(r"$\mu_0$ inside: do not reject", size=th.SIZE_LABEL, color=th.GOOD, width=None),
            kit.prose(r"$\mu_0$ outside: reject", size=th.SIZE_LABEL, color=th.BAD, width=None),
        ).arrange(RIGHT, buff=1.0)
        pic = VGroup(line, nums, band, ends, centre, ctag)
        cap = kit.prose(r"The worked example's 95\% interval is $(0.94,\ 2.26)$, from $n = 10$ pairs.",
                        size=th.SIZE_LABEL, color=th.INK_3, width=None)
        col = VGroup(f, cap, pic, legend).arrange(DOWN, buff=0.45)
        legend.shift(DOWN * 0.7)
        self.place(col)
        with self.narrate(
            "A two-sided test and a confidence interval are the same calculation, read two ways. "
            "The t-test rejects μ₀ exactly when μ₀ lies more than the interval's half-width from the sample "
            "mean. "
            "Here is the 95 percent interval from this lecture's worked example: 0.94 to 2.26. "
            "Slide a candidate μ₀ along the line. "
            "Inside the interval, the test does not reject it. Outside, it does. "
            "The interval is exactly the set of values the test fails to reject. "
            "At zero, the no-effect value, μ₀ sits outside, so the test rejects."
        ) as t:
            self.play(Write(f), run_time=1.6)
            t.wait_until("Here is the 95")
            self.play(Create(line), FadeIn(nums), FadeIn(cap), run_time=0.8)
            self.play(Create(band), FadeIn(ends), FadeIn(centre), FadeIn(ctag), run_time=1.0)
            t.wait_until("Slide a candidate")
            self.add(m, mlab)
            self.play(FadeIn(legend), run_time=0.6)
            self.play(mu0.animate.set_value(-0.3), run_time=t.until("At zero") - 0.4 if t.until("At zero") > 1.4
                      else 3.0, rate_func=there_and_back_with_pause)
            t.wait_until("At zero")
            self.play(mu0.animate.set_value(0.0), run_time=1.2)

    def p_uniform(self):
        self.slide("p-uniform", "Under the null, the p-value is uniform", book_section="s-the-p-value-precisely")
        z = kit.rng(1811).normal(size=4000)
        p = stats.norm.sf(z)
        edges = np.linspace(0, 1, 21)
        counts, _ = np.histogram(p, bins=edges)
        ax = kit.axes([0, 1, 0.1], [0, 1.6, 0.5], width=6.4, height=3.2, x_numbers=[0, 0.25, 0.5, 0.75, 1],
                      y_numbers=[0, 1], decimals=2, x_label=r"p")
        hist = kit.bars(ax, edges, counts / (len(p) * 0.05), color=self.color, fill_opacity=0.3)
        hist[0].set_fill(th.BAD, opacity=0.5).set_stroke(th.BAD)
        one = DashedLine(ax.c2p(0, 1), ax.c2p(1, 1), color=th.INK_3, stroke_width=2)
        cap = kit.prose(r"4000 one-sided $z$-tests with $H_0$ true: 5.35\% give $p < 0.05$.", size=th.SIZE_LABEL,
                        color=th.INK_3, width=6.4)
        left = VGroup(VGroup(ax, hist, one), cap).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        defn = kit.formula(r"p = \inf\{\alpha : x \in R_\alpha\}", size=th.SIZE_MATH_SMALL)
        pit = kit.Derivation(
            [
                r"P &= 1 - F_0(T)",
                r"P(P \le u) &= P\big(F_0(T) \ge 1 - u\big) = u",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        so = kit.prose(r"So ``reject when $p < \alpha$'' has size $\alpha$ by construction.", size=th.SIZE_SMALL,
                       color=self.color, width=5.4)
        right = VGroup(defn, pit, so).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(left, right).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "Define the p-value precisely: it is the smallest level at which you would reject with the data in "
            "hand. "
            "Before the data arrive, the p-value is a random variable, and under a continuous null it has a "
            "clean distribution. "
            "If T has continuous distribution function F nought under the null, then P is one minus F nought "
            "of T, and the probability integral transform makes it uniform on zero to one. "
            "Here are four thousand p-values from tests where the null is true. The histogram is flat. "
            "About 5 percent of them fall below 0.05, which is exactly why rejecting when p is below α has "
            "size α."
        ) as t:
            self.play(Write(defn), run_time=1.2)
            t.wait_until("If T has")
            self.play(pit.show(0), run_time=1.0)
            self.play(pit.show(1), run_time=1.2)
            t.wait_until("Here are four")
            self.play(Create(ax), Create(one), run_time=0.8)
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in hist], lag_ratio=0.05), FadeIn(cap), run_time=1.6)
            t.wait_until("About 5 percent")
            self.play(Indicate(hist[0], color=th.BAD, scale_factor=1.1), FadeIn(so), run_time=1.0)

    def practical(self):
        self.slide("practical", "Significant is not the same as important",
                   book_section="s-statistical-against-practical-significance")
        ax = kit.axes([-3, 3.5, 0.5], [0, 5, 1], width=8.0, height=3.6, show_y_axis=False,
                      x_numbers=[-3, -2, -1, 0, 1, 2, 3], x_label=r"\text{difference in means}")
        zero = kit.vline(ax, 0, 4.8, color=th.INK_4)
        rows = VGroup()
        ns = [100, 1000, 10000, 50000]
        ptxt = ["0.83", "0.50", "0.034", r"2\times 10^{-6}"]
        for i, (n, ptx) in enumerate(zip(ns, ptxt)):
            se = 10 * np.sqrt(2 / n)
            y = 4.2 - i * 1.0
            colour = th.INK_3 if 0.3 - 1.96 * se < 0 else self.color
            seg = Line(ax.c2p(0.3 - 1.96 * se, y), ax.c2p(0.3 + 1.96 * se, y), color=colour, stroke_width=6)
            dot = Dot(ax.c2p(0.3, y), radius=0.08, color=colour)
            nl = kit.math_label(rf"n = {n:,}".replace(",", r"{,}"), color=th.INK_2)
            nl.next_to(ax.c2p(-3, y), LEFT, buff=0.25)
            pl = kit.math_label(rf"p = {ptx}", color=colour).next_to(ax.c2p(3.5, y), RIGHT, buff=0.25)
            rows.add(VGroup(seg, dot, nl, pl))
        plot = VGroup(ax, zero, rows)
        cap = kit.prose(r"An illustration: a true difference of $0.3$ with $\sigma = 10$ per group, 95\% intervals "
                        r"as the sample grows.", size=th.SIZE_LABEL, color=th.INK_3, width=11.5)
        msg = kit.prose(r"Report the effect and its interval, not the p-value alone.", size=th.SIZE_SMALL,
                        color=self.color, width=None)
        col = VGroup(cap, plot, msg).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "A test answers whether the effect is exactly zero, not whether it is worth acting on. "
            "Take a tiny true difference, 0.3 on a scale where individuals vary by 10. "
            "With 100 people per group, the interval is wide and the test sees nothing. "
            "Grow the sample, and the standard error shrinks like one over root n. "
            "By fifty thousand per group, the p-value is about two in a million, though the effect is as small "
            "as ever. "
            "A large enough sample makes almost any non-zero effect significant, and a small study can miss an "
            "important one. "
            "So report the estimated effect and its confidence interval alongside the p-value."
        ) as t:
            self.play(FadeIn(cap), Create(ax), Create(zero), run_time=1.0)
            t.wait_until("With 100 people")
            self.play(FadeIn(rows[0]), run_time=0.8)
            t.wait_until("Grow the sample")
            self.play(FadeIn(rows[1]), run_time=0.7)
            self.play(FadeIn(rows[2]), run_time=0.7)
            t.wait_until("By fifty thousand")
            self.play(FadeIn(rows[3]), run_time=0.8)
            t.wait_until("So report")
            self.play(FadeIn(msg), run_time=0.7)

    def assumptions(self):
        self.slide("assumptions", "Assumptions, and when they fail", book_section="s-assumptions-and-when-they-fail")
        items = kit.bullets(
            [
                r"\textbf{Independence.} Repeated measurements treated as independent understate the standard "
                r"error.",
                r"\textbf{Normality, or a large enough $n$.} Exact $t$ needs normal data; the central limit theorem "
                r"rescues large samples.",
                r"\textbf{Equal variances for pooling.} With unequal variances and sizes, use Welch's test.",
                r"\textbf{Alternative and level fixed in advance.} Choosing them after seeing the data breaks the "
                r"size guarantee.",
                r"\textbf{Randomisation for pairs.} Without it, a paired difference need not be causal.",
            ],
            size=th.SIZE_SMALL,
            width=12.4,
            buff=0.3,
        )
        self.place(items, "top-left")
        with self.narrate(
            "Five assumptions carry these tests. "
            "Independence: repeated measurements treated as independent understate the standard error. "
            "Normality, or a large enough sample: exact t needs normal data, and the central limit theorem "
            "rescues larger samples. "
            "Equal variances for the pooled test: otherwise its true size drifts from α, and Welch's test is "
            "the replacement. "
            "A pre-specified alternative and level: choosing them after seeing the data breaks the guarantee. "
            "And randomisation for a paired design, or the differences need not reflect the treatment."
        ) as t:
            for i, cue in enumerate(["Independence:", "Normality, or", "Equal variances", "A pre-specified",
                                     "And randomisation"]):
                t.wait_until(cue)
                self.play(FadeIn(items[i], shift=RIGHT * 0.15), run_time=0.6)

    def worked_example(self):
        self.slide("worked-example", "Worked example: a paired t-test", book_section="s-a-worked-example")
        line = NumberLine(x_range=[-0.5, 3.5, 0.5], length=5.6, color=th.INK_3, stroke_width=th.STROKE_AXIS,
                          include_numbers=False)
        nums = VGroup(*[kit.math_label(f"{v:g}", size=th.SIZE_LABEL - 2).next_to(line.n2p(v), DOWN, 0.18)
                        for v in (0, 1, 2, 3)])
        order = np.argsort(D, kind="stable")
        dots = VGroup()
        seen: dict[float, int] = {}
        for v in D:
            k = seen.get(v, 0)
            seen[v] = k + 1
            dots.add(Dot(line.n2p(v) + UP * (0.18 + 0.2 * k), radius=0.08, color=self.colors[1]))
        mean = D.mean()
        mline = Line(line.n2p(mean) + DOWN * 0.1, line.n2p(mean) + UP * 1.0, color=self.color, stroke_width=4)
        mtag = kit.math_label(r"\bar d = 1.60", color=self.color).next_to(mline, UP, buff=0.08)
        zline = DashedLine(line.n2p(0) + DOWN * 0.1, line.n2p(0) + UP * 1.0, color=th.INK_4, stroke_width=2)
        ztag = kit.math_label(r"\mu_D = 0", color=th.INK_4).next_to(zline, UP, buff=0.08)
        cap = kit.prose("Gain in forward reach (cm), after minus before, 10 patients", size=th.SIZE_LABEL,
                        color=th.INK_3, width=None)
        pic = VGroup(line, nums, dots, mline, mtag, zline, ztag)
        cap.next_to(pic, UP, buff=0.35)
        left = VGroup(cap, pic)
        d = kit.Derivation(
            [
                r"\bar d &= 16.0/10 = 1.60",
                r"s_D &= \sqrt{7.64/9} \approx 0.921",
                r"t &= \frac{1.60}{0.921/\sqrt{10}} = \frac{1.60}{0.291} \approx 5.49",
                r"5.49 &> t_{9,0.025} = 2.262, \quad p \approx 0.0004",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.35,
        )
        read = kit.prose(r"Reject $H_0: \mu_D = 0$. Whether 1.6 cm matters clinically is a separate judgement.",
                         size=th.SIZE_SMALL, color=th.INK_2, width=6.2)
        right = VGroup(d, read).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(left, right).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "A clinic tests whether a stretching routine changes flexibility. "
            "Ten patients are measured before and after four weeks, and these are the gains in forward reach. "
            "The mean difference is 1.60 centimetres. "
            "The squared deviations sum to 7.64, so the standard deviation of the differences is about 0.921. "
            "The test statistic is 1.60 over 0.921 over root 10, about 5.49. "
            "For a two-sided test at 5 percent, t with 9 degrees of freedom has cut-off 2.262. "
            "5.49 is far past it, and the p-value is under 0.001, so you reject the null. "
            "Whether a gain of 1.6 centimetres matters clinically is a separate judgement."
        ) as t:
            t.wait_until("Ten patients")
            self.play(FadeIn(cap), Create(line), FadeIn(nums), run_time=0.8)
            self.play(LaggedStart(*[FadeIn(dots[i], scale=0.5) for i in order], lag_ratio=0.15), run_time=1.6)
            t.wait_until("The mean difference")
            self.play(d.show(0), Create(mline), FadeIn(mtag), Create(zline), FadeIn(ztag), run_time=1.0)
            t.wait_until("The squared deviations")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("The test statistic")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("For a two-sided")
            self.play(d.show(3), run_time=1.0)
            t.wait_until("Whether a gain")
            self.play(FadeIn(read), run_time=0.8)
