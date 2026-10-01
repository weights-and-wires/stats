"""Chapter 26, school tier: confounding, randomisation, and a reversal.

Teaches from content/chapters/26-causal-questions/school.md. Numbers
(checked with numpy): kidney-stone rates 81/87 = 0.931, 192/263 = 0.730,
234/270 = 0.867, 55/80 = 0.6875 (shown as 0.69), combined 273/350 = 0.78
and 289/350 = 0.826 (0.83); the weighted average (87 x 0.931 + 263 x 0.730)
/ 350 = 0.78 reproduces A's combined rate, and (270 x 0.867 + 80 x 0.6875)
/ 350 = 0.826 reproduces B's. Coin-flip demo (seed 2606, 200 patients, each
frail with chance 0.35): 101 treated with 35 frail (35%), 99 controls with
33 frail (33%). The formulas slide uses illustrative rates 0.9 and 0.7:
equal weights give 0.8, weights 1 : 3 give 0.75. The ice-cream and
observational-study plots are unlabelled illustrations with no numbers.
"""

from manim import *

import kit
from kit import theme as th

KIDNEY = {
    ("A", "small"): (81, 87),
    ("A", "large"): (192, 263),
    ("B", "small"): (234, 270),
    ("B", "large"): (55, 80),
}


def text_legend(entries, size=th.SIZE_LABEL):
    """A legend with plain-text names: a short coloured rule and a label per entry."""
    rows = VGroup()
    for name, color in entries:
        swatch = Line(LEFT * 0.22, RIGHT * 0.22, color=color, stroke_width=th.STROKE_CURVE)
        rows.add(VGroup(swatch, kit.label(name, size=size, color=th.INK_2)).arrange(RIGHT, buff=0.18))
    return rows.arrange(DOWN, buff=0.16, aligned_edge=LEFT)


