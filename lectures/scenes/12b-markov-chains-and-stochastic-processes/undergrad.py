"""Chapter 12b, undergraduate tier: Markov chains, absorption, and the Poisson process.

Teaches from content/chapters/12b-markov-chains-and-stochastic-processes/undergrad.md.
Numbers (checked with numpy and scipy):
- Weather chain P = [[.7,.2,.1],[.3,.5,.2],[.2,.3,.5]]. Sunny row of P^2 =
  (0.57, 0.27, 0.16); rain in two days from sunny = 0.7*0.1 + 0.2*0.2 + 0.1*0.5
  = 0.07 + 0.04 + 0.05 = 0.16. Sunny-start distributions: n=1 (0.7, 0.2, 0.1),
  n=2 (0.57, 0.27, 0.16), n=3 (0.512, 0.297, 0.191), n=5 (0.474, 0.313, 0.213),
  n=10 (0.4636, 0.3170, 0.2194), n=20 (0.46341, 0.31707, 0.21951).
- pi = (19/41, 13/41, 9/41) = (0.4634, 0.3171, 0.2195); mean return time to
  sunny 41/19 = 2.158 (about 2.16 days). Every row of P^20 agrees with pi to
  three decimals.
- Gambler's ruin, i = 5, N = 10: p = 0.4 gives h_5 = 0.1164 and 19.18 bets;
  p = 0.5 gives 0.5 and 25 bets. h_i at p = 0.4 for i = 0..10: 0, 0.009, 0.022,
  0.042, 0.072, 0.116, 0.183, 0.284, 0.435, 0.661, 1.
- Random walk on the 4-node graph (edges AB, BC, CD, DA, AC): degrees
  (3, 2, 3, 2), |E| = 5, pi = (0.3, 0.2, 0.3, 0.2); detailed balance on AB:
  0.3 * (1/3) = 0.1 = 0.2 * (1/2).
- Poisson, lambda = 4 per hour: P(gap > 30 min) = e^-2 = 0.1353; given 3 buses
  in 5 minutes, P(exactly one in the first 2) = 3(0.4)(0.6)^2 = 0.432; mean gap
  15 min, mean gap covering a random time 2/lambda = 30 min.
- Worked example: M = [[10/9, 25/27], [0, 10/9]], MR = [[20/27, 7/27],
  [8/9, 1/9]] = [[0.741, 0.259], [0.889, 0.111]]; M1 = (55/27, 10/9) =
  (2.037, 1.111).
Simulations are illustrations with fixed seeds: the weather strip (seed 1201),
ruin paths (1202), long-run fraction of sunny days (1203), Poisson arrivals
(1204), and random arrivals among exponential gaps (1205, 1206).
"""

from manim import *
from scipy import stats

import kit
from kit import theme as th

P = np.array([[0.7, 0.2, 0.1], [0.3, 0.5, 0.2], [0.2, 0.3, 0.5]])
PI = np.array([19, 13, 9]) / 41
STATE_NAMES = ["S", "C", "R"]


def state_colors():
    return [th.WARN, th.INK_4, th.ACCENT]


def xt(ax, vals, fmt="{:g}"):
    """Numbered x ticks with no decimals forced on the y labels."""
    g = VGroup(*[kit.math_label(fmt.format(v), size=th.SIZE_LABEL - 2, color=th.INK_3).next_to(
        ax.c2p(v, ax.y_range[0]), DOWN, buff=0.16) for v in vals])
    ax.add(g)
    return g


def run_chain(rg, steps, start=0):
    """Simulates the weather chain and returns the visited states."""
    x = [start]
    for _ in range(steps):
        x.append(int(rg.choice(3, p=P[x[-1]])))
    return x


def node(text, color, r=0.42, size=th.SIZE_LABEL):
    """A state drawn as a circle with a short maths label."""
    c = Circle(radius=r, stroke_color=color, stroke_width=3, fill_color=th.tint(color, 0.12), fill_opacity=1)
    t = kit.math_label(text, size=size, color=th.INK)
    return VGroup(c, t)


def box(text, color, width=1.5, height=0.62):
    """A state drawn as a rounded box with a plain label."""
    b = RoundedRectangle(width=width, height=height, corner_radius=0.12, stroke_color=color, stroke_width=3,
                         fill_color=th.tint(color, 0.12), fill_opacity=1)
    t = kit.label(text, size=th.SIZE_LABEL, color=th.INK)
    return VGroup(b, t)


def edge(a, b, color=th.INK_3, gap=0.45, off=0.0, tip=0.18):
    """An arrow from mobject `a` to mobject `b`, offset sideways by `off`."""
    d = b.get_center() - a.get_center()
    d = d / np.linalg.norm(d)
    n = np.array([-d[1], d[0], 0.0])
    s = a.get_center() + n * off + d * gap
    e = b.get_center() + n * off - d * gap
    return Arrow(s, e, buff=0, color=color, stroke_width=3, tip_length=tip, max_tip_length_to_length_ratio=0.5)


