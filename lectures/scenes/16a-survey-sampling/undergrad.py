"""Chapter 16a, undergraduate tier: variances of the classical survey designs.

Teaches from content/chapters/16a-survey-sampling/undergrad.md.
Numbers (checked with scipy and by enumeration):
  sqrt(1 - f) at f = 0.05 is 0.9747 (under 2.5 percent off).
  Sample size, p = 0.3, e = 0.03, 95%: n0 = 1.96^2 * 0.21 / 0.0009 = 896.4;
  N = 5,000 gives 760.1 (761 households); N = 100,000 gives 888.4 (889);
  N = a billion gives 896.4 (897).
  Strata: N = 500, 300, 200; means 20, 35, 60; sds 4, 10, 25; mu = 32.5,
  S_U^2 = 393.9, n = 100, f = 0.1.
  SRS: Var = 0.9 * 393.9 / 100 = 3.545, SE 1.88.
  Proportional (50, 30, 20): sum W S^2 = 163, Var = 1.467, SE 1.21.
  Neyman (N_h S_h = 2000, 3000, 5000; n_h = 20, 30, 50): Var = 100/100 - 0.163
  = 0.837, SE 0.91; V_prop - V_opt = 0.63; reduction on SRS 76%;
  SRS needs n = 320 to match.
  Systematic, y_i = i, N = 50, n = 10, k = 5: Var 0.2 (one per block),
  2.0 (systematic), 17.0 (SRSWOR).
  Cluster: deff = 1 + (M - 1) rho = 1 + 20 * 0.05 = 2.0 for M = 21, rho = 0.05.
  Ratio-estimator picture uses simulated illustrative data (seed 1604).
"""

from manim import *
from scipy import stats

import re

import kit
from kit import theme as th
from kit.narration import spoken, split_sentences


def _voice(text):
    """The spoken form: the kit's rules plus a respelling of 'mu', which the voice reads as 'moo'."""
    text = re.sub(r"\bmu\b", "mew", text)
    return " ".join(spoken(s) for s in split_sentences(text))


YB = "ȳ"


