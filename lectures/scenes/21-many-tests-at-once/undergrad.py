"""Chapter 21, undergraduate tier: FWER, Bonferroni, Holm, and the FDR.

Teaches from content/chapters/21-many-tests-at-once/undergrad.md.
Numbers (checked with numpy and scipy):

- 1 - 0.95^13 = 0.487, 1 - 0.95^14 = 0.512, 1 - 0.95^20 = 0.642.
- Sidak at alpha = 0.10, m = 8: 1 - 0.9^(1/8) = 0.01308 against
  0.10/8 = 0.0125.
- Holm thresholds 0.10/(8 - k + 1): 0.0125, 0.0143, 0.0167, 0.02, 0.025,
  0.0333, 0.05, 0.10. BH thresholds (k/8)(0.10): 0.0125, 0.025, 0.0375,
  0.05, 0.0625, 0.075, 0.0875, 0.10.
- Worked example p-values 0.001, 0.004, 0.012, 0.018, 0.04, 0.06, 0.20,
  0.50 at 0.10: Bonferroni keeps 3, Holm 4, BH 6.
- One batch of m = 200 one-sided z-tests, 20 with mean 3 and 180 null
  (seed 2103), level 0.10: Bonferroni rejects 4 (0 false); BH rejects 19
  (4 false). Over 4000 batches (seed 2104): Bonferroni FWER 0.088, mean 7.8
  rejections; BH FDR 0.091 against (m0/m)q = 0.09, mean 16.0 rejections.
- Forking paths: null two-group data, 30 per group, four analyses (outcome
  A, a second outcome B correlated 0.5 with A, their sum, and A in the
  first 15 of each group), smallest p-value reported; 20000 datasets (seed
  2105): 12.9% fall below 0.05, against 5.1% for one pre-chosen analysis.
"""

from manim import *
from scipy import stats

import kit
from kit import theme as th
from kit.narration import split_sentences, spoken

P_WORKED = [0.001, 0.004, 0.012, 0.018, 0.04, 0.06, 0.20, 0.50]
Q = 0.10


def _bh_count(p, q):
    m = len(p)
    ok = np.nonzero(np.sort(p) <= np.arange(1, m + 1) / m * q)[0]
    return 0 if len(ok) == 0 else int(ok.max()) + 1


