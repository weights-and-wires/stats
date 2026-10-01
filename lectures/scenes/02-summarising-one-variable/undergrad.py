"""Chapter 2, undergraduate tier: sample moments as estimators, n − 1, robustness.

Teaches from content/chapters/02-summarising-one-variable/undergrad.md, with
the reading-challenge data 8, 10, 10, 10, 12, 13, 14, 15, 16, 17, 18, 97.

Numbers (checked with numpy/scipy): sum of squared deviations 6576;
school's descriptive variance 6576/12 = 548; S^2 = 6576/11 = 597.818,
S = 24.450; factor 12/11 = 1.091 (9% rise). Outlier z-score
(97 − 20)/24.45 = 3.149; Chebyshev bound 1/3.149^2 = 0.101 (about 10%).
Sample skewness 2.927; excess kurtosis 6.771 (both large and positive).
Breakdown picture: replace one point by M = 200 and the mean becomes
(240 − 97 + 200)/12 = 28.58. Median breakdown slide: keep the seven
smallest values, replace 15, 16, 17, 18, and 97 by five extremes near
90–98; n stays 12 and the median of the corrupted sample is still 13.5.
"""

from manim import *
from scipy import stats

import kit
from kit import theme as th

DATA = np.array([8, 10, 10, 10, 12, 13, 14, 15, 16, 17, 18, 97], dtype=float)
SS = float(((DATA - 20) ** 2).sum())  # 6576
S2 = SS / 11
S = float(np.sqrt(S2))
Z_OUT = (97 - 20) / S
CHEBY = 1 / Z_OUT**2
SKEW = float(stats.skew(DATA))
KURT = float(stats.kurtosis(DATA))


