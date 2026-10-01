"""Chapter 5, school tier: sample spaces, events, and the three rules.

Teaches from content/chapters/05-probability-as-measure/school.md. Numbers
(checked by enumerating the outcomes in Python): P(even) = 3/6 = 0.5;
P(not a 6) = 5/6; P(even or above 3) = 3/6 + 3/6 - 2/6 = 4/6 = 2/3, and
the union {2, 4, 5, 6} has 4 outcomes; two dice: P(sum 8) = 5/36,
P(no 6) = 25/36, P(at least one 6) = 11/36, P(sum 8 or a double) =
5/36 + 6/36 - 1/36 = 10/36 = 5/18 = 0.278 (a little over one in four).
Relative frequency of a 4 in 1000 rolls from kit.rng(509): 0.4 after 10
rolls, 0.14 after 100, 0.166 after 1000 (one sixth is 0.1667); the running
fraction never exceeds 0.5 and is 0 after the first roll.
"""

from manim import *

import kit
from kit import theme as th

PIPS = {
    1: [(0, 0)],
    2: [(-1, 1), (1, -1)],
    3: [(-1, 1), (0, 0), (1, -1)],
    4: [(-1, 1), (1, 1), (-1, -1), (1, -1)],
    5: [(-1, 1), (1, 1), (0, 0), (-1, -1), (1, -1)],
    6: [(-1, 1), (1, 1), (-1, 0), (1, 0), (-1, -1), (1, -1)],
}


def die_face(n: int, size: float = 0.9) -> VGroup:
    """A die face showing `n` pips. `face.box` is the rounded square."""
    box = RoundedRectangle(width=size, height=size, corner_radius=size * 0.16, stroke_color=th.INK_3,
                           stroke_width=2, fill_color=th.RAISE, fill_opacity=1)
    pips = VGroup(*[Dot([x * size * 0.27, y * size * 0.27, 0], radius=size * 0.075, color=th.INK)
                    for x, y in PIPS[n]])
    face = VGroup(box, pips)
    face.box = box
    return face


def dice_grid(cell: float = 0.6) -> VGroup:
    """The 36 outcomes of two dice. `grid.cells[(i, j)]` is the cell for (i, j).

    Each cell shows the sum i + j. Rows are the first die, columns the second.
    """
    cells = {}
    squares = VGroup()
    for i in range(1, 7):
        for j in range(1, 7):
            sq = Square(side_length=cell, stroke_color=th.RULE_STRONG, stroke_width=1.5, fill_color=th.RAISE,
                        fill_opacity=1)
            sq.move_to([(j - 3.5) * cell, (3.5 - i) * cell, 0])
            num = kit.math_label(str(i + j), size=th.SIZE_LABEL, color=th.INK_2).move_to(sq)
            num.set_z_index(1)  # stays above the square when a LaggedStart re-adds squares
            c = VGroup(sq, num)
            c.square, c.num = sq, num
            cells[(i, j)] = c
            squares.add(c)
    cols = VGroup(*[kit.math_label(str(j), size=th.SIZE_LABEL, color=th.INK_3)
                    .move_to([(j - 3.5) * cell, 3 * cell + 0.32, 0]) for j in range(1, 7)])
    rows = VGroup(*[kit.math_label(str(i), size=th.SIZE_LABEL, color=th.INK_3)
                    .move_to([-3 * cell - 0.32, (3.5 - i) * cell, 0]) for i in range(1, 7)])
    top = kit.label("second die", size=th.SIZE_LABEL, color=th.INK_4).next_to(cols, UP, buff=0.14)
    side = kit.label("first die", size=th.SIZE_LABEL, color=th.INK_4).rotate(PI / 2).next_to(rows, LEFT, buff=0.14)
    grid = VGroup(squares, cols, rows, top, side)
    grid.cells = cells
    return grid


