"""Chapter 20, school tier: the chi-square statistic for counts in boxes.

Teaches from content/chapters/20-counts-and-categories/school.md. Numbers
(checked with scipy):

- Die, 60 rolls, counts 6, 13, 11, 7, 15, 8 against E = 10: contributions
  1.6, 0.9, 0.1, 0.9, 2.5, 0.4; chi-square 6.4 on 5 df; 5% cutoff
  chi2.isf(0.05, 5) = 11.07; p = chi2.sf(6.4, 5) = 0.269 (about 27 in 100).
- Stream and gender table (40, 20 / 30, 35 / 20, 35; row totals 60, 65, 55;
  column totals 90, 90; n = 180): expected 30, 30, 32.5, 32.5, 27.5, 27.5.
  Unrounded contributions sum to 11.142. The chapter rounds each cell to
  two decimals before adding: 3.33, 3.33, 0.19, 0.19, 2.05, 2.05, and that
  sum is the 11.14 the slide and the narration state, on
  (3 - 1)(2 - 1) = 2 df. 5% cutoff chi2.isf(0.05, 2) = 5.99.
- Simulation of 3000 fair-die experiments of 60 rolls (seed 2001), drawn
  against the chi-square density with 5 df. The share at least as large as
  6.4 is 0.266, beside the chi-square tail probability 0.269.
"""

from manim import *
from scipy import stats

import kit
from kit import theme as th

DIE = [6, 13, 11, 7, 15, 8]
TABLE = [[40, 20], [30, 35], [20, 35]]
STREAMS = ["Science", "Commerce", "Arts"]
_TABLE = np.asarray(TABLE, dtype=float)
_ROW = _TABLE.sum(axis=1)
_COL = _TABLE.sum(axis=0)
_N = float(_TABLE.sum())
ROW_TOTALS = [int(v) for v in _ROW]
EXPECTED = np.outer(_ROW, _COL) / _N
# The chapter rounds each cell to two decimals, then adds. That displayed
# total is 11.14. The unrounded Pearson statistic is 11.142.
CONTRIB = np.round((_TABLE - EXPECTED) ** 2 / EXPECTED, 2)
CHI_TABLE = float(CONTRIB.sum())
CRIT_2 = float(stats.chi2.isf(0.05, 2))
_DIE = np.asarray(DIE, dtype=float)
DIE_PARTS = (_DIE - 10) ** 2 / 10
CHI_DIE = float(DIE_PARTS.sum())
CRIT_5 = float(stats.chi2.isf(0.05, 5))
P_DIE = float(stats.chi2.sf(CHI_DIE, 5))


