"""Chapter 8, school tier: expectation, variance, and the fair-stall game.

Teaches from content/chapters/08-expectation-and-moments/school.md. Numbers
(checked with exact fractions):

- Fair die: E[X] = 21/6 = 3.5; E[X^2] = 91/6 = 15.17; Var(X) = 91/6 - 49/4
  = 35/12 = 2.92; SD = 1.71. Squared deviations 6.25, 2.25, 0.25, 0.25,
  2.25, 6.25 average to 17.5/6 = 2.92.
- Linearity on the die: E[X + 5] = 8.5, E[2X] = 7; Var(X + 5) = 2.92,
  Var(2X) = 4 x 35/12 = 35/3 = 11.67, SD(2X) = 3.42.
- Running mean of 2000 simulated rolls (seed 801): 2.6 after 10, 3.16 after
  100, 3.42 after 1000, 3.47 after 2000.
- Two games with mean 10: always 10 (variance 0), or 0 or 20 with
  probability 1/2 each (variance 100, SD 10).
- Fair stall: X = 14,980 with probability 0.001, -20 with 0.999.
  E[X] = 14.98 - 19.98 = -5; E[X^2] = 224,400.4 + 399.6 = 224,800;
  Var(X) = 224,800 - 25 = 224,775; SD = 474.1.
"""

from manim import *

import kit
from kit import theme as th

