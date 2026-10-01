"""Chapter 14, school tier: the likelihood and the maximum likelihood estimate.

Teaches from content/chapters/14-likelihood/school.md. Numbers (checked with
numpy and scipy): p^7 (1-p)^3 at p = 0.3, ..., 0.9 is 0.000075, 0.000354,
0.000977, 0.001792, 0.002224, 0.001678, 0.000478 (largest at 0.7); the seven
values sum to 0.00758, not 1; ln L(0.7) = 7 ln 0.7 + 3 ln 0.3 = -6.11. Poisson
illustration (clinic counts 3, 5, 4, 6, 2 from the tier's questions): total
20, mean 4. Worked example: 6 defective in 40, p-hat = 0.15; l(0.15) =
-16.91, l(0.10) = -17.40, l(0.20) = -17.24.
"""

from manim import *

import kit
from kit import theme as th

HEADS = "HHTHHTHHTH"  # seven heads and three tails


def coin(face: str, color, radius: float = 0.3) -> VGroup:
    """A coin: a tinted disc with H or T on it."""
    disc = Circle(radius=radius, fill_color=color, fill_opacity=0.14, stroke_color=color, stroke_width=3)
    letter = kit.label(face, size=th.SIZE_BODY, color=color, weight=SEMIBOLD).move_to(disc)
    return VGroup(disc, letter)


def lik(p: float, x: int = 7, n: int = 10) -> float:
    return p**x * (1 - p) ** (n - x)


def loglik(p: float, x: int = 7, n: int = 10) -> float:
    return x * np.log(p) + (n - x) * np.log(1 - p)


def ll_axes(x_range, lo: float, hi: float, step: float, **kw):
    """Axes for a log-likelihood, which is negative.

    Manim draws the x-axis line at y = 0, which sits above a negative range.
    These axes run from 0 to `hi - lo` instead; plot with `ll_plot` and place
    points with `at`, which subtract `lo`, so the baseline sits at the bottom.
    """
    ax = kit.axes(x_range, [0, hi - lo, step], **kw)
    ax.y0 = lo
    return ax


def at(ax, x: float, y: float):
    return ax.c2p(x, y - ax.y0)


