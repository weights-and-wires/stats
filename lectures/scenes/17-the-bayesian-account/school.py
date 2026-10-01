"""Chapter 17, school tier: prior, likelihood, and posterior for a coin.

Teaches from content/chapters/17-the-bayesian-account/school.md. Numbers
(checked with scipy):

- Candidates theta = 0.3, 0.5, 0.7 with prior 0.25, 0.50, 0.25.
- Likelihood of 8 heads in 10, 45 theta^8 (1 - theta)^2: 0.00145, 0.04395,
  0.23347. Ratio 0.23347 / 0.00145 = 161, "about 160 times".
- Prior x likelihood: 0.000362, 0.02197, 0.05837; sum 0.08070.
- Posterior: 0.0045, 0.2723, 0.7233 (0.4%, 27.2%, 72.3%).
- Posterior mean: 0.3(0.0045) + 0.5(0.2723) + 0.7(0.7233) = 0.644, "0.64".
- P(0.5) + P(0.7) = 0.9955, "99.6%", so {0.5, 0.7} is a 95% credible set.
- More data (kit.rng(1701)): 100 tosses from a coin with theta = 0.7. The
  first 10 hold 8 heads, the first 50 hold 37, all 100 hold 75. Posterior
  for prior (0.25, 0.50, 0.25): after 10, (0.004, 0.272, 0.723); after 50,
  (0.000, 0.006, 0.994); after 100, (0.000, 0.000, 1.000). For prior
  (0.60, 0.30, 0.10): after 10, (0.023, 0.353, 0.624); after 50,
  (0.000, 0.009, 0.991); after 100, (0.000, 0.000, 1.000).
"""

from manim import *
from scipy import stats

import kit
from kit import theme as th

THETAS = np.array([0.3, 0.5, 0.7])
PRIOR = np.array([0.25, 0.50, 0.25])
N, HEADS = 10, 8


def posterior(prior, heads, n):
    w = prior * stats.binom.pmf(heads, n, THETAS)
    return w / w.sum()


def candidate_axes(width=6.0, height=3.0, top=1.0):
    """Axes for three candidate values, with the y-axis hidden."""
    return kit.axes([0.1, 0.9, 0.2], [0, top, top / 4], width=width, height=height, show_y_axis=False,
                    x_numbers=[0.3, 0.5, 0.7], decimals=1)


def candidate_bars(ax, heights, color, bar_width=0.12, opacity=0.75):
    """One bar per candidate value of theta, in axis coordinates."""
    group = VGroup()
    for x, h in zip(THETAS, heights):
        p0 = ax.c2p(x - bar_width / 2, 0)
        p1 = ax.c2p(x + bar_width / 2, max(h, 1e-4))
        rect = Rectangle(width=p1[0] - p0[0], height=max(p1[1] - p0[1], 0.01), fill_color=color,
                         fill_opacity=opacity, stroke_width=0)
        rect.move_to([(p0[0] + p1[0]) / 2, p0[1] + rect.height / 2, 0])
        group.add(rect)
    return group


def bar_tags(bars, texts, color, size=th.SIZE_LABEL):
    return VGroup(*[kit.math_label(s, size=size, color=color).next_to(b, UP, buff=0.12)
                    for b, s in zip(bars, texts)])


