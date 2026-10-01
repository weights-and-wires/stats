"""Chapter 24, school tier: the permutation test and the bootstrap, by hand.

Teaches from content/chapters/24-resampling-and-rank-methods/school.md.
Numbers (checked with numpy and itertools):

- Fertiliser data 10, 11, 12 against 1, 2, 3: means 11 and 2, gap 9 cm.
  C(6, 3) = 20 splits. The 20 gaps are +-9, +-4.33, +-3.67 (twice),
  +-3 (three times), +-2.33 (twice), +-1.67. Exactly 2 have |gap| >= 9, so
  p = 2/20 = 0.10.
- The two shuffles shown: {12, 1, 3} against {10, 11, 2} gives
  5.33 - 7.67 = -2.33; {11, 12, 2} against {10, 1, 3} gives
  8.33 - 4.67 = 3.67.
- Smallest two-sided p-value with k plants per group is 2/C(2k, k):
  k = 3: 2/20 = 0.10; k = 4: 2/70 = 0.029; k = 5: 2/252 = 0.008.
- Bootstrap illustration (the tier gives no numbers): five measurements
  24.2, 24.6, 24.9, 25.3, 26.1 cm, median 24.9. The two resamples shown
  (seed 2403) are (24.6, 24.9, 26.1, 25.3, 26.1), median 25.3, and
  (25.3, 24.6, 24.9, 24.6, 24.2), median 24.6. B = 2000 resamples
  (seed 2402) give medians 24.2, 24.6, 24.9, 25.3, 26.1 with counts 103,
  540, 722, 521, 114, and SE_boot = 0.413 cm (exact bootstrap SE over all
  3125 ordered resamples: 0.417 cm).
"""

from itertools import combinations

from manim import *

import kit
from kit import theme as th

FERT = [10, 11, 12]
UNTR = [1, 2, 3]
HEIGHTS = np.array([24.2, 24.6, 24.9, 25.3, 26.1])
B = 2000


def all_gaps():
    vals = FERT + UNTR
    out = []
    for pick in combinations(range(6), 3):
        a = [vals[i] for i in pick]
        b = [vals[i] for i in range(6) if i not in pick]
        out.append(round(np.mean(a) - np.mean(b), 4))
    return out


