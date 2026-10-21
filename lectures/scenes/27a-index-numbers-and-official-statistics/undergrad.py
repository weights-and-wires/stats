"""Chapter 27a, undergraduate tier: index number tests, chains, mortality, life tables.

Teaches from content/chapters/27a-index-numbers-and-official-statistics/undergrad.md.
Numbers (checked with numpy), using the school tier's basket
(sum p0q0 = 3850, p1q0 = 4925, p0q1 = 3720, p1q1 = 4720):
  L01 = 1.2792, P01 = 1.2688, L01 L10 = L01/P01 = 1.008;
  F01 = 1.2740, Q^F01 = sqrt((3720/3850)(4720/4925)) = 0.9623,
  F Q^F = 1.2260 = 4720/3850 = V01;
  chain of links 110, 120, 105, 95: 100, 110, 132, 138.6, 131.67;
  shifted to the third year (divide by 132): 75.76, 83.33, 100, 105, 99.75;
  splice at 160: 100, 104, 109.2 -> 160, 166.4, 174.72;
  family budget method: weights 800, 1500, 800, 750, relatives 1.25, 1.20,
  1.25, 1.50, 4925/3850 = 1.2792;
  districts A and B: CDR 1240/100000 x 1000 = 12.4 and 680/100000 x 1000 = 6.8;
  age-specific rates A 3, 3, 50 and B 4, 4, 60 per 1,000; share aged 60+ is
  20% in A and 5% in B;
  standard population 70,000, 105,000, 25,000 (total 200,000): expected
  deaths 1775 (A) and 2200 (B), rates 8.875 and 11.0, a ratio of 1.239;
  indirect for B: E = 140 + 192.5 + 250 = 582.5, SMR = 680/582.5 = 1.167,
  rate 1.167 x 9.0 = 10.5;
  rat life table: l = 1000, 900, 820, 700, 500, 200, 0; L = 950, 860, 760,
  600, 350, 100; T0 = 3620, e0 = 3.62; T3 = 1050, e3 = 1050/700 = 1.5;
  fertility: rates 20, 120, 150, 100, 50, 15, 5 per 1,000 women, sum 460,
  TFR = 5 x 0.46 = 2.3; GRR = 2.3 x 100/205 = 1.12.
"""

from manim import *

import kit
from kit import theme as th
from kit.narration import split_sentences, spoken

EXTRA_SAY = [
    ("Laspeyres", "Lass-pairs"),
    ("Paasche", "Pah-shuh"),
    ("CPI", "C P I"),
    ("WPI", "W P I"),
    ("NRR", "N R R"),
]


def voiced(text):
    """Spoken form: the kit's rules plus pronunciations for this chapter's names."""
    out = []
    for sentence in split_sentences(text):
        for a, b in EXTRA_SAY:
            sentence = sentence.replace(a, b)
        v = spoken(sentence)
        out.append(v[:1].upper() + v[1:])
    return " ".join(out)


P0, Q0 = [40, 50, 800, 30], [20, 30, 1, 25]
P1, Q1 = [50, 60, 1000, 45], [18, 32, 1, 20]


def txt(s, size=th.SIZE_SMALL, color=th.INK_2, bold=False):
    """A Pango label, for text with no maths."""
    return kit.label(s, size=size, color=color, weight=SEMIBOLD if bold else NORMAL)


def mt(tex, size=th.SIZE_LABEL, color=th.INK_2):
    return kit.math_label(tex, size=size, color=color)


def bar_chart(values, width, height, color, vmax, names=None, labels=None, label_size=th.SIZE_LABEL - 2):
    """A row of vertical bars from a common baseline. Returns (group, bars, tags)."""
    n = len(values)
    gap = 0.25
    w = (width - gap * (n - 1)) / n
    bars, tags = VGroup(), VGroup()
    for i, v in enumerate(values):
        h = max(height * v / vmax, 0.02)
        r = Rectangle(width=w, height=h, fill_color=color, fill_opacity=0.4, stroke_color=color, stroke_width=2)
        r.move_to([i * (w + gap) + w / 2, h / 2, 0])
        bars.add(r)
        if labels is not None:
            tags.add(mt(labels[i], size=label_size, color=color).next_to(r, UP, buff=0.1))
        if names is not None:
            tags.add(txt(names[i], size=label_size, color=th.INK_3).next_to([i * (w + gap) + w / 2, 0, 0], DOWN, buff=0.15))
    base = Line([-0.1, 0, 0], [width + 0.1, 0, 0], color=th.INK_3, stroke_width=th.STROKE_AXIS)
    return VGroup(base, bars, tags), bars, tags