class Lecture(kit.Lecture):
    def narrate(self, text, say=None, **kwargs):
        # The voice has no rule for the Czech name; spell it as it sounds. Lowercase, so that a
        # sentence starting with the name splits the same way as the caption, which does not split there.
        if say is None and "Šidák" in text:
            say = " ".join(spoken(s).replace("Šidák", "sheedock") for s in split_sentences(text))
        return super().narrate(text, say=say, **kwargs)

    def construct(self):
        self.title_slide(
            narration="Many tests at once, with guarantees. What breaks when you run a thousand tests?"
        )
        self.recap()
        self.fwer()
        self.bonferroni()
        self.sidak()
        self.holm()
        self.fdr()
        self.bh()
        self.choice()
        self.forking_paths()
        self.assumptions()
        self.worked_fwer()
        self.worked_bh()
        self.closing_slide(
            [
                r"FWER $= P(V \ge 1)$. Bonferroni and Holm control it under any dependence.",
                r"Šidák is a little sharper, but needs independence.",
                r"FDR $= \mathbb{E}[V/\max(R,1)]$. BH: largest $k$ with $p_{(k)} \le kq/m$.",
                r"Pick the error rate the cost of a false claim calls for.",
            ],
            narration=(
                "Here is what to keep. The family-wise error rate is the chance of any false rejection, and "
                "Bonferroni and Holm control it whatever the dependence, by Boole's inequality. "
                "The Šidák level is slightly looser, and needs independence. "
                "The false discovery rate is the expected share of false rejections, and Benjamini-Hochberg "
                "controls it by comparing sorted p-values with a rising line. "
                "Which one you want depends on what a single false claim costs. "
                "The next chapter turns from testing one difference at a time to describing a whole relationship "
                "with a model."
            ),
            stepping_up=(
                "The postgraduate lecture proves the Benjamini-Hochberg bound, handles dependence, reads the "
                "FDR as a posterior probability, and tests hypotheses chosen by the data."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def recap(self):
        self.slide("recap", "Honest tests, a dishonest batch", book_section="s-what-you-already-know")
        ax = kit.axes([0, 40, 5], [0, 1, 0.25], width=6.2, height=3.6, x_numbers=[0, 10, 20, 30, 40],
                      y_numbers=[0, 1], x_label="m")
        ax.add(kit.math_label("0.5", size=th.SIZE_LABEL - 2, color=th.INK_3).next_to(ax.c2p(0, 0.5), LEFT, buff=0.14))
        curve = ax.plot(lambda m: 1 - 0.95 ** m, x_range=[1, 40, 0.5], color=self.color, stroke_width=th.STROKE_CURVE)
        half = DashedLine(ax.c2p(0, 0.5), ax.c2p(40, 0.5), color=th.INK_4, stroke_width=2)
        p14 = Dot(ax.c2p(14, 1 - 0.95 ** 14), radius=0.08, color=self.colors[1])
        p20 = Dot(ax.c2p(20, 1 - 0.95 ** 20), radius=0.08, color=th.BAD)
        t14 = kit.math_label(r"m = 14:\ 0.51", size=th.SIZE_LABEL, color=self.colors[1]).next_to(p14, DR, buff=0.1)
        t20 = kit.math_label(r"m = 20:\ 0.64", size=th.SIZE_LABEL, color=th.BAD).next_to(p20, UL, buff=0.1)
        name = kit.math_label(r"1 - (1 - 0.05)^m", size=th.SIZE_LABEL, color=self.color).move_to(ax.c2p(31, 0.68))
        plot = VGroup(ax, half, curve, p14, p20, t14, t20, name)
        tools = kit.bullets(
            [
                r"A level-$\alpha$ test rejects a true null with probability at most $\alpha$.",
                r"Under a simple true null, a continuous p-value is $\mathrm{Uniform}(0,1)$.",
                r"Boole: $P\big(\bigcup_i A_i\big) \le \sum_i P(A_i)$, for any events.",
            ],
            size=th.SIZE_SMALL, width=5.6, buff=0.3,
        )
        row = VGroup(plot, tools).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "The school tier showed that m independent tests, each honest on its own, make a batch that is not. "
            "With no true effects anywhere, the chance of at least one false alarm passes a half at 14 tests, "
            "and reaches 64 percent at 20. "
            "This lecture names that guarantee, proves the fix, and adds a second target. "
            "Three facts carry it: a level alpha test, a uniform p-value under the null, and Boole's inequality."
        ) as t:
            self.play(Create(ax), Create(half), run_time=0.8)
            t.wait_until("With no true effects")
            self.play(Create(curve), FadeIn(name), run_time=1.4)
            self.play(FadeIn(p14), FadeIn(t14), run_time=0.5)
            self.play(FadeIn(p20), FadeIn(t20), run_time=0.5)
            t.wait_until("Three facts")
            self.play(LaggedStart(*[FadeIn(r_, shift=RIGHT * 0.15) for r_ in tools], lag_ratio=0.4), run_time=1.6)

    def fwer(self):
        self.slide("fwer", "The family-wise error rate", book_section="s-the-family-wise-error-rate")
        tab = kit.table(
            [[r"true null ($m_0$)", "correct", r"$V$ false rejections"], ["false null", "missed",
                                                                          r"true discoveries"],
             [r"\textit{total}", r"$m - R$", r"$R$ rejections"]],
            header=["", "not rejected", "rejected"], align=["l", "c", "c"], size=th.SIZE_SMALL, row_gap=0.3,
        )
        defn = kit.callout("definition", kit.formula(r"\text{FWER} = P(V \ge 1) = P(\text{at least one true } H_i "
                                                     r"\text{ rejected})", size=th.SIZE_MATH_SMALL),
                           self.tier, width=11.6)
        note = kit.prose(r"With no correction, $m$ independent level-$\alpha$ tests and every null true: "
                         r"$\text{FWER} = 1 - (1-\alpha)^m \to 1$.", size=th.SIZE_SMALL, color=th.INK_3, width=11.6)
        col = VGroup(tab, defn, note).arrange(DOWN, buff=0.5)
        self.place(col)
        mark_v = kit.mark(tab.cells[1][2], color=th.tint(th.BAD, 0.2))
        with self.narrate(
            "Suppose you test m null hypotheses, of which m nought are actually true. "
            "Sort the outcomes into a table. "
            "V counts the true nulls you rejected: the false rejections. "
            "R counts all your rejections. "
            "The family-wise error rate is the probability that V is at least one, that any true null is "
            "rejected. "
            "The school tier's formula, one minus one minus alpha to the m, is exactly this rate for m "
            "independent uncorrected tests with every null true, and it climbs to one."
        ) as t:
            t.wait_until("Sort the outcomes")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), *[FadeIn(r_[0]) for r_ in tab.cells[1:]],
                      *[FadeIn(r_[1]) for r_ in tab.cells[1:]], run_time=0.8)
            t.wait_until("V counts")
            self.play(FadeIn(mark_v), FadeIn(tab.cells[1][2]), FadeIn(tab.cells[2][2]), run_time=0.7)
            t.wait_until("R counts")
            self.play(FadeIn(tab.cells[3][2]), run_time=0.6)
            t.wait_until("The family-wise")
            self.play(FadeIn(defn, shift=UP * 0.1), run_time=0.8)
            t.wait_until("The school tier's")
            self.play(FadeIn(note), run_time=0.7)

    def bonferroni(self):
        self.slide("bonferroni", "Bonferroni needs only Boole's inequality",
                   book_section="s-bonferroni-and-why-independence-is-not-required")
        cols = [self.color, self.colors[1], self.colors[2]]
        centres = [np.array([-0.55, 0.3, 0]), np.array([0.55, 0.3, 0]), np.array([0, -0.6, 0])]
        circles = VGroup(*[Circle(radius=0.95, color=c, stroke_width=3, fill_color=c, fill_opacity=0.18)
                           .move_to(p) for c, p in zip(cols, centres)])
        names = VGroup(*[kit.math_label(rf"A_{i + 1}", size=th.SIZE_LABEL, color=c)
                         .move_to(p + d) for i, (c, p, d) in enumerate(zip(cols, centres,
                                                                          [UL * 0.55, UR * 0.55, DOWN * 0.6]))])
        venn = VGroup(circles, names)
        apart = VGroup(*[Circle(radius=0.95, color=c, stroke_width=3, fill_color=c, fill_opacity=0.18)
                         for c in cols]).arrange(RIGHT, buff=0.25)
        plus = VGroup(*[kit.math_label("+", size=th.SIZE_BODY, color=th.INK_3) for _ in range(2)])
        geq = kit.math_label(r"\le", size=th.SIZE_MATH, color=th.INK)
        top = VGroup(venn, geq, apart).arrange(RIGHT, buff=0.5)
        for i in range(2):
            plus[i].move_to((apart[i].get_right() + apart[i + 1].get_left()) / 2)
        d = kit.Derivation(
            [
                r"\text{FWER} &= P\Big(\bigcup_{i \in \text{true}} A_i\Big)",
                r"&\le \sum_{i \in \text{true}} P(A_i) \le m_0 \cdot \frac{\alpha}{m} \le \alpha",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        cap = kit.prose(r"$A_i$: true null $H_i$ rejected, which has probability at most $\alpha/m$ whatever the "
                        r"other tests do.", size=th.SIZE_SMALL, color=th.INK_3, width=6.0)
        low = VGroup(d, cap).arrange(RIGHT, buff=0.6)
        col = VGroup(VGroup(top, plus), low).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.narrate(
            "Test each hypothesis at alpha over m. "
            "Let A i be the event that true null i is rejected; each has probability at most alpha over m, "
            "whatever the other tests do. "
            "The family-wise error is the probability of the union of these events. "
            "Boole's inequality bounds a union by the sum of its parts, because the sum counts every overlap "
            "at least once. "
            "Add up at most m of them, each at most alpha over m, and the total is at most alpha. "
            "No step asked how the tests depend on each other, which is Bonferroni's whole appeal. "
            "The price is power: every test is harder to pass."
        ) as t:
            t.wait_until("Let A i be")
            self.play(FadeIn(cap), run_time=0.6)
            t.wait_until("The family-wise error")
            self.play(LaggedStart(*[DrawBorderThenFill(c) for c in circles], lag_ratio=0.3), FadeIn(names),
                      d.show(0), run_time=1.6)
            t.wait_until("Boole's inequality")
            self.play(FadeIn(geq), *[TransformFromCopy(a, b) for a, b in zip(circles, apart)], FadeIn(plus),
                      run_time=1.6)
            t.wait_until("Add up at most")
            self.play(d.show(1), run_time=1.0)

    def sidak(self):
        self.slide("sidak", "Šidák: a little sharper, under independence",
                   book_section="s-id-k-s-sharper-bound-under-independence")
        f = kit.formula(r"1 - (1 - \alpha^*)^m = \alpha", r"\quad\Longrightarrow\quad",
                        r"\alpha^* = 1 - (1-\alpha)^{1/m}")
        f[2].set_color(self.color)
        ax = kit.axes([0, 40, 5], [0.98, 1.06, 0.02], width=6.0, height=3.0, x_numbers=[0, 10, 20, 30, 40],
                      x_label="m")
        for v in (1.0, 1.02, 1.04, 1.06):
            ax.add(kit.math_label(f"{v:.2f}", size=th.SIZE_LABEL - 2, color=th.INK_3)
                   .next_to(ax.c2p(0, v), LEFT, buff=0.14))
        ratio = ax.plot(lambda v: (1 - 0.9 ** (1 / v)) / (0.1 / v), x_range=[1, 40, 0.25], color=self.color,
                        stroke_width=th.STROKE_CURVE)
        one = DashedLine(ax.c2p(0, 1), ax.c2p(40, 1), color=th.INK_4, stroke_width=2)
        lab = kit.math_label(r"\alpha^*_{\text{\v{S}id\'ak}} \big/ (\alpha/m),\ \alpha = 0.10", size=th.SIZE_LABEL,
                             color=self.color).next_to(ax, UP, buff=0.15)
        plot = VGroup(ax, one, ratio, lab)
        side = VGroup(
            kit.prose(r"$m = 8$, $\alpha = 0.10$:", size=th.SIZE_SMALL, width=4.8),
            kit.formula(r"\alpha/m = 0.0125", size=th.SIZE_MATH_SMALL),
            kit.formula(r"1 - 0.9^{1/8} = 0.01308", size=th.SIZE_MATH_SMALL, color=self.color),
            kit.prose(r"Always at least as large, so at least as powerful. Correlation in the wrong direction "
                      r"breaks the guarantee.", size=th.SIZE_SMALL, color=th.INK_3, width=4.8),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.7)
        col = VGroup(f, row).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "When the tests really are independent, you can solve for the per-test level exactly. "
            "Setting one minus one minus alpha star to the m equal to alpha gives Šidák's level. "
            "It is always at least alpha over m, but only slightly: the curve shows the ratio, which never "
            "rises more than about 5 percent above one. "
            "With 8 tests at alpha 0.10, Šidák allows 0.01308 against Bonferroni's 0.0125. "
            "The gain is small, and the price is real: the identity behind it needs independence."
        ) as t:
            t.wait_until("Setting one minus")
            self.play(Write(f), run_time=1.4)
            t.wait_until("It is always")
            self.play(Create(ax), Create(one), run_time=0.6)
            self.play(Create(ratio), FadeIn(lab), run_time=1.2)
            t.wait_until("With 8 tests")
            self.play(FadeIn(side[0]), Write(side[1]), run_time=0.8)
            self.play(Write(side[2]), run_time=0.8)
            t.wait_until("The gain is small")
            self.play(FadeIn(side[3]), run_time=0.7)

    def _rank_plot(self, ylo=-3.3, yhi=0.0, width=7.0, height=4.0, ranks=8, ticks=(0.001, 0.01, 0.1, 1.0),
                   numbered=None):
        """Axes with rank across and log10(p) up, shifted so the baseline sits at the bottom.

        The y-axis is drawn here, not by the kit, so its ticks sit on the log-scale values.
        """
        span = yhi - ylo
        numbered = list(range(1, ranks + 1)) if numbered is None else numbered
        ax = kit.axes([0, ranks + 1, 1], [0, span, 1], width=width, height=height, x_numbers=numbered,
                      x_label="k", show_y_axis=False)
        for v in ticks:
            yy = np.log10(v) - ylo
            ax.add(Line(ax.c2p(0, yy), ax.c2p(ranks + 1, yy), color=th.RULE, stroke_width=th.STROKE_HAIRLINE))
            ax.add(kit.math_label(f"{v:g}", size=th.SIZE_LABEL - 2, color=th.INK_3)
                   .next_to(ax.c2p(0, yy), LEFT, buff=0.12))

        def y(p):
            return np.log10(p) - ylo
        return ax, y

    def holm(self):
        self.slide("holm", "Holm: a threshold that relaxes as you go", book_section="s-holm-s-step-down-procedure")
        m = 8
        ax, y = self._rank_plot(ylo=-2.2, yhi=-0.8, ticks=(0.01, 0.1))
        bonf = DashedLine(ax.c2p(0.5, y(Q / m)), ax.c2p(m + 0.5, y(Q / m)), color=th.INK_3, stroke_width=3)
        steps = VGroup()
        for k in range(1, m + 1):
            v = Q / (m - k + 1)
            steps.add(Line(ax.c2p(k - 0.5, y(v)), ax.c2p(k + 0.5, y(v)), color=self.color, stroke_width=5))
        key = kit.legend([(r"\text{Holm: } \alpha/(m-k+1)", self.color), (r"\text{Bonferroni: } \alpha/m", th.INK_3)])
        key.move_to(ax.c2p(3.0, y(0.11)))
        plot = VGroup(ax, bonf, steps, key)
        rule = VGroup(
            kit.prose(r"Sort $p_{(1)} \le \dots \le p_{(m)}$. Find the first $k$ with", size=th.SIZE_SMALL,
                      width=5.0),
            kit.formula(r"p_{(k)} > \frac{\alpha}{m-k+1}", size=th.SIZE_MATH_SMALL),
            kit.prose(r"and reject $H_{(1)},\dots,H_{(k-1)}$.", size=th.SIZE_SMALL, width=5.0),
            kit.prose(r"Never stricter than $\alpha/m$, so Holm rejects everything Bonferroni does. Its proof "
                      r"chains the same union bound: no independence needed.", size=th.SIZE_SMALL, color=th.INK_3,
                      width=5.0),
        ).arrange(DOWN, buff=0.32, aligned_edge=LEFT)
        row = VGroup(plot, rule).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "Bonferroni compares every p-value with the same bar. "
            "Holm's procedure sorts the p-values and walks down the list. "
            "The smallest faces alpha over m, the next alpha over m minus 1, then alpha over m minus 2, and so "
            "on, up to alpha itself. "
            "Stop at the first p-value that fails its bar, and reject everything before it. "
            "Each bar is at least Bonferroni's, so Holm rejects a superset of what Bonferroni rejects. "
            "Its proof chains the same union bound step by step, so it needs no independence either."
        ) as t:
            self.play(Create(ax), Create(bonf), run_time=0.8)
            t.wait_until("Holm's procedure")
            self.play(FadeIn(rule[0]), run_time=0.6)
            t.wait_until("The smallest faces")
            self.play(LaggedStart(*[Create(s_) for s_ in steps], lag_ratio=0.3), FadeIn(key), run_time=2.4)
            t.wait_until("Stop at the first")
            self.play(Write(rule[1]), FadeIn(rule[2]), run_time=1.0)
            t.wait_until("Each bar is")
            self.play(FadeIn(rule[3]), run_time=0.7)

    def fdr(self):
        self.slide("fdr", "A different question: what share of discoveries are false?",
                   book_section="s-the-false-discovery-rate-and-benjamini-hochberg")
        r = kit.rng(2106)
        found = VGroup(*[RoundedRectangle(width=0.5, height=0.5, corner_radius=0.08, stroke_width=0,
                                          fill_color=self.color, fill_opacity=0.75) for _ in range(20)])
        found.arrange_in_grid(rows=2, cols=10, buff=0.15)
        bad = [int(i) for i in r.choice(20, size=2, replace=False)]
        cap = kit.prose(r"$R = 20$ rejections. $V = 2$ of them are true nulls: a false discovery proportion of "
                        r"$2/20 = 0.1$.", size=th.SIZE_SMALL, color=th.INK_2, width=11.6)
        defn = kit.callout("definition", kit.formula(r"\text{FDR} = \mathbb{E}\left[\frac{V}{\max(R, 1)}\right]",
                                                     size=th.SIZE_MATH_SMALL), self.tier, width=11.6)
        sub = kit.prose(r"FWER guards against any false rejection. FDR lets some through and bounds their "
                        r"expected share, which suits a batch where real effects are expected.", size=th.SIZE_SMALL,
                        color=th.INK_3, width=11.6)
        col = VGroup(found, cap, defn, sub).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "The family-wise error rate asks for no false rejections at all. "
            "A large batch where real effects are expected suits a different question: of the hypotheses "
            "rejected, what fraction were false? "
            "Say you make 20 rejections and 2 of them are true nulls. "
            "The false discovery proportion is 2 over 20. "
            "The false discovery rate is its expected value, with the max of R and one in the denominator so "
            "that no rejections counts as no error."
        ) as t:
            t.wait_until("Say you make 20")
            self.play(LaggedStart(*[FadeIn(b, scale=0.7) for b in found], lag_ratio=0.04), run_time=1.0)
            self.play(*[found[i].animate.set_fill(th.BAD) for i in bad], run_time=0.6)
            t.wait_until("The false discovery proportion")
            self.play(FadeIn(cap), run_time=0.6)
            t.wait_until("The false discovery rate is")
            self.play(FadeIn(defn, shift=UP * 0.1), FadeIn(sub), run_time=0.9)

    def bh(self):
        self.slide("benjamini-hochberg", "Benjamini-Hochberg: sorted p-values against a rising line",
                   book_section="s-the-false-discovery-rate-and-benjamini-hochberg")
        m, m1 = 200, 20
        r = kit.rng(2103)
        mu = np.r_[np.full(m1, 3.0), np.zeros(m - m1)]
        p = stats.norm.sf(mu + r.normal(size=m))
        order = np.argsort(p)
        ps = p[order]
        is_null = order >= m1
        k_bh = _bh_count(p, Q)
        k_bonf = int((p <= Q / m).sum())
        shown = 30
        ax, y = self._rank_plot(ylo=-6.0, yhi=-0.8, width=7.4, height=4.2, ranks=shown,
                                ticks=(1e-5, 1e-4, 1e-3, 1e-2, 1e-1), numbered=[1, 10, 20, 30])
        dots = VGroup(*[Dot(ax.c2p(k + 1, y(max(ps[k], 1.1e-6))), radius=0.065,
                            color=th.BAD if is_null[k] else self.color, stroke_width=0) for k in range(shown)])
        line = ax.plot(lambda k: y(k / m * Q), x_range=[0.5, shown + 0.5, 0.05], color=self.colors[1],
                       stroke_width=4)
        bonf = DashedLine(ax.c2p(0.5, y(Q / m)), ax.c2p(shown + 0.5, y(Q / m)), color=th.INK_3, stroke_width=3)
        cut = DashedLine(ax.c2p(k_bh + 0.5, 0), ax.c2p(k_bh + 0.5, y(0.1)), color=self.colors[1], stroke_width=2)
        key = kit.legend([(r"kq/m", self.colors[1]), (r"\alpha/m", th.INK_3)])
        key.move_to(ax.c2p(25, y(3e-5)))
        plot = VGroup(ax, bonf, line, cut, dots, key)
        side = VGroup(
            kit.prose(r"Reject $H_{(1)},\dots,H_{(k)}$ for the \textbf{largest} $k$ with", size=th.SIZE_SMALL,
                      width=4.8),
            kit.formula(r"p_{(k)} \le \frac{k}{m}\,q", size=th.SIZE_MATH_SMALL, color=self.colors[1]),
            kit.prose(rf"$m = 200$ tests, 20 real. At $q = 0.10$: BH rejects {k_bh}, "
                      rf"{int(is_null[:k_bh].sum())} of them false. Bonferroni rejects {k_bonf}.",
                      size=th.SIZE_SMALL, width=4.8),
            kit.prose(r"Under independence, $\text{FDR} \le (m_0/m)\,q \le q$.", size=th.SIZE_SMALL,
                      color=th.INK_3, width=4.8),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "The Benjamini-Hochberg procedure controls the false discovery rate at a level q. "
            "Sort the p-values and plot each against its rank. "
            "Here are the 30 smallest from a batch of 200 tests, 20 of them real effects. "
            "Draw the line k over m times q. "
            "Find the largest k whose p-value sits under the line, and reject everything up to it. "
            "Here that keeps 19, of which 4 are true nulls, shown in red. "
            "Bonferroni's flat bar keeps only 4. "
            "Under independence the procedure holds the false discovery rate at m nought over m times q."
        ) as t:
            t.wait_until("Sort the p-values")
            self.play(Create(ax), run_time=0.6)
            t.wait_until("Here are the 30")
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in dots], lag_ratio=0.04), run_time=1.4)
            t.wait_until("Draw the line")
            self.play(Create(line), FadeIn(key[0]), FadeIn(side[0]), Write(side[1]), run_time=1.2)
            t.wait_until("Find the largest")
            self.play(Create(cut), run_time=0.7)
            t.wait_until("Here that keeps")
            self.play(FadeIn(side[2]), Indicate(VGroup(*[d for d, n_ in zip(dots, is_null) if n_][:4]),
                                                color=th.BAD), run_time=1.0)
            t.wait_until("Bonferroni's flat")
            self.play(Create(bonf), FadeIn(key[1]), run_time=0.7)
            t.wait_until("Under independence")
            self.play(FadeIn(side[3]), run_time=0.6)

    def choice(self):
        self.slide("which-rate", "Which error rate to control", book_section=(
            "s-when-you-want-family-wise-error-and-when-you-want-false-discovery-rate"))
        m, m1, reps = 200, 20, 4000
        r = kit.rng(2104)
        mu = np.r_[np.full(m1, 3.0), np.zeros(m - m1)]
        fwe, fdp, nb, nbh = [], [], [], []
        for _ in range(reps):
            p = stats.norm.sf(mu + r.normal(size=m))
            rej_b = p <= Q / m
            k = _bh_count(p, Q)
            rej_bh = p <= (np.sort(p)[k - 1] if k else -1)
            fwe.append(rej_b[m1:].any())
            nb.append(rej_b.sum())
            nbh.append(rej_bh.sum())
            fdp.append(rej_bh[m1:].sum() / max(rej_bh.sum(), 1))
        left = kit.callout("note", kit.bullets([r"Several safety endpoints for one drug.",
                                                r"A legal claim resting on one flagged comparison."],
                                               size=th.SIZE_SMALL, width=4.9, buff=0.2),
                           self.tier, title="FWER: one false claim is costly", width=5.9)
        right = kit.callout("note", kit.bullets([r"A genome scan.", r"Dozens of page variants, screened for a few "
                                                                     r"worth pursuing."],
                                                size=th.SIZE_SMALL, width=4.9, buff=0.2),
                            self.tier, title="FDR: many real effects expected", width=5.9)
        pair = VGroup(left, right).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        tab = kit.table(
            [["Bonferroni", rf"$\text{{FWER}} = {np.mean(fwe):.3f}$", f"${np.mean(nb):.1f}$"],
             ["Benjamini-Hochberg", rf"$\text{{FDR}} = {np.mean(fdp):.3f}$", f"${np.mean(nbh):.1f}$"]],
            header=[r"at level $0.10$", "error rate achieved", "mean rejections"], align=["l", "c", "r"],
            size=th.SIZE_SMALL, row_gap=0.24,
        )
        cap = kit.prose(r"4000 batches of 200 tests, 20 real. $(m_0/m)\,q = 0.09$.", size=th.SIZE_LABEL,
                        color=th.INK_3, width=None)
        col = VGroup(pair, tab, cap).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "Choose the family-wise error rate when a single false claim is expensive wherever it lands: several "
            "safety endpoints for one drug, or a legal claim resting on one flagged comparison. "
            "Choose the false discovery rate when the batch should hold a fair share of real effects, and a "
            "known fraction of false ones is a fair price: a genome scan, or dozens of page designs. "
            "Repeat the batch of 200 tests four thousand times. "
            "Bonferroni holds the chance of any false rejection at 0.088, and finds about 8 effects. "
            "Benjamini-Hochberg lets the share of false ones reach 0.091, close to the bound of 0.09, and "
            "finds about 16."
        ) as t:
            self.play(FadeIn(left, shift=UP * 0.1), run_time=0.8)
            t.wait_until("Choose the false")
            self.play(FadeIn(right, shift=UP * 0.1), run_time=0.8)
            t.wait_until("Repeat the batch")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(cap), run_time=0.7)
            t.wait_until("Bonferroni holds")
            self.play(FadeIn(VGroup(*tab.cells[1])), run_time=0.6)
            t.wait_until("Benjamini-Hochberg lets")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.6)

    def forking_paths(self):
        self.slide("forking-paths", "One dataset, many paths",
                   book_section="s-p-hacking-the-garden-of-forking-paths-and-preregistration")
        root = kit.pill("one dataset, no real effect", th.INK_3, filled=False)
        leaves_txt = ["outcome A", "outcome B", "A + B", "A, first half"]
        ps_txt = ["0.31", "0.12", "0.18", "0.04"]
        leaves = VGroup(*[kit.pill(s, self.color, filled=False) for s in leaves_txt]).arrange(RIGHT, buff=0.35)
        root.next_to(leaves, UP, buff=1.2)
        edges = VGroup(*[Line(root.get_bottom(), lf.get_top(), color=th.INK_4, stroke_width=2, buff=0.05)
                         for lf in leaves])
        ps = VGroup(*[kit.math_label(rf"p = {v}", size=th.SIZE_LABEL, color=th.BAD if v == "0.04" else th.INK_3)
                      .next_to(lf, DOWN, buff=0.2) for v, lf in zip(ps_txt, leaves)])
        note = kit.prose("illustrative p-values", size=th.SIZE_LABEL, color=th.INK_4, width=None)
        note.next_to(ps, DOWN, buff=0.2).align_to(leaves, RIGHT)
        tree = VGroup(root, edges, leaves, ps, note)
        res = kit.table([["one analysis, chosen in advance", r"$5.1\%$"],
                         ["smallest of the four paths", r"$12.9\%$"]],
                        header=[r"null datasets with $p < 0.05$", "share"], align=["l", "r"], size=th.SIZE_SMALL,
                        row_gap=0.22)
        pre = kit.prose(r"\textbf{Preregistration} fixes the hypothesis, sample size, and analysis before the "
                        r"data arrive, so only one path counts.", size=th.SIZE_SMALL, color=th.INK_2, width=11.6)
        col = VGroup(tree, res, pre).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "Multiple testing does not need twenty labelled tests side by side. "
            "One analyst with one dataset faces many defensible choices: which outcome, which combination, "
            "which subgroup. "
            "Each choice is another test of roughly the same hypothesis. "
            "The p-values on this tree are an illustration: report the path that crossed 0.05, and you have "
            "p-hacked, even if no step looks dishonest. "
            "Simulate it with no real effect. "
            "One analysis chosen in advance crosses 0.05 about 5 percent of the time; the best of these four "
            "paths, 12.9 percent. "
            "The garden of forking paths needs no deliberate search, and preregistration fixes which path counts."
        ) as t:
            self.play(FadeIn(root), run_time=0.6)
            t.wait_until("One analyst")
            self.play(LaggedStart(*[AnimationGroup(Create(e), FadeIn(lf)) for e, lf in zip(edges, leaves)],
                                  lag_ratio=0.25), run_time=1.6)
            t.wait_until("The p-values on")
            self.play(LaggedStart(*[FadeIn(p_) for p_ in ps], lag_ratio=0.25), FadeIn(note), run_time=1.0)
            self.play(Indicate(leaves[3], color=th.BAD), run_time=0.8)
            t.wait_until("Simulate it")
            self.play(FadeIn(res.rules), FadeIn(VGroup(*res.cells[0])), run_time=0.6)
            t.wait_until("One analysis chosen")
            self.play(FadeIn(VGroup(*res.cells[1])), run_time=0.6)
            self.play(FadeIn(VGroup(*res.cells[2])), run_time=0.6)
            t.wait_until("The garden of")
            self.play(FadeIn(pre), run_time=0.7)

    def assumptions(self):
        self.slide("assumptions", "What each guarantee assumes", book_section="s-assumptions-and-when-they-fail")
        tab = kit.table(
            [["Bonferroni", "FWER", "nothing about dependence"],
             ["Holm", "FWER", "nothing about dependence"],
             ["Šidák", "FWER", "independence, or a specific positive dependence"],
             ["Benjamini-Hochberg", "FDR", "independence, or positive regression dependence"]],
            header=["Procedure", "Controls", "Needs"], align=["l", "l", "l"], size=th.SIZE_SMALL, row_gap=0.3,
        )
        warn = kit.callout("warning", r"Every procedure inherits its guarantee from p-values that are uniform under "
                                      r"their own nulls. A misspecified test breaks that before multiple testing "
                                      r"enters.", self.tier, title="All of them", width=11.8, size=th.SIZE_SMALL)
        col = VGroup(tab, warn).arrange(DOWN, buff=0.55)
        self.place(col)
        rows = [VGroup(*tab.cells[i]) for i in range(1, 5)]
        with self.narrate(
            "Here is what each guarantee needs. "
            "Bonferroni and Holm rest on Boole's inequality, so they hold under any correlation, and are "
            "conservative when the tests are positively correlated. "
            "The Šidák level needs independence, or a specific positive dependence; negative dependence can push its error "
            "above the nominal level. "
            "Benjamini-Hochberg needs independence, or the positive dependence condition the next tier states. "
            "And all of them need honest p-values, uniform under the null."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.6)
            t.wait_until("Bonferroni and Holm")
            self.play(FadeIn(rows[0]), FadeIn(rows[1]), run_time=0.7)
            t.wait_until("The Šidák level needs")
            self.play(FadeIn(rows[2]), run_time=0.6)
            t.wait_until("Benjamini-Hochberg needs")
            self.play(FadeIn(rows[3]), run_time=0.6)
            t.wait_until("And all of them")
            self.play(FadeIn(warn, shift=UP * 0.1), run_time=0.7)

    def _worked_axes(self):
        ax, y = self._rank_plot(ylo=-3.3, yhi=0.0, width=7.0, height=4.4, ticks=(0.001, 0.01, 0.1, 1.0))
        dots = VGroup(*[Dot(ax.c2p(k + 1, y(v)), radius=0.085, color=th.INK_4, stroke_width=0)
                        for k, v in enumerate(P_WORKED)])
        return ax, y, dots

    def worked_fwer(self):
        self.slide("worked-bonferroni-holm", "Eight features: Bonferroni and Holm", book_section="s-a-worked-example")
        m = len(P_WORKED)
        ax, y, dots = self._worked_axes()
        bonf = DashedLine(ax.c2p(0.5, y(Q / m)), ax.c2p(m + 0.5, y(Q / m)), color=th.INK_3, stroke_width=3)
        steps = VGroup(*[Line(ax.c2p(k - 0.45, y(Q / (m - k + 1))), ax.c2p(k + 0.45, y(Q / (m - k + 1))),
                              color=self.color, stroke_width=5) for k in range(1, m + 1)])
        n_bonf = sum(v <= Q / m for v in P_WORKED)
        n_holm = next((k for k in range(m) if P_WORKED[k] > Q / (m - k)), m)
        stop = Cross(dots[n_holm], stroke_color=th.BAD, stroke_width=5, scale_factor=1.8)
        plot = VGroup(ax, bonf, steps, dots, stop)
        side = VGroup(
            kit.prose(r"$p$: $0.001, 0.004, 0.012, 0.018, 0.04, 0.06, 0.20, 0.50$; $\alpha = 0.10$.",
                      size=th.SIZE_SMALL, width=4.8),
            kit.prose(rf"\textbf{{Bonferroni}}: bar $0.10/8 = 0.0125$. Keeps {n_bonf}.", size=th.SIZE_SMALL,
                      color=th.INK_3, width=4.8),
            kit.prose(rf"\textbf{{Holm}}: $0.018 \le 0.02$ passes; $0.04 > 0.025$ stops it. Keeps {n_holm}.",
                      size=th.SIZE_SMALL, color=self.color, width=4.8),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "A hiring team tests eight resume features for a link to job performance, at a level of 0.10. "
            "Here are the eight p-values, sorted, on a log scale. "
            "Bonferroni's bar is 0.10 over 8, which is 0.0125. "
            "The first three clear it; 0.018 does not. "
            "Holm's bars start at the same 0.0125 and relax. "
            "The fourth p-value, 0.018, clears its bar of 0.02. "
            "The fifth, 0.04, fails against 0.025, and Holm stops there with four, one more than Bonferroni."
        ) as t:
            t.wait_until("Here are the eight")
            self.play(Create(ax), FadeIn(side[0]), LaggedStart(*[FadeIn(d, scale=0.5) for d in dots], lag_ratio=0.1),
                      run_time=1.4)
            t.wait_until("Bonferroni's bar")
            self.play(Create(bonf), run_time=0.7)
            t.wait_until("The first three")
            self.play(*[dots[k].animate.set_color(th.INK) for k in range(n_bonf)], FadeIn(side[1]), run_time=0.7)
            t.wait_until("Holm's bars start")
            self.play(LaggedStart(*[Create(s_) for s_ in steps], lag_ratio=0.2), run_time=1.6)
            t.wait_until("The fourth p-value")
            self.play(*[dots[k].animate.set_color(self.color) for k in range(n_holm)], run_time=0.7)
            t.wait_until("The fifth")
            self.play(Create(stop), FadeIn(side[2]), run_time=0.8)

    def worked_bh(self):
        self.slide("worked-benjamini-hochberg", "Eight features: Benjamini-Hochberg",
                   book_section="s-a-worked-example")
        m = len(P_WORKED)
        ax, y, dots = self._worked_axes()
        line = ax.plot(lambda k: y(k / m * Q), x_range=[0.5, m + 0.5, 0.02], color=self.colors[1], stroke_width=4)
        k_bh = _bh_count(np.array(P_WORKED), Q)
        cut = DashedLine(ax.c2p(k_bh + 0.5, 0), ax.c2p(k_bh + 0.5, 3.3), color=self.colors[1], stroke_width=2)
        plot = VGroup(ax, line, cut, dots)
        tab = kit.table([["Bonferroni", "3"], ["Holm", "4"], ["Benjamini-Hochberg", str(k_bh)]],
                        header=["Procedure", "Keeps"], align=["l", "r"], size=th.SIZE_SMALL, row_gap=0.22)
        side = VGroup(
            kit.prose(r"Line $(k/8)(0.10)$: $0.0125, 0.025, \dots, 0.10$. $0.06 \le 0.075$ at $k = 6$; "
                      r"$0.20 > 0.0875$ at $k = 7$.", size=th.SIZE_SMALL, width=4.8),
            tab,
            kit.prose(r"None is wrong. They answer different questions.", size=th.SIZE_SMALL, color=th.INK_3,
                      width=4.8),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "Now Benjamini-Hochberg at q equal to 0.10. "
            "The line rises from 0.0125 at the first rank to 0.10 at the eighth. "
            "The sixth p-value, 0.06, sits under its point of 0.075, and from the seventh on the p-values lie "
            "above the line. "
            "So the procedure keeps six features. "
            "Three procedures, the same eight numbers: three, four, and six discoveries. "
            "None is wrong. "
            "The choice depends on whether one false discovery among the eight would be costly, or a modest, "
            "known share of false ones is an acceptable price."
        ) as t:
            self.play(Create(ax), LaggedStart(*[FadeIn(d, scale=0.5) for d in dots], lag_ratio=0.1), run_time=1.2)
            t.wait_until("The line rises")
            self.play(Create(line), run_time=1.2)
            t.wait_until("The sixth p-value")
            self.play(FadeIn(side[0]), run_time=0.7)
            t.wait_until("So the procedure")
            self.play(Create(cut), *[dots[k].animate.set_color(self.colors[1]) for k in range(k_bh)], run_time=0.9)
            t.wait_until("Three procedures")
            self.play(FadeIn(tab), run_time=0.8)
            t.wait_until("None is wrong")
            self.play(FadeIn(side[2]), run_time=0.6)
