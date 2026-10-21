"""Chapter 12b, postgraduate tier: countable chains, reversibility, and martingales.

Teaches from content/chapters/12b-markov-chains-and-stochastic-processes/postgrad.md.
Numbers (checked with numpy and scipy):
- Polya: the return probability of the simple walk on Z^3 is 0.3405 (about
  0.34); p_00^(2n) decays like n^(-d/2), whose sum diverges iff d <= 2.
- Reflecting walk on {0,...,5} (0 -> 1 and 5 -> 4 with probability 1, else
  +-1 with probability 1/2): pi = (1, 2, 2, 2, 2, 1)/10, so m_0 = 1/pi_0 = 10;
  period 2. The seed-1301 path from 0 returns to 0 at steps 0, 4, 12, 14, 16, 20,
  22, 24. Simulated fraction of time at 0 over 4000 steps (seed 1302): 0.104;
  pi_0 = 0.1.
- Coupling: lazy version of that walk (stay with probability 1/2), copy A from
  0 and copy B from pi, independent until they meet. Exact values: total
  variation distance 0.9 at n = 0, 0.391 at 5, 0.237 at 10, 0.087 at 20, 0.012
  at 40; meeting bound P(tau > n) = 1, 0.556, 0.356, 0.149, 0.026. The distance
  is below the bound at every n from 0 to 40.
- Weighted triangle, weights AB = 1, BC = 2, AC = 3: total weights (4, 3, 5),
  pi = (1/3, 1/4, 5/12); pi_A p_AB = (1/3)(1/4) = 1/12 = (1/4)(1/3) = pi_B p_BA.
- Metropolis chain (seed 1303, proposals +-1, start 8, 16 states, bimodal
  weights exp(-(k-4)^2/4) + 0.6 exp(-(k-11)^2/4)): acceptance rate 0.736;
  total variation distance between the empirical law (from step 0, no burn-in)
  and the target is 0.476 after 200 steps, 0.174 after 2000, 0.008 after 30000.
- Two-state chain, alpha = 1, beta = 2: p_00(t) = 2/3 + (1/3) e^(-3t), limit 2/3.
  M/M/1 with lambda = 2, mu = 3: rho = 2/3, pi_n = (1/3)(2/3)^n, mean rho/(1 -
  rho) = 2.
- Renewal with Gamma(2, 1) gaps: mean 2 so N(t)/t -> 0.5; E[X^2]/E[X] = 3 (a
  simulation of 2e5 gaps gives 3.00), mean remaining wait 1.5. Exponential: 2/lambda
  covering, 1/lambda remaining.
- Fair walk exiting (-3, 5): P(S_T = 5) = 3/8 = 0.375 (simulated 0.372), E[T] =
  15 (simulated 15.07).
- Galton-Watson with p = (1/4, 1/4, 1/2): m = 5/4, phi_n(0) = 0, 0.25, 0.344,
  0.395, 0.427, ... -> 1/2; extinction probability 1/2, roots of 2s^2 - 3s + 1
  are 1/2 and 1.
Simulated paths use fixed seeds: 1301 to 1308.
"""

from manim import *
from scipy import stats

import kit
from kit import theme as th

N_STATES = 6
WALK = np.zeros((N_STATES, N_STATES))
WALK[0, 1] = WALK[5, 4] = 1.0
for _i in range(1, 5):
    WALK[_i, _i - 1] = WALK[_i, _i + 1] = 0.5
PI_WALK = np.array([1, 2, 2, 2, 2, 1]) / 10
LAZY = 0.5 * np.eye(N_STATES) + 0.5 * WALK


def node(text, color, r=0.42, size=th.SIZE_LABEL):
    c = Circle(radius=r, stroke_color=color, stroke_width=3, fill_color=th.tint(color, 0.12), fill_opacity=1)
    t = kit.math_label(text, size=size, color=th.INK)
    return VGroup(c, t)


def edge(a, b, color=th.INK_3, gap=0.45, off=0.0, tip=0.18):
    d = b.get_center() - a.get_center()
    d = d / np.linalg.norm(d)
    n = np.array([-d[1], d[0], 0.0])
    s = a.get_center() + n * off + d * gap
    e = b.get_center() + n * off - d * gap
    return Arrow(s, e, buff=0, color=color, stroke_width=3, tip_length=tip, max_tip_length_to_length_ratio=0.5)


def xt(ax, vals, name=None, fmt="{:g}"):
    """Numbered x ticks, so decimals on the y labels do not touch the x labels."""
    g = VGroup(*[kit.math_label(fmt.format(v), size=th.SIZE_LABEL - 2, color=th.INK_3).next_to(
        ax.c2p(v, ax.y_range[0]), DOWN, buff=0.16) for v in vals])
    ax.add(g)
    if name:
        lab = kit.math_label(name, size=th.SIZE_LABEL - 2, color=th.INK_3)
        lab.move_to(ax.c2p(ax.x_range[1], ax.y_range[0]) + DOWN * 0.62 + RIGHT * 0.1)
        ax.add(lab)
    return g