def _box(w, h, stroke=th.RULE_STRONG, fill=th.RAISE):
    return RoundedRectangle(width=w, height=h, corner_radius=0.08, stroke_color=stroke, stroke_width=2,
                            fill_color=fill, fill_opacity=1)


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "Counts and categories. How do you test a claim when the data are counts in boxes?"
            )
        )
        self.boxes()
        self.die_counts()
        self.die_gaps()
        self.what_is_big()
        self.two_questions()
        self.expected_counts()
        self.contributions()
        self.verdict()
        self.degrees_of_freedom()
        self.mistakes()
        self.closing_slide(
            [
                r"$\chi^2 = \sum (O-E)^2/E$ measures how far counts sit from a story.",
                r"Goodness of fit: $E_i = np_i$, $df = k - 1$.",
                r"Independence: $E_{ij} = R_iC_j/n$, $df = (r-1)(c-1)$.",
                r"Use counts, and keep every expected count at least 5.",
            ],
            narration=(
                "Here is what to keep. The chi-square statistic adds up squared gaps between observed and "
                "expected counts, each divided by its expected count. "
                "For goodness of fit, the expected counts are n times the stated probabilities, with k minus 1 "
                "degrees of freedom. "
                "For independence, they come from the row and column totals, with r minus 1 times c minus 1 "
                "degrees of freedom. "
                "Always work with counts, and check that every expected count is at least 5. "
                "The next chapter asks what happens when you run many tests at once."
            ),
            stepping_up=(
                "The undergraduate lecture treats the counts as a multinomial random vector and shows why "
                "the statistic settles into a chi-square shape."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def boxes(self):
        self.slide("counts-in-boxes", "Every student lands in one box", book_section="s-the-idea")
        c = self.colors
        bw, bh, gap = 2.3, 1.3, 0.18
        cells = {}
        grid = VGroup()
        for i in range(3):
            for j in range(2):
                r = _box(bw, bh)
                r.move_to([j * (bw + gap), -i * (bh + gap), 0])
                cells[(i, j)] = r
                grid.add(r)
        rows = VGroup(*[kit.label(s, size=th.SIZE_SMALL, color=th.INK_2).next_to(cells[(i, 0)], LEFT, buff=0.3)
                        for i, s in enumerate(STREAMS)])
        cols = VGroup(*[kit.label(s, size=th.SIZE_SMALL, color=c[j], weight=SEMIBOLD)
                        .next_to(cells[(0, j)], UP, buff=0.2) for j, s in enumerate(["Boys", "Girls"])])
        cols[1].align_to(cols[0], UP)
        board = VGroup(grid, rows, cols)
        board.move_to([2.7, th.CONTENT_CENTER_Y - 0.1, 0])

        # 180 students in a loose crowd on the left, then sorted into boxes.
        r = kit.rng(2002)
        order = [(i, j) for i in range(3) for j in range(2) for _ in range(TABLE[i][j])]
        r.shuffle(order)
        crowd_c = np.array([-4.2, th.CONTENT_CENTER_Y - 0.3, 0])
        crowd = VGroup()
        slots_used = {k: 0 for k in cells}
        targets = []
        for k in order:
            pos = crowd_c + np.array([r.uniform(-1.9, 1.9), r.uniform(-1.9, 1.9), 0])
            crowd.add(Dot(pos, radius=0.065, color=th.INK_4, stroke_width=0))
            s = slots_used[k]
            slots_used[k] += 1
            cx, cy = cells[k].get_center()[:2]
            targets.append(np.array([cx - 0.77 + (s % 8) * 0.22, cy + 0.44 - (s // 8) * 0.22, 0]))
        crowd_name = kit.label("180 students", size=th.SIZE_LABEL, color=th.INK_3)
        crowd_name.next_to(crowd, UP, buff=0.2)
        question = kit.prose(r"Does stream choice look related to gender, or is this ordinary scatter?",
                             size=th.SIZE_SMALL, color=th.INK_2, width=4.4)
        question.move_to(crowd_c)
        numbers = {k: kit.label(str(TABLE[k[0]][k[1]]), size=th.SIZE_HEADING, color=c[k[1]], weight=SEMIBOLD)
                   .move_to(cells[k]) for k in cells}
        with self.narrate(
            "A school wants to know whether the stream a student chooses in Class 11 has anything to do with "
            "whether the student is a boy or a girl. "
            "It surveys 180 incoming students. "
            "Each student lands in exactly one box: one of three streams, and one of two groups. "
            "Count the students in each box, and you have a table of six counts. "
            "Does this pattern look related to gender, or like the ordinary scatter of 180 students?"
        ) as t:
            self.play(FadeIn(grid), FadeIn(rows), FadeIn(cols), run_time=1.0)
            t.wait_until("It surveys 180")
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in crowd], lag_ratio=0.004), FadeIn(crowd_name),
                      run_time=1.4)
            t.wait_until("Each student lands")
            moves = []
            for d, k, p in zip(crowd, order, targets):
                moves.append(d.animate.move_to(p).set_color(c[k[1]]))
            self.play(FadeOut(crowd_name), LaggedStart(*moves, lag_ratio=0.012), run_time=t.until("Count the") - 0.2)
            t.wait_until("Count the students")
            groups = {k: VGroup(*[d for d, kk in zip(crowd, order) if kk == k]) for k in cells}
            self.play(*[ReplacementTransform(groups[k], numbers[k]) for k in cells], run_time=1.4)
            t.wait_until("Does this pattern")
            self.play(FadeIn(question, shift=UP * 0.1), run_time=0.8)

    def _die_chart(self, width=7.0, height=3.6):
        ax = kit.axes([0.4, 6.6, 1], [0, 17, 1], width=width, height=height, show_y_axis=False)
        bars = VGroup(*[kit.bars(ax, [f - 0.32, f + 0.32], [h], color=self.color, fill_opacity=0.3)
                        for f, h in zip(range(1, 7), DIE)])
        faces = VGroup(*[kit.math_label(str(f), size=th.SIZE_LABEL, color=th.INK_3).next_to(ax.c2p(f, 0), DOWN, 0.16)
                         for f in range(1, 7)])
        counts = VGroup(*[kit.math_label(str(h), size=th.SIZE_LABEL, color=self.color).next_to(b, UP, buff=0.1)
                          for h, b in zip(DIE, bars)])
        expected = DashedLine(ax.c2p(0.4, 10), ax.c2p(6.6, 10), color=th.INK_3, stroke_width=2.5)
        return ax, bars, faces, counts, expected

    def die_counts(self):
        self.slide("observed-and-expected", "Observed counts against expected counts", book_section="s-the-idea")
        ax, bars, faces, counts, expected = self._die_chart()
        face_name = kit.label("Face", size=th.SIZE_LABEL, color=th.INK_3).next_to(faces, DOWN, buff=0.15)
        e_tag = kit.math_label(r"E = 10", size=th.SIZE_LABEL, color=th.INK_3).next_to(expected, RIGHT, buff=0.15)
        chart = VGroup(ax, bars, faces, counts, expected, e_tag, face_name)
        side = VGroup(
            kit.prose(r"A suspect die, rolled 60 times.", size=th.SIZE_SMALL, width=4.4),
            kit.prose(r"\textbf{Expected count} $E$: what the story predicts. A fair die gives $60/6 = 10$ per face.",
                      size=th.SIZE_SMALL, width=4.4),
            kit.prose(r"\textbf{Observed count} $O$: what you actually counted.", size=th.SIZE_SMALL, width=4.4,
                      color=self.color),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(chart, side).arrange(RIGHT, buff=0.7)
        self.place(row)
        with self.narrate(
            "You suspect a die is loaded, so you roll it 60 times. "
            "If the die is fair, each face should turn up 10 times. That is the expected count. "
            "Your actual rolls, the observed counts, come out 6, 13, 11, 7, 15, and 8. "
            "Some faces land above 10 and some below. "
            "Is that the ordinary wobble of 60 rolls of a fair die, or evidence that the die is not fair?"
        ) as t:
            self.play(Create(ax), FadeIn(faces), FadeIn(face_name), FadeIn(side[0]), run_time=1.0)
            t.wait_until("If the die is fair")
            self.play(Create(expected), FadeIn(e_tag), FadeIn(side[1]), run_time=1.0)
            t.wait_until("Your actual rolls")
            self.play(LaggedStart(*[AnimationGroup(GrowFromEdge(b, DOWN), FadeIn(n))
                                    for b, n in zip(bars, counts)], lag_ratio=0.35),
                      FadeIn(side[2]), run_time=2.6)

    def die_gaps(self):
        self.slide("square-scale-add", "Square each gap, scale it, add them up", book_section="s-the-idea")
        ax, bars, faces, counts, expected = self._die_chart(width=5.6, height=3.0)
        gaps = VGroup(*[Line(ax.c2p(f, 10), ax.c2p(f, h), color=th.BAD, stroke_width=6)
                        for f, h in zip(range(1, 7), DIE)])
        e_tag = kit.math_label(r"E = 10", size=th.SIZE_LABEL, color=th.INK_3).next_to(expected, RIGHT, buff=0.12)
        chart = VGroup(ax, bars, faces, expected, e_tag, gaps)
        f = kit.formula(r"\chi^2 = \sum \frac{(O - E)^2}{E}")
        left = VGroup(f, chart).arrange(DOWN, buff=0.5)
        rows = [[str(i + 1), str(int(o)), f"${int(o - 10)}$", f"{part:.1f}"]
                for i, (o, part) in enumerate(zip(DIE, DIE_PARTS))]
        tab = kit.table(rows, header=["Face", "$O$", "$O-E$", "$(O-E)^2/E$"], align=["c", "r", "r", "r"],
                        row_gap=0.2)
        total = kit.formula(rf"\chi^2 = {CHI_DIE:.1f}", size=th.SIZE_MATH, color=self.color)
        right = VGroup(tab, total).arrange(DOWN, buff=0.4)
        row = VGroup(left, right).arrange(RIGHT, buff=0.9)
        self.place(row)
        body = [VGroup(*tab.cells[r]) for r in range(1, 7)]
        with self.narrate(
            "Pearson's answer measures the gap between observed and expected for every face. "
            "Square each gap, so a shortfall and an excess count the same way. "
            "Divide by the expected count, so a gap of 3 matters more when only a few were expected. "
            "Then add across every face. "
            f"For this die the six pieces add up to {CHI_DIE:.1f}. "
            "A big total disagrees with the story you tested. A small total agrees with it."
        ) as t:
            self.play(Create(ax), FadeIn(bars), FadeIn(faces), Create(expected), FadeIn(e_tag), run_time=1.0)
            self.play(LaggedStart(*[Create(g) for g in gaps], lag_ratio=0.15), run_time=1.2)
            t.wait_until("Square each gap")
            self.play(Write(f), FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=1.2)
            t.wait_until("Then add across")
            self.play(LaggedStart(*[FadeIn(b, shift=RIGHT * 0.1) for b in body], lag_ratio=0.2), run_time=1.6)
            t.wait_until("For this die")
            self.play(Write(total), run_time=0.9)

    def what_is_big(self):
        self.slide("what-counts-as-big", "What counts as a big total", book_section="s-the-idea")
        r = kit.rng(2001)
        sims = []
        for _ in range(3000):
            o = np.bincount(r.integers(0, 6, 60), minlength=6)
            sims.append(float(np.sum((o - 10) ** 2) / 10))
        ax = kit.axes([0, 20, 1], [0, 0.19, 0.05], width=8.0, height=3.4, show_y_axis=False,
                      x_numbers=[0, 5, 10, 15, 20])
        hist = kit.RunningHistogram(ax, np.arange(0, 20.01, 1.0), color=self.colors[1], fill_opacity=0.3)
        dens = kit.density(ax, lambda x: stats.chi2.pdf(x, 5), x_range=[0.01, 20], color=self.color,
                           fill_opacity=0)
        crit = stats.chi2.isf(0.05, 5)
        tail = kit.tail(ax, dens.curve, crit, 20, color=th.BAD, opacity=0.45)
        cut = kit.vline(ax, crit, 0.1, color=th.BAD)
        cut_tag = kit.math_label(f"{CRIT_5:.2f}", size=th.SIZE_LABEL, color=th.BAD).next_to(cut, UP, buff=0.08)
        obs = kit.vline(ax, CHI_DIE, 0.17, color=th.INK, dashed=False)
        obs_tag = kit.math_label(f"{CHI_DIE:.1f}", size=th.SIZE_LABEL, color=th.INK).next_to(obs, UP, buff=0.08)
        name = kit.label("Chi-square totals from 3000 fair dice", size=th.SIZE_LABEL, color=self.colors[1])
        name.next_to(ax, UP, buff=0.35).align_to(ax, LEFT)
        plot = VGroup(ax, hist.bars, dens, tail, cut, cut_tag, obs, obs_tag, name)
        side = VGroup(
            kit.prose(r"Chi-square with $df = 6 - 1 = 5$.", size=th.SIZE_SMALL, color=self.color, width=3.9),
            kit.prose(rf"The top 5\% of fair-die totals lie beyond ${CRIT_5:.2f}$.", size=th.SIZE_SMALL, width=3.9),
            kit.prose(rf"${CHI_DIE:.1f} < {CRIT_5:.2f}$: consistent with a fair die.", size=th.SIZE_SMALL, width=3.9),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "Imagine a fair die rolled 60 times, over and over, and compute the total each time. "
            "The totals pile up into a shape with a long right tail. "
            "That shape is a chi-square distribution, here with 5 degrees of freedom: the number of faces "
            "minus one. "
            f"Only 5 percent of fair dice give a total beyond {CRIT_5:.2f}. "
            f"Our die scored {CHI_DIE:.1f}, well inside the usual range. "
            f"A fair die gives a spread at least this uneven about {round(100 * P_DIE)} times in 100, so these "
            "counts are consistent with a fair die."
        ) as t:
            self.play(Create(ax), FadeIn(name), run_time=0.8)
            self.add(hist.bars)
            t.wait_until("The totals pile up")
            done = 0
            for size in (30, 120, 400, 1000, 1450):
                hist.add(sims[done:done + size])
                done += size
                self.play(hist.update(), run_time=0.7)
            t.wait_until("That shape is")
            self.play(Create(dens.curve), FadeIn(side[0]), run_time=1.2)
            t.wait_until("Only 5 percent")
            self.play(FadeIn(tail), Create(cut), FadeIn(cut_tag), FadeIn(side[1]), run_time=1.0)
            t.wait_until("Our die scored")
            self.play(Create(obs), FadeIn(obs_tag), run_time=0.8)
            t.wait_until("A fair die gives")
            self.play(FadeIn(side[2]), run_time=0.7)

    def two_questions(self):
        self.slide("two-questions", "One statistic, two questions", book_section="s-the-formulas-you-need")
        gof = kit.callout(
            "definition",
            VGroup(
                kit.prose(r"Does one variable follow stated probabilities $p_1,\dots,p_k$?", size=th.SIZE_SMALL,
                          width=5.2),
                kit.formula(r"E_i = np_i"),
                kit.formula(r"df = k - 1", size=th.SIZE_MATH_SMALL),
            ).arrange(DOWN, buff=0.3, aligned_edge=LEFT),
            self.tier, title="Goodness of fit", width=6.0,
        )
        ind = kit.callout(
            "definition",
            VGroup(
                kit.prose(r"Are two labels related? Row totals $R_i$, column totals $C_j$, grand total $n$.",
                          size=th.SIZE_SMALL, width=5.2),
                kit.formula(r"E_{ij} = \frac{R_i C_j}{n}"),
                kit.formula(r"df = (r-1)(c-1)", size=th.SIZE_MATH_SMALL),
            ).arrange(DOWN, buff=0.3, aligned_edge=LEFT),
            self.tier, title="Test of independence", width=6.0,
        )
        pair = VGroup(gof, ind).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        rule = kit.callout("warning", r"Every expected count should be at least 5. Below that, the chi-square "
                                      r"distribution stops describing the statistic well.",
                           self.tier, width=12.4, size=th.SIZE_SMALL)
        col = VGroup(pair, rule).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "The same statistic answers two different questions. "
            "In a goodness of fit test, one variable is checked against stated probabilities. "
            "The expected count in category i is n times p i, with k minus 1 degrees of freedom. "
            "In a test of independence, each person carries two labels. "
            "If the labels are unrelated, a cell's expected count is its row total times its column total, "
            "over the grand total. "
            "The degrees of freedom are r minus 1 times c minus 1. "
            "Both tests need every expected count to be at least 5."
        ) as t:
            t.wait_until("In a goodness")
            self.play(FadeIn(gof, shift=UP * 0.1), run_time=0.9)
            t.wait_until("In a test of independence")
            self.play(FadeIn(ind, shift=UP * 0.1), run_time=0.9)
            t.wait_until("Both tests need")
            self.play(FadeIn(rule, shift=UP * 0.1), run_time=0.8)

    def _observed_table(self):
        rows = [[s, str(a), str(b), str(rt)] for s, (a, b), rt in zip(STREAMS, TABLE, ROW_TOTALS)]
        rows.append([r"\textit{Total}", "90", "90", "180"])
        return kit.table(rows, header=["Stream", "Boys", "Girls", "Total"], align=["l", "r", "r", "r"])

    def expected_counts(self):
        self.slide("expected-counts", "Expected counts come from the totals", book_section="s-a-worked-example")
        obs = self._observed_table()
        obs_name = kit.label("Observed", size=th.SIZE_LABEL, color=th.INK_3, weight=SEMIBOLD)
        exp_rows = [[s, f"{a:g}", f"{b:g}"] for s, (a, b) in zip(STREAMS, EXPECTED)]
        exp = kit.table(exp_rows, header=["Stream", "Boys", "Girls"], align=["l", "r", "r"])
        exp_name = kit.label("Expected if unrelated", size=th.SIZE_LABEL, color=self.color, weight=SEMIBOLD)
        for rr in exp.cells[1:]:
            for cell in rr[1:]:
                cell.set_color(self.color)
        left = VGroup(obs_name, obs).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        right = VGroup(exp_name, exp).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        tables = VGroup(left, right).arrange(RIGHT, buff=1.0, aligned_edge=UP)
        calc = kit.formula(r"E_{\text{Science, Boys}} = \frac{60 \times 90}{180} = 30", size=th.SIZE_MATH_SMALL)
        check = kit.prose(r"Every expected count is above 5, so the test can be trusted.", size=th.SIZE_SMALL,
                          color=th.INK_3, width=None)
        col = VGroup(tables, calc, check).arrange(DOWN, buff=0.5)
        self.place(col)
        m_row = kit.mark(obs.cells[1][3])
        m_col = kit.mark(obs.cells[4][1])
        m_all = kit.mark(obs.cells[4][3])
        first = exp.cells[1][1]
        rest = [c for rr in exp.cells[1:] for c in rr[1:] if c is not first]
        with self.narrate(
            "If stream and gender had nothing to do with each other, the totals alone tell you what to expect. "
            "Science has 60 students, and half of all 180 students are boys. "
            "So you expect 60 times 90, over 180, which is 30 boys in Science. "
            "The same recipe fills every cell: 30 and 30, 32.5 and 32.5, then 27.5 and 27.5. "
            "Every expected count is above 5, so the test can be trusted."
        ) as t:
            self.play(FadeIn(obs_name), FadeIn(obs), run_time=1.0)
            t.wait_until("If stream and gender")
            self.play(FadeIn(exp_name), FadeIn(exp.rules), FadeIn(VGroup(*exp.cells[0])),
                      *[FadeIn(rr[0]) for rr in exp.cells[1:]], run_time=0.9)
            t.wait_until("Science has 60")
            self.play(FadeIn(m_row), FadeIn(m_col), FadeIn(m_all), run_time=0.8)
            t.wait_until("So you expect")
            self.play(Write(calc), run_time=1.2)
            self.play(FadeIn(first, scale=1.2), run_time=0.5)
            t.wait_until("The same recipe")
            self.play(LaggedStart(*[FadeIn(c, scale=1.2) for c in rest], lag_ratio=0.25), run_time=2.0)
            t.wait_until("Every expected count")
            self.play(FadeIn(check), run_time=0.7)

    def contributions(self):
        self.slide("cell-by-cell", "Six gaps, one total", book_section="s-a-worked-example")
        names = [f"{s}, {g}" for s in STREAMS for g in ("boys", "girls")]
        obs = [v for rr in TABLE for v in rr]
        exp = [v for rr in EXPECTED for v in rr]
        con = [v for rr in CONTRIB for v in rr]
        rows = [[n, str(o), f"{e:g}", f"{cv:.2f}"] for n, o, e, cv in zip(names, obs, exp, con)]
        tab = kit.table(rows, header=["Cell", "$O$", "$E$", "$(O-E)^2/E$"], align=["l", "r", "r", "r"],
                        row_gap=0.22)
        barsg = VGroup()
        for r_i, cv in enumerate(con, start=1):
            y = tab.cells[r_i][3].get_center()[1]
            b = Rectangle(width=max(cv * 0.75, 0.04), height=0.3, fill_color=th.BAD if cv > 1 else th.INK_4,
                          fill_opacity=0.55, stroke_width=0)
            b.move_to([tab.get_right()[0] + 0.45 + b.width / 2, y, 0])
            barsg.add(b)
        pieces = " + ".join(f"{v:.2f}" for v in CONTRIB.ravel())
        total = kit.formula(rf"\chi^2 = {pieces}", rf"= {CHI_TABLE:.2f}", size=th.SIZE_MATH_SMALL)
        total[1].set_color(self.color)
        col = VGroup(VGroup(tab, barsg), total).arrange(DOWN, buff=0.45)
        self.place(col)
        body = [VGroup(*tab.cells[r]) for r in range(1, 7)]
        with self.narrate(
            "Now measure each gap. "
            f"In Science, 40 boys against 30 expected gives 10 squared over 30, which is {CONTRIB[0, 0]:.2f}. "
            f"The 20 girls against 30 expected gives the same {CONTRIB[0, 1]:.2f}. "
            f"Commerce sits close to its expected counts, and adds only {CONTRIB[1, 0]:.2f} per cell. "
            f"Arts gives {CONTRIB[2, 0]:.2f} per cell. "
            f"Add the six pieces, and the chi-square statistic is {CHI_TABLE:.2f}."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.7)
            cues = ["In Science", "The 20 girls", "Commerce sits", "Commerce sits", "Arts gives", "Arts gives"]
            for i, cue in enumerate(cues):
                if i in (0, 1, 2, 4):
                    t.wait_until(cue)
                self.play(FadeIn(body[i], shift=RIGHT * 0.1), GrowFromEdge(barsg[i], LEFT), run_time=0.6)
            t.wait_until("Add the six")
            self.play(Write(total), run_time=1.4)

    def verdict(self):
        self.slide("verdict", "Too far from independence to blame on chance", book_section="s-a-worked-example")
        ax = kit.axes([0, 14, 1], [0, 0.52, 0.1], width=7.4, height=3.4, show_y_axis=False,
                      x_numbers=[0, 2, 4, 6, 8, 10, 12, 14])
        dens = kit.density(ax, lambda x: stats.chi2.pdf(x, 2), x_range=[0.0, 14], color=self.color,
                           fill_opacity=0.12)
        crit = stats.chi2.isf(0.05, 2)
        tail = kit.tail(ax, dens.curve, crit, 14, color=th.BAD, opacity=0.5)
        cut = kit.vline(ax, crit, 0.2, color=th.BAD)
        cut_tag = kit.math_label(f"{CRIT_2:.2f}", size=th.SIZE_LABEL, color=th.BAD).next_to(cut, UP, buff=0.08)
        obs = kit.vline(ax, CHI_TABLE, 0.2, color=th.INK, dashed=False)
        obs_tag = kit.math_label(f"{CHI_TABLE:.2f}", size=th.SIZE_LABEL, color=th.INK).next_to(obs, UP, buff=0.08)
        plot = VGroup(ax, dens, tail, cut, cut_tag, obs, obs_tag)
        side = VGroup(
            kit.formula(r"df = (3-1)(2-1) = 2", size=th.SIZE_MATH_SMALL),
            kit.prose(rf"5\% cutoff: ${CRIT_2:.2f}$.", size=th.SIZE_SMALL, color=th.BAD, width=4.4),
            kit.prose(rf"${CHI_TABLE:.2f} > {CRIT_2:.2f}$", size=th.SIZE_SMALL, width=4.4),
            kit.prose(r"Stream choice and gender look related in this sample.", size=th.SIZE_SMALL,
                      color=self.color, width=4.4),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.7)
        self.place(row)
        with self.narrate(
            "The table has 3 rows and 2 columns, so the degrees of freedom are 3 minus 1, times 2 minus 1, "
            "which is 2. "
            f"A chi-square table gives a 5 percent cutoff of {CRIT_2:.2f} at 2 degrees of freedom. "
            f"Our statistic, {CHI_TABLE:.2f}, lies far beyond it. "
            "The gap between observed and expected counts is too large to blame on chance. "
            "Stream choice and gender look related in this sample."
        ) as t:
            self.play(Create(ax), FadeIn(dens), FadeIn(side[0]), run_time=1.0)
            t.wait_until("A chi-square table")
            self.play(FadeIn(tail), Create(cut), FadeIn(cut_tag), FadeIn(side[1]), run_time=1.0)
            t.wait_until("Our statistic")
            self.play(Create(obs), FadeIn(obs_tag), FadeIn(side[2]), run_time=0.9)
            t.wait_until("Stream choice")
            self.play(FadeIn(side[3]), run_time=0.8)

    def degrees_of_freedom(self):
        self.slide("why-r-1-c-1", "Why the degrees of freedom are (r − 1)(c − 1)",
                   book_section="s-the-formulas-you-need")
        bw, bh, gap = 1.9, 1.0, 0.16
        cells = {}
        grid = VGroup()
        for i in range(3):
            for j in range(2):
                r = _box(bw, bh)
                r.move_to([j * (bw + gap), -i * (bh + gap), 0])
                cells[(i, j)] = r
                grid.add(r)
        rows = VGroup(*[kit.label(s, size=th.SIZE_SMALL, color=th.INK_2).next_to(cells[(i, 0)], LEFT, buff=0.3)
                        for i, s in enumerate(STREAMS)])
        cols = VGroup(*[kit.label(s, size=th.SIZE_SMALL, color=th.INK_2).next_to(cells[(0, j)], UP, buff=0.2)
                        for j, s in enumerate(["Boys", "Girls"])])
        cols[1].align_to(cols[0], UP)
        rtot = VGroup(*[kit.label(str(v), size=th.SIZE_SMALL, color=th.INK_3, weight=SEMIBOLD)
                        .next_to(cells[(i, 1)], RIGHT, buff=0.4) for i, v in enumerate(ROW_TOTALS)])
        ctot = VGroup(*[kit.label("90", size=th.SIZE_SMALL, color=th.INK_3, weight=SEMIBOLD)
                        .next_to(cells[(2, j)], DOWN, buff=0.3) for j in range(2)])
        tot_name = kit.label("totals, fixed", size=th.SIZE_LABEL, color=th.INK_4)
        tot_name.next_to(ctot, RIGHT, buff=0.45).align_to(ctot, DOWN)
        board = VGroup(grid, rows, cols, rtot, ctot, tot_name)
        free = {(0, 0), (1, 0)}

        def val(k):
            color = self.color if k in free else th.INK_3
            return kit.label(str(TABLE[k[0]][k[1]]), size=th.SIZE_HEADING - 4, color=color, weight=SEMIBOLD)

        key = VGroup(
            kit.pill("free", self.color),
            kit.pill("forced by the totals", th.INK_3, filled=False),
        ).arrange(RIGHT, buff=0.3)
        f = kit.formula(r"df = (3-1)(2-1) = 2", size=th.SIZE_MATH_SMALL)
        note = kit.prose(r"Two cells are free to vary. The totals force the other four.", size=th.SIZE_SMALL,
                         color=th.INK_3, width=4.6)
        side = VGroup(key, f, note).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(board, side).arrange(RIGHT, buff=0.9)
        self.place(row)
        vals = {k: val(k).move_to(cells[k]) for k in cells}
        with self.narrate(
            "Why not 6 degrees of freedom, one per cell? "
            "Every expected count is built from the totals, so the totals are fixed. "
            "Choose the Science boys freely: say 40. The row total of 60 then forces 20 girls. "
            "Choose the Commerce boys: 30. Its row total forces 35 girls. "
            "Now the Boys column must add to 90, which forces 20 boys in Arts, and the Arts row forces 35 girls. "
            "Only two cells were ever free: 3 minus 1, times 2 minus 1."
        ) as t:
            self.play(FadeIn(grid), FadeIn(rows), FadeIn(cols), run_time=0.8)
            t.wait_until("Every expected count")
            self.play(FadeIn(rtot), FadeIn(ctot), FadeIn(tot_name), run_time=0.8)
            t.wait_until("Choose the Science")
            self.play(FadeIn(key[0]), FadeIn(vals[(0, 0)], scale=1.3), run_time=0.7)
            self.play(FadeIn(key[1]), FadeIn(vals[(0, 1)], scale=1.3), Indicate(rtot[0], color=th.INK),
                      run_time=0.9)
            t.wait_until("Choose the Commerce")
            self.play(FadeIn(vals[(1, 0)], scale=1.3), run_time=0.6)
            self.play(FadeIn(vals[(1, 1)], scale=1.3), Indicate(rtot[1], color=th.INK), run_time=0.9)
            t.wait_until("Now the Boys")
            self.play(FadeIn(vals[(2, 0)], scale=1.3), Indicate(ctot[0], color=th.INK), run_time=0.9)
            self.play(FadeIn(vals[(2, 1)], scale=1.3), Indicate(rtot[2], color=th.INK), run_time=0.9)
            t.wait_until("Only two cells")
            self.play(Write(f), FadeIn(note), run_time=1.2)

    def mistakes(self):
        self.slide("mistakes", "Common mistakes", book_section="s-common-mistakes")
        items = kit.bullets(
            [
                r"Plugging percentages into $(O-E)^2/E$. The formula needs actual counts.",
                r"Skipping the rule that every expected count is at least 5.",
                r"Reading a significant result as proof that one label causes the other.",
                r"Using $rc$ cells, or forgetting to subtract 1 from $k$, for the degrees of freedom.",
                r"Reading ``not independent'' as saying which group has the higher rate. Read that off the table.",
            ],
            size=th.SIZE_SMALL,
            width=12.4,
            marker_color=th.BAD,
            buff=0.34,
        )
        self.place(items, "top-left")
        with self.narrate(
            "The first is working with percentages. The formula needs actual counts. "
            "The second is skipping the rule that every expected count should be at least 5. "
            "The third is reading a significant result as proof of cause. The test says stream and gender are "
            "related in this sample, not which one causes the other. "
            "The fourth is getting the degrees of freedom wrong: using the number of cells, or forgetting to subtract 1. "
            "The fifth is reading the verdict as saying which group has the higher rate. Read that off the table."
        ) as t:
            for row, cue in zip(items, ["The first", "The second", "The third", "The fourth", "The fifth"]):
                t.wait_until(cue)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.6)
