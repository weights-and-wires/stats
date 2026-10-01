"""Chapter 5, undergraduate tier: the axioms and what follows from them.

Teaches from content/chapters/05-probability-as-measure/undergrad.md.
Numbers (checked in Python): tosses until the first head, P(B_i) = 2^-i,
partial sums 1/2, 3/4, 7/8, 15/16 and sum 1; finite additivity plus
monotonicity alone give P(head eventually) >= 1 - 2^-n for every n. Natural
density on {1, 2, 3, ...}: density({n}) = 0 for every n, density of the whole
set = 1 (lim |{1..N}|/N), so it is finitely but not countably additive
(deep/undergrad.md). P(A_n) = 1 - 2^-n for "a head
within n tosses" (0.5, 0.75, 0.875, ..., 0.99902 at n = 10); 4P2 = 12 and
C(4, 2) = 6; P(at least one 6 in ten rolls) = 1 - (5/6)^10 = 0.838, so
P(no 6) = 0.162; birthday problem P(no shared) = 0.883 (n = 10), 0.589
(n = 20), 0.493 (n = 23), 0.294 (n = 30), so P(shared) = 0.507 at 23 and
0.706 at 30; C(30, 2) = 435 pairs. The inclusion-exclusion region counts
(1, 2, 3 after adding singles; 1, 1, 0 after subtracting pairs; all 1 after
adding the triple) follow from the formula term by term.
"""

from manim import *

import kit
from kit import theme as th


def voiced(text: str, pairs: dict[str, str]) -> str:
    """The spoken form of `text`, with caption-only symbols replaced."""
    for a, b in pairs.items():
        text = text.replace(a, b)
    return text