def polyline(points, color, width=th.STROKE_CURVE):
    return VMobject().set_points_as_corners(points).set_stroke(color=color, width=width)


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide()
        self.recurrence()
        self.stationary_iff()
        self.ergodic()
        self.coupling()
        self.reversibility()
        self.mcmc()
        self.generators()
        self.mm1()
        self.renewal()
        self.optional_stopping()
        self.branching()
        self.convergence()
        self.conditions()
        self.closing_slide(
            [
                r"Irreducible: a stationary $\pi$ exists iff the chain is positive recurrent.",
                r"Regeneration gives the ergodic theorem; coupling gives convergence.",
                r"Detailed balance is reversibility, and the engine of MCMC.",
                r"Optional stopping and martingale convergence need integrability.",
            ],
            narration=(
                "Here is what to keep. An irreducible chain has a stationary distribution exactly when it is "
                "positive recurrent. "
                "Regeneration gives the ergodic theorem, and coupling gives convergence. "
                "Detailed balance is reversibility, and it is the engine of Markov chain Monte Carlo. "
                "Optional stopping and martingale convergence both need some control, and without it a fair game "
                "can be stopped at a favourable time. "
                "The next chapter asks which statistic computed from data makes the best guess at a parameter."
            ),
            stepping_up=(
                "This chapter has no research tier. Next, Markov chain Monte Carlo takes general state spaces, "
                "where recurrence becomes Harris recurrence and geometric ergodicity gives a central limit theorem."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def recurrence(self):
        self.slide("recurrence", "Recurrence on a countable state space",
                   book_section="s-recurrence-on-a-countable-state-space")
        ax = kit.axes([1, 12, 1], [0, 1, 0.5], width=5.6, height=3.4, y_numbers=[0, 0.5, 1], decimals=1,
                      y_label=r"n^{-d/2}")
        xt(ax, [1, 4, 8, 12], name=r"n")
        spec = [(1, self.color), (2, self.colors[1]), (3, self.colors[2])]
        curves = VGroup(*[ax.plot(lambda x, d=d: x ** (-d / 2), x_range=[1, 12, 0.05], color=c,
                                  stroke_width=th.STROKE_CURVE) for d, c in spec])
        key = kit.legend([(rf"d = {d}", c) for d, c in spec])
        key.move_to(ax.c2p(9.4, 0.8))
        plot = VGroup(ax, curves, key)
        defs = kit.prose(
            r"$T_i^+ = \inf\{n \ge 1 : X_n = i\}$, $m_i = \mathbb{E}_i[T_i^+]$. "
            r"Positive recurrent: $m_i < \infty$. Null recurrent: $m_i = \infty$.",
            size=th.SIZE_SMALL, width=5.9,
        )
        thm = kit.callout(
            "theorem",
            r"The simple symmetric walk on $\mathbb{Z}^d$ is recurrent for $d \le 2$ and transient for $d \ge 3$, "
            r"because $\sum_n n^{-d/2}$ diverges exactly when $d \le 2$.",
            self.tier, title="Pólya's theorem", width=5.9, size=th.SIZE_SMALL,
        )
        ret = kit.prose(r"For $d = 3$, the return probability is about $0.34$. For $d = 1$, null recurrent.",
                        size=th.SIZE_SMALL, color=th.INK_3, width=5.9)
        side = VGroup(defs, thm, ret).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "Let T plus be the first return time to a state i, and m i its mean. "
            "A recurrent state is positive recurrent if m i is finite, and null recurrent if it is infinite. "
            "Pólya's theorem sorts the simple symmetric walk on the lattice. "
            "The chance of being home at time 2n decays like n to the power minus d over 2. "
            "That series diverges exactly when d is at most 2, so the walk is recurrent in one and two "
            "dimensions, and transient in three. "
            "In three dimensions the return probability is about 0.34, and in one dimension the walk is null recurrent.",
            say=(
                "Let T plus be the first return time to a state i, and m i its mean. "
                "A recurrent state is positive recurrent if m i is finite, and null recurrent if it is infinite. "
                "Poh-lya's theorem sorts the simple symmetric walk on the lattice. "
                "The chance of being home at time 2n decays like n to the power minus d over 2. "
                "That series diverges exactly when d is at most 2, so the walk is recurrent in one and two "
                "dimensions, and transient in three. "
                "In three dimensions the return probability is about 0.34, and in one dimension the walk is null recurrent."
            ),
        ) as t:
            self.play(FadeIn(defs), run_time=1.0)
            t.wait_until("Pólya's theorem")
            self.play(Create(ax), run_time=0.8)
            t.wait_until("The chance of being home")
            self.play(Create(curves[0]), Create(curves[1]), Create(curves[2]), FadeIn(key), run_time=1.6)
            t.wait_until("That series diverges")
            self.play(FadeIn(thm, shift=UP * 0.1), run_time=1.0)
            t.wait_until("In three dimensions")
            self.play(FadeIn(ret), run_time=0.8)

    def stationary_iff(self):
        self.slide("stationary-iff", "A stationary distribution needs positive recurrence",
                   book_section="s-stationary-distributions-and-the-ergodic-theorem")
        path = [0, 1, 2, 1, 0, 1, 2, 3, 4, 3, 2, 1, 0, 1, 0, 1, 0, 1, 2, 1, 0, 1, 0, 1, 0]  # seed 1301
        returns = [i for i, v in enumerate(path) if v == 0]
        ax = kit.axes([0, 24, 4], [0, 5, 1], width=6.4, height=3.4, y_numbers=[0, 1, 2, 3, 4, 5],
                      x_numbers=[0, 8, 16, 24], x_label=r"k", y_label=r"X_k")
        shades = VGroup()
        for n, (a, b) in enumerate(zip(returns[:-1], returns[1:])):
            r = Rectangle(width=ax.c2p(b, 0)[0] - ax.c2p(a, 0)[0], height=ax.c2p(0, 5)[1] - ax.c2p(0, 0)[1],
                          fill_color=self.color if n % 2 == 0 else self.colors[1], fill_opacity=0.10,
                          stroke_width=0)
            r.move_to([(ax.c2p(a, 0)[0] + ax.c2p(b, 0)[0]) / 2, (ax.c2p(0, 5)[1] + ax.c2p(0, 0)[1]) / 2, 0])
            shades.add(r)
        walk = polyline([ax.c2p(i, v) for i, v in enumerate(path)], th.INK_2, width=3.0)
        homes = VGroup(*[Dot(ax.c2p(i, 0), radius=0.08, color=self.color) for i in returns])
        cap = kit.label("random walk on {0, ..., 5}, reflecting at both ends", size=th.SIZE_LABEL - 2,
                        color=th.INK_3)
        plot = VGroup(cap, VGroup(ax, shades, walk, homes)).arrange(DOWN, buff=0.25)
        nu = kit.formula(r"\nu_j = \mathbb{E}\big[\text{visits to } j \text{ before returning to } i\big]",
                         size=th.SIZE_MATH_SMALL - 4)
        facts = kit.formula(r"\nu P = \nu, \qquad \sum_j \nu_j = m_i", size=th.SIZE_MATH_SMALL, color=self.color)
        thm = kit.callout(
            "theorem",
            r"An irreducible chain has a stationary distribution if and only if it is positive recurrent. "
            r"Then $\pi$ is unique and $\pi_j = 1/m_j$.",
            self.tier, width=5.9, size=th.SIZE_SMALL,
        )
        side = VGroup(nu, facts, thm).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "Fix a recurrent state i, and follow the chain between successive visits to it. "
            "Each stretch is one excursion, shaded here. "
            "Let ν j be the expected number of visits to j during an excursion. "
            "Conditioning on the last step before each visit shows that ν P equals ν. "
            "The total of ν is m i, the mean excursion length. "
            "So ν normalises to a probability exactly when m i is finite. "
            "An irreducible chain has a stationary distribution if and only if it is positive recurrent, "
            "and then pi j is one over m j."
        ) as t:
            self.play(Create(ax), FadeIn(cap), run_time=0.8)
            self.play(Create(walk, rate_func=linear), run_time=3.0)
            self.play(FadeIn(homes), run_time=0.5)
            t.wait_until("Each stretch")
            self.play(FadeIn(shades), run_time=0.9)
            t.wait_until("Let ν j")
            self.play(FadeIn(nu), run_time=0.9)
            t.wait_until("Conditioning on")
            self.play(FadeIn(facts), run_time=0.9)
            t.wait_until("An irreducible chain has")
            self.play(FadeIn(thm, shift=UP * 0.1), run_time=1.0)

    def ergodic(self):
        self.slide("ergodic", "The ergodic theorem, by regeneration",
                   book_section="s-stationary-distributions-and-the-ergodic-theorem")
        rg = kit.rng(1302)
        T = 4000
        x, c, frac = 0, 0, []
        for k in range(T):
            c += x == 0
            frac.append(c / (k + 1))
            x = int(rg.choice(N_STATES, p=WALK[x]))
        ax = kit.axes([0, T, 1000], [0, 0.4, 0.1], width=5.6, height=3.2, y_numbers=[0, 0.1, 0.2, 0.3, 0.4],
                      decimals=1)
        xt(ax, [0, 2000, 4000], name=r"n")
        idx = np.arange(10, T, 10)
        curve = polyline([ax.c2p(i, frac[i]) for i in idx], th.WARN, width=3.5)
        target = DashedLine(ax.c2p(0, 0.1), ax.c2p(T, 0.1), color=self.color, stroke_width=2.5)
        tag = kit.math_label(r"\pi_0 = \tfrac{1}{10}", size=th.SIZE_LABEL, color=self.color)
        tag.next_to(ax.c2p(T, 0.1), UP, buff=0.12).align_to(ax.c2p(T, 0), RIGHT)
        cap = kit.label("fraction of time at 0, period-2 walk", size=th.SIZE_LABEL - 2, color=th.INK_3)
        plot = VGroup(cap, VGroup(ax, curve, target, tag)).arrange(DOWN, buff=0.25)
        thm = kit.formula(
            r"\frac1n \sum_{k=0}^{n-1} f(X_k) \to \sum_j \pi_j f(j) \quad \text{a.s.}",
            size=th.SIZE_MATH_SMALL,
        )
        cond = kit.prose(r"Irreducible, positive recurrent, and $\sum_j \pi_j |f(j)| < \infty$.",
                         size=th.SIZE_SMALL, color=th.INK_3, width=6.0)
        d = kit.Derivation(
            [
                r"\text{excursions are i.i.d.} &\quad \text{(strong Markov)}",
                r"\text{strong law on sums and lengths} &\to \frac{\mathbb{E}_i[\text{excursion sum}]}{m_i}",
                r"&= \sum_j \pi_j f(j)",
            ],
            size=th.SIZE_MATH_SMALL - 4, buff=0.3,
        )
        side = VGroup(thm, cond, d).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
                        "For an irreducible positive recurrent chain, and an f whose average of absolute value under pi is finite, "
            "the average of f over the first n steps tends to the sum of pi j times f of j, almost surely. "
            "The proof is regeneration. "
            "The strong Markov property makes the excursions between visits to i independent and identically "
            "distributed. "
            "The strong law, applied to the excursion sums and the excursion lengths, gives a ratio. "
            "That ratio is the expected excursion sum over m i, which equals the pi average of f. "
            "Aperiodicity is not needed. "
            "This walk has period 2, and its fraction of time at 0 still settles on a tenth."
        ) as t:
            self.play(FadeIn(thm, shift=UP * 0.1), FadeIn(cond), run_time=1.0)
            t.wait_until("The proof is regeneration")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("The strong law")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("That ratio")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("Aperiodicity is not")
            self.play(Create(ax), FadeIn(cap), run_time=0.7)
            t.wait_until("This walk has period")
            self.play(Create(curve, rate_func=linear), run_time=3.0)
            self.play(Create(target), FadeIn(tag), run_time=0.7)

    def coupling(self):
        self.slide("coupling", "The convergence theorem, by coupling",
                   book_section="s-stationary-distributions-and-the-ergodic-theorem")
        nmax = 40
        mu = np.zeros(N_STATES)
        mu[0] = 1
        joint = np.outer(mu, PI_WALK)
        tv, tau = [], []
        for n in range(nmax + 1):
            tv.append(0.5 * np.abs(np.linalg.matrix_power(LAZY, n)[0] - PI_WALK).sum())
            tau.append(joint.sum())
            joint = LAZY.T @ joint @ LAZY
            np.fill_diagonal(joint, 0)
        ax = kit.axes([0, nmax, 10], [0, 1, 0.5], width=5.8, height=3.4, y_numbers=[0, 0.5, 1], decimals=1)
        xt(ax, [0, 10, 20, 30, 40], name=r"n")
        c_tau = polyline([ax.c2p(n, v) for n, v in enumerate(tau)], self.colors[1])
        c_tv = polyline([ax.c2p(n, v) for n, v in enumerate(tv)], self.color)
        key = kit.legend([(r"P(\tau > n)", self.colors[1]),
                          (r"\lVert P^n(i,\cdot) - \pi \rVert_{TV}", self.color)])
        key.move_to(ax.c2p(27, 0.78))
        cap = kit.label("lazy walk on {0, ..., 5}, aperiodic", size=th.SIZE_LABEL - 2, color=th.INK_3)
        plot = VGroup(cap, VGroup(ax, c_tau, c_tv, key)).arrange(DOWN, buff=0.25)
        bound = kit.formula(
            r"\lVert P^n(i,\cdot) - \pi \rVert_{TV} \le P(\tau > n) \to 0", size=th.SIZE_MATH_SMALL, color=self.color,
        )
        steps = kit.bullets(
            [
                r"Run one copy from $i$ and one from $\pi$, independently, until they meet at $\tau$.",
                r"Aperiodic: the product chain is irreducible, and $\pi \otimes \pi$ is stationary for it.",
                r"So it is recurrent, and $\tau < \infty$.",
            ],
            size=th.SIZE_SMALL, width=5.9, buff=0.3,
        )
        side = VGroup(steps, bound).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "The convergence theorem adds aperiodicity, and its proof is a coupling. "
            "Run two copies of the chain, one from i and one from the stationary distribution, independently, "
            "until they meet at a time tau. "
            "After that they move together, and the copy started from pi is stationary at every time. "
            "So the distance to stationarity is at most the chance they have not yet met. "
            "Aperiodicity makes the product chain irreducible, and pi times pi is stationary for it. "
            "So the product chain is recurrent, and tau is finite. "
            "The picture uses a lazy walk, which is aperiodic: the distance sits below the meeting bound, "
            "and both fall to 0."
        ) as t:
            self.play(FadeIn(steps[0], shift=RIGHT * 0.1), run_time=1.0)
            t.wait_until("So the distance")
            self.play(FadeIn(bound, shift=UP * 0.1), run_time=1.0)
            t.wait_until("Aperiodicity makes")
            self.play(FadeIn(steps[1], shift=RIGHT * 0.1), run_time=0.9)
            t.wait_until("So the product chain")
            self.play(FadeIn(steps[2], shift=RIGHT * 0.1), run_time=0.8)
            t.wait_until("The picture uses")
            self.play(Create(ax), FadeIn(cap), run_time=0.7)
            self.play(Create(c_tau, rate_func=linear), Create(c_tv, rate_func=linear), FadeIn(key), run_time=2.5)

    def reversibility(self):
        self.slide("reversibility", "Reversibility and detailed balance",
                   book_section="s-reversibility-and-detailed-balance")
        a, b, c = node("A", self.color), node("B", self.color), node("C", self.color)
        a.move_to([-1.8, -0.9, 0]); b.move_to([1.8, -0.9, 0]); c.move_to([0.0, 1.5, 0])
        weights = {("A", "B"): 1, ("B", "C"): 2, ("A", "C"): 3}
        lookup = {"A": a, "B": b, "C": c}
        links = VGroup()
        wlabs = VGroup()
        for (u, v), w in weights.items():
            ln = Line(lookup[u].get_center(), lookup[v].get_center(), color=th.INK_4, stroke_width=3 + w)
            ln.set_z_index(-1)
            links.add(ln)
            lab = kit.math_label(f"{w}", size=th.SIZE_LABEL, color=th.INK_2)
            mid = ln.get_center()
            out = mid - np.array([0, 0.0, 0])
            shift = {("A", "B"): DOWN * 0.3, ("B", "C"): RIGHT * 0.3 + UP * 0.1, ("A", "C"): LEFT * 0.3 + UP * 0.1}[(u, v)]
            lab.move_to(mid + shift)
            wlabs.add(lab)
        pis = VGroup(
            kit.math_label(r"\pi = \tfrac13", size=th.SIZE_LABEL, color=self.color).next_to(a, DL, buff=0.05),
            kit.math_label(r"\pi = \tfrac14", size=th.SIZE_LABEL, color=self.color).next_to(b, DR, buff=0.05),
            kit.math_label(r"\pi = \tfrac{5}{12}", size=th.SIZE_LABEL, color=self.color).next_to(c, UP, buff=0.1),
        )
        graph = VGroup(links, a, b, c, wlabs, pis)
        db = kit.formula(r"\pi_i\, p_{ij} = \pi_j\, p_{ji} \quad \forall\, i, j", size=th.SIZE_MATH_SMALL, color=self.color)
        check = kit.formula(r"\pi_A\, p_{AB} = \tfrac13 \cdot \tfrac14 = \tfrac1{12} = \tfrac14 \cdot \tfrac13 = \pi_B\, p_{BA}",
                            size=th.SIZE_MATH_SMALL - 6)
        points = kit.bullets(
            [
                r"Reversible: $(X_0, \dots, X_n)$ and $(X_n, \dots, X_0)$ share a law.",
                r"Detailed balance implies stationarity: sum over $i$.",
                r"Weighted graph walk: $\pi_v \propto$ total weight at $v$.",
            ],
            size=th.SIZE_SMALL, width=6.2, buff=0.28,
        )
        side = VGroup(points, db, check).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(graph, side).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "A stationary chain is reversible if it looks the same run backwards. "
            "That holds exactly when detailed balance holds. "
            "The stationary chance of i, times the chance of moving from i to j, equals the same product "
            "the other way round. "
            "Summing over i shows that detailed balance implies stationarity. "
            "A random walk on a weighted graph is reversible, with pi proportional to the total weight at each "
            "vertex. "
            "Here the weights 1, 3, and 2 give pi equal to 1/3, 1/4, and 5/12. "
            "Kolmogorov's criterion tests this without knowing pi, by comparing products around each cycle and its reverse."
        ) as t:
            self.play(FadeIn(links), FadeIn(a), FadeIn(b), FadeIn(c), run_time=0.8)
            self.play(FadeIn(points[0], shift=RIGHT * 0.1), run_time=0.9)
            t.wait_until("That holds exactly")
            self.play(FadeIn(db, shift=UP * 0.1), run_time=0.9)
            t.wait_until("Summing over i")
            self.play(FadeIn(points[1], shift=RIGHT * 0.1), run_time=0.8)
            t.wait_until("A random walk on a weighted")
            self.play(FadeIn(points[2], shift=RIGHT * 0.1), run_time=0.8)
            t.wait_until("Here the weights")
            self.play(FadeIn(wlabs), FadeIn(pis), run_time=1.0)
            self.play(FadeIn(check), run_time=1.0)

    def mcmc(self):
        self.slide("mcmc", "Reversibility powers MCMC", book_section="s-reversibility-and-detailed-balance")
        rg = kit.rng(1303)
        K = 16
        ks = np.arange(K)
        wt = np.exp(-((ks - 4) ** 2) / 4) + 0.6 * np.exp(-((ks - 11) ** 2) / 4)
        target = wt / wt.sum()
        x, vals = 8, []
        for _ in range(30000):
            y = x + (1 if rg.random() < 0.5 else -1)
            if 0 <= y < K and rg.random() < min(1.0, wt[y] / wt[x]):
                x = y
            vals.append(x)
        ax = kit.axes([-0.5, K - 0.5, 4], [0, 0.2, 0.1], width=6.0, height=3.2, y_numbers=[0, 0.1, 0.2],
                      decimals=1)
        xt(ax, [0, 4, 8, 12, 15], name=r"k")
        edges = np.arange(-0.5, K, 1.0)

        def emp(n):
            return np.bincount(vals[:n], minlength=K) / n

        hist = kit.bars(ax, edges, emp(200), color=self.color, fill_opacity=0.35)
        target_pts = polyline([ax.c2p(k, target[k]) for k in ks], th.INK_2, width=3.0)
        target_dots = VGroup(*[Dot(ax.c2p(k, target[k]), radius=0.05, color=th.INK_2) for k in ks])
        key = kit.legend([(r"\text{chain}", self.color), (r"\text{target } \pi", th.INK_2)])
        key.move_to(ax.c2p(13, 0.17))
        step_lab = kit.label("200 steps", size=th.SIZE_LABEL, color=th.INK_3)
        step_lab.move_to(ax.c2p(13, 0.12))
        # Later states are built before place() so they share its scaling; they join the
        # group but are only shown through Transform.
        hist_next = [kit.bars(ax, edges, emp(n), color=self.color, fill_opacity=0.35) for n in (2000, 30000)]
        lab_next = [kit.label(f"{n} steps", size=th.SIZE_LABEL, color=th.INK_3).move_to(step_lab)
                    for n in (2000, 30000)]
        plot = VGroup(ax, hist, target_pts, target_dots, key, step_lab, *hist_next, *lab_next)
        alpha = kit.formula(r"\alpha(i, j) = \min\!\left(1,\ \frac{\pi_j\, q_{ji}}{\pi_i\, q_{ij}}\right)",
                            size=th.SIZE_MATH_SMALL, color=self.color)
        pts = kit.bullets(
            [
                r"Propose $j$ from $i$ with probability $q_{ij}$, accept with $\alpha(i,j)$.",
                r"The kernel satisfies detailed balance with $\pi$.",
                r"If irreducible, the ergodic theorem turns the path into averages under $\pi$.",
            ],
            size=th.SIZE_SMALL, width=6.0, buff=0.28,
        )
        side = VGroup(pts, alpha).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "Reversibility is what makes Markov chain Monte Carlo work. "
            "To sample from a target pi known up to a constant, propose j from i with probability q i j, "
            "and accept with probability alpha, the smaller of 1 and pi j q j i over pi i q i j. "
            "The resulting kernel satisfies detailed balance with pi. "
            "If the chain is irreducible, the ergodic theorem turns the sample path into averages under pi. "
            "Here a walk proposes steps of plus or minus one on a two-peaked target. "
            "After 30000 steps the histogram sits on the target. "
            "The gap between 1 and the second largest eigenvalue modulus governs how fast it mixes."
        ) as t:
            self.play(FadeIn(pts[0], shift=RIGHT * 0.1), run_time=0.9)
            t.wait_until("To sample from")
            self.play(FadeIn(alpha, shift=UP * 0.1), run_time=1.0)
            t.wait_until("The resulting kernel")
            self.play(FadeIn(pts[1], shift=RIGHT * 0.1), run_time=0.8)
            t.wait_until("If the chain is irreducible")
            self.play(FadeIn(pts[2], shift=RIGHT * 0.1), run_time=0.8)
            t.wait_until("Here a walk proposes")
            self.play(Create(ax), FadeIn(hist), Create(target_pts), FadeIn(target_dots), FadeIn(key),
                      FadeIn(step_lab), run_time=1.2)
            t.wait_until("After 30000")
            for hn, ln in zip(hist_next, lab_next):
                self.play(Transform(hist, hn), Transform(step_lab, ln), run_time=1.2)

    def generators(self):
        self.slide("generators", "Continuous-time chains and generators",
                   book_section="s-continuous-time-chains-and-generators")
        a, b = 1.0, 2.0
        ax = kit.axes([0, 3, 1], [0, 1, 0.5], width=5.4, height=3.2, y_numbers=[0, 0.5, 1], decimals=1,
                      y_label=r"p_{00}(t)")
        xt(ax, [0, 1, 2, 3], name=r"t")
        f = lambda t: b / (a + b) + (a / (a + b)) * np.exp(-(a + b) * t)
        curve = ax.plot(f, x_range=[0, 3, 0.02], color=self.color, stroke_width=th.STROKE_CURVE)
        lim = DashedLine(ax.c2p(0, b / (a + b)), ax.c2p(3, b / (a + b)), color=th.INK_3, stroke_width=2.5)
        tag = kit.math_label(r"\tfrac{\beta}{\alpha + \beta} = \tfrac23", size=th.SIZE_LABEL, color=th.INK_3)
        tag.next_to(ax.c2p(3, b / (a + b)), DOWN, buff=0.12).align_to(ax.c2p(3, 0), RIGHT)
        cap = kit.label("two states, rates α = 1 and β = 2", size=th.SIZE_LABEL - 2, color=th.INK_3)
        plot = VGroup(cap, VGroup(ax, curve, lim, tag)).arrange(DOWN, buff=0.25)
        hold = kit.prose(
            r"Hold in $i$ for an exponential time with rate $q_i = \sum_{j \ne i} q_{ij}$, then jump to $j$ "
            r"with probability $q_{ij}/q_i$.",
            size=th.SIZE_SMALL, width=6.0,
        )
        gen = kit.formula(r"Q_{ij} = q_{ij}\ (j \ne i), \qquad Q_{ii} = -q_i", size=th.SIZE_MATH_SMALL - 2)
        eqs = kit.formula(r"P(t) = e^{tQ}, \qquad P'(t) = QP(t) = P(t)Q", size=th.SIZE_MATH_SMALL - 2)
        stat = kit.formula(r"\pi Q = 0", size=th.SIZE_MATH_SMALL, color=self.color)
        two = kit.formula(r"p_{00}(t) = \frac{\beta}{\alpha + \beta} + \frac{\alpha}{\alpha + \beta}\, e^{-(\alpha + \beta)t}",
                          size=th.SIZE_MATH_SMALL - 6)
        side = VGroup(hold, gen, eqs, stat, two).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "In continuous time, a chain holds in state i for an exponential time with rate q i. "
            "Then it jumps to j with probability q i j over q i. "
            "The generator Q has the rates off the diagonal, and minus q i on it. "
            "For a finite chain, P of t is e to the t Q, and the backward and forward equations say P prime "
            "equals Q P, and P prime equals P Q. "
            "A distribution is stationary when pi Q equals 0. "
            "The two-state chain, with rate alpha from 0 to 1 and beta back, has this p 0 0 of t. "
            "With alpha 1 and beta 2 it settles at two thirds."
        ) as t:
            self.play(FadeIn(hold), run_time=1.0)
            t.wait_until("The generator")
            self.play(FadeIn(gen, shift=UP * 0.1), run_time=0.9)
            t.wait_until("For a finite chain")
            self.play(FadeIn(eqs, shift=UP * 0.1), run_time=1.0)
            t.wait_until("A distribution is stationary")
            self.play(FadeIn(stat), run_time=0.8)
            t.wait_until("The two-state chain")
            self.play(FadeIn(two), Create(ax), FadeIn(cap), run_time=1.0)
            t.wait_until("With alpha 1")
            self.play(Create(curve), Create(lim), FadeIn(tag), run_time=1.6)

    def mm1(self):
        self.slide("mm1", "The M/M/1 queue is a birth-death chain", book_section="s-continuous-time-chains-and-generators")
        n_show = 5
        nodes = VGroup(*[node(str(i), self.color, r=0.36) for i in range(n_show)]).arrange(RIGHT, buff=1.15)
        ups = VGroup(*[edge(nodes[i], nodes[i + 1], off=0.14, gap=0.38, tip=0.14) for i in range(n_show - 1)])
        downs = VGroup(*[edge(nodes[i + 1], nodes[i], off=0.14, gap=0.38, tip=0.14, color=th.INK_4)
                         for i in range(n_show - 1)])
        lams = VGroup(*[kit.math_label(r"\lambda", size=th.SIZE_LABEL - 2, color=th.INK_3).next_to(u, UP, buff=0.05)
                        for u in ups])
        mus = VGroup(*[kit.math_label(r"\mu", size=th.SIZE_LABEL - 2, color=th.INK_4).next_to(d, DOWN, buff=0.05)
                       for d in downs])
        chain = VGroup(nodes, ups, downs, lams, mus)
        rho = 2 / 3
        ax = kit.axes([-0.5, 8.5, 2], [0, 0.4, 0.1], width=6.4, height=2.4, y_numbers=[0, 0.2, 0.4], decimals=1,
                      y_label=r"\pi_n")
        xt(ax, [0, 2, 4, 6, 8], name=r"n")
        pn = [(1 - rho) * rho**n for n in range(9)]
        hist = kit.bars(ax, np.arange(-0.5, 9.0, 1.0), pn, color=self.color, fill_opacity=0.4)
        mean_line = kit.vline(ax, 2, 0.35, color=th.BAD)
        mean_tag = kit.math_label(r"\text{mean } 2", size=th.SIZE_LABEL, color=th.BAD).next_to(ax.c2p(2, 0.35), UP,
                                                                                               buff=0.08)
        plot = VGroup(ax, hist, mean_line, mean_tag)
        f1 = kit.formula(r"\pi_n = (1 - \rho)\rho^n, \quad \rho = \frac{\lambda}{\mu} < 1", size=th.SIZE_MATH_SMALL)
        f2 = kit.formula(r"\mathbb{E}[\text{in system}] = \frac{\rho}{1 - \rho} = 2 \quad (\lambda = 2,\ \mu = 3)",
                         size=th.SIZE_MATH_SMALL - 2, color=self.color)
        formulas = VGroup(f1, f2).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        lower = VGroup(plot, formulas).arrange(RIGHT, buff=0.5)
        col = VGroup(chain, lower).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "The queue with Poisson arrivals and one exponential server, the M M 1 queue, is a birth-death chain. "
            "Arrivals come at rate λ, and service completes at rate μ. "
            "Detailed balance gives pi n equal to 1 minus rho, times rho to the n, where ρ is λ over μ, "
            "below 1. "
            "The mean number in the system is rho over 1 minus rho. "
            "With λ equal to 2 and μ equal to 3 per hour, ρ is two thirds, and the mean is 2."
        ) as t:
            self.play(*[FadeIn(n) for n in nodes], run_time=0.7)
            self.play(*[GrowArrow(u) for u in ups], *[FadeIn(l) for l in lams],
                      *[GrowArrow(d) for d in downs], *[FadeIn(m) for m in mus], run_time=1.2)
            t.wait_until("Detailed balance")
            self.play(Create(ax), FadeIn(f1), run_time=0.8)
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in hist], lag_ratio=0.1), run_time=1.4)
            t.wait_until("The mean number")
            self.play(FadeIn(f2), run_time=0.9)
            t.wait_until("With λ equal to 2")
            self.play(Create(mean_line), FadeIn(mean_tag), run_time=0.8)

    def renewal(self):
        self.slide("renewal", "Renewal theory and the inspection paradox", book_section="s-renewal-theory")
        rg = kit.rng(1305)
        gaps = rg.gamma(2.0, 1.0, size=800)
        arrivals = np.cumsum(gaps)
        T = 600
        ts = np.arange(10, T + 1, 5)
        counts = np.searchsorted(arrivals, ts, side="right") / ts
        ax = kit.axes([0, T, 200], [0, 1, 0.25], width=5.6, height=3.2, y_numbers=[0, 0.5, 1], decimals=1,
                      y_label=r"N(t)/t")
        xt(ax, [0, 200, 400, 600], name=r"t")
        curve = polyline([ax.c2p(t, v) for t, v in zip(ts, counts)], th.WARN, width=3.5)
        target = DashedLine(ax.c2p(0, 0.5), ax.c2p(T, 0.5), color=self.color, stroke_width=2.5)
        tag = kit.math_label(r"1/\mu = \tfrac12", size=th.SIZE_LABEL, color=self.color)
        tag.next_to(ax.c2p(T, 0.5), UP, buff=0.12).align_to(ax.c2p(T, 0), RIGHT)
        cap = kit.label("gaps with mean 2 (gamma, shape 2)", size=th.SIZE_LABEL - 2, color=th.INK_3)
        plot = VGroup(cap, VGroup(ax, curve, target, tag)).arrange(DOWN, buff=0.25)
        f1 = kit.formula(r"\frac{N(t)}{t} \to \frac{1}{\mu}, \qquad \text{long-run reward rate} = \frac{\mathbb{E}[R_1]}{\mathbb{E}[X_1]}",
                         size=th.SIZE_MATH_SMALL - 6)
        f2 = kit.formula(r"\text{covering gap: } \frac{\mathbb{E}[X^2]}{\mathbb{E}[X]} \ge \mathbb{E}[X]",
                         size=th.SIZE_MATH_SMALL - 2, color=self.color)
        f3 = kit.prose(r"Exponential gaps: covering gap $2/\lambda$, remaining wait $1/\lambda$.",
                       size=th.SIZE_SMALL, color=th.INK_2, width=6.0)
        side = VGroup(f1, f2, f3).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "Renewal theory drops the exponential assumption. "
            "Let the gaps be independent, identically distributed, and positive, with mean μ. "
            "The elementary renewal theorem says the count per unit time tends to 1 over μ. "
            "Returns of a Markov chain to a state form a renewal process, so pi i equals 1 over m i is this "
            "theorem in disguise. "
            "If each cycle earns a reward, the long-run reward rate is the mean reward over the mean cycle length. "
            "The inspection paradox follows from the same argument, when the gap law is not lattice. "
            "The gap covering a large time has mean E of X² over E of X, which is at least the mean gap. "
            "For exponential gaps that is 2 over λ, against 1 over λ for the remaining wait."
        ) as t:
            self.play(Create(ax), FadeIn(cap), run_time=0.8)
            t.wait_until("The elementary renewal")
            self.play(Create(curve, rate_func=linear), run_time=3.0)
            self.play(Create(target), FadeIn(tag), FadeIn(f1), run_time=1.0)
            t.wait_until("The inspection paradox")
            self.play(FadeIn(f2, shift=UP * 0.1), run_time=0.9)
            t.wait_until("For exponential gaps")
            self.play(FadeIn(f3), run_time=0.8)

    def optional_stopping(self):
        self.slide("optional-stopping", "Martingales and optional stopping",
                   book_section="s-martingales-and-optional-stopping")
        rg = kit.rng(1306)
        a, b = 3, 5
        paths = []
        for _ in range(8):
            s, path = 0, [0]
            while -a < s < b and len(path) < 50:
                s += 1 if rg.random() < 0.5 else -1
                path.append(s)
            paths.append(path)
        L = max(len(p) for p in paths) - 1
        L = int(np.ceil(L / 10) * 10)
        ax = kit.axes([0, L, L // 2 if L >= 20 else 10], [-a - 1, b + 1, 4], width=5.8, height=3.4,
                      y_numbers=[-3, 0, 5], x_numbers=[0, L // 2, L], x_label=r"n", y_label=r"S_n")
        up = DashedLine(ax.c2p(0, b), ax.c2p(L, b), color=th.GOOD, stroke_width=2)
        dn = DashedLine(ax.c2p(0, -a), ax.c2p(L, -a), color=th.BAD, stroke_width=2)
        curves, ends = VGroup(), VGroup()
        for p in paths:
            curves.add(polyline([ax.c2p(i, v) for i, v in enumerate(p)], th.INK_4, width=2.5))
            col = th.GOOD if p[-1] == b else th.BAD if p[-1] == -a else th.INK_4
            ends.add(Dot(ax.c2p(len(p) - 1, p[-1]), radius=0.07, color=col))
        plot = VGroup(ax, up, dn, curves, ends)
        mg = kit.prose(r"Martingale: $\mathbb{E}[M_{n+1} \mid \mathcal{F}_n] = M_n$. For the fair walk, $S_n$ and "
                       r"$S_n^2 - n$ are martingales.", size=th.SIZE_SMALL, width=6.0)
        thm = kit.callout(
            "theorem",
            r"$\mathbb{E}[M_T] = \mathbb{E}[M_0]$ if $T$ is bounded; or $\mathbb{E}[T] < \infty$ and the "
            r"increments are bounded; or $T < \infty$ a.s. and $M_{n \wedge T}$ is bounded.",
            self.tier, title="Optional stopping", width=6.0, size=th.SIZE_SMALL - 2,
        )
        res = kit.formula(r"P(S_T = b) = \frac{a}{a + b}, \qquad \mathbb{E}[T] = ab", size=th.SIZE_MATH_SMALL - 2,
                          color=self.color)
        nums = kit.prose(r"$a = 3$, $b = 5$: $3/8$ and $15$.", size=th.SIZE_SMALL, color=th.INK_3, width=None)
        side = VGroup(mg, thm, res, nums).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "A martingale is a fair game: given the past, the next value has expected value equal to the "
            "present one. "
            "For a fair walk, the walk itself, and its square minus n, are martingales. "
            "Optional stopping says that the expected value at a stopping time equals the starting value, "
            "under any one of three conditions. "
            "The time is bounded. Or its mean is finite and the increments are bounded. Or it is finite almost "
            "surely and the stopped process is bounded. "
            "Stop the walk when it leaves the interval from minus a to b. "
            "The first martingale gives the chance of exiting at b as a over a plus b, and the second gives "
            "the mean exit time as a times b. "
            "With a 3 and b 5, that is 3/8 and 15."
        ) as t:
            self.play(Create(ax), Create(up), Create(dn), FadeIn(mg), run_time=1.0)
            self.play(LaggedStart(*[Create(c) for c in curves], lag_ratio=0.2), run_time=2.5)
            self.play(FadeIn(ends), run_time=0.4)
            t.wait_until("Optional stopping says")
            self.play(FadeIn(thm, shift=UP * 0.1), run_time=1.0)
            t.wait_until("Stop the walk")
            self.play(FadeIn(res, shift=UP * 0.1), run_time=1.0)
            t.wait_until("With a 3")
            self.play(FadeIn(nums), run_time=0.8)

    def branching(self):
        self.slide("branching", "Branching processes and extinction", book_section="s-branching-processes")
        p = [0.25, 0.25, 0.5]
        phi = lambda s: p[0] + p[1] * s + p[2] * s * s
        ax = kit.axes([0, 1, 0.5], [0, 1, 0.5], width=4.4, height=4.4, y_numbers=[0, 0.5, 1], decimals=1,
                      x_numbers=[0, 0.5, 1], x_label=r"s")
        diag = ax.plot(lambda s: s, x_range=[0, 1], color=th.INK_4, stroke_width=3)
        gen = ax.plot(phi, x_range=[0, 1, 0.01], color=self.color, stroke_width=th.STROKE_CURVE)
        # Cobweb from 0: the iterates phi_n(0) climb to the smallest fixed point.
        pts = [ax.c2p(0, 0)]
        x = 0.0
        for _ in range(9):
            y = phi(x)
            pts += [ax.c2p(x, y), ax.c2p(y, y)]
            x = y
        cob = polyline(pts, th.WARN, width=2.5)
        qdot = Dot(ax.c2p(0.5, 0.5), radius=0.1, color=th.BAD)
        qtag = kit.math_label(r"q = \tfrac12", size=th.SIZE_LABEL, color=th.BAD).next_to(qdot, DR, buff=0.1)
        gtag = kit.math_label(r"\varphi(s)", size=th.SIZE_LABEL, color=self.color).move_to(ax.c2p(0.18, 0.62))
        plot = VGroup(ax, diag, gen, cob, qdot, qtag, gtag)
        f1 = kit.formula(r"\varphi(s) = \sum_k p_k s^k, \quad \mathbb{E}[Z_n] = m^n, \quad P(Z_n = 0) = \varphi_n(0)",
                         size=th.SIZE_MATH_SMALL - 8)
        thm = kit.callout(
            "theorem",
            r"If $p_1 < 1$, the extinction probability $q$ is the smallest root of $\varphi(s) = s$ in $[0, 1]$, "
            r"and $q = 1$ if and only if $m \le 1$.",
            self.tier, width=6.0, size=th.SIZE_SMALL,
        )
        ex = kit.formula(r"p = (\tfrac14, \tfrac14, \tfrac12):\ \ m = \tfrac54,\ \ 2s^2 - 3s + 1 = 0,\ \ q = \tfrac12",
                         size=th.SIZE_MATH_SMALL - 6, color=self.color)
        side = VGroup(f1, thm, ex).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "In a Galton–Watson process, each individual has an independent number of children, with generating "
            "function phi and mean m. "
            "Starting from one individual, the expected size of generation n is m to the n. "
            "The chance of extinction by generation n is phi composed n times, evaluated at 0. "
            "Convexity carries the proof. "
            "Those iterates climb to a fixed point. "
            "So if an individual does not always have exactly one child, the extinction probability is the smallest root "
            "of phi of s equal to s, and it is 1 exactly when m is at most 1. "
            "With offspring probabilities a quarter, a quarter, and a half, the mean is 5 over 4. "
            "The roots are a half and 1, so extinction has probability one half."
        ) as t:
            self.play(Create(ax), Create(diag), Create(gen), FadeIn(gtag), run_time=1.2)
            self.play(FadeIn(f1), run_time=1.0)
            t.wait_until("Convexity carries")
            self.play(Create(cob, rate_func=linear), run_time=3.0)
            t.wait_until("So if an individual")
            self.play(FadeIn(thm, shift=UP * 0.1), run_time=1.0)
            t.wait_until("With offspring")
            self.play(FadeIn(ex), run_time=1.0)
            t.wait_until("The roots are")
            self.play(FadeIn(qdot), FadeIn(qtag), run_time=0.8)

    def convergence(self):
        self.slide("convergence", "Martingale convergence", book_section="s-martingales-and-optional-stopping")
        rg = kit.rng(1307)
        m, gens, count = 1.25, 22, 10
        paths = []
        for _ in range(count):
            z, w = 1, [1.0]
            for n in range(1, gens + 1):
                z = int(rg.choice(3, size=z, p=[0.25, 0.25, 0.5]).sum()) if z > 0 else 0
                w.append(z / m**n)
            paths.append(w)
        top = max(max(w) for w in paths)
        ymax = float(np.ceil(top))
        ax = kit.axes([0, gens, 5], [0, ymax, max(1, ymax // 3)], width=6.0, height=3.4,
                      y_numbers=list(range(0, int(ymax) + 1, int(max(1, ymax // 3)))), x_numbers=[0, 5, 10, 15, 20],
                      x_label=r"n", y_label=r"W_n")
        curves = VGroup(*[polyline([ax.c2p(i, v) for i, v in enumerate(w)], th.INK_4, width=2.5) for w in paths])
        for c, w in zip(curves, paths):
            c.set_stroke(color=th.BAD if w[-1] == 0 else self.color, width=2.8)
        plot = VGroup(ax, curves)
        cap = kit.math_label(r"W_n = Z_n / m^n,\ m = \tfrac54", size=th.SIZE_LABEL, color=th.INK_3)
        plot = VGroup(cap, plot).arrange(DOWN, buff=0.2)
        thm = kit.callout(
            "theorem",
            r"If $\sup_n \mathbb{E}|M_n| < \infty$, then $M_n$ converges almost surely to an integrable limit.",
            self.tier, title="Martingale convergence", width=6.0, size=th.SIZE_SMALL,
        )
        pts = kit.bullets(
            [
                r"Doob's upcrossing inequality: expected upcrossings of any interval are bounded.",
                r"Every nonnegative supermartingale converges.",
                r"Convergence in $L^1$ needs uniform integrability too.",
            ],
            size=th.SIZE_SMALL, width=6.0, buff=0.28,
        )
        side = VGroup(thm, pts).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "The martingale convergence theorem says that if the mean of the absolute value stays bounded, the "
            "martingale converges almost surely to an integrable limit. "
            "Doob's upcrossing inequality carries the proof: the expected number of upcrossings of any interval "
            "is bounded, so the path cannot oscillate forever. "
            "Every nonnegative supermartingale converges. "
            "Convergence in L 1 needs uniform integrability as well. "
            "Divide the generation size by m to the n, and you get a nonnegative martingale. "
            "Each path settles, some at 0 after extinction and some at a positive value."
        ) as t:
            self.play(FadeIn(thm, shift=UP * 0.1), run_time=1.0)
            t.wait_until("Doob's upcrossing")
            self.play(FadeIn(pts[0], shift=RIGHT * 0.1), run_time=0.9)
            t.wait_until("Every nonnegative")
            self.play(FadeIn(pts[1], shift=RIGHT * 0.1), run_time=0.8)
            t.wait_until("Convergence in")
            self.play(FadeIn(pts[2], shift=RIGHT * 0.1), run_time=0.8)
            t.wait_until("Divide the generation")
            self.play(Create(ax), FadeIn(cap), run_time=0.8)
            self.play(LaggedStart(*[Create(c, rate_func=linear) for c in curves], lag_ratio=0.1), run_time=3.5)

    def conditions(self):
        self.slide("conditions", "Where the conditions bite", book_section="s-where-the-conditions-bite")
        items = kit.bullets(
            [
                r"\textbf{Optional stopping.} The walk stopped at its first visit to 1 has $\mathbb{E}[S_T] = 1$, not $0$.",
                r"\textbf{Recurrence.} The walk on $\mathbb{Z}$ is null recurrent: no stationary distribution.",
                r"\textbf{Periodicity.} $P^n$ oscillates and the coupling proof fails; time averages still converge.",
                r"\textbf{Convergence in $L^1$.} Critical branching: $\mathbb{E}[Z_n] = 1$, yet $Z_n \to 0$.",
                r"\textbf{Explosion.} Rates $q_n = n^2$ give infinitely many jumps in finite time.",
            ],
            size=th.SIZE_SMALL, width=11.2, buff=0.34,
        )
        self.place(items, "top")
        items.shift(DOWN * 0.2)
        with self.narrate(
                        "Stop the symmetric walk at its first visit to 1. "
            "The time is finite almost surely, but its mean is infinite, and the stopped process is unbounded "
            "below, so the expected value is 1 and not 0. "
            "The walk on the integers is recurrent but null recurrent, so there is no stationary distribution. "
            "With period 2, the matrix power oscillates, and the coupling proof fails where the product chain "
            "must be irreducible. The ergodic averages still converge. "
            "A critical branching process has mean 1 at every generation, yet dies out almost surely. "
            "And a pure-birth chain with rates n squared explodes, making infinitely many jumps in finite time."
        ) as t:
            t.wait_until("Stop the symmetric walk")
            self.play(FadeIn(items[0], shift=RIGHT * 0.1), run_time=0.8)
            t.wait_until("The walk on the integers")
            self.play(FadeIn(items[1], shift=RIGHT * 0.1), run_time=0.8)
            t.wait_until("With period 2")
            self.play(FadeIn(items[2], shift=RIGHT * 0.1), run_time=0.8)
            t.wait_until("A critical branching")
            self.play(FadeIn(items[3], shift=RIGHT * 0.1), run_time=0.8)
            t.wait_until("And a pure-birth")
            self.play(FadeIn(items[4], shift=RIGHT * 0.1), run_time=0.8)
