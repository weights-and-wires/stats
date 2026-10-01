"""Chapter 16, undergraduate tier: pivots, inversion, coverage, and duality.

Teaches from content/chapters/16-confidence-intervals/undergrad.md. Numbers
(checked with scipy):

- z_{0.025} = 1.960, z_{0.05} = 1.645, t_{9, 0.025} = 2.262.
- Coverage picture (kit.rng(1611)): 100 samples of n = 10 from N(40, 3^2),
  each with xbar +- 1.96 x 3/sqrt(10) = xbar +- 1.86; 95 of the 100 cover 40.
- Exact coverage, n = 20, over p = 0.005, 0.010, ..., 0.995: Wald averages
  0.851 and falls to 0.095 at the edges; Wilson averages 0.953 with minimum
  0.905. At p = 0.1: Wald 0.876, Wilson 0.957.
- x = 2 of n = 20: Wald (-0.031, 0.231); Wilson (0.028, 0.301).
- Worked example data 41 38 44 35 39 42 37 40 36 43: xbar = 39.5,
  s = 3.028, SE = 0.957, margin 2.262 x 0.957 = 2.166, interval
  (37.33, 41.67).
- Variance interval on the same data: s^2 = 9.167, chi^2_{9,0.025} = 19.02,
  chi^2_{9,0.975} = 2.700, interval for sigma^2 (4.34, 30.55): 4.83 below
  s^2 and 21.38 above.
- Duality on the same data: mu_0 = 42 gives T = -2.61 (p = 0.028, rejected);
  mu_0 = 40 gives T = -0.52 (p = 0.61, kept); the kept set is
  |T| <= 2.262, which is (37.33, 41.67).
"""

from manim import *
from scipy import stats

import kit
from kit import theme as th

Z = stats.norm.ppf(0.975)
DATA = np.array([41, 38, 44, 35, 39, 42, 37, 40, 36, 43])
XBAR = DATA.mean()
S = DATA.std(ddof=1)
SE = S / np.sqrt(DATA.size)
T9 = stats.t.ppf(0.975, DATA.size - 1)


def interval_bar(ax, lo, hi, y, color, stroke=6, cap=0.12):
    """An interval drawn at height y over an axis, with end caps."""
    a, b = ax.c2p(lo, y), ax.c2p(hi, y)
    return VGroup(Line(a, b, color=color, stroke_width=stroke),
                  Line(a + DOWN * cap, a + UP * cap, color=color, stroke_width=stroke),
                  Line(b + DOWN * cap, b + UP * cap, color=color, stroke_width=stroke))


def polyline(ax, xs, ys, color, stroke=3.0):
    """A line through the points (xs, ys) in axis coordinates, drawn as corners."""
    line = VMobject(color=color, stroke_width=stroke)
    line.set_points_as_corners([ax.c2p(x, y) for x, y in zip(xs, ys)])
    return line


def wald(x, n):
    p = x / n
    h = Z * np.sqrt(p * (1 - p) / n)
    return p - h, p + h


def wilson(x, n):
    p = x / n
    c = (p + Z ** 2 / (2 * n)) / (1 + Z ** 2 / n)
    h = Z / (1 + Z ** 2 / n) * np.sqrt(p * (1 - p) / n + Z ** 2 / (4 * n ** 2))
    return c - h, c + h


