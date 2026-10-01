"""Chapter 28, school tier: next-word probabilities, likelihood, and test scores.

Teaches from content/chapters/28-statistics-inside-language-models/school.md.

Numbers (checked with numpy and scipy in a scratch script):

- Illustration, next word after "The capital of France is": Paris 0.86,
  a 0.05, the 0.04, located 0.03, banana 0.0001, every other word 0.0199.
  They add to 1 (shown rounded: 0.86, 0.05, 0.04, 0.03, about 0, 0.02).
- Illustration, training on "The cat sat on the mat": five candidates start
  at 0.2 each (sum 1) and end at mat 0.55, floor 0.2, sofa 0.12, roof 0.05,
  other 0.08 (sum 1). Interpolating between two distributions keeps the sum
  at 1 throughout.
- Worked example: P(good, morning) = 0.5 x 0.6 = 0.30, against 0.05 for a
  worse model.
- Illustration, drawing the next word after "I'd like a cup of": tea 0.5,
  coffee 0.3, water 0.15, cocoa 0.05, shown as 20 slips (10, 6, 3, 1).
  Six seeded draws, kit.rng(2804): tea, water, tea, coffee, tea, coffee.
- Illustration, a model whose true accuracy is 0.6 on 150-question tests:
  the standard deviation of the score is sqrt(0.6 x 0.4 / 150) = 0.04
  exactly. 123 simulated tests, kit.rng(2816), have sd 0.0405; the first
  three score 0.56, 0.62, 0.59. The slide marks 0.6 +/- 0.04.
- Worked example: p-hat = 90/150 = 0.60; SE = sqrt(0.60 x 0.40 / 150) =
  sqrt(0.0016) = 0.04; one SE either side is 0.56 to 0.64.
- Close scores (the tier's question 4): 61% and 63% on 100 questions;
  SE = sqrt(0.61 x 0.39 / 100) = 0.0488 and sqrt(0.63 x 0.37 / 100) =
  0.0483, about 5 percentage points each, against a 2-point gap.
"""

from manim import *

import kit
from kit import theme as th


