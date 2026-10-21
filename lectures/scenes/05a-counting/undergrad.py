"""Chapter 5a, undergraduate tier: counting beyond the three formulas.

Teaches from content/chapters/05a-counting/undergrad.md. Numbers (checked
with Python's math module and numpy): n = k = 2 with replacement gives
ordered 1/4, 1/2, 1/4 for {1,1}, {1,2}, {2,2}; MISSISSIPPI
11!/(1! 4! 4! 2!) = 34650; 4 balls in 3 boxes C(6,2) = 15; m = n = r = 4
Vandermonde 1 + 16 + 36 + 16 + 1 = 70 = C(8,4); D_4 = 9, D_5 = 44,
D_7 = 1854, D_8 = 14833; D_n/n! for n = 1..8 is 0, 0.5, 0.3333, 0.375,
0.3667, 0.3681, 0.3679, 0.3679 against 1/e = 0.3679; eight colleagues:
8! = 40320, P(no match) = 14833/40320 = 0.3679, P(one) = 8 x 1854/40320 =
14832/40320 = 0.3679 (0.36786), P(at least one match) = 0.632; simulation
of 1e5 draws, default_rng(1): 0.369 and 0.366; Poisson-type masses
C(8,m) D_{8-m}/8! = 0.3679, 0.3679, 0.1840, 0.0611, 0.0156 for m = 0..4;
birthdays N = 365, k = 23: exact 0.507, approximation 0.500, threshold
1.18 sqrt(365) = 22.5; Stirling ratio 0.9221 (n=1), 0.9917 (n=10), 0.9958
(n=20), error near 1/(12n); 100 tosses: 1/sqrt(50 pi) = 0.0798 against
exact 0.0796.
"""

from math import comb, exp, factorial, pi, prod, sqrt

from manim import *

import kit
from kit import theme as th


def derangements(n):
    return round(factorial(n) * sum((-1) ** j / factorial(j) for j in range(n + 1)))


def birthday_exact(k, n=365):
    return 1 - prod(1 - i / n for i in range(k))


def birthday_approx(k, n=365):
    return 1 - exp(-k * (k - 1) / (2 * n))