def node(text, col, size=th.SIZE_SMALL, width=None):
    """A rounded box with a label, for causal diagrams."""
    word = kit.label(text, size=size, color=th.INK, weight=MEDIUM)
    w = width or word.width + 0.6
    box = RoundedRectangle(width=w, height=word.height + 0.5, corner_radius=0.12,
                           fill_color=th.tint(col, 0.12), fill_opacity=1, stroke_color=col, stroke_width=2)
    word.move_to(box)
    group = VGroup(box, word)
    group.box, group.word = box, word
    return group


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "Causal questions. When does a fitted relationship tell you what would happen if you "
                "intervened?"
            )
        )
        self.moves_together()
        self.confounder()
        self.coin_flip()
        self.three_pieces()
        self.observational()
        self.formulas()
        self.kidney_rows()
        self.kidney_reversal()
        self.mistakes()
        self.closing_slide(
            [
                r"A confounder drives both the supposed cause and the effect.",
                r"Random assignment balances every trait, seen or unseen.",
                r"A combined rate is a weighted average, so it can reverse.",
                r"A bigger observational study is more precise, not less biased.",
            ],
            narration=(
                "Keep four facts. A confounder drives both the supposed cause and the effect. "
                "Random assignment makes the groups alike in every respect, seen or unseen. "
                "A combined rate is a weighted average, so different weights can reverse a comparison. "
                "A bigger observational study is more precise, and it is not less biased. "
                "The next chapter asks what changes when the order of the observations matters."
            ),
            stepping_up=(
                "The undergraduate lecture gives every patient two potential outcomes and shows exactly what "
                "randomisation does to let you estimate the average effect."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def moves_together(self):
        self.slide("moves-together", "Moving together, without causing", book_section="s-the-idea")
        months = np.arange(1, 13)
        r = kit.rng(2601)
        temp = np.sin(2 * np.pi * (months - 4) / 12)
        ice = 0.5 + 0.38 * temp + r.normal(0, 0.03, 12)
        drown = 0.45 + 0.33 * temp + r.normal(0, 0.03, 12)
        heat = 0.5 + 0.42 * temp
        ax = kit.axes([0.5, 12.5, 1], [0, 1, 0.25], width=7.4, height=3.8, show_y_axis=False,
                      x_numbers=[1, 3, 5, 7, 9, 11])
        xt = kit.label("Month", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax, DOWN, buff=0.55)

        def series(vals, col, dashed=False):
            pts = [ax.c2p(m, v) for m, v in zip(months, vals)]
            line = VMobject(color=col, stroke_width=th.STROKE_CURVE).set_points_smoothly(pts)
            if dashed:
                line = DashedVMobject(line, num_dashes=40)
            dots = VGroup(*[Dot(p, radius=0.06, color=col) for p in pts])
            return VGroup(line, dots)

        s_ice = series(ice, self.color)
        s_drown = series(drown, self.colors[1])
        s_heat = series(heat, th.PURPLE, dashed=True)
        plot = VGroup(ax, xt, s_ice, s_drown, s_heat)
        key = text_legend([("Ice-cream sales", self.color), ("Drownings", self.colors[1]),
                           ("Temperature", th.PURPLE)])
        question = kit.prose(r"Does ice cream make people drown?", size=th.SIZE_BODY, color=th.INK, width=4.6)
        answer = kit.prose(r"No. Hot weather sends more people to buy ice cream \textit{and} to swim. "
                           r"Swimming carries the risk.", size=th.SIZE_SMALL, color=th.INK_2, width=4.6)
        right = VGroup(key, question, answer).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.7)
        self.place(row)
        with self.narrate(
            "Here are a year of ice-cream sales and a year of drowning deaths, month by month. "
            "They rise together in summer and fall together in winter. "
            "The link is real in the data. "
            "So does an ice-cream cone make you drown? "
            "No. Hot weather sends more people to buy ice cream, and more people to swim, and swimming is "
            "what carries the risk. "
            "Two things can move together without either one causing the other."
        ) as t:
            self.play(Create(ax), FadeIn(xt), run_time=0.8)
            self.play(Create(s_ice[0]), FadeIn(s_ice[1]), FadeIn(key[0]), run_time=1.2)
            self.play(Create(s_drown[0]), FadeIn(s_drown[1]), FadeIn(key[1]), run_time=1.2)
            t.wait_until("So does an ice-cream")
            self.play(FadeIn(question), run_time=0.7)
            t.wait_until("Hot weather sends")
            self.play(Create(s_heat[0]), FadeIn(s_heat[1]), FadeIn(key[2]), run_time=1.4)
            self.play(FadeIn(answer), run_time=0.7)

    def confounder(self):
        self.slide("confounder", "A confounder drives both", book_section="s-the-idea")
        examples = [
            ("Temperature", "Ice-cream sales", "Drownings"),
            ("Size of the fire", "Trucks sent", "Damage done"),
            ("Patient's condition", "Drug given", "Recovery"),
        ]
        w = 4.0
        top = node(examples[0][0], th.PURPLE, width=w).move_to(UP * 1.2)
        left = node(examples[0][1], self.color, width=w).move_to(LEFT * 3.0 + DOWN * 1.1)
        right = node(examples[0][2], self.color, width=w).move_to(RIGHT * 3.0 + DOWN * 1.1)
        a1 = Arrow(top.get_bottom(), left.get_top(), color=th.PURPLE, stroke_width=5, buff=0.12)
        a2 = Arrow(top.get_bottom(), right.get_top(), color=th.PURPLE, stroke_width=5, buff=0.12)
        link = DashedLine(left.get_right(), right.get_left(), color=th.INK_3, stroke_width=th.STROKE_AXIS, buff=0.12)
        link_tag = kit.label("association", size=th.SIZE_LABEL, color=th.INK_3).next_to(link, DOWN, buff=0.25)
        diagram = VGroup(top, left, right, a1, a2, link, link_tag)
        defn = kit.callout(
            "definition",
            r"A \textbf{confounder} affects both the thing you call the cause and the thing you call the "
            r"effect, so it links them even if neither affects the other.",
            self.tier,
            width=11.8,
            size=th.SIZE_SMALL,
        )
        col = VGroup(diagram, defn).arrange(DOWN, buff=0.55)
        self.place(col)

        def relabel(box, text):
            new = kit.label(text, size=th.SIZE_SMALL, color=th.INK, weight=MEDIUM).move_to(box.box)
            return Transform(box.word, new)

        with self.narrate(
            "Temperature has a name in this story. "
            "It is a confounder: it affects both the supposed cause and the effect. "
            "It links them even if neither affects the other. "
            "Bigger fires get more fire trucks and do more damage, so trucks and damage rise together. "
            "If doctors give the drug to patients who are already recovering, the patient's condition "
            "confounds the drug and the recovery."
        ) as t:
            self.play(FadeIn(left), FadeIn(right), Create(link), FadeIn(link_tag), run_time=1.0)
            self.play(FadeIn(top, shift=DOWN * 0.1), GrowArrow(a1), GrowArrow(a2), run_time=1.0)
            t.wait_until("It is a confounder")
            self.play(FadeIn(defn, shift=UP * 0.1), run_time=0.8)
            t.wait_until("Bigger fires")
            self.play(relabel(top, examples[1][0]), relabel(left, examples[1][1]), relabel(right, examples[1][2]),
                      run_time=1.0)
            t.wait_until("If doctors give")
            self.play(relabel(top, examples[2][0]), relabel(left, examples[2][1]), relabel(right, examples[2][2]),
                      run_time=1.0)

    def coin_flip(self):
        self.slide("coin-flip", "A coin flip balances the groups", book_section="s-the-idea")
        r = kit.rng(2606)
        n = 200
        frail = r.random(n) < 0.35
        coin = r.random(n) < 0.5
        sp = 0.29
        rad = 0.1
        frail_col, fit_col = self.colors[1], th.tint(self.color, 0.45)
        cols, rows = 20, 10
        dots = VGroup()
        for i in range(n):
            x = (i % cols - (cols - 1) / 2) * sp
            y = ((rows - 1) / 2 - i // cols) * sp
            dots.add(Dot([x, y, 0], radius=rad, color=frail_col if frail[i] else fit_col))
        key = VGroup(
            VGroup(Dot(radius=rad, color=frail_col), kit.label("frail", size=th.SIZE_LABEL)).arrange(RIGHT, buff=0.15),
            VGroup(Dot(radius=rad, color=fit_col), kit.label("not frail", size=th.SIZE_LABEL)).arrange(RIGHT, buff=0.15),
        ).arrange(RIGHT, buff=0.6)

        # Target positions: each group packed 10 wide, frail patients first.
        def targets(mask, cx):
            idx = [i for i in range(n) if mask[i] and frail[i]] + [i for i in range(n) if mask[i] and not frail[i]]
            out = {}
            for k, i in enumerate(idx):
                out[i] = np.array([cx + (k % 10 - 4.5) * sp, 1.45 - (k // 10) * sp, 0])
            return out

        tpos = {**targets(coin, -3.2), **targets(~coin, 3.2)}
        nt, nc = int(coin.sum()), int((~coin).sum())
        ft, fc = int((frail & coin).sum()), int((frail & ~coin).sum())
        head_t = kit.label("Treatment", size=th.SIZE_SMALL, color=self.color, weight=SEMIBOLD)
        head_c = kit.label("Control", size=th.SIZE_SMALL, color=th.INK_2, weight=SEMIBOLD)
        head_t.move_to([-3.2, 2.05 - 0.25, 0])
        head_c.move_to([3.2, 2.05 - 0.25, 0])
        bottom_t = 1.45 - ((nt - 1) // 10) * sp
        bottom_c = 1.45 - ((nc - 1) // 10) * sp
        low = min(bottom_t, bottom_c) - 0.45
        share_t = kit.prose(rf"{ft} frail of {nt}: {round(100 * ft / nt)}\%", size=th.SIZE_SMALL, color=th.INK_2,
                            width=None).move_to([-3.2, low, 0])
        share_c = kit.prose(rf"{fc} frail of {nc}: {round(100 * fc / nc)}\%", size=th.SIZE_SMALL, color=th.INK_2,
                            width=None).move_to([3.2, low, 0])
        foot = kit.prose(r"The flip never looked at frailty, or at anything else.", size=th.SIZE_SMALL,
                         color=th.INK_3, width=None)
        # Lay the whole slide out in a fixed frame, then shift it into the content area.
        dots.move_to([0, 0.15, 0])
        key.next_to(dots, DOWN, buff=0.45)
        foot.move_to([0, low - 0.65, 0])
        board = VGroup(dots, key, head_t, head_c, share_t, share_c, foot)
        shift = np.array([0, th.CONTENT_TOP - 0.05 - head_t.get_top()[1], 0])
        board.shift(shift)
        for i in tpos:
            tpos[i] = tpos[i] + shift
        with self.narrate(
            "An experiment settles the question. "
            "Here are two hundred patients, and about a third of them are frail. "
            "Instead of letting a doctor choose, flip a coin for each patient: heads for the drug, tails for "
            "the control group. "
            f"The treatment group gets {nt} patients, and {ft} of them are frail. "
            f"The control group gets {nc}, with {fc} frail. "
            "The coin does not favour the frail or the fit, or any trait, seen or unseen. "
            "The groups end up alike on average in every respect but the treatment."
        ) as t:
            t.wait_until("Here are two hundred")
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in dots], lag_ratio=0.005), FadeIn(key),
                      run_time=1.4)
            t.wait_until("Instead of letting")
            self.play(FadeOut(key), FadeIn(head_t), FadeIn(head_c), run_time=0.5)
            self.play(*[dots[i].animate.move_to(tpos[i]) for i in range(n)], run_time=2.6)
            t.wait_until("The treatment group")
            self.play(FadeIn(share_t), run_time=0.6)
            t.wait_until("The control group")
            self.play(FadeIn(share_c), run_time=0.6)
            t.wait_until("The coin does not")
            self.play(FadeIn(foot), run_time=0.6)

    def three_pieces(self):
        self.slide("three-pieces", "Control group, placebo, blinding", book_section="s-the-idea")
        items = [
            ("Control group", r"No treatment, or the standard one, so there is something to compare against."),
            ("Placebo", r"A fake treatment that looks real, because expecting to improve can itself help."),
            ("Blinding", r"Patients, and often doctors, do not know who got the real treatment."),
        ]
        cards = VGroup(*[kit.callout("note", body, self.tier, title=name, width=3.95, size=th.SIZE_SMALL)
                         for name, body in items])
        for c in cards:
            c.panel.set_fill(th.tint(self.color, 0.07))
            c[1].set_fill(self.color)
            c.tag.set_color(self.color)
        row = cards.arrange(RIGHT, buff=0.35, aligned_edge=UP)
        q = kit.prose(r"Each one removes a different way a comparison could mislead.", size=th.SIZE_SMALL,
                      color=th.INK_3, width=None)
        col = VGroup(row, q).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "Three pieces of machinery make an experiment work in practice. "
            "A control group gets no treatment, or the standard one, so you can tell the drug's improvement from "
            "one that would have happened anyway. "
            "A placebo is a fake treatment that looks real, because expecting to get better can itself make a "
            "patient feel better. "
            "Blinding keeps the patient, and often the doctor, from knowing who got the real thing."
        ) as t:
            for card, cue in zip(cards, ["A control group", "A placebo", "Blinding keeps"]):
                t.wait_until(cue)
                self.play(FadeIn(card, shift=UP * 0.1), run_time=0.7)
            self.play(FadeIn(q), run_time=0.6)

    def observational(self):
        self.slide("observational", "A bigger study is not a fairer one", book_section="s-the-idea")
        ax = kit.axes([-0.1, 0.4, 0.05], [0, 22, 5], width=6.6, height=3.6, show_y_axis=False)
        truth, biased = 0.10, 0.22
        true_line = kit.vline(ax, truth, 21, color=th.INK_3)
        true_tag = kit.label("true effect", size=th.SIZE_LABEL, color=th.INK_3).next_to(true_line, UP, buff=0.1)
        xt = kit.label("Estimated effect", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax, DOWN, buff=0.25)
        rand = kit.density(ax, lambda x: np.exp(-0.5 * ((x - truth) / 0.045) ** 2) / (0.045 * np.sqrt(2 * np.pi)),
                           color=self.color, fill_opacity=0.15)
        sd = ValueTracker(0.06)

        def obs_curve():
            s = sd.get_value()
            return kit.density(ax, lambda x: min(np.exp(-0.5 * ((x - biased) / s) ** 2) / (s * np.sqrt(2 * np.pi)), 21),
                               color=self.colors[1], fill_opacity=0.15)

        obs = always_redraw(obs_curve)
        key = text_legend([("Randomised, 500 patients", self.color),
                           ("Observational, ever more patients", self.colors[1])])
        plot = VGroup(ax, rand, true_line, true_tag, xt)
        can = kit.bullets(
            [r"It \textbf{can} rule things out, suggest what to test, and add to a case.",
             r"It \textbf{cannot} rule out a confounder nobody measured."],
            size=th.SIZE_SMALL, width=4.9, buff=0.35,
        )
        right = VGroup(can, key).arrange(DOWN, buff=0.6, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "An observational study watches without assigning anything. "
            "It can rule things out, suggest what to test, and add to a case. "
            "What it cannot do is rule out a confounder nobody measured. "
            "A bigger observational study does not fix that. "
            "Adding patients shrinks the noise, so the estimate gets sharper, and it stays centred on the "
            "wrong value. "
            "A randomised study of 500 patients is noisier, and it is centred on the right one."
        ) as t:
            t.wait_until("It can rule")
            self.play(FadeIn(can[0], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("What it cannot")
            self.play(FadeIn(can[1], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("A bigger observational")
            self.play(Create(ax), FadeIn(xt), Create(true_line), FadeIn(true_tag), run_time=0.8)
            self.add(obs)
            self.play(FadeIn(obs), FadeIn(key[1]), run_time=0.6)
            t.wait_until("Adding patients")
            self.play(sd.animate.set_value(0.02), run_time=3.0)
            t.wait_until("A randomised study")
            self.play(FadeIn(rand), FadeIn(key[0]), run_time=1.0)

    def formulas(self):
        self.slide("formulas", "Rates, effects, and combined rates", book_section="s-the-formulas-you-need")
        f1 = kit.formula(r"\hat p = \frac{x}{n}", size=th.SIZE_MATH_SMALL)
        f2 = kit.formula(r"\text{Estimated effect} = \hat p_{\text{treatment}} - \hat p_{\text{control}}",
                         size=th.SIZE_MATH_SMALL)
        f3 = kit.formula(r"\hat p_{\text{combined}} = \frac{n_1 \hat p_1 + n_2 \hat p_2}{n_1 + n_2}",
                         size=th.SIZE_MATH_SMALL)
        left = VGroup(f1, f2, f3).arrange(DOWN, buff=0.55, aligned_edge=LEFT)
        line = NumberLine(x_range=[0.6, 1.0, 0.05], length=4.0, color=th.INK_3, stroke_width=th.STROKE_AXIS,
                          include_numbers=False)
        nums = VGroup(*[kit.math_label(f"{v:.1f}", size=th.SIZE_LABEL - 2).next_to(line.n2p(v), DOWN, 0.16)
                        for v in (0.6, 0.7, 0.8, 0.9, 1.0)])
        p1, p2 = 0.9, 0.7
        d1 = Dot(line.n2p(p1), radius=0.11, color=self.colors[2])
        d2 = Dot(line.n2p(p2), radius=0.11, color=self.colors[2])
        l1 = kit.math_label(r"\hat p_1", size=th.SIZE_LABEL, color=self.colors[2]).next_to(d1, UP, buff=0.18)
        l2 = kit.math_label(r"\hat p_2", size=th.SIZE_LABEL, color=self.colors[2]).next_to(d2, UP, buff=0.18)
        w = ValueTracker(0.5)  # share of group 1

        def combo_dot():
            v = w.get_value() * p1 + (1 - w.get_value()) * p2
            return Dot(line.n2p(v), radius=0.13, color=self.color)

        def combo_tag():
            v = w.get_value() * p1 + (1 - w.get_value()) * p2
            # Keep the updating rate under the formula, clear of the right-hand axis.
            return kit.math_label(rf"\hat p_{{\text{{combined}}}} = {v:.2f}", size=th.SIZE_LABEL,
                                  color=self.color).next_to(f3, DOWN, buff=0.28).align_to(f3, LEFT)

        def weight_bar():
            bar_len = line.width
            a = w.get_value() * bar_len
            r1 = Rectangle(width=a, height=0.32, fill_color=self.colors[2], fill_opacity=0.55, stroke_width=0)
            r2 = Rectangle(width=bar_len - a, height=0.32, fill_color=self.colors[2], fill_opacity=0.18,
                           stroke_width=0)
            r1.move_to(line.get_left() + DOWN * 1.6 + RIGHT * a / 2)
            r2.move_to(line.get_left() + DOWN * 1.6 + RIGHT * (a + (bar_len - a) / 2))
            t1 = kit.math_label("n_1", size=th.SIZE_LABEL, color=th.INK_2).move_to(r1)
            t2 = kit.math_label("n_2", size=th.SIZE_LABEL, color=th.INK_2).move_to(r2)
            return VGroup(r1, r2, t1, t2)

        right = VGroup(line, nums, d1, d2, l1, l2)
        row = VGroup(left, right).arrange(RIGHT, buff=0.7)
        self.place(row)
        right.shift(UP * 0.35)
        dot = always_redraw(combo_dot)
        tag = always_redraw(combo_tag)
        bar = always_redraw(weight_bar)
        with self.narrate(
            "Three formulas carry the arithmetic. "
            "The rate in a group is the number with the outcome, x, divided by the group size, n. "
            "The estimated effect of a treatment is the treatment group's rate minus the control group's. "
            "And a combined rate across two subgroups weights each subgroup's rate by its size. "
            "With equal sizes, the combined rate sits halfway between. "
            "Put three times as many people in the second group, and the combined rate slides towards that "
            "group's rate. "
            "That slide is behind the reversal in the worked example."
        ) as t:
            t.wait_until("The rate in a group")
            self.play(Write(f1), run_time=0.8)
            t.wait_until("The estimated effect")
            self.play(Write(f2), run_time=1.0)
            t.wait_until("And a combined")
            self.play(Write(f3), Create(line), FadeIn(nums), FadeIn(d1), FadeIn(d2), FadeIn(l1), FadeIn(l2),
                      run_time=1.2)
            t.wait_until("With equal sizes")
            self.add(bar)
            self.play(FadeIn(dot), FadeIn(tag), FadeIn(bar), run_time=0.7)
            t.wait_until("Put three times")
            self.play(w.animate.set_value(0.25), run_time=2.0)

    def _rate(self, arm, size):
        x, n = KIDNEY[(arm, size)]
        return x / n

    def kidney_rows(self):
        self.slide("kidney-rows", "Kidney stones: A wins on each size", book_section="s-a-worked-example")
        rows = [
            ["Small stones", r"$81/87 \approx 0.93$", r"$234/270 \approx 0.87$"],
            ["Large stones", r"$192/263 \approx 0.73$", r"$55/80 \approx 0.69$"],
        ]
        tab = kit.table(rows, header=["", "Treatment A", "Treatment B"], align=["l", "c", "c"], size=th.SIZE_BODY,
                        row_gap=0.4, col_gap=0.9)
        intro = kit.prose(r"Two treatments for kidney stones. Success means the stone is gone at follow-up.",
                          size=th.SIZE_SMALL, color=th.INK_3, width=None)
        read = kit.prose(r"Treatment A is better for small stones \textit{and} for large stones.",
                         size=th.SIZE_BODY, color=self.color, width=None)
        col = VGroup(intro, tab, read).arrange(DOWN, buff=0.6)
        self.place(col)
        marks = VGroup(kit.mark(tab.cells[1][1]), kit.mark(tab.cells[2][1]))
        with self.narrate(
            "A well-known study compared two treatments for kidney stones: open surgery, treatment A, and a "
            "less invasive procedure, treatment B. "
            "Stones were classed as small or large. "
            "Step one: treatment A succeeded with 81 of 87 small stones, about 93 percent, and 192 of 263 "
            "large stones, about 73 percent. "
            "Step two: treatment B succeeded with 234 of 270 small stones, about 87 percent, and 55 of 80 "
            "large stones, about 69 percent. "
            "Treatment A wins both comparisons."
        ) as t:
            self.play(FadeIn(intro), FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])),
                      FadeIn(tab.cells[1][0]), FadeIn(tab.cells[2][0]), run_time=1.0)
            t.wait_until("Step one")
            self.play(FadeIn(tab.cells[1][1]), run_time=0.6)
            self.play(FadeIn(tab.cells[2][1]), run_time=0.6)
            t.wait_until("Step two")
            self.play(FadeIn(tab.cells[1][2]), run_time=0.6)
            self.play(FadeIn(tab.cells[2][2]), run_time=0.6)
            t.wait_until("Treatment A wins")
            self.play(FadeIn(marks), FadeIn(read), run_time=0.8)

    def kidney_reversal(self):
        self.slide("kidney-reversal", "Combined, the order flips", book_section="s-a-worked-example")
        tracks = VGroup()
        lo, hi = 0.65, 0.95
        parts = []
        for arm, colr in (("A", self.colors[1]), ("B", self.colors[2])):
            line = NumberLine(x_range=[lo, hi, 0.05], length=7.2, color=th.INK_3, stroke_width=th.STROKE_AXIS,
                              include_numbers=False)
            name = kit.label(f"Treatment {arm}", size=th.SIZE_SMALL, color=colr, weight=SEMIBOLD)
            xs, ns = KIDNEY[(arm, "small")]
            xl, nl = KIDNEY[(arm, "large")]
            wt = kit.label(f"{ns} small, {nl} large", size=th.SIZE_LABEL, color=th.INK_3)
            tagcol = VGroup(name, wt).arrange(DOWN, buff=0.12, aligned_edge=LEFT)
            track = VGroup(tagcol, line).arrange(RIGHT, buff=0.45)
            ps, pl = xs / ns, xl / nl
            pc = (xs + xl) / (ns + nl)
            ds = Dot(line.n2p(ps), radius=0.1, color=colr)
            dl = Dot(line.n2p(pl), radius=0.1, color=colr)
            ts = kit.label(f"small {ps:.2f}", size=th.SIZE_LABEL, color=colr).next_to(ds, UP, buff=0.16)
            tl = kit.label(f"large {pl:.2f}", size=th.SIZE_LABEL, color=colr).next_to(dl, UP, buff=0.16)
            seg = Line(line.n2p(pl), line.n2p(ps), color=colr, stroke_width=10, stroke_opacity=0.35)
            dc = Dot(line.n2p((ps + pl) / 2), radius=0.15, color=th.INK)
            dc_final = Dot(line.n2p(pc), radius=0.15, color=th.INK)
            tc = kit.math_label(rf"{xs + xl}/{ns + nl} = {pc:.2f}", size=th.SIZE_LABEL, color=th.INK)
            tc.next_to(dc_final, DOWN, buff=0.22)
            tracks.add(VGroup(track, ds, dl, ts, tl, seg, dc, dc_final, tc))
            parts.append(dict(track=track, wt=wt, col=colr, ds=ds, dl=dl, ts=ts, tl=tl, seg=seg,
                              dc=dc, dcf=dc_final, tc=tc))
        tracks.arrange(DOWN, buff=0.65)
        note = kit.prose(r"Stone size decided who got which treatment, and who was likely to recover.",
                         size=th.SIZE_SMALL, color=th.INK_2, width=None)
        col = VGroup(note, tracks).arrange(DOWN, buff=0.5)
        self.place(col)
        a, b = parts
        with self.narrate(
            "Step three: combine the stone sizes. "
            "Treatment A succeeded 273 times out of 350, which is 78 percent. "
            "Treatment B succeeded 289 times out of 350, about 83 percent. "
            "Combined, treatment B looks better. "
            "Step four: look at the weights. "
            "Treatment A was given 263 large stones and 87 small ones, so its combined rate is pulled down. "
            "Treatment B mostly treated small stones, so its combined rate is pulled up. "
            "Stone size decided who got which treatment, and who was likely to recover. "
            "The honest comparison is within each stone size: treatment A is better for either size."
        ) as t:
            self.play(FadeIn(a["track"]), FadeIn(b["track"]), run_time=0.8)
            self.play(*[FadeIn(p[k]) for p in parts for k in ("seg", "ds", "dl", "ts", "tl")], run_time=0.8)
            t.wait_until("Treatment A succeeded")
            self.play(FadeIn(a["dcf"], scale=0.5), FadeIn(a["tc"]), run_time=0.8)
            t.wait_until("Treatment B succeeded")
            self.play(FadeIn(b["dcf"], scale=0.5), FadeIn(b["tc"]), run_time=0.8)
            t.wait_until("Treatment A was given")
            self.play(FadeOut(a["dcf"]), FadeIn(a["dc"]), Indicate(a["wt"], color=a["col"]), run_time=0.8)
            self.play(a["dc"].animate.move_to(a["dcf"]), run_time=1.1)
            t.wait_until("Treatment B mostly")
            self.play(FadeOut(b["dcf"]), FadeIn(b["dc"]), Indicate(b["wt"], color=b["col"]), run_time=0.8)
            self.play(b["dc"].animate.move_to(b["dcf"]), run_time=1.1)
            t.wait_until("Stone size decided")
            self.play(FadeIn(note), run_time=0.8)

    def mistakes(self):
        self.slide("mistakes", "Common mistakes", book_section="s-common-mistakes")
        items = kit.bullets(
            [
                r"Reading ``moves together'' as ``one causes the other''.",
                r"Trusting an observational study as much as a randomised one.",
                r"Combining subgroups without checking whether the direction reverses.",
                r"Forgetting the placebo effect.",
                r"Assuming a bigger observational study fixes a biased one.",
            ],
            size=th.SIZE_BODY,
            width=12.0,
            marker_color=th.BAD,
            buff=0.38,
        )
        self.place(items, "top-left")
        items.shift(DOWN * 0.2)
        with self.narrate(
            "Five mistakes come up often. "
            "The first reads moves together as one causes the other. "
            "The second trusts an observational study as much as a randomised one. "
            "The third combines subgroups without checking a plausible confounder. "
            "The fourth forgets the placebo effect. "
            "And the fifth assumes a bigger observational study fixes a biased one. Size shrinks the noise, "
            "not the bias."
        ) as t:
            for i, cue in enumerate(["The first", "The second", "The third", "The fourth", "And the fifth"]):
                t.wait_until(cue)
                self.play(FadeIn(items[i], shift=RIGHT * 0.15), run_time=0.6)
