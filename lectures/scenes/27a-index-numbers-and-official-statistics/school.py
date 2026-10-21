"""Chapter 27a, school tier: index numbers, the CPI, real wages, and trends.

Teaches from content/chapters/27a-index-numbers-and-official-statistics/school.md.
Numbers (checked with numpy):
  rice price relative 50/40 x 100 = 125;
  bill 3850 -> 4720 is +22.6% (about 23%);
  basket totals: sum p0q0 = 3850, p1q0 = 4925, p0q1 = 3720, p1q1 = 4720;
  Laspeyres 4925/3850 = 127.92; Paasche 4720/3720 = 126.88;
  Fisher sqrt(127.92 x 126.88) = 127.40; Marshall-Edgeworth 9645/7570 = 127.41;
  simple aggregative 1155/920 = 125.54; average of relatives (125, 120, 125,
  150) = 130.0; spending shares 800, 1500, 800, 750 of 3850 = 20.8, 39.0,
  20.8, 19.5 percent (21, 39, 21, 19 rounded);
  real wage 18000/127.92 x 100 = 14,071, which is 93.8% of 15,000 (about 6%
  less); the money wage rose 20%;
  base shift of 125 and 150 on the first year: 100 and 120;
  sales 30, 34, 33, 38, 41, 40, 45, 48: four-yearly means 33.75, 36.5;
  centred 35.125 (2019); then 37.25, 39.5, 42.25 (2020 to 2022);
  trend: sum y = 309, sum xy = 205, sum x^2 = 168, a = 38.625,
  b = 1.220 per half-year; 2025 (x = 9) forecast 49.6 lakh.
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


ITEMS = ["Rice (kg)", "Milk (litre)", "Cooking gas", "Vegetables (kg)"]
P0, Q0 = [40, 50, 800, 30], [20, 30, 1, 25]
P1, Q1 = [50, 60, 1000, 45], [18, 32, 1, 20]
YEARS = list(range(2017, 2025))
SALES = [30, 34, 33, 38, 41, 40, 45, 48]


def txt(s, size=th.SIZE_SMALL, color=th.INK_2, bold=False):
    """A Pango cell or note; handles the rupee sign, which XeLaTeX may lack."""
    return kit.label(s, size=size, color=color, weight=SEMIBOLD if bold else NORMAL)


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
        self.the_bill()
        self.price_relative()
        self.basket()
        self.laspeyres_paasche()
        self.fisher()
        self.cpi()
        self.real_wage()
        self.base_shift()
        self.moving_average()
        self.trend()
        self.closing_slide(
            [
                r"An index compares a current period with a base, set to 100.",
                r"Weights decide the answer; Fisher lies between $L$ and $P$.",
                r"Real value is money divided by the CPI, times 100.",
                r"Centre an even moving average; fit a trend with coded years.",
            ],
            narration=(
                "Here is what to keep. An index compares a current period with a base period set to 100. "
                "Weights decide the answer, and Fisher lies between Laspeyres and Paasche. "
                "Divide money by the CPI and multiply by 100 for its real value. "
                "Centre an even moving average, and code the years for a trend. "
                "An index reports a typical movement. The next chapter turns to the rare, extreme values that it hides."
            ),
            stepping_up="The undergraduate lecture names the tests that make an index ideal, and moves to death and birth rates.",
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def the_bill(self):
        self.slide("the-bill", "A bill that rose 23%", book_section="s-the-idea")
        a = VGroup(txt("2020", color=th.INK_3), txt("₹3,850", size=th.SIZE_DISPLAY * 0.7, color=self.colors[1], bold=True)).arrange(DOWN, buff=0.15)
        b = VGroup(txt("2024", color=th.INK_3), txt("₹4,720", size=th.SIZE_DISPLAY * 0.7, color=self.color, bold=True)).arrange(DOWN, buff=0.15)
        arrow = Arrow(LEFT * 1.2, RIGHT * 1.2, color=th.INK_3, buff=0, stroke_width=4)
        rise = txt("+23%", size=th.SIZE_BODY, color=th.INK_2, bold=True).next_to(arrow, UP, buff=0.12)
        top = VGroup(a, VGroup(arrow, rise), b).arrange(RIGHT, buff=0.8)
        shift = kit.prose(
            r"Your family bought \textbf{less rice, more milk, fewer vegetables}. "
            r"Part of the change is prices, and part is the shopping list.",
            size=th.SIZE_SMALL, color=th.INK_2, width=10.5,
        )
        prices = txt("Prices alone rose by about 27%", size=th.SIZE_BODY, color=self.color, bold=True)
        col = VGroup(top, shift, prices).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "Your family's grocery bill was 3,850 rupees a month in 2020, and 4,720 rupees in 2024. "
            "That is a rise of about 23 percent. "
            "But did prices rise by 23 percent? Not necessarily, because your family changed what it bought. "
            "An index number separates prices from the shopping list. Here, it says prices rose about 27 percent."
        ) as t:
            self.play(FadeIn(a, shift=UP * 0.1), run_time=0.7)
            t.wait_until("That is a rise")
            self.play(GrowArrow(arrow), FadeIn(rise), FadeIn(b, shift=LEFT * 0.1), run_time=1.0)
            t.wait_until("But did prices")
            self.play(FadeIn(shift), run_time=1.0)
            t.wait_until("An index number")
            self.play(FadeIn(prices, shift=UP * 0.1), run_time=0.8)

    def price_relative(self):
        self.slide("price-relative", "One price: the price relative", book_section="s-the-idea")
        base_h, cur_h = 40 / 40 * 2.4, 50 / 40 * 2.4
        floor_y = -1.9
        b1 = Rectangle(width=1.5, height=base_h, fill_color=self.colors[1], fill_opacity=0.4,
                       stroke_color=self.colors[1], stroke_width=2).move_to([-4.6, floor_y + base_h / 2, 0])
        b2 = Rectangle(width=1.5, height=cur_h, fill_color=self.color, fill_opacity=0.4,
                       stroke_color=self.color, stroke_width=2).move_to([-1.5, floor_y + cur_h / 2, 0])
        base_line = Line([-5.6, floor_y, 0], [-0.5, floor_y, 0], color=th.INK_3, stroke_width=th.STROKE_AXIS)
        t1 = txt("₹40", color=self.colors[1], bold=True).next_to(b1, UP, buff=0.12)
        t2 = txt("₹50", color=self.color, bold=True).next_to(b2, UP, buff=0.12)
        n1 = txt("2020 (base)", size=th.SIZE_LABEL, color=th.INK_3).next_to(b1, DOWN, buff=0.15)
        n2 = txt("2024 (current)", size=th.SIZE_LABEL, color=th.INK_3).next_to(b2, DOWN, buff=0.15)
        rice = txt("Rice, per kilogram", size=th.SIZE_LABEL, color=th.INK_3).next_to(base_line, DOWN, buff=0.7)
        chart = VGroup(base_line, b1, b2, t1, t2, n1, n2, rice)
        f = kit.formula(r"\text{price relative} = \frac{50}{40} \times 100 = 125")
        box = kit.callout(
            "definition",
            r"An \textbf{index number} compares a current period with a base period. The base is set to 100.",
            self.tier, width=6.4, size=th.SIZE_SMALL,
        )
        right = VGroup(box, f).arrange(DOWN, buff=0.5)
        f.scale_to_fit_width(min(f.width, 6.4))
        row = VGroup(chart, right).arrange(RIGHT, buff=0.8)
        self.place(row)
        with self.narrate(
            "An index number compares a current period with a base period, and the base is set to 100. "
            "The simplest is a price relative. Rice cost 40 rupees a kilogram in 2020, the base. "
            "In 2024 it cost 50. "
            "Divide 50 by 40 and multiply by 100: a price relative of 125."
        ) as t:
            self.play(FadeIn(box), run_time=1.0)
            t.wait_until("The simplest")
            self.play(Create(base_line), FadeIn(b1, shift=UP * 0.2), FadeIn(t1), FadeIn(n1), FadeIn(rice), run_time=1.0)
            t.wait_until("In 2024")
            self.play(FadeIn(b2, shift=UP * 0.2), FadeIn(t2), FadeIn(n2), run_time=1.0)
            t.wait_until("Divide 50")
            self.play(Write(f), run_time=1.5)

    def basket(self):
        self.slide("two-unweighted", "Two unweighted ways, two answers", book_section="s-the-idea")
        rows = [
            [ITEMS[i], f"₹{P0[i]:,}", str(Q0[i]), f"₹{P1[i]:,}", str(Q1[i])] for i in range(4)
        ]
        header = [txt(h, size=th.SIZE_LABEL, color=th.INK_3, bold=True) for h in ("Item", "p₀", "q₀", "p₁", "q₁")]
        tab = kit.table([[txt(c, size=th.SIZE_LABEL) for c in r] for r in rows], header=header,
                        align=["l", "r", "r", "r", "r"], col_gap=0.5, row_gap=0.3)
        tab_note = txt("Prices in rupees; base 2020, current 2024", size=th.SIZE_LABEL, color=th.INK_3)
        left = VGroup(tab, tab_note).arrange(DOWN, buff=0.35)
        f1 = kit.formula(r"\frac{\sum p_1}{\sum p_0} \times 100 = \frac{1155}{920} \times 100 \approx 125.5",
                         size=th.SIZE_MATH_SMALL)
        c1 = kit.prose(r"\textbf{Simple aggregative.} Gas, the largest price, swamps the rest.",
                       size=th.SIZE_LABEL, color=th.INK_3, width=5.8)
        f2 = kit.formula(r"\frac{125 + 120 + 125 + 150}{4} = 130.0", size=th.SIZE_MATH_SMALL)
        c2 = kit.prose(r"\textbf{Average of relatives.} Vegetables count as much as rent would.",
                       size=th.SIZE_LABEL, color=th.INK_3, width=5.8)
        right = VGroup(VGroup(c1, f1).arrange(DOWN, buff=0.2, aligned_edge=LEFT),
                       VGroup(c2, f2).arrange(DOWN, buff=0.2, aligned_edge=LEFT)).arrange(DOWN, buff=0.7, aligned_edge=LEFT)
        row = VGroup(left, right).arrange(RIGHT, buff=0.8)
        self.place(row)
        gas = kit.mark(VGroup(*tab.cells[3]))
        with self.narrate(
            "Here is the family's basket. "
            "One way divides the sum of current prices by the sum of base prices. "
            "That gives 125.5, but the gas cylinder, at 800 rupees, swamps everything else. "
            "Another way averages the four price relatives. That gives 130, and treats every item as equally important. "
            "Neither knows how much of each item the family buys, so official indices use weights."
        ) as t:
            self.play(FadeIn(tab), FadeIn(tab_note), run_time=1.2)
            t.wait_until("One way")
            self.play(FadeIn(c1), Write(f1), run_time=1.5)
            t.wait_until("That gives 125.5")
            self.play(FadeIn(gas), run_time=0.6)
            t.wait_until("Another way")
            self.play(FadeIn(c2), Write(f2), run_time=1.5)

    def laspeyres_paasche(self):
        self.slide("laspeyres-paasche", "Weights from 2020, weights from 2024", book_section="s-a-worked-example")
        names = ["Rice", "Milk", "Cooking gas", "Vegetables"]
        body = []
        for i in range(4):
            body.append([names[i], P0[i] * Q0[i], P1[i] * Q0[i], P0[i] * Q1[i], P1[i] * Q1[i]])
        tot = ["Total"] + [sum(r[c] for r in body) for c in range(1, 5)]
        data = [[txt(r[0], size=th.SIZE_LABEL)] + [txt(f"{v:,}", size=th.SIZE_LABEL) for v in r[1:]] for r in body]
        data.append([txt("Total", size=th.SIZE_LABEL, bold=True)] +
                    [txt(f"{v:,}", size=th.SIZE_LABEL, color=self.color, bold=True) for v in tot[1:]])
        header = [kit.math_label(s, size=th.SIZE_LABEL, color=th.INK_3) for s in
                  ("", r"p_0 q_0", r"p_1 q_0", r"p_0 q_1", r"p_1 q_1")]
        tab = kit.table(data, header=header, align=["l", "r", "r", "r", "r"], col_gap=0.5, row_gap=0.26)
        fl = kit.formula(r"L = \frac{4925}{3850} \times 100 \approx 127.92", size=th.SIZE_MATH_SMALL)
        fp = kit.formula(r"P = \frac{4720}{3720} \times 100 \approx 126.88", size=th.SIZE_MATH_SMALL)
        cl = txt("Laspeyres: 2020 quantities", size=th.SIZE_LABEL, color=self.colors[1], bold=True)
        cp = txt("Paasche: 2024 quantities", size=th.SIZE_LABEL, color=self.color, bold=True)
        right = VGroup(VGroup(cl, fl).arrange(DOWN, buff=0.15, aligned_edge=LEFT),
                       VGroup(cp, fp).arrange(DOWN, buff=0.15, aligned_edge=LEFT)).arrange(DOWN, buff=0.6, aligned_edge=LEFT)
        row = VGroup(tab, right).arrange(RIGHT, buff=0.7)
        self.place(row)
        with self.narrate(
            "Multiply each price by each quantity, and add up the columns. "
            "The Laspeyres index uses the 2020 quantities: 4,925 over 3,850, which is 127.92. "
            "The Paasche index uses the 2024 quantities: 4,720 over 3,720, which is 126.88. "
            "When people buy less of what got dearer, Laspeyres tends to overstate the rise and Paasche to understate it."
        ) as t:
            self.play(FadeIn(tab), run_time=1.4)
            t.wait_until("The Laspeyres")
            self.play(FadeIn(cl), Write(fl), run_time=1.5)
            t.wait_until("The Paasche")
            self.play(FadeIn(cp), Write(fp), run_time=1.5)

    def fisher(self):
        self.slide("fisher-and-me", "Fisher sits between them", book_section="s-the-idea")
        lo, hi = 126.5, 128.5
        line = NumberLine(x_range=[lo, hi, 0.5], length=10.5, color=th.INK_3, stroke_width=th.STROKE_AXIS,
                          include_numbers=False, include_ticks=True, tick_size=0.07)
        ticks = VGroup(*[kit.math_label(f"{v:.1f}", size=th.SIZE_LABEL - 2, color=th.INK_3).next_to(line.n2p(v), DOWN, buff=0.18)
                         for v in (126.5, 127.0, 127.5, 128.0, 128.5)])
        dp = Dot(line.n2p(126.88), radius=0.12, color=self.color)
        dl = Dot(line.n2p(127.92), radius=0.12, color=self.colors[1])
        df = Dot(line.n2p(127.40), radius=0.12, color=th.PURPLE)
        lp = txt("Paasche 126.88", size=th.SIZE_LABEL, color=self.color, bold=True).next_to(dp, UP, buff=0.3)
        ll = txt("Laspeyres 127.92", size=th.SIZE_LABEL, color=self.colors[1], bold=True).next_to(dl, UP, buff=0.3)
        lf = txt("Fisher 127.40 and Marshall–Edgeworth 127.41", size=th.SIZE_LABEL, color=th.PURPLE, bold=True)
        lf.next_to(df, UP, buff=0.9)
        stem = Line(df.get_top(), lf.get_bottom() + DOWN * 0.05, color=th.PURPLE, stroke_width=2)
        axis = VGroup(line, ticks, dp, dl, df, lp, ll, lf, stem)
        ff = kit.formula(r"P^{F} = \sqrt{L \times P} = \sqrt{127.92 \times 126.88} \approx 127.40", size=th.SIZE_MATH_SMALL)
        fm = kit.formula(r"P^{ME} = \frac{\sum p_1 (q_0 + q_1)}{\sum p_0 (q_0 + q_1)} \times 100 = \frac{9645}{7570} \times 100 \approx 127.41",
                         size=th.SIZE_MATH_SMALL)
        col = VGroup(ff, fm, axis).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.narrate(
            "Fisher's ideal index is the geometric mean of the two. "
            "Multiply 127.92 by 126.88, take the square root, and you get 127.40. "
            "A geometric mean always lies between its two numbers, so Fisher sits between Laspeyres and Paasche. "
            "The Marshall–Edgeworth index weights by both years' quantities added together. "
            "It lands at 127.41. Every weighted formula says prices rose about 27 percent."
        ) as t:
            self.play(Create(line), FadeIn(ticks), FadeIn(dp), FadeIn(lp), FadeIn(dl), FadeIn(ll), run_time=1.2)
            t.wait_until("Fisher's ideal")
            self.play(Write(ff), run_time=1.5)
            t.wait_until("A geometric mean")
            self.play(FadeIn(df, scale=0.5), Create(stem), FadeIn(lf), run_time=1.2)
            t.wait_until("The Marshall")
            self.play(Write(fm), run_time=1.8)

    def cpi(self):
        self.slide("cpi-and-wpi", "The CPI and the WPI", book_section="s-the-idea")
        shares = [("Rice", 21), ("Milk", 39), ("Gas", 21), ("Veg.", 19)]
        total_w = 11.0
        cols = [self.colors[0], self.colors[1], self.colors[2], self.colors[3]]
        segs = VGroup()
        tags = VGroup()
        x = -total_w / 2
        for (n, s), c in zip(shares, cols):
            w = total_w * s / 100
            r = Rectangle(width=w, height=0.8, fill_color=c, fill_opacity=0.4, stroke_color=c, stroke_width=2)
            r.move_to([x + w / 2, 0, 0])
            tg = txt(f"{n} {s}%", size=th.SIZE_LABEL, color=th.INK_2, bold=True).move_to(r)
            segs.add(r)
            tags.add(tg)
            x += w
        bar = VGroup(segs, tags)
        cap = txt("Each group's weight is its share of a typical household's spending", size=th.SIZE_LABEL, color=th.INK_3)
        cap.next_to(bar, UP, buff=0.3)
        cpi = kit.callout(
            "definition",
            r"Prices households pay, averaged with spending weights. Separate CPIs exist for rural and urban "
            r"households, industrial workers, and agricultural labourers.",
            self.tier, title="Consumer price index", width=6.6, size=th.SIZE_LABEL + 2,
        )
        wpi = kit.callout(
            "note",
            r"Bulk prices between businesses, so it leaves out services such as school fees.",
            self.tier, title="Wholesale price index", width=6.0, size=th.SIZE_LABEL + 2,
        )
        boxes = VGroup(cpi, wpi).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        col = VGroup(VGroup(cap, bar), boxes).arrange(DOWN, buff=0.7)
        self.place(col)
        with self.narrate(
            "The consumer price index, the CPI, does this for a whole country. "
            "A household survey finds what a typical household buys, and each group of items gets its share of spending as a weight. "
            "India publishes separate CPIs for rural and urban households, industrial workers, and agricultural labourers, "
            "because their baskets differ. "
            "The wholesale price index tracks bulk prices between businesses, so it leaves out services such as school fees."
        ) as t:
            self.play(FadeIn(cap), run_time=0.8)
            t.wait_until("A household survey")
            self.play(LaggedStart(*[FadeIn(s) for s in segs], lag_ratio=0.25), run_time=2.0)
            self.play(FadeIn(tags), run_time=0.6)
            t.wait_until("India publishes")
            self.play(FadeIn(cpi), run_time=1.0)
            t.wait_until("The wholesale")
            self.play(FadeIn(wpi), run_time=1.0)

    def real_wage(self):
        self.slide("real-wage", "Deflating a wage", book_section="s-a-worked-example")
        floor_y = -1.4
        vals = [(15000, "2020", self.colors[1], "₹15,000"), (18000, "2024 money", th.INK_3, "₹18,000"),
                (14071, "2024 real", self.color, "₹14,071")]
        scale = 3.0 / 18000
        bars = VGroup()
        for i, (v, name, c, tag) in enumerate(vals):
            h = v * scale
            r = Rectangle(width=1.7, height=h, fill_color=c, fill_opacity=0.4, stroke_color=c, stroke_width=2)
            r.move_to([-4.2 + i * 2.5, floor_y + h / 2, 0])
            vt = txt(tag, color=c, bold=True).next_to(r, UP, buff=0.12)
            nt = txt(name, size=th.SIZE_LABEL - 2, color=th.INK_3).next_to(r, DOWN, buff=0.15)
            bars.add(VGroup(r, vt, nt))
        floor = Line([-5.4, floor_y, 0], [2.4, floor_y, 0], color=th.INK_3, stroke_width=th.STROKE_AXIS)
        chart = VGroup(floor, bars)
        f = kit.formula(r"\text{real value} = \frac{\text{money value}}{\text{CPI}} \times 100", size=th.SIZE_MATH_SMALL)
        calc = kit.formula(r"\frac{18{,}000}{127.92} \times 100 \approx 14{,}071", size=th.SIZE_MATH_SMALL)
        verdict = kit.prose(r"A 20\% raise, but about 6\% \textbf{less} buying power.", size=th.SIZE_SMALL, color=th.INK_2, width=4.6)
        right = VGroup(f, calc, verdict).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        right.scale_to_fit_width(min(right.width, 5.4))
        row = VGroup(chart, right).arrange(RIGHT, buff=0.8)
        self.place(row)
        with self.narrate(
            "The CPI's main use is deflating. Divide a money amount by the CPI and multiply by 100, "
            "and you get its real value in base-year rupees. "
            "The family's earner was paid 15,000 rupees in 2020, and 18,000 in 2024. "
            "Using the Laspeyres index as the CPI, the 2024 real wage is about 14,071 rupees. "
            "Pay rose 20 percent, but the earner can buy about 6 percent less."
        ) as t:
            self.play(Write(f), run_time=1.5)
            t.wait_until("The family's earner")
            self.play(Create(floor), FadeIn(bars[0], shift=UP * 0.2), FadeIn(bars[1], shift=UP * 0.2), run_time=1.2)
            t.wait_until("Using the Laspeyres")
            self.play(Write(calc), FadeIn(bars[2], shift=UP * 0.2), run_time=1.5)
            t.wait_until("Pay rose")
            self.play(FadeIn(verdict), run_time=0.8)

    def base_shift(self):
        self.slide("base-shifting", "Moving to a later base year", book_section="s-the-idea")
        old = VGroup(txt("Old series", size=th.SIZE_LABEL, color=th.INK_3, bold=True),
                     txt("125", size=th.SIZE_HEADING * 1.5, color=self.colors[1], bold=True),
                     txt("150", size=th.SIZE_HEADING * 1.5, color=self.colors[1], bold=True))
        old[1:].arrange(RIGHT, buff=0.9)
        old = VGroup(old[0], old[1:]).arrange(DOWN, buff=0.25)
        shifted = VGroup(txt("Base-shifted series", size=th.SIZE_LABEL, color=th.INK_3, bold=True),
                         txt("100", size=th.SIZE_HEADING * 1.5, color=self.color, bold=True),
                         txt("120", size=th.SIZE_HEADING * 1.5, color=self.color, bold=True))
        shifted[1:].arrange(RIGHT, buff=0.9)
        shifted = VGroup(shifted[0], shifted[1:]).arrange(DOWN, buff=0.25)
        rule = kit.formula(r"\text{divide by } 125, \text{ multiply by } 100", size=th.SIZE_MATH_SMALL)
        arrow = Arrow(LEFT * 1.3, RIGHT * 1.3, color=th.INK_3, buff=0, stroke_width=4)
        mid = VGroup(rule, arrow).arrange(DOWN, buff=0.25)
        top = VGroup(old, mid, shifted).arrange(RIGHT, buff=0.5)
        top.scale_to_fit_width(min(top.width, 10.8))
        warn = kit.callout(
            "warning",
            r"A CPI of 128 means prices are 28\% above the \textbf{base year}, not 28\% above last year.",
            self.tier, width=11.0, size=th.SIZE_SMALL,
        )
        col = VGroup(top, warn).arrange(DOWN, buff=0.7)
        self.place(col)
        with self.narrate(
            "When an office moves an index to a later base year, base shifting divides every value by the new base year's value "
            "and multiplies by 100. "
            "A series reading 125 and 150 becomes 100 and 120 on the first of those years. "
            "One warning. A CPI of 128 means prices are 28 percent above the base year, not above last year."
        ) as t:
            self.play(FadeIn(old), run_time=0.8)
            t.wait_until("When an office")
            self.play(FadeIn(mid), run_time=1.0)
            t.wait_until("A series reading")
            self.play(FadeIn(shifted, shift=LEFT * 0.15), run_time=1.0)
            t.wait_until("One warning")
            self.play(FadeIn(warn), run_time=1.0)

    def _sales_axes(self, width=10.5, height=3.9):
        ax = kit.axes([2016.5, 2025.5, 1], [25, 55, 5], width=width, height=height, x_numbers=YEARS + [2025],
                      y_numbers=[30, 40, 50], number_size=th.SIZE_LABEL - 4)
        return ax

    def moving_average(self):
        self.slide("moving-average", "A four-year average needs centring", book_section="s-the-idea")
        ax = self._sales_axes(width=10.5, height=2.8)
        pts = VGroup(*[Dot(ax.c2p(y, s), radius=0.09, color=self.colors[1]) for y, s in zip(YEARS, SALES)])
        unit = txt("Sales, lakh rupees", size=th.SIZE_LABEL, color=th.INK_3)
        unit.next_to(ax, UP, buff=0.1).align_to(ax, LEFT)
        chart = VGroup(ax, pts, unit)
        self.place(chart, "top")
        chart.shift(DOWN * 0.0)
        # Rebuild derived mobjects after placing, from the placed axes.
        win = Rectangle(width=ax.c2p(2020.5, 0)[0] - ax.c2p(2016.5, 0)[0], height=ax.c2p(0, 55)[1] - ax.c2p(0, 25)[1],
                        fill_color=self.color, fill_opacity=0.10, stroke_color=self.color, stroke_width=2)
        win.move_to([(ax.c2p(2016.5, 0)[0] + ax.c2p(2020.5, 0)[0]) / 2, (ax.c2p(0, 55)[1] + ax.c2p(0, 25)[1]) / 2, 0])
        win2 = win.copy().shift(RIGHT * (ax.c2p(2018.5, 0)[0] - ax.c2p(2017.5, 0)[0]) * 1)
        h1 = Dot(ax.c2p(2018.5, 33.75), radius=0.11, color=self.color, fill_opacity=0.0, stroke_width=3)
        h2 = Dot(ax.c2p(2019.5, 36.5), radius=0.11, color=self.color, fill_opacity=0.0, stroke_width=3)
        t1 = kit.math_label("33.75", size=th.SIZE_LABEL - 2, color=self.color).next_to(h1, DOWN, buff=0.15)
        t2 = kit.math_label("36.5", size=th.SIZE_LABEL - 2, color=self.color).next_to(h2, DOWN, buff=0.15)
        cen = Dot(ax.c2p(2019, 35.125), radius=0.11, color=self.color)
        ct = kit.math_label("35.125", size=th.SIZE_LABEL - 2, color=self.color).next_to(cen, UP, buff=0.35)
        rest = VGroup(*[Dot(ax.c2p(y, v), radius=0.11, color=self.color)
                        for y, v in ((2020, 37.25), (2021, 39.5), (2022, 42.25))])
        fm = kit.formula(r"\frac{33.75 + 36.5}{2} = 35.125 \ \text{belongs to } 2019", size=th.SIZE_MATH_SMALL - 4)
        fm.to_edge(DOWN, buff=0.55)
        with self.narrate(
            "Here are a company's sales, in lakh rupees, from 2017 to 2024. "
            "A four-year average needs one more step. The mean of 2017 to 2020 is 33.75, "
            "and it sits between 2018 and 2019. "
            "The next mean is 36.5, between 2019 and 2020. "
            "Centring averages the pair. The result, 35.125, belongs to 2019. "
            "Continuing gives 37.25, 39.5, and 42.25, for 2020 to 2022."
        ) as t:
            self.play(Create(ax), FadeIn(unit), run_time=1.0)
            self.play(LaggedStart(*[FadeIn(p, scale=0.5) for p in pts], lag_ratio=0.2), run_time=1.6)
            t.wait_until("A four-year average")
            self.play(FadeIn(win), run_time=0.8)
            self.play(FadeIn(h1), FadeIn(t1), run_time=0.8)
            t.wait_until("The next mean")
            self.play(Transform(win, win2), run_time=0.8)
            self.play(FadeIn(h2), FadeIn(t2), run_time=0.8)
            t.wait_until("Centring averages")
            self.play(FadeOut(win), FadeIn(cen, scale=0.5), FadeIn(ct), Write(fm), run_time=1.5)
            t.wait_until("Continuing gives")
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in rest], lag_ratio=0.3), run_time=1.5)

    def trend(self):
        self.slide("trend-line", "A trend line and a forecast", book_section="s-the-idea")
        ax = self._sales_axes(width=7.4, height=3.7)
        pts = VGroup(*[Dot(ax.c2p(y, s), radius=0.09, color=self.colors[1]) for y, s in zip(YEARS, SALES)])
        unit = txt("Sales, lakh rupees", size=th.SIZE_LABEL, color=th.INK_3)
        unit.next_to(ax, UP, buff=0.1).align_to(ax, LEFT)

        def y_at(year):
            return 38.625 + 1.220 * 2 * (year - 2020.5)

        line = Line(ax.c2p(2016.8, y_at(2016.8)), ax.c2p(2025.2, y_at(2025.2)), color=self.color, stroke_width=th.STROKE_CURVE)
        fc = Dot(ax.c2p(2025, 49.6), radius=0.12, color=th.GOOD)
        fct = txt("49.6", size=th.SIZE_LABEL, color=th.GOOD, bold=True).next_to(fc, UP, buff=0.15)
        plot = VGroup(ax, pts, unit, line, fc, fct)
        f1 = kit.formula(r"x = -7, -5, \dots, 7", size=th.SIZE_MATH_SMALL)
        f2 = kit.formula(r"a = \frac{\sum y}{n} = \frac{309}{8} = 38.625", size=th.SIZE_MATH_SMALL)
        f3 = kit.formula(r"b = \frac{\sum xy}{\sum x^2} = \frac{205}{168} \approx 1.220", size=th.SIZE_MATH_SMALL)
        f4 = kit.formula(r"38.625 + 1.220 \times 9 \approx 49.6", size=th.SIZE_MATH_SMALL)
        right = VGroup(f1, f2, f3, f4).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "A least-squares trend line can be extended into the future. "
            "First code the years so they add to zero. With eight years, x runs from minus 7 to 7, in steps of 2. "
            "Then a is the mean of the sales, 309 over 8, which is 38.625. "
            "And b is 205 over 168, about 1.220 per half-year. "
            "For 2025, x is 9, and the trend forecasts about 49.6 lakh rupees."
        ) as t:
            self.play(Create(ax), FadeIn(unit), FadeIn(pts), run_time=1.2)
            t.wait_until("First code")
            self.play(Write(f1), run_time=1.2)
            t.wait_until("Then a is")
            self.play(Write(f2), run_time=1.2)
            t.wait_until("And b is")
            self.play(Write(f3), Create(line), run_time=1.8)
            t.wait_until("For 2025")
            self.play(Write(f4), FadeIn(fc, scale=0.5), FadeIn(fct), run_time=1.5)
