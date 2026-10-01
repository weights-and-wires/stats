"""Chapter 21, school tier: many tests, and the Bonferroni fix.

Teaches from content/chapters/21-many-tests-at-once/school.md. Numbers
(checked with numpy):

- 0.95^20 = 0.358; 1 - 0.95^20 = 0.642 (64%).
- Bonferroni: 0.05/20 = 0.0025; 0.03 > 0.0025.
- With the corrected level, 1 - (1 - 0.0025)^20 = 0.0488, at most 0.05.
- 100 simulated searches of 20 true-null tests, p-values uniform (seed
  2101): 104 of the 2000 tests fall below 0.05; 65 of the 100 searches
  have at least one below 0.05; 5 of the 100 have one below 0.0025.
  Over 5000 searches (seed 2102) the rates are 0.640 and 0.047.
- 100 repeats of one true-null test (seed 2124): 5 fall below 0.05.
"""

from manim import *

import kit
from kit import theme as th

M, ALPHA = 20, 0.05


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration="Many tests at once. What breaks when you run a thousand tests?"
        )
        self.canteen()
        self.one_test()
        self.many_searches()
        self.arithmetic()
        self.formulas()
        self.worked_example()
        self.bonferroni_works()
        self.mistakes()
        self.closing_slide(
            [
                r"One test at 5\% gives a false alarm one time in twenty.",
                r"Across $m$ independent tests: $1 - (1-\alpha)^m$. For 20 tests, $0.64$.",
                r"Bonferroni: test each at $\alpha/m$ to keep the whole search at $\alpha$.",
                r"Count every test you ran, not only the ones you report.",
            ],
            narration=(
                "Here is what to keep. A single test at the 5 percent level gives a false alarm one time in "
                "twenty. "
                "Across m independent tests of true claims, the chance of at least one false alarm is one minus "
                "0.95 to the power m, which is 64 percent for twenty tests. "
                "Bonferroni's fix tests each one at alpha over m, so the whole search keeps its 5 percent. "
                "And m must count every test you ran. "
                "The next chapter turns from testing one difference at a time to describing a whole relationship "
                "with a model."
            ),
            stepping_up=(
                "The undergraduate lecture proves Bonferroni needs no independence, adds Holm's sharper "
                "procedure, and controls the false discovery rate instead."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def _tile(self, w=1.5, h=0.75, color=th.RULE_STRONG, fill=th.RAISE):
        return RoundedRectangle(width=w, height=h, corner_radius=0.08, stroke_color=color, stroke_width=2,
                                fill_color=fill, fill_opacity=1)

    def canteen(self):
        self.slide("twenty-snacks", "Twenty snacks, one winner", book_section="s-the-idea")
        tiles = VGroup()
        for i in range(M):
            tile = self._tile()
            name = kit.label(f"Snack {i + 1}", size=th.SIZE_LABEL, color=th.INK_3)
            tiles.add(VGroup(tile, name.move_to(tile)))
        tiles.arrange_in_grid(rows=4, cols=5, buff=(0.25, 0.25))
        win = 12
        words = VGroup(kit.label("Spicy chips", size=th.SIZE_LABEL - 4, color=th.BAD, weight=SEMIBOLD),
                       kit.math_label(r"p = 0.03", size=th.SIZE_LABEL - 4, color=th.BAD)).arrange(DOWN, buff=0.06)
        chips = VGroup(self._tile(color=th.BAD, fill=th.tint(th.BAD, 0.1)), words)
        side = VGroup(
            kit.prose(r"Each snack tested for a link with board exam results.", size=th.SIZE_SMALL, width=4.2),
            kit.prose(r"Each test at the usual $5\%$ level.", size=th.SIZE_SMALL, width=4.2),
            kit.prose(r"One comes back significant. Should it go on the noticeboard?", size=th.SIZE_SMALL,
                      color=th.BAD, width=4.2),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(tiles, side).arrange(RIGHT, buff=0.7)
        self.place(row)
        chips.move_to(tiles[win])
        words.move_to(chips[0])
        with self.narrate(
            "Your school canteen sells 20 different snacks. "
            "A curious teacher wonders whether eating any one of them is linked to doing well in the board exams. "
            "She tests all 20, one at a time, each at the usual 5 percent significance level. "
            "Extra-spicy chips comes back significant. "
            "Before anyone prints that on the noticeboard, ask what happens to a 5 percent rule when you use it "
            "20 times instead of once."
        ) as t:
            self.play(LaggedStart(*[FadeIn(tl, scale=0.9) for tl in tiles], lag_ratio=0.05), run_time=1.6)
            t.wait_until("A curious teacher")
            self.play(FadeIn(side[0]), run_time=0.6)
            t.wait_until("She tests all 20")
            self.play(FadeIn(side[1]), LaggedStart(*[Indicate(tl, color=th.INK_3, scale_factor=1.04)
                                                     for tl in tiles], lag_ratio=0.04), run_time=1.6)
            t.wait_until("Extra-spicy chips")
            self.play(ReplacementTransform(tiles[win], chips), run_time=0.8)
            t.wait_until("Before anyone")
            self.play(FadeIn(side[2]), run_time=0.6)

    def one_test(self):
        self.slide("one-test", "One test: a false alarm one time in twenty", book_section="s-the-idea")
        r = kit.rng(2124)
        p = r.random(100)
        dots = VGroup(*[Circle(radius=0.16, stroke_width=0, fill_color=th.INK_4, fill_opacity=0.5)
                        for _ in range(100)])
        dots.arrange_in_grid(rows=5, cols=20, buff=0.14)
        reds = [i for i, v in enumerate(p) if v < ALPHA]
        cap = kit.prose(r"The same true ``no link'' claim, tested 100 times. Red: wrongly called significant.",
                        size=th.SIZE_SMALL, color=th.INK_3, width=12.0)
        count = kit.prose(rf"{len(reds)} false alarms in 100: about one in twenty.", size=th.SIZE_BODY,
                          color=th.BAD, width=None)
        col = VGroup(cap, dots, count).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "Recall a single test's promise. "
            "If there is truly no link between a snack and exam results, a test at the 5 percent level wrongly "
            "rejects that no-link claim 5 percent of the time. "
            "Picture the same true claim tested a hundred times. "
            "About five of those tests give a false alarm, by pure chance. "
            "Run only one test, and that is a small, tolerable risk."
        ) as t:
            self.play(FadeIn(cap), run_time=0.6)
            t.wait_until("Picture the same")
            self.play(LaggedStart(*[FadeIn(d, scale=0.6) for d in dots], lag_ratio=0.01), run_time=1.6)
            t.wait_until("About five")
            self.play(*[dots[i].animate.set_fill(th.BAD, opacity=1) for i in reds], run_time=0.8)
            self.play(FadeIn(count, shift=UP * 0.1), run_time=0.6)

    def _searches(self, threshold, rng_seed=2101):
        """100 searches of 20 true-null tests, as a 10 by 10 grid of cards."""
        r = kit.rng(rng_seed)
        p = r.random((100, M))
        side, gap = 0.1, 0.02
        cards = VGroup()
        hits = []
        for s in range(100):
            squares = VGroup(*[Square(side_length=side, stroke_width=0, fill_color=th.INK_4, fill_opacity=0.35)
                               for _ in range(M)])
            squares.arrange_in_grid(rows=2, cols=10, buff=gap)
            frame = RoundedRectangle(width=squares.width + 0.1, height=squares.height + 0.1, corner_radius=0.04,
                                     stroke_color=th.RULE, stroke_width=1.5).move_to(squares)
            cards.add(VGroup(frame, squares))
            hits.append([j for j in range(M) if p[s, j] < threshold])
        cards.arrange_in_grid(rows=10, cols=10, buff=(0.12, 0.16))
        return cards, hits

    def many_searches(self):
        self.slide("many-searches", "Twenty tests: a false alarm most of the time", book_section="s-the-idea")
        cards, hits = self._searches(ALPHA)
        lit = [i for i, h in enumerate(hits) if h]
        cap = kit.prose(r"Each card is one search: 20 snacks, none truly linked, each tested at $5\%$.",
                        size=th.SIZE_SMALL, color=th.INK_3, width=12.4)
        tally = kit.prose(rf"{len(lit)} of 100 searches find at least one ``winner''.", size=th.SIZE_BODY,
                          color=th.BAD, width=None)
        col = VGroup(cap, cards, tally).arrange(DOWN, buff=0.35)
        self.place(col)
        with self.narrate(
            "Now run 20 tests, one for each snack, and suppose none of the 20 is truly linked to exam results. "
            "Each card here is one such search, and there are 100 of them. "
            "Light up every test that comes back significant by chance. "
            "Most searches have at least one. "
            f"Out of these 100 searches, {len(lit)} find a winner, even though there is nothing to find. "
            "This is the jelly bean story: test enough colours against acne, and one lines up by chance."
        ) as t:
            self.play(FadeIn(cap), run_time=0.6)
            t.wait_until("Each card here")
            self.play(LaggedStart(*[FadeIn(c) for c in cards], lag_ratio=0.01), run_time=1.6)
            t.wait_until("Light up every")
            self.play(*[cards[s][1][j].animate.set_fill(th.BAD, opacity=1) for s, h in enumerate(hits) for j in h],
                      run_time=1.2)
            t.wait_until("Most searches")
            self.play(*[cards[s][0].animate.set_stroke(th.BAD, width=3) for s in lit], run_time=1.0)
            t.wait_until("Out of these")
            self.play(FadeIn(tally, shift=UP * 0.1), run_time=0.7)

    def arithmetic(self):
        self.slide("the-arithmetic", "Not 20 times 5 percent", book_section="s-the-idea")
        d = kit.Derivation(
            [
                r"P(\text{one test, no false alarm}) &= 0.95",
                r"P(\text{20 tests, no false alarm}) &= (0.95)^{20} \approx 0.358",
                r"P(\text{at least one}) &= 1 - 0.358 = 0.642",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        ax = kit.axes([0, 60, 10], [0, 1, 0.25], width=5.6, height=3.2, x_numbers=[0, 20, 40, 60],
                      y_numbers=[0, 1], x_label="m")
        curve = ax.plot(lambda m: 1 - 0.95 ** m, x_range=[1, 60, 0.5], color=self.color, stroke_width=th.STROKE_CURVE)
        pt = Dot(ax.c2p(20, 1 - 0.95 ** 20), radius=0.08, color=th.BAD)
        guide = DashedLine(ax.c2p(20, 0), ax.c2p(20, 1 - 0.95 ** 20), color=th.BAD, stroke_width=2)
        tag = kit.math_label(r"0.64", size=th.SIZE_LABEL, color=th.BAD).next_to(pt, UL, buff=0.1)
        name = kit.math_label(r"1 - 0.95^m", size=th.SIZE_LABEL, color=self.color).move_to(ax.c2p(45, 0.7))
        plot = VGroup(ax, curve, guide, pt, tag, name)
        note = kit.prose(r"This needs the 20 tests to be independent. Adding, $20 \times 5\% = 100\%$, is wrong: "
                         r"a probability never passes 1.", size=th.SIZE_SMALL, color=th.INK_3, width=5.8)
        left = VGroup(d, note).arrange(DOWN, buff=0.55, aligned_edge=LEFT)
        row = VGroup(left, plot).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "The answer is not 20 times 5 percent. "
            "Work it the other way round. "
            "The chance that one test does not give a false alarm is 0.95. "
            "If the 20 tests are independent, the chance that none of them does is 0.95 multiplied by itself "
            "20 times, about 0.358. "
            "The chance of at least one false alarm is what is left: about 0.64. "
            "As the number of tests grows, that chance climbs towards certainty, but it never passes one, as "
            "20 times 5 percent would."
        ) as t:
            t.wait_until("The chance that one")
            self.play(d.show(0), run_time=0.9)
            t.wait_until("If the 20 tests")
            self.play(d.show(1), run_time=0.9)
            t.wait_until("The chance of at least")
            self.play(d.show(2), run_time=0.9)
            t.wait_until("As the number")
            self.play(Create(ax), run_time=0.6)
            self.play(Create(curve), FadeIn(name), run_time=1.4)
            self.play(Create(guide), FadeIn(pt), FadeIn(tag), FadeIn(note), run_time=0.8)

    def formulas(self):
        self.slide("formulas", "The formula, and the fix", book_section="s-the-formulas-you-need")
        f1 = kit.callout("result", kit.formula(r"P(\text{at least one false alarm}) = 1 - (1-\alpha)^m",
                                               size=th.SIZE_MATH_SMALL),
                         self.tier, title="Without a fix: m independent tests, all true nulls", width=11.0)
        f2 = kit.callout("definition", kit.formula(r"\alpha^* = \frac{\alpha}{m}"), self.tier,
                         title="Bonferroni: test each hypothesis at", width=11.0)
        f3 = kit.prose(r"Then the chance of even one false alarm across all $m$ stays at or below $\alpha$: "
                       r"$5\%$ for the whole search, not for each snack.", size=th.SIZE_SMALL, color=th.INK_2,
                       width=11.0)
        col = VGroup(f1, f2, f3).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "Here is the general rule. "
            "Write alpha for the level of one test, usually 0.05, and m for the number of independent tests, all "
            "of true claims. "
            "With no fix, the chance of at least one false alarm is one minus one minus alpha, to the power m. "
            "The fix is due to Bonferroni. "
            "Make each test harder to pass: test it at alpha divided by m. "
            "Then the chance of even one false alarm across the whole batch stays at or below alpha."
        ) as t:
            t.wait_until("With no fix")
            self.play(FadeIn(f1, shift=UP * 0.1), run_time=0.8)
            t.wait_until("Make each test")
            self.play(FadeIn(f2, shift=UP * 0.1), run_time=0.8)
            t.wait_until("Then the chance")
            self.play(FadeIn(f3), run_time=0.7)

    def worked_example(self):
        self.slide("worked-example", "Spicy chips, judged against the whole search",
                   book_section="s-a-worked-example")
        steps = kit.Derivation(
            [
                r"1 - (0.95)^{20} &= 0.642",
                r"\alpha^* &= \frac{0.05}{20} = 0.0025",
                r"0.03 &> 0.0025",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        labels = VGroup(*[kit.prose(s, size=th.SIZE_LABEL, color=self.color, width=None) for s in
                          ["Step 1: no correction", "Step 2: Bonferroni", "Step 3: compare"]])
        for lab, line in zip(labels, steps.lines):
            lab.next_to(line, LEFT, buff=0.5)
        left = VGroup(labels, steps)
        line = NumberLine(x_range=[0, 0.06, 0.01], length=6.0, color=th.INK_3, stroke_width=th.STROKE_AXIS,
                          include_numbers=False)
        nums = VGroup(*[kit.math_label(f"{v:.2f}", size=th.SIZE_LABEL - 2).next_to(line.n2p(v), DOWN, buff=0.18)
                        for v in (0, 0.02, 0.04, 0.06)])
        old = DashedLine(line.n2p(0.05) + DOWN * 0.1, line.n2p(0.05) + UP * 1.1, color=th.INK_4, stroke_width=3)
        new = DashedLine(line.n2p(0.0025) + DOWN * 0.1, line.n2p(0.0025) + UP * 1.1, color=self.color, stroke_width=3)
        old_t = kit.math_label(r"0.05", size=th.SIZE_LABEL, color=th.INK_4).next_to(old, UP, buff=0.1)
        new_t = kit.math_label(r"0.0025", size=th.SIZE_LABEL, color=self.color).next_to(new, UP, buff=0.1)
        chip = Dot(line.n2p(0.03) + UP * 0.35, radius=0.1, color=th.BAD)
        chip_t = kit.prose("chips", size=th.SIZE_LABEL, color=th.BAD, width=None).next_to(chip, UP, buff=0.12)
        bar = VGroup(line, nums, old, new, old_t, new_t, chip, chip_t)
        verdict = kit.prose(r"Under the corrected bar, the chips result is no longer significant.",
                            size=th.SIZE_SMALL, color=th.INK_2, width=12.0)
        col = VGroup(left, bar, verdict).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.narrate(
            "Back to the canteen, with 20 snacks and alpha equal to 0.05. "
            "Step one: with no correction, the chance of a false alarm somewhere is 0.642. "
            "Step two: Bonferroni's level is 0.05 over 20, which is 0.0025. "
            "Step three: the chips test returned a p-value of 0.03. "
            "Against the old bar of 0.05, it passes. "
            "Against the corrected bar of 0.0025, it does not. "
            "A 3 percent chance of seeing this by luck is not surprising when chance had 20 tries at it."
        ) as t:
            t.wait_until("Step one")
            self.play(steps.show(0), FadeIn(labels[0]), run_time=0.9)
            t.wait_until("Step two")
            self.play(steps.show(1), FadeIn(labels[1]), run_time=0.9)
            t.wait_until("Step three")
            self.play(steps.show(2), FadeIn(labels[2]), Create(line), FadeIn(nums), FadeIn(chip), FadeIn(chip_t),
                      run_time=1.0)
            t.wait_until("Against the old")
            self.play(Create(old), FadeIn(old_t), run_time=0.7)
            t.wait_until("Against the corrected")
            self.play(Create(new), FadeIn(new_t), run_time=0.7)
            t.wait_until("A 3 percent")
            self.play(FadeIn(verdict), run_time=0.7)

    def bonferroni_works(self):
        self.slide("the-fix-works", "The same searches, judged at 0.0025", book_section="s-the-formulas-you-need")
        cards, hits = self._searches(ALPHA / M)
        lit = [i for i, h in enumerate(hits) if h]
        cap = kit.formula(r"1 - (1 - 0.0025)^{20} \approx 0.049 \le 0.05", size=th.SIZE_MATH_SMALL)
        tally = kit.prose(rf"Now {len(lit)} of the same 100 searches find a ``winner''.", size=th.SIZE_BODY,
                          color=self.color, width=None)
        col = VGroup(cap, cards, tally).arrange(DOWN, buff=0.35)
        self.place(col)
        with self.narrate(
            "Here are the same 100 searches, with every test now judged at 0.0025. "
            "Nearly all the red has gone. "
            f"Only {len(lit)} searches still find a winner, close to the 5 percent you wanted for the whole search. "
            "The formula agrees: one minus 0.9975 to the power 20 is about 0.049."
        ) as t:
            self.play(LaggedStart(*[FadeIn(c) for c in cards], lag_ratio=0.01), run_time=1.4)
            t.wait_until("Nearly all")
            self.play(*[cards[s][1][j].animate.set_fill(th.BAD, opacity=1) for s, h in enumerate(hits) for j in h],
                      *[cards[s][0].animate.set_stroke(th.BAD, width=3) for s in lit], run_time=1.0)
            t.wait_until("Only 5")
            self.play(FadeIn(tally, shift=UP * 0.1), run_time=0.7)
            t.wait_until("The formula agrees")
            self.play(Write(cap), run_time=1.0)

    def mistakes(self):
        self.slide("mistakes", "Common mistakes", book_section="s-common-mistakes")
        items = kit.bullets(
            [
                r"Testing many things and reporting only the one that ``worked''.",
                r"Treating a small p-value from a big batch as strong evidence, without asking how many tests ran.",
                r"Repeating a test on the same data until a low p-value turns up.",
                r"Forgetting that $5\%$ is per test: ten plain tests carry far more than $5\%$ together.",
                r"Dividing by the wrong $m$. It must count every test, including the unreported ones.",
            ],
            size=th.SIZE_SMALL,
            width=12.4,
            marker_color=th.BAD,
            buff=0.34,
        )
        self.place(items, "top-left")
        with self.narrate(
            "Five mistakes come up again and again. "
            "The first is testing many things and reporting only the winner, which turns a search into a "
            "manufactured discovery. "
            "The second is trusting a small p-value without asking how many other tests ran beside it. "
            "The third is testing again and again until a low p-value turns up, then stopping. "
            "The fourth is forgetting that the 5 percent rule is per test. "
            "The fifth is dividing by the wrong m: it must count every test, including the ones never reported."
        ) as t:
            for row, cue in zip(items, ["The first", "The second", "The third", "The fourth", "The fifth"]):
                t.wait_until(cue)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.6)