def no_shared(n: int) -> float:
    return float(np.prod([(365 - i) / 365 for i in range(n)]))


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "Probability as a measure, from the axioms up. "
                "What does a number between zero and one attached to an event mean?"
            )
        )
        self.axioms()
        self.countable()
        self.complement_monotone()
        self.addition_rule()
        self.three_events()
        self.boole()
        self.continuity()
        self.counting()
        self.assumptions()
        self.birthday_product()
        self.birthday_curve()
        self.closing_slide(
            [
                r"Three axioms: $P(A) \ge 0$, $P(S) = 1$, countable additivity.",
                r"Complement, monotonicity, inclusion-exclusion, and Boole's inequality follow by argument.",
                r"Continuity along nested events needs countable additivity.",
                r"Permutations and combinations count large equally likely spaces.",
            ],
            narration=(
                "Here is what to keep. Three axioms define a probability: no negative values, total 1, and "
                "countable additivity. "
                "The complement rule, monotonicity, inclusion-exclusion, and Boole's inequality all follow by "
                "cutting events into disjoint pieces. "
                "Continuity along nested events is where countable additivity earns its keep. "
                "And permutations and combinations count spaces too large to list. "
                "The next chapter asks how a probability should change when you learn something."
            ),
            stepping_up=(
                r"The postgraduate lecture shows that translation-invariant length cannot be defined on every "
                r"subset of $[0,1]$, and builds "
                r"probability on $\sigma$-fields and Carath\'eodory's extension."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def axioms(self):
        self.slide("axioms", "Three axioms replace counting", book_section="s-the-axioms-of-probability")
        lead = kit.prose(r"A \textbf{probability function} $P$ gives a real number to every event in $S$.",
                         size=th.SIZE_BODY, width=None)
        items = kit.bullets(
            [
                r"$P(A) \ge 0$ for every event $A$.",
                r"$P(S) = 1$.",
                r"\textbf{Countable additivity.} For pairwise disjoint $A_1, A_2, A_3, \dots$",
            ],
            size=th.SIZE_BODY,
            width=11.5,
        )
        ax3 = kit.formula(r"P\Big(\bigcup_{i=1}^{\infty} A_i\Big) = \sum_{i=1}^{\infty} P(A_i)", color=self.color)
        note = kit.prose(
            r"Nothing here needs $S$ finite or outcomes equally likely. The counting rule $|A|/|S|$ is one "
            r"probability function that satisfies all three: a special case, not the definition.",
            size=th.SIZE_SMALL, color=th.INK_3, width=11.5,
        )
        col = VGroup(lead, items, ax3, note).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        ax3.shift(RIGHT * 0.8)
        self.place(col, "top-left")
        with self.narrate(
            "The school lecture computed probabilities by counting equally likely outcomes. "
            "That quietly assumed a finite sample space with equal weights. "
            "This lecture replaces counting with three axioms. "
            "A probability function gives a number to every event. "
            "First, no probability is negative. "
            "Second, the whole sample space has probability 1. "
            "Third, countable additivity: for any sequence of pairwise disjoint events, the probability of "
            "their union is the sum of their probabilities. "
            "Nothing here needs a finite sample space or equally likely outcomes. "
            "The counting rule is one probability function that satisfies all three axioms: a special case, "
            "not the definition."
        ) as t:
            t.wait_until("A probability function")
            self.play(FadeIn(lead), run_time=0.7)
            for row, cue in zip(items, ["First, no", "Second, the whole", "Third, countable"]):
                t.wait_until(cue)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.6)
            self.play(Write(ax3), run_time=1.4)
            t.wait_until("Nothing here needs")
            self.play(FadeIn(note), run_time=0.8)

    def countable(self):
        self.slide("countable", "Why countably many, not two", book_section="s-the-axioms-of-probability")
        setup = kit.prose(r"Toss a fair coin until the first head. $B_i$: the first head comes on toss $i$.",
                          size=th.SIZE_BODY, width=None)
        law = kit.formula(r"P(B_i) = 2^{-i}", size=th.SIZE_MATH_SMALL)
        length = 11.0
        base = Line(ORIGIN, RIGHT * length, color=th.INK_3, stroke_width=th.STROKE_AXIS)
        zero = kit.math_label("0", size=th.SIZE_LABEL).next_to(base.get_start(), DOWN, buff=0.15)
        one = kit.math_label("1", size=th.SIZE_LABEL).next_to(base.get_end(), DOWN, buff=0.15)
        pieces = VGroup()
        tags = VGroup()
        x = 0.0
        palette = [self.color, self.colors[1], self.colors[2], self.colors[3]]
        for i in range(1, 13):
            w = length * 2.0 ** (-i)
            c = palette[(i - 1) % 4]
            r = Rectangle(width=w, height=0.7, stroke_color=th.CANVAS, stroke_width=1.5,
                          fill_color=th.tint(c, 0.45), fill_opacity=1)
            r.move_to([x + w / 2, 0.35, 0])
            pieces.add(r)
            if i <= 4:
                tags.add(kit.math_label(rf"B_{i}", size=th.SIZE_LABEL, color=c).next_to(r, UP, buff=0.12))
            x += w
        dots = kit.math_label(r"\cdots", size=th.SIZE_LABEL, color=th.INK_3).next_to(pieces[5], UP, buff=0.12)
        bar = VGroup(base, zero, one, pieces, tags, dots)
        total = kit.formula(r"\tfrac12 + \tfrac14 + \tfrac18 + \cdots = 1 = P(\text{a head eventually})",
                            size=th.SIZE_MATH_SMALL, color=self.color)
        squeeze = kit.prose(
            r"Finite additivity happens to agree here: $P(\text{a head eventually}) \ge "
            r"P(B_1 \cup \dots \cup B_n) = 1 - 2^{-n}$ for every $n$.",
            size=th.SIZE_SMALL, color=th.INK_2, width=11.5,
        )
        density = kit.callout(
            "warning",
            r"Natural density on $\{1, 2, 3, \dots\}$ is finitely additive where it exists, yet "
            r"$P(\{n\}) = 0$ for every $n$ and $P(\{1, 2, 3, \dots\}) = 1 \ne 0 + 0 + \cdots$. "
            r"Axiom 3 rules it out.",
            self.tier,
            title="Finite additivity alone can fail",
            width=11.5,
            size=th.SIZE_SMALL,
        )
        col = VGroup(VGroup(setup, law).arrange(DOWN, buff=0.3, aligned_edge=LEFT), bar, total, squeeze, density)
        col.arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        self.place(col)
        text = (
            "Why countably many events, and not only two? "
            "Toss a fair coin until the first head appears. "
            "Let Bᵢ be the event that the first head comes on toss i. "
            "These events are disjoint, and Bᵢ has probability one half to the power i. "
            "The event that a head ever appears is the union of all of them, infinitely many. "
            "Countable additivity says its probability is the whole infinite sum: a half, a quarter, an eighth, "
            "and so on, which is 1. "
            "Here finite additivity happens to agree. "
            "The event contains the first n pieces, so its probability is at least 1 minus one half to the n, "
            "for every n. "
            "That luck does not hold in general. "
            "Natural density, the long-run fraction of whole numbers that lie in a set, adds correctly over "
            "finitely many disjoint sets. "
            "Yet it gives every single number probability 0, and the whole set probability 1, which is not a "
            "sum of zeros. "
            "Countable additivity rules such functions out, and long-run results such as the law of large "
            "numbers depend on it."
        )
        with self.narrate(text, say=voiced(text, {"Bᵢ": "B i"})) as t:
            t.wait_until("Toss a fair coin")
            self.play(FadeIn(setup), Create(base), FadeIn(zero), FadeIn(one), run_time=1.0)
            t.wait_until("These events are disjoint")
            self.play(Write(law), run_time=1.0)
            t.wait_until("Countable additivity says")
            anims = [FadeIn(p) for p in pieces]
            self.play(LaggedStart(*anims, lag_ratio=0.5), FadeIn(tags), FadeIn(dots), run_time=3.0)
            self.play(Write(total), run_time=1.2)
            t.wait_until("The event contains")
            self.play(FadeIn(squeeze), run_time=0.8)
            t.wait_until("Natural density")
            self.play(FadeIn(density, shift=UP * 0.1), run_time=0.8)

    def complement_monotone(self):
        self.slide("complement-monotone", "The complement and monotonicity",
                   book_section="s-basic-consequences-of-the-axioms")
        w, h = 4.6, 2.9
        r1 = Rectangle(width=w, height=h, stroke_color=th.INK_3, stroke_width=2,
                       fill_color=th.tint(self.colors[1], 0.2), fill_opacity=1)
        d1 = Circle(radius=0.95, stroke_color=self.color, fill_color=th.tint(self.color, 0.3),
                    fill_opacity=1).shift(LEFT * 0.8)
        l1 = VGroup(kit.math_label("A", size=th.SIZE_BODY, color=self.color).move_to(d1),
                    kit.math_label("A^c", size=th.SIZE_BODY, color=self.colors[1]).move_to(RIGHT * 1.3))
        pic1 = VGroup(r1, d1, l1)
        f1 = kit.formula(r"P(A) + P(A^c) = P(S) = 1", size=th.SIZE_MATH_SMALL)
        c1 = kit.prose("Disjoint, with union $S$: axioms 2 and 3.", size=th.SIZE_SMALL, color=th.INK_3, width=None)
        r2 = Rectangle(width=w, height=h, stroke_color=th.INK_3, stroke_width=2)
        big = Ellipse(width=3.6, height=2.3, stroke_color=self.colors[1], stroke_width=3)
        small = Ellipse(width=1.6, height=1.2, stroke_color=self.color, stroke_width=3,
                        fill_color=th.tint(self.color, 0.3), fill_opacity=1).shift(LEFT * 0.7)
        ring = Difference(big, small, fill_color=th.tint(self.colors[1], 0.3), fill_opacity=1, stroke_width=0)
        l2 = VGroup(kit.math_label("A", size=th.SIZE_BODY, color=self.color).move_to(small),
                    kit.math_label(r"B \setminus A", size=th.SIZE_LABEL + 2, color=self.colors[1])
                    .move_to(RIGHT * 0.85),
                    kit.math_label("B", size=th.SIZE_BODY, color=self.colors[1]).move_to([1.75, 1.1, 0]))
        pic2 = VGroup(r2, ring, big, small, l2)
        f2 = kit.formula(r"P(B) = P(A) + P(B \setminus A) \ge P(A)", size=th.SIZE_MATH_SMALL)
        c2 = kit.prose(r"$A \subseteq B$; axiom 1 makes $P(B \setminus A) \ge 0$.", size=th.SIZE_SMALL,
                       color=th.INK_3, width=None)
        left = VGroup(pic1, f1, c1).arrange(DOWN, buff=0.35)
        right = VGroup(pic2, f2, c2).arrange(DOWN, buff=0.35)
        row = VGroup(left, right).arrange(RIGHT, buff=0.9, aligned_edge=UP)
        self.place(row)
        with self.narrate(
            "Every rule the school lecture used now follows by argument alone. "
            "Take the complement. "
            "A and its complement are disjoint, and their union is S, so axioms 2 and 3 make their "
            "probabilities add to 1. "
            "Now monotonicity. "
            "If A sits inside B, split B into A and the part of B outside A. "
            "Those two pieces are disjoint, so their probabilities add, and axiom 1 says the second is not "
            "negative. "
            "So a bigger event never has a smaller probability."
        ) as t:
            t.wait_until("Take the complement")
            self.play(FadeIn(pic1), run_time=0.8)
            t.wait_until("A and its complement")
            self.play(Write(f1), FadeIn(c1), run_time=1.2)
            t.wait_until("If A sits inside B")
            self.play(Create(r2), Create(big), FadeIn(small), FadeIn(l2[0]), run_time=1.0)
            self.play(FadeIn(ring), FadeIn(l2[1]), FadeIn(l2[2]), run_time=0.8)
            t.wait_until("Those two pieces")
            self.play(Write(f2), FadeIn(c2), run_time=1.2)

    def addition_rule(self):
        self.slide("addition-rule", "The addition rule, from disjoint pieces",
                   book_section="s-basic-consequences-of-the-axioms")
        ca = Circle(radius=1.4, stroke_color=self.color, stroke_width=3).shift(LEFT * 0.85)
        cb = Circle(radius=1.4, stroke_color=self.colors[1], stroke_width=3).shift(RIGHT * 0.85)
        only_a = Difference(ca, cb, fill_color=th.tint(self.color, 0.3), fill_opacity=1, stroke_width=0)
        both = Intersection(ca, cb, fill_color=th.MARK, fill_opacity=1, stroke_width=0)
        only_b = Difference(cb, ca, fill_color=th.tint(self.colors[1], 0.3), fill_opacity=1, stroke_width=0)
        la = kit.math_label("A", size=th.SIZE_BODY, color=self.color).move_to([-2.0, 1.45, 0])
        lb = kit.math_label("B", size=th.SIZE_BODY, color=self.colors[1]).move_to([2.0, 1.45, 0])
        t_ab = kit.math_label(r"A \cap B", size=th.SIZE_LABEL, color=th.INK_2).move_to([0, 0, 0])
        t_b = kit.math_label(r"B \setminus A", size=th.SIZE_LABEL, color=self.colors[1]).move_to([1.45, 0, 0])
        venn = VGroup(only_a, both, only_b, ca, cb, la, lb, t_ab, t_b)
        d = kit.Derivation(
            [
                r"P(A \cup B) &= P(A) + P(B \setminus A)",
                r"P(B) &= P(A \cap B) + P(B \setminus A)",
                r"P(A \cup B) &= P(A) + P(B) - P(A \cap B)",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.5,
        )
        row = VGroup(venn, d).arrange(RIGHT, buff=0.8)
        self.place(row)
        with self.narrate(
            "The general addition rule comes from the same move: cut events into disjoint pieces. "
            "A union B is A together with the part of B outside A, and those two are disjoint. "
            "B itself is its overlap with A, together with that same outside part. "
            "Eliminate the outside part between the two equations. "
            "What remains is the addition rule: P of A plus P of B, minus P of A and B."
        ) as t:
            self.play(Create(ca), Create(cb), FadeIn(la), FadeIn(lb), run_time=1.0)
            t.wait_until("A union B is")
            self.play(FadeIn(only_a), FadeIn(only_b), FadeIn(t_b), d.show(0), run_time=1.2)
            t.wait_until("B itself is")
            self.play(FadeIn(both), FadeIn(t_ab), d.show(1), run_time=1.2)
            t.wait_until("Eliminate")
            self.play(d.show(2), run_time=1.2)
            self.play(Circumscribe(d.lines[2], color=self.color, buff=0.12), run_time=1.2)

    def three_events(self):
        self.slide("three-events", "Inclusion-exclusion for three events",
                   book_section="s-basic-consequences-of-the-axioms")
        r = 1.25
        centres = [np.array([-0.75, 0.43, 0]), np.array([0.75, 0.43, 0]), np.array([0, -0.87, 0])]
        cols = [self.color, self.colors[1], self.colors[2]]
        circles = VGroup(*[Circle(radius=r, stroke_color=c, stroke_width=3).move_to(p)
                           for c, p in zip(cols, centres)])
        names = VGroup(
            kit.math_label("A", size=th.SIZE_BODY, color=cols[0]).move_to([-2.05, 1.7, 0]),
            kit.math_label("B", size=th.SIZE_BODY, color=cols[1]).move_to([2.05, 1.7, 0]),
            kit.math_label("C", size=th.SIZE_BODY, color=cols[2]).move_to([0, -2.4, 0]),
        )
        # Regions: A, B, C only; AB, AC, BC only; ABC.
        spots = [(-1.3, 0.75), (1.3, 0.75), (0, -1.6), (0, 0.95), (-0.75, -0.45), (0.75, -0.45), (0, 0)]
        stages = [
            [1, 1, 1, 2, 2, 2, 3],
            [1, 1, 1, 1, 1, 1, 0],
            [1, 1, 1, 1, 1, 1, 1],
        ]

        def counts(k):
            return VGroup(*[
                kit.math_label(str(v), size=th.SIZE_BODY, color=self.color if v == 1 else th.BAD).move_to([x, y, 0])
                for v, (x, y) in zip(stages[k], spots)
            ])

        venn = VGroup(circles, names)
        lines = VGroup(
            kit.formula(r"P(A \cup B \cup C) = P(A) + P(B) + P(C)", size=th.SIZE_MATH_SMALL),
            kit.formula(r"-\, P(A \cap B) - P(A \cap C) - P(B \cap C)", size=th.SIZE_MATH_SMALL),
            kit.formula(r"+\, P(A \cap B \cap C)", size=th.SIZE_MATH_SMALL),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        lines[1].shift(RIGHT * 2.2)
        lines[2].shift(RIGHT * 2.2)
        key = kit.prose("The numbers count how often each region has been included.", size=th.SIZE_SMALL,
                        color=th.INK_3, width=6.2)
        right = VGroup(lines, key).arrange(DOWN, buff=0.6, aligned_edge=LEFT)
        row = VGroup(venn, right).arrange(RIGHT, buff=0.8)
        self.place(row)
        # The counts are built after placing, so they sit in the placed circles.
        scale = circles[0].width / (2 * r)
        origin = (circles[0].get_center() + circles[1].get_center()) / 2 - np.array([0, 0.43, 0]) * scale
        stage_mobs = []
        for k in range(3):
            g = counts(k)
            g.scale(scale, about_point=ORIGIN).shift(origin)
            stage_mobs.append(g)
        with self.narrate(
            "With three events, inclusion-exclusion needs one more correction. "
            "The numbers show how many times each region has been counted so far. "
            "Add the three probabilities: each pairwise overlap is counted twice, and the centre three times. "
            "Subtract the three pairwise overlaps. "
            "Now every region is counted once, except the centre, which was added three times and removed three "
            "times. "
            "Add the triple overlap back once, and every region is counted exactly once."
        ) as t:
            self.play(LaggedStart(*[Create(c) for c in circles], lag_ratio=0.3), FadeIn(names), run_time=1.4)
            t.wait_until("The numbers show")
            self.play(FadeIn(key), run_time=0.6)
            t.wait_until("Add the three")
            self.play(Write(lines[0]), FadeIn(stage_mobs[0]), run_time=1.4)
            t.wait_until("Subtract the three")
            self.play(Write(lines[1]), Transform(stage_mobs[0], stage_mobs[1]), run_time=1.4)
            t.wait_until("Add the triple")
            self.play(Write(lines[2]), Transform(stage_mobs[0], stage_mobs[2]), run_time=1.4)

    def boole(self):
        self.slide("boole", "Boole's inequality", book_section="s-basic-consequences-of-the-axioms")
        u = 0.85  # units per interval unit
        spans = [(0, 4), (2.5, 7), (5.5, 9)]
        pieces = [(0, 4), (4, 7), (7, 9)]
        cols = [self.color, self.colors[1], self.colors[2]]

        def bar(a, b, y, c, opacity=0.35):
            return Rectangle(width=(b - a) * u, height=0.34, stroke_color=c, stroke_width=2,
                             fill_color=th.tint(c, opacity), fill_opacity=1).move_to([(a + b) / 2 * u, y, 0])

        a_rows = VGroup(*[bar(a, b, 1.5 - 0.6 * i, c) for i, ((a, b), c) in enumerate(zip(spans, cols))])
        a_tags = VGroup(*[kit.math_label(rf"A_{i + 1}", size=th.SIZE_LABEL, color=c)
                          .next_to(a_rows[i], LEFT, buff=0.2).set_x(-0.55)
                          for i, c in enumerate(cols)])
        b_row = VGroup(*[bar(a, b, -0.9, c, 0.6) for (a, b), c in zip(pieces, cols)])
        b_tags = VGroup(*[kit.math_label(rf"B_{i + 1}", size=th.SIZE_LABEL, color=c).next_to(b_row[i], DOWN, 0.15)
                          for i, c in enumerate(cols)])
        rule = DashedLine([-0.9, -0.3, 0], [9 * u + 0.2, -0.3, 0], color=th.RULE_STRONG, stroke_width=1.5)
        pic = VGroup(a_rows, a_tags, rule, b_row, b_tags)
        defs = kit.formula(r"B_1 = A_1, \quad B_i = A_i \setminus (A_1 \cup \dots \cup A_{i-1})",
                           size=th.SIZE_MATH_SMALL)
        bound = kit.formula(r"P\Big(\bigcup_{i=1}^{n} A_i\Big) = \sum_{i=1}^{n} P(B_i) \le \sum_{i=1}^{n} P(A_i)",
                            size=th.SIZE_MATH_SMALL, color=self.color)
        note = kit.prose("It holds whether or not the events overlap or depend on each other.", size=th.SIZE_SMALL,
                         color=th.INK_3, width=None)
        col = VGroup(pic, defs, bound, note).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "Boole's inequality bounds the probability of a union without any exact accounting. "
            "Rewrite the union as disjoint pieces. "
            "B1 is A1, and each later B is its own A with everything before it removed. "
            "The pieces are disjoint and have the same union, so axiom 3 adds them exactly. "
            "Each piece sits inside its own A, so by monotonicity its probability is no larger. "
            "So the probability of the union is at most the sum of the individual probabilities, whether or not "
            "the events overlap. "
            "Later chapters on multiple testing lean on exactly this bound."
        ) as t:
            self.play(LaggedStart(*[FadeIn(b) for b in a_rows], lag_ratio=0.3), FadeIn(a_tags), run_time=1.4)
            t.wait_until("B1 is A1")
            self.play(Create(rule), FadeIn(defs), run_time=0.8)
            for i in range(3):
                self.play(TransformFromCopy(a_rows[i], b_row[i]), FadeIn(b_tags[i]), run_time=0.8)
            t.wait_until("Each piece sits")
            self.play(Write(bound), run_time=1.4)
            t.wait_until("So the probability of the union")
            self.play(FadeIn(note), run_time=0.6)

    def continuity(self):
        self.slide("continuity", "Continuity of probability", book_section="s-continuity-of-probability")
        ax = kit.axes([0, 10.5, 1], [0, 1.1, 0.25], width=6.4, height=3.6, x_numbers=[1, 2, 4, 6, 8, 10],
                      y_numbers=[0, 1], decimals=0, x_label="n")
        limit = DashedLine(ax.c2p(0, 1), ax.c2p(10.5, 1), color=th.INK_4, stroke_width=th.STROKE_AXIS)
        lim_l = kit.math_label(r"P(A) = 1", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax.c2p(10.5, 1), UP, 0.12)
        lim_l.align_to(ax.c2p(10.5, 1), RIGHT)
        dots = VGroup(*[Dot(ax.c2p(n, 1 - 2.0 ** (-n)), radius=0.07, color=self.color) for n in range(1, 11)])
        steps = VGroup(*[Line(ax.c2p(n, 1 - 2.0 ** (-(n - 1))), ax.c2p(n, 1 - 2.0 ** (-n)), color=self.colors[1],
                              stroke_width=4) for n in range(2, 11)])
        tag = kit.math_label(r"P(A_n) = 1 - 2^{-n}", size=th.SIZE_LABEL, color=self.color)
        tag.move_to(ax.c2p(7.6, 0.28))
        half_l = kit.math_label("0.5", size=th.SIZE_LABEL - 2, color=th.INK_3).next_to(ax.c2p(0, 0.5), LEFT, buff=0.14)
        ax.add(half_l)
        plot = VGroup(ax, limit, lim_l, dots, steps, tag)
        d = kit.Derivation(
            [
                r"A_1 \subseteq A_2 \subseteq \cdots, \quad A = \textstyle\bigcup_n A_n",
                r"B_1 = A_1, \quad B_n = A_n \setminus A_{n-1}",
                r"P(A_n) &= \textstyle\sum_{i=1}^{n} P(B_i)",
                r"P(A) &= \textstyle\sum_{i=1}^{\infty} P(B_i) = \lim_{n \to \infty} P(A_n)",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.4,
        )
        ex = kit.prose(r"Coin: $A_n$ = a head within $n$ tosses; $B_n$ = the first head on toss $n$.",
                       size=th.SIZE_SMALL, color=th.INK_3, width=5.9)
        right = VGroup(d, ex).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.6)
        self.place(row)
        text = (
            "Countable additivity pays off in continuity of probability. "
            "Take an increasing sequence of events, each inside the next, with union A. "
            "Cut A into new pieces: Bₙ is the part of Aₙ not already in the event before it. "
            "The pieces are disjoint, and the probability of Aₙ is the sum of the first n of them. "
            "Axiom 3 says the whole infinite sum is the probability of A. "
            "So the probability of Aₙ tends to the probability of A. "
            "For the coin, Aₙ is a head within n tosses, and its probability, 1 minus one half to the n, "
            "climbs to 1. "
            "Without countable additivity, this limit would have no justification."
        )
        with self.narrate(text, say=voiced(text, {"Aₙ": "A n", "Bₙ": "B n"})) as t:
            t.wait_until("Take an increasing")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("Cut A into")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("The pieces are disjoint")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("Axiom 3 says")
            self.play(d.show(3), run_time=1.0)
            t.wait_until("For the coin")
            self.play(Create(ax), Create(limit), FadeIn(lim_l), FadeIn(ex), run_time=1.0)
            self.play(FadeIn(dots[0]), run_time=0.3)
            for i in range(1, 10):
                self.play(Create(steps[i - 1]), FadeIn(dots[i]), run_time=0.3)
            self.play(FadeIn(tag), run_time=0.6)

    def counting(self):
        self.slide("counting", "Counting ordered and unordered choices",
                   book_section="s-counting-for-large-or-structured-sample-spaces")
        letters = "abcd"
        cell = 0.8
        cells = {}
        grid = VGroup()
        for i in range(4):
            for j in range(4):
                sq = Square(side_length=cell, stroke_color=th.RULE_STRONG, stroke_width=1.5,
                            fill_color=th.SUNK if i == j else th.RAISE, fill_opacity=1)
                sq.move_to([(j - 1.5) * cell, (1.5 - i) * cell, 0])
                txt = kit.math_label(letters[i] + letters[j], size=th.SIZE_LABEL + 2, color=th.INK_2).move_to(sq)
                txt.set_z_index(1)
                if i == j:
                    txt.set_opacity(0)
                c = VGroup(sq, txt)
                c.square, c.txt = sq, txt
                cells[(i, j)] = c
                grid.add(c)
        heads = VGroup(
            *[kit.math_label(letters[j], size=th.SIZE_LABEL, color=th.INK_3).move_to([(j - 1.5) * cell, 2 * cell + 0.3, 0])
              for j in range(4)],
            *[kit.math_label(letters[i], size=th.SIZE_LABEL, color=th.INK_3).move_to([-2 * cell - 0.3, (1.5 - i) * cell, 0])
              for i in range(4)],
        )
        cap1 = kit.label("second", size=th.SIZE_LABEL, color=th.INK_4).next_to(heads[:4], UP, buff=0.12)
        cap2 = kit.label("first", size=th.SIZE_LABEL, color=th.INK_4).rotate(PI / 2).next_to(heads[4:], LEFT, 0.12)
        pic = VGroup(grid, heads, cap1, cap2)
        f0 = kit.prose(r"\textbf{Multiplication principle:} $n_1 \times n_2 \times \cdots \times n_k$ outcomes.",
                       size=th.SIZE_SMALL, width=6.3)
        f1 = kit.formula(r"P^n_r = \frac{n!}{(n-r)!}", r"\quad P^4_2 = 4 \times 3 = 12", size=th.SIZE_MATH_SMALL)
        f2 = kit.formula(r"\binom{n}{r} = \frac{n!}{r!\,(n-r)!}", r"\quad \binom{4}{2} = \frac{12}{2!} = 6",
                         size=th.SIZE_MATH_SMALL)
        f1[1].set_color(self.color)
        f2[1].set_color(self.color)
        right = VGroup(f0, f1, f2).arrange(DOWN, buff=0.55, aligned_edge=LEFT)
        row = VGroup(pic, right).arrange(RIGHT, buff=0.8)
        self.place(row)
        upper = [cells[(i, j)] for i in range(4) for j in range(4) if i < j]
        lower = [cells[(i, j)] for i in range(4) for j in range(4) if i > j]
        with self.narrate(
            "When outcomes are equally likely but too many to list, three counting rules replace listing. "
            "The multiplication principle: a procedure with k steps has the product of the numbers of choices "
            "at each step as its number of outcomes. "
            "Choose two of the four letters a, b, c, and d, in order. "
            "Four choices, then three, gives 12 ordered pairs: the permutation count, n factorial over n minus r "
            "factorial. "
            "If order does not matter, each selection was counted twice, once in each order. "
            "Divide by 2 factorial, and 6 selections remain: the combination count, 4 choose 2."
        ) as t:
            self.play(FadeIn(heads), FadeIn(cap1), FadeIn(cap2), FadeIn(grid), run_time=1.0)
            t.wait_until("The multiplication principle")
            self.play(FadeIn(f0), run_time=0.8)
            t.wait_until("Four choices")
            self.play(*[c.square.animate.set_fill(th.tint(self.color, 0.3)) for c in upper + lower],
                      Write(f1), run_time=1.4)
            t.wait_until("If order does not matter")
            self.play(*[c.square.animate.set_fill(th.RAISE) for c in lower],
                      *[c.txt.animate.set_opacity(0.25) for c in lower], run_time=1.2)
            t.wait_until("Divide by 2")
            self.play(Write(f2), run_time=1.4)

    def assumptions(self):
        self.slide("assumptions", "Assumptions, and when they fail", book_section="s-assumptions-and-when-they-fail")
        items = kit.bullets(
            [
                r"\textbf{Countable additivity is an axiom.} Set functions that are only finitely additive can "
                r"fail it, and they support no limit theorems.",
                r"\textbf{Equal likelihood is a model.} $|A|/|S|$ is right only when the physical set-up gives "
                r"equal weights.",
                r"\textbf{Boole's inequality allows dependence.} That is why it controls many events at once.",
                r"\textbf{Without replacement, factors shrink.} Each draw changes what the next can take.",
            ],
            size=th.SIZE_SMALL,
            width=6.6,
            buff=0.3,
        )
        length = 5.2
        p = 1 - (5 / 6) ** 10
        yes = Rectangle(width=length * p, height=0.6, stroke_width=0, fill_color=th.tint(self.color, 0.55),
                        fill_opacity=1)
        no = Rectangle(width=length * (1 - p), height=0.6, stroke_width=0, fill_color=th.tint(self.colors[1], 0.55),
                       fill_opacity=1)
        VGroup(yes, no).arrange(RIGHT, buff=0)
        half = DashedLine(yes.get_left() + RIGHT * length / 2 + UP * 0.55, yes.get_left() + RIGHT * length / 2
                          + DOWN * 0.55, color=th.BAD, stroke_width=3)
        l_yes = kit.prose(r"at least one 6: $0.838$", size=th.SIZE_LABEL, color=self.color, width=None)
        l_yes.next_to(yes, DOWN, buff=0.4).align_to(yes, LEFT)
        l_no = kit.prose(r"no 6: $0.162$", size=th.SIZE_LABEL, color=self.colors[1], width=None)
        l_no.next_to(l_yes, DOWN, buff=0.15).align_to(yes, LEFT)
        l_half = kit.prose(r"``equally likely'' would say $0.5$", size=th.SIZE_LABEL, color=th.BAD, width=None)
        l_half.next_to(half, UP, buff=0.12)
        cap = kit.prose("Ten rolls of a fair die: two events, far from equally likely.", size=th.SIZE_SMALL,
                        color=th.INK_3, width=5.4)
        pic = VGroup(cap, VGroup(l_half, half, yes, no, l_yes, l_no)).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(items, pic).arrange(RIGHT, buff=0.7)
        self.place(row)
        with self.narrate(
            "Four assumptions sit under this lecture. "
            "First, countable additivity is an axiom, not a derived fact. "
            "Some set functions that are only finitely additive fail it, and they cannot support continuity or "
            "the law of large numbers. "
            "Second, equally likely outcomes are a modelling assumption. "
            "In ten rolls of a die, at least one 6 and no 6 are two events, but the first has probability 0.838. "
            "Calling them equally likely gives a wrong answer with no warning. "
            "Third, Boole's inequality holds whatever the dependence, which is what makes it useful. "
            "Fourth, sampling without replacement changes the count at each draw, so the factors shrink."
        ) as t:
            cues = ["First, countable", "Second, equally", "Third, Boole", "Fourth, sampling"]
            for i, cue in enumerate(cues):
                t.wait_until(cue)
                self.play(FadeIn(items[i], shift=RIGHT * 0.15), run_time=0.6)
                if i == 1:
                    t.wait_until("In ten rolls")
                    self.play(FadeIn(cap), GrowFromEdge(yes, LEFT), run_time=1.0)
                    self.play(GrowFromEdge(no, LEFT), FadeIn(l_yes), FadeIn(l_no), run_time=0.8)
                    t.wait_until("Calling them")
                    self.play(Create(half), FadeIn(l_half), run_time=0.8)

    def birthday_product(self):
        self.slide("birthday", "The birthday problem", book_section="s-a-worked-example")
        f = kit.formula(r"P(\text{no shared birthday}) = \frac{365 \times 364 \times \cdots \times (365 - n + 1)}{365^n}",
                        size=th.SIZE_MATH_SMALL)
        length = 10.0
        frame = Rectangle(width=length, height=0.7, stroke_color=th.INK_3, stroke_width=2)
        n_t = ValueTracker(1)
        concl = kit.Derivation(
            [
                r"P(\text{shared}) &= 1 - 0.294 \approx 0.706 \qquad (n = 30)",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        placeholder = kit.math_label(r"n = 30\colon\ 0.294", size=th.SIZE_BODY)
        col = VGroup(f, frame, placeholder, concl).arrange(DOWN, buff=0.6, aligned_edge=LEFT)
        self.place(col)
        anchor = placeholder.get_center()
        left_x = placeholder.get_left()[0]
        placeholder.set_opacity(0)

        def bar():
            q = no_shared(int(round(n_t.get_value())))
            r = Rectangle(width=max(length * q, 1e-3), height=0.7, stroke_width=0,
                          fill_color=th.tint(self.color, 0.5), fill_opacity=1)
            r.align_to(frame, LEFT).align_to(frame, DOWN)
            return r

        def readout():
            n = int(round(n_t.get_value()))
            lab = kit.math_label(rf"n = {n}\colon\ {no_shared(n):.3f}", size=th.SIZE_BODY, color=self.color)
            lab.move_to(anchor).align_to([left_x, 0, 0], LEFT)
            return lab

        live_bar = always_redraw(bar)
        live_read = always_redraw(readout)
        with self.narrate(
            "The birthday problem asks: with n people in a room, ignoring 29 February, what is the chance that at "
            "least two share a birthday? "
            "Complementing is easier than counting matches. "
            "Seat people one at a time. "
            "The first can have any birthday, the second must avoid one day, and the third must avoid two. "
            "So the chance of no shared birthday is 365 times 364, and so on, divided by 365 to the power n. "
            "Watch it shrink as people arrive. "
            "With 30 people it has fallen to about 0.294. "
            "So the chance that at least two share a birthday is about 0.706."
        ) as t:
            t.wait_until("Seat people")
            self.play(Create(frame), run_time=0.6)
            self.add(live_bar, live_read)
            t.wait_until("So the chance of no")
            self.play(Write(f), run_time=1.6)
            t.wait_until("Watch it shrink")
            self.play(n_t.animate.set_value(30), run_time=t.until("With 30 people") + 0.3, rate_func=linear)
            t.wait_until("So the chance that at least")
            self.play(concl.show(0), run_time=1.0)

    def birthday_curve(self):
        self.slide("birthday-curve", "It counts pairs, not people", book_section="s-a-worked-example")
        ax = kit.axes([0, 60, 10], [0, 1, 0.25], width=7.6, height=3.8, x_numbers=[0, 10, 20, 30, 40, 50, 60],
                      y_numbers=[0, 1], decimals=0, x_label=r"n \text{ people}")
        half = DashedLine(ax.c2p(0, 0.5), ax.c2p(60, 0.5), color=th.INK_4, stroke_width=1.5)
        curve = ax.plot(lambda n: 1 - no_shared(int(round(n))) if n >= 1 else 0.0, x_range=[1, 60, 1],
                        color=self.color, stroke_width=th.STROKE_CURVE)
        marks = VGroup()
        for n, side in [(23, RIGHT), (30, RIGHT)]:
            p = 1 - no_shared(n)
            dot = Dot(ax.c2p(n, p), radius=0.08, color=self.colors[1])
            lab = kit.math_label(rf"{n}\colon\ {p:.3f}", size=th.SIZE_LABEL, color=self.colors[1])
            lab.next_to(dot, side, buff=0.15)
            marks.add(VGroup(dot, lab))
        marks[0][1].shift(DOWN * 0.25)
        half_l = kit.math_label("0.5", size=th.SIZE_LABEL - 2, color=th.INK_3).next_to(ax.c2p(0, 0.5), LEFT, buff=0.14)
        ax.add(half_l)
        plot = VGroup(ax, half, curve, marks)
        pairs = kit.formula(r"\binom{30}{2} = 435 \text{ pairs}", size=th.SIZE_MATH_SMALL, color=self.color)
        note = kit.prose("Thirty people give 435 pairs to compare, and any one pair could match.",
                         size=th.SIZE_SMALL, color=th.INK_3, width=4.4)
        right = VGroup(pairs, note).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.7)
        self.place(row)
        with self.narrate(
            "Here is the whole curve, computed the same way for every group size. "
            "The chance passes one half at 23 people. "
            "At 30 people it is about 0.706. "
            "The answer surprises most people because it counts pairs, not people. "
            "Thirty people make 435 pairs, and any one of them could share a birthday."
        ) as t:
            self.play(Create(ax), Create(half), run_time=0.8)
            self.play(Create(curve), run_time=1.6)
            t.wait_until("The chance passes")
            self.play(FadeIn(marks[0]), run_time=0.6)
            t.wait_until("At 30 people")
            self.play(FadeIn(marks[1]), run_time=0.6)
            t.wait_until("Thirty people make")
            self.play(Write(pairs), FadeIn(note), run_time=1.2)
