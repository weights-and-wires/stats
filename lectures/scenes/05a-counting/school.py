"""Chapter 5a, school tier: counting without listing.

Teaches from content/chapters/05a-counting/school.md. Numbers (checked with
Python's math module): 10 x 9 = 90; 10! = 3628800; 10P2 = 90; 6!/(3! 2!) =
720/12 = 60 (BANANA); ORANGE: 6! = 720, together 4! x 3! = 144, not
together 576; circular 7! = 5040 for 8 people, 6! = 720; 10P5 = 30240,
30240/5! = 252 = C(10,5); C(9,4) = C(9,5) = 126, 126 + 126 = 252;
committees: none 6, one girl 4 x 15 = 60, so P(at least 2 girls) =
1 - 66/252 = 186/252 = 31/42 = 0.738.
"""

from manim import *

import kit
from kit import theme as th


def tiles(word, colors, size=0.8):
    group = VGroup()
    for ch, col in zip(word, colors):
        sq = RoundedRectangle(corner_radius=0.08, width=size, height=size, color=col,
                              fill_color=col, fill_opacity=0.14, stroke_width=3)
        txt = kit.label(ch, size=th.SIZE_BODY, color=col, weight=SEMIBOLD).move_to(sq)
        group.add(VGroup(sq, txt))
    return group.arrange(RIGHT, buff=0.16)


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "Counting. How many ways can it happen, without listing them all? "
                "A drama club needs a committee of five from ten members."
            )
        )
        self.principles()
        self.factorials()
        self.identical()
        self.restrictions()
        self.circular()
        self.selections()
        self.pascal()
        self.committee()
        self.mistakes()
        self.closing_slide(
            [
                r"Multiply across steps; add across separate cases.",
                r"${}^nP_r$ when order matters, ${}^nC_r$ when it does not.",
                r"Divide by a factorial for each group of identical objects.",
                r"Equally likely outcomes: a probability is a ratio of counts.",
            ],
            narration=(
                "Here is what to keep. Multiply across steps, and add across cases. "
                "Use n P r when order matters, and n C r when it does not. "
                "Divide by a factorial for each group of identical objects. "
                "With equally likely outcomes, a probability is a ratio of counts. "
                "The next chapter asks what changes when evidence arrives part-way through."
            ),
            stepping_up=(
                r"The undergraduate lecture names the four ways to sample, counts identical balls in boxes, "
                r"and finds the chance that no letter reaches its own envelope."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def principles(self):
        self.slide("principles", "Multiply across steps, add across cases",
                   book_section="s-the-idea")
        c = self.colors
        job1 = kit.callout("definition", kit.prose("10 choices", size=th.SIZE_SMALL, width=None),
                           self.tier, title="Director", width=3.6)
        job2 = kit.callout("definition", kit.prose("9 choices left", size=th.SIZE_SMALL, width=None),
                           self.tier, title="Stage manager", width=3.6)
        times = kit.formula(r"\times", size=th.SIZE_MATH)
        result = kit.formula(r"= 10 \times 9 = 90", size=th.SIZE_MATH, color=self.color)
        row1 = VGroup(job1, times, job2, result).arrange(RIGHT, buff=0.4)
        rule1 = kit.prose(r"\textbf{Multiplication principle:} steps, one after another, multiply.",
                          size=th.SIZE_SMALL, color=th.INK_2, width=11)
        case1 = kit.label("3 named boys", size=th.SIZE_BODY, color=c[1])
        plus = kit.formula(r"+", size=th.SIZE_MATH)
        case2 = kit.label("2 named girls", size=th.SIZE_BODY, color=c[2])
        eq = kit.formula(r"= 3 + 2 = 5", size=th.SIZE_MATH, color=self.color)
        row2 = VGroup(case1, plus, case2, eq).arrange(RIGHT, buff=0.4)
        rule2 = kit.prose(r"\textbf{Addition principle:} separate cases that cannot overlap add.",
                          size=th.SIZE_SMALL, color=th.INK_2, width=11)
        col = VGroup(row1, rule1, row2, rule2).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        col.arrange(DOWN, buff=0.45)
        rule1.align_to(row1, LEFT)
        rule2.align_to(row1, LEFT)
        self.place(col)
        with self.narrate(
            "Suppose the play needs a director, then a stage manager, and nobody can do both. "
            "There are 10 choices for director. "
            "Whoever is chosen, 9 people remain for stage manager. "
            "So there are 10 times 9, or 90, ways to fill the two jobs. "
            "Steps one after another multiply. "
            "If the director comes from 3 named boys or 2 named girls, that gives 3 plus 2, or 5, choices. "
            "Separate cases that cannot overlap add."
        ) as t:
            t.wait_until("There are 10")
            self.play(FadeIn(job1, shift=RIGHT * 0.15), run_time=0.8)
            t.wait_until("Whoever is chosen")
            self.play(FadeIn(times), FadeIn(job2, shift=RIGHT * 0.15), run_time=0.8)
            t.wait_until("So there are")
            self.play(Write(result), run_time=1.0)
            t.wait_until("Steps one after")
            self.play(FadeIn(rule1), run_time=0.7)
            t.wait_until("If the director")
            self.play(FadeIn(case1), FadeIn(plus), FadeIn(case2), run_time=0.9)
            self.play(Write(eq), run_time=0.9)
            t.wait_until("Separate cases")
            self.play(FadeIn(rule2), run_time=0.7)

    def factorials(self):
        self.slide("factorials", "Factorials and permutations",
                   book_section="s-the-idea")
        slots = VGroup()
        for v in range(10, 0, -1):
            box = Square(side_length=0.9, color=th.INK_4, stroke_width=2.5)
            num = kit.math_label(str(v), size=th.SIZE_LABEL + 4, color=self.color).move_to(box)
            slots.add(VGroup(box, num))
        slots.arrange(RIGHT, buff=0.12)
        cap = kit.prose("All 10 members line up for a photograph: choices at each place.",
                        size=th.SIZE_SMALL, color=th.INK_3, width=None)
        f1 = kit.formula(r"10! = 10 \times 9 \times \cdots \times 1 = 3{,}628{,}800",
                         size=th.SIZE_MATH_SMALL)
        f2 = kit.formula(r"{}^nP_r = \frac{n!}{(n-r)!}, \qquad {}^{10}P_2 = 90",
                         size=th.SIZE_MATH_SMALL, color=self.color)
        f3 = kit.formula(r"0! = 1", size=th.SIZE_MATH_SMALL, color=th.INK_3)
        col = VGroup(cap, slots, f1, VGroup(f2, f3).arrange(RIGHT, buff=1.0)).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "All 10 members line up for a photograph. "
            "The first place has 10 choices, the next has 9, and so on down to 1. "
            "The product is written 10 factorial, and it equals 3,628,800. "
            "By agreement, 0 factorial is 1. "
            "An arrangement of r objects chosen from n distinct objects is a permutation, "
            "written n P r, and equal to n factorial over n minus r factorial. "
            "Filling the two jobs was a permutation of 2 from 10, and that is 90."
        ) as t:
            self.play(FadeIn(cap), run_time=0.6)
            t.wait_until("The first place")
            self.play(LaggedStart(*[FadeIn(x, shift=DOWN * 0.1) for x in slots], lag_ratio=0.25),
                      run_time=t.until("The product") - 0.2)
            t.wait_until("The product is")
            self.play(Write(f1), run_time=1.4)
            t.wait_until("By agreement")
            self.play(FadeIn(f3), run_time=0.6)
            t.wait_until("An arrangement")
            self.play(Write(f2), run_time=1.6)

    def identical(self):
        self.slide("identical-objects", "Identical objects: divide",
                   book_section="s-the-idea")
        c = self.colors
        banana = tiles("BANANA", [c[1], c[0], c[2], c[0], c[2], c[0]])
        orange_note = kit.prose(r"ORANGE: six different letters, $6! = 720$ orders.",
                                size=th.SIZE_SMALL, color=th.INK_3, width=None)
        a_note = kit.prose(r"Three A tiles swap among themselves: $3! = 6$ ways, same word.",
                           size=th.SIZE_SMALL, color=c[0], width=None)
        n_note = kit.prose(r"Two N tiles swap: $2! = 2$ ways, same word.",
                           size=th.SIZE_SMALL, color=c[2], width=None)
        f = kit.formula(r"\frac{6!}{3!\,2!} = \frac{720}{12} = 60", size=th.SIZE_MATH)
        gen = kit.formula(r"\frac{n!}{p!\,q!\,r!}", size=th.SIZE_MATH_SMALL, color=th.INK_3)
        left = VGroup(orange_note, banana, a_note, n_note).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        right = VGroup(f, gen).arrange(DOWN, buff=0.5)
        row = VGroup(left, right).arrange(RIGHT, buff=0.9)
        self.place(row)
        with self.narrate(
            "The tiles spelling ORANGE are all different, so there are 720 orders. "
            "Suppose the tiles spell BANANA. "
            "Swapping the three A tiles gives back the same word. "
            "So does swapping the two N tiles. "
            "Each word appears 3 factorial times 2 factorial, or 12 times, among the 720 orders. "
            "So BANANA has 720 over 12, which is 60 arrangements. "
            "Divide by a factorial for every group of alike objects."
        ) as t:
            self.play(FadeIn(orange_note), run_time=0.6)
            t.wait_until("Suppose the tiles")
            self.play(LaggedStart(*[FadeIn(x, shift=DOWN * 0.1) for x in banana], lag_ratio=0.15),
                      run_time=1.4)
            t.wait_until("Swapping the three")
            self.play(FadeIn(a_note), *[Indicate(banana[i], scale_factor=1.2) for i in (1, 3, 5)], run_time=0.8)
            t.wait_until("So does swapping")
            self.play(FadeIn(n_note), *[Indicate(banana[i], scale_factor=1.2) for i in (2, 4)], run_time=0.8)
            t.wait_until("Each word")
            self.play(Write(f), run_time=1.4)
            t.wait_until("Divide by a factorial")
            self.play(FadeIn(gen), run_time=0.8)

    def restrictions(self):
        self.slide("restrictions", "Restrictions: together, apart, fixed",
                   book_section="s-the-idea")
        c = self.colors
        word = tiles("ORANGE", [c[0], c[1], c[2], c[0], c[1], c[1]], size=0.7)
        # vowels O, A, E at positions 0, 2, 5 recoloured to one colour
        for i in (0, 2, 5):
            word[i][0].set_color(c[0]).set_fill(c[0], 0.14)
            word[i][1].set_color(c[0])
        for i in (1, 3, 4):
            word[i][0].set_color(th.INK_3).set_fill(th.INK_3, 0.08)
            word[i][1].set_color(th.INK_3)
        block = kit.label("O A E", size=th.SIZE_BODY, color=c[0], weight=SEMIBOLD)
        block_box = SurroundingRectangle(block, color=c[0], buff=0.18, corner_radius=0.1)
        glued = VGroup(block_box, block)
        others = kit.label("R    N    G", size=th.SIZE_BODY, color=th.INK_3, weight=SEMIBOLD)
        units = VGroup(glued, others).arrange(RIGHT, buff=0.5)
        d = kit.Derivation(
            [
                r"\text{All orders} &= 6! = 720",
                r"\text{Vowels together} &= 4! \times 3! = 144",
                r"\text{Not all together} &= 720 - 144 = 576",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        rules = kit.bullets(
            [r"\textbf{Together:} glue into a block.",
             r"\textbf{Never together:} total minus together.",
             r"\textbf{Fixed position:} place it, arrange the rest."],
            size=th.SIZE_SMALL, width=5.2,
        )
        left = VGroup(word, units, d).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(left, rules).arrange(RIGHT, buff=0.8, aligned_edge=UP)
        self.place(row)
        with self.narrate(
            "Restrictions need three tricks. "
            "To keep objects together, glue them into one block, arrange the block with the rest, "
            "then arrange inside the block. "
            "To keep them apart, subtract the together count from the total. "
            "For a fixed position, place that object first and arrange the rest. "
            "Take ORANGE, where the total is 6 factorial, or 720. "
            "Glue O, A, and E into one block. "
            "The block with R, N, and G makes 4 units, arranged in 24 ways, "
            "and the vowels have 6 orders inside, so 144 arrangements keep them together. "
            "Subtracting leaves 576, in which the vowels are not all together."
        ) as t:
            self.play(FadeIn(word), run_time=0.8)
            t.wait_until("To keep objects together")
            self.play(FadeIn(rules[0], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("To keep them apart")
            self.play(FadeIn(rules[1], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("For a fixed position")
            self.play(FadeIn(rules[2], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("Take ORANGE")
            self.play(d.show(0), run_time=0.8)
            t.wait_until("Glue O")
            self.play(FadeIn(units, shift=UP * 0.1), run_time=0.9)
            t.wait_until("The block with")
            self.play(d.show(1), run_time=0.9)
            t.wait_until("Subtracting leaves")
            self.play(d.show(2), run_time=0.9)

    def circular(self):
        self.slide("circular", "Round a table, only neighbours matter",
                   book_section="s-the-idea")
        c = self.colors
        r = 1.5
        table_ring = Circle(radius=r, color=th.INK_4, stroke_width=3)
        seats = VGroup()
        for i in range(8):
            ang = PI / 2 - i * TAU / 8
            col = self.color if i == 0 else c[(i % 3) + 1]
            seats.add(Dot(r * np.array([np.cos(ang), np.sin(ang), 0]), radius=0.2, color=col))
        mark_fixed = kit.label("fixed", size=th.SIZE_LABEL, color=self.color).next_to(seats[0], UP, buff=0.15)
        turn = Arc(radius=r + 0.5, start_angle=PI / 2 + 0.3, angle=1.5, color=th.INK_3, stroke_width=3)
        turn.add_tip(tip_length=0.2)
        plot = VGroup(table_ring, seats, mark_fixed, turn)
        f = kit.formula(r"(n-1)!", size=th.SIZE_MATH, color=self.color)
        ex = kit.formula(r"8 \text{ people: } 7! = 5040", size=th.SIZE_MATH_SMALL)
        neck = kit.formula(r"\text{Necklace of different beads: } \frac{(n-1)!}{2}", size=th.SIZE_MATH_SMALL,
                           color=th.INK_3)
        right = VGroup(f, ex, neck).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=1.0)
        self.place(row)
        with self.narrate(
            "The committee meets round a circular table. "
            "Turning everyone one seat to the left changes no one's neighbours, so it is the same seating. "
            "To remove the turning, fix one person in a seat. "
            "Arrange the other n minus 1 people in a row. "
            "So n people round a table sit in n minus 1 factorial ways. "
            "For 8 people that is 7 factorial, or 5040. "
            "A necklace of different beads can also be flipped over, which halves the count."
        ) as t:
            self.play(Create(table_ring), FadeIn(seats), run_time=1.0)
            t.wait_until("Turning everyone")
            self.play(Create(turn), run_time=1.2)
            t.wait_until("To remove the turning")
            self.play(FadeIn(mark_fixed), run_time=0.6)
            t.wait_until("So n people")
            self.play(Write(f), run_time=1.0)
            t.wait_until("For 8 people")
            self.play(FadeIn(ex), run_time=0.8)
            t.wait_until("A necklace")
            self.play(FadeIn(neck), run_time=0.8)

    def selections(self):
        self.slide("selections", "Selections: order does not matter",
                   book_section="s-the-idea")
        c = self.colors
        club = VGroup(*[Dot(radius=0.17, color=c[1] if i < 6 else c[2]) for i in range(10)]).arrange(RIGHT, buff=0.3)
        chosen = SurroundingRectangle(VGroup(*club[3:8]), color=self.color, buff=0.12, corner_radius=0.1)
        key = kit.legend([("$6$ boys", c[1]), ("$4$ girls", c[2])])
        top = VGroup(VGroup(club, chosen), key).arrange(RIGHT, buff=0.8)
        d = kit.Derivation(
            [
                r"{}^{10}P_5 &= 30240 \text{ ordered committees}",
                r"\text{Each committee appears } 5! = 120 \text{ times}",
                r"\binom{10}{5} &= \frac{30240}{120} = 252",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        gen = kit.formula(r"{}^nC_r = \binom{n}{r} = \frac{n!}{r!\,(n-r)!}, \qquad {}^nP_r = r! \times {}^nC_r",
                          size=th.SIZE_MATH_SMALL, color=self.color)
        col = VGroup(top, d, gen).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "Back to the drama club: 6 boys and 4 girls, and a committee of 5. "
            "The committee has no first or last member, so order does not matter. "
            "Order the 5 chosen people in every possible way and you get 10 P 5, which is 30,240. "
            "Each committee appears 5 factorial, or 120, times among them. "
            "So there are 30,240 over 120, or 252, committees. "
            "This is a combination, written n C r, and it equals n factorial over r factorial times n minus r factorial."
        ) as t:
            self.play(FadeIn(club), FadeIn(key), run_time=0.9)
            t.wait_until("The committee has")
            self.play(Create(chosen), run_time=0.8)
            t.wait_until("Order the 5")
            self.play(d.show(0), run_time=0.9)
            t.wait_until("Each committee")
            self.play(d.show(1), run_time=0.9)
            t.wait_until("So there are")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("This is a combination")
            self.play(Write(gen), run_time=1.6)

    def pascal(self):
        self.slide("pascal", "Two facts about selections",
                   book_section="s-the-formulas-you-need")
        c = self.colors
        sym_head = kit.label("Choose who is in, or who is out", size=th.SIZE_BODY, color=th.INK_2,
                             weight=SEMIBOLD)
        sym = kit.formula(r"\binom{n}{r} = \binom{n}{n-r}", size=th.SIZE_MATH, color=self.color)
        pas_head = kit.label("Split by one named student, Meera", size=th.SIZE_BODY, color=th.INK_2,
                             weight=SEMIBOLD)
        with_m = kit.prose(r"With Meera: 4 more from 9, $\binom{9}{4} = 126$.", size=th.SIZE_SMALL,
                           color=c[1], width=None)
        without_m = kit.prose(r"Without her: 5 from 9, $\binom{9}{5} = 126$.", size=th.SIZE_SMALL,
                              color=c[2], width=None)
        pas = kit.formula(r"\binom{10}{5} = \binom{9}{4} + \binom{9}{5} = 126 + 126 = 252",
                          size=th.SIZE_MATH_SMALL)
        gen = kit.formula(r"\binom{n}{r} + \binom{n}{r-1} = \binom{n+1}{r}", size=th.SIZE_MATH_SMALL,
                          color=th.INK_3)
        left = VGroup(sym_head, sym).arrange(DOWN, buff=0.35)
        right = VGroup(pas_head, with_m, without_m, pas, gen).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        row = VGroup(left, right).arrange(RIGHT, buff=1.0, aligned_edge=UP)
        self.place(row)
        with self.narrate(
            "Two facts make combinations easier. "
            "Choosing 5 people for the committee is the same as choosing the 5 who stay off it. "
            "So n choose r equals n choose n minus r. "
            "Next, split the committees by whether one named student, Meera, is on them. "
            "Those with Meera need 4 more from the other 9, which is 126 committees. "
            "Those without her need all 5 from the 9, which is also 126. "
            "Adding gives 252 again. "
            "This is Pascal's rule, which builds each row of Pascal's triangle from the row before."
        ) as t:
            self.play(FadeIn(sym_head), run_time=0.6)
            t.wait_until("So n choose")
            self.play(Write(sym), run_time=1.0)
            t.wait_until("Next, split")
            self.play(FadeIn(pas_head), run_time=0.6)
            t.wait_until("Those with Meera")
            self.play(FadeIn(with_m), run_time=0.7)
            t.wait_until("Those without")
            self.play(FadeIn(without_m), run_time=0.7)
            t.wait_until("Adding gives")
            self.play(Write(pas), run_time=1.4)
            t.wait_until("This is Pascal")
            self.play(FadeIn(gen), run_time=0.8)

    def committee(self):
        self.slide("committee-probability", "At least two girls: count the complement",
                   book_section="s-a-worked-example")
        c = self.colors
        total = 252
        width = 11.0
        parts = [(6, "no girls: 6", c[1]), (60, "one girl: 60", c[3]), (186, "two or more: 186", self.color)]
        bar = VGroup()
        x = 0.0
        for n, _, col in parts:
            w = width * n / total
            rect = Rectangle(width=w, height=0.8, fill_color=col, fill_opacity=0.35, stroke_color=col,
                             stroke_width=2.5)
            rect.move_to([x + w / 2, 0, 0])
            bar.add(rect)
            x += w
        bar.move_to(ORIGIN)
        tot = kit.label("252 equally likely committees", size=th.SIZE_LABEL + 2, color=th.INK_2)
        tot.next_to(bar, UP, buff=0.25)
        tag0 = kit.label("6", size=th.SIZE_LABEL, color=c[1]).next_to(bar[0], DOWN, buff=0.2)
        tag1 = kit.label("60", size=th.SIZE_LABEL, color=c[3]).next_to(bar[1], DOWN, buff=0.2)
        tag2 = kit.label("186: two or more girls", size=th.SIZE_LABEL, color=self.color).next_to(bar[2], DOWN, buff=0.2)
        tag0.shift(LEFT * 0.1)
        tag1.shift(RIGHT * 0.2)
        d = kit.Derivation(
            [
                r"\text{None: } \binom{6}{5} = 6, \quad \text{one: } \binom{4}{1}\binom{6}{4} = 4 \times 15 = 60",
                r"P(\text{at least 2 girls}) = 1 - \frac{66}{252} = \frac{31}{42} \approx 0.738",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        col = VGroup(VGroup(tot, bar, VGroup(tag0, tag1, tag2)), d).arrange(DOWN, buff=0.7)
        self.place(col)
        with self.narrate(
            "Drawn from a hat, all 252 committees are equally likely, so every probability is a ratio of counts. "
            "At least 2 girls covers three cases, but its complement covers two, so count the complement. "
            "No girls means 5 boys from 6, which is 6 committees. "
            "One girl means 1 from 4 and 4 boys from 6, which is 4 times 15, or 60. "
            "That leaves 66 out of 252. "
            "So the probability is 1 minus 66 over 252, which is 31 over 42, about 0.738. "
            "About three committees in four have two or more girls, though girls are only 40 percent of the club."
        ) as t:
            self.play(FadeIn(tot), FadeIn(bar), run_time=1.0)
            t.wait_until("No girls")
            self.play(FadeIn(tag0), run_time=0.6)
            t.wait_until("One girl")
            self.play(FadeIn(tag1), run_time=0.6)
            t.wait_until("That leaves")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("So the probability")
            self.play(d.show(1), run_time=1.2)
            t.wait_until("About three")
            self.play(FadeIn(tag2), run_time=0.8)

    def mistakes(self):
        self.slide("mistakes", "Common mistakes", book_section="s-common-mistakes")
        items = kit.bullets(
            [
                r"Using ${}^nP_r$ for a selection. A committee needs ${}^nC_r$; ${}^nP_r$ overcounts by $r!$.",
                r"Forgetting to divide for identical objects. BANANA has 60 arrangements, not 720.",
                r"Confusing not all together with no two together. In ORANGE, 576 and 144 answer different "
                r"questions.",
                r"Choosing the minimum first for at least. Two girls, then any 3 others, counts a 3-girl "
                r"committee three times.",
            ],
            size=th.SIZE_SMALL, width=12.4, marker_color=th.BAD, buff=0.4,
        )
        self.place(items, "top-left")
        with self.narrate(
            "Four mistakes come up again and again. "
            "First, using n P r for a selection. A committee needs n C r, because n P r overcounts by r factorial. "
            "Second, forgetting to divide for identical objects. BANANA has 60 arrangements, not 720. "
            "Third, confusing not all together with no two together. "
            "In ORANGE the first count is 576 and the second is 144. "
            "Fourth, choosing the minimum first for at least. "
            "Two girls and then any 3 others counts a 3-girl committee three times."
        ) as t:
            for frag, row in zip(["First, using", "Second, forgetting", "Third, confusing", "Fourth, choosing"], items):
                t.wait_until(frag)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.6)
