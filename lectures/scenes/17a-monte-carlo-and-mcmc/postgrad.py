"""Chapter 17a, postgraduate tier: importance sampling, MCMC, diagnostics, HMC, variational inference.

Teaches from content/chapters/17a-monte-carlo-and-mcmc/postgrad.md.
Checked with numpy (the ESS curve is floored at 1, the smallest possible): grid cost m^d = 10^10 at m = 10, d = 10. Importance
sampling with pi = N(0, I_d), q = N(0, 4 I_d): E_q[w^2] = 4/sqrt(7) = 1.5119 per
coordinate, so 1.5119^10 = 62.4 and 1.5119^50 = 9.45e8; with n = 10,000 the
effective sample size is 160.3 at d = 10 and 1.06e-5 at d = 50 (a single
dominant weight, essentially one draw). Gibbs on a standard bivariate normal with
rho = 0.9: the X sequence is AR(1) with coefficient rho^2 = 0.81, tau =
1.81/0.19 = 9.53, ESS = 10,000/9.53 = 1,050. Mean-field CAVI on the same
target: factor variance 1 - rho^2 = 0.19 (standard deviation 0.436) against a
true variance of 1. Random-walk optimal acceptance 0.234; step-size scalings
d^(-1/2), d^(-1/3), d^(-1/4) for random walk, Langevin, HMC.
"""

import numpy as np
from manim import *
from scipy import stats

import kit
from kit import theme as th

RHO = 0.9


def _mixture_pdf(x):
    return 0.6 * stats.norm.pdf(x, -1.0, 0.7) + 0.4 * stats.norm.pdf(x, 1.6, 0.8)