def stirling_ratio(n):
    return sqrt(2 * pi * n) * (n / exp(1)) ** n / factorial(n)


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "Counting, extended. How many ways can it happen, without listing them all? "
                "The school formulas count distinct objects. "
                "This lecture handles identical objects, overlapping conditions, and counts too large to "
                "evaluate. "
                "It also flags the one place where a correct count gives a wrong probability."
            )
        )
        self.four_ways()
        self.ordered_trap()
        self.multinomial()
        self.stars_and_bars()
        self.counting_twice()
        self.matching_setup()
        self.matching_limit()
        self.birthday()
        self.stirling()
        self.assumptions()
        self.worked_example()
        self.closing_slide(
            [
                r"Four ways to sample; count ordered outcomes when replacing.",
                r"Multinomials, stars and bars, and counting one set twice.",
                r"Inclusion–exclusion: no match has probability near $1/e$.",
                r"Stirling for big factorials, best used on ratios.",
            ],
            narration=(
                "Here is what to keep. Sampling has four counts, and with replacement you count ordered "
                "outcomes. "
                "Multinomial coefficients, stars and bars, and counting one set twice extend the school "
                "formulas. "
                "Inclusion and exclusion shows that the chance of no match is near 1 over e. "
                "And Stirling's formula tames huge factorials, best used on ratios. "
                "These ideas return as tools in later chapters, wherever a probability is a ratio of counts."
            ),
            stepping_up=(
                "There is no postgraduate lecture for this chapter. Counting returns as a tool in the standard "
                "families, in permutation tests, and inside the normal approximation to the binomial."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def four_ways(self):
        self.slide("four-ways", "Four ways to sample", book_section="s-four-ways-to-sample")
        rows = [
            ["Ordered", r"$\dfrac{n!}{(n-k)!}$", r"$n^k$"],
            ["Unordered", r"$\dbinom{n}{k}$", r"$\dbinom{n+k-1}{k}$"],
        ]
        tab = kit.table(rows, header=["", "Without replacement", "With replacement"],
                        align=["l", "c", "c"], size=th.SIZE_BODY, col_gap=1.1, row_gap=0.5)
        tab.cells[2][2].set_color(th.BAD)
        setup = kit.prose(r"Draw $k$ times from $n$ distinct objects. Record the order or not; put each object "
                          r"back or not.", size=th.SIZE_SMALL, color=th.INK_3, width=11.5)
        flag = kit.prose(r"Three cells are the school formulas. The fourth, unordered with replacement, is a "
                         r"stars-and-bars count.", size=th.SIZE_SMALL, color=th.BAD, width=11.5)
        col = VGroup(setup, tab, flag).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "Draw k times from n distinct objects. "
            "You can record the order or not, and put each object back or not. "
            "That gives four counts. "
            "Ordered without replacement is n factorial over n minus k factorial. "
            "Ordered with replacement is n to the k. "
            "Unordered without replacement is n choose k. "
            "Unordered with replacement is n plus k minus 1, choose k. "
            "Three of these cells are the school formulas. The fourth needs a derivation, coming shortly."
        ) as t:
            self.play(FadeIn(setup), FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=1.0)
            t.wait_until("Ordered without")
            self.play(FadeIn(tab.cells[1][0]), FadeIn(tab.cells[1][1]), run_time=0.8)
            t.wait_until("Ordered with replacement")
            self.play(FadeIn(tab.cells[1][2]), run_time=0.8)
            t.wait_until("Unordered without")
            self.play(FadeIn(tab.cells[2][0]), FadeIn(tab.cells[2][1]), run_time=0.8)
            t.wait_until("Unordered with replacement")
            self.play(FadeIn(tab.cells[2][2]), run_time=0.8)
            t.wait_until("Three of these")
            self.play(FadeIn(flag), run_time=0.8)

    def ordered_trap(self):
        self.slide("ordered-trap", "Count ordered outcomes when replacing",
                   book_section="s-four-ways-to-sample")
        c = self.colors
        cells = VGroup()
        specs = [("1,1", c[0]), ("1,2", c[1]), ("2,1", c[1]), ("2,2", c[2])]
        for text, col in specs:
            box = RoundedRectangle(corner_radius=0.08, width=1.2, height=0.8, color=col, fill_color=col,
                                   fill_opacity=0.14, stroke_width=3)
            cells.add(VGroup(box, kit.math_label(text, size=th.SIZE_LABEL + 2, color=col)))
        cells.arrange_in_grid(2, 2, buff=0.2)
        cap = kit.prose(r"Four ordered draws, $n = k = 2$, equally likely", size=th.SIZE_SMALL, color=th.INK_3,
                        width=4.8)
        left = VGroup(cap, cells).arrange(DOWN, buff=0.4)
        ax = kit.axes([0, 4, 1], [0, 0.6, 0.25], width=5.4, height=3.0, show_y_axis=False)
        heights = [0.25, 0.5, 0.25]
        bars = VGroup()
        for i, (h, col) in enumerate(zip(heights, [c[0], c[1], c[2]])):
            r = Rectangle(width=0.9, height=3.0 * h / 0.6, fill_color=col, fill_opacity=0.4, stroke_color=col,
                          stroke_width=2.5)
            r.move_to(ax.c2p(i + 1, 0), aligned_edge=DOWN)
            bars.add(r)
        names = VGroup(*[kit.prose(t, size=th.SIZE_LABEL, color=th.INK_3, width=None).next_to(ax.c2p(i + 1, 0), DOWN, buff=0.15)
                         for i, t in enumerate([r"$\{1,1\}$", r"$\{1,2\}$", r"$\{2,2\}$"])])
        probs = VGroup(*[kit.math_label(t, size=th.SIZE_LABEL + 2, color=col).next_to(bars[i], UP, buff=0.12)
                         for i, (t, col) in enumerate(zip([r"\tfrac14", r"\tfrac12", r"\tfrac14"], [c[0], c[1], c[2]]))])
        right = VGroup(ax, bars, names, probs)
        note = kit.prose(r"Unordered outcomes are not equally likely.", size=th.SIZE_SMALL, color=th.BAD, width=None)
        row = VGroup(left, right).arrange(RIGHT, buff=1.0)
        col = VGroup(row, note).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "Under uniform random sampling, the outcomes in the three familiar cells are equally likely. "
            "The fourth cell breaks that. "
            "Take n equal to 2 and k equal to 2. "
            "Four ordered draws are equally likely. "
            "The unordered outcome one-one comes from one of them, so it has probability 1 over 4. "
            "One-two comes from two of them, so it has probability 1 over 2. "
            "Two-two has probability 1 over 4. "
            "For a probability from sampling with replacement, count ordered outcomes."
        ) as t:
            t.wait_until("Take n equal")
            self.play(FadeIn(cap), run_time=0.6)
            t.wait_until("Four ordered")
            self.play(LaggedStart(*[FadeIn(x, scale=0.9) for x in cells], lag_ratio=0.2), run_time=1.4)
            t.wait_until("The unordered outcome")
            self.play(Create(ax.x_axis), FadeIn(bars[0], shift=UP * 0.1), FadeIn(names[0]), FadeIn(probs[0]),
                      run_time=1.0)
            t.wait_until("One-two")
            self.play(FadeIn(bars[1], shift=UP * 0.1), FadeIn(names[1]), FadeIn(probs[1]), run_time=1.0)
            t.wait_until("Two-two")
            self.play(FadeIn(bars[2], shift=UP * 0.1), FadeIn(names[2]), FadeIn(probs[2]), run_time=1.0)
            t.wait_until("For a probability")
            self.play(FadeIn(note), run_time=0.8)

    def multinomial(self):
        self.slide("multinomial", "Multinomial coefficients",
                   book_section="s-multinomial-coefficients")
        c = self.colors
        palette = {"M": c[0], "I": c[1], "S": c[2], "P": c[3]}
        word = VGroup()
        for ch in "MISSISSIPPI":
            col = palette[ch]
            sq = RoundedRectangle(corner_radius=0.06, width=0.62, height=0.62, color=col, fill_color=col,
                                  fill_opacity=0.14, stroke_width=2.5)
            word.add(VGroup(sq, kit.label(ch, size=th.SIZE_LABEL + 2, color=col, weight=SEMIBOLD).move_to(sq)))
        word.arrange(RIGHT, buff=0.1)
        counts = kit.prose(r"M once, I four times, S four times, P twice", size=th.SIZE_SMALL, color=th.INK_3,
                           width=None)
        gen = kit.formula(r"\binom{n}{n_1, n_2, \dots, n_k} = \frac{n!}{n_1!\, n_2! \cdots n_k!}",
                          size=th.SIZE_MATH_SMALL)
        ex = kit.formula(r"\frac{11!}{1!\,4!\,4!\,2!} = 34650", size=th.SIZE_MATH_SMALL, color=self.color)
        thm = kit.prose(r"\textbf{Multinomial theorem:} in $(x_1 + \cdots + x_k)^n$, the coefficient of "
                        r"$x_1^{n_1} \cdots x_k^{n_k}$ is this coefficient.", size=th.SIZE_SMALL, color=th.INK_2,
                        width=11.5)
        col = VGroup(gen, VGroup(word, counts).arrange(DOWN, buff=0.25), ex, thm).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "The school tier divided 6 factorial by 3 factorial times 2 factorial to count BANANA. "
            "The general version splits n distinct objects into labelled groups whose sizes add up to n. "
            "Choose the first group in n choose n 1 ways, then the second from what is left, and so on. "
            "The product telescopes to n factorial over the product of the group factorials. "
            "For MISSISSIPPI, split the 11 positions among M, I, S, and P, in groups of 1, 4, 4, and 2. "
            "That gives 34,650 words. "
            "Expanding a sum raised to the power n collects exactly these numbers as coefficients. "
            "That is the multinomial theorem."
        ) as t:
            t.wait_until("The general version")
            self.play(Write(gen), run_time=1.6)
            t.wait_until("For MISSISSIPPI")
            self.play(LaggedStart(*[FadeIn(x, shift=DOWN * 0.1) for x in word], lag_ratio=0.1), FadeIn(counts),
                      run_time=1.6)
            t.wait_until("That gives")
            self.play(Write(ex), run_time=1.2)
            t.wait_until("Expanding a sum")
            self.play(FadeIn(thm), run_time=0.9)

    def stars_and_bars(self):
        self.slide("stars-and-bars", "Stars and bars", book_section="s-stars-and-bars")
        c = self.colors
        symbols = "oo|o|o"
        row = VGroup()
        for i, s in enumerate(symbols):
            slot = Square(side_length=0.8, color=th.INK_4, stroke_width=2)
            row.add(slot)
        row.arrange(RIGHT, buff=0.1)
        marks = VGroup()
        for slot, s in zip(row, symbols):
            if s == "o":
                m = Dot(slot.get_center(), radius=0.15, color=c[1])
            else:
                m = Line(slot.get_center() + DOWN * 0.3, slot.get_center() + UP * 0.3, color=c[2], stroke_width=6)
            marks.add(m)
        cap = kit.prose(r"4 identical balls in 3 labelled boxes: $x_1 + x_2 + x_3 = 4$, here $(2, 1, 1)$.",
                        size=th.SIZE_SMALL, color=th.INK_3, width=11.5)
        f1 = kit.formula(r"\binom{6}{2} = 15", size=th.SIZE_MATH, color=self.color)
        f2 = kit.formula(r"\binom{n+k-1}{k} = \binom{n+k-1}{n-1}", size=th.SIZE_MATH_SMALL)
        f3 = kit.prose(r"Every box non-empty: place one ball in each first. There are $\binom{k-1}{n-1}$ solutions.",
                       size=th.SIZE_SMALL, color=th.INK_2, width=11.5)
        col = VGroup(cap, VGroup(row, marks), VGroup(f1, f2).arrange(RIGHT, buff=1.0), f3).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "How many ways can k identical balls go into n labelled boxes? "
            "Take 4 balls and 3 boxes. "
            "Write each ball as a dot and each wall between boxes as a bar. "
            "Three boxes need 2 bars, so every filling is a row of 6 symbols. "
            "It is fixed by choosing which 2 positions hold the bars. "
            "So there are 6 choose 2, or 15, fillings. "
            "In general the count is n plus k minus 1, choose k. "
            "If every box must be non-empty, place one ball in each first, and distribute the rest."
        ) as t:
            self.play(FadeIn(cap), run_time=0.6)
            t.wait_until("Take 4 balls")
            self.play(Create(row), run_time=1.0)
            t.wait_until("Write each ball")
            self.play(LaggedStart(*[FadeIn(m, scale=0.5) for m in marks], lag_ratio=0.25), run_time=1.8)
            t.wait_until("It is fixed")
            self.play(*[Indicate(marks[i], color=c[2], scale_factor=1.3) for i in (2, 4)], run_time=1.0)
            t.wait_until("So there are")
            self.play(Write(f1), run_time=1.0)
            t.wait_until("In general")
            self.play(Write(f2), run_time=1.2)
            t.wait_until("If every box")
            self.play(FadeIn(f3), run_time=0.8)

    def counting_twice(self):
        self.slide("counting-twice", "Prove identities by counting twice",
                   book_section="s-identities-by-counting-twice")
        c = self.colors
        binom = kit.formula(r"(1+x)^n = \sum_{k=0}^{n} \binom{n}{k} x^k", size=th.SIZE_MATH_SMALL)
        two_n = kit.formula(r"x = 1:\ \sum_k \binom{n}{k} = 2^n", size=th.SIZE_MATH_SMALL, color=self.color)
        two_n_note = kit.prose("the number of subsets of an $n$-set", size=th.SIZE_SMALL, color=th.INK_3, width=None)
        left = VGroup(binom, two_n, two_n_note).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        women = VGroup(*[Dot(radius=0.13, color=c[1]) for _ in range(4)]).arrange(RIGHT, buff=0.18)
        men = VGroup(*[Dot(radius=0.13, color=c[2]) for _ in range(4)]).arrange(RIGHT, buff=0.18)
        pool = VGroup(women, men).arrange(RIGHT, buff=0.5)
        pool_names = VGroup(
            kit.prose(r"$m$ women", size=th.SIZE_LABEL, color=c[1], width=None).next_to(women, DOWN, buff=0.15),
            kit.prose(r"$n$ men", size=th.SIZE_LABEL, color=c[2], width=None).next_to(men, DOWN, buff=0.15),
        )
        pool_g = VGroup(pool, pool_names)
        vand = kit.formula(r"\sum_{j} \binom{m}{j}\binom{n}{r-j} = \binom{m+n}{r}", size=th.SIZE_MATH_SMALL,
                           color=self.color)
        check = kit.prose(r"Check, $m = n = r = 4$: $1 + 16 + 36 + 16 + 1 = 70 = \binom{8}{4}$.",
                          size=th.SIZE_SMALL, color=th.INK_3, width=6.0)
        right = VGroup(pool_g, vand, check).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(left, right).arrange(RIGHT, buff=0.9, aligned_edge=UP)
        self.place(row)
        with self.narrate(
            "Expand 1 plus x to the n by choosing x from k of the n brackets. "
            "That gives the binomial theorem. "
            "Putting x equal to 1 gives 2 to the n, the number of subsets of an n-set. "
            "The cleanest proofs count one set two ways. "
            "Take m women and n men, and count committees of size r. "
            "Counted directly, there are m plus n choose r. "
            "Counted by the number j of women, there are m choose j times n choose r minus j, added over j. "
            "Both sides count the same set, so they are equal. This is Vandermonde's identity. "
            "Divided by the left side, its terms are hypergeometric probabilities, which sum to 1."
        ) as t:
            self.play(Write(binom), run_time=1.4)
            t.wait_until("Putting x")
            self.play(Write(two_n), FadeIn(two_n_note), run_time=1.2)
            t.wait_until("Take m women")
            self.play(FadeIn(women), FadeIn(men), FadeIn(pool_names), run_time=1.0)
            t.wait_until("Counted directly")
            self.play(Write(vand), run_time=1.6)
            t.wait_until("Both sides")
            self.play(FadeIn(check), run_time=0.8)

    def matching_setup(self):
        self.slide("matching-setup", "Inclusion–exclusion and the matching problem",
                   book_section="s-inclusion-exclusion-and-the-matching-problem")
        c = self.colors
        ie = kit.formula(
            r"P\Big(\bigcup_{i=1}^n A_i\Big) = \sum_{j=1}^{n} (-1)^{j+1} \sum_{i_1 < \cdots < i_j} "
            r"P(A_{i_1} \cap \cdots \cap A_{i_j})", size=th.SIZE_MATH_SMALL)
        setup = kit.prose(r"$n$ letters into $n$ addressed envelopes, all $n!$ orders equally likely. "
                          r"$A_i$: letter $i$ reaches its own envelope.", size=th.SIZE_SMALL, color=th.INK_3,
                          width=11.5)
        d = kit.Derivation(
            [
                r"\text{any } j \text{ named letters matched:} &\ (n-j)! \text{ of } n! \text{ orders}",
                r"\text{each inner sum} &= \binom{n}{j}\frac{(n-j)!}{n!} = \frac{1}{j!}",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        col = VGroup(ie, setup, d).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "Inclusion and exclusion extends to n events. "
            "Add the single events, subtract the pairs, add the triples, and keep alternating. "
            "In the matching problem, n letters go into n addressed envelopes at random. "
            "Let A i be the event that letter i reaches its own envelope. "
            "Any j named letters are all matched in n minus j factorial of the n factorial orders. "
            "There are n choose j ways to name them. "
            "So each inner sum is 1 over j factorial."
        ) as t:
            self.play(Write(ie), run_time=2.0)
            t.wait_until("In the matching")
            self.play(FadeIn(setup), run_time=0.9)
            t.wait_until("Any j named")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("There are n choose")
            self.pause(0.3)
            t.wait_until("So each inner")
            self.play(d.show(1), run_time=1.2)

    def matching_limit(self):
        self.slide("matching-limit", "Nobody gets their own letter: about 1/e",
                   book_section="s-inclusion-exclusion-and-the-matching-problem")
        c = self.colors
        ax = kit.axes([0, 9, 1], [0, 0.6, 0.2], width=6.4, height=3.2, x_label="n", x_numbers=list(range(1, 9)))
        for v, tx in [(0, "0"), (0.2, "0.2"), (0.4, "0.4"), (0.6, "0.6")]:
            ax.add(kit.math_label(tx, size=th.SIZE_LABEL - 2, color=th.INK_3).next_to(ax.c2p(0, v), LEFT, buff=0.14))
        # y labels need one decimal place: redraw them
        ax.number_labels  # keep reference; y labels drawn below
        vals = [derangements(n) / factorial(n) for n in range(1, 9)]
        dots = VGroup(*[Dot(ax.c2p(n, v), radius=0.1, color=self.color) for n, v in zip(range(1, 9), vals)])
        level = DashedLine(ax.c2p(0, exp(-1)), ax.c2p(9, exp(-1)), color=th.INK_4, stroke_width=th.STROKE_AXIS)
        lvl_tag = kit.math_label(r"1/e \approx 0.368", size=th.SIZE_LABEL, color=th.INK_3).next_to(
            ax.c2p(9, exp(-1)), UP, buff=0.12).shift(LEFT * 0.9)
        y_title = kit.math_label(r"D_n / n!", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax.c2p(0, 0.6), UP, buff=0.2)
        plot = VGroup(ax, dots, level, lvl_tag, y_title)
        f1 = kit.formula(r"P(\text{no match}) = \sum_{j=0}^{n} \frac{(-1)^j}{j!} \to e^{-1}", size=th.SIZE_MATH_SMALL)
        f2 = kit.formula(r"D_4 = 9,\quad D_5 = 44,\quad D_8 = 14833", size=th.SIZE_MATH_SMALL, color=self.color)
        f3 = kit.prose(r"Exactly $m$ matches: $\binom{n}{m} D_{n-m}$ orders, tending to a Poisson(1).",
                       size=th.SIZE_SMALL, color=th.INK_2, width=5.2)
        right = VGroup(f1, f2, f3).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.7)
        self.place(row)
        with self.narrate(
            "Put the pieces together. "
            "The chance of no match is an alternating sum of 1 over j factorial. "
            "That is a partial sum of the series for 1 over e, so it tends to about 0.368. "
            "The convergence is fast. For 8 letters it is already 0.3679. "
            "The count of orders with no match is the derangement number D n: 9 for 4 letters, 44 for 5, "
            "and 14,833 for 8. "
            "Exactly m matches happen in n choose m times D n minus m orders. "
            "The number of matches settles into a Poisson distribution with mean 1."
        ) as t:
            self.play(Create(ax), FadeIn(y_title), run_time=1.0)
            t.wait_until("The chance of no match")
            self.play(Write(f1), run_time=1.6)
            t.wait_until("That is a partial")
            self.play(Create(level), FadeIn(lvl_tag), run_time=1.0)
            t.wait_until("The convergence")
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in dots], lag_ratio=0.3), run_time=2.4)
            t.wait_until("The count of orders")
            self.play(Write(f2), run_time=1.2)
            t.wait_until("Exactly m matches")
            self.play(FadeIn(f3), run_time=0.8)

    def birthday(self):
        self.slide("birthday", "Occupancy and the birthday problem",
                   book_section="s-occupancy-and-the-birthday-problem")
        c = self.colors
        ax = kit.axes([0, 60, 10], [0, 1, 0.25], width=6.4, height=3.4, x_label="k", x_numbers=[0, 10, 20, 30, 40, 50, 60])
        for v, tx in [(0, "0"), (0.5, "0.5"), (1.0, "1")]:
            ax.add(kit.math_label(tx, size=th.SIZE_LABEL - 2, color=th.INK_3).next_to(ax.c2p(0, v), LEFT, buff=0.14))
        ys = VGroup()
        exact = ax.plot(lambda k: birthday_exact(int(round(k))), x_range=[0, 60, 1], color=self.color,
                        stroke_width=th.STROKE_CURVE, use_smoothing=False)
        approx = ax.plot(lambda k: birthday_approx(k), x_range=[0, 60, 0.5], color=c[2],
                         stroke_width=th.STROKE_CURVE - 1)
        marker = kit.vline(ax, 23, birthday_exact(23))
        dot = Dot(ax.c2p(23, birthday_exact(23)), radius=0.1, color=th.BAD)
        tag = kit.math_label(r"k = 23:\ 0.507", size=th.SIZE_LABEL, color=th.BAD).move_to(ax.c2p(37, 0.35))
        key = kit.legend([("exact", self.color), ("approximation", c[2])])
        key.move_to(ax.c2p(46, 0.12))
        plot = VGroup(ax, exact, approx, marker, dot, tag, key)
        f1 = kit.formula(r"P(\text{some box holds two}) \approx 1 - \exp\!\Big(-\frac{k(k-1)}{2N}\Big)",
                         size=th.SIZE_MATH_SMALL)
        f2 = kit.prose(r"$N = 365$, $k = 23$: exact $0.507$, approximation $0.500$.", size=th.SIZE_SMALL,
                       color=th.INK_2, width=5.2)
        f3 = kit.prose(r"A collision is likely near $k \approx 1.18\sqrt{N}$: $\binom{k}{2}$ pairs, each colliding "
                       r"with chance $1/N$.", size=th.SIZE_SMALL, color=th.INK_2, width=5.2)
        right = VGroup(f2, f3).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        col = VGroup(f1, VGroup(plot, right).arrange(RIGHT, buff=0.7)).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "Throw k distinguishable balls independently and uniformly into N boxes. "
            "The chance that no two share a box is a product. "
            "The chance that some box holds two is about 1 minus e to the power of minus k times k minus 1, "
            "over 2N. "
            "For birthdays, N is 365 and k is 23. "
            "The exact chance is 0.507, and the approximation gives 0.500. "
            "A collision becomes likely near 1.18 root N, "
            "because k balls form k choose 2 pairs, and each pair collides with chance 1 over N."
        ) as t:
            self.play(Create(ax), run_time=0.9)
            t.wait_until("The chance that some")
            self.play(Write(f1), run_time=1.6)
            self.play(Create(exact), Create(approx), FadeIn(key), run_time=1.6)
            t.wait_until("For birthdays")
            self.play(Create(marker), FadeIn(dot), FadeIn(tag), run_time=1.0)
            t.wait_until("The exact chance")
            self.play(FadeIn(f2), run_time=0.8)
            t.wait_until("A collision becomes")
            self.play(FadeIn(f3), run_time=0.8)

    def stirling(self):
        self.slide("stirling", "Stirling's approximation", book_section="s-stirling-s-approximation")
        c = self.colors
        ax = kit.axes([0, 20, 5], [0.9, 1.0, 0.05], width=6.0, height=3.0, x_label="n", x_numbers=[0, 5, 10, 15, 20])
        for v, tx in [(0.9, "0.90"), (0.95, "0.95"), (1.0, "1.00")]:
            ax.add(kit.math_label(tx, size=th.SIZE_LABEL - 2, color=th.INK_3).next_to(ax.c2p(0, v), LEFT, buff=0.14))
        pts = VGroup(*[Dot(ax.c2p(n, stirling_ratio(n)), radius=0.07, color=self.color) for n in range(1, 21)])
        one = DashedLine(ax.c2p(0, 1.0), ax.c2p(20, 1.0), color=th.INK_4, stroke_width=th.STROKE_AXIS)
        ten = Dot(ax.c2p(10, stirling_ratio(10)), radius=0.12, color=th.BAD)
        ten_tag = kit.math_label(r"n = 10:\ 0.9917", size=th.SIZE_LABEL, color=th.BAD).move_to(ax.c2p(13.5, 0.935))
        ylab = kit.prose("ratio of the two sides", size=th.SIZE_LABEL, color=th.INK_3, width=None).next_to(
            ax.c2p(0, 1.0), UP, buff=0.2).align_to(ax.c2p(0, 1.0), LEFT)
        plot = VGroup(ax, pts, one, ten, ten_tag, ylab)
        f1 = kit.formula(r"n! \sim \sqrt{2\pi n}\,\Big(\frac{n}{e}\Big)^n", size=th.SIZE_MATH_SMALL, color=self.color)
        f2 = kit.formula(r"\binom{2n}{n} \sim \frac{4^n}{\sqrt{\pi n}}", size=th.SIZE_MATH_SMALL)
        f3 = kit.prose(r"100 tosses, exactly 50 heads: $1/\sqrt{50\pi} \approx 0.0798$, exact $0.0796$.",
                       size=th.SIZE_SMALL, color=th.INK_2, width=5.4)
        right = VGroup(f1, f2, f3).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.7)
        self.place(row)
        with self.narrate(
            "Exact counts such as 1000 choose 500 overflow a calculator. "
            "Stirling's formula says n factorial is about root 2 pi n times n over e, to the n. "
            "Here the tilde means that the ratio of the two sides tends to 1. "
            "The relative error is about 1 over 12 n. At n equal to 10, the ratio is 0.9917. "
            "Applied to the central binomial coefficient, it gives 4 to the n over root pi n. "
            "So the chance of exactly n heads in 2n fair tosses is about 1 over root pi n. "
            "For 100 tosses that is 0.0798, against the exact 0.0796."
        ) as t:
            self.play(Create(ax), FadeIn(ylab), Create(one), run_time=1.0)
            t.wait_until("Stirling's formula")
            self.play(Write(f1), run_time=1.6)
            t.wait_until("Here the tilde")
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in pts], lag_ratio=0.15), run_time=2.4)
            t.wait_until("The relative error")
            self.play(FadeIn(ten), FadeIn(ten_tag), run_time=0.8)
            t.wait_until("Applied to the central")
            self.play(Write(f2), run_time=1.2)
            t.wait_until("For 100 tosses")
            self.play(FadeIn(f3), run_time=0.8)

    def assumptions(self):
        self.slide("assumptions", "Assumptions and when they fail",
                   book_section="s-assumptions-and-when-they-fail")
        items = kit.bullets(
            [
                r"\textbf{Equally likely.} An unordered sample with replacement breaks it; count ordered outcomes.",
                r"\textbf{Distinguishable or not.} Stars and bars needs identical balls; the occupancy formulas "
                r"need distinguishable ones.",
                r"\textbf{Birthdays.} Real birthdays cluster, which raises the chance, so the formula is a lower "
                r"bound.",
                r"\textbf{Overlap.} Add cases only when they are disjoint; otherwise use inclusion–exclusion.",
                r"\textbf{Stirling.} The ratio tends to 1, but the absolute error grows without bound.",
            ],
            size=th.SIZE_SMALL, width=12.4, marker_color=th.BAD, buff=0.32,
        )
        self.place(items, "top-left")
        with self.narrate(
            "Five assumptions are worth checking. "
            "First, equally likely outcomes. An unordered sample with replacement breaks them, so count ordered outcomes. "
            "Second, whether objects are distinguishable. Stars and bars needs identical balls, "
            "and the occupancy formulas need distinguishable ones. "
            "Third, uniform birthdays. Real birthdays cluster, which raises the collision chance, "
            "so the formula gives a lower bound. "
            "Fourth, overlapping cases. Add counts only for disjoint cases, otherwise use inclusion and exclusion. "
            "Fifth, Stirling's formula gives a ratio, not a difference. "
            "Its absolute error grows, so use it where the answer is a ratio of factorials."
        ) as t:
            for frag, row in zip(["First, equally", "Second, whether", "Third, uniform", "Fourth, overlapping",
                                  "Fifth, Stirling"], items):
                t.wait_until(frag)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.6)

    def worked_example(self):
        self.slide("worked-example", "A gift exchange: who draws their own name?",
                   book_section="s-a-worked-example")
        c = self.colors
        n = 8
        masses = [comb(n, m) * derangements(n - m) / factorial(n) for m in range(5)]
        ax = kit.axes([0, 5, 1], [0, 0.4, 0.1], width=5.2, height=2.8, x_numbers=[0, 1, 2, 3, 4],
                      x_label=r"\text{fixed points}", show_y_axis=False)
        bars = VGroup()
        for m, p in enumerate(masses):
            r = Rectangle(width=0.7, height=2.8 * p / 0.4, fill_color=self.color if m < 2 else th.INK_4,
                          fill_opacity=0.4, stroke_color=self.color if m < 2 else th.INK_4, stroke_width=2.5)
            r.move_to(ax.c2p(m + 0.5 + 0.0, 0), aligned_edge=DOWN)
            r.move_to(ax.c2p(m, 0), aligned_edge=DOWN)
            bars.add(r)
        tags = VGroup(
            kit.math_label("0.368", size=th.SIZE_LABEL, color=self.color).next_to(bars[0], UP, buff=0.1),
            kit.math_label("0.368", size=th.SIZE_LABEL, color=self.color).next_to(bars[1], UP, buff=0.1),
        )
        plot = VGroup(ax, bars, tags)
        d = kit.Derivation(
            [
                r"8! &= 40320 \text{ equally likely orders}",
                r"\text{No one: } D_8 &= 14833, \quad \frac{14833}{40320} \approx 0.368",
                r"\text{Exactly one: } 8 \times D_7 &= 8 \times 1854 = 14832, \quad \approx 0.368",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        sim = kit.prose(r"Simulated, 100,000 draws: $0.369$ and $0.366$. Both are close to $1/e$.",
                        size=th.SIZE_SMALL, color=th.INK_3, width=6.4)
        left = VGroup(d, sim).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(left, plot).arrange(RIGHT, buff=0.7)
        self.place(row)
        with self.narrate(
            "Eight colleagues draw names from a hat for a gift exchange. "
            "What is the chance that nobody draws their own name, and the chance that exactly one person does? "
            "All 8 factorial, or 40,320, orders are equally likely. "
            "No fixed point happens in D 8, which is 14,833 orders. "
            "Exactly one needs a choice of person, 8 ways, and a derangement of the other 7, which is 1,854 ways. "
            "That gives 14,832 orders. "
            "Both probabilities are about 0.368, essentially 1 over e. "
            "A simulation of 100,000 draws agrees. "
            "The organiser can expect a redraw a little under two times in three, whatever the size of the office."
        ) as t:
            self.play(Create(ax), run_time=0.8)
            t.wait_until("All 8 factorial")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("No fixed point")
            self.play(d.show(1), FadeIn(bars[0], shift=UP * 0.1), FadeIn(tags[0]), run_time=1.2)
            t.wait_until("Exactly one needs")
            self.play(d.show(2), FadeIn(bars[1], shift=UP * 0.1), FadeIn(tags[1]), run_time=1.4)
            t.wait_until("Both probabilities")
            self.play(FadeIn(bars[2:]), run_time=0.8)
            t.wait_until("A simulation")
            self.play(FadeIn(sim), run_time=0.8)