FACES = [1, 2, 3, 4, 5, 6]


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "Expectation and moments. What is a random quantity worth on average, and how far does it stray?"
            )
        )
        self.the_stall()
        self.settles()
        self.weighted()
        self.of_a_function()
        self.linearity()
        self.same_mean()
        self.variance()
        self.shift_and_scale()
        self.worked_example()
        self.mistakes()
        self.closing_slide(
            [
                r"$\mathbb{E}[X] = \sum_i x_i\,p(x_i)$: the weighted average, the balance point.",
                r"$\mathbb{E}[aX + b] = a\,\mathbb{E}[X] + b$, whatever the distribution.",
                r"$\operatorname{Var}(X) = \mathbb{E}[X^2] - (\mathbb{E}[X])^2$; the SD is its square root.",
                r"$\operatorname{Var}(aX + b) = a^2 \operatorname{Var}(X)$.",
            ],
            narration=(
                "Here is what to keep. The expectation is a weighted average of the values, the balance point of "
                "the distribution, and it need not be a value X can take. "
                "It is linear: shift or scale the outcomes, and the expectation moves the same way. "
                "The variance is the average squared distance from the mean, and its square root, the standard "
                "deviation, is back in the original units. "
                "A shift leaves the variance alone, and a scale by a multiplies it by a squared. "
                "The next chapter, The standard families, meets the handful of distributions you will see again and again."
            ),
            stepping_up=(
                "The undergraduate lecture extends expectation to continuous variables, adds the moment "
                "generating function, and bounds tails with Markov's and Chebyshev's inequalities."
            ),
            book_section="s-stepping-up",
        )

    # Builders -------------------------------------------------------------

    def weights(self, ax, xs, ps, color=None, half=0.28, opacity=0.4):
        color = color or self.color
        g = VGroup()
        for x, p in zip(xs, ps):
            p0, p1 = ax.c2p(x - half, 0), ax.c2p(x + half, p)
            g.add(Rectangle(width=p1[0] - p0[0], height=p1[1] - p0[1], fill_color=color, fill_opacity=opacity,
                            stroke_color=color, stroke_width=1.5).move_to((p0 + p1) / 2))
        return g

    def fulcrum(self, ax, x, color=None, below_numbers=False):
        # below_numbers sets the pivot under the tick-number row, so it never
        # covers a number when the balance point lands on a numbered tick.
        color = color or th.INK
        tri = Triangle(color=color, fill_color=color, fill_opacity=1, stroke_width=0).scale(0.16)
        tri.next_to(ax.c2p(x, 0), DOWN, buff=0.45 if below_numbers else 0.02)
        return tri

    def bracket(self, ax, centre, half, y, color=None):
        color = color or self.colors[1]
        line = Line(ax.c2p(centre - half, y), ax.c2p(centre + half, y), color=color, stroke_width=3)
        ends = VGroup(*[Line(ax.c2p(v, y) + DOWN * 0.1, ax.c2p(v, y) + UP * 0.1, color=color, stroke_width=3)
                        for v in (centre - half, centre + half)])
        return VGroup(line, ends)

    # Slides ---------------------------------------------------------------

    def the_stall(self):
        self.slide("the-stall", "Is the game worth playing?", book_section="s-the-idea")
        cards = VGroup()
        for i in range(1000):
            r, c = divmod(i, 40)
            cards.add(Dot([c * 0.16, -r * 0.16, 0], radius=0.052, color=th.INK_4, fill_opacity=0.55))
        winner = Dot(cards[517].get_center(), radius=0.1, color=self.colors[1])
        facts = VGroup(
            kit.label("Ticket: ₹20", size=th.SIZE_BODY, color=th.INK_2),
            kit.label("Prize: ₹15,000", size=th.SIZE_BODY, color=th.INK_2),
            kit.label("1 winning card in 1,000", size=th.SIZE_BODY, color=self.colors[1]),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        q = kit.prose(r"\textit{Somebody has to win it. Should it be you?}", size=th.SIZE_SMALL, color=th.INK_3,
                      width=4.6)
        right = VGroup(facts, q).arrange(DOWN, buff=0.6, aligned_edge=LEFT)
        row = VGroup(cards, right).arrange(RIGHT, buff=0.9)
        self.place(row)
        winner.move_to(cards[517])
        with self.narrate(
            "A stall at a school fair charges 20 rupees to play a game. "
            "You pick a card from a shuffled deck of a thousand. "
            "One card is the winner, and it pays fifteen thousand rupees. "
            "A few hand over their pocket money, because somebody has to win, so why not them? "
            "This lecture gives you a way to decide, before you play, whether the game is worth it."
        ) as t:
            t.wait_until("You pick a card")
            self.play(LaggedStart(*[FadeIn(d) for d in cards], lag_ratio=0.001), FadeIn(facts[0]), run_time=1.6)
            t.wait_until("One card is")
            self.play(FadeIn(winner, scale=2), FadeIn(facts[1]), FadeIn(facts[2]), run_time=0.9)
            t.wait_until("A few hand")
            self.play(FadeIn(q), run_time=0.8)

    def settles(self):
        self.slide("settles", "The value an average settles towards", book_section="s-the-idea")
        n = 2000
        rolls = kit.rng(801).integers(1, 7, n)
        run = np.cumsum(rolls) / np.arange(1, n + 1)
        ax = kit.axes([0, n, 250], [1, 6, 1], width=9.6, height=3.8, x_numbers=[0, 500, 1000, 1500, 2000],
                      y_numbers=[1, 2, 3, 4, 5, 6], x_label=r"\text{rolls}")
        target = DashedLine(ax.c2p(0, 3.5), ax.c2p(n, 3.5), color=self.colors[1], stroke_width=2.5)
        tl = kit.math_label(r"3.5", size=th.SIZE_LABEL, color=self.colors[1]).next_to(ax.c2p(n, 3.5), RIGHT, 0.12)
        path = VMobject(color=self.color, stroke_width=3)
        path.set_points_as_corners([ax.c2p(i + 1, run[i]) for i in range(n)])
        yl = kit.label("average so far", size=th.SIZE_LABEL - 2, color=th.INK_3)
        yl.next_to(ax.c2p(0, 6), UP, 0.15).align_to(ax, LEFT)
        plot = VGroup(ax, target, tl, path, yl)
        self.place(plot)
        with self.narrate(
            "Every random outcome that pays out a number has a value it settles towards, if you could watch it "
            "happen over and over. "
            "Roll a fair die, and keep a running average of the faces. "
            "After a thousand rolls it sits close to 3.5, and it stays there. "
            "That settling value is the expectation of the random variable, written E of X."
        ) as t:
            self.play(Create(ax), FadeIn(yl), run_time=0.8)
            t.wait_until("Roll a fair die")
            self.play(Create(path), run_time=t.until("That settling") + 0.3, rate_func=lambda s: s ** 0.5)
            t.wait_until("That settling")
            self.play(Create(target), FadeIn(tl), run_time=0.8)

    def weighted(self):
        self.slide("weighted", "A weighted average, and a balance point", book_section="s-the-idea")
        ax = kit.axes([0, 7, 1], [0, 0.3, 0.1], width=7.0, height=2.8, show_y_axis=False, x_numbers=FACES)
        bars = self.weights(ax, FACES, [1 / 6] * 6)
        tags = VGroup(*[kit.math_label(r"\tfrac16", size=th.SIZE_LABEL - 2, color=self.color)
                        .next_to(b, UP, 0.08) for b in bars])
        x = ValueTracker(1.0)
        pivot = always_redraw(lambda: self.fulcrum(ax, x.get_value()))
        plot = VGroup(ax, bars, tags)
        f = kit.formula(r"\mathbb{E}[X] = \sum_{i=1}^{k} x_i\, p(x_i)", size=th.SIZE_MATH_SMALL)
        d = kit.formula(r"= \frac{1 + 2 + 3 + 4 + 5 + 6}{6} = 3.5", size=th.SIZE_MATH_SMALL, color=self.color)
        n = kit.prose(r"No roll ever shows $3.5$. The expectation is where the average of many rolls settles.",
                      size=th.SIZE_SMALL, color=th.INK_3, width=4.6)
        right = VGroup(f, d, n).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.6)
        self.place(row)
        mark = kit.math_label(r"3.5", size=th.SIZE_LABEL, color=th.INK).next_to(ax.c2p(3.5, 0), DOWN, 0.5)
        with self.narrate(
            "The expectation weights each value by how often it happens. "
            "Multiply each value by its probability, and add. "
            "This is an average, but a weighted one: outcomes that happen more often pull the total towards "
            "themselves. "
            "Think of the probabilities as weights on a beam. The expectation is the point where the beam "
            "balances. "
            "For a fair die every face weighs one sixth, and the balance point is 3.5. "
            "No roll ever shows 3.5. It is where the average of many rolls settles."
        ) as t:
            self.play(Create(ax), LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.1), run_time=1.2)
            t.wait_until("Multiply each")
            self.play(Write(f), FadeIn(tags), run_time=1.2)
            t.wait_until("Think of the")
            self.add(pivot)
            self.play(FadeIn(pivot), run_time=0.4)
            self.play(x.animate.set_value(5.5), run_time=1.2)
            t.wait_until("For a fair die")
            self.play(x.animate.set_value(3.5), run_time=1.2)
            self.play(Write(d), FadeIn(mark), run_time=1.2)
            t.wait_until("No roll ever")
            self.play(FadeIn(n), run_time=0.8)

    def of_a_function(self):
        self.slide("of-a-function", "The expectation of a function of X", book_section="s-the-idea")
        f = kit.formula(r"\mathbb{E}[g(X)] = \sum_{i=1}^{k} g(x_i)\, p(x_i)", size=th.SIZE_MATH_SMALL)
        d = kit.formula(r"\mathbb{E}[X^2] = \frac{1 + 4 + 9 + 16 + 25 + 36}{6} = \frac{91}{6} \approx 15.17",
                        size=th.SIZE_MATH_SMALL, color=self.color)
        ax = kit.axes([0, 37, 1], [0, 0.25, 0.1], width=11.6, height=2.0, show_y_axis=False,
                      x_numbers=[0, 5, 10, 15, 20, 25, 30, 35])
        start = self.weights(ax, FACES, [1 / 6] * 6, half=0.3)
        room = self.fulcrum(ax, 3.5, below_numbers=True).set_opacity(0)  # reserves space for the pivot
        col = VGroup(f, VGroup(ax, start, room), d).arrange(DOWN, buff=0.5)
        self.place(col)
        heads = VGroup(*[kit.math_label(rf"{v}^2", size=th.SIZE_LABEL - 2, color=self.colors[1])
                         .next_to(ax.c2p(v * v, 1 / 6), UP, 0.1) for v in FACES])
        x = ValueTracker(3.5)
        pivot = always_redraw(lambda: self.fulcrum(ax, x.get_value(), below_numbers=True))
        end = self.weights(ax, [v * v for v in FACES], [1 / 6] * 6, half=0.3)
        with self.narrate(
            "You can also ask for the expectation of something computed from X, such as its square, or the "
            "payout of a game that depends on X. "
            "Keep the same weights, and average the new values instead. "
            "For the die, square each face. The values move out to 1, 4, 9, and up to 36, but each still "
            "weighs one sixth. "
            "The new balance point is 91 over 6, about 15.17."
        ) as t:
            self.play(Create(ax), FadeIn(start), run_time=0.8)
            self.add(pivot)
            self.play(FadeIn(pivot), run_time=0.4)
            t.wait_until("Keep the same")
            self.play(Write(f), run_time=1.2)
            t.wait_until("For the die")
            self.play(Transform(start, end), FadeIn(heads), x.animate.set_value(91 / 6), run_time=2.4)
            t.wait_until("The new balance")
            self.play(Write(d), run_time=1.4)

    def linearity(self):
        self.slide("linearity", "Shift or scale the outcomes, and E moves the same way", book_section="s-the-idea")
        ax = kit.axes([0, 13, 1], [0, 0.25, 0.1], width=9.2, height=2.3, show_y_axis=False,
                      x_numbers=list(range(0, 14)))
        ghost = self.weights(ax, FACES, [1 / 6] * 6, color=th.INK_4, opacity=0.12)
        f = kit.formula(r"\mathbb{E}[aX + b] = a\,\mathbb{E}[X] + b", size=th.SIZE_MATH_SMALL)
        e1 = kit.formula(r"\mathbb{E}[X + 5] = 3.5 + 5 = 8.5", size=th.SIZE_MATH_SMALL, color=self.color)
        e2 = kit.formula(r"\mathbb{E}[2X] = 2 \times 3.5 = 7", size=th.SIZE_MATH_SMALL, color=self.colors[1])
        eqs = VGroup(e1, e2).arrange(RIGHT, buff=1.0)
        note = kit.prose(r"This is \textbf{linearity}. It holds whatever the shape of the distribution of $X$.",
                         size=th.SIZE_SMALL, color=th.INK_3, width=None)
        room = self.fulcrum(ax, 3.5, below_numbers=True).set_opacity(0)  # reserves space for the pivot
        col = VGroup(f, VGroup(ax, ghost, room), eqs, note).arrange(DOWN, buff=0.45)
        self.place(col)
        bars = self.weights(ax, FACES, [1 / 6] * 6)
        shifted = self.weights(ax, [v + 5 for v in FACES], [1 / 6] * 6)
        doubled = self.weights(ax, [2 * v for v in FACES], [1 / 6] * 6, color=self.colors[1])
        x = ValueTracker(3.5)
        pivot = always_redraw(lambda: self.fulcrum(ax, x.get_value(), below_numbers=True))
        with self.narrate(
            "Expectation obeys one rule that makes it easy to work with. "
            "Say a game pays you the face of a die, in rupees, so the expected prize is 3.5. "
            "Add a bonus of 5 rupees to every prize. Every weight slides 5 to the right, and so does the balance "
            "point, to 8.5. "
            "Double every prize instead, and the balance point doubles, to 7. "
            "In general, the expectation of a X plus b is a times the expectation of X, plus b. "
            "This is linearity, and it holds whatever the shape of the distribution."
        ) as t:
            self.play(Create(ax), FadeIn(ghost), FadeIn(bars), run_time=0.8)
            t.wait_until("Say a game")
            self.add(pivot)
            self.play(FadeIn(pivot), run_time=0.4)
            t.wait_until("Add a bonus")
            self.play(Transform(bars, shifted), x.animate.set_value(8.5), run_time=1.6)
            self.play(FadeIn(e1), run_time=0.6)
            t.wait_until("Double every")
            self.play(Transform(bars, doubled), x.animate.set_value(7), run_time=1.6)
            self.play(FadeIn(e2), run_time=0.6)
            t.wait_until("In general")
            self.play(Write(f), run_time=1.2)
            t.wait_until("This is linearity")
            self.play(FadeIn(note), run_time=0.7)

    def same_mean(self):
        self.slide("same-mean", "Same average, different games", book_section="s-the-idea")
        axes, groups = VGroup(), VGroup()
        specs = [("Game A: always ₹10", [10], [1.0]), ("Game B: ₹0 or ₹20, half each", [0, 20], [0.5, 0.5])]
        for i, (name, xs, ps) in enumerate(specs):
            ax = kit.axes([-2, 22, 2], [0, 1.1, 0.5], width=5.2, height=2.6, show_y_axis=False,
                          x_numbers=[0, 10, 20])
            color = self.color if i == 0 else self.colors[1]
            b = self.weights(ax, xs, ps, color=color, half=0.6)
            h = kit.label(name, size=th.SIZE_LABEL, color=color, weight=SEMIBOLD)
            piv = self.fulcrum(ax, 10, below_numbers=True)
            groups.add(VGroup(h, VGroup(ax, b, piv)).arrange(DOWN, buff=0.3))
            axes.add(ax)
        groups.arrange(RIGHT, buff=0.9, aligned_edge=UP)
        note = kit.prose(r"Both have $\mathbb{E}[X] = 10$. You need a second number: how far a typical outcome "
                         r"sits from the expectation.", size=th.SIZE_SMALL, color=th.INK_2, width=11.5)
        col = VGroup(groups, note).arrange(DOWN, buff=0.6)
        self.place(col)
        axb = axes[1]
        arrows = VGroup(
            Arrow(axb.c2p(10, 0.75), axb.c2p(0, 0.75), buff=0, color=th.INK_3, stroke_width=3, tip_length=0.16),
            Arrow(axb.c2p(10, 0.75), axb.c2p(20, 0.75), buff=0, color=th.INK_3, stroke_width=3, tip_length=0.16),
        )
        dl = kit.math_label(r"\pm 10", size=th.SIZE_LABEL, color=th.INK_3).next_to(arrows, UP, 0.1)
        with self.narrate(
            "Two games can share the same expected winnings and feel completely different to play. "
            "Game A always pays 10 rupees. "
            "Game B pays nothing or 20 rupees, with even chances. "
            "Both balance at 10. "
            "But Game A is predictable, and Game B swings 10 rupees either way on every play. "
            "You need a second number: one that measures how far a typical outcome sits from the expectation."
        ) as t:
            t.wait_until("Game A always")
            self.play(FadeIn(groups[0]), run_time=0.9)
            t.wait_until("Game B pays")
            self.play(FadeIn(groups[1]), run_time=0.9)
            t.wait_until("But Game A")
            self.play(GrowArrow(arrows[0]), GrowArrow(arrows[1]), FadeIn(dl), run_time=1.0)
            t.wait_until("You need a second")
            self.play(FadeIn(note), run_time=0.8)

    def variance(self):
        self.slide("variance", "Variance: the average squared distance", book_section="s-the-formulas-you-need")
        ax = kit.axes([0.5, 6.5, 1], [0, 1, 1], width=6.4, height=0.6, show_y_axis=False, x_numbers=FACES)
        dots = VGroup(*[Dot(ax.c2p(v, 0), radius=0.08, color=self.color) for v in FACES])
        piv = self.fulcrum(ax, 3.5)
        unit = ax.x_axis.get_unit_size()
        arrows = VGroup(*[Arrow(ax.c2p(3.5, 0.55), ax.c2p(v, 0.55), buff=0, color=self.colors[1], stroke_width=3,
                                tip_length=0.12, max_tip_length_to_length_ratio=0.4) for v in FACES])
        squares = VGroup()
        for v in FACES:
            s = abs(v - 3.5) * unit * 0.62
            squares.add(Square(s, fill_color=self.colors[1], fill_opacity=0.25, stroke_color=self.colors[1],
                               stroke_width=2))
        squares.arrange(RIGHT, buff=0.3, aligned_edge=DOWN)
        areas = VGroup(*[kit.math_label(f"{(v - 3.5) ** 2:g}", size=th.SIZE_LABEL - 2, color=th.INK_2)
                         .next_to(sq, DOWN, 0.1) for v, sq in zip(FACES, squares)])
        left = VGroup(VGroup(ax, dots, piv, arrows), VGroup(squares, areas)).arrange(DOWN, buff=0.7)
        d = kit.Derivation(
            [
                r"\operatorname{Var}(X) &= \mathbb{E}\!\left[(X - \mathbb{E}[X])^2\right] = \frac{17.5}{6}",
                r"&= \mathbb{E}[X^2] - (\mathbb{E}[X])^2",
                r"&= \frac{91}{6} - 3.5^2 = \frac{35}{12} \approx 2.92",
                r"\operatorname{SD}(X) &= \sqrt{\operatorname{Var}(X)} \approx 1.71",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        row = VGroup(left, d).arrange(RIGHT, buff=0.7)
        self.place(row)
        with self.narrate(
            "Take each value's distance from the expectation. "
            "For the die these distances run from minus 2.5 to plus 2.5, and on average they cancel to zero. "
            "So square them first. Squaring stops the positive and negative distances cancelling. "
            "Each squared distance is the area of a square. "
            "Their average is the variance: 17.5 over 6, about 2.92. "
            "Expanding the square gives a faster formula: the expectation of X squared, minus the square of the "
            "expectation. That is 91 over 6 minus 3.5 squared, the same 2.92. "
            "Variance is in squared units, so take its square root, the standard deviation: about 1.71."
        ) as t:
            self.play(Create(ax), FadeIn(dots), FadeIn(piv), run_time=0.8)
            t.wait_until("For the die")
            self.play(LaggedStart(*[GrowArrow(a) for a in arrows], lag_ratio=0.1), run_time=1.2)
            t.wait_until("Each squared distance")
            self.play(LaggedStart(*[TransformFromCopy(a, s) for a, s in zip(arrows, squares)], lag_ratio=0.1),
                      FadeIn(areas), run_time=1.6)
            t.wait_until("Their average")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("Expanding the square")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("That is 91")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("Variance is in")
            self.play(d.show(3), run_time=1.0)

    def shift_and_scale(self):
        self.slide("shift-and-scale", "A shift moves nothing; a scale is squared",
                   book_section="s-the-formulas-you-need")
        ax = kit.axes([0, 13, 1], [0, 0.3, 0.1], width=9.2, height=2.5, show_y_axis=False,
                      x_numbers=list(range(0, 14)))
        ghost = self.weights(ax, FACES, [1 / 6] * 6, color=th.INK_4, opacity=0.12)
        f = kit.formula(r"\operatorname{Var}(aX + b) = a^2 \operatorname{Var}(X)", size=th.SIZE_MATH_SMALL)
        e1 = kit.formula(r"\operatorname{Var}(X + 5) \approx 2.92", size=th.SIZE_MATH_SMALL, color=self.color)
        e2 = kit.formula(r"\operatorname{Var}(2X) = 4 \times \tfrac{35}{12} = \tfrac{35}{3} \approx 11.67",
                         size=th.SIZE_MATH_SMALL, color=self.colors[1])
        eqs = VGroup(e1, e2).arrange(DOWN, buff=0.28, aligned_edge=LEFT)
        col = VGroup(f, VGroup(ax, ghost), eqs).arrange(DOWN, buff=0.5)
        self.place(col)
        sd = 1.7078
        bars = self.weights(ax, FACES, [1 / 6] * 6)
        shifted = self.weights(ax, [v + 5 for v in FACES], [1 / 6] * 6)
        doubled = self.weights(ax, [2 * v for v in FACES], [1 / 6] * 6, color=self.colors[1])
        c, h = ValueTracker(3.5), ValueTracker(sd)
        br = always_redraw(lambda: self.bracket(ax, c.get_value(), h.get_value(), 0.24, color=th.INK_3))
        bl = always_redraw(lambda: kit.math_label(rf"\pm {h.get_value():.2f}", size=th.SIZE_LABEL, color=th.INK_3)
                           .next_to(ax.c2p(c.get_value(), 0.24), UP, 0.12))
        with self.narrate(
            "Now the spread. Mark one standard deviation either side of the centre. "
            "Add 5 to every outcome, and the whole picture slides along. "
            "Every distance from the centre is unchanged, so the variance is unchanged. "
            "Double every outcome, and every distance doubles. "
            "Variance is a squared quantity, so it goes up four times, to about 11.67. "
            "In general, the variance of a X plus b is a squared times the variance of X. The b vanishes "
            "entirely."
        ) as t:
            self.play(Create(ax), FadeIn(ghost), FadeIn(bars), run_time=0.8)
            self.add(br, bl)
            self.play(FadeIn(br), FadeIn(bl), run_time=0.5)
            t.wait_until("Add 5 to every")
            self.play(Transform(bars, shifted), c.animate.set_value(8.5), run_time=1.6)
            t.wait_until("Every distance")
            self.play(FadeIn(e1), run_time=0.6)
            t.wait_until("Double every")
            self.play(Transform(bars, doubled), c.animate.set_value(7), h.animate.set_value(2 * sd), run_time=1.6)
            t.wait_until("Variance is a squared")
            self.play(FadeIn(e2), run_time=0.6)
            t.wait_until("In general")
            self.play(Write(f), run_time=1.2)

    def worked_example(self):
        self.slide("worked-example", "The fair-stall game, worked", book_section="s-a-worked-example")
        d = kit.Derivation(
            [
                r"\mathbb{E}[X] &= 14{,}980(0.001) + (-20)(0.999) = -5",
                r"\mathbb{E}[X^2] &= 14{,}980^2(0.001) + 20^2(0.999) = 224{,}800",
                r"\operatorname{Var}(X) &= 224{,}800 - (-5)^2 = 224{,}775",
                r"\operatorname{SD}(X) &= \sqrt{224{,}775} \approx 474",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        setup = kit.prose(r"$X$ = winnings minus the ticket, in rupees.", size=th.SIZE_SMALL, color=th.INK_2,
                          width=None)
        lose = kit.prose(r"$-20$ with probability $0.999$", size=th.SIZE_BODY, color=self.colors[1], width=None)
        win = kit.prose(r"$14{,}980$ with probability $0.001$", size=th.SIZE_BODY, color=self.colors[1], width=None)
        outcomes = VGroup(lose, win).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        mean = kit.formula(r"\mathbb{E}[X] = -5", size=th.SIZE_MATH_SMALL, color=self.color)
        pic = VGroup(outcomes, mean).arrange(RIGHT, buff=1.1, aligned_edge=DOWN)
        col = VGroup(setup, d, pic).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Back to the stall. Let X be your winnings minus the 20 rupee ticket. "
            "You net fourteen thousand nine hundred and eighty rupees with probability one in a thousand, and lose "
            "20 otherwise. "
            "The expectation is minus 5. "
            "The expectation of X squared is two hundred and twenty-four thousand eight hundred. "
            "Subtract 5 squared for the variance, and take the square root: the standard deviation is about "
            "474 rupees. "
            "Someone who buys many tickets loses about 5 rupees a ticket on average. "
            "Yet any single ticket swings enormously around that average."
        ) as t:
            self.play(FadeIn(setup), run_time=0.8)
            t.wait_until("You net")
            self.play(FadeIn(lose), FadeIn(win), run_time=1.0)
            t.wait_until("The expectation is minus")
            self.play(d.show(0), FadeIn(mean), run_time=1.0)
            t.wait_until("The expectation of X squared")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("Subtract 5 squared")
            self.play(d.show(2), run_time=0.9)
            self.play(d.show(3), run_time=0.9)
            t.wait_until("Yet any single")
            self.play(Indicate(win, color=self.colors[1], scale_factor=1.4), run_time=0.6)

    def mistakes(self):
        self.slide("mistakes", "Common mistakes", book_section="s-common-mistakes")
        items = kit.bullets(
            [
                r"Treating the expectation as the most likely outcome. $X$ is never $-5$.",
                r"Averaging the outcomes without their probabilities: losing is 999 times more likely.",
                r"Calling a game fair because the prize sounds large. Fair means expected payout equals the price.",
                r"Computing $(\mathbb{E}[X])^2 - \mathbb{E}[X^2]$. A negative variance means the order ran backwards.",
                r"Forgetting that variance is in squared units. Only the SD, about 474, is in rupees.",
            ],
            size=th.SIZE_SMALL,
            width=12.4,
            marker_color=th.BAD,
            buff=0.34,
        )
        self.place(items, "top-left")
        with self.narrate(
            "Five mistakes come up again and again. "
            "The first is treating the expectation as the most likely outcome. X is never minus 5. "
            "The second is averaging the two outcomes without their probabilities. "
            "The third is calling a game fair because the prize sounds large. It is fair only if the expected "
            "payout equals the ticket price. "
            "The fourth is subtracting in the wrong order. Variance cannot be negative. "
            "And the fifth is forgetting that variance is in squared units. Only the standard deviation is back "
            "in rupees."
        ) as t:
            for i, cue in enumerate(["The first", "The second", "The third", "The fourth", "And the fifth"]):
                t.wait_until(cue)
                self.play(FadeIn(items[i], shift=RIGHT * 0.15), run_time=0.6)