class Lecture(kit.Lecture):
    def narrate(self, text, say=None, **kw):
        return super().narrate(text, say=say if say is not None else _voice(text), **kw)

    def construct(self):
        self.title_slide(
            narration=(
                "Survey sampling, with formulas. A survey draws from a fixed list, "
                "so what is the variance of an estimate when the only randomness is the choice of whom to visit?"
            )
        )
        self.fixed_list()
        self.indicators()
        self.fpc()
        self.sample_size()
        self.strata()
        self.neyman()
        self.worked_example()
        self.systematic()
        self.ratio()
        self.clusters()
        self.two_stage()
        self.assumptions()
        self.closing_slide(
            [
                r"Values are fixed; only the selection is random.",
                r"SRSWOR: $\operatorname{Var}(\bar y) = (1-f)S_U^2/n$.",
                r"Strata and auxiliary data buy precision; clusters cost it.",
                r"Frame, response, and analysis must match the design.",
            ],
            narration=(
                "Here is what to keep. The values on the list are fixed, and only the selection is random. "
                "Sampling without replacement gives variance one minus f, times the population variance, over n. "
                "Stratifying and using auxiliary data buys precision, and clustering costs it. "
                "None of the formulas helps if the frame, the response, or the analysis fails to match the design. "
                "The next lecture asks what a design-based interval does and does not say."
            ),
            stepping_up=(
                "The postgraduate lecture finds one estimator and one variance formula that hold for every design."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def fixed_list(self):
        self.slide("fixed-list", "A list of fixed values", book_section="s-what-you-already-know")
        rows, cols = 8, 14
        dots = VGroup(*[Dot(radius=0.11, color=th.INK_4, fill_opacity=0.55) for _ in range(rows * cols)])
        dots.arrange_in_grid(rows, cols, buff=0.26)
        defn = kit.formula(r"\mu = \frac{1}{N}\sum_{i=1}^{N} y_i", size=th.SIZE_MATH_SMALL)
        note = kit.prose(r"Each $y_i$ is a fixed constant.", size=th.SIZE_SMALL, color=th.INK_2, width=None)
        side = VGroup(defn, note).arrange(DOWN, buff=0.3)
        col = VGroup(dots, side).arrange(DOWN, buff=0.45)
        self.place(col, "top")
        gen = kit.rng(1601)
        perm = gen.permutation(rows * cols)
        picks = [perm[14 * k:14 * (k + 1)] for k in range(3)]
        with self.narrate(
            "A survey starts from a list of N units, such as households in a district. "
            "Each unit has a fixed value y of the thing you want to measure. "
            "Nothing about those values is random. "
            "What is random is which units you visit, and you control that completely. "
            "Choose one sample, then another, then a third. The values never move, only the selection does."
        ) as t:
            self.play(FadeIn(dots, lag_ratio=0.01), run_time=1.5)
            t.wait_until("Each unit has")
            self.play(Write(defn), run_time=1.0)
            t.wait_until("Nothing about")
            self.play(FadeIn(note), run_time=0.7)
            t.wait_until("Choose one sample")
            prev = None
            for idx in picks:
                chosen = [dots[int(i)] for i in idx]
                anims = [d.animate.set_color(self.color).set_opacity(1.0).scale(1.5) for d in chosen]
                if prev:
                    anims += [d.animate.set_color(th.INK_4).set_opacity(0.55).scale(1 / 1.5) for d in prev]
                self.play(*anims, run_time=1.0)
                prev = chosen

    def indicators(self):
        self.slide("indicators", "Why drawing without replacement helps",
                   book_section="s-simple-random-sampling-from-a-list")
        d = kit.Derivation(
            [
                r"\bar y &= \tfrac{1}{n}\sum_{i=1}^{N} I_i\,y_i",
                r"\mathbb{E}[I_i] &= f = \tfrac{n}{N}, \quad \operatorname{Var}(I_i) = f(1-f)",
                r"\operatorname{Cov}(I_i, I_j) &= -\tfrac{f(1-f)}{N-1} < 0",
                r"\operatorname{Var}(\bar y) &= (1-f)\,\tfrac{S_U^2}{n}",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.5,
        )
        tags = VGroup(*[kit.prose(s, size=th.SIZE_LABEL, color=self.color, width=None)
                        for s in ["$I_i = 1$ if unit $i$ is drawn", "each unit's chance", "the sum is fixed at $n$",
                                  "the correction $1-f$; $S_U^2$ divides by $N-1$"]])
        self.place(d, "left")
        d.shift(RIGHT * 0.1)
        for tag, line in zip(tags, d.lines):
            tag.move_to([th.SAFE_RIGHT - tag.width / 2, line.get_center()[1], 0])
        tags[3].scale(0.85).move_to([th.SAFE_RIGHT - tags[3].width / 2, d.lines[3].get_center()[1], 0])
        with self.narrate(
            "Let I i be one if unit i is in the sample, and zero if not. "
            "The sample mean is the sum of I i times y i, over n. "
            "Each indicator has mean f, which is n over N, and variance f times one minus f. "
            "The indicators add up to the fixed number n. "
            "So if one unit is in, the others are slightly less likely to be. "
            "Their covariances are negative, and they subtract from the variance. "
            "The result is one minus f, times S U squared, over n. "
            "Here S U squared is the variance of the list, dividing by N minus 1. "
            "The factor one minus f is the finite population correction."
        ) as t:
            self.play(d.show(0), FadeIn(tags[0]), run_time=1.1)
            t.wait_until("Each indicator has")
            self.play(d.show(1), FadeIn(tags[1]), run_time=1.1)
            t.wait_until("The indicators add up")
            self.play(d.show(2), FadeIn(tags[2]), run_time=1.1)
            t.wait_until("The result is")
            self.play(d.show(3), FadeIn(tags[3]), run_time=1.1)
            t.wait_until("The factor one minus f")
            self.play(Circumscribe(d.lines[3], color=self.color, buff=0.12), run_time=1.2)

    def fpc(self):
        self.slide("fpc", "When the correction matters", book_section="s-simple-random-sampling-from-a-list")
        ax = kit.axes([0, 1, 0.25], [0, 1.05, 0.25], width=7.2, height=3.8, x_numbers=[0, 0.25, 0.5, 0.75, 1],
                      y_numbers=[0.5, 1], decimals=2, x_label=r"f = n/N", y_label=r"\sqrt{1-f}")
        side = VGroup(
            kit.prose(r"The standard error shrinks by $\sqrt{1-f}$.", size=th.SIZE_SMALL, width=4.4),
            kit.prose(r"At $f = 0.05$ the factor is $0.975$.", size=th.SIZE_SMALL, width=4.4),
            kit.prose(r"Below 5\%, you can drop it.", size=th.SIZE_SMALL, color=th.INK_2, width=4.4),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        row = VGroup(ax, side).arrange(RIGHT, buff=0.7)
        self.place(row)
        curve = ax.plot(lambda f: np.sqrt(1 - f), x_range=[0, 1], color=self.color, stroke_width=th.STROKE_CURVE)
        dot = Dot(ax.c2p(0.05, np.sqrt(0.95)), radius=0.09, color=th.BAD)
        guide = kit.vline(ax, 0.05, np.sqrt(0.95), color=th.BAD)
        with self.narrate(
            "Plot the factor that multiplies the standard error. "
            "It is the square root of one minus f, where f is the sampling fraction. "
            "A sample of half the list cuts the standard error by almost a third. "
            "At f equal to 0.05, the factor is 0.975. "
            "That changes the standard error by under 2.5 percent, so below 5 percent you can drop the correction."
        ) as t:
            self.play(Create(ax), run_time=1.0)
            self.play(Create(curve), run_time=2.0)
            t.wait_until("At f equal")
            self.play(FadeIn(side[0]), FadeIn(dot), Create(guide), run_time=1.0)
            t.wait_until("That changes")
            self.play(FadeIn(side[1]), FadeIn(side[2]), run_time=1.0)

    def sample_size(self):
        self.slide("sample-size", "How many households do you need?", book_section="s-simple-random-sampling-from-a-list")
        n0 = kit.formula(r"n_0 = \frac{z_{\alpha/2}^2\,S_U^2}{e^2}", r"\qquad n = \frac{n_0}{1 + n_0/N}",
                         size=th.SIZE_MATH_SMALL)
        setup = kit.prose(r"Proportion near $0.3$, so $S_U^2 \approx 0.3 \times 0.7 = 0.21$. Margin $e = 0.03$, 95\% confidence: $n_0 \approx 896.4$.",
                          size=th.SIZE_SMALL, width=11.0)
        tab = kit.table(
            [[r"$5{,}000$", "761"], [r"$100{,}000$", "889"], [r"a billion", "897"]],
            header=[r"Population $N$", "Households needed"], align=["l", "r"],
        )
        col = VGroup(n0, setup, tab).arrange(DOWN, buff=0.45)
        self.place(col, "top")
        with self.narrate(
            "To hit a margin of error e, first ignore the correction and compute n zero. "
            "Then correct it by dividing by one plus n zero over N. "
            "For a proportion near 0.3, the variance is 0.3 times 0.7, which is 0.21. "
            "With a margin of 0.03 and 95 percent confidence, n zero is about 896. "
            "A town of 5,000 households needs 761. "
            "A district of 100,000 needs 889. "
            "A country of a billion needs 897. "
            "Once N is large, the sample you need barely depends on it."
        ) as t:
            self.play(Write(n0[0]), run_time=1.0)
            t.wait_until("Then correct it")
            self.play(Write(n0[1]), run_time=1.0)
            t.wait_until("For a proportion")
            self.play(FadeIn(setup), run_time=0.8)
            t.wait_until("A town of")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.7)
            self.play(FadeIn(VGroup(*tab.cells[1])), run_time=0.6)
            t.wait_until("A district of")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.6)
            t.wait_until("A country of")
            self.play(FadeIn(VGroup(*tab.cells[3])), run_time=0.6)

    def strata(self):
        self.slide("strata", "Split the list into strata", book_section="s-stratified-sampling")
        total = 10.4
        parts = [("Rural", 500, th.INK_4), ("Small towns", 300, self.colors[1]), ("City", 200, self.color)]
        bar = VGroup()
        for name, size, col in parts:
            w = total * size / 1000
            rect = Rectangle(width=w, height=0.9, fill_color=col, fill_opacity=0.35, stroke_color=col, stroke_width=2)
            bar.add(rect)
        bar.arrange(RIGHT, buff=0)
        names = VGroup(*[kit.prose(f"{name}: ${size}$", size=th.SIZE_LABEL, width=None).next_to(rect, UP, buff=0.12)
                         for (name, size, _), rect in zip(parts, bar)])
        form = kit.formula(
            r"\bar y_{st} = \sum_{h=1}^{H} W_h \bar y_h", r"\qquad \operatorname{Var}(\bar y_{st}) = \sum_{h} W_h^2 (1-f_h)\frac{S_h^2}{n_h}",
            size=th.SIZE_MATH_SMALL,
        )
        caption = kit.prose(r"Independent draws in each stratum: only within-stratum spread enters.",
                            size=th.SIZE_SMALL, color=th.INK_2, width=None)
        col = VGroup(VGroup(names, bar), form, caption).arrange(DOWN, buff=0.5)
        self.place(col, "top")
        with self.narrate(
            "Split the list into H strata, here the rural, small town, and city households of a district. "
            "Each stratum has a weight W h, its share of the list, and a variance S h squared inside it. "
            "Draw an independent simple random sample of n h units, without replacement, from every stratum. "
            "Estimate the mean as the weighted sum of the stratum means. "
            "Because the strata are independent, the variances add, and only the spread inside each stratum enters. "
            "That is why strata that differ from one another, but are alike inside, pay off."
        ) as t:
            for rect, nm in zip(bar, names):
                self.play(FadeIn(rect), FadeIn(nm), run_time=0.6)
            t.wait_until("Draw an independent")
            self.play(Indicate(bar, color=self.color, scale_factor=1.03), run_time=1.0)
            t.wait_until("Estimate the mean")
            self.play(Write(form[0]), run_time=1.0)
            t.wait_until("Because the strata")
            self.play(Write(form[1]), run_time=1.4)
            t.wait_until("That is why")
            self.play(FadeIn(caption), run_time=0.8)

    def neyman(self):
        self.slide("neyman", "Give the spread more of the sample", book_section="s-stratified-sampling")
        total = 10.4

        def alloc_bar(sizes, colors):
            bar = VGroup()
            for s, c in zip(sizes, colors):
                bar.add(Rectangle(width=total * s / 100, height=0.8, fill_color=c, fill_opacity=0.35,
                                  stroke_color=c, stroke_width=2))
            bar.arrange(RIGHT, buff=0)
            labs = VGroup(*[kit.label(str(s), size=th.SIZE_LABEL, color=th.INK).move_to(r) for s, r in zip(sizes, bar)])
            return VGroup(bar, labs)

        cols = [th.INK_4, self.colors[1], self.color]
        prop = alloc_bar([50, 30, 20], cols)
        neym = alloc_bar([20, 30, 50], cols)
        lp = kit.prose(r"Proportional: $n_h = nW_h$", size=th.SIZE_SMALL, width=None)
        ln = kit.prose(r"Neyman: $n_h \propto N_hS_h$", size=th.SIZE_SMALL, width=None)
        data = kit.prose(r"$N_hS_h = 2{,}000,\ 3{,}000,\ 5{,}000$", size=th.SIZE_SMALL, color=th.INK_2, width=None)
        block = VGroup(VGroup(lp, prop).arrange(DOWN, buff=0.2, aligned_edge=LEFT),
                       VGroup(ln, neym).arrange(DOWN, buff=0.2, aligned_edge=LEFT)).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        leg = VGroup(*[VGroup(Square(side_length=0.28, fill_color=c, fill_opacity=0.35, stroke_color=c, stroke_width=2),
                              kit.label(nm, size=th.SIZE_LABEL, color=th.INK_2)).arrange(RIGHT, buff=0.15)
                       for nm, c in zip(["Rural", "Small towns", "City"], cols)]).arrange(RIGHT, buff=0.6)
        col = VGroup(block, leg, data).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        self.place(col, "top")
        with self.narrate(
            "With a sample of 100, proportional allocation gives each stratum its share of the list: 50, 30, and 20. "
            "Neyman allocation does better. "
            "Minimising the variance for a fixed n, with a Lagrange multiplier, gives n h proportional to N h times S h. "
            "A stratum gets more sample when it is large, or when its values are spread out. "
            "Here that product is 2,000, 3,000, and 5,000, so the city gets 50 of the 100 interviews."
        ) as t:
            self.play(FadeIn(lp), FadeIn(prop), FadeIn(leg), run_time=1.0)
            t.wait_until("Neyman allocation does")
            self.play(FadeIn(ln), FadeIn(neym), run_time=1.0)
            t.wait_until("A stratum gets more")
            self.play(Indicate(neym[0][2], color=self.color, scale_factor=1.05), run_time=1.0)
            t.wait_until("Here that product")
            self.play(FadeIn(data), run_time=0.8)

    def worked_example(self):
        self.slide("district-example", "One district, three designs", book_section="s-a-worked-example")
        sub = kit.prose(r"$N = 1{,}000$, $n = 100$, stratum means $20, 35, 60$, standard deviations $4, 10, 25$.",
                        size=th.SIZE_SMALL, width=None)
        data = [("Simple random", 3.545, 1.88), ("Proportional", 1.467, 1.21), ("Neyman", 0.837, 0.91)]
        scale = 3.2
        labs = VGroup(*[kit.label(name, size=th.SIZE_SMALL, color=th.INK_2) for name, _, _ in data])
        labs.arrange(DOWN, buff=0.55, aligned_edge=RIGHT)
        rows = VGroup()
        for (name, var, se), lab in zip(data, labs):
            rect = Rectangle(width=scale * se, height=0.55, fill_color=self.color, fill_opacity=0.4,
                             stroke_color=self.color, stroke_width=2)
            rect.move_to([lab.get_right()[0] + 0.3 + rect.width / 2, lab.get_center()[1], 0])
            val = kit.prose(rf"Var ${var}$, SE ${se}$", size=th.SIZE_SMALL, width=None)
            val.next_to(rect, RIGHT, buff=0.3)
            rows.add(VGroup(lab, rect, val))
        foot = kit.prose(r"Neyman cuts the variance by 76\%. A simple random sample would need about 320 households.",
                         size=th.SIZE_SMALL, color=th.INK_2, width=None)
        col = VGroup(sub, rows, foot).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col, "top")
        with self.narrate(
            "Take a district of 1,000 households with three strata, and a budget of 100 interviews. "
            "A simple random sample has variance 3.5, a standard error of 1.88. "
            "Proportional allocation brings the variance to 1.47, a standard error of 1.21. "
            "Neyman allocation brings it to 0.84, a standard error of 0.91. "
            "That cuts the variance by 76 percent. "
            "A simple random sample would need about 320 households to match it. "
            "The city, a fifth of the population, gets half the sample because that is where the spread is."
        ) as t:
            self.play(FadeIn(sub), run_time=0.8)
            t.wait_until("A simple random sample has")
            self.play(FadeIn(rows[0]), run_time=0.9)
            t.wait_until("Proportional allocation brings")
            self.play(FadeIn(rows[1]), run_time=0.9)
            t.wait_until("Neyman allocation brings")
            self.play(FadeIn(rows[2]), run_time=0.9)
            t.wait_until("That cuts")
            self.play(FadeIn(foot), run_time=0.9)

    def systematic(self):
        self.slide("systematic", "Systematic sampling: the order decides", book_section="s-systematic-sampling")
        n_units = 50
        dots = VGroup(*[Dot(radius=0.1, color=th.INK_4, fill_opacity=0.6) for _ in range(n_units)])
        dots.arrange(RIGHT, buff=0.1)
        dots.set_width(11.6)
        rule = kit.prose(r"$k = N/n = 5$, random start $r \in \{1,\dots,5\}$: only five samples are possible.",
                         size=th.SIZE_SMALL, width=None)
        tab = kit.table(
            [[r"One unit per block of 5", "0.2"], [r"Systematic", "2.0"], [r"Simple random, without replacement", "17.0"]],
            header=["Design for $y_i = i$, $n = 10$", "Variance of $\\bar y$"], align=["l", "r"],
        )
        warn = kit.prose(r"A list with period $k$ defeats it: $\rho_w$ is near 1.", size=th.SIZE_SMALL, color=th.BAD, width=None)
        col = VGroup(dots, rule, tab, warn).arrange(DOWN, buff=0.4)
        self.place(col, "top")
        with self.narrate(
            "In systematic sampling you order the list, set k to N over n, pick a random start, and take every k'th unit. "
            "Only k different samples are possible. "
            "Watch the five samples for a list of 50 and a sample of 10. "
            "How good the design is depends on the order. "
            "On a randomly ordered list it behaves like a simple random sample. "
            "On a list sorted by the values, it acts like stratifying with one unit per block. "
            "For the values 1 to 50, systematic sampling has variance 2. "
            "Stratifying with one unit per block would give 0.2, and a simple random sample gives 17. "
            "But if the list repeats with period k, every sampled unit sits at the same phase, and the design fails."
        ) as t:
            self.play(FadeIn(dots), FadeIn(rule), run_time=1.0)
            t.wait_until("Watch the five")
            prev = None
            for r in range(5):
                chosen = [dots[i] for i in range(r, n_units, 5)]
                anims = [d.animate.set_color(self.color).set_opacity(1.0) for d in chosen]
                if prev:
                    anims += [d.animate.set_color(th.INK_4).set_opacity(0.6) for d in prev]
                self.play(*anims, run_time=0.7)
                prev = chosen
            t.wait_until("How good the design")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.7)
            t.wait_until("For the values")
            self.play(FadeIn(VGroup(*tab.cells[1])), FadeIn(VGroup(*tab.cells[2])), run_time=0.8)
            t.wait_until("Stratifying with")
            self.play(FadeIn(VGroup(*tab.cells[3])), run_time=0.8)
            t.wait_until("But if the list")
            self.play(FadeIn(warn), run_time=0.8)

    def ratio(self):
        self.slide("ratio", "Use what you know about every unit", book_section="s-ratio-and-regression-estimators")
        gen = kit.rng(1604)
        x = gen.uniform(20, 100, 24)
        y = 0.6 * x + gen.normal(0, 5, 24)
        mu_x = 60.0
        ax = kit.axes([0, 110, 20], [0, 80, 20], width=5.6, height=3.8, x_label=r"x", y_label=r"y")
        form = VGroup(
            kit.formula(r"\bar y_R = \frac{\bar y}{\bar x}\,\mu_x", size=th.SIZE_MATH_SMALL),
            kit.prose(r"$\mu_x$: the known mean of $x$.", size=th.SIZE_SMALL, width=4.8),
            kit.prose(r"Beats $\bar y$ when $\rho > \tfrac{1}{2}\,C_x/C_y$ ($C$: coefficient of variation).", size=th.SIZE_SMALL, color=th.INK_2, width=4.8),
            kit.prose(r"Regression variance: $(1-f)S_y^2(1-\rho^2)/n$.", size=th.SIZE_SMALL, color=th.INK_2, width=4.8),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(ax, form).arrange(RIGHT, buff=0.6)
        self.place(row)
        pts = kit.scatter(ax, x, y, color=self.color, radius=0.07)
        slope = y.mean() / x.mean()
        line = Line(ax.c2p(0, 0), ax.c2p(105, slope * 105), color=self.colors[1], stroke_width=th.STROKE_CURVE)
        mx = kit.vline(ax, mu_x, slope * mu_x, color=th.BAD)
        est = Dot(ax.c2p(mu_x, slope * mu_x), radius=0.1, color=th.BAD)
        mx_lab = kit.math_label(r"\mu_x", size=th.SIZE_LABEL, color=th.BAD).next_to(ax.c2p(mu_x, 0), DOWN, buff=0.45)
        with self.narrate(
            "Often you know something about every unit, such as last census's household count. "
            "Call its known mean over the whole list mu x. "
            "In a sample, plot y against x. "
            "Draw the line through the origin with slope y bar over x bar. "
            "Then read off the line at the known mean mu x. "
            "That is the ratio estimator, and it suits a y that is roughly proportional to x. "
            "To first order in 1 over n, it beats the plain mean when the correlation exceeds half of C x over C y, where C is the coefficient of variation. "
            "The regression estimator never does worse to first order, and has variance one minus f, S y squared, one minus rho squared, over n."
        ) as t:
            self.play(Create(ax), run_time=0.8)
            t.wait_until("In a sample")
            self.play(FadeIn(pts, lag_ratio=0.05), run_time=1.5)
            t.wait_until("Draw the line")
            self.play(Create(line), run_time=1.2)
            t.wait_until("Then read off")
            self.play(Create(mx), FadeIn(mx_lab), run_time=0.8)
            self.play(FadeIn(est), run_time=0.5)
            t.wait_until("That is the ratio")
            self.play(Write(form[0]), FadeIn(form[1]), run_time=1.0)
            t.wait_until("it beats the plain")
            self.play(FadeIn(form[2]), run_time=0.8)
            t.wait_until("The regression estimator")
            self.play(FadeIn(form[3]), run_time=0.8)

    def clusters(self):
        self.slide("clusters", "Clusters cost precision", book_section="s-cluster-and-two-stage-sampling")
        ax = kit.axes([0, 40, 10], [0, 5, 1], width=6.8, height=3.8, x_numbers=[0, 10, 20, 30, 40],
                      y_numbers=[1, 2, 3, 4, 5], x_label=r"M", y_label=r"\text{deff}")
        side = VGroup(
            kit.formula(r"\text{deff} \approx 1 + (M-1)\rho", size=th.SIZE_MATH_SMALL),
            kit.prose(r"$\rho$: how alike two units in a cluster are.", size=th.SIZE_SMALL, width=4.8),
            kit.prose(r"$\rho = 0.05$, $M = 21$ doubles the variance.", size=th.SIZE_SMALL, color=th.BAD, width=4.8),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(row)
        c1 = ax.plot(lambda m: 1 + (m - 1) * 0.05, x_range=[1, 40], color=self.color, stroke_width=th.STROKE_CURVE)
        c2 = ax.plot(lambda m: 1 + (m - 1) * 0.1, x_range=[1, 40], color=self.colors[1], stroke_width=th.STROKE_CURVE)
        l1 = kit.math_label(r"\rho = 0.05", size=th.SIZE_LABEL, color=self.color).next_to(ax.c2p(31, 2.5), DOWN, buff=0.15)
        l2 = kit.math_label(r"\rho = 0.1", size=th.SIZE_LABEL, color=self.colors[1]).next_to(ax.c2p(29, 3.8), UL, buff=0.1)
        dot = Dot(ax.c2p(21, 2.0), radius=0.1, color=th.BAD)
        with self.narrate(
            "Suppose the list is K clusters of M units each, such as villages of households. "
            "Reaching a cluster is expensive, and interviewing inside it is cheap. "
            "So you draw k clusters by simple random sampling, and measure every unit in them. "
            "Compared with a simple random sample of the same size, the variance is multiplied by the design effect. "
            "It is about one plus M minus 1, times rho, where rho is the intraclass correlation. "
            "The bigger the cluster, the worse it gets. "
            "Even rho equal to 0.05, with 21 units per cluster, doubles the variance."
        ) as t:
            self.play(Create(ax), run_time=0.8)
            t.wait_until("Compared with")
            self.play(Write(side[0]), run_time=1.0)
            t.wait_until("It is about one plus")
            self.play(FadeIn(side[1]), Create(c1), FadeIn(l1), run_time=1.5)
            self.play(Create(c2), FadeIn(l2), run_time=1.0)
            t.wait_until("Even rho")
            self.play(FadeIn(dot), FadeIn(side[2]), run_time=1.0)

    def two_stage(self):
        self.slide("two-stage", "Two stages: add clusters first", book_section="s-cluster-and-two-stage-sampling")
        clusters = VGroup()
        for _ in range(8):
            ring = Circle(radius=0.62, color=th.INK_4, stroke_width=2)
            units = VGroup(*[Dot(radius=0.07, color=th.INK_4, fill_opacity=0.6) for _ in range(6)])
            units.arrange_in_grid(2, 3, buff=0.17).move_to(ring)
            clusters.add(VGroup(ring, units))
        clusters.arrange(RIGHT, buff=0.3)
        form = kit.formula(
            r"\operatorname{Var}(\bar y) = ", r"(1-f_1)\frac{S_1^2}{k}", r"+", r"(1-f_2)\frac{S_2^2}{km}",
            size=th.SIZE_MATH_SMALL,
        )
        form[1].set_color(self.color)
        form[3].set_color(self.colors[1])
        lab1 = kit.prose("between clusters", size=th.SIZE_LABEL, color=self.color, width=None)
        lab2 = kit.prose("within clusters", size=th.SIZE_LABEL, color=self.colors[1], width=None)
        lab1.next_to(form[1], DOWN, buff=0.25)
        lab2.next_to(form[3], DOWN, buff=0.25)
        defs = kit.prose(r"$f_1 = k/K$, $f_2 = m/M$; $S_1^2$ among cluster means, $S_2^2$ average within.",
                         size=th.SIZE_SMALL, color=th.INK_2, width=None)
        foot = kit.prose("The first term usually dominates, so add clusters before units.", size=th.SIZE_SMALL,
                         color=th.INK_2, width=None)
        col = VGroup(clusters, VGroup(form, lab1, lab2), defs, foot).arrange(DOWN, buff=0.45)
        self.place(col, "top")
        chosen = [1, 4, 6]
        with self.narrate(
            "Two-stage sampling draws k clusters from K, then m of the M units inside each. "
            "Highlight three villages, and two households in each. "
            "The variance has two terms. "
            "One comes from the spread among cluster means. "
            "The other comes from the spread within clusters, divided by k times m. "
            "Here f 1 is k over K, f 2 is m over M, S 1 squared is the variance among cluster means, and S 2 squared is the average variance within clusters. "
            "The first term usually dominates. "
            "So adding clusters helps more than adding units per cluster."
        ) as t:
            self.play(FadeIn(clusters, lag_ratio=0.05), run_time=1.2)
            t.wait_until("Highlight three")
            self.play(*[clusters[i][0].animate.set_color(self.color).set_stroke(width=5) for i in chosen], run_time=1.0)
            anims = []
            for i in chosen:
                for u in list(clusters[i][1])[:2]:
                    anims.append(u.animate.set_color(self.colors[1]).set_opacity(1.0).scale(1.6))
            self.play(*anims, run_time=1.0)
            t.wait_until("The variance has two")
            self.play(Write(form[0]), run_time=0.8)
            t.wait_until("One comes from")
            self.play(Write(form[1]), Write(form[2]), FadeIn(lab1), run_time=1.0)
            t.wait_until("The other comes")
            self.play(Write(form[3]), FadeIn(lab2), run_time=1.0)
            t.wait_until("Here f 1")
            self.play(FadeIn(defs), run_time=0.8)
            t.wait_until("The first term")
            self.play(FadeIn(foot), run_time=0.8)

    def assumptions(self):
        self.slide("assumptions", "When the formulas fail", book_section="s-assumptions-and-when-they-fail")
        items = [
            r"\textbf{Frame.} Units missing from the list have chance zero.",
            r"\textbf{Selection.} Swapping a locked house for the next one breaks the design.",
            r"\textbf{Response.} Nonresponse bias does not shrink with $n$.",
            r"\textbf{Analysis.} Treating clusters as a simple random sample makes intervals too short.",
            r"\textbf{Size.} Ratio formulas need roughly 30 or more units.",
        ]
        rows = kit.bullets(items, size=th.SIZE_SMALL, width=th.SAFE_WIDTH - 0.4, buff=0.3)
        self.place(rows, "top")
        with self.narrate(
            "Every formula so far depends on conditions. "
            "The frame must match the population, because a unit missing from the list has chance zero. "
            "Selection must follow the design, and an interviewer who swaps a locked house breaks it. "
            "Everyone selected must respond, because nonresponse bias does not shrink as n grows. "
            "The analysis must match the design, since treating a cluster sample as a simple random sample gives intervals that are too short. "
            "And ratio formulas need a sample of roughly 30 units or more."
        ) as t:
            cues = ["The frame must", "Selection must", "Everyone selected", "The analysis must", "And ratio"]
            for row, cue in zip(rows, cues):
                t.wait_until(cue)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.8)