class Lecture(kit.Lecture):
    def narrate(self, text, say=None, **kwargs):
        if say is None and any(a in text for a, _ in EXTRA_SAY):
            say = voiced(text)
        return super().narrate(text, say=say, **kwargs)

    def construct(self):
        # The chapter question holds a bare percent sign, which LaTeX reads as a comment.
        self.chapter = {**self.chapter, "question": self.chapter["question"].replace("%", r"\%")}
        self.title_slide(
            narration=(
                "Index numbers and official statistics. "
                "Prices rose 6 percent this year. Whose shopping basket, compared with which year?"
            )
        )
        self.time_reversal()
        self.factor_reversal()
        self.circular()
        self.chains()
        self.shift_and_splice()
        self.cost_of_living()
        self.crude_rates()
        self.direct()
        self.indirect()
        self.life_table()
        self.fertility()
        self.official_system()
        self.assumptions()
        self.closing_slide(
            [
                r"Fisher passes time and factor reversal but fails the circular test.",
                r"An age-standardised rate is an index with ages in place of goods.",
                r"A life table turns death rates into $e^0_x = T_x / l_x$.",
                r"Every official summary is a weighted average; know the weights.",
            ],
            narration=(
                "Here is what to keep. No formula in this chapter passes all three tests, and Fisher passes two. "
                "An age-standardised death rate is an index with ages in place of goods. "
                "A life table gives the expectation of life, T over l. "
                "Every official summary is a weighted average, so know the weights before you trust the number. "
                "The next chapter turns to the rare, extreme values that a typical movement hides."
            ),
            stepping_up=(
                r"Graduate demography makes the life table stochastic; the survival analysis chapter builds that link."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def time_reversal(self):
        self.slide("time-reversal", "Time reversal: forward and backward agree", book_section="s-tests-an-index-should-pass")
        rule = kit.formula(r"P_{01}\,P_{10} = 1", size=th.SIZE_MATH)
        lasp = kit.Derivation(
            [
                r"L_{10} &= \frac{\sum p_0 q_1}{\sum p_1 q_1} = \frac{1}{P_{01}}",
                r"L_{01} L_{10} &= \frac{L_{01}}{P_{01}}",
                r"&= 1.2792 / 1.2688 \approx 1.008",
            ],
            size=th.SIZE_MATH_SMALL - 4,
        )
        fish = kit.Derivation(
            [
                r"F_{01} F_{10} &= \sqrt{L_{01} P_{01} \cdot \frac{1}{P_{01}} \cdot \frac{1}{L_{01}}}",
                r"&= 1",
            ],
            size=th.SIZE_MATH_SMALL - 4,
        )
        lt = txt("Laspeyres fails", size=th.SIZE_LABEL, color=th.BAD, bold=True)
        ft = txt("Fisher passes, for any data", size=th.SIZE_LABEL, color=th.GOOD, bold=True)
        left = VGroup(lt, lasp).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        right = VGroup(ft, fish).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        cols = VGroup(left, right).arrange(RIGHT, buff=0.9, aligned_edge=UP)
        me = kit.prose(r"Marshall–Edgeworth also passes: swapping the periods leaves $q_0 + q_1$ unchanged.",
                       size=th.SIZE_LABEL + 2, color=th.INK_3, width=11.0)
        col = VGroup(rule, cols, me).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.narrate(
            "Irving Fisher judged formulas by consistency tests. "
            "Time reversal asks that forward and backward comparisons multiply to 1. "
            "For Laspeyres, the product is L over P, which is 1 only when the two agree. With our basket it is 1.008. "
            "For Fisher, everything cancels, and the product is exactly 1. "
            "Marshall–Edgeworth passes too, because swapping the periods leaves q zero plus q one unchanged."
        ) as t:
            self.play(Write(rule), run_time=1.2)
            t.wait_until("For Laspeyres")
            self.play(FadeIn(lt), lasp.show(0), run_time=1.2)
            self.play(lasp.show(1), run_time=1.0)
            t.wait_until("With our basket")
            self.play(lasp.show(2), run_time=1.0)
            t.wait_until("For Fisher")
            self.play(FadeIn(ft), fish.show(0), run_time=1.4)
            self.play(fish.show(1), run_time=1.0)
            t.wait_until("Marshall")
            self.play(FadeIn(me), run_time=1.0)

    def factor_reversal(self):
        self.slide("factor-reversal", "Factor reversal: price times quantity is value", book_section="s-tests-an-index-should-pass")
        rule = kit.formula(r"P_{01}\,Q_{01} = V_{01} = \frac{\sum p_1 q_1}{\sum p_0 q_0}", size=th.SIZE_MATH)
        d = kit.Derivation(
            [
                r"P^F Q^F &= \sqrt{\frac{p_1 q_0}{p_0 q_0} \cdot \frac{p_1 q_1}{p_0 q_1}"
                r" \cdot \frac{p_0 q_1}{p_0 q_0} \cdot \frac{p_1 q_1}{p_1 q_0}}",
                r"&= \sqrt{V_{01}^2} = V_{01}",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        sumnote = txt("each product is summed over the items", size=th.SIZE_LABEL, color=th.INK_3)
        num = kit.formula(r"1.2740 \times 0.9623 = 1.2260 = \frac{4720}{3850}", size=th.SIZE_MATH_SMALL)
        fail = kit.callout("warning", r"Laspeyres, Paasche, and Marshall–Edgeworth fail this test.",
                           self.tier, width=8.8, size=th.SIZE_SMALL)
        col = VGroup(rule, d, sumnote, num, fail).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "Factor reversal asks that the price index times the quantity index equals the value ratio. "
            "Multiply the four fractions under Fisher's square roots. "
            "Most factors cancel, leaving the square root of V squared, which is V. "
            "For our basket, 1.2740 times 0.9623 is 1.2260, exactly 4,720 over 3,850. "
            "Laspeyres, Paasche, and Marshall–Edgeworth all fail."
        ) as t:
            self.play(Write(rule), run_time=1.5)
            t.wait_until("Multiply the four")
            self.play(d.show(0), FadeIn(sumnote), run_time=2.0)
            t.wait_until("Most factors")
            self.play(d.show(1), run_time=1.2)
            t.wait_until("For our basket")
            self.play(Write(num), run_time=1.5)
            t.wait_until("Laspeyres, Paasche, and")
            self.play(FadeIn(fail), run_time=1.0)

    def circular(self):
        self.slide("circular-test", "Circular test: the chain agrees with the direct", book_section="s-tests-an-index-should-pass")
        pos = {0: LEFT * 3.2, 1: ORIGIN + UP * 1.0, 2: RIGHT * 3.2}
        nodes = {k: VGroup(Circle(radius=0.42, color=th.INK_3, stroke_width=3, fill_color=th.CANVAS, fill_opacity=1),
                           txt(str(k), size=th.SIZE_BODY, color=th.INK, bold=True)) for k in pos}
        for k, n in nodes.items():
            n.move_to(pos[k])
        a01 = Arrow(nodes[0].get_center(), nodes[1].get_center(), buff=0.55, color=self.colors[1], stroke_width=5)
        a12 = Arrow(nodes[1].get_center(), nodes[2].get_center(), buff=0.55, color=self.colors[1], stroke_width=5)
        a02 = Arrow(nodes[0].get_center() + DOWN * 0.05, nodes[2].get_center() + DOWN * 0.05, buff=0.55, color=self.color, stroke_width=5)
        l1 = mt(r"P_{01}", color=self.colors[1]).next_to(a01, UP, buff=0.1).shift(LEFT * 0.2)
        l2 = mt(r"P_{12}", color=self.colors[1]).next_to(a12, UP, buff=0.1).shift(RIGHT * 0.2)
        l3 = mt(r"P_{02}", color=self.color).next_to(a02, DOWN, buff=0.1)
        diagram = VGroup(*nodes.values(), a01, a12, a02, l1, l2, l3)
        rule = kit.formula(r"P_{01}\,P_{12} = P_{02}", size=th.SIZE_MATH)
        facts = kit.bullets(
            [
                r"\textbf{Fisher fails} the circular test.",
                r"A \textbf{fixed-weight} index $\sum p_1 q / \sum p_0 q$ passes, and so does the geometric mean of relatives.",
                r"No formula in this chapter passes all three tests.",
            ],
            size=th.SIZE_SMALL, width=7.0,
        )
        row = VGroup(VGroup(rule, diagram).arrange(DOWN, buff=0.4), facts).arrange(RIGHT, buff=0.7)
        self.place(row)
        with self.narrate(
            "The third test is circular. Going from period 0 to 1, then 1 to 2, "
            "should agree with going from 0 to 2 directly. "
            "Fisher fails it. "
            "A fixed-weight index, with the same quantities in every period, passes, "
            "and so does the geometric mean of price relatives. "
            "None of the formulas in this chapter passes all three tests."
        ) as t:
            self.play(Write(rule), FadeIn(VGroup(*nodes.values())), run_time=1.0)
            self.play(GrowArrow(a01), FadeIn(l1), GrowArrow(a12), FadeIn(l2), run_time=1.4)
            self.play(GrowArrow(a02), FadeIn(l3), run_time=1.0)
            t.wait_until("Fisher fails")
            self.play(FadeIn(facts[0], shift=RIGHT * 0.15), run_time=0.8)
            t.wait_until("A fixed-weight")
            self.play(FadeIn(facts[1], shift=RIGHT * 0.15), run_time=0.9)
            t.wait_until("None of the formulas")
            self.play(FadeIn(facts[2], shift=RIGHT * 0.15), run_time=0.9)

    def chains(self):
        self.slide("chain-index", "A chain index multiplies the links", book_section="s-chain-indices-base-shifting-and-splicing")
        links = [1.10, 1.20, 1.05, 0.95]
        chain = [100.0]
        for r in links:
            chain.append(chain[-1] * r)
        labels = ["100", "110", "132", "138.6", "131.67"]
        grp, bars, tags = bar_chart(chain, 8.2, 3.0, self.color, 150, names=[f"$t={i}$".replace("$", "") for i in range(5)],
                                    labels=labels)
        step_w = 8.2 / 5
        link_tags = VGroup(*[mt(rf"\times {r:.2f}", size=th.SIZE_LABEL - 2, color=th.INK_3).move_to(
            [(i + 1) * (8.2 + 0.25 * 4) / 5 - 0.1, 3.0 + 0.55, 0]) for i, r in enumerate(links)])
        rule = kit.formula(r"C_t = C_{t-1} \cdot P_{t-1,t}, \quad C_0 = 100", size=th.SIZE_MATH_SMALL)
        note = kit.prose(r"A chain updates its weights every year. It matches the direct comparison only for a formula "
                         r"that passes the circular test.", size=th.SIZE_SMALL, color=th.INK_3, width=4.6)
        left = VGroup(grp, link_tags)
        right = VGroup(rule, note).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        right.scale_to_fit_width(min(right.width, 4.8))
        row = VGroup(left, right).arrange(RIGHT, buff=0.7)
        self.place(row)
        link_tags.set_opacity(0)
        # Re-anchor the link labels above their bars now that the group has been placed.
        for i, lt in enumerate(link_tags):
            lt.move_to(bars[i + 1].get_top() + UP * 0.62 + LEFT * 0.0)
        with self.narrate(
            "A link relative compares each period with the one before. "
            "A chain index multiplies them. C t is C t minus 1 times the link, starting from 100. "
            "Links of 110, 120, 105, and 95 give a chain of 100, 110, 132, 138.6, and 131.67. "
            "A chain updates its weights every year. "
            "It matches the direct comparison only for a formula that passes the circular test."
        ) as t:
            self.play(Create(grp[0]), FadeIn(tags), run_time=0.8)
            t.wait_until("A chain index")
            self.play(Write(rule), run_time=1.5)
            t.wait_until("Links of 110")
            self.play(FadeIn(bars[0], shift=UP * 0.1), run_time=0.4)
            for i in range(1, 5):
                self.play(FadeIn(bars[i], shift=UP * 0.1), link_tags[i - 1].animate.set_opacity(1), run_time=0.7)
            t.wait_until("A chain updates")
            self.play(FadeIn(note), run_time=1.0)

    def shift_and_splice(self):
        self.slide("shift-and-splice", "Shifting the base and splicing a series", book_section="s-chain-indices-base-shifting-and-splicing")

        def row(title, vals, color, bold=False):
            cells = VGroup(*[txt(v, size=th.SIZE_BODY, color=color, bold=bold) for v in vals]).arrange(RIGHT, buff=0.55)
            return cells

        chain = row("", ["100", "110", "132", "138.6", "131.67"], self.colors[1])
        shifted = row("", ["75.76", "83.33", "100", "105", "99.75"], self.color)
        old = row("", ["160", "166.4", "174.72"], self.color)
        new_ = row("", ["100", "104", "109.2"], self.colors[1])
        arrow = Arrow(UP * 0.4, DOWN * 0.4, color=th.INK_3, buff=0, stroke_width=4)
        r1 = mt(r"\div\, 132 \times 100", color=th.INK_3).next_to(arrow, RIGHT, buff=0.2)
        a2 = Arrow(UP * 0.4, DOWN * 0.4, color=th.INK_3, buff=0, stroke_width=4)
        r2 = mt(r"\times\, 1.6 \ (160/100)", color=th.INK_3).next_to(a2, RIGHT, buff=0.2)
        t1 = txt("Base shifting to the third year", size=th.SIZE_LABEL, color=th.INK_3, bold=True)
        t2 = txt("Splicing at a base of 160 in the overlap year", size=th.SIZE_LABEL, color=th.INK_3, bold=True)
        top = VGroup(t1, chain, VGroup(arrow, r1), shifted).arrange(DOWN, buff=0.28)
        bottom = VGroup(t2, new_, VGroup(a2, r2), old).arrange(DOWN, buff=0.28)
        note = kit.prose(r"For Laspeyres, shifting rescales the series but keeps the old weights.",
                         size=th.SIZE_LABEL + 2, color=th.INK_3, width=10)
        both = VGroup(top, bottom).arrange(RIGHT, buff=1.0, aligned_edge=UP)
        col = VGroup(both, note).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.narrate(
            "Base shifting divides every value by the new base year's value, and multiplies by 100. "
            "Our chain, shifted to its third year, reads 75.76, 83.33, 100, 105, and 99.75. "
            "For Laspeyres, that rescales the series but keeps the old weights. "
            "Splicing joins an old series to a revised one that starts at 100 in the overlap year. "
            "If the old series stands at 160 there, 100, 104, and 109.2 become 160, 166.4, and 174.72."
        ) as t:
            self.play(FadeIn(t1), FadeIn(chain), run_time=0.9)
            self.play(GrowArrow(arrow), FadeIn(r1), run_time=0.7)
            self.play(FadeIn(shifted, shift=DOWN * 0.1), run_time=0.9)
            t.wait_until("For Laspeyres")
            self.play(FadeIn(note), run_time=0.9)
            t.wait_until("Splicing joins")
            self.play(FadeIn(t2), FadeIn(new_), run_time=1.0)
            t.wait_until("If the old series")
            self.play(GrowArrow(a2), FadeIn(r2), run_time=0.8)
            self.play(FadeIn(old, shift=DOWN * 0.1), run_time=1.0)

    def cost_of_living(self):
        self.slide("cost-of-living", "Two methods, one formula", book_section="s-the-cost-of-living-index")
        d = kit.Derivation(
            [
                r"\frac{\sum w R}{\sum w} &= \frac{\sum p_0 q_0 \cdot p_1/p_0}{\sum p_0 q_0}",
                r"&= \frac{\sum p_1 q_0}{\sum p_0 q_0}",
                r"&= \frac{4925}{3850} \approx 1.2792",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        names = ["Rice", "Milk", "Gas", "Vegetables"]
        w = [P0[i] * Q0[i] for i in range(4)]
        rel = [P1[i] / P0[i] for i in range(4)]
        header = [txt("", size=th.SIZE_LABEL)] + [txt(n, size=th.SIZE_LABEL, color=th.INK_3, bold=True) for n in names]
        tab = kit.table(
            [[mt(r"w = p_0 q_0", color=th.INK_3)] + [txt(f"{x:,}", size=th.SIZE_LABEL) for x in w],
             [mt(r"R = p_1 / p_0", color=th.INK_3)] + [txt(f"{x:.2f}", size=th.SIZE_LABEL) for x in rel]],
            header=header, align=["l", "r", "r", "r", "r"], col_gap=0.5, row_gap=0.28)
        warn = kit.callout(
            "warning",
            r"Under standard consumer theory, Laspeyres ignores substitution, so it overstates the cost of keeping base-period living standards. "
            r"It also misses quality change and goods that did not exist in the base year.",
            self.tier, width=11.0, size=th.SIZE_SMALL - 2, title="The fixed basket",
        )
        top = VGroup(d, tab).arrange(RIGHT, buff=0.8)
        col = VGroup(top, warn).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "A cost of living index asks how much more a group must spend to buy what it bought in the base year. "
            "The family budget method averages price relatives, weighted by base-year spending. "
            "Write out the weights, and p zero cancels, leaving the Laspeyres index that the aggregate expenditure method computes directly. "
            "With our basket, both give 4,925 over 3,850, or 1.2792. "
            "The fixed basket is the limitation. Under standard consumer theory, Laspeyres ignores substitution, so it overstates the cost of keeping base-period living standards."
        ) as t:
            self.play(FadeIn(tab), run_time=1.0)
            t.wait_until("Write out")
            self.play(d.show(0), run_time=1.2)
            self.play(d.show(1), run_time=1.2)
            t.wait_until("With our basket")
            self.play(d.show(2), run_time=1.2)
            t.wait_until("The fixed basket")
            self.play(FadeIn(warn), run_time=1.0)

    def crude_rates(self):
        self.slide("crude-rates", "The crude rate hides the ages", book_section="s-death-rates-and-standardisation")
        va = [3, 3, 50]
        vb = [4, 4, 60]
        ages = ["0–14", "15–59", "60+"]
        ga, bars_a, tag_a = bar_chart(va, 3.1, 2.8, self.colors[1], 60, labels=[str(v) for v in va])
        gb, bars_b, tag_b = bar_chart(vb, 3.1, 2.8, self.color, 60, labels=[str(v) for v in vb])
        ga_t = txt("District A", size=th.SIZE_LABEL, color=self.colors[1], bold=True)
        gb_t = txt("District B", size=th.SIZE_LABEL, color=self.color, bold=True)
        age_names = VGroup(*[txt(a, size=th.SIZE_LABEL - 2, color=th.INK_3) for a in ages])
        for g, nm in ((ga, ga_t), (gb, gb_t)):
            nm.next_to(g, DOWN, buff=0.55)
        for g, bs in ((ga, bars_a), (gb, bars_b)):
            for i, r in enumerate(bs):
                txt(ages[i], size=th.SIZE_LABEL - 4, color=th.INK_3).next_to(r, DOWN, buff=0.12)
        # Age labels are added as part of each chart so that they move with it.
        for g, bs in ((ga, bars_a), (gb, bars_b)):
            g.add(*[txt(ages[i], size=th.SIZE_LABEL - 4, color=th.INK_3).next_to(r, DOWN, buff=0.12) for i, r in enumerate(bs)])
        ca = VGroup(ga, ga_t)
        cb = VGroup(gb, gb_t)
        charts = VGroup(ca, cb).arrange(RIGHT, buff=0.9, aligned_edge=DOWN)
        crude = VGroup(
            kit.formula(r"\text{CDR} = \frac{D}{P} \times 1000", size=th.SIZE_MATH_SMALL),
            kit.prose(r"A: $1240/100{,}000 \times 1000 = 12.4$", size=th.SIZE_SMALL, color=self.colors[1], width=None),
            kit.prose(r"B: $680/100{,}000 \times 1000 = 6.8$", size=th.SIZE_SMALL, color=self.color, width=None),
            kit.prose(r"Aged 60+: 20\% of A, 5\% of B.", size=th.SIZE_SMALL, color=th.INK_3, width=None),
            kit.prose(r"$D$ deaths in the year, $P$ mid-year population", size=th.SIZE_LABEL + 2, color=th.INK_3, width=None),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        cap = txt("Age-specific rates per 1,000", size=th.SIZE_LABEL, color=th.INK_3)
        left = VGroup(cap, charts).arrange(DOWN, buff=0.35)
        row = VGroup(left, crude).arrange(RIGHT, buff=0.7)
        self.place(row)
        with self.narrate(
            "The crude death rate is deaths over mid-year population, times 1,000. "
            "District A has 12.4. District B has 6.8. B looks healthier. "
            "But B is worse at every age: 4, 4, and 60 against 3, 3, and 50. "
            "A's crude rate is high because A is old: one fifth of A is aged 60 and over, against one in 20 of B."
        ) as t:
            self.play(FadeIn(crude[0]), FadeIn(crude[4]), run_time=0.8)
            t.wait_until("District A has")
            self.play(FadeIn(crude[1]), run_time=0.8)
            self.play(FadeIn(crude[2]), run_time=0.8)
            t.wait_until("But B is worse")
            self.play(FadeIn(cap), FadeIn(ca), FadeIn(cb), run_time=1.5)
            t.wait_until("A's crude rate")
            self.play(FadeIn(crude[3]), run_time=1.0)

    def direct(self):
        self.slide("direct-standardisation", "Direct standardisation: one standard population", book_section="s-death-rates-and-standardisation")
        f = kit.formula(r"\text{STDR} = \frac{\sum_x m_x P^s_x}{\sum_x P^s_x}", size=th.SIZE_MATH_SMALL)
        std = [70000, 105000, 25000]
        ma, mb = [3, 3, 50], [4, 4, 60]
        ea = [m * s // 1000 for m, s in zip(ma, std)]
        eb = [m * s // 1000 for m, s in zip(mb, std)]
        header = [txt(h, size=th.SIZE_LABEL, color=th.INK_3, bold=True) for h in ("Age", "Standard pop.", "A: expected", "B: expected")]
        rows = [[txt(a, size=th.SIZE_LABEL), txt(f"{s:,}", size=th.SIZE_LABEL), txt(f"{x:,}", size=th.SIZE_LABEL, color=self.colors[1]),
                 txt(f"{y:,}", size=th.SIZE_LABEL, color=self.color)]
                for a, s, x, y in zip(["0–14", "15–59", "60+"], std, ea, eb)]
        rows.append([txt("Total", size=th.SIZE_LABEL, bold=True), txt("200,000", size=th.SIZE_LABEL, bold=True),
                     txt("1,775", size=th.SIZE_LABEL, color=self.colors[1], bold=True),
                     txt("2,200", size=th.SIZE_LABEL, color=self.color, bold=True)])
        tab = kit.table(rows, header=header, align=["l", "r", "r", "r"], col_gap=0.6, row_gap=0.28)
        ra = kit.formula(r"\text{A: } 1775/200 = 8.875", size=th.SIZE_MATH_SMALL, color=self.colors[1])
        rb = kit.formula(r"\text{B: } 2200/200 = 11.0", size=th.SIZE_MATH_SMALL, color=self.color)
        res = VGroup(ra, rb).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        verdict = kit.prose(r"Standardised, B's mortality is about 24\% above A's.", size=th.SIZE_SMALL, color=th.INK_2, width=5.2)
        key = kit.prose(r"$m_x$: a district's own rate in age group $x$. $P^s_x$: the standard population.",
                        size=th.SIZE_LABEL + 2, color=th.INK_3, width=5.2)
        right = VGroup(res, verdict, key).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(tab, right).arrange(RIGHT, buff=0.7)
        col = VGroup(f, row).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.narrate(
            "Direct standardisation applies each population's own age-specific rates to one standard population. "
            "Here the standard is the two districts pooled: 70,000, 105,000, and 25,000 people. "
            "A's rates give 1,775 expected deaths. B's give 2,200. "
            "Per 1,000, A is 8.875, and B is 11.0. "
            "Standardised, B's mortality is about 24 percent above A's."
        ) as t:
            self.play(Write(f), run_time=1.2)
            t.wait_until("Here the standard")
            self.play(FadeIn(tab), FadeIn(key), run_time=1.6)
            t.wait_until("Per 1,000")
            self.play(Write(ra), run_time=1.0)
            self.play(Write(rb), run_time=1.0)
            t.wait_until("Standardised, B's")
            self.play(FadeIn(verdict), run_time=0.9)

    def indirect(self):
        self.slide("indirect-standardisation", "Indirect standardisation: expected deaths", book_section="s-death-rates-and-standardisation")
        f = kit.formula(r"\text{SMR} = \frac{D}{E}, \qquad E = \sum_x \frac{m^s_x P_x}{1000}", size=th.SIZE_MATH_SMALL)
        pb = [40000, 55000, 5000]
        ms = [3.5, 3.5, 50]
        header = [txt(h, size=th.SIZE_LABEL, color=th.INK_3, bold=True) for h in ("Age", "B population", "National rate", "Expected")]
        exp = [m * p / 1000 for m, p in zip(ms, pb)]
        rows = [[txt(a, size=th.SIZE_LABEL), txt(f"{p:,}", size=th.SIZE_LABEL), txt(str(m), size=th.SIZE_LABEL),
                 txt(f"{e:g}", size=th.SIZE_LABEL, color=self.color)]
                for a, p, m, e in zip(["0–14", "15–59", "60+"], pb, ms, exp)]
        rows.append([txt("Total", size=th.SIZE_LABEL, bold=True), txt("100,000", size=th.SIZE_LABEL, bold=True), txt("", size=th.SIZE_LABEL),
                     txt("582.5", size=th.SIZE_LABEL, color=self.color, bold=True)])
        tab = kit.table(rows, header=header, align=["l", "r", "r", "r"], col_gap=0.6, row_gap=0.28)
        smr = kit.formula(r"\text{SMR} = \frac{680}{582.5} \approx 1.167", size=th.SIZE_MATH_SMALL)
        rate = kit.formula(r"1.167 \times 9.0 \approx 10.5", size=th.SIZE_MATH_SMALL, color=self.color)
        cap = kit.prose(r"$D$ observed deaths, $E$ expected deaths, $m^s_x$ the national rate per 1,000. National CDR 9.0.", size=th.SIZE_LABEL + 2, color=th.INK_3, width=5.2)
        right = VGroup(smr, rate, cap).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(tab, right).arrange(RIGHT, buff=0.7)
        col = VGroup(f, row).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.narrate(
            "Suppose B's age-specific deaths were unknown. Then use indirect standardisation. "
            "Apply the national rates to B's own age structure: 140, 192.5, and 250 expected deaths, 582.5 in all. "
            "B had 680 deaths, so the standardised mortality ratio is about 1.167. "
            "Multiply by the national crude rate of 9.0, and the rate is about 10.5."
        ) as t:
            self.play(Write(f), run_time=1.2)
            t.wait_until("Apply the national")
            self.play(FadeIn(tab), FadeIn(cap), run_time=1.6)
            t.wait_until("B had 680")
            self.play(Write(smr), run_time=1.2)
            t.wait_until("Multiply by")
            self.play(Write(rate), run_time=1.2)

    def life_table(self):
        self.slide("life-table", "The life table follows a cohort", book_section="s-the-life-table")
        l = [1000, 900, 820, 700, 500, 200, 0]
        g, bars, tags = bar_chart(l, 6.0, 3.0, self.color, 1000, names=[str(i) for i in range(7)], labels=[f"{v}" for v in l])
        cap = txt("Survivors $l_x$ at age $x$ (years)".replace("$", "").replace("_x", "ₓ"), size=th.SIZE_LABEL, color=th.INK_3)
        cap.next_to(g, UP, buff=0.5)
        chart = VGroup(cap, g)
        sum_ = kit.formula(r"T_0 = 950 + 860 + 760 + 600 + 350 + 100 = 3620", size=th.SIZE_MATH_SMALL - 4)
        e0 = kit.formula(r"e^0_0 = \frac{T_0}{l_0} = \frac{3620}{1000} = 3.62 \text{ years}", size=th.SIZE_MATH_SMALL - 4, color=self.color)
        e3 = kit.formula(r"e^0_3 = \frac{T_3}{l_3} = \frac{1050}{700} = 1.5 \text{ years}", size=th.SIZE_MATH_SMALL - 4, color=self.colors[1])
        defs = kit.prose(r"$L_x \approx (l_x + l_{x+1})/2$ \quad $T_x = \sum_{y \ge x} L_y$", size=th.SIZE_SMALL - 2, color=th.INK_3, width=None)
        right = VGroup(defs, sum_, e0, e3).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(chart, right).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "A life table follows a hypothetical cohort of births through the current death probabilities. "
            "Take 1,000 laboratory rats. The survivors to each age are 1000, 900, 820, 700, 500, 200, and 0. "
            "Person-years lived in each year, L, average two neighbouring counts, which assumes deaths are spread evenly over the year. "
            "T zero adds them up to 3,620. "
            "Divide by the 1,000 rats born, and life expectancy at birth is 3.62 years. "
            "At age 3, T is 1,050 over 700 survivors, so a 3-year-old rat expects 1.5 more years."
        ) as t:
            self.play(Create(g[0]), FadeIn(cap), run_time=0.8)
            t.wait_until("Take 1,000")
            self.play(LaggedStart(*[FadeIn(b, shift=UP * 0.1) for b in bars], lag_ratio=0.2), FadeIn(tags), run_time=2.2)
            t.wait_until("Person-years")
            self.play(FadeIn(defs), run_time=0.9)
            t.wait_until("T zero adds")
            self.play(Write(sum_), run_time=1.8)
            t.wait_until("Divide by")
            self.play(Write(e0), run_time=1.2)
            t.wait_until("At age 3")
            self.play(Write(e3), run_time=1.2)

    def fertility(self):
        self.slide("fertility", "Fertility and replacement", book_section="s-fertility-and-reproduction")
        rates = [20, 120, 150, 100, 50, 15, 5]
        names = ["15–19", "20–24", "25–29", "30–34", "35–39", "40–44", "45–49"]
        g, bars, tags = bar_chart(rates, 7.0, 2.9, self.color, 150, names=names, labels=[str(r) for r in rates], label_size=th.SIZE_LABEL - 4)
        cap = txt("Births per 1,000 women, by age group", size=th.SIZE_LABEL, color=th.INK_3).next_to(g, UP, buff=0.5)
        chart = VGroup(cap, g)
        tfr = kit.formula(r"\text{TFR} = 5 \sum_x i_x = 5 \times 0.46 = 2.3", size=th.SIZE_MATH_SMALL - 2, color=self.color)
        grr = kit.formula(r"\text{GRR} = 5 \sum_x i^F_x \approx 2.3 \times \frac{100}{205} \approx 1.12", size=th.SIZE_MATH_SMALL - 2)
        nrr = kit.formula(r"\text{NRR} = \sum_x i^F_x \, \frac{{}_5L_x}{l_0}", size=th.SIZE_MATH_SMALL - 2)
        rep = kit.prose(r"An NRR of 1 is replacement.", size=th.SIZE_SMALL, color=th.INK_3, width=None)
        key = kit.prose(r"$i_x$: births per woman in group $x$. $i^F_x$: girl births only. ${}_5L_x$: life-table person-years.",
                        size=th.SIZE_LABEL, color=th.INK_3, width=6.4)
        right = VGroup(tfr, grr, nrr, rep, key).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        row = VGroup(chart, right).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "Fertility uses the same idea. These seven age-specific rates add to 0.46. "
            "Multiply by 5, the width of each group, and the total fertility rate is 2.3 children per woman. "
            "The gross reproduction rate counts daughters only. With 100 girls per 205 births, it is about 1.12. "
            "The net reproduction rate also discounts daughters who die before each age, using the life table. "
            "An NRR of 1 is replacement."
        ) as t:
            self.play(Create(g[0]), FadeIn(cap), run_time=0.8)
            self.play(LaggedStart(*[FadeIn(b, shift=UP * 0.1) for b in bars], lag_ratio=0.2), FadeIn(tags), run_time=2.0)
            t.wait_until("Multiply by 5")
            self.play(Write(tfr), FadeIn(key), run_time=1.5)
            t.wait_until("The gross reproduction")
            self.play(Write(grr), run_time=1.6)
            t.wait_until("The net reproduction")
            self.play(Write(nrr), run_time=1.3)
            t.wait_until("An NRR")
            self.play(FadeIn(rep), run_time=0.8)

    def official_system(self):
        self.slide("official-statistics", "Who publishes the numbers", book_section="s-india-s-official-statistical-system")

        def box(title, body, color, width=6.2):
            return kit.callout("note", body, self.tier, title=title, width=width, size=th.SIZE_SMALL - 2)

        nso = box("MoSPI: National Statistical Office", r"Formed in 2019 from the Central Statistics Office and the National Sample Survey Office. Under the Ministry of Statistics and Programme Implementation. Compiles the national accounts, the CPI, and industrial production. Runs the National Sample Survey.", self.color)
        oea = box("Office of the Economic Adviser", r"Part of the commerce ministry. Publishes the WPI.", self.color)
        rgi = box("Registrar General of India", r"Runs the census: last in 2011, next with a reference date of 1 March 2027. The Sample Registration System gives annual birth and death rates and life tables.", self.color)
        mospi = txt("Ministry of Statistics and Programme Implementation (MoSPI)", size=th.SIZE_LABEL, color=self.color, bold=True)
        right = VGroup(oea, rgi).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        grid = VGroup(nso, right).arrange(RIGHT, buff=0.45, aligned_edge=UP)
        col = VGroup(grid)
        self.place(col)
        with self.narrate(
            "In India, the Ministry of Statistics runs the National Statistical Office. "
            "It compiles the national accounts, the CPI, and industrial production, and runs the sample surveys. "
            "The WPI comes from the Office of the Economic Adviser. "
            "The census belongs to the Registrar General. It last ran in 2011, and the next has a reference date of 1 March 2027. "
            "Between censuses, the Sample Registration System supplies birth and death rates."
        ) as t:
            self.play(FadeIn(nso), run_time=1.0)
            t.wait_until("The WPI comes")
            self.play(FadeIn(oea), run_time=1.0)
            t.wait_until("The census belongs")
            self.play(FadeIn(rgi), run_time=1.2)

    def assumptions(self):
        self.slide("when-they-fail", "When the assumptions fail", book_section="s-assumptions-and-when-they-fail")
        items = kit.bullets(
            [
                r"\textbf{Representative basket.} An all-India CPI misstates a pensioner's costs.",
                r"\textbf{Fixed basket.} Stale weights drift from the cost of living.",
                r"\textbf{Circular test.} A chained series differs from the direct comparison.",
                r"\textbf{Complete counts.} Under-registration biases every rate down.",
                r"\textbf{Suitable standard.} If age-specific rates cross, two standards can rank the populations differently.",
                r"\textbf{Constant mortality.} While mortality falls, period life expectancy understates how long people born today will live.",
            ],
            size=th.SIZE_SMALL - 2, width=12.4, buff=0.3,
        )
        self.place(items, "top-left")
        with self.narrate(
            "Each tool rests on assumptions. "
            "The weights must describe the group the index reports on. "
            "A fixed basket drifts from the cost of living. "
            "Without the circular test, a chained series differs from the direct comparison. "
            "Under-registration biases every rate down. "
            "If age-specific rates cross, two standards can rank the districts differently. "
            "And period life expectancy assumes today's death rates hold for a lifetime, so it understates when mortality is falling."
        ) as t:
            t.wait_until(1)
            self.play(FadeIn(items[0], shift=RIGHT * 0.15), run_time=0.7)
            t.wait_until("A fixed basket")
            self.play(FadeIn(items[1], shift=RIGHT * 0.15), run_time=0.7)
            t.wait_until("Without the circular")
            self.play(FadeIn(items[2], shift=RIGHT * 0.15), run_time=0.7)
            t.wait_until("Under-registration")
            self.play(FadeIn(items[3], shift=RIGHT * 0.15), run_time=0.7)
            t.wait_until("If age-specific")
            self.play(FadeIn(items[4], shift=RIGHT * 0.15), run_time=0.7)
            t.wait_until("And period")
            self.play(FadeIn(items[5], shift=RIGHT * 0.15), run_time=0.7)