def fill(cell: VGroup, color, amount: float = 0.35):
    return cell.square.animate.set_fill(th.tint(color, amount), opacity=1).set_stroke(color=color)


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide()
        self.experiment()
        self.counting()
        self.three_rules()
        self.complement()
        self.overlap()
        self.frequency()
        self.two_dice()
        self.at_least_one_six()
        self.eight_or_double()
        self.mistakes()
        self.closing_slide(
            [
                r"A sample space lists every outcome; an event is a set of outcomes.",
                r"$P(A) = |A|/|S|$ only when outcomes are equally likely.",
                r"Three rules: $0 \le P(A) \le 1$, $P(S) = 1$, disjoint events add.",
                r"Complement: $1 - P(A)$. Overlap: subtract $P(A \text{ and } B)$ once.",
            ],
            narration=(
                "Here is what to keep. A sample space lists every outcome, and an event is a set of outcomes. "
                "Counting gives a probability only when the outcomes are equally likely. "
                "Every probability obeys three rules: it lies between 0 and 1, the whole sample space has "
                "probability 1, and disjoint events add. "
                "From those come the complement rule and the addition rule, which subtracts the overlap once. "
                "The next chapter asks what happens to a probability when you learn something."
            ),
            stepping_up=(
                "The undergraduate lecture states the rules as axioms for any sample space, proves every rule "
                "here from them, and counts with permutations and combinations."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def experiment(self):
        self.slide("experiment", "Outcomes, the sample space, and events", book_section="s-the-idea")
        faces = VGroup(*[die_face(n, size=1.0) for n in range(1, 7)]).arrange(RIGHT, buff=0.5)
        space = kit.formula(r"S = \{1, 2, 3, 4, 5, 6\}")
        event = kit.prose(r"The event \textit{even}: $A = \{2, 4, 6\}$", size=th.SIZE_BODY, color=self.color,
                          width=None)
        col = VGroup(faces, space, event).arrange(DOWN, buff=0.6)
        self.place(col)
        tag = kit.label("one outcome", size=th.SIZE_LABEL, color=th.INK_3).next_to(faces[3], UP, buff=0.55)
        arrow = Arrow(tag.get_bottom(), faces[3].get_top(), buff=0.06, color=th.INK_4, stroke_width=3,
                      max_tip_length_to_length_ratio=0.35)
        with self.narrate(
            "Roll a fair die once. "
            "That is a random experiment: you cannot predict the result, but you can list every possible "
            "result before you roll. "
            "Each possible result, such as the die showing 4, is an outcome. "
            "The set of all six outcomes is the sample space, written S. "
            "An event is any collection of outcomes you care about. "
            "The event even is the set 2, 4, and 6. "
            "An event happens when the outcome that turns up belongs to it."
        ) as t:
            self.play(LaggedStart(*[FadeIn(f, shift=UP * 0.15) for f in faces], lag_ratio=0.15), run_time=1.4)
            t.wait_until("Each possible result")
            self.play(FadeIn(tag), GrowArrow(arrow), faces[3].box.animate.set_stroke(color=th.INK, width=3),
                      run_time=0.8)
            t.wait_until("The set of all six")
            self.play(Write(space), run_time=1.2)
            t.wait_until("The event even")
            self.play(*[faces[k].box.animate.set_fill(th.tint(self.color, 0.3)).set_stroke(color=self.color)
                        for k in (1, 3, 5)], FadeIn(event, shift=UP * 0.1), run_time=1.0)

    def counting(self):
        self.slide("counting", "Counting equally likely outcomes", book_section="s-the-idea")
        faces = VGroup(*[die_face(n, size=0.85) for n in range(1, 7)]).arrange_in_grid(2, 3, buff=0.3)
        rule = kit.formula(r"P(A) = \frac{\text{outcomes in } A}{\text{outcomes in } S}")
        value = kit.formula(r"P(\text{even}) = \frac{3}{6} = 0.5", color=self.color)
        right = VGroup(rule, value).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(faces, right).arrange(RIGHT, buff=1.0)
        warn = kit.callout(
            "warning",
            r"This rule needs every outcome to be equally likely. \textit{Rain} and \textit{no rain} are two "
            r"outcomes, but they are not one half each.",
            self.tier,
            width=10.8,
            size=th.SIZE_SMALL,
        )
        col = VGroup(row, warn).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "When every outcome is exactly as likely as every other, a probability is a count. "
            "Divide the number of outcomes in the event by the number in the sample space. "
            "For an even number, that is 3 out of 6, which is one half. "
            "The rule has a condition, and the condition matters. "
            "Rain and no rain are two outcomes, but nobody believes each has probability one half. "
            "When the outcomes are not equally likely, the numbers have to come from somewhere else."
        ) as t:
            self.play(LaggedStart(*[FadeIn(f) for f in faces], lag_ratio=0.1), run_time=1.0)
            t.wait_until("Divide the number")
            self.play(Write(rule), run_time=1.4)
            t.wait_until("For an even number")
            self.play(*[faces[k].box.animate.set_fill(th.tint(self.color, 0.3)).set_stroke(color=self.color)
                        for k in (1, 3, 5)], run_time=0.8)
            self.play(Write(value), run_time=1.2)
            t.wait_until("The rule has a condition")
            self.play(FadeIn(warn, shift=UP * 0.1), run_time=0.8)

    def three_rules(self):
        self.slide("three-rules", "Three rules every probability obeys", book_section="s-the-idea")
        w, h = 3.4, 1.9
        # Rule 1: a scale from 0 to 1.
        scale = NumberLine(x_range=[0, 1, 0.25], length=w, color=th.INK_3, stroke_width=th.STROKE_AXIS,
                           include_numbers=False)
        ends = VGroup(kit.math_label("0", size=th.SIZE_LABEL).next_to(scale.n2p(0), DOWN, 0.15),
                      kit.math_label("1", size=th.SIZE_LABEL).next_to(scale.n2p(1), DOWN, 0.15))
        marker = Dot(scale.n2p(0.3), radius=0.1, color=self.color)
        mlab = kit.math_label("P(A)", size=th.SIZE_LABEL, color=self.color).next_to(marker, UP, buff=0.15)
        pic1 = VGroup(Rectangle(width=w, height=h, stroke_opacity=0, fill_opacity=0),
                      VGroup(scale, ends, marker, mlab).move_to(ORIGIN))
        # Rule 2: the whole sample space.
        box2 = Rectangle(width=w, height=h, stroke_color=self.color, stroke_width=2,
                         fill_color=th.tint(self.color, 0.25), fill_opacity=1)
        s2 = kit.math_label("S", size=th.SIZE_BODY, color=self.color).move_to(box2)
        pic2 = VGroup(box2, s2)
        # Rule 3: two disjoint events.
        box3 = Rectangle(width=w, height=h, stroke_color=th.INK_3, stroke_width=2, fill_opacity=0)
        a3 = Ellipse(width=1.2, height=1.1, stroke_color=self.color, fill_color=th.tint(self.color, 0.3),
                     fill_opacity=1).move_to(box3.get_center() + LEFT * 0.8)
        b3 = Ellipse(width=1.2, height=1.1, stroke_color=self.colors[1], fill_color=th.tint(self.colors[1], 0.3),
                     fill_opacity=1).move_to(box3.get_center() + RIGHT * 0.8)
        la = kit.math_label("A", size=th.SIZE_LABEL, color=self.color).move_to(a3)
        lb = kit.math_label("B", size=th.SIZE_LABEL, color=self.colors[1]).move_to(b3)
        pic3 = VGroup(box3, a3, b3, la, lb)
        f1 = kit.formula(r"0 \le P(A) \le 1", size=th.SIZE_MATH_SMALL)
        f2 = kit.formula(r"P(S) = 1", size=th.SIZE_MATH_SMALL)
        f3 = kit.formula(r"P(A \text{ or } B) = P(A) + P(B)", size=th.SIZE_MATH_SMALL)
        c3 = kit.prose("when $A$ and $B$ share no outcome", size=th.SIZE_LABEL, color=th.INK_3, width=None)
        heads = [kit.label(f"Rule {i}", size=th.SIZE_LABEL, color=self.color, weight=SEMIBOLD) for i in (1, 2, 3)]
        cols = VGroup(
            VGroup(heads[0], pic1, f1).arrange(DOWN, buff=0.35),
            VGroup(heads[1], pic2, f2).arrange(DOWN, buff=0.35),
            VGroup(heads[2], pic3, f3, c3).arrange(DOWN, buff=0.35),
        ).arrange(RIGHT, buff=0.6, aligned_edge=UP)
        self.place(cols)
        with self.narrate(
            "Whatever assigns the numbers, three rules must hold. "
            "First, every probability lies between 0 and 1. "
            "An event with probability 0 never happens, and one with probability 1 always does. "
            "Second, the whole sample space has probability 1, because some outcome on your list is certain "
            "to turn up. "
            "Third, if two events share no outcome, their probabilities add. "
            "Events like that are called disjoint: the die showing 1 and the die showing 6 are disjoint."
        ) as t:
            t.wait_until("First, every")
            self.play(FadeIn(heads[0]), Create(scale), FadeIn(ends), run_time=0.8)
            self.play(FadeIn(marker, scale=0.5), FadeIn(mlab), Write(f1), run_time=1.0)
            t.wait_until("Second, the whole")
            self.play(FadeIn(heads[1]), FadeIn(pic2), Write(f2), run_time=1.0)
            t.wait_until("Third, if two")
            self.play(FadeIn(heads[2]), Create(box3), FadeIn(a3), FadeIn(b3), FadeIn(la), FadeIn(lb), run_time=1.0)
            self.play(Write(f3), run_time=1.0)
            t.wait_until("Events like that")
            self.play(FadeIn(c3), run_time=0.6)

    def complement(self):
        self.slide("complement", "The complement rule", book_section="s-the-formulas-you-need")
        rect = Rectangle(width=5.2, height=3.4, stroke_color=th.INK_3, stroke_width=2,
                         fill_color=th.tint(self.colors[1], 0.22), fill_opacity=0)
        disc = Circle(radius=1.1, stroke_color=self.color, fill_color=th.tint(self.color, 0.3),
                      fill_opacity=1).move_to(rect.get_center() + LEFT * 0.7)
        la = kit.math_label("A", size=th.SIZE_BODY, color=self.color).move_to(disc)
        lc = kit.math_label("A^c", size=th.SIZE_BODY, color=self.colors[1]).move_to(rect.get_center() + RIGHT * 1.6)
        ls = kit.math_label("S", size=th.SIZE_LABEL, color=th.INK_3).next_to(rect.get_corner(UL), DR, buff=0.15)
        pic = VGroup(rect, disc, la, lc, ls)
        steps = kit.Derivation(
            [
                r"P(A) + P(A^c) &= P(S) = 1",
                r"P(A^c) &= 1 - P(A)",
            ],
        )
        example = kit.prose(r"Not rolling a 6: $\;1 - \tfrac{1}{6} = \tfrac{5}{6}$", size=th.SIZE_BODY,
                            color=self.color, width=None)
        why = kit.prose(r"$A$ and $A^c$ share no outcome and together fill $S$.", size=th.SIZE_SMALL,
                        color=th.INK_3, width=5.6)
        right = VGroup(why, steps, example).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(pic, right).arrange(RIGHT, buff=0.8)
        self.place(row)
        with self.narrate(
            "The complement of an event A is everything in the sample space that is not in A. "
            "A and its complement share no outcome, and together they fill the sample space. "
            "So rule 3 adds their probabilities, and rule 2 says the total is 1. "
            "Rearranged, the chance that A does not happen is 1 minus the chance that it does. "
            "For a die, not rolling a 6 has probability 1 minus one sixth, which is five sixths."
        ) as t:
            self.play(Create(rect), FadeIn(ls), FadeIn(disc), FadeIn(la), run_time=1.0)
            self.play(rect.animate.set_fill(opacity=1), FadeIn(lc), run_time=0.8)
            self.bring_to_front(disc, la)
            t.wait_until("A and its complement")
            self.play(FadeIn(why), run_time=0.6)
            t.wait_until("So rule 3")
            self.play(steps.show(0), run_time=1.0)
            t.wait_until("Rearranged")
            self.play(steps.show(1), run_time=1.0)
            t.wait_until("For a die")
            self.play(FadeIn(example, shift=UP * 0.1), run_time=0.8)

    def overlap(self):
        self.slide("overlap", "Subtract the overlap once", book_section="s-the-idea")
        rect = Rectangle(width=6.4, height=3.8, stroke_color=th.INK_3, stroke_width=2)
        ca = Circle(radius=1.3, stroke_color=self.color, stroke_width=3).shift(LEFT * 0.85)
        cb = Circle(radius=1.3, stroke_color=self.colors[1], stroke_width=3).shift(RIGHT * 0.85)
        lens = Intersection(ca, cb, fill_color=th.MARK, fill_opacity=1, stroke_width=0)
        lens.set_z_index(-1)
        na = kit.label("even", size=th.SIZE_LABEL, color=self.color, weight=SEMIBOLD).move_to([-1.55, 1.6, 0])
        nb = kit.label("above 3", size=th.SIZE_LABEL, color=self.colors[1], weight=SEMIBOLD).move_to([1.55, 1.6, 0])
        spots = {2: (-1.5, 0), 4: (0, 0.38), 6: (0, -0.38), 5: (1.5, 0), 1: (-2.75, -1.35), 3: (2.75, -1.35)}
        nums = {k: kit.math_label(str(k), size=th.SIZE_BODY, color=th.INK).move_to([x, y, 0])
                for k, (x, y) in spots.items()}
        twice = kit.label("counted twice", size=th.SIZE_LABEL, color=th.BAD).move_to([0, -1.5, 0])
        ls = kit.math_label("S", size=th.SIZE_LABEL, color=th.INK_3).next_to(rect.get_corner(UL), DR, buff=0.15)
        venn = VGroup(rect, lens, ca, cb, na, nb, *nums.values(), twice, ls)
        general = kit.formula(r"P(A \text{ or } B) = P(A) + P(B) - P(A \text{ and } B)", size=th.SIZE_MATH_SMALL)
        steps = kit.Derivation(
            [
                r"&= \tfrac{3}{6} + \tfrac{3}{6} - \tfrac{2}{6}",
                r"&= \tfrac{4}{6} = \tfrac{2}{3}",
            ],
        )
        check = kit.prose(r"Check: $\{2, 4, 5, 6\}$ has four outcomes.", size=th.SIZE_SMALL, color=th.INK_3,
                          width=None)
        right = VGroup(steps, check).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(venn, right).arrange(RIGHT, buff=0.8)
        col = VGroup(general, row).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "When two events can happen together, adding their probabilities goes wrong. "
            "Take even, which is 2, 4, and 6, and above 3, which is 4, 5, and 6. "
            "The outcomes 4 and 6 belong to both. "
            "Add the two probabilities, and those two outcomes are counted twice. "
            "Subtract the overlap once to put it right. "
            "Three sixths plus three sixths minus two sixths is four sixths, or two thirds. "
            "And the event does contain exactly four outcomes: 2, 4, 5, and 6."
        ) as t:
            self.play(Create(rect), FadeIn(ls), FadeIn(nums[1]), FadeIn(nums[3]), run_time=0.8)
            t.wait_until("Take even")
            self.play(Create(ca), FadeIn(na), FadeIn(nums[2]), FadeIn(nums[4]), FadeIn(nums[6]), run_time=1.0)
            self.play(Create(cb), FadeIn(nb), FadeIn(nums[5]), run_time=1.0)
            t.wait_until("The outcomes 4 and 6")
            self.play(FadeIn(lens), run_time=0.8)
            t.wait_until("Add the two")
            self.play(FadeIn(twice), Write(general), run_time=1.4)
            t.wait_until("Three sixths")
            self.play(steps.show(0), run_time=1.0)
            self.play(steps.show(1), run_time=1.0)
            t.wait_until("And the event")
            self.play(FadeIn(check), run_time=0.6)

    def frequency(self):
        self.slide("frequency", "Relative frequency settles down", book_section="s-the-idea")
        r = kit.rng(509)
        rolls = r.integers(1, 7, 1000)
        frac = np.cumsum(rolls == 4) / np.arange(1, 1001)
        ax = kit.axes([0, 3, 1], [0, 0.5, 0.1], width=8.2, height=3.8, y_numbers=[0, 0.1, 0.2, 0.3, 0.4, 0.5],
                      decimals=1)
        ticks = VGroup(*[kit.math_label(s, size=th.SIZE_LABEL - 2, color=th.INK_3)
                         .next_to(ax.c2p(x, 0), DOWN, buff=0.16)
                         for x, s in [(0, "1"), (1, "10"), (2, "100"), (3, "1000")]])
        xt = kit.label("number of rolls", size=th.SIZE_LABEL, color=th.INK_3).next_to(ticks, DOWN, buff=0.15)
        yt = kit.label("fraction of 4s", size=th.SIZE_LABEL, color=th.INK_3)
        yt.next_to(ax.c2p(0, 0.5), UP, buff=0.2).align_to(ax, LEFT)
        sixth = DashedLine(ax.c2p(0, 1 / 6), ax.c2p(3, 1 / 6), color=th.INK_4, stroke_width=th.STROKE_AXIS)
        sixth_l = kit.math_label(r"\tfrac{1}{6}", size=th.SIZE_LABEL, color=th.INK_3).next_to(sixth, RIGHT, 0.12)
        plot = VGroup(ax, ticks, xt, yt, sixth, sixth_l)
        rows = [["$10$", "$0.4$"], ["$100$", "$0.14$"], ["$1000$", "$0.166$"]]
        tab = kit.table(rows, header=["Rolls", "Fraction of 4s"], align=["r", "r"])
        row = VGroup(plot, tab).arrange(RIGHT, buff=0.8)
        self.place(row)
        level = ValueTracker(0.0)
        xs = np.log10(np.arange(1, 1001))

        def trace():
            top = level.get_value()
            k = int(np.searchsorted(xs, top + 1e-9, side="right"))
            pts = [ax.c2p(xs[i], frac[i]) for i in range(max(k, 1))]
            if len(pts) < 2:
                pts = pts + [pts[-1] + RIGHT * 1e-4]
            line = VMobject(stroke_color=self.color, stroke_width=3)
            line.set_points_as_corners(pts)
            return line

        live = always_redraw(trace)
        with self.narrate(
            "Roll a die once, and you learn almost nothing about the chance of a 4: it either shows or it does not. "
            "Here is a die rolled a thousand times, with the fraction of rolls showing a 4 tracked as you go. "
            "After ten rolls the fraction is 0.4. "
            "After a hundred rolls it is 0.14. "
            "After a thousand it is 0.166, close to one sixth, and it stays close. "
            "This settling down is the relative frequency meaning of probability. "
            "It describes a long run of identical, independent rolls, not any single one."
        ) as t:
            self.play(Create(ax), FadeIn(ticks), FadeIn(xt), FadeIn(yt), run_time=1.0)
            t.wait_until("Here is a die")
            self.play(Create(sixth), FadeIn(sixth_l), FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.8)
            self.add(live)
            self.play(level.animate.set_value(1.0), run_time=t.until("After ten rolls") + 0.8, rate_func=linear)
            self.play(FadeIn(VGroup(*tab.cells[1])), run_time=0.5)
            t.wait_until("After a hundred")
            self.play(level.animate.set_value(2.0), run_time=1.6, rate_func=linear)
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.5)
            t.wait_until("After a thousand")
            self.play(level.animate.set_value(3.0), run_time=1.6, rate_func=linear)
            self.play(FadeIn(VGroup(*tab.cells[3])), run_time=0.5)

    def _grid_slide(self, id, title):
        self.slide(id, title, book_section="s-a-worked-example")
        grid = dice_grid()
        return grid

    def two_dice(self):
        grid = self._grid_slide("two-dice", "Two dice: 36 equally likely pairs")
        eights = [(2, 6), (3, 5), (4, 4), (5, 3), (6, 2)]
        intro = kit.prose(r"Each cell is one pair $(i, j)$ and shows the sum $i + j$.", size=th.SIZE_SMALL,
                          color=th.INK_3, width=5.6)
        q = kit.prose(r"\textbf{Question 1.} What is the chance the sum is 8?", size=th.SIZE_BODY, width=5.6)
        pairs = kit.prose(r"$(2,6),\ (3,5),\ (4,4),\ (5,3),\ (6,2)$", size=th.SIZE_SMALL, color=th.INK_2, width=None)
        ans = kit.formula(r"P(\text{sum} = 8) = \frac{5}{36}", color=self.color)
        right = VGroup(intro, q, pairs, ans).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(grid, right).arrange(RIGHT, buff=0.9)
        self.place(row)
        with self.narrate(
            "Now roll two fair dice and record both numbers as a pair. "
            "The first die has 6 results and the second has 6, so there are 36 pairs, all equally likely. "
            "Each cell of this grid is one pair, and it shows the pair's sum. "
            "Question one: what is the chance the sum is 8? "
            "Five cells show an 8: 2 and 6, 3 and 5, 4 and 4, 5 and 3, and 6 and 2. "
            "So the probability is 5 out of 36."
        ) as t:
            self.play(FadeIn(grid[1:]), LaggedStart(*[FadeIn(c) for c in grid[0]], lag_ratio=0.02), run_time=1.6)
            t.wait_until("Each cell")
            self.play(FadeIn(intro), run_time=0.6)
            t.wait_until("Question one")
            self.play(FadeIn(q), run_time=0.6)
            t.wait_until("Five cells")
            self.play(LaggedStart(*[fill(grid.cells[p], self.color) for p in eights], lag_ratio=0.3),
                      FadeIn(pairs), run_time=1.8)
            t.wait_until("So the probability")
            self.play(Write(ans), run_time=1.0)

    def at_least_one_six(self):
        grid = self._grid_slide("at-least-one-six", "At least one 6: count the complement")
        q = kit.prose(r"\textbf{Question 2.} What is the chance of at least one 6?", size=th.SIZE_BODY, width=5.6)
        steps = kit.Derivation(
            [
                r"P(\text{no } 6) &= \frac{5 \times 5}{36} = \frac{25}{36}",
                r"P(\text{at least one } 6) &= 1 - \frac{25}{36} = \frac{11}{36}",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.45,
        )
        right = VGroup(q, steps).arrange(DOWN, buff=0.55, aligned_edge=LEFT)
        row = VGroup(grid, right).arrange(RIGHT, buff=0.9)
        self.place(row)
        block = [(i, j) for i in range(1, 6) for j in range(1, 6)]
        sixes = [(i, j) for i in range(1, 7) for j in range(1, 7) if 6 in (i, j)]
        with self.narrate(
            "Question two: what is the chance of at least one 6? "
            "Counting those cells directly is fiddly, so count the complement instead. "
            "No 6 on either die leaves 5 choices for each die, a block of 5 times 5, which is 25 cells. "
            "So the chance of at least one 6 is 1 minus 25 over 36, which is 11 over 36. "
            "You can check it: the last row and the last column hold 11 cells between them."
        ) as t:
            self.play(FadeIn(grid), FadeIn(q), run_time=1.0)
            t.wait_until("No 6 on either")
            self.play(LaggedStart(*[fill(grid.cells[p], self.colors[1], 0.3) for p in block], lag_ratio=0.03),
                      steps.show(0), run_time=1.6)
            t.wait_until("So the chance")
            self.play(LaggedStart(*[fill(grid.cells[p], self.color) for p in sixes], lag_ratio=0.05),
                      steps.show(1), run_time=1.6)

    def eight_or_double(self):
        grid = self._grid_slide("eight-or-double", "A sum of 8, or a double")
        eights = [(2, 6), (3, 5), (4, 4), (5, 3), (6, 2)]
        doubles = [(k, k) for k in range(1, 7)]
        q = kit.prose(r"\textbf{Question 3.} What is the chance the sum is 8 or both dice match?",
                      size=th.SIZE_BODY, width=None)
        steps = kit.Derivation(
            [
                r"P(A \text{ or } B) &= \frac{5}{36} + \frac{6}{36} - \frac{1}{36}",
                r"&= \frac{10}{36} = \frac{5}{18}",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.45,
        )
        key = VGroup(
            kit.prose(r"$A$: sum is 8 (5 cells)", size=th.SIZE_SMALL, color=self.color, width=None),
            kit.prose(r"$B$: a double (6 cells)", size=th.SIZE_SMALL, color=self.colors[1], width=None),
            kit.prose(r"$A$ and $B$: only $(4,4)$", size=th.SIZE_SMALL, color=th.BAD, width=None),
        ).arrange(DOWN, buff=0.2, aligned_edge=LEFT)
        mean = kit.prose("A little more often than one time in four.", size=th.SIZE_SMALL, color=th.INK_3,
                         width=5.8)
        right = VGroup(key, steps, mean).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(grid, right).arrange(RIGHT, buff=0.9)
        col = VGroup(q, row).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        self.place(col)
        ring = Square(side_length=0.6, stroke_color=th.BAD, stroke_width=5).move_to(grid.cells[(4, 4)])
        with self.narrate(
            "Question three: what is the chance the sum is 8, or both dice match? "
            "The sum is 8 in five cells. "
            "The dice match in six cells, down the diagonal. "
            "One cell, 4 and 4, is in both, so the general addition rule subtracts it once. "
            "Five plus six minus one gives 10 cells out of 36, which is five eighteenths. "
            "So you should expect a sum of 8 or a matching pair a little more often than one time in four."
        ) as t:
            self.play(FadeIn(grid), FadeIn(q), run_time=1.0)
            t.wait_until("The sum is 8 in")
            self.play(*[fill(grid.cells[p], self.color) for p in eights], FadeIn(key[0]), run_time=1.0)
            t.wait_until("The dice match")
            self.play(*[fill(grid.cells[p], self.colors[1]) for p in doubles if p != (4, 4)], FadeIn(key[1]),
                      run_time=1.0)
            t.wait_until("One cell")
            self.play(fill(grid.cells[(4, 4)], th.BAD, 0.3), Create(ring), FadeIn(key[2]), run_time=1.0)
            t.wait_until("Five plus six")
            self.play(steps.show(0), run_time=1.0)
            self.play(steps.show(1), run_time=1.0)
            t.wait_until("So you should")
            self.play(FadeIn(mean), run_time=0.6)

    def mistakes(self):
        self.slide("mistakes", "Common mistakes", book_section="s-common-mistakes")
        items = kit.bullets(
            [
                r"\textbf{Forgetting the overlap.} Adding $P(A)$ and $P(B)$ counts shared outcomes twice.",
                r"\textbf{Counting unequal outcomes.} $|A|/|S|$ needs every outcome equally likely.",
                r"\textbf{Reading one trial as evidence.} Three heads do not make tails due next.",
                r"\textbf{Mixing up events and outcomes.} ``Even'' is an event holding three outcomes.",
                r"\textbf{Confusing disjoint with independent.} Disjoint events rule each other out.",
            ],
            size=th.SIZE_SMALL,
            width=12.4,
            marker_color=th.BAD,
            buff=0.34,
        )
        self.place(items, "top-left")
        with self.narrate(
            "Five mistakes come up again and again. "
            "The first is forgetting the overlap: adding two probabilities when the events can both happen "
            "counts the shared outcomes twice. "
            "The second is using the counting rule on outcomes that are not equally likely. "
            "The third is treating a single trial as evidence about the rule. "
            "Three heads in a row do not make tails more likely next time. "
            "The fourth is confusing an event with an outcome: an even number is an event holding three outcomes. "
            "And the fifth is assuming disjoint means independent. "
            "Disjoint events rule each other out, so they are strongly dependent, and the next chapter defines "
            "independence properly."
        ) as t:
            for row, cue in zip(items, ["The first is", "The second", "The third", "The fourth", "And the fifth"]):
                t.wait_until(cue)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.6)
