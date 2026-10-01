"""Chapter 7, undergraduate tier: the random variable as a function, and F.

Teaches from content/chapters/07-random-variables/undergrad.md. Numbers
(checked with exact fractions, numpy, and scipy):

- Dice: P(X <= 4) = 6/36 = 1/6 from the six pairs (1,1), (1,2), (2,1),
  (1,3), (2,2), (3,1); F(7) = 21/36 = 7/12; the jump at 7 is 6/36.
- Recovering f: F(x) = 1 - exp(-x) has F'(x) = exp(-x).
- Rainfall (an added illustration of the tier's formula): p0 = 0.6 and G the
  Exponential cdf with mean 5 mm, so F jumps by 0.6 at 0.
- Probability integral transform: P(F(X) <= u) = u; the 24 Exponential(1)
  draws (seed 7029, max 2.80) map to F(X) values falling 4/8/6/6 by quartile
  of (0, 1), roughly even.
- cdf method, X ~ Uniform(0, 1), Y = X^2: F_Y(y) = sqrt(y), f_Y(y) =
  1/(2 sqrt(y)) on (0, 1). With X ~ Uniform(-1, 1), the two branches give
  2 x (1/2) x 1/(2 sqrt(y)) = 1/(2 sqrt(y)); one branch alone gives
  1/(4 sqrt(y)), half the answer.
- Worked example: the tier's code, default_rng(seed=0).uniform(size=6), with
  u and x = -ln(1-u)/2 each printed to three decimals (x from the unrounded
  u): 0.637→0.507, 0.270→0.157, 0.041→0.021, 0.017→0.008, 0.813→0.839,
  0.913→1.220. The 5000-draw
  histogram (seed 703) matches 2 exp(-2x).
"""

from manim import *

import kit
from kit import theme as th

COUNTS = {s: 6 - abs(s - 7) for s in range(2, 13)}
U6 = [0.637, 0.270, 0.041, 0.017, 0.813, 0.913]  # default_rng(seed=0).uniform(size=6), rounded
X6 = [0.507, 0.157, 0.021, 0.008, 0.839, 1.220]  # -ln(1-u)/2 from the unrounded u, rounded (as the tier prints)