def word_bars(words, probs, colors, height=3.0, bar_w=1.0, gap=0.55, shown=None, name_size=th.SIZE_LABEL):
    """A bar chart of next-word probabilities, one labelled bar per word.

    Returns a VGroup with `base`, `bars`, `names`, and `values` attributes.
    """
    n = len(words)
    total = n * bar_w + (n - 1) * gap
    base = Line([-total / 2 - 0.2, 0, 0], [total / 2 + 0.2, 0, 0], color=th.INK_3, stroke_width=th.STROKE_AXIS)
    bars, names, values = VGroup(), VGroup(), VGroup()
    for i, (w, p) in enumerate(zip(words, probs)):
        x = -total / 2 + bar_w / 2 + i * (bar_w + gap)
        h = max(p * height, 0.02)
        bar = Rectangle(width=bar_w, height=h, fill_color=colors[i], fill_opacity=0.85, stroke_width=0)
        bar.move_to([x, h / 2, 0])
        bars.add(bar)
        name = kit.label(w, size=name_size, color=th.INK_2)
        name.move_to([x, -0.32, 0])
        names.add(name)
        text = shown[i] if shown else f"{p:.2f}"
        val = kit.math_label(text, size=th.SIZE_LABEL, color=th.INK_3)
        val.next_to(bar, UP, buff=0.12)
        values.add(val)
    group = VGroup(base, bars, names, values)
    group.base, group.bars, group.names, group.values = base, bars, names, values
    return group


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "Statistics inside language models. "
                "Where is all of this hiding inside a model that predicts the next token?"
            )
        )
        self.fill_the_blank()
        self.add_to_one()
        self.training()
        self.chain()
        self.worked_phrase()
        self.generation()
        self.score_moves()
        self.worked_score()
        self.close_scores()
        self.mistakes()
        self.closing_slide(
            [
                r"At each step the model holds a probability for every word, adding to 1.",
                r"A sentence's probability is a product; training makes real text probable.",
                r"Generation draws a word at random, weighted by those probabilities.",
                r"A test score is $\hat p = x/n$, with $\operatorname{SE} = \sqrt{\hat p(1-\hat p)/n}$.",
            ],
            narration=(
                "Here is what to keep. At every step, the model holds a probability for every word it knows, "
                "and those probabilities add up to 1. "
                "A sentence's probability is a product of one probability per word, and training adjusts the "
                "model so that real text gets a high product. "
                "Generation draws the next word at random, weighted by those probabilities. "
                "And a test score is a sample proportion, with a standard error. "
                "This is the last chapter of the book, and every idea in it came from an earlier one."
            ),
            stepping_up=(
                "The undergraduate lecture names the quantity training minimises, cross-entropy, and shows the "
                "temperature and top-p settings that reshape the probabilities before a word is drawn."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def fill_the_blank(self):
        self.slide("fill-the-blank", "Every step fills in a blank", book_section="s-the-idea")
        prompt = kit.prose(r"The capital of France is \rule{1.8cm}{0.5pt}", size=th.SIZE_BODY + 4, width=None)
        words = ["Paris", "a", "the", "located", "banana", "all others"]
        probs = [0.86, 0.05, 0.04, 0.03, 0.0001, 0.0199]
        shown = ["0.86", "0.05", "0.04", "0.03", r"\approx 0", "0.02"]
        cols = [self.color] + [self.colors[1]] * 3 + [th.BAD, th.INK_4]
        chart = word_bars(words, probs, cols, height=3.0, bar_w=1.05, gap=0.9, shown=shown)
        col = VGroup(prompt, chart).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "You ask a chatbot to finish the sentence: the capital of France is. "
            "It answers Paris. "
            "It feels as though it looked up a fact. "
            "What it actually did was keep a probability for every word it knows. "
            "Paris gets a large number, about 0.86. "
            "A few small words that could also come next get a little each. "
            "And banana gets a number so tiny it barely shows. "
            "The model picked Paris because it judged Paris the most likely next word."
        ) as t:
            self.play(FadeIn(prompt), run_time=0.8)
            t.wait_until("What it actually did")
            self.play(Create(chart.base), FadeIn(chart.names), run_time=0.8)
            t.wait_until("Paris gets")
            self.play(GrowFromEdge(chart.bars[0], DOWN), FadeIn(chart.values[0]), run_time=0.9)
            t.wait_until("A few small words")
            self.play(LaggedStart(*[AnimationGroup(GrowFromEdge(chart.bars[i], DOWN), FadeIn(chart.values[i]))
                                    for i in (1, 2, 3, 5)], lag_ratio=0.25), run_time=1.4)
            t.wait_until("And banana")
            self.play(GrowFromEdge(chart.bars[4], DOWN), FadeIn(chart.values[4]), run_time=0.7)
            t.wait_until("The model picked")
            self.play(Circumscribe(VGroup(chart.bars[0], chart.names[0]), color=self.color, buff=0.1), run_time=1.2)

    def add_to_one(self):
        self.slide("add-to-one", "The probabilities add up to one", book_section="s-the-formulas-you-need")
        words = ["Paris", "a", "the", "located", "banana", "others"]
        probs = [0.86, 0.05, 0.04, 0.03, 0.0001, 0.0199]
        cols = [self.color, self.colors[1], self.colors[2], self.colors[3], th.BAD, th.INK_4]
        chart = word_bars(words, probs, cols, height=2.6, bar_w=0.9, gap=0.6,
                          shown=["0.86", "0.05", "0.04", "0.03", r"\approx 0", "0.02"])
        f = kit.formula(r"\sum_{w} p(w) = 1, \qquad p(w) \ge 0 \text{ for every } w")
        strip_len = 11.0
        outline = Rectangle(width=strip_len, height=0.55, stroke_color=th.INK_3, stroke_width=th.STROKE_AXIS)
        zero = kit.math_label("0", size=th.SIZE_LABEL, color=th.INK_3).next_to(outline, LEFT, buff=0.15)
        one = kit.math_label("1", size=th.SIZE_LABEL, color=th.INK_3).next_to(outline, RIGHT, buff=0.15)
        bar_row = VGroup(outline, zero, one)
        note = kit.prose(r"Laid end to end, the bars fill a strip of length exactly 1: the next word is "
                         r"certain to be \textit{something}.", size=th.SIZE_SMALL, color=th.INK_3, width=11.0)
        col = VGroup(chart, bar_row, f, note).arrange(DOWN, buff=0.5)
        self.place(col)
        strip = VGroup()
        x0, length, hgt = outline.get_left()[0], outline.width, outline.height
        for p, c in zip(probs, cols):
            w = p * length
            seg = Rectangle(width=max(w, 0.001), height=hgt, fill_color=c, fill_opacity=0.85, stroke_width=0)
            seg.move_to([x0 + w / 2, outline.get_center()[1], 0])
            strip.add(seg)
            x0 += w
        with self.narrate(
            "These probabilities obey the same rules as every distribution in chapter 5. "
            "None of them is negative, and they add up to exactly 1. "
            "Lay the bars end to end, and they fill a strip of length 1, with nothing left over. "
            "That is the model being certain that the next word will be something in its vocabulary, "
            "even when it is unsure which."
        ) as t:
            self.play(Create(chart.base), FadeIn(chart.names), FadeIn(chart.bars), FadeIn(chart.values), run_time=1.0)
            t.wait_until("None of them")
            self.play(Write(f), run_time=1.2)
            t.wait_until("Lay the bars")
            self.play(Create(outline), FadeIn(zero), FadeIn(one), run_time=0.6)
            self.play(LaggedStart(*[ReplacementTransform(chart.bars[i].copy(), strip[i]) for i in range(len(probs))],
                                  lag_ratio=0.2), run_time=2.0)
            t.wait_until("That is the model")
            self.play(FadeIn(note), run_time=0.8)

    def training(self):
        self.slide("training", "Training makes the real next word likely", book_section="s-the-idea")
        sentence = kit.prose(r"Training text: \textit{The cat sat on the} \textbf{mat}", size=th.SIZE_BODY,
                             width=None)
        words = ["mat", "floor", "sofa", "roof", "other"]
        start = np.array([0.2, 0.2, 0.2, 0.2, 0.2])
        end = np.array([0.55, 0.2, 0.12, 0.05, 0.08])
        cols = [self.color] + [th.INK_4] * 4
        frame = word_bars(words, end, cols, height=4.0, bar_w=1.0, gap=0.7)
        stage = kit.label("Before training", size=th.SIZE_LABEL, color=th.INK_3, weight=SEMIBOLD)
        stage_after = kit.label("After training", size=th.SIZE_LABEL, color=self.color, weight=SEMIBOLD)
        side = kit.bullets(
            [
                r"The real next word in the text is \textit{mat}.",
                r"Training nudges the numbers so that \textit{mat} gets more probability.",
                r"Repeated over billions of sentences: the likelihood idea of chapter 14.",
            ],
            size=th.SIZE_SMALL,
            width=5.2,
        )
        chart = VGroup(frame, stage)
        stage.next_to(frame, UP, buff=0.3).align_to(frame, LEFT)
        left = VGroup(sentence, chart).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(left, side).arrange(RIGHT, buff=0.7)
        self.place(row)
        stage_after.move_to(stage, aligned_edge=LEFT)
        s = ValueTracker(0.0)
        xs = [b.get_center()[0] for b in frame.bars]
        bar_w = frame.bars[0].width
        y0 = frame.base.get_center()[1]
        unit = frame.bars[0].height / end[0]  # screen height of probability 1, after place()

        def bars_now():
            p = (1 - s.get_value()) * start + s.get_value() * end
            g = VGroup()
            for i, x in enumerate(xs):
                h = max(p[i] * unit, 0.02)
                bar = Rectangle(width=bar_w, height=h, fill_color=cols[i], fill_opacity=0.85, stroke_width=0)
                bar.move_to([x, y0 + h / 2, 0])
                val = kit.math_label(f"{p[i]:.2f}", size=th.SIZE_LABEL, color=th.INK_3).next_to(bar, UP, buff=0.12)
                g.add(bar, val)
            return g

        live = always_redraw(bars_now)
        with self.narrate(
            "Training is how the model gets those probabilities right. "
            "It reads real text, such as: the cat sat on the mat. "
            "Suppose it starts by giving every candidate the same share. "
            "The real next word in the text is mat. "
            "Training nudges the model's numbers so that mat gets more probability, and the others give some up. "
            "Repeat this over billions of sentences: it is the likelihood idea of chapter 14, choosing the "
            "settings that make the data you saw as unsurprising as possible."
        ) as t:
            t.wait_until("It reads real text")
            self.play(FadeIn(sentence), run_time=0.8)
            t.wait_until("Suppose it starts")
            self.play(Create(frame.base), FadeIn(frame.names), FadeIn(stage), run_time=0.8)
            self.add(live)
            self.play(FadeIn(live), run_time=0.6)
            t.wait_until("The real next word")
            self.play(FadeIn(side[0], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("Training nudges")
            self.play(FadeIn(side[1], shift=RIGHT * 0.15), run_time=0.6)
            self.play(s.animate.set_value(1.0), ReplacementTransform(stage, stage_after), run_time=3.0)
            t.wait_until("Repeat this over")
            self.play(FadeIn(side[2], shift=RIGHT * 0.15), run_time=0.6)

    def chain(self):
        self.slide("chain", "A sentence is a product of word probabilities", book_section="s-the-formulas-you-need")
        words = ["The", "cat", "sat"]
        terms = [r"p(\text{The})", r"p(\text{cat} \mid \text{The})", r"p(\text{sat} \mid \text{The, cat})"]
        cards = VGroup()
        for w, tex in zip(words, terms):
            word = kit.label(w, size=th.SIZE_BODY + 4, color=th.INK, font=th.SERIF, weight=SEMIBOLD)
            term = kit.formula(tex, size=th.SIZE_MATH_SMALL, color=self.color)
            cards.add(VGroup(word, term).arrange(DOWN, buff=0.35))
        times = [kit.formula(r"\times", size=th.SIZE_MATH_SMALL) for _ in range(2)]
        row = VGroup(cards[0], times[0], cards[1], times[1], cards[2]).arrange(RIGHT, buff=0.45)
        for x in times:
            x.match_y(cards[0][1])
        general = kit.formula(
            r"P(w_1, \ldots, w_T) = p(w_1) \times p(w_2 \mid w_1) \times \cdots \times "
            r"p(w_T \mid w_1, \ldots, w_{T-1})",
            size=th.SIZE_MATH_SMALL,
        )
        read = kit.prose(r"$p(w_t \mid w_1,\ldots,w_{t-1})$: the probability of word $w_t$, given that the words "
                         r"before it were exactly $w_1$ to $w_{t-1}$.", size=th.SIZE_SMALL, color=th.INK_3,
                         width=11.5)
        col = VGroup(row, general, read).arrange(DOWN, buff=0.65)
        self.place(col)
        with self.narrate(
            "How does the model score a whole sentence? "
            "The first word, the, gets its probability. "
            "The second word, cat, gets a probability given that the came first. "
            "The third word, sat, gets a probability given both words before it. "
            "Multiply them together, and you have the probability of the whole sentence. "
            "In general, a sequence's probability is the product of each word's probability, given everything "
            "before it, and training makes this product as large as possible over real text."
        ) as t:
            t.wait_until("The first word")
            self.play(FadeIn(cards[0][0]), FadeIn(cards[0][1], shift=UP * 0.1), run_time=0.8)
            t.wait_until("The second word")
            self.play(FadeIn(times[0]), FadeIn(cards[1][0]), FadeIn(cards[1][1], shift=UP * 0.1), run_time=0.8)
            t.wait_until("The third word")
            self.play(FadeIn(times[1]), FadeIn(cards[2][0]), FadeIn(cards[2][1], shift=UP * 0.1), run_time=0.8)
            t.wait_until("In general")
            self.play(Write(general), run_time=1.8)
            self.play(FadeIn(read), run_time=0.8)

    def worked_phrase(self):
        self.slide("worked-phrase", "Worked example: scoring “good morning”", book_section="s-a-worked-example")
        steps = kit.Derivation(
            [
                r"p(\text{good}) &= 0.5",
                r"p(\text{morning} \mid \text{good}) &= 0.6",
                r"P(\text{good, morning}) &= 0.5 \times 0.6 = 0.30",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.4,
        )
        # Two models compared on the same phrase.
        h = 3.2 / 0.35
        base = Line(LEFT * 2.3, RIGHT * 2.3, color=th.INK_3, stroke_width=th.STROKE_AXIS)
        b1 = Rectangle(width=1.1, height=0.30 * h, fill_color=self.color, fill_opacity=0.85, stroke_width=0)
        b2 = Rectangle(width=1.1, height=0.05 * h, fill_color=th.INK_4, fill_opacity=0.85, stroke_width=0)
        b1.move_to(base.get_center() + LEFT * 1.25, aligned_edge=DOWN)
        b2.move_to(base.get_center() + RIGHT * 1.25, aligned_edge=DOWN)
        v1 = kit.math_label("0.30", size=th.SIZE_LABEL, color=self.color).next_to(b1, UP, buff=0.12)
        v2 = kit.math_label("0.05", size=th.SIZE_LABEL, color=th.INK_3).next_to(b2, UP, buff=0.12)
        n1 = kit.label("This model", size=th.SIZE_LABEL, color=th.INK_2).next_to(b1, DOWN, buff=0.2)
        n2 = kit.label("A worse one", size=th.SIZE_LABEL, color=th.INK_2).next_to(b2, DOWN, buff=0.2)
        chart = VGroup(base, b1, b2, v1, v2, n1, n2)
        note = kit.prose(r"Training moves the numbers toward the model that does better across \textit{every} "
                         r"sentence it reads, not only this one.", size=th.SIZE_SMALL, color=th.INK_3, width=6.0)
        left = VGroup(steps, note).arrange(DOWN, buff=0.7, aligned_edge=LEFT)
        row = VGroup(left, chart).arrange(RIGHT, buff=1.2)
        self.place(row)
        with self.narrate(
            "Midway through a sentence, a model gives probability 0.5 to good as the next word. "
            "Given that good appeared, it gives probability 0.6 to morning. "
            "Step one: multiply. The phrase gets 0.5 times 0.6, which is 0.3. "
            "Step two: a model that gives this phrase 0.3 fits it better than one that gives it only 0.05. "
            "Training nudges the numbers toward the model that does better across every sentence it reads."
        ) as t:
            t.wait_until("Midway through")
            self.play(steps.show(0), run_time=0.8)
            t.wait_until("Given that good")
            self.play(steps.show(1), run_time=0.8)
            t.wait_until("Step one")
            self.play(steps.show(2), run_time=1.0)
            t.wait_until("Step two")
            self.play(Create(base), GrowFromEdge(b1, DOWN), FadeIn(v1), FadeIn(n1), run_time=0.9)
            self.play(GrowFromEdge(b2, DOWN), FadeIn(v2), FadeIn(n2), run_time=0.8)
            t.wait_until("Training nudges")
            self.play(FadeIn(note), run_time=0.8)

    def generation(self):
        self.slide("generation", "Generation draws a word at random", book_section="s-the-idea")
        prompt = kit.prose(r"I'd like a cup of \rule{1.5cm}{0.5pt}", size=th.SIZE_BODY, width=None)
        names = ["tea", "coffee", "water", "cocoa"]
        counts = [10, 6, 3, 1]
        cols = [self.color, self.colors[1], self.colors[2], self.colors[3]]
        slips = VGroup()
        slip_words = []
        for name, c, col in zip(names, counts, cols):
            for _ in range(c):
                box = RoundedRectangle(width=1.25, height=0.55, corner_radius=0.08, fill_color=th.tint(col, 0.18),
                                       fill_opacity=1, stroke_color=col, stroke_width=2)
                word = kit.label(name, size=th.SIZE_LABEL, color=col)
                word.move_to(box)
                slips.add(VGroup(box, word))
                slip_words.append(name)
        slips.arrange_in_grid(rows=4, cols=5, buff=0.16)
        key = kit.prose(r"10 tea, 6 coffee, 3 water, 1 cocoa: probabilities $0.5$, $0.3$, $0.15$, $0.05$.",
                        size=th.SIZE_LABEL, color=th.INK_3, width=None)
        bag = VGroup(prompt, slips, key).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        r = kit.rng(2804)
        picks = [int(r.integers(len(slips))) for _ in range(6)]
        head = kit.label("Same question, six runs", size=th.SIZE_LABEL, color=th.INK_3, weight=SEMIBOLD)
        lines = VGroup()
        for k, j in enumerate(picks):
            run = kit.label(f"Run {k + 1}:", size=th.SIZE_SMALL, color=th.INK_3)
            ans = kit.label(slip_words[j], size=th.SIZE_SMALL, color=cols[names.index(slip_words[j])],
                            weight=SEMIBOLD)
            lines.add(VGroup(run, ans).arrange(RIGHT, buff=0.25))
        lines.arrange(DOWN, buff=0.22, aligned_edge=LEFT)
        col_x = max(ln[0].get_right()[0] for ln in lines) + 0.25
        for ln in lines:
            ln[1].shift(RIGHT * (col_x - ln[1].get_left()[0]))
        right = VGroup(head, lines).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        row = VGroup(bag, right).arrange(RIGHT, buff=1.0, aligned_edge=UP)
        self.place(row)
        self.picks = [slip_words[j] for j in picks]
        with self.narrate(
            "Generation runs the other way. "
            "Once the model has a probability for every candidate word, it has to pick one. "
            "Often it does not take the top choice. "
            "Picture a bag of slips, where likelier words have more slips inside. "
            "Tea has half the slips, so it is drawn half the time. "
            "The model draws one slip at random, writes that word, and moves on. "
            "Ask the same question again, and it may draw a different slip. "
            "The bag has not changed, but a random draw is not required to repeat itself."
        ) as t:
            self.play(FadeIn(prompt), run_time=0.6)
            t.wait_until("Picture a bag")
            self.play(LaggedStart(*[FadeIn(s, scale=0.8) for s in slips], lag_ratio=0.04), run_time=1.6)
            t.wait_until("Tea has half")
            self.play(FadeIn(key), run_time=0.6)
            t.wait_until("The model draws")
            self.play(FadeIn(head), run_time=0.4)
            for k, j in enumerate(picks):
                if k == 2:
                    t.wait_until("Ask the same question")
                rt = 0.9 if k < 2 else 0.7
                self.play(Indicate(slips[j], color=th.INK, scale_factor=1.15), run_time=rt * 0.6)
                self.play(FadeIn(lines[k], shift=RIGHT * 0.15), run_time=rt * 0.4)

    def score_moves(self):
        self.slide("score-moves", "A test score moves with the questions", book_section="s-the-idea")
        n, acc = 150, 0.6
        r = kit.rng(2816)
        first = [r.random(n) < acc for _ in range(3)]
        extra = [float((r.random(n) < acc).mean()) for _ in range(120)]
        scores = [float(f.mean()) for f in first] + extra
        self.sim_sd = float(np.std(scores))

        def grid_for(correct):
            g = VGroup()
            for ok in correct:
                c = self.color if ok else th.RULE_STRONG
                g.add(Square(side_length=0.2, fill_color=c, fill_opacity=1, stroke_width=0))
            g.arrange_in_grid(rows=10, cols=15, buff=0.06)
            return g

        grids = [grid_for(f) for f in first]
        grid_cap = kit.prose(r"One test: 150 questions, right or wrong", size=th.SIZE_LABEL, color=th.INK_3,
                             width=None)
        ax = kit.axes([0.4, 0.8, 0.05], [0, 1, 0.5], width=6.6, height=2.6, show_y_axis=False,
                      x_numbers=[0.4, 0.5, 0.6, 0.7, 0.8], decimals=1)
        ax_cap = kit.prose(r"Scores $\hat p$ from different tests", size=th.SIZE_LABEL, color=th.INK_3, width=None)
        f1 = kit.formula(r"\hat p = \frac{x}{n}", size=th.SIZE_MATH_SMALL)
        f2 = kit.formula(r"\operatorname{SE}(\hat p) = \sqrt{\frac{\hat p(1-\hat p)}{n}}", size=th.SIZE_MATH_SMALL)
        forms = VGroup(f1, f2).arrange(RIGHT, buff=0.8)
        left = VGroup(grid_cap, grids[0]).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        right = VGroup(ax_cap, ax).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        top = VGroup(left, right).arrange(RIGHT, buff=0.7, aligned_edge=DOWN)
        col = VGroup(top, forms).arrange(DOWN, buff=0.6)
        self.place(col)
        # Later grids are built before place(), so they miss the fit. Match the
        # placed grid or the final frame sticks out of the safe area.
        for g in grids[1:]:
            g.replace(grids[0], stretch=True)
        dots = kit.stacked_dots(ax, [v + 1e-9 for v in scores], bin_width=2 / n, color=self.color, radius=0.042,
                                gap=0.012)
        y_br = ax.c2p(0, 0)[1] + 1.95
        spread = Line([ax.c2p(0.56, 0)[0], y_br, 0], [ax.c2p(0.64, 0)[0], y_br, 0], color=th.INK_2, stroke_width=3)
        ends = VGroup(*[Line([x, y_br - 0.1, 0], [x, y_br + 0.1, 0], color=th.INK_2, stroke_width=3)
                        for x in (spread.get_left()[0], spread.get_right()[0])])
        spread_lab = kit.math_label(r"0.6 \pm 0.04", size=th.SIZE_LABEL, color=th.INK_2).next_to(spread, RIGHT,
                                                                                              buff=0.2)
        tags = VGroup(*[kit.math_label(f"{s:.2f}", size=th.SIZE_LABEL, color=self.color) for s in scores[:3]])
        for tg in tags:
            tg.next_to(grids[0], DOWN, buff=0.12).align_to(grids[0], RIGHT)
        with self.narrate(
            "Evaluation is how anyone claims a model is good at something. "
            "Give it 150 test questions, mark each right or wrong, and report the fraction right. "
            "That fraction is a statistic, not a fact carved in stone. "
            "Give the model a different set of similar questions, and the score moves. "
            "And again. "
            "Over many tests, the scores pile up into a distribution of their own, the sampling distribution "
            "of chapter 11. "
            "The score is x over n, and its typical spread is the standard error."
        ) as t:
            t.wait_until("Give it 150")
            self.play(FadeIn(grid_cap), LaggedStart(*[FadeIn(sq) for sq in grids[0]], lag_ratio=0.004),
                      Create(ax), FadeIn(ax_cap), run_time=1.6)
            t.wait_until("That fraction")
            self.play(FadeIn(tags[0]), run_time=0.4)
            self.play(TransformFromCopy(tags[0], dots[0]), run_time=0.7)
            t.wait_until("Give the model a different")
            for k in (1, 2):
                if k == 2:
                    t.wait_until("And again")
                self.play(ReplacementTransform(grids[k - 1], grids[k]), ReplacementTransform(tags[k - 1], tags[k]),
                          run_time=0.8)
                self.play(TransformFromCopy(tags[k], dots[k]), run_time=0.6)
            t.wait_until("Over many tests")
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in dots[3:]], lag_ratio=0.01), run_time=2.4)
            t.wait_until("The score is x over n")
            self.play(Write(f1), run_time=0.8)
            self.play(Write(f2), Create(spread), FadeIn(ends), FadeIn(spread_lab), run_time=1.2)

    def worked_score(self):
        self.slide("worked-score", "Worked example: 90 right out of 150", book_section="s-a-worked-example")
        steps = kit.Derivation(
            [
                r"\hat p &= \frac{90}{150} = 0.60",
                r"\operatorname{SE}(\hat p) &= \sqrt{\frac{0.60 \times 0.40}{150}}",
                r"&= \sqrt{0.0016} = 0.04",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.4,
        )
        line = NumberLine(x_range=[0.5, 0.7, 0.02], length=6.0, color=th.INK_3, stroke_width=th.STROKE_AXIS,
                          include_numbers=False, tick_size=0.06)
        nums = VGroup(*[kit.math_label(f"{v:.2f}", size=th.SIZE_LABEL, color=th.INK_3).next_to(
            line.n2p(v), DOWN, buff=0.18) for v in (0.5, 0.56, 0.6, 0.64, 0.7)])
        band = Rectangle(width=line.n2p(0.64)[0] - line.n2p(0.56)[0], height=0.36, fill_color=th.tint(self.color, 0.3),
                         fill_opacity=1, stroke_width=0).move_to(line.n2p(0.6))
        band.set_z_index(-1)
        dot = Dot(line.n2p(0.6), radius=0.1, color=self.color)
        cap = kit.prose(r"60\% $\pm$ 4 points", size=th.SIZE_SMALL, color=self.color, width=None)
        number = VGroup(line, nums, band, dot)
        cap.next_to(band, UP, buff=0.25)
        verdict = kit.prose(r"A different set of 150 similar questions would typically move the score by about 4 "
                            r"percentage points either way.", size=th.SIZE_SMALL, color=th.INK_3, width=5.8)
        right = VGroup(VGroup(cap, number), verdict).arrange(DOWN, buff=0.6, aligned_edge=LEFT)
        row = VGroup(steps, right).arrange(RIGHT, buff=1.0)
        self.place(row)
        with self.narrate(
            "A finished model is tested on 150 questions and gets 90 right. "
            "Step three: the accuracy is 90 over 150, which is 0.6. "
            "Step four: the standard error is the square root of 0.6 times 0.4, over 150. "
            "That is the square root of 0.0016, which is 0.04. "
            "Step five: state the answer. "
            "The model scored 60 percent, and a different set of 150 similar questions would typically move "
            "that score by about 4 percentage points either way."
        ) as t:
            t.wait_until("Step three")
            self.play(steps.show(0), run_time=0.9)
            t.wait_until("Step four")
            self.play(steps.show(1), run_time=0.9)
            t.wait_until("That is the square root")
            self.play(steps.show(2), run_time=0.9)
            t.wait_until("Step five")
            self.play(Create(line), FadeIn(nums), run_time=0.7)
            self.play(FadeIn(dot, scale=0.5), run_time=0.4)
            t.wait_until("The model scored")
            self.play(GrowFromCenter(band), FadeIn(cap), run_time=0.9)
            self.play(FadeIn(verdict), run_time=0.7)

    def close_scores(self):
        self.slide("close-scores", "Two close scores are not a winner", book_section="s-common-mistakes")
        line = NumberLine(x_range=[0.5, 0.75, 0.05], length=9.0, color=th.INK_3, stroke_width=th.STROKE_AXIS,
                          include_numbers=False, tick_size=0.06)
        nums = VGroup(*[kit.math_label(f"{v:.2f}", size=th.SIZE_LABEL, color=th.INK_3).next_to(
            line.n2p(v), DOWN, buff=0.18) for v in (0.5, 0.55, 0.6, 0.65, 0.7, 0.75)])
        models = [("Model A", 0.61, self.colors[1], 1.5), ("Model B", 0.63, self.color, 0.75)]
        marks = VGroup()
        for name, s, c, dy in models:
            se = float(np.sqrt(s * (1 - s) / 100))
            y = line.get_center()[1] + dy
            seg = Line([line.n2p(s - se)[0], y, 0], [line.n2p(s + se)[0], y, 0], color=c, stroke_width=6)
            caps = VGroup(*[Line([x, y - 0.14, 0], [x, y + 0.14, 0], color=c, stroke_width=4)
                            for x in (seg.get_left()[0], seg.get_right()[0])])
            d = Dot([line.n2p(s)[0], y, 0], radius=0.1, color=c)
            tag = kit.label(f"{name}: {int(round(s * 100))}%", size=th.SIZE_LABEL, color=c, weight=SEMIBOLD)
            tag.next_to(seg, RIGHT, buff=0.3)
            marks.add(VGroup(seg, caps, d, tag))
        plot = VGroup(line, nums, marks)
        se_note = kit.prose(r"100 questions each: $\operatorname{SE} \approx \sqrt{0.6 \times 0.4/100} \approx 0.049$, "
                            r"about 5 points.", size=th.SIZE_SMALL, color=th.INK_2, width=None)
        verdict = kit.prose(r"A 2-point gap sits well inside that margin, so this test cannot tell the two "
                            r"models apart.", size=th.SIZE_SMALL, color=th.BAD, width=11.5)
        col = VGroup(plot, se_note, verdict).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.narrate(
            "Model A scores 61 percent and model B scores 63 percent, on the same 100-question test. "
            "A friend says model B is definitely better. "
            "But with 100 questions, each score has a standard error of about 0.049, roughly 5 percentage points. "
            "Draw each score with that margin, and the two ranges overlap almost completely. "
            "A 2-point gap is well inside the noise: the test has not told you which model is better."
        ) as t:
            self.play(Create(line), FadeIn(nums), run_time=0.8)
            t.wait_until("Model A scores")
            self.play(FadeIn(marks[0][2]), FadeIn(marks[0][3]), run_time=0.6)
            self.play(FadeIn(marks[1][2]), FadeIn(marks[1][3]), run_time=0.6)
            t.wait_until("But with 100")
            self.play(FadeIn(se_note), run_time=0.7)
            t.wait_until("Draw each score")
            for m in marks:
                self.play(GrowFromCenter(m[0]), FadeIn(m[1]), run_time=0.7)
            t.wait_until("A 2-point gap")
            self.play(FadeIn(verdict), run_time=0.7)

    def mistakes(self):
        self.slide("mistakes", "Common mistakes", book_section="s-common-mistakes")
        items = kit.bullets(
            [
                r"Reading a high probability as a guarantee of truth. It measures how unsurprising the words are, "
                r"not whether the fact is right.",
                r"Reporting one benchmark score as the model's fixed ability. It is a statistic, with a "
                r"standard error.",
                r"Declaring a winner from two close scores. A gap inside the standard errors decides nothing.",
                r"Expecting more training text to fix a biased pattern. More of the same skewed text keeps the "
                r"skew.",
                r"Thinking the model always gives its single best answer. It draws from a distribution.",
            ],
            size=th.SIZE_SMALL,
            width=12.4,
            marker_color=th.BAD,
            buff=0.3,
        )
        self.place(items, "top-left")
        with self.narrate(
            "Five mistakes come up again and again. "
            "The first is treating the model's probability as a guarantee of truth. A confident answer can be "
            "wrong. "
            "The second is reporting one benchmark score as the model's fixed ability. "
            "The third is comparing two close scores and declaring a winner. "
            "The fourth is assuming more training text fixes a biased pattern: more data shrinks random noise, "
            "not a systematic tilt. "
            "And the fifth is thinking the model always gives its single best answer."
        ) as t:
            for i, cue in enumerate(["The first is", "The second is", "The third is", "The fourth is",
                                     "And the fifth"]):
                t.wait_until(cue)
                self.play(FadeIn(items[i], shift=RIGHT * 0.15), run_time=0.6)
