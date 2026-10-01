"""Chapter 15, school tier: the count carries all the evidence.

Teaches from content/chapters/15-sufficiency-and-data-reduction/school.md.
Numbers (checked with Python): 0.6^2 = 0.36, 0.6^3 = 0.216, 0.6^6 = 0.046656;
0.4^2 = 0.16, 0.4^4 = 0.0256; P(A) = P(B) = 0.046656 * 0.0256 = 0.0011944,
shown as 0.001194. There are C(10, 6) = 210 sequences with six heads, each
with probability p^6 (1-p)^4, which peaks at p = 0.6. Cafe counts 3, 5, 2, 4
total 14, so lambda-hat = 14/4 = 3.5; the second pattern 6, 1, 4, 3 also
totals 14. Their factorial products are 3!5!2!4! = 34,560 and 6!1!4!3! =
103,680, a ratio of exactly 3 at every lambda.
"""

from manim import *

import kit
from kit import theme as th

SEQ_A = "HTHHTHTHTH"
SEQ_B = "HHHHHHTTTT"
CAFE_A = [3, 5, 2, 4]
CAFE_B = [6, 1, 4, 3]


def coin(face: str, color, radius: float = 0.3) -> VGroup:
    """A coin: a tinted disc with H or T on it."""
    disc = Circle(radius=radius, fill_color=color, fill_opacity=0.14, stroke_color=color, stroke_width=3)
    letter = kit.label(face, size=th.SIZE_BODY, color=color, weight=SEMIBOLD).move_to(disc)
    return VGroup(disc, letter)


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "Sufficiency and data reduction. How much of your data can you throw away and lose nothing?"
            )
        )
        self.ten_tosses()
        self.factors()
        self.reorder()
        self.same_evidence()
        self.sufficient()
        self.cafe()
        self.formulas()
        self.worked_example()
        self.mistakes()
        self.closing_slide(
            [
                r"Any sequence with $x$ heads in $n$ tosses has probability $p^x(1-p)^{n-x}$.",
                r"Once you know the count, the order adds nothing about $p$.",
                r"The count is a \textbf{sufficient statistic} for $p$; the total is one for $\lambda$.",
                r"Sufficient for one unknown, in one model, not for every question.",
            ],
            narration=(
                "Here is what to keep. Any sequence with x heads in n tosses has the same probability, p to the x "
                "times 1 minus p to the n minus x. "
                "So once you know the count, the order of the tosses adds nothing about p. "
                "The count is a sufficient statistic for p, and for counting problems the total is a sufficient "
                "statistic for the rate. "
                "Sufficiency is always for one unknown, in one model. "
                "The next chapter asks how wrong a single best number might be."
            ),
            stepping_up=(
                "The undergraduate lecture defines sufficiency through a conditional distribution, gives the "
                "factorisation theorem, and turns a crude guess into one that is never worse."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def ten_tosses(self):
        self.slide("ten-tosses", "Six heads in ten tosses", book_section="s-the-idea")
        coins = VGroup(*[coin(f, self.color if f == "H" else self.colors[1]) for f in SEQ_A]).arrange(RIGHT, buff=0.28)
        tally = kit.prose(r"$6$ heads, $4$ tails", size=th.SIZE_BODY, width=None)
        ask = kit.prose(
            r"Once you know there were six heads, does the \textit{order} tell you anything more about $p$, "
            r"the coin's chance of heads?",
            size=th.SIZE_BODY, width=11.0,
        )
        col = VGroup(coins, tally, ask).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "Suppose you toss a coin ten times to find out how biased it is. "
            "You write down the full sequence: heads, tails, heads, heads, tails, and so on. "
            "Six of the ten tosses came up heads. "
            "Once someone tells you that count, does the exact order of the heads and tails tell you anything "
            "more about the coin? "
            "It does not, and this lecture shows why."
        ) as t:
            t.wait_until("You write down")
            self.play(LaggedStart(*[FadeIn(c, scale=0.6) for c in coins], lag_ratio=0.2), run_time=2.4)
            t.wait_until("Six of the ten")
            self.play(FadeIn(tally, shift=UP * 0.1), run_time=0.7)
            t.wait_until("Once someone")
            self.play(FadeIn(ask), run_time=0.9)

    def _row_with_factors(self, seq: str):
        """One coin and its factor, on a pitch wide enough that 1-p labels never collide."""
        discs = [coin(f, self.color if f == "H" else self.colors[1]) for f in seq]
        labels = [
            kit.math_label("p" if f == "H" else "1-p", size=th.SIZE_LABEL,
                           color=self.color if f == "H" else self.colors[1])
            for f in seq
        ]
        pitch = max(m.width for m in labels) + 0.32
        coins, facs = VGroup(*discs), VGroup(*labels)
        for i, (c, m) in enumerate(zip(coins, facs)):
            c.move_to([(i - (len(seq) - 1) / 2) * pitch, 0, 0])
            m.next_to(c, DOWN, buff=0.2)
        return coins, facs

    def factors(self):
        self.slide("one-factor-per-toss", "One factor per toss", book_section="s-the-idea")
        coins, facs = self._row_with_factors(SEQ_A)
        prod = kit.formula(r"P(\text{this exact sequence})", r"=", r"p^6", r"(1-p)^4")
        prod[2].set_color(self.color)
        prod[3].set_color(self.colors[1])
        note = kit.prose(r"The tosses are independent, so the chances multiply: $p$ for every head, $1-p$ for "
                         r"every tail.", size=th.SIZE_SMALL, color=th.INK_3, width=10.0)
        col = VGroup(VGroup(coins, facs), prod, note).arrange(DOWN, buff=0.7)
        self.place(col)
        with self.narrate(
            "Call the coin's unknown chance of heads p. "
            "The chance of seeing exactly this sequence is a product of ten factors, one per toss. "
            "Each head contributes a factor of p, and each tail a factor of 1 minus p. "
            "Multiplying six copies of p and four copies of 1 minus p gives p to the sixth, times 1 minus p to "
            "the fourth."
        ) as t:
            self.play(FadeIn(coins), run_time=0.8)
            t.wait_until("Each head")
            self.play(LaggedStart(*[FadeIn(f, shift=UP * 0.1) for f in facs], lag_ratio=0.12), FadeIn(note),
                      run_time=2.0)
            t.wait_until("Multiplying")
            heads = VGroup(*[f for f, s in zip(facs, SEQ_A) if s == "H"])
            tails = VGroup(*[f for f, s in zip(facs, SEQ_A) if s == "T"])
            self.play(FadeIn(prod[0:2]), run_time=0.6)
            self.play(TransformFromCopy(heads, prod[2]), run_time=1.0)
            self.play(TransformFromCopy(tails, prod[3]), run_time=1.0)

    def reorder(self):
        self.slide("reorder", "Reorder the tosses, keep the product", book_section="s-the-idea")
        coins, facs = self._row_with_factors(SEQ_A)
        lab_a = kit.label("Sequence A", size=th.SIZE_LABEL, color=th.INK_3, weight=SEMIBOLD)
        prod = kit.formula(r"P(A) = p^6(1-p)^4", size=th.SIZE_MATH)
        row = VGroup(coins, facs)
        note = kit.prose(r"Multiplication does not care about order. Every one of the $210$ arrangements "
                         r"of six heads and four tails has this same probability.", size=th.SIZE_SMALL,
                         color=th.INK_3, width=12.2)
        col = VGroup(lab_a, row, prod, note).arrange(DOWN, buff=0.55)
        self.place(col)
        # Where each coin of A goes to spell B: heads to the first six slots, tails to the last four.
        slots = [coins[i].get_center() for i in range(10)]
        heads = [i for i, f in enumerate(SEQ_A) if f == "H"]
        tails = [i for i, f in enumerate(SEQ_A) if f == "T"]
        order = heads + tails
        lab_b = kit.label("Sequence B", size=th.SIZE_LABEL, color=th.INK_3, weight=SEMIBOLD).move_to(lab_a)
        prod_b = kit.formula(r"P(B) = p^6(1-p)^4", size=th.SIZE_MATH).move_to(prod)
        box = SurroundingRectangle(prod_b, color=self.color, buff=0.18, corner_radius=0.08)
        with self.narrate(
            "Now take a completely different sequence with the same six heads and four tails. "
            "Slide every head to the front and every tail to the back. "
            "Multiply its probability out the same way, one factor per toss. "
            "The answer is p to the sixth times 1 minus p to the fourth again, the identical expression. "
            "Multiplying numbers together does not depend on the order you multiply them in. "
            "So all two hundred and ten arrangements of six heads among ten tosses have exactly this "
            "probability."
        ) as t:
            self.play(FadeIn(lab_a), FadeIn(row), FadeIn(prod), run_time=1.0)
            t.wait_until("Slide every head")
            moves = []
            for target, src in enumerate(order):
                shift = slots[target] - coins[src].get_center()
                moves += [coins[src].animate.shift(shift), facs[src].animate.shift(shift)]
            self.play(*moves, Transform(lab_a, lab_b), run_time=2.4)
            t.wait_until("The answer is")
            self.play(Transform(prod, prod_b), Create(box), run_time=1.0)
            t.wait_until("So all two hundred")
            self.play(FadeIn(note), run_time=0.8)

    def same_evidence(self):
        self.slide("same-evidence", "Same count, same evidence", book_section="s-the-idea")
        seqs = ["HTHHTHTHTH", "HHHHHHTTTT", "TTHHHTHHTH", "THTHHHHTTH"]
        rows = VGroup()
        for s in seqs:
            rows.add(VGroup(*[coin(f, self.color if f == "H" else self.colors[1], radius=0.17) for f in s]).arrange(
                RIGHT, buff=0.1))
        rows.arrange(DOWN, buff=0.35)
        for r_ in rows:
            for c in r_:
                c[1].scale(0.6)
        ax = kit.axes([0, 1, 0.1], [0, 0.0014, 0.0002], width=5.4, height=3.4, show_y_axis=False,
                      x_numbers=[0, 0.2, 0.4, 0.6, 0.8, 1.0], decimals=1, x_label="p")
        curve = kit.density(ax, lambda p: p**6 * (1 - p) ** 4, x_range=[0, 1], color=self.color, fill_opacity=0.12)
        peak = kit.vline(ax, 0.6, 0.6**6 * 0.4**4, color=self.color)
        tag = kit.math_label(r"p^6(1-p)^4", size=th.SIZE_LABEL, color=self.color).next_to(
            ax.c2p(0.6, 0.6**6 * 0.4**4), UR, buff=0.1)
        row = VGroup(rows, VGroup(ax, curve, peak, tag)).arrange(RIGHT, buff=1.2)
        self.place(row)
        arrows = VGroup(*[Arrow(r_.get_right(), ax.c2p(0.3, 0.0011 - 0.00018 * i), buff=0.15, color=th.INK_4,
                                stroke_width=2.5, max_tip_length_to_length_ratio=0.06)
                          for i, r_ in enumerate(rows)])
        with self.narrate(
            "Here are four of those arrangements. "
            "Ask each one how strongly it supports a value of p, and you get the same answer, for every p. "
            "They all draw the same curve, peaking at 0.6. "
            "Two sequences that share the same count of heads are indistinguishable as evidence about the coin, "
            "however different they look written out."
        ) as t:
            self.play(LaggedStart(*[FadeIn(r_, shift=RIGHT * 0.1) for r_ in rows], lag_ratio=0.25), run_time=1.6)
            t.wait_until("Ask each one")
            self.play(Create(ax), LaggedStart(*[GrowArrow(a) for a in arrows], lag_ratio=0.2), run_time=1.4)
            t.wait_until("They all draw")
            self.play(Create(curve.curve), FadeIn(curve.area), run_time=1.2)
            self.play(Create(peak), FadeIn(tag), run_time=0.6)

    def sufficient(self):
        self.slide("sufficient-statistic", "A summary that keeps everything", book_section="s-the-idea")
        coins = VGroup(*[coin(f, self.color if f == "H" else self.colors[1], radius=0.24) for f in SEQ_A]).arrange(
            RIGHT, buff=0.18)
        count = kit.formula(r"x = 6", color=self.color)
        arrow = Arrow(UP * 0.6, DOWN * 0.6, color=th.INK_4, stroke_width=4, max_tip_length_to_length_ratio=0.2)
        box = kit.callout(
            "definition",
            r"A \textbf{sufficient statistic} is a summary of the data that keeps every scrap of information the "
            r"full data has about a parameter. The count of heads $x$ is sufficient for $p$.",
            self.tier,
            width=11.6,
            size=th.SIZE_SMALL,
        )
        col = VGroup(coins, arrow, count, box).arrange(DOWN, buff=0.35)
        col[3].shift(DOWN * 0.25)
        self.place(col)
        with self.narrate(
            "Statisticians have a name for a summary that keeps every scrap of information the full data has "
            "about a parameter. "
            "It is called a sufficient statistic. "
            "Here the count of heads, x, is a sufficient statistic for p. "
            "You can throw away the sequence and keep only the count, and your guess about the coin loses "
            "nothing. "
            "Sufficiency asks a sharper question than whether a number is a statistic: does it capture everything "
            "the sample says about this particular unknown?"
        ) as t:
            self.play(FadeIn(coins), run_time=0.8)
            t.wait_until("It is called")
            self.play(FadeIn(box, shift=UP * 0.1), run_time=0.9)
            t.wait_until("Here the count")
            self.play(GrowArrow(arrow), run_time=0.5)
            self.play(TransformFromCopy(coins, count), run_time=1.2)
            t.wait_until("You can throw away")
            self.play(coins.animate.set_opacity(0.25), run_time=0.8)

    def cafe(self):
        self.slide("cafe", "Counts: the total is enough", book_section="s-the-idea")
        pa = VGroup(*[kit.pill(str(c), self.color, size=th.SIZE_BODY) for c in CAFE_A]).arrange(RIGHT, buff=0.2)
        pb = VGroup(*[kit.pill(str(c), self.colors[1], size=th.SIZE_BODY) for c in CAFE_B]).arrange(RIGHT, buff=0.2)
        ta = kit.prose(r"total $14$", size=th.SIZE_SMALL, color=self.color, width=None)
        tb = kit.prose(r"total $14$", size=th.SIZE_SMALL, color=self.colors[1], width=None)
        ra = VGroup(pa, ta).arrange(RIGHT, buff=0.35)
        rb = VGroup(pb, tb).arrange(RIGHT, buff=0.35)
        f = kit.formula(r"P(x_1,\ldots,x_4) = e^{-4\lambda}\,\lambda^{14} \times \frac{1}{x_1!\,x_2!\,x_3!\,x_4!}",
                        size=th.SIZE_MATH_SMALL)
        note = kit.prose(r"The factorial part has no $\lambda$ in it, so it changes the height of the curve, "
                         r"never where it peaks.", size=th.SIZE_SMALL, color=th.INK_3, width=5.6)
        left = VGroup(ra, rb, f, note).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        ax = kit.axes([0, 8, 1], [0, 1.0, 0.25], width=5.4, height=3.6, show_y_axis=False,
                      x_numbers=[0, 2, 4, 6, 8], x_label=r"\lambda")
        row = VGroup(left, ax).arrange(RIGHT, buff=0.6)
        self.place(row)
        scale = 1 / (np.exp(-14) * 3.5**14 / 34560.0)  # puts pattern A's peak at height 1

        def lik(lam, fact):
            return np.exp(-4 * lam) * lam**14 / fact * scale

        ca = ax.plot(lambda v: lik(v, 34560.0) * 0.9, x_range=[0.01, 8, 0.02], color=self.color,
                     stroke_width=th.STROKE_CURVE + 5)
        cb = ax.plot(lambda v: lik(v, 103680.0) * 0.9, x_range=[0.01, 8, 0.02], color=self.colors[1],
                     stroke_width=th.STROKE_CURVE)
        cb_up = ax.plot(lambda v: lik(v, 34560.0) * 0.9, x_range=[0.01, 8, 0.02], color=self.colors[1],
                        stroke_width=th.STROKE_CURVE)
        cb_up.set_stroke(opacity=0.9)
        peak = kit.vline(ax, 3.5, 0.95, color=th.INK_3)
        ptag = kit.math_label(r"\hat\lambda = 14/4 = 3.5", size=th.SIZE_LABEL, color=th.INK_3).next_to(
            ax.c2p(3.5, 0.95), UR, buff=0.05)
        ratio = kit.math_label(r"\times 3", size=th.SIZE_LABEL, color=self.colors[1]).move_to(ax.c2p(5.6, 0.55))
        with self.narrate(
            "The same pattern appears whenever an experiment counts things. "
            "A café owner counts customers in four separate hours: 3, 5, 2, and 4. "
            "Multiply out the Poisson chance of those counts, and the rate λ appears only through their sum, 14. "
            "Another four hours, 6, 1, 4, and 3, also add up to 14. "
            "Its curve has the same shape, lower by a constant factor that comes from the factorials. "
            "Scale it up and the two curves match exactly, with the same peak at 3.5 customers an hour. "
            "The total is a sufficient statistic for the arrival rate."
        ) as t:
            t.wait_until("A café owner")
            self.play(LaggedStart(*[FadeIn(p, scale=0.7) for p in pa], lag_ratio=0.2), FadeIn(ta), run_time=1.2)
            t.wait_until("Multiply out")
            self.play(Write(f), Create(ax), Create(ca), run_time=1.6)
            t.wait_until("Another four hours")
            self.play(LaggedStart(*[FadeIn(p, scale=0.7) for p in pb], lag_ratio=0.2), FadeIn(tb), run_time=1.2)
            t.wait_until("Its curve")
            self.play(Create(cb), FadeIn(note), run_time=1.2)
            t.wait_until("Scale it up")
            self.play(FadeIn(ratio), Transform(cb, cb_up), run_time=1.4)
            self.play(Create(peak), FadeIn(ptag), run_time=0.7)

    def formulas(self):
        self.slide("formulas", "The formulas you need", book_section="s-the-formulas-you-need")
        items = [
            ("One exact sequence", r"P(\text{sequence}) = p^{x}(1-p)^{n-x}",
             r"depends on the sequence only through $x$"),
            ("Estimate of $p$", r"\hat p = \frac{x}{n}", r"built from the count"),
            ("Counts in $n$ periods", r"P(x_1,\ldots,x_n) = e^{-n\lambda}\frac{\lambda^{x_1+\cdots+x_n}}{x_1!\cdots x_n!}",
             r"$\lambda$ enters only through $T = x_1 + \cdots + x_n$"),
            ("Estimate of $\\lambda$", r"\hat\lambda = \frac{T}{n}", r"built from the total"),
        ]
        cards = VGroup()
        for name, tex, sub in items:
            body = VGroup(kit.formula(tex, size=th.SIZE_MATH_SMALL),
                          kit.prose(sub, size=th.SIZE_LABEL, color=th.INK_3, width=None)).arrange(
                DOWN, buff=0.2, aligned_edge=LEFT)
            cards.add(kit.callout("result", body, self.tier, title=name, width=6.1))
        grid = VGroup(VGroup(cards[0], cards[1]).arrange(RIGHT, buff=0.4, aligned_edge=UP),
                      VGroup(cards[2], cards[3]).arrange(RIGHT, buff=0.4, aligned_edge=UP)).arrange(
            DOWN, buff=0.4, aligned_edge=LEFT)
        self.place(grid)
        with self.narrate(
            "Here are the formulas in one place. "
            "The chance of one exact sequence of n tosses with x heads is p to the x times 1 minus p to the n "
            "minus x, which depends on the sequence only through x. "
            "The estimate of p built from that count is x over n. "
            "For counts in n periods with the same hidden rate, λ enters the probability only through the total, "
            "T. "
            "And the estimate of λ built from the total is T over n."
        ) as t:
            for card, cue in zip(cards, ["The chance of one", "The estimate of p", "For counts", "And the estimate"]):
                t.wait_until(cue)
                self.play(FadeIn(card, shift=UP * 0.1), run_time=0.7)

    def worked_example(self):
        self.slide("worked-example", "Two sequences, one probability", book_section="s-a-worked-example")
        d = kit.Derivation(
            [
                r"0.6^6 &= 0.216^2 = 0.046656",
                r"0.4^4 &= 0.16^2 = 0.0256",
                r"P(A) &= 0.046656 \times 0.0256 \approx 0.001194",
                r"P(B) &= 0.6^6 \times 0.4^4 \approx 0.001194",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.42,
        )
        sa = kit.prose(r"A: H T H H T H T H T H", size=th.SIZE_SMALL, color=th.INK_2, width=None)
        sb = kit.prose(r"B: H H H H H H T T T T", size=th.SIZE_SMALL, color=th.INK_2, width=None)
        cand = kit.prose(r"Candidate $p = 0.6$", size=th.SIZE_SMALL, color=self.color, width=None)
        top = VGroup(cand, sa, sb).arrange(DOWN, buff=0.2, aligned_edge=LEFT)
        concl = kit.prose(r"Either way the evidence is the count: $\hat p = 6/10 = 0.6$.", size=th.SIZE_BODY,
                          color=self.color, width=None)
        right = VGroup(d, concl).arrange(DOWN, buff=0.55, aligned_edge=LEFT)
        row = VGroup(top, right).arrange(RIGHT, buff=0.9, aligned_edge=UP)
        self.place(row)
        with self.narrate(
            "Check a candidate value, p equal to 0.6, against two sequences that both have six heads. "
            "For sequence A, work out 0.6 to the sixth first: 0.6 cubed is 0.216, and its square is 0.046656. "
            "Then 0.4 to the fourth: 0.16 squared, which is 0.0256. "
            "Multiplying gives about 0.001194. "
            "Sequence B is built from exactly the same six factors of 0.6 and four of 0.4, so its probability is "
            "the identical number. "
            "Whichever sequence you saw, the candidate gets the same support, and your estimate is 6 over 10, "
            "which is 0.6."
        ) as t:
            self.play(FadeIn(top), run_time=0.8)
            t.wait_until("For sequence A")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("Then 0.4")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("Multiplying gives")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("Sequence B is built")
            self.play(d.show(3), run_time=1.0)
            t.wait_until("Whichever sequence")
            self.play(FadeIn(concl, shift=UP * 0.1), run_time=0.8)

    def mistakes(self):
        self.slide("mistakes", "Common mistakes", book_section="s-common-mistakes")
        items = kit.bullets(
            [
                r"Assuming the total is sufficient for whatever you want. It says nothing about which hour was "
                r"busiest.",
                r"Confusing a sufficient \textit{statistic} with a sufficient \textit{sample size}.",
                r"Believing throwing data away always costs something. Sufficiency names the provable exceptions.",
                r"Treating sufficiency as a property of the number alone. It belongs to a number in a model.",
                r"Checking with one or two sequences and stopping. Only the algebra covers every sequence.",
            ],
            size=th.SIZE_SMALL,
            width=12.4,
            marker_color=th.BAD,
            buff=0.32,
        )
        self.place(items, "top-left")
        with self.narrate(
            "Five mistakes come up again and again. "
            "The first is assuming the total is sufficient for whatever you want to know. "
            "It is sufficient for the café's arrival rate, but it says nothing about which hour was busiest. "
            "The second is confusing a sufficient statistic with a sufficient sample size: the same word for "
            "unrelated ideas. "
            "The third is believing that throwing data away always costs something. "
            "Usually it does, and sufficiency identifies the provable exceptions. "
            "The fourth is treating sufficiency as a property of the number itself, outside its model. "
            "And the fifth is checking one or two sequences and stopping. "
            "A couple of matching examples prove nothing; the algebra covers every sequence."
        ) as t:
            for i, cue in enumerate(["The first is", "The second is", "The third is", "The fourth is",
                                     "And the fifth"]):
                t.wait_until(cue)
                self.play(FadeIn(items[i], shift=RIGHT * 0.15), run_time=0.6)