def number_card(text, color, width=1.05, height=0.72):
    box = RoundedRectangle(width=width, height=height, corner_radius=0.1, fill_color=th.tint(color, 0.14),
                           fill_opacity=1, stroke_color=color, stroke_width=2.5)
    word = kit.label(text, size=th.SIZE_BODY, color=th.INK, weight=MEDIUM)
    word.move_to(box)
    return VGroup(box, word)


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "Resampling and rank methods. "
                "What can you still conclude if you refuse to assume a distribution?"
            )
        )
        self.six_plants()
        self.shuffle()
        self.twenty_gaps()
        self.formulas()
        self.worked_example()
        self.floor()
        self.own_sample()
        self.many_resamples()
        self.mistakes()
        self.closing_slide(
            [
                r"Shuffle the labels: every split is equally likely if the treatment did nothing.",
                r"The p-value is the fraction of splits at least as extreme as yours.",
                r"Resample with replacement to see how much a statistic varies.",
                r"Three plants per group can never give $p$ below $0.10$.",
            ],
            narration=(
                "Here is what to keep. "
                "If the fertiliser did nothing, every way of splitting the plants into two groups was equally likely, "
                "so shuffling the labels shows what chance alone produces. "
                "The p-value is the fraction of splits at least as extreme as the one you saw. "
                "Resampling your own data with replacement shows how much a statistic such as the median would vary. "
                "And with three plants in each group, no shuffle test can go below 0.1. "
                "The next chapter asks how to choose a model without fooling yourself."
            ),
            stepping_up=(
                "The undergraduate lecture states why the shuffle is exact, adds tests built on ranks, and shows "
                "a case where the bootstrap gives the wrong answer."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def six_plants(self):
        self.slide("six-plants", "Six plants, a 9 cm gap", book_section="s-the-idea")
        ax = kit.axes([0, 14, 1], [0, 2.6, 1], width=11.0, height=2.6, show_y_axis=False,
                      x_numbers=[0, 2, 4, 6, 8, 10, 12, 14])
        title = kit.label("Growth after a month (cm)", size=th.SIZE_LABEL, color=th.INK_3)
        c_f, c_u = self.color, self.colors[1]
        fert = VGroup(*[Dot(ax.c2p(v, 1.45), radius=0.13, color=c_f) for v in FERT])
        untr = VGroup(*[Dot(ax.c2p(v, 0.55), radius=0.13, color=c_u) for v in UNTR])
        name_f = kit.label("Fertilised", size=th.SIZE_LABEL, color=c_f, weight=SEMIBOLD)
        name_u = kit.label("Untreated", size=th.SIZE_LABEL, color=c_u, weight=SEMIBOLD)
        name_f.next_to(ax.c2p(10, 1.45), LEFT, buff=0.45)
        name_u.next_to(ax.c2p(3, 0.55), RIGHT, buff=0.45)
        m_f = Line(ax.c2p(11, 1.12), ax.c2p(11, 1.78), color=c_f, stroke_width=5)
        m_u = Line(ax.c2p(2, 0.22), ax.c2p(2, 0.88), color=c_u, stroke_width=5)
        tag_f = kit.math_label(r"\bar x = 11", size=th.SIZE_LABEL, color=c_f).next_to(m_f, UP, buff=0.1)
        tag_u = kit.math_label(r"\bar x = 2", size=th.SIZE_LABEL, color=c_u).next_to(m_u, UP, buff=0.1)
        gap = DoubleArrow(ax.c2p(2, 2.45), ax.c2p(11, 2.45), buff=0, color=th.INK_2, stroke_width=3,
                          tip_length=0.18, max_tip_length_to_length_ratio=0.1)
        gap_tag = kit.label("gap 9 cm", size=th.SIZE_LABEL, color=th.INK_2, weight=MEDIUM)
        gap_tag.next_to(gap, UP, buff=0.12)
        plot = VGroup(ax, fert, untr, name_f, name_u, m_f, m_u, tag_f, tag_u, gap, gap_tag)
        title.next_to(plot, UP, buff=0.35).align_to(ax, LEFT)
        ask = kit.prose(r"Could a gap this size come from chance alone?", size=th.SIZE_BODY, color=th.INK,
                        width=None)
        col = VGroup(VGroup(title, plot), ask).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "A researcher wants to know whether a fertiliser helps plants grow. "
            "Six plants are available. "
            "Three get the fertiliser, and a month later they have grown 10, 11, and 12 centimetres. "
            "The other three get nothing, and they have grown 1, 2, and 3. "
            "The fertilised plants average 11 centimetres, the untreated ones average 2, so the gap is 9 centimetres. "
            "Six plants leave no room for formulas that assume a large sample. "
            "So the question is plain: could a gap this size happen by chance alone?"
        ) as t:
            self.play(Create(ax), FadeIn(title), run_time=0.8)
            t.wait_until("Three get the fertiliser")
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in fert], lag_ratio=0.3), FadeIn(name_f),
                      run_time=1.2)
            t.wait_until("The other three")
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in untr], lag_ratio=0.3), FadeIn(name_u),
                      run_time=1.2)
            t.wait_until("The fertilised plants average")
            self.play(Create(m_f), FadeIn(tag_f), Create(m_u), FadeIn(tag_u), run_time=1.0)
            self.play(GrowFromCenter(gap), FadeIn(gap_tag), run_time=0.8)
            t.wait_until("So the question")
            self.play(FadeIn(ask, shift=UP * 0.1), run_time=0.8)

    def shuffle(self):
        self.slide("shuffle", "If the label meant nothing", book_section="s-the-idea")
        c_f, c_u = self.color, self.colors[1]
        panels, names, slots = VGroup(), VGroup(), []
        for i, (name, col) in enumerate([("Fertilised", c_f), ("Untreated", c_u)]):
            panel = RoundedRectangle(width=4.4, height=1.25, corner_radius=0.12, fill_color=th.tint(col, 0.06),
                                     fill_opacity=1, stroke_color=col, stroke_width=1.5)
            panel.move_to([(-1 if i == 0 else 1) * 2.9, 0.55, 0])
            panels.add(panel)
            nm = kit.label(name, size=th.SIZE_LABEL, color=col, weight=SEMIBOLD).next_to(panel, UP, buff=0.15)
            names.add(nm)
            slots.append([panel.get_center() + RIGHT * dx for dx in (-1.35, 0, 1.35)])
        values = FERT + UNTR
        cards = {v: number_card(str(v), th.INK_3) for v in values}
        for k, v in enumerate(FERT):
            cards[v].move_to(slots[0][k])
        for k, v in enumerate(UNTR):
            cards[v].move_to(slots[1][k])
        deck = VGroup(*cards.values())

        def readout(a, b):
            # Positioned from the panels, so it follows them wherever they sit.
            ma, mb = np.mean(a), np.mean(b)
            la = kit.math_label(rf"\bar x = {ma:.1f}", size=th.SIZE_SMALL, color=c_f)
            lb = kit.math_label(rf"\bar x = {mb:.1f}", size=th.SIZE_SMALL, color=c_u)
            la.next_to(panels[0], DOWN, buff=0.22)
            lb.next_to(panels[1], DOWN, buff=0.22)
            gg = kit.math_label(rf"\text{{gap}} = {ma - mb:.1f}", size=th.SIZE_BODY, color=th.INK)
            gg.move_to([0, panels.get_bottom()[1] - 1.0, 0])
            return VGroup(la, lb, gg)

        shuffles = [([12, 1, 3], [10, 11, 2]), ([11, 12, 2], [10, 1, 3])]
        seen_head = kit.label("Gaps so far:", size=th.SIZE_LABEL, color=th.INK_3)
        seen_vals = ["9.0", "-2.3", "3.7"]
        seen = VGroup(*[kit.math_label(v, size=th.SIZE_SMALL, color=th.INK_2) for v in seen_vals])
        seen_row = VGroup(seen_head, *seen).arrange(RIGHT, buff=0.35)
        seen_row.move_to([0, panels.get_bottom()[1] - 2.0, 0])
        everything = VGroup(panels, names, deck, seen_row)
        shift = np.array([0, th.CONTENT_CENTER_Y - 0.25 - everything.get_center()[1], 0])
        everything.shift(shift)
        slots = [[p + shift for p in row] for row in slots]
        r0 = readout(FERT, UNTR)
        with self.narrate(
            "Here is the trick. "
            "Suppose the fertiliser truly changed nothing. "
            "Then each plant would have grown the same amount whichever label it got, "
            "and the label fertilised was attached to three of the six numbers by chance. "
            "So forget the labels, and deal the six numbers out again. "
            "This split puts 12, 1, and 3 in the fertilised group, and the gap comes out at about minus 2. "
            "Another split gives a gap of about 3.7. "
            "Every split is a gap that chance alone could have produced."
        ) as t:
            self.play(FadeIn(panels), FadeIn(names), run_time=0.6)
            self.play(LaggedStart(*[FadeIn(c, scale=0.8) for c in deck], lag_ratio=0.12), run_time=1.0)
            self.play(FadeIn(r0), FadeIn(seen_head), FadeIn(seen[0]), run_time=0.6)
            current = r0
            for j, (a, b) in enumerate(shuffles):
                t.wait_until(["This split puts", "Another split"][j])
                moves = []
                for k, v in enumerate(a):
                    moves.append(cards[v].animate.move_to(slots[0][k]))
                for k, v in enumerate(b):
                    moves.append(cards[v].animate.move_to(slots[1][k]))
                self.play(*moves, run_time=1.4, path_arc=0.6)
                nxt = readout(a, b)
                self.play(Transform(current, nxt), FadeIn(seen[j + 1]), run_time=0.7)

    def twenty_gaps(self):
        self.slide("twenty-splits", "All 20 splits, one dot each", book_section="s-the-idea")
        gaps = all_gaps()
        ax = kit.axes([-10, 10, 1], [0, 2, 1], width=11.0, height=1.4, show_y_axis=False,
                      x_numbers=[-9, -6, -3, 0, 3, 6, 9])
        xl = kit.label("Gap between the group means (cm)", size=th.SIZE_LABEL, color=th.INK_3)
        r = 0.15
        unit = ax.y_axis.get_unit_size()
        counts = {}
        dots = VGroup()
        order = sorted(gaps)
        for g in order:
            c = counts.get(g, 0)
            counts[g] = c + 1
            col = th.BAD if abs(g) >= 9 - 1e-9 else self.color
            d = Dot(ax.c2p(g, 0) + UP * (r + 0.02 + c * (2 * r + 0.06)), radius=r, color=col)
            dots.add(d)
        extreme = VGroup(*[d for d, g in zip(dots, order) if abs(g) >= 9 - 1e-9])
        middle = VGroup(*[d for d, g in zip(dots, order) if abs(g) < 9 - 1e-9])
        obs = kit.label("observed", size=th.SIZE_LABEL, color=th.BAD).next_to(extreme[1], UP, buff=0.15)
        mirror = kit.label("mirror image", size=th.SIZE_LABEL, color=th.BAD).next_to(extreme[0], UP, buff=0.15)
        plot = VGroup(ax, dots, obs, mirror)
        xl.next_to(ax, DOWN, buff=0.55)
        name = kit.prose(r"The \textbf{randomisation distribution}: 20 equally likely gaps, built from your six numbers.",
                         size=th.SIZE_SMALL, color=th.INK_2, width=11.0)
        pval = kit.formula(r"p = \frac{2}{20} = 0.10", size=th.SIZE_MATH_SMALL, color=th.BAD)
        col = VGroup(name, VGroup(plot, xl), pval).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "There are 20 ways to choose three of the six numbers for the fertilised group. "
            "Work out the gap for every one of them, and stack the gaps as dots. "
            "Most splits mix small and large numbers, so most gaps sit near zero. "
            "Only one split puts 10, 11, and 12 together: the one you observed, with a gap of 9. "
            "Its mirror image, with the labels swapped, gives minus 9. "
            "This list of 20 gaps is called the randomisation distribution. "
            "It comes from no table, only from your six numbers. "
            "Two of the 20 are as extreme as what you saw, so the p-value is 2 out of 20, which is 0.1."
        ) as t:
            self.play(Create(ax), FadeIn(xl), FadeIn(name), run_time=1.0)
            t.wait_until("Work out the gap")
            self.play(LaggedStart(*[FadeIn(d, scale=0.4) for d in middle], lag_ratio=0.08), run_time=2.4)
            t.wait_until("Only one split")
            self.play(FadeIn(extreme[1], scale=0.4), FadeIn(obs), run_time=0.7)
            t.wait_until("Its mirror image")
            self.play(FadeIn(extreme[0], scale=0.4), FadeIn(mirror), run_time=0.7)
            t.wait_until("Two of the 20")
            self.play(Write(pval), run_time=1.0)

    def formulas(self):
        self.slide("formulas", "Counting splits, counting extremes", book_section="s-the-formulas-you-need")
        f1 = kit.formula(r"\binom{n}{n_1} = \frac{n!}{n_1!\,(n-n_1)!}")
        s1 = kit.formula(r"\binom{6}{3} = \frac{720}{6 \times 6} = 20", size=th.SIZE_MATH_SMALL, color=self.color)
        f2 = kit.formula(r"p = \frac{\text{number of splits with } |T| \ge |T_{\text{obs}}|}{\binom{n}{n_1}}")
        s2 = kit.formula(r"p = \frac{2}{20} = 0.10", size=th.SIZE_MATH_SMALL, color=self.color)
        k1 = kit.prose(r"$n_1, n_2$: the group sizes, $n = n_1 + n_2$.", size=th.SIZE_SMALL, color=th.INK_3,
                       width=None)
        k2 = kit.prose(r"$T$: the gap between group means; $T_{\text{obs}}$: the gap you measured.",
                       size=th.SIZE_SMALL, color=th.INK_3, width=None)
        row1 = VGroup(f1, s1).arrange(RIGHT, buff=1.0)
        row2 = VGroup(f2, s2).arrange(RIGHT, buff=1.0)
        col = VGroup(row1, k1, row2, k2).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        k1.shift(RIGHT * 0.1)
        k2.shift(RIGHT * 0.1)
        self.place(col)
        with self.narrate(
            "Two formulas carry the whole test. "
            "Write n 1 and n 2 for the group sizes, with n plants in total. "
            "The number of ways to split them is n choose n 1. "
            "For six plants split three and three, that is 720 over 6 times 6, which is 20. "
            "The p-value is the number of splits whose gap is at least as large, ignoring sign, as the one you "
            "measured, divided by the number of splits. "
            "Here that is 2 over 20."
        ) as t:
            t.wait_until("Write n 1")
            self.play(FadeIn(k1), run_time=0.6)
            t.wait_until("The number of ways")
            self.play(Write(f1), run_time=1.2)
            t.wait_until("For six plants")
            self.play(FadeIn(s1, shift=LEFT * 0.1), run_time=0.8)
            t.wait_until("The p-value is")
            self.play(Write(f2), FadeIn(k2), run_time=1.4)
            t.wait_until("Here that is")
            self.play(FadeIn(s2, shift=LEFT * 0.1), run_time=0.8)

    def worked_example(self):
        self.slide("worked-example", "The fertiliser test, step by step", book_section="s-a-worked-example")
        d = kit.Derivation(
            [
                r"T_{\text{obs}} &= 11 - 2 = 9",
                r"\tbinom{6}{3} &= 20 \text{ splits}",
                r"\#\{|T| \ge 9\} &= 2",
                r"p &= \tfrac{2}{20} = 0.10",
            ],
            size=th.SIZE_MATH,
            buff=0.38,
        )
        tags = VGroup(*[kit.label(f"Step {i + 1}", size=th.SIZE_LABEL, color=self.color, weight=SEMIBOLD)
                        for i in range(4)])
        left = min(line.get_left()[0] for line in d.lines)
        for tag, line in zip(tags, d.lines):
            tag.move_to([left - 0.6 - tag.width / 2, line.get_center()[1], 0])
        steps = VGroup(tags, d)
        means = kit.callout(
            "note",
            r"A gap this large turns up 10\% of the time from relabelling alone. That is not below 5\%, so this "
            r"experiment cannot rule out chance, however striking 9 cm looks. The limit is the experiment's size, "
            r"not the method.",
            self.tier,
            title="What it means",
            width=12.2,
            size=th.SIZE_SMALL,
        )
        col = VGroup(steps, means).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.narrate(
            "Here is the whole test in four steps. "
            "Step one: the observed gap is 11 minus 2, which is 9 centimetres. "
            "Step two: six numbers split three and three in 20 ways. "
            "Step three: only the observed split and its mirror reach 9 in either direction, because any other "
            "split mixes a large number in with the small ones. "
            "Step four: the p-value is 2 over 20, which is 0.1. "
            "A gap this large would appear one time in ten from relabelling alone. "
            "That is not small enough to call significant at the usual 5 percent level, "
            "so this experiment cannot rule out chance, however striking the gap looks."
        ) as t:
            for i, cue in enumerate(["Step one", "Step two", "Step three", "Step four"]):
                t.wait_until(cue)
                self.play(d.show(i), FadeIn(tags[i]), run_time=1.0)
            t.wait_until("A gap this large")
            self.play(FadeIn(means, shift=UP * 0.1), run_time=0.9)

    def floor(self):
        self.slide("floor", "Small groups set a floor on p", book_section="s-common-mistakes")
        ks = [3, 4, 5]
        from math import comb

        mins = [2 / comb(2 * k, k) for k in ks]
        ax = kit.axes([0, 3, 1], [0, 0.12, 0.05], width=5.4, height=3.4, y_numbers=[0, 0.05, 0.1], decimals=2)
        bars = VGroup()
        tags = VGroup()
        for i, (k, m) in enumerate(zip(ks, mins)):
            x = i + 0.5
            col = th.BAD if m > 0.05 else self.color
            bar = Rectangle(width=ax.x_axis.get_unit_size() * 0.6, height=max(m * ax.y_axis.get_unit_size(), 0.02),
                            fill_color=col, fill_opacity=0.35, stroke_color=col, stroke_width=2)
            bar.move_to(ax.c2p(x, 0), aligned_edge=DOWN)
            bars.add(bar)
            tags.add(kit.label(f"{k} and {k}", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax.c2p(x, 0), DOWN, 0.2))
        cut = DashedLine(ax.c2p(0, 0.05), ax.c2p(3, 0.05), color=th.INK_3, stroke_width=2)
        cut_tag = kit.label("5%", size=th.SIZE_LABEL, color=th.INK_3).next_to(cut, RIGHT, buff=0.1)
        plot = VGroup(ax, bars, tags, cut, cut_tag)
        smallest = [r"$2/20 = 0.10$", r"$2/70 \approx 0.029$", r"$2/252 \approx 0.008$"]
        rows = [[f"${k}$ and ${k}$", f"${comb(2 * k, k)}$", sm] for k, sm in zip(ks, smallest)]
        tab = kit.table(rows, header=["Plants per group", "Splits", "Smallest $p$"], align=["l", "r", "r"])
        note = kit.prose(r"Check that your design can reach 5\% before you collect the data.", size=th.SIZE_SMALL,
                         color=th.INK_3, width=5.8)
        right = VGroup(tab, note).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.8)
        self.place(row)
        with self.narrate(
            "The 9 centimetre gap was the most extreme split there is, and still p was 0.1. "
            "With three plants in each group, no relabelling test can ever report less. "
            "Four plants in each group give 70 splits, and a smallest p-value of about 0.03. "
            "Five in each give 252 splits. "
            "So check whether your design can reach 5 percent before you collect any data."
        ) as t:
            self.play(Create(ax), FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=1.0)
            t.wait_until("With three plants")
            self.play(GrowFromEdge(bars[0], DOWN), FadeIn(tags[0]), FadeIn(VGroup(*tab.cells[1])),
                      Create(cut), FadeIn(cut_tag), run_time=1.0)
            t.wait_until("Four plants")
            self.play(GrowFromEdge(bars[1], DOWN), FadeIn(tags[1]), FadeIn(VGroup(*tab.cells[2])), run_time=0.9)
            t.wait_until("Five in each")
            self.play(GrowFromEdge(bars[2], DOWN), FadeIn(tags[2]), FadeIn(VGroup(*tab.cells[3])), run_time=0.9)
            t.wait_until("So check")
            self.play(FadeIn(note), run_time=0.7)

    def own_sample(self):
        self.slide("own-sample", "Sampling from your own sample", book_section="s-the-idea")
        c = self.colors[1]
        origin = VGroup(*[number_card(f"{v:.1f}", c, width=1.25) for v in HEIGHTS]).arrange(RIGHT, buff=0.3)
        o_name = kit.label("Five measurements of one plant (cm)", size=th.SIZE_LABEL, color=th.INK_3)
        o_med = kit.math_label(r"\text{median } 24.9", size=th.SIZE_SMALL, color=th.INK_2)
        r = kit.rng(2403)
        draws = [r.integers(0, 5, 5) for _ in range(2)]
        rows, labels, meds, slots = [], VGroup(), VGroup(), []
        for j, idx in enumerate(draws):
            slot_row = VGroup(*[RoundedRectangle(width=1.25, height=0.72, corner_radius=0.1, stroke_color=th.RULE_STRONG,
                                                 stroke_width=1.5, fill_opacity=0) for _ in range(5)])
            slot_row.arrange(RIGHT, buff=0.3)
            slots.append(slot_row)
            labels.add(kit.label(f"Resample {j + 1}", size=th.SIZE_LABEL, color=self.color, weight=SEMIBOLD))
            med = np.median(HEIGHTS[idx])
            meds.add(kit.math_label(rf"\text{{median }} {med:.1f}", size=th.SIZE_SMALL, color=self.color))
        top = VGroup(o_name, VGroup(origin, o_med).arrange(RIGHT, buff=0.5)).arrange(DOWN, buff=0.2,
                                                                                   aligned_edge=LEFT)
        low = VGroup(*[VGroup(labels[j], VGroup(slots[j], meds[j]).arrange(RIGHT, buff=0.5)).arrange(
            DOWN, buff=0.2, aligned_edge=LEFT) for j in range(2)]).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        col = VGroup(top, low).arrange(DOWN, buff=0.65, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "A different gap appears with a statistic that has no simple formula. "
            "Five people measure the same plant's height. "
            "The mean has a formula for its spread, σ over root n, but the median has no equally simple one. "
            "The bootstrap treats your five numbers as a stand-in for every measurement you could have made. "
            "Draw one of the five at random, put it back, and draw again, five times. "
            "This is resampling with replacement, so a value can appear twice and another can be missed. "
            "This resample has a median of 25.3. "
            "A second resample gives 24.6."
        ) as t:
            self.play(FadeIn(o_name), LaggedStart(*[FadeIn(cd, scale=0.8) for cd in origin], lag_ratio=0.1),
                      run_time=1.0)
            t.wait_until("The mean has a formula")
            self.play(FadeIn(o_med), run_time=0.6)
            t.wait_until("Draw one of the five")
            self.play(FadeIn(labels[0]), Create(slots[0]), run_time=0.6)
            for k, i in enumerate(draws[0]):
                cp = origin[i].copy()
                self.play(cp.animate.move_to(slots[0][k]), Indicate(origin[i], color=self.color, scale_factor=1.06),
                          run_time=0.55)
            t.wait_until("This resample has")
            self.play(FadeIn(meds[0]), run_time=0.6)
            t.wait_until("A second resample")
            self.play(FadeIn(labels[1]), Create(slots[1]), run_time=0.4)
            for k, i in enumerate(draws[1]):
                cp = origin[i].copy()
                self.play(cp.animate.move_to(slots[1][k]), run_time=0.3)
            self.play(FadeIn(meds[1]), run_time=0.5)

    def many_resamples(self):
        self.slide("many-resamples", "Two thousand resamples, one spread", book_section="s-the-formulas-you-need")
        r = kit.rng(2402)
        meds = np.median(HEIGHTS[r.integers(0, 5, (B, 5))], axis=1)
        se = meds.std(ddof=1)
        ax = kit.axes([23.9, 26.4, 0.1], [0, 0.4, 0.1], width=6.2, height=3.6, y_numbers=[0, 0.1, 0.2, 0.3, 0.4],
                      decimals=1)
        ticks = VGroup(*[kit.math_label(f"{v:.1f}", size=th.SIZE_LABEL - 2).next_to(ax.c2p(v, 0), DOWN, 0.16)
                         for v in HEIGHTS])
        xl = kit.label("Resampled median (cm)", size=th.SIZE_LABEL, color=th.INK_3).next_to(ticks, DOWN, buff=0.2)
        yl = kit.label("share of resamples", size=th.SIZE_LABEL, color=th.INK_3)
        yl.next_to(ax.c2p(23.9, 0.4), UP, buff=0.2).align_to(ax, LEFT)

        def bars_for(m):
            g = VGroup()
            for v in HEIGHTS:
                share = np.mean(np.isclose(m, v)) if len(m) else 0.0
                h = max(share * ax.y_axis.get_unit_size(), 0.01)
                bar = Rectangle(width=0.16 * ax.x_axis.get_unit_size(), height=h, fill_color=self.color,
                                fill_opacity=0.4, stroke_color=self.color, stroke_width=2 if share > 0 else 0)
                bar.move_to(ax.c2p(v, 0), aligned_edge=DOWN)
                g.add(bar)
            return g

        hist = bars_for(np.array([]))
        count = kit.math_label(r"B = 0", size=th.SIZE_SMALL, color=self.color)
        count.move_to(ax.c2p(25.9, 0.33))
        plot = VGroup(ax, ticks, xl, yl, hist, count)
        f = kit.formula(r"\operatorname{SE}_{\text{boot}} = \sqrt{\frac{1}{B-1}\sum_{b=1}^{B}"
                        r"\left(\hat\theta_b^* - \bar\theta^*\right)^2}", size=th.SIZE_MATH_SMALL)
        val = kit.formula(rf"\approx {se:.2f} \text{{ cm}}", size=th.SIZE_MATH_SMALL, color=self.color)
        key = kit.prose(r"$\hat\theta_b^*$: the median of resample $b$; $\bar\theta^*$: their average.",
                        size=th.SIZE_LABEL, color=th.INK_3, width=5.0)
        note = kit.prose("No shape was assumed: only repeated draws from the data you have.", size=th.SIZE_SMALL,
                         color=th.INK_2, width=5.0)
        right = VGroup(f, val, key, note).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        val.shift(RIGHT * 0.6)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "Repeat the resampling many times. "
            "After a few resamples the picture is rough. "
            "After two thousand, the medians have settled into a clear pattern: "
            "24.9 most often, the two extremes rarely. "
            "How much these medians spread out is the bootstrap's estimate of how much the median of five fresh "
            "measurements would spread out. "
            "Measure the spread with this formula, the standard deviation of the resampled medians. "
            "Here it comes to about 0.41 centimetres. "
            "Nothing about this needed a distribution shape, only repeated draws from the data you already have."
        ) as t:
            self.play(Create(ax), FadeIn(ticks), FadeIn(xl), FadeIn(yl), FadeIn(hist), FadeIn(count), run_time=1.0)
            t.wait_until("After a few")
            for b in (10, 50, 200):
                nxt = bars_for(meds[:b])
                c2 = kit.math_label(rf"B = {b}", size=th.SIZE_SMALL, color=self.color).move_to(count)
                self.play(Transform(hist, nxt), Transform(count, c2), run_time=0.8)
            t.wait_until("After two thousand")
            nxt = bars_for(meds)
            c2 = kit.math_label(rf"B = {B}", size=th.SIZE_SMALL, color=self.color).move_to(count)
            self.play(Transform(hist, nxt), Transform(count, c2), run_time=1.0)
            t.wait_until("Measure the spread")
            self.play(Write(f), FadeIn(key), run_time=1.4)
            t.wait_until("Here it comes")
            self.play(FadeIn(val, shift=LEFT * 0.1), run_time=0.7)
            t.wait_until("Nothing about this")
            self.play(FadeIn(note), run_time=0.7)

    def mistakes(self):
        self.slide("mistakes", "Common mistakes", book_section="s-common-mistakes")
        items = kit.bullets(
            [
                r"Treating a striking gap as proof. Look at the p-value, not at how big the gap feels.",
                r"Forgetting the floor. Three plants per group can never give $p$ below $0.10$.",
                r"Confusing a resample with a fresh experiment. It cannot fix a biased original sample.",
                r"Resampling without replacement. That returns the same five numbers in another order.",
                r"Using too few resamples. Use thousands: they cost computer time, not data.",
            ],
            size=th.SIZE_SMALL,
            width=12.4,
            marker_color=th.BAD,
            buff=0.32,
        )
        self.place(items, "top-left")
        with self.narrate(
            "Five mistakes come up again and again. "
            "The first is treating a striking gap as proof. "
            "The second is forgetting that the group size sets a floor on the p-value. "
            "The third is confusing a resample with a fresh experiment: it reuses your measurements, so it cannot "
            "fix a biased sample. "
            "The fourth is resampling without replacement, which gives back the same five numbers. "
            "And the fifth is using too few resamples, when thousands cost only computer time."
        ) as t:
            for i, cue in enumerate(["The first is", "The second is", "The third is", "The fourth is",
                                     "And the fifth"]):
                t.wait_until(cue)
                self.play(FadeIn(items[i], shift=RIGHT * 0.15), run_time=0.6)