def dot_plot(ax, values, color, radius=0.05, gap=0.02, base=0.0):
    group = VGroup()
    seen: dict[float, int] = {}
    for v in values:
        c = seen.get(v, 0)
        seen[v] = c + 1
        p = ax.c2p(v, base) + UP * (radius + 0.04 + c * (2 * radius + gap))
        group.add(Dot(p, radius=radius, color=color, stroke_width=0))
    return group


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "Summarising one variable, as estimation. Which few numbers can stand in for a thousand?"
            )
        )
        self.moments_as_estimators()
        self.why_n_minus_one()
        self.degrees_of_freedom()
        self.edf()
        self.z_and_chebyshev()
        self.breakdown_mean()
        self.breakdown_median()
        self.skew_kurtosis()
        self.assumptions()
        self.worked_example()
        self.closing_slide(
            [
                r"Sample moments estimate population moments by the plug-in idea.",
                r"$S^2$ divides by $n-1$ so $\mathbb{E}[S^2]=\sigma^2$; that lost one is a degree of freedom.",
                r"Breakdown point: mean $0$, median $1/2$.",
                r"Chebyshev needs only finite variance; kurtosis needs far more data.",
            ],
            narration=(
                "Here is what to keep. Sample moments estimate population moments by replacing an average over "
                "F with an average over the sample. "
                "The sample variance divides by n minus 1 so that it is unbiased for σ², and that lost one is "
                "a degree of freedom. "
                "The mean has breakdown point zero; the median has breakdown point one half. "
                "Chebyshev needs only a finite variance, while kurtosis is a fragile fourth moment. "
                "Next: how two quantities move together."
            ),
            stepping_up=(
                r"The postgraduate lecture makes every summary a functional $T(\mathbb{P}_n)$ and measures "
                r"sensitivity by the influence function."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def moments_as_estimators(self):
        self.slide("moments-as-estimators", "Sample moments estimate population moments",
                   book_section="s-sample-moments-as-estimators")
        pop = kit.callout(
            "definition",
            r"Population moments: $\mu = \mathbb{E}[X]$, $\sigma^2 = \mathbb{E}[(X-\mu)^2]$, "
            r"$\mu_k = \mathbb{E}[(X-\mu)^k]$. Fixed, unknown.",
            self.tier, title="On $F$", width=6.0, size=th.SIZE_SMALL,
        )
        samp = kit.callout(
            "definition",
            r"Sample moments: $\bar X$ for $\mu$, and "
            r"$m_k = n^{-1}\sum_i (X_i - \bar X)^k$ for $\mu_k$.",
            self.tier, title="From the sample", width=6.0, size=th.SIZE_SMALL,
        )
        idea = kit.prose(
            r"Wherever a population quantity averages over $F$, average over the sample instead. "
            r"$m_2$ is a first attempt at $\sigma^2$.",
            size=th.SIZE_SMALL, color=self.color, width=12.0,
        )
        ax = kit.axes([0, 100, 20], [0, 1, 0.5], width=11.5, height=1.0, show_y_axis=False,
                      x_numbers=list(range(0, 101, 20)))
        col = VGroup(VGroup(pop, samp).arrange(RIGHT, buff=0.5), idea, ax).arrange(
            DOWN, buff=0.55, aligned_edge=LEFT)
        self.place(col)
        dots = dot_plot(ax, DATA, self.color, radius=0.055)
        dots[-1].set_color(self.colors[1])
        mu_tag = kit.math_label(r"\mu\ ?", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax, UP, buff=0.15).align_to(
            ax, LEFT)
        xbar_tag = kit.math_label(r"\bar x = 20", size=th.SIZE_LABEL, color=self.color).next_to(
            ax, UP, buff=0.15).align_to(ax, RIGHT)
        with self.narrate(
            "The school lecture treated twelve numbers as a fixed list. "
            "Once the list is a sample, every summary is itself random. "
            "The population has moments: the mean μ, the variance σ², and higher central moments μ k. "
            "They are fixed numbers attached to F, and you do not know them. "
            "The sample moments are the matching quantities from data: x̄ for μ, and m k, one over n times "
            "the sum of deviations from x̄ raised to the k. "
            "The idea is the same every time: wherever a population quantity averages over F, average over "
            "your sample instead. "
            "That is how x̄ estimates μ, and how m 2 first attempts to estimate σ²."
        ) as t:
            t.wait_until("The population has")
            self.play(FadeIn(pop, shift=UP * 0.1), run_time=0.8)
            t.wait_until("The sample moments")
            self.play(FadeIn(samp, shift=UP * 0.1), Create(ax), FadeIn(dots), FadeIn(mu_tag), FadeIn(xbar_tag),
                      run_time=1.2)
            t.wait_until("The idea is")
            self.play(FadeIn(idea), run_time=0.8)

    def why_n_minus_one(self):
        self.slide("why-n-minus-one", "Why the sample variance divides by n − 1",
                   book_section="s-why-the-sample-variance-divides-by-n-1")
        d = kit.Derivation(
            [
                r"\sum_i (X_i - \bar X)^2 &= \sum_i (X_i - \mu)^2 - n(\bar X - \mu)^2",
                r"\mathbb{E}\!\left[\sum_i (X_i - \bar X)^2\right] &= n\sigma^2 - n\cdot\frac{\sigma^2}{n}",
                r"&= (n-1)\sigma^2",
                r"S^2 &= \frac{1}{n-1}\sum_i (X_i - \bar X)^2, \qquad \mathbb{E}[S^2]=\sigma^2",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.38,
        )
        note = kit.prose(
            r"Dividing by $n$ underestimates $\sigma^2$. The correction cancels the lost $\sigma^2$.",
            size=th.SIZE_SMALL, color=th.INK_3, width=12.0,
        )
        col = VGroup(d, note).arrange(DOWN, buff=0.55, aligned_edge=LEFT)
        self.place(col, "top")
        with self.narrate(
            "As a description of twelve fixed numbers, dividing the sum of squares by n is fine. "
            "As an estimator of the population variance, that same formula is biased downward. "
            "Expand the deviations from x̄ as deviations from μ, and simplify. "
            "You get the sum of squared deviations from μ, minus n times the squared error of x̄. "
            "Take expectations: the first piece is n σ², and the second is exactly σ², because the variance "
            "of x̄ is σ² over n. "
            "So the expected sum of squares is n minus 1 times σ². "
            "Dividing by n minus 1 cancels that factor, and S² is unbiased for σ²."
        ) as t:
            t.wait_until("Expand the deviations")
            self.play(d.show(0), run_time=1.2)
            t.wait_until("Take expectations")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("So the expected")
            self.play(d.show(2), run_time=0.9)
            t.wait_until("Dividing by n minus 1")
            self.play(d.show(3), FadeIn(note), run_time=1.2)

    def degrees_of_freedom(self):
        self.slide("degrees-of-freedom", "The lost one is a degree of freedom",
                   book_section="s-why-the-sample-variance-divides-by-n-1")
        constraint = kit.formula(r"\sum_{i=1}^{n}(X_i - \bar X) = 0")
        words = kit.prose(
            r"Once you know $\bar X$ and any $n-1$ deviations, the last one is determined. "
            r"Only $n-1$ pieces carry independent information about spread.",
            size=th.SIZE_SMALL, color=th.INK_2, width=11.5,
        )
        # Five deviations that must sum to zero.
        vals = [-2.0, -1.0, 0.5, 1.5, 1.0]
        ax = kit.axes([0, 6, 1], [-3, 3, 1], width=8.0, height=2.8, show_y_axis=False)
        zero = Line(ax.c2p(0, 0), ax.c2p(6, 0), color=th.INK_3, stroke_width=th.STROKE_AXIS)
        ax.x_axis.set_opacity(0)
        bars = VGroup()
        for i, v in enumerate(vals):
            p0, p1 = ax.c2p(i + 0.6, 0), ax.c2p(i + 1.2, v)
            c = self.color if v >= 0 else self.colors[1]
            r = Rectangle(width=p1[0] - p0[0], height=abs(p1[1] - p0[1]), fill_color=c, fill_opacity=0.5,
                          stroke_color=c, stroke_width=1.5)
            r.move_to([(p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, 0])
            bars.add(r)
        labels = VGroup(*[
            kit.math_label(rf"d_{i+1}", size=th.SIZE_LABEL, color=th.INK_3).next_to(bars[i], DOWN if vals[i] >= 0
                                                                                    else UP, buff=0.12)
            for i in range(5)
        ])
        brace = Brace(bars[4], RIGHT, color=th.BAD)
        brace_tag = kit.prose(r"fixed by the other four", size=th.SIZE_LABEL, color=th.BAD, width=None)
        brace_tag.next_to(brace, RIGHT, buff=0.15)
        plot = VGroup(ax, zero, bars, labels)
        col = VGroup(constraint, words, plot).arrange(DOWN, buff=0.45)
        self.place(col)
        brace.move_to(bars[4].get_right() + RIGHT * 0.15)
        brace_tag.next_to(brace, RIGHT, buff=0.15)
        with self.narrate(
            "That correction has a name: degrees of freedom. "
            "The n deviations from x̄ always sum to zero, by the definition of the sample mean. "
            "Knowing any n minus 1 of them, and x̄, determines the last one. "
            "Here four free bars force the fifth. "
            "So only n minus 1 of the n terms carry independent information about spread. "
            "Dividing by that count, rather than by the raw number of observations, is what makes S² unbiased."
        ) as t:
            t.wait_until("The n deviations")
            self.play(Write(constraint), run_time=1.0)
            self.play(FadeIn(words), run_time=0.7)
            t.wait_until("Knowing any")
            self.play(Create(ax), Create(zero), run_time=0.6)
            self.play(LaggedStart(*[GrowFromEdge(b, UP if v < 0 else DOWN) for b, v in zip(bars, vals)],
                                  lag_ratio=0.12), FadeIn(labels), run_time=1.6)
            t.wait_until("Here four free")
            self.play(GrowFromCenter(brace), FadeIn(brace_tag), Indicate(bars[4], color=th.BAD), run_time=1.2)

    def edf(self):
        self.slide("edf", "The empirical distribution function",
                   book_section="s-the-empirical-distribution-function-and-sample-quantiles")
        f = kit.formula(r"\hat F_n(x) = \frac{1}{n}\sum_{i=1}^{n}\mathbf{1}\{X_i \le x\}")
        note = kit.prose(
            r"A step function jumping by $1/n$ at each observation. For fixed $x$, an average of "
            r"Bernoulli indicators with mean $F(x)$.",
            size=th.SIZE_SMALL, color=th.INK_3, width=12.0,
        )
        # Zoom on the mass of the data; stop the path cleanly before the off-frame 97.
        ax = kit.axes([0, 24, 4], [0, 1.05, 0.25], width=10.5, height=2.6, show_y_axis=False,
                      x_numbers=[0, 4, 8, 12, 16, 20, 24])
        for yv in (0, 0.25, 0.5, 0.75, 1.0):
            ax.add(kit.math_label(f"{yv:g}", size=th.SIZE_LABEL - 2).next_to(ax.c2p(0, yv), LEFT, buff=0.14))
        sorted_x = np.sort(DATA)
        pts = [ax.c2p(0, 0)]
        last_y = 0.0
        for i, xv in enumerate(sorted_x):
            if float(xv) > 20:
                break
            y0, y1 = i / 12, (i + 1) / 12
            pts.append(ax.c2p(float(xv), y0))
            pts.append(ax.c2p(float(xv), y1))
            last_y = y1
        # Horizontal continuation to ~20, then a short dashed ray (no spike toward x=30).
        pts.append(ax.c2p(20, last_y))
        step = VMobject(color=self.color, stroke_width=th.STROKE_CURVE)
        step.set_points_as_corners(pts)
        cont = DashedLine(ax.c2p(20, last_y), ax.c2p(23, last_y), color=self.color, stroke_width=2)
        out_note = kit.prose(r"The step at 97 is off this zoom, at height $11/12$.", size=th.SIZE_LABEL,
                             color=th.INK_3, width=None)
        col = VGroup(f, note, VGroup(ax, step, cont), out_note).arrange(DOWN, buff=0.28, aligned_edge=LEFT)
        self.place(col)
        q_marks = VGroup()
        for p, name, c in [(0.25, r"Q_1", self.colors[2]), (0.5, r"\mathrm{med}", self.colors[1]),
                           (0.75, r"Q_3", self.color)]:
            xv = {0.25: 10.0, 0.5: 13.5, 0.75: 16.5}[p]
            h = DashedLine(ax.c2p(0, p), ax.c2p(xv, p), color=c, stroke_width=2)
            v = DashedLine(ax.c2p(xv, 0), ax.c2p(xv, p), color=c, stroke_width=2)
            tag = kit.math_label(name, size=th.SIZE_LABEL, color=c).next_to(ax.c2p(xv, p), RIGHT, buff=0.12)
            q_marks.add(VGroup(h, v, tag))
        with self.narrate(
            "Define the empirical distribution function: the fraction of the sample at or below x. "
            "It is a genuine distribution function, a step function that jumps by one over n at each observed "
            "value. "
            "For any fixed x, it is an average of n independent Bernoulli indicators with mean F of x, so it "
            "is unbiased for F of x and converges by the law of large numbers. "
            "A sample quantile inverts this step function. "
            "The school tier's quartiles and median are exactly the cases p equals 0.25, 0.5, and 0.75."
        ) as t:
            t.wait_until("It is a genuine")
            self.play(Write(f), run_time=1.2)
            self.play(Create(ax), Create(step), Create(cont), FadeIn(note), FadeIn(out_note), run_time=1.6)
            t.wait_until("A sample quantile")
            self.play(LaggedStart(*[FadeIn(m) for m in q_marks], lag_ratio=0.25), run_time=1.4)

    def z_and_chebyshev(self):
        self.slide("z-and-chebyshev", "Z-scores and Chebyshev's bound",
                   book_section="s-standardisation-z-scores-and-chebyshev-s-inequality")
        zf = kit.formula(r"z = \frac{97 - 20}{24.45} \approx 3.15")
        cheb = kit.formula(r"P\big(|X-\mu|\ge k\sigma\big) \le \frac{1}{k^2}")
        bound = kit.prose(
            rf"At $k = 3.15$, the bound is $1/3.15^2 \approx 0.10$: at most about 10\% of any "
            rf"finite-variance distribution can sit that far out.",
            size=th.SIZE_SMALL, color=self.color, width=6.2,
        )
        warn = kit.prose(
            r"Distribution-free, and loose: a bell-shaped law puts far less than 10\% that far out.",
            size=th.SIZE_SMALL, color=th.INK_3, width=6.2,
        )
        ax = kit.axes([0, 100, 20], [0, 1, 0.5], width=5.8, height=1.2, show_y_axis=False,
                      x_numbers=list(range(0, 101, 20)))
        left = VGroup(zf, cheb, bound, warn).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        col = VGroup(left, ax).arrange(DOWN, buff=0.7, aligned_edge=LEFT)
        self.place(col)
        dots = dot_plot(ax, DATA, th.INK_3, radius=0.05)
        dots[-1].set_color(th.BAD)
        mean_line = kit.vline(ax, 20, 1.0, color=self.color)
        span = Line(ax.c2p(20, 0.7), ax.c2p(min(97, 100), 0.7), color=th.BAD, stroke_width=4)
        span_tag = kit.math_label(r"3.15\,S", size=th.SIZE_LABEL, color=th.BAD).next_to(span, UP, buff=0.08)
        with self.narrate(
            "Standardising subtracts the mean and divides by the standard deviation. "
            "Using S about 24.45 from the corrected variance, the 97 has z-score about 3.15. "
            "That alone does not make the value impossible. "
            "Chebyshev's inequality says that for any distribution with finite variance, the chance of "
            "landing k standard deviations or more from the mean is at most 1 over k squared. "
            "At k equals 3.15, the bound is about 0.10, so at most roughly 10 percent of any such "
            "distribution can sit that far out. "
            "The bound never fails, and it is far looser than the truth for a well-behaved shape."
        ) as t:
            self.play(Create(ax), FadeIn(dots), Create(mean_line), run_time=0.8)
            t.wait_until("Using S about")
            self.play(Write(zf), Create(span), FadeIn(span_tag), run_time=1.2)
            t.wait_until("Chebyshev's inequality")
            self.play(Write(cheb), run_time=1.2)
            t.wait_until("At k equals")
            self.play(FadeIn(bound), run_time=0.8)
            t.wait_until("The bound never")
            self.play(FadeIn(warn), run_time=0.8)

    def breakdown_mean(self):
        self.slide("breakdown-mean", "The mean's breakdown point is zero",
                   book_section="s-robustness-breakdown-points")
        defn = kit.prose(
            r"The \textbf{breakdown point} is the smallest corrupted fraction that can send an estimator "
            r"arbitrarily far away.",
            size=th.SIZE_SMALL, color=th.INK_2, width=12.0,
        )
        ax = kit.axes([0, 220, 40], [0, 1, 0.5], width=10.5, height=1.4, show_y_axis=False,
                      x_numbers=[0, 40, 80, 120, 160, 200])
        tracker = ValueTracker(97)

        def mean_of(m):
            return (240 - 97 + m) / 12

        mean_dot = always_redraw(
            lambda: Dot(ax.c2p(mean_of(tracker.get_value()), 0.55), radius=0.1, color=self.color)
        )
        mean_lab = always_redraw(
            lambda: kit.math_label(rf"\bar x = {mean_of(tracker.get_value()):.1f}", size=th.SIZE_LABEL,
                                   color=self.color).next_to(ax.c2p(mean_of(tracker.get_value()), 0.55), UP,
                                                            buff=0.18)
        )
        out_dot = always_redraw(
            lambda: Dot(ax.c2p(tracker.get_value(), 0.25), radius=0.09, color=th.BAD)
        )
        out_lab = always_redraw(
            lambda: kit.math_label(rf"M = {tracker.get_value():.0f}", size=th.SIZE_LABEL, color=th.BAD)
            .next_to(ax.c2p(tracker.get_value(), 0.25), DOWN, buff=0.15)
        )
        others = VGroup(*[Dot(ax.c2p(v, 0.25), radius=0.06, color=th.INK_3, stroke_width=0)
                          for v in DATA[:-1]])
        claim = kit.prose(
            r"Replace one point by $M\to\infty$: the mean, with weight $1/n$, goes to infinity. "
            r"Breakdown point $0$, for every $n$.",
            size=th.SIZE_SMALL, color=self.color, width=12.0,
        )
        col = VGroup(defn, ax, claim).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.narrate(
            "The school lecture watched the mean move a great deal when one value changed. "
            "The precise measure is the breakdown point: the smallest fraction of the data an adversary must "
            "corrupt to send the estimator arbitrarily far. "
            "Start with the reading-challenge sample, mean 20. "
            "Replace the 97 by a larger and larger M. "
            "The mean includes that point with weight 1 over n, so it grows without bound. "
            "A single corrupted point, an arbitrarily small fraction 1 over n, is enough. "
            "The breakdown point of the sample mean is zero, for every sample size."
        ) as t:
            self.play(FadeIn(defn), Create(ax), FadeIn(others), run_time=1.0)
            self.add(out_dot, out_lab, mean_dot, mean_lab)
            t.wait_until("Start with")
            self.wait(0.3)
            t.wait_until("Replace the 97")
            self.play(tracker.animate.set_value(200), run_time=2.4)
            t.wait_until("A single corrupted")
            self.play(FadeIn(claim), run_time=0.8)

    def breakdown_median(self):
        self.slide("breakdown-median", "The median's breakdown point is one half",
                   book_section="s-robustness-breakdown-points")
        ax = kit.axes([0, 100, 20], [0, 1, 0.5], width=10.5, height=1.5, show_y_axis=False,
                      x_numbers=list(range(0, 101, 20)))
        med_line = kit.vline(ax, 13.5, 1.0, color=self.colors[1])
        med_tag = kit.math_label(r"\mathrm{median}\ 13.5", size=th.SIZE_LABEL, color=self.colors[1])
        med_tag.next_to(med_line.get_top(), LEFT, buff=0.12)
        # Keep the seven smallest; replace 15, 16, 17, 18, and 97 by five extremes (n stays 12).
        good = VGroup(*[Dot(ax.c2p(v, 0.35), radius=0.07, color=self.color, stroke_width=0)
                        for v in DATA[:7]])
        replaced = VGroup(*[Dot(ax.c2p(v, 0.35), radius=0.07, color=self.color, stroke_width=0)
                            for v in DATA[7:]])  # 15, 16, 17, 18, 97
        corrupt_vals = [90, 92, 94, 96, 98]
        bad = VGroup(*[Dot(ax.c2p(v, 0.35), radius=0.07, color=th.BAD, stroke_width=0)
                       for v in corrupt_vals])
        # Sorted corrupted sample: 8..14 then 90..98 → median (13+14)/2 = 13.5.
        points = kit.prose(
            r"Replace fewer than half the points: a majority of genuine values still brackets the middle, "
            r"so the median stays between two real observations ($n=12$, median $13.5$).",
            size=th.SIZE_SMALL, color=th.INK_2, width=12.0,
        )
        best = kit.prose(
            r"Breakdown point $1/2$ is the best any translation-equivariant location estimator can achieve.",
            size=th.SIZE_SMALL, color=self.color, width=12.0,
        )
        key = kit.legend([("genuine", self.color), ("corrupted", th.BAD)])
        plot = VGroup(ax, med_line, med_tag)
        col = VGroup(points, plot, key, best).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "The median is different. "
            "As long as fewer than half the data points are corrupted, the median must still lie between two "
            "genuine values, because a majority of the sorted list is still uncorrupted and brackets the "
            "middle position. "
            "Here five of the twelve points have been pushed far right, and the median has not moved. "
            "Once corruption reaches roughly half the data, an adversary can drag the median anywhere. "
            "A breakdown point of one half is the best any reasonable location estimator can achieve."
        ) as t:
            self.play(FadeIn(points), Create(ax), Create(med_line), FadeIn(med_tag), FadeIn(key), run_time=1.0)
            t.wait_until("As long as")
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in list(good) + list(replaced)], lag_ratio=0.08),
                      run_time=1.2)
            t.wait_until("Here five")
            self.play(Transform(replaced, bad), run_time=1.4)
            t.wait_until("Once corruption")
            self.play(FadeIn(best), run_time=0.8)

    def skew_kurtosis(self):
        self.slide("skew-kurtosis", "Skewness and kurtosis describe shape",
                   book_section="s-skewness-and-kurtosis")
        skew_f = kit.formula(r"\gamma_1 = \frac{\mathbb{E}[(X-\mu)^3]}{\sigma^3}", size=th.SIZE_MATH_SMALL)
        kurt_f = kit.formula(r"\gamma_2 = \frac{\mathbb{E}[(X-\mu)^4]}{\sigma^4}", size=th.SIZE_MATH_SMALL)
        vals = kit.prose(
            rf"For the reading data: sample skewness $\approx {SKEW:.2f}$, excess kurtosis "
            rf"$\approx {KURT:.2f}$. Both large and positive.",
            size=th.SIZE_SMALL, color=self.color, width=6.2,
        )
        warn = kit.callout(
            "warning",
            r"Kurtosis raises deviations to the fourth power. One extreme point dominates it. "
            r"With $n=12$, treat it as a rough signal of a heavy right tail, not a precise number.",
            self.tier, width=6.2, size=th.SIZE_SMALL,
        )
        ax = kit.axes([0, 100, 20], [0, 0.12, 0.04], width=5.6, height=3.0, show_y_axis=False,
                      x_numbers=[0, 20, 40, 60, 80, 100])
        # Schematic right-skew density for illustration.
        dens = kit.density(ax, lambda x: stats.gamma.pdf(x, 2.2, scale=8), x_range=[0.5, 80],
                           color=self.colors[1], fill_opacity=0.15)
        out = Dot(ax.c2p(97, 0.01), radius=0.09, color=th.BAD)
        left = VGroup(
            kit.label("Skewness", size=th.SIZE_LABEL + 2, color=th.INK, weight=SEMIBOLD),
            skew_f,
            kit.label("Kurtosis", size=th.SIZE_LABEL + 2, color=th.INK, weight=SEMIBOLD),
            kurt_f,
            vals,
            warn,
        ).arrange(DOWN, buff=0.28, aligned_edge=LEFT)
        row = VGroup(left, VGroup(ax, dens, out)).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "Standardised third and fourth moments describe shape rather than centre or spread. "
            "Skewness is the third moment over σ cubed: positive for right-skewed data, zero for a symmetric "
            "law. "
            "Kurtosis is the fourth moment over σ to the fourth; the normal has kurtosis 3, and excess "
            "kurtosis reports the gap from 3. "
            "For the reading data, both sample figures are large and positive, matching a mass at the low "
            "end and one point far in the right tail. "
            "But kurtosis is a poor estimator: a single extreme observation, raised to the fourth power, "
            "dominates it. "
            "With only 12 observations, treat that number as confirming a heavy right tail, not as a precise "
            "figure."
        ) as t:
            t.wait_until("Skewness is")
            self.play(FadeIn(left[0]), Write(skew_f), run_time=1.0)
            t.wait_until("Kurtosis is")
            self.play(FadeIn(left[2]), Write(kurt_f), run_time=1.0)
            t.wait_until("For the reading")
            self.play(Create(ax), FadeIn(dens), FadeIn(out), FadeIn(vals), run_time=1.2)
            t.wait_until("But kurtosis is")
            self.play(FadeIn(warn, shift=UP * 0.1), run_time=0.8)

    def assumptions(self):
        self.slide("assumptions", "Assumptions, and when they fail",
                   book_section="s-assumptions-and-when-they-fail")
        items = kit.bullets(
            [
                r"\textbf{Finite variance.} Cauchy data: $\sigma^2$ does not exist, and none of these "
                r"summaries settle as $n$ grows.",
                r"\textbf{A common variance.} If the $X_i$ have different spreads, $S^2$ estimates their "
                r"average, not one $\sigma^2$.",
                r"\textbf{Uncorrelated observations.} Positive dependence inflates $\operatorname{Var}(\bar X)$ "
                r"above $\sigma^2/n$.",
                r"\textbf{A single mode.} Bimodal data makes one mean and one $S$ describe neither cluster.",
                r"\textbf{Enough data for the fourth moment.} Kurtosis needs $\mathbb{E}[X^4]<\infty$, and "
                r"even then a small sample estimates it badly.",
            ],
            size=th.SIZE_SMALL,
            width=12.4,
            buff=0.32,
        )
        self.place(items, "top-left")
        with self.narrate(
            "Five conditions quietly carry this chapter. "
            "Finite variance: for Cauchy data the variance does not exist, and averages do not settle. "
            "A common variance across observations: otherwise S² estimates an average of different spreads. "
            "Uncorrelated observations: positive dependence inflates the true variance of x̄ above σ² over n. "
            "A single, well-defined mode: bimodal data is not summarised by one centre and one spread. "
            "And enough data for the fourth moment: kurtosis needs a finite fourth moment at all, and even "
            "then a small sample estimates it badly."
        ) as t:
            for i, cue in enumerate([
                "Finite variance",
                "A common variance",
                "Uncorrelated observations",
                "A single, well-defined",
                "And enough data",
            ]):
                t.wait_until(cue)
                self.play(FadeIn(items[i], shift=RIGHT * 0.15), run_time=0.55)

    def worked_example(self):
        self.slide("worked-example", "Corrected variance for the reading data",
                   book_section="s-a-worked-example")
        given = kit.prose(
            r"Reading-challenge sample, $\bar x = 20$, sum of squared deviations $6576$.",
            size=th.SIZE_SMALL, color=th.INK_2, width=12.0,
        )
        steps = kit.Derivation(
            [
                r"\text{school: } s^2 &= 6576/12 = 548",
                r"S^2 &= 6576/11 \approx 597.8",
                r"S &\approx 24.45",
                r"12/11 &\approx 1.09 \text{ (a 9\% rise)}",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.35,
        )
        shape = kit.prose(
            rf"Sample skewness $\approx {SKEW:.2f}$, excess kurtosis $\approx {KURT:.2f}$: "
            rf"a heavy right tail, driven by one point.",
            size=th.SIZE_SMALL, color=self.color, width=5.8,
        )
        ax = kit.axes([0, 100, 20], [0, 1, 0.5], width=5.5, height=1.1, show_y_axis=False,
                      x_numbers=list(range(0, 101, 20)))
        right = VGroup(shape, ax).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(steps, right).arrange(RIGHT, buff=0.7)
        col = VGroup(given, row).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col)
        dots = dot_plot(ax, DATA, th.INK_3, radius=0.05)
        dots[-1].set_color(th.BAD)
        with self.narrate(
            "Back to the reading-challenge sample. The sum of squared deviations from 20 is 6576. "
            "The school tier divided by 12 and got 548. "
            "The unbiased estimator divides by 11 instead, giving about 597.8, so S is about 24.45. "
            "Dividing by 11 rather than 12 raised the estimate by a factor of 12 over 11, about a 9 percent "
            "increase: the price of correcting the bias in this sample. "
            "Skewness and kurtosis are both large and positive, confirming a heavy right tail. "
            "With n equals 12, that kurtosis figure is a qualitative signal, not a stable number."
        ) as t:
            self.play(FadeIn(given), Create(ax), FadeIn(dots), run_time=0.9)
            t.wait_until("The school tier")
            self.play(steps.show(0), run_time=0.9)
            t.wait_until("The unbiased estimator")
            self.play(steps.show(1), run_time=0.9)
            self.play(steps.show(2), run_time=0.7)
            t.wait_until("Dividing by 11")
            self.play(steps.show(3), run_time=0.9)
            t.wait_until("Skewness and kurtosis")
            self.play(FadeIn(shape), run_time=0.8)