def ll_plot(ax, f, x_range, color):
    lo, hi = x_range
    top = ax.y_range[1]
    return ax.plot(lambda v: min(max(f(v) - ax.y0, 0.0), top), x_range=[lo, hi, (hi - lo) / 300], color=color,
                   stroke_width=th.STROKE_CURVE)


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "Likelihood. Which parameter value makes the data you actually saw least surprising?"
            )
        )
        self.found_coin()
        self.try_candidates()
        self.likelihood_curve()
        self.log_scale()
        self.calculus()
        self.counts()
        self.formulas()
        self.worked_example()
        self.mistakes()
        self.closing_slide(
            [
                r"The likelihood $L(p)$ is the probability of your data, read as a function of $p$.",
                r"The maximum likelihood estimate is the $p$ at its peak.",
                r"Maximise $\ell = \ln L$: same peak, easier sums.",
                r"$\hat p = x/n$ for a proportion; $\hat\lambda = \bar x$ for a Poisson mean.",
            ],
            narration=(
                "Here is what to keep. The likelihood is the probability of the data you saw, read as a function "
                "of the unknown parameter. "
                "The maximum likelihood estimate is the value at its peak. "
                "Taking logarithms first leaves the peak where it is and makes the calculus easier. "
                "For a proportion the estimate is x over n, and for a Poisson mean it is the sample average. "
                "The next chapter notices that the likelihood depended on your data only through a count, "
                "and asks what that means."
            ),
            stepping_up=(
                "The undergraduate lecture treats the likelihood as a function in its own right, handles models "
                "with two unknowns, and measures the sharpness of the peak: Fisher information."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def found_coin(self):
        self.slide("found-coin", "Seven heads in ten flips", book_section="s-the-idea")
        coins = VGroup(*[coin(f, self.color if f == "H" else self.colors[1]) for f in HEADS])
        coins.arrange(RIGHT, buff=0.28)
        tally = kit.prose(r"$7$ heads, $3$ tails", size=th.SIZE_BODY, color=th.INK, width=None)
        ask = kit.prose(
            r"What is your best single guess for $p$, the coin's chance of heads? "
            r"And what rule would give a guess for \textit{any} coin and \textit{any} flips?",
            size=th.SIZE_BODY, width=11.0,
        )
        col = VGroup(coins, tally, ask).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "Suppose you find a coin on the street, and you suspect it is not quite fair. "
            "You flip it ten times. "
            "Seven flips land heads, and three land tails. "
            "You want one best guess for p, the coin's true chance of heads. "
            "More than that, you want a rule that would give a guess for any coin and any sequence of flips. "
            "This lecture builds that rule."
        ) as t:
            t.wait_until("You flip it")
            self.play(LaggedStart(*[FadeIn(c, scale=0.6) for c in coins], lag_ratio=0.25), run_time=2.4)
            t.wait_until("Seven flips")
            self.play(FadeIn(tally, shift=UP * 0.1), run_time=0.7)
            t.wait_until("You want one")
            self.play(FadeIn(ask), run_time=0.9)

    def try_candidates(self):
        self.slide("try-candidates", "Try every candidate value of p", book_section="s-the-idea")
        ps = [0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]
        vals = [lik(p) for p in ps]
        rows = [[f"${p:.1f}$", f"${v:.6f}$"] for p, v in zip(ps, vals)]
        tab = kit.table(rows, header=["Candidate $p$", "$p^7(1-p)^3$"], align=["c", "r"], row_gap=0.2)
        ax = kit.axes([0.25, 0.95, 0.1], [0, 0.0025, 0.0005], width=6.0, height=3.8, show_y_axis=False,
                      x_numbers=ps, decimals=1)
        width = 0.07
        barset = VGroup(*[
            kit.bars(ax, [p - width / 2, p + width / 2], [v], color=self.color if p == 0.7 else th.INK_4,
                     fill_opacity=0.55 if p == 0.7 else 0.3)
            for p, v in zip(ps, vals)
        ])
        best = kit.label("most probable", size=th.SIZE_LABEL, color=self.color)
        best.next_to(ax.c2p(0.7, vals[4]), UP, buff=0.12)
        cap = kit.prose(r"Probability of your exact sequence", size=th.SIZE_LABEL, color=th.INK_3, width=None)
        cap.next_to(ax, UP, buff=0.5).align_to(ax, LEFT)
        plot = VGroup(ax, barset, best, cap)
        row = VGroup(tab, plot).arrange(RIGHT, buff=0.8)
        self.place(row)
        band = kit.mark(VGroup(*tab.cells[5]), buff=0.1)
        band.stretch_to_fit_width(tab.rules.width)
        band.move_to([tab.rules.get_center()[0], band.get_center()[1], 0])
        with self.narrate(
            "Start with candidate values for p: every multiple of 0.1 from 0.3 to 0.9. "
            "For each one, ask how probable your exact sequence of flips would have been. "
            "The flips are independent, so the probabilities multiply: p for each head and 1 minus p for each "
            "tail. That gives p to the seventh, times 1 minus p, cubed. "
            "At 0.3 your data would have been very unlikely. "
            "The probability climbs through 0.5 and 0.6, and it is largest at 0.7. "
            "After that it falls again. "
            "Among the values you tried, 0.7 makes your seven heads the least surprising, and 0.7 is the "
            "proportion of heads you saw."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), Create(ax), FadeIn(cap), run_time=1.0)
            t.wait_until("At 0.3")
            for i in range(len(ps)):
                if i == 1:
                    t.wait_until("The probability climbs")
                if i == 5:
                    t.wait_until("After that")
                self.play(FadeIn(VGroup(*tab.cells[i + 1])), GrowFromEdge(barset[i], DOWN), run_time=0.55)
            t.wait_until("Among the values")
            self.play(FadeIn(band), FadeIn(best), run_time=0.8)

    def likelihood_curve(self):
        self.slide("likelihood", "The likelihood is a function of p", book_section="s-the-idea")
        ax = kit.axes([0, 1, 0.1], [0, 0.0025, 0.0005], width=7.0, height=3.9, show_y_axis=False,
                      x_numbers=[0, 0.2, 0.4, 0.6, 0.8, 1.0], decimals=1, x_label="p")
        ps = [0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]
        dots = VGroup(*[Dot(ax.c2p(p, lik(p)), radius=0.07, color=th.INK_3) for p in ps])
        curve = kit.density(ax, lik, x_range=[0, 1], color=self.color, fill_opacity=0.12)
        peak = kit.vline(ax, 0.7, lik(0.7), color=self.color)
        tag = kit.math_label(r"\hat p = 0.7", size=th.SIZE_BODY, color=self.color)
        tag.next_to(ax.c2p(0.7, lik(0.7)), UR, buff=0.1)
        plot = VGroup(ax, curve, dots, peak, tag)
        f = kit.formula(r"L(p) = p^x (1-p)^{n-x}")
        n1 = kit.prose(r"Your data are fixed: $n = 10$, $x = 7$. Only $p$ moves.", size=th.SIZE_SMALL,
                       color=th.INK_2, width=4.6)
        n2 = kit.prose(r"The binomial factor $\binom{n}{x}$ is left off. It does not involve $p$, so it cannot "
                       r"move the peak.", size=th.SIZE_SMALL, color=th.INK_3, width=4.6)
        right = VGroup(f, n1, n2).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.7)
        self.place(row)
        with self.narrate(
            "A table works for one example, but you want a rule for any number of flips n and any count of "
            "heads x. "
            "So write the probability of your sequence as a function of p: p to the x, times 1 minus p to "
            "the n minus x. "
            "This function has a name. It is the likelihood. "
            "Your data are fixed at ten flips and seven heads, and only p moves. "
            "The seven values from the table sit on this curve, and its peak is at 0.7. "
            "It looks like the binomial formula without the counting factor at the front. "
            "That factor does not involve p, so it never changes where the peak is."
        ) as t:
            self.play(Create(ax), run_time=0.8)
            t.wait_until("So write")
            self.play(Write(f), run_time=1.2)
            t.wait_until("Your data are fixed")
            self.play(FadeIn(n1), run_time=0.7)
            t.wait_until("The seven values")
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in dots], lag_ratio=0.15), run_time=1.0)
            self.play(Create(curve.curve), FadeIn(curve.area), run_time=1.4)
            self.play(Create(peak), FadeIn(tag), run_time=0.7)
            t.wait_until("It looks like")
            self.play(FadeIn(n2), run_time=0.8)

    def log_scale(self):
        self.slide("log-scale", "Take logarithms: the peak stays put", book_section="s-the-idea")
        top = kit.axes([0.1, 1, 0.1], [0, 0.0025, 0.0005], width=6.6, height=2.0, show_y_axis=False)
        bottom = ll_axes([0.1, 1, 0.1], -17, -5, 2, width=6.6, height=2.0, show_y_axis=False,
                         x_numbers=[0.2, 0.4, 0.6, 0.8, 1.0], decimals=1, x_label="p")
        stackd = VGroup(top, bottom).arrange(DOWN, buff=0.55)
        f1 = kit.formula(r"L(p) = p^7(1-p)^3", size=th.SIZE_MATH_SMALL)
        f2 = kit.formula(r"\ell(p) = \ln L(p) = 7\ln p + 3\ln(1-p)", size=th.SIZE_MATH_SMALL)
        note = kit.prose(r"The logarithm always increases, so the highest point of $L$ is the highest point "
                         r"of $\ln L$. A product of many factors becomes a sum.", size=th.SIZE_SMALL,
                         color=th.INK_3, width=5.0)
        right = VGroup(f1, f2, note).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(stackd, right).arrange(RIGHT, buff=0.6)
        self.place(row)
        c1 = top.plot(lik, x_range=[0.1, 0.999, 0.004], color=self.color, stroke_width=th.STROKE_CURVE)
        c2 = ll_plot(bottom, loglik, [0.1, 0.985], self.colors[1])
        l1 = kit.math_label("L", size=th.SIZE_LABEL, color=self.color).next_to(top.c2p(0.1, 0.0022), RIGHT, 0.05)
        l2 = kit.math_label(r"\ln L", size=th.SIZE_LABEL, color=self.colors[1]).next_to(
            at(bottom, 0.1, -6.2), RIGHT, 0.05)
        link = DashedLine(top.c2p(0.7, lik(0.7)), at(bottom, 0.7, -17), color=th.INK_3,
                          stroke_width=th.STROKE_AXIS)
        p1 = Dot(top.c2p(0.7, lik(0.7)), radius=0.07, color=self.color)
        p2 = Dot(at(bottom, 0.7, loglik(0.7)), radius=0.07, color=self.colors[1])
        tag = kit.math_label(r"\text{peak at } 0.7", size=th.SIZE_LABEL, color=th.INK_3)
        tag.next_to(p2, UR, buff=0.12)
        with self.narrate(
            "Before you differentiate, it helps to take the natural logarithm of the likelihood. "
            "Here is the likelihood on top, and its logarithm underneath. "
            "The logarithm is an increasing function, so the highest point of one is the highest point of "
            "the other. Both peak at 0.7. "
            "What changes is the arithmetic. "
            "The logarithm turns the product into a sum: 7 log p, plus 3 log of 1 minus p. "
            "A sum is far easier to differentiate, especially when a sample multiplies hundreds of "
            "observations together."
        ) as t:
            t.wait_until("Here is the likelihood")
            self.play(Create(top), Create(c1), FadeIn(l1), FadeIn(f1), run_time=1.2)
            self.play(Create(bottom), Create(c2), FadeIn(l2), run_time=1.2)
            t.wait_until("The logarithm is an increasing")
            self.play(FadeIn(p1), FadeIn(p2), Create(link), FadeIn(tag), run_time=1.2)
            t.wait_until("The logarithm turns")
            self.play(Write(f2), run_time=1.4)
            t.wait_until("A sum is far")
            self.play(FadeIn(note), run_time=0.8)

    def calculus(self):
        self.slide("calculus", "Finding the peak without a table", book_section="s-the-idea")
        d = kit.Derivation(
            [
                r"\ell(p) &= x\ln p + (n-x)\ln(1-p)",
                r"\ell'(p) &= \frac{x}{p} - \frac{n-x}{1-p}",
                r"0 &= \frac{x}{p} - \frac{n-x}{1-p} \ \Longrightarrow\ x(1-p) = (n-x)p",
                r"\hat p &= \frac{x}{n}",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.4,
        )
        ax = ll_axes([0.2, 0.95, 0.1], -11, -5.2, 1, width=4.6, height=3.2, show_y_axis=False,
                     x_numbers=[0.3, 0.5, 0.7, 0.9], decimals=1, x_label="p")
        cap = kit.prose(r"$\ell(p)$ for $7$ heads in $10$", size=th.SIZE_LABEL, color=th.INK_3, width=None)
        right = VGroup(cap, ax).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        row = VGroup(d, right).arrange(RIGHT, buff=0.7)
        self.place(row)
        curve = ll_plot(ax, loglik, [0.25, 0.95], self.colors[1])
        p = ValueTracker(0.32)

        def tangent():
            x0 = p.get_value()
            slope = 7 / x0 - 3 / (1 - x0)
            a = at(ax, x0, loglik(x0))
            b = at(ax, x0 + 0.01, loglik(x0) + 0.01 * slope)
            u = (b - a) / np.linalg.norm(b - a)
            return Line(a - 0.75 * u, a + 0.75 * u, color=self.color, stroke_width=4)

        tan = always_redraw(tangent)
        dot = always_redraw(lambda: Dot(at(ax, p.get_value(), loglik(p.get_value())), radius=0.07,
                                        color=self.color))
        flat = kit.math_label(r"\ell'(0.7) = 0", size=th.SIZE_LABEL, color=self.color)
        flat.next_to(at(ax, 0.7, loglik(0.7)), UP, buff=0.25)
        with self.narrate(
            "To find the peak for any n and x, use calculus on the log-likelihood. "
            "Differentiate it with respect to p: x over p, minus n minus x over 1 minus p. "
            "At the top of a smooth hill the slope is zero. "
            "Watch the tangent line flatten as it reaches the peak. "
            "So set the derivative to zero and cross-multiply. "
            "The terms in x times p cancel, leaving x equals n times p. "
            "The estimate is p hat equals x over n. For your coin, that is 7 over 10, which matches the table."
        ) as t:
            self.play(d.show(0), FadeIn(cap), Create(ax), Create(curve), run_time=1.2)
            t.wait_until("Differentiate it")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("At the top")
            self.add(tan, dot)
            self.play(FadeIn(tan), FadeIn(dot), run_time=0.5)
            t.wait_until("Watch the tangent")
            self.play(p.animate.set_value(0.7), run_time=2.4, rate_func=smooth)
            self.play(FadeIn(flat), run_time=0.5)
            t.wait_until("So set the derivative")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("The estimate is")
            self.play(d.show(3), run_time=1.0)
            self.play(Circumscribe(d.lines[3], color=self.color, buff=0.12), run_time=1.0)

    def counts(self):
        self.slide("counts", "The same question for counts", book_section="s-the-idea")
        counts = [3, 5, 4, 6, 2]
        pills = VGroup(*[kit.pill(str(c), self.colors[1], size=th.SIZE_BODY) for c in counts]).arrange(RIGHT, buff=0.25)
        head = kit.prose(r"Patients arriving in five hours, modelled as Poisson with mean $\lambda$:",
                         size=th.SIZE_SMALL, color=th.INK_2, width=5.4)
        avg = kit.formula(r"\hat\lambda = \bar x = \frac{3+5+4+6+2}{5} = 4", size=th.SIZE_MATH_SMALL, color=self.color)
        note = kit.prose(r"Write the likelihood, take logarithms, differentiate, and solve. The peak sits at the "
                         r"average count.", size=th.SIZE_SMALL, color=th.INK_3, width=5.4)
        left = VGroup(head, pills, avg, note).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        ax = ll_axes([1, 8, 1], -14, -3, 2, width=5.8, height=3.6, show_y_axis=False,
                     x_numbers=[1, 2, 3, 4, 5, 6, 7, 8], x_label=r"\lambda")
        cap = kit.prose(r"$\ln L(\lambda)$, up to a constant", size=th.SIZE_LABEL, color=th.INK_3, width=None)
        right = VGroup(cap, ax).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        row = VGroup(left, right).arrange(RIGHT, buff=0.7)
        self.place(row)

        def ll(lam):
            return 20 * np.log(lam) - 5 * lam - (20 * np.log(4) - 20) - 4  # shifted so the peak sits at -4

        curve = ll_plot(ax, ll, [1.3, 8], self.color)
        peak = kit.vline(ax, 4, ll(4) - ax.y0, color=self.color)
        with self.narrate(
            "The same question works for any distribution, not only coin flips. "
            "Suppose a clinic counts the patients who arrive in each of five hours: 3, 5, 4, 6, and 2. "
            "You model each hour's count as Poisson, with an unknown mean λ. "
            "Write the likelihood of the five counts, take logarithms, differentiate, and solve, the same "
            "steps as before. "
            "The peak lands on the average of the counts. "
            "Here the counts add to 20, so λ hat is 20 over 5, which is 4 patients an hour."
        ) as t:
            t.wait_until("Suppose a clinic")
            self.play(FadeIn(head), LaggedStart(*[FadeIn(p, scale=0.7) for p in pills], lag_ratio=0.2),
                      run_time=1.6)
            t.wait_until("Write the likelihood")
            self.play(FadeIn(cap), Create(ax), Create(curve), FadeIn(note), run_time=1.6)
            t.wait_until("The peak lands")
            self.play(Create(peak), run_time=0.7)
            t.wait_until("Here the counts")
            self.play(Write(avg), run_time=1.2)

    def formulas(self):
        self.slide("formulas", "The formulas you need", book_section="s-the-formulas-you-need")
        items = [
            ("Likelihood", r"L(p) = p^x(1-p)^{n-x}", r"$x$ successes in $n$ independent trials"),
            ("Log-likelihood", r"\ell(p) = x\ln p + (n-x)\ln(1-p)", r"a sum, easier to differentiate"),
            ("Estimate of a proportion", r"\hat p = \frac{x}{n}", r"the proportion of successes"),
            ("Estimate of a Poisson mean", r"\hat\lambda = \bar x", r"the average of the counts"),
        ]
        cards = VGroup()
        for name, tex, sub in items:
            body = VGroup(kit.formula(tex, size=th.SIZE_MATH_SMALL),
                          kit.prose(sub, size=th.SIZE_LABEL, color=th.INK_3, width=None)).arrange(
                DOWN, buff=0.2, aligned_edge=LEFT)
            cards.add(kit.callout("result", body, self.tier, title=name, width=5.9))
        grid = VGroup(VGroup(cards[0], cards[1]).arrange(RIGHT, buff=0.4, aligned_edge=UP),
                      VGroup(cards[2], cards[3]).arrange(RIGHT, buff=0.4, aligned_edge=UP)).arrange(DOWN, buff=0.4)
        self.place(grid)
        with self.narrate(
            "Here are the four formulas in one place. "
            "The likelihood for x successes in n independent trials is p to the x, times 1 minus p to the "
            "n minus x. "
            "Its logarithm is a sum, which is the version you differentiate. "
            "The maximum likelihood estimate of a proportion is x over n. "
            "And for a Poisson mean, the estimate is the average of the counts you observed."
        ) as t:
            for card, cue in zip(cards, ["The likelihood for", "Its logarithm", "The maximum likelihood",
                                         "And for a Poisson"]):
                t.wait_until(cue)
                self.play(FadeIn(card, shift=UP * 0.1), run_time=0.7)

    def worked_example(self):
        self.slide("worked-example", "Forty items, six defective", book_section="s-a-worked-example")
        d = kit.Derivation(
            [
                r"n &= 40, \quad x = 6",
                r"\hat p &= \frac{6}{40} = 0.15",
                r"\ell(0.15) &= 6\ln 0.15 + 34\ln 0.85 \approx -16.91",
                r"\ell(0.10) &\approx -17.40, \quad \ell(0.20) \approx -17.24",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.42,
        )
        ans = kit.prose(r"Estimated defect rate: $15\%$.", size=th.SIZE_BODY, color=self.color, width=None)
        left = VGroup(d, ans).arrange(DOWN, buff=0.55, aligned_edge=LEFT)
        ax = ll_axes([0.04, 0.32, 0.04], -21, -16.3, 1, width=5.0, height=3.4, show_y_axis=False,
                     x_numbers=[0.05, 0.10, 0.15, 0.20, 0.25, 0.30], decimals=2, x_label="p")
        row = VGroup(left, ax).arrange(RIGHT, buff=0.7)
        self.place(row)
        curve = ll_plot(ax, lambda p: loglik(p, 6, 40), [0.045, 0.32], self.colors[1])
        pts = {p: Dot(at(ax, p, loglik(p, 6, 40)), radius=0.08, color=self.color if p == 0.15 else th.INK_3)
               for p in (0.10, 0.15, 0.20)}
        vals = VGroup(
            kit.math_label("-16.91", size=th.SIZE_LABEL, color=self.color).next_to(pts[0.15], UP, buff=0.15),
            kit.math_label("-17.40", size=th.SIZE_LABEL, color=th.INK_3).next_to(pts[0.10], LEFT, buff=0.15),
            kit.math_label("-17.24", size=th.SIZE_LABEL, color=th.INK_3).next_to(pts[0.20], RIGHT, buff=0.15),
        )
        with self.narrate(
            "A factory tests 40 items from a production run and finds 6 defective. "
            "The manager wants the maximum likelihood estimate of p, the chance that one item is defective. "
            "Step one: n is 40 and x is 6. "
            "Step two: the estimate is 6 over 40, which is 0.15. "
            "Step three: check it against its neighbours. "
            "The log-likelihood at 0.15 is about minus 16.91. "
            "At 0.1 it is lower, about minus 17.4, and at 0.2 it is lower too, about minus 17.24. "
            "So 15 percent is the defect rate that makes six defective items out of forty the least "
            "surprising result."
        ) as t:
            self.play(Create(ax), Create(curve), run_time=1.2)
            t.wait_until("Step one")
            self.play(d.show(0), run_time=0.8)
            t.wait_until("Step two")
            self.play(d.show(1), run_time=0.8)
            t.wait_until("The log-likelihood at 0.15")
            self.play(d.show(2), FadeIn(pts[0.15], scale=0.5), FadeIn(vals[0]), run_time=1.0)
            t.wait_until("At 0.1 it")
            self.play(d.show(3), FadeIn(pts[0.10], scale=0.5), FadeIn(vals[1]), FadeIn(pts[0.20], scale=0.5),
                      FadeIn(vals[2]), run_time=1.2)
            t.wait_until("So 15 percent")
            self.play(FadeIn(ans, shift=UP * 0.1), run_time=0.8)

    def mistakes(self):
        self.slide("mistakes", "Common mistakes", book_section="s-common-mistakes")
        items = kit.bullets(
            [
                r"Reading $L(p)$ as the probability that $p$ takes a value. The table's seven numbers sum to "
                r"$0.0076$, not $1$: they rank candidates.",
                r"Forgetting that only the counts matter. The order of the heads does not change $\hat p$.",
                r"Reporting $x$ instead of $x/n$. A count is not a probability.",
                r"Using $x/n$ when trials are not independent, or $p$ drifts during the run.",
                r"Rounding $\hat p$ too early before using it in a further calculation.",
            ],
            size=th.SIZE_SMALL,
            width=12.4,
            marker_color=th.BAD,
            buff=0.32,
        )
        self.place(items, "top-left")
        with self.narrate(
            "Five mistakes come up again and again. "
            "The first is reading the likelihood as a probability that p takes some value. "
            "The seven numbers in the coin table add up to less than one percent, not to one. "
            "They rank candidates, nothing more. "
            "The second is forgetting that only the counts matter: any order of seven heads and three tails "
            "gives the same estimate. "
            "The third is reporting the count x instead of x over n. "
            "The fourth is using x over n when the trials are not independent, or when p drifts, as with a "
            "machine that wears out. "
            "And the fifth is rounding the estimate too early, before a further calculation."
        ) as t:
            for i, cue in enumerate(["The first is", "The second is", "The third is", "The fourth is",
                                     "And the fifth"]):
                t.wait_until(cue)
                self.play(FadeIn(items[i], shift=RIGHT * 0.15), run_time=0.6)
