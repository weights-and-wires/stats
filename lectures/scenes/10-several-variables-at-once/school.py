"""Chapter 10, school tier: joint, marginal, conditional from a quiz table.

Teaches from content/chapters/10-several-variables-at-once/school.md.
Numbers (checked):

- Counts: (0,0)=8, (0,1)=12, (1,0)=5, (1,1)=15; n = 40.
- Joints: 0.200, 0.300, 0.125, 0.375.
- P(X=1) = 0.5; P(Y=1) = 0.675; P(Y=1 | X=1) = 15/20 = 0.75.
- Independence product: 0.5 × 0.675 = 0.3375 ≠ 0.375.
- E[X] = 0.5, E[Y] = 0.675, E[X+Y] = 1.175 (both routes).
"""

from manim import *

import kit
from kit import theme as th


COUNTS = [[8, 12], [5, 15]]
N = 40


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "Several variables at once. What happens when the quantities you care about are tangled "
                "together?"
            )
        )
        self.quiz()
        self.joint()
        self.marginal()
        self.conditional()
        self.independence()
        self.formulas()
        self.worked()
        self.sum_adds()
        self.mistakes()
        self.closing_slide(
            [
                r"Joint: probability of every pair.",
                r"Marginal: row or column sums; conditional: rescale one row.",
                r"Independent iff joint $=$ product of marginals.",
                r"$\mathbb{E}[X+Y]=\mathbb{E}[X]+\mathbb{E}[Y]$ always.",
            ],
            narration=(
                "Here is what to keep. The joint distribution lists the probability of every pair. "
                "Marginals are the row and column sums, and a conditional rescales one row so it sums to 1. "
                "Two variables are independent only when every joint equals the product of the two "
                "marginals. "
                "And the average of a sum always adds, whether or not the variables are connected. "
                "The next chapter is Sampling distributions: a statistic computed from a sample is a function "
                "of many variables, so it has a distribution of its own."
            ),
            stepping_up=(
                "The undergraduate lecture builds joint densities, covariance, and the distribution of a "
                "function of several variables."
            ),
            book_section="s-stepping-up",
        )

    def _table(self, show_probs=False, highlight=None):
        if show_probs:
            body = [
                [f"{COUNTS[0][0]/N:.3f}", f"{COUNTS[0][1]/N:.3f}", "0.500"],
                [f"{COUNTS[1][0]/N:.3f}", f"{COUNTS[1][1]/N:.3f}", "0.500"],
                ["0.325", "0.675", "1"],
            ]
            header = [r"$Y{=}0$", r"$Y{=}1$", "Row"]
        else:
            body = [
                [str(COUNTS[0][0]), str(COUNTS[0][1]), "20"],
                [str(COUNTS[1][0]), str(COUNTS[1][1]), "20"],
                ["13", "27", "40"],
            ]
            header = [r"$Y{=}0$", r"$Y{=}1$", "Total"]
        # Build a labelled table with row names
        cells = [
            [r"$X{=}0$", body[0][0], body[0][1], body[0][2]],
            [r"$X{=}1$", body[1][0], body[1][1], body[1][2]],
            ["Total", body[2][0], body[2][1], body[2][2]],
        ]
        tab = kit.table(cells, header=["", header[0], header[1], header[2]],
                        align=["l", "c", "c", "c"])
        return tab

    def quiz(self):
        self.slide("quiz", "A two-question quiz, forty students", book_section="s-the-idea")
        setup = kit.prose(
            r"For each student: $X=1$ if Q1 right, $Y=1$ if Q2 right. Count every pair.",
            size=th.SIZE_SMALL, color=th.INK_2, width=12.2,
        )
        tab = self._table(show_probs=False)
        note = kit.prose(
            r"Looking at Q1 alone or Q2 alone cannot tell you whether the questions are connected.",
            size=th.SIZE_SMALL, color=th.INK_3, width=12.2,
        )
        col = VGroup(setup, tab, note).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "Your teacher hands back a two-question quiz. "
            "For each of forty students, record whether they got question 1 right, and whether they got "
            "question 2 right. "
            "Counting every student by their pair of answers fills a two-way table. "
            "Eight students missed both, twelve got only question 2, five got only question 1, and fifteen "
            "got both. "
            "Looking at either question alone answers how the class did on that question, and misses "
            "whether the questions are connected."
        ) as t:
            self.play(FadeIn(setup), run_time=0.7)
            t.wait_until("Counting every")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.7)
            self.play(LaggedStart(*[FadeIn(VGroup(*tab.cells[i])) for i in range(1, 4)],
                                  lag_ratio=0.25), run_time=1.4)
            t.wait_until("Looking at either")
            self.play(FadeIn(note), run_time=0.6)

    def joint(self):
        self.slide("joint", "Divide by 40: the joint distribution", book_section="s-the-idea")
        tab = self._table(show_probs=True)
        label = kit.label("Joint probabilities", size=th.SIZE_LABEL, color=self.color, weight=SEMIBOLD)
        check = kit.prose(r"$0.200+0.300+0.125+0.375=1$: every student counted once.",
                          size=th.SIZE_SMALL, color=th.INK_3, width=12.0)
        defn = kit.callout(
            "definition",
            r"The \textbf{joint distribution} assigns a probability to every combination of outcomes.",
            self.tier, width=12.2, size=th.SIZE_SMALL,
        )
        col = VGroup(label, tab, check, defn).arrange(DOWN, buff=0.35)
        self.place(col)
        with self.narrate(
            "Divide every count by 40, and you get the joint distribution of X and Y: the probability of "
            "every combination, in one table. "
            "Point two zero zero missed both, point three got only question 2, point one two five got only "
            "question 1, and point three seven five got both. "
            "These four numbers sum to 1, a quick check that no student was miscounted. "
            "The joint answers a question that X alone and Y alone cannot."
        ) as t:
            self.play(FadeIn(label), FadeIn(tab), run_time=1.1)
            t.wait_until("These four")
            self.play(FadeIn(check), run_time=0.6)
            t.wait_until("The joint answers")
            self.play(FadeIn(defn), run_time=0.7)

    def marginal(self):
        self.slide("marginal", "Row and column sums: the marginals", book_section="s-the-idea")
        d = kit.Derivation(
            [
                r"P(X=1)&=0.125+0.375=0.5",
                r"P(Y=1)&=0.300+0.375=0.675",
            ],
            size=th.SIZE_MATH,
        )
        note = kit.prose(
            r"A \textbf{marginal} is one variable on its own — exactly what earlier chapters computed, "
            r"sitting inside the joint as a row or column sum.",
            size=th.SIZE_SMALL, color=th.INK_2, width=12.0,
        )
        # Visual: highlight row/col conceptually with pills
        pills = VGroup(
            kit.pill("P(X = 1) = 0.5", color=self.color),
            kit.pill("P(Y = 1) = 0.675", color=self.colors[1]),
        ).arrange(RIGHT, buff=0.5)
        col = VGroup(d, pills, note).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "Add along a row or a column and you get back a marginal distribution: one variable on its "
            "own, ignoring the other. "
            "The row for X equals 1 sums to 0.5. "
            "The column for Y equals 1 sums to 0.675. "
            "That is exactly the answer you would get by studying each question in isolation. "
            "The marginal is what earlier chapters computed all along, sitting inside the joint as its "
            "row and column sums."
        ) as t:
            t.wait_until("The row for")
            self.play(d.show(0), FadeIn(pills[0]), run_time=1.0)
            t.wait_until("The column for")
            self.play(d.show(1), FadeIn(pills[1]), run_time=1.0)
            t.wait_until("That is exactly")
            self.play(FadeIn(note), run_time=0.7)

    def conditional(self):
        self.slide("conditional", "One row, rescaled: the conditional", book_section="s-the-idea")
        d = kit.Derivation(
            [
                r"P(Y=1\mid X=1)&=\frac{15}{20}=0.75",
                r"P(Y=1)&=0.675\quad\text{(marginal, for comparison)}",
            ],
            size=th.SIZE_MATH,
        )
        gap = kit.callout(
            "result",
            r"Knowing Q1 was right raises the chance on Q2 from 0.675 to 0.75. That gap is what it means "
            r"for two variables to be connected.",
            self.tier, width=12.0, size=th.SIZE_SMALL,
        )
        # Simple bar comparison
        ax = kit.axes([0, 1.2, 0.5], [0, 1.05, 0.5], width=4.8, height=2.4, show_y_axis=False)
        bars = VGroup(
            Rectangle(width=0.7, height=ax.c2p(0, 0.675)[1] - ax.c2p(0, 0)[1],
                      fill_color=th.INK_4, fill_opacity=0.45, stroke_width=0)
            .move_to(ax.c2p(0.35, 0.675 / 2)),
            Rectangle(width=0.7, height=ax.c2p(0, 0.75)[1] - ax.c2p(0, 0)[1],
                      fill_color=self.color, fill_opacity=0.5, stroke_width=0)
            .move_to(ax.c2p(0.85, 0.75 / 2)),
        )
        key = kit.legend([(r"\text{marginal }0.675", th.INK_4),
                          (r"\text{given }X=1:\ 0.75", self.color)])
        plot = VGroup(key, VGroup(ax, bars)).arrange(DOWN, buff=0.25)
        left = VGroup(d, gap).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(left, plot).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "Pick one row and rescale it so it sums to 1, and you get a conditional distribution: the "
            "distribution of Y once you already know X. "
            "Among the twenty students who got question 1 right, fifteen also got question 2, so the "
            "conditional probability is 0.75. "
            "Compare that with the marginal 0.675. "
            "Knowing a student got question 1 right raises your estimate of their chance on question 2. "
            "That gap is what it means for two variables to be connected."
        ) as t:
            self.play(d.show(0), run_time=1.0)
            t.wait_until("Compare that")
            self.play(d.show(1), Create(ax), FadeIn(bars[0]), FadeIn(key), run_time=1.1)
            t.wait_until("Knowing a student")
            self.play(FadeIn(bars[1]), FadeIn(gap), run_time=1.0)

    def independence(self):
        self.slide("independence", "Independence: multiply and compare", book_section="s-the-idea")
        d = kit.Derivation(
            [
                r"\text{If independent: }P(X=1,Y=1)&=P(X=1)\,P(Y=1)",
                r"&=0.5\times 0.675=0.3375",
                r"\text{Table shows }0.375&\ne 0.3375",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        verdict = kit.callout(
            "result",
            r"The product rule fails, so the questions are \textbf{not} independent. Doing well on Q1 "
            r"goes with a higher chance on Q2.",
            self.tier, width=12.0, size=th.SIZE_SMALL,
        )
        col = VGroup(d, verdict).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col, "top")
        with self.narrate(
            "If the gap were zero, the two variables would be independent. "
            "Independence has an exact test: the joint probability of every pair must equal the product "
            "of the two marginals. "
            "If these questions were independent, P of both right would be 0.5 times 0.675, which is "
            "0.3375. "
            "The table shows 0.375 instead. "
            "The product rule fails, so the questions are not independent."
        ) as t:
            self.play(d.show(0), run_time=0.9)
            t.wait_until("If these questions")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("The table shows")
            self.play(d.show(2), FadeIn(verdict), run_time=1.1)

    def formulas(self):
        self.slide("formulas", "The formulas you need", book_section="s-the-formulas-you-need")
        items = VGroup(
            kit.formula(r"P(X=x,Y=y)=\frac{\text{count in that cell}}{n}", size=th.SIZE_MATH_SMALL),
            kit.formula(r"P(X=x)=\sum_{y}P(X=x,Y=y)", size=th.SIZE_MATH_SMALL),
            kit.formula(r"P(Y=y\mid X=x)=\frac{P(X=x,Y=y)}{P(X=x)}", size=th.SIZE_MATH_SMALL),
            kit.prose(
                r"$X$ and $Y$ are independent if and only if "
                r"$P(X=x,Y=y)=P(X=x)\,P(Y=y)$ for every $x$ and $y$.",
                size=th.SIZE_SMALL, width=12.2,
            ),
            kit.formula(r"\mathbb{E}[X+Y]=\mathbb{E}[X]+\mathbb{E}[Y]", size=th.SIZE_MATH_SMALL,
                        color=self.color),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        self.place(items, "top-left")
        with self.narrate(
            "Here are the formulas in one place. "
            "The joint probability is the cell count over n. "
            "The marginal adds across a row or down a column. "
            "The conditional divides the joint by the marginal of the conditioning variable. "
            "Independence holds when every joint equals the product of the two marginals. "
            "And the expectation of a sum always equals the sum of the expectations."
        ) as t:
            cues = ["The joint probability", "The marginal adds", "The conditional divides",
                    "Independence holds", "And the expectation"]
            for i, cue in enumerate(cues):
                t.wait_until(cue)
                self.play(Write(items[i]), run_time=0.85)

    def worked(self):
        self.slide("worked", "Worked example: average total score", book_section="s-a-worked-example")
        d = kit.Derivation(
            [
                r"\mathbb{E}[X]=0.5,\quad \mathbb{E}[Y]=0.675",
                r"\mathbb{E}[X]+\mathbb{E}[Y]=1.175",
                r"(0{+}0)(0.200)+(0{+}1)(0.300)+(1{+}0)(0.125)+(1{+}1)(0.375)",
                r"=0.300+0.125+0.750=1.175",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        note = kit.prose(
            r"Both routes agree. The class averages 1.175 marks out of 2 — even though the questions are "
            r"not independent.",
            size=th.SIZE_SMALL, color=self.color, width=12.0,
        )
        col = VGroup(d, note).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        self.place(col, "top")
        with self.narrate(
            "Use the quiz table to find the class's average total score out of 2. "
            "The average on question 1 is 0.5, and on question 2 is 0.675. "
            "Add them: 1.175. "
            "Check directly against every cell of the joint table: zero plus one times point three, plus "
            "one times point one two five, plus two times point three seven five, also 1.175. "
            "The two calculations agree, even though the questions are not independent."
        ) as t:
            self.play(d.show(0), run_time=0.9)
            t.wait_until("Add them")
            self.play(d.show(1), run_time=0.8)
            t.wait_until("Check directly")
            self.play(d.show(2), d.show(3), FadeIn(note), run_time=1.5)

    def sum_adds(self):
        self.slide("sum-adds", "Averages add whether or not variables connect",
                   book_section="s-the-idea")
        main = kit.formula(r"\mathbb{E}[X+Y]=\mathbb{E}[X]+\mathbb{E}[Y]")
        bullets = kit.bullets(
            [
                r"True for the quiz questions (dependent).",
                r"True for two friends' commute times that share the same traffic jam.",
                r"Dependence changes how spread out the total is — not what it averages to.",
            ],
            width=12.0, size=th.SIZE_SMALL,
        )
        col = VGroup(main, bullets).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.narrate(
            "One more fact about this table matters more than it looks. "
            "The average of a sum always equals the sum of the averages, whether or not the variables "
            "are connected. "
            "It holds for the quiz questions, which are dependent. "
            "It holds for two friends' commute times that share the same traffic jam. "
            "Independence changes plenty about a joint distribution. It never changes what an average of "
            "a sum adds up to."
        ) as t:
            self.play(Write(main), run_time=1.1)
            t.wait_until("It holds for the quiz")
            self.play(FadeIn(bullets[0]), run_time=0.55)
            t.wait_until("It holds for two")
            self.play(FadeIn(bullets[1]), run_time=0.55)
            t.wait_until("Independence changes")
            self.play(FadeIn(bullets[2]), run_time=0.55)

    def mistakes(self):
        self.slide("mistakes", "Common mistakes", book_section="s-common-mistakes")
        items = kit.bullets(
            [
                r"Dividing by the grand total of 40 for a conditional. Use the row total (20).",
                r"Confusing $P(X{=}1,Y{=}1)=0.375$ with $P(Y{=}1\mid X{=}1)=0.75$.",
                r"Assuming independence instead of multiplying the marginals and comparing.",
                r"Thinking ``averages add'' means everything about a sum adds — spread is different.",
                r"Swapping which variable a row or column belongs to.",
            ],
            size=th.SIZE_SMALL, width=12.4, marker_color=th.BAD, buff=0.3,
        )
        self.place(items, "top-left")
        with self.narrate(
            "Five mistakes come up again and again. "
            "The first is dividing by the grand total when finding a conditional: use the row total. "
            "The second is confusing a joint probability with a conditional one: here they are 0.375 "
            "and 0.75. "
            "The third is assuming independence instead of checking it. "
            "The fourth is thinking that averages adding means everything about a sum adds. "
            "And the fifth is swapping which variable a row or column belongs to."
        ) as t:
            for i, cue in enumerate(["The first is", "The second is", "The third is",
                                     "The fourth is", "And the fifth"]):
                t.wait_until(cue)
                self.play(FadeIn(items[i], shift=RIGHT * 0.15), run_time=0.55)
