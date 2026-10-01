"""Chapter 9, school tier: binomial, Poisson, and normal.

Teaches from content/chapters/09-the-standard-families/school.md. Numbers
(checked with scipy):

- Binomial, n = 20, p = 0.04: pmf 0.442, 0.368, 0.146, 0.036, 0.006 for
  k = 0..4; mean np = 0.8, variance np(1 - p) = 0.768.
- Poisson, lambda = 5: pmf peaks at k = 4 and 5 (0.1755 each).
- Binomial(10000, 0.0002) against Poisson(2): largest pmf gap 2.7e-5, so
  "under 0.0001"; P(X = 2) = 0.2707 for both to four places.
- Normal rule: P(|Z| < 1) = 0.683, P(|Z| < 2) = 0.954, P(|Z| < 3) = 0.997.
- Worked example 1: C(15,1)(0.04)(0.96)^14 = 15 x 0.04 x 0.5647 = 0.3388.
  The pmf for n = 15: 0.542, 0.339, 0.099, 0.018, 0.002.
- Worked example 2: Z = (750 - 800)/50 = -1; Phi(-1) = 0.1587.
"""

from manim import *
from scipy import stats

import kit
from kit import theme as th


def pmf_bars(ax, ks, probs, color, width=0.62, opacity=0.35, stroke=1.5):
    """Separate bars of a probability mass function, one per value of k."""
    group = VGroup()
    for k, p in zip(ks, probs):
        p0, p1 = ax.c2p(k - width / 2, 0), ax.c2p(k + width / 2, max(p, 0))
        h = max(p1[1] - p0[1], 1e-3)
        r = Rectangle(width=p1[0] - p0[0], height=h, fill_color=color, fill_opacity=opacity,
                      stroke_color=color, stroke_width=stroke if p > 0 else 0)
        r.move_to([(p0[0] + p1[0]) / 2, p0[1] + h / 2, 0])
        group.add(r)
    return group


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "The standard families. Which distributions keep appearing, and why those?"
            )
        )
        self.three_questions()
        self.binomial()
        self.poisson()
        self.poisson_shortcut()
        self.normal()
        self.rule()
        self.formulas()
        self.worked_binomial()
        self.worked_normal()
        self.mistakes()
        self.closing_slide(
            [
                r"Binomial: successes in $n$ independent trials with the same $p$.",
                r"Poisson: events in a span, given only a rate $\lambda$; mean and variance both $\lambda$.",
                r"Normal: a measurement built from many small errors; 68, 95, 99.7.",
                r"Standardise with $Z = (x - \mu)/\sigma$.",
            ],
            narration=(
                "Here is what to keep. A count of successes in a fixed number of independent trials, each with "
                "the same chance, is binomial. "
                "A count of events over a span of time or space, given only an average rate, is Poisson, and its "
                "mean and variance are both λ. "
                "A measurement built from many small, independent sources of variation is normal, and the "
                "68, 95, 99.7 rule describes its spread. "
                "To use the rule or a table, standardise first. "
                "Every family so far describes one quantity on its own. The next chapter is Several variables at once."
            ),
            stepping_up=(
                "The undergraduate lecture builds each family from its own random experiment, derives the Poisson "
                "as a limit of binomials, and adds the geometric, exponential, gamma, and beta."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def three_questions(self):
        self.slide("three-questions", "Three questions, three kinds of randomness", book_section="s-the-idea")
        c = self.colors
        # A batch of 20 bulbs.
        bulbs = VGroup(*[Circle(radius=0.15, stroke_color=th.INK_3, stroke_width=2, fill_color=th.RAISE,
                                fill_opacity=1) for _ in range(20)]).arrange_in_grid(2, 10, buff=0.12)
        bulbs[6].set_fill(th.BAD, 1).set_stroke(th.BAD)
        # Calls through one day.
        day = Line(LEFT * 1.9, RIGHT * 1.9, color=th.INK_3, stroke_width=th.STROKE_AXIS)
        r = kit.rng(901)
        times = np.sort(r.uniform(0, 1, 5))
        ticks = VGroup(*[Line(UP * 0.0, UP * 0.45, color=c[1], stroke_width=5).move_to(
            day.point_from_proportion(v) + UP * 0.225) for v in times])
        ends = VGroup(kit.label("0 h", size=th.SIZE_LABEL - 2).next_to(day.get_left(), DOWN, 0.12),
                      kit.label("24 h", size=th.SIZE_LABEL - 2).next_to(day.get_right(), DOWN, 0.12))
        calls = VGroup(day, ticks, ends)
        # Lifetimes: a bell on a continuous axis.
        ax = kit.axes([650, 950, 50], [0, 0.009, 0.003], width=3.6, height=1.3, show_y_axis=False,
                      x_numbers=[700, 800, 900])
        bell = kit.density(ax, lambda x: stats.norm.pdf(x, 800, 50), color=c[2])
        life = VGroup(ax, bell)

        def column(question, picture, kind, color):
            q = kit.prose(question, size=th.SIZE_SMALL, color=th.INK, width=3.6)
            k = kit.label(kind, size=th.SIZE_LABEL, color=color, weight=SEMIBOLD)
            box = VGroup(q, picture, k).arrange(DOWN, buff=0.45)
            return box

        cols = VGroup(
            column("How many of today's 20 test bulbs are defective?", bulbs, "A count of trials", c[0]),
            column("How many complaint calls will arrive tomorrow?", calls, "A count over time", c[1]),
            column("How long will one bulb last before it burns out?", life, "A measurement", c[2]),
        ).arrange(RIGHT, buff=0.45, aligned_edge=UP)
        for col in cols:
            col[1].move_to([col[1].get_x(), cols[0][1].get_y(), 0])
        # The kind labels sit under the lowest picture (the bell is the tallest).
        kind_y = min(c[1].get_bottom()[1] for c in cols) - 0.35
        for col in cols:
            col[2].move_to([col[2].get_x(), kind_y - col[2].height / 2, 0])
        self.place(cols)
        with self.narrate(
            "A company makes light bulbs by the million, and it asks three questions. "
            "How many bulbs in today's test batch of 20 will be defective? "
            "How many complaint calls will the helpline receive tomorrow? "
            "And how long will a given bulb last before it burns out? "
            "The first counts outcomes of a fixed number of trials. The second counts events over a stretch of "
            "time. The third is a measurement on a continuum. "
            "Each kind has its own standard family."
        ) as t:
            t.wait_until("How many bulbs")
            self.play(FadeIn(cols[0][0]), LaggedStart(*[FadeIn(b, scale=0.6) for b in bulbs], lag_ratio=0.04),
                      run_time=1.4)
            t.wait_until("How many complaint")
            self.play(FadeIn(cols[1][0]), Create(day), FadeIn(ends), run_time=0.8)
            self.play(LaggedStart(*[FadeIn(k, shift=DOWN * 0.1) for k in ticks], lag_ratio=0.25), run_time=1.2)
            t.wait_until("And how long")
            self.play(FadeIn(cols[2][0]), Create(ax), FadeIn(bell), run_time=1.2)
            t.wait_until("The first counts")
            self.play(FadeIn(cols[0][2]), run_time=0.6)
            t.wait_until("The second counts")
            self.play(FadeIn(cols[1][2]), run_time=0.6)
            t.wait_until("The third is")
            self.play(FadeIn(cols[2][2]), run_time=0.6)

    def binomial(self):
        self.slide("binomial", "Bernoulli trials add up to a binomial", book_section="s-the-idea")
        n, p = 20, 0.04
        bulbs = VGroup(*[Circle(radius=0.2, stroke_color=th.INK_3, stroke_width=2, fill_color=th.RAISE,
                                fill_opacity=1) for _ in range(n)]).arrange_in_grid(4, 5, buff=0.2)
        cap = kit.label("One batch of 20 bulbs", size=th.SIZE_LABEL, color=th.INK_3)
        count = kit.math_label(r"X = 0", size=th.SIZE_BODY, color=self.color)
        left = VGroup(cap, bulbs, count).arrange(DOWN, buff=0.35)
        ax = kit.axes([-0.55, 6, 1], [0, 0.55, 0.1], width=6.0, height=3.1, show_y_axis=False,
                      x_numbers=[0, 1, 2, 3, 4, 5], x_label=r"\text{defective in the batch}")
        pmf = pmf_bars(ax, range(6), stats.binom.pmf(range(6), n, p), color=self.colors[1], opacity=0,
                       stroke=3)
        key = kit.legend([(r"\text{batches tested}", self.color), (r"\text{binomial},\ n = 20,\ p = 0.04",
                                                                    self.colors[1])])
        key.next_to(ax, UP, buff=0.12).align_to(ax, RIGHT)
        right = VGroup(ax, pmf, key)
        row = VGroup(left, right).arrange(RIGHT, buff=1.0)
        self.place(row)
        # Bars 0.8 wide, centred on each count, with empty bins between them.
        edges = np.array([-0.4, 0.4, 0.6, 1.4, 1.6, 2.4, 2.6, 3.4, 3.6, 4.4, 4.6, 5.4])
        values: list[int] = []
        r = kit.rng(902)

        def heights():
            vals = np.asarray(values, dtype=int)
            out = []
            for k in range(6):
                out.extend([np.mean(vals == k), 0.0])
            return np.array(out[:-1])

        def target():
            return kit.bars(ax, edges, heights(), color=self.color, fill_opacity=0.35)

        bars = kit.bars(ax, edges, np.zeros(11), color=self.color, fill_opacity=0.35)

        def batch(run_time):
            flags = r.random(n) < p
            k = int(flags.sum())
            values.append(k)
            new_count = kit.math_label(rf"X = {k}", size=th.SIZE_BODY, color=self.color).move_to(count)
            anims = [b.animate.set_fill(th.BAD if f else th.RAISE, 1).set_stroke(th.BAD if f else th.INK_3)
                     for b, f in zip(bulbs, flags)]
            self.play(*anims, Transform(count, new_count), run_time=run_time * 0.5)
            self.play(Transform(bars, target()), run_time=run_time * 0.5)

        with self.narrate(
            "Start with one bulb: is it defective, yes or no? "
            "A trial with exactly two outcomes, and a fixed chance p of the one you are counting, is called a "
            "Bernoulli trial. "
            "Testing 20 bulbs is 20 Bernoulli trials. "
            "If the trials are independent and share the same p, the number of defective bulbs is a binomial "
            "random variable. "
            "Here the defect rate is 4 percent. Test batch after batch, and record each count. "
            "Most batches have none or one. "
            "After two thousand batches, the counts settle onto the binomial distribution."
        ) as t:
            self.play(FadeIn(cap), LaggedStart(*[FadeIn(b, scale=0.6) for b in bulbs], lag_ratio=0.03),
                      run_time=1.2)
            t.wait_until("Testing 20 bulbs")
            self.play(FadeIn(count), Create(ax), FadeIn(bars), run_time=1.0)
            t.wait_until("Here the defect")
            for _ in range(4):
                batch(1.2)
            t.wait_until("Most batches")
            for _ in range(4):
                batch(0.8)
            t.wait_until("After two thousand")
            k = (r.random((1992, n)) < p).sum(axis=1)
            values.extend(k.tolist())
            self.play(Transform(bars, target()), run_time=1.2)
            self.play(Create(pmf), FadeIn(key), run_time=1.2)

    def poisson(self):
        self.slide("poisson", "Counting events at a rate: the Poisson", book_section="s-the-idea")
        r = kit.rng(903)
        rows = VGroup()
        tags = VGroup()
        counts = []
        for d in range(5):
            line = Line(LEFT * 2.6, RIGHT * 2.6, color=th.INK_3, stroke_width=th.STROKE_AXIS)
            k = int(r.poisson(5))
            counts.append(k)
            times = np.sort(r.uniform(0, 1, k))
            ticks = VGroup(*[Line(ORIGIN, UP * 0.38, color=self.color, stroke_width=5).move_to(
                line.point_from_proportion(v) + UP * 0.19) for v in times])
            name = kit.label(f"Day {d + 1}", size=th.SIZE_LABEL, color=th.INK_3).next_to(line, LEFT, 0.3)
            tag = kit.math_label(rf"{k}", size=th.SIZE_BODY - 2, color=self.color).next_to(line, RIGHT, 0.35)
            rows.add(VGroup(name, line, ticks))
            tags.add(tag)
        days = VGroup(*[VGroup(a, b) for a, b in zip(rows, tags)]).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        head = kit.label("Calls in each day", size=th.SIZE_LABEL, color=th.INK_3)
        left = VGroup(head, days).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        ax = kit.axes([-0.55, 13, 1], [0, 0.2, 0.05], width=5.4, height=3.2, show_y_axis=False,
                      x_numbers=[0, 2, 4, 6, 8, 10, 12], x_label=r"\text{calls in a day}")
        ks = np.arange(0, 13)
        bars = pmf_bars(ax, ks, stats.poisson.pmf(ks, 5), color=self.color)
        lab = kit.math_label(r"\lambda = 5", size=th.SIZE_BODY - 2, color=self.color).move_to(ax.c2p(10, 0.16))
        right = VGroup(ax, bars, lab)
        row = VGroup(left, right).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "The complaint calls are a different kind of count. "
            "There is no fixed number of calls to test one by one, only a rate: calls arrive at random moments, "
            "at an average of 5 a day, and each moment is essentially independent of the last. "
            "A count of events over a fixed span of time or space, given only an average rate λ, is a Poisson "
            "random variable. "
            "Here λ is 5, and the distribution peaks around 4 and 5 calls, with a long tail to the right."
        ) as t:
            t.wait_until("There is no fixed")
            self.play(FadeIn(head), LaggedStart(*[FadeIn(VGroup(r_[0], r_[1])) for r_ in rows], lag_ratio=0.15),
                      run_time=1.2)
            t.wait_until("and each moment")
            for r_, tag in zip(rows, tags):
                self.play(LaggedStart(*[FadeIn(k, shift=DOWN * 0.1) for k in r_[2]], lag_ratio=0.15),
                          FadeIn(tag), run_time=0.7)
            t.wait_until("A count of events")
            self.play(Create(ax), run_time=0.6)
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.08), FadeIn(lab),
                      run_time=1.6)

    def poisson_shortcut(self):
        self.slide("poisson-shortcut", "The Poisson as a shortcut for the binomial", book_section="s-the-idea")
        ks = np.arange(0, 8)
        b = stats.binom.pmf(ks, 10000, 0.0002)
        q = stats.poisson.pmf(ks, 2)
        ax = kit.axes([-0.55, 8, 1], [0, 0.3, 0.1], width=8.0, height=3.2, show_y_axis=False,
                      x_numbers=list(range(8)), x_label=r"\text{defective bulbs}")
        bb = pmf_bars(ax, ks - 0.2, b, color=self.color, width=0.36)
        qq = pmf_bars(ax, ks + 0.2, q, color=self.colors[1], width=0.36)
        key = kit.legend([(r"\text{binomial},\ n = 10{,}000,\ p = 0.0002", self.color),
                          (r"\text{Poisson},\ \lambda = np = 2", self.colors[1])])
        key.next_to(ax, UP, buff=0.12).align_to(ax, RIGHT)
        plot = VGroup(ax, bb, qq, key)
        note = kit.prose(r"Largest gap between the two: under $0.0001$.", size=th.SIZE_SMALL, color=th.INK_3,
                         width=None)
        col = VGroup(plot, note).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "The Poisson also turns up as a shortcut for the binomial itself, whenever n is large and p is small. "
            "Test ten thousand bulbs at a defect rate of 0.02 percent. "
            "That is a binomial count, and on average it gives 2 defective bulbs. "
            "Now draw the Poisson distribution with the same average, 2. "
            "The two sets of bars are almost the same. "
            "In practice, the binomial count cannot be told apart from a Poisson count."
        ) as t:
            t.wait_until("Test ten thousand")
            self.play(Create(ax), run_time=0.6)
            self.play(LaggedStart(*[GrowFromEdge(x, DOWN) for x in bb], lag_ratio=0.1), FadeIn(key[0]),
                      run_time=1.4)
            t.wait_until("Now draw")
            self.play(LaggedStart(*[GrowFromEdge(x, DOWN) for x in qq], lag_ratio=0.1), FadeIn(key[1]),
                      run_time=1.4)
            t.wait_until("In practice")
            self.play(FadeIn(note), run_time=0.6)

    def normal(self):
        self.slide("normal", "Measurements pile up into a bell", book_section="s-the-idea")
        ax = kit.axes([650, 950, 50], [0, 0.009, 0.003], width=10.5, height=3.8, show_y_axis=False,
                      x_numbers=[650, 700, 750, 800, 850, 900, 950], x_label=r"\text{lifetime (hours)}")
        self.place(ax)
        ax.shift(DOWN * 0.2)
        hist = kit.RunningHistogram(ax, edges=np.arange(650, 950.1, 10), color=self.color, fill_opacity=0.3)
        curve = kit.density(ax, lambda x: stats.norm.pdf(x, 800, 50), color=self.colors[1], fill_opacity=0)
        tag = kit.math_label(r"\mu = 800,\ \sigma = 50", size=th.SIZE_LABEL, color=self.colors[1])
        tag.move_to(ax.c2p(895, 0.0068))
        counter = kit.label("0 bulbs", size=th.SIZE_LABEL, color=th.INK_3).move_to(ax.c2p(690, 0.0075))
        r = kit.rng(904)
        with self.narrate(
            "The bulb lifetime is different again. It is not a count at all, but a measurement that can take any "
            "value on a continuum. "
            "Measure bulbs one batch at a time and plot their lifetimes. "
            "With thousands of bulbs, the lifetimes pile up into a symmetric bell shape, centred on the average "
            "lifetime and thinning out equally in both directions. "
            "This is the normal distribution. "
            "It is the standard shape for a measurement built from many small, independent sources of variation."
        ) as t:
            self.play(Create(ax), FadeIn(hist.bars), run_time=0.8)
            t.wait_until("Measure bulbs")
            total = 0
            for size in [30, 120, 400, 1500, 3000]:
                hist.add(r.normal(800, 50, size))
                total += size
                new = kit.label(f"{total:,} bulbs", size=th.SIZE_LABEL, color=th.INK_3).move_to(counter)
                new.align_to(ax.c2p(655, 0), LEFT)
                self.play(hist.update(), Transform(counter, new), run_time=1.0)
            t.wait_until("This is the normal")
            self.play(Create(curve.curve), FadeIn(tag), run_time=1.2)

    def rule(self):
        self.slide("rule", "The 68–95–99.7 rule", book_section="s-the-idea")
        ax = kit.axes([-3.6, 3.6, 1], [0, 0.45, 0.1], width=8.2, height=3.3, show_y_axis=False,
                      x_numbers=[-3, -2, -1, 0, 1, 2, 3])
        curve = kit.density(ax, stats.norm.pdf, color=self.color, fill_opacity=0)
        hours = VGroup(*[kit.math_label(str(800 + 50 * z), size=th.SIZE_LABEL - 2, color=self.colors[1])
                         .move_to(ax.c2p(z, 0) + DOWN * 0.78) for z in range(-3, 4)])
        zname = kit.math_label("Z", size=th.SIZE_LABEL, color=th.INK_3).move_to(ax.c2p(-3.6, 0) + DOWN * 0.4 + LEFT * 0.3)
        hname = kit.label("hours", size=th.SIZE_LABEL - 2, color=self.colors[1]).move_to(
            ax.c2p(-3.6, 0) + DOWN * 0.78 + LEFT * 0.45)
        bands = VGroup(*[kit.tail(ax, curve.curve, -k, k, color=self.color, opacity=0.22) for k in (3, 2, 1)])
        pct = [("99.7\\%", 3, 0.02), ("95\\%", 2, 0.10), ("68\\%", 1, 0.22)]
        tags = VGroup()
        for text, k, y in pct:
            arrow = DoubleArrow(ax.c2p(-k, y), ax.c2p(k, y), buff=0, color=th.INK_2, stroke_width=2.5,
                                tip_length=0.14, max_tip_length_to_length_ratio=0.2)
            lab = kit.prose(f"${text}$", size=th.SIZE_LABEL, color=th.INK, width=None)
            lab.next_to(arrow, UP, buff=0.05)
            bg = BackgroundRectangle(lab, color=th.CANVAS, fill_opacity=0.85, buff=0.04)
            tags.add(VGroup(arrow, bg, lab))
        plot = VGroup(ax, bands, curve, hours, zname, hname, tags)
        z = kit.formula(r"Z = \frac{x - \mu}{\sigma}")
        zn = kit.prose("How many standard deviations $x$ sits from the mean.", size=th.SIZE_SMALL,
                       color=th.INK_3, width=3.6)
        right = VGroup(z, zn).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "The normal's spread follows a rule worth memorising. "
            "About 68 percent of its values fall within one standard deviation of the mean. "
            "About 95 percent fall within two. "
            "And about 99.7 percent fall within three. "
            "To compare a value with this rule, or with a printed table, convert it to a standard score. "
            "Z counts how many standard deviations the value sits from the mean. "
            "For the bulbs, 850 hours is one standard deviation above 800, so its Z is 1."
        ) as t:
            self.play(Create(ax), Create(curve.curve), run_time=1.0)
            t.wait_until("About 68")
            self.play(FadeIn(bands[2]), FadeIn(tags[2]), run_time=0.8)
            t.wait_until("About 95")
            self.play(FadeIn(bands[1]), FadeIn(tags[1]), run_time=0.8)
            t.wait_until("And about 99.7")
            self.play(FadeIn(bands[0]), FadeIn(tags[0]), run_time=0.8)
            t.wait_until("To compare")
            self.play(Write(z), FadeIn(zname), run_time=1.0)
            t.wait_until("Z counts")
            self.play(FadeIn(zn), run_time=0.6)
            t.wait_until("For the bulbs")
            self.play(FadeIn(hours), FadeIn(hname), run_time=0.8)

    def formulas(self):
        self.slide("formulas", "The formulas you need", book_section="s-the-formulas-you-need")
        setup = kit.prose(r"$n$ trials, $k$ the count you want, $p$ the chance of the counted outcome on one trial, "
                          r"$\lambda$ the average rate.", size=th.SIZE_SMALL, color=th.INK_3, width=12.4)
        b1 = kit.formula(r"P(X = k) = \binom{n}{k}p^k(1-p)^{n-k}", size=th.SIZE_MATH_SMALL)
        b2 = kit.formula(r"\mu = np, \qquad \sigma^2 = np(1-p)", size=th.SIZE_MATH_SMALL, color=self.color)
        p1 = kit.formula(r"P(X = k) = \frac{e^{-\lambda}\lambda^k}{k!}", size=th.SIZE_MATH_SMALL)
        p2 = kit.formula(r"\mu = \lambda, \qquad \sigma^2 = \lambda", size=th.SIZE_MATH_SMALL, color=self.color)
        bin_box = kit.callout("result", VGroup(b1, b2).arrange(DOWN, buff=0.35, aligned_edge=LEFT), self.tier,
                              title="Binomial,  k = 0, 1, …, n", width=6.1)
        poi_box = kit.callout("result", VGroup(p1, p2).arrange(DOWN, buff=0.35, aligned_edge=LEFT), self.tier,
                              title="Poisson,  k = 0, 1, 2, …", width=6.1)
        boxes = VGroup(bin_box, poi_box).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        note = kit.prose(r"Of these two counts, only the Poisson forces mean and variance to be equal. "
                         r"The binomial's variance is $np(1-p)$, not $np$.", size=th.SIZE_SMALL, color=th.INK_2,
                         width=12.4)
        col = VGroup(setup, boxes, note).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        self.place(col)
        band = kit.mark(p2)
        with self.narrate(
            "Here are the formulas in one place. "
            "The binomial probability of exactly k successes in n trials is n choose k, times p to the k, times "
            "one minus p to the n minus k. "
            "Its mean is n p, and its variance is n p times one minus p. "
            "The Poisson probability of exactly k events is e to the minus λ, times λ to the k, over k factorial. "
            "Its mean and its variance are both λ. "
            "Of these two, only the Poisson forces that equality."
        ) as t:
            self.play(FadeIn(setup), run_time=0.6)
            t.wait_until("The binomial probability")
            self.play(FadeIn(bin_box.panel), FadeIn(bin_box[1]), FadeIn(bin_box.tag), Write(b1), run_time=1.2)
            t.wait_until("Its mean is n p")
            self.play(Write(b2), run_time=1.0)
            t.wait_until("The Poisson probability")
            self.play(FadeIn(poi_box.panel), FadeIn(poi_box[1]), FadeIn(poi_box.tag), Write(p1), run_time=1.2)
            t.wait_until("Its mean and its variance")
            self.play(Write(p2), run_time=1.0)
            t.wait_until("Of these two")
            self.play(FadeIn(band), FadeIn(note), run_time=0.8)

    def worked_binomial(self):
        self.slide("worked-binomial", "Exactly one defective bulb in 15", book_section="s-a-worked-example")
        d = kit.Derivation(
            [
                r"n = 15, \quad p = 0.04, \quad k = 1",
                r"P(X = 1) &= \binom{15}{1}(0.04)^1(0.96)^{14}",
                r"&= 15 \times 0.04 \times 0.565",
                r"&\approx 0.339",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        ks = np.arange(0, 6)
        probs = stats.binom.pmf(ks, 15, 0.04)
        ax = kit.axes([-1, 6, 1], [0, 0.6, 0.2], width=5.0, height=3.2, x_numbers=list(range(6)),
                      x_label="k")
        # Manim draws the y-axis at k = 0, through the first bar. Hide it and rule the left edge
        # instead (shifting y_axis itself would shift every c2p point).
        ax.y_axis.set_opacity(0)
        ax.add(Line(ax.c2p(-1, 0), ax.c2p(-1, 0.6), color=th.INK_3, stroke_width=th.STROKE_AXIS))
        # Integer k labels come from the axes; the y labels need one decimal, so set them here.
        for v in (0.2, 0.4, 0.6):
            yl = kit.math_label(f"{v:.1f}", size=th.SIZE_LABEL - 2, color=th.INK_3)
            yl.next_to(ax.c2p(-1, v), LEFT, buff=0.14)
            ax.add(yl)
        bars = pmf_bars(ax, ks, probs, color=th.INK_4, opacity=0.25)
        hi = pmf_bars(ax, [1], [probs[1]], color=self.color, opacity=0.5, stroke=2.5)
        tag = kit.math_label(r"0.339", size=th.SIZE_LABEL, color=self.color).next_to(hi, UP, buff=0.1)
        plot = VGroup(ax, bars, hi, tag)
        row = VGroup(d, plot).arrange(RIGHT, buff=0.9)
        self.place(row)
        with self.narrate(
            "Now a worked example. The factory's defect rate is 4 percent. "
            "In a test batch of 15 bulbs, what is the chance that exactly one is defective? "
            "Here n is 15, p is 0.04, and k is 1. "
            "Put them into the binomial formula. "
            "Fifteen choose one is 15, and 0.96 to the fourteenth is about 0.565. "
            "Multiply, and the answer is about 0.339: roughly a 34 percent chance."
        ) as t:
            self.play(Create(ax), FadeIn(bars), run_time=1.0)
            t.wait_until("Here n is 15")
            self.play(d.show(0), run_time=0.8)
            t.wait_until("Put them into")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("Fifteen choose")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("Multiply")
            self.play(d.show(3), FadeIn(hi), FadeIn(tag), run_time=1.0)

    def worked_normal(self):
        self.slide("worked-normal", "A bulb that fails before 750 hours", book_section="s-a-worked-example")
        d = kit.Derivation(
            [
                r"Z &= \frac{750 - 800}{50} = -1",
                r"P(X < 750) &= P(Z < -1) = \Phi(-1)",
                r"&\approx 0.1587",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        ax = kit.axes([650, 950, 50], [0, 0.009, 0.003], width=5.0, height=3.0, show_y_axis=False,
                      x_numbers=[650, 700, 750, 800, 850, 900, 950], x_label=r"\text{hours}")
        curve = kit.density(ax, lambda x: stats.norm.pdf(x, 800, 50), color=self.color, fill_opacity=0.1)
        shade = kit.tail(ax, curve.curve, 650, 750, color=th.BAD, opacity=0.45)
        cut = kit.vline(ax, 750, stats.norm.pdf(750, 800, 50) + 0.0012, color=th.BAD)
        tag = kit.math_label(r"0.1587", size=th.SIZE_LABEL, color=th.BAD).move_to(ax.c2p(690, 0.0035))
        plot = VGroup(ax, curve, shade, cut, tag)
        read = kit.prose(r"About 15.9\%: not rare, but well short of typical.", size=th.SIZE_SMALL, color=th.INK_3,
                         width=5.4)
        left = VGroup(d, read).arrange(DOWN, buff=0.6, aligned_edge=LEFT)
        row = VGroup(left, plot).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "Bulb lifetimes are normal, with a mean of 800 hours and a standard deviation of 50. "
            "What is the chance that a bulb lasts less than 750 hours? "
            "Step one: standardise. 750 minus 800, over 50, is minus 1. "
            "Step two: read the standard normal table at minus 1. It gives 0.1587. "
            "So about 15.9 percent of bulbs fail before 750 hours: not rare, but well short of typical."
        ) as t:
            self.play(Create(ax), FadeIn(curve), run_time=1.0)
            t.wait_until("Step one")
            self.play(d.show(0), Create(cut), run_time=1.0)
            t.wait_until("Step two")
            self.play(d.show(1), FadeIn(shade), run_time=1.0)
            t.wait_until("It gives")
            self.play(d.show(2), FadeIn(tag), run_time=0.8)
            t.wait_until("So about")
            self.play(FadeIn(read), run_time=0.6)

    def mistakes(self):
        self.slide("mistakes", "Common mistakes", book_section="s-common-mistakes")
        items = kit.bullets(
            [
                r"Using the binomial when trials are not independent, such as drawing without replacement from a "
                r"small batch.",
                r"Forcing a binomial onto events in a span. Calls have no natural $n$: that is a Poisson count.",
                r"Standardising with the wrong sign. $Z = (x - \mu)/\sigma$, not $(\mu - x)/\sigma$.",
                r"Assuming any bell-shaped histogram is normal. Lifetimes cannot go below zero.",
                r"Mixing up spreads. The binomial's variance is $np(1-p)$; of these two counts, only the Poisson "
                r"forces variance equal to mean.",
            ],
            size=th.SIZE_SMALL,
            width=12.4,
            marker_color=th.BAD,
            buff=0.3,
        )
        self.place(items, "top-left")
        with self.narrate(
            "Five mistakes come up again and again. "
            "Using the binomial when the trials are not independent. "
            "Forcing a binomial onto a count of events in a span, which has no natural n. "
            "Standardising with the wrong sign, which flips the tail you should read. "
            "Assuming any bell-shaped histogram is normal. Lifetimes cannot go below zero. "
            "And mixing up spreads: the binomial's variance is n p times one minus p, not n p."
        ) as t:
            for i, cue in enumerate(["Using the binomial", "Forcing a binomial", "Standardising with",
                                     "Assuming any", "And mixing"]):
                t.wait_until(cue)
                self.play(FadeIn(items[i], shift=RIGHT * 0.15), run_time=0.6)
