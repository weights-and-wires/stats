"""Chapter 7, advanced undergraduate tier: distribution functions in practice.

A longer lecture that follows the undergraduate pages and their deep file.
It teaches what neither the undergraduate lecture (the function view, the
three properties of F, jumps and slopes, rainfall, the probability integral
transform, the cdf method for X squared, inverse sampling of an exponential)
nor the postgraduate lecture (measurable maps, the pi-system argument,
Radon-Nikodym densities, the Lebesgue decomposition, the Cantor law, the
generalised inverse and Skorokhod) covers: reading interval probabilities off
F at the endpoints, inversion and the PIT as working tools, transformations in
full, censoring, maxima and minima, and where F and its inverse reappear.

Numbers (checked with numpy and scipy):

- Foundations: X = heads in three fair tosses, p = 1/8, 3/8, 3/8, 1/8 and
  F(0..3) = 0.125, 0.5, 0.875, 1. F(x) = x^2 on [0, 1] (the larger of two
  uniforms): F^{-1}(u) = sqrt(u), so u = 0.36 gives 0.6, u = 0.81 gives 0.9,
  and the median is sqrt(0.5) = 0.707.
- Intervals for the coins, a = 1, b = 2: P(1 < X <= 2) = 3/8, P(1 <= X <= 2)
  = 6/8, P(1 < X < 2) = 0, P(X > 1) = 4/8.
- Poisson(2) calls: F(2) = 0.6767, F(3) = 0.8571, P(X >= 3) = 1 - F(2) =
  0.323; the slip 1 - F(3) = 0.143.
- Uniform(0, 10): P(2 < X <= 5) = 0.3 for all four endpoint choices.
- Geometric p(k) = 2^{-k}: 3 jumps above 1/10, 6 above 1/100.
- Discrete inversion of the coins: u = 0.05, 0.30, 0.50, 0.93 give 0, 1, 1, 3.
  100,000 draws (seed 7101): frequencies 0.1244, 0.3749, 0.3768, 0.1239.
- PIT (seed 7102), 5000 draws each: Gamma(2) cdf values, KS p = 0.79;
  Poisson(3) cdf values, KS p about 8e-212, values 0.0498, 0.199, 0.423,
  0.647, 0.815.
- Model check (seed 7103): 200 Gamma(2) values, mean 1.97. Exponential fit
  with that mean: decile counts 3, 6, 25, 22, 27, 32, 19, 24, 32, 10 (a hump).
  Gamma fit (shape 2.11, scale 0.935): 20, 22, 20, 23, 20, 22, 7, 19, 27, 20.
- Tails: 1 - Phi(10) = 0 in double precision, sf(10) = 7.6e-24;
  1 - Phi(8) = 6.66e-16 against sf(8) = 6.22e-16, 7% too large.
- Y = 1/X, X ~ Uniform(1, 2): F_Y(y) = 2 - 1/y, f_Y(y) = 1/y^2 on [1/2, 1],
  integral 1.
- Celsius N(20, 3^2) to Fahrenheit 32 + 1.8X: N(68, 5.4^2); peaks 0.133 and
  0.0739.
- Lognormal, X ~ N(0, 0.5^2): mode exp(-0.25) = 0.779, median 1, mean
  exp(0.125) = 1.133. Without the 1/y factor the curve integrates to 1.133.
- Z^2: P(Z^2 <= 1) = 0.683, chi2_{1,0.05} = 3.841 = 1.96^2. 20,000 draws (seed
  7104): 0.681 at most 1, 0.049 above 3.84.
- |heads - tails| = |2X - 3| for three tosses: p(1) = 6/8, p(3) = 2/8.
- Censoring, T ~ Exponential mean 1000, c = 1500: atom exp(-1.5) = 0.223,
  E[min(T, c)] = 1000(1 - exp(-1.5)) = 777. Twelve bulbs (seed 7120): two
  outlive 1500. 20,000 bulbs (seed 7115): 22.0% at 1500, average 775. Fifty
  bulbs (seed 7106): 39 failures, 11 censored, naive mean 776, censored
  estimate sum(y)/d = 994.
- Disks: 20 Exponential(mean 5) lifetimes, minimum Exponential(rate 4), mean
  0.25 years, P(m > 1) = exp(-4) = 0.0183. 10,000 arrays (seed 7107): 1.85%
  survive the year, mean minimum 0.250.
- Uniform maxima, n = 20: P(M > 0.95) = 1 - 0.95^20 = 0.642.
- Shared supply: exp(-2.1) = 0.122, 6.7 times 0.0183. Identical lifetimes:
  exp(-0.2) = 0.819, 44.7 times.
- Quantiles: z_{0.05} = 1.645, z_{0.025} = 1.960, t_{9,0.025} = 2.262,
  chi2_{1,0.05} = 3.841.
- Empirical F of 2.1, 3.4, 1.8, 5.0, 2.7, 3.9, 2.2, 4.6: u = 0.20 gives 2.1,
  u = 0.55 gives 3.4.
"""

from manim import *
from scipy import stats

import kit
from kit import theme as th

# Data ------------------------------------------------------------------------

COIN_X = np.array([0, 1, 2, 3])
COIN_P = np.array([1, 3, 3, 1]) / 8
COIN_F = np.cumsum(COIN_P)

POIS = stats.poisson(2)
P_GE3 = float(1 - POIS.cdf(2))  # 0.323
P_SLIP = float(1 - POIS.cdf(3))  # 0.143


def _inversion():
    u = kit.rng(7101).uniform(size=100_000)
    d = np.searchsorted(COIN_F, u)
    return np.bincount(d, minlength=4) / u.size


INV_FREQ = _inversion()


def _pit():
    r = kit.rng(7102)
    g = stats.gamma(2.0)
    p = stats.poisson(3.0)
    uc = g.cdf(g.rvs(size=5000, random_state=r))
    ud = p.cdf(p.rvs(size=5000, random_state=r))
    return uc, ud, stats.kstest(uc, "uniform").pvalue, stats.kstest(ud, "uniform").pvalue


PIT_C, PIT_D, KS_C, KS_D = _pit()


def _model_check():
    x = stats.gamma(2.0).rvs(size=200, random_state=kit.rng(7103))
    m = x.mean()
    u_exp = 1 - np.exp(-x / m)
    a, _, s = stats.gamma.fit(x, floc=0)
    u_gam = stats.gamma.cdf(x, a, scale=s)
    edges = np.linspace(0, 1, 11)
    return m, np.histogram(u_exp, edges)[0], np.histogram(u_gam, edges)[0], a, s


MC_MEAN, MC_EXP, MC_GAM, MC_A, MC_S = _model_check()

LN_SIG = 0.5

CHI_Z = kit.rng(7104).standard_normal(20000)

C_CUT = 1500.0
C_ATOM = float(np.exp(-1.5))
C_EMIN = 1000 * (1 - np.exp(-1.5))
C_TWELVE = kit.rng(7120).exponential(1000, size=12)
_c_big = np.minimum(kit.rng(7115).exponential(1000, size=20000), C_CUT)
C_FRAC = float(np.mean(_c_big == C_CUT))
C_BIG_MEAN = float(_c_big.mean())
_c50 = kit.rng(7106).exponential(1000, size=50)
C50_Y = np.minimum(_c50, C_CUT)
C50_D = int((_c50 < C_CUT).sum())
C50_NAIVE = float(C50_Y.mean())
C50_HAT = float(C50_Y.sum() / C50_D)

_disks = kit.rng(7107).exponential(5, size=(10000, 20)).min(axis=1)
DISK_SURV = float(np.mean(_disks > 1))
DISK_MEAN = float(_disks.mean())
P_IND = float(np.exp(-4))
P_SHOCK = float(np.exp(-2.1))
P_SAME = float(np.exp(-0.2))

DELIVERY = np.array([2.1, 3.4, 1.8, 5.0, 2.7, 3.9, 2.2, 4.6])


# Helpers ---------------------------------------------------------------------


def stair(ax, xs, Fs, x_lo, x_hi, color, radius=0.06):
    """A step cdf: flats, closed dots on top of each jump, open dots below."""
    flats, closed, opened = VGroup(), VGroup(), VGroup()
    flats.add(Line(ax.c2p(x_lo, 0), ax.c2p(xs[0], 0), color=color, stroke_width=th.STROKE_CURVE))
    for i, (x, F) in enumerate(zip(xs, Fs)):
        end = xs[i + 1] if i + 1 < len(xs) else x_hi
        below = Fs[i - 1] if i > 0 else 0.0
        flats.add(Line(ax.c2p(x, F), ax.c2p(end, F), color=color, stroke_width=th.STROKE_CURVE))
        closed.add(Dot(ax.c2p(x, F), radius=radius, color=color))
        opened.add(Circle(radius=radius, color=color, stroke_width=2.5, fill_color=th.CANVAS,
                          fill_opacity=1).move_to(ax.c2p(x, below)))
    return VGroup(flats, opened, closed)


def y_ticks(ax, values, texs, size=th.SIZE_LABEL - 2):
    return VGroup(*[kit.math_label(t, size=size, color=th.INK_3).next_to(ax.c2p(ax.x_range[0], v), LEFT, 0.14)
                    for v, t in zip(values, texs)])


def left_axis(ax):
    """Hides manim's y-axis at x = 0 and draws one at the left edge instead."""
    ax.y_axis.set_opacity(0)
    x0, (y0, y1) = ax.x_range[0], ax.y_range[:2]
    ax.add(Line(ax.c2p(x0, y0), ax.c2p(x0, y1), color=th.INK_3, stroke_width=th.STROKE_AXIS))
    return ax


def coin_axes(width=6.0, height=3.6):
    ax = kit.axes([-1, 4, 1], [0, 1.1, 0.25], width=width, height=height, x_numbers=[0, 1, 2, 3], x_label="x")
    left_axis(ax)
    ax.add(y_ticks(ax, COIN_F[:3], [r"\tfrac18", r"\tfrac12", r"\tfrac78"]))
    return ax


