"""Chapter 6, school tier: conditional probability, independence, and Bayes.

Teaches from content/chapters/06-conditioning-and-bayes/school.md. Numbers
(checked in Python): die A=even, B={4,5,6} ("above 3"): P(A)=1/2,
P(A|B)=2/3; factory P(defective)=0.70*0.02+0.30*0.06=0.032;
P(A|defective)=(0.70*0.02)/0.032=0.4375 (spoken as about 0.44); fine rates 1-0.02=0.98 and
1-0.06=0.94; screening with prevalence 0.01,
sensitivity=specificity=0.99 on 10000 students: 100 with condition, 9900
without; 99 true positives, 99 false positives; P(condition|positive)=
99/198=0.50.
"""

from manim import *

import kit
from kit import theme as th


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "Conditioning and Bayes. "
                "How should evidence change what you believe?"
            )
        )
        self.given_that()
        self.independence()
        self.factory()
        self.bayes_flip()
        self.screening_setup()
        self.screening_counts()
        self.screening_answer()
        self.mistakes()
        self.closing_slide(
            [
                r"$P(A\mid B)=P(A\cap B)/P(B)$: restrict attention to $B$.",
                r"Independent $\neq$ mutually exclusive.",
                r"Law of total probability builds $P(B)$ from pieces.",
                r"Bayes reverses the conditioning; rare conditions change the answer.",
            ],
            narration=(
                "Here is what to keep. Conditional probability restricts attention to the part of the world "
                "you still consider. "
                "Independence is not the same as mutually exclusive: they point in nearly opposite directions. "
                "The law of total probability builds an overall chance from pieces that cover everything. "
                "Bayes' theorem reverses the conditioning, and for a rare condition a highly accurate test can "
                "still leave a positive result far from certain. "
                "The next chapter replaces events with random variables."
            ),
            stepping_up=(
                r"The undergraduate lecture shows that $P(\cdot \mid B)$ is itself a probability measure, "
                r"and rebuilds Bayes in odds form for stacking evidence."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def given_that(self):
        self.slide("given-that", "Given that: restrict the world", book_section="s-the-idea")
        rect = Rectangle(width=6.4, height=3.6, stroke_color=th.INK_3, stroke_width=2)
        b = Ellipse(width=3.6, height=2.6, stroke_color=self.colors[1], stroke_width=3,
                    fill_color=th.tint(self.colors[1], 0.2), fill_opacity=1).shift(RIGHT * 0.4)
        a = Ellipse(width=2.4, height=1.8, stroke_color=self.color, stroke_width=3,
                    fill_color=th.tint(self.color, 0.35), fill_opacity=1).shift(LEFT * 0.55 + UP * 0.15)
        # Overlap region emphasis via intersection shade on top
        lens = Intersection(a, b, fill_color=th.MARK, fill_opacity=1, stroke_width=0)
        la = kit.math_label("A", size=th.SIZE_BODY, color=self.color).move_to([-1.7, 1.0, 0])
        lb = kit.math_label("B", size=th.SIZE_BODY, color=self.colors[1]).move_to([2.35, 1.2, 0])
        lab_ab = kit.math_label(r"A\cap B", size=th.SIZE_LABEL, color=th.INK).move_to(lens)
        ls = kit.math_label("S", size=th.SIZE_LABEL, color=th.INK_3).next_to(rect.get_corner(UL), DR, 0.15)
        pic = VGroup(rect, b, a, lens, la, lb, ls, lab_ab)
        formula = kit.formula(r"P(A \mid B) = \frac{P(A \cap B)}{P(B)}")
        note = kit.prose(
            r"Ordinary probability asks what fraction of $S$ is covered by $A$. "
            r"Conditional probability asks what fraction of $B$ is covered by $A$.",
            size=th.SIZE_SMALL, color=th.INK_3, width=5.8,
        )
        right = VGroup(formula, note).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(pic, right).arrange(RIGHT, buff=0.7)
        self.place(row)
        with self.narrate(
            "Start with a phrase you already use: given that. "
            "Picture the sample space as a rectangle, and an event as a region inside it. "
            "Ordinary probability asks what fraction of the whole rectangle an event covers. "
            "Conditional probability asks a narrower question. "
            "Once you are told that B has happened, you throw away everything outside B, "
            "and ask what fraction of B is covered by A. "
            "That fraction is P of A given B: the probability of A and B, divided by the probability of B. "
            "Learning that B happened does not change the world. It changes which part you are still considering."
        ) as t:
            self.play(Create(rect), FadeIn(ls), run_time=0.8)
            t.wait_until("Ordinary probability")
            self.play(FadeIn(a), FadeIn(la), run_time=0.8)
            t.wait_until("Once you are told")
            self.play(FadeIn(b), FadeIn(lb), FadeIn(lens), FadeIn(lab_ab), run_time=1.0)
            t.wait_until("That fraction is")
            self.play(Write(formula), run_time=1.4)
            t.wait_until("Learning that B")
            self.play(FadeIn(note), run_time=0.7)

    def independence(self):
        self.slide("independence", "Independent is not mutually exclusive", book_section="s-the-idea")
        # Die: A = even {2,4,6}, B = above 3 {4,5,6} — matches the book's intended 2/3 calculation.
        faces = VGroup()
        for n in range(1, 7):
            box = RoundedRectangle(width=0.95, height=0.95, corner_radius=0.14, stroke_color=th.INK_3,
                                   stroke_width=2, fill_color=th.RAISE, fill_opacity=1)
            num = kit.math_label(str(n), size=th.SIZE_BODY).move_to(box)
            faces.add(VGroup(box, num))
        faces.arrange(RIGHT, buff=0.28)
        f_ind = kit.formula(r"P(A \mid B) = P(A)", size=th.SIZE_MATH_SMALL)
        f_me = kit.formula(r"P(A \cap B) = 0", size=th.SIZE_MATH_SMALL)
        ind = kit.callout(
            "definition",
            r"\textbf{Independent:} learning about one changes nothing about the other.",
            self.tier, width=6.0, size=th.SIZE_SMALL,
        )
        mex = kit.callout(
            "warning",
            r"\textbf{Mutually exclusive:} cannot both happen. Then $P(A\mid B)=0$ — a large change.",
            self.tier, width=6.0, size=th.SIZE_SMALL,
        )
        eg = kit.prose(
            r"Die: $A=$ even, $B=$ above 3. Then $P(A)=\tfrac12$, but $P(A\mid B)=\tfrac23$. Not independent.",
            size=th.SIZE_SMALL, color=self.color, width=12.0,
        )
        defs = VGroup(VGroup(ind, f_ind).arrange(DOWN, buff=0.3),
                      VGroup(mex, f_me).arrange(DOWN, buff=0.3)).arrange(RIGHT, buff=0.5, aligned_edge=UP)
        col = VGroup(faces, defs, eg).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "Two events are independent when learning about one tells you nothing about the other: "
            "P of A given B equals P of A. "
            "Students often mix that up with mutually exclusive events, which cannot happen together at all. "
            "Those are close to the opposite of independent. "
            "If A and B are mutually exclusive and you learn B happened, then A becomes impossible. "
            "Here is a die. Let A be even, and B be above 3. "
            "Shaded faces are even; outlined faces are above 3. "
            "Knowing the result is above 3 leaves three outcomes, two of which are even, so P of A given B "
            "is two thirds, while P of A alone is one half. "
            "These two events are not independent."
        ) as t:
            self.play(LaggedStart(*[FadeIn(f) for f in faces], lag_ratio=0.1), run_time=1.0)
            t.wait_until("Two events are independent")
            self.play(FadeIn(ind, shift=UP * 0.1), Write(f_ind), run_time=1.0)
            t.wait_until("Students often mix")
            self.play(FadeIn(mex, shift=UP * 0.1), Write(f_me), run_time=1.0)
            t.wait_until("Here is a die")
            # A = even {2,4,6} fill; B = above 3 {4,5,6} stroke. Overlap {4,6} gets both.
            self.play(
                faces[1][0].animate.set_fill(th.tint(self.color, 0.35)),
                faces[3][0].animate.set_fill(th.tint(self.color, 0.35)).set_stroke(color=self.colors[1], width=3),
                faces[5][0].animate.set_fill(th.tint(self.color, 0.35)).set_stroke(color=self.colors[1], width=3),
                faces[4][0].animate.set_stroke(color=self.colors[1], width=3),
                FadeIn(eg),
                run_time=1.2,
            )

    def factory(self):
        self.slide("factory", "A factory: the law of total probability", book_section="s-the-idea")
        # Tree diagram
        root = Dot(ORIGIN, radius=0.08, color=th.INK)
        a_end = LEFT * 2.8 + DOWN * 1.6
        b_end = RIGHT * 2.8 + DOWN * 1.6
        a_line = Line(ORIGIN, a_end, color=self.color, stroke_width=4)
        b_line = Line(ORIGIN, b_end, color=self.colors[1], stroke_width=4)
        a_def = a_end + DOWN * 1.5 + LEFT * 0.9
        a_ok = a_end + DOWN * 1.5 + RIGHT * 0.9
        b_def = b_end + DOWN * 1.5 + LEFT * 0.9
        b_ok = b_end + DOWN * 1.5 + RIGHT * 0.9
        a_d_line = Line(a_end, a_def, color=th.BAD, stroke_width=3)
        a_o_line = Line(a_end, a_ok, color=th.INK_4, stroke_width=3)
        b_d_line = Line(b_end, b_def, color=th.BAD, stroke_width=3)
        b_o_line = Line(b_end, b_ok, color=th.INK_4, stroke_width=3)
        labels = VGroup(
            kit.prose(r"$0.70$", size=th.SIZE_LABEL, color=self.color, width=None).next_to(
                a_line.get_center(), UL, 0.05),
            kit.prose(r"$0.30$", size=th.SIZE_LABEL, color=self.colors[1], width=None).next_to(
                b_line.get_center(), UR, 0.05),
            kit.label("A", size=th.SIZE_LABEL, color=self.color, weight=SEMIBOLD).next_to(a_end, UP, 0.12),
            kit.label("B", size=th.SIZE_LABEL, color=self.colors[1], weight=SEMIBOLD).next_to(b_end, UP, 0.12),
            kit.prose(r"def $0.02$", size=th.SIZE_LABEL, color=th.BAD, width=None).next_to(a_def, DOWN, 0.1),
            kit.prose(r"def $0.06$", size=th.SIZE_LABEL, color=th.BAD, width=None).next_to(b_def, DOWN, 0.1),
            kit.prose(r"fine $0.98$", size=th.SIZE_LABEL, color=th.INK_3, width=None).next_to(a_ok, DOWN, 0.1),
            kit.prose(r"fine $0.94$", size=th.SIZE_LABEL, color=th.INK_3, width=None).next_to(b_ok, DOWN, 0.1),
        )
        tree = VGroup(a_line, b_line, a_d_line, a_o_line, b_d_line, b_o_line, root, labels)
        formula = kit.formula(
            r"P(\text{def}) = 0.70\times 0.02 + 0.30\times 0.06 = 0.032",
            size=th.SIZE_MATH_SMALL, color=self.color,
        )
        note = kit.prose(
            r"Split into non-overlapping pieces that cover everything; weight each piece; add.",
            size=th.SIZE_SMALL, color=th.INK_3, width=11.5,
        )
        col = VGroup(tree, formula, note).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "A factory has two machines. "
            "Machine A makes 70 percent of all bulbs, and 2 percent of its bulbs are defective. "
            "Machine B makes the remaining 30 percent, and 6 percent of its bulbs are defective. "
            "What fraction of all bulbs are defective? "
            "A tree makes this concrete: first split by machine, then by defective or fine. "
            "Multiply along each defective path, and add. "
            "That is 0.014 plus 0.018, which is 0.032. "
            "This is the law of total probability: split the sample space into non-overlapping pieces that "
            "cover everything, find the event inside each piece, and add the weighted pieces."
        ) as t:
            t.wait_until("Machine A makes")
            self.play(Create(a_line), FadeIn(labels[0]), FadeIn(labels[2]), FadeIn(root), run_time=0.9)
            t.wait_until("Machine B makes")
            self.play(Create(b_line), FadeIn(labels[1]), FadeIn(labels[3]), run_time=0.9)
            t.wait_until("A tree makes")
            self.play(Create(a_d_line), Create(a_o_line), Create(b_d_line), Create(b_o_line),
                      FadeIn(labels[4]), FadeIn(labels[5]), FadeIn(labels[6]), FadeIn(labels[7]),
                      run_time=1.2)
            t.wait_until("That is 0.014")
            self.play(Write(formula), run_time=1.4)
            t.wait_until("This is the law")
            self.play(FadeIn(note), run_time=0.7)

    def bayes_flip(self):
        self.slide("bayes-flip", "Turning the question around", book_section="s-the-idea")
        forward = kit.formula(r"P(\text{def} \mid A) = 0.02", size=th.SIZE_MATH_SMALL)
        reverse = kit.formula(
            r"P(A \mid \text{def}) = \frac{P(A)\,P(\text{def}\mid A)}{P(\text{def})}",
            size=th.SIZE_MATH_SMALL, color=self.color,
        )
        value = kit.formula(r"= \frac{0.70\times 0.02}{0.032} = 0.4375", size=th.SIZE_MATH_SMALL,
                            color=self.color)
        note = kit.prose(
            r"Bayes' theorem is the definition of conditional probability, applied forwards and backwards. "
            r"The denominator is the law of total probability.",
            size=th.SIZE_SMALL, color=th.INK_3, width=11.5,
        )
        heads = VGroup(
            kit.label("Cause to effect", size=th.SIZE_LABEL, color=th.INK_3, weight=SEMIBOLD),
            kit.label("Effect to cause", size=th.SIZE_LABEL, color=self.color, weight=SEMIBOLD),
        )
        col = VGroup(heads[0], forward, heads[1], reverse, value, note).arrange(
            DOWN, buff=0.35, aligned_edge=LEFT)
        self.place(col, "top-left")
        with self.narrate(
            "The manager can now ask the reverse question. "
            "You already know the forward direction: a bulb from machine A is defective with probability 0.02. "
            "Given that a bulb is defective, what is the chance it came from machine A? "
            "That reverse question, from effect back to cause, is answered by Bayes' theorem. "
            "The numerator is the probability of the A-and-defective path. "
            "The denominator is the overall defective probability from the previous slide. "
            "So the chance is 0.014 over 0.032, about 0.44. "
            "Bayes' theorem is not a separate fact to memorise. "
            "It is the definition of conditional probability, applied twice, and divided through."
        ) as t:
            t.wait_until("You already know")
            self.play(FadeIn(heads[0]), Write(forward), run_time=1.0)
            t.wait_until("That reverse question")
            self.play(FadeIn(heads[1]), Write(reverse), run_time=1.4)
            t.wait_until("So the chance is")
            self.play(Write(value), run_time=1.2)
            t.wait_until("Bayes' theorem is not")
            self.play(FadeIn(note), run_time=0.7)

    def screening_setup(self):
        self.slide("screening-setup", "A rare condition and a 99% test", book_section="s-a-worked-example")
        facts = kit.bullets(
            [
                r"Prevalence: $1\%$ of students have the eye condition.",
                r"Sensitivity: $99\%$ of those with it test positive.",
                r"Specificity: $99\%$ of those without it test negative.",
            ],
            size=th.SIZE_BODY,
            width=12.0,
        )
        ask = kit.callout(
            "example",
            r"A student's test is positive. What is $P(\text{condition}\mid\text{positive})$?",
            self.tier,
            width=12.2,
            size=th.SIZE_SMALL,
        )
        plan = kit.prose(
            r"Work with a concrete population of $10{,}000$ students so every count stays visible.",
            size=th.SIZE_SMALL, color=th.INK_3, width=12.0,
        )
        col = VGroup(facts, ask, plan).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col, "top-left")
        with self.narrate(
            "Now the health camp. "
            "The eye condition affects 1 percent of students. "
            "The screening test correctly flags 99 percent of students who have it, and correctly clears "
            "99 percent of students who do not. "
            "A student's test comes back positive. "
            "What is the chance they actually have the condition? "
            "Work with a concrete population of ten thousand students, so the arithmetic stays visible."
        ) as t:
            t.wait_until("The eye condition")
            self.play(FadeIn(facts[0], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("The screening test")
            self.play(FadeIn(facts[1], shift=RIGHT * 0.15), FadeIn(facts[2], shift=RIGHT * 0.15), run_time=0.8)
            t.wait_until("A student's test")
            self.play(FadeIn(ask, shift=UP * 0.1), run_time=0.8)
            t.wait_until("Work with a concrete")
            self.play(FadeIn(plan), run_time=0.7)

    def screening_counts(self):
        self.slide("screening-counts", "True positives and false positives", book_section="s-a-worked-example")
        # Two bars: with / without condition, then split by test
        with_box = RoundedRectangle(width=1.7, height=2.4, corner_radius=0.1, stroke_color=self.color,
                                    stroke_width=2, fill_color=th.tint(self.color, 0.2), fill_opacity=1)
        without_box = RoundedRectangle(width=9.4, height=2.4, corner_radius=0.1, stroke_color=self.colors[1],
                                       stroke_width=2, fill_color=th.tint(self.colors[1], 0.15), fill_opacity=1)
        t_with = kit.math_label(r"100", size=th.SIZE_LABEL, color=self.color)
        t_with.next_to(with_box, UP, buff=0.15)
        t_without = kit.math_label(r"9{,}900", size=th.SIZE_LABEL, color=self.colors[1])
        t_without.next_to(without_box, UP, buff=0.15)
        tp = kit.prose(r"$99$ true$+$", size=th.SIZE_LABEL, color=self.color, width=None).move_to(with_box)
        fp = kit.prose(r"$99$ false$+$", size=th.SIZE_LABEL, color=th.BAD, width=None).move_to(without_box)
        scale_note = kit.prose(
            r"Widths are not to scale: $100$ against $9{,}900$.",
            size=th.SIZE_LABEL, color=th.INK_3, width=None,
        )
        steps = kit.Derivation(
            [
                r"10{,}000 \times 0.01 &= 100 \text{ with the condition}",
                r"100 \times 0.99 &= 99 \text{ true positives}",
                r"9{,}900 \times 0.01 &= 99 \text{ false positives}",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.4,
        )
        left = VGroup(t_with, with_box).arrange(DOWN, buff=0.15)
        right = VGroup(t_without, without_box).arrange(DOWN, buff=0.15)
        row = VGroup(left, right).arrange(RIGHT, buff=0.35, aligned_edge=DOWN)
        tp.move_to(with_box)
        fp.move_to(without_box)
        col = VGroup(VGroup(row, tp, fp), scale_note, steps).arrange(DOWN, buff=0.35)
        self.place(col)
        with self.narrate(
            "Of ten thousand students, one percent have the condition: one hundred students. "
            "Nine thousand nine hundred do not. "
            "Among the hundred with the condition, 99 percent test positive: ninety-nine true positives. "
            "Among the nine thousand nine hundred without it, the test wrongly flags one percent: "
            "another ninety-nine, the false positives. "
            "The healthy majority produces as many false alarms as the affected group produces true detections."
        ) as t:
            self.play(FadeIn(left), FadeIn(right), FadeIn(scale_note), run_time=1.0)
            t.wait_until("Of ten thousand")
            self.play(steps.show(0), run_time=1.0)
            t.wait_until("Among the hundred")
            self.play(FadeIn(tp), steps.show(1), run_time=1.0)
            t.wait_until("Among the nine thousand")
            self.play(FadeIn(fp), steps.show(2), run_time=1.0)

    def screening_answer(self):
        self.slide("screening-answer", "A positive result is a coin flip", book_section="s-a-worked-example")
        # Stack: 198 positives = 99 + 99
        total = RoundedRectangle(width=8.0, height=1.4, corner_radius=0.1, stroke_color=th.INK_3,
                                 stroke_width=2)
        half = 4.0
        left = Rectangle(width=half, height=1.4, stroke_width=0, fill_color=th.tint(self.color, 0.45),
                         fill_opacity=1).align_to(total, LEFT).align_to(total, DOWN)
        right = Rectangle(width=half, height=1.4, stroke_width=0, fill_color=th.tint(th.BAD, 0.4),
                          fill_opacity=1).align_to(total, RIGHT).align_to(total, DOWN)
        l1 = kit.prose(r"$99$ true $+$", size=th.SIZE_BODY, color=self.color, width=None).move_to(left)
        l2 = kit.prose(r"$99$ false $+$", size=th.SIZE_BODY, color=th.BAD, width=None).move_to(right)
        top = kit.label("198 positive results", size=th.SIZE_LABEL, color=th.INK_3, weight=SEMIBOLD)
        bar = VGroup(top, VGroup(total, left, right, l1, l2)).arrange(DOWN, buff=0.25)
        ans = kit.formula(r"P(\text{condition}\mid\text{positive}) = \frac{99}{198} = 0.50", color=self.color)
        mean = kit.prose(
            r"Despite a $99\%$ accurate test, a positive on this rare condition means only a $50\%$ chance. "
            r"A doctor orders a second, different test.",
            size=th.SIZE_SMALL, color=th.INK_3, width=11.5,
        )
        col = VGroup(bar, ans, mean).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "Add everyone who tested positive, for any reason: ninety-nine plus ninety-nine is one hundred "
            "ninety-eight. "
            "Of those, only ninety-nine are real. "
            "So the chance a positive result is genuine is 99 over 198, which is one half. "
            "Despite a test that is 99 percent accurate by every individual measure, a positive result on this "
            "rare condition means only a 50 percent chance of actually having it. "
            "That is not a flaw in the arithmetic. "
            "It is what a rare condition and an imperfect test genuinely produce together. "
            "A doctor seeing this result orders a second, different test rather than starting treatment."
        ) as t:
            self.play(FadeIn(top), FadeIn(total), run_time=0.8)
            t.wait_until("Add everyone")
            self.play(FadeIn(left), FadeIn(l1), FadeIn(right), FadeIn(l2), run_time=1.0)
            t.wait_until("So the chance")
            self.play(Write(ans), run_time=1.4)
            t.wait_until("Despite a test")
            self.play(FadeIn(mean), run_time=0.8)

    def mistakes(self):
        self.slide("mistakes", "Common mistakes", book_section="s-common-mistakes")
        items = kit.bullets(
            [
                r"\textbf{Swapping the direction.} Sensitivity $P(+\!\mid\text{condition})$ is not "
                r"$P(\text{condition}\mid +)$.",
                r"\textbf{Mixing exclusive with independent.} Exclusive events rule each other out.",
                r"\textbf{Judging a test by accuracy alone.} Prevalence matters equally.",
                r"\textbf{Overlapping or incomplete pieces} in a law-of-total-probability sum.",
                r"\textbf{Dividing by zero.} $P(A\mid B)$ needs $P(B)>0$.",
            ],
            size=th.SIZE_SMALL,
            width=12.4,
            marker_color=th.BAD,
            buff=0.32,
        )
        self.place(items, "top-left")
        with self.narrate(
            "Five mistakes come up again and again. "
            "The first is swapping the direction of conditioning: the test's sensitivity is not the number "
            "the patient wants. "
            "The second is treating mutually exclusive and independent as similar ideas. "
            "The third is judging a test by its accuracy alone, and ignoring how rare the condition is. "
            "The fourth is building a law of total probability sum from pieces that overlap or miss cases. "
            "And the fifth is dividing by zero: if B cannot happen, asking given that B happened is not a "
            "meaningful question."
        ) as t:
            for row, cue in zip(items, [
                "The first is",
                "The second",
                "The third",
                "The fourth",
                "And the fifth",
            ]):
                t.wait_until(cue)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.6)