def cum(s: float) -> float:
    return sum(COUNTS[t] for t in range(2, 13) if t <= s) / 36


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "Random variables, as functions. How do you turn an uncertain outcome into a number you can "
                "calculate with?"
            )
        )
        self.two_recipes()
        self.a_function()
        self.properties()
        self.recover()
        self.mixed()
        self.integral_transform()
        self.cdf_method()
        self.change_of_variables()
        self.many_to_one()
        self.assumptions()
        self.worked_example()
        self.many_draws()
        self.closing_slide(
            [
                r"A random variable is a function from outcomes to real numbers.",
                r"$F$ is non-decreasing, right-continuous, with limits $0$ and $1$.",
                r"Jumps of $F$ give $p(x)$; its slope gives $f(x)$; mixtures need both.",
                r"For continuous $X$, $F(X) \sim$ Uniform$(0,1)$, and $F^{-1}(U)$ samples $X$.",
            ],
            narration=(
                "Here is what to keep. A random variable is a function from outcomes to real numbers, and "
                "everything else is a statement about the distribution it induces. "
                "Every distribution function is non-decreasing and right-continuous, with limits 0 and 1. "
                "Its jumps give the mass function, its slope gives the density, and a mixed distribution "
                "needs both. "
                "For continuous X, F of X is uniform, so F inverse of a uniform draw samples X. "
                "The next chapter, Expectation and moments, asks what a random variable is worth on average, and how far it strays."
            ),
            stepping_up=(
                "The postgraduate lecture makes a random variable a measurable map, shows that mass functions "
                "and densities are one object, and meets a third kind of distribution: singular continuous."
            ),
            book_section="s-stepping-up",
        )

    # Builders -------------------------------------------------------------

    def staircase(self, ax, color=None, open_dots=True):
        """Dice F with closed dots on top of each jump and open dots below."""
        color = color or self.color
        flats, closed, opened = VGroup(), VGroup(), VGroup()
        flats.add(Line(ax.c2p(ax.x_range[0], 0), ax.c2p(2, 0), color=color, stroke_width=th.STROKE_CURVE))
        for s in range(2, 13):
            lo, hi = cum(s - 1), cum(s)
            end = s + 1 if s < 12 else ax.x_range[1]
            flats.add(Line(ax.c2p(s, hi), ax.c2p(end, hi), color=color, stroke_width=th.STROKE_CURVE))
            closed.add(Dot(ax.c2p(s, hi), radius=0.055, color=color))
            opened.add(Circle(radius=0.055, color=color, stroke_width=2.5, fill_color=th.CANVAS,
                              fill_opacity=1).move_to(ax.c2p(s, lo)))
        return flats, closed, opened

    @staticmethod
    def y_ticks(ax, values, texs, size=th.SIZE_LABEL - 2):
        return VGroup(*[kit.math_label(t, size=size, color=th.INK_3).next_to(ax.c2p(ax.x_range[0], v), LEFT, 0.14)
                        for v, t in zip(values, texs)])

    # Slides ---------------------------------------------------------------

    def two_recipes(self):
        self.slide("two-recipes", "Two recipes, three open questions", book_section="s-what-you-already-know")
        cards = VGroup(
            kit.callout("note", kit.formula(r"p(x) \ge 0,\quad \sum_x p(x) = 1", size=th.SIZE_MATH_SMALL),
                        self.tier, title="Discrete", width=5.9),
            kit.callout("note", kit.formula(r"f(x) \ge 0,\quad \int f(x)\,dx = 1", size=th.SIZE_MATH_SMALL),
                        self.tier, title="Continuous", width=5.9),
        ).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        head = kit.label("What the recipes leave open", size=th.SIZE_LABEL, color=self.color, weight=SEMIBOLD)
        qs = kit.bullets(
            [
                r"Why should discrete and continuous be the only two cases?",
                r"What describes a measurement that is part discrete, part continuous?",
                r"How do you find the distribution of $g(X)$ from that of $X$?",
            ],
            size=th.SIZE_BODY,
            width=12.0,
            marker_color=self.color,
        )
        col = VGroup(cards, VGroup(head, qs).arrange(DOWN, buff=0.3, aligned_edge=LEFT)).arrange(
            DOWN, buff=0.6, aligned_edge=LEFT)
        self.place(col, "top")
        with self.narrate(
            "The school lecture gave two separate recipes. "
            "Sum a mass function for a discrete variable, or take the area under a density for a continuous one. "
            "That leaves three questions open. "
            "Why should those be the only two cases? "
            "What describes a measurement that is partly discrete and partly continuous? "
            "And how do you find the distribution of a new variable built from an old one? "
            "This lecture answers the last two from one object, the distribution function; the first waits for the postgraduate lecture."
        ) as t:
            t.wait_until("Sum a mass")
            self.play(FadeIn(cards[0], shift=UP * 0.1), run_time=0.7)
            self.play(FadeIn(cards[1], shift=UP * 0.1), run_time=0.7)
            t.wait_until("That leaves")
            self.play(FadeIn(head), run_time=0.5)
            for i, cue in enumerate(["Why should", "What describes", "And how do you"]):
                t.wait_until(cue)
                self.play(FadeIn(qs[i], shift=RIGHT * 0.15), run_time=0.6)

    def a_function(self):
        self.slide("a-function", "A random variable is a function", book_section="s-the-random-variable-as-a-function")
        cell = 0.42
        cells = VGroup()
        for r in range(6):
            for c in range(6):
                sq = Square(cell, stroke_color=th.RULE_STRONG, stroke_width=1.5, fill_color=th.RAISE, fill_opacity=1)
                sq.move_to([c * cell, -r * cell, 0])
                sq.pair = (r + 1, c + 1)
                cells.add(sq)
        omega = kit.label("Outcomes: 36 pairs of faces", size=th.SIZE_LABEL, color=th.INK_3)
        omega.next_to(cells, UP, buff=0.25)
        line = NumberLine(x_range=[1, 13, 1], length=6.4, color=th.INK_3, stroke_width=th.STROKE_AXIS,
                          include_numbers=False)
        nums = VGroup(*[kit.math_label(str(v), size=th.SIZE_LABEL - 2, color=th.INK_3).next_to(line.n2p(v), DOWN, 0.16)
                        for v in range(2, 13)])
        rline = kit.label("Real numbers", size=th.SIZE_LABEL, color=th.INK_3)
        rline.next_to(line, RIGHT, buff=0.2)
        seg = Line(line.n2p(1), line.n2p(4), color=self.color, stroke_width=8)
        seg_tag = kit.math_label(r"A = (-\infty, 4]", size=th.SIZE_LABEL, color=self.color)
        seg_tag.next_to(nums, DOWN, buff=0.15).align_to(line, LEFT)
        right = VGroup(rline, line, nums, seg, seg_tag)
        count = kit.math_label(r"P(X \le 4) = \tfrac{6}{36}", size=th.SIZE_LABEL, color=self.color)
        count.next_to(cells, DOWN, buff=0.18)
        left = VGroup(omega, cells, count)
        top = VGroup(left, right).arrange(RIGHT, buff=1.2)
        # The line sits below the grid, so every arrow arrives from above and
        # crosses no label.
        right.shift(UP * (cells.get_bottom()[1] - 0.45 - line.get_center()[1]))
        f1 = kit.formula(r"P(X \in A) = P(\text{outcomes that } X \text{ sends into } A)", size=th.SIZE_MATH_SMALL)
        f2 = kit.prose(r"The distribution function is the case $A = (-\infty, x]$: \ $F(x) = P(X \le x)$.",
                       size=th.SIZE_SMALL, color=th.INK_2, width=None)
        col = VGroup(top, f1, f2).arrange(DOWN, buff=0.45)
        self.place(col)
        picks = [(1, 1), (2, 5), (6, 3), (6, 6)]
        arrows = VGroup()
        for a, b in picks:
            sq = cells[6 * (a - 1) + (b - 1)]
            arrows.add(Arrow(sq.get_center(), line.n2p(a + b) + UP * 0.1, buff=0.05, color=self.colors[1],
                             stroke_width=2.5, tip_length=0.14))
        dots = VGroup(*[Dot(sq.get_center(), radius=0.05, color=self.colors[1]) for sq in
                        [cells[6 * (a - 1) + (b - 1)] for a, b in picks]])
        pre = [sq for sq in cells if sum(sq.pair) <= 4]
        with self.narrate(
            "Formally, a random variable is a function from the outcomes of an experiment to the real numbers. "
            "For two dice, the outcomes are the 36 pairs of faces, and X sends each pair to its sum. "
            "The randomness lives entirely in which outcome occurs. "
            "Once it does, X assigns it a number with nothing random left. "
            "You then work with the distribution X induces. "
            "For any set A of real numbers, the chance that X lands in A is the probability of the outcomes "
            "X sends into A. "
            "Take A to be everything up to 4. Six pairs land there, so the probability is 6 in 36. "
            "The distribution function is this with A running up to x."
        ) as t:
            self.play(FadeIn(cells), FadeIn(omega), Create(line), FadeIn(nums), FadeIn(rline), run_time=1.0)
            t.wait_until("For two dice")
            self.play(LaggedStart(*[AnimationGroup(FadeIn(d), Create(a)) for d, a in zip(dots, arrows)],
                                  lag_ratio=0.4), run_time=2.4)
            t.wait_until("For any set A")
            self.play(Write(f1), run_time=1.4)
            t.wait_until("Take A to be")
            self.play(Create(seg), FadeIn(seg_tag), run_time=0.8)
            self.play(*[sq.animate.set_fill(th.tint(self.color, 0.35)) for sq in pre], FadeIn(count), run_time=1.0)
            t.wait_until("The distribution function is")
            self.play(FadeIn(f2), run_time=0.8)

    def properties(self):
        self.slide("properties", "Three properties every F has", book_section="s-properties-of-the-distribution-function")
        ax = kit.axes([0, 14, 1], [0, 1.05, 0.25], width=7.0, height=3.7, x_numbers=[2, 4, 6, 8, 10, 12])
        ylab = self.y_ticks(ax, [0, 0.5, 1], ["0", r"\tfrac12", "1"])
        flats, closed, opened = self.staircase(ax)
        plot = VGroup(ax, ylab, flats, opened, closed)
        items = kit.bullets(
            [
                r"\textbf{Non-decreasing.} $a \le b$ gives $\{X \le a\} \subseteq \{X \le b\}$, so $F(a) \le F(b)$.",
                r"\textbf{Right-continuous.} $F(x) = \lim_{h \to 0^+} F(x + h)$: the events $\{X \le x + 1/n\}$ "
                r"shrink to $\{X \le x\}$.",
                r"\textbf{Limits.} $F \to 0$ as $x \to -\infty$ and $F \to 1$ as $x \to \infty$.",
            ],
            size=th.SIZE_SMALL,
            width=5.3,
            buff=0.35,
        )
        conv = kit.prose(r"Conversely, any function with all three is the $F$ of some random variable.",
                         size=th.SIZE_SMALL, color=self.color, width=5.3)
        right = VGroup(items, conv).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.55)
        self.place(row)
        ga = DashedLine(ax.c2p(4, 0), ax.c2p(4, cum(4)), color=self.colors[1], stroke_width=2)
        gb = DashedLine(ax.c2p(9, 0), ax.c2p(9, cum(9)), color=self.colors[1], stroke_width=2)
        la = kit.math_label("a", size=th.SIZE_LABEL, color=self.colors[1]).next_to(ga, UP, 0.08)
        lb = kit.math_label("b", size=th.SIZE_LABEL, color=self.colors[1]).next_to(gb, UP, 0.08)
        h = ValueTracker(0.95)
        probe = always_redraw(lambda: Dot(ax.c2p(7 + h.get_value(), cum(7)), radius=0.07, color=self.colors[2]))
        ring = Circle(radius=0.13, color=self.colors[2], stroke_width=3).move_to(ax.c2p(7, cum(7)))
        ends = VGroup(
            kit.math_label(r"\to 0", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax.c2p(1.0, 0), UP, 0.12),
            kit.math_label(r"\to 1", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax.c2p(13.3, 1), DOWN, 0.14),
        )
        with self.narrate(
            "Three properties hold for every distribution function, and each follows from the axioms of "
            "probability alone. "
            "First, F never decreases. If a is at most b, the event that X is at most a sits inside the event "
            "that X is at most b. "
            "Second, F is right-continuous. "
            "Approach any point from the right, and F arrives at its value there, because the events X at most "
            "x plus 1 over n shrink down to the event X at most x. "
            "At a jump, F takes the upper value, the closed dot. "
            "Third, F tends to 0 far to the left and to 1 far to the right. "
            "And the converse holds: any function with these three properties is the distribution function of "
            "some random variable."
        ) as t:
            self.play(Create(ax), FadeIn(ylab), Create(flats), FadeIn(opened), FadeIn(closed), run_time=1.4)
            t.wait_until("First, F never")
            self.play(FadeIn(items[0], shift=RIGHT * 0.15), Create(ga), Create(gb), FadeIn(la), FadeIn(lb),
                      run_time=1.0)
            t.wait_until("Second, F is")
            self.play(FadeIn(items[1], shift=RIGHT * 0.15), run_time=0.7)
            t.wait_until("Approach any point")
            self.add(probe)
            self.play(FadeIn(probe), run_time=0.3)
            self.play(h.animate.set_value(0.0), run_time=2.6, rate_func=smooth)
            t.wait_until("At a jump")
            self.play(Create(ring), run_time=0.6)
            t.wait_until("Third, F tends")
            self.play(FadeIn(items[2], shift=RIGHT * 0.15), FadeIn(ends), run_time=0.8)
            t.wait_until("And the converse")
            self.play(FadeIn(conv), run_time=0.8)

    def recover(self):
        self.slide("recover", "Jumps give the mass, slopes give the density",
                   book_section="s-recovering-the-pmf-and-the-density-from-f")
        left_ax = kit.axes([4, 10, 1], [0, 1.0, 0.25], width=4.6, height=3.4, x_numbers=[5, 6, 7, 8, 9])
        flats, closed, opened = VGroup(), VGroup(), VGroup()
        for s in range(5, 10):
            end = s + 1 if s < 9 else 10
            flats.add(Line(left_ax.c2p(s, cum(s)), left_ax.c2p(end, cum(s)), color=self.color,
                           stroke_width=th.STROKE_CURVE))
            closed.add(Dot(left_ax.c2p(s, cum(s)), radius=0.055, color=self.color))
            opened.add(Circle(radius=0.055, color=self.color, stroke_width=2.5, fill_color=th.CANVAS,
                              fill_opacity=1).move_to(left_ax.c2p(s, cum(s - 1))))
        flats.add(Line(left_ax.c2p(4, cum(4)), left_ax.c2p(5, cum(4)), color=self.color, stroke_width=th.STROKE_CURVE))
        jump = Line(left_ax.c2p(7, cum(6)), left_ax.c2p(7, cum(7)), color=self.colors[1], stroke_width=6)
        brace = Brace(jump, LEFT, color=self.colors[1], buff=0.1)
        btag = kit.math_label(r"\tfrac{6}{36}", size=th.SIZE_LABEL, color=self.colors[1]).next_to(brace, LEFT, 0.08)
        lf = kit.formula(r"p(x) = F(x) - F(x^-)", size=th.SIZE_MATH_SMALL)
        left = VGroup(lf, VGroup(left_ax, flats, opened, closed, jump, brace, btag)).arrange(DOWN, buff=0.35)
        rtop = kit.axes([0, 5, 1], [0, 1.05, 0.5], width=5.2, height=1.9, x_numbers=[0, 1, 2, 3, 4, 5])
        rbot = kit.axes([0, 5, 1], [0, 1.05, 0.5], width=5.2, height=1.5, x_numbers=[0, 1, 2, 3, 4, 5])
        Fc = rtop.plot(lambda x: 1 - np.exp(-x), x_range=[0, 5, 0.02], color=self.color, stroke_width=th.STROKE_CURVE)
        Fn = kit.math_label(r"F(x) = 1 - e^{-x}", size=th.SIZE_LABEL, color=self.color)
        fn = kit.math_label(r"f(x) = e^{-x}", size=th.SIZE_LABEL, color=self.colors[2])
        rf = kit.formula(r"f(x) = \frac{d}{dx} F(x)", size=th.SIZE_MATH_SMALL)
        right = VGroup(rf, VGroup(rtop, Fc), VGroup(rbot)).arrange(DOWN, buff=0.35)
        row = VGroup(left, right).arrange(RIGHT, buff=0.9, aligned_edge=UP)
        self.place(row)
        Fn.next_to(rtop.c2p(3.0, 1 - np.exp(-3.0)), DOWN, 0.35)
        fn.next_to(rbot.c2p(2.6, 0.45), RIGHT, 0.1)
        x = ValueTracker(0.3)

        def tangent():
            x0 = x.get_value()
            y0, m = 1 - np.exp(-x0), np.exp(-x0)
            a, b = max(0, x0 - 0.9), min(5, x0 + 0.9)
            return Line(rtop.c2p(a, y0 + m * (a - x0)), rtop.c2p(b, y0 + m * (b - x0)), color=self.colors[2],
                        stroke_width=3)

        tan = always_redraw(tangent)
        touch = always_redraw(lambda: Dot(rtop.c2p(x.get_value(), 1 - np.exp(-x.get_value())), radius=0.06,
                                          color=self.colors[2]))
        trace = always_redraw(lambda: rbot.plot(lambda v: np.exp(-v), x_range=[0.3, max(x.get_value(), 0.31), 0.02],
                                                color=self.colors[2], stroke_width=th.STROKE_CURVE))
        with self.narrate(
            "Given F, you can read off which kind of random variable you have. "
            "If X is discrete, F is a step function, and the size of the jump at a point is the probability "
            "there. "
            "The jump at 7 is F at 7 minus the limit of F from the left, which is 6 in 36. "
            "If X is continuous and F is differentiable, the density is the slope of F. "
            "Here F is one minus e to the minus x. "
            "Slide along the curve, and the slope traces out e to the minus x, the density. "
            "A continuous random variable is exactly one whose F has no jumps at all."
        ) as t:
            self.play(Create(left_ax), Create(flats), FadeIn(opened), FadeIn(closed), run_time=1.0)
            t.wait_until("If X is discrete")
            self.play(Write(lf), run_time=1.0)
            t.wait_until("The jump at 7")
            self.play(Create(jump), GrowFromCenter(brace), FadeIn(btag), run_time=1.0)
            t.wait_until("If X is continuous")
            self.play(Write(rf), Create(rtop), Create(rbot), run_time=1.0)
            t.wait_until("Here F is")
            self.play(Create(Fc), FadeIn(Fn), run_time=1.0)
            t.wait_until("Slide along")
            self.add(tan, touch, trace)
            self.play(FadeIn(tan), FadeIn(touch), run_time=0.3)
            self.play(x.animate.set_value(4.8), run_time=t.until_end("Slide along"), rate_func=linear)
            self.play(FadeIn(fn), run_time=0.5)

    def mixed(self):
        self.slide("mixed", "Rainfall: a jump and a slope in one F", book_section="s-mixed-distributions")
        p0 = 0.6
        ax = kit.axes([-3, 20, 1], [0, 1.05, 0.25], width=7.4, height=3.8, x_numbers=[0, 5, 10, 15, 20],
                      x_label=r"\text{mm}")
        ylab = self.y_ticks(ax, [0, p0, 1], ["0", "0.6", "1"])
        low = Line(ax.c2p(-3, 0), ax.c2p(0, 0), color=self.color, stroke_width=th.STROKE_CURVE)
        hole = Circle(radius=0.06, color=self.color, stroke_width=2.5, fill_color=th.CANVAS, fill_opacity=1)
        hole.move_to(ax.c2p(0, 0))
        smooth_part = ax.plot(lambda x: p0 + (1 - p0) * (1 - np.exp(-x / 5)), x_range=[0, 20, 0.05], color=self.color,
                              stroke_width=th.STROKE_CURVE)
        top = Dot(ax.c2p(0, p0), radius=0.06, color=self.color)
        jump = DashedLine(ax.c2p(0, 0), ax.c2p(0, p0), color=self.colors[1], stroke_width=3)
        brace = Brace(jump, LEFT, color=self.colors[1], buff=0.35)
        btag = kit.math_label(r"p_0", size=th.SIZE_LABEL, color=self.colors[1]).next_to(brace, LEFT, 0.08)
        stag = kit.math_label(r"(1 - p_0)\,G(x)", size=th.SIZE_LABEL, color=self.colors[2])
        stag.next_to(ax.c2p(9, p0 + 0.4 * (1 - np.exp(-9 / 5))), DOWN, 0.35)
        plot = VGroup(ax, ylab, low, smooth_part, jump, hole, top, brace, btag, stag)
        f = kit.formula(r"F(x) = \begin{cases} 0 & x < 0 \\ p_0 + (1 - p_0)\,G(x) & x \ge 0 \end{cases}",
                        size=th.SIZE_MATH_SMALL)
        n1 = kit.prose(r"$P(X = 0) = p_0$: the dry days, a point mass.", size=th.SIZE_SMALL, color=th.INK_2, width=4.5)
        n2 = kit.prose(r"$G$: the continuous amount on the days it rains.", size=th.SIZE_SMALL, color=th.INK_2,
                       width=4.5)
        n3 = kit.prose(r"Neither a mass function nor a density alone describes $X$.", size=th.SIZE_SMALL,
                       color=self.color, width=4.5)
        right = VGroup(f, n1, n2, n3).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "Real measurements are not always one kind or the other. "
            "Take daily rainfall at a weather station. "
            "On some fraction of days, p nought, it does not rain at all, so X equals zero with positive "
            "probability. "
            "Here p nought is 0.6. "
            "On the days it does rain, the amount follows a continuous distribution, G. "
            "The distribution function combines both: a jump of p nought at zero, then a smooth rise. "
            "Neither a mass function alone nor a density alone describes this X. "
            "You need a jump and a slope in the same function."
        ) as t:
            self.play(Create(ax), FadeIn(ylab), Create(low), run_time=0.9)
            t.wait_until("On some fraction")
            self.play(FadeIn(hole), Create(jump), FadeIn(top), FadeIn(n1), run_time=1.0)
            t.wait_until("Here p nought")
            self.play(GrowFromCenter(brace), FadeIn(btag), run_time=0.7)
            t.wait_until("On the days")
            self.play(Create(smooth_part), FadeIn(stag), FadeIn(n2), run_time=1.6)
            t.wait_until("The distribution function combines")
            self.play(Write(f), run_time=1.4)
            t.wait_until("Neither a mass")
            self.play(FadeIn(n3), run_time=0.8)

    def integral_transform(self):
        self.slide("integral-transform", "The probability integral transform",
                   book_section="s-the-probability-integral-transform")
        ax = kit.axes([0, 4, 1], [0, 1.0, 0.25], width=6.0, height=4.0, x_numbers=[0, 1, 2, 3, 4], x_label="x")
        ylab = self.y_ticks(ax, [0, 0.5, 1], ["0", r"\tfrac12", "1"])
        ulab = kit.math_label("u", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax.c2p(0, 1.0), UP, 0.12)
        curve = ax.plot(lambda x: 1 - np.exp(-x), x_range=[0, 4, 0.02], color=self.color, stroke_width=th.STROKE_CURVE)
        cname = kit.math_label(r"F(x) = 1 - e^{-x}", size=th.SIZE_LABEL, color=self.color)
        cname.next_to(ax.c2p(3.2, 1 - np.exp(-3.2)), UP, 0.2)
        plot = VGroup(ax, ylab, ulab, curve, cname)
        d = kit.Derivation(
            [
                r"P(U \le u) &= P(F(X) \le u)",
                r"&= P(X \le F^{-1}(u))",
                r"&= F(F^{-1}(u)) = u",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        head = kit.formula(r"U = F(X) \sim \text{Uniform}(0, 1)", size=th.SIZE_MATH_SMALL, color=self.color)
        cond = kit.prose(r"For continuous $X$ with strictly increasing $F$.", size=th.SIZE_SMALL, color=th.INK_3,
                         width=4.8)
        right = VGroup(head, cond, d).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.7)
        self.place(row)
        xs = np.sort(kit.rng(7029).exponential(1.0, 24))
        xs = xs[xs < 3.9]
        xd = VGroup(*[Dot(ax.c2p(v, 0), radius=0.06, color=self.colors[1]) for v in xs])
        ups = VGroup(*[Line(ax.c2p(v, 0), ax.c2p(v, 1 - np.exp(-v)), color=self.colors[1], stroke_width=1.2,
                            stroke_opacity=0.6) for v in xs])
        acr = VGroup(*[Line(ax.c2p(v, 1 - np.exp(-v)), ax.c2p(0, 1 - np.exp(-v)), color=self.colors[2],
                            stroke_width=1.2, stroke_opacity=0.6) for v in xs])
        ud = VGroup(*[Dot(ax.c2p(0, 1 - np.exp(-v)), radius=0.06, color=self.colors[2]) for v in xs])
        with self.narrate(
            "Take a continuous random variable X with a strictly increasing distribution function, and feed X "
            "into its own F. "
            "Here X is exponential. "
            "The draws bunch up near zero, where the density is highest. "
            "Carry each one up to the curve, and across to the vertical axis. "
            "On that axis they spread out evenly. "
            "The reason is one line of algebra: the chance that F of X is at most u is the chance that X is at "
            "most F inverse of u, and that is exactly u. "
            "So F of X is uniform on zero to one, whatever continuous distribution X has."
        ) as t:
            self.play(Create(ax), FadeIn(ylab), FadeIn(ulab), run_time=0.8)
            t.wait_until("Here X is")
            self.play(Create(curve), FadeIn(cname), FadeIn(head), FadeIn(cond), run_time=1.0)
            t.wait_until("The draws bunch")
            self.play(LaggedStart(*[FadeIn(p, scale=0.5) for p in xd], lag_ratio=0.05), run_time=1.2)
            t.wait_until("Carry each one")
            self.play(LaggedStart(*[Create(l) for l in ups], lag_ratio=0.03), run_time=1.2)
            self.play(LaggedStart(*[Create(l) for l in acr], lag_ratio=0.03), run_time=1.2)
            t.wait_until("On that axis")
            self.play(LaggedStart(*[FadeIn(p, scale=0.5) for p in ud], lag_ratio=0.03), run_time=1.0)
            t.wait_until("The reason is")
            self.play(d.show(0), run_time=0.8)
            self.play(d.show(1), run_time=0.8)
            self.play(d.show(2), run_time=0.8)

    def cdf_method(self):
        self.slide("cdf-method", "The distribution of X², by the cdf method",
                   book_section="s-functions-of-a-random-variable-the-cdf-method")
        top = NumberLine(x_range=[0, 1, 0.25], length=5.6, color=th.INK_3, stroke_width=th.STROKE_AXIS,
                         include_numbers=False)
        bot = NumberLine(x_range=[0, 1, 0.25], length=5.6, color=th.INK_3, stroke_width=th.STROKE_AXIS,
                         include_numbers=False)
        VGroup(top, bot).arrange(DOWN, buff=1.5)
        tn = VGroup(*[kit.math_label(s, size=th.SIZE_LABEL - 2, color=th.INK_3).next_to(top.n2p(v), DOWN, 0.12)
                      for v, s in [(0, "0"), (1, "1")]])
        bn = VGroup(*[kit.math_label(s, size=th.SIZE_LABEL - 2, color=th.INK_3).next_to(bot.n2p(v), DOWN, 0.12)
                      for v, s in [(0, "0"), (1, "1")]])
        tl = kit.math_label(r"X \sim \text{Uniform}(0,1)", size=th.SIZE_LABEL, color=self.colors[1])
        tl.next_to(top, UP, 0.15).align_to(top, LEFT)
        bl = kit.math_label(r"Y = X^2", size=th.SIZE_LABEL, color=self.color)
        bl.next_to(bn, DOWN, 0.15).align_to(bot, LEFT)
        vals = (np.arange(20) + 0.5) / 20
        td = VGroup(*[Dot(top.n2p(v), radius=0.055, color=self.colors[1]) for v in vals])
        bd = VGroup(*[Dot(bot.n2p(v * v), radius=0.055, color=self.color) for v in vals])
        links = VGroup(*[Line(top.n2p(v), bot.n2p(v * v), color=th.INK_4, stroke_width=1.0, stroke_opacity=0.7)
                         for v in vals])
        pic = VGroup(tl, top, tn, bl, bot, bn, td, bd, links)
        d = kit.Derivation(
            [
                r"F_Y(y) &= P(X^2 \le y)",
                r"&= P(X \le \sqrt{y})",
                r"&= \sqrt{y}, \qquad 0 \le y \le 1",
                r"f_Y(y) &= \frac{d}{dy}\sqrt{y} = \frac{1}{2\sqrt{y}}",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        general = kit.formula(r"F_Y(y) = P(g(X) \le y)", size=th.SIZE_MATH_SMALL, color=self.color)
        right = VGroup(general, d).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(pic, right).arrange(RIGHT, buff=0.9)
        self.place(row)
        with self.narrate(
            "Now the third question: the distribution of a new variable, Y equals g of X. "
            "The cdf method works through the distribution function directly. "
            "Write the event that Y is at most y as an event about X, and compute its probability. "
            "Take X uniform on zero to one, and Y equals X squared. "
            "Evenly spread values of X crowd towards zero once they are squared. "
            "Y is at most y exactly when X is at most root y. "
            "For a uniform X that probability is root y. "
            "Differentiate, and the density of Y is one over two root y, highest near zero, where the squared "
            "values crowd."
        ) as t:
            t.wait_until("The cdf method")
            self.play(Write(general), run_time=1.0)
            t.wait_until("Take X uniform")
            self.play(Create(top), FadeIn(tn), FadeIn(tl), Create(bot), FadeIn(bn), FadeIn(bl),
                      LaggedStart(*[FadeIn(p) for p in td], lag_ratio=0.03), run_time=1.2)
            t.wait_until("Evenly spread")
            self.play(LaggedStart(*[TransformFromCopy(a, b) for a, b in zip(td, bd)], lag_ratio=0.04),
                      LaggedStart(*[Create(l) for l in links], lag_ratio=0.04), run_time=2.0)
            t.wait_until("Y is at most y exactly")
            self.play(d.show(0), run_time=0.7)
            self.play(d.show(1), run_time=0.7)
            t.wait_until("For a uniform X")
            self.play(d.show(2), run_time=0.8)
            t.wait_until("Differentiate")
            self.play(d.show(3), run_time=1.0)

    def change_of_variables(self):
        self.slide("change-of-variables", "How a density reshapes",
                   book_section="s-functions-of-a-random-variable-the-cdf-method")
        ax = kit.axes([0, 1, 0.25], [0, 1, 0.25], width=4.4, height=4.4, x_numbers=[0, 1], y_numbers=[0, 1],
                      x_label="x", y_label="y")
        par = ax.plot(lambda x: x * x, x_range=[0, 1, 0.01], color=self.color, stroke_width=th.STROKE_CURVE)
        plot = VGroup(ax, par)
        f = kit.formula(r"f_Y(y) = f_X\!\left(g^{-1}(y)\right) \left| \frac{d}{dy}\, g^{-1}(y) \right|",
                        size=th.SIZE_MATH_SMALL)
        check = kit.formula(r"= 1 \cdot \frac{1}{2\sqrt{y}}", size=th.SIZE_MATH_SMALL, color=self.color)
        n1 = kit.prose(r"Needs $g$ monotonic and differentiable on the range of $X$.", size=th.SIZE_SMALL,
                       color=th.INK_3, width=5.6)
        n2 = kit.prose(r"A band of width $dy$ holds the probability of the band of width "
                       r"$|dg^{-1}/dy|\,dy$ it came from.", size=th.SIZE_SMALL, color=th.INK_2, width=5.6)
        right = VGroup(f, check, n2, n1).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        check.shift(RIGHT * 1.2)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.8)
        self.place(row)
        y0 = ValueTracker(0.64)
        dy = 0.08

        def ybar():
            a = y0.get_value()
            p0, p1 = ax.c2p(0, a), ax.c2p(1, a + dy)
            return Rectangle(width=p1[0] - p0[0], height=p1[1] - p0[1], fill_color=self.color, fill_opacity=0.18,
                             stroke_width=0).move_to(p0, aligned_edge=DL)

        def xbar():
            a = y0.get_value()
            p0, p1 = ax.c2p(np.sqrt(a), 0), ax.c2p(np.sqrt(a + dy), 1)
            return Rectangle(width=p1[0] - p0[0], height=p1[1] - p0[1], fill_color=self.colors[1],
                             fill_opacity=0.25, stroke_width=0).move_to(p0, aligned_edge=DL)

        yb, xb = always_redraw(ybar), always_redraw(xbar)
        with self.narrate(
            "When g is monotonic and differentiable, the cdf method collapses to one formula. "
            "Take a thin band of values of Y, of width d y. "
            "It came from a band of X values, and the two bands hold the same probability. "
            "Slide the band down towards zero. "
            "The band of X values it came from grows wider, so more probability is squeezed into the same "
            "width of Y, and the density of Y rises. "
            "The formula says exactly that: the density of X at the preimage, times how much g inverse "
            "stretches. "
            "For X squared, that is 1 times one over two root y, the answer the cdf method gave."
        ) as t:
            self.play(Create(ax), Create(par), Write(f), run_time=1.4)
            t.wait_until("Take a thin band")
            self.add(yb)
            self.play(FadeIn(yb), run_time=0.6)
            t.wait_until("It came from")
            self.add(xb)
            self.play(FadeIn(xb), FadeIn(n2), run_time=0.8)
            t.wait_until("Slide the band")
            self.play(y0.animate.set_value(0.02), run_time=t.until_end("The band of X values"), rate_func=smooth)
            t.wait_until("The formula says")
            self.play(FadeIn(n1), run_time=0.7)
            t.wait_until("For X squared")
            self.play(Write(check), run_time=1.0)

    def many_to_one(self):
        self.slide("many-to-one", "When g is not one-to-one, add the branches",
                   book_section="s-assumptions-and-when-they-fail")
        ax = kit.axes([-1, 1, 0.5], [0, 1, 0.25], width=5.6, height=3.8, x_numbers=[-1, 0, 1], x_label="x")
        par = ax.plot(lambda x: x * x, x_range=[-1, 1, 0.01], color=self.color, stroke_width=th.STROKE_CURVE)
        ylev = 0.36
        hline = DashedLine(ax.c2p(-1, ylev), ax.c2p(1, ylev), color=th.INK_4, stroke_width=2)
        ytag = kit.math_label("y", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax.c2p(1, ylev), RIGHT, 0.1)
        hits = VGroup(*[Dot(ax.c2p(s * 0.6, ylev), radius=0.08, color=self.colors[1]) for s in (-1, 1)])
        drops = VGroup(*[DashedLine(ax.c2p(s * 0.6, ylev), ax.c2p(s * 0.6, 0), color=self.colors[1], stroke_width=2)
                         for s in (-1, 1)])
        tags = VGroup(
            kit.math_label(r"-\sqrt{y}", size=th.SIZE_LABEL, color=self.colors[1]).next_to(ax.c2p(-0.6, 0.07), LEFT, 0.1),
            kit.math_label(r"\sqrt{y}", size=th.SIZE_LABEL, color=self.colors[1]).next_to(ax.c2p(0.6, 0.07), RIGHT, 0.1),
        )
        plot = VGroup(ax, par, hline, ytag, hits, drops, tags)
        setup = kit.prose(r"$X \sim$ Uniform$(-1, 1)$, so $f_X = \tfrac12$. \ $Y = X^2$.", size=th.SIZE_SMALL,
                          width=None)
        d = kit.Derivation(
            [
                r"f_Y(y) &= \tfrac12 \cdot \frac{1}{2\sqrt{y}} + \tfrac12 \cdot \frac{1}{2\sqrt{y}}",
                r"&= \frac{1}{2\sqrt{y}}, \qquad 0 < y < 1",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        warn = kit.prose(r"Applying the formula once gives $\frac{1}{4\sqrt{y}}$: half the probability goes missing.",
                         size=th.SIZE_SMALL, color=th.BAD, width=5.4)
        right = VGroup(setup, d, warn).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.7)
        self.place(row)
        with self.narrate(
            "The formula needs g to be one-to-one on the range of X. "
            "Take X uniform on minus one to one, and square it again. "
            "Now every value y comes from two values of x: root y and minus root y. "
            "Each branch contributes its own share, so you add the contributions from every branch. "
            "The two halves together give one over two root y. "
            "Apply the formula once, along one branch, and you get half that: the other branch's probability "
            "goes missing."
        ) as t:
            self.play(Create(ax), run_time=0.6)
            t.wait_until("Take X uniform")
            self.play(Create(par), FadeIn(setup), run_time=1.0)
            t.wait_until("Now every value")
            self.play(Create(hline), FadeIn(ytag), FadeIn(hits), Create(drops), FadeIn(tags), run_time=1.2)
            t.wait_until("Each branch")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("The two halves")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("Apply the formula")
            self.play(FadeIn(warn), run_time=0.8)

    def assumptions(self):
        self.slide("assumptions", "Assumptions, and when they fail", book_section="s-assumptions-and-when-they-fail")
        items = kit.bullets(
            [
                r"\textbf{One-to-one $g$} for the change-of-variables formula. Otherwise, sum over the branches.",
                r"\textbf{Differentiable $F$} to read off a density. At a kink or a jump, $F'$ fails or misses "
                r"the mass.",
                r"\textbf{Continuous, strictly increasing $F$} for $F(X) \sim$ Uniform$(0,1)$. A jump makes $F(X)$ "
                r"skip values.",
                r"\textbf{Not purely one type.} Rounded, censored, or zero-inflated measurements carry point "
                r"masses.",
            ],
            size=th.SIZE_SMALL,
            width=12.4,
            buff=0.36,
        )
        self.place(items, "top-left")
        with self.narrate(
            "Four assumptions carried this lecture. "
            "The change-of-variables formula needs a one-to-one g. If g is not, sum over its branches. "
            "Reading a density off F needs F differentiable. At a kink its derivative fails, and at a jump it "
            "misses the mass entirely. "
            "The probability integral transform needs F continuous and strictly increasing. "
            "If F jumps, F of X skips the values F jumps over, and it is not uniform. "
            "And many real measurements are not purely one type. "
            "Rounded values, censored readings, and quantities with a real zero, like rainfall, all carry point "
            "masses that a density alone drops."
        ) as t:
            for i, cue in enumerate(["The change-of-variables", "Reading a density", "The probability integral",
                                     "And many real"]):
                t.wait_until(cue)
                self.play(FadeIn(items[i], shift=RIGHT * 0.15), run_time=0.6)

    def worked_example(self):
        self.slide("worked-example", "Sampling an exponential from uniforms", book_section="s-a-worked-example")
        ax = kit.axes([0, 1.4, 0.2], [0, 1.0, 0.25], width=6.0, height=4.0, x_numbers=[0, 0.4, 0.8, 1.2], decimals=1,
                      x_label="x")
        ylab = self.y_ticks(ax, [0, 0.5, 1], ["0", "0.5", "1"])
        curve = ax.plot(lambda x: 1 - np.exp(-2 * x), x_range=[0, 1.4, 0.01], color=self.color,
                        stroke_width=th.STROKE_CURVE)
        cname = kit.math_label(r"F(x) = 1 - e^{-2x}", size=th.SIZE_LABEL, color=self.color)
        cname.next_to(ax.c2p(1.15, 1 - np.exp(-2.3)), UP, 0.25)
        plot = VGroup(ax, ylab, curve, cname)
        inv = kit.formula(r"F^{-1}(u) = -\frac{\ln(1 - u)}{\lambda}, \quad \lambda = 2", size=th.SIZE_MATH_SMALL)
        rows = [[f"${u:.3f}$", f"${x:.3f}$"] for u, x in zip(U6, X6)]
        tab = kit.table(rows, header=["$u$", r"$x = F^{-1}(u)$"], align=["r", "r"], size=th.SIZE_SMALL, row_gap=0.16)
        right = VGroup(inv, tab).arrange(DOWN, buff=0.45)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.7)
        self.place(row)
        paths = []
        for u, x in zip(U6, X6):
            ud = Dot(ax.c2p(0, u), radius=0.065, color=self.colors[2])
            across = Line(ax.c2p(0, u), ax.c2p(x, u), color=self.colors[2], stroke_width=1.5)
            down = Line(ax.c2p(x, u), ax.c2p(x, 0), color=self.colors[1], stroke_width=1.5)
            xd = Dot(ax.c2p(x, 0), radius=0.065, color=self.colors[1])
            paths.append((ud, across, down, xd))
        with self.narrate(
            "Run the transform backwards, and you can sample from any distribution whose F you can invert. "
            "For an exponential with rate λ equal to 2, F is one minus e to the minus 2 x. "
            "Its inverse is minus the log of one minus u, over λ. "
            "Draw six uniform numbers. "
            "Carry each across to the curve and down to the x axis. "
            "The uniform 0.637 becomes 0.507. The uniform 0.913 becomes 1.22. "
            "Nothing in this step uses the exponential density, only a uniform draw and the inverse of F. "
            "This is inverse transform sampling."
        ) as t:
            self.play(Create(ax), FadeIn(ylab), run_time=0.8)
            t.wait_until("For an exponential")
            self.play(Create(curve), FadeIn(cname), run_time=1.0)
            t.wait_until("Its inverse")
            self.play(Write(inv), run_time=1.2)
            t.wait_until("Draw six")
            self.play(LaggedStart(*[FadeIn(p[0], scale=0.5) for p in paths], lag_ratio=0.15),
                      FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])),
                      LaggedStart(*[FadeIn(tab.cells[i + 1][0]) for i in range(6)], lag_ratio=0.15), run_time=1.2)
            t.wait_until("Carry each")
            self.play(LaggedStart(*[AnimationGroup(Create(p[1]), Create(p[2]), FadeIn(p[3]), lag_ratio=0.5)
                                    for p in paths], lag_ratio=0.2),
                      LaggedStart(*[FadeIn(tab.cells[i + 1][1]) for i in range(6)], lag_ratio=0.2), run_time=3.0)
            t.wait_until("The uniform 0.637")
            self.play(Indicate(VGroup(*tab.cells[1]), color=self.color, scale_factor=1.05), run_time=0.9)
            self.play(Indicate(VGroup(*tab.cells[6]), color=self.color, scale_factor=1.05), run_time=0.9)

    def many_draws(self):
        self.slide("many-draws", "Five thousand uniforms, one exponential", book_section="s-a-worked-example")
        ax = kit.axes([0, 3, 0.5], [0, 2.1, 0.5], width=8.4, height=3.8, x_numbers=[0, 0.5, 1, 1.5, 2, 2.5, 3],
                      decimals=1, x_label="x")
        ylab = self.y_ticks(ax, [0, 1, 2], ["0", "1", "2"])
        u = kit.rng(703).uniform(size=5000)
        x = -np.log(1 - u) / 2
        edges = np.arange(0, 3.01, 0.1)
        counts, _ = np.histogram(x, bins=edges)
        hist = kit.bars(ax, edges, counts / (len(x) * 0.1), color=self.colors[1], fill_opacity=0.3)
        dens = kit.density(ax, lambda v: 2 * np.exp(-2 * v), x_range=[0, 3], color=self.color, fill_opacity=0)
        key = kit.legend([(r"F^{-1}(U),\ 5000 \text{ draws}", self.colors[1]), (r"2e^{-2x}", self.color)])
        key.move_to(ax.c2p(2.1, 1.5))
        plot = VGroup(ax, ylab, hist, dens, key)
        self.place(plot)
        with self.narrate(
            "Repeat the recipe five thousand times. "
            "The histogram of the results settles onto the exponential density, two e to the minus 2 x. "
            "The probability integral transform reduces sampling from any continuous distribution to sampling "
            "from a uniform, and much of random number generation for continuous distributions rests on this idea."
        ) as t:
            self.play(Create(ax), FadeIn(ylab), run_time=0.8)
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in hist], lag_ratio=0.03), run_time=2.0)
            t.wait_until("The histogram")
            self.play(Create(dens.curve), FadeIn(key), run_time=1.2)