def pct(v):
    return rf"{100 * v:.1f}\%"


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "The Bayesian account. What changes when the parameter itself has a distribution?"
            )
        )
        self.coin()
        self.three_parts()
        self.candidates()
        self.formula()
        self.likelihood()
        self.update()
        self.compromise()
        self.more_data()
        self.credible()
        self.mistakes()
        self.closing_slide(
            [
                r"Prior: what you believe before the data.",
                r"Posterior $\propto$ likelihood $\times$ prior, rescaled to add to 1.",
                r"The posterior is a compromise; enough data outweighs the prior.",
                r"A credible set is a probability statement about $\theta$ itself.",
            ],
            narration=(
                "Here is what to keep. The prior is what you believe before the data. "
                "The posterior is the likelihood times the prior, rescaled so that it adds up to 1. "
                "It is a compromise between the two, and with enough data the likelihood wins. "
                "And a credible set makes a direct probability statement about θ, given the data you saw. "
                "The next chapter turns from how much to a different question: whether there is anything "
                "there at all."
            ),
            stepping_up=(
                r"The undergraduate lecture lets $\theta$ take any value in $[0, 1]$, turns the sum into an "
                r"integral, and meets prior-and-data pairs where the answer is exact."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def coin(self):
        self.slide("coin", "A belief before the first toss", book_section="s-the-idea")
        before = kit.callout("note", r"Before tossing: the coin is probably close to fair, but you are not sure.",
                             self.tier, title="Your belief", width=12.4, size=th.SIZE_SMALL)
        tosses = (kit.rng(1701).random(100) < 0.7)[:N]
        tokens = VGroup()
        for head in tosses:
            ring = Circle(radius=0.36, stroke_color=self.color if head else th.INK_4, stroke_width=3,
                          fill_color=th.tint(self.color, 0.15) if head else th.SUNK, fill_opacity=1)
            letter = kit.label("H" if head else "T", size=th.SIZE_BODY, color=self.color if head else th.INK_3,
                               weight=SEMIBOLD).move_to(ring)
            tokens.add(VGroup(ring, letter))
        tokens.arrange(RIGHT, buff=0.28)
        tally = kit.prose(r"8 heads in 10 tosses. How far should your belief move?", size=th.SIZE_BODY,
                          color=th.INK, width=None)
        theta = kit.prose(r"The unknown: $\theta$, the probability the coin lands heads.", size=th.SIZE_SMALL,
                          color=th.INK_3, width=None)
        col = VGroup(before, theta, tokens, tally).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.narrate(
            "Suppose you think a coin might be unfair before you have tossed it even once. "
            "Maybe it looks slightly bent. "
            "You believe it is probably close to fair, but you are not certain. "
            "The unknown quantity is θ, the probability that the coin lands heads. "
            "Now you toss it ten times. "
            "It comes up heads eight times. "
            "Your belief should change, and this lecture is about exactly how much, and why."
        ) as t:
            t.wait_until("You believe it")
            self.play(FadeIn(before, shift=UP * 0.1), run_time=0.8)
            t.wait_until("The unknown quantity")
            self.play(FadeIn(theta), run_time=0.7)
            t.wait_until("Now you toss")
            self.play(LaggedStart(*[FadeIn(tok, scale=0.6) for tok in tokens], lag_ratio=0.35),
                      run_time=t.until("It comes up") + 0.8)
            t.wait_until("Your belief")
            self.play(FadeIn(tally, shift=UP * 0.1), run_time=0.8)

    def three_parts(self):
        self.slide("three-parts", "Prior, likelihood, posterior", book_section="s-the-idea")
        c = self.colors
        cards = VGroup(
            kit.callout("definition", r"What you believe about $\theta$ \textbf{before} the data.", self.tier,
                        title="Prior", width=3.9, size=th.SIZE_SMALL),
            kit.callout("definition", r"How probable the data are under \textbf{each} candidate $\theta$.",
                        self.tier, title="Likelihood", width=3.9, size=th.SIZE_SMALL),
            kit.callout("definition", r"Your updated belief about $\theta$ \textbf{after} the data.", self.tier,
                        title="Posterior", width=3.9, size=th.SIZE_SMALL),
        )
        tallest = max(card.panel.height for card in cards)
        for card in cards:
            top = card.panel.get_top()[1]
            card.panel.stretch_to_fit_height(tallest).align_to([0, top, 0], UP)
            card[1].stretch_to_fit_height(tallest - 0.2).move_to(card.panel.get_left() + RIGHT * 0.055)
            VGroup(card.tag, card.content).align_to(card.panel, UP).shift(DOWN * 0.36)
        cards.arrange(RIGHT, buff=0.75, aligned_edge=UP)
        times = kit.formula(r"\times", color=th.INK_3).move_to((cards[0].get_right() + cards[1].get_left()) / 2)
        arrow = Arrow(cards[1].get_right(), cards[2].get_left(), buff=0.1, color=th.INK_3, stroke_width=4,
                      max_tip_length_to_length_ratio=0.35)
        eg = VGroup(
            kit.prose(r"``Probably near 0.5.''", size=th.SIZE_LABEL, color=c[1], width=3.9),
            kit.prose(r"8 heads is likely if $\theta = 0.9$, almost unthinkable if $\theta = 0.1$.",
                      size=th.SIZE_LABEL, color=c[1], width=3.9),
            kit.prose(r"Given what you believed, and what you saw: what now?", size=th.SIZE_LABEL, color=c[1],
                      width=3.9),
        )
        for e, card in zip(eg, cards):
            e.next_to(card, DOWN, buff=0.35).align_to(card, LEFT)
        group = VGroup(cards, times, arrow, eg)
        self.place(group)
        with self.narrate(
            "Every question in this chapter has three parts. "
            "The prior is what you believe about θ before you see the data. "
            "For the coin, it might say: probably close to 0.5. "
            "The likelihood is how probable the data you saw would be, under each candidate value. "
            "If θ were 0.9, eight heads would be fairly likely. If θ were 0.1, almost unthinkable. "
            "The posterior combines the two. "
            "It is your updated belief: given what you believed, and what you saw, what now?"
        ) as t:
            t.wait_until("The prior is")
            self.play(FadeIn(cards[0], shift=UP * 0.1), run_time=0.7)
            t.wait_until("For the coin")
            self.play(FadeIn(eg[0]), run_time=0.6)
            t.wait_until("The likelihood is")
            self.play(FadeIn(times), FadeIn(cards[1], shift=UP * 0.1), run_time=0.7)
            t.wait_until("If θ were 0.9")
            self.play(FadeIn(eg[1]), run_time=0.6)
            t.wait_until("The posterior combines")
            self.play(GrowArrow(arrow), FadeIn(cards[2], shift=UP * 0.1), run_time=0.8)
            t.wait_until("It is your updated")
            self.play(FadeIn(eg[2]), run_time=0.6)

    def candidates(self):
        self.slide("candidates", "Three candidate biases", book_section="s-the-idea")
        ax = candidate_axes(width=6.4, height=3.4, top=0.6)
        bars = candidate_bars(ax, PRIOR, self.colors[1])
        tags = bar_tags(bars, [r"25\%", r"50\%", r"25\%"], self.colors[1])
        xlab = kit.math_label(r"\theta", size=th.SIZE_BODY, color=th.INK_3).next_to(ax.x_axis, RIGHT, buff=0.2)
        name = kit.label("Prior", size=th.SIZE_LABEL + 2, color=self.colors[1], weight=SEMIBOLD)
        name.next_to(ax, UP, buff=0.2).align_to(ax, LEFT)
        plot = VGroup(ax, bars, tags, xlab, name)
        notes = kit.bullets(
            [
                r"Allow only three values for $\theta$: 0.3, 0.5, and 0.7.",
                r"Probably close to fair, so 0.5 gets the most weight.",
                r"The three add to 100\%: one of them has to be the truth.",
            ],
            size=th.SIZE_SMALL,
            width=5.6,
        )
        row = VGroup(plot, notes).arrange(RIGHT, buff=0.7)
        self.place(row)
        with self.narrate(
            "To start, work with a short list of candidates, which turns the idea into a table. "
            "Allow only three values for the coin's bias: 0.3, 0.5, and 0.7. "
            "You think the coin is probably fair, so you give 0.5 a prior of 50 percent, and 25 percent each to "
            "the others. "
            "The three add up to 100 percent: as far as your model goes, one of them is the truth."
        ) as t:
            self.play(Create(ax), FadeIn(xlab), run_time=0.8)
            t.wait_until("Allow only three")
            self.play(FadeIn(notes[0], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("You think the coin")
            self.play(FadeIn(name), LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.25),
                      run_time=1.2)
            self.play(FadeIn(tags), FadeIn(notes[1], shift=RIGHT * 0.15), run_time=0.7)
            t.wait_until("The three add")
            self.play(FadeIn(notes[2], shift=RIGHT * 0.15), run_time=0.6)

    def formula(self):
        self.slide("bayes-for-a-list", "Multiply, then rescale", book_section="s-the-formulas-you-need")
        f = kit.formula(
            r"P(\theta_i \mid \text{data})", r"=",
            r"\frac{P(\text{data} \mid \theta_i)\, P(\theta_i)}{\sum_j P(\text{data} \mid \theta_j)\, P(\theta_j)}",
        )
        frac = f[2]
        top_line = Line(frac.get_corner(UL), frac.get_corner(UR))
        b_top = Brace(top_line, UP, color=th.INK_4)
        n_top = kit.prose(r"likelihood $\times$ prior", size=th.SIZE_SMALL, color=th.INK_3,
                          width=None).next_to(b_top, UP, buff=0.12)
        bot_line = Line(frac.get_corner(DL), frac.get_corner(DR))
        b_bot = Brace(bot_line, DOWN, color=th.INK_4)
        n_bot = kit.prose(r"the same, added over every candidate: makes the answers add to 1", size=th.SIZE_SMALL,
                          color=th.INK_3, width=None).next_to(b_bot, DOWN, buff=0.12)
        bayes = VGroup(n_top, b_top, f, b_bot, n_bot)
        lik = kit.formula(r"P(\text{data} \mid \theta) = \binom{n}{x}\theta^x(1-\theta)^{n-x}",
                          size=th.SIZE_MATH_SMALL)
        lik10 = kit.formula(r"= \binom{10}{8}\theta^8(1-\theta)^2 = 45\,\theta^8(1-\theta)^2", size=th.SIZE_MATH_SMALL,
                            color=self.color)
        lik_note = kit.prose(r"$x$ heads in $n$ tosses; $\binom{n}{x}$ counts the arrangements.", size=th.SIZE_LABEL,
                             color=th.INK_3, width=None)
        likes = VGroup(lik, lik10, lik_note).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        lik10.shift(RIGHT * 0.6)
        col = VGroup(bayes, likes).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "Bayes' theorem turns this into arithmetic. "
            "For each candidate, multiply its likelihood by its prior. "
            "Then divide by the same product added up over every candidate on your list. "
            "That division rescales the answers so they add up to 1, and the result is the posterior. "
            "For a coin, the likelihood of x heads in n tosses is the binomial formula. "
            "With 8 heads in 10 tosses, it is 45 times θ to the eighth, times 1 minus θ, squared."
        ) as t:
            self.play(Write(f), run_time=1.4)
            t.wait_until("For each candidate")
            self.play(GrowFromCenter(b_top), FadeIn(n_top), run_time=0.8)
            t.wait_until("Then divide")
            self.play(GrowFromCenter(b_bot), FadeIn(n_bot), run_time=0.8)
            t.wait_until("For a coin")
            self.play(Write(lik), FadeIn(lik_note), run_time=1.2)
            t.wait_until("With 8 heads")
            self.play(Write(lik10), run_time=1.2)

    def likelihood(self):
        self.slide("likelihood", "How well each candidate explains 8 heads", book_section="s-a-worked-example")
        L = stats.binom.pmf(HEADS, N, THETAS)
        ax = candidate_axes(width=6.4, height=3.4, top=0.28)
        bars = candidate_bars(ax, L, self.colors[2])
        tags = bar_tags(bars, ["0.00145", "0.04395", "0.23347"], self.colors[2])
        xlab = kit.math_label(r"\theta", size=th.SIZE_BODY, color=th.INK_3).next_to(ax.x_axis, RIGHT, buff=0.2)
        name = kit.label("Likelihood of 8 heads in 10", size=th.SIZE_LABEL + 2, color=self.colors[2], weight=SEMIBOLD)
        name.next_to(ax, UP, buff=0.2).align_to(ax, LEFT)
        plot = VGroup(ax, bars, tags, xlab, name)
        steps = kit.Derivation(
            [
                r"P(\text{data}\mid 0.3) &= 45(0.3)^8(0.7)^2 \approx 0.00145",
                r"P(\text{data}\mid 0.5) &= 45(0.5)^8(0.5)^2 \approx 0.04395",
                r"P(\text{data}\mid 0.7) &= 45(0.7)^8(0.3)^2 \approx 0.23347",
            ],
            size=th.SIZE_MATH_SMALL - 4,
            dim=False,
        )
        note = kit.prose(r"Eight heads is about 160 times likelier under 0.7 than under 0.3.", size=th.SIZE_SMALL,
                         color=th.INK_3, width=5.8)
        side = VGroup(steps, note).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(side, plot).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "Step one: compute the likelihood of the data under each candidate. "
            "If θ is 0.3, eight heads in ten has a probability of only about 0.0015. "
            "If θ is 0.5, it is about 0.044. "
            "If θ is 0.7, it is about 0.23. "
            "Eight heads is roughly 160 times more likely under 0.7 than under 0.3."
        ) as t:
            self.play(Create(ax), FadeIn(xlab), FadeIn(name), run_time=0.8)
            for i, cue in enumerate(["If θ is 0.3", "If θ is 0.5", "If θ is 0.7"]):
                t.wait_until(cue)
                self.play(steps.show(i), GrowFromEdge(bars[i], DOWN), FadeIn(tags[i]), run_time=0.9)
            t.wait_until("Eight heads is roughly")
            self.play(FadeIn(note), run_time=0.7)

    def update(self):
        self.slide("update", "Prior times likelihood, rescaled", book_section="s-a-worked-example")
        L = stats.binom.pmf(HEADS, N, THETAS)
        prod = PRIOR * L
        post = prod / prod.sum()
        rows = [
            ["$0.3$", r"$0.25$", "$0.00145$", "$0.000362$", r"$0.4\%$"],
            ["$0.5$", r"$0.50$", "$0.04395$", "$0.02197$", r"$27.2\%$"],
            ["$0.7$", r"$0.25$", "$0.23347$", "$0.05837$", r"$72.3\%$"],
            ["", "", "sum", "$0.08070$", r"$100\%$"],
        ]
        tab = kit.table(rows, header=[r"$\theta$", "prior", "likelihood", "product", "posterior"],
                        align=["c", "r", "r", "r", "r"], size=th.SIZE_SMALL, col_gap=0.45)
        cols = [VGroup(*[tab.cells[r][c] for r in range(len(tab.cells))]) for c in range(5)]
        ax = candidate_axes(width=5.0, height=3.0, top=0.8)
        prior_bars = candidate_bars(ax, PRIOR, self.colors[1], bar_width=0.06, opacity=0.45).shift(LEFT * 0.2)
        post_bars = candidate_bars(ax, post, self.color, bar_width=0.06).shift(RIGHT * 0.2)
        tags = bar_tags(post_bars, [pct(v) for v in post], self.color, size=th.SIZE_LABEL - 2)
        for tg, pb, qb in zip(tags, prior_bars, post_bars):
            tg.next_to(VGroup(pb, qb), UP, buff=0.12)
        key = kit.legend([(r"\text{prior}", self.colors[1]), (r"\text{posterior}", self.color)])
        key.next_to(ax.c2p(0.1, 0.8), RIGHT, buff=0).align_to(ax.c2p(0.1, 0.8), UP)
        plot = VGroup(ax, prior_bars, post_bars, tags, key)
        row = VGroup(tab, plot).arrange(RIGHT, buff=0.6)
        self.place(row)
        start = candidate_bars(ax, PRIOR, self.color, bar_width=0.06)
        for s_, p_ in zip(start, post_bars):
            s_.set_x(p_.get_x())
        with self.narrate(
            "Step two: multiply each likelihood by its prior. "
            "Step three: add the products, which gives about 0.081, and divide each one by that sum. "
            "Now the numbers add up to 100 percent again. "
            "The candidate 0.7 started with a quarter of your belief, and ends with about 72 percent. "
            "0.5 keeps about 27 percent, and 0.3 under half a percent."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(cols[0]), FadeIn(cols[1]), FadeIn(cols[2]), Create(ax),
                      FadeIn(prior_bars), FadeIn(key), run_time=1.0)
            t.wait_until("Step two")
            self.play(FadeIn(cols[3], shift=RIGHT * 0.1), run_time=0.9)
            t.wait_until("Step three")
            self.play(FadeIn(cols[4], shift=RIGHT * 0.1), run_time=0.9)
            t.wait_until("Now the numbers")
            self.add(start)
            self.play(Transform(start, post_bars), run_time=1.4)
            self.remove(start)
            self.add(post_bars)
            self.play(FadeIn(tags), run_time=0.6)

    def compromise(self):
        self.slide("compromise", "A compromise between prior and data", book_section="s-a-worked-example")
        f = kit.formula(r"\mathbb{E}[\theta \mid \text{data}] = \sum_i \theta_i\, P(\theta_i \mid \text{data})",
                        size=th.SIZE_MATH_SMALL)
        calc = kit.formula(r"\approx (0.3)(0.004) + (0.5)(0.272) + (0.7)(0.723) \approx 0.64", size=th.SIZE_MATH_SMALL,
                           color=self.color)
        top = VGroup(f, calc).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        calc.shift(RIGHT * 0.8)
        line = kit.axes([0.4, 0.9, 0.05], [0, 1, 1], width=11.0, height=0.6, show_y_axis=False,
                        x_numbers=[0.4, 0.5, 0.6, 0.7, 0.8, 0.9], decimals=1)
        y = 0.35

        def marker(x, color, text, up=True):
            d = Dot(line.c2p(x, y), radius=0.11, color=color)
            tag = kit.prose(text, size=th.SIZE_LABEL, color=color, width=None)
            tag.next_to(d, UP if up else DOWN, buff=0.22 if up else 0.5)
            return d, tag

        d_prior, t_prior = marker(0.5, self.colors[1], "prior mean 0.5")
        d_data, t_data = marker(0.8, self.colors[2], r"data: $8/10 = 0.8$")
        d_post, t_post = marker(0.644, self.color, "posterior mean 0.64")
        mover = Dot(line.c2p(0.5, y), radius=0.11, color=self.color)
        plot = VGroup(line, d_prior, t_prior, d_data, t_data, d_post, t_post)
        note = kit.prose(r"With only ten tosses, the prior still has a real say.", size=th.SIZE_SMALL,
                         color=th.INK_3, width=None)
        col = VGroup(top, plot, note).arrange(DOWN, buff=0.7)
        self.place(col)
        mover.move_to(d_prior)
        with self.narrate(
            "Step four: weight each candidate by its posterior probability and add. That is the posterior mean. "
            "Here it comes to about 0.64. "
            "Your prior centred on 0.5. "
            "The data alone said 8 out of 10, which is 0.8. "
            "The posterior mean sits between them: a compromise. "
            "With only ten tosses, the prior still has a real say."
        ) as t:
            self.play(Write(f), run_time=1.2)
            t.wait_until("Here it comes")
            self.play(Write(calc), run_time=1.2)
            t.wait_until("Your prior centred")
            self.play(Create(line), FadeIn(d_prior, scale=0.5), FadeIn(t_prior), run_time=0.9)
            t.wait_until("The data alone")
            self.play(FadeIn(d_data, scale=0.5), FadeIn(t_data), run_time=0.7)
            t.wait_until("The posterior mean sits")
            self.add(mover)
            self.play(mover.animate.move_to(d_post), run_time=1.4)
            self.remove(mover)
            self.add(d_post)
            self.play(FadeIn(t_post), run_time=0.5)
            t.wait_until("With only ten")
            self.play(FadeIn(note), run_time=0.7)

    def more_data(self):
        self.slide("more-data", "Enough tosses outweigh the prior", book_section="s-the-idea")
        tosses = (kit.rng(1701).random(100) < 0.7).astype(int)
        priors = [PRIOR, np.array([0.60, 0.30, 0.10])]
        names = ["Prior near fair", "Prior leaning to 0.3"]
        panels = VGroup()
        bars, tags = [], []
        for prior, name in zip(priors, names):
            ax = candidate_axes(width=5.0, height=2.7, top=1.0)
            b = candidate_bars(ax, prior, self.color)
            tg = bar_tags(b, [rf"{round(100 * v)}\%" for v in prior], self.color)
            head = kit.label(name, size=th.SIZE_LABEL + 2, color=th.INK_2, weight=SEMIBOLD)
            head.next_to(ax, UP, buff=0.55).align_to(ax, LEFT)
            panels.add(VGroup(head, ax, b, tg))
            bars.append(b)
            tags.append(tg)
        panels.arrange(RIGHT, buff=1.0, aligned_edge=DOWN)
        counter_slot = kit.prose(r"Tosses: 100, heads: 75", size=th.SIZE_BODY, color=th.INK, width=None)
        foot = kit.prose(r"Simulated coin with true $\theta = 0.7$. Both posteriors settle on 0.7.",
                         size=th.SIZE_SMALL, color=th.INK_3, width=None)
        col = VGroup(counter_slot, panels, foot).arrange(DOWN, buff=0.5)
        self.place(col)
        anchor = counter_slot.get_center()

        def counter(n, h):
            return kit.prose(rf"Tosses: {n}, heads: {h}", size=th.SIZE_BODY, color=th.INK, width=None
                             ).move_to(anchor)

        shown = counter(0, 0)
        stages = [10, 50, 100]
        with self.narrate(
            "With more data, the likelihood grows more extreme, and eventually outweighs any prior. "
            "Here are two people with different priors. "
            "One thinks the coin is probably fair. The other leans towards 0.3. "
            "Both watch the same simulated coin, whose true bias is 0.7. "
            "After ten tosses, their posteriors still differ. "
            "After fifty, both put more than 99 percent on 0.7. "
            "After a hundred, they agree almost exactly."
        ) as t:
            t.wait_until("Here are two people")
            self.play(FadeIn(shown), *[FadeIn(VGroup(p[0], p[1])) for p in panels], run_time=0.8)
            t.wait_until("One thinks")
            self.play(*[GrowFromEdge(b, DOWN) for g in bars for b in g], *[FadeIn(g) for g in tags], run_time=1.0)
            t.wait_until("Both watch")
            self.play(FadeIn(foot), run_time=0.6)
            for n, cue in zip(stages, ["After ten tosses", "After fifty", "After a hundred"]):
                t.wait_until(cue)
                h = int(tosses[:n].sum())
                anims = [Transform(shown, counter(n, h))]
                for k, prior in enumerate(priors):
                    p = posterior(prior, h, n)
                    nb = candidate_bars(panels[k][1], p, self.color)
                    nt = bar_tags(nb, [rf"{round(100 * v)}\%" for v in p], self.color)
                    anims += [Transform(bars[k], nb), Transform(tags[k], nt)]
                self.play(*anims, run_time=1.2)

    def credible(self):
        self.slide("credible", "Reading a range off the posterior", book_section="s-the-idea")
        L = stats.binom.pmf(HEADS, N, THETAS)
        post = PRIOR * L / (PRIOR * L).sum()
        ax = candidate_axes(width=5.6, height=3.0, top=0.8)
        bars = candidate_bars(ax, post, self.color)
        tags = bar_tags(bars, [pct(v) for v in post], self.color)
        band = RoundedRectangle(width=ax.c2p(0.8, 0)[0] - ax.c2p(0.4, 0)[0], height=3.35, corner_radius=0.1,
                                fill_color=th.MARK, fill_opacity=1, stroke_width=0)
        band.move_to([(ax.c2p(0.4, 0)[0] + ax.c2p(0.8, 0)[0]) / 2, ax.c2p(0, 0)[1] + 1.55, 0]).set_z_index(-1)
        set_tag = kit.prose(r"$\{0.5,\ 0.7\}$ holds $99.6\%$", size=th.SIZE_SMALL, color=th.INK, width=None)
        plot = VGroup(ax, bars, tags)
        cred = kit.callout("result", r"$\{0.5, 0.7\}$ is a 95\% \textbf{credible set}: a probability statement "
                           r"about $\theta$, given these data.", self.tier, title="Credible", width=6.3,
                           size=th.SIZE_SMALL)
        conf = kit.callout("note", r"A \textbf{confidence} interval's 95\% describes how often the "
                           r"\textit{procedure} catches $\theta$ across repeated experiments.", self.tier,
                           title="Confidence", width=6.3, size=th.SIZE_SMALL)
        side = VGroup(cred, conf).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.6)
        self.place(row)
        band.move_to([(ax.c2p(0.4, 0)[0] + ax.c2p(0.8, 0)[0]) / 2, (ax.c2p(0, 0)[1] + tags.get_top()[1]) / 2 + 0.05, 0])
        band.stretch_to_fit_height(tags.get_top()[1] - ax.c2p(0, 0)[1] + 0.25)
        set_tag.next_to(band, UP, buff=0.15)
        with self.narrate(
            "A credible interval is a range of candidates that together hold most of the posterior "
            "probability, commonly 95 percent. "
            "Here 0.5 and 0.7 together hold about 99.6 percent, so they form a 95 percent credible set. "
            "This is a direct probability statement about θ, given the data in front of you. "
            "A confidence interval's 95 percent says something different: how often the procedure catches the "
            "true value across repeated experiments."
        ) as t:
            self.play(Create(ax), FadeIn(bars), FadeIn(tags), run_time=1.0)
            t.wait_until("Here 0.5 and 0.7")
            self.play(FadeIn(band), FadeIn(set_tag), run_time=0.9)
            t.wait_until("This is a direct")
            self.play(FadeIn(cred, shift=UP * 0.1), run_time=0.8)
            t.wait_until("A confidence interval's")
            self.play(FadeIn(conf, shift=UP * 0.1), run_time=0.8)

    def mistakes(self):
        self.slide("mistakes", "Common mistakes", book_section="s-common-mistakes")
        items = kit.bullets(
            [
                r"Treating the posterior mean as a fact. It summarises a belief; another prior gives another mean.",
                r"Reporting a posterior without the prior that produced it.",
                r"Giving a candidate 0\% prior. Zero times any likelihood stays zero, forever.",
                r"Calling a confidence interval a 95\% chance for $\theta$. Only a credible interval says that.",
                r"Forgetting the model. If the truth is not on your list, no amount of data finds it.",
            ],
            size=th.SIZE_SMALL,
            width=12.4,
            marker_color=th.BAD,
            buff=0.3,
        )
        self.place(items, "top-left")
        with self.narrate(
            "Five mistakes come up again and again. "
            "The first is treating the posterior mean as a fact: another prior gives another mean. "
            "The second is reporting a posterior without the prior that produced it. "
            "The third is giving a candidate zero prior. Zero times any likelihood stays zero, forever. "
            "The fourth is reading a confidence interval as a 95 percent chance for θ. "
            "And the fifth is forgetting the model. If the true bias is not on your list, no amount of data "
            "finds it."
        ) as t:
            for i, cue in enumerate(["The first", "The second", "The third", "The fourth", "And the fifth"]):
                t.wait_until(cue)
                self.play(FadeIn(items[i], shift=RIGHT * 0.15), run_time=0.6)