def coverage(rule, n, p):
    x = np.arange(n + 1)
    lo, hi = rule(x, n)
    return stats.binom.pmf(x, n, p)[(lo <= p) & (p <= hi)].sum()


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "Confidence intervals, derived. How do you report a guess together with how wrong it might be?"
            )
        )
        self.pivot()
        self.recipe()
        self.coverage()
        self.t_pivot()
        self.one_sided()
        self.wald_interval()
        self.wald_coverage()
        self.wilson_interval()
        self.variance()
        self.duality()
        self.assumptions()
        self.worked_example()
        self.closing_slide(
            [
                r"A pivot's law is free of $\theta$; invert it.",
                r"Coverage is a property of the procedure.",
                r"Wald undercovers near 0 and 1; Wilson repairs it.",
                r"An interval is every $\theta_0$ a test keeps.",
            ],
            narration=(
                "Here is what to keep. A pivot is a function of the data and the parameter whose distribution is "
                "free of the parameter, and inverting it gives an interval. "
                "Coverage is a property of the procedure, true before the data arrive. "
                "The Wald interval for a proportion undercovers near 0 and 1, and Wilson repairs it by inverting the "
                "pivot directly. "
                "And an interval is the set of values that the matching test would not reject. "
                "The next chapter asks what changes when the parameter itself is given a distribution."
            ),
            stepping_up=(
                "The postgraduate lecture turns the duality into a theorem, asks which valid interval is best, and "
                "shows why Wald coverage oscillates with $n$."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def pivot(self):
        self.slide("pivot", "A pivot: a distribution free of the parameter",
                   book_section="s-pivotal-quantities-the-general-recipe")
        defn = kit.callout(
            "definition",
            r"$Q(X_1,\dots,X_n,\theta)$: data and parameter together, with a distribution free of $\theta$.",
            self.tier,
            title="Pivotal quantity",
            width=6.0,
            size=th.SIZE_SMALL,
        )
        ax = kit.axes([-6, 6, 2], [0, 0.82, 0.2], width=6.0, height=3.4, show_y_axis=False,
                      x_numbers=[-6, -4, -2, 0, 2, 4, 6])
        widths = [0.5, 1.0, 2.0]
        cols = [self.colors[1], self.colors[2], self.colors[3]]
        raw = VGroup(*[kit.density(ax, lambda x, s=s: stats.norm.pdf(x, 0, s), color=c, fill_opacity=0.06)
                       for s, c in zip(widths, cols)])
        lab_raw = kit.math_label(r"\bar X - \mu \sim N(0,\ \sigma^2/n)", size=th.SIZE_LABEL, color=th.INK_2)
        lab_std = kit.math_label(r"\frac{\bar X - \mu}{\sigma/\sqrt n} \sim N(0,1)", size=th.SIZE_LABEL,
                                 color=self.color)
        plot = VGroup(ax, raw)
        n1 = kit.prose(r"$\bar X - \mu$ has mean 0, but its spread depends on $\sigma$.", size=th.SIZE_SMALL,
                       color=th.INK_2, width=6.0)
        n2 = kit.prose(r"Divide by $\sigma/\sqrt n$: every curve becomes $N(0,1)$.",
                       size=th.SIZE_SMALL, color=self.color, width=6.0)
        left = VGroup(defn, n1, n2).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        row = VGroup(left, plot).arrange(RIGHT, buff=0.5)
        self.place(row)
        lab_raw.next_to(ax.c2p(1.6, 0.72), RIGHT, buff=0)
        lab_std.next_to(ax.c2p(1.6, 0.66), RIGHT, buff=0)
        std = VGroup(*[kit.density(ax, stats.norm.pdf, color=c, fill_opacity=0.06) for c in cols])
        with self.narrate(
            "The school lecture handed you formulas. This lecture builds them all from one idea. "
            "A pivotal quantity is a function of the data and the parameter whose distribution does not "
            "depend on the parameter. "
            "Take x̄ minus μ for a normal sample. Its mean is zero, but its spread is σ over root n, "
            "so its distribution changes with σ. "
            "Divide by σ over root n, and every one of these curves collapses onto the standard normal. "
            "No unknown is left in the distribution, so you can read probabilities off a table."
        ) as t:
            t.wait_until("A pivotal quantity")
            self.play(FadeIn(defn, shift=UP * 0.1), run_time=0.8)
            t.wait_until("Take x̄")
            self.play(Create(ax), LaggedStart(*[FadeIn(c) for c in raw], lag_ratio=0.3), FadeIn(lab_raw),
                      FadeIn(n1), run_time=1.4)
            t.wait_until("Divide by σ")
            self.play(*[Transform(a, b) for a, b in zip(raw, std)], FadeOut(lab_raw), FadeIn(lab_std),
                      FadeIn(n2), run_time=1.6)

    def recipe(self):
        self.slide("recipe", "Three steps that never change", book_section="s-pivotal-quantities-the-general-recipe")
        d = kit.Derivation(
            [
                r"P\!\left(-z_{\alpha/2} \le \frac{\bar X - \mu}{\sigma/\sqrt n} \le z_{\alpha/2}\right) &= 1 - \alpha",
                r"P\!\left(-z_{\alpha/2}\tfrac{\sigma}{\sqrt n} \le \bar X - \mu \le z_{\alpha/2}\tfrac{\sigma}{\sqrt n}\right) &= 1 - \alpha",
                r"P\!\left(\bar X - z_{\alpha/2}\tfrac{\sigma}{\sqrt n} \le \mu \le \bar X + z_{\alpha/2}\tfrac{\sigma}{\sqrt n}\right) &= 1 - \alpha",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.5,
        )
        tags = VGroup(*[kit.prose(s, size=th.SIZE_LABEL, color=self.color, width=None) for s in
                        [r"1. quantiles $a, b$ of $Q$", r"2. rearrange", r"3. read off $(L, U)$"]])
        note = kit.prose(r"Nothing here is special to the mean: any pivot runs through the same three steps.",
                         size=th.SIZE_SMALL, color=th.INK_3, width=12.0)
        col = VGroup(d, note).arrange(DOWN, buff=0.6, aligned_edge=LEFT)
        room = th.SAFE_WIDTH - tags.width - 0.5
        if d.width > room:
            col.scale(room / d.width)
        self.place(col, "left")
        for tag, line in zip(tags, d.lines):
            tag.move_to([th.SAFE_RIGHT - tag.width / 2, line.get_center()[1], 0])
        with self.narrate(
            "Once you have a pivot, building an interval takes three steps that never change. "
            "First, find quantiles of the pivot's known distribution that hold probability one minus α between "
            "them. For the standard normal, those are minus z and plus z. "
            "Second, substitute the pivot and rearrange the inequality to isolate the parameter. "
            "Third, read off the two endpoints. "
            "The result is exactly the interval the school tier asserted. "
            "Nothing about it was special-cased; it fell out of the recipe."
        ) as t:
            t.wait_until("First, find")
            self.play(d.show(0), FadeIn(tags[0]), run_time=1.2)
            t.wait_until("Second, substitute")
            self.play(d.show(1), FadeIn(tags[1]), run_time=1.2)
            t.wait_until("Third, read")
            self.play(d.show(2), FadeIn(tags[2]), run_time=1.2)
            t.wait_until("Nothing about")
            self.play(FadeIn(note), Circumscribe(d.lines[2], color=self.color, buff=0.1), run_time=1.2)

    def coverage(self):
        self.slide("coverage", "Coverage belongs to the procedure", book_section="s-pivotal-quantities-the-general-recipe")
        mu, sigma, n, reps = 40, 3, 10, 100
        half = Z * sigma / np.sqrt(n)
        means = kit.rng(1611).normal(mu, sigma, size=(reps, n)).mean(axis=1)
        hit = np.abs(means - mu) <= half
        ax = kit.axes([36, 44, 1], [0, reps + 1, 10], width=6.8, height=5.0, show_y_axis=False,
                      x_numbers=[36, 38, 40, 42, 44])
        truth = Line(ax.c2p(mu, 0), ax.c2p(mu, reps + 1), color=th.INK, stroke_width=3)
        truth_tag = kit.math_label(r"\mu = 40", size=th.SIZE_LABEL, color=th.INK).next_to(truth, UP, 0.08)
        segs = VGroup(*[Line(ax.c2p(m - half, i + 1), ax.c2p(m + half, i + 1), color=self.color if h else th.BAD,
                             stroke_width=2.4) for i, (m, h) in enumerate(zip(means, hit))])
        plot = VGroup(ax, truth, truth_tag, segs)
        before = kit.formula(r"P_\theta(L \le \theta \le U) = 1 - \alpha", size=th.SIZE_MATH_SMALL)
        b_note = kit.prose(r"True for every $\theta$, \textbf{before} the data: $L$ and $U$ are random.",
                           size=th.SIZE_SMALL, color=th.INK_2, width=5.5)
        count = kit.prose(rf"{int(hit.sum())} of {reps} intervals cover $\mu$.", size=th.SIZE_BODY,
                          color=self.color, width=5.5)
        after = kit.prose(r"\textbf{After} the data, a realised interval contains $\theta$ or it does not.",
                          size=th.SIZE_SMALL, color=th.INK_2, width=5.5)
        side = VGroup(before, b_note, count, after).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.7)
        self.place(row)
        with self.narrate(
            "The probability statement at the end of the recipe is true before you collect data, when the "
            "endpoints L and U are random. "
            "Here is what it promises. "
            "Draw a hundred samples of ten from a normal population with mean 40 and σ equal to 3, and build "
            "the interval from each. "
            "In this run, 95 of them cover the true mean, and five, in red, miss. "
            "Once you plug in numbers, the randomness is gone, and so is the probability. "
            "The realised interval either contains the parameter or it does not. "
            "Coverage is the name for the frequency property of the procedure, and it is what 95 percent "
            "confidence refers to."
        ) as t:
            self.play(FadeIn(before), FadeIn(b_note), run_time=0.8)
            t.wait_until("Draw a hundred")
            self.play(Create(ax), Create(truth), FadeIn(truth_tag), run_time=0.8)
            self.play(LaggedStart(*[Create(s) for s in segs], lag_ratio=0.06), run_time=t.until("In this run") + 0.2)
            t.wait_until("In this run")
            self.play(FadeIn(count), *[Indicate(s, color=th.BAD, scale_factor=1.0) for s, h in zip(segs, hit) if not h],
                      run_time=1.0)
            t.wait_until("Once you plug")
            self.play(FadeIn(after), run_time=0.8)

    def t_pivot(self):
        self.slide("t-pivot", "σ unknown: an exact t pivot", book_section="s-the-mean-known-and-unknown-variance")
        f = kit.formula(r"T = \frac{\bar X - \mu}{S/\sqrt n}", r"= \frac{Z}{\sqrt{V/(n-1)}}", r"\sim t_{n-1}",
                        size=th.SIZE_MATH_SMALL)
        f[2].set_color(self.color)
        sub = kit.prose(r"$Z \sim N(0,1)$ and $V = (n-1)S^2/\sigma^2 \sim \chi^2_{n-1}$, independent.",
                        size=th.SIZE_SMALL, color=th.INK_3, width=None)
        exact = kit.prose(r"Exact for a normal population at every $n$: not the CLT approximation of Chapter 12.",
                          size=th.SIZE_SMALL, color=th.INK_2, width=5.4)
        res = kit.formula(r"\bar X \pm t_{n-1,\alpha/2}\,\frac{S}{\sqrt n}", size=th.SIZE_MATH_SMALL, color=self.color)
        ax = kit.axes([-4, 4, 1], [0, 0.42, 0.1], width=6.2, height=2.9, show_y_axis=False,
                      x_numbers=[-4, -2, 0, 2, 4])
        normal = kit.density(ax, stats.norm.pdf, color=th.INK_4, fill_opacity=0)
        tcurve = kit.density(ax, lambda x: stats.t.pdf(x, 9), color=self.color, fill_opacity=0.1)
        cuts = VGroup(kit.vline(ax, Z, 0.25, color=th.INK_4), kit.vline(ax, T9, 0.25, color=self.color))
        key = kit.legend([(r"N(0,1):\ 1.96", th.INK_4), (r"t_9:\ 2.262", self.color)])
        key.move_to(ax.c2p(-2.7, 0.33))
        plot = VGroup(ax, normal, tcurve, cuts, key)
        right = VGroup(exact, res).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        lower = VGroup(plot, right).arrange(RIGHT, buff=0.6)
        col = VGroup(VGroup(f, sub).arrange(DOWN, buff=0.25), lower).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "With σ unknown, substitute the sample standard deviation S. "
            "For a normal sample, T has the t-distribution with n minus 1 degrees of freedom. "
            "It is a standard normal over the root of an independent chi-square divided by its degrees of "
            "freedom, which is the definition of t. "
            "This is exact for a normal population at any n. It is not the large-sample approximation of "
            "Chapter 12. "
            "The heavier tails push the cut-off out, to 2.262 for 9 degrees of freedom. "
            "Inverting gives x̄ plus or minus t times S over root n, wider than the z interval."
        ) as t:
            self.play(Write(f[0]), run_time=1.0)
            t.wait_until("For a normal sample")
            self.play(Write(f[2]), run_time=0.8)
            t.wait_until("It is a standard normal")
            self.play(Write(f[1]), FadeIn(sub), run_time=1.2)
            t.wait_until("This is exact")
            self.play(FadeIn(exact), Create(ax), Create(normal.curve), FadeIn(tcurve), run_time=1.2)
            t.wait_until("The heavier tails")
            self.play(Create(cuts), FadeIn(key), run_time=0.9)
            t.wait_until("Inverting gives")
            self.play(Write(res), run_time=1.0)

    def one_sided(self):
        self.slide("one-sided", "A one-sided bound", book_section="s-the-mean-known-and-unknown-variance")
        za = stats.norm.ppf(0.95)

        def panel(two):
            ax = kit.axes([-3.5, 3.5, 1], [0, 0.42, 0.1], width=5.6, height=2.6, show_y_axis=False,
                          x_numbers=[-3, -2, -1, 0, 1, 2, 3])
            dens = kit.density(ax, stats.norm.pdf, color=th.INK_4, fill_opacity=0)
            if two:
                tails = VGroup(kit.tail(ax, dens.curve, -3.5, -Z, color=th.BAD, opacity=0.45),
                               kit.tail(ax, dens.curve, Z, 3.5, color=th.BAD, opacity=0.45))
                cuts = VGroup(kit.vline(ax, -Z, 0.3, color=th.BAD), kit.vline(ax, Z, 0.3, color=th.BAD))
                tags = VGroup(kit.math_label(r"-1.96", size=th.SIZE_LABEL, color=th.BAD).next_to(cuts[0], UP, 0.08),
                              kit.math_label(r"1.96", size=th.SIZE_LABEL, color=th.BAD).next_to(cuts[1], UP, 0.08))
                name = kit.prose(r"Two-sided: $\alpha/2 = 2.5\%$ in each tail", size=th.SIZE_SMALL, color=th.INK_2,
                                 width=None)
            else:
                tails = VGroup(kit.tail(ax, dens.curve, za, 3.5, color=th.BAD, opacity=0.45))
                cuts = VGroup(kit.vline(ax, za, 0.3, color=th.BAD))
                tags = VGroup(kit.math_label(r"z_\alpha = 1.645", size=th.SIZE_LABEL, color=th.BAD
                                             ).next_to(cuts[0], UR, 0.08))
                name = kit.prose(r"One-sided: all of $\alpha = 5\%$ in one tail", size=th.SIZE_SMALL,
                                 color=self.color, width=None)
            name.next_to(ax, UP, buff=0.55).align_to(ax, LEFT)
            return VGroup(name, ax, dens, tails, cuts, tags)

        p2, p1 = panel(True), panel(False)
        panels = VGroup(p2, p1).arrange(RIGHT, buff=0.9, aligned_edge=DOWN)
        bound = kit.formula(r"\mu \le \bar X + z_\alpha\,\frac{\sigma}{\sqrt n}", r"\quad \text{with confidence } 1-\alpha",
                            size=th.SIZE_MATH_SMALL)
        bound[0].set_color(self.color)
        q = kit.prose(r"``How large could $\mu$ plausibly be?'' rather than ``where does $\mu$ lie?''",
                      size=th.SIZE_SMALL, color=th.INK_3, width=None)
        col = VGroup(q, panels, bound).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.narrate(
            "Sometimes the question is one-sided: how large could μ plausibly be, rather than where does it lie? "
            "A two-sided interval splits α between two tails, 2.5 percent in each. "
            "A one-sided bound puts all of α in one place, the upper tail, so its cut-off is z alpha, 1.645, "
            "instead of 1.96. "
            "Inverting gives the bound: μ is at most x̄ plus z alpha times σ over root n, with confidence one "
            "minus α."
        ) as t:
            self.play(FadeIn(q), run_time=0.7)
            t.wait_until("A two-sided")
            self.play(FadeIn(p2), run_time=1.0)
            t.wait_until("A one-sided bound")
            self.play(FadeIn(p1), run_time=1.0)
            t.wait_until("Inverting gives")
            self.play(Write(bound), run_time=1.2)

    def wald_interval(self):
        self.slide("wald", "The Wald interval: approximate twice over", book_section="s-a-proportion-and-where-it-breaks")
        f = kit.formula(r"\hat p", r"\pm z_{\alpha/2}", r"\sqrt{\frac{\hat p(1-\hat p)}{n}}")
        b1 = Brace(f, UP, color=th.INK_4)
        l1 = kit.prose(r"1. CLT: $\hat p \approx N\!\left(p,\ p(1-p)/n\right)$", size=th.SIZE_SMALL, color=th.INK_2,
                       width=None).next_to(b1, UP, buff=0.12)
        b2 = Brace(f[2], DOWN, color=self.color)
        l2 = kit.prose(r"2. $\hat p$ plugged in for the unknown $p$ (Slutsky)", size=th.SIZE_SMALL, color=self.color,
                       width=None).next_to(b2, DOWN, buff=0.12)
        eq = VGroup(l1, b1, f, b2, l2)
        warn = kit.callout("warning", r"Both approximations degrade when $n$ is small or $p$ is near either end of $[0, 1]$. "
                           r"Rule of thumb: $n\hat p$ and $n(1-\hat p)$ comfortably above about 10.", self.tier,
                           width=11.5, size=th.SIZE_SMALL)
        col = VGroup(eq, warn).arrange(DOWN, buff=0.7)
        self.place(col)
        with self.narrate(
            "For a proportion, the CLT says p hat is roughly normal, centred on p, with variance p times 1 minus p "
            "over n. "
            "Standardise, then replace the unknown p in the standard error by p hat, which Slutsky's theorem "
            "justifies for large n. "
            "That gives the Wald interval, the formula the school tier used. "
            "It is an approximation twice over: the normal approximation to the binomial, and the plug-in "
            "inside the standard error. "
            "Both degrade when n is small or p is near 0 or 1."
        ) as t:
            t.wait_until("Standardise")
            self.play(Write(f), run_time=1.2)
            t.wait_until("It is an approximation")
            self.play(GrowFromCenter(b1), FadeIn(l1), run_time=0.8)
            self.play(GrowFromCenter(b2), FadeIn(l2), run_time=0.8)
            t.wait_until("Both degrade")
            self.play(FadeIn(warn, shift=UP * 0.1), run_time=0.8)

    def wald_coverage(self):
        self.slide("wald-coverage", "Where the Wald interval breaks", book_section="s-a-proportion-and-where-it-breaks")
        n = 20
        ps = np.arange(0.005, 0.9951, 0.005)
        cw = np.array([coverage(wald, n, p) for p in ps])
        ci = np.array([coverage(wilson, n, p) for p in ps])
        ax = kit.axes([0, 1, 0.1], [0, 1.0, 0.25], width=8.2, height=4.0, x_numbers=[0, 0.2, 0.4, 0.6, 0.8, 1.0],
                      y_numbers=[0, 0.5, 1.0], decimals=1, x_label="p")
        w_line = polyline(ax, ps, cw, th.BAD, stroke=2.6)
        i_line = polyline(ax, ps, ci, self.color, stroke=2.6)
        nominal = DashedLine(ax.c2p(0, 0.95), ax.c2p(1, 0.95), color=th.INK, stroke_width=2)
        nom_tag = kit.math_label("0.95", size=th.SIZE_LABEL, color=th.INK).next_to(ax.c2p(1, 0.95), RIGHT, buff=0.1)
        key = kit.legend([(r"\text{Wald}", th.BAD), (r"\text{Wilson}", self.color)])
        ylab = kit.label("exact coverage, n = 20", size=th.SIZE_LABEL, color=th.INK_3)
        ylab.next_to(ax, UP, buff=0.15).align_to(ax, LEFT)
        plot = VGroup(ax, nominal, nom_tag, ylab, w_line, i_line)
        note = kit.prose(r"At $p = 0.1$: Wald covers $0.876$, Wilson $0.957$. At the edges Wald falls to about $0.10$.",
                         size=th.SIZE_SMALL, color=th.INK_2, width=3.2)
        side = VGroup(key, note).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.45)
        self.place(row)
        with self.narrate(
            "Coverage can be computed exactly, by adding binomial probabilities over the counts whose interval "
            "contains p. "
            "Here it is for samples of 20, at every p from 0 to 1. "
            "The Wald interval, in red, rarely reaches its nominal 95 percent. "
            "It dips sharply near 0 and 1, and it is jagged everywhere, because the count is a whole number. "
            "At p equal to 0.1 it covers only about 88 percent. "
            "The Wilson interval stays close to 95 percent across almost the whole range."
        ) as t:
            self.play(Create(ax), FadeIn(ylab), Create(nominal), FadeIn(nom_tag), run_time=1.0)
            t.wait_until("The Wald interval")
            self.play(Create(w_line), run_time=2.0)
            t.wait_until("At p equal")
            self.play(FadeIn(note), run_time=0.7)
            t.wait_until("The Wilson interval")
            self.play(Create(i_line), FadeIn(key), run_time=2.0)

    def wilson_interval(self):
        self.slide("wilson", "Wilson: invert the pivot directly", book_section="s-a-proportion-and-where-it-breaks")
        piv = kit.formula(r"\frac{(\hat p - p)^2}{p(1-p)/n} \le z_{\alpha/2}^2", size=th.SIZE_MATH_SMALL)
        piv_note = kit.prose(r"Keep $p(1-p)$ unknown and solve for $p$: a quadratic.", size=th.SIZE_SMALL,
                             color=th.INK_3, width=None)
        f = kit.formula(
            r"\tilde p = \frac{\hat p + \dfrac{z_{\alpha/2}^2}{2n}}{1 + \dfrac{z_{\alpha/2}^2}{n}} \;\pm\; "
            r"\frac{z_{\alpha/2}}{1 + \dfrac{z_{\alpha/2}^2}{n}}\sqrt{\frac{\hat p(1-\hat p)}{n} + \frac{z_{\alpha/2}^2}{4n^2}}",
            size=th.SIZE_MATH_SMALL - 4,
        )
        top = VGroup(VGroup(piv, piv_note).arrange(RIGHT, buff=0.5), f).arrange(DOWN, buff=0.45)
        line = kit.axes([-0.1, 0.4, 0.05], [0, 1, 1], width=9.5, height=0.6, show_y_axis=False,
                        x_numbers=[-0.1, 0, 0.1, 0.2, 0.3, 0.4], decimals=1)
        wl, wh = wald(2, 20)
        sl, sh = wilson(2, 20)
        zero = DashedLine(line.c2p(0, 0), line.c2p(0, 2.6), color=th.INK_4, stroke_width=2)
        w_bar = interval_bar(line, wl, wh, 0.6, th.BAD)
        s_bar = interval_bar(line, sl, sh, 1.9, self.color)
        phat = VGroup(Dot(line.c2p(0.1, 0.6), radius=0.08, color=th.BAD), Dot(line.c2p(0.1, 1.9), radius=0.08,
                                                                               color=self.color))
        w_tag = kit.prose(rf"Wald $({wl:.3f},\ {wh:.3f})$", size=th.SIZE_LABEL, color=th.BAD, width=None)
        s_tag = kit.prose(rf"Wilson $({sl:.3f},\ {sh:.3f})$", size=th.SIZE_LABEL, color=self.color, width=None)
        plot = VGroup(line, zero, w_bar, s_bar, phat)
        cap = kit.prose(r"$x = 2$ of $n = 20$, so $\hat p = 0.1$.", size=th.SIZE_SMALL, color=th.INK_2, width=None)
        col = VGroup(top, cap, plot).arrange(DOWN, buff=0.45)
        self.place(col)
        w_tag.next_to(w_bar, RIGHT, buff=0.3)
        s_tag.next_to(s_bar, RIGHT, buff=0.3)
        with self.narrate(
            "The Wilson interval repairs this by inverting the pivot directly. "
            "Square the standardised proportion, and keep the unknown p in its standard error. "
            "The inequality is quadratic in p, and solving it gives this interval. "
            "Its centre is not p hat, but a value pulled slightly towards a half. "
            "Take 2 successes in 20. "
            "The Wald interval runs below zero, which no proportion can do. "
            "The Wilson interval stays inside the possible range, and is shifted towards the middle."
        ) as t:
            t.wait_until("Square the")
            self.play(Write(piv), FadeIn(piv_note), run_time=1.2)
            t.wait_until("The inequality is")
            self.play(Write(f), run_time=1.6)
            t.wait_until("Take 2 successes")
            self.play(FadeIn(cap), Create(line), Create(zero), run_time=0.8)
            t.wait_until("The Wald interval runs")
            self.play(FadeIn(phat[0]), GrowFromCenter(w_bar), FadeIn(w_tag), run_time=1.0)
            t.wait_until("The Wilson interval stays")
            self.play(FadeIn(phat[1]), GrowFromCenter(s_bar), FadeIn(s_tag), run_time=1.0)

    def variance(self):
        self.slide("variance", "The variance: an asymmetric interval", book_section="s-the-variance-an-asymmetric-interval")
        df = DATA.size - 1
        lo_q, hi_q = stats.chi2.ppf(0.025, df), stats.chi2.ppf(0.975, df)
        ax = kit.axes([0, 26, 2], [0, 0.11, 0.02], width=6.0, height=2.8, show_y_axis=False,
                      x_numbers=[0, 5, 10, 15, 20, 25])
        dens = kit.density(ax, lambda v: stats.chi2.pdf(v, df), x_range=[0.01, 26], color=self.color, fill_opacity=0.1)
        tails = VGroup(kit.tail(ax, dens.curve, 0.01, lo_q, color=th.BAD, opacity=0.45),
                       kit.tail(ax, dens.curve, hi_q, 26, color=th.BAD, opacity=0.45))
        cuts = VGroup(kit.vline(ax, lo_q, 0.06, color=th.BAD), kit.vline(ax, hi_q, 0.06, color=th.BAD))
        ctags = VGroup(kit.math_label(r"2.70", size=th.SIZE_LABEL, color=th.BAD).next_to(cuts[0], UL, 0.08),
                       kit.math_label(r"19.02", size=th.SIZE_LABEL, color=th.BAD).next_to(cuts[1], UP, 0.08))
        name = kit.math_label(r"\frac{(n-1)S^2}{\sigma^2} \sim \chi^2_9", size=th.SIZE_LABEL, color=self.color)
        name.next_to(ax.c2p(13, 0.1), RIGHT, buff=0)
        plot = VGroup(ax, dens, tails, cuts, ctags, name)
        f = kit.formula(r"\left(\frac{(n-1)S^2}{\chi^2_{n-1,\alpha/2}},\ \frac{(n-1)S^2}{\chi^2_{n-1,1-\alpha/2}}\right)",
                        size=th.SIZE_MATH_SMALL)
        flip = kit.prose(r"Inverting flips the cut-offs: the \textit{upper} quantile gives the \textit{lower} end.",
                         size=th.SIZE_SMALL, color=th.INK_3, width=5.8)
        right = VGroup(f, flip).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        top = VGroup(plot, right).arrange(RIGHT, buff=0.5)
        s2 = S ** 2
        vl, vh = df * s2 / hi_q, df * s2 / lo_q
        line = kit.axes([0, 32, 2], [0, 1, 1], width=11.0, height=0.6, show_y_axis=False,
                        x_numbers=[0, 5, 10, 15, 20, 25, 30])
        bar = interval_bar(line, vl, vh, 0.5, self.color)
        pt = Dot(line.c2p(s2, 0.5), radius=0.09, color=th.INK)
        cap = kit.prose(rf"Courier data: $s^2 = {s2:.2f}$; interval for $\sigma^2$: $({vl:.2f},\ {vh:.2f})$.",
                        size=th.SIZE_SMALL, color=th.INK_2, width=None)
        bottom = VGroup(cap, VGroup(line, bar, pt)).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        col = VGroup(top, bottom).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.narrate(
            "For a variance, the pivot is n minus 1 times S² over σ², chi-square with n minus 1 degrees of freedom. "
            "The chi-square is skewed and lives on the positive numbers, so its two 2.5 percent cut-offs are not "
            "mirror images. "
            "With 9 degrees of freedom they are 2.70 and 19.02. "
            "Inverting for σ² flips which cut-off lands where: the upper quantile gives the lower end. "
            "On the courier data from the worked example, s² is about 9.17, and the interval for σ² runs from "
            "about 4.3 to 30.6. "
            "The endpoints sit at unequal distances from s². "
            "That is not an error. It is the exact shape, inherited from the chi-square."
        ) as t:
            self.play(Create(ax), FadeIn(dens), FadeIn(name), run_time=1.0)
            t.wait_until("With 9 degrees")
            self.play(FadeIn(tails), Create(cuts), FadeIn(ctags), run_time=1.0)
            t.wait_until("Inverting for σ²")
            self.play(Write(f), FadeIn(flip), run_time=1.2)
            t.wait_until("On the courier")
            self.play(FadeIn(cap), Create(line), FadeIn(pt), run_time=0.8)
            self.play(GrowFromPoint(bar, pt.get_center()), run_time=1.0)

    def duality(self):
        self.slide("duality", "An interval is every value a test would keep",
                   book_section="s-confidence-sets-and-tests-are-the-same-statement-inverted")
        ax = kit.axes([35, 44, 1], [0, 5, 1], width=8.4, height=3.8, x_numbers=[35, 36, 37, 38, 39, 40, 41, 42, 43, 44],
                      y_numbers=[0, 1, 2, 3, 4, 5], x_label=r"\mu_0", y_label=r"|T(\mu_0)|")
        mus = np.linspace(35, 44, 181)
        tvals = np.abs((XBAR - mus) / SE)
        curve = polyline(ax, mus, np.minimum(tvals, 5), th.INK_2, stroke=3)
        thresh = DashedLine(ax.c2p(35, T9), ax.c2p(44, T9), color=th.BAD, stroke_width=2.5)
        th_tag = kit.math_label(r"t_{9,0.025} = 2.262", size=th.SIZE_LABEL, color=th.BAD)
        th_tag.next_to(ax.c2p(44, T9), DOWN, buff=0.12).align_to(ax.c2p(44, 0), RIGHT)
        lo, hi = XBAR - T9 * SE, XBAR + T9 * SE
        kept = Line(ax.c2p(lo, 0), ax.c2p(hi, 0), color=self.color, stroke_width=10)
        kept_tag = kit.prose(rf"kept: $({lo:.2f},\ {hi:.2f})$", size=th.SIZE_LABEL, color=self.color, width=None)
        kept_tag.next_to(ax.c2p(XBAR, 0.3), UP, buff=0.1)
        drops = VGroup(*[DashedLine(ax.c2p(x, 0), ax.c2p(x, T9), color=self.color, stroke_width=2) for x in (lo, hi)])
        probe = ValueTracker(35.5)

        def probe_mob():
            m0 = probe.get_value()
            tv = min(abs((XBAR - m0) / SE), 5)
            ok = tv <= T9
            c = self.color if ok else th.BAD
            return VGroup(Line(ax.c2p(m0, 0), ax.c2p(m0, tv), color=c, stroke_width=3),
                          Dot(ax.c2p(m0, tv), radius=0.08, color=c))

        live = always_redraw(probe_mob)
        side = kit.bullets(
            [
                r"$\mu_0 = 42$: $|T| = 2.61$, rejected at 5\%.",
                r"$\mu_0 = 40$: $|T| = 0.52$, kept.",
                r"The kept $\mu_0$ are exactly the 95\% interval.",
            ],
            size=th.SIZE_SMALL,
            width=4.0,
        )
        row = VGroup(VGroup(ax, curve, thresh, th_tag), side).arrange(RIGHT, buff=0.5)
        self.place(row)
        kept.put_start_and_end_on(ax.c2p(lo, 0), ax.c2p(hi, 0))
        kept_tag.next_to(kept, DOWN, buff=0.6)
        for dl, x in zip(drops, (lo, hi)):
            dl.put_start_and_end_on(ax.c2p(x, 0), ax.c2p(x, T9))
        with self.narrate(
            "Every interval answers a question a test also answers. "
            "Take the courier data, and for each candidate value μ nought compute the t statistic. "
            "Its size is this V-shaped curve. "
            "The two-sided test at 5 percent rejects when the size exceeds 2.262. "
            "Sweep μ nought along the axis. "
            "At 42, the statistic is 2.61, and the test rejects. "
            "At 40, it is 0.52, and the test keeps it. "
            "The values the test keeps are exactly the 95 percent confidence interval. "
            "An interval is a compact report of every value that today's data would not let you reject."
        ) as t:
            self.play(Create(ax), run_time=0.8)
            t.wait_until("Its size")
            self.play(Create(curve), run_time=1.2)
            t.wait_until("The two-sided test")
            self.play(Create(thresh), FadeIn(th_tag), run_time=0.8)
            t.wait_until("Sweep μ nought")
            self.add(live)
            self.play(probe.animate.set_value(42), run_time=t.until("At 42") + 0.3, rate_func=linear)
            self.play(FadeIn(side[0]), run_time=0.5)
            t.wait_until("At 40")
            self.play(probe.animate.set_value(40), FadeIn(side[1]), run_time=1.0)
            t.wait_until("The values the test")
            self.play(Create(kept), Create(drops), FadeIn(kept_tag), FadeIn(side[2]), run_time=1.2)

    def assumptions(self):
        self.slide("assumptions", "Assumptions, and when they fail", book_section="s-assumptions-and-when-they-fail")
        items = kit.bullets(
            [
                r"\textbf{Normal population.} The $t$ and chi-square pivots are exact only then. The CLT rescues the "
                r"mean for large $n$, but not the variance: $S^2$'s spread depends on the kurtosis.",
                r"\textbf{Independent observations.} Positive dependence inflates $\operatorname{Var}(\bar X)$ above "
                r"$\sigma^2/n$, so the interval is too narrow and undercovers.",
                r"\textbf{Large enough $n$ for Wald.} Want $n\hat p$ and $n(1-\hat p)$ above about 10; otherwise use "
                r"Wilson.",
                r"\textbf{Random sampling.} No width corrects a biased sampling scheme.",
            ],
            size=th.SIZE_SMALL,
            width=12.4,
            buff=0.32,
        )
        self.place(items, "top-left")
        with self.narrate(
            "Four assumptions carry these intervals. "
            "First, a normal population. The t and chi-square pivots are exact only then. "
            "The CLT rescues the mean's interval for large n, but not the variance's, because the spread of S² "
            "depends on the population's kurtosis, at every sample size. "
            "Second, independence. Clustered or repeated measurements inflate the variance of x̄, and an interval "
            "that ignores it is too narrow. "
            "Third, a large enough sample for the Wald interval; otherwise use Wilson. "
            "And fourth, random sampling. Coverage is a promise about genuine random samples, and no interval "
            "width repairs a biased one."
        ) as t:
            for i, cue in enumerate(["First, a normal", "Second, independence", "Third, a large", "And fourth"]):
                t.wait_until(cue)
                self.play(FadeIn(items[i], shift=RIGHT * 0.15), run_time=0.6)

    def worked_example(self):
        self.slide("worked-example", "Worked example: ten trial runs", book_section="s-a-worked-example")
        line = kit.axes([34, 46, 1], [0, 1, 1], width=6.4, height=0.6, show_y_axis=False,
                        x_numbers=[34, 36, 38, 40, 42, 44, 46])
        dots = VGroup(*[Dot(line.c2p(v, 0.45), radius=0.09, color=self.colors[1]) for v in DATA])
        lo, hi = XBAR - T9 * SE, XBAR + T9 * SE
        bar = interval_bar(line, lo, hi, 1.6, self.color)
        mean_dot = Dot(line.c2p(XBAR, 1.6), radius=0.1, color=self.color)
        data_tag = kit.prose(r"41, 38, 44, 35, 39, 42, 37, 40, 36, 43 minutes", size=th.SIZE_LABEL, color=th.INK_3,
                             width=None)
        plot = VGroup(line, dots, bar, mean_dot)
        steps = kit.Derivation(
            [
                r"\bar x &= 39.5, \quad s \approx 3.03",
                r"\text{SE} &= s/\sqrt{10} \approx 0.96",
                r"t_{9,0.025} &= 2.262",
                r"39.5 \pm 2.262 \times 0.96 &\approx 39.5 \pm 2.17",
                r"\text{interval} &\approx (37.3,\ 41.7)",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        left = VGroup(data_tag, plot).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(left, steps).arrange(RIGHT, buff=0.8)
        read = kit.prose(r"Wide for ten runs, for a quantifiable reason: the heavier tails of $t_9$ cover the "
                         r"extra uncertainty from estimating $\sigma$.", size=th.SIZE_SMALL, color=th.INK_3, width=12.4)
        col = VGroup(row, read).arrange(DOWN, buff=0.6, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "A courier company trials a new route and times 10 deliveries. "
            "The sample mean is 39.5 minutes, and the sample standard deviation is about 3.03. "
            "So the standard error is about 0.96 minutes. "
            "With 9 degrees of freedom, the t cut-off is 2.262. "
            "The 95 percent interval is 39.5, plus or minus about 2.17. "
            "It runs from about 37.3 to 41.7 minutes. "
            "That is wide for ten trial runs, and it is wide for a quantifiable reason: the t-distribution's "
            "heavier tails are covering the extra uncertainty in estimating σ from so few observations."
        ) as t:
            self.play(Create(line), FadeIn(data_tag), run_time=0.8)
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in dots], lag_ratio=0.15), run_time=1.4)
            t.wait_until("The sample mean")
            self.play(steps.show(0), FadeIn(mean_dot, scale=0.5), run_time=0.9)
            t.wait_until("So the standard")
            self.play(steps.show(1), run_time=0.8)
            t.wait_until("With 9 degrees")
            self.play(steps.show(2), run_time=0.8)
            t.wait_until("The 95 percent")
            self.play(steps.show(3), run_time=0.8)
            t.wait_until("It runs from")
            self.play(steps.show(4), GrowFromCenter(bar), run_time=1.0)
            t.wait_until("That is wide")
            self.play(FadeIn(read), run_time=0.8)