def edge_tag(arrow, text, away=0.24, color=th.INK_3, size=th.SIZE_LABEL):
    """A small maths label beside the middle of an arrow, on the side of `away`."""
    t = kit.math_label(text, size=size, color=color)
    mid = arrow.get_center()
    d = arrow.get_end() - arrow.get_start()
    d = d / np.linalg.norm(d)
    n = np.array([-d[1], d[0], 0.0])
    if n[1] < -1e-6 or (abs(n[1]) < 1e-6 and n[0] < 0):
        n = -n
    t.move_to(mid + n * away * (1 if away > 0 else -1))
    return t


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide()
        self.markov_matrix()
        self.n_step()
        self.classify()
        self.first_step()
        self.ruin_numbers()
        self.stationary()
        self.limit_theorem()
        self.detailed_balance()
        self.poisson_process()
        self.poisson_properties()
        self.waiting_paradox()
        self.assumptions()
        self.worked_example()
        self.closing_slide(
            [
                r"A chain is a transition matrix, and $P^n$ gives $n$ steps.",
                r"First-step analysis solves absorption and hitting times.",
                r"Finite, irreducible, aperiodic: a unique $\pi$, and $p_{ij}^{(n)} \to \pi_j$.",
                r"A Poisson process has Poisson counts and exponential gaps.",
            ],
            narration=(
                "Here is what to keep. A Markov chain is a transition matrix, and P to the n gives probabilities "
                "n steps ahead. "
                "First-step analysis solves absorption probabilities and expected times. "
                "A finite chain that is irreducible and aperiodic settles on one stationary distribution. "
                "The Poisson process counts arrivals, with Poisson counts and exponential gaps. "
                "The next chapter asks which statistic computed from data makes the best guess at a parameter."
            ),
            stepping_up=(
                "The postgraduate lecture works on countable state spaces, proves the limit theorems by "
                "regeneration and coupling, and adds reversibility, martingales, and branching processes."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def markov_matrix(self):
        self.slide("markov-matrix", "The Markov property and the transition matrix",
                   book_section="s-the-markov-property-and-the-transition-matrix")
        prop = kit.formula(
            r"P(X_{n+1} = j \mid X_n = i,\ \text{past}) = p_{ij}",
            size=th.SIZE_MATH_SMALL,
        )
        tab = kit.table(
            [[r"S", "0.7", "0.2", "0.1"], [r"C", "0.3", "0.5", "0.2"], [r"R", "0.2", "0.3", "0.5"]],
            header=["today", "S", "C", "R"],
            align=["l", "c", "c", "c"],
            size=th.SIZE_BODY,
            col_gap=0.9,
            highlight_rows=[0],
        )
        cap = kit.label("tomorrow", size=th.SIZE_LABEL, color=th.INK_3)
        cap.next_to(tab, UP, buff=0.15).align_to(tab, RIGHT)
        # A simulated run of the chain, one square per day.
        run = run_chain(kit.rng(1201), 13)
        cols = state_colors()
        squares = VGroup()
        for s in run:
            sq = RoundedRectangle(width=0.62, height=0.62, corner_radius=0.08, stroke_width=0,
                                  fill_color=cols[s], fill_opacity=0.9)
            lab = kit.label(STATE_NAMES[s], size=th.SIZE_LABEL, color=th.RAISE, weight=SEMIBOLD)
            lab.move_to(sq)
            squares.add(VGroup(sq, lab))
        squares.arrange(RIGHT, buff=0.14)
        days = kit.label("day 0, 1, 2, ...", size=th.SIZE_LABEL, color=th.INK_3)
        strip = VGroup(squares, days).arrange(DOWN, buff=0.2)
        top = VGroup(prop, VGroup(cap, tab)).arrange(DOWN, buff=0.35)
        col = VGroup(top, strip).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.narrate(
            "Weather depends on yesterday. A Markov chain keeps that dependence as simple as it can be. "
            "Tomorrow depends on the past only through today. "
            "Everything is then one table, the transition matrix. "
            "Row i is the distribution of tomorrow's weather given today's state i. "
            "A sunny day is followed by a sunny day with probability 0.7, and each row sums to 1. "
            "Here is one run of the chain, day by day."
        ) as t:
            t.wait_until("Tomorrow depends")
            self.play(FadeIn(prop), run_time=1.0)
            t.wait_until("Everything is then")
            self.play(FadeIn(tab[1:]), FadeIn(cap), run_time=1.0)
            t.wait_until("Row i is")
            self.play(FadeIn(tab.bands), run_time=0.8)
            t.wait_until("Here is one run")
            self.play(LaggedStart(*[FadeIn(s, shift=RIGHT * 0.1) for s in squares], lag_ratio=0.25),
                      FadeIn(days), run_time=3.0)

    def n_step(self):
        self.slide("n-step", "Two days ahead, by adding over the middle day",
                   book_section="s-n-step-probabilities-and-chapman-kolmogorov")
        ck = kit.formula(
            r"p_{ij}^{(m+n)} = \sum_{k \in S} p_{ik}^{(m)}\, p_{kj}^{(n)}", r"\quad\Longleftrightarrow\quad",
            r"P^{m+n} = P^m P^n",
            size=th.SIZE_MATH_SMALL,
        )
        cols = state_colors()
        start = node("S", cols[0])
        end = node("R", cols[2])
        mids = [node(n, c) for n, c in zip(STATE_NAMES, cols)]
        xs, ys = [-2.6, 0.0, 2.6], [1.15, 0.0, -1.15]
        start.move_to([xs[0], 0, 0])
        end.move_to([xs[2], 0, 0])
        for m, y in zip(mids, ys):
            m.move_to([xs[1], y, 0])
        p1 = [0.7, 0.2, 0.1]
        p2 = [0.1, 0.2, 0.5]
        e1 = [edge(start, m, gap=0.45) for m in mids]
        e2 = [edge(m, end, gap=0.45) for m in mids]
        t1 = [edge_tag(a, f"{p}", away=0.24) for a, p in zip(e1, p1)]
        t2 = [edge_tag(a, f"{p}", away=0.24) for a, p in zip(e2, p2)]
        # Path products sit to the right of the end node.
        prods = VGroup(
            kit.math_label(r"0.7 \times 0.1 = 0.07", size=th.SIZE_LABEL, color=th.INK_2),
            kit.math_label(r"0.2 \times 0.2 = 0.04", size=th.SIZE_LABEL, color=th.INK_2),
            kit.math_label(r"0.1 \times 0.5 = 0.05", size=th.SIZE_LABEL, color=th.INK_2),
        ).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        total = kit.math_label(r"\text{total } 0.16", size=th.SIZE_BODY, color=self.color)
        right = VGroup(prods, total).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        right.next_to(end, RIGHT, buff=0.7)
        total_row = kit.formula(r"\text{Sunny row of } P^2 = (0.57,\ 0.27,\ 0.16)", size=th.SIZE_MATH_SMALL,
                                color=self.color)
        diagram = VGroup(start, end, *mids, *e1, *e2, *t1, *t2, right)
        col = VGroup(ck, diagram, total_row).arrange(DOWN, buff=0.35)
        self.place(col)
        with self.narrate(
            "How likely is rain two days after a sunny day? "
            "The chain must be somewhere tomorrow, so add up over the three places it could be. "
            "Sunny then rainy: 0.7 times 0.1. "
            "Cloudy then rainy: 0.2 times 0.2. "
            "Rainy then rainy: 0.1 times 0.5. "
            "The total is 0.16. "
            "This sum is the Chapman–Kolmogorov equation. "
            "It is a matrix product, so the n-step matrix is P to the n. "
            "The whole sunny row of P squared is 0.57, 0.27, and 0.16."
        ) as t:
            self.play(FadeIn(start), FadeIn(end), run_time=0.7)
            t.wait_until("The chain must be")
            self.play(*[FadeIn(m) for m in mids], run_time=0.8)
            for i, cue in enumerate(["Sunny then rainy", "Cloudy then rainy", "Rainy then rainy"]):
                t.wait_until(cue)
                self.play(GrowArrow(e1[i]), FadeIn(t1[i]), GrowArrow(e2[i]), FadeIn(t2[i]), run_time=0.8)
                self.play(FadeIn(prods[i]), run_time=0.5)
            t.wait_until("The total is")
            self.play(FadeIn(total), run_time=0.7)
            t.wait_until("This sum is")
            self.play(Write(ck), run_time=1.4)
            t.wait_until("The whole sunny row")
            self.play(FadeIn(total_row, shift=UP * 0.1), run_time=0.8)

    def classify(self):
        self.slide("classify", "Classifying states", book_section="s-classifying-states")
        cols = state_colors()
        a, b, c, d = [node(n, th.ORANGE) for n in "ABCD"]
        c.set_color(self.color)
        for n in (c, d):
            n[0].set_stroke(color=self.color)
            n[0].set_fill(th.tint(self.color, 0.12))
        pos = {a: [-3.0, 0.9, 0], b: [-0.6, 0.9, 0], c: [-0.6, -1.4, 0], d: [-3.0, -1.4, 0]}
        # A and B reach each other; B leaks into C; C and D reach each other.
        for m, p in pos.items():
            m.move_to(p)
        # Reposition so the two classes sit left and right.
        a.move_to([-3.4, 0.0, 0]); b.move_to([-1.2, 0.0, 0]); c.move_to([1.0, 0.0, 0]); d.move_to([3.2, 0.0, 0])
        arrows = [
            edge(a, b, off=0.12), edge(b, a, off=0.12),
            edge(b, c, color=th.BAD),
            edge(c, d, off=0.12), edge(d, c, off=0.12),
        ]
        box_left = RoundedRectangle(width=3.6, height=1.5, corner_radius=0.2, stroke_color=th.ORANGE,
                                    stroke_width=2).move_to((a.get_center() + b.get_center()) / 2)
        box_right = RoundedRectangle(width=3.6, height=1.5, corner_radius=0.2, stroke_color=self.color,
                                     stroke_width=2).move_to((c.get_center() + d.get_center()) / 2)
        tag_left = kit.label("transient class", size=th.SIZE_LABEL, color=th.ORANGE)
        tag_left.next_to(box_left, UP, buff=0.15)
        tag_right = kit.label("closed, recurrent class", size=th.SIZE_LABEL, color=self.color)
        tag_right.next_to(box_right, UP, buff=0.15)
        graph = VGroup(a, b, c, d, *arrows, box_left, box_right, tag_left, tag_right)
        items = kit.bullets(
            [
                r"Recurrent: $f_i = 1$. Transient: $f_i < 1$.",
                r"Finite chain: a class is recurrent exactly when it is closed.",
                r"Period: $d(i) = \gcd\{n \ge 1 : p_{ii}^{(n)} > 0\}$.",
                r"One self-loop makes a class aperiodic.",
            ],
            size=th.SIZE_SMALL,
            width=10.5,
            buff=0.28,
        )
        col = VGroup(graph, items).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "Some states can reach each other. These states communicate, and communication splits the chain "
            "into classes. "
            "A class is closed if the chain cannot leave it. "
            "Here the first class leaks into the second, so its states are transient: the chain leaves them "
            "for good. "
            "The second class is closed, so its states are recurrent. "
            "In a finite chain, a class is recurrent exactly when it is closed. "
            "The period of a state is the greatest common divisor of its possible return times. "
            "One self-loop makes the whole class aperiodic. "
            "Every weather state has one, so the weather chain is irreducible and aperiodic."
        ) as t:
            self.play(FadeIn(a), FadeIn(b), FadeIn(c), FadeIn(d), run_time=0.8)
            self.play(*[GrowArrow(x) for x in (arrows[0], arrows[1], arrows[3], arrows[4])], run_time=0.8)
            t.wait_until("A class is closed")
            self.play(Create(box_left), Create(box_right), run_time=1.0)
            t.wait_until("Here the first class")
            self.play(GrowArrow(arrows[2]), FadeIn(tag_left), run_time=1.0)
            t.wait_until("The second class")
            self.play(FadeIn(tag_right), FadeIn(items[0]), run_time=0.8)
            t.wait_until("In a finite chain")
            self.play(FadeIn(items[1], shift=RIGHT * 0.1), run_time=0.7)
            t.wait_until("The period of")
            self.play(FadeIn(items[2], shift=RIGHT * 0.1), run_time=0.7)
            t.wait_until("One self-loop")
            self.play(FadeIn(items[3], shift=RIGHT * 0.1), run_time=0.7)

    def first_step(self):
        self.slide("first-step", "Absorption by first-step analysis", book_section="s-absorption-and-hitting-times")
        rg = kit.rng(1202)
        n_chips, p = 10, 0.4
        paths = []
        for _ in range(8):
            x, path = 5, [5]
            while 0 < x < n_chips and len(path) < 60:
                x += 1 if rg.random() < p else -1
                path.append(x)
            paths.append(path)
        ax = kit.axes([0, 60, 10], [0, 10, 5], width=6.2, height=3.6, y_numbers=[0, 5, 10],
                      x_numbers=[0, 20, 40, 60], x_label=r"\text{bets}", y_label=r"\text{chips}")
        top = kit.vline(ax, 0, 10).set_opacity(0)
        line_top = DashedLine(ax.c2p(0, 10), ax.c2p(60, 10), color=th.GOOD, stroke_width=2)
        line_bot = DashedLine(ax.c2p(0, 0), ax.c2p(60, 0), color=th.BAD, stroke_width=2)
        curves, ends = VGroup(), VGroup()
        for path in paths:
            m = VMobject().set_points_as_corners([ax.c2p(i, v) for i, v in enumerate(path)])
            m.set_stroke(color=th.INK_4, width=2.5)
            curves.add(m)
            col = th.GOOD if path[-1] == n_chips else th.BAD if path[-1] == 0 else th.INK_4
            ends.add(Dot(ax.c2p(len(path) - 1, path[-1]), radius=0.07, color=col))
        plot = VGroup(ax, line_top, line_bot, curves, ends)
        eq1 = kit.formula(r"h_i = p\,h_{i+1} + q\,h_{i-1}, \quad h_0 = 0,\ h_N = 1", size=th.SIZE_MATH_SMALL)
        eq2 = kit.formula(
            r"h_i = \frac{1 - r^i}{1 - r^N} \ \ (p \ne \tfrac12), \qquad h_i = \frac{i}{N} \ \ (p = \tfrac12)",
            size=th.SIZE_MATH_SMALL, color=self.color,
        )
        eq3 = kit.prose(r"Here $q = 1 - p$ and $r = q/p$.", size=th.SIZE_SMALL, color=th.INK_3, width=None)
        eqs = VGroup(eq1, eq2, eq3).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(plot, eqs).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "Gambler's ruin is a question about absorption. "
            "A gambler with i chips bets one chip at a time, and stops at 0 or at N. "
            "Each path here is one gambler, who wins a bet with probability 0.4. "
            "Condition on the first bet, and the chance h i of reaching N satisfies a difference equation. "
            "Write r equal to q over p. "
            "For an unfair game the solution is 1 minus r to the i, over 1 minus r to the N. "
            "For a fair game it is i over N."
        ) as t:
            self.play(Create(ax), Create(line_top), Create(line_bot), run_time=1.0)
            t.wait_until("Each path here")
            self.play(LaggedStart(*[Create(c) for c in curves], lag_ratio=0.2), run_time=3.0)
            self.play(FadeIn(ends), run_time=0.5)
            t.wait_until("Condition on")
            self.play(FadeIn(eq1, shift=UP * 0.1), run_time=1.0)
            t.wait_until("Write r")
            self.play(FadeIn(eq3), run_time=0.7)
            t.wait_until("For an unfair")
            self.play(FadeIn(eq2), run_time=1.2)

    def ruin_numbers(self):
        self.slide("ruin-numbers", "A small edge compounds", book_section="s-absorption-and-hitting-times")
        N = 10
        r = 0.6 / 0.4
        h_biased = [(1 - r**i) / (1 - r**N) for i in range(N + 1)]
        ax = kit.axes([0, 10, 1], [0, 1, 0.25], width=6.4, height=3.6, y_numbers=[0, 0.5, 1], decimals=1,
                      y_label=r"h_i")
        xt(ax, [0, 2, 4, 6, 8, 10])
        fair = ax.plot(lambda x: x / N, x_range=[0, 10], color=self.colors[1], stroke_width=th.STROKE_CURVE)
        biased = VMobject().set_points_as_corners([ax.c2p(i, v) for i, v in enumerate(h_biased)])
        biased.set_stroke(color=self.color, width=th.STROKE_CURVE)
        biased_dots = VGroup(*[Dot(ax.c2p(i, v), radius=0.05, color=self.color) for i, v in enumerate(h_biased)])
        key = kit.legend([(r"p = 0.4", self.color), (r"p = \tfrac12", self.colors[1])])
        key.move_to(ax.c2p(2.2, 0.85))
        d_fair = Dot(ax.c2p(5, 0.5), radius=0.09, color=self.colors[1])
        d_bias = Dot(ax.c2p(5, h_biased[5]), radius=0.09, color=self.color)
        drop = DashedLine(ax.c2p(5, 0), ax.c2p(5, 0.5), color=th.INK_4, stroke_width=2)
        plot = VGroup(ax, fair, biased, biased_dots, key, d_fair, d_bias, drop)
        tab = kit.table(
            [[r"$p = 0.4$", "0.116", "19.2"], [r"$p = \tfrac12$", "0.5", "25"]],
            header=["", "doubles the stake", "mean bets"],
            align=["l", "c", "c"],
            size=th.SIZE_SMALL,
            col_gap=0.5,
        )
        sub = kit.prose(r"Start with $i = 5$ chips, stop at $N = 10$.", size=th.SIZE_SMALL, color=th.INK_3, width=None)
        side = VGroup(sub, tab).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "Take 5 chips, a target of 10, and a win probability of 0.4. "
            "The gambler doubles the stake with probability 0.116, after 19.2 bets on average. "
            "A fair game gives 0.5, and 25 bets. "
            "A small edge against you compounds over many bets into a large one."
        ) as t:
            self.play(Create(ax), Create(fair), run_time=1.0)
            t.wait_until("Take 5 chips")
            self.play(Create(biased), FadeIn(biased_dots), FadeIn(key), run_time=1.6)
            t.wait_until("The gambler doubles")
            self.play(Create(drop), FadeIn(d_fair), FadeIn(d_bias), FadeIn(sub), FadeIn(tab), run_time=1.2)

    def stationary(self):
        self.slide("stationary", "Where the weather settles", book_section="s-stationary-distributions-and-the-long-run")
        cols = state_colors()
        steps = [0, 1, 2, 3, 5, 10, 20]
        vecs = {n: np.linalg.matrix_power(P, n)[0] for n in steps}
        base_y, height, bw, gap = -1.3, 3.0, 1.0, 0.8

        def bars_for(v):
            # Built from the baseline's current geometry, so it survives place().
            sc = base.width / (3 * (bw + gap))
            cx, by = base.get_center()[0], base.get_center()[1]
            g = VGroup()
            for k in range(3):
                h = max(v[k] * height * sc, 0.01)
                r = Rectangle(width=bw * sc, height=h, fill_color=cols[k], fill_opacity=0.85, stroke_width=0)
                r.move_to([cx + (k - 1) * (bw + gap) * sc, by + h / 2, 0])
                g.add(r)
            return g

        base = Line([-1.5 * (bw + gap), base_y, 0], [1.5 * (bw + gap), base_y, 0], color=th.INK_3, stroke_width=2)
        names = VGroup(*[kit.label(STATE_NAMES[k], size=th.SIZE_LABEL, color=th.INK_2).move_to(
            [(k - 1) * (bw + gap), base_y - 0.3, 0]) for k in range(3)])
        marks = VGroup(*[DashedLine([(k - 1) * (bw + gap) - 0.75, base_y + PI[k] * height, 0],
                                    [(k - 1) * (bw + gap) + 0.75, base_y + PI[k] * height, 0],
                                    color=th.INK_2, stroke_width=2) for k in range(3)])
        day = kit.label("day 0", size=th.SIZE_LABEL, color=th.INK_3).move_to([0, base_y + 3.4, 0])
        bars = VGroup(*[Rectangle(width=bw, height=max(vecs[0][k] * height, 0.01), fill_color=cols[k],
                                  fill_opacity=0.85, stroke_width=0).move_to(
            [(k - 1) * (bw + gap), base_y + max(vecs[0][k] * height, 0.01) / 2, 0]) for k in range(3)])
        left = VGroup(base, names, marks, bars, day)
        eq = kit.formula(r"\pi P = \pi, \qquad \sum_j \pi_j = 1", size=th.SIZE_MATH_SMALL)
        pis = kit.formula(r"\pi = \left(\tfrac{19}{41},\ \tfrac{13}{41},\ \tfrac{9}{41}\right)", size=th.SIZE_MATH_SMALL,
                          color=self.color)
        approx = kit.formula(r"\approx (0.463,\ 0.317,\ 0.220)", size=th.SIZE_MATH_SMALL, color=self.color)
        right = VGroup(eq, pis, approx).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(left, right).arrange(RIGHT, buff=0.9)
        self.place(row)
        # The bars belong to `left`; keep a handle on the tip of the label for each day.
        with self.narrate(
            "Where does the weather settle? "
            "Start on a sunny day, so the distribution is 1, 0, 0. "
            "After one day it is the first row of P. "
            "After two days it is 0.57, 0.27, and 0.16, and the bars keep shifting. "
            "By 20 days they have stopped moving. "
            "A distribution pi with pi P equal to pi is stationary: a chain started from pi keeps that "
            "distribution forever. "
            "Here pi is 19/41, 13/41, and 9/41."
        ) as t:
            self.play(FadeIn(base), FadeIn(names), FadeIn(bars), FadeIn(day), run_time=0.8)
            t.wait_until("After one day")
            self.play(Transform(bars, bars_for(vecs[1])), Transform(day, kit.label("day 1", size=th.SIZE_LABEL, color=th.INK_3).move_to(day)),
                      run_time=0.8)
            t.wait_until("After two days")
            for n in (2, 3, 5, 10):
                self.play(Transform(bars, bars_for(vecs[n])),
                          Transform(day, kit.label(f"day {n}", size=th.SIZE_LABEL, color=th.INK_3).move_to(day)),
                          run_time=0.6)
            t.wait_until("By 20 days")
            self.play(Transform(bars, bars_for(vecs[20])),
                      Transform(day, kit.label("day 20", size=th.SIZE_LABEL, color=th.INK_3).move_to(day)),
                      FadeIn(marks), run_time=0.9)
            t.wait_until("A distribution pi")
            self.play(FadeIn(eq, shift=UP * 0.1), run_time=0.9)
            t.wait_until("Here pi is")
            self.play(FadeIn(pis), FadeIn(approx), run_time=1.0)

    def limit_theorem(self):
        self.slide("limit-theorem", "The limit theorem and the long-run fraction",
                   book_section="s-stationary-distributions-and-the-long-run")
        rg = kit.rng(1203)
        steps = 3000
        run = np.array(run_chain(rg, steps))
        frac = np.cumsum(run == 0) / np.arange(1, steps + 2)
        ax = kit.axes([0, 3000, 1000], [0.2, 0.8, 0.2], width=6.2, height=3.4, y_numbers=[0.2, 0.4, 0.6, 0.8],
                      decimals=1,
                      y_label=r"\text{fraction sunny, by day}")
        xt(ax, [0, 1000, 2000, 3000])
        idx = np.arange(20, steps + 1, 10)
        curve = VMobject().set_points_as_corners([ax.c2p(i, frac[i]) for i in idx])
        curve.set_stroke(color=th.WARN, width=3.5)
        target = DashedLine(ax.c2p(0, PI[0]), ax.c2p(3000, PI[0]), color=self.color, stroke_width=2.5)
        tag = kit.math_label(r"\pi_S \approx 0.463", size=th.SIZE_LABEL, color=self.color)
        tag.next_to(ax.c2p(3000, PI[0]), UP, buff=0.12).align_to(ax.c2p(3000, 0), RIGHT)
        plot = VGroup(ax, curve, target, tag)
        thm = kit.callout(
            "theorem",
            r"A finite chain that is irreducible and aperiodic has a unique stationary distribution $\pi$ with "
            r"every $\pi_j > 0$, and $p_{ij}^{(n)} \to \pi_j$ from every start $i$.",
            self.tier,
            width=5.8,
            size=th.SIZE_SMALL,
        )
        ret = kit.formula(r"\pi_j = \frac{1}{m_j}, \qquad m_S = \frac{41}{19} \approx 2.16 \text{ days}",
                          size=th.SIZE_MATH_SMALL, color=self.color)
        side = VGroup(thm, ret).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "For a finite chain that is irreducible and aperiodic, the stationary distribution is unique, "
            "every entry is positive, and every row of P to the n tends to pi. "
            "The stationary probability is also one over the mean return time. "
            "For sunny days that is 41/19, about 2.16 days between sunny days. "
            "Irreducibility alone still gives a law of large numbers. "
            "Here is one long run of the weather chain. "
            "The fraction of sunny days settles close to 0.463."
        ) as t:
            self.play(FadeIn(thm, shift=UP * 0.1), run_time=1.0)
            t.wait_until("The stationary probability")
            self.play(FadeIn(ret), run_time=1.0)
            t.wait_until("Irreducibility alone")
            self.play(Create(ax), run_time=0.8)
            t.wait_until("Here is one long run")
            self.play(Create(curve, rate_func=linear), run_time=4.0)
            t.wait_until("The fraction of sunny")
            self.play(Create(target), FadeIn(tag), run_time=0.9)

    def detailed_balance(self):
        self.slide("detailed-balance", "Detailed balance, and a walk on a graph",
                   book_section="s-stationary-distributions-and-the-long-run")
        cols = [self.color] * 4
        nodes = [node(n, self.color) for n in "ABCD"]
        pos = [[-1.3, 1.0, 0], [1.3, 1.0, 0], [1.3, -1.0, 0], [-1.3, -1.0, 0]]
        for m, p_ in zip(nodes, pos):
            m.move_to(p_)
        a, b, c, d = nodes
        links = VGroup(*[Line(x.get_center(), y.get_center(), color=th.INK_4, stroke_width=3)
                         for x, y in [(a, b), (b, c), (c, d), (d, a), (a, c)]])
        links.set_z_index(-1)
        deg = [3, 2, 3, 2]
        degs = VGroup()
        pis = VGroup()
        offsets = [UP, UP, DOWN, DOWN]
        for m, dg, off in zip(nodes, deg, offsets):
            lab = kit.math_label(rf"d = {dg}", size=th.SIZE_LABEL, color=th.INK_3).next_to(m, off, buff=0.12)
            degs.add(lab)
            pl = kit.math_label(rf"\pi = {dg/10:.1f}", size=th.SIZE_LABEL, color=self.color).next_to(m, off, buff=0.12)
            pis.add(pl)
        graph = VGroup(links, *nodes, degs)
        db = kit.formula(r"\pi_i\, p_{ij} = \pi_j\, p_{ji}", size=th.SIZE_MATH_SMALL)
        walk = kit.formula(r"\pi_v = \frac{d(v)}{2|E|}", size=th.SIZE_MATH_SMALL, color=self.color)
        check = kit.formula(r"\pi_A\, p_{AB} = 0.3 \cdot \tfrac13 = 0.1 = 0.2 \cdot \tfrac12 = \pi_B\, p_{BA}",
                            size=th.SIZE_MATH_SMALL - 4)
        right = VGroup(db, walk, check).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(graph, right).arrange(RIGHT, buff=0.7)
        pis_pos = VGroup(*[p_.move_to(dg.get_center()) for p_, dg in zip(pis, degs)])
        self.place(row)
        for p_, dg in zip(pis, degs):
            p_.move_to(dg)
        with self.narrate(
            "A shortcut sometimes finds pi faster. "
            "If a probability vector satisfies detailed balance, summing over i gives pi P equal to pi. "
            "Detailed balance says that the stationary chance of i, times the chance of moving from i to j, "
            "equals the stationary chance of j, times the chance of moving back. "
            "A random walk on a connected graph moves to a uniformly chosen neighbour. "
            "Its stationary probability at v is the degree of v over twice the number of edges. "
            "Here the degrees are 3, 2, 3, and 2, with 5 edges. "
            "Check one edge: 0.3 times a third equals 0.2 times a half. "
            "Google's PageRank ranks pages by the stationary distribution of a modified walk of this kind."
        ) as t:
            self.play(FadeIn(links), *[FadeIn(m) for m in nodes], run_time=0.8)
            t.wait_until("If a probability vector")
            self.play(FadeIn(db, shift=UP * 0.1), run_time=1.0)
            t.wait_until("A random walk on a connected")
            self.play(FadeIn(walk), run_time=0.8)
            t.wait_until("Here the degrees")
            self.play(FadeIn(degs), run_time=0.8)
            self.play(Transform(degs, pis), run_time=1.0)
            t.wait_until("Check one edge")
            self.play(FadeIn(check), run_time=1.0)

    def poisson_process(self):
        self.slide("poisson-process", "The Poisson process", book_section="s-the-poisson-process")
        rg = kit.rng(1204)
        lam, T = 4.0, 2.0
        times, x = [], 0.0
        while True:
            x += rg.exponential(1 / lam)
            if x > T:
                break
            times.append(x)
        k = len(times)
        ax = kit.axes([0, T, 0.5], [0, k + 1, 2], width=6.6, height=3.6, y_numbers=list(range(0, k + 2, 2)),
                      decimals=0, x_label=r"t\ \text{(hours)}", y_label=r"N(t)")
        for lab, v in zip(ax.number_labels, [0, 0.5, 1, 1.5, 2]):
            pass
        ticks = VGroup(*[kit.math_label(f"{v:g}", size=th.SIZE_LABEL - 2, color=th.INK_3).next_to(
            ax.c2p(v, 0), DOWN, buff=0.16) for v in (0.5, 1, 1.5)])
        pts = [ax.c2p(0, 0)]
        for i, tm in enumerate(times):
            pts += [ax.c2p(tm, i), ax.c2p(tm, i + 1)]
        pts.append(ax.c2p(T, k))
        stair = VMobject().set_points_as_corners(pts).set_stroke(color=self.color, width=th.STROKE_CURVE)
        dots = VGroup(*[Dot(ax.c2p(tm, 0), radius=0.07, color=th.WARN) for tm in times])
        plot = VGroup(ax, ticks, stair, dots)
        defn = kit.formula(r"N(s+t) - N(s) \sim \operatorname{Poisson}(\lambda t)", size=th.SIZE_MATH_SMALL)
        gaps = kit.prose(r"Gaps between arrivals: independent exponentials with rate $\lambda$.",
                         size=th.SIZE_SMALL, color=th.INK_2, width=4.6)
        inc = kit.prose(r"$N(0) = 0$, and counts over disjoint intervals are independent.", size=th.SIZE_SMALL,
                        color=th.INK_2, width=4.6)
        rate = kit.prose(r"Rate $\lambda = 4$ per hour.", size=th.SIZE_SMALL, color=th.INK_3, width=4.6)
        side = VGroup(inc, defn, gaps, rate).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "The Poisson process counts arrivals in continuous time. "
            "It starts at 0, and counts over disjoint intervals are independent. "
            "The count over a stretch of length t is Poisson, with mean λ t. "
            "Here buses arrive at rate 4 per hour. "
            "Equivalently, the gaps between arrivals are independent exponential variables with rate λ."
        ) as t:
            self.play(Create(ax), FadeIn(ticks), run_time=0.9)
            t.wait_until("It starts at 0")
            self.play(FadeIn(inc), run_time=0.8)
            t.wait_until("The count over")
            self.play(FadeIn(defn), run_time=0.9)
            t.wait_until("Here buses arrive")
            self.play(Create(stair, rate_func=linear), LaggedStart(*[FadeIn(d) for d in dots], lag_ratio=0.5),
                      FadeIn(rate), run_time=3.5)
            t.wait_until("Equivalently")
            self.play(FadeIn(gaps), run_time=0.8)

    def poisson_properties(self):
        self.slide("poisson-properties", "Four properties that do the work", book_section="s-the-poisson-process")
        bodies = [
            ("Conditional uniformity",
             r"Given $N(t) = n$, the arrivals are $n$ sorted uniform points on $[0, t]$."),
            ("Thinning",
             r"Keep each arrival with probability $p$: the kept ones form a Poisson process with rate $\lambda p$."),
            ("Superposition",
             r"Independent processes with rates $\lambda_1, \lambda_2$ merge into one with rate $\lambda_1 + \lambda_2$."),
            ("Memorylessness",
             r"The wait to the next arrival is exponential with rate $\lambda$, whatever came before."),
        ]
        cards = [kit.callout("result", body, self.tier, title=title, width=5.9, size=th.SIZE_SMALL)
                 for title, body in bodies]
        for c in cards:
            c.panel.stretch_to_fit_height(2.2) if False else None
        grid = VGroup(VGroup(cards[0], cards[1]).arrange(RIGHT, buff=0.4, aligned_edge=UP),
                      VGroup(cards[2], cards[3]).arrange(RIGHT, buff=0.4, aligned_edge=UP)).arrange(DOWN, buff=0.4)
        example = kit.formula(r"N(5) = 3:\quad P(\text{exactly one in the first 2}) = 3(0.4)(0.6)^2 = 0.432",
                              size=th.SIZE_MATH_SMALL - 2, color=self.color)
        col = VGroup(grid, example).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "Four properties do most of the work. "
            "Given the count, the arrival times are sorted uniform points. "
            "So given 3 buses in 5 minutes, each lands in the first 2 minutes with probability 2 over 5, "
            "and exactly one does with probability 0.432. "
            "Thinning keeps each arrival with probability p, and the kept arrivals form a Poisson process "
            "with rate λ p. "
            "Merging independent processes adds their rates. "
            "And memorylessness says the wait for the next arrival is exponential with rate λ, "
            "whatever happened before."
        ) as t:
            t.wait_until("Given the count")
            self.play(FadeIn(cards[0], shift=UP * 0.1), run_time=0.8)
            t.wait_until("So given 3 buses")
            self.play(FadeIn(example, shift=UP * 0.1), run_time=1.0)
            t.wait_until("Thinning keeps")
            self.play(FadeIn(cards[1], shift=UP * 0.1), run_time=0.8)
            t.wait_until("Merging independent")
            self.play(FadeIn(cards[2], shift=UP * 0.1), run_time=0.8)
            t.wait_until("And memorylessness")
            self.play(FadeIn(cards[3], shift=UP * 0.1), run_time=0.8)

    def waiting_paradox(self):
        self.slide("waiting-paradox", "The waiting-time paradox", book_section="s-the-poisson-process")
        rg = kit.rng(1205)
        mean_gap, T = 15.0, 240.0
        times, x = [0.0], 0.0
        while x < T:
            x += rg.exponential(mean_gap)
            times.append(x)
        times = [v for v in times if v <= T]
        times.append(T)
        axis_w = 11.5
        y0 = 0.0

        def px(v):
            return -axis_w / 2 + axis_w * v / T

        base = Line([px(0), y0, 0], [px(T), y0, 0], color=th.INK_3, stroke_width=3)
        arrivals = VGroup(*[Line([px(v), y0 - 0.2, 0], [px(v), y0 + 0.2, 0], color=th.INK_2, stroke_width=3)
                            for v in times[1:-1]])
        rg2 = kit.rng(1206)
        picks = np.sort(rg2.uniform(0, T, 30))
        covered = {}
        for v in picks:
            i = int(np.searchsorted(times, v) - 1)
            covered[i] = (times[i], times[i + 1])
        shades = VGroup(*[Rectangle(width=px(b) - px(a), height=0.9, fill_color=th.WARN, fill_opacity=0.2,
                                    stroke_width=0).move_to([(px(a) + px(b)) / 2, y0 + 0.0, 0])
                          for a, b in covered.values()])
        dots = VGroup(*[Dot([px(v), y0 + 0.7, 0], radius=0.07, color=th.BAD) for v in picks])
        axis = VGroup(base, arrivals)
        lab_t = kit.label("minutes", size=th.SIZE_LABEL, color=th.INK_3).next_to(base, DOWN, buff=0.65).align_to(base, RIGHT)
        l1 = kit.formula(r"\lambda = 4 \text{ per hour}:\quad P(\text{gap} > 30 \text{ min}) = e^{-2} \approx 0.135",
                         size=th.SIZE_MATH_SMALL)
        l2 = kit.prose(r"Mean gap: 15 minutes. Mean wait from a random time: 15 minutes.",
                       size=th.SIZE_BODY, color=th.INK_2, width=None)
        l3 = kit.prose(r"Mean length of the gap a random arrival lands in: \textbf{30 minutes}.",
                       size=th.SIZE_BODY, color=th.WARN, width=None)
        timeline = VGroup(dots, shades, axis, lab_t)
        text = VGroup(l1, l2, l3).arrange(DOWN, buff=0.35)
        col = VGroup(text, timeline).arrange(DOWN, buff=0.7)
        self.place(col)
        with self.narrate(
            "Buses at rate 4 per hour leave a 30-minute gap with probability e to the minus 2, which is 0.135. "
            "The mean gap is 15 minutes. "
            "A passenger who arrives at a random time also waits 15 minutes on average, by memorylessness. "
            "That sounds odd, because a random arrival is more likely to land in a long gap than a short one. "
            "Each red dot is a random arrival, and the gaps they land in tend to be the long ones. "
            "Those gaps have mean 30 minutes."
        ) as t:
            self.play(FadeIn(l1), Create(base), FadeIn(arrivals), FadeIn(lab_t), run_time=1.2)
            t.wait_until("The mean gap")
            self.play(FadeIn(l2), run_time=0.8)
            t.wait_until("Each red dot")
            self.play(LaggedStart(*[FadeIn(d, shift=DOWN * 0.3) for d in dots], lag_ratio=0.1), run_time=2.0)
            self.play(FadeIn(shades), run_time=0.8)
            t.wait_until("Those gaps have mean")
            self.play(FadeIn(l3), run_time=0.9)

    def assumptions(self):
        self.slide("assumptions", "Assumptions and when they fail", book_section="s-assumptions-and-when-they-fail")
        left = kit.bullets(
            [
                r"\textbf{Markov property.} Depends on yesterday too? Enlarge the state to a pair.",
                r"\textbf{Time homogeneity.} If $P$ or $\lambda$ drifts, use stretches where it holds.",
                r"\textbf{Finite state space.} A countable chain can be recurrent with no $\pi$.",
            ],
            size=th.SIZE_SMALL, width=5.9, buff=0.45,
        )
        right = kit.bullets(
            [
                r"\textbf{Irreducibility.} With two closed classes, $\pi$ is not unique.",
                r"\textbf{Aperiodicity.} A periodic chain oscillates, though time averages converge to $\pi$.",
                r"\textbf{Independent increments.} Bunched arrivals are more variable than Poisson.",
            ],
            size=th.SIZE_SMALL, width=5.9, buff=0.45,
        )
        row = VGroup(left, right).arrange(RIGHT, buff=0.6, aligned_edge=UP)
        self.place(row, "top")
        row.shift(DOWN * 0.3)
        with self.narrate(
            "Every result rests on assumptions. "
            "If tomorrow depends on yesterday too, enlarge the state to the pair, at the cost of a bigger matrix. "
            "If the probabilities change with the season, the formulas apply only while they stay fixed. "
            "On a countable state space, an irreducible chain can be recurrent and still have no stationary "
            "distribution. "
            "With two closed classes, the long run depends on which class the chain enters. "
            "A periodic chain oscillates, though time averages still converge. "
            "And bunched arrivals break the Poisson model."
        ) as t:
            t.wait_until("If tomorrow depends")
            self.play(FadeIn(left[0], shift=RIGHT * 0.1), run_time=0.7)
            t.wait_until("If the probabilities")
            self.play(FadeIn(left[1], shift=RIGHT * 0.1), run_time=0.7)
            t.wait_until("On a countable")
            self.play(FadeIn(left[2], shift=RIGHT * 0.1), run_time=0.7)
            t.wait_until("With two closed")
            self.play(FadeIn(right[0], shift=RIGHT * 0.1), run_time=0.7)
            t.wait_until("A periodic chain")
            self.play(FadeIn(right[1], shift=RIGHT * 0.1), run_time=0.7)
            t.wait_until("And bunched")
            self.play(FadeIn(right[2], shift=RIGHT * 0.1), run_time=0.7)

    def worked_example(self):
        self.slide("worked-example", "Will an entering student graduate?", book_section="s-a-worked-example")
        y1, y2 = box("Year 1", self.color), box("Year 2", self.color)
        grad, drop = box("Graduate", th.GOOD, width=1.7), box("Drop out", th.BAD, width=1.7)
        y1.move_to([-2.9, 0.9, 0]); y2.move_to([0.0, 0.9, 0]); grad.move_to([2.9, 0.9, 0]); drop.move_to([0.0, -1.0, 0])

        def link(a, b, gap, **kw):
            d = b.get_center() - a.get_center()
            d = d / np.linalg.norm(d)
            s = a.get_center() + np.array([d[0] * gap[0], d[1] * gap[1], 0])
            e = b.get_center() - np.array([d[0] * gap[0], d[1] * gap[1], 0])
            return Arrow(s, e, buff=0, color=th.INK_3, stroke_width=3, tip_length=0.18,
                         max_tip_length_to_length_ratio=0.5)

        a12 = link(y1, y2, (0.8, 0.0))
        a2g = link(y2, grad, (0.8, 0.0))
        a1d = link(y1, drop, (0.8, 0.4))
        a2d = link(y2, drop, (0.0, 0.4))
        t12 = edge_tag(a12, "0.75", away=0.28)
        t2g = edge_tag(a2g, "0.80", away=0.28)
        t1d = kit.math_label("0.15", size=th.SIZE_LABEL).move_to(a1d.get_center() + np.array([-0.45, -0.1, 0]))
        t2d = kit.math_label("0.10", size=th.SIZE_LABEL).move_to(a2d.get_center() + np.array([0.45, 0.0, 0]))
        stay = kit.prose(r"Each year, repeat with probability $0.10$.", size=th.SIZE_LABEL, color=th.INK_3, width=None)
        diagram = VGroup(y1, y2, grad, drop, a12, a2g, a1d, a2d, t12, t2g, t1d, t2d)
        diagram.add(stay.next_to(diagram, DOWN, buff=0.3))
        qr = kit.formula(
            r"Q = \begin{bmatrix} 0.10 & 0.75 \\ 0 & 0.10 \end{bmatrix}, \quad "
            r"R = \begin{bmatrix} 0 & 0.15 \\ 0.80 & 0.10 \end{bmatrix}",
            size=th.SIZE_MATH_SMALL - 2,
        )
        mm = kit.formula(
            r"M = (I - Q)^{-1} = \begin{bmatrix} 10/9 & 25/27 \\ 0 & 10/9 \end{bmatrix}",
            size=th.SIZE_MATH_SMALL - 2,
        )
        mr = kit.formula(
            r"MR = \begin{bmatrix} 20/27 & 7/27 \\ 8/9 & 1/9 \end{bmatrix}",
            size=th.SIZE_MATH_SMALL - 2, color=self.color,
        )
        res = kit.prose(r"Graduates: $20/27 \approx 0.741$. Years enrolled: $55/27 \approx 2.04$.",
                        size=th.SIZE_SMALL, color=th.INK_2, width=5.8)
        right = VGroup(qr, mm, mr, res).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(diagram, right).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "A college programme takes two years. "
            "A first-year student moves up with probability 0.75, repeats with 0.10, and drops out with 0.15. "
            "A second-year student graduates with probability 0.80, repeats with 0.10, and drops out with 0.10. "
            "Graduating and dropping out are absorbing. "
            "Split the matrix into Q, among the transient states, and R, from transient to absorbing. "
            "The fundamental matrix M is I minus Q, inverted. "
            "Then M R holds the absorption probabilities. "
            "An entering student graduates with probability 20/27, about 0.741. "
            "Expected time enrolled is 55/27 years, about 2.04, against the two years the programme advertises."
        ) as t:
            self.play(FadeIn(y1), FadeIn(y2), FadeIn(grad), FadeIn(drop), run_time=0.8)
            t.wait_until("A first-year student")
            self.play(GrowArrow(a12), FadeIn(t12), GrowArrow(a1d), FadeIn(t1d), FadeIn(stay), run_time=1.0)
            t.wait_until("A second-year student")
            self.play(GrowArrow(a2g), FadeIn(t2g), GrowArrow(a2d), FadeIn(t2d), run_time=1.0)
            t.wait_until("Split the matrix")
            self.play(FadeIn(qr, shift=UP * 0.1), run_time=1.0)
            t.wait_until("The fundamental matrix")
            self.play(FadeIn(mm, shift=UP * 0.1), run_time=1.0)
            t.wait_until("Then M R")
            self.play(FadeIn(mr, shift=UP * 0.1), run_time=1.0)
            t.wait_until("An entering student")
            self.play(FadeIn(res), run_time=0.9)