def sci(v: float, digits: int = 1) -> str:
    m, e = f"{abs(v):.{digits}e}".split("e")
    sign = "-" if v < 0 else ""
    return rf"{sign}{m}\times 10^{{{int(e)}}}"


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "Random variables, in practice. How do you turn an uncertain outcome into a number you can "
                "calculate with, and then calculate with it correctly?"
            )
        )
        self.recap()
        self.foundation_running_total()
        self.foundation_inverse()
        self.plan()
        # Reading F correctly.
        self.interval_rules()
        self.left_limits()
        self.at_least_trap()
        self.continuous_agree()
        self.countable_jumps()
        # Sampling and checking with F.
        self.discrete_inversion()
        self.inverse_lemma()
        self.inversion_check()
        self.pit_jumps()
        self.pit_check()
        self.pit_shapes()
        self.scipy_map()
        self.sf_precision()
        # Transformations in full.
        self.decreasing_map()
        self.location_scale()
        self.lognormal()
        self.missing_stretch()
        self.chi_square_one()
        self.chi_square_sim()
        self.discrete_map()
        # Censoring.
        self.censored_test()
        self.censored_f()
        self.censored_spike()
        self.censored_mean()
        self.censored_fix()
        # Maxima and minima.
        self.max_min()
        self.disk_array()
        self.disk_sim()
        self.uniform_max()
        self.shared_shock()
        self.marginals_not_enough()
        # Where these objects reappear.
        self.critical_values()
        self.ecdf()
        self.continuity_points()
        self.jacobian_ahead()
        self.checklist()
        self.closing_slide(
            [
                r"Endpoints matter only at jumps.",
                r"$F^{-1}(U)$ samples any law.",
                r"$F(X)$ is uniform only for continuous $F$.",
                r"A transformed density needs $|h'(y)|$.",
                r"Censoring makes an atom; $F^n$ needs independence.",
            ],
            narration=(
                "Here is what to keep. "
                "Endpoints matter only where F jumps, and the chance that X is at least x is one minus the left "
                "limit of F. "
                "The generalised inverse samples any distribution, discrete or continuous. "
                "F of X is uniform only when F is continuous, and that fact gives you a check on a fitted model. "
                "A transformed density needs the stretch factor, and a quick integral tells you whether you "
                "remembered it. "
                "Censored values form an atom that you must not average away, and the formulas for maxima and "
                "minima hold only under independence. "
                "The next chapter, Expectation and moments, asks what a random variable is worth on average, and "
                "how far it strays."
            ),
            stepping_up=(
                r"The postgraduate lecture makes a random variable a measurable map, unifies mass functions and "
                r"densities, and meets a third kind of law with no density at all."
            ),
            book_section="s-stepping-up",
        )

    # Opening -----------------------------------------------------------------

    def recap(self):
        self.slide("recap", "Where this lecture sits", book_section="s-what-you-already-know")

        def card(head, color, body, filled=False):
            h = kit.label(head, size=th.SIZE_LABEL, color=color, weight=SEMIBOLD)
            b = kit.prose(body, size=th.SIZE_LABEL, color=th.INK_2, width=3.5)
            col = VGroup(h, b).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
            panel = RoundedRectangle(width=4.15, height=5.0, corner_radius=0.12,
                                     fill_color=th.tint(color, 0.10 if filled else 0.05), fill_opacity=1,
                                     stroke_color=color if filled else th.RULE, stroke_width=2.5 if filled else 1.5)
            col.move_to(panel).align_to(panel, UP).shift(DOWN * 0.3)
            col.align_to(panel, LEFT).shift(RIGHT * 0.22)
            return VGroup(panel, col)

        ug = card("Undergraduate lecture", th.tier_color("undergrad"),
                  r"A random variable as a function; the three properties of $F$; jumps give the mass, slopes "
                  r"the density; rainfall as a mixture; $F(X)$ is uniform; the density of $X^2$; sampling an "
                  r"exponential from uniforms.")
        pg = card("Postgraduate lecture", th.tier_color("postgrad"),
                  r"Measurable maps and their laws; why $F$ determines the law; densities as Radon-Nikodym "
                  r"derivatives; the three-part decomposition and the Cantor law; the generalised inverse and "
                  r"Skorokhod's coupling.")
        me = card("New in this lecture", self.color,
                  r"Reading probabilities off $F$ at the endpoints; sampling and model checking with $F$; "
                  r"transformations in full; censored data; maxima and minima; where $F$ and $F^{-1}$ reappear.",
                  filled=True)
        tallest = max(c[1].height for c in (ug, pg, me)) + 0.6
        for c in (ug, pg, me):
            c[0].stretch_to_fit_height(tallest)
            c[1].align_to(c[0], UP).shift(DOWN * 0.3)
        row = VGroup(ug, pg, me).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        foot = kit.prose(r"\textit{If $F$ is unfamiliar, watch the undergraduate slides ``Three properties every F has'' "
                         r"and ``How a density reshapes'' first.}", size=th.SIZE_LABEL, color=th.INK_3, width=12.5)
        col = VGroup(row, foot).arrange(DOWN, buff=0.35)
        self.place(col)
        with self.narrate(
            "Here is where this lecture sits. "
            "The undergraduate lecture covers the random variable as a function, the three properties every "
            "distribution function has, how jumps give the mass and slopes give the density, rainfall as a mixed "
            "distribution, the fact that F of X is uniform, the density of X squared, and sampling an exponential "
            "from uniform draws. "
            "The postgraduate lecture covers the theory: measurable maps and their laws, why F determines the law, "
            "densities as Radon-Nikodym derivatives, the three-part decomposition with the Cantor distribution, "
            "and the generalised inverse behind Skorokhod's coupling. "
            "This lecture is new material, and it is about using these objects without slipping. "
            "It covers endpoints, sampling and model checks, transformations in full, censored data, and maxima "
            "and minima. "
            "If distribution functions are unfamiliar, watch two slides of the undergraduate lecture first: "
            "Three properties every F has, and How a density reshapes. "
            "Otherwise, the next two slides rebuild what you need."
        ) as t:
            t.wait_until("The undergraduate lecture covers")
            self.play(FadeIn(ug, shift=UP * 0.1), run_time=0.8)
            t.wait_until("The postgraduate lecture covers")
            self.play(FadeIn(pg, shift=UP * 0.1), run_time=0.8)
            t.wait_until("This lecture is new")
            self.play(FadeIn(me, shift=UP * 0.1), run_time=0.8)
            t.wait_until("If distribution functions")
            self.play(FadeIn(foot), run_time=0.7)

    def foundation_running_total(self):
        self.slide("running-total", "F is a running total of probability",
                   book_section="s-the-random-variable-as-a-function")
        bax = kit.axes([-1, 4, 1], [0, 0.5, 0.125], width=4.6, height=3.4, x_numbers=[0, 1, 2, 3], x_label="x")
        left_axis(bax)
        bax.add(y_ticks(bax, [0.125, 0.375], [r"\tfrac18", r"\tfrac38"]))
        fax = coin_axes(width=5.6, height=3.4)
        btitle = kit.math_label(r"p(x)", size=th.SIZE_LABEL, color=th.INK_3)
        ftitle = kit.math_label(r"F(x) = P(X \le x)", size=th.SIZE_LABEL, color=th.INK_3)
        left = VGroup(btitle, bax).arrange(DOWN, buff=0.25)
        right = VGroup(ftitle, fax).arrange(DOWN, buff=0.25)
        group = VGroup(left, right).arrange(RIGHT, buff=1.0)
        self.place(group)
        bars = VGroup(*[
            Rectangle(width=0.5, height=bax.c2p(0, p)[1] - bax.c2p(0, 0)[1], fill_color=self.color,
                      fill_opacity=0.35, stroke_color=self.color, stroke_width=1.5)
            .move_to(bax.c2p(x, p / 2)) for x, p in zip(COIN_X, COIN_P)
        ])
        st = stair(fax, COIN_X, COIN_F, -1, 4, self.color)
        with self.narrate(
            "Start from scratch with a fresh example. "
            "Toss a fair coin three times, and let X be the number of heads. "
            "The eight equally likely sequences give X the values 0, 1, 2, and 3, with probabilities one eighth, "
            "three eighths, three eighths, and one eighth. "
            "That is the mass function. "
            "The distribution function F of x is the probability that X is at most x: a running total. "
            "It is zero below 0, then climbs one step at each value X can take. "
            "Each step is as tall as the mass at that point. "
            "Between the values it stays flat, because no probability lives there. "
            "At each jump the closed dot sits on top: F at 1 is one half, which includes the mass at 1."
        ) as t:
            self.play(Create(bax), FadeIn(btitle), run_time=0.8)
            t.wait_until("The eight equally")
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.25), run_time=1.4)
            t.wait_until("The distribution function F")
            self.play(Create(fax), FadeIn(ftitle), run_time=0.8)
            t.wait_until("It is zero below")
            self.play(Create(st[0]), run_time=2.0)
            t.wait_until("Each step is as tall")
            self.play(FadeIn(st[1]), run_time=0.5)
            t.wait_until("At each jump")
            self.play(FadeIn(st[2]), run_time=0.6)

    def foundation_inverse(self):
        self.slide("inverse-foundation", "Inverting F turns uniforms into draws",
                   book_section="s-the-probability-integral-transform")
        ax = kit.axes([0, 1, 0.1], [0, 1, 0.1], width=5.0, height=4.0, x_numbers=[0, 0.5, 1], y_numbers=[0, 0.5, 1],
                      decimals=1, x_label="x", y_label="u")
        side = VGroup(
            kit.formula(r"F(x) = x^2, \quad 0 \le x \le 1", size=th.SIZE_MATH_SMALL),
            kit.formula(r"F^{-1}(u) = \sqrt{u}", size=th.SIZE_MATH_SMALL),
            kit.prose(r"$u = 0.36 \mapsto x = 0.6$; \ $u = 0.81 \mapsto x = 0.9$.", size=th.SIZE_SMALL, width=5.4),
            kit.prose(r"The median is $F^{-1}(0.5) = \sqrt{0.5} \approx 0.707$.", size=th.SIZE_SMALL, width=5.4),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.9)
        self.place(group)
        curve = ax.plot(lambda x: x * x, x_range=[0, 1, 0.01], color=self.color, stroke_width=th.STROKE_CURVE)

        def path(u, col):
            x = np.sqrt(u)
            return VGroup(
                Arrow(ax.c2p(0, u), ax.c2p(x, u), buff=0, color=col, stroke_width=3, max_tip_length_to_length_ratio=0.12),
                Arrow(ax.c2p(x, u), ax.c2p(x, 0), buff=0, color=col, stroke_width=3, max_tip_length_to_length_ratio=0.12),
            )

        p1, p2 = path(0.36, th.ORANGE), path(0.81, th.ORANGE)
        with self.narrate(
            "The second foundation runs the other way. "
            "Here is a continuous distribution function, F of x equals x squared on zero to one. "
            "It is the distribution of the larger of two uniform numbers, and you will meet it again. "
            "Its inverse is the square root. "
            "Pick a probability u on the vertical axis, go across to the curve, and drop down. "
            "The value 0.36 lands at 0.6. "
            "The value 0.81 lands at 0.9. "
            "Feed in uniform random values of u, and the values you land on are draws of X. "
            "The inverse also gives quantiles: the median is the square root of one half, about 0.71."
        ) as t:
            self.play(Create(ax), run_time=0.8)
            t.wait_until("Here is a continuous")
            self.play(Create(curve), Write(side[0]), run_time=1.2)
            t.wait_until("Its inverse")
            self.play(Write(side[1]), run_time=0.8)
            t.wait_until("The value 0.36")
            self.play(Create(p1), run_time=1.0)
            t.wait_until("The value 0.81")
            self.play(Create(p2), FadeIn(side[2]), run_time=1.0)
            t.wait_until("The inverse also")
            self.play(FadeIn(side[3]), run_time=0.7)

    def plan(self):
        self.slide("plan", "Six practical questions", book_section="s-what-you-already-know")
        rows = kit.bullets(
            [
                r"How do you read any interval probability off $F$, endpoints included?",
                r"How do you sample from any $F$, and check a fitted model with it?",
                r"How does a density change under decreasing, scaling, log, and square maps?",
                r"What goes wrong when a measurement stops early?",
                r"What is the law of a maximum or a minimum, and when does the formula fail?",
                r"Where do $F$ and $F^{-1}$ turn up later in the book?",
            ],
            size=th.SIZE_BODY,
            width=11.8,
            marker_color=self.color,
        )
        self.place(rows)
        with self.narrate(
            "Six practical questions organise the rest of the lecture. "
            "First, how do you read any interval probability off F, endpoints included? "
            "Second, how do you sample from any distribution function, and use it to check a fitted model? "
            "Third, how does a density change under the maps you meet most: decreasing ones, rescalings, "
            "exponentials, and squares? "
            "Fourth, what goes wrong when a measurement stops before the thing it measures has finished? "
            "Fifth, what is the distribution of a maximum or a minimum, and when does the formula fail? "
            "And sixth, where do F and its inverse turn up later in the book?"
        ) as t:
            for row, frag in zip(rows, ["First, how", "Second, how", "Third, how", "Fourth, what", "Fifth, what",
                                        "And sixth"]):
                t.wait_until(frag)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.6)

    # Reading F correctly -----------------------------------------------------

    def interval_rules(self):
        self.slide("interval-rules", "Four intervals, four formulas",
                   book_section="s-every-property-of-a-distribution-function-proved")
        ax = coin_axes(width=5.4, height=3.6)
        tab = kit.table(
            [
                [r"$P(1 < X \le 2)$", r"$F(2) - F(1)$", r"$\tfrac38$"],
                [r"$P(1 \le X \le 2)$", r"$F(2) - F(1^-)$", r"$\tfrac68$"],
                [r"$P(1 < X < 2)$", r"$F(2^-) - F(1)$", r"$0$"],
                [r"$P(X > 1)$", r"$1 - F(1)$", r"$\tfrac48$"],
            ],
            header=["event", "from $F$", "value"],
            align=["l", "l", "r"],
            size=th.SIZE_SMALL,
        )
        group = VGroup(ax, tab).arrange(RIGHT, buff=0.8)
        self.place(group)
        st = stair(ax, COIN_X, COIN_F, -1, 4, self.color)
        self.add(ax, st)
        j1 = Line(ax.c2p(1, COIN_F[0]), ax.c2p(1, COIN_F[1]), color=th.ORANGE, stroke_width=7)
        j2 = Line(ax.c2p(2, COIN_F[1]), ax.c2p(2, COIN_F[2]), color=th.ORANGE, stroke_width=7)
        with self.narrate(
            "Every interval probability comes from F, but the endpoints need care. "
            "Take the coins, with a equal to 1 and b equal to 2. "
            "The chance that X is above 1 and at most 2 is F of 2 minus F of 1: three eighths. "
            "Include the left endpoint, and you must subtract the value of F immediately before 1, its left limit. "
            "That adds the jump at 1, and the answer doubles to six eighths. "
            "Exclude both endpoints, and the answer is zero, because no value lies strictly between 1 and 2. "
            "And the chance that X is above 1 is one minus F of 1, four eighths. "
            "The four answers differ only because of the jumps at the endpoints."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.6)
            t.wait_until("The chance that X is above 1 and")
            self.play(FadeIn(VGroup(*tab.cells[1])), Create(j2), run_time=0.8)
            t.wait_until("Include the left")
            self.play(FadeIn(VGroup(*tab.cells[2][:2])), run_time=0.6)
            t.wait_until("That adds")
            self.play(Create(j1), FadeIn(tab.cells[2][2]), run_time=0.8)
            t.wait_until("Exclude both")
            self.play(FadeIn(VGroup(*tab.cells[3])), run_time=0.6)
            t.wait_until("And the chance")
            self.play(FadeIn(VGroup(*tab.cells[4])), run_time=0.6)
            t.wait_until("The four answers")
            self.play(FadeIn(kit.mark(VGroup(*tab.cells[1][2], *tab.cells[2][2]))), run_time=0.6)

    def left_limits(self):
        self.slide("left-limits", "Approaching from the left loses the point",
                   book_section="s-every-property-of-a-distribution-function-proved")
        ax = coin_axes(width=6.2, height=3.8)
        side = VGroup(
            kit.formula(r"\{X \le 2 - \tfrac1n\} \uparrow \{X < 2\}", size=th.SIZE_MATH_SMALL),
            kit.formula(r"F(2^-) = P(X < 2) = \tfrac12", size=th.SIZE_MATH_SMALL),
            kit.formula(r"P(X = 2) = F(2) - F(2^-) = \tfrac38", size=th.SIZE_MATH_SMALL),
        ).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.7)
        self.place(group)
        st = stair(ax, COIN_X, COIN_F, -1, 4, self.color)
        self.add(ax, st)
        x = ValueTracker(1.3)

        def probe():
            v = x.get_value()
            F = float(COIN_F[np.searchsorted(COIN_X, v, side="right") - 1]) if v >= 0 else 0.0
            return VGroup(
                DashedLine(ax.c2p(v, 0), ax.c2p(v, F), color=th.ORANGE, stroke_width=2.5),
                Dot(ax.c2p(v, F), radius=0.08, color=th.ORANGE),
            )

        pr = always_redraw(probe)
        with self.narrate(
            "Why does the left limit leave the point out? "
            "Walk towards 2 from the left. "
            "At every point before 2, F is one half, and it stays one half however close you get. "
            "The events X at most 2 minus 1 over n grow, and their union is the event X is less than 2. "
            "The point 2 itself never joins. "
            "So the left limit F of 2 minus is the chance that X is strictly less than 2, one half. "
            "Arrive at 2 itself, and F jumps to seven eighths. "
            "The gap between the two is the mass at 2, three eighths. "
            "This asymmetry comes from defining F with at most: from the right you keep the point, from the left "
            "you lose it."
        ) as t:
            self.play(FadeIn(pr), run_time=0.5)
            t.wait_until("Walk towards 2")
            self.play(x.animate.set_value(1.97), run_time=t.until("The events X") - 0.2)
            self.play(Write(side[0]), run_time=1.0)
            t.wait_until("So the left limit")
            self.play(Write(side[1]), run_time=1.0)
            t.wait_until("Arrive at 2")
            self.play(x.animate.set_value(2.0), run_time=0.6)
            t.wait_until("The gap between")
            self.play(Write(side[2]), run_time=1.0)

    def at_least_trap(self):
        self.slide("at-least-trap", "At least is not more than",
                   book_section="s-every-property-of-a-distribution-function-proved")
        ax = kit.axes([-0.6, 7.6, 1], [0, 0.32, 0.1], width=6.4, height=3.6, x_numbers=list(range(8)),
                      x_label=r"\text{calls}", show_y_axis=False)
        side = VGroup(
            kit.prose(r"Calls in a minute: Poisson with mean $2$.", size=th.SIZE_SMALL, width=5.2),
            kit.formula(r"P(X \ge 3) = 1 - F(2) = %.3f" % P_GE3, size=th.SIZE_MATH_SMALL),
            kit.formula(r"1 - F(3) = %.3f = P(X > 3)" % P_SLIP, size=th.SIZE_MATH_SMALL),
            kit.prose(r"For a discrete $X$, $P(X \ge x) = 1 - F(x^-)$.", size=th.SIZE_SMALL, width=5.2,
                      color=th.INK_3),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        side[2].set_color(th.BAD)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        pm = POIS.pmf(np.arange(8))
        bars = VGroup(*[
            Rectangle(width=0.55, height=max(ax.c2p(0, p)[1] - ax.c2p(0, 0)[1], 1e-3), fill_color=th.INK_4,
                      fill_opacity=0.3, stroke_color=th.INK_4, stroke_width=1.5).move_to(ax.c2p(k, p / 2))
            for k, p in enumerate(pm)
        ])
        right = VGroup(*bars[3:]).copy().set_fill(self.color, 0.5).set_stroke(self.color)
        wrong = VGroup(*bars[4:]).copy().set_fill(th.BAD, 0.5).set_stroke(th.BAD)
        with self.narrate(
            "The most common slip with a discrete distribution function is at least against more than. "
            "Say a help desk receives a Poisson number of calls each minute, with mean 2. "
            "What is the chance of at least three calls? "
            "At least three means three or more, so you subtract the chance of two or fewer: one minus F of 2, "
            "about 0.32. "
            "The slip is to write one minus F of 3. "
            "That is the chance of more than three, about 0.14, less than half the right answer. "
            "The rule is that at least x needs one minus the left limit of F at x. "
            "For a continuous variable the two agree, which is why the habit forms."
        ) as t:
            self.play(Create(ax), LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.1),
                      FadeIn(side[0]), run_time=1.4)
            t.wait_until("At least three means")
            self.play(FadeIn(right), Write(side[1]), run_time=1.0)
            t.wait_until("The slip is")
            self.play(FadeOut(right), FadeIn(wrong), run_time=0.8)
            t.wait_until("That is the chance")
            self.play(Write(side[2]), run_time=0.9)
            t.wait_until("The rule is")
            self.play(FadeOut(wrong), FadeIn(right), FadeIn(side[3]), run_time=0.8)

    def continuous_agree(self):
        self.slide("continuous-agree", "For continuous F, endpoints stop mattering",
                   book_section="s-every-property-of-a-distribution-function-proved")
        ax = kit.axes([0, 10, 1], [0, 1, 0.25], width=6.4, height=3.6, x_numbers=[0, 2, 5, 10], y_numbers=[0, 1],
                      x_label=r"\text{minutes}")
        tab = kit.table(
            [[r"$P(2 < X \le 5)$"], [r"$P(2 \le X \le 5)$"], [r"$P(2 < X < 5)$"], [r"$P(2 \le X < 5)$"]],
            header=[r"each equals $F(5) - F(2) = 0.3$"],
            size=th.SIZE_SMALL,
        )
        group = VGroup(ax, tab).arrange(RIGHT, buff=0.8)
        self.place(group)
        curve = ax.plot(lambda v: v / 10, x_range=[0, 10, 0.1], color=self.color, stroke_width=th.STROKE_CURVE)
        rise = Line(ax.c2p(5, 0.2), ax.c2p(5, 0.5), color=th.ORANGE, stroke_width=7)
        guides = VGroup(DashedLine(ax.c2p(2, 0), ax.c2p(2, 0.2), color=th.INK_4, stroke_width=2),
                        DashedLine(ax.c2p(2, 0.2), ax.c2p(5, 0.2), color=th.INK_4, stroke_width=2))
        with self.narrate(
            "Contrast a continuous case. "
            "A bus arrives at a uniformly random time in the next ten minutes, so F of x is x over 10. "
            "The chance it arrives between minute 2 and minute 5 is F of 5 minus F of 2, which is 0.3. "
            "Include or exclude either endpoint, and nothing changes, because F has no jumps and every left limit "
            "equals the value. "
            "In general, the four interval formulas differ only by the masses at the two endpoints. "
            "So check for atoms first, and only then decide whether endpoints matter."
        ) as t:
            self.play(Create(ax), Create(curve), run_time=1.2)
            t.wait_until("The chance it arrives")
            self.play(Create(guides), Create(rise), FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])),
                      FadeIn(VGroup(*tab.cells[1])), run_time=1.0)
            t.wait_until("Include or exclude")
            self.play(LaggedStart(*[FadeIn(VGroup(*r)) for r in tab.cells[2:]], lag_ratio=0.3), run_time=1.0)

    def countable_jumps(self):
        self.slide("countable-jumps", "There are at most countably many jumps",
                   book_section="s-every-property-of-a-distribution-function-proved")
        ks = np.arange(1, 9)
        Fk = 1 - 0.5**ks
        ax = kit.axes([0, 9, 1], [0, 1.05, 0.25], width=6.2, height=3.8, x_numbers=list(range(1, 9)),
                      y_numbers=[0, 1], x_label=r"\text{tosses}")
        side = VGroup(
            kit.prose(r"Tosses until the first head: $p(k) = 2^{-k}$.", size=th.SIZE_SMALL, width=5.2),
            kit.prose(r"Jumps above $1/n$ hold more than $1/n$ each, so there are fewer than $n$ of them.",
                      size=th.SIZE_SMALL, width=5.2),
            kit.prose(r"Above $1/10$: three jumps. Above $1/100$: six.", size=th.SIZE_SMALL, width=5.2),
            kit.prose(r"Every jump exceeds some $1/n$: a countable union of finite sets.", size=th.SIZE_SMALL,
                      width=5.2, color=th.INK_3),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        st = stair(ax, ks, Fk, 0, 9, self.color, radius=0.05)
        big = VGroup(*[Line(ax.c2p(k, 1 - 0.5 ** (k - 1)), ax.c2p(k, Fk[k - 1]), color=th.ORANGE, stroke_width=7)
                       for k in (1, 2, 3)])
        with self.narrate(
            "A distribution function can have infinitely many jumps, but not too many. "
            "Count the tosses of a fair coin until the first head. "
            "The jumps are one half, one quarter, one eighth, and so on, forever. "
            "Here is the counting argument. "
            "Each jump bigger than 1 over n holds more than 1 over n of the probability, and the total is 1, so "
            "there are fewer than n such jumps. "
            "Here, three jumps exceed one tenth, and six exceed one hundredth. "
            "Every jump exceeds some 1 over n, so the set of jumps is a countable union of finite sets: countable. "
            "This is why, in the chapter on large samples, the points where F is continuous are everything except "
            "a countable set."
        ) as t:
            self.play(Create(ax), FadeIn(side[0]), run_time=0.8)
            t.wait_until("The jumps are")
            self.play(Create(st[0]), FadeIn(st[1]), FadeIn(st[2]), run_time=1.6)
            t.wait_until("Each jump bigger")
            self.play(FadeIn(side[1]), run_time=0.7)
            t.wait_until("Here, three")
            self.play(Create(big), FadeIn(side[2]), run_time=0.9)
            t.wait_until("Every jump exceeds")
            self.play(FadeIn(side[3]), run_time=0.7)

    # Sampling and checking ---------------------------------------------------

    def discrete_inversion(self):
        self.slide("discrete-inversion", "Inverting a staircase",
                   book_section="s-building-a-random-variable-from-any-distribution-function")
        ax = coin_axes(width=6.0, height=4.0)
        side = VGroup(
            kit.formula(r"F^{-1}(u) = \inf\{x : F(x) \ge u\}", size=th.SIZE_MATH_SMALL),
            kit.table([["$0.05$", "$0$"], ["$0.30$", "$1$"], ["$0.50$", "$1$"], ["$0.93$", "$3$"]],
                      header=["$u$", r"$F^{-1}(u)$"], align="r", size=th.SIZE_SMALL),
        ).arrange(DOWN, buff=0.5)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.9)
        self.place(group)
        st = stair(ax, COIN_X, COIN_F, -1, 4, self.color)
        self.add(ax, st)
        tab = side[1]
        segs = VGroup()
        lo = 0.0
        for F, col in zip(COIN_F, [th.ORANGE, th.TEAL, th.PURPLE, th.BAD]):
            segs.add(Line(ax.c2p(-1, lo), ax.c2p(-1, F), color=col, stroke_width=9))
            lo = F

        def path(u):
            x = int(COIN_X[np.searchsorted(COIN_F, u)])
            return VGroup(
                Arrow(ax.c2p(-1, u), ax.c2p(x, u), buff=0, color=th.ORANGE, stroke_width=3,
                      max_tip_length_to_length_ratio=0.08),
                Arrow(ax.c2p(x, u), ax.c2p(x, 0), buff=0, color=th.ORANGE, stroke_width=3,
                      max_tip_length_to_length_ratio=0.15),
            )

        paths = [path(u) for u in (0.30, 0.93)]
        with self.narrate(
            "Inversion works for a staircase too, once you define the inverse with care. "
            "Let F inverse of u be the smallest x at which F reaches u. "
            "On the coins, a draw of 0.05 is below the first step, so it gives 0 heads. "
            "A draw of 0.30 goes across until it meets the step at 1. "
            "A draw of 0.93 goes all the way to 3. "
            "A draw of exactly one half gives 1, because F reaches one half at 1, and the inverse takes the smallest "
            "such x. "
            "The vertical axis splits into four pieces, with lengths one eighth, three eighths, three eighths, and "
            "one eighth. "
            "A uniform draw lands in each piece with exactly the probability of that value."
        ) as t:
            self.play(Write(side[0]), run_time=1.0)
            t.wait_until("On the coins")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(VGroup(*tab.cells[1])), run_time=0.7)
            t.wait_until("A draw of 0.30")
            self.play(Create(paths[0]), FadeIn(VGroup(*tab.cells[2])), run_time=1.0)
            t.wait_until("A draw of 0.93")
            self.play(Create(paths[1]), FadeIn(VGroup(*tab.cells[4])), run_time=1.0)
            t.wait_until("A draw of exactly")
            self.play(FadeIn(VGroup(*tab.cells[3])), run_time=0.6)
            t.wait_until("The vertical axis")
            self.play(Create(segs), run_time=1.2)

    def inverse_lemma(self):
        self.slide("inverse-lemma", "Why inversion works for every F",
                   book_section="s-building-a-random-variable-from-any-distribution-function")
        d = kit.Derivation([
            r"F^{-1}(u) \le x \;&\Longleftrightarrow\; u \le F(x)",
            r"P\big(F^{-1}(U) \le x\big) &= P\big(U \le F(x)\big)",
            r"&= F(x)",
        ])
        notes = kit.bullets([
            r"$\Leftarrow$: $x$ is in the set, so the infimum is at most $x$.",
            r"$\Rightarrow$: right-continuity gives $F(F^{-1}(u)) \ge u$, then $F$ is non-decreasing.",
            r"No density, no strict increase, no continuity needed.",
        ], size=th.SIZE_SMALL, width=11.0, marker_color=self.color)
        col = VGroup(d, notes).arrange(DOWN, buff=0.55, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Here is why this recipe works for every distribution function, with no conditions at all. "
            "The key fact is a switch: F inverse of u is at most x exactly when u is at most F of x. "
            "One direction is immediate: if u is at most F of x, then x is in the set, so the smallest point of "
            "the set is at most x. "
            "The other direction uses right-continuity, the closed dot on each step, to show that F at F inverse "
            "of u is at least u, and then F never decreases. "
            "With the switch, the chance that F inverse of U is at most x equals the chance that U is at most F of "
            "x. "
            "For a uniform U, that is F of x. "
            "The postgraduate lecture draws this inverse on its slide about the generalised inverse, if you want "
            "the picture with a flat stretch."
        ) as t:
            t.wait_until("The key fact")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("One direction")
            self.play(FadeIn(notes[0], shift=RIGHT * 0.15), run_time=0.7)
            t.wait_until("The other direction")
            self.play(FadeIn(notes[1], shift=RIGHT * 0.15), run_time=0.7)
            t.wait_until("With the switch")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("For a uniform U")
            self.play(d.show(2), FadeIn(notes[2], shift=RIGHT * 0.15), run_time=1.0)

    def inversion_check(self):
        self.slide("inversion-check", "One hundred thousand draws, three lines",
                   book_section="s-computing-with-distribution-functions")
        code = VGroup(
            kit.label("cdf = np.cumsum([1, 3, 3, 1]) / 8", size=th.SIZE_LABEL, font=th.MONO, color=th.INK),
            kit.label("u = rng.uniform(size=100_000)", size=th.SIZE_LABEL, font=th.MONO, color=th.INK),
            kit.label("x = np.searchsorted(cdf, u)", size=th.SIZE_LABEL, font=th.MONO, color=th.INK),
        ).arrange(DOWN, buff=0.2, aligned_edge=LEFT)
        box = SurroundingRectangle(code, buff=0.25, color=th.RULE_STRONG, fill_color=th.SUNK, fill_opacity=1,
                                   stroke_width=1.5, corner_radius=0.08)
        codeblock = VGroup(box, code)
        tab = kit.table(
            [[f"${k}$", f"${p:.4f}$", f"${q:.4f}$"] for k, p, q in zip(COIN_X, COIN_P, INV_FREQ)],
            header=["$x$", "$p(x)$", "frequency"], align="r", size=th.SIZE_SMALL,
        )
        note = kit.prose(r"\texttt{searchsorted} returns the first index with $\texttt{cdf} \ge u$: the "
                         r"generalised inverse.", size=th.SIZE_SMALL, width=5.4, color=th.INK_3)
        left = VGroup(codeblock, note).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        group = VGroup(left, tab).arrange(RIGHT, buff=0.8)
        self.place(group)
        with self.narrate(
            "In code, discrete inversion takes three lines. "
            "Build the cumulative sums of the mass function. "
            "Draw a hundred thousand uniform numbers. "
            "Then search sorted finds, for each u, the first position where the cumulative sum reaches u. "
            "That is exactly the smallest x with F of x at least u. "
            "The frequencies come out at 0.1244, 0.3749, 0.3768, and 0.1239, against one eighth, three eighths, "
            "three eighths, and one eighth. "
            "The same three lines sample any discrete distribution, from a loaded die to the sum of two dice."
        ) as t:
            self.play(FadeIn(box), FadeIn(code[0]), run_time=0.7)
            t.wait_until("Draw a hundred")
            self.play(FadeIn(code[1]), run_time=0.5)
            t.wait_until("Then search sorted")
            self.play(FadeIn(code[2]), run_time=0.5)
            t.wait_until("That is exactly")
            self.play(FadeIn(note), run_time=0.7)
            t.wait_until("The frequencies")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.5)
            self.play(LaggedStart(*[FadeIn(VGroup(*r)) for r in tab.cells[1:]], lag_ratio=0.3), run_time=1.4)

    def _pit_hist(self, values, color, width=5.0, height=3.2, ymax=3.0, bins=20):
        ax = kit.axes([0, 1, 0.25], [0, ymax, 1], width=width, height=height, x_numbers=[0, 0.5, 1], decimals=1,
                      show_y_axis=False)
        edges = np.linspace(0, 1, bins + 1)
        h, _ = np.histogram(values, bins=edges, density=True)
        return ax, edges, h

    def pit_jumps(self):
        self.slide("pit-jumps", "A jump in F breaks the uniform",
                   book_section="s-computing-with-distribution-functions")
        axl, edges, hl = self._pit_hist(PIT_C, self.color)
        axr, _, hr = self._pit_hist(PIT_D, th.ORANGE)
        tl = kit.math_label(r"F(X),\ X \sim \text{Gamma}(2)", size=th.SIZE_LABEL, color=self.color)
        tr = kit.math_label(r"F(X),\ X \sim \text{Poisson}(3)", size=th.SIZE_LABEL, color=th.ORANGE)
        cl = kit.prose(r"KS $p = %.2f$" % KS_C, size=th.SIZE_SMALL, width=None, color=th.INK_3)
        cr = kit.prose(r"KS $p \approx 10^{%d}$; only the values $F(0), F(1), \dots$" % int(np.floor(np.log10(KS_D))),
                       size=th.SIZE_SMALL, width=None, color=th.INK_3)
        left = VGroup(tl, axl, cl).arrange(DOWN, buff=0.25)
        right = VGroup(tr, axr, cr).arrange(DOWN, buff=0.25)
        group = VGroup(left, right).arrange(RIGHT, buff=0.8, aligned_edge=UP)
        self.place(group)
        bl = kit.bars(axl, edges, np.minimum(hl, 3.0), color=self.color)
        br = kit.bars(axr, edges, np.minimum(hr, 3.0), color=th.ORANGE)
        one_l = DashedLine(axl.c2p(0, 1), axl.c2p(1, 1), color=th.INK_4, stroke_width=2)
        one_r = DashedLine(axr.c2p(0, 1), axr.c2p(1, 1), color=th.INK_4, stroke_width=2)
        with self.narrate(
            "The undergraduate lecture showed that F of X is uniform when F is continuous. "
            "Here is what happens when it is not. "
            "On the left, five thousand gamma draws, each fed through its own F. "
            "The histogram is flat, and a Kolmogorov-Smirnov test of uniformity gives a p-value of 0.79. "
            "On the right, five thousand Poisson draws with mean 3, fed through their own F. "
            "Every value lands on one of a few points: 0.05, 0.20, 0.42, 0.65, and so on. "
            "Those are F of 0, F of 1, F of 2, and F of 3. "
            "The test rejects uniformity with a p-value below ten to the minus two hundred. "
            "A jump in F means F of X skips every value inside the jump."
        ) as t:
            t.wait_until("On the left")
            self.play(Create(axl), FadeIn(tl), run_time=0.6)
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bl], lag_ratio=0.03), Create(one_l), run_time=1.2)
            t.wait_until("The histogram is flat")
            self.play(FadeIn(cl), run_time=0.5)
            t.wait_until("On the right")
            self.play(Create(axr), FadeIn(tr), run_time=0.6)
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in br], lag_ratio=0.03), Create(one_r), run_time=1.2)
            t.wait_until("The test rejects")
            self.play(FadeIn(cr), run_time=0.6)

    def _decile_axes(self, counts, color):
        ax = kit.axes([0, 1, 0.1], [0, 35, 10], width=5.2, height=3.0, x_numbers=[0, 0.5, 1], decimals=1,
                      show_y_axis=False)
        edges = np.linspace(0, 1, 11)
        return ax, edges

    def pit_check(self):
        self.slide("pit-check", "F(X) as a check on a fitted model",
                   book_section="s-computing-with-distribution-functions")
        ax, edges = self._decile_axes(MC_EXP, th.BAD)
        ttl = kit.math_label(r"\hat F(x_i) = 1 - e^{-x_i/\bar x}", size=th.SIZE_LABEL, color=th.BAD)
        side = VGroup(
            kit.prose(r"$200$ repair times, mean $\bar x = %.2f$ hours." % MC_MEAN, size=th.SIZE_SMALL, width=5.2),
            kit.prose(r"Fit an exponential with that mean.", size=th.SIZE_SMALL, width=5.2),
            kit.prose(r"If the model were right, each tenth would hold about $20$.", size=th.SIZE_SMALL, width=5.2),
            kit.prose(r"Ends: $%d$ and $%d$. Middle: up to $%d$." % (MC_EXP[0], MC_EXP[-1], MC_EXP.max()),
                      size=th.SIZE_SMALL, width=5.2, color=th.BAD),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        left = VGroup(ttl, ax).arrange(DOWN, buff=0.25)
        group = VGroup(left, side).arrange(RIGHT, buff=0.7)
        self.place(group)
        bars = kit.bars(ax, edges, MC_EXP, color=th.BAD)
        ref = DashedLine(ax.c2p(0, 20), ax.c2p(1, 20), color=th.INK_4, stroke_width=2)
        with self.narrate(
            "This failure has a useful flip side. "
            "If a continuous model is right, the values of its F at your data should look uniform. "
            "Here are two hundred repair times, with a mean of 1.97 hours. "
            "Suppose you fit an exponential distribution with that mean, and compute its F at each repair time. "
            "If the model were right, each tenth of the unit interval would hold about twenty values. "
            "It does not. "
            "The two end tenths hold only 3 and 10, and the middle tenths hold up to 32. "
            "The model puts too much probability in its tails: real repair times are rarely as short or as long "
            "as the exponential expects."
        ) as t:
            self.play(FadeIn(side[0]), run_time=0.6)
            t.wait_until("Suppose you fit")
            self.play(Create(ax), FadeIn(ttl), FadeIn(side[1]), run_time=0.8)
            t.wait_until("If the model were right")
            self.play(Create(ref), FadeIn(side[2]), run_time=0.7)
            t.wait_until("It does not")
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.08), run_time=1.2)
            t.wait_until("The two end")
            self.play(FadeIn(side[3]), run_time=0.6)

    def pit_shapes(self):
        self.slide("pit-shapes", "Reading the shape of F(X)",
                   book_section="s-computing-with-distribution-functions")
        ax, edges = self._decile_axes(MC_GAM, self.color)
        ttl = kit.math_label(r"\text{gamma fit: shape } %.2f,\ \text{scale } %.3f" % (MC_A, MC_S),
                             size=th.SIZE_LABEL, color=self.color)
        rows = kit.bullets([
            r"\textbf{Hump}: the model is too spread out.",
            r"\textbf{U shape}: the model is too narrow; data reach its tails too often.",
            r"\textbf{Slope}: the model is centred in the wrong place.",
            r"\textbf{Flat}: no evidence against the model.",
        ], size=th.SIZE_SMALL, width=6.0, marker_color=self.color)
        left = VGroup(ttl, ax).arrange(DOWN, buff=0.25)
        group = VGroup(left, rows).arrange(RIGHT, buff=0.7)
        self.place(group)
        bars = kit.bars(ax, edges, MC_GAM, color=self.color)
        ref = DashedLine(ax.c2p(0, 20), ax.c2p(1, 20), color=th.INK_4, stroke_width=2)
        self.add(ref)
        with self.narrate(
            "The shape of this histogram tells you how the model is wrong. "
            "A hump means the model is too spread out, as you saw. "
            "A U shape means the model is too narrow, so the data reach its tails too often. "
            "A slope means the model is centred in the wrong place. "
            "Refit the repair times with a gamma distribution, which has a shape parameter as well as a scale. "
            "The estimated shape is about 2.1, and the histogram flattens out, with no clear pattern. "
            "Flat is what a good model looks like. "
            "Forecasters use this picture, often called a PIT histogram, to check probability forecasts."
        ) as t:
            self.play(Create(ax), run_time=0.6)
            t.wait_until("A hump")
            self.play(FadeIn(rows[0], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("A U shape")
            self.play(FadeIn(rows[1], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("A slope")
            self.play(FadeIn(rows[2], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("Refit the repair")
            self.play(FadeIn(ttl), LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.08), run_time=1.4)
            t.wait_until("Flat is what")
            self.play(FadeIn(rows[3], shift=RIGHT * 0.15), run_time=0.6)

    def scipy_map(self):
        self.slide("scipy-map", "The chapter's objects in scipy.stats",
                   book_section="s-computing-with-distribution-functions")
        tab = kit.table(
            [
                [r"$p(x)$, $f(x)$", r"\texttt{pmf}, \texttt{pdf}", "mass or density"],
                [r"$F(x)$", r"\texttt{cdf}", "running total"],
                [r"$1 - F(x)$", r"\texttt{sf}", "survival function, accurate in the tail"],
                [r"$F^{-1}(u)$", r"\texttt{ppf}", "generalised inverse: quantiles"],
                [r"draws of $X$", r"\texttt{rvs}", r"often \texttt{ppf} applied to uniforms"],
            ],
            header=["object", "method", "meaning"],
            align=["l", "l", "l"],
            size=th.SIZE_SMALL,
        )
        foot = kit.prose(r"\texttt{stats.poisson(2).sf(2)} $= %.3f = P(X \ge 3)$: the slip from earlier, avoided."
                         % P_GE3, size=th.SIZE_SMALL, width=None, color=th.INK_3)
        col = VGroup(tab, foot).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "Software names these objects differently, so here is the translation for scipy stats. "
            "The methods pmf and pdf are the mass function and the density. "
            "The method cdf is F. "
            "The method sf, the survival function, is one minus F. "
            "The method ppf, the percent point function, is the generalised inverse, so it returns quantiles. "
            "And rvs draws samples, often by applying ppf to uniform draws, the inversion you have seen. "
            "One warning carries over from earlier: for a discrete variable, sf of 2 is the chance of more than 2, "
            "so the chance of at least three calls is sf of 2."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.6)
            for r, frag in zip(tab.cells[1:], ["The methods pmf", "The method cdf", "The method sf",
                                                "The method ppf", "And rvs"]):
                t.wait_until(frag)
                self.play(FadeIn(VGroup(*r)), run_time=0.6)
            t.wait_until("One warning")
            self.play(FadeIn(foot), run_time=0.7)

    def sf_precision(self):
        self.slide("sf-precision", "Far tails need sf, not one minus cdf",
                   book_section="s-computing-with-distribution-functions")
        tab = kit.table(
            [
                ["$8$", rf"${sci(1 - stats.norm.cdf(8), 2)}$", rf"${sci(stats.norm.sf(8), 2)}$"],
                ["$10$", "$0$", rf"${sci(stats.norm.sf(10), 2)}$"],
            ],
            header=["z", "1 - norm.cdf(z)", "norm.sf(z)"],
            align="r",
            size=th.SIZE_SMALL,
        )
        notes = kit.bullets([
            r"$\Phi(10)$ rounds to exactly $1$ in double precision, so the subtraction leaves nothing.",
            r"At $z = 8$ the subtraction is $7\%$ too large.",
            r"Tiny tail probabilities feed $p$-values and multiple testing; compute them directly.",
        ], size=th.SIZE_SMALL, width=11.0, marker_color=self.color)
        col = VGroup(tab, notes).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "Why have a separate survival function at all? "
            "Because computers store about sixteen significant digits. "
            "The normal F at 10 is so close to 1 that it rounds to exactly 1, so one minus it gives zero. "
            "The survival function computes the tail directly, and returns about seven point six times ten to the "
            "minus 24. "
            "Even at 8 the subtraction is off by seven per cent. "
            "Tail probabilities this small turn up in p-values and in multiple testing, so compute them with the "
            "survival function."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.6)
            t.wait_until("The normal F at 10")
            self.play(FadeIn(VGroup(*tab.cells[2][:2])), FadeIn(notes[0], shift=RIGHT * 0.15), run_time=0.8)
            t.wait_until("The survival function computes")
            self.play(FadeIn(tab.cells[2][2]), run_time=0.6)
            t.wait_until("Even at 8")
            self.play(FadeIn(VGroup(*tab.cells[1])), FadeIn(notes[1], shift=RIGHT * 0.15), run_time=0.8)
            t.wait_until("Tail probabilities")
            self.play(FadeIn(notes[2], shift=RIGHT * 0.15), run_time=0.7)

    # Transformations ---------------------------------------------------------

    def decreasing_map(self):
        self.slide("decreasing-map", "A decreasing map flips the inequality",
                   book_section="s-transformations-in-full-including-many-to-one-maps")
        d = kit.Derivation([
            r"F_Y(y) &= P(1/X \le y) = P(X \ge 1/y)",
            r"&= 1 - F_X(1/y) = 2 - 1/y",
            r"f_Y(y) &= 1/y^2, \quad \tfrac12 \le y \le 1",
        ])
        gen = kit.formula(r"f_Y(y) = f_X(h(y))\,|h'(y)|", size=th.SIZE_MATH_SMALL)
        ax = kit.axes([0.4, 1.05, 0.1], [0, 4.4, 1], width=4.6, height=3.4, x_numbers=[0.5, 1], y_numbers=[1, 4],
                      decimals=1, x_label="y")
        ax.remove(ax.number_labels)
        ax.add(VGroup(*[kit.math_label(s, size=th.SIZE_LABEL - 2).next_to(ax.c2p(v, 0), DOWN, buff=0.16)
                        for v, s in [(0.5, "0.5"), (1, "1")]]),
               y_ticks(ax, [1, 4], ["1", "4"]))
        left = VGroup(d, gen).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        group = VGroup(left, ax).arrange(RIGHT, buff=0.8)
        self.place(group)
        dens = kit.density(ax, lambda y: 1 / y**2, x_range=[0.5, 1.0], color=self.color)
        with self.narrate(
            "The undergraduate lecture treated an increasing map. "
            "Here is a decreasing one. "
            "Let X be uniform between 1 and 2, and let Y be one over X. "
            "Y is at most y exactly when X is at least one over y: the inequality flips. "
            "So F of Y is one minus F of X at one over y, which works out to 2 minus one over y. "
            "Differentiate, and the density of Y is one over y squared, between one half and 1. "
            "It integrates to 1, as it must. "
            "The flip produces a minus sign, and the minus sign meets a negative slope of the inverse map. "
            "Together they give the general rule, with an absolute value on the stretch."
        ) as t:
            t.wait_until("Let X be uniform")
            self.play(Create(ax), run_time=0.6)
            t.wait_until("Y is at most y")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("So F of Y")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("Differentiate")
            self.play(d.show(2), Create(dens.curve), FadeIn(dens.area), run_time=1.2)
            t.wait_until("Together they")
            self.play(Write(gen), run_time=1.0)

    def location_scale(self):
        self.slide("location-scale", "One formula makes every normal",
                   book_section="s-transformations-in-full-including-many-to-one-maps")
        f = kit.formula(r"Y = a + bX: \quad f_Y(y) = \frac{1}{|b|}\, f_X\!\Big(\frac{y - a}{b}\Big)",
                        size=th.SIZE_MATH_SMALL)
        axc = kit.axes([8, 32, 4], [0, 0.15, 0.05], width=5.4, height=2.6, x_numbers=[8, 20, 32],
                       x_label=r"^\circ\text{C}", show_y_axis=False)
        axf = kit.axes([46.4, 89.6, 7.2], [0, 0.15, 0.05], width=5.4, height=2.6, x_numbers=[50, 68, 86],
                       x_label=r"^\circ\text{F}", show_y_axis=False)
        lc = kit.math_label(r"N(20, 3^2):\ \text{peak } 0.133", size=th.SIZE_LABEL, color=self.color)
        lf = kit.math_label(r"N(68, 5.4^2):\ \text{peak } 0.074", size=th.SIZE_LABEL, color=th.ORANGE)
        pair = VGroup(VGroup(lc, axc).arrange(DOWN, buff=0.2), VGroup(lf, axf).arrange(DOWN, buff=0.2)).arrange(
            RIGHT, buff=0.8)
        col = VGroup(f, pair).arrange(DOWN, buff=0.6)
        self.place(col)
        dc = kit.density(axc, lambda v: stats.norm.pdf(v, 20, 3), color=self.color)
        df = kit.density(axf, lambda v: stats.norm.pdf(v, 68, 5.4), color=th.ORANGE)
        with self.narrate(
            "The most used transformation is a shift and a rescale, Y equals a plus b X. "
            "Its inverse is y minus a, over b, with slope one over b. "
            "So the density of Y is the density of X, evaluated at the standardised point, divided by the "
            "absolute value of b. "
            "Take afternoon temperatures in Celsius, normal with mean 20 and standard deviation 3. "
            "In Fahrenheit, Y is 32 plus 1.8 times X. "
            "The curve keeps its shape, centred at 68, and every width grows by a factor of 1.8. "
            "To keep the area at 1, every height shrinks by the same factor: the peak falls from 0.133 to 0.074. "
            "This one formula builds every normal density from the standard one."
        ) as t:
            t.wait_until("So the density of Y")
            self.play(Write(f), run_time=1.2)
            t.wait_until("Take afternoon")
            self.play(Create(axc), Create(dc.curve), FadeIn(dc.area), FadeIn(lc), run_time=1.2)
            t.wait_until("In Fahrenheit")
            self.play(Create(axf), run_time=0.6)
            t.wait_until("The curve keeps")
            self.play(TransformFromCopy(dc.curve, df.curve), FadeIn(df.area), run_time=1.4)
            t.wait_until("To keep the area")
            self.play(FadeIn(lf), run_time=0.6)

    def lognormal(self):
        self.slide("lognormal", "Exponentiating a symmetric variable skews it",
                   book_section="s-transformations-in-full-including-many-to-one-maps")
        s = LN_SIG
        ax = kit.axes([0, 3.2, 0.5], [0, 1.0, 0.25], width=6.6, height=3.8, x_numbers=[0, 1, 2, 3], x_label="y",
                      show_y_axis=False)
        side = VGroup(
            kit.formula(r"Y = e^X,\ X \sim N(0, 0.5^2)", size=th.SIZE_MATH_SMALL),
            kit.formula(r"f_Y(y) = \frac{1}{\sigma y}\,\phi\Big(\frac{\ln y}{\sigma}\Big)", size=th.SIZE_MATH_SMALL),
            kit.prose(r"Mode $%.2f$, median $1$, mean $%.2f$." % (np.exp(-s * s), np.exp(s * s / 2)),
                      size=th.SIZE_SMALL, width=4.6),
        ).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        f = lambda y: stats.lognorm.pdf(y, s)
        dens = kit.density(ax, f, x_range=[0.01, 3.2], color=self.color)
        marks = VGroup(*[kit.vline(ax, v, f(v), color=c) for v, c in
                         [(np.exp(-s * s), th.ORANGE), (1.0, th.TEAL), (np.exp(s * s / 2), th.PURPLE)]])
        tags = VGroup(
            kit.math_label(r"\text{mode}", color=th.ORANGE).next_to(ax.c2p(np.exp(-s * s), f(np.exp(-s * s))), UL, 0.08),
            kit.math_label(r"\text{median}", color=th.TEAL).next_to(ax.c2p(1.0, f(1.0)), UR, 0.08),
            kit.math_label(r"\text{mean}", color=th.PURPLE).next_to(ax.c2p(1.6, 0.48), RIGHT, 0.08),
        )
        with self.narrate(
            "Exponentiate a normal variable, and you get the lognormal, a model for incomes, file sizes, and "
            "particle sizes. "
            "Take X normal with mean 0 and standard deviation one half, and Y equals e to the X. "
            "The inverse map is the log, with slope one over y. "
            "So the density of Y is the normal density at log y, times one over sigma y. "
            "That factor one over y is the stretch of the exponential map, and it is what makes the curve skewed. "
            "The median is 1, because e to the zero is 1, and the map keeps order. "
            "The mode sits lower, at about 0.78, and the mean sits higher, at about 1.13. "
            "A symmetric variable, pushed through a curved map, comes out lopsided."
        ) as t:
            t.wait_until("Take X normal")
            self.play(Write(side[0]), Create(ax), run_time=1.0)
            t.wait_until("So the density of Y")
            self.play(Write(side[1]), Create(dens.curve), FadeIn(dens.area), run_time=1.4)
            t.wait_until("The median is 1")
            self.play(Create(marks[1]), FadeIn(tags[1]), run_time=0.7)
            t.wait_until("The mode sits")
            self.play(Create(marks[0]), FadeIn(tags[0]), Create(marks[2]), FadeIn(tags[2]), FadeIn(side[2]),
                      run_time=1.0)

    def missing_stretch(self):
        self.slide("missing-stretch", "Forget the stretch, and the area is wrong",
                   book_section="s-transformations-in-full-including-many-to-one-maps")
        s = LN_SIG
        ax = kit.axes([0, 3.2, 0.5], [0, 1.0, 0.25], width=6.6, height=3.8, x_numbers=[0, 1, 2, 3], x_label="y",
                      show_y_axis=False)
        side = VGroup(
            kit.formula(r"\int_0^\infty \tfrac{1}{\sigma}\phi\big(\tfrac{\ln y}{\sigma}\big)\,dy = e^{\sigma^2/2}",
                        size=th.SIZE_MATH_SMALL),
            kit.prose(r"$= %.3f$ for $\sigma = 0.5$: not a density." % np.exp(s * s / 2), size=th.SIZE_SMALL,
                      width=4.8, color=th.BAD),
            kit.prose(r"Check any density you derive: is it non-negative, and does it integrate to $1$?",
                      size=th.SIZE_SMALL, width=4.8),
        ).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        good = kit.density(ax, lambda y: stats.lognorm.pdf(y, s), x_range=[0.01, 3.2], color=self.color)
        bad = kit.density(ax, lambda y: stats.norm.pdf(np.log(y) / s) / s, x_range=[0.01, 3.2], color=th.BAD,
                          fill_opacity=0.10)
        leg = kit.legend([(r"\text{with } 1/y", self.color), (r"\text{without}", th.BAD)])
        leg.next_to(ax.c2p(2.0, 0.85), RIGHT, buff=0)
        with self.narrate(
            "The most common error in this calculation is to substitute the inverse and stop. "
            "Leave out the factor one over y, and you get the red curve. "
            "It looks like a density, but its area is not 1. "
            "Substitute y equals e to the x, and the area becomes the mean of e to the X, which is e to the sigma "
            "squared over 2. "
            "For sigma one half that is about 1.13. "
            "So a derived density comes with a two-part check: is it non-negative, and does it integrate to 1? "
            "Either check takes a line of code, and it catches a missing stretch every time."
        ) as t:
            self.play(Create(ax), FadeIn(good), run_time=0.8)
            t.wait_until("Leave out")
            self.play(Create(bad.curve), FadeIn(bad.area), FadeIn(leg), run_time=1.2)
            t.wait_until("Substitute y")
            self.play(Write(side[0]), run_time=1.2)
            t.wait_until("For sigma")
            self.play(FadeIn(side[1]), run_time=0.6)
            t.wait_until("So a derived")
            self.play(FadeIn(side[2]), run_time=0.7)

    def chi_square_one(self):
        self.slide("chi-square-one", "Squaring a normal: two branches",
                   book_section="s-transformations-in-full-including-many-to-one-maps")
        d = kit.Derivation([
            r"F_Y(y) &= P(-\sqrt y \le Z \le \sqrt y) = \Phi(\sqrt y) - \Phi(-\sqrt y)",
            r"f_Y(y) &= \frac{\phi(\sqrt y) + \phi(-\sqrt y)}{2\sqrt y} = \frac{e^{-y/2}}{\sqrt{2\pi y}}",
        ])
        rule = kit.formula(r"f_Y(y) = \sum_{x:\,g(x) = y} \frac{f_X(x)}{|g'(x)|}", size=th.SIZE_MATH_SMALL)
        ax = kit.axes([0, 5, 1], [0, 1.2, 0.5], width=4.4, height=3.2, x_numbers=[0, 1, 2, 3, 4, 5], x_label="y",
                      show_y_axis=False)
        left = VGroup(d, rule).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        group = VGroup(left, ax).arrange(RIGHT, buff=0.6)
        self.place(group)
        dens = kit.density(ax, lambda y: min(stats.chi2.pdf(y, 1), 1.2), x_range=[0.005, 5], color=self.color)
        tag = kit.math_label(r"\chi^2_1", color=self.color).next_to(ax.c2p(1.4, 0.25), UR, buff=0.1)
        with self.narrate(
            "The undergraduate lecture squared a uniform. "
            "Square a standard normal Z instead, the case statistics needs most. "
            "Y is at most y exactly when Z lies between minus root y and root y. "
            "Differentiate, and each branch contributes a term: the normal density at root y and at minus root y, "
            "each divided by two root y. "
            "The result is e to the minus y over 2, over root two pi y. "
            "This is the chi-square distribution with one degree of freedom. "
            "It shoots up near zero because the square map is flat there: its slope is zero at the origin, so a "
            "wide band of z values is squeezed into a tiny range of y. "
            "In general, sum over every x that maps to y, each divided by the slope of g there."
        ) as t:
            t.wait_until("Y is at most y")
            self.play(d.show(0), run_time=1.2)
            t.wait_until("Differentiate")
            self.play(d.show(1), run_time=1.2)
            t.wait_until("This is the chi-square")
            self.play(Create(ax), Create(dens.curve), FadeIn(dens.area), FadeIn(tag), run_time=1.4)
            t.wait_until("In general")
            self.play(Write(rule), run_time=1.0)

    def chi_square_sim(self):
        self.slide("chi-square-sim", "Twenty thousand squared normals",
                   book_section="s-transformations-in-full-including-many-to-one-maps")
        y = CHI_Z**2
        ax = kit.axes([0, 6, 1], [0, 2.0, 0.5], width=7.2, height=3.8, x_numbers=[0, 1, 2, 3, 4, 5, 6], x_label="y",
                      show_y_axis=False)
        side = VGroup(
            kit.prose(r"At most $1$: $%.3f$ of draws, against $%.3f$." % (np.mean(y <= 1), stats.chi2.cdf(1, 1)),
                      size=th.SIZE_SMALL, width=4.4),
            kit.prose(r"Above $3.84$: $%.3f$, against $0.05$." % np.mean(y > stats.chi2.ppf(0.95, 1)),
                      size=th.SIZE_SMALL, width=4.4),
            kit.prose(r"$3.84 = 1.96^2$: the same tail, seen twice.", size=th.SIZE_SMALL, width=4.4, color=th.INK_3),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        edges = np.arange(0, 6.01, 0.2)
        hist = kit.RunningHistogram(ax, edges, color=self.color, fill_opacity=0.35)
        self.add(hist.bars)
        dens = ax.plot(lambda v: min(stats.chi2.pdf(v, 1), 2.0), x_range=[0.03, 6, 0.01], color=th.ORANGE,
                       stroke_width=3)
        cut = kit.vline(ax, stats.chi2.ppf(0.95, 1), 0.5, color=th.BAD)
        with self.narrate(
            "Check it by simulation. "
            "Draw twenty thousand standard normals and square each one. "
            "The histogram climbs onto the chi-square curve, steepest in the first bin. "
            "The fraction of squares at most 1 is 0.681, against the exact 0.683, the chance that Z lies within "
            "one standard deviation. "
            "The fraction above 3.84 is 0.049, against 0.05. "
            "That cut-off is 1.96 squared: a squared normal lands above 1.96 squared exactly when the normal lands "
            "beyond plus or minus 1.96. "
            "You will meet both numbers again as critical values."
        ) as t:
            self.play(Create(ax), run_time=0.6)
            t.wait_until("Draw twenty")
            for c in np.array_split(y, 5):
                hist.add(c)
                self.play(hist.update(), run_time=0.5)
            t.wait_until("The histogram climbs")
            self.play(Create(dens), run_time=1.0)
            t.wait_until("The fraction of squares")
            self.play(FadeIn(side[0]), run_time=0.6)
            t.wait_until("The fraction above")
            self.play(Create(cut), FadeIn(side[1]), run_time=0.7)
            t.wait_until("That cut-off")
            self.play(FadeIn(side[2]), run_time=0.6)

    def discrete_map(self):
        self.slide("discrete-map", "A discrete map adds masses",
                   book_section="s-transformations-in-full-including-many-to-one-maps")
        top = VGroup(*[VGroup(kit.math_label(rf"X = {x}", size=th.SIZE_SMALL, color=th.INK),
                              kit.math_label(rf"\tfrac{{{int(p * 8)}}}{{8}}", size=th.SIZE_LABEL, color=th.INK_3))
                       .arrange(DOWN, buff=0.15) for x, p in zip(COIN_X, COIN_P)]).arrange(RIGHT, buff=1.2)
        bot = VGroup(*[VGroup(kit.math_label(rf"Y = {y}", size=th.SIZE_SMALL, color=self.color),
                              kit.math_label(t, size=th.SIZE_LABEL, color=self.color)).arrange(DOWN, buff=0.15)
                       for y, t in [(1, r"\tfrac68"), (3, r"\tfrac28")]]).arrange(RIGHT, buff=3.0)
        diagram = VGroup(top, bot).arrange(DOWN, buff=1.6)
        f = kit.formula(r"p_Y(y) = \sum_{x:\, g(x) = y} p_X(x), \qquad Y = |2X - 3|", size=th.SIZE_MATH_SMALL)
        col = VGroup(diagram, f).arrange(DOWN, buff=0.6)
        self.place(col)
        targets = {0: 1, 1: 0, 2: 0, 3: 1}
        arrows = VGroup(*[Arrow(top[x].get_bottom(), bot[targets[x]].get_top(), buff=0.3, color=th.INK_4,
                                stroke_width=2.5, max_tip_length_to_length_ratio=0.08) for x in range(4)])
        with self.narrate(
            "Discrete transformations need no calculus at all. "
            "Back to three coin tosses. "
            "Let Y be the gap between heads and tails, the absolute value of 2 X minus 3. "
            "One head or two heads both give a gap of 1. "
            "No heads or three heads both give a gap of 3. "
            "So the mass of Y at each value is the sum of the masses of every X that maps there: six eighths at 1, "
            "and two eighths at 3. "
            "This is the many-to-one rule again, with sums in place of densities and no stretch factor, because "
            "masses sit on points, not on intervals."
        ) as t:
            self.play(FadeIn(top), run_time=0.8)
            t.wait_until("Let Y be")
            self.play(FadeIn(bot[0][0]), FadeIn(bot[1][0]), run_time=0.6)
            t.wait_until("One head")
            self.play(GrowArrow(arrows[1]), GrowArrow(arrows[2]), run_time=0.8)
            t.wait_until("No heads")
            self.play(GrowArrow(arrows[0]), GrowArrow(arrows[3]), run_time=0.8)
            t.wait_until("So the mass")
            self.play(FadeIn(bot[0][1]), FadeIn(bot[1][1]), Write(f), run_time=1.0)

    # Censoring ---------------------------------------------------------------

    def censored_test(self):
        self.slide("censored-test", "A test rig that stops at 1500 hours",
                   book_section="s-extended-examples-censored-lifetimes-and-the-weakest-link")
        ax = kit.axes([0, 2400, 500], [0, 12.5, 1], width=8.0, height=4.0, x_numbers=[0, 500, 1000, 1500, 2000],
                      x_label=r"\text{hours}", show_y_axis=False)
        side = VGroup(
            kit.formula(r"Y = \min(T, 1500)", size=th.SIZE_MATH_SMALL),
            kit.prose(r"$T$: exponential, mean $1000$ hours.", size=th.SIZE_SMALL, width=3.6),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.5)
        self.place(group)
        cut = DashedLine(ax.c2p(C_CUT, 0), ax.c2p(C_CUT, 12.3), color=th.BAD, stroke_width=3)
        cut_t = kit.math_label(r"\text{rig stops}", color=th.BAD).next_to(ax.c2p(C_CUT, 12.3), RIGHT, buff=0.1)
        lines, ghosts, ends = VGroup(), VGroup(), VGroup()
        for i, T in enumerate(C_TWELVE):
            yv = 11.6 - i
            stop = min(T, C_CUT)
            lines.add(Line(ax.c2p(0, yv), ax.c2p(stop, yv), color=self.color, stroke_width=5))
            if T > C_CUT:
                ghosts.add(DashedLine(ax.c2p(C_CUT, yv), ax.c2p(min(T, 2380), yv), color=th.INK_4, stroke_width=2))
                ends.add(Circle(radius=0.07, color=th.BAD, stroke_width=2.5, fill_color=th.CANVAS,
                                fill_opacity=1).move_to(ax.c2p(stop, yv)))
            else:
                ends.add(Dot(ax.c2p(stop, yv), radius=0.07, color=self.color))
        with self.narrate(
            "The undergraduate lecture met one mixed distribution, rainfall, with an atom at zero. "
            "Censoring is a second, and far more common, source. "
            "A factory tests light bulbs, and each lifetime T is exponential with a mean of 1000 hours. "
            "Here are twelve bulbs, each line running until its bulb fails. "
            "But the test rig switches off after 1500 hours. "
            "Two of these bulbs were still burning. "
            "Their true lifetimes, the grey dashes, are never seen. "
            "The recorded value is Y, the smaller of T and 1500."
        ) as t:
            self.play(Create(ax), run_time=0.6)
            t.wait_until("A factory tests")
            self.play(FadeIn(side[1]), run_time=0.5)
            t.wait_until("Here are twelve")
            self.play(LaggedStart(*[Create(l) for l in lines], lag_ratio=0.1), FadeIn(ends), run_time=2.0)
            t.wait_until("But the test rig")
            self.play(Create(cut), FadeIn(cut_t), run_time=0.7)
            t.wait_until("Their true lifetimes")
            self.play(Create(ghosts), run_time=0.8)
            t.wait_until("The recorded value")
            self.play(Write(side[0]), run_time=0.8)

    def censored_f(self):
        self.slide("censored-f", "The recorded value has a jump at the cut-off",
                   book_section="s-extended-examples-censored-lifetimes-and-the-weakest-link")
        ax = kit.axes([0, 2200, 500], [0, 1.05, 0.25], width=6.6, height=3.8, x_numbers=[0, 500, 1000, 1500, 2000],
                      x_label=r"y \text{ (hours)}")
        ax.add(y_ticks(ax, [0, 1 - C_ATOM, 1], ["0", f"{1 - C_ATOM:.3f}", "1"]))
        side = VGroup(
            kit.formula(r"F_Y(y) = 1 - e^{-y/1000}, \quad 0 \le y < 1500", size=th.SIZE_MATH_SMALL),
            kit.formula(r"P(Y = 1500) = e^{-1.5} = %.3f" % C_ATOM, size=th.SIZE_MATH_SMALL),
            kit.prose(r"A slope, then a jump: neither a density nor a mass function alone.", size=th.SIZE_SMALL,
                      width=5.0, color=th.INK_3),
        ).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        smooth = ax.plot(lambda v: 1 - np.exp(-v / 1000), x_range=[0, C_CUT, 5], color=self.color,
                         stroke_width=th.STROKE_CURVE)
        hole = Circle(radius=0.06, color=self.color, stroke_width=2.5, fill_color=th.CANVAS,
                      fill_opacity=1).move_to(ax.c2p(C_CUT, 1 - C_ATOM))
        top = Line(ax.c2p(C_CUT, 1), ax.c2p(2200, 1), color=self.color, stroke_width=th.STROKE_CURVE)
        dot = Dot(ax.c2p(C_CUT, 1), radius=0.06, color=self.color)
        jump = Line(ax.c2p(C_CUT, 1 - C_ATOM), ax.c2p(C_CUT, 1), color=th.ORANGE, stroke_width=7)
        with self.narrate(
            "Work out the distribution function of the recorded value from its definition. "
            "Below 1500 hours, Y is at most y exactly when the bulb failed by then, so F rises smoothly, like an "
            "exponential distribution function. "
            "Close to 1500 it has reached about 0.78. "
            "At 1500 it jumps to 1, because every bulb still burning is recorded as exactly 1500. "
            "The jump is the chance of outliving the test, e to the minus 1.5, about 0.22. "
            "So more than a fifth of the recorded values sit on a single point. "
            "This F has a slope and a jump, the signature of a mixed distribution."
        ) as t:
            self.play(Create(ax), run_time=0.6)
            t.wait_until("Below 1500")
            self.play(Create(smooth), Write(side[0]), run_time=1.6)
            t.wait_until("Close to 1500")
            self.play(FadeIn(hole), run_time=0.5)
            t.wait_until("At 1500")
            self.play(Create(jump), FadeIn(dot), Create(top), run_time=1.0)
            t.wait_until("The jump is")
            self.play(Write(side[1]), run_time=0.9)
            t.wait_until("This F has")
            self.play(FadeIn(side[2]), run_time=0.6)

    def censored_spike(self):
        self.slide("censored-spike", "A spike that is not in the lifetimes",
                   book_section="s-extended-examples-censored-lifetimes-and-the-weakest-link")
        ax = kit.axes([0, 1600, 200], [0, 0.32, 0.1], width=7.6, height=3.8, x_numbers=[0, 500, 1000, 1500],
                      x_label=r"\text{recorded hours}", show_y_axis=False)
        side = VGroup(
            kit.prose(r"$20{,}000$ bulbs. Share recorded at exactly $1500$: $%.3f$." % C_FRAC, size=th.SIZE_SMALL,
                      width=4.2),
            kit.prose(r"Fit a density to these values, and it grows a peak at $1500$ that no bulb has.",
                      size=th.SIZE_SMALL, width=4.2, color=th.BAD),
        ).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.5)
        self.place(group)
        edges = np.arange(0, 1501, 100)
        counts, _ = np.histogram(_c_big[_c_big < C_CUT], bins=edges)
        share = counts / _c_big.size
        bars = kit.bars(ax, edges, share, color=self.color)
        spike = kit.bars(ax, [1500, 1600], [C_FRAC], color=th.BAD, fill_opacity=0.5)
        with self.narrate(
            "Simulate twenty thousand bulbs and look at the recorded values. "
            "Most of the histogram is the familiar exponential decay, each bar holding between 2 and 9 per cent of the bulbs. "
            "Then, at 1500, one bar holds 22 per cent of them. "
            "That spike is not a property of the bulbs. "
            "It is a property of the test. "
            "Fit a smooth density to these numbers as if they were lifetimes, and the fit grows a peak near 1500 "
            "that no real bulb produces. "
            "That is the first mistake censoring invites."
        ) as t:
            self.play(Create(ax), run_time=0.6)
            t.wait_until("Most of the")
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.06), run_time=1.4)
            t.wait_until("Then, at 1500")
            self.play(GrowFromEdge(spike[0], DOWN), FadeIn(side[0]), run_time=0.9)
            t.wait_until("Fit a smooth")
            self.play(FadeIn(side[1]), run_time=0.7)

    def censored_mean(self):
        self.slide("censored-mean", "Averaging censored values underestimates",
                   book_section="s-extended-examples-censored-lifetimes-and-the-weakest-link")
        ax = kit.axes([0, 5000, 1000], [0, 1.05, 0.25], width=6.6, height=3.6, x_numbers=[0, 1500, 3000, 5000],
                      x_label="t", y_label=r"P(T > t)")
        ax.add(y_ticks(ax, [0, 1], ["0", "1"]))
        side = VGroup(
            kit.formula(r"\mathbb{E}[\min(T, c)] = \int_0^{c} P(T > t)\,dt", size=th.SIZE_MATH_SMALL),
            kit.formula(r"= 1000\,(1 - e^{-1.5}) = %.0f" % C_EMIN, size=th.SIZE_MATH_SMALL),
            kit.prose(r"$\mathbb{E}[T] = 1000$: the whole area.", size=th.SIZE_SMALL, width=4.8, color=th.INK_3),
            kit.prose(r"Simulated average of recorded values: $%.0f$." % C_BIG_MEAN, size=th.SIZE_SMALL, width=4.8),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        surv = ax.plot(lambda v: np.exp(-v / 1000), x_range=[0, 5000, 10], color=self.color,
                       stroke_width=th.STROKE_CURVE)
        kept = ax.get_area(surv, x_range=[0, C_CUT], color=self.color, opacity=0.35).set_stroke(width=0)
        lost = ax.get_area(surv, x_range=[C_CUT, 5000], color=th.BAD, opacity=0.25).set_stroke(width=0)
        with self.narrate(
            "The second mistake is to average the recorded values and call it the mean lifetime. "
            "That average estimates the mean of the smaller of T and 1500, not the mean of T. "
            "A formula from the next chapter, the tail-sum formula, gives it as the area under the survival curve "
            "up to the cut-off. "
            "That area is 1000 times one minus e to the minus 1.5, about 777 hours. "
            "The true mean is the whole area, 1000 hours. "
            "The red area beyond the cut-off is what the average throws away. "
            "In the simulation, the average of the recorded values is 775, more than a fifth too low."
        ) as t:
            self.play(Create(ax), Create(surv), run_time=1.0)
            t.wait_until("A formula from")
            self.play(Write(side[0]), FadeIn(kept), run_time=1.2)
            t.wait_until("That area is")
            self.play(Write(side[1]), run_time=0.9)
            t.wait_until("The true mean")
            self.play(FadeIn(side[2]), run_time=0.6)
            t.wait_until("The red area")
            self.play(FadeIn(lost), run_time=0.8)
            t.wait_until("In the simulation")
            self.play(FadeIn(side[3]), run_time=0.6)

    def censored_fix(self):
        self.slide("censored-fix", "Count the failures, add up the time",
                   book_section="s-extended-examples-censored-lifetimes-and-the-weakest-link")
        d = kit.Derivation([
            r"L(\lambda) &= \prod_{\text{failed}} \lambda e^{-\lambda y_i} \prod_{\text{censored}} e^{-\lambda c}",
            r"\ell(\lambda) &= d \ln\lambda - \lambda \textstyle\sum_i y_i",
            r"\widehat{\text{mean}} &= 1/\hat\lambda = \textstyle\sum_i y_i \,/\, d",
        ])
        tab = kit.table(
            [
                [r"average of recorded $y_i$", f"${C50_NAIVE:.0f}$"],
                [r"total time $/$ failures", f"${C50_HAT:.0f}$"],
            ],
            header=[rf"$50$ bulbs: $d = {C50_D}$ failed, ${50 - C50_D}$ censored", "mean (hours)"],
            align=["l", "r"], size=th.SIZE_SMALL,
        )
        col = VGroup(d, tab).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.narrate(
            "What should you do instead? "
            "Write a likelihood that treats the two kinds of record differently. "
            "A bulb that failed at time y contributes the density there. "
            "A bulb still burning at the cut-off contributes the chance of surviving that long. "
            "Take logs, with d the number of failures. "
            "The log-likelihood is d log λ minus λ times the total recorded time. "
            "Its maximum gives a mean lifetime of total time divided by the number of failures. "
            "In a sample of fifty bulbs, 39 failed and 11 were censored. "
            "The naive average is 776 hours. "
            "Total time over failures gives 994, close to the true 1000. "
            "The likelihood chapter builds this kind of estimate in general."
        ) as t:
            t.wait_until("A bulb that failed")
            self.play(d.show(0), run_time=1.4)
            t.wait_until("Take logs")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("Its maximum")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("In a sample")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.6)
            t.wait_until("The naive")
            self.play(FadeIn(VGroup(*tab.cells[1])), run_time=0.6)
            t.wait_until("Total time")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.6)

    # Maxima and minima -------------------------------------------------------

    def max_min(self):
        self.slide("max-min", "The largest and the smallest, one line each",
                   book_section="s-extended-examples-censored-lifetimes-and-the-weakest-link")
        d = kit.Derivation([
            r"\{M \le x\} &= \{X_1 \le x\} \cap \dots \cap \{X_n \le x\}",
            r"F_M(x) &= F(x)^n",
            r"\{m > x\} &= \{X_1 > x\} \cap \dots \cap \{X_n > x\}",
            r"P(m > x) &= \big(1 - F(x)\big)^n",
        ])
        notes = kit.bullets([
            r"$M = \max_i X_i$: the flood a dam must survive. $m = \min_i X_i$: the first failure.",
            r"The product step is where independence enters.",
        ], size=th.SIZE_SMALL, width=11.0, marker_color=self.color)
        col = VGroup(d, notes).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Many practical questions are about the largest or the smallest of several random quantities. "
            "A dam must survive the highest river level of the year. "
            "A machine stops at the first failure among its parts. "
            "Take n independent variables with the same F. "
            "The maximum is at most x exactly when every one of them is at most x. "
            "Independence turns that every into a product, so the distribution function of the maximum is F to the "
            "n. "
            "The minimum is above x exactly when every one is above x. "
            "So the chance that the minimum exceeds x is one minus F, to the n. "
            "Watch the product step: it is the only place independence is used."
        ) as t:
            self.play(FadeIn(notes[0], shift=RIGHT * 0.15), run_time=0.7)
            t.wait_until("The maximum is at most")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("Independence turns")
            self.play(d.show(1), run_time=0.8)
            t.wait_until("The minimum is above")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("So the chance")
            self.play(d.show(3), run_time=0.8)
            t.wait_until("Watch the product")
            self.play(FadeIn(notes[1], shift=RIGHT * 0.15), run_time=0.7)

    def disk_array(self):
        self.slide("disk-array", "Twenty disks, one first failure",
                   book_section="s-extended-examples-censored-lifetimes-and-the-weakest-link")
        ax = kit.axes([0, 3, 0.5], [0, 1.05, 0.25], width=6.4, height=3.8, x_numbers=[0, 1, 2, 3],
                      x_label=r"t \text{ (years)}", y_label=r"P(\text{survive past } t)")
        ax.add(y_ticks(ax, [0, 1], ["0", "1"]))
        side = VGroup(
            kit.formula(r"P(m > t) = \big(e^{-t/5}\big)^{20} = e^{-4t}", size=th.SIZE_MATH_SMALL),
            kit.prose(r"Mean time to first failure: $1/4$ year.", size=th.SIZE_SMALL, width=4.8),
            kit.formula(r"P(m > 1) = e^{-4} = %.3f" % P_IND, size=th.SIZE_MATH_SMALL),
        ).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        one = ax.plot(lambda v: np.exp(-v / 5), x_range=[0, 3, 0.01], color=th.INK_4, stroke_width=3)
        arr = ax.plot(lambda v: np.exp(-4 * v), x_range=[0, 3, 0.01], color=self.color, stroke_width=th.STROKE_CURVE)
        leg = kit.legend([(r"\text{one disk}", th.INK_4), (r"\text{array of } 20", self.color)])
        leg.next_to(ax.c2p(1.5, 0.4), RIGHT, buff=0)
        mark = Dot(ax.c2p(1, P_IND), radius=0.08, color=th.BAD)
        with self.narrate(
            "Here is the minimum at work. "
            "A server holds twenty disks, and each disk's lifetime is exponential with a mean of five years. "
            "One disk survives a year with probability e to the minus one fifth, about 0.82. "
            "The array runs without any failure only while all twenty survive. "
            "So the survival curve of the first failure is e to the minus t over 5, to the twentieth power: e to "
            "the minus 4 t. "
            "The first failure is exponential with rate 4 a year, so on average it comes after a quarter of a "
            "year, about three months. "
            "The chance of a whole year with no failure is e to the minus 4, about 0.018. "
            "Disks that last five years on average make an array that almost certainly needs a repair in its "
            "first year."
        ) as t:
            self.play(Create(ax), run_time=0.6)
            t.wait_until("One disk survives")
            self.play(Create(one), run_time=1.0)
            t.wait_until("So the survival curve")
            self.play(Create(arr), Write(side[0]), FadeIn(leg), run_time=1.4)
            t.wait_until("The first failure is")
            self.play(FadeIn(side[1]), run_time=0.6)
            t.wait_until("The chance of a whole")
            self.play(FadeIn(mark, scale=0.5), Write(side[2]), run_time=0.9)

    def disk_sim(self):
        self.slide("disk-sim", "Ten thousand simulated arrays",
                   book_section="s-extended-examples-censored-lifetimes-and-the-weakest-link")
        ax = kit.axes([0, 1.5, 0.25], [0, 4.4, 1], width=7.0, height=3.8, x_numbers=[0, 0.5, 1, 1.5], decimals=1,
                      x_label=r"\text{years to first failure}", show_y_axis=False)
        side = VGroup(
            kit.prose(r"Survive the year: $%.4f$ simulated, $%.4f$ exact." % (DISK_SURV, P_IND), size=th.SIZE_SMALL,
                      width=4.4),
            kit.prose(r"Average first failure: $%.3f$ years, against $0.25$." % DISK_MEAN, size=th.SIZE_SMALL,
                      width=4.4),
        ).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        edges = np.arange(0, 1.501, 0.05)
        hist = kit.RunningHistogram(ax, edges, color=self.color)
        self.add(hist.bars)
        dens = ax.plot(lambda v: 4 * np.exp(-4 * v), x_range=[0, 1.5, 0.01], color=th.ORANGE, stroke_width=3)
        line = kit.vline(ax, 1.0, 1.5, color=th.BAD)
        with self.narrate(
            "Check the formula by brute force. "
            "Simulate ten thousand arrays of twenty disks, and record when each array has its first failure. "
            "The histogram matches the density 4 e to the minus 4 t. "
            "Only 1.85 per cent of the simulated arrays get through the year, against the exact 1.83 per cent. "
            "And the average time to the first failure is 0.250 years. "
            "The simulation and the one-line formula agree, because the simulation draws the disks independently."
        ) as t:
            self.play(Create(ax), run_time=0.6)
            t.wait_until("Simulate ten")
            for c in np.array_split(_disks, 5):
                hist.add(c)
                self.play(hist.update(), run_time=0.45)
            t.wait_until("The histogram matches")
            self.play(Create(dens), run_time=0.9)
            t.wait_until("Only 1.85")
            self.play(Create(line), FadeIn(side[0]), run_time=0.8)
            t.wait_until("And the average")
            self.play(FadeIn(side[1]), run_time=0.6)

    def uniform_max(self):
        self.slide("uniform-max", "The maximum crowds against the top",
                   book_section="s-extended-examples-censored-lifetimes-and-the-weakest-link")
        ax = kit.axes([0, 1, 0.1], [0, 1, 0.25], width=6.0, height=3.8, x_numbers=[0, 0.5, 1], y_numbers=[0, 0.5, 1],
                      decimals=1, x_label="x", y_label=r"F_M(x) = x^n")
        side = VGroup(
            kit.prose(r"$n$ uniform numbers on $(0, 1)$.", size=th.SIZE_SMALL, width=4.8),
            kit.prose(r"$n = 2$ is the foundation slide's $F(x) = x^2$.", size=th.SIZE_SMALL, width=4.8,
                      color=th.INK_3),
            kit.formula(r"n = 20:\ P(M > 0.95) = 1 - 0.95^{20} = %.3f" % (1 - 0.95**20), size=th.SIZE_MATH_SMALL),
            kit.prose(r"So the largest value estimates the top of a uniform range well.", size=th.SIZE_SMALL,
                      width=4.8, color=th.INK_3),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        cols = [th.INK_4, th.ORANGE, th.PURPLE, self.color]
        curves = [ax.plot(lambda v, n=n: v**n, x_range=[0, 1, 0.005], color=c, stroke_width=3.5)
                  for n, c in zip([1, 2, 5, 20], cols)]
        leg = kit.legend([(rf"n = {n}", c) for n, c in zip([1, 2, 5, 20], cols)])
        leg.next_to(ax.c2p(0.04, 0.98), DR, buff=0)
        tags = leg
        mark = Line(ax.c2p(0.95, 0.95**20), ax.c2p(0.95, 1), color=th.BAD, stroke_width=7)
        with self.narrate(
            "Turn to the maximum, for uniform numbers between zero and one. "
            "One uniform has F of x equal to x. "
            "The larger of two has F of x squared, the distribution from the foundation slide. "
            "With five, it is x to the fifth, and with twenty, x to the twentieth. "
            "As n grows, the curve stays near zero longer and then shoots up near one. "
            "With twenty numbers, the chance that the largest exceeds 0.95 is one minus 0.95 to the twentieth, "
            "about 0.64. "
            "That is why the largest observation is a good estimator of the upper end of a uniform range, a fact "
            "the chapter on good estimators returns to."
        ) as t:
            self.play(Create(ax), FadeIn(side[0]), run_time=0.8)
            t.wait_until("One uniform")
            self.play(Create(curves[0]), FadeIn(tags[0]), run_time=0.8)
            t.wait_until("The larger of two")
            self.play(Create(curves[1]), FadeIn(tags[1]), FadeIn(side[1]), run_time=0.8)
            t.wait_until("With five")
            self.play(Create(curves[2]), FadeIn(tags[2]), run_time=0.7)
            self.play(Create(curves[3]), FadeIn(tags[3]), run_time=0.7)
            t.wait_until("With twenty numbers")
            self.play(Create(mark), Write(side[2]), run_time=1.0)
            t.wait_until("That is why")
            self.play(FadeIn(side[3]), run_time=0.6)

    def shared_shock(self):
        self.slide("shared-shock", "Same disks, different dependence",
                   book_section="s-extended-examples-censored-lifetimes-and-the-weakest-link")
        vals = [P_IND, P_SHOCK, P_SAME]
        ax = kit.axes([0, 3, 1], [0, 1.0, 0.25], width=6.4, height=3.8, y_label=r"P(\text{no failure in year 1})")
        ax.add(y_ticks(ax, [0, 0.5, 1], ["0", "0.5", "1"]))
        names = [r"\text{independent}", r"\text{shared supply}", r"\text{identical}"]
        cols = [self.color, th.ORANGE, th.BAD]
        labs = VGroup(*[kit.math_label(n, size=th.SIZE_LABEL - 2).next_to(ax.c2p(i + 0.5, 0), DOWN, buff=0.18)
                        for i, n in enumerate(names)])
        side = kit.bullets([
            r"Every disk: exponential, mean $5$ years, in all three.",
            r"Shared supply: own faults at rate $0.1$, plus one supply at rate $0.1$; $e^{-2.1}$, $6.7$ times more.",
            r"Identical lifetimes: $e^{-0.2}$, $45$ times more.",
        ], size=th.SIZE_SMALL, width=5.4, marker_color=self.color)
        group = VGroup(VGroup(ax, labs), side).arrange(RIGHT, buff=0.6)
        self.place(group)
        bars = VGroup(*[
            Rectangle(width=1.1, height=max(ax.c2p(0, v)[1] - ax.c2p(0, 0)[1], 0.03), fill_color=c, fill_opacity=0.45,
                      stroke_color=c, stroke_width=1.5).move_to(ax.c2p(i + 0.5, v / 2))
            for i, (v, c) in enumerate(zip(vals, cols))
        ])
        nums = VGroup(*[kit.math_label(f"{v:.3f}", color=c).next_to(b, UP, buff=0.1)
                        for v, c, b in zip(vals, cols, bars)])
        with self.narrate(
            "Next, break independence and keep everything else. "
            "Suppose each disk can fail in two ways: from its own fault, at a rate of 0.1 a year, or when the "
            "power supply that all twenty share fails, also at 0.1 a year. "
            "Each disk is still exponential with a mean of five years, exactly as before. "
            "But the array survives the year only if none of the twenty own faults occurs and the supply holds. "
            "That chance is e to the minus 2.1, about 0.12, nearly seven times the independent answer. "
            "At the extreme, suppose all twenty lifetimes are equal. "
            "Then the first failure is one exponential with mean five, and the chance of a clean year is about "
            "0.82, forty-five times the independent answer."
        ) as t:
            self.play(Create(ax), FadeIn(labs), GrowFromEdge(bars[0], DOWN), FadeIn(nums[0]), run_time=1.0)
            t.wait_until("Each disk is still")
            self.play(FadeIn(side[0], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("That chance is")
            self.play(GrowFromEdge(bars[1], DOWN), FadeIn(nums[1]), FadeIn(side[1], shift=RIGHT * 0.15), run_time=1.0)
            t.wait_until("Then the first failure")
            self.play(GrowFromEdge(bars[2], DOWN), FadeIn(nums[2]), FadeIn(side[2], shift=RIGHT * 0.15), run_time=1.0)

    def marginals_not_enough(self):
        self.slide("marginals-not-enough", "One F per disk cannot settle the question",
                   book_section="s-extended-examples-censored-lifetimes-and-the-weakest-link")
        tab = kit.table(
            [
                [r"independent", r"$e^{-4}$", f"${P_IND:.3f}$"],
                [r"shared supply", r"$e^{-2.1}$", f"${P_SHOCK:.3f}$"],
                [r"identical", r"$e^{-0.2}$", f"${P_SAME:.3f}$"],
            ],
            header=["dependence", "formula", "clean year"],
            align=["l", "l", "r"], size=th.SIZE_SMALL,
        )
        box = kit.callout("warning", r"Each $X_i$ has the same $F$ in every row. The product formulas need "
                                     r"independence, and the separate distributions cannot tell you whether you "
                                     r"have it.", self.tier, width=6.0, size=th.SIZE_SMALL)
        group = VGroup(tab, box).arrange(RIGHT, buff=0.7)
        self.place(group)
        with self.narrate(
            "Put the three answers side by side. "
            "Every row has twenty disks, and every disk has the same distribution function in every row. "
            "Yet the chance of a clean first year runs from 0.018 to 0.82. "
            "The distribution function of each disk, however carefully estimated, cannot tell these situations "
            "apart. "
            "What separates them is how the disks depend on one another, which the chapter on several variables "
            "at once describes with a joint distribution. "
            "So before you multiply, ask whether the parts can fail together."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.6)
            t.wait_until("Every row")
            self.play(LaggedStart(*[FadeIn(VGroup(*r)) for r in tab.cells[1:]], lag_ratio=0.3), run_time=1.2)
            t.wait_until("Yet the chance")
            self.play(FadeIn(kit.mark(VGroup(tab.cells[1][2], tab.cells[3][2]))), run_time=0.6)
            t.wait_until("The distribution function of each")
            self.play(FadeIn(box, shift=UP * 0.1), run_time=0.8)

    # Where these objects reappear --------------------------------------------

    def critical_values(self):
        self.slide("critical-values", "Critical values are quantiles",
                   book_section="s-how-this-chapter-feeds-the-rest-of-the-book")
        ax = kit.axes([-3.5, 3.5, 1], [0, 0.45, 0.1], width=6.2, height=3.4, x_numbers=[-3, -2, -1, 0, 1, 2, 3],
                      x_label="z", show_y_axis=False)
        tab = kit.table(
            [
                [r"$z_{0.05}$", r"\texttt{norm.ppf(0.95)}", f"${stats.norm.ppf(0.95):.3f}$"],
                [r"$z_{0.025}$", r"\texttt{norm.ppf(0.975)}", f"${stats.norm.ppf(0.975):.3f}$"],
                [r"$t_{9,0.025}$", r"\texttt{t.ppf(0.975, 9)}", f"${stats.t.ppf(0.975, 9):.3f}$"],
                [r"$\chi^2_{1,0.05}$", r"\texttt{chi2.ppf(0.95, 1)}", f"${stats.chi2.ppf(0.95, 1):.3f}$"],
            ],
            header=["value", "call", "result"], align=["l", "l", "r"], size=th.SIZE_SMALL,
        )
        group = VGroup(ax, tab).arrange(RIGHT, buff=0.6)
        self.place(group)
        dens = kit.density(ax, stats.norm.pdf, color=self.color)
        z = stats.norm.ppf(0.975)
        tl = kit.tail(ax, dens.curve, z, 3.5, color=th.BAD)
        mark = kit.vline(ax, z, 0.25, color=th.BAD)
        mt = kit.math_label(r"\Phi^{-1}(0.975)", color=th.BAD).next_to(ax.c2p(z, 0.25), UP, buff=0.08)
        with self.narrate(
            "From here on, F and its inverse turn up under other names. "
            "The upper-tail critical value z alpha is the point with alpha above it, so it is the inverse of Phi "
            "at one minus alpha. "
            "For alpha equal to 0.025 that is 1.96, the value that cuts off the red tail. "
            "In code, every critical value in the book is a ppf call: 1.645, 1.96, 2.262 for a t with nine degrees "
            "of freedom, and 3.841 for a chi-square with one. "
            "And 3.841 is 1.96 squared, as the squared normals showed."
        ) as t:
            self.play(Create(ax), FadeIn(dens), run_time=0.8)
            t.wait_until("For alpha equal")
            self.play(FadeIn(tl), Create(mark), FadeIn(mt), run_time=0.9)
            t.wait_until("In code")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.5)
            self.play(LaggedStart(*[FadeIn(VGroup(*r)) for r in tab.cells[1:]], lag_ratio=0.4),
                      run_time=t.until("And 3.841") - 0.2)
            self.play(FadeIn(kit.mark(VGroup(tab.cells[2][2], tab.cells[4][2]))), run_time=0.6)

    def ecdf(self):
        self.slide("ecdf", "The empirical F, and sampling from it",
                   book_section="s-how-this-chapter-feeds-the-rest-of-the-book")
        xs = np.sort(DELIVERY)
        Fs = np.arange(1, 9) / 8
        ax = kit.axes([1, 6, 1], [0, 1.05, 0.25], width=6.4, height=3.8, x_numbers=[1, 2, 3, 4, 5, 6],
                      x_label=r"\text{days}", y_label=r"\hat F_n(x)")
        ax.add(y_ticks(ax, [0, 0.5, 1], ["0", "0.5", "1"]))
        side = VGroup(
            kit.prose(r"Delivery times: $2.1, 3.4, 1.8, 5.0, 2.7, 3.9, 2.2, 4.6$.", size=th.SIZE_SMALL, width=4.8),
            kit.prose(r"A jump of $1/8$ at each observation.", size=th.SIZE_SMALL, width=4.8),
            kit.prose(r"$u = 0.20 \mapsto 2.1$; \ $u = 0.55 \mapsto 3.4$.", size=th.SIZE_SMALL, width=4.8),
            kit.prose(r"Inverting $\hat F_n$ resamples the data: the bootstrap.", size=th.SIZE_SMALL, width=4.8,
                      color=th.INK_3),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        st = stair(ax, xs, Fs, 1, 6, self.color, radius=0.05)
        rug = VGroup(*[Line(ax.c2p(v, 0), ax.c2p(v, 0.05), color=th.INK, stroke_width=3) for v in xs])

        def path(u):
            x = float(xs[np.searchsorted(Fs, u)])
            return VGroup(
                Arrow(ax.c2p(1, u), ax.c2p(x, u), buff=0, color=th.ORANGE, stroke_width=3,
                      max_tip_length_to_length_ratio=0.08),
                Arrow(ax.c2p(x, u), ax.c2p(x, 0), buff=0, color=th.ORANGE, stroke_width=3,
                      max_tip_length_to_length_ratio=0.15),
            )

        paths = VGroup(path(0.20), path(0.55))
        with self.narrate(
            "The second reappearance is the empirical distribution function. "
            "Take eight delivery times, in days. "
            "Their empirical F is a staircase with a jump of one eighth at each observation: the fraction of the "
            "sample at or below x. "
            "It is a genuine distribution function, so the inversion recipe applies to it. "
            "A uniform draw of 0.20 lands on 2.1, and a draw of 0.55 lands on 3.4. "
            "Each draw picks one of the eight observations with equal chance. "
            "Repeating that eight times is a bootstrap resample, the tool of the chapter on resampling methods."
        ) as t:
            self.play(Create(ax), FadeIn(rug), FadeIn(side[0]), run_time=0.9)
            t.wait_until("Their empirical F")
            self.play(Create(st[0]), FadeIn(st[1]), FadeIn(st[2]), FadeIn(side[1]), run_time=1.6)
            t.wait_until("A uniform draw")
            self.play(Create(paths[0]), run_time=0.8)
            self.play(Create(paths[1]), FadeIn(side[2]), run_time=0.8)
            t.wait_until("Repeating that")
            self.play(FadeIn(side[3]), run_time=0.6)

    def continuity_points(self):
        self.slide("continuity-points", "Why limits of F skip the jumps",
                   book_section="s-how-this-chapter-feeds-the-rest-of-the-book")
        ax = kit.axes([-0.5, 1.2, 0.25], [0, 1.1, 0.25], width=6.0, height=3.8, x_numbers=[0, 1], y_numbers=[0, 1],
                      x_label="x")
        left_axis(ax)
        side = VGroup(
            kit.formula(r"X_n = 1/n \;\to\; 0", size=th.SIZE_MATH_SMALL),
            kit.formula(r"F_n(0) = 0 \text{ for every } n, \quad F(0) = 1", size=th.SIZE_MATH_SMALL),
            kit.prose(r"Convergence in distribution asks for $F_n(x) \to F(x)$ only where $F$ is continuous.",
                      size=th.SIZE_SMALL, width=5.0),
        ).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        n = ValueTracker(1.0)

        def step(x0, col, w=th.STROKE_CURVE):
            return VGroup(
                Line(ax.c2p(-0.5, 0), ax.c2p(x0, 0), color=col, stroke_width=w),
                Line(ax.c2p(x0, 1), ax.c2p(1.2, 1), color=col, stroke_width=w),
                Circle(radius=0.06, color=col, stroke_width=2.5, fill_color=th.CANVAS, fill_opacity=1)
                .move_to(ax.c2p(x0, 0)),
                Dot(ax.c2p(x0, 1), radius=0.06, color=col),
            )

        moving = always_redraw(lambda: step(1 / n.get_value(), th.ORANGE, 3.5))
        limit = step(0.0, self.color)
        ntag = always_redraw(lambda: kit.math_label(rf"n = {int(round(n.get_value()))}", color=th.ORANGE)
                             .next_to(ax.c2p(1 / n.get_value(), 1), UR, buff=0.1))
        with self.narrate(
            "The third reappearance explains a definition in the chapter on large samples. "
            "Let X n be the constant 1 over n. "
            "Its distribution function is a single step at 1 over n. "
            "As n grows, the step slides towards zero, and X n converges to zero in every reasonable sense. "
            "The limit, the constant zero, has its step at zero, with F of zero equal to 1. "
            "But F n of zero is 0 for every n, because the step is always to the right of zero. "
            "So F n fails to converge to F at exactly one point, the jump of the limit. "
            "That is why convergence in distribution only asks for agreement where F is continuous, and the "
            "countability of jumps guarantees those points are almost everywhere."
        ) as t:
            self.play(Create(ax), FadeIn(side[0]), run_time=0.8)
            t.wait_until("Its distribution function")
            self.play(FadeIn(moving), FadeIn(ntag), run_time=0.6)
            t.wait_until("As n grows")
            self.play(n.animate.set_value(10), run_time=t.until("The limit") - 0.2, rate_func=linear)
            self.play(FadeIn(limit), run_time=0.7)
            t.wait_until("But F n")
            self.play(Write(side[1]), run_time=1.0)
            t.wait_until("That is why")
            self.play(FadeIn(side[2]), run_time=0.7)

    def jacobian_ahead(self):
        self.slide("jacobian-ahead", "The same ideas, one dimension up",
                   book_section="s-how-this-chapter-feeds-the-rest-of-the-book")
        tab = kit.table(
            [
                [r"stretch $|h'(y)|$", r"absolute Jacobian determinant", "Several variables at once"],
                [r"$Z^2 \sim \chi^2_1$", r"sums of squared normals", "Sampling distributions"],
                [r"$1 - F$ for censored values", r"censored likelihoods", "Likelihood"],
                [r"$\hat F_n$ and its inverse", r"the bootstrap", "Resampling and rank methods"],
            ],
            header=["in this chapter", "becomes", "chapter"],
            align=["l", "l", "l"], size=th.SIZE_SMALL,
        )
        self.place(tab)
        with self.narrate(
            "Four threads run forward from here. "
            "The stretch factor in the change-of-variables formula becomes the absolute determinant of a matrix of "
            "partial derivatives, when several variables are transformed at once. "
            "The square of one normal becomes sums of squared normals, the chi-square family of sampling "
            "distributions. "
            "The survival term for a censored value becomes part of a general likelihood. "
            "And the empirical distribution function, inverted, becomes the bootstrap."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.6)
            for r, frag in zip(tab.cells[1:], ["The stretch factor", "The square of", "The survival term",
                                                "And the empirical"]):
                t.wait_until(frag)
                self.play(FadeIn(VGroup(*r), shift=RIGHT * 0.1), run_time=0.7)

    def checklist(self):
        self.slide("checklist", "Six habits with distribution functions", book_section="s-assumptions-and-when-they-fail")
        rows = kit.bullets(
            [
                r"Look for atoms before you worry about endpoints.",
                r"Write $P(X \ge x) = 1 - F(x^-)$, or use \texttt{sf} at the value below.",
                r"Sample with $F^{-1}(u) = \inf\{x : F(x) \ge u\}$; it works for every $F$.",
                r"Check a fitted continuous model by the histogram of $\hat F(x_i)$.",
                r"Integrate any density you derive; a missing stretch shows at once.",
                r"Treat censored or capped values as an atom, and ask about independence before multiplying.",
            ],
            size=th.SIZE_SMALL,
            width=12.0,
            marker_color=self.color,
        )
        self.place(rows)
        with self.narrate(
            "Here are six habits that carry the lecture. "
            "One: look for atoms before you worry about endpoints. "
            "Two: the chance that X is at least x is one minus the left limit of F, which for an integer variable "
            "is the survival function at the value below. "
            "Three: sample with the generalised inverse, which works for every distribution function. "
            "Four: check a fitted continuous model with the histogram of its F at the data. "
            "Five: integrate any density you derive, so that a missing stretch factor shows at once. "
            "Six: treat censored or capped values as an atom, and ask about independence before you multiply."
        ) as t:
            for row, frag in zip(rows, ["One: look", "Two: the", "Three: sample", "Four: check", "Five: integrate",
                                        "Six: treat"]):
                t.wait_until(frag)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.6)