def _mh_chain(n, seed, step=1.4):
    r = kit.rng(seed)
    x, out, moves = 3.0, [], []
    for _ in range(n):
        y = x + step * r.normal()
        acc = r.uniform() < min(1.0, _mixture_pdf(y) / _mixture_pdf(x))
        moves.append((x, y, acc))
        if acc:
            x = y
        out.append(x)
    return np.array(out), moves


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "Markov chain Monte Carlo and variational inference, as theorems. "
                "If the posterior has no formula, how do you compute anything from it, and how do you know "
                "the answer is right?"
            )
        )
        self.hard_integrals()
        self.importance()
        self.degeneracy()
        self.metropolis()
        self.detailed_balance()
        self.gibbs()
        self.clt()
        self.diagnostics()
        self.hmc()
        self.elbo()
        self.cavi()
        self.where_conditions_bite()
        self.closing_slide(
            [
                r"Monte Carlo error falls as $n^{-1/2}$ in any dimension, given draws from $\pi$.",
                r"Importance weights collapse with dimension; Metropolis-Hastings keeps $\pi$ stationary.",
                r"Chain error: $\sigma_f^2 = \operatorname{Var}_\pi(f)\,\tau$, and ESS is $n/\tau$.",
                r"Variational inference is fast, and it underdisperses.",
            ],
            narration=(
                "Here is what to keep. "
                "Monte Carlo error falls like one over root n in any dimension, once you can draw from the target. "
                "Importance weights collapse as dimension grows, so a chain takes over. "
                "Metropolis-Hastings leaves the target stationary by detailed balance, and the chain's error is "
                "the variance times the integrated autocorrelation time. "
                "Variational inference trades that guarantee for speed, and it underestimates spread."
            ),
            stepping_up="The research tier asks how fast, as a function of dimension and conditioning.",
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def hard_integrals(self):
        self.slide("hard-integrals", "Why posterior integrals are hard", book_section="s-why-posterior-integrals-are-hard")
        dots1 = VGroup(*[Dot([i * 0.36, 0, 0], radius=0.07, color=self.color) for i in range(10)])
        grid = VGroup(*[Dot([i * 0.36, j * 0.36, 0], radius=0.06, color=self.colors[1])
                        for i in range(10) for j in range(10)])
        cap1 = kit.label("d = 1: 10 nodes", size=th.SIZE_LABEL, color=th.INK_3)
        cap2 = kit.label("d = 2: 100 nodes", size=th.SIZE_LABEL, color=th.INK_3)
        c1 = VGroup(dots1, cap1).arrange(DOWN, buff=0.4)
        c2 = VGroup(grid, cap2).arrange(DOWN, buff=0.3)
        left = VGroup(c1, c2).arrange(RIGHT, buff=0.9, aligned_edge=DOWN)
        cost = kit.formula(r"m^d = 10^{10}\ \text{ at } m = 10,\ d = 10", size=th.SIZE_MATH_SMALL, color=th.BAD)
        mc = kit.formula(r"\sqrt{\operatorname{Var}_\pi(f)/n}", r"\ \propto\ n^{-1/2}\ \text{ for every } d",
                         size=th.SIZE_MATH_SMALL, color=self.color)
        right = VGroup(cost, mc).arrange(DOWN, buff=0.6, aligned_edge=LEFT)
        row_all = VGroup(left, right).arrange(RIGHT, buff=0.9)
        self.place(row_all)
        with self.narrate(
            "A posterior expectation is a d-dimensional integral. "
            "A product quadrature rule with ten nodes per axis needs ten nodes in one dimension, a hundred in two, "
            "and ten to the ten, ten billion evaluations, in ten dimensions. "
            "Monte Carlo replaces the grid by n draws from the posterior and averages. "
            "Its standard error is the root of the variance over n, and the rate, n to the minus one half, "
            "does not depend on d. "
            "That is the case for simulation, and it needs draws from the target."
        ) as t:
            self.play(FadeIn(c1), run_time=0.8)
            t.wait_until("A product quadrature")
            self.play(FadeIn(c2), run_time=1.0)
            t.wait_until("and ten to the ten")
            self.play(Write(cost), run_time=1.2)
            t.wait_until("Monte Carlo replaces")
            self.play(Write(mc), run_time=1.6)

    def importance(self):
        self.slide("importance-sampling", "Importance sampling: draw elsewhere, reweight",
                   book_section="s-importance-sampling-and-weight-degeneracy")
        ax = kit.axes([-6, 6, 2], [0, 0.45, 0.1], width=5.6, height=2.8, show_y_axis=False,
                      x_numbers=[-6, -3, 0, 3, 6])
        target = kit.density(ax, lambda x: stats.norm.pdf(x, 0, 1), color=self.color, fill_opacity=0.12)
        prop = kit.density(ax, lambda x: stats.norm.pdf(x, 0, 2), color=self.colors[1], fill_opacity=0.08)
        leg = kit.legend([(r"target $\pi$", self.color), (r"proposal $q$", self.colors[1])])
        leg.move_to(ax.c2p(4.2, 0.36))
        plot = VGroup(ax, target, prop, leg)
        est = kit.formula(
            r"\hat\pi_n(f) = \frac{\sum_{i=1}^n w_i f(\theta_i)}{\sum_{i=1}^n w_i}, \qquad "
            r"w_i = \frac{\gamma(\theta_i)}{q(\theta_i)}",
            size=th.SIZE_MATH_SMALL,
        )
        ess = kit.formula(r"\mathrm{ESS} = \frac{(\sum w_i)^2}{\sum w_i^2} \approx \frac{n}{\mathbb{E}_q[w^2]}",
                          size=th.SIZE_MATH_SMALL, color=self.color)
        right = VGroup(est, ess).arrange(DOWN, buff=0.5)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "Draw from a proposal q instead, and reweight. "
            "With an unnormalised target gamma, the weight of a draw is gamma over q. "
            "The self-normalised estimator is the weighted average of f, divided by the sum of the weights. "
            "It is consistent whenever q is positive wherever pi is, and it is biased at order one over n, "
            "because it is a ratio. "
            "Its accuracy is governed by the second moment of the weights. "
            "The effective sample size reports how many independent draws the weighted sample is worth."
        ) as t:
            self.play(Create(ax), FadeIn(target), FadeIn(prop), FadeIn(leg), run_time=1.4)
            t.wait_until("With an unnormalised")
            self.play(Write(est), run_time=2.0)
            t.wait_until("Its accuracy is governed")
            self.play(Write(ess), run_time=1.6)

    def degeneracy(self):
        self.slide("weight-degeneracy", "The weights collapse as dimension grows",
                   book_section="s-importance-sampling-and-weight-degeneracy")
        w = 4 / np.sqrt(7)
        ax = kit.axes([0, 50, 10], [0, 4, 1], width=6.6, height=3.6, x_label="d", x_numbers=[0, 10, 20, 30, 40, 50])
        ylabs = VGroup(*[
            kit.label(str(10 ** k), size=th.SIZE_LABEL - 2, color=th.INK_3).next_to(ax.c2p(0, k), LEFT, buff=0.15)
            for k in range(5)
        ])
        curve = ax.plot(lambda d: max(0.0, 4 - d * np.log10(w)), x_range=[0, 50, 0.5], color=self.color,
                        stroke_width=th.STROKE_CURVE)
        d10 = Dot(ax.c2p(10, 4 - 10 * np.log10(w)), color=th.BAD, radius=0.09)
        d50 = Dot(ax.c2p(50, 0), color=th.BAD, radius=0.09)
        l10 = kit.label("160", size=th.SIZE_LABEL, color=th.BAD).next_to(d10, UR, buff=0.12)
        l50 = kit.label("about 1 (floor)", size=th.SIZE_LABEL, color=th.BAD).next_to(d50, UP, buff=0.2).shift(LEFT * 0.9)
        ytitle = kit.label("ESS (log scale), floored at 1", size=th.SIZE_LABEL, color=th.INK_3).next_to(
            ax, UP, buff=0.15).align_to(ax, LEFT)
        plot = VGroup(ax, ylabs, curve, d10, d50, l10, l50, ytitle)
        facts = kit.bullets(
            [
                r"$\pi = N(0, I_d)$, $q = N(0, 4I_d)$",
                r"$\mathbb{E}_q[w^2] = (4/\sqrt 7)^d \approx 1.51^d$",
                r"$d = 10$: about $62$",
                r"$d = 50$: about $9.5 \times 10^8$",
                r"$n = 10^4$ draws: ESS $\approx 160$, then the floor of $1$",
            ],
            size=th.SIZE_SMALL, width=5.6, buff=0.28, marker_color=self.color,
        )
        row = VGroup(plot, facts).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "The weights collapse in high dimension. "
            "Take a standard normal target in d dimensions, and a proposal with four times the variance, "
            "which covers the target comfortably. "
            "In one dimension the second moment of the weight is four over root seven, about 1.51. "
            "Coordinates are independent, so in d dimensions it is 1.51 to the d. "
            "That is about 62 at d equal to 10. "
            "At d equal to 50 it is nearly a billion. "
            "Ten thousand draws then have an effective sample size of about 160 at d equal to 10, "
            "and essentially one at d equal to 50, where a single weight dominates the sum. "
            "The curve stops at one, the smallest value an effective sample size can take. "
            "The formula n over the second moment would fall below one there, so read the floor as one draw. "
            "And if pi has heavier tails than q, the second moment is infinite, and there is no central limit "
            "theorem at all."
        ) as t:
            self.play(FadeIn(facts[0], shift=RIGHT * 0.15), run_time=0.8)
            t.wait_until("In one dimension")
            self.play(FadeIn(facts[1], shift=RIGHT * 0.15), Create(ax), FadeIn(ylabs), run_time=1.2)
            t.wait_until("That is about 62")
            self.play(FadeIn(facts[2], shift=RIGHT * 0.15), Create(curve), run_time=2.0)
            t.wait_until("At d equal to 50")
            self.play(FadeIn(facts[3], shift=RIGHT * 0.15), FadeIn(d50), FadeIn(l50), run_time=0.8)
            t.wait_until("Ten thousand draws")
            self.play(FadeIn(facts[4], shift=RIGHT * 0.15), FadeIn(d10), FadeIn(l10), FadeIn(ytitle), run_time=0.8)

    def metropolis(self):
        self.slide("metropolis-hastings", "Metropolis-Hastings: let each draw depend on the last",
                   book_section="s-metropolis-hastings-and-detailed-balance")
        chain, moves = _mh_chain(3000, 1701)
        ax = kit.axes([-4, 5, 1], [0, 0.5, 0.1], width=6.4, height=3.2, show_y_axis=False,
                      x_numbers=[-4, -2, 0, 2, 4])
        target = kit.density(ax, _mixture_pdf, color=th.INK_4, fill_opacity=0)
        edges = np.linspace(-4, 5, 37)
        hist = kit.RunningHistogram(ax, edges, color=self.color)
        plot = VGroup(ax, target, hist.bars)
        rule = kit.formula(
            r"\alpha(x, y) = \min\left\{1, \frac{\pi(y)\,q(y, x)}{\pi(x)\,q(x, y)}\right\}",
            size=th.SIZE_MATH_SMALL,
        )
        cap = kit.prose(r"Only $\pi(y)/\pi(x)$ appears, so the unknown constant cancels.", size=th.SIZE_SMALL,
                        color=th.INK_2, width=5.4)
        right = VGroup(rule, cap).arrange(DOWN, buff=0.5)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.5)
        self.place(row)
        dot = Dot(ax.c2p(chain[0], 0.0), color=th.BAD, radius=0.1)
        with self.narrate(
            "The fix is to let each draw depend on the previous one. "
            "From the current state x, propose y from q, and accept it with probability alpha. "
            "Otherwise stay at x. "
            "Only the ratio of pi at y to pi at x appears, so the unknown normalising constant cancels. "
            "Watch the chain. "
            "It wanders at first, then its draws build a histogram that settles onto the target."
        ) as t:
            self.play(Create(ax), Create(target.curve), run_time=1.0)
            self.play(FadeIn(dot), run_time=0.3)
            t.wait_until("From the current state")
            self.play(Write(rule), run_time=1.8)
            t.wait_until("Only the ratio")
            self.play(FadeIn(cap), run_time=0.8)
            t.wait_until("Watch the chain")
            pos = 0
            for count in [10, 20, 60, 150, 400, 700, 1000, 660]:
                batch = chain[pos:pos + count]
                pos += count
                hist.add(batch)
                self.play(dot.animate.move_to(ax.c2p(batch[-1], 0.0)), hist.update(), run_time=0.55)

    def detailed_balance(self):
        self.slide("detailed-balance", "Detailed balance gives stationarity, not convergence",
                   book_section="s-metropolis-hastings-and-detailed-balance")
        stat = kit.callout(
            "theorem",
            r"The Metropolis-Hastings kernel satisfies $\pi(x)P(x, dy) = \pi(y)P(y, dx)$, hence $\pi P = \pi$. "
            r"For $y \ne x$, $\pi(x)q(x,y)\alpha(x,y) = \min\{\pi(x)q(x,y),\ \pi(y)q(y,x)\}$, symmetric in $x$ and $y$.",
            self.tier, title="Stationarity", width=12.4, size=th.SIZE_SMALL,
        )
        conv = kit.callout(
            "theorem",
            r"If $P$ is $\pi$-stationary, $\pi$-irreducible, and aperiodic, then "
            r"$\lVert P^n(x, \cdot) - \pi\rVert_{\mathrm{TV}} \to 0$ for $\pi$-almost every $x$, "
            r"and for every $x$ if the chain is Harris recurrent.",
            self.tier, title="Convergence (Tierney, 1994)", width=12.4, size=th.SIZE_SMALL,
        )
        suff = kit.prose(r"Detailed balance is sufficient for stationarity, not necessary.", size=th.SIZE_SMALL,
                         color=self.color, width=12.0)
        col = VGroup(stat, suff, conv).arrange(DOWN, buff=0.35)
        self.place(col)
        with self.narrate(
            "The kernel satisfies detailed balance. "
            "For a move from x to y, the flow of probability, pi of x times q times alpha, equals a minimum of "
            "two terms that is symmetric in x and y. "
            "So the flow out equals the flow back. "
            "Integrating over x gives stationarity. "
            "Detailed balance is sufficient for stationarity, but not necessary. "
            "And stationarity is not convergence. "
            "Tierney's theorem adds two conditions: the chain must be pi-irreducible and aperiodic. "
            "Then the distribution of the chain converges to pi in total variation, "
            "from almost every starting point, and from every starting point if the chain is Harris recurrent. "
            "A random-walk proposal with positive density everywhere supplies both conditions, for any positive target."
        ) as t:
            self.play(FadeIn(stat), run_time=1.4)
            t.wait_until("Detailed balance is sufficient")
            self.play(FadeIn(suff), run_time=0.6)
            t.wait_until("And stationarity is not")
            self.play(FadeIn(conv), run_time=1.4)

    def gibbs(self):
        self.slide("gibbs", "Gibbs sampling: exact conditionals, correlated draws",
                   book_section="s-gibbs-sampling")
        r = kit.rng(1702)
        sd = np.sqrt(1 - RHO**2)
        x, y, path = -2.0, -2.0, [(-2.0, -2.0)]
        for _ in range(14):
            x = r.normal(RHO * y, sd)
            path.append((x, y))
            y = r.normal(RHO * x, sd)
            path.append((x, y))
        ax = kit.axes([-3, 3, 1], [-3, 3, 1], width=4.4, height=4.4, x_numbers=[-2, 0, 2], y_numbers=[-2, 0, 2])
        L = np.linalg.cholesky(np.array([[1, RHO], [RHO, 1]]))
        ell = VMobject(color=th.INK_4, stroke_width=2)
        ell.set_points_as_corners([ax.c2p(*(2 * L @ [np.cos(a), np.sin(a)])) for a in np.linspace(0, TAU, 80)])
        steps = VGroup(*[
            Line(ax.c2p(*path[i]), ax.c2p(*path[i + 1]), color=self.color, stroke_width=2.5)
            for i in range(len(path) - 1)
        ])
        plot = VGroup(ax, ell, steps)
        facts = VGroup(
            kit.prose(r"Update each block from $\pi(\theta_j \mid \theta_{-j})$: acceptance ratio $1$.",
                      size=th.SIZE_SMALL, width=6.6),
            kit.formula(r"X \mid Y = y \sim N(\rho y,\, 1-\rho^2)", size=th.SIZE_MATH_SMALL),
            kit.prose(r"The $X$ values form an AR(1) process with coefficient $\rho^2 = 0.81$ at $\rho = 0.9$.",
                      size=th.SIZE_SMALL, color=self.color, width=6.6),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plot, facts).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "Gibbs sampling updates one block at a time from its full conditional. "
            "Each update is a Metropolis-Hastings step whose acceptance ratio is exactly one. "
            "Its weakness is correlation. "
            "For a standard bivariate normal with correlation 0.9, each conditional is a normal that leans "
            "on the other coordinate. "
            "Watch the path: it crawls along the ridge in small steps. "
            "The sequence of x values is an AR one process, with coefficient 0.81."
        ) as t:
            self.play(Create(ax), Create(ell), run_time=1.0)
            self.play(FadeIn(facts[0]), run_time=0.8)
            t.wait_until("For a standard bivariate")
            self.play(Write(facts[1]), run_time=1.2)
            t.wait_until("Watch the path")
            self.play(LaggedStart(*[Create(s) for s in steps], lag_ratio=0.12), run_time=4.0)
            t.wait_until("The sequence of x")
            self.play(FadeIn(facts[2]), run_time=0.8)

    def clt(self):
        self.slide("markov-clt", "The Markov chain CLT and effective sample size",
                   book_section="s-convergence-ergodic-averages-and-the-markov-chain-clt")
        thm = kit.formula(
            r"\sqrt n\,(\bar f_n - \pi(f)) \xrightarrow{d} N(0, \sigma_f^2), \qquad "
            r"\sigma_f^2 = \operatorname{Var}_\pi(f)\underbrace{\Big(1 + 2\sum_{k=1}^\infty \rho_k\Big)}_{\tau}",
            size=th.SIZE_MATH_SMALL,
        )
        cond = kit.prose(r"Ergodic theorem: Harris recurrent, $f \in L^1(\pi)$. CLT: geometrically ergodic with "
                         r"$\pi(|f|^{2+\delta}) < \infty$, or reversible and geometrically ergodic with "
                         r"$f \in L^2(\pi)$. $\rho_k$ is the lag-$k$ autocorrelation at stationarity.",
                         size=th.SIZE_LABEL, color=th.INK_3, width=12.2)
        ax = kit.axes([0, 20, 5], [0, 1, 0.5], width=4.8, height=2.4, x_label="k", x_numbers=[0, 5, 10, 15, 20])
        acf = kit.bars(ax, np.arange(1, 21), [0.81**k for k in range(1, 20)], color=self.color)
        plot = VGroup(ax, acf)
        res = VGroup(
            kit.formula(r"\text{AR(1), } \phi = 0.81:\ \tau = \frac{1+\phi}{1-\phi} = \frac{1.81}{0.19} \approx 9.53", size=th.SIZE_MATH_SMALL),
            kit.formula(r"\mathrm{ESS} = \frac{n}{\tau} = \frac{10{,}000}{9.53} \approx 1{,}050",
                        size=th.SIZE_MATH_SMALL, color=self.color),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        low = VGroup(plot, res).arrange(RIGHT, buff=0.6)
        col = VGroup(thm, cond, low).arrange(DOWN, buff=0.35)
        self.place(col)
        with self.narrate(
            "The estimator is the ergodic average. "
            "For a Harris recurrent chain, the ergodic theorem says it converges almost surely, if f is integrable. "
            "Under the Markov chain central limit theorem, it is asymptotically normal, "
            "with variance equal to the variance of f times a bracket. "
            "The conditions are geometric ergodicity plus a moment bound, "
            "or reversibility and geometric ergodicity with finite variance. "
            "The bracket, one plus twice the sum of the autocorrelations, is the integrated autocorrelation time, tau. "
            "The effective sample size is n over tau. "
            "For the Gibbs x values, an AR one chain with coefficient 0.81, tau is 9.53, so ten thousand Gibbs sweeps "
            "are worth about 1,050 independent draws."
        ) as t:
            self.play(Write(thm), run_time=2.2)
            t.wait_until("The conditions are")
            self.play(FadeIn(cond), run_time=0.8)
            t.wait_until("The bracket")
            self.play(Create(ax), FadeIn(acf, lag_ratio=0.1), run_time=2.0)
            t.wait_until("The effective sample size")
            self.play(Write(res[0]), run_time=1.2)
            t.wait_until("For the Gibbs x")
            self.play(Write(res[1]), run_time=1.2)

    def diagnostics(self):
        self.slide("rhat", "Burn-in and R hat: do the chains agree?",
                   book_section="s-convergence-ergodic-averages-and-the-markov-chain-clt")
        r = kit.rng(1703)
        n = 200
        starts = [-6, -2, 3, 7]
        ax = kit.axes([0, n, 50], [-8, 8, 4], width=6.2, height=3.4, x_label=r"\text{iteration}", y_numbers=[-8, 0, 8],
                      x_numbers=[0, 100, 200])
        traces = VGroup()
        for s, col in zip(starts, self.colors):
            vals = [s]
            for _ in range(n - 1):
                vals.append(0.95 * vals[-1] + np.sqrt(1 - 0.95**2) * r.normal())
            traces.add(ax.plot_line_graph(list(range(n)), vals, add_vertex_dots=False, line_color=col,
                                          stroke_width=2)["line_graph"])
        burn = Rectangle(width=ax.c2p(60, 0)[0] - ax.c2p(0, 0)[0], height=ax.c2p(0, 8)[1] - ax.c2p(0, -8)[1],
                         fill_color=th.INK_4, fill_opacity=0.15, stroke_width=0)
        burn.move_to([(ax.c2p(60, 0)[0] + ax.c2p(0, 0)[0]) / 2, ax.c2p(0, 0)[1], 0])
        burn_lab = kit.label("burn-in", size=th.SIZE_LABEL, color=th.INK_3).move_to(
            [burn.get_center()[0], ax.c2p(0, 7.2)[1], 0])
        plot = VGroup(ax, traces, burn, burn_lab)
        rhat = kit.formula(r"\hat R = \sqrt{\frac{\frac{n-1}{n}W + \frac{1}{n}B}{W}}", size=th.SIZE_MATH_SMALL)
        txt = kit.prose(r"$W$ mean within-chain variance, $B$ $n$ times the variance of the chain means. "
                        r"Split, rank-normalise, ask for $\hat R < 1.01$ with adequate ESS. Near $1$ is necessary, "
                        r"not sufficient.", size=th.SIZE_SMALL, color=th.INK_2,
                        width=5.2)
        right = VGroup(rhat, txt).arrange(DOWN, buff=0.5)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "Burn-in discards the early draws, taken while the chain still remembers its start. "
            "To check, run several chains from dispersed starting points. "
            "R hat compares the mean variance within each chain, W, to the between-chain variance, B. "
            "It is close to one when the chains agree. "
            "That is necessary evidence, not proof: chains stuck in the same mode agree with each other "
            "and still misreport the target. "
            "Vehtari and colleagues split each chain in half and rank-normalise the draws, "
            "so heavy tails do not distort the variances. "
            "They ask for R hat below 1.01, together with an adequate effective sample size.",
            say=(
                "Burn-in discards the early draws, taken while the chain still remembers its start. "
                "To check, run several chains from dispersed starting points. "
                "R hat compares the mean variance within each chain, W, to the between-chain variance, B. "
                "It is close to one when the chains agree. "
                "That is necessary evidence, not proof: chains stuck in the same mode agree with each other "
                "and still misreport the target. "
                "Veh-tah-ree and colleagues split each chain in half and rank-normalise the draws, "
                "so heavy tails do not distort the variances. "
                "They ask for R hat below 1.01, together with an adequate effective sample size."
            ),
        ) as t:
            self.play(Create(ax), run_time=0.6)
            self.play(FadeIn(burn), FadeIn(burn_lab), run_time=0.6)
            t.wait_until("To check, run")
            self.play(LaggedStart(*[Create(tr) for tr in traces], lag_ratio=0.15), run_time=3.5)
            t.wait_until("R hat compares")
            self.play(Write(rhat), run_time=1.6)
            t.wait_until("Vehtari and colleagues")
            self.play(FadeIn(txt), run_time=0.8)

    def hmc(self):
        self.slide("hmc", "Hamiltonian Monte Carlo uses the gradient",
                   book_section="s-hamiltonian-monte-carlo")
        # Leapfrog on a standard bivariate normal with correlation RHO.
        S = np.array([[1, RHO], [RHO, 1]])
        P = np.linalg.inv(S)
        th_, p = np.array([-1.6, -1.2]), np.array([1.0, 1.2])
        eps, pts = 0.12, [th_.copy()]
        p = p - 0.5 * eps * (P @ th_)
        for _ in range(26):
            th_ = th_ + eps * p
            pts.append(th_.copy())
            p = p - eps * (P @ th_)
        ax = kit.axes([-3, 3, 1], [-3, 3, 1], width=4.4, height=4.4, x_numbers=[-2, 0, 2], y_numbers=[-2, 0, 2])
        L = np.linalg.cholesky(S)
        ell = VMobject(color=th.INK_4, stroke_width=2)
        ell.set_points_as_corners([ax.c2p(*(2 * L @ [np.cos(a), np.sin(a)])) for a in np.linspace(0, TAU, 80)])
        traj = VMobject(color=self.color, stroke_width=th.STROKE_CURVE)
        traj.set_points_as_corners([ax.c2p(*q) for q in pts])
        plot = VGroup(ax, ell, traj)
        ham = kit.formula(r"H(\theta, p) = -\log\pi(\theta) + \tfrac12 p^\top M^{-1}p", size=th.SIZE_MATH_SMALL)
        acc = kit.formula(r"\text{accept with } \min\{1, e^{-\Delta H}\}", size=th.SIZE_MATH_SMALL, color=self.color)
        tab = kit.table(
            [["random walk", r"$d^{-1/2}$"], ["Langevin", r"$d^{-1/3}$"], ["HMC", r"$d^{-1/4}$"]],
            header=["proposal", "step size"], align="lc",
        )
        capt = kit.prose(r"Product targets, as $d \to \infty$.", size=th.SIZE_SMALL, color=th.INK_2, width=5.2)
        right = VGroup(ham, acc, tab, capt).arrange(DOWN, buff=0.35)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.5)
        self.place(row)
        hmc_text = (
            "Random-walk proposals diffuse. "
            "In d dimensions the step size must shrink like d to the minus one half, "
            "and the best acceptance rate is 0.234. "
            "Both results are asymptotic, for targets that are products of independent coordinates. "
            "Hamiltonian Monte Carlo uses the gradient. "
            "Add a momentum, define the energy H, and follow Hamilton's equations with the leapfrog integrator. "
            "The map is volume-preserving and reversible under a momentum flip, so a Metropolis correction makes the chain exact, "
            "and the energy error is small. "
            "On such targets the step size can scale as d to the minus one quarter, against one third for Langevin. "
            "The No-U-Turn sampler tunes the number of steps automatically."
        )
        with self.narrate(hmc_text, say=hmc_text.replace("Langevin", "Lahn-zhuh-van")) as t:
            self.play(Create(ax), Create(ell), run_time=1.0)
            t.wait_until("Hamiltonian Monte Carlo uses")
            self.play(Write(ham), run_time=1.4)
            t.wait_until("Add a momentum")
            self.play(Create(traj), run_time=3.0, rate_func=linear)
            t.wait_until("The map is volume-preserving")
            self.play(Write(acc), run_time=1.2)
            t.wait_until("On such targets")
            self.play(FadeIn(tab), FadeIn(capt), run_time=1.2)

    def elbo(self):
        self.slide("elbo", "Variational inference: optimise instead of sample",
                   book_section="s-variational-inference")
        goal = kit.formula(
            r"q^* = \operatorname*{arg\,min}_{q \in \mathcal{Q}} \operatorname{KL}\big(q \,\|\, p(\cdot \mid x)\big)",
            size=th.SIZE_MATH_SMALL,
        )
        ident = kit.formula(
            r"\log p(x)", r"=", r"\underbrace{\mathbb{E}_q[\log p(x,\theta)] - \mathbb{E}_q[\log q(\theta)]}_{\mathrm{ELBO}(q)}",
            r"+", r"\operatorname{KL}\big(q \,\|\, p(\cdot \mid x)\big)",
            size=th.SIZE_MATH_SMALL - 2,
        )
        note = kit.prose(r"$\log p(x)$ does not depend on $q$, so maximising the ELBO minimises the divergence.",
                         size=th.SIZE_SMALL, color=self.color, width=12.0)
        col = VGroup(goal, ident, note).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "Variational inference picks a tractable family of distributions, and finds the member closest "
            "to the posterior in KL divergence. "
            "That objective contains the unknown evidence, p of x. "
            "But the evidence splits into two parts: the evidence lower bound, and the divergence itself. "
            "The log evidence does not depend on q. "
            "So maximising the lower bound minimises the divergence, and the unknown constant never appears."
        ) as t:
            self.play(Write(goal), run_time=1.8)
            t.wait_until("That objective contains")
            self.play(Write(ident), run_time=2.4)
            t.wait_until("The log evidence")
            self.play(FadeIn(note), run_time=0.8)

    def cavi(self):
        self.slide("cavi-underdispersion", "Mean-field CAVI underdisperses",
                   book_section="s-variational-inference")
        sdq = np.sqrt(1 - RHO**2)
        ax = kit.axes([-3, 3, 1], [-3, 3, 1], width=4.4, height=4.4, x_numbers=[-2, 0, 2], y_numbers=[-2, 0, 2])
        L = np.linalg.cholesky(np.array([[1, RHO], [RHO, 1]]))
        true = VMobject(color=self.colors[1], stroke_width=th.STROKE_CURVE)
        true.set_points_as_corners([ax.c2p(*(2 * L @ [np.cos(a), np.sin(a)])) for a in np.linspace(0, TAU, 80)])
        mf = VMobject(color=self.color, stroke_width=th.STROKE_CURVE)
        mf.set_points_as_corners([ax.c2p(2 * sdq * np.cos(a), 2 * sdq * np.sin(a)) for a in np.linspace(0, TAU, 80)])
        leg = kit.legend([(r"true posterior $\pi$", self.colors[1]), (r"mean-field $q^*$", self.color)])
        plot = VGroup(ax, true, mf)
        facts = VGroup(
            kit.formula(r"q_j^*(\theta_j) \propto \exp\{\mathbb{E}_{-j}[\log p(x, \theta_j, \theta_{-j})]\}",
                        size=th.SIZE_MATH_SMALL - 4),
            kit.prose(r"Gaussian target: exact means, but factor variance $1/\Lambda_{jj}$, the conditional "
                      r"variance.", size=th.SIZE_SMALL, width=6.8),
            kit.formula(r"0.19 \text{ against a true } 1", size=th.SIZE_MATH_SMALL, color=th.BAD),
            leg,
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plot, facts).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "Take a mean-field family, where the factors are independent. "
            "Holding the others fixed, each factor is set from an expectation of the log joint, "
            "which is a closed-form update in conditionally conjugate models. "
            "Coordinate ascent increases the lower bound at every step, and converges to a local optimum. "
            "The direction of the KL divergence matters. "
            "It punishes q for putting mass where p has little, and ignores mass of p that q misses. "
            "For a Gaussian target, the means come out exact. "
            "But each factor's variance is one over the diagonal precision, the conditional variance, never larger than the marginal. "
            "At correlation 0.9 that is 0.19, against a true variance of one. "
            "Mean-field underdisperses, and its credible intervals are too narrow."
        ) as t:
            self.play(Create(ax), Create(true), FadeIn(leg), run_time=1.2)
            t.wait_until("Holding the others")
            self.play(Write(facts[0]), run_time=1.8)
            t.wait_until("The direction of the KL")
            self.play(Create(mf), run_time=1.2)
            t.wait_until("For a Gaussian target")
            self.play(FadeIn(facts[1]), run_time=0.8)
            t.wait_until("At correlation 0.9")
            self.play(Write(facts[2]), run_time=1.0)

    def where_conditions_bite(self):
        self.slide("where-conditions-bite", "Where the conditions bite",
                   book_section="s-where-the-conditions-bite")
        items = kit.bullets(
            [
                r"\textbf{Two separated modes.} Detailed balance and irreducibility hold, yet every chain reports "
                r"one mode. $\hat R$ catches it only if chains start in different modes.",
                r"\textbf{Heavy tails.} If $\pi$ has heavier tails than $q$, an independence sampler is not "
                r"geometrically ergodic, so the ergodic theorem holds and the CLT can fail.",
                r"\textbf{Variational variances.} The underdispersion does not vanish with more data, so credible "
                r"intervals can undercover at every sample size.",
            ],
            size=th.SIZE_SMALL, width=12.2, buff=0.5, marker_color=self.color,
        )
        self.place(items, "top")
        with self.narrate(
            "Three cases show where the conditions bite. "
            "First, a random-walk sampler on two well-separated modes satisfies detailed balance, "
            "yet in any practical run it never crosses the gap. "
            "Every chain reports one mode, and R hat notices only if the chains started in different modes. "
            "Second, an independence sampler for a target with heavier tails than its proposal "
            "stalls in the tails. "
            "It is not geometrically ergodic, so the ergodic theorem still holds but the central limit theorem "
            "and its error bar can fail. "
            "Third, variational posteriors can undercover at every sample size, "
            "because the underdispersion does not vanish with more data."
        ) as t:
            t.wait_until("First, a random-walk")
            self.play(FadeIn(items[0], shift=RIGHT * 0.15), run_time=0.8)
            t.wait_until("Second, an independence")
            self.play(FadeIn(items[1], shift=RIGHT * 0.15), run_time=0.8)
            t.wait_until("Third, variational")
            self.play(FadeIn(items[2], shift=RIGHT * 0.15), run_time=0.8)
